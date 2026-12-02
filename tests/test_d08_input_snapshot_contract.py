from __future__ import annotations
import hashlib, json, tempfile, unittest
from pathlib import Path
from research.d08_input_snapshot_contract import (
    InputSnapshotError, canonical_digest, snapshot_file_bytes,
    validate_input_snapshot, validate_input_snapshot_file,
)

def make_snapshot():
    s = {
        "schema_version": 1,
        "counts": {"points": 3, "edges": 2, "faces": 0, "corners": 0},
        "identity": {"point": False, "edge": False, "face": False},
        "birth_attributes": {"point": False, "edge": False},
        "vertices": [
            {"index": 0, "identity": 0, "identity_is_stable": False, "birth": None, "co": [0.0,0.0,0.0], "normal": [0.0,0.0,1.0]},
            {"index": 1, "identity": 1, "identity_is_stable": False, "birth": None, "co": [1.0,0.0,0.0], "normal": [0.0,0.0,1.0]},
            {"index": 2, "identity": 2, "identity_is_stable": False, "birth": None, "co": [2.0,0.0,0.0], "normal": [0.0,0.0,1.0]},
        ],
        "edges": [
            {"index": 0, "identity": 0, "identity_is_stable": False, "vertices": [0,1], "birth": None, "seam": False, "sharp": False},
            {"index": 1, "identity": 1, "identity_is_stable": False, "vertices": [1,2], "birth": None, "seam": False, "sharp": False},
        ],
        "faces": [], "loops": [], "uv_layers": [], "materials": [],
        "attributes": [
            {"name":"authored_scalar","domain":"POINT","data_type":"FLOAT","values":[0.0,0.5,1.0]},
            {"name":"authored_flag","domain":"EDGE","data_type":"BOOLEAN","values":[True,False]},
        ],
        "unsupported_attributes": [],
        "matrix_world": [[1.0,0.0,0.0,0.0],[0.0,1.0,0.0,0.0],[0.0,0.0,1.0,0.0],[0.0,0.0,0.0,1.0]],
    }
    topology={"point_ids":[0,1,2],"edge_ids_endpoints":[(0,(0,1)),(1,(1,2))],"face_ids_loops":[],"loop_links":[]}
    geometry={"points":[(v["co"],v["normal"]) for v in s["vertices"]],"faces":[],"corners":[]}
    payload={"uv_layers":[],"materials":[],"attributes":s["attributes"]}
    s["topology_sha256"]=canonical_digest(topology)
    s["geometry_sha256"]=canonical_digest(geometry)
    s["payload_sha256"]=canonical_digest(payload)
    s["snapshot_sha256"]=canonical_digest(s)
    return s

class InputSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.snapshot=make_snapshot()
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"input_object.snapshot.json"
        self.path.write_bytes(snapshot_file_bytes(self.snapshot))
        self.file_sha=hashlib.sha256(self.path.read_bytes()).hexdigest()
    def tearDown(self): self.tmp.cleanup()
    def test_valid_snapshot_and_payload_counts(self):
        r=validate_input_snapshot(self.snapshot)
        self.assertEqual(r["counts"],{"points":3,"edges":2,"faces":0,"corners":0})
        self.assertEqual(r["attribute_count"],2)
        self.assertTrue(r["has_matrix_world"])
    def test_valid_file_recomputes_both_hashes(self):
        r=validate_input_snapshot_file(self.path,expected_file_sha256=self.file_sha,expected_snapshot_sha256=self.snapshot["snapshot_sha256"])
        self.assertEqual(r["file_sha256"],self.file_sha)
        self.assertEqual(r["snapshot_sha256"],self.snapshot["snapshot_sha256"])
    def test_file_tamper_rejected_by_raw_hash(self):
        self.path.write_bytes(self.path.read_bytes().replace(b"0.5",b"0.6"))
        with self.assertRaises(InputSnapshotError):
            validate_input_snapshot_file(self.path,expected_file_sha256=self.file_sha)
    def test_file_tamper_rejected_by_internal_digest(self):
        s=dict(self.snapshot); s["vertices"]=[dict(v) for v in self.snapshot["vertices"]]; s["vertices"][1]["co"]=[1.1,0.0,0.0]
        p=self.path; p.write_bytes(snapshot_file_bytes(s))
        with self.assertRaises(InputSnapshotError): validate_input_snapshot_file(p)
    def test_topology_hash_tamper_rejected(self):
        s=dict(self.snapshot); s["topology_sha256"]="0"*64
        with self.assertRaises(InputSnapshotError): validate_input_snapshot(s)
    def test_geometry_hash_tamper_rejected(self):
        s=dict(self.snapshot); s["geometry_sha256"]="0"*64
        with self.assertRaises(InputSnapshotError): validate_input_snapshot(s)
    def test_payload_hash_tamper_rejected(self):
        s=dict(self.snapshot); s["payload_sha256"]="0"*64
        with self.assertRaises(InputSnapshotError): validate_input_snapshot(s)
    def test_attribute_count_mismatch_rejected(self):
        s=json.loads(json.dumps(self.snapshot)); s["attributes"][0]["values"].pop()
        with self.assertRaises(InputSnapshotError): validate_input_snapshot(s)
    def test_unsupported_attribute_rejected(self):
        s=dict(self.snapshot); s["unsupported_attributes"]=["mystery"]
        with self.assertRaises(InputSnapshotError): validate_input_snapshot(s)
    def test_birth_claim_rejected_for_source(self):
        s=json.loads(json.dumps(self.snapshot)); s["birth_attributes"]["point"]=True
        with self.assertRaises(InputSnapshotError): validate_input_snapshot(s)
    def test_nonfinite_rejected(self):
        s=json.loads(json.dumps(self.snapshot)); s["vertices"][0]["co"][0]=float("nan")
        with self.assertRaises(InputSnapshotError): validate_input_snapshot(s)
    def test_symlink_rejected(self):
        link=Path(self.tmp.name)/"link.snapshot.json"; link.symlink_to(self.path)
        with self.assertRaises(InputSnapshotError): validate_input_snapshot_file(link)
    def test_expected_canonical_hash_mismatch_rejected(self):
        with self.assertRaises(InputSnapshotError):
            validate_input_snapshot_file(self.path,expected_snapshot_sha256="0"*64)
    def test_matrix_shape_rejected(self):
        s=dict(self.snapshot); s["matrix_world"]=[[1.0]]
        with self.assertRaises(InputSnapshotError): validate_input_snapshot(s)
    def test_missing_matrix_world_rejected(self):
        s=dict(self.snapshot); s.pop("matrix_world")
        with self.assertRaises(InputSnapshotError): validate_input_snapshot(s)

if __name__=="__main__": unittest.main()
