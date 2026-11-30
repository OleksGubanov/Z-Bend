from __future__ import annotations

import math
import random
import unittest
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from research.d08_seam_certificate import has_unique_perfect_matching
from research.d08_seam_spatial_index import (
    EPS,
    seam_adjacency_linear,
    seam_adjacency_spatial,
    unique_island_seams_spatial,
    unique_seam_bijection_spatial,
)


def edge(a, b):
    return (tuple(a), tuple(b))


def make_island_case(island_count: int, cuts: int, seed: int = 9001):
    rng = random.Random(seed + island_count * 101 + cuts * 1009)
    left_islands = []
    right_islands = []
    edge_count = max(8, cuts * 4)
    for island in range(island_count):
        base_y = island * 4.0
        left = []
        right = []
        for index in range(edge_count):
            y = base_y + index * 0.02
            z = (index % 7) * 0.003
            a = (0.0, y, z)
            b = (0.0, y + 0.006, 0.5 + (index % 5) * 0.004)
            left.append(edge(a, b))
            jitter = lambda: rng.uniform(-0.2 * EPS, 0.2 * EPS)
            aa = (a[0] + jitter(), a[1] + jitter(), a[2] + jitter())
            bb = (b[0] + jitter(), b[1] + jitter(), b[2] + jitter())
            right.append(edge(bb, aa) if index % 2 else edge(aa, bb))
        rng.shuffle(right)
        left_islands.append(left)
        right_islands.append(right)
    return left_islands, right_islands


