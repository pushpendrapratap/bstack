"""Run the release entry point against a local API double and an isolated PATH."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


PUBLISH = Path(__file__).with_name("publish.sh").resolve()
GH = """#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
p=Path(os.environ["STATE"])
s=json.loads(p.read_text())
args=sys.argv[1:]
api=next(x for x in args if x.startswith("repos/"))
route=api.split("/",3)[3]
if route.startswith("commits/"):
    print(json.dumps([[{"context":"bstack/independent-quality","state":"success","description":"Verified evidence "+"4"*40,"creator":{"id":s["bot"]}}]]))
elif route=="git/ref/heads/main":
    print(s["main"])
elif route.startswith("git/matching-refs"):
    print(json.dumps([{"ref":"refs/tags/v1.2.3"}] if s["tag"] else []))
elif route.startswith("git/ref/tags/"):
    print("commit "+s["tag"])
elif route=="git/refs":
    assert s["tag"] is None
    s["tag"]=next(a[4:] for a in args if a.startswith("sha="))
    s["writes"]+=1
elif route.startswith("releases?"):
    print(json.dumps([[s["release"]] if s["release"] else []]))
elif route=="releases":
    assert s["release"] is None
    notes=Path(next(a[6:] for a in args if a.startswith("body=@"))).read_text()
    s["release"]={"tag_name":"v1.2.3","name":"v1.2.3","draft":False,"prerelease":False,"body":notes}
    s["writes"]+=1
else:
    raise SystemExit(1)
p.write_text(json.dumps(s))
"""


class ReleaseTests(unittest.TestCase):
    def test_reconcile_and_reject(self):
        main = "1"*40
        cases = [
            ("fresh",None,None,13,main,True,2),
            ("tag-only",main,None,13,main,True,1),
            ("wrong tag","2"*40,None,13,main,False,0),
            ("changed evidence",None,None,13,main,False,0),
            ("wrong issuer",None,None,14,main,False,0),
            ("main advanced",None,None,13,"2"*40,False,0),
            ("changed notes",main,{"name":"v1.2.3","tag_name":"v1.2.3","draft":False,
                                   "prerelease":False,"body":"wrong"},13,main,False,0),
        ]
        for name, tag, release, bot, latest, ok, writes in cases:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                for tool, body in [("gh", GH),("git","#!/bin/sh\nprintf 'release notes\\n'\n")]:
                    exe = root/tool
                    exe.write_text(body)
                    exe.chmod(0o700)
                state = root/"state"
                state.write_text(json.dumps(dict(main=latest,tag=tag,release=release,bot=bot,writes=0)))
                env = dict(PATH=tmp+os.pathsep+os.defpath,STATE=str(state),EXPECTED_MAIN=main,
                           EVIDENCE_TREE=("5" if name=="changed evidence" else "4")*40,HEAD_SHA="3"*40,VERSION="1.2.3",STATUS_BOT_ID="13",GITHUB_REPOSITORY="test/kit")
                env["PATH"] = tmp + os.pathsep + os.environ["PATH"]
                def run():
                    return subprocess.run(["bash",str(PUBLISH)],env=env,capture_output=True).returncode
                self.assertEqual(run()==0,ok)
                if ok:
                    self.assertEqual(run(),0)
                self.assertEqual(json.loads(state.read_text())["writes"],writes)
