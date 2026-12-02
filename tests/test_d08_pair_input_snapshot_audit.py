from __future__ import annotations
import hashlib, json, tempfile, unittest
from pathlib import Path
from research.d08_input_snapshot_contract import canonical_digest, snapshot_file_bytes
from research.d08_pair_input_snapshot_audit import PairInputAuditError, verify, verify_input_snapshot_binding

PROFILES=("slice","planar_support")
STAGES=("boolean","post_cleanup")

def make_snapshot():
    s={"schema_version":1,"counts":{"points":3,"edges":2,"faces":0,"corners":0},
       "identity":{"point":False,"edge":False,"face":False},"birth_attributes":{"point":False,"edge":False},
       "vertices":[{"index":i,"identity":i,"identity_is_stable":False,"birth":None,"co":[float(i),0.0,0.0],"normal":[0.0,0.0,1.0]} for i in range(3)],
       "edges":[{"index":i,"identity":i,"identity_is_stable":False,"vertices":[i,i+1],"birth":None,"seam":False,"sharp":False} for i in range(2)],
       "faces":[],"loops":[],"uv_layers":[],"materials":[],
       "attributes":[{"name":"user_value","domain":"POINT","data_type":"FLOAT","values":[0.0,0.5,1.0]}],
       "unsupported_attributes":[],"matrix_world":[[1.0,0.0,0.0,0.0],[0.0,1.0,0.0,0.0],[0.0,0.0,1.0,0.0],[0.0,0.0,0.0,1.0]]}
    topology={"point_ids":[0,1,2],"edge_ids_endpoints":[(0,(0,1)),(1,(1,2))],"face_ids_loops":[],"loop_links":[]}
    geometry={"points":[(v["co"],v["normal"]) for v in s["vertices"]],"faces":[],"corners":[]}
    payload={"uv_layers":s["uv_layers"],"materials":s["materials"],"attributes":s["attributes"]}
    s["topology_sha256"]=canonical_digest(topology); s["geometry_sha256"]=canonical_digest(geometry); s["payload_sha256"]=canonical_digest(payload)
    s["snapshot_sha256"]=canonical_digest(s)
    return s

class PairInputSnapshotAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
        self.snapshot=make_snapshot(); self.input_path=self.root/"input_object.snapshot.json"
        self.input_path.write_bytes(snapshot_file_bytes(self.snapshot))
        self.file_sha=hashlib.sha256(self.input_path.read_bytes()).hexdigest(); self.snapshot_sha=self.snapshot["snapshot_sha256"]
        self.summary={"input_object_snapshot_file":"input_object.snapshot.json","input_object_snapshot_file_sha256":self.file_sha,"input_object_snapshot_sha256":self.snapshot_sha}
        (self.root/"pair_summary.json").write_text(json.dumps(self.summary,sort_keys=True))
        for profile in PROFILES:
            for stage in STAGES:
                report={"profile":profile,"stage":stage,"input_object_snapshot_file":"input_object.snapshot.json","input_object_snapshot_file_sha256":self.file_sha,"input_object_snapshot_sha256":self.snapshot_sha}
                (self.root/f"{profile}__{stage}.report.json").write_text(json.dumps(report,sort_keys=True))
    def tearDown(self): self.tmp.cleanup()
    def verify(self): return verify_input_snapshot_binding(self.root)
    def test_valid_four_report_binding(self):
        result=self.verify(); self.assertEqual(result["reports_bound"],4); self.assertEqual(result["input_hash_scope"],"recomputed_from_saved_input_snapshot_file")
    def test_combined_verify_runs_pair_audit_after_input_binding(self):
        import sys, types
        stub=types.ModuleType("research.d08_pair_artifact_audit")
        stub.AuditError=type("AuditError",(ValueError,),{})
        stub.verify=lambda *args: {"input_object_snapshot_sha256":self.snapshot_sha,"status":"ARTIFACT_INTEGRITY_PASS"}
        previous=sys.modules.get("research.d08_pair_artifact_audit")
        sys.modules["research.d08_pair_artifact_audit"]=stub
        try:
            result=verify(self.root/"manifest.json",self.root,self.root/"source.py",self.root/"probe.blend")
        finally:
            if previous is None: sys.modules.pop("research.d08_pair_artifact_audit",None)
            else: sys.modules["research.d08_pair_artifact_audit"]=previous
        self.assertEqual(result["status"],"ARTIFACT_INTEGRITY_PASS")
        self.assertEqual(result["input_hash_scope"],"recomputed_from_saved_input_snapshot_file")
    def test_missing_input_snapshot_rejected(self):
        self.input_path.unlink()
        with self.assertRaises(PairInputAuditError): self.verify()
    def test_file_byte_tamper_rejected(self):
        self.input_path.write_bytes(self.input_path.read_bytes()+b" ")
        with self.assertRaises(PairInputAuditError): self.verify()
    def test_canonical_snapshot_tamper_rejected_after_file_hash_refresh(self):
        data=json.loads(self.input_path.read_text()); data["vertices"][1]["co"][0]=1.25
        raw=snapshot_file_bytes(data); self.input_path.write_bytes(raw); new_sha=hashlib.sha256(raw).hexdigest()
        self.summary["input_object_snapshot_file_sha256"]=new_sha; (self.root/"pair_summary.json").write_text(json.dumps(self.summary))
        for profile in PROFILES:
            for stage in STAGES:
                p=self.root/f"{profile}__{stage}.report.json"; d=json.loads(p.read_text()); d["input_object_snapshot_file_sha256"]=new_sha; p.write_text(json.dumps(d))
        with self.assertRaises(PairInputAuditError): self.verify()
    def test_summary_file_sha_mismatch_rejected(self):
        self.summary["input_object_snapshot_file_sha256"]="0"*64; (self.root/"pair_summary.json").write_text(json.dumps(self.summary))
        with self.assertRaises(PairInputAuditError): self.verify()
    def test_report_file_sha_mismatch_rejected(self):
        p=self.root/"slice__boolean.report.json"; d=json.loads(p.read_text()); d["input_object_snapshot_file_sha256"]="0"*64; p.write_text(json.dumps(d))
        with self.assertRaises(PairInputAuditError): self.verify()
    def test_report_canonical_sha_mismatch_rejected(self):
        p=self.root/"slice__boolean.report.json"; d=json.loads(p.read_text()); d["input_object_snapshot_sha256"]="0"*64; p.write_text(json.dumps(d))
        with self.assertRaises(PairInputAuditError): self.verify()
    def test_wrong_input_filename_rejected(self):
        self.summary["input_object_snapshot_file"]="other.json"; (self.root/"pair_summary.json").write_text(json.dumps(self.summary))
        with self.assertRaises(PairInputAuditError): self.verify()
    def test_missing_probe_report_rejected(self):
        (self.root/"planar_support__post_cleanup.report.json").unlink()
        with self.assertRaises(PairInputAuditError): self.verify()
    def test_symlink_input_snapshot_rejected(self):
        other=self.root/"other.snapshot.json"; other.write_bytes(self.input_path.read_bytes()); self.input_path.unlink(); self.input_path.symlink_to(other)
        with self.assertRaises(PairInputAuditError): self.verify()

if __name__=="__main__": unittest.main()
