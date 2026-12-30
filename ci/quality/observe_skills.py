"""Measure immutable skill discovery roots exported by a trusted native evaluator."""
import argparse
import hashlib
import json
from pathlib import Path
import stat

import gate


def measure_files(directory, prefix, files):
    # iterdir and lstat propagate enumeration errors. Never silently omit a file.
    for entry in directory.iterdir():
        mode = entry.lstat().st_mode
        name = prefix + entry.name
        if stat.S_ISDIR(mode):
            measure_files(entry, name + "/", files)
        else:
            gate.require(stat.S_ISREG(mode) and gate.is_markdown_filename(entry.name), "unsupported native skill file")
            with entry.open("rb") as handle:
                data = handle.read(2_000_001)
            gate.require(len(data) <= 2_000_000, "oversized native skill file")
            files[name] = hashlib.sha256(data).hexdigest()


def receipt(roots, transcript):
    gate.require(stat.S_ISREG(transcript.lstat().st_mode), "expected a regular native transcript")
    digest = hashlib.sha256()
    with transcript.open("rb") as source:
        block = source.read(65536)
        gate.require(block, "empty native transcript")
        while block:
            digest.update(block)
            block = source.read(65536)
    return {"transcript": digest.hexdigest(), "available": observe(roots)}


def observe(roots):
    gate.require(roots, "missing native discovery roots")
    available = {}
    for root in roots:
        gate.require(stat.S_ISDIR(root.lstat().st_mode), "invalid native discovery root")
        for entry in root.iterdir():
            name = entry.name
            gate.require(stat.S_ISDIR(entry.lstat().st_mode) and gate.matches(gate.IDENT, name)
                         and name not in available, "unsupported or ambiguous native skill directory")
            files = {}
            measure_files(entry, "", files)
            gate.require("SKILL.md" in files, "missing native skill definition")
            available[name] = gate.skill_digest(files)
    return available


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots", metavar="NATIVE_SKILLS_DIRECTORY", nargs="+", type=Path)
    parser.add_argument("--transcript", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(receipt(args.roots, args.transcript), sort_keys=True))
