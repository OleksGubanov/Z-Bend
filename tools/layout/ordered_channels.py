"""Z-Bend layout experiment: ordered orthogonal channels, integer grid, no bpy.

Coordinates use Y down. Each net is independent and has one port on each side.
Fan-out, obstacles outside a reserved channel and Blender realization are separate.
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
    # Normalized lanes leave a free middle row for an orthogonal crossing.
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
            mid = (lo+hi)//2
            # Two bends on B, four on A: exactly one interior H/V crossing.
            _append(paths[a], [(x+1,lo),(x+1,mid),(x+3,mid),(x+3,hi),(x+4,hi)])
            _append(paths[b], [(x+2,hi),(x+2,lo),(x+4,lo)])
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
