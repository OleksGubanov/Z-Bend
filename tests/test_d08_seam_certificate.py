from __future__ import annotations

import itertools
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from research.d08_seam_certificate import has_unique_perfect_matching, unique_seam_bijection_linear


def edge(x0, y0, x1, y1):
    return ((x0, y0, 0.0), (x1, y1, 0.0))


def brute_unique(adjacency):
    n = len(adjacency)
    matches = sum(all(p[i] in adjacency[i] for i in range(n))
                  for p in itertools.permutations(range(n)))
    return matches == 1


def legacy_unique(left, right, eps=1e-6):
    if len(left) != len(right):
        return False
    n = len(left)
    if not n:
        return True
    def close(a, b):
        return sum((a[k] - b[k]) ** 2 for k in range(3)) ** 0.5 <= eps
    adjacency = [
        [j for j, e in enumerate(right)
         if ((close(a[0], e[0]) and close(a[1], e[1]))
             or (close(a[0], e[1]) and close(a[1], e[0])))]
        for a in left
    ]
    def perfect(blocked=None):
        matched = {}
        def augment(i, seen):
            for j in adjacency[i]:
                if blocked == (i, j) or j in seen:
                    continue
                seen.add(j)
                old = matched.get(j)
                if old is None or augment(old, seen):
                    matched[j] = i
                    return True
            return False
        for i in range(n):
            if not augment(i, set()):
                return None
        return {i: j for j, i in matched.items()}
    if any(not row for row in adjacency):
        return False
    match = perfect()
    return match is not None and all(
        perfect((i, j)) is None for i, j in match.items()
    )


class SeamCertificateTests(unittest.TestCase):
    def test_01_exhaustive_graphs_sizes_one_through_four(self):
        checked = 0
        for n in range(1, 5):
            for mask in range(1 << (n * n)):
                graph = [[j for j in range(n) if mask & (1 << (i * n + j))]
                         for i in range(n)]
                self.assertEqual(has_unique_perfect_matching(graph), brute_unique(graph))
                checked += 1
        self.assertEqual(checked, 66066)

    def test_02_duplicate_entries_are_deduplicated(self):
        self.assertTrue(has_unique_perfect_matching([[0, 0], [0, 1, 1]]))
        self.assertFalse(has_unique_perfect_matching([[0, 1, 1], [0, 1]]))

    def test_03_invalid_right_index_fails_closed(self):
        with self.assertRaises(ValueError):
            has_unique_perfect_matching([[0, 2], [1]])

    def test_04_empty_graph_has_one_empty_matching(self):
        self.assertTrue(has_unique_perfect_matching([]))

    def test_05_triangular_unique_graph(self):
        self.assertTrue(has_unique_perfect_matching([list(range(i + 1)) for i in range(64)]))

    def test_06_complete_graph_is_ambiguous(self):
        self.assertFalse(has_unique_perfect_matching([list(range(16)) for _ in range(16)]))

    def test_07_geometry_adapter_matches_legacy_fixtures(self):
        e = edge(0, 0, 0, 1)
        cases = [
            ([], []),
            ([e], [e]),
            ([e], [edge(0, 1, 0, 0)]),
            ([edge(0, 0, 0, 1), edge(0, 1, 0, 2)],
             [edge(0, 1, 0, 2), edge(0, 0, 0, 1)]),
            ([e, e], [e, e]),
            ([e], [edge(0, 0, 0, 1 + 2e-6)]),
            ([e], [edge(0, 0, 0, 1 + 1e-6)]),
        ]
        for left, right in cases:
            self.assertEqual(unique_seam_bijection_linear(left, right),
                             legacy_unique(left, right))

    def test_08_count_mismatch_and_eps_are_respected(self):
        e = edge(0, 0, 0, 1)
        self.assertFalse(unique_seam_bijection_linear([e], []))
        self.assertFalse(unique_seam_bijection_linear([e], [edge(0, 0, 0, 1 + 2e-6)]))
        self.assertTrue(unique_seam_bijection_linear([e], [edge(0, 0, 0, 1 + 1e-6)]))


if __name__ == "__main__":
    unittest.main()
