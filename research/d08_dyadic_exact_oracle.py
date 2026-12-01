"""Exact host oracle for a fixed binary32 point-to-segment EPS predicate."""
import math
import struct

EPS32 = struct.unpack('!f', struct.pack('!f', 1.0e-6))[0]


def f32(x):
    return struct.unpack('!f', struct.pack('!f', float(x)))[0]


def _dyadic(x):
    n, d = float(x).as_integer_ratio()
    assert d & (d - 1) == 0
    return n, -(d.bit_length() - 1)


def exact_segment_within_eps(p, a, b, eps=EPS32):
    """Exact for finite binary32 inputs; no float projection/division/sqrt."""
    values = [f32(x) for x in (*p, *a, *b, eps)]
    if not all(math.isfinite(x) for x in values):
        raise ValueError("finite binary32 inputs required")
    dyadics = [_dyadic(x) for x in values]
    e0 = min(e for _, e in dyadics)
    q = [n << (e - e0) for n, e in dyadics]
    P, A, B, E = q[:3], q[3:6], q[6:9], q[9]
    u = [P[i] - A[i] for i in range(3)]
    v = [B[i] - A[i] for i in range(3)]
    vv = sum(x*x for x in v)
    eps2 = E*E
    dot = sum(u[i]*v[i] for i in range(3))
    if vv == 0 or dot <= 0:
        return sum(x*x for x in u) <= eps2
    if dot >= vv:
        w = [P[i] - B[i] for i in range(3)]
        return sum(x*x for x in w) <= eps2
    c = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])
    return sum(x*x for x in c) <= eps2*vv


def _down(x): return math.nextafter(x, -math.inf)
def _up(x): return math.nextafter(x, math.inf)


def _add_bounds(a, b):
    s = a + b
    bb = s - a
    err = (a - (s - bb)) + (b - bb)  # TwoSum residual
    if err < 0: return _down(s), s
    if err > 0: return s, _up(s)
    return s, s


def _mul_bounds(a, b):
    p = a*b
    err = math.fma(a, b, -p)
    if err < 0: return _down(p), p
    if err > 0: return p, _up(p)
    return p, p


def _div_bounds(a, b):
    q = a/b
    rem = math.fma(-q, b, a)
    direction = rem if b > 0 else -rem
    if direction > 0: return q, _up(q)
    if direction < 0: return _down(q), q
    return q, q


def _add(x, y): return _add_bounds(x[0], y[0])[0], _add_bounds(x[1], y[1])[1]
def _sub(x, y): return _add_bounds(x[0], -y[1])[0], _add_bounds(x[1], -y[0])[1]


def _mul(x, y):
    q = [_mul_bounds(a, b) for a in x for b in y]
    return min(z[0] for z in q), max(z[1] for z in q)


def _square(x):
    lo, hi = x
    if lo <= 0 <= hi:
        return 0.0, max(_mul_bounds(lo, lo)[1], _mul_bounds(hi, hi)[1])
    q = [_mul_bounds(lo, lo), _mul_bounds(hi, hi)]
    return max(0.0, min(z[0] for z in q)), max(z[1] for z in q)


def _div(x, y):
    if y[0] <= 0 <= y[1]: return None
    q = [_div_bounds(a, b) for a in x for b in y]
    return min(z[0] for z in q), max(z[1] for z in q)


def _sum(xs):
    out = (0.0, 0.0)
    for x in xs: out = _add(out, x)
    return out


def interval_filter(p, a, b, eps=EPS32):
    """Return True/False only when outward binary64 bounds certify it; else None."""
    values = [f32(x) for x in (*p, *a, *b, eps)]
    if not all(math.isfinite(x) for x in values): raise ValueError("finite binary32 inputs required")
    P = [(x, x) for x in values[:3]]
    A = [(x, x) for x in values[3:6]]
    B = [(x, x) for x in values[6:9]]
    u = [_sub(P[i], A[i]) for i in range(3)]
    v = [_sub(B[i], A[i]) for i in range(3)]
    dot = _sum(_mul(u[i], v[i]) for i in range(3))
    vv = _sum(_square(v[i]) for i in range(3))
    if dot[1] <= 0 or vv[1] == 0:
        d2 = _sum(_square(x) for x in u)
    else:
        dv = _sub(dot, vv)
        if dv[0] >= 0:
            w = [_sub(P[i], B[i]) for i in range(3)]
            d2 = _sum(_square(x) for x in w)
        elif dot[0] >= 0 and dv[1] <= 0 and vv[0] > 0:
            c = (_sub(_mul(u[1],v[2]),_mul(u[2],v[1])),
                 _sub(_mul(u[2],v[0]),_mul(u[0],v[2])),
                 _sub(_mul(u[0],v[1]),_mul(u[1],v[0])))
            d2 = _div(_sum(_square(x) for x in c), vv)
            if d2 is None: return None
        else:
            return None
    eps2 = _square((values[9], values[9]))
    if d2[1] <= eps2[0]: return True
    if d2[0] > eps2[1]: return False
    return None


def hybrid_segment_within_eps(p, a, b, eps=EPS32):
    certified = interval_filter(p, a, b, eps)
    return certified if certified is not None else exact_segment_within_eps(p, a, b, eps)
