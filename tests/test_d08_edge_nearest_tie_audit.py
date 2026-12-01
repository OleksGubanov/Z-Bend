import math
import random
import unittest
from fractions import Fraction

from research.d08_edge_nearest_tie_audit import (
    EPS32, f32, exact_point_segment_distance_sq, exact_nearest_indices,
    midpoint_f32, within_eps, audit_nearest_ties, symmetric_parallel_fixture,
    crossing_fixture,
)


class ExactDistanceTests(unittest.TestCase):
    def test_point_segment_distance_is_symmetric_under_reversal(self):
        p = (f32(.31), f32(2e-7), f32(-3e-7))
        a = (f32(-2), f32(0), f32(0))
        b = (f32(3), f32(0), f32(0))
        self.assertEqual(exact_point_segment_distance_sq(p, a, b),
                         exact_point_segment_distance_sq(p, b, a))

    def test_endpoint_and_degenerate_regions(self):
        p = (f32(0), f32(EPS32), f32(0))
        a = (f32(0), f32(0), f32(0))
        b = (f32(1), f32(0), f32(0))
        self.assertEqual(exact_point_segment_distance_sq(p, a, a),
                         exact_point_segment_distance_sq(p, a, b))
        self.assertTrue(within_eps(p, a, a))

    def test_exact_nearest_unique(self):
        p = (f32(.5), f32(.25), f32(0))
        segs = (((0., 0., 0.), (1., 0., 0.)),
                ((0., 1., 0.), (1., 1., 0.)))
        _, nearest = exact_nearest_indices(p, segs)
        self.assertEqual(nearest, (0,))

    def test_exact_symmetric_parallel_tie(self):
        a, b, segs = symmetric_parallel_fixture(EPS32 * .25)
        midpoint = midpoint_f32(a, b)
        distance, nearest = exact_nearest_indices(midpoint, segs)
        self.assertEqual(nearest, (0, 1))
        self.assertEqual(distance, Fraction(f32(EPS32 * .25)) ** 2)

    def test_distinct_birth_ids_make_tie_ambiguous(self):
        a, b, segs = symmetric_parallel_fixture(EPS32 * .25)
        result = audit_nearest_ties(a, b, segs, (5, 9), cut_value=0.)
        self.assertTrue(result["ambiguous_lineage"])
        self.assertEqual(result["births"], (5, 9))
        self.assertTrue(all(x["inherited"] for x in result["outcomes"]))

    def test_same_birth_ids_make_tie_semantically_stable(self):
        a, b, segs = symmetric_parallel_fixture(EPS32 * .25)
        result = audit_nearest_ties(a, b, segs, (5, 5), cut_value=0.)
        self.assertFalse(result["ambiguous_lineage"])
        self.assertEqual(result["births"], (5,))

    def test_crossing_tie_can_change_inherited_to_unknown(self):
        a, b, segs = crossing_fixture()
        result = audit_nearest_ties(a, b, segs, (5, 9), cut_value=0.)
        self.assertEqual(result["nearest_indices"], (0, 1))
        self.assertTrue(result["ambiguous_lineage"])
        self.assertEqual(result["births"], (-1, 5))

    def test_crossing_tie_can_be_ambiguous_even_with_same_birth_id(self):
        a, b, segs = crossing_fixture()
        result = audit_nearest_ties(a, b, segs, (5, 5), cut_value=0.)
        self.assertTrue(result["ambiguous_lineage"])
        self.assertEqual(result["births"], (-1, 5))

    def test_midpoint_rounding_is_explicit(self):
        a = (f32(2**24), 0., 0.)
        b = (f32(2**24 + 2), 0., 0.)
        self.assertEqual(midpoint_f32(a, b)[0], f32(2**24))

    def test_nonfinite_rejected(self):
        with self.assertRaises(ValueError):
            exact_point_segment_distance_sq((math.inf, 0, 0), (0,0,0), (1,0,0))

    def test_seeded_exact_fraction_crosscheck(self):
        rng = random.Random(2026120112)
        for _ in range(5000):
            scale = math.ldexp(1.0, rng.randint(-40, 40))
            point = tuple(f32(rng.uniform(-2, 2) * scale) for _ in range(3))
            a = tuple(f32(rng.uniform(-2, 2) * scale) for _ in range(3))
            b = tuple(f32(a[i] + rng.uniform(-2, 2) * scale) for i in range(3))
            P = [Fraction(f32(x)) for x in point]
            A = [Fraction(f32(x)) for x in a]
            B = [Fraction(f32(x)) for x in b]
            u = [P[i] - A[i] for i in range(3)]
            v = [B[i] - A[i] for i in range(3)]
            vv = sum(x*x for x in v)
            dot = sum(u[i]*v[i] for i in range(3))
            if vv == 0 or dot <= 0:
                expected = sum(x*x for x in u)
            elif dot >= vv:
                w = [P[i] - B[i] for i in range(3)]
                expected = sum(x*x for x in w)
            else:
                cross = (u[1]*v[2]-u[2]*v[1],
                         u[2]*v[0]-u[0]*v[2],
                         u[0]*v[1]-u[1]*v[0])
                expected = sum(x*x for x in cross) / vv
            self.assertEqual(exact_point_segment_distance_sq(point, a, b), expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
