"""Deterministic host-only D08 tie-guard design audit."""
from __future__ import annotations
import json,random,sys,time
from research.d08_tie_guard_design import (
 EPS32,f32,parallel_fixture,audit_tie,selected_probe_signature,exact_tie_exists,
 second_nearest_gap,full_tie_outcomes,midpoint_away_tie_is_branch_invariant
)
SEED=2026120107
N=1024

def run():
 rng=random.Random(SEED)
 c={k:0 for k in ("parallel_distinct_birth","parallel_same_birth","crossing_same_birth","unique_nearest",
 "midpoint_away_tie","multiprobe_misses","endpoint_margin_passes_but_birth_ambiguous",
 "exact_second_nearest_tie_detected","same_birth_ties_rejected_by_any_tie_policy")}
 examples={}; start=time.perf_counter()
 for i in range(N):
  f=(i+1)/(N+1); off=f32(EPS32*(.10+.39*f)); length=f32(EPS32*(.20+.60*f))
  a,b,s=parallel_fixture(off,length); ids=(rng.randint(1,1000),rng.randint(1001,2000)); r=audit_tie(a,b,s,ids)
  assert r["tie_count"]==2 and r["lineage_ambiguous"] and not r["multiprobe_flags"]
  assert r["endpoint_margin_certifies_geometry"] and second_nearest_gap(a,b,s)==0
  assert selected_probe_signature(a,b,(s[0],))==selected_probe_signature(a,b,s)
  c["parallel_distinct_birth"]+=1; c["multiprobe_misses"]+=1
  c["endpoint_margin_passes_but_birth_ambiguous"]+=1; c["exact_second_nearest_tie_detected"]+=1
  if i==0: examples["parallel_distinct_birth"]={"birth_ids":ids,"birth_outcomes":r["distinct_births"],
   "five_probe_indices":[x[0] for x in selected_probe_signature(a,b,s)],
   "endpoint_margin_bound":r["endpoint_margin_certifies_geometry"],
   "offset_over_eps":float(off/EPS32),"edge_length_over_eps":float(length/EPS32)}
 for i in range(N):
  f=(i+1)/(N+1); a,b,s=parallel_fixture(f32(EPS32*(.10+.39*f)),f32(EPS32*(.20+.60*f)))
  r=audit_tie(a,b,s,(7,7)); assert r["tie_count"]==2 and not r["lineage_ambiguous"]
  c["parallel_same_birth"]+=1; c["exact_second_nearest_tie_detected"]+=1
  c["same_birth_ties_rejected_by_any_tie_policy"]+=1
 for i in range(N):
  length=f32(.5+1.5*(i+1)/(N+1)); a=(0.,0.,0.); b=(length,0.,0.)
  s=((a,b),((f32(length*.5),-2.,0.),(f32(length*.5),2.,0.)))
  r=audit_tie(a,b,s,(5,5)); assert r["tie_count"]==2 and r["births_by_tied_index"]==(5,-1)
  assert not r["multiprobe_flags"]; c["crossing_same_birth"]+=1
  c["multiprobe_misses"]+=1; c["exact_second_nearest_tie_detected"]+=1
  if i==0: examples["crossing_same_birth"]={"birth_outcomes":r["births_by_tied_index"],
   "five_probe_indices":[x[0] for x in selected_probe_signature(a,b,s)]}
 for i in range(N):
  f=(i+1)/(N+1); y0=f32(EPS32*(.10+.20*f)); y1=f32(EPS32*(.60+.20*f))
  a,b,s=parallel_fixture(y0); u=(s[0],((-1.,y1,0.),(1.,y1,0.)))
  assert not exact_tie_exists(a,b,u) and second_nearest_gap(a,b,u)>0; c["unique_nearest"]+=1
 for i in range(N):
  f=(i+1)/(N+1); off=f32(EPS32*(1.10+.90*f)); length=f32(EPS32*(.20+.60*f))
  a,b,s=parallel_fixture(off,length); out=full_tie_outcomes(a,b,s,(5,9),step=17,cut_value=0.)
  assert out==(17,17) and midpoint_away_tie_is_branch_invariant(a,b,s,(5,9)); c["midpoint_away_tie"]+=1
 return {"schema":"d08-tie-guard-design-v1","environment":{"python":sys.version.split()[0],"platform":sys.platform,"seed":SEED},
  "fixture_counts":{"per_category":N,"total":N*5,"categories":["parallel_distinct_birth","parallel_same_birth",
   "crossing_same_birth","unique_nearest","midpoint_away_tie"]},"counts":c,
  "elapsed_seconds":time.perf_counter()-start,"examples":examples,
  "scope_limits":["Exact binary32 input geometry and Fraction host oracle only",
   "Index-first tie resolution is a deterministic model, not Blender evidence",
   "No Geometry Nodes graph or Boolean output was evaluated",
   "No performance claim for Blender or the full modifier"]}

if __name__=="__main__": print(json.dumps(run(),indent=2,sort_keys=True))
