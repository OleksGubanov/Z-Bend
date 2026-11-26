"""Host-only tests of the gate; no Blender/GN tests and no Blender executed."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from subprocess import CompletedProcess, TimeoutExpired
from tools import run_blender_checks as g

DIGEST = "a"*64
VERSION = (5, 3, 0)


def report():
    return dict(schema=2, suite=g.SUITE, target=True, version=list(VERSION),
                build_hash="fixture-only", script_sha256=DIGEST,
                cases=[{"case": c, "status": "PASS"} for c in sorted(g.REQUIRED)])


class ReportGate(unittest.TestCase):
    def test_version(self):
        self.assertEqual(g.version_from_output("Blender 5.3.0\n"), VERSION)
        self.assertEqual(g.version_from_output("Blender 5.3.12\n"), (5,3,12))

    def test_reject_versions(self):
        for v in ("4.3.2", "5.2.9", "5.4.0", "6.0.0", "5.30.0"):
            with self.subTest(v=v), self.assertRaises(ValueError):
                g.version_from_output(f"Blender {v}\n")
        with self.assertRaises(ValueError):
            g.version_from_output("unavailable")

    def test_strict_valid_report(self):
        self.assertEqual(g.validate(report(), VERSION, DIGEST, 0), [])
        self.assertEqual(len(g.REQUIRED), 30)

    def test_missing_duplicate_and_extra(self):
        for cases in (lambda a:a[1:], lambda a:a+[a[0]], lambda a:a+[dict(case="fake",status="PASS")]):
            r=report();r["cases"]=cases(r["cases"])
            self.assertTrue(g.validate(r, VERSION, DIGEST, 0))

    def test_nonpass_status(self):
        for s in ("FAIL", "UNSUPPORTED", "SKIP", "INCOMPLETE", "UNKNOWN", None):
            r=report();r["cases"][0]["status"]=s
            self.assertTrue(g.validate(r, VERSION, DIGEST, 0))

    def test_wrong_build_schema_digest_or_cleanup(self):
        for k,v in (("target",False),("version",[4,3,2]),("schema",1),("suite","legacy"),("build_hash",""),("build_hash","Unknown"),("build_hash",123),("script_sha256","wrong"),("cleanup_errors",["error"])):
            r=report();r[k]=v
            self.assertTrue(g.validate(r, VERSION, DIGEST, 0), k)

    def test_wrong_exit_code(self):
        self.assertTrue(g.validate(report(),VERSION,DIGEST,17))

    def test_bad_report(self):
        for t in ("",g.MARKER+"{",g.MARKER+"[]",g.MARKER+'{"x":NaN}',g.MARKER+"{}\n"+g.MARKER+"{}"):
            with self.subTest(t=t), self.assertRaises(ValueError):
                g.parse_report(t)

    def test_malformed_cases(self):
        for c in (None,{},[1],[{}],[{"case":None}]):
            r=report();r["cases"]=c
            self.assertTrue(g.validate(r,VERSION,DIGEST,0))

    def test_wrong_version_never_runs_script(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(g.subprocess,"run") as run:
            run.return_value=CompletedProcess([],0,stdout="Blender 4.3.2\n")
            out=Path(tmp)
            (out/"native_report.json").write_text("stale")
            self.assertEqual(g.execute(Path("/fake/blender"),out),1)
            self.assertEqual(run.call_count,1)
            self.assertEqual(run.call_args.args[0][-1],"--version")
            self.assertFalse((out/"native_report.json").exists())
            self.assertFalse(json.loads((out/"gate.json").read_text())["manual_qa_ready"])

    def test_no_product_ready_even_if_all_isolated_pass(self):
        import hashlib
        r=report();r["script_sha256"]=hashlib.sha256(g.PROBE.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as tmp, patch.object(g.subprocess,"run") as run:
            run.side_effect=[CompletedProcess([],0,stdout="Blender 5.3.0\n"),
                             CompletedProcess([],0,stdout=g.MARKER+json.dumps(r))]
            self.assertEqual(g.execute(Path("/fake/blender"),Path(tmp)),1)
            cmd=run.call_args.args[0]
            self.assertIn("--python-exit-code",cmd)
            gate=json.loads((Path(tmp)/"gate.json").read_text())
            self.assertTrue(gate["diagnostics_passed"])
            self.assertFalse(gate["manual_qa_ready"])

    def test_timeout_blocks_and_preserves_log(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(g.subprocess,"run") as run:
            run.side_effect=[CompletedProcess([],0,stdout="Blender 5.3.0\n"),
                             TimeoutExpired("fake",1,output=b"partial log")]
            self.assertEqual(g.execute(Path("/fake/blender"),Path(tmp)),1)
            self.assertEqual((Path(tmp)/"blender.log").read_text(),"partial log")
            self.assertFalse(json.loads((Path(tmp)/"gate.json").read_text())["diagnostics_passed"])

if __name__=="__main__":
    unittest.main()
