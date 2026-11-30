from __future__ import annotations

import math
import random
import unittest

from research.d08_seam_spatial_index import EPS, seam_adjacency_linear
from research.d08_seam_certificate import has_unique_perfect_matching
from research.d08_seam_certificate_peel import has_unique_perfect_matching_peel
from research.d08_seam_bucket_sample_guard import seam_adjacency_bucket_sample_guard


def edge(a, b):
    return tuple(a), tuple(b)


def make_sparse_islands(islands, per_island, seed=0x1A51A):
    rng = random.Random(seed + islands * 101 + per_island * 1009)
    left_islands, right_islands = [], []
    for island in range(islands):
        left, right = [], []
        base_y = island * 8.0
        for index in range(per_island):
            y = base_y + index * 0.02
            z = (index % 7) * 0.003
            a = (0.0, y, z)
            b = (0.0, y + 0.006, 0.5 + (index % 5) * 0.004)
            left.append(edge(a, b))
            jitter = lambda: rng.uniform(-0.2 * EPS, 0.2 * EPS)
            aa = tuple(a[k] + jitter() for k in range(3))
            bb = tuple(b[k] + jitter() for k in range(3))
            right.append(edge(bb, aa) if index % 2 else edge(aa, bb))
        rng.shuffle(right)
        left_islands.append(left)
        right_islands.append(right)
    return left_islands, right_islands


def make_clustered_unique(total=128, occupancy=1, seed=0xAD08):
    if total % occupancy:
        raise ValueError("occupancy must divide total")
    rng = random.Random(seed + total * 31 + occupancy * 101)
    left, right = [], []
    groups = total // occupancy
    for group in range(groups):
        cy = group * 0.001
        for index in range(occupancy):
            angle = (index + 0.37) * (2.0 * math.pi / occupancy)
            a = (0.5 * math.cos(angle), cy + 0.5 * math.sin(angle), 0.0)
            b = (-0.5 * math.cos(angle), cy - 0.5 * math.sin(angle), 0.01)
            left.append(edge(a, b))
            right.append(edge(b, a) if index % 2 else edge(a, b))
    rng.shuffle(right)
    return left, right


