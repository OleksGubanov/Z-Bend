import copy
import math
import unittest

from research.d08_birth_profile_bridge import build_birth_probe_report, resolve_profile
from research.d08_birth_snapshot_guard import (
    BirthSnapshotGuardError,
    build_guarded_birth_probe_report,
    certify_birth_snapshot,
    validate_birth_snapshot_contract,
    audit_probe_payload, audit_pair_folder, canonical_snapshot_digest,
)


class BirthSnapshotGuardTests(unittest.TestCase):
    def snapshot(self, stable_point=False, stable_edge=False):
        point_keys = (101, 202, 303) if stable_point else (0, 1, 2)
        edge_keys = (501, 502) if stable_edge else (0, 1)
        point_birth = (0, 77, 0)
        edge_birth = (77, 77)
        snap = {
            "schema_version": 1,
            "counts": {"points": 3, "edges": 2, "faces": 0, "corners": 0},
            "identity": {"point": stable_point, "edge": stable_edge, "face": False},
            "vertices": [
                {"index": i, "identity": point_keys[i], "identity_is_stable": stable_point,
                 "birth": point_birth[i], "co": [float(i), 0.0, 0.0], "normal": [0.0, 0.0, 1.0]}
                for i in range(3)
            ],
            "edges": [
                {"index": i, "identity": edge_keys[i], "identity_is_stable": stable_edge,
                 "birth": edge_birth[i], "vertices": [point_keys[i], point_keys[i + 1]],
                 "seam": False, "sharp": False}
                for i in range(2)
            ],
            "faces": [], "loops": [],
            "attributes": [
                {"name": "Z_Bend_SliceBirth", "domain": "POINT", "data_type": "INT", "values": list(point_birth)},
                {"name": "Z_Bend_EdgeBirth", "domain": "EDGE", "data_type": "INT", "values": list(edge_birth)},
                {"name": "Z_Bend_SliceBirthX", "domain": "POINT", "data_type": "FLOAT", "values": [0.0, 1.25, 2.5]},
            ],
        }
        snap["snapshot_sha256"] = canonical_snapshot_digest(snap)
        return snap

    def test_snapshot_local_contract_passes(self):
        result = validate_birth_snapshot_contract(self.snapshot(), "slice")
        self.assertEqual(result["identity_scope"], "snapshot-local-index")
        self.assertFalse(result["cross_snapshot_edge_rebind_comparable"])

    def test_stable_point_and_edge_attributes_are_reported(self):
        result = validate_birth_snapshot_contract(self.snapshot(True, True), "slice")
        self.assertEqual(result["identity_scope"], "stable-attributes")
        self.assertTrue(result["cross_snapshot_edge_rebind_comparable"])

    def test_edge_identity_alone_does_not_make_endpoint_rebind_comparable(self):
        result = validate_birth_snapshot_contract(self.snapshot(False, True), "slice")
        self.assertEqual(result["identity_scope"], "snapshot-local-index")
        self.assertFalse(result["cross_snapshot_edge_rebind_comparable"])

    def test_point_identity_alone_does_not_make_edge_rebind_comparable(self):
        result = validate_birth_snapshot_contract(self.snapshot(True, False), "slice")
        self.assertEqual(result["identity_scope"], "snapshot-local-index")
        self.assertFalse(result["cross_snapshot_edge_rebind_comparable"])

    def test_float_point_birth_value_is_rejected_before_int_coercion(self):
        snap = self.snapshot(); snap["attributes"][0]["values"][1] = 77.5
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_bool_point_birth_value_is_rejected(self):
        snap = self.snapshot(); snap["attributes"][0]["values"][1] = True
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_float_edge_birth_value_is_rejected_before_int_coercion(self):
        snap = self.snapshot(); snap["attributes"][1]["values"][0] = 77.25
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_bool_edge_birth_value_is_rejected(self):
        snap = self.snapshot(); snap["attributes"][1]["values"][0] = True
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_float_point_index_is_rejected(self):
        snap = self.snapshot(); snap["vertices"][1]["index"] = 1.0
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_bool_edge_index_is_rejected(self):
        snap = self.snapshot(); snap["edges"][1]["index"] = True
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_nonboolean_identity_metadata_is_rejected(self):
        snap = self.snapshot(); snap["identity"]["point"] = 0
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_per_record_identity_flag_must_match_metadata(self):
        snap = self.snapshot(); snap["vertices"][1]["identity_is_stable"] = True
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_missing_per_record_identity_flag_is_rejected(self):
        snap = self.snapshot(); del snap["edges"][0]["identity_is_stable"]
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_snapshot_local_point_identity_must_equal_index(self):
        snap = self.snapshot(); snap["vertices"][1]["identity"] = 9
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_snapshot_local_edge_identity_must_equal_index(self):
        snap = self.snapshot(); snap["edges"][1]["identity"] = 9
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_bool_edge_endpoint_is_rejected(self):
        snap = self.snapshot(); snap["edges"][0]["vertices"][0] = True
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_unknown_edge_endpoint_is_rejected(self):
        snap = self.snapshot(); snap["edges"][0]["vertices"][1] = 99
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_float_count_is_rejected(self):
        snap = self.snapshot(); snap["counts"]["points"] = 3.0
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_boolean_count_is_rejected(self):
        snap = self.snapshot(); snap["counts"]["edges"] = True
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_duplicate_attribute_names_are_rejected(self):
        snap = self.snapshot(); snap["attributes"].append(copy.deepcopy(snap["attributes"][0]))
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_nonfinite_station_is_rejected(self):
        snap = self.snapshot(); snap["attributes"][2]["values"][1] = math.nan
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_bool_station_is_rejected(self):
        snap = self.snapshot(); snap["attributes"][2]["values"][1] = True
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_birth_record_must_match_attribute(self):
        snap = self.snapshot(); snap["vertices"][1]["birth"] = 78
        with self.assertRaises(BirthSnapshotGuardError): validate_birth_snapshot_contract(snap, "slice")

    def test_guarded_candidate_keeps_exact_two_matching_edge_rule(self):
        result = certify_birth_snapshot(self.snapshot(), "slice")
        self.assertEqual(result["accepted_count"], 1)
        self.assertEqual(result["accepted"][0]["edge_keys"], [0, 1])

    def test_guarded_report_keeps_stage_and_snapshot_hash(self):
        report = build_guarded_birth_probe_report(self.snapshot(), "slice", "boolean")
        self.assertEqual(report["stage"], "boolean")
        self.assertEqual(report["snapshot_sha256"], self.snapshot()["snapshot_sha256"])

    def test_guarded_report_requires_valid_stage(self):
        with self.assertRaises(BirthSnapshotGuardError):
            build_guarded_birth_probe_report(self.snapshot(), "slice", "arbitrary")

    def test_guarded_report_rejects_bridge_disagreement(self):
        def bad_bridge(*_args):
            return {"schema_version": 1, "stage": "boolean"}
        with self.assertRaises(BirthSnapshotGuardError):
            build_guarded_birth_probe_report(self.snapshot(), "slice", "boolean", bridge_builder=bad_bridge)

    def test_guarded_report_accepts_matching_bridge(self):
        expected = build_guarded_birth_probe_report(self.snapshot(), "slice", "boolean")
        report = build_guarded_birth_probe_report(
            self.snapshot(), "slice", "boolean", bridge_builder=lambda *_args: expected
        )
        self.assertEqual(report, expected)

    def test_planar_support_schema_is_bound_exactly(self):
        snap = self.snapshot()
        snap["attributes"][0]["name"] = "Z_Bend_SupportBirth"
        snap["attributes"][1]["name"] = "Z_Bend_EdgeBirth"
        snap["attributes"][2]["name"] = "Z_Bend_SupportBirthStation"
        result = validate_birth_snapshot_contract(snap, "planar_support")
        self.assertEqual(result["profile"], "planar_support")

    def test_guarded_report_matches_frozen_bridge_exactly(self):
        for profile in ("slice", "planar_support"):
            snap = self.snapshot()
            if profile == "planar_support":
                snap["attributes"][0]["name"] = "Z_Bend_SupportBirth"
                snap["attributes"][2]["name"] = "Z_Bend_SupportBirthStation"
                snap["snapshot_sha256"] = canonical_snapshot_digest(snap)
            selected = resolve_profile(profile)
            for stage in ("boolean", "post_cleanup"):
                report = build_guarded_birth_probe_report(
                    snap, selected, stage, bridge_builder=build_birth_probe_report
                )
                self.assertEqual(report, build_birth_probe_report(snap, selected, stage))

    def test_cli_main_runs_four_probe_audit_with_frozen_bridge(self):
        import contextlib
        import io
        import json
        import tempfile
        from pathlib import Path
        from research.d08_birth_snapshot_guard import main

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "pair_summary.json").write_text("{}\n", encoding="utf-8")
            for profile in ("slice", "planar_support"):
                for stage in ("boolean", "post_cleanup"):
                    snap = self.snapshot()
                    if profile == "planar_support":
                        snap["attributes"][0]["name"] = "Z_Bend_SupportBirth"
                        snap["attributes"][2]["name"] = "Z_Bend_SupportBirthStation"
                        snap["snapshot_sha256"] = canonical_snapshot_digest(snap)
                    stem = f"{profile}__{stage}"
                    report = self._probe_report(snap, profile, stage)
                    (root / f"{stem}.snapshot.json").write_text(json.dumps(snap), encoding="utf-8")
                    (root / f"{stem}.report.json").write_text(json.dumps(report), encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main(["--out-dir", str(root)])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(output.getvalue())["probe_count"], 4)

    def test_guard_rejects_unknown_profile(self):
        with self.assertRaises(BirthSnapshotGuardError):
            validate_birth_snapshot_contract(self.snapshot(), "not-a-profile")

    def _probe_report(self, snapshot, profile, stage):
        report = build_guarded_birth_probe_report(snapshot, profile, stage)
        report["snapshot_file"] = f"{profile}__{stage}.snapshot.json"
        return report

    def test_saved_probe_payload_recomputes_snapshot_hash_and_birth_certificate(self):
        snap = self.snapshot()
        report = self._probe_report(snap, "slice", "boolean")
        result = audit_probe_payload(
            snap, report, "slice", "boolean", snapshot_name="slice__boolean.snapshot.json"
        )
        self.assertEqual(result["status"], "BIRTH_SNAPSHOT_AUDIT_PASS")
        self.assertEqual(result["accepted_candidates"], 1)

    def test_saved_probe_payload_rejects_report_certificate_tampering(self):
        snap = self.snapshot()
        report = self._probe_report(snap, "slice", "boolean")
        report["birth_certificate"]["accepted_count"] = 0
        with self.assertRaises(BirthSnapshotGuardError):
            audit_probe_payload(snap, report, "slice", "boolean")

    def test_saved_probe_payload_rejects_snapshot_content_tampering(self):
        snap = self.snapshot()
        report = self._probe_report(snap, "slice", "boolean")
        snap["vertices"][1]["co"][0] = 1.125
        with self.assertRaises(BirthSnapshotGuardError):
            audit_probe_payload(snap, report, "slice", "boolean")

    def test_saved_probe_payload_rejects_wrong_snapshot_filename(self):
        snap = self.snapshot()
        report = self._probe_report(snap, "slice", "boolean")
        with self.assertRaises(BirthSnapshotGuardError):
            audit_probe_payload(
                snap, report, "slice", "boolean", snapshot_name="other.snapshot.json"
            )

    def test_four_probe_folder_audits_all_profile_stage_pairs(self):
        import json
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "pair_summary.json").write_text("{}\n", encoding="utf-8")
            for profile in ("slice", "planar_support"):
                for stage in ("boolean", "post_cleanup"):
                    snap = self.snapshot()
                    if profile == "planar_support":
                        snap["attributes"][0]["name"] = "Z_Bend_SupportBirth"
                        snap["attributes"][2]["name"] = "Z_Bend_SupportBirthStation"
                        snap["snapshot_sha256"] = canonical_snapshot_digest(snap)
                    stem = f"{profile}__{stage}"
                    report = self._probe_report(snap, profile, stage)
                    (root / f"{stem}.snapshot.json").write_text(
                        json.dumps(snap, sort_keys=True, allow_nan=False), encoding="utf-8"
                    )
                    (root / f"{stem}.report.json").write_text(
                        json.dumps(report, sort_keys=True, allow_nan=False), encoding="utf-8"
                    )
            result = audit_pair_folder(root, bridge_builder=build_birth_probe_report)
            self.assertEqual(result["probe_count"], 4)
            self.assertEqual(result["status"], "ALL_FOUR_BIRTH_SNAPSHOT_AUDITS_PASS")

    def test_four_probe_folder_rejects_missing_snapshot(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "pair_summary.json").write_text("{}\n", encoding="utf-8")
            with self.assertRaises(BirthSnapshotGuardError):
                audit_pair_folder(root)

    def test_four_probe_folder_rejects_symlinked_summary(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "summary-target.json"
            target.write_text("{}\n", encoding="utf-8")
            (root / "pair_summary.json").symlink_to(target.name)
            with self.assertRaises(BirthSnapshotGuardError):
                audit_pair_folder(root)

    def test_four_probe_folder_rejects_nonstandard_json_summary(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "pair_summary.json").write_text('{"bad":NaN}\n', encoding="utf-8")
            with self.assertRaises(BirthSnapshotGuardError):
                audit_pair_folder(root)


if __name__ == "__main__":
    unittest.main()
