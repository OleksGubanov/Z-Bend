import copy
import unittest

from research.d08_birth_pair_contract import (
    BASELINE_COMMIT, BASELINE_SOURCE_SHA256, BLENDER_BUILD, BLENDER_VERSION,
    PairContractError, build_pair_summary, validate_manifest,
)

MANIFEST = {
    "schema_version": 1,
    "baseline_commit": BASELINE_COMMIT,
    "baseline_source_sha256": BASELINE_SOURCE_SHA256,
    "fixture_id": "D08-BIRTH-PAIR-01",
    "probes": [
        {"profile": "slice", "stage": "boolean", "object": "SB", "modifier": "SB GN"},
        {"profile": "slice", "stage": "post_cleanup", "object": "SC", "modifier": "SC GN"},
        {"profile": "planar_support", "stage": "boolean", "object": "PB", "modifier": "PB GN"},
        {"profile": "planar_support", "stage": "post_cleanup", "object": "PC", "modifier": "PC GN"},
    ],
}
MANIFEST_SHA = "a" * 64
BLEND_SHA = "b" * 64
INPUT_SHA = "c" * 64


def report(probe):
    return {
        "schema_version": 1,
        "baseline_commit": BASELINE_COMMIT,
        "baseline_source_sha256": BASELINE_SOURCE_SHA256,
        "fixture_id": MANIFEST["fixture_id"],
        "fixture_manifest_sha256": MANIFEST_SHA,
        "blend_sha256": BLEND_SHA,
        "input_object_snapshot_sha256": INPUT_SHA,
        "runtime": {"version": BLENDER_VERSION, "build_hash": BLENDER_BUILD},
        "object": probe["object"],
        "modifier": probe["modifier"],
        "profile": probe["profile"],
        "stage": probe["stage"],
        "snapshot_file": f"{probe['profile']}__{probe['stage']}.snapshot.json",
        "snapshot_sha256": "d" * 64,
        "identity_scope": "snapshot-local-index",
        "cross_snapshot_edge_rebind_comparable": False,
        "counts": {"points": 12, "edges": 18, "faces": 8, "corners": 32},
        "birth_certificate": {
            "profile": probe["profile"],
            "identity_scope": "snapshot-local-index",
            "cross_snapshot_edge_rebind_comparable": False,
            "accepted": [{"point_key": 3}],
            "rejected": [{"point_key": 7}, {"point_key": 9}],
            "accepted_count": 1,
            "rejected_count": 2,
        },
    }


def valid_reports():
    return [report(p) for p in MANIFEST["probes"]]


