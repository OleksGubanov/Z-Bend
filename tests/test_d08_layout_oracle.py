from __future__ import annotations

import pathlib
import random
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from research.d08_layout_oracle import layout_centers, layout_columns  # noqa: E402


class LayoutColumnTests(unittest.TestCase):
    def test_01_random_dags_preserve_forward_edges_and_nonnegative_depth(self):
        rng = random.Random(20261130)
        checked = 0
        for _ in range(5000):
            n = rng.randint(1, 80)
            topo = list(range(n))
            rng.shuffle(topo)
            position = {node: i for i, node in enumerate(topo)}
            names = [f"N{node}" for node in range(n)]
            density = rng.choice((0.02, 0.05, 0.12, 0.25, 0.5))
            edges = []
            for a in range(n):
                for b in range(n):
                    if position[a] < position[b] and rng.random() < density:
                        edges.append((f"N{a}", f"N{b}"))
            columns, depth = layout_columns(names, edges)
            self.assertTrue(all(value >= 0 for value in depth.values()))
            self.assertTrue(all(depth[a] < depth[b] for a, b in edges))
            flattened = [name for column in columns for name in column]
            self.assertEqual(len(flattened), n)
            self.assertEqual(set(flattened), set(names))
            self.assertTrue(all(depth[name] == col for col, column in enumerate(columns)
                                for name in column))
            checked += 1
        self.assertEqual(checked, 5000)

    def test_02_cycle_is_rejected(self):
        with self.assertRaises(ValueError):
            layout_columns(["A", "B", "C"], [("A", "B"), ("B", "C"), ("C", "A")])

    def test_03_unknown_endpoint_is_rejected(self):
        with self.assertRaises(ValueError):
            layout_columns(["A", "B"], [("A", "C")])

    def test_04_duplicate_names_are_rejected(self):
        with self.assertRaises(ValueError):
            layout_columns(["A", "A"], [])

    def test_05_empty_and_isolated_graphs_are_stable(self):
        self.assertEqual(layout_columns([], []), ([[]], {}))
        columns, depth = layout_columns(["A", "B", "C"], [])
        self.assertEqual(depth, {"A": 0, "B": 0, "C": 0})
        self.assertEqual(set(columns[0]), {"A", "B", "C"})


class LayoutCenterTests(unittest.TestCase):
    def test_06_random_columns_never_overlap_after_center_alignment(self):
        rng = random.Random(731)
        for _ in range(1000):
            n = rng.randint(2, 60)
            topo = list(range(n))
            rng.shuffle(topo)
            position = {node: i for i, node in enumerate(topo)}
            names = [f"N{node}" for node in range(n)]
            edges = [
                (f"N{a}", f"N{b}")
                for a in range(n) for b in range(n)
                if position[a] < position[b] and rng.random() < 0.08
            ]
            columns, depth = layout_columns(names, edges)
            heights = {name: rng.uniform(40, 240) for name in names}
            centers = layout_centers(columns, depth, heights, edges)
            for column in columns:
                for upper, lower in zip(column, column[1:]):
                    minimum = heights[upper] / 2 + 64 + heights[lower] / 2
                    self.assertGreaterEqual(centers[lower] - centers[upper] + 1e-8, minimum)

    def test_07_linked_columns_have_distinct_depths(self):
        columns, depth = layout_columns(["A", "B", "C"], [("A", "B"), ("A", "C")])
        centers = layout_centers(columns, depth, {"A": 80, "B": 90, "C": 110},
                                 [("A", "B"), ("A", "C")])
        self.assertEqual(set(centers), {"A", "B", "C"})
        self.assertLess(depth["A"], depth["B"])
        self.assertLess(depth["A"], depth["C"])


if __name__ == "__main__":
    unittest.main()
