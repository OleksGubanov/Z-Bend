"""Z-Bend layout experiment: ordered orthogonal channels, integer grid, no bpy.

Coordinates use Y down. Each net is independent and has one port on each side.
Supports isolated same-source fan-out to one column. Global obstacles and
Blender realization are separate.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Channel:
    width: int
    paths: dict
    zones: tuple  # (kind, x_start, x_end, lane_or_crossing_count)


def _append(path, points):
    for p in points:
        if path and p == path[-1]:
            continue
        if len(path) > 1:
            a, b = path[-2:]
            if (a[0] == b[0] == p[0] and (b[1]-a[1])*(p[1]-b[1]) > 0
                    or a[1] == b[1] == p[1] and (b[0]-a[0])*(p[0]-b[0]) > 0):
                path[-1] = p
                continue
        path.append(p)


def _order(rows):
    if len(set(rows.values())) != len(rows):
        raise ValueError("Distinct independent ports required on each side")
    if any(type(y) is not int for y in rows.values()):
        raise ValueError("Integer grid coordinates required")
    return sorted(rows, key=rows.__getitem__)


def _ordered(source, target):
    """Order-preserving H-V-H zone; longest precedence chain sizes the tracks."""
    order = _order(source)
    if order != _order(target):
        raise ValueError("Permutation requires a separate crossing zone")
    lane = {}
    intervals = {}
    for direction, sequence in ((1, reversed(order)), (-1, iter(order))):
        for net in sequence:
            a, b = source[net], target[net]
            if (b-a)*direction <= 0:
                continue
            lo, hi = sorted((a, b))
            # Intervals are closed: a corner may not touch a foreign segment.
            predecessors = [lane[n] for n, (l, h, d) in intervals.items()
                            if d == direction and max(lo, l) <= min(hi, h)]
            lane[net] = max(predecessors, default=0)+1
            intervals[net] = lo, hi, direction
    tracks = max(lane.values(), default=0)
    width = tracks+1 if tracks else 1
    paths = {}
    for n in order:
        a, b = source[n], target[n]
        points = [(0, a)]
        if a != b:
            points.extend(((lane[n], a), (lane[n], b)))
        points.append((width, b))
        paths[n] = points
    return Channel(width, paths, (("TURN" if tracks else "STRAIGHT_H", 0, width, tracks),))


def route_channel(source, target):
    """Split unavoidable reorder into adjacent-swap blocks between two ordered zones."""
    if set(source) != set(target):
        raise ValueError("Source/target net sets differ")
    order, final = _order(source), _order(target)
    if order == final:
        return _ordered(source, target)
    # Normalized lanes leave clearance for an outside detour.
    rows = [4*i for i in range(len(order))]
    normal = dict(zip(order, rows))
    initial = _ordered(source, normal)
    paths = {n: list(p) for n, p in initial.paths.items()}
    x = initial.width
    zones = list(initial.zones)
    rank = {n: i for i, n in enumerate(final)}
    while order != final:
        pairs = []
        i = 0
        while i+1 < len(order):
            if rank[order[i]] > rank[order[i+1]]:
                pairs.append(i)
                i += 2
            else:
                i += 1
        assert pairs
        swapped = set()
        for i in pairs:
            a, b = order[i:i+2]
            lo, hi = rows[i:i+2]
            # Route the ordinary B turn first. A goes around its outside,
            # then crosses B's outgoing horizontal segment exactly once.
            outside = lo-2
            _append(paths[b], [(x+2,hi),(x+2,lo),(x+4,lo)])
            _append(paths[a], [(x+1,lo),(x+1,outside),(x+3,outside),(x+3,hi),(x+4,hi)])
            order[i:i+2] = b, a
            swapped.update((a,b))
        for i,n in enumerate(order):
            if n not in swapped:
                _append(paths[n], [(x+4,rows[i])])
        zones.append(("CROSS", x, x+4, len(pairs)))
        x += 4
    last = _ordered(dict(zip(order, rows)), target)
    for n,p in last.paths.items():
        _append(paths[n], [(x+a,b) for a,b in p])
    zones.extend((k,x+a,x+b,c) for k,a,b,c in last.zones)
    return Channel(x+last.width, paths, tuple(zones))


def validate(channel, source, target):
    """Independent geometric check: no foreign overlap/touch, only interior H/V crossings."""
    if set(channel.paths) != set(source) or set(source) != set(target):
        raise ValueError("Wrong net set")
    segments = []
    for net,p in channel.paths.items():
        if p[0] != (0,source[net]) or p[-1] != (channel.width,target[net]):
            raise ValueError("Wrong endpoints")
        for a,b in zip(p,p[1:]):
            if a == b or (a[0] != b[0] and a[1] != b[1]) or b[0] < a[0]:
                raise ValueError("Nonorthogonal, empty or backwards segment")
            horizontal = a[1] == b[1]
            fixed = a[1] if horizontal else a[0]
            lo,hi = sorted((a[0],b[0]) if horizontal else (a[1],b[1]))
            segments.append((net,horizontal,fixed,lo,hi))
    crossings = 0
    for i,(n,h,f,lo,hi) in enumerate(segments):
        for m,j,g,l,r in segments[i+1:]:
            if n == m:
                continue
            if h == j:
                if f == g and max(lo,l) <= min(hi,r):
                    raise ValueError("Foreign parallel overlap or touch")
            elif lo <= g <= hi and l <= f <= r:
                if not (lo < g < hi and l < f < r):
                    raise ValueError("Foreign corner/port touch")
                crossings += 1
    return crossings


@dataclass(frozen=True)
class Branch:
    width: int
    paths: dict

    @property
    def edges(self):
        # Shared edges are emitted once, with junctions explicitly split.
        return tuple(dict.fromkeys(e for p in self.paths.values() for e in zip(p,p[1:])))


def route_branch(source_y, targets, *, shared=True):
    """One source, distinct target rows on a common right boundary, free zone.

    Shared mode uses one vertical stem per direction, with taps nearest to
    farthest. Separate mode turns farther targets earlier on the main spine.
    The latter is an option for future obstacle-aware routing, not a default.
    """
    if type(source_y) is not int or not targets:
        raise ValueError("Integer source and at least one target required")
    order = _order(targets)
    sides = [[n for n in order if (targets[n]-source_y)*d > 0] for d in (-1,1)]
    if shared:
        width = 2 if any(sides) else 1
        paths = {}
        for n in order:
            y = targets[n]
            p = [(0,source_y)]
            if width == 2:
                p.append((1,source_y))
                if y != source_y:
                    taps = sorted((targets[k] for k in order if min(y,source_y) <= targets[k] <= max(y,source_y)
                                   and targets[k] != source_y), key=lambda v: abs(v-source_y))
                    p.extend((1,v) for v in taps)
            p.append((width,y))
            paths[n] = p
        return Branch(width,paths)
    lane = {}
    for side in sides:
        for i,n in enumerate(sorted(side,key=lambda k: -abs(targets[k]-source_y)),1):
            lane[n] = i
    width = max(lane.values(),default=0)+1
    spine = sorted(set(lane.values()))
    paths = {}
    for n in order:
        y = targets[n]
        x = lane.get(n,width)
        p = [(0,source_y)]+[(k,source_y) for k in spine if k <= x]
        if y != source_y:
            p.append((x,y))
        p.append((width,y))
        paths[n] = p
    return Branch(width,paths)


def validate_branch(branch, source_y, targets):
    """Check the emitted same-source tree, including junctions and no overlaps."""
    if branch.width < 1 or set(branch.paths) != set(targets):
        raise ValueError("Wrong branch endpoints")
    root = (0,source_y)
    parents = {}
    children = {}
    for n,p in branch.paths.items():
        if p[0] != root or p[-1] != (branch.width,targets[n]) or len(p) != len(set(p)):
            raise ValueError("Wrong endpoints or cyclic path")
    segments = []
    for a,b in branch.edges:
        if a == b or (a[0] != b[0] and a[1] != b[1]) or b[0] < a[0]:
            raise ValueError("Nonorthogonal, empty or backwards edge")
        if b == root or (b in parents and parents[b] != a):
            raise ValueError("Multiple parents in branch tree")
        parents[b] = a
        children.setdefault(a,set()).add(b)
        h = a[1] == b[1]
        fixed = a[1] if h else a[0]
        lo,hi = sorted((a[0],b[0]) if h else (a[1],b[1]))
        segments.append((a,b,h,fixed,lo,hi))
    for i,(a,b,h,f,lo,hi) in enumerate(segments):
        for c,d,j,g,l,r in segments[i+1:]:
            if h == j:
                if f == g and max(lo,l) < min(hi,r):
                    raise ValueError("Overlapping branch edges")
            elif lo <= g <= hi and l <= f <= r:
                if not ({a,b} & {c,d}):
                    raise ValueError("Unsplit branch intersection")
    return sum(len(v) > 1 for v in children.values())
