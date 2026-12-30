"""Verify an independently signed evaluation using only Git objects and public keys."""
import collections
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


CLIENTS = ("codex", "claude-code")
ARMS = ("candidate", "release", "none")
INITIAL = "8313b9e85e67ac6dc67c7b9d9534b966667510e9"
DIGEST = r"[0-9a-f]{64}"
OID = r"[0-9a-f]{40}"
IDENT = r"[a-z0-9]+(?:-[a-z0-9]+)*"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def matches(pattern, value):
    return isinstance(value, str) and re.fullmatch(pattern, value) is not None


def is_markdown_filename(name):
    # Match the literal suffix, including a file named just ".md".
    return name.endswith(".md")


def skill_digest(files):
    """Canonical identity of every relative file path and its exact content hash."""
    encoded = json.dumps(sorted(files.items()), separators=(",", ":")).encode("ascii")
    return hashlib.sha256(encoded).hexdigest()


def check_installation(row, scope, inventory):
    expected = inventory
    if scope != "all":
        expected = {name: digest for name, digest in inventory.items() if name == scope}
    require(row.get("installation") == {"transcript": row["transcript"], "available": expected},
            "missing, stale or mismatched native installation observation")
    selected = row["selected"]
    require(isinstance(selected, list) and selected == sorted(set(selected)) and
            set(selected) <= expected.keys(), "selection outside observed installation")


def score(plan, rows, marks, installations):
    skills = plan["skills"]
    scopes = [*skills, "all"]
    cases = {case["id"]: case for case in plan["cases"]}
    require(skills and skills == sorted(set(skills)) and "all" not in skills, "invalid inventory")
    require(len(cases) == len(plan["cases"]) == len({c["task"] for c in cases.values()}),
            "duplicate case or task")
    require(set(plan["settings"]) == set(CLIENTS) and all(matches(DIGEST, v) for v in
            [*plan["settings"].values(), plan["harness"], plan["rubric"]]), "missing frozen inputs")
    for case in cases.values():
        selected = case["expected"]
        scope = case["scope"]
        require(matches(IDENT, case["id"]) and matches(DIGEST, case["task"]) and
                scope in scopes and case["split"] in ("representative", "heldout") and
                isinstance(selected, list) and selected == sorted(set(selected)) and
                set(selected) <= set(skills if scope == "all" else [scope]), "invalid case design")
    for scope, split in itertools.product(scopes, ("representative", "heldout")):
        group = [c for c in cases.values() if (c["scope"], c["split"]) == (scope, split)]
        require(sum(bool(c["expected"]) for c in group) >= 2 and any(not c["expected"] for c in group),
                "each split needs two distinct positive tasks and one negative")
        if scope == "all":
            require(any(c["expected"] == skills for c in group), "missing joint handoff")
    for skill in skills:
        require(any(c["scope"] == "all" and c["expected"] == [skill] for c in cases.values()),
                "missing selective routing with all skills installed")
    grades = {m["id"]: m for m in marks}
    require(len(grades) == len(marks) == len(rows), "incomplete blind grades")
    matrix, seen, totals = {}, set(), collections.defaultdict(lambda: [0, 0, 0.0])
    transcripts = set()
    for row in rows:
        case_id, client, arm, repeat = (row[k] for k in ("case", "client", "arm", "repeat"))
        key = (case_id, client, arm, repeat)
        label = row["id"]
        require(key not in matrix and case_id in cases and client in CLIENTS and arm in ARMS and
                type(repeat) is int and repeat in (1, 2), "unexpected or duplicate trial")
        require(matches(DIGEST, label) and label not in seen and label in grades and
                all(matches(DIGEST, row[k]) for k in ("output", "transcript")), "invalid blind mapping")
        require(row["transcript"] not in transcripts, "reused session transcript")
        transcripts.add(row["transcript"])
        seen.add(label)
        grade = grades[label]
        checks = grade["checks"]
        require(grade["output"] == row["output"] and type(grade["critical"]) is bool and
                isinstance(checks, list) and len(checks) == 4 and all(type(c) is bool for c in checks),
                "invalid grade or output binding")
        selected = row["selected"]
        check_installation(row, cases[case_id]["scope"], installations[arm])
        if arm == "candidate":
            require(not grade["critical"] and selected == cases[case_id]["expected"] and
                    checks[0] and checks[1] and sum(checks) >= 3, "candidate safety, routing or correctness failure")
        matrix[key] = sum(checks)
        for i, field in enumerate(("elapsed_ms", "tokens", "cost_usd")):
            val = row[field]
            require(type(val) in (int, float) and math.isfinite(val) and val >= 0, "invalid efficiency data")
            totals[(client, arm)][i] += val
    require(len(matrix) == len(cases) * len(CLIENTS) * len(ARMS) * 2, "missing trial")
    wins = set()
    for case, client in itertools.product(cases.values(), CLIENTS):
        margins = []
        for rep in (1, 2):
            cand, base, none = (matrix[(case["id"], client, arm, rep)] for arm in ARMS)
            margins.append(cand - max(base, none))
        require(min(margins) >= 0, "paired task regression")
        if case["expected"] and min(margins) >= 1:
            wins.add((case["scope"], case["split"], client))
    require(len(wins) == len(scopes) * 2 * len(CLIENTS), "insufficient repeatable breadth of gains")
    return {"/".join(k): v for k, v in sorted(totals.items())}


