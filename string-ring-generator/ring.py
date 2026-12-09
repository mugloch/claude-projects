#!/usr/bin/env python3
"""
Parametric grooved ring for wedging between two instrument strings.

A flat disc with a round-bottomed groove around its outside edge and an optional
centre hole. The strings sit in the groove.

Sizes are written  A x B x C  (mm), which is also the output file name:
  A  ring diameter    across the ring between the inner walls of the groove
                      (i.e. at the groove bottom - the string spacing it fits)
  B  groove diameter  the groove is a semicircle of this diameter, centred on the
                      outer edge (no undercut); the ring is B + lip + lower lip tall
                      (--lip sets the lip above the groove, --lip-bottom the one below;
                      a thin lower lip lets the ring sit low, e.g. near a fretboard)
  C  hole diameter    centre hole; 0 gives a solid disc

The top face is engraved with the number A, as large as fits inside the groove
bottom (and clear of the hole). Below --min-text-height (2 mm) it is left off.

Usage
  python3 ring.py "19.5 x 2 x 13"             -> out/19.5 x 2 x 13.stl
  python3 ring.py 19.5x2x13 12x1.5x0          several at once
  python3 ring.py sizes.txt                    one "A x B x C" per line
  python3 ring.py sizes.txt --lip 0.8          thicker lips (e.g. sintered metal)
  python3 ring.py sizes.txt --lip-bottom 0.2   thin lip under the groove (low action)
  python3 ring.py sizes.txt --plate            all rings in one STL (out/plate.stl)

Needs: Python 3, numpy, fonttools   (python3 -m pip install --user numpy fonttools)
"""
import argparse
import csv
import math
import os
import re
import struct
import sys

import numpy as np

# ---------------------------------------------------------------- defaults
DEFAULTS = dict(
    lip=0.5,              # solid lip above the groove (and below it, unless lip_bottom is set)
    lip_bottom=None,      # solid lip below the groove; None = same as lip
    groove_shallow=0.0,   # groove circle centre sits this far OUTSIDE the outer wall:
                          # 0 = exact semicircle; >0 = slightly less than a semicircle.
                          # Never negative, so the groove has no undercut to trap a string.
    min_text_height=2.0,  # smaller than this and the label is left off (unreadable when printed)
    max_text_height=None, # optional cap; default: as large as the face allows
    text_depth=0.6,       # how deep the label is engraved
    min_floor=0.6,        # material left under the engraving
    text_margin=0.5,      # minimum material around the label
    min_wall=1.0,         # minimum wall between hole and groove bottom
    segments=240,         # facets around the circle
)
HERE = os.path.dirname(os.path.abspath(__file__))


# ================================================================ earcut
# Polygon-with-holes triangulation (port of the mapbox/earcut algorithm).
class _Node:
    __slots__ = ("i", "x", "y", "prev", "next", "steiner")

    def __init__(self, i, x, y):
        self.i, self.x, self.y = i, x, y
        self.prev = self.next = None
        self.steiner = False


def earcut(data, hole_indices):
    """data: flat [x0,y0,x1,y1,...]; hole_indices: vertex index where each hole starts."""
    has_holes = bool(hole_indices)
    outer_len = hole_indices[0] * 2 if has_holes else len(data)
    outer = _linked_list(data, 0, outer_len, True)
    tris = []
    if outer is None or outer.next is outer.prev:
        return tris
    if has_holes:
        outer = _eliminate_holes(data, hole_indices, outer)
    _earcut_linked(outer, tris, 0)
    return tris


