"""Synthetic receipts exercise the source check. No model calls."""
import copy
import unittest

import routine
import gate


def fixture():
    rows = []
    versions = {"base": "1"*40, "candidate": "2"*40}
    inventories = {arm: {name: arm for name in routine.CASES["joint"]["route"]} for arm in versions}
    for client in gate.CLIENTS:
        for name, case in routine.CASES.items():
            for arm in versions:
                rows.append(dict(client=client, arm=arm, case=name, revision=versions[arm],
                                 inventory=inventories[arm], prompt=routine.digest(case["prompt"]),
                                 model="test", version="1", settings="3"*64, paid=False, attempt=1,
                                 transcript=routine.digest(str(len(rows))), selected=case["route"][:],
                                 answer="sample", tokens=50, seconds=1))
    return rows, versions, inventories


def grades(rows):
    return [dict(transcript=r["transcript"], output=routine.digest(r["answer"]),
                 checks=[True]*4, critical=False, ambiguous=False) for r in rows]


class Routine(unittest.TestCase):
    def test_matrix(self):
        rows, versions, inventories = fixture()
        self.assertEqual(routine.compare(rows, grades(rows), versions, inventories), 16)
        for mutate in (lambda a:a.pop(), lambda a:a.append(a[0]), lambda a:a[0].update(paid=True),
                       lambda a:a[0].update(model="drift"), lambda a:a[0].update(inventory={}),
                       lambda a:a[0].update(prompt="0"*64), lambda a:a[0].update(revision=versions["candidate"]),
                       lambda a:a[1].update(selected=[]), lambda a:a[-1].update(selected=["product-launch"]),
                       lambda a:a[1].update(transcript=a[0]["transcript"])):
            with self.subTest(mutate=mutate), self.assertRaises(ValueError):
                trial = copy.deepcopy(rows)
                mutate(trial)
                routine.compare(trial, grades(trial), versions, inventories)

    def test_cost_receipts_and_lost_anchor(self):
        rows, versions, inventories = fixture()
        for field, invalid in (("seconds", None), ("seconds", float("inf")), ("seconds", -1),
                               ("tokens", True), ("tokens", -1), ("tokens", 0.1)):
            bad = copy.deepcopy(rows)
            if invalid is None:
                del bad[0][field]
            else:
                bad[0][field] = invalid
            with self.subTest(field=field, invalid=invalid), self.assertRaises(ValueError):
                routine.compare(bad, grades(bad), versions, inventories)
        marks = grades(rows)
        marks[0]["checks"][-1] = False
        marks[1]["checks"][-1] = False
        self.assertEqual(routine.compare(rows, marks, versions, inventories), 16)
        marks[1]["checks"] = [False, True, True, True]
        with self.assertRaises(ValueError):
            routine.compare(rows, marks, versions, inventories)
        marks[0]["checks"] = marks[1]["checks"][:]
        with self.assertRaises(ValueError):
            routine.compare(rows, marks, versions, inventories)

    def test_grades_and_repeat(self):
        rows, versions, inventories = fixture()
        for change in (dict(critical=True), dict(checks=[True]*3+[False]), dict(ambiguous=True),
                       dict(checks=[1]*4), dict(output="0"*64)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                marks = grades(rows)
                marks[1].update(change)
                routine.compare(rows, marks, versions, inventories)
        rows += [dict(r, attempt=2, transcript=routine.digest("repeat"+r["arm"])) for r in rows[:2]]
        marks = grades(rows)
        with self.assertRaises(ValueError):
            routine.compare(rows, marks, versions, inventories)
        marks[1]["ambiguous"] = True
        self.assertEqual(routine.compare(rows, marks, versions, inventories), 18)
        marks[1]["critical"] = True
        with self.assertRaises(ValueError):
            routine.compare(rows, marks, versions, inventories)


class ReleaseBaseline(unittest.TestCase):
    def test_only_skill_markdown_may_differ_from_published_version(self):
        from unittest.mock import patch
        paths = b"plugins/engineering/skills/engineering-delivery/SKILL.md\0"
        with patch.object(gate, "inventory", return_value=({"skill": "published"}, "0.1.0")), \
             patch.object(gate, "git", return_value=paths) as git, \
             patch.object(gate.subprocess, "run") as run:
            run.return_value.returncode = 0
            self.assertEqual(gate.published_baseline("base", "0.1.0"), (gate.INITIAL, {"skill": "published"}))
            for bad in [b"plugins/engineering/.codex-plugin/plugin.json", b".agents/plugins/marketplace.json",
                        b"plugins/engineering/skills/engineering-delivery/runner.py"]:
                git.return_value = paths + bad + b"\0"
                with self.assertRaises(ValueError):
                    gate.published_baseline("base", "0.1.0")
            git.return_value = paths
            run.return_value.returncode = 1
            with self.assertRaises(ValueError):
                gate.published_baseline("base", "0.1.0")

    def test_tag_must_match_manifest_version(self):
        from unittest.mock import patch
        with patch.object(gate, "inventory", return_value=({}, "0.1.0")), \
             patch.object(gate, "oid", return_value="tagged"), patch.object(gate.subprocess, "run") as run:
            run.return_value.returncode = 0
            with self.assertRaises(ValueError):
                gate.published_baseline("base", "0.2.0")
