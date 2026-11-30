from __future__ import annotations

import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from research.d08_host_oracle import (  # noqa: E402
    EPS, CollapseWitness, IslandResult, PriorEdge, accumulate_islands,
    cleanup_candidate, edge_birth, eligible_disjoint_batch, point_birth,
    unique_seam_bijection,
)

MANIFEST = ROOT / "research" / "d08_fixture_manifest.json"
BASE_COMMIT = "367aacffa24b4267b82b87262c35d538a687687f"
BASE_BLOB = "1b972f313b8d2697274e28d194aad6d59c8f344c"
BASE_SHA256 = "6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5"


def edge(x0, y0, x1, y1):
    return ((x0, y0, 0.0), (x1, y1, 0.0))


def witness(i, offset=0):
    return CollapseWitness(
        source_index=i,
        point_id=1000 + i,
        destination_point_id=offset + 1,
        one_ring_points=frozenset({offset + 1, offset + 2, offset + 3}),
        one_ring_edges=frozenset({offset + 10, offset + 11}),
        one_ring_faces=frozenset({offset + 20, offset + 21}),
        one_ring_corners=frozenset({offset + 30, offset + 31, offset + 32}),
        retained_edge_targets=frozenset({offset + 40, offset + 41}),
    )


class PointBirthTests(unittest.TestCase):
    def test_01_exact_previous_coordinate_retains_birth_and_station(self):
        self.assertEqual(point_birth((1, 0, 0), [(1, 0, 0)], [3], [1.0], 2.0, 4), (3, 1.0))

    def test_02_new_point_on_current_plane_gets_current_step(self):
        self.assertEqual(point_birth((2.0, 0, 0), [(1.0, 0, 0)], [0], [0.0], 2.0, 4), (4, 2.0))

    def test_03_unrelated_point_is_unknown(self):
        self.assertEqual(point_birth((2.0, 1, 0), [(1.0, 0, 0)], [0], [0.0], 3.0, 4), (-1, 0.0))

    def test_04_nearest_tie_is_conservatively_unknown(self):
        self.assertEqual(point_birth((1, 0, 0), [(0, 0, 0), (2, 0, 0)], [0, 1], [0, 2], 1, 4), (-1, 0.0))

    def test_05_explicit_nearest_index_reuses_prior_birth(self):
        self.assertEqual(point_birth((1, 0, 0), [(0, 0, 0), (1, 0, 0)], [0, 7], [0, 1], 2, 4, nearest_index=1), (7, 1.0))


class EdgeBirthTests(unittest.TestCase):
    def test_06_full_old_edge_inherits_birth(self):
        old = [PriorEdge((0, 0, 0), (2, 0, 0), 3)]
        self.assertEqual(edge_birth((0.5, 0, 0), (1.5, 0, 0), old, 1, 4), 3)

    def test_07_split_old_edge_inherits_birth(self):
        old = [PriorEdge((0, 0, 0), (2, 0, 0), 5)]
        self.assertEqual(edge_birth((0, 0, 0), (1, 0, 0), old, 1, 6), 5)

    def test_08_new_edge_on_cut_plane_gets_current_step(self):
        old = [PriorEdge((0, 0, 0), (0, 1, 0), 0)]
        self.assertEqual(edge_birth((1, 0, 0), (1, 1, 0), old, 1, 7), 7)

    def test_09_edge_off_plane_is_unknown(self):
        old = [PriorEdge((0, 0, 0), (0, 1, 0), 0)]
        self.assertEqual(edge_birth((1, 0, 0), (1.1, 1, 0.1), old, 1, 7), -1)

    def test_10_midpoint_on_old_segment_blocks_new_birth(self):
        old = [PriorEdge((0, 0, 0), (2, 0, 0), 0)]
        self.assertEqual(edge_birth((1, -1, 0), (1, 1, 0), old, 1, 7), -1)

    def test_11_no_previous_edges_stays_unknown(self):
        self.assertEqual(edge_birth((1, 0, 0), (1, 1, 0), [], 1, 7), -1)

    def test_12_inherited_unknown_id_remains_unknown(self):
        old = [PriorEdge((0, 0, 0), (2, 0, 0), -1)]
        self.assertEqual(edge_birth((0.5, 0, 0), (1.5, 0, 0), old, 1, 7), -1)

    def test_13_nearest_edge_tie_is_unknown(self):
        old = [PriorEdge((0, -1, 0), (0, 1, 0), 1), PriorEdge((2, -1, 0), (2, 1, 0), 2)]
        self.assertEqual(edge_birth((1, 0, 0), (1, 1, 0), old, 1, 7), -1)

    def test_14_degenerate_predecessor_is_unknown(self):
        old = [PriorEdge((0, 0, 0), (0, 0, 0), 1)]
        self.assertEqual(edge_birth((1, 0, 0), (1, 1, 0), old, 1, 7), -1)


