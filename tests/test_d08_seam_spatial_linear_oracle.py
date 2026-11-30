from __future__ import annotations

import math
import random
import unittest

from research.d08_seam_spatial_index import (
    EPS,
    seam_adjacency_linear,
    seam_adjacency_spatial,
)
from research.d08_seam_spatial_streaming import seam_adjacency_spatial_streaming


def edge(a, b):
    return (tuple(a), tuple(b))


def step_toward_positive(value: float, steps: int) -> float:
    for _ in range(steps):
        value = math.nextafter(value, math.inf)
    return value


class IndependentLinearOracleTests(unittest.TestCase):
    def test_01_seeded_random_cases_match_independent_linear_oracle(self):
        rng = random.Random(0xD08B2026)
        eps_values = (
            1e-6,
            1e-12,
            1e-4,
            1e-9,
            0.0,
            -1e-6,
            float("nan"),
            float("inf"),
            1e-320,
        )
        for case in range(20_000):
            eps = eps_values[case % len(eps_values)]
            scale = 10.0 ** rng.randint(-12, 4)
            count = rng.randrange(0, 18)
            left, right = [], []
            for _ in range(count):
                a = tuple(scale * rng.uniform(-2.0, 2.0) for _ in range(3))
                b = tuple(scale * rng.uniform(-2.0, 2.0) for _ in range(3))
                left.append(edge(a, b))
                mode = rng.randrange(5)
                if mode == 0:
                    candidate = edge(a, b)
                elif mode == 1:
                    candidate = edge(b, a)
                elif math.isfinite(eps) and eps > 0.0 and mode in (2, 3):
                    # Each 3D endpoint displacement is strictly below EPS.
                    aa = tuple(a[k] + rng.uniform(-0.45, 0.45) * eps for k in range(3))
                    bb = tuple(b[k] + rng.uniform(-0.45, 0.45) * eps for k in range(3))
                    candidate = edge(aa, bb)
                else:
                    aa = tuple(scale * rng.uniform(-2.0, 2.0) for _ in range(3))
                    bb = tuple(scale * rng.uniform(-2.0, 2.0) for _ in range(3))
                    candidate = edge(aa, bb)
                right.append(candidate)
            rng.shuffle(right)

            expected = seam_adjacency_linear(left, right, eps=eps)
            self.assertEqual(
                seam_adjacency_spatial(left, right, eps=eps),
                expected,
                msg=f"midpoint spatial mismatch: case={case}, eps={eps}, scale={scale}",
            )
            self.assertEqual(
                seam_adjacency_spatial_streaming(left, right, eps=eps),
                expected,
                msg=f"streaming spatial mismatch: case={case}, eps={eps}, scale={scale}",
            )

    def test_02_near_scaled_limit_adversarial_midpoints_match_linear(self):
        rng = random.Random(0x53A11)
        eps = EPS
        bound = (2.0 * eps) * (2**50)
        positive_cases = 0
        negative_cases = 0

        for case in range(50_000):
            # Stay inside the documented scaled-coordinate safety bound while
            # stressing midpoint rounding near its largest accepted magnitude.
            base = bound - rng.uniform(1e-4, 1e-2)
            edge_dx = rng.uniform(-0.8, 0.8) * eps
            a0 = (base, 0.0, 0.0)
            a1 = (base + edge_dx, 1.0, 0.0)

            if case % 2 == 0:
                # One or two exact ULP steps plus 0.1*EPS in Y stay within EPS.
                steps = 1 + (case % 4 == 2)
                positive_cases += 1
            else:
                # Three or four exact ULP steps exceed EPS even after rounding.
                steps = 3 + (case % 4 == 3)
                negative_cases += 1

            b0 = (step_toward_positive(a0[0], steps), 0.1 * eps, 0.0)
            b1 = (step_toward_positive(a1[0], steps), 1.0 + 0.1 * eps, 0.0)
            if case % 4 in (2, 3):
                right_edge = edge(b1, b0)
            else:
                right_edge = edge(b0, b1)

            left = [edge(a0, a1)]
            right = [right_edge]
            expected = seam_adjacency_linear(left, right, eps=eps)
            if case % 2 == 0:
                self.assertEqual(expected, [[0]])
            else:
                self.assertEqual(expected, [[]])
            self.assertEqual(seam_adjacency_spatial(left, right, eps=eps), expected)
            self.assertEqual(seam_adjacency_spatial_streaming(left, right, eps=eps), expected)

        self.assertEqual(positive_cases, 25_000)
        self.assertEqual(negative_cases, 25_000)

    def test_03_eps_axis_boundaries_and_endpoint_order(self):
        eps = EPS
        values = (
            -eps,
            math.nextafter(-eps, -math.inf),
            0.0,
            eps,
            math.nextafter(eps, math.inf),
        )
        for dx in values:
            for dy in values:
                left = [edge((0.0, 0.0, 0.0), (1.0, 1.0, 1.0))]
                right = [edge((dx, dy, 0.0), (1.0 + dx, 1.0 + dy, 1.0))]
                expected = seam_adjacency_linear(left, right, eps=eps)
                self.assertEqual(seam_adjacency_spatial(left, right, eps=eps), expected)
                self.assertEqual(seam_adjacency_spatial_streaming(left, right, eps=eps), expected)


    def test_04_overlapping_island_adjacency_is_not_pooled(self):
        base_edge = edge((0.0, 0.0, 0.0), (0.0, 1.0, 0.0))
        for island_count in (1, 4, 8, 16):
            left_islands = [[base_edge] for _ in range(island_count)]
            right_islands = [[base_edge] for _ in range(island_count)]

            per_island = []
            for left, right in zip(left_islands, right_islands):
                expected = seam_adjacency_linear(left, right, eps=EPS)
                spatial = seam_adjacency_spatial(left, right, eps=EPS)
                streamed = seam_adjacency_spatial_streaming(left, right, eps=EPS)
                self.assertEqual(spatial, expected)
                self.assertEqual(streamed, expected)
                per_island.append(streamed)
            self.assertEqual(per_island, [[[0]] for _ in range(island_count)])

            # If identical island-local seams were incorrectly pooled, every
            # left edge would match every right edge across island boundaries.
            pooled = seam_adjacency_linear(
                [base_edge for _ in range(island_count)],
                [base_edge for _ in range(island_count)],
                eps=EPS,
            )
            if island_count > 1:
                self.assertEqual(pooled, [list(range(island_count)) for _ in range(island_count)])

            # One invalid island must remain invalid regardless of its position.
            broken_right = [list(edges) for edges in right_islands]
            broken_right[island_count // 2] = [edge((0.0, 2.0 * EPS, 0.0), (0.0, 1.0 + 2.0 * EPS, 0.0))]
            # Host-only sticky boolean fold; this does not instantiate a GN accumulator.
            validity = []
            for left, right in zip(left_islands, broken_right):
                adjacency = seam_adjacency_spatial_streaming(left, right, eps=EPS)
                self.assertEqual(adjacency, seam_adjacency_linear(left, right, eps=EPS))
                validity.append(adjacency is not None and all(bool(row) for row in adjacency))
            self.assertEqual(sum(validity), island_count - 1)
            self.assertFalse(all(validity))
            self.assertFalse(all(reversed(validity)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
