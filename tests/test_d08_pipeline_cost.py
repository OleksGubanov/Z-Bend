from __future__ import annotations

import random
import unittest
from copy import deepcopy

from research.d08_batch_collapse import (
    CandidateError,
    Mesh,
    canonical_signature,
    certify_candidate,
)
from research.d08_conflict_index import build_conflict_graph
from research.d08_pipeline_cost import (
    assignment_from_batches,
    certify_discovered,
    discover_positive_birth_points,
    first_fit_bitsets,
    first_fit_pairwise,
    graph_indexed,
    graph_pairwise,
    indexed_pipeline,
    pairwise_pipeline,
)
from research.d08_valence_cost import build_valence_fixture

COUNTS = (1, 4, 8, 12, 16, 24, 32, 64, 128)
RINGS = (4, 8, 16, 32, 64, 128)
PATTERNS = ("disjoint", "chain", "clique4")


class PipelineCostTests(unittest.TestCase):
    def test_01_discovery_is_sorted_and_only_positive_births(self):
        mesh, ids, _candidates, _info = build_valence_fixture(8, 16, "disjoint", seed=11)
        discovered = discover_positive_birth_points(mesh)
        self.assertEqual(discovered, sorted(ids))
        self.assertEqual(len(discovered), len(set(discovered)))

    def test_02_full_pipeline_matches_pairwise_on_all_162_fixtures(self):
        seed = 2026120122
        count = 0
        for pattern in PATTERNS:
            for ring in RINGS:
                for n in COUNTS:
                    mesh, ids, _candidates, info = build_valence_fixture(
                        n, ring, pattern, seed=seed + n * 17 + ring
                    )
                    self.assertEqual(discover_positive_birth_points(mesh), sorted(ids))
                    self.assertEqual(len(info.fixture_sha256), 64)
                    self.assertEqual(pairwise_pipeline(mesh), indexed_pipeline(mesh))
                    count += 1
        self.assertEqual(count, 162)

    def test_03_materialized_graphs_match_and_are_symmetric(self):
        for pattern in PATTERNS:
            for ring in RINGS:
                mesh, ids, _candidates, _info = build_valence_fixture(32, ring, pattern, seed=33 + ring)
                candidates = certify_discovered(mesh, ids)
                pairwise = graph_pairwise(candidates)
                indexed = graph_indexed(mesh, candidates)
                self.assertEqual(pairwise, indexed)
                for i, mask in enumerate(indexed):
                    self.assertFalse(mask & (1 << i))
                    bits = mask
                    while bits:
                        low = bits & -bits
                        j = low.bit_length() - 1
                        self.assertTrue(indexed[j] & (1 << i))
                        bits ^= low

    def test_04_pairwise_and_bitset_coloring_match(self):
        for pattern in PATTERNS:
            mesh, ids, _candidates, _info = build_valence_fixture(64, 32, pattern, seed=44)
            candidates = certify_discovered(mesh, ids)
            adjacency = graph_indexed(mesh, candidates)
            expected = first_fit_pairwise(candidates)
            actual = first_fit_bitsets(candidates, adjacency)
            self.assertEqual(actual, expected)
            self.assertEqual(assignment_from_batches(actual), assignment_from_batches(expected))

    def test_05_randomized_full_pipeline_equivalence_200_seeds(self):
        rng = random.Random(2026120123)
        for seed in range(200):
            n = rng.choice((1, 4, 8, 12, 16, 24, 32, 64))
            ring = rng.choice((4, 8, 16, 32, 64))
            pattern = rng.choice(PATTERNS)
            mesh, _ids, _candidates, _info = build_valence_fixture(
                n, ring, pattern, seed=seed * 7919 + 123
            )
            self.assertEqual(pairwise_pipeline(mesh), indexed_pipeline(mesh), (seed, n, ring, pattern))

    def test_06_discovery_and_certification_do_not_mutate_mesh(self):
        mesh, _ids, _candidates, _info = build_valence_fixture(24, 64, "chain", seed=55)
        before = canonical_signature(mesh)
        discovered = discover_positive_birth_points(mesh)
        certify_discovered(mesh, discovered)
        pairwise_pipeline(mesh)
        indexed_pipeline(mesh)
        self.assertEqual(canonical_signature(mesh), before)

    def test_07_candidate_input_permutations_are_canonicalized(self):
        mesh, ids, _candidates, _info = build_valence_fixture(64, 64, "clique4", seed=66)
        expected = indexed_pipeline(mesh)
        rng = random.Random(2026120124)
        for _ in range(20):
            shuffled = list(ids)
            rng.shuffle(shuffled)
            candidates = certify_discovered(mesh, shuffled)
            adjacency = graph_indexed(mesh, candidates)
            self.assertEqual(discover_positive_birth_points(mesh), sorted(shuffled))
            self.assertEqual(first_fit_pairwise(candidates), expected[0])
            self.assertEqual(first_fit_bitsets(candidates, adjacency), expected[0])

    def test_08_positive_birth_without_valid_two_edge_witness_fails_closed(self):
        mesh, ids, _candidates, _info = build_valence_fixture(4, 8, "disjoint", seed=77)
        bad = ids[0]
        edge = next(e for e in mesh.edge_birth if bad in e)
        mesh.edge_birth[edge] = 0
        with self.assertRaises(CandidateError):
            indexed_pipeline(mesh)
        with self.assertRaises(CandidateError):
            pairwise_pipeline(mesh)

    def test_09_unborn_points_are_not_candidates(self):
        mesh, ids, _candidates, _info = build_valence_fixture(4, 8, "disjoint", seed=88)
        self.assertEqual(discover_positive_birth_points(mesh), sorted(ids))
        self.assertTrue(all(mesh.point_birth[pid] > 0 for pid in ids))

    def test_10_empty_positive_birth_ledger_returns_empty_batches(self):
        mesh = Mesh(
            points={"p0": (0.0, 0.0)}, faces={}, point_birth={"p0": 0}, edge_birth={},
            point_attrs={"p0": {"source": 1}}, edge_attrs={}, face_attrs={}, corner_attrs={}
        )
        self.assertEqual(pairwise_pipeline(mesh), ([], {}))
        self.assertEqual(indexed_pipeline(mesh), ([], {}))

    def test_11_positive_loose_birth_is_not_silently_ignored(self):
        mesh = Mesh(
            points={"p0": (0.0, 0.0)}, faces={}, point_birth={"p0": 7}, edge_birth={},
            point_attrs={"p0": {"source": 1}}, edge_attrs={}, face_attrs={}, corner_attrs={}
        )
        with self.assertRaises(CandidateError):
            pairwise_pipeline(mesh)
        with self.assertRaises(CandidateError):
            indexed_pipeline(mesh)

    def test_12_indexed_pipeline_does_not_use_spatial_broadphase(self):
        mesh, ids, _candidates, _info = build_valence_fixture(12, 16, "chain", seed=99)
        candidates = certify_discovered(mesh, ids)
        direct, _ = build_conflict_graph(mesh, candidates, use_spatial=False)
        self.assertEqual(direct, graph_indexed(mesh, candidates))

    def test_13_exact_eps_contract_is_unchanged(self):
        from research.d08_batch_collapse import EPS
        self.assertEqual(EPS, 1e-6)

    def test_14_first_fit_output_has_no_duplicate_candidate(self):
        mesh, _ids, _candidates, _info = build_valence_fixture(128, 128, "chain", seed=101)
        for batches, assignment in (pairwise_pipeline(mesh), indexed_pipeline(mesh)):
            flattened = [pid for batch in batches for pid in batch]
            self.assertEqual(len(flattened), len(set(flattened)))
            self.assertEqual(set(flattened), set(discover_positive_birth_points(mesh)))
            self.assertEqual(set(assignment), set(flattened))

    def test_15_color_batch_order_is_deterministic(self):
        mesh, _ids, _candidates, _info = build_valence_fixture(64, 64, "clique4", seed=102)
        self.assertEqual(pairwise_pipeline(mesh), pairwise_pipeline(deepcopy(mesh)))
        self.assertEqual(indexed_pipeline(mesh), indexed_pipeline(deepcopy(mesh)))

    def test_16_graph_stage_and_coloring_stage_match_across_matrix(self):
        for n in (1, 4, 12, 24, 64, 128):
            for ring in (4, 16, 64, 128):
                mesh, ids, _candidates, _info = build_valence_fixture(n, ring, "chain", seed=n + ring)
                candidates = certify_discovered(mesh, ids)
                self.assertEqual(graph_pairwise(candidates), graph_indexed(mesh, candidates))
                adjacency = graph_indexed(mesh, candidates)
                self.assertEqual(first_fit_pairwise(candidates), first_fit_bitsets(candidates, adjacency))


if __name__ == "__main__":
    unittest.main()
