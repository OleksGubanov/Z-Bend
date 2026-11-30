from __future__ import annotations

import math
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from research.d08_seam_spatial_index import EPS, _OFFSETS, seam_adjacency_linear
from research.d08_seam_spatial_streaming import seam_adjacency_spatial_streaming
from research.d08_seam_bucket_order import (
    _build_buckets,
    _cell,
    _midpoint,
    _ordered_candidates_merge,
    _ordered_candidates_sort,
    seam_adjacency_bucket_merge,
    seam_adjacency_bucket_sort,
)


def edge(a, b):
    return tuple(a), tuple(b)


class BucketOrderTests(unittest.TestCase):
    def assert_all_equal_to_linear(self, left, right, eps=EPS):
        expected = seam_adjacency_linear(left, right, eps=eps)
        self.assertEqual(seam_adjacency_spatial_streaming(left, right, eps=eps), expected)
        self.assertEqual(seam_adjacency_bucket_sort(left, right, eps=eps), expected)
        self.assertEqual(seam_adjacency_bucket_merge(left, right, eps=eps), expected)

    def test_01_randomized_exact_adjacency_against_independent_linear_oracle(self):
        rng = random.Random(0xB0C0D08)
        eps_values = (EPS, 1e-12, 1e-4, 0.0, -EPS, float("nan"), float("inf"), 1e-320)
        for case in range(20_000):
            count = rng.randrange(0, 26)
            eps = eps_values[case % len(eps_values)]
            scale = 10.0 ** rng.randint(-12, 12)
            left, right = [], []
            for _ in range(count):
                a = tuple(scale * rng.uniform(-2.0, 2.0) for _ in range(3))
                b = tuple(scale * rng.uniform(-2.0, 2.0) for _ in range(3))
                left.append(edge(a, b))
                mode = rng.randrange(7)
                if mode == 0:
                    candidate = edge(a, b)
                elif mode == 1:
                    candidate = edge(b, a)
                elif mode in (2, 3) and math.isfinite(eps) and eps > 0.0:
                    aa = tuple(a[k] + rng.uniform(-0.3, 0.3) * eps for k in range(3))
                    bb = tuple(b[k] + rng.uniform(-0.3, 0.3) * eps for k in range(3))
                    candidate = edge(aa, bb)
                elif mode == 4:
                    candidate = edge(a, b)
                else:
                    aa = tuple(scale * rng.uniform(-2.0, 2.0) for _ in range(3))
                    bb = tuple(scale * rng.uniform(-2.0, 2.0) for _ in range(3))
                    candidate = edge(aa, bb)
                right.append(candidate)
            rng.shuffle(right)
            self.assert_all_equal_to_linear(left, right, eps)

    def test_02_neighbor_bucket_ids_are_unique_and_ascending(self):
        rng = random.Random(0x27B0C)
        for count in (1, 4, 16, 64, 256):
            right = []
            for i in range(count):
                a = tuple(rng.uniform(-1e-4, 1e-4) for _ in range(3))
                b = tuple(a[k] + rng.uniform(-1e-5, 1e-5) for k in range(3))
                right.append(edge(a, b))
            inverse = 0.5 / EPS
            buckets = _build_buckets(right, inverse)
            for left_edge in right:
                base = _cell(_midpoint(left_edge), inverse)
                sort_ids = _ordered_candidates_sort(base, buckets)
                merge_ids = list(_ordered_candidates_merge(base, buckets))
                self.assertEqual(sort_ids, merge_ids)
                self.assertEqual(sort_ids, sorted(set(sort_ids)))
                self.assertLessEqual(len(sort_ids), count)

    def test_03_island_cut_matrix_is_processed_independently(self):
        rng = random.Random(0x1A51A)
        for islands in (1, 4, 8, 16):
            for cuts in (1, 4, 8, 12, 24):
                count = max(8, cuts * 4)
                left_islands, right_islands = [], []
                for island in range(islands):
                    left, right = [], []
                    base_y = island * 4.0
                    for index in range(count):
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
                for left, right in zip(left_islands, right_islands):
                    expected = seam_adjacency_linear(left, right)
                    self.assertEqual(seam_adjacency_bucket_sort(left, right), expected)
                    self.assertEqual(seam_adjacency_bucket_merge(left, right), expected)

    def test_04_adversarial_nextafter_eps_and_negative_cells(self):
        eps = EPS
        offsets = (-eps, math.nextafter(-eps, -math.inf), 0.0,
                   eps, math.nextafter(eps, math.inf))
        for dx in offsets:
            for dy in offsets:
                left = [edge((0.0, 0.0, 0.0), (1.0, 1.0, 1.0))]
                right = [edge((dx, dy, 0.0), (1.0 + dx, 1.0 + dy, 1.0))]
                self.assert_all_equal_to_linear(left, right)
        for x in (-4*eps, -2*eps, -eps, -0.0, 0.0, eps, 2*eps, 4*eps):
            left = [edge((x, 0.0, 0.0), (x, 1.0, 0.0))]
            right = [edge((x, 0.0, 0.0), (x, 1.0, 0.0))]
            self.assert_all_equal_to_linear(left, right)

    def test_05_unsafe_and_nonfinite_values_keep_linear_fallback(self):
        base = [edge((0.0, 0.0, 0.0), (0.0, 1.0, 0.0))]
        for eps in (0.0, -EPS, float("nan"), float("inf"), 1e-320):
            self.assert_all_equal_to_linear(base, base, eps)
        for value in (float("nan"), float("inf"), -float("inf"), 1e300):
            unsafe = [edge((value, 0.0, 0.0), (value, 1.0, 0.0))]
            self.assert_all_equal_to_linear(unsafe, unsafe, EPS)

    def test_06_empty_and_mismatched_inputs(self):
        self.assertEqual(seam_adjacency_bucket_sort([], []), [])
        self.assertEqual(seam_adjacency_bucket_merge([], []), [])
        one = [edge((0, 0, 0), (0, 1, 0))]
        self.assertIsNone(seam_adjacency_bucket_sort(one, []))
        self.assertIsNone(seam_adjacency_bucket_merge(one, []))

    def test_07_dense_same_cell_candidate_order_preserves_exact_rows(self):
        left, right = [], []
        for i in range(192):
            angle = (i + 0.25) * (2.0 * math.pi / 192)
            a = (0.5 * math.cos(angle), 0.5 * math.sin(angle), 0.0)
            b = (-a[0], -a[1], 0.0)
            left.append(edge(a, b))
            right.append(edge(b, a) if i % 2 else edge(a, b))
        rng = random.Random(911)
        rng.shuffle(right)
        expected = seam_adjacency_linear(left, right)
        self.assertEqual(seam_adjacency_bucket_sort(left, right), expected)
        self.assertEqual(seam_adjacency_bucket_merge(left, right), expected)

    def test_08_deterministic_repeated_calls(self):
        left = [edge((0, i*0.01, 0), (0, i*0.01+0.002, 1)) for i in range(100)]
        right = list(reversed(left))
        first_sort = seam_adjacency_bucket_sort(left, right)
        first_merge = seam_adjacency_bucket_merge(left, right)
        for _ in range(5):
            self.assertEqual(seam_adjacency_bucket_sort(left, right), first_sort)
            self.assertEqual(seam_adjacency_bucket_merge(left, right), first_merge)
        self.assertEqual(first_sort, first_merge)


if __name__ == "__main__":
    unittest.main(verbosity=2)
