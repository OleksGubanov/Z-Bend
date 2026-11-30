"""Host-only research candidate: reuse the frozen GN layout adjacency maps.

Source baseline: z_bend.py at 0.1.0, layout_columns (line 180) and
layout_centers (line 230). The candidate returns the maps already built by
layout_columns and passes them into the unchanged center-layout equations.
No bpy, Geometry Nodes, UI, or product source is imported or modified.
"""
from collections import deque
import random
import statistics
import time

FROZEN_COMMIT = "367aacffa24b4267b82b87262c35d538a687687f"
FROZEN_SOURCE_BLOB = "1b972f313b8d2697274e28d194aad6d59c8f344c"
FROZEN_SOURCE_SHA256 = "6d3e6e5122c33e85e7137d3737670e8dc9b7a4b4a9393431203f37d74dace5c5"


class BuildError(Exception):
    pass


def _layout_columns(names, edges, *, return_maps):
    incoming = {name: {} for name in names}
    outgoing = {name: {} for name in names}
    for source, target in edges:
        incoming[target][source] = None
        outgoing[source][target] = None
    pending = {name: len(parents) for name, parents in incoming.items()}
    ready = deque(name for name in names if not pending[name])
    depth = dict.fromkeys(names, 0)
    ordered = []
    while ready:
        source = ready.popleft()
        ordered.append(source)
        for target in outgoing[source]:
            depth[target] = max(depth[target], depth[source] + 1)
            pending[target] -= 1
            if pending[target] == 0:
                ready.append(target)
    if len(ordered) != len(names):
        raise BuildError("A dependency cycle prevents node layout")
    for sweep in (reversed(ordered), ordered, reversed(ordered)):
        for name in sweep:
            parents, children = incoming[name], outgoing[name]
            if children:
                if len(children) >= len(parents):
                    depth[name] = min(depth[child] for child in children) - 1
                else:
                    depth[name] = max(depth[parent] for parent in parents) + 1
    columns = [[] for _ in range(max(depth.values(), default=0) + 1)]
    for name in names:
        columns[depth[name]].append(name)
    ranks = {}

    def rank(column):
        for index, name in enumerate(column):
            ranks[name] = (index + .5) / len(column)

    for column in columns:
        rank(column)
    for layers, neighbors in ((columns, incoming), (reversed(columns), outgoing), (columns, incoming)):
        for column in layers:
            def position(name):
                others = neighbors[name]
                return sum(ranks[n] for n in others) / len(others) if others else ranks[name]
            column.sort(key=position)
            rank(column)
    if return_maps:
        return columns, depth, incoming, outgoing
    return columns, depth


def layout_columns_reference(names, edges):
    return _layout_columns(names, edges, return_maps=False)


def layout_columns_candidate(names, edges):
    return _layout_columns(names, edges, return_maps=True)


def _layout_centers(columns, depth, heights, upstream, downstream):
    centers = {}
    for column in columns:
        start = -sum(heights[name] + 64 for name in column) / 2
        for name in column:
            centers[name] = start + heights[name] / 2
            start += heights[name] + 64
    for _ in range(3):
        for layers, first, second in ((columns, upstream, downstream), (reversed(columns), downstream, upstream)):
            for column in layers:
                offsets = []
                blocks = []
                start = 0
                for name in column:
                    offset = start + heights[name] / 2
                    start += heights[name] + 64
                    offsets.append(offset)
                    total = centers[name] * .6
                    weights = .6
                    for neighbors, priority in ((first[name], 2), (second[name], 1)):
                        for other in neighbors:
                            weight = priority / abs(depth[name] - depth[other])
                            total += centers[other] * weight
                            weights += weight
                    blocks.append((1, total / weights - offset))
                    while len(blocks) > 1 and blocks[-2][1] > blocks[-1][1]:
                        right, y1 = blocks.pop()
                        left, y0 = blocks.pop()
                        blocks.append((left + right, (left * y0 + right * y1) / (left + right)))
                baselines = (y for count, y in blocks for _ in range(count))
                for name, offset, baseline in zip(column, offsets, baselines):
                    centers[name] = baseline + offset
    return centers


def layout_centers_reference(columns, depth, heights, edges):
    upstream = {name: {} for name in depth}
    downstream = {name: {} for name in depth}
    for source, target in edges:
        upstream[target][source] = None
        downstream[source][target] = None
    return _layout_centers(columns, depth, heights, upstream, downstream)


def layout_centers_candidate(columns, depth, heights, incoming, outgoing):
    return _layout_centers(columns, depth, heights, incoming, outgoing)


def make_dag(node_count, degree, seed):
    rng = random.Random(seed)
    names = [f"n{i}" for i in range(node_count)]
    edges = set()
    for i in range(node_count):
        for _ in range(degree):
            if i >= node_count - 1:
                break
            j = i + 1 + rng.randrange(min(32, node_count - i - 1))
            if j < node_count and j != i:
                edges.add((names[i], names[j]))
    return names, sorted(edges)


def run_equivalence_matrix():
    checked = 0
    for node_count in range(1, 201):
        for degree in (0, 1, 2, 4, 8):
            names, edges = make_dag(node_count, degree, 100000 + node_count * 10 + degree)
            heights = {name: float(100 + (i % 9) * 7) for i, name in enumerate(names)}
            rc, rd = layout_columns_reference(names, edges)
            rcenters = layout_centers_reference(rc, rd, heights, edges)
            cc, cd, incoming, outgoing = layout_columns_candidate(names, edges)
            expected_upstream = {name: {} for name in names}
            expected_downstream = {name: {} for name in names}
            for source, target in edges:
                expected_upstream[target][source] = None
                expected_downstream[source][target] = None
            if incoming != expected_upstream or outgoing != expected_downstream:
                raise AssertionError(f"adjacency mismatch: nodes={node_count}, degree={degree}")
            ccenters = layout_centers_candidate(cc, cd, heights, incoming, outgoing)
            if (rc, rd, rcenters) != (cc, cd, ccenters):
                raise AssertionError(f"layout mismatch: nodes={node_count}, degree={degree}")
            checked += 1
    return checked


def benchmark_case(node_count, degree, warmups=2, pairs=11):
    names, edges = make_dag(node_count, degree, 555 + node_count + degree)
    heights = {name: 100 + (i % 5) * 12 for i, name in enumerate(names)}

    def baseline():
        columns, depth = layout_columns_reference(names, edges)
        return layout_centers_reference(columns, depth, heights, edges)

    def candidate():
        columns, depth, incoming, outgoing = layout_columns_candidate(names, edges)
        return layout_centers_candidate(columns, depth, heights, incoming, outgoing)

    if baseline() != candidate():
        raise AssertionError("benchmark fixture is not exactly equivalent")
    for _ in range(warmups):
        baseline()
        candidate()
    base_ms, candidate_ms, ratios = [], [], []
    for pair in range(pairs):
        calls = (baseline, candidate) if pair % 2 == 0 else (candidate, baseline)
        values = []
        for call in calls:
            start = time.perf_counter_ns()
            call()
            values.append((time.perf_counter_ns() - start) / 1e6)
        b, c = values if pair % 2 == 0 else values[::-1]
        base_ms.append(b)
        candidate_ms.append(c)
        ratios.append(b / c if c else None)
    return {
        "nodes": node_count,
        "edges": len(edges),
        "degree_parameter": degree,
        "warmup_pairs": warmups,
        "measured_pairs": pairs,
        "baseline_median_ms": statistics.median(base_ms),
        "candidate_median_ms": statistics.median(candidate_ms),
        "median_paired_speedup": statistics.median(ratios),
    }
