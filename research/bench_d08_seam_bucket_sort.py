from __future__ import annotations
import gc, json, platform, random, statistics, sys, time, tracemalloc
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from research.d08_seam_spatial_index import EPS
from research.d08_seam_spatial_streaming import seam_adjacency_spatial_streaming
from research.d08_seam_bucket_order import seam_adjacency_bucket_sort

def edge(a,b): return tuple(a),tuple(b)

def make_sparse_islands(island_count, edges_per_island, seed=0xB0C0):
    rng=random.Random(seed+island_count*101+edges_per_island*1009)
    left_islands,right_islands=[],[]
    for island in range(island_count):
        left,right=[],[]
        base_y=island*8.0
        for index in range(edges_per_island):
            y=base_y+index*0.02; z=(index%7)*0.003
            a=(0.0,y,z); b=(0.0,y+0.006,0.5+(index%5)*0.004)
            left.append(edge(a,b))
            jitter=lambda:rng.uniform(-0.2*EPS,0.2*EPS)
            aa=tuple(a[k]+jitter() for k in range(3))
            bb=tuple(b[k]+jitter() for k in range(3))
            right.append(edge(bb,aa) if index%2 else edge(aa,bb))
        rng.shuffle(right); left_islands.append(left); right_islands.append(right)
    return left_islands,right_islands

def make_dense_single(count):
    import math
    left,right=[],[]
    for i in range(count):
        angle=(i+0.25)*(2.0*math.pi/count)
        a=(0.5*math.cos(angle),0.5*math.sin(angle),0.0); b=(-a[0],-a[1],0.0)
        left.append(edge(a,b)); right.append(edge(b,a) if i%2 else edge(a,b))
    random.Random(711+count).shuffle(right)
    return [left],[right]

def run_all(left,right,fn): return [fn(a,b) for a,b in zip(left,right)]
def timed(fn):
    t=time.perf_counter_ns(); value=fn(); return (time.perf_counter_ns()-t)/1e6,value

def benchmark_case(left,right,warmups=2,pairs=7):
    base=lambda:run_all(left,right,seam_adjacency_spatial_streaming)
    cand=lambda:run_all(left,right,seam_adjacency_bucket_sort)
    reference=base()
    if cand()!=reference: raise RuntimeError("candidate differs from baseline")
    for _ in range(warmups): base(); cand()
    bv,cv,ratios=[],[],[]
    for pair in range(pairs):
        calls=(base,cand) if pair%2==0 else (cand,base)
        values=[]
        for fn in calls:
            ms,out=timed(fn)
            if out!=reference: raise RuntimeError("output changed during benchmark")
            values.append(ms)
        b,c=values if pair%2==0 else values[::-1]
        bv.append(b); cv.append(c); ratios.append(b/c if c else None)
    return {
        "baseline_median_ms":statistics.median(bv),
        "candidate_median_ms":statistics.median(cv),
        "median_paired_speedup":statistics.median(ratios),
        "warmup_pairs":warmups,"measured_interleaved_pairs":pairs
    }

def memory_case(left,right,fn):
    gc.collect(); tracemalloc.start()
    result=run_all(left,right,fn)
    current,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
    return {
        "retained_output_bytes":current,
        "peak_bytes":peak,
        "temporary_peak_above_retained_bytes":max(0,peak-current),
        "left_edges":sum(len(x) for x in left),
        "adjacency_rows":sum(len(x) for x in result),
        "adjacency_pairs":sum(sum(len(row) for row in island) for island in result)
    }

def main():
    rows=[]
    for islands in (1,4,8,16):
        for count in (128,512):
            left,right=make_sparse_islands(islands,count)
            rows.append({"fixture":"sparse","islands":islands,"edges_per_island":count,
                         "total_edges":islands*count,**benchmark_case(left,right)})
    dense=[]
    for count in (64,128):
        left,right=make_dense_single(count)
        dense.append({"fixture":"dense_same_midpoint_cell","islands":1,"edges_per_island":count,
                      "total_edges":count,**benchmark_case(left,right,warmups=2,pairs=3)})
    mem_left,mem_right=make_sparse_islands(16,512)
    memory={
        "baseline_set_sorted":memory_case(mem_left,mem_right,seam_adjacency_spatial_streaming),
        "candidate_list_sort":memory_case(mem_left,mem_right,seam_adjacency_bucket_sort)
    }
    ratios=[x["median_paired_speedup"] for x in rows]
    return {
        "status":"HOST_ONLY_RESEARCH_PASS_NATIVE_BLOCKED",
        "baseline":{"release_commit":"367aacffa24b4267b82b87262c35d538a687687f",
                    "release_source_blob":"1b972f313b8d2697274e28d194aad6d59c8f344c",
                    "release_source_sha256":"6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5",
                    "host_algorithm":"existing streaming midpoint hash using set.update + sorted"},
        "runtime":{"python":sys.version.split()[0],"implementation":platform.python_implementation(),
                   "platform":platform.platform(),"machine":platform.machine()},
        "protocol":{"sparse_warmup_pairs":2,"sparse_measured_interleaved_pairs":7,
                    "dense_warmup_pairs":2,"dense_measured_interleaved_pairs":3,
                    "timer":"time.perf_counter_ns","pair_order":"alternating baseline/candidate"},
        "sparse_cases":rows,"dense_cases":dense,"memory_16_islands_512_edges_each":memory,
        "summary":{"sparse_case_count":len(rows),
                   "median_of_case_paired_speedups":statistics.median(ratios),
                   "min_case_speedup":min(ratios),"max_case_speedup":max(ratios),
                   "faster_cases":sum(x>1 for x in ratios),"slower_cases":sum(x<1 for x in ratios)},
        "limitations":["CPython adjacency microbenchmark only; not Blender or Geometry Nodes.",
                       "Host baseline is research streaming index, not frozen product seam algorithm.",
                       "Synthetic fixtures are not Boolean output.",
                       "No topology, UV, materials, normals, attributes, warnings, sockets or GUI tested."]
    }

if __name__=="__main__": print(json.dumps(main(),indent=2))
