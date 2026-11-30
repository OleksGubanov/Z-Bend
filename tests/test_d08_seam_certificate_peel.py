from __future__ import annotations

import itertools
import random
import unittest

from research.d08_seam_certificate import (
    has_unique_perfect_matching,
    unique_seam_bijection_linear,
)
from research.d08_seam_certificate_peel import (
    has_unique_perfect_matching_peel,
    unique_seam_bijection_peel,
)


def brute_unique(adjacency):
    n = len(adjacency)
    if n == 0:
        return True
    rows = [set(row) for row in adjacency]
    if any(not row for row in rows):
        return False
    count = 0
    for permutation in itertools.permutations(range(n)):
        if all(permutation[left] in rows[left] for left in range(n)):
            count += 1
            if count > 1:
                return False
    return count == 1


def island_graph(kind, islands, per_island):
    n = islands * per_island
    rows = [[] for _ in range(n)]
    for island in range(islands):
        base = island * per_island
        for local in range(per_island):
            if kind == "unique_chain":
                rows[base + local] = (
                    [base + local]
                    if local == 0
                    else [base + local - 1, base + local]
                )
            elif kind == "ambiguous_cycle":
                rows[base + local] = [
                    base + local,
                    base + ((local + 1) % per_island),
                ]
            else:
                raise ValueError(kind)
    return rows


class PeelCertificateTests(unittest.TestCase):
    def test_fixed_graphs_and_invalid_ids(self):
        cases = [
            ([], True),
            ([[0]], True),
            ([[0, 1], [1]], True),
            ([[0], [0]], False),
            ([[0, 1], [0, 1]], False),
            ([[0], []], False),
            ([[0, 0, 1], [1, 1]], True),
            ([[0, 1, 0], [0, 1]], False),
        ]
        for graph, expected in cases:
            with self.subTest(graph=graph):
                self.assertEqual(has_unique_perfect_matching_peel(graph), expected)
                self.assertEqual(has_unique_perfect_matching(graph), expected)
        with self.assertRaises(ValueError):
            has_unique_perfect_matching_peel([[1]])
        with self.assertRaises(ValueError):
            has_unique_perfect_matching_peel([[-1]])

    def test_exhaustive_all_square_graphs_through_four_vertices(self):
        cases = 0
        for n in range(1, 5):
            for mask in range(1 << (n * n)):
                graph = [
                    [right for right in range(n) if mask & (1 << (left * n + right))]
                    for left in range(n)
                ]
                expected = brute_unique(graph)
                self.assertEqual(has_unique_perfect_matching_peel(graph), expected)
                self.assertEqual(has_unique_perfect_matching(graph), expected)
                cases += 1
        self.assertEqual(cases, 66066)

    def test_random_graphs_against_reference(self):
        rng = random.Random(0xD08C38)
        cases = 0
        for n in range(1, 10):
            for _ in range(3000):
                probability = rng.random() * 0.9 + 0.05
                graph = [
                    [right for right in range(n) if rng.random() < probability]
                    for _left in range(n)
                ]
                self.assertEqual(
                    has_unique_perfect_matching_peel(graph),
                    has_unique_perfect_matching(graph),
                    msg=(n, graph),
                )
                cases += 1
        self.assertEqual(cases, 27000)

    def test_long_sparse_forced_chain_is_iterative(self):
        n = 4096
        graph = [[0]] + [[index - 1, index] for index in range(1, n)]
        self.assertTrue(has_unique_perfect_matching_peel(graph))

    def test_disconnected_one_four_eight_sixteen_islands(self):
        for islands in (1, 4, 8, 16):
            unique = island_graph("unique_chain", islands, 16)
            ambiguous = island_graph("ambiguous_cycle", islands, 16)
            self.assertTrue(has_unique_perfect_matching_peel(unique))
            self.assertTrue(has_unique_perfect_matching(unique))
            self.assertFalse(has_unique_perfect_matching_peel(ambiguous))
            self.assertFalse(has_unique_perfect_matching(ambiguous))
            for left, row in enumerate(unique):
                island = left // 16
                self.assertTrue(all(right // 16 == island for right in row))

    def test_geometry_adapter_preserves_endpoint_predicate(self):
        a = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0))
        b = ((0.0, 1.0, 0.0), (1.0, 1.0, 0.0))
        reversed_a = (a[1], a[0])
        self.assertTrue(unique_seam_bijection_peel([a, b], [b, reversed_a]))
        self.assertEqual(
            unique_seam_bijection_peel([a, b], [b, reversed_a]),
            unique_seam_bijection_linear([a, b], [b, reversed_a]),
        )
        self.assertFalse(unique_seam_bijection_peel([a, a], [a, a]))
        self.assertFalse(unique_seam_bijection_peel([a, a, b], [a, b, b]))
        shifted = ((0.0, 0.0, 2e-6), (1.0, 0.0, 2e-6))
        self.assertFalse(unique_seam_bijection_peel([a], [shifted]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