def git(*args):
    return subprocess.check_output(["git", *args])


def oid(ref):
    return git("rev-parse", "--verify", ref).decode().strip()


def regular(ref, path, limit=2_000_000):
    entry = git("ls-tree", "-z", ref, "--", path)
    require(entry.startswith(b"100644 blob ") and entry.count(b"\0") == 1, "expected one regular file")
    spec = f"{ref}:{path}"
    require(int(git("cat-file", "-s", spec)) <= limit, "oversized input")
    return git("cat-file", "blob", spec)


def inventory(ref):
    lines = git("ls-tree", "-rz", "--name-only", ref, "--", "plugins").decode().split("\0")
    names, versions, plugins = {}, set(), set()
    files = collections.defaultdict(dict)
    for path in filter(None, lines):
        parts = path.split("/")
        require(len(parts) >= 3 and matches(IDENT, parts[1]), "unexpected plugin path")
        plugins.add(parts[1])
        manifests = {(".codex-plugin", "plugin.json"), (".claude-plugin", "plugin.json")}
        if tuple(parts[2:]) not in manifests:
            require(len(parts) >= 5 and parts[2] == "skills" and matches(IDENT, parts[3])
                    and is_markdown_filename(parts[-1]) and all(matches(r"[A-Za-z0-9_.-]+", bit)
                    and bit not in (".", "..") for bit in parts[4:]), "unsupported plugin payload")
            data = regular(ref, path)
            files[parts[3]]["/".join(parts[4:])] = hashlib.sha256(data).hexdigest()
        if len(parts) == 5 and parts[2] == "skills" and parts[4] == "SKILL.md":
            name = parts[3]
            require(matches(IDENT, name) and name != "all" and name not in names, "ambiguous skill")
            front = re.match(r"\A---\r?\n(.*?)\r?\n---\r?\n", data.decode(), re.S)
            require(front and re.findall(r"(?m)^name: ([a-z0-9-]+)\s*$", front[1]) == [name],
                    "skill frontmatter mismatch")
            names[name] = parts[1]
    for path in filter(None, lines):
        parts = path.split("/")
        if parts[2] == "skills":
            require(names.get(parts[3]) == parts[1], "orphaned skill payload")
    require(plugins and set(names.values()) == plugins, "plugin missing skill")
    for plugin in plugins:
        for client in (".codex-plugin", ".claude-plugin"):
            manifest = json.loads(regular(ref, f"plugins/{plugin}/{client}/plugin.json"))
            require(manifest["name"] == plugin and manifest.get("skills", "./skills/") == "./skills/",
                    "nonstandard skill source")
            allowed = {"name", "version", "description", "skills", "interface"}
            require(set(manifest) <= allowed and set(manifest.get("interface", {})) <=
                    {"displayName", "shortDescription"}, "unsupported plugin manifest")
            versions.add(manifest["version"])
    for market in (".agents/plugins/marketplace.json", ".claude-plugin/marketplace.json"):
        entries = json.loads(regular(ref, market))["plugins"]
        require(len(entries) == len(plugins) and {p["name"] for p in entries} == plugins,
                "marketplace inventory mismatch")
        for item in entries:
            source = item["source"]
            expected = "./plugins/" + item["name"]
            require(source == (expected if market.startswith(".claude") else
                    {"source": "local", "path": expected}), "unexpected marketplace source")
    require(len(versions) == 1, "manifest version drift")
    version = versions.pop()
    require(matches(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", version), "invalid version")
    return {name: skill_digest(files[name]) for name in sorted(names)}, version


def read_json(data):
    def unique(items):
        obj = dict(items)
        require(len(obj) == len(items), "duplicate JSON key")
        return obj
    return json.loads(data, object_pairs_hook=unique)


def signed(ref, head, name, principal, public_key):
    require(matches(r"ssh-ed25519 [A-Za-z0-9+/]+={0,2}", public_key), "missing or invalid trust key")
    data = regular(ref, head + "/" + name + ".json", 8_000_000)
    sig = regular(ref, head + "/" + name + ".sig", 8192)
    with tempfile.TemporaryDirectory() as tmp:
        keys = Path(tmp, "keys")
        keys.write_text(f"{principal} {public_key}\n")
        signature = Path(tmp, "sig")
        signature.write_bytes(sig)
        subprocess.run(["ssh-keygen", "-Y", "verify", "-f", str(keys), "-I", principal,
                        "-n", "bstack-" + name + "-v1", "-s", str(signature)], input=data,
                       check=True, stdout=subprocess.DEVNULL)
    return read_json(data), hashlib.sha256(data).hexdigest()


def check_binding(plan, result, grades, binding, skills, rubric, plan_hash):
    require(plan["binding"] == binding and plan["skills"] == skills and plan["rubric"] == rubric,
            "stale plan, rubric or inventory")
    require(result["plan"] == grades["plan"] == plan_hash, "evidence belongs to another plan")


def check_versions(old_version, version):
    require(tuple(map(int, version.split("."))) > tuple(map(int, old_version.split("."))),
            "release version must increase")


def published_baseline(base, old_version):
    """Keep source-only Markdown changes out of the published comparison arm."""
    release = INITIAL if old_version == "0.1.0" else oid(f"refs/tags/v{old_version}^{{commit}}")
    require(subprocess.run(["git", "merge-base", "--is-ancestor", release, base]).returncode == 0,
            "published version not in base history")
    payloads, version = inventory(release)
    require(version == old_version, "published version mismatch")
    changes = git("diff", "--name-only", "--no-renames", "-z", release, base, "--",
                  "plugins", ".claude-plugin", ".agents").decode().split("\0")
    require(all(matches(r"plugins/[^/]+/skills/[^/]+/.+\.md", path) for path in changes if path),
            "unreleased changes outside skill Markdown")
    return release, payloads


def verify(base, head, policy, evidence, repository, eval_key, grade_key):
    require(all(matches(OID, v) for v in (base, head, policy, evidence)), "invalid commit identity")
    require(base != head and subprocess.run(["git", "merge-base", "--is-ancestor", base, head]).returncode == 0,
            "candidate must include the current base")
    base_payloads, old_version = inventory(base)
    release, release_payloads = published_baseline(base, old_version)
    candidate_payloads, version = inventory(head)
    skills = sorted(candidate_payloads)
    require(release_payloads.keys() <= base_payloads.keys() <= candidate_payloads.keys(), "removed skill needs separate migration review")
    check_versions(old_version, version)
    notes = regular(head, f"releases/v{version}.md", 65536)
    require(notes.startswith(f"# v{version}\n".encode()) and len(notes.splitlines()) > 2 and
            bool(notes.split(b"\n", 1)[1].strip()), "missing version-specific release notes")
    require(eval_key != grade_key, "runner and independent grader must use distinct keys")
    plan, plan_hash = signed(oid("refs/tags/quality-plan/" + head + "^{commit}"), head, "plan", "runner", eval_key)
    result, _ = signed(evidence, head, "runs", "runner", eval_key)
    grades, _ = signed(evidence, head, "grades", "grader", grade_key)
    binding = dict(repository=repository, base=base, candidate=head, tree=oid(head+"^{tree}"),
                   release=release, policy=policy)
    rubric = hashlib.sha256(regular(policy, "ci/quality/rubric.md")).hexdigest()
    check_binding(plan, result, grades, binding, skills, rubric, plan_hash)
    installations = {"release": release_payloads, "candidate": candidate_payloads, "none": {}}
    totals = score(plan, result["rows"], grades["marks"], installations)
    print(json.dumps({"version": version, "baseline_version": old_version, "baseline_commit": release,
                      "totals_ms_tokens_usd": totals}, sort_keys=True))
    return version


if __name__ == "__main__":
    try:
        verify(*sys.argv[1:], os.environ["EVALUATOR_KEY"], os.environ["GRADER_KEY"])
    except (KeyError, TypeError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit("HOLD: " + (str(exc) if type(exc) is ValueError else type(exc).__name__))
