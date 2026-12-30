import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import gate


class EvidenceTests(unittest.TestCase):
    def test_signed_data_wrong_key_tampering_and_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            public = []
            for name in ["runner", "other"]:
                key = root / name
                subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)], check=True)
                public.append(" ".join(key.with_suffix(".pub").read_text().split()[:2]))
            data = root / "plan.json"
            data.write_bytes(b'{"trial":1}\n')
            subprocess.run(["ssh-keygen", "-Y", "sign", "-f", str(root/"runner"),
                            "-n", "bstack-plan-v1", str(data)], check=True, capture_output=True)
            files = {"head/plan.json":data.read_bytes(), "head/plan.sig":(root/"plan.json.sig").read_bytes()}
            with patch.object(gate, "regular", side_effect=lambda ref, path, limit: files[path]):
                def verify(key):
                    return gate.signed("ref","head","plan","runner",key)
                self.assertEqual(verify(public[0])[0], {"trial":1})
                with self.assertRaises(subprocess.CalledProcessError):
                    verify(public[1])
                files["head/plan.json"] += b" "
                with self.assertRaises(subprocess.CalledProcessError):
                    verify(public[0])
                del files["head/plan.sig"]
                with self.assertRaises(KeyError):
                    verify(public[0])

    def test_binding_rejects_replay_substitution_or_missing_field(self):
        binding = {k:k for k in ("repository","base","candidate","tree","release","policy")}
        plan = dict(binding=binding, skills=["one"], rubric="rubric")
        result = dict(plan="signed-plan")
        def check(p=plan, r=result):
            gate.check_binding(p, r, result, binding, ["one"], "rubric", "signed-plan")
        check()
        for field in binding:
            with self.subTest(field=field), self.assertRaises(ValueError):
                check(dict(plan,binding=dict(binding, **{field:"other"})))
        with self.assertRaises(ValueError):
            check(dict(plan,skills=[]))
        with self.assertRaises(ValueError):
            check(dict(plan,rubric="untrusted"))
        with self.assertRaises(ValueError):
            check(r=dict(plan="new-plan"))

    def test_inventory_and_increasing_versions(self):
        skills, version = gate.inventory("HEAD")
        self.assertTrue(skills)
        with self.assertRaises(ValueError):
            gate.check_versions(version, version)
        gate.check_versions("1.2.9","1.2.10")
        with self.assertRaises(ValueError):
            gate.check_versions("1.10.0","1.2.1")
        target = next(p for p in gate.git("ls-tree","-r","--name-only","HEAD","--","plugins").decode().splitlines()
                      if p.endswith("/.codex-plugin/plugin.json"))
        regular = gate.regular
        def inconsistent(ref,path,*args):
            data = regular(ref,path,*args)
            if path == target:
                payload = json.loads(data)
                payload["version"] = "1000.0.0"
                return json.dumps(payload).encode()
            return data
        with patch.object(gate, "regular", side_effect=inconsistent), self.assertRaises(ValueError):
            gate.inventory("HEAD")

    def test_json_duplicate(self):
        with self.assertRaises(ValueError):
            gate.read_json(b'{"arm":"none","arm":"candidate"}')
