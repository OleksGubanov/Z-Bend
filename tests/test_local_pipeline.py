"""Host-only tests for the local gate. Blender is never started here."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
import run_local_pipeline as p
import prepare_local_draft as draft

class LocalPipelineTests(unittest.TestCase):
    def test_pinned_version(self):
        p.verify_version("Blender 5.3.0\n\tbuild hash: "+p.BUILD+"\n")
        for v in ("Blender 4.3.2\n build hash: "+p.BUILD,"Blender 5.3.1\n build hash: "+p.BUILD,"Blender 5.3.0\n build hash: eeeeee","Blender 5.3.0"):
            with self.assertRaises(ValueError):p.verify_version(v)
    def test_stale_folder_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileExistsError):p.run(SimpleNamespace(out=d,mode="host"))
    def test_missing_runtime_blocks_native(self):
        with tempfile.TemporaryDirectory() as d:
            args=SimpleNamespace(out=Path(d)/"new",mode="smoke",blender=None)
            with patch.object(p,"run_process") as command:
                self.assertEqual(p.run(args),1)
                self.assertEqual(command.call_count,1)
                r=p.load_json(args.out/"pipeline.json")
                self.assertFalse(r["manual_qa_ready"]);self.assertEqual(r["steps"][-1]["name"],"runtime")
    def test_host_cannot_prepare_draft(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);p.write_json(folder/"pipeline.json",{"mode":"host","manual_qa_ready":True,"steps":[]})
            with self.assertRaises(ValueError):draft.verify_evidence(folder)
    def test_headless_cannot_prepare_draft(self):
        self.assertNotIn("layout",p.HEADLESS_STEPS)
        self.assertNotIn("layout_narrow",p.HEADLESS_STEPS)
        self.assertTrue(all(x in p.HEADLESS_STEPS for x in p.PERF))
        self.assertEqual(set(p.FULL_STEPS)-set(p.HEADLESS_STEPS),{"layout","layout_narrow"})
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);p.write_json(folder/"pipeline.json",{"mode":"headless","manual_qa_ready":True,"headless_native_pass":True,"steps":[]})
            with self.assertRaises(ValueError):draft.verify_evidence(folder)
    def test_geometry_cannot_prepare_draft(self):
        self.assertEqual(set(p.HEADLESS_STEPS)-set(p.GEOMETRY_STEPS),set(p.PERF))
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d);p.write_json(folder/"pipeline.json",{"mode":"geometry","manual_qa_ready":True,"geometry_native_pass":True,"steps":[]})
            with self.assertRaises(ValueError):draft.verify_evidence(folder)
    def test_parallel_headless_orders_evidence_and_blocks_packaging(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);blender=root/"blender";blender.touch()
            args=SimpleNamespace(out=root/"evidence",mode="headless",blender=blender,pre5=None,test17=None,threads=2,jobs=3,timeout=30,xvfb=False)
            def process(command,log,timeout,env=None):
                if "--version" in command:log.write_text("Blender 5.3.0\n build hash: "+p.BUILD+"\n")
                else:
                    self.assertNotIn("--window-geometry",command)
                    log.write_text("mock")
            with patch.object(p,"run_process",side_effect=process),patch.object(p,"reference",side_effect=lambda key,supplied,out:out/(key+".py")),patch.object(p,"verify_report",return_value=1),patch.object(p,"digest",return_value="mock"),patch.object(p,"inputs_manifest",return_value={"z_bend.py":"mock"}):
                self.assertEqual(p.run(args),0)
                report=p.load_json(args.out/"pipeline.json")
                self.assertEqual(tuple(x["name"] for x in report["steps"]),p.HEADLESS_STEPS)
                self.assertTrue(report["headless_native_pass"])
                self.assertFalse(report["manual_qa_ready"])
                with self.assertRaises(ValueError):draft.verify_evidence(args.out)
    def test_native_report_rejects_missing_or_bad_cases(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"report.json"
            data={"version":[5,3,0],"build_hash":p.BUILD,"source_sha256":"abc",
                  "cases":[{"case":str(i),"status":"PASS"} for i in range(8)]}
            p.write_json(path,data);self.assertEqual(p.verify_report("island_isolation",path,"abc"),8)
            for bad in (data["cases"][:-1],[*data["cases"][:-1],{"case":"7","status":"FAIL"}],[*data["cases"][:-1],data["cases"][0]]):
                p.write_json(path,{**data,"cases":bad})
                with self.assertRaises(ValueError):p.verify_report("island_isolation",path,"abc")
    def test_wrong_reference_never_copied(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);ref=root/"wrong.py";ref.write_text("wrong")
            with self.assertRaises(ValueError):p.reference("test17",ref,root)
            self.assertFalse((root/"test17.py").exists())

if __name__=="__main__":unittest.main()