class CandidateTests(unittest.TestCase):
    def test_15_exact_degree_two_same_positive_birth(self):
        self.assertTrue(cleanup_candidate(4, [4, 4]))

    def test_16_zero_birth_is_protected(self):
        self.assertFalse(cleanup_candidate(0, [0, 0]))

    def test_17_unknown_birth_is_protected(self):
        self.assertFalse(cleanup_candidate(-1, [-1, -1]))

    def test_18_mixed_edge_births_are_protected(self):
        self.assertFalse(cleanup_candidate(4, [4, 5]))

    def test_19_degree_three_is_protected(self):
        self.assertFalse(cleanup_candidate(4, [4, 4, 4]))

    def test_20_degree_one_is_protected(self):
        self.assertFalse(cleanup_candidate(4, [4]))


class SeamTests(unittest.TestCase):
    def test_21_identical_single_edge_matches(self):
        e = edge(0, 0, 0, 1)
        self.assertTrue(unique_seam_bijection([e], [e]))

    def test_22_reversed_endpoint_order_matches(self):
        self.assertTrue(unique_seam_bijection([edge(0, 0, 0, 1)], [edge(0, 1, 0, 0)]))

    def test_23_edge_order_permutation_matches(self):
        left = [edge(0, 0, 0, 1), edge(0, 1, 0, 2)]
        right = [edge(0, 1, 0, 2), edge(0, 0, 0, 1)]
        self.assertTrue(unique_seam_bijection(left, right))

    def test_24_empty_seams_match(self):
        self.assertTrue(unique_seam_bijection([], []))

    def test_25_count_mismatch_fails(self):
        self.assertFalse(unique_seam_bijection([edge(0, 0, 0, 1)], []))

    def test_26_endpoint_outside_eps_fails(self):
        self.assertFalse(unique_seam_bijection([edge(0, 0, 0, 1)], [edge(0, 0, 0, 1 + 2 * EPS)]))

    def test_27_ambiguous_many_to_one_correspondence_fails(self):
        e = edge(0, 0, 0, 1)
        self.assertFalse(unique_seam_bijection([e, e], [e, e]))

    def test_28_exact_eps_boundary_is_accepted(self):
        self.assertTrue(unique_seam_bijection([edge(0, 0, 0, 1)], [edge(0, 0, 0, 1 + EPS)]))


class BatchTests(unittest.TestCase):
    def test_29_disjoint_closed_one_rings_are_eligible(self):
        self.assertEqual(eligible_disjoint_batch([witness(2, 200), witness(1, 100)]), (witness(1, 100), witness(2, 200)))

    def test_30_shared_point_one_ring_is_rejected(self):
        a, b = witness(1, 0), witness(2, 0)
        self.assertIsNone(eligible_disjoint_batch([a, b]))

    def test_31_shared_edge_one_ring_is_rejected(self):
        a, b = witness(1, 0), witness(2, 100)
        b = CollapseWitness(**{**b.__dict__, "one_ring_edges": a.one_ring_edges})
        self.assertIsNone(eligible_disjoint_batch([a, b]))

    def test_32_shared_face_one_ring_is_rejected(self):
        a, b = witness(1, 0), witness(2, 100)
        b = CollapseWitness(**{**b.__dict__, "one_ring_faces": a.one_ring_faces})
        self.assertIsNone(eligible_disjoint_batch([a, b]))

    def test_33_shared_corner_one_ring_is_rejected(self):
        a, b = witness(1, 0), witness(2, 100)
        b = CollapseWitness(**{**b.__dict__, "one_ring_corners": a.one_ring_corners})
        self.assertIsNone(eligible_disjoint_batch([a, b]))

    def test_34_open_one_ring_is_rejected(self):
        a = witness(1, 0)
        a = CollapseWitness(**{**a.__dict__, "closed_one_ring": False})
        self.assertIsNone(eligible_disjoint_batch([a]))

    def test_35_shared_destination_is_rejected(self):
        a, b = witness(1, 0), witness(2, 100)
        b = CollapseWitness(**{**b.__dict__, "destination_point_id": a.destination_point_id})
        self.assertIsNone(eligible_disjoint_batch([a, b]))

    def test_36_duplicate_source_index_is_rejected(self):
        a, b = witness(1, 0), witness(1, 100)
        self.assertIsNone(eligible_disjoint_batch([a, b]))

    def test_37_shared_retained_edge_target_is_rejected(self):
        a, b = witness(1, 0), witness(2, 100)
        b = CollapseWitness(**{**b.__dict__, "retained_edge_targets": a.retained_edge_targets})
        self.assertIsNone(eligible_disjoint_batch([a, b]))

    def test_38_candidate_point_inside_another_one_ring_is_rejected(self):
        a, b = witness(1, 0), witness(2, 100)
        b = CollapseWitness(**{**b.__dict__, "one_ring_points": a.one_ring_points | frozenset({a.point_id})})
        self.assertIsNone(eligible_disjoint_batch([a, b]))


