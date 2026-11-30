from __future__ import annotations
import gc, json, platform, random, statistics, sys, time, tracemalloc
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from research.d08_seam_spatial_streaming import seam_adjacency_spatial_streaming
from research.d08_seam_bucket_order import seam_adjacency_bucket_sort
from research.d08_seam_bucket_single import seam_adjacency_bucket_single_fastpath, seam_adjacency_bucket_direct_fastpath
from research.d08_seam_spatial_index import EPS

def edge(a,b): return tuple(a),tuple(b)
def make_sparse_islands(island_count,edges_per_island,seed=0xB0C0):
    rng=random.Random(seed+island_count*101+edges_per_island*1009); left_islands=[]; right_islands=[]
    for island in range(island_count):
        left=[]; right=[]; base_y=island*8.0
        for index in range(edges_per_island):
            y=base_y+index*0.02; z=(index%7)*0.003; a=(0.0,y,z); b=(0.0,y+0.006,0.5+(index%5)*0.004)
            left.append(edge(a,b)); jitter=lambda:rng.uniform(-0.2*EPS,0.2*EPS)
            aa=tuple(a[k]+jitter() for k in range(3)); bb=tuple(b[k]+jitter() for k in range(3)); right.append(edge(bb,aa) if index%2 else edge(aa,bb))
        rng.shuffle(right); left_islands.append(left); right_islands.append(right)
    return left_islands,right_islands

def make_dense_single(count):
    import math
    left=[]; right=[]
    for i in range(count):
        angle=(i+0.25)*(2.0*math.pi/count)
        a=(0.5*math.cos(angle),0.5*math.sin(angle),0.0); b=(-a[0],-a[1],0.0)
        left.append(edge(a,b)); right.append(edge(b,a) if i%2 else edge(a,b))
    random.Random(711+count).shuffle(right)
    return [left],[right]

def run_all(left,right,fn): return [fn(a,b) for a,b in zip(left,right)]
def timed(fn):
    t=time.perf_counter_ns(); value=fn(); return (time.perf_counter_ns()-t)/1e6,value

def benchmark_case(left,right,warmups=2,pairs=5):
    funcs=(lambda:run_all(left,right,seam_adjacency_spatial_streaming),lambda:run_all(left,right,seam_adjacency_bucket_sort),lambda:run_all(left,right,seam_adjacency_bucket_single_fastpath),lambda:run_all(left,right,seam_adjacency_bucket_direct_fastpath))
    reference=funcs[0]()
    if any(fn()!=reference for fn in funcs[1:]): raise RuntimeError('candidate differs from baseline')
    for k in range(warmups):
        for fn in (funcs[k%4:]+funcs[:k%4]): fn()
    samples=[[],[],[],[]]
    for pair in range(pairs):
        shift=pair%4; order=funcs[shift:]+funcs[:shift]
        values={}
        for fn in order:
            ms,out=timed(fn)
            if out!=reference: raise RuntimeError('output changed during benchmark')
            values[funcs.index(fn)]=ms
        for i in range(4): samples[i].append(values[i])
    med=[statistics.median(x) for x in samples]
    ratios=[[samples[i][k]/samples[j][k] for k in range(pairs)] for i,j in ((0,1),(0,2),(0,3),(1,2),(1,3),(2,3))]
    return {'baseline_median_ms':med[0],'bucket_sort_median_ms':med[1],'single_fastpath_median_ms':med[2],'direct_fastpath_median_ms':med[3],
            'baseline_vs_bucket_sort_paired_speedup':statistics.median(ratios[0]),
            'baseline_vs_single_fastpath_paired_speedup':statistics.median(ratios[1]),
            'baseline_vs_direct_fastpath_paired_speedup':statistics.median(ratios[2]),
            'bucket_sort_vs_single_fastpath_paired_speedup':statistics.median(ratios[3]),
            'bucket_sort_vs_direct_fastpath_paired_speedup':statistics.median(ratios[4]),
            'single_vs_direct_fastpath_paired_speedup':statistics.median(ratios[5]),
            'warmup_quads':warmups,'measured_interleaved_quads':pairs}