class SpatialSeamTests(unittest.TestCase):
    def test_01_exact_adjacency_matches_linear_on_2000_deterministic_sets(self):
        rng = random.Random(20261130)
        checked = 0
        eps_values = (1e-6, 1e-5, 1e-3, 0.0, -1e-6, float("nan"))
        for case in range(2000):
            count = rng.randrange(0, 28)
            eps = eps_values[case % len(eps_values)]
            left = []
            right = []
            for _ in range(count):
                a = tuple(rng.uniform(-100.0, 100.0) for _ in range(3))
                b = tuple(rng.uniform(-100.0, 100.0) for _ in range(3))
                left.append(edge(a, b))
                mode = rng.randrange(5)
                if mode == 0:
                    candidate = edge(a, b)
                elif mode == 1:
                    candidate = edge(b, a)
                elif mode in (2, 3) and math.isfinite(eps) and eps > 0.0:
                    aa = tuple(a[k] + rng.uniform(-0.3, 0.3) * eps for k in range(3))
                    bb = tuple(b[k] + rng.uniform(-0.3, 0.3) * eps for k in range(3))
                    candidate = edge(aa, bb)
                else:
                    aa = tuple(rng.uniform(-100.0, 100.0) for _ in range(3))
                    bb = tuple(rng.uniform(-100.0, 100.0) for _ in range(3))
                    candidate = edge(aa, bb)
                right.append(candidate)
            rng.shuffle(right)
            self.assertEqual(
                seam_adjacency_spatial(left, right, eps=eps),
                seam_adjacency_linear(left, right, eps=eps),
                msg=f"case={case}, eps={eps}",
            )
            checked += 1
        self.assertEqual(checked, 2000)

    def test_02_eps_boundary_and_negative_cell_boundary(self):
        left = [edge((0.0, 0.0, 0.0), (0.0, 1.0, 0.0))]
        right = [edge((0.0, -EPS, 0.0), (0.0, 1.0 + EPS, 0.0))]
        self.assertEqual(seam_adjacency_spatial(left, right), [[0]])
        left = [edge((-EPS, -1.0, 0.0), (-EPS, 1.0, 0.0))]
        right = [edge((0.0, -1.0, 0.0), (0.0, 1.0, 0.0))]
        self.assertEqual(seam_adjacency_spatial(left, right), [[0]])

    def test_03_midpoint_collision_is_filtered_by_both_endpoints(self):
        left = [edge((-1.0, 0.0, 0.0), (1.0, 0.0, 0.0))]
        right = [edge((0.0, -1.0, 0.0), (0.0, 1.0, 0.0))]
        self.assertEqual(seam_adjacency_spatial(left, right), [[]])
        self.assertFalse(unique_seam_bijection_spatial(left, right))

    def test_04_unsafe_scaled_coordinates_fall_back_without_losing_matches(self):
        left = [edge((1e12, 0.0, 0.0), (1e12, 1.0, 0.0))]
        right = [edge((1e12, 0.0, 0.0), (1e12, 1.0, 0.0))]
        self.assertEqual(seam_adjacency_spatial(left, right, eps=1e-12), [[0]])
        self.assertEqual(
            seam_adjacency_spatial(left, right, eps=1e-12),
            seam_adjacency_linear(left, right, eps=1e-12),
        )

    def test_05_nonfinite_coordinates_and_epsilon_fallback(self):
        left = [edge((0.0, 0.0, 0.0), (0.0, 1.0, 0.0))]
        for right in (
            [edge((float("nan"), 0.0, 0.0), (0.0, 1.0, 0.0))],
            [edge((float("inf"), 0.0, 0.0), (0.0, 1.0, 0.0))],
        ):
            self.assertEqual(
                seam_adjacency_spatial(left, right),
                seam_adjacency_linear(left, right),
            )
        for eps in (0.0, -EPS, float("nan"), float("inf"), 1e-320):
            self.assertEqual(
                seam_adjacency_spatial(left, left, eps=eps),
                seam_adjacency_linear(left, left, eps=eps),
            )

    def test_06_empty_mismatch_and_duplicate_ambiguity(self):
        self.assertTrue(unique_seam_bijection_spatial([], []))
        self.assertFalse(unique_seam_bijection_spatial([edge((0, 0, 0), (0, 1, 0))], []))
        e = edge((0, 0, 0), (0, 1, 0))
        self.assertFalse(unique_seam_bijection_spatial([e, e], [e, e]))

    def test_07_island_seams_match_linear_for_1_4_8_16_islands_and_1_4_8_12_24_cuts(self):
        checked = 0
        for islands in (1, 4, 8, 16):
            for cuts in (1, 4, 8, 12, 24):
                left, right = make_island_case(islands, cuts)
                expected = all(
                    has_unique_perfect_matching(seam_adjacency_linear(a, b))
                    for a, b in zip(left, right)
                )
                self.assertTrue(expected, (islands, cuts))
                self.assertEqual(
                    unique_island_seams_spatial(left, right), expected, (islands, cuts)
                )
                self.assertEqual(len(left), islands)
                checked += 1
        self.assertEqual(checked, 20)


    def test_09_broad_scale_random_sets_match_linear_reference(self):
        rng = random.Random(12345)
        checked = 0
        for case in range(1000):
            count = rng.randrange(0, 18)
            scale = 10.0 ** rng.randint(-50, 50)
            eps = 10.0 ** rng.randint(-50, 25)
            left = []
            right = []
            for _ in range(count):
                a = tuple(scale * rng.uniform(-2.0, 2.0) for _ in range(3))
                b = tuple(scale * rng.uniform(-2.0, 2.0) for _ in range(3))
                left.append(edge(a, b))
                mode = rng.randrange(4)
                if mode == 0:
                    candidate = edge(a, b)
                elif mode == 1:
                    candidate = edge(b, a)
                elif mode == 2:
                    aa = tuple(a[k] + rng.uniform(-0.3, 0.3) * eps for k in range(3))
                    bb = tuple(b[k] + rng.uniform(-0.3, 0.3) * eps for k in range(3))
                    candidate = edge(aa, bb)
                else:
                    aa = tuple(scale * rng.uniform(-2.0, 2.0) for _ in range(3))
                    bb = tuple(scale * rng.uniform(-2.0, 2.0) for _ in range(3))
                    candidate = edge(aa, bb)
                right.append(candidate)
            rng.shuffle(right)
            self.assertEqual(
                seam_adjacency_spatial(left, right, eps=eps),
                seam_adjacency_linear(left, right, eps=eps),
                msg=f"broad-scale case={case}, scale={scale}, eps={eps}",
            )
            checked += 1
        self.assertEqual(checked, 1000)

    def test_08_islands_are_never_pooled_and_validity_is_sticky(self):
        e = edge((0.0, 0.0, 0.0), (0.0, 1.0, 0.0))
        # Identical coordinates in separate islands are certified separately.
        self.assertTrue(unique_island_seams_spatial([[e], [e]], [[e], [e]]))
        self.assertFalse(unique_island_seams_spatial([[e], [e]], [[e], []]))
        self.assertFalse(unique_island_seams_spatial([[e]], [[e], [e]]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
