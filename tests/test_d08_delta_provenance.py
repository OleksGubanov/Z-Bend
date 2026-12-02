import unittest
from research.d08_delta_provenance_audit import (
    Delta, DeltaRejected, Edge, Face, apply_delta, derive_delta, grid_snapshot,
    incidence_scan, make_nonmanifold_snapshot, make_snapshot, mutate_edge_rebind,
    replace_face_vertex, witness,
)

class DeltaProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.before = grid_snapshot(2)
        self.after = replace_face_vertex(self.before, 1, 999)
        self.delta = derive_delta(self.before, self.after)

    def test_exact_roundtrip_matches_full_scan(self):
        self.assertEqual(apply_delta(self.before, self.delta, self.after), incidence_scan(self.after))

    def test_canonical_witness_ignores_record_order(self):
        shuffled = make_snapshot(self.before.revision, reversed(self.before.vertices),
                                  reversed(self.before.edges), reversed(self.before.faces))
        self.assertEqual(witness(self.before), witness(shuffled))

    def test_missing_actual_after_is_rejected(self):
        with self.assertRaisesRegex(DeltaRejected, "actual_after"):
            apply_delta(self.before, self.delta, None)

    def test_stale_before_witness_is_rejected(self):
        bad = Delta(**{**self.delta.__dict__, "before_witness": "0" * 64})
        with self.assertRaisesRegex(DeltaRejected, "before witness"):
            apply_delta(self.before, bad, self.after)

    def test_wrong_after_witness_is_rejected(self):
        bad = Delta(**{**self.delta.__dict__, "after_witness": "f" * 64})
        with self.assertRaisesRegex(DeltaRejected, "after witness"):
            apply_delta(self.before, bad, self.after)

    def test_self_consistent_but_incomplete_delta_is_rejected(self):
        partial_faces = {f.face_id: f for f in self.before.faces}
        for f in self.delta.removed_faces:
            partial_faces.pop(f.face_id, None)
        for f in self.delta.added_faces:
            partial_faces[f.face_id] = f
        partial_faces.pop(self.delta.added_faces[0].face_id, None)
        partial = make_snapshot(self.after.revision, self.after.vertices,
                                 self.after.edges, partial_faces.values())
        bad = Delta(**{**self.delta.__dict__,
                       "after_witness": witness(partial),
                       "added_faces": tuple(self.delta.added_faces[1:])})
        with self.assertRaisesRegex(DeltaRejected, "does not reconstruct"):
            apply_delta(self.before, bad, self.after)

    def test_omitted_edge_rebind_is_rejected(self):
        before = grid_snapshot(1)
        after = mutate_edge_rebind(before, 1, (2, 4))
        d = derive_delta(before, after)
        bad = Delta(**{**d.__dict__,
                       "removed_edges": tuple(e for e in d.removed_edges if e.edge_id != 1),
                       "added_edges": tuple(e for e in d.added_edges if e.edge_id != 1)})
        with self.assertRaises(DeltaRejected):
            apply_delta(before, bad, after)

    def test_explicit_edge_id_rebind_is_accepted(self):
        before = grid_snapshot(1)
        after = mutate_edge_rebind(before, 1, (2, 4))
        d = derive_delta(before, after)
        self.assertTrue(any(e.edge_id == 1 for e in d.removed_edges))
        self.assertTrue(any(e.edge_id == 1 for e in d.added_edges))
        self.assertEqual(apply_delta(before, d, after), incidence_scan(after))

    def test_same_key_edge_id_rebind_is_accepted(self):
        before = grid_snapshot(1)
        old = next(e for e in before.edges if e.edge_id == 1)
        edges = [e for e in before.edges if e.edge_id != 1] + [Edge(900, old.a, old.b)]
        after = make_snapshot(before.revision + 1, before.vertices, edges, before.faces)
        d = derive_delta(before, after)
        self.assertEqual([e.edge_id for e in d.removed_edges], [1])
        self.assertEqual([e.edge_id for e in d.added_edges], [900])
        self.assertEqual(apply_delta(before, d, after), incidence_scan(after))

    def test_face_id_reuse_with_changed_record_is_accepted(self):
        self.assertTrue(any(f.face_id == 1 for f in self.delta.removed_faces))
        self.assertTrue(any(f.face_id == 1 for f in self.delta.added_faces))
        self.assertEqual(apply_delta(self.before, self.delta, self.after), incidence_scan(self.after))

    def test_loose_edges_are_retained(self):
        before_inc = incidence_scan(self.before)
        loose_before = {eid for eid, refs in before_inc.items() if not refs}
        result = apply_delta(self.before, self.delta, self.after)
        after_inc = incidence_scan(self.after)
        loose_after = {eid for eid, refs in after_inc.items() if not refs}
        self.assertTrue(loose_before.issubset(set(result)))
        self.assertEqual(loose_before, loose_after)

    def test_nonmanifold_multiplicity_is_preserved_without_policy(self):
        s = make_nonmanifold_snapshot()
        self.assertEqual(incidence_scan(s)[1], ((1, 1), (2, 1), (3, 1)))

    def test_vertex_only_change_is_captured(self):
        before = grid_snapshot(1)
        after = make_snapshot(1, tuple(before.vertices) + (999,), before.edges, before.faces)
        d = derive_delta(before, after)
        self.assertEqual(d.added_vertices, (999,))
        self.assertEqual(apply_delta(before, d, after), incidence_scan(after))

    def test_missing_added_vertex_is_rejected(self):
        before = grid_snapshot(1)
        after = make_snapshot(1, tuple(before.vertices) + (999,), before.edges, before.faces)
        d = derive_delta(before, after)
        bad = Delta(**{**d.__dict__, "added_vertices": ()})
        with self.assertRaisesRegex(DeltaRejected, "does not reconstruct"):
            apply_delta(before, bad, after)

    def test_revision_lease_is_enforced(self):
        bad = Delta(**{**self.delta.__dict__, "base_revision": 77})
        with self.assertRaisesRegex(DeltaRejected, "revision lease"):
            apply_delta(self.before, bad, self.after)

    def test_invalid_added_edge_endpoint_is_rejected(self):
        bad = Delta(**{**self.delta.__dict__, "added_edges": (Edge(999, 9999, 10000),)})
        with self.assertRaises(DeltaRejected):
            apply_delta(self.before, bad, self.after)

    def test_non_monotonic_revision_is_rejected(self):
        same_revision_after = make_snapshot(self.before.revision, self.after.vertices,
                                            self.after.edges, self.after.faces)
        bad = Delta(self.before.revision, same_revision_after.revision, (), (), (), (), (), (),
                    witness(self.before), witness(same_revision_after))
        with self.assertRaisesRegex(DeltaRejected, "non-monotonic"):
            apply_delta(self.before, bad, same_revision_after)

    def test_input_snapshot_is_immutable_on_rejection(self):
        old = (self.before, witness(self.before), incidence_scan(self.before))
        bad = Delta(**{**self.delta.__dict__, "after_witness": "0" * 64})
        with self.assertRaises(DeltaRejected):
            apply_delta(self.before, bad, self.after)
        self.assertEqual(old, (self.before, witness(self.before), incidence_scan(self.before)))

    def test_duplicate_delta_records_are_rejected(self):
        duplicated = Delta(**{**self.delta.__dict__,
                              "removed_faces": self.delta.removed_faces + self.delta.removed_faces})
        with self.assertRaisesRegex(DeltaRejected, "duplicate removed face"):
            apply_delta(self.before, duplicated, self.after)

    def test_duplicate_vertex_ids_are_rejected(self):
        with self.assertRaisesRegex(DeltaRejected, "duplicate vertex"):
            make_snapshot(0, (1, 1, 2), (), ())

if __name__ == "__main__":
    unittest.main(verbosity=2)
