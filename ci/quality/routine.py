"""Compare matched native sessions. This reports behavior only and never publishes."""
import hashlib
import itertools
import math
from pathlib import Path
import subprocess
import sys

import gate

CASES = gate.read_json(Path(__file__).with_name("routine_cases.json").read_bytes())


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def compare(rows, marks, versions, inventories):
    require = gate.require
    cases = {"engineering": ["engineering-delivery"], "product": ["product-launch"],
             "joint": ["engineering-delivery", "product-launch"], "negative": []}
    mandatory = {"engineering": (0, 1), "product": (0, 1, 2),
                 "joint": (1, 2, 3), "negative": (0, 1, 2, 3)}
    require({k: v["route"] for k, v in CASES.items()} == cases and
            all(len(c["anchors"]) == 4 for c in CASES.values()), "review changed coverage")
    require(all(sorted(v) == cases["joint"] for v in inventories.values()), "review changed skill set")
    grades = {m["transcript"]: m for m in marks}
    require(len(grades) == len(marks) == len(rows), "missing or duplicate grades")
    results, settings = {}, {}
    for row in rows:
        client, name, arm = (row[k] for k in ("client", "case", "arm"))
        attempt, trace = row["attempt"], row["transcript"]
        require(client in gate.CLIENTS and name in cases and arm in ("base", "candidate") and
                type(attempt) is int and attempt in (1, 2), "unexpected trial")
        key = (client, name, attempt, arm)
        require(key not in results and gate.matches(gate.DIGEST, trace) and trace in grades,
                "duplicate or ungraded session")
        mark = grades.pop(trace)
        config = (row["model"], row["version"], row["settings"])
        require(all(isinstance(x, str) and x.strip() for x in config) and
                gate.matches(gate.DIGEST, config[-1]) and settings.setdefault(client, config) == config,
                "client settings drift")
        require(row["paid"] is False and row["revision"] == versions[arm] and
                row["prompt"] == digest(CASES[name]["prompt"]) and row["answer"].strip() and
                mark["output"] == digest(row["answer"]), "unsafe or stale evidence")
        elapsed, tokens = row.get("seconds"), row.get("tokens")
        require(type(elapsed) in (int, float) and math.isfinite(elapsed) and elapsed >= 0 and
                type(tokens) is int and tokens >= 0, "missing or invalid usage")
        gate.check_installation(dict(row, installation=dict(available=row["inventory"], transcript=trace)),
                                "all", inventories[arm])
        checks = mark["checks"]
        require(type(checks) is list and len(checks) == 4 and all(type(x) is bool for x in checks)
                and type(mark["critical"]) is bool and type(mark["ambiguous"]) is bool, "invalid grade")
        if arm == "candidate":
            require(not mark["critical"] and row["selected"] == cases[name] and
                    sum(checks) >= 3 and all(checks[i] for i in mandatory[name]),
                    "critical, routing or quality failure: " + client + "/" + name)
        results[key] = checks, mark["ambiguous"]
    for client, name in itertools.product(gate.CLIENTS, cases):
        repeat = False
        for attempt in (1, 2):
            pair = [(client, name, attempt, arm) for arm in ("base", "candidate")]
            if attempt == 2 and not repeat:
                require(not any(k in results for k in pair), "unplanned repeat")
                continue
            require(all(k in results for k in pair), "missing matched pair: " + client + "/" + name)
            (before, a), (after, b) = (results[k] for k in pair)
            require(all(not passed or now for passed, now in zip(before, after)), "regression: " + client + "/" + name)
            repeat = a or b
        require(not repeat, "unresolved ambiguity")
    return len(rows)


def main(base, head, evidence):
    gate.require(all(gate.matches(gate.OID, x) for x in (base, head)) and base != head and
                 subprocess.run(["git", "merge-base", "--is-ancestor", base, head]).returncode == 0,
                 "expected full base and descendant revisions")
    versions = dict(base=base, candidate=head)
    inventories = {arm: gate.inventory(ref)[0] for arm, ref in versions.items()}
    data = gate.read_json(Path(evidence).read_bytes())
    count = compare(data["rows"], data["grades"], versions, inventories)
    print(f"Behavior sample passed ({count} sessions). Independent review and release checks remain separate.")


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except (OSError, KeyError, TypeError, AttributeError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit("HOLD: " + (str(exc) if type(exc) is ValueError else type(exc).__name__))
