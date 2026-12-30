"""Prepare input for one Skill-Up v1 trial. Does not start a model or read credentials."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
from urllib.parse import urlsplit

import gate


def load_frozen(path, digest):
    data = Path(path).read_bytes()
    gate.require(hashlib.sha256(data).hexdigest() == digest, "private input differs from frozen plan")
    return gate.read_json(data)


def prepare(plan, case_id, client, arm, bundle_path, settings_path, output):
    case = next(c for c in plan["cases"] if c["id"] == case_id)
    bundle = load_frozen(bundle_path, case["task"])
    settings = load_frozen(settings_path, plan["settings"][client])
    # Read only a prompt and approved frozen model/environment fields. Grading
    # anchors, credentials, harness overrides and candidate scripts have no path
    # into this config. Provision the credential-free inference broker externally.
    image = settings["image"]
    gate.require(gate.matches(r"[a-zA-Z0-9./:_-]+@sha256:[a-f0-9]{64}", image), "pin sandbox image")
    engine = {"name": {"codex":"codex", "claude-code":"claude_code"}[client],
              "model": {"name": settings["model"], "base_url":settings["broker"]}}
    gate.require(gate.matches(r"https://[a-zA-Z0-9.-]+(?::[0-9]+)?(?:/[a-zA-Z0-9/_-]*)?", settings["broker"]),
                 "invalid broker endpoint")
    gate.require(isinstance(bundle["prompt"], str) and len(bundle["anchors"]) == 4 and bundle["critical"],
                 "incomplete case bundle")
    paths = []
    output = Path(output)
    gate.require(not output.exists() and output.parent.is_dir(), "use a fresh private output path")
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        root = Path(tmp) / "trial"
        (root / "evals/cases").mkdir(parents=True)
        if arm != "none":
            ref = plan["binding"]["candidate" if arm == "candidate" else "release"]
            gate.require(gate.matches(gate.OID, ref), "invalid source commit")
            skills, _ = gate.inventory(ref)
            enabled = skills if case["scope"] == "all" else [case["scope"]]
            for path in gate.git("ls-tree","-rz","--name-only",ref,"--","plugins").decode().split("\0"):
                bits = path.split("/")
                if len(bits) >= 5 and bits[2] == "skills" and bits[3] in enabled:
                    target = root.joinpath(*bits[2:])
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(gate.regular(ref,path))
                    if bits[4:] == ["SKILL.md"]:
                        paths.append({"source":"local_path","path":"skills/"+bits[3]})
        config = {"schema_version":"v1", "environment":{"type":"opensandbox","image":image,
                  "network_policy":"allow_declared","allowed_egress":[urlsplit(settings["broker"]).hostname]},
                  "engine":engine, "skills":paths, "cases":{"files":["evals/cases/task.yaml"],
                  "parallelism":1, "retry_policy":{"max_retries":0},
                  "defaults":{"max_turns":settings["max_turns"],"timeout_seconds":settings["timeout_seconds"]}},
                  "benchmark":{"enabled":False}}
        case_data = {"id":"task","input":{"prompt":bundle["prompt"]},"expect":{"exit_code":0}}
        (root/"evals/cases/task.yaml").write_text(json.dumps(case_data))
        (root/"evals/eval.yaml").write_text(json.dumps(config))
        root.rename(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("plan","case","client","arm","case_bundle","settings","output"):
        options = {"client":gate.CLIENTS,"arm":gate.ARMS}
        parser.add_argument(argument, choices=options.get(argument))
    args = parser.parse_args()
    prepare(gate.read_json(Path(args.plan).read_bytes()), args.case, args.client, args.arm,
            args.case_bundle, args.settings, args.output)