class BirthPairContractTests(unittest.TestCase):
    def test_exact_manifest_is_accepted(self):
        result = validate_manifest(MANIFEST)
        self.assertEqual(len(result["probes"]), 4)
        self.assertEqual({(p["profile"], p["stage"]) for p in result["probes"]}, {
            ("slice", "boolean"), ("slice", "post_cleanup"),
            ("planar_support", "boolean"), ("planar_support", "post_cleanup"),
        })

    def test_valid_four_probe_pair_is_aggregate_only(self):
        result = build_pair_summary(
            MANIFEST, valid_reports(), manifest_sha256=MANIFEST_SHA,
            blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA,
        )
        self.assertEqual(result["probe_count"], 4)
        self.assertTrue(result["stage_deltas_are_aggregate_only"])
        self.assertEqual(result["cross_snapshot_edge_rebind"]["status"], "NOT_COMPARABLE")
        self.assertEqual(result["seam_policy"], "UNRESOLVED_OWNER_DECISION")
        self.assertEqual(result["stage_deltas"]["slice"]["accepted_candidate_count_delta"], 0)

    def test_missing_probe_rejected(self):
        bad = copy.deepcopy(MANIFEST)
        bad["probes"].pop()
        with self.assertRaises(PairContractError): validate_manifest(bad)

    def test_extra_probe_rejected(self):
        bad = copy.deepcopy(MANIFEST)
        bad["probes"].append(copy.deepcopy(bad["probes"][0]))
        with self.assertRaises(PairContractError): validate_manifest(bad)

    def test_duplicate_profile_stage_rejected(self):
        bad = copy.deepcopy(MANIFEST)
        bad["probes"][3]["profile"] = "slice"
        with self.assertRaises(PairContractError): validate_manifest(bad)

    def test_missing_stage_rejected(self):
        bad = copy.deepcopy(MANIFEST)
        bad["probes"][3]["stage"] = "boolean"
        with self.assertRaises(PairContractError): validate_manifest(bad)

    def test_duplicate_object_rejected(self):
        bad = copy.deepcopy(MANIFEST)
        bad["probes"][1]["object"] = bad["probes"][0]["object"]
        with self.assertRaises(PairContractError): validate_manifest(bad)

    def test_empty_object_rejected(self):
        bad = copy.deepcopy(MANIFEST)
        bad["probes"][0]["object"] = " "
        with self.assertRaises(PairContractError): validate_manifest(bad)

    def test_baseline_commit_must_be_exact(self):
        bad = copy.deepcopy(MANIFEST)
        bad["baseline_commit"] = "0" * 40
        with self.assertRaises(PairContractError): validate_manifest(bad)

    def test_source_hash_must_be_exact(self):
        bad = copy.deepcopy(MANIFEST)
        bad["baseline_source_sha256"] = "0" * 64
        with self.assertRaises(PairContractError): validate_manifest(bad)

    def test_invalid_manifest_hash_rejected(self):
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, valid_reports(), manifest_sha256="x",
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_report_count_must_be_four(self):
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, valid_reports()[:3], manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_duplicate_report_object_rejected(self):
        reports = valid_reports()
        reports[1]["object"] = reports[0]["object"]
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_report_modifier_must_match(self):
        reports = valid_reports()
        reports[0]["modifier"] = "wrong"
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_report_fixture_hash_must_match(self):
        reports = valid_reports()
        reports[0]["fixture_manifest_sha256"] = "f" * 64
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_report_blend_hash_must_match(self):
        reports = valid_reports()
        reports[0]["blend_sha256"] = "e" * 64
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_input_object_snapshot_hash_must_match(self):
        reports = valid_reports()
        reports[2]["input_object_snapshot_sha256"] = "f" * 64
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_wrong_blender_version_rejected(self):
        reports = valid_reports()
        reports[0]["runtime"]["version"] = "4.3.2"
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_wrong_blender_build_rejected(self):
        reports = valid_reports()
        reports[0]["runtime"]["build_hash"] = "not-the-pinned-build"
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_stable_identity_claim_rejected_for_010(self):
        reports = valid_reports()
        reports[0]["identity_scope"] = "stable-attributes"
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_cross_snapshot_claim_rejected_for_010(self):
        reports = valid_reports()
        reports[0]["cross_snapshot_edge_rebind_comparable"] = True
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_wrong_stage_rejected(self):
        reports = valid_reports()
        reports[0]["stage"] = "post_cleanup"
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_birth_certificate_profile_must_match(self):
        reports = valid_reports()
        reports[0]["birth_certificate"]["profile"] = "planar_support"
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_birth_certificate_identity_scope_must_match(self):
        reports = valid_reports()
        reports[0]["birth_certificate"]["identity_scope"] = "stable-attributes"
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_candidate_count_must_match_record_list(self):
        reports = valid_reports()
        reports[0]["birth_certificate"]["accepted_count"] = 2
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_negative_mesh_count_rejected(self):
        reports = valid_reports()
        reports[0]["counts"]["edges"] = -1
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_boolean_count_not_accepted_as_integer(self):
        reports = valid_reports()
        reports[0]["counts"]["points"] = True
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_snapshot_digest_must_be_sha256(self):
        reports = valid_reports()
        reports[0]["snapshot_sha256"] = "short"
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_fixture_id_must_match_manifest(self):
        reports = valid_reports()
        reports[0]["fixture_id"] = "other"
        # Every report must identify the same manifest fixture.
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_snapshot_file_must_be_local_and_named(self):
        reports = valid_reports()
        reports[0]["snapshot_file"] = "../outside.json"
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_snapshot_file_must_be_present(self):
        reports = valid_reports()
        del reports[0]["snapshot_file"]
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)


    def test_manifest_schema_version_rejects_boolean(self):
        for value in (True, False):
            with self.subTest(value=value):
                bad = copy.deepcopy(MANIFEST)
                bad["schema_version"] = value
                with self.assertRaises(PairContractError):
                    validate_manifest(bad)

    def test_manifest_schema_version_rejects_float(self):
        bad = copy.deepcopy(MANIFEST)
        bad["schema_version"] = 1.0
        with self.assertRaises(PairContractError):
            validate_manifest(bad)

    def test_report_schema_version_rejects_boolean(self):
        for value in (True, False):
            with self.subTest(value=value):
                reports = valid_reports()
                reports[0]["schema_version"] = value
                with self.assertRaises(PairContractError):
                    build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                                       blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)

    def test_report_schema_version_rejects_float(self):
        reports = valid_reports()
        reports[0]["schema_version"] = 1.0
        with self.assertRaises(PairContractError):
            build_pair_summary(MANIFEST, reports, manifest_sha256=MANIFEST_SHA,
                               blend_sha256=BLEND_SHA, input_object_snapshot_sha256=INPUT_SHA)


if __name__ == "__main__":
    unittest.main()
