"""Bounded verification of the per-trial admission decision. No model calls."""
import hashlib
import itertools
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import gate
import observe_skills


def hashed(value):
    return hashlib.sha256(value.encode()).hexdigest()


class InstallationTests(unittest.TestCase):
    def test_complete_two_skill_decision_table(self):
        # b first appears in the candidate. The oracle lists the nine installation
        # contracts explicitly, without calling the production scope filter.
        a, b, old, wrong = map(hashed, ["current a", "current b", "previous a", "unpublished"])
        installations = {"candidate":{"a":a, "b":b}, "release":{"a":old}, "none":{}}
        contracts = {"candidate":({"a":a}, {"b":b}, {"a":a,"b":b}),
                     "release":({"a":old}, {}, {"a":old}), "none":({}, {}, {})}
        session, other = hashed("native session"), hashed("different native session")
        for arm, scopes in contracts.items():
            for scope, expected in zip(("a", "b", "all"), scopes):
                for av, bv in itertools.product([None, old, a, wrong], [None, old, b, wrong]):
                    available = {k:v for k,v in (("a", av), ("b", bv)) if v is not None}
                    for selected in ([], ["a"], ["b"], ["a","b"]):
                        for receipt_session in (None, session, other):
                            row = {"selected":selected, "transcript":session}
                            if receipt_session is not None:
                                row["installation"] = {"transcript":receipt_session, "available":available}
                            allowed = (receipt_session == session and available == expected
                                       and all(name in expected for name in selected))
                            try:
                                gate.check_installation(row, scope, installations[arm])
                                accepted = True
                            except ValueError:
                                accepted = False
                            self.assertEqual(accepted, allowed, (arm, scope, row))

    def test_native_snapshot_matches_git_until_reference_bytes_change(self):
        # Assemble real pure-Markdown skills from Git with independent filesystem
        # writes; an unchanged SKILL.md cannot mask an edited reference.
        expected, _ = gate.inventory("HEAD")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp, "skills")
            root.mkdir()
            reference = None
            for path in gate.git("ls-tree","-rz","--name-only","HEAD","--","plugins").decode().split("\0"):
                pieces = path.split("/")
                if len(pieces) < 5 or pieces[2] != "skills":
                    continue
                target = root.joinpath(*pieces[3:])
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(gate.git("show", "HEAD:"+path))
                if "references" in pieces[4:]:
                    reference = target
            transcript = Path(temp, "native-transcript")
            transcript.write_bytes(b"synthetic offline session")
            row = {"transcript":hashed("synthetic offline session"), "selected":[]}
            def check():
                row["installation"] = observe_skills.receipt([root], transcript)
                gate.check_installation(row, "all", expected)
            check()
            self.assertIsNotNone(reference)
            before = reference.read_bytes()
            reference.write_bytes(before + b"\nchanged\n")
            with self.assertRaises(ValueError):
                check()
            self.assertEqual(set(row["installation"]["available"]), set(expected))
            reference.write_bytes(before)
            check()

    def test_native_markdown_filename_boundary(self):
        with tempfile.TemporaryDirectory() as temp:
            skill = Path(temp, "demo")
            skill.mkdir()
            (skill / "SKILL.md").write_bytes(b"definition")
            (skill / ".md").write_bytes(b"reference")
            expected = gate.skill_digest({"SKILL.md": hashed("definition"), ".md": hashed("reference")})
            self.assertEqual(observe_skills.observe([Path(temp)]), {"demo": expected})
            (skill / "note.md.bak").touch()
            with self.assertRaises(ValueError):
                observe_skills.observe([Path(temp)])

    def test_discovery_and_receipt_fail_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp, "skills")
            root.mkdir()
            self.assertEqual(observe_skills.observe([root]), {})
            with self.assertRaises(ValueError):
                observe_skills.observe([])
            with self.assertRaises(FileNotFoundError):
                observe_skills.observe([root/"missing"])
            with patch.object(Path,"iterdir",side_effect=PermissionError):
                with self.assertRaises(PermissionError):
                    observe_skills.observe([root])
            skill = root/"demo"
            skill.mkdir()
            with self.assertRaises(ValueError):
                observe_skills.observe([root])
            definition = skill/"SKILL.md"
            definition.write_bytes(b"demo")
            with self.assertRaises(ValueError):
                observe_skills.observe([root, root])
            link = skill/"reference.md"
            link.symlink_to(definition)
            with self.assertRaises(ValueError):
                observe_skills.observe([root])
            link.unlink()
            os.mkfifo(link)
            with self.assertRaises(ValueError):
                observe_skills.observe([root])
            transcript = Path(temp,"empty")
            transcript.touch()
            with self.assertRaises(ValueError):
                observe_skills.receipt([root],transcript)
