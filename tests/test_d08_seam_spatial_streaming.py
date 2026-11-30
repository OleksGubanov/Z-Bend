from __future__ import annotations

import math
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from research.d08_seam_spatial_index import EPS, seam_adjacency_spatial
from research.d08_seam_spatial_streaming import seam_adjacency_spatial_streaming


def edge(a, b):
    return (tuple(a), tuple(b))


class StreamingSpatialTests(unittest.TestCase):
    def test_01_exact_adjacency_matches_original_on_10000_seeded_sets(self):
        rng = random.Random(0xD08A11)
        eps_values = (EPS, 1e-12, 1e-4, 0.0, -EPS, float("nan"), float("inf"), 1e-320)
        for case in range(10000):
            count = rng.randrange(0, 25)
            eps = eps_values[case % len(eps_values)]
            scale = 10.0 ** rng.randint(-12, 12)
            left, right = [], []
            for _ in range(count):
                a = tuple(scale * rng.uniform(-2.0, 2.0) for _ in range(3))
                b = tuple(scale * rng.uniform(-2.0, 2.0) for _ in range(3))
                left.append(edge(a, b))
                mode = rng.randrange(6)
                if mode == 0:
                    candidate = edge(a, b)
                elif mode == 1:
                    candidate = edge(b, a)
                elif mode in (2, 3) and math.isfinite(eps) and eps > 0.0:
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
                seam_adjacency_spatial_streaming(left, right, eps=eps),
                seam_adjacency_spatial(left, right, eps=eps),
                msg=f"case={case}, eps={eps}, scale={scale}",
            )

    def test_02_eps_negative_and_scaled_limit_boundaries(self):
        left = [edge((0.0, 0.0, 0.0), (0.0, 1.0, 0.0))]
        right = [edge((0.0, -EPS, 0.0), (0.0, 1.0 + EPS, 0.0))]
        self.assertEqual(
            seam_adjacency_spatial_streaming(left, right),
            seam_adjacency_spatial(left, right),
        )
        bound = (2.0 * EPS) * (2**50)
        left = [edge((bound, -1.0, 0.0), (bound, 1.0, 0.0))]
        right = [edge((bound, -1.0, 0.0), (bound, 1.0, 0.0))]
        self.assertEqual(
            seam_adjacency_spatial_streaming(left, right),
            seam_adjacency_spatial(left, right),
        )
        beyond = math.nextafter(bound, math.inf)
        left = [edge((beyond, 0.0, 0.0), (beyond, 1.0, 0.0))]
        right = [edge((beyond, 0.0, 0.0), (beyond, 1.0, 0.0))]
        self.assertEqual(
            seam_adjacency_spatial_streaming(left, right),
            seam_adjacency_spatial(left, right),
        )

    def test_03_nonfinite_and_unsafe_values_follow_linear_fallback(self):
        base = [edge((0.0, 0.0, 0.0), (0.0, 1.0, 0.0))]
        for right in (
            [edge((float("nan"), 0.0, 0.0), (0.0, 1.0, 0.0))],
            [edge((float("inf"), 0.0, 0.0), (0.0, 1.0, 0.0))],
        ):
            self.assertEqual(
                seam_adjacency_spatial_streaming(base, right),
                seam_adjacency_spatial(base, right),
            )
        unsafe = [edge((1e12, 0.0, 0.0), (1e12, 1.0, 0.0))]
        self.assertEqual(
            seam_adjacency_spatial_streaming(unsafe, unsafe, eps=1e-12),
            seam_adjacency_spatial(unsafe, unsafe, eps=1e-12),
        )

    def test_04_empty_and_mismatched_inputs(self):
        self.assertEqual(seam_adjacency_spatial_streaming([], []), [])
        one = [edge((0, 0, 0), (0, 1, 0))]
        self.assertIsNone(seam_adjacency_spatial_streaming(one, []))

    def test_05_island_partition_is_independent_for_1_4_8_16(self):
        edge_value = edge((0.0, 0.0, 0.0), (0.0, 1.0, 0.0))
        for island_count in (1, 4, 8, 16):
            left = [[edge_value] for _ in range(island_count)]
            right = [[edge_value] for _ in range(island_count)]
            for a, b in zip(left, right):
                self.assertEqual(
                    seam_adjacency_spatial_streaming(a, b),
                    seam_adjacency_spatial(a, b),
                )
        # A duplicate in one island cannot be borrowed from a neighbor.
        self.assertEqual(
            seam_adjacency_spatial_streaming([edge_value, edge_value], [edge_value, edge_value]),
            seam_adjacency_spatial([edge_value, edge_value], [edge_value, edge_value]),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
