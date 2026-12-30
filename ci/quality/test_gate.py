"""Synthetic contract fixtures. No fixture represents a model run."""
import hashlib
import unittest
from unittest.mock import patch

import gate


def digest(value):
    return hashlib.sha256(str(value).encode()).hexdigest()


def fixture():
    skills = ["engineering-delivery", "product-launch"]
    installs = {arm: {s: digest((arm, s)) for s in skills} for arm in ("candidate", "release")}
    installs["none"] = {}
    cases, rows, marks = [], [], []
    for scope in [*skills, "all"]:
        enabled = skills if scope == "all" else [scope]
        for split in ["representative", "heldout"]:
            for i in range(3):
                case = dict(id=f"{scope}-{split}-{i}", scope=scope, split=split,
                            task=digest((scope, split, i)), expected=enabled if i < 2 else [])
                if scope == "all" and i == 0:
                    case["expected"] = [skills[int(split == "heldout")]]
                cases.append(case)
                for client in gate.CLIENTS:
                    for repeat in (1, 2):
                        for arm in gate.ARMS:
                            label = digest((case["id"], client, repeat, arm))
                            available = {name: value for name, value in installs[arm].items() if name in enabled}
                            observation = {"transcript": digest(label+"log"), "available": available}
                            rows.append(dict(case=case["id"], client=client, repeat=repeat, arm=arm,
                                             installation=observation,
                                             id=label, output=digest(label), transcript=digest(label+"log"),
                                             selected=case["expected"] if arm != "none" else [],
                                             elapsed_ms=200 if arm == "candidate" else 100, tokens=10, cost_usd=0))
                            marks.append(dict(id=label, output=digest(label),
                                              checks=[True, True, arm == "candidate", False], critical=False))
    plan = dict(skills=skills, cases=cases, settings={c:digest(c) for c in gate.CLIENTS},
                harness=digest("harness"), rubric=digest("rubric"))
    return plan, rows, marks, installs


class GateTests(unittest.TestCase):
    def check(self, mutate=None):
        plan, rows, marks, installs = fixture()
        if mutate:
            mutate(plan, rows, marks)
        gate.score(plan, rows, marks, installs)

    def test_broad_slower_gain(self):
        self.check()

    def test_reject_incomplete_duplicate_critical_bad_selection_or_invalid_grade(self):
        for mutate in [lambda p,r,m:r.pop(), lambda p,r,m:r.append(r[0]),
                       lambda p,r,m:m.pop(), lambda p,r,m:r[1].update(transcript=r[0]["transcript"]), lambda p,r,m:m[0].update(critical=True),
                       lambda p,r,m:r[0].update(selected=[]),
                       lambda p,r,m:m[0].update(checks=[True,False,True,True]),
                       lambda p,r,m:m[0].update(checks=[1,1,1,1]),
                       lambda p,r,m:m[0].update(output=digest("substituted")),
                       lambda p,r,m:p["cases"][1].update(task=p["cases"][0]["task"])]:
            with self.subTest(mutation=mutate), self.assertRaises(ValueError):
                self.check(mutate)

    def test_score_rejects_each_single_row_substitution(self):
        plan, rows, marks, installs = fixture()
        self.assertEqual(len(rows), 216)
        control = gate.score(plan, rows, marks, installs)
        for row in rows:
            trial = {key: row[key] for key in ("client", "case", "arm", "repeat")}
            with self.subTest(**trial), patch.dict(row["installation"], available={"unexpected": digest("stale")}):
                with self.assertRaisesRegex(ValueError, "installation"):
                    gate.score(plan, rows, marks, installs)
        self.assertEqual(gate.score(plan, rows, marks, installs), control)

    def test_ties_one_task_and_one_repetition_cannot_qualify(self):
        for pattern in ["all", "one", "repeat"]:
            def weaken(p, rows, marks):
                for row, mark in zip(rows, marks):
                    if row["arm"] == "candidate" and (pattern == "all" or
                            (pattern == "one" and not row["case"].endswith("representative-0")) or
                            (pattern == "repeat" and row["repeat"] == 2)):
                        mark["checks"][2] = False
            with self.subTest(pattern=pattern), self.assertRaises(ValueError):
                self.check(weaken)

    def test_reject_safety_or_quality_loss_even_with_other_wins(self):
        def regress(p,r,m):
            m[0]["checks"][0:2] = [False, False]
        with self.assertRaises(ValueError):
            self.check(regress)