class IslandTests(unittest.TestCase):
    def test_39_valid_islands_preserve_original_order_and_payload_identity(self):
        a, b = object(), object()
        ok, out = accumulate_islands([IslandResult(1, b, True), IslandResult(0, a, True)])
        self.assertTrue(ok)
        self.assertEqual([x.island_index for x in out], [0, 1])
        self.assertIs(out[0].geometry_token, a)
        self.assertIs(out[1].geometry_token, b)

    def test_40_one_invalid_island_keeps_validity_sticky_and_discards_partial_output(self):
        ok, out = accumulate_islands([IslandResult(0, object(), True), IslandResult(1, object(), False)])
        self.assertFalse(ok)
        self.assertEqual(out, ())

    def test_41_duplicate_original_island_index_is_rejected(self):
        with self.assertRaises(ValueError):
            accumulate_islands([IslandResult(0, object(), True), IslandResult(0, object(), True)])

    def test_42_empty_island_sequence_is_valid_empty_output(self):
        self.assertEqual(accumulate_islands([]), (True, ()))


class FixtureManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST.read_text())

    def test_43_exact_frozen_baseline_identity(self):
        b = self.data["baseline"]
        self.assertEqual(b["commit"], BASE_COMMIT)
        self.assertEqual(b["source_blob_sha"], BASE_BLOB)
        self.assertEqual(b["source_sha256"], BASE_SHA256)
        self.assertEqual(b["release_asset_bytes"], 545888)

    def test_44_runtime_is_exact_pinned_build(self):
        self.assertEqual(self.data["runtime"]["version"], [5, 3, 0])
        self.assertEqual(self.data["runtime"]["build_hash"], "02f0899d78e3")

    def test_45_fixture_matrix_has_40_unique_cases(self):
        matrix = self.data["matrix"]
        ids = [f"{c}-islands-{n}-cuts-{k}" for c in matrix["complexities"]
               for n in matrix["islands"] for k in matrix["cuts"]]
        self.assertEqual(matrix["cases"], 40)
        self.assertEqual(len(ids), 40)
        self.assertEqual(len(set(ids)), 40)
        self.assertEqual(set(matrix["complexities"]), {"standard", "dense"})
        self.assertEqual(set(matrix["islands"]), {1, 4, 8, 16})
        self.assertEqual(set(matrix["cuts"]), {1, 4, 8, 12, 24})

    def test_46_cut_stations_are_interior_ordered_and_clear_of_grid_columns(self):
        spec = self.data["case_formula"]
        self.assertEqual(spec["source_points"], "columns*rows*islands")
        self.assertEqual(spec["source_edges"], "((columns-1)*rows+columns*(rows-1))*islands")
        self.assertEqual(spec["source_faces"], "(columns-1)*(rows-1)*islands")
        columns = spec["columns_per_island"]
        length = spec["length_x"]
        for complexity, rows in spec["rows_per_island"].items():
            for islands in self.data["matrix"]["islands"]:
                for cuts in self.data["matrix"]["cuts"]:
                    xs = [length * (k + 1) / (cuts + 1) for k in range(cuts)]
                    grid = [length * j / (columns - 1) for j in range(columns)]
                    clearance = min(abs(x - g) for x in xs for g in grid)
                    self.assertEqual(len(xs), cuts, (complexity, islands, cuts))
                    self.assertEqual(xs, sorted(xs), (complexity, islands, cuts))
                    self.assertTrue(all(0.0 < x < length for x in xs), (complexity, islands, cuts))
                    self.assertGreater(clearance, EPS, (complexity, islands, cuts))

    def test_47_timing_and_comparison_contract_are_explicit(self):
        self.assertEqual(self.data["matrix"]["warmups"], 2)
        self.assertEqual(self.data["matrix"]["measured_interleaved_pairs"], 6)
        self.assertIn("dirty depsgraph evaluation only", self.data["timing_contract"])
        self.assertIn("oriented face loops", " ".join(self.data["comparison_contract"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
