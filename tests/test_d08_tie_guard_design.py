import unittest
from fractions import Fraction
from research.d08_tie_guard_design import (
 EPS32,f32,parallel_fixture,crossing_fixture,nearest_set,selected_probe_signature,
 multiprobe_disagreement_guard,audit_tie,exact_tie_exists,second_nearest_gap,
 full_tie_outcomes,midpoint_away_tie_is_branch_invariant,point_segment_d2
)

class TieGuardDesignTests(unittest.TestCase):
 def test_parallel_tie_is_exact_at_midpoint(self):
  a,b,s=parallel_fixture(EPS32*.25); _,idx=nearest_set(tuple(f32((a[i]+b[i])*.5) for i in range(3)),s); self.assertEqual(idx,(0,1))
 def test_five_probes_do_not_detect_parallel_tie(self):
  a,b,s=parallel_fixture(EPS32*.25); self.assertFalse(multiprobe_disagreement_guard(a,b,s))
 def test_single_and_tied_scene_have_same_selected_observations(self):
  a,b,s=parallel_fixture(EPS32*.25); self.assertEqual(selected_probe_signature(a,b,(s[0],)),selected_probe_signature(a,b,s))
 def test_selected_witness_hides_different_birth_ids(self):
  a,b,s=parallel_fixture(EPS32*.25); r=audit_tie(a,b,s,(5,9)); self.assertEqual(r["births_by_tied_index"],(5,9)); self.assertTrue(r["lineage_ambiguous"])
 def test_endpoint_margin_does_not_prove_birth_identity(self):
  a,b,s=parallel_fixture(EPS32*.25); r=audit_tie(a,b,s,(5,9)); self.assertTrue(r["endpoint_margin_certifies_geometry"]); self.assertTrue(r["lineage_ambiguous"])
 def test_equal_birth_tie_is_not_lineage_ambiguous(self):
  a,b,s=parallel_fixture(EPS32*.25); r=audit_tie(a,b,s,(5,5)); self.assertTrue(exact_tie_exists(a,b,s)); self.assertFalse(r["lineage_ambiguous"]); self.assertEqual(r["distinct_births"],(5,))
 def test_blanket_tie_reject_discards_equal_birth_case(self):
  a,b,s=parallel_fixture(EPS32*.25); r=audit_tie(a,b,s,(5,5)); self.assertGreater(r["tie_count"],1); self.assertEqual(r["distinct_births"],(5,))
 def test_crossing_tie_changes_branch(self):
  a,b,s=crossing_fixture(); r=audit_tie(a,b,s,(5,9)); self.assertEqual(r["births_by_tied_index"],(5,-1)); self.assertTrue(r["lineage_ambiguous"])
 def test_crossing_tie_not_detected_by_same_index_probes(self):
  a,b,s=crossing_fixture(); self.assertFalse(multiprobe_disagreement_guard(a,b,s))
 def test_unique_nearest_control(self):
  a,b,s=parallel_fixture(EPS32*.25); u=(s[0],((-1.,EPS32*.75,0.),(1.,EPS32*.75,0.)))
  self.assertFalse(exact_tie_exists(a,b,u)); self.assertGreater(second_nearest_gap(a,b,u),Fraction(0))
 def test_second_nearest_oracle_detects_tie(self):
  a,b,s=parallel_fixture(EPS32*.25); self.assertEqual(second_nearest_gap(a,b,s),Fraction(0))
 def test_single_predecessor_has_no_second_gap(self):
  a,b,s=parallel_fixture(EPS32*.25); self.assertIsNone(second_nearest_gap(a,b,(s[0],)))
 def test_nonfinite_is_rejected(self):
  with self.assertRaises((OverflowError,ValueError)): point_segment_d2((float("inf"),0,0),(0,0,0),(1,0,0))
 def test_midpoint_away_tie_is_branch_invariant(self):
  from research.d08_tie_guard_design import full_tie_outcomes
  a,b,s=parallel_fixture(EPS32*2); self.assertEqual(full_tie_outcomes(a,b,s,(5,9),cut_value=0.,step=17),(17,17))
  self.assertTrue(midpoint_away_tie_is_branch_invariant(a,b,s,(5,9)))
 def test_midpoint_inside_tie_can_change_birth(self):
  a,b,s=parallel_fixture(EPS32*.25); self.assertEqual(full_tie_outcomes(a,b,s,(5,9)),(5,9))
 def test_midpoint_inside_tie_can_change_to_unknown(self):
  a,b,s=crossing_fixture(); self.assertEqual(full_tie_outcomes(a,b,s,(5,5)),(5,-1))
 def test_midpoint_away_guard_rejects_inside_case(self):
  a,b,s=parallel_fixture(EPS32*.25); self.assertFalse(midpoint_away_tie_is_branch_invariant(a,b,s,(5,9)))

if __name__=="__main__": unittest.main(verbosity=2)
