import copy
import json
import unittest
from pathlib import Path
from tools.validate_d08_gate_matrix import validate

MATRIX = json.loads((Path(__file__).resolve().parents[1] / "research" / "d08_gate_matrix.json").read_text(encoding="utf-8"))

class GateMatrixTests(unittest.TestCase):
    def test_01_matrix_consistent(self):
        self.assertEqual(validate(MATRIX), [])
    def test_02_reject_main_drift(self):
        d = copy.deepcopy(MATRIX); d["baseline"]["main_expected_commit"] = "0" * 40
        self.assertTrue(any("baseline/main" in e for e in validate(d)))
    def test_03_reject_host_as_native_pass(self):
        d = copy.deepcopy(MATRIX); d["native_gates"]["float_boolean_partition"] = "PASS"
        self.assertTrue(any("float_boolean_partition" in e for e in validate(d)))
    def test_04_reject_test13_as_pass(self):
        d = copy.deepcopy(MATRIX); d["historical_geometry"]["test13_non_strict"] = "11 PASS"
        self.assertTrue(any("TEST13" in e for e in validate(d)))
    def test_05_reject_full_modifier_claim(self):
        d = copy.deepcopy(MATRIX); d["host_only_evidence"][0]["benchmark_scope"] = "full modifier timing"
        self.assertTrue(any("overclaims native timing" in e for e in validate(d)))
    def test_06_keep_seam_policy_open(self):
        d = copy.deepcopy(MATRIX); d["open_owner_decision"]["status"] = "CLOSED"
        self.assertTrue(any("seam policy" in e for e in validate(d)))
    def test_07_keep_actions_disabled(self):
        d = copy.deepcopy(MATRIX); d["prohibitions"]["no_actions"] = False
        self.assertTrue(any("no_actions" in e for e in validate(d)))

if __name__ == "__main__":
    unittest.main()
