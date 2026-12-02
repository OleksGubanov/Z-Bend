import unittest

from research.d08_birth_profile_bridge import (
    BirthProfileError, resolve_profile, witness_config_kwargs,
    validate_birth_profile_snapshot, certify_profile_births,
    build_birth_probe_report, capture_birth_probe,
)


class BirthProfileBridgeTests(unittest.TestCase):
    def snapshot(self, profile="slice", point_birth=(0, 77, 0), edge_birth=(77, 77),
                 edges=((0, 1), (1, 2)), stable=False, station=(0.0, 1.25, 2.5)):
        p = resolve_profile(profile)
        point_keys = (101, 202, 303) if stable else (0, 1, 2)
        edge_keys = tuple(501 + i for i in range(len(edges))) if stable else tuple(range(len(edges)))
        points = [
            {"index": i, "identity": point_keys[i], "birth": int(point_birth[i]), "co": [float(i), 0.0, 0.0]}
            for i in range(3)
        ]
        edge_records = [
            {"index": i, "identity": edge_keys[i], "birth": int(edge_birth[i]),
             "vertices": [point_keys[pair[0]], point_keys[pair[1]]]}
            for i, pair in enumerate(edges)
        ]
        attrs = [
            {"name": p.point_birth_attribute, "domain": "POINT", "data_type": "INT", "values": list(point_birth)},
            {"name": p.edge_birth_attribute, "domain": "EDGE", "data_type": "INT", "values": list(edge_birth)},
            {"name": p.station_attribute, "domain": "POINT", "data_type": "FLOAT", "values": list(station)},
        ]
        return {
            "schema_version": 1,
            "counts": {"points": len(points), "edges": len(edge_records), "faces": 0, "corners": 0},
            "identity": {"point": stable, "edge": stable, "face": False},
            "vertices": points, "edges": edge_records, "faces": [], "loops": [],
            "attributes": attrs, "snapshot_sha256": "a" * 64,
        }

    def test_profiles_resolve_exact_frozen_names(self):
        self.assertEqual(resolve_profile("slice").point_birth_attribute, "Z_Bend_SliceBirth")
        self.assertEqual(resolve_profile("slice").edge_birth_attribute, "Z_Bend_EdgeBirth")
        self.assertEqual(resolve_profile("slice").station_attribute, "Z_Bend_SliceBirthX")
        self.assertEqual(resolve_profile("planar_support").point_birth_attribute, "Z_Bend_SupportBirth")
        self.assertEqual(resolve_profile("planar_support").edge_birth_attribute, "Z_Bend_EdgeBirth")
        self.assertEqual(resolve_profile("planar_support").station_attribute, "Z_Bend_SupportBirthStation")

    def test_unknown_profile_rejected(self):
        with self.assertRaises(BirthProfileError): resolve_profile("support-ish")

    def test_config_uses_birth_fields_without_fabricated_ids(self):
        cfg = witness_config_kwargs("slice")
        self.assertIsNone(cfg["point_identity_attribute"])
        self.assertIsNone(cfg["edge_identity_attribute"])
        self.assertEqual(cfg["point_birth_attribute"], "Z_Bend_SliceBirth")
        self.assertEqual(cfg["edge_birth_attribute"], "Z_Bend_EdgeBirth")
        self.assertTrue(cfg["strict_all_attributes"])
        self.assertTrue(cfg["strict_normals"])

    def test_slice_candidate_certifies_with_snapshot_local_indices(self):
        result = certify_profile_births(self.snapshot(), "slice")
        self.assertEqual(result["accepted_count"], 1)
        self.assertEqual(result["accepted"][0]["point_key"], 1)
        self.assertEqual(result["accepted"][0]["edge_keys"], [0, 1])
        self.assertEqual(result["accepted"][0]["station"], 1.25)
        self.assertEqual(result["identity_scope"], "snapshot-local-index")
        self.assertFalse(result["cross_snapshot_edge_rebind_comparable"])

    def test_planar_support_profile_certifies(self):
        result = certify_profile_births(self.snapshot("planar_support"), "planar_support")
        self.assertEqual(result["accepted_count"], 1)
        self.assertEqual(result["profile"], "planar_support")

    def test_stable_identity_is_reported_without_changing_predicate(self):
        result = certify_profile_births(self.snapshot(stable=True), "slice")
        self.assertEqual(result["identity_scope"], "stable-attributes")
        self.assertTrue(result["cross_snapshot_edge_rebind_comparable"])
        self.assertEqual(result["accepted_count"], 1)

    def test_edge_birth_mismatch_rejected(self):
        result = certify_profile_births(self.snapshot(edge_birth=(77, 78)), "slice")
        self.assertEqual(result["accepted_count"], 0)
        self.assertEqual(result["rejected"][0]["rejection"], "edge_birth_mismatch")

    def test_three_incident_edges_rejected_without_global_policy(self):
        result = certify_profile_births(
            self.snapshot(edge_birth=(77, 77, 77), edges=((0, 1), (1, 2), (1, 0))), "slice"
        )
        self.assertEqual(result["accepted_count"], 0)
        self.assertEqual(result["rejected"][0]["rejection"], "incident_edge_count")

    def test_zero_and_negative_births_are_not_candidates(self):
        snap = self.snapshot(point_birth=(0, 0, -1))
        result = certify_profile_births(snap, "slice")
        self.assertEqual(result["accepted_count"], 0)
        self.assertEqual(result["rejected_count"], 0)

    def test_loose_edge_does_not_create_candidate(self):
        snap = self.snapshot(point_birth=(0, 77, 0), edge_birth=(77,), edges=((0, 1),))
        result = certify_profile_births(snap, "slice")
        self.assertEqual(result["accepted_count"], 0)
        self.assertEqual(result["rejected"][0]["rejection"], "incident_edge_count")

    def test_isolated_positive_birth_rejected(self):
        snap = self.snapshot(point_birth=(0, 77, 0), edge_birth=(), edges=())
        result = certify_profile_births(snap, "slice")
        self.assertEqual(result["rejected"][0]["rejection"], "incident_edge_count")

    def test_missing_station_fails_closed(self):
        snap = self.snapshot()
        snap["attributes"] = [a for a in snap["attributes"] if a["name"] != "Z_Bend_SliceBirthX"]
        with self.assertRaises(BirthProfileError): validate_birth_profile_snapshot(snap, "slice")

    def test_station_wrong_domain_fails_closed(self):
        snap = self.snapshot()
        snap["attributes"][-1]["domain"] = "EDGE"
        with self.assertRaises(BirthProfileError): validate_birth_profile_snapshot(snap, "slice")

    def test_station_wrong_type_fails_closed(self):
        snap = self.snapshot()
        snap["attributes"][-1]["data_type"] = "FLOAT_VECTOR"
        with self.assertRaises(BirthProfileError): validate_birth_profile_snapshot(snap, "slice")

    def test_birth_wrong_domain_fails_closed(self):
        snap = self.snapshot()
        snap["attributes"][0]["domain"] = "EDGE"
        with self.assertRaises(BirthProfileError): validate_birth_profile_snapshot(snap, "slice")

    def test_attribute_length_mismatch_fails_closed(self):
        snap = self.snapshot()
        snap["attributes"][1]["values"].pop()
        with self.assertRaises(BirthProfileError): validate_birth_profile_snapshot(snap, "slice")

    def test_nonfinite_station_fails_closed(self):
        snap = self.snapshot(station=(0.0, float("nan"), 2.0))
        with self.assertRaises(BirthProfileError): validate_birth_profile_snapshot(snap, "slice")

    def test_duplicate_point_key_fails_closed(self):
        snap = self.snapshot()
        snap["vertices"][2]["identity"] = 1
        with self.assertRaises(BirthProfileError): validate_birth_profile_snapshot(snap, "slice")

    def test_unknown_edge_endpoint_fails_closed(self):
        snap = self.snapshot()
        snap["edges"][0]["vertices"] = [0, 99]
        with self.assertRaises(BirthProfileError): validate_birth_profile_snapshot(snap, "slice")

    def test_attribute_values_must_match_record_birth(self):
        snap = self.snapshot()
        snap["vertices"][1]["birth"] = 78
        with self.assertRaises(BirthProfileError): validate_birth_profile_snapshot(snap, "slice")

    def test_report_requires_explicit_probe_stage(self):
        with self.assertRaises(BirthProfileError): build_birth_probe_report(self.snapshot(), "slice", "arbitrary")

    def test_boolean_and_post_cleanup_are_distinct_report_stages(self):
        a = build_birth_probe_report(self.snapshot(), "slice", "boolean")
        b = build_birth_probe_report(self.snapshot(), "slice", "post_cleanup")
        self.assertEqual(a["stage"], "boolean")
        self.assertEqual(b["stage"], "post_cleanup")
        self.assertEqual(a["snapshot_sha256"], b["snapshot_sha256"])

    def test_capture_passes_profile_config_and_modifier_to_adapter(self):
        seen = {}
        def config_factory(**kwargs): seen["config"] = kwargs; return kwargs
        def capture(obj, depsgraph, config, modifier):
            seen["capture"] = (obj, depsgraph, config, modifier)
            return self.snapshot("planar_support")
        obj, dg = object(), object()
        report = capture_birth_probe(obj, dg, "planar_support", "boolean", "Probe", capture, config_factory)
        self.assertEqual(report["profile"], "planar_support")
        self.assertEqual(seen["config"]["point_birth_attribute"], "Z_Bend_SupportBirth")
        self.assertEqual(seen["capture"], (obj, dg, seen["config"], "Probe"))


if __name__ == "__main__":
    unittest.main()
