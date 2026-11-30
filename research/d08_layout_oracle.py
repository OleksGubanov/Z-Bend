"""Host-only property model of the frozen Z-Bend 0.1.0 DAG layout primitives.

This is a source-derived copy of layout_columns/layout_centers for static
invariant testing. It does not create Blender nodes or claim GUI readability.
"""
from __future__ import annotations

from collections import deque
from collections.abc import Sequence


def layout_columns(names: Sequence[str], edges: Sequence[tuple[str, str]]):
    if len(set(names)) != len(names):
        raise ValueError("node names must be unique")
    known = set(names)
    if any(a not in known or b not in known for a, b in edges):
        raise ValueError("edge endpoint is not a declared node")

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
        raise ValueError("A dependency cycle prevents node layout")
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
            ranks[name] = (index + 0.5) / len(column)

    for column in columns:
        rank(column)
    for layers, neighbors in (
        (columns, incoming),
        (reversed(columns), outgoing),
        (columns, incoming),
    ):
        for column in layers:
            def position(name):
                others = neighbors[name]
                return sum(ranks[n] for n in others) / len(others) if others else ranks[name]
            column.sort(key=position)
            rank(column)
    return columns, depth


def layout_centers(columns, depth, heights, edges):
    centers = {}
    upstream = {name: {} for name in depth}
    downstream = {name: {} for name in depth}
    for source, target in edges:
        upstream[target][source] = None
        downstream[source][target] = None
    for column in columns:
        start = -sum(heights[name] + 64 for name in column) / 2
        for name in column:
            centers[name] = start + heights[name] / 2
            start += heights[name] + 64
    for _ in range(3):
        for layers, first, second in (
            (columns, upstream, downstream),
            (reversed(columns), downstream, upstream),
        ):
            for column in layers:
                offsets = []
                blocks = []
                start = 0
                for name in column:
                    offset = start + heights[name] / 2
                    start += heights[name] + 64
                    offsets.append(offset)
                    total = centers[name] * 0.6
                    weights = 0.6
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