def memory_case(left,right,fn):
    gc.collect(); tracemalloc.start(); result=run_all(left,right,fn); current,peak=tracemalloc.get_traced_memory(); tracemalloc.stop()
    return {'retained_output_bytes':current,'peak_bytes':peak,'temporary_peak_above_retained_bytes':max(0,peak-current),
            'edge_count':sum(len(x) for x in left),'adjacency_pairs':sum(sum(len(row) for row in island) for island in result)}

def main():
    rows=[]
    for islands,count in ((1,128),(4,128),(8,128),(16,128),(16,512)):
        left,right=make_sparse_islands(islands,count); rows.append({'fixture':'sparse','islands':islands,'edges_per_island':count,'total_edges':islands*count,**benchmark_case(left,right)})
    for count in (32,64,128):
        left,right=make_dense_single(count); rows.append({'fixture':'dense_same_midpoint_cell','islands':1,'edges_per_island':count,'total_edges':count,**benchmark_case(left,right,pairs=3)})
    mem_left,mem_right=make_sparse_islands(16,512)
    memory={'streaming_set_sorted':memory_case(mem_left,mem_right,seam_adjacency_spatial_streaming),
            'bucket_list_sort':memory_case(mem_left,mem_right,seam_adjacency_bucket_sort),
            'single_bucket_fastpath':memory_case(mem_left,mem_right,seam_adjacency_bucket_single_fastpath),
            'direct_single_bucket_fastpath':memory_case(mem_left,mem_right,seam_adjacency_bucket_direct_fastpath)}
    return {'status':'HOST_ONLY_RESEARCH_PASS_NATIVE_BLOCKED','baseline':{'release_commit':'367aacffa24b4267b82b87262c35d538a687687f',
            'release_source_sha256':'6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5',
            'host_reference':'unchanged streaming midpoint index set+sorted; not frozen product seam implementation'},
            'runtime':{'python':sys.version.split()[0],'implementation':platform.python_implementation(),'platform':platform.platform(),'machine':platform.machine()},
            'protocol':{'warmup_quads':2,'measured_interleaved_quads':5,'pair_order':'rotating baseline/bucket-sort/tuple-fastpath/direct-fastpath'},
            'cases':rows,'memory_16_islands_512_edges_each':memory,
            'summary':{'case_count':len(rows),
              'sparse_case_count':sum(x['fixture']=='sparse' for x in rows),
              'dense_case_count':sum(x['fixture']=='dense_same_midpoint_cell' for x in rows),
              'median_baseline_vs_bucket_sort':statistics.median(x['baseline_vs_bucket_sort_paired_speedup'] for x in rows),
              'median_baseline_vs_single_fastpath':statistics.median(x['baseline_vs_single_fastpath_paired_speedup'] for x in rows),
              'median_bucket_sort_vs_single_fastpath':statistics.median(x['bucket_sort_vs_single_fastpath_paired_speedup'] for x in rows),
              'median_bucket_sort_vs_direct_fastpath':statistics.median(x['bucket_sort_vs_direct_fastpath_paired_speedup'] for x in rows),
              'median_single_vs_direct_fastpath':statistics.median(x['single_vs_direct_fastpath_paired_speedup'] for x in rows),
              'single_fastpath_faster_than_bucket_sort_cases':sum(x['bucket_sort_vs_single_fastpath_paired_speedup']>1 for x in rows),
              'single_fastpath_slower_than_bucket_sort_cases':sum(x['bucket_sort_vs_single_fastpath_paired_speedup']<1 for x in rows),
              'direct_fastpath_faster_than_bucket_sort_cases':sum(x['bucket_sort_vs_direct_fastpath_paired_speedup']>1 for x in rows),
              'direct_fastpath_slower_than_bucket_sort_cases':sum(x['bucket_sort_vs_direct_fastpath_paired_speedup']<1 for x in rows)},
            'limitations':['CPython adjacency microbenchmark only; not Blender or Geometry Nodes.','Host baseline is research streaming index, not frozen product seam algorithm.','Synthetic fixtures are not Boolean output.','No topology, UV, materials, normals, attributes, warnings, sockets, R42, or GUI tested.']}
if __name__=='__main__': print(json.dumps(main(),indent=2))