class BucketSampleGuardTests(unittest.TestCase):
    def assert_exact(self, left, right, eps=EPS):
        expected = seam_adjacency_linear(left, right, eps=eps)
        actual, mode, candidate_pairs = seam_adjacency_bucket_sample_guard(left, right, eps=eps)
        self.assertEqual(actual, expected)
        if expected is not None:
            self.assertEqual(
                has_unique_perfect_matching(expected),
                has_unique_perfect_matching_peel(actual),
            )
        return mode, candidate_pairs

    def test_01_seeded_random_exact_adjacency(self):
        rng = random.Random(0xA6D08)
        eps_values = (EPS, 1e-12, 1e-4, 0.0, -EPS, float("nan"), float("inf"), 1e-320)
        for case in range(4000):
            count = rng.randrange(0, 22)
            scale = 10.0 ** rng.randint(-12, 12)
            eps = eps_values[case % len(eps_values)]
            left, right = [], []
            for _ in range(count):
                a = tuple(scale * rng.uniform(-2, 2) for _ in range(3))
                b = tuple(scale * rng.uniform(-2, 2) for _ in range(3))
                left.append(edge(a, b))
                mode = rng.randrange(7)
                if mode == 0:
                    candidate = edge(a, b)
                elif mode == 1:
                    candidate = edge(b, a)
                elif mode in (2, 3) and math.isfinite(eps) and eps > 0:
                    aa = tuple(a[k] + rng.uniform(-0.2, 0.2) * eps for k in range(3))
                    bb = tuple(b[k] + rng.uniform(-0.2, 0.2) * eps for k in range(3))
                    candidate = edge(aa, bb)
                elif mode == 4:
                    candidate = edge(a, b)
                else:
                    aa = tuple(scale * rng.uniform(-2, 2) for _ in range(3))
                    bb = tuple(scale * rng.uniform(-2, 2) for _ in range(3))
                    candidate = edge(aa, bb)
                right.append(candidate)
            rng.shuffle(right)
            self.assert_exact(left, right, eps)

    def test_02_sparse_island_cut_matrix(self):
        for islands in (1, 4, 8, 16):
            for cuts in (1, 4, 8, 12, 24):
                left_islands, right_islands = make_sparse_islands(islands, max(8, cuts * 4))
                for left, right in zip(left_islands, right_islands):
                    mode, _ = self.assert_exact(left, right)
                    self.assertEqual(mode, "spatial")
                    self.assertTrue(has_unique_perfect_matching_peel(
                        seam_adjacency_linear(left, right)
                    ))

    def test_03_cluster_occupancy_strategy_is_exact(self):
        for occupancy in (1, 4, 16, 32, 64, 128):
            left, right = make_clustered_unique(128, occupancy)
            mode, _ = self.assert_exact(left, right)
            self.assertEqual(mode, "linear_dense_fallback" if occupancy == 128 else "spatial")

    def test_04_dense_duplicate_ambiguity_falls_back(self):
        duplicate = edge((0.0, 0.0, 0.0), (0.0, 1.0, 0.0))
        left, right = [duplicate] * 32, [duplicate] * 32
        mode, _ = self.assert_exact(left, right)
        self.assertEqual(mode, "linear_dense_fallback")
        adjacency = seam_adjacency_linear(left, right)
        self.assertFalse(has_unique_perfect_matching(adjacency))
        self.assertFalse(has_unique_perfect_matching_peel(adjacency))

    def test_05_eps_nextafter_and_negative_cells(self):
        offsets = (-EPS, math.nextafter(-EPS, -math.inf), 0.0, EPS, math.nextafter(EPS, math.inf))
        for dx in offsets:
            for dy in offsets:
                left = [edge((0, 0, 0), (1, 1, 1))]
                right = [edge((dx, dy, 0), (1 + dx, 1 + dy, 1))]
                self.assert_exact(left, right)
        for x in (-4 * EPS, -2 * EPS, -EPS, -0.0, 0.0, EPS, 2 * EPS, 4 * EPS):
            item = edge((x, 0, 0), (x, 1, 0))
            self.assert_exact([item], [item])

    def test_06_numeric_fallback_is_reference_exact(self):
        base = [edge((0, 0, 0), (0, 1, 0))]
        for eps in (0.0, -EPS, float("nan"), float("inf"), 1e-320):
            mode, _ = self.assert_exact(base, base, eps)
            self.assertEqual(mode, "linear_numeric_fallback")
        for value in (float("nan"), float("inf"), -float("inf"), 1e300):
            item = edge((value, 0, 0), (value, 1, 0))
            mode, _ = self.assert_exact([item], [item])
            self.assertEqual(mode, "linear_numeric_fallback")

    def test_07_mismatch_empty_and_parameter_validation(self):
        one = [edge((0, 0, 0), (0, 1, 0))]
        result, mode, count = seam_adjacency_bucket_sample_guard(one, [])
        self.assertIsNone(result)
        self.assertEqual((mode, count), ("length_mismatch", 0))
        self.assertEqual(seam_adjacency_bucket_sample_guard([], [])[:2], ([], "spatial"))
        for threshold in (-0.1, 1.1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                seam_adjacency_bucket_sample_guard(one, one, occupancy_threshold=threshold)
        with self.assertRaises(ValueError):
            seam_adjacency_bucket_sample_guard(one, one, sample_rows=0)
        with self.assertRaises(ValueError):
            seam_adjacency_bucket_sample_guard(one, one, sample_rows=True)

    def test_08_dense_sample_does_not_change_output(self):
        left, right = make_clustered_unique(128, 128)
        expected = seam_adjacency_linear(left, right)
        actual, mode, sample_pairs = seam_adjacency_bucket_sample_guard(left, right)
        self.assertEqual(actual, expected)
        self.assertEqual(mode, "linear_dense_fallback")
        self.assertEqual(sample_pairs, 4 * 128)


if __name__ == "__main__":
    unittest.main(verbosity=2)
