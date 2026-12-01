import math
import random
import unittest

from research.d08_batch_collapse import build_grid, combine_islands
from research.d08_conflict_index import (
    build_conflict_graph,
    color_candidate_batches_indexed,
    color_candidate_batches_pairwise,
    pairwise_conflict_masks,
    _candidate_list,
)


class ConflictIndexTests(unittest.TestCase):
    def _assert_exact(self, mesh, ids, cell_size=None):
        candidates = _candidate_list(mesh, ids)
        expected = pairwise_conflict_masks(candidates)
        actual, stats = build_conflict_graph(mesh, candidates, cell_size=cell_size)
        bitset_only, bitset_stats = build_conflict_graph(mesh, candidates, cell_size=cell_size, use_spatial=False)
        self.assertEqual(actual, expected)
        self.assertEqual(bitset_only, expected)
        self.assertEqual(bitset_stats.index_mode, "bitset-only")
        self.assertEqual(stats.exact_conflict_edges, sum(x.bit_count() for x in expected) // 2)
        for i, mask in enumerate(actual):
            self.assertFalse(mask & (1 << i))
            bits = mask
            while bits:
                low = bits & -bits
                j = low.bit_length() - 1
                self.assertTrue(actual[j] & (1 << i))
                bits ^= low
        naive_batches, naive_assignment = color_candidate_batches_pairwise(mesh, ids)
        fast_batches, fast_assignment, _ = color_candidate_batches_indexed(mesh, ids, cell_size=cell_size)
        bitset_batches, bitset_assignment, _ = color_candidate_batches_indexed(mesh, ids, cell_size=cell_size, use_spatial=False)
        self.assertEqual(fast_batches, naive_batches)
        self.assertEqual(bitset_batches, naive_batches)
        self.assertEqual(bitset_assignment, naive_assignment)
        self.assertEqual(fast_assignment, naive_assignment)
        return stats

    def test_01_sparse_1_to_128_exact_graph_and_colors(self):
        for count in (1, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128):
            with self.subTest(count=count):
                mesh, ids = build_grid(count, seed=1000 + count)
                self._assert_exact(mesh, ids)

    def test_02_dense_chain_1_to_128_exact_graph_and_colors(self):
        for count in (2, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128):
            with self.subTest(count=count):
                mesh, ids = build_grid(count, seed=2000 + count, positions=list(range(1, count + 1)))
                self._assert_exact(mesh, ids, cell_size=0.75)

    def test_03_randomized_positions_and_bucket_scales(self):
        for seed in range(300):
            rng = random.Random(seed ^ 0xD08B17)
            count = 1 + seed % 64
            universe = list(range(1, count * 3 + 2))
            positions = sorted(rng.sample(universe, count))
            mesh, ids = build_grid(count, seed=seed + 9000, positions=positions)
            size = (0.125, 0.5, 1.0, 3.0, 1000.0)[seed % 5]
            self._assert_exact(mesh, ids, cell_size=size)

    def test_04_coincident_islands_are_not_false_conflicts(self):
        for count in (1, 4, 8, 16):
            mesh, ids = combine_islands(count, seed=3100)
            stats = self._assert_exact(mesh, ids, cell_size=10000.0)
            self.assertEqual(stats.exact_conflict_edges, 0)
            self.assertGreaterEqual(stats.max_bucket_occupancy, count)

    def test_05_all_candidates_in_one_cell_still_use_exact_topology(self):
        mesh, ids = build_grid(32, seed=3200)
        # Collapse the coordinate scale so every point shares a small set of
        # spatial cells. IDs/topology remain distinct; this must not invent edges.
        mesh.points = {pid: (xy[0] * 1e-9, xy[1] * 1e-9) for pid, xy in mesh.points.items()}
        stats = self._assert_exact(mesh, ids, cell_size=1.0)
        self.assertEqual(stats.exact_conflict_edges, 0)
        self.assertGreater(stats.broadphase_pair_checks, stats.exact_conflict_edges)

    def test_06_negative_coordinates_and_cell_boundaries(self):
        mesh, ids = build_grid(16, seed=3300, positions=list(range(1, 17)))
        mesh.points = {pid: (xy[0] - 8.0, xy[1] - 2.0) for pid, xy in mesh.points.items()}
        self._assert_exact(mesh, ids, cell_size=0.5)

    def test_07_nonfinite_closed_point_disables_broadphase_safely(self):
        mesh, ids = build_grid(8, seed=3400)
        # A non-endpoint point in the first candidate's incident face exercises
        # the conservative all-candidate fallback without invalidating its cut.
        mesh.points["i0:p1_1"] = (math.nan, 1.0)
        stats = self._assert_exact(mesh, ids, cell_size=1.0)
        self.assertIsNotNone(stats.fallback_reason)
        self.assertEqual(stats.bucket_count, 0)

    def test_08_non_numeric_closed_point_disables_broadphase_safely(self):
        mesh, ids = build_grid(4, seed=3450)
        mesh.points["i0:p1_1"] = None
        stats = self._assert_exact(mesh, ids)
        self.assertIsNotNone(stats.fallback_reason)
        self.assertEqual(stats.bucket_count, 0)

    def test_09_unsafe_cell_size_rejected(self):
        mesh, ids = build_grid(1, seed=3500)
        candidates = _candidate_list(mesh, ids)
        for value in (0.0, -1.0, math.inf, math.nan):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "cell_size"):
                    build_conflict_graph(mesh, candidates, cell_size=value)

    def test_10_default_cell_size_is_positive_finite(self):
        for count in (1, 4, 16, 64):
            mesh, ids = build_grid(count, seed=3600 + count)
            stats = self._assert_exact(mesh, ids)
            self.assertTrue(math.isfinite(stats.cell_size))
            self.assertGreater(stats.cell_size, 0.0)

    def test_11_deterministic_under_input_order_shuffle(self):
        mesh, ids = build_grid(64, seed=3700, positions=list(range(1, 65)))
        expected, expected_map, _ = color_candidate_batches_indexed(mesh, ids)
        for seed in range(100):
            order = ids[:]
            random.Random(seed).shuffle(order)
            actual, mapping, _ = color_candidate_batches_indexed(mesh, order)
            self.assertEqual(actual, expected)
            self.assertEqual(mapping, expected_map)

    def test_12_conflict_chain_first_fit_matches_reference(self):
        mesh, ids = build_grid(24, seed=3800, positions=list(range(1, 25)))
        batches, _, stats = color_candidate_batches_indexed(mesh, ids, cell_size=0.5)
        ref, _ = color_candidate_batches_pairwise(mesh, ids)
        self.assertEqual(batches, ref)
        self.assertGreaterEqual(len(batches), 2)
        self.assertGreater(stats.exact_conflict_edges, 0)

    def test_13_duplicate_input_ids_are_deduplicated(self):
        mesh, ids = build_grid(8, seed=3900)
        batches, assignment, _ = color_candidate_batches_indexed(mesh, ids + ids[:3])
        self.assertEqual(sum(map(len, batches)), len(ids))
        self.assertEqual(set(assignment), set(ids))

    def test_14_empty_graph(self):
        mesh, _ = build_grid(1, seed=4000)
        masks, stats = build_conflict_graph(mesh, [])
        self.assertEqual(masks, [])
        self.assertEqual(stats.candidate_count, 0)

    def test_15_exact_bitsets_cross_machine_word_sizes(self):
        mesh, ids = build_grid(128, seed=4100)
        candidates = _candidate_list(mesh, ids)
        masks, _ = build_conflict_graph(mesh, candidates)
        self.assertEqual(len(masks), 128)
        self.assertTrue(all(isinstance(x, int) for x in masks))

    def test_16_randomized_dense_and_sparse_adversarial_seeds(self):
        for seed in range(500):
            rng = random.Random(seed + 50000)
            count = 2 + seed % 48
            if seed % 2:
                positions = list(range(1, count + 1))
            else:
                positions = sorted(rng.sample(range(1, count * 4 + 1), count))
            mesh, ids = build_grid(count, seed=seed + 60000, positions=positions)
            self._assert_exact(mesh, ids, cell_size=(0.25, 0.5, 1.0, 8.0)[seed % 4])

    def test_17_shared_points_on_exact_cell_boundaries(self):
        mesh, ids = build_grid(64, seed=4200, positions=list(range(1, 65)))
        mesh.points = {pid: (xy[0] - 1.0, xy[1] - 0.5) for pid, xy in mesh.points.items()}
        stats = self._assert_exact(mesh, ids, cell_size=0.5)
        self.assertGreater(stats.exact_conflict_edges, 0)
        self.assertGreaterEqual(stats.broadphase_pair_checks, stats.exact_conflict_edges)


if __name__ == "__main__":
    unittest.main(verbosity=2)