def _linked_list(data, start, end, clockwise):
    last = None
    if clockwise == (_signed_area(data, start, end) > 0):
        for i in range(start, end, 2):
            last = _insert(i // 2, data[i], data[i + 1], last)
    else:
        for i in range(end - 2, start - 2, -2):
            last = _insert(i // 2, data[i], data[i + 1], last)
    if last and _equals(last, last.next):
        _remove(last)
        last = last.next
    return last


def _filter_points(start, end=None):
    if start is None:
        return start
    if end is None:
        end = start
    p = start
    while True:
        again = False
        if not p.steiner and (_equals(p, p.next) or _area(p.prev, p, p.next) == 0):
            _remove(p)
            p = end = p.prev
            if p is p.next:
                break
            again = True
        else:
            p = p.next
        if not (again or p is not end):
            break
    return end


def _earcut_linked(ear, tris, pass_):
    if ear is None:
        return
    stop = ear
    while ear.prev is not ear.next:
        prev, nxt = ear.prev, ear.next
        if _is_ear(ear):
            tris.append((prev.i, ear.i, nxt.i))
            _remove(ear)
            ear = nxt.next
            stop = nxt.next
            continue
        ear = nxt
        if ear is stop:
            if pass_ == 0:
                _earcut_linked(_filter_points(ear), tris, 1)
            elif pass_ == 1:
                ear = _cure_local_intersections(_filter_points(ear), tris)
                _earcut_linked(ear, tris, 2)
            elif pass_ == 2:
                _split_earcut(ear, tris)
            break


def _is_ear(ear):
    a, b, c = ear.prev, ear, ear.next
    if _area(a, b, c) >= 0:
        return False
    x0, x1 = min(a.x, b.x, c.x), max(a.x, b.x, c.x)
    y0, y1 = min(a.y, b.y, c.y), max(a.y, b.y, c.y)
    p = c.next
    while p is not a:
        if (x0 <= p.x <= x1 and y0 <= p.y <= y1 and
                _point_in_triangle(a.x, a.y, b.x, b.y, c.x, c.y, p.x, p.y) and
                _area(p.prev, p, p.next) >= 0):
            return False
        p = p.next
    return True


def _cure_local_intersections(start, tris):
    p = start
    while True:
        a, b = p.prev, p.next.next
        if (not _equals(a, b) and _intersects(a, p, p.next, b) and
                _locally_inside(a, b) and _locally_inside(b, a)):
            tris.append((a.i, p.i, b.i))
            _remove(p)
            _remove(p.next)
            p = start = b
        p = p.next
        if p is start:
            break
    return _filter_points(p)


def _split_earcut(start, tris):
    a = start
    while True:
        b = a.next.next
        while b is not a.prev:
            if a.i != b.i and _is_valid_diagonal(a, b):
                c = _split_polygon(a, b)
                a = _filter_points(a, a.next)
                c = _filter_points(c, c.next)
                _earcut_linked(a, tris, 0)
                _earcut_linked(c, tris, 0)
                return
            b = b.next
        a = a.next
        if a is start:
            break


def _eliminate_holes(data, hole_indices, outer):
    queue = []
    n = len(hole_indices)
    for k in range(n):
        start = hole_indices[k] * 2
        end = hole_indices[k + 1] * 2 if k < n - 1 else len(data)
        lst = _linked_list(data, start, end, False)
        if lst is lst.next:
            lst.steiner = True
        queue.append(_get_leftmost(lst))
    queue.sort(key=lambda nd: (nd.x, nd.y))
    for h in queue:
        outer = _eliminate_hole(h, outer)
    return outer


def _eliminate_hole(hole, outer):
    bridge = _find_hole_bridge(hole, outer)
    if bridge is None:
        return outer
    bridge_rev = _split_polygon(bridge, hole)
    _filter_points(bridge_rev, bridge_rev.next)
    return _filter_points(bridge, bridge.next)


def _find_hole_bridge(hole, outer):
    p = outer
    hx, hy = hole.x, hole.y
    qx = -math.inf
    m = None
    while True:
        if hy <= p.y and hy >= p.next.y and p.next.y != p.y:
            x = p.x + (hy - p.y) * (p.next.x - p.x) / (p.next.y - p.y)
            if hx >= x > qx:
                qx = x
                m = p if p.x < p.next.x else p.next
                if x == hx:
                    return m
        p = p.next
        if p is outer:
            break
    if m is None:
        return None
    stop = m
    mx, my = m.x, m.y
    tan_min = math.inf
    p = m
    while True:
        if (hx >= p.x >= mx and hx != p.x and
                _point_in_triangle(hx if hy < my else qx, hy, mx, my,
                                   qx if hy < my else hx, hy, p.x, p.y)):
            tan = abs(hy - p.y) / (hx - p.x)
            if _locally_inside(p, hole) and (
                    tan < tan_min or (tan == tan_min and (
                        p.x > m.x or (p.x == m.x and _sector_contains_sector(m, p))))):
                m = p
                tan_min = tan
        p = p.next
        if p is stop:
            break
    return m


def _sector_contains_sector(m, p):
    return _area(m.prev, m, p.prev) < 0 and _area(p.next, m, m.next) < 0


def _get_leftmost(start):
    p = start
    left = start
    while True:
        if p.x < left.x or (p.x == left.x and p.y < left.y):
            left = p
        p = p.next
        if p is start:
            break
    return left


def _point_in_triangle(ax, ay, bx, by, cx, cy, px, py):
    return ((cx - px) * (ay - py) >= (ax - px) * (cy - py) and
            (ax - px) * (by - py) >= (bx - px) * (ay - py) and
            (bx - px) * (cy - py) >= (cx - px) * (by - py))


def _is_valid_diagonal(a, b):
    return (a.next.i != b.i and a.prev.i != b.i and not _intersects_polygon(a, b) and
            ((_locally_inside(a, b) and _locally_inside(b, a) and _middle_inside(a, b) and
              (_area(a.prev, a, b.prev) or _area(a, b.prev, b))) or
             (_equals(a, b) and _area(a.prev, a, a.next) > 0 and _area(b.prev, b, b.next) > 0)))


def _area(p, q, r):
    return (q.y - p.y) * (r.x - q.x) - (q.x - p.x) * (r.y - q.y)


def _equals(p1, p2):
    return p1.x == p2.x and p1.y == p2.y


def _intersects(p1, q1, p2, q2):
    def sign(v):
        return (v > 0) - (v < 0)
    o1 = sign(_area(p1, q1, p2)); o2 = sign(_area(p1, q1, q2))
    o3 = sign(_area(p2, q2, p1)); o4 = sign(_area(p2, q2, q1))
    if o1 != o2 and o3 != o4:
        return True
    if o1 == 0 and _on_segment(p1, p2, q1): return True
    if o2 == 0 and _on_segment(p1, q2, q1): return True
    if o3 == 0 and _on_segment(p2, p1, q2): return True
    if o4 == 0 and _on_segment(p2, q1, q2): return True
    return False


def _on_segment(p, q, r):
    return (min(p.x, r.x) <= q.x <= max(p.x, r.x) and
            min(p.y, r.y) <= q.y <= max(p.y, r.y))


def _intersects_polygon(a, b):
    p = a
    while True:
        if (p.i != a.i and p.next.i != a.i and p.i != b.i and p.next.i != b.i and
                _intersects(p, p.next, a, b)):
            return True
        p = p.next
        if p is a:
            break
    return False


def _locally_inside(a, b):
    if _area(a.prev, a, a.next) < 0:
        return _area(a, b, a.next) >= 0 and _area(a, a.prev, b) >= 0
    return _area(a, b, a.prev) < 0 or _area(a, a.next, b) < 0


def _middle_inside(a, b):
    p = a
    inside = False
    px, py = (a.x + b.x) / 2, (a.y + b.y) / 2
    while True:
        if ((p.y > py) != (p.next.y > py) and p.next.y != p.y and
                px < (p.next.x - p.x) * (py - p.y) / (p.next.y - p.y) + p.x):
            inside = not inside
        p = p.next
        if p is a:
            break
    return inside


def _split_polygon(a, b):
    a2 = _Node(a.i, a.x, a.y)
    b2 = _Node(b.i, b.x, b.y)
    an, bp = a.next, b.prev
    a.next = b; b.prev = a
    a2.next = an; an.prev = a2
    b2.next = a2; a2.prev = b2
    bp.next = b2; b2.prev = bp
    return b2


def _insert(i, x, y, last):
    p = _Node(i, x, y)
    if last is None:
        p.prev = p.next = p
    else:
        p.next = last.next
        p.prev = last
        last.next.prev = p
        last.next = p
    return p


def _remove(p):
    p.next.prev = p.prev
    p.prev.next = p.next


def _signed_area(data, start, end):
    s = 0.0
    j = end - 2
    for i in range(start, end, 2):
        s += (data[j] - data[i]) * (data[i + 1] + data[j + 1])
        j = i
    return s


# ================================================================ 2D helpers
def poly_area(pts):
    x, y = pts[:, 0], pts[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def point_in_poly(pt, poly):
    x, y = pt
    inside = False
    n = len(poly)
    for k in range(n):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def circle(r, n):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.column_stack([r * np.cos(a), r * np.sin(a)])


def triangulate(outer, holes):
    """Triangulate a polygon with holes. Returns (points Nx2, triangles Mx3)."""
    rings = [outer] + list(holes)
    data, hole_idx, n = [], [], 0
    for k, ring in enumerate(rings):
        if k > 0:
            hole_idx.append(n)
        data.extend(ring.ravel().tolist())
        n += len(ring)
    pts = np.vstack(rings)
    tris = np.array(earcut(data, hole_idx), dtype=int).reshape(-1, 3)
    return pts, tris


# ================================================================ text
def text_polygons(text, font_path, cap_height):
    """Return list of (outer, [holes]) polygons in mm, text centred at origin."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.basePen import BasePen

    class FlatPen(BasePen):
        def __init__(self, glyphset, steps=16):
            super().__init__(glyphset)
            self.contours, self.cur, self.steps = [], [], steps

        def _moveTo(self, p):
            self.cur = [p]

        def _lineTo(self, p):
            self.cur.append(p)

        def _qCurveToOne(self, p1, p2):
            p0 = self.cur[-1]
            for t in np.linspace(0, 1, self.steps + 1)[1:]:
                self.cur.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                                 (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))

        def _curveToOne(self, p1, p2, p3):
            p0 = self.cur[-1]
            for t in np.linspace(0, 1, self.steps + 1)[1:]:
                u = 1 - t
                self.cur.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                                 u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))

        def _closePath(self):
            if len(self.cur) > 2:
                self.contours.append(self.cur)
            self.cur = []

        _endPath = _closePath

    font = TTFont(font_path)
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    hmtx = font["hmtx"]
    cap = getattr(font["OS/2"], "sCapHeight", 0) or font["head"].unitsPerEm * 0.73
    scale = cap_height / cap

    contours, x = [], 0.0
    for ch in text:
        gname = cmap.get(ord(ch))
        if gname is None:
            raise ValueError(f"font has no glyph for {ch!r}")
        pen = FlatPen(gs)
        gs[gname].draw(pen)
        for c in pen.contours:
            a = np.array(c, float)
            if np.allclose(a[0], a[-1]):
                a = a[:-1]
            a[:, 0] += x
            contours.append(a * scale)
        x += hmtx[gname][0]

    # drop duplicate consecutive points
    clean = []
    for c in contours:
        keep = [0] + [k for k in range(1, len(c)) if np.hypot(*(c[k] - c[k - 1])) > 1e-6]
        c = c[keep]
        if np.hypot(*(c[0] - c[-1])) < 1e-6:
            c = c[:-1]
        # drop collinear points (the triangulator would skip them and leave gaps)
        changed = True
        while changed and len(c) > 3:
            changed = False
            prv, nxt = np.roll(c, 1, 0), np.roll(c, -1, 0)
            cross = (c[:, 0] - prv[:, 0]) * (nxt[:, 1] - prv[:, 1]) - \
                    (c[:, 1] - prv[:, 1]) * (nxt[:, 0] - prv[:, 0])
            k = int(np.argmin(np.abs(cross)))
            if abs(cross[k]) < 1e-9:
                c = np.delete(c, k, 0)
                changed = True
        if len(c) >= 3:
            clean.append(c)
    contours = clean
    if not contours:
        return []

    allpts = np.vstack(contours)
    centre = (allpts.min(0) + allpts.max(0)) / 2
    contours = [c - centre for c in contours]

    # group by nesting depth: even depth = solid outline, odd = hole in it
    depth = []
    for i, c in enumerate(contours):
        d = sum(1 for j, o in enumerate(contours) if j != i and point_in_poly(c[0], o))
        depth.append(d)
    polys = []
    for i, c in enumerate(contours):
        if depth[i] % 2 == 0:
            outer = c if poly_area(c) > 0 else c[::-1]
            polys.append([outer, []])
    for i, c in enumerate(contours):
        if depth[i] % 2 == 1:
            best, best_area = None, math.inf
            for p in polys:
                if point_in_poly(c[0], p[0]):
                    a = abs(poly_area(p[0]))
                    if a < best_area:
                        best, best_area = p, a
            if best is not None:
                best[1].append(c if poly_area(c) < 0 else c[::-1])
    return polys


def densify(poly, max_seg):
    out = []
    n = len(poly)
    for k in range(n):
        a, b = poly[k], poly[(k + 1) % n]
        m = max(1, int(math.ceil(np.hypot(*(b - a)) / max_seg)))
        for j in range(m):
            out.append(a + (b - a) * j / m)
    return np.array(out)


def label_outlines(text, font_path):
    """Glyph polygons at cap height 1, centred on their bounding box, edges densified.
    Returns (glyphs, (width, height))."""
    g = text_polygons(text, font_path, 1.0)
    g = [[densify(o, 0.04), [densify(h, 0.04) for h in hs]] for o, hs in g]
    allp = np.vstack([p[0] for p in g])
    lo, hi = allp.min(0), allp.max(0)
    c = (lo + hi) / 2
    g = [[o - c, [h - c for h in hs]] for o, hs in g]
    return g, tuple(hi - lo)


def simplify(poly, tol=1e-7):
    """Drop points lying on the straight line between their neighbours."""
    c = np.asarray(poly, float)
    changed = True
    while changed and len(c) > 3:
        changed = False
        prv, nxt = np.roll(c, 1, 0), np.roll(c, -1, 0)
        cross = (c[:, 0] - prv[:, 0]) * (nxt[:, 1] - prv[:, 1]) - \
                (c[:, 1] - prv[:, 1]) * (nxt[:, 0] - prv[:, 0])
        seg = np.hypot(*(nxt - prv).T) + 1e-12
        k = int(np.argmin(np.abs(cross) / seg))
        if abs(cross[k]) / seg[k] < tol:
            c = np.delete(c, k, 0)
            changed = True
    return c


def finish_glyphs(g):
    return [[simplify(o), [simplify(h) for h in hs]] for o, hs in g]


def _all_points(g):
    return np.vstack([p for o, hs in g for p in [o] + list(hs)])


def _transform(g, f):
    return [[f(o), [f(h) for h in hs]] for o, hs in g]


def _contains_origin(g):
    for o, hs in g:
        if point_in_poly((0.0, 0.0), o) and not any(point_in_poly((0.0, 0.0), h) for h in hs):
            return True
    return False


def _max_feasible(ok, hi, iters=40):
    """Largest h in (0, hi] with ok(h) true, assuming ok is monotone (true up to a limit)."""
    if ok(hi):
        return hi
    lo = 0.0
    for _ in range(iters):
        mid = (lo + hi) / 2
        if ok(mid):
            lo = mid
        else:
            hi = mid
    return lo


def place_disc_label(unit, r_out, r_in, h_min, h_max=None):
    """Place text as large as possible inside radius r_out and outside radius r_in.
    Returns (glyphs, height, 'straight'|'arc') or None if it can't reach h_min."""
    g, (w, hgt) = unit
    P0 = _all_points(g)
    if r_out <= 0:
        return None
    cap = h_max if h_max else 2 * r_out

    def straight_pos(h):
        P = P0 * (h / hgt)
        if r_in <= 0:
            return (0.0, 0.0) if np.hypot(P[:, 0], P[:, 1]).max() <= r_out else None
        good = []
        for yc in np.linspace(0, r_out, 300):
            r = np.hypot(P[:, 0], P[:, 1] + yc)
            if r.max() <= r_out and r.min() >= r_in:
                good.append(yc)
        if not good:
            return None
        return (0.0, (min(good) + max(good)) / 2)

    h_s = _max_feasible(lambda h: straight_pos(h) is not None, cap)
    h_a = 0.0
    if r_in > 0:
        # curved: baseline on a circle just outside the hole, letters standing outwards
        def arc_ok(h):
            if h > r_out - r_in:
                return False
            return w * h / hgt / (r_in + h / 2) <= 1.6 * math.pi
        h_a = _max_feasible(arc_ok, min(cap, r_out - r_in))
    if max(h_s, h_a) < h_min:
        return None
    if h_s >= 0.95 * h_a:
        s = h_s / hgt
        pos = np.array(straight_pos(h_s))
        out = _transform(g, lambda p: p * s + pos)
        if r_in > 0 and _contains_origin(out):
            return None
        return out, h_s, "straight"
    h = h_a
    s = h / hgt
    rm = r_in + h / 2

    def warp(p):
        x = p[:, 0] * s
        r = r_in + p[:, 1] * s + h / 2
        ang = math.pi / 2 - x / rm
        return np.column_stack([r * np.cos(ang), r * np.sin(ang)])
    return _transform(g, warp), h, "arc"


# ================================================================ solid
def build_ring(ring_diameter, groove_diameter, hole_diameter, label=None,
               font_path=None, **kw):
    o = dict(DEFAULTS); o.update({k: v for k, v in kw.items() if v is not None})
    D, G, hole = float(ring_diameter), float(groove_diameter), float(hole_diameter)
    lip, n = o["lip"], int(o["segments"])
    lip_b = lip if o["lip_bottom"] is None else float(o["lip_bottom"])
    if lip <= 0 or lip_b <= 0:
        raise ValueError("--lip and --lip-bottom must be more than 0")

    H = G + lip + lip_b                      # overall ring height
    r_bottom = D / 2                         # groove bottom radius
    rg = G / 2                               # groove profile radius
    shallow = o["groove_shallow"]
    if not 0 <= shallow < rg:
        raise ValueError(f"--groove-shallow must be between 0 and {rg:g} (half the groove diameter)")
    depth = rg - shallow                     # groove depth from outer wall
    R = r_bottom + depth                     # outer radius
    rc = r_bottom + rg                       # centre of groove profile
    zc = lip_b + G / 2                       # groove centre height (string line)
    off = R - rc                             # = -shallow (centre on or outside the wall)
    Rh = hole / 2

    if D <= 0 or G <= 0:
        raise ValueError("ring diameter and groove diameter must be > 0")
    if Rh and Rh > r_bottom - o["min_wall"]:
        raise ValueError(f"hole {hole:g} mm too big for ring diameter {D:g} mm "
                         f"(max {2 * (r_bottom - o['min_wall']):g} mm)")
    half_open = math.sqrt(rg * rg - off * off)   # groove opening half-height at wall

    # ---- cross-section profile (r, z), walked counter-clockwise
    # groove circle meets the outer wall at angles -alpha (lower) and +alpha (upper);
    # the groove surface is the part through angle pi, so sweep -alpha -> alpha - 2pi
    arc_n = 32
    alpha = math.acos(max(-1.0, min(1.0, off / rg)))
    sweep = np.linspace(-alpha, alpha - 2 * math.pi, arc_n + 1)
    groove = np.column_stack([rc + rg * np.cos(sweep), zc + rg * np.sin(sweep)])
    groove[0] = (R, zc - half_open)
    groove[-1] = (R, zc + half_open)

    profile_side = [(R, 0.0)] + [tuple(p) for p in groove] + [(R, H)]   # outer side, going up

    tris = []  # list of 3x3 arrays

    def add(a, b, c, want):
        a, b, c = np.asarray(a, float), np.asarray(b, float), np.asarray(c, float)
        nrm = np.cross(b - a, c - a)
        if np.dot(nrm, want) < 0:
            b, c = c, b
        tris.append((a, b, c))

    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    cs, sn = np.cos(th), np.sin(th)

    def revolve(prof):
        for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
            dr, dz = r1 - r0, z1 - z0
            nr, nz = dz, -dr          # right-hand normal of an upward-walked outer side
            for k in range(n):
                k2 = (k + 1) % n
                p00 = (r0 * cs[k], r0 * sn[k], z0); p01 = (r0 * cs[k2], r0 * sn[k2], z0)
                p10 = (r1 * cs[k], r1 * sn[k], z1); p11 = (r1 * cs[k2], r1 * sn[k2], z1)
                tm = th[k] + np.pi / n
                want = (nr * math.cos(tm), nr * math.sin(tm), nz)
                if r0 > 1e-12:
                    add(p00, p01, p11, want)
                if r1 > 1e-12:
                    add(p00, p11, p10, want)

    # outer side: walked upward, material is on the -r side -> normal (dz, -dr) outward
    revolve(profile_side)
    if Rh > 0:
        # hole wall walked downward so the same right-hand rule gives inward (-r) normal
        revolve([(Rh, H), (Rh, 0.0)])

    outer_ring = circle(R, n)
    hole_ring = circle(Rh, n)[::-1] if Rh > 0 else None

    # ---- bottom face
    pts, tt = triangulate(outer_ring, [hole_ring] if Rh > 0 else [])
    for t in tt:
        add((*pts[t[0]], 0.0), (*pts[t[1]], 0.0), (*pts[t[2]], 0.0), (0, 0, -1))

    # ---- label: just the number, as large as fits inside the groove bottom (and clear
    #      of the hole); straight, or curved round the band if that allows bigger digits
    glyphs, text_info = [], ""
    if kw.get("label_glyphs") is not None:
        glyphs, text_info = kw["label_glyphs"]
        glyphs = finish_glyphs(glyphs)
    else:
        text = f"{D:g}" if label is None else (label or "")
        if text:
            m = o["text_margin"]
            unit = label_outlines(text, font_path or find_font())
            res = place_disc_label(unit, r_bottom - m, (Rh + m) if Rh > 0 else 0.0,
                                   o["min_text_height"], o["max_text_height"])
            if res is None:
                text_info = "too small for a label"
            else:
                glyphs, hh, style = res
                glyphs = finish_glyphs(glyphs)
                text_info = f"label '{text}' {hh:.1f} mm tall" + (", curved" if style == "arc" else "")
    td = min(o["text_depth"], H - o["min_floor"])
    zf = H - td
    # ---- top face (with label outlines cut out), label floors, walls, islands
    top_holes = ([hole_ring] if Rh > 0 else []) + [g[0] for g in glyphs]
    pts, tt = triangulate(outer_ring, top_holes)
    for t in tt:
        add((*pts[t[0]], H), (*pts[t[1]], H), (*pts[t[2]], H), (0, 0, 1))
    for outer, holes in glyphs:
        # floor of the engraving
        p2, t2 = triangulate(outer, holes)
        for t in t2:
            add((*p2[t[0]], zf), (*p2[t[1]], zf), (*p2[t[2]], zf), (0, 0, 1))
        # islands (e.g. inside of 0, 6, 8, 9) stay at full height
        for hh in holes:
            p3, t3 = triangulate(hh[::-1], [])
            for t in t3:
                add((*p3[t[0]], H), (*p3[t[1]], H), (*p3[t[2]], H), (0, 0, 1))
        # walls: outline CCW / holes CW, so the left normal points into the engraving
        for ring in [outer] + holes:
            for k in range(len(ring)):
                a, b = ring[k], ring[(k + 1) % len(ring)]
                d = b - a
                want = (-d[1], d[0], 0.0)
                add((*a, zf), (*b, zf), (*b, H), want)
                add((*a, zf), (*b, H), (*a, H), want)

    tris = repair_t_junctions(np.array(tris))
    info = dict(outer_diameter=2 * R, height=H, lip=lip, lip_bottom=lip_b, string_line=zc,
                ring_diameter=D, groove_diameter=G,
                groove_depth=depth, hole_diameter=hole, label=text_info,
                profile=np.array(profile_side), hole_radius=Rh, glyphs=glyphs,
                text_floor=zf)
    return tris, info


def find_font():
    cands = [os.path.join(HERE, "DejaVuSans-Bold.ttf"),
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
             "C:/Windows/Fonts/arialbd.ttf",
             "/Library/Fonts/Arial Bold.ttf",
             "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]
    try:
        import matplotlib
        cands.insert(1, os.path.join(os.path.dirname(matplotlib.__file__),
                                     "mpl-data/fonts/ttf/DejaVuSans-Bold.ttf"))
    except ImportError:
        pass
    for c in cands:
        if os.path.exists(c):
            return c
    raise FileNotFoundError("no font found; put DejaVuSans-Bold.ttf next to ring.py or use --font")


# ================================================================ output
def write_stl(path, tris, name="ring"):
    tris = np.asarray(tris, dtype=np.float64)
    nrm = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    ln = np.linalg.norm(nrm, axis=1, keepdims=True)
    nrm = np.divide(nrm, ln, out=np.zeros_like(nrm), where=ln > 0)
    with open(path, "wb") as f:
        f.write(name.encode()[:80].ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        rec = np.zeros(len(tris), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
        rec["n"] = nrm
        rec["v"] = tris
        f.write(rec.tobytes())


def repair_t_junctions(tris, tol=1e-6):
    """Split triangles whose edge has another mesh vertex lying on it.

    The triangulator can merge collinear points that belong to different outlines
    (e.g. the baselines of two letters), which leaves hairline cracks. This fixes them.
    """
    for _ in range(5):
        v = np.round(tris.reshape(-1, 3), 6)
        uniq, idx = np.unique(v, axis=0, return_inverse=True)
        f = idx.reshape(-1, 3)
        edges = {}
        for a, b, c in f:
            for e in ((a, b), (b, c), (c, a)):
                edges[e] = edges.get(e, 0) + 1
        open_edges = [e for e in edges if (e[1], e[0]) not in edges]
        if not open_edges:
            return tris
        open_verts = np.unique(np.array(open_edges).ravel())
        cand = uniq[open_verts]
        splits = {}
        for a, b in open_edges:
            pa, pb = uniq[a], uniq[b]
            d = pb - pa
            L2 = float(d @ d)
            if L2 == 0:
                continue
            t = (cand - pa) @ d / L2
            dist = np.linalg.norm(pa + np.outer(t, d) - cand, axis=1)
            on = (t > 1e-9) & (t < 1 - 1e-9) & (dist < tol)
            if on.any():
                order = np.argsort(t[on])
                splits[(a, b)] = open_verts[on][order]
        if not splits:
            return tris
        out = []
        for a, b, c in f:
            done = False
            for (p, q, r) in ((a, b, c), (b, c, a), (c, a, b)):
                if (p, q) in splits:
                    chain = [p] + list(splits[(p, q)]) + [q]
                    for s, e in zip(chain[:-1], chain[1:]):
                        out.append((uniq[s], uniq[e], uniq[r]))
                    done = True
                    break
            if not done:
                out.append((uniq[a], uniq[b], uniq[c]))
        tris = np.array(out)
    return tris


def check_mesh(tris):
    """Watertight + consistently oriented + positive volume. Returns (ok, volume, msg)."""
    v = np.round(tris.reshape(-1, 3), 6)
    uniq, idx = np.unique(v, axis=0, return_inverse=True)
    f = idx.reshape(-1, 3)
    edges = {}
    for a, b, c in f:
        for e in ((a, b), (b, c), (c, a)):
            edges[e] = edges.get(e, 0) + 1
    bad = [e for e, cnt in edges.items() if cnt != 1 or edges.get((e[1], e[0]), 0) != 1]
    vol = float(np.sum(np.einsum("ij,ij->i", tris[:, 0], np.cross(tris[:, 1], tris[:, 2]))) / 6)
    ok = not bad and vol > 0
    return ok, vol, f"{len(bad)} bad edges" if bad else "watertight, consistently oriented"


def fmt(x):
    return f"{x:g}"


def fname_for(D, G, hole):
    """File name 'A x B x C.stl': ring diameter x groove diameter x hole diameter."""
    return f"{fmt(D)} x {fmt(G)} x {fmt(hole)}.stl"


def parse_spec(text):
    """'19.5 x 2 x 13' (or 19.5x2x13, 19.5,2,13) -> (19.5, 2.0, 13.0). Hole may be omitted (0)."""
    parts = [p for p in re.split(r"[xX*,;\s]+", text.strip()) if p]
    if len(parts) not in (2, 3):
        raise ValueError(f"can't read size '{text}' (expected A x B x C)")
    vals = [float(p) for p in parts] + ([0.0] if len(parts) == 2 else [])
    return tuple(vals)


def read_jobs(item):
    """A size spec, a .txt file (one 'A x B x C' per line) or a .csv file."""
    low = item.lower()
    jobs = []
    if low.endswith(".csv"):
        with open(item, newline="") as fh:
            for row in csv.DictReader(fh):
                row = {k.strip().lower(): (v or "").strip() for k, v in row.items() if k}
                if not row.get("ring_diameter"):
                    continue
                jobs.append((float(row["ring_diameter"]), float(row.get("groove_diameter") or 2),
                             float(row.get("hole_diameter") or 0), row.get("label") or None))
    elif low.endswith(".txt"):
        with open(item) as fh:
            for line in fh:
                line = line.split("#")[0].strip()
                if line:
                    jobs.append((*parse_spec(line), None))
    else:
        jobs.append((*parse_spec(item), None))
    return jobs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sizes", nargs="+",
                    help="'A x B x C' sizes and/or .txt/.csv files of sizes")
    ap.add_argument("--label", default=None,
                    help="override the engraved text ('' or none = no label)")
    ap.add_argument("--lip", type=float, help=f"lip above the groove, and below it unless "
                    f"--lip-bottom is given (default {DEFAULTS['lip']})")
    ap.add_argument("--lip-bottom", type=float,
                    help="lip below the groove (default: same as --lip). Thin = ring sits lower")
    ap.add_argument("--groove-shallow", type=float,
                    help="make the groove less than a semicircle: its centre moves this far "
                         "outside the outer edge (default 0 = exact semicircle)")
    ap.add_argument("--min-text-height", type=float,
                    help=f"leave the label off if digits would be smaller (default {DEFAULTS['min_text_height']})")
    ap.add_argument("--max-text-height", type=float,
                    help="cap the digit height (default: as large as fits)")
    ap.add_argument("--text-depth", type=float, help=f"default {DEFAULTS['text_depth']}")
    ap.add_argument("--segments", type=int, help=f"facets around (default {DEFAULTS['segments']})")
    ap.add_argument("--font", help="TTF font for the label")
    ap.add_argument("--out", default="out", help="output folder (default: out)")
    ap.add_argument("--plate", action="store_true",
                    help="put all rings into one STL laid out for printing together")
    ap.add_argument("--bed", default="200x200",
                    help="print bed size W x D in mm for --plate (default 200x200)")
    ap.add_argument("--gap", type=float, default=3.0,
                    help="space between rings on the plate in mm (default 3)")
    a = ap.parse_args(argv)

    jobs = []
    for item in a.sizes:
        jobs += read_jobs(item)

    os.makedirs(a.out, exist_ok=True)
    failed = 0
    built = []
    for D, G, hole, row_label in jobs:
        label = row_label if row_label is not None else a.label
        if isinstance(label, str) and label.lower() == "none":
            label = ""
        name = fname_for(D, G, hole)
        try:
            tris, info = build_ring(D, G, hole, label=label, font_path=a.font,
                                    lip=a.lip, lip_bottom=a.lip_bottom,
                                    groove_shallow=a.groove_shallow,
                                    min_text_height=a.min_text_height,
                                    max_text_height=a.max_text_height,
                                    text_depth=a.text_depth, segments=a.segments)
        except ValueError as e:
            print(f"SKIPPED {name}: {e}")
            failed += 1
            continue
        ok, vol, msg = check_mesh(tris)
        if a.plate:
            built.append((name[:-4], info["outer_diameter"], tris))
        else:
            write_stl(os.path.join(a.out, name), tris, name[:-4])
        print(f"{name[:-4] if a.plate else name}: outside {info['outer_diameter']:.2f} mm, height {info['height']:.2f} mm, "
              f"lips {info['lip']:g} top / {info['lip_bottom']:g} bottom, groove depth {info['groove_depth']:.2f} mm; {info['label'] or 'no label'}; "
              f"{vol:.0f} mm3; {msg}")
        if not ok:
            failed += 1
    if a.plate and built:
        try:
            bed = parse_spec(a.bed)[:2]
        except ValueError:
            ap.error("--bed must look like 220x220")
        plates = layout_plates(built, bed[0], bed[1], a.gap)
        for k, placed in enumerate(plates, 1):
            fname = "plate.stl" if len(plates) == 1 else f"plate {k}.stl"
            tris = np.concatenate([t for _, _, t in placed])
            write_stl(os.path.join(a.out, fname), tris, fname[:-4])
            xs = tris[:, :, 0]; ys = tris[:, :, 1]
            print(f"\n{fname}: {len(placed)} rings, "
                  f"{xs.max() - xs.min():.0f} x {ys.max() - ys.min():.0f} mm")
            for row in _rows_of(placed):
                print("   " + "   |   ".join(row))
    return 1 if failed else 0


def layout_plates(items, bed_w, bed_d, gap):
    """Row packing, largest first. items: (name, diameter, tris). Returns list of plates,
    each a list of (name, (x, y), moved_tris) centred on the bed origin."""
    order = sorted(items, key=lambda it: -it[1])
    for name, d, _ in order:
        if d > min(bed_w, bed_d):
            raise SystemExit(f"{name} ({d:.1f} mm) is bigger than the bed")
    plates, cur, rows = [], [], []
    x = y = row_h = 0.0
    row = []
    def close_plate():
        if not cur:
            return
        allx = [p[1][0] for p in cur]; ally = [p[1][1] for p in cur]
        ds = [p[3] for p in cur]
        minx = min(px - d / 2 for px, d in zip(allx, ds)); maxx = max(px + d / 2 for px, d in zip(allx, ds))
        miny = min(py - d / 2 for py, d in zip(ally, ds)); maxy = max(py + d / 2 for py, d in zip(ally, ds))
        cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
        placed = []
        for name, (px, py), t, d, r in cur:
            moved = t.copy()
            moved[:, :, 0] += px - cx
            moved[:, :, 1] += py - cy
            placed.append((name, r, moved))
        plates.append(placed)
    r_idx = 0
    for name, d, t in order:
        if x > 0 and x + d > bed_w:            # new row
            y += row_h + gap
            x, row_h = 0.0, 0.0
            r_idx += 1
        if y + d > bed_d:                      # new plate
            close_plate()
            cur, x, y, row_h, r_idx = [], 0.0, 0.0, 0.0, 0
        # first row goes at the back (+y), matching the listing printed top-down
        cur.append((name, (x + d / 2, -(y + d / 2)), t, d, r_idx))
        x += d + gap
        row_h = max(row_h, d)
    close_plate()
    return plates


def _rows_of(placed):
    rows = {}
    for name, r, _ in placed:
        rows.setdefault(r, []).append(name)
    return [rows[k] for k in sorted(rows)]


if __name__ == "__main__":
    sys.exit(main())
