import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))
import layout_adjacency_reuse as subject


class LayoutAdjacencyReuseTests(unittest.TestCase):
    def test_exact_equivalence_on_1000_deterministic_dags(self):
        self.assertEqual(subject.run_equivalence_matrix(), 1000)

    def test_empty_graph_matches_source_contract(self):
        rc, rd = subject.layout_columns_reference([], [])
        cc, cd, incoming, outgoing = subject.layout_columns_candidate([], [])
        self.assertEqual(rc, [[]])
        self.assertEqual((rc, rd), (cc, cd))
        self.assertEqual(subject.layout_centers_reference(rc, rd, {}, []),
                         subject.layout_centers_candidate(cc, cd, {}, incoming, outgoing))

    def test_isolated_nodes_match_source_contract(self):
        names, edges = ["a", "b", "c", "d"], []
        heights = {"a": 80.0, "b": 90.0, "c": 100.0, "d": 110.0}
        rc, rd = subject.layout_columns_reference(names, edges)
        cc, cd, inc, out = subject.layout_columns_candidate(names, edges)
        self.assertEqual((rc, rd), (cc, cd))
        self.assertEqual(subject.layout_centers_reference(rc, rd, heights, edges),
                         subject.layout_centers_candidate(cc, cd, heights, inc, out))

    def test_duplicate_edges_are_deduplicated_identically(self):
        names = ["a", "b", "c", "d"]
        edges = [("a", "b"), ("a", "b"), ("b", "c"), ("a", "d"), ("b", "c")]
        heights = {name: 100.0 for name in names}
        rc, rd = subject.layout_columns_reference(names, edges)
        cc, cd, inc, out = subject.layout_columns_candidate(names, edges)
        self.assertEqual((rc, rd), (cc, cd))
        self.assertEqual(subject.layout_centers_reference(rc, rd, heights, edges),
                         subject.layout_centers_candidate(cc, cd, heights, inc, out))

    def test_cycles_fail_closed_in_both_paths(self):
        names, edges = ["a", "b", "c"], [("a", "b"), ("b", "c"), ("c", "a")]
        with self.assertRaises(subject.BuildError):
            subject.layout_columns_reference(names, edges)
        with self.assertRaises(subject.BuildError):
            subject.layout_columns_candidate(names, edges)

    def test_missing_height_fails_equally(self):
        names, edges = ["a", "b"], [("a", "b")]
        rc, rd = subject.layout_columns_reference(names, edges)
        cc, cd, inc, out = subject.layout_columns_candidate(names, edges)
        with self.assertRaises(KeyError):
            subject.layout_centers_reference(rc, rd, {"a": 80.0}, edges)
        with self.assertRaises(KeyError):
            subject.layout_centers_candidate(cc, cd, {"a": 80.0}, inc, out)


if __name__ == "__main__":
    unittest.main()
