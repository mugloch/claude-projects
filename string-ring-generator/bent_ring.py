#!/usr/bin/env python3
"""
Bent string ring: the original grooved ring, bent so its middle arches over a
middle string while its two outer sides sit on the two outer strings.

Sizes are written  A x B x C x D  (mm), which is also the output file name:
  A  distance between the groove bottoms on the two outer sides
     (the spacing of the two outer strings)
  B  groove diameter (semicircle centred on the outer edge, as on the flat ring)
  C  centre hole diameter, measured along the strings; 0 = solid (strongest)
  D  clearance: from the string line up to the underside of the arch

The number A is engraved along the flat top of the arch, as large as fits
(standard shape: the flat top widens for it, keeping the sides no steeper than
60 deg, or the steepness the ring needed anyway). Below 2 mm it is left off.

Usage
  python3 bent_ring.py "21 x 2 x 0 x 5"
  python3 bent_ring.py bent_sizes.txt              one "A x B x C x D" per line
  python3 bent_ring.py bent_sizes.txt --plate      all in one STL
  python3 bent_ring.py bent_sizes.txt --supportless    prints without supports (metal)
  python3 bent_ring.py bent_sizes.txt --lip-bottom 0.2  thin lip under the groove, so the
                                                   feet sit lower (e.g. close to a fretboard)
  (a line with only A x B x C uses --clearance, default 5)

Needs ring.py and DejaVuSans-Bold.ttf in the same folder, plus numpy and fonttools.
"""
import argparse
import math
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ring  # the flat-ring generator (same folder)

BEND_DEFAULTS = dict(
    plateau=1.0,       # half-width of the flat top of the arch, over the middle string
    foot_margin=1.0,   # flat material kept inside each groove bottom before the bend starts
    bend_radius=None,  # centre-line bend radius; default = ring thickness
    min_inner_radius=0.5,
)


class Path:
    """Centre line of the bent ring, from the middle outwards (one half)."""

    def __init__(self, h, plateau, x_foot, rho, T, min_inner):
        self.h, self.s_top = h, plateau
        W = x_foot - plateau
        if W <= 0:
            raise ValueError("ring too narrow for the arch")
        rho = min(rho, W / 2) if rho else W / 2
        if rho - T / 2 < min_inner:
            raise ValueError(f"not enough room to bend: needs about "
                             f"{2 * (T / 2 + min_inner) + plateau:.1f} mm between the middle and "
                             f"each foot (ring too small or too thick for this clearance)")

        def horiz(phi):
            straight = (h - 2 * rho * (1 - math.cos(phi))) / math.sin(phi)
            return 2 * rho * math.sin(phi) + straight * math.cos(phi), straight

        # steepest allowed is vertical (or where the two arcs alone give the full rise);
        # find the gentlest angle that fits in W
        phi_max = math.acos(max(-1.0, 1 - h / (2 * rho))) if h < 2 * rho else math.pi / 2
        phi_max = min(phi_max, math.pi / 2)
        lo, hi = 1e-4, phi_max
        if horiz(hi)[0] > W + 1e-9:
            raise ValueError("not enough room to bend")
        for _ in range(100):
            mid = (lo + hi) / 2
            w, st = horiz(mid)
            if w > W:
                lo = mid
            else:
                hi = mid
        self.phi = hi
        self.rho = rho
        self.straight = max(horiz(hi)[1], 0.0)
        self.L1 = self.s_top + rho * self.phi
        self.L2 = self.L1 + self.straight
        self.L3 = self.L2 + rho * self.phi
        # end of bend
        x3, _, _ = self._eval(np.array([self.L3]))
        self.x_foot = float(x3[0])
        self.delta = self.L3 - self.x_foot     # flat ring is this much wider per side

    def _eval(self, s):
        """s >= 0 arc length -> (x, z, slope angle) of the centre line (z relative, 0 at foot)."""
        rho, phi, h = self.rho, self.phi, self.h
        x = np.empty_like(s); z = np.empty_like(s); a = np.empty_like(s)
        m0 = s <= self.s_top
        x[m0] = s[m0]; z[m0] = h; a[m0] = 0
        m1 = (s > self.s_top) & (s <= self.L1)
        t = (s[m1] - self.s_top) / rho
        x[m1] = self.s_top + rho * np.sin(t); z[m1] = h - rho * (1 - np.cos(t)); a[m1] = -t
        xa = self.s_top + rho * math.sin(phi); za = h - rho * (1 - math.cos(phi))
        m2 = (s > self.L1) & (s <= self.L2)
        d = s[m2] - self.L1
        x[m2] = xa + d * math.cos(phi); z[m2] = za - d * math.sin(phi); a[m2] = -phi
        xb = xa + self.straight * math.cos(phi); zb = za - self.straight * math.sin(phi)
        m3 = (s > self.L2) & (s <= self.L3)
        t = (s[m3] - self.L2) / rho   # turning back up: angle from -phi to 0
        ang = -phi + t
        # centre of this arc is above the curve
        cx = xb + rho * math.sin(phi); cz = zb + rho * math.cos(phi)
        x[m3] = cx - rho * np.sin(-ang); z[m3] = cz - rho * np.cos(ang); a[m3] = ang
        xc = cx; zc = cz - rho
        m4 = s > self.L3
        x[m4] = xc + (s[m4] - self.L3); z[m4] = zc; a[m4] = 0
        return x, z, a

    def map(self, u, zrel):
        """flat coordinate u (signed), height relative to mid-thickness -> bent (x, z)."""
        sg = np.sign(u); sg[sg == 0] = 1
        x, z, a = self._eval(np.abs(u))
        nx, nz = -np.sin(a), np.cos(a)          # normal of the half going outwards
        X = x + zrel * nx
        Z = z + zrel * nz
        return sg * X, Z


def refine(tris, need_split, max_passes=40):
    """Conforming edge-midpoint refinement: split every edge for which need_split(p, q) is true."""
    for _ in range(max_passes):
        v = np.round(tris.reshape(-1, 3), 7)
        uniq, idx = np.unique(v, axis=0, return_inverse=True)
        f = idx.reshape(-1, 3)
        e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
        e = np.unique(e, axis=0)
        mark = need_split(uniq[e[:, 0]], uniq[e[:, 1]])
        if not mark.any():
            return tris
        marked = {(int(a), int(b)) for a, b in e[mark]}
        out = []
        P = uniq
        def mid(a, b):
            return (P[a] + P[b]) / 2
        for a, b, c in f:
            ms = [((a, b) if a < b else (b, a)) in marked,
                  ((b, c) if b < c else (c, b)) in marked,
                  ((c, a) if c < a else (a, c)) in marked]
            k = sum(ms)
            A_, B_, C_ = P[a], P[b], P[c]
            if k == 0:
                out.append((A_, B_, C_)); continue
            # rotate so that marked pattern starts at edge ab
            verts = [A_, B_, C_]
            if k == 1:
                i = ms.index(True)
                p, q, r = verts[i], verts[(i + 1) % 3], verts[(i + 2) % 3]
                m = (p + q) / 2
                out += [(p, m, r), (m, q, r)]
            elif k == 2:
                i = ms.index(False)            # unmarked edge is (i, i+1)
                p, q, r = verts[i], verts[(i + 1) % 3], verts[(i + 2) % 3]
                mqr = (q + r) / 2; mrp = (r + p) / 2
                out += [(mrp, mqr, r), (p, q, mqr), (p, mqr, mrp)]
            else:
                mab = (A_ + B_) / 2; mbc = (B_ + C_) / 2; mca = (C_ + A_) / 2
                out += [(A_, mab, mca), (mab, B_, mbc), (mca, mbc, C_), (mab, mbc, mca)]
        tris = np.array(out)
    return tris


def build_bent(A, B, C, hole=0.0, label=None, lip=None, lip_bottom=None, supportless=False,
               support_angle=50.0, **kw):
    """A: groove-bottom spacing, B: groove diameter, C: clearance, hole: centre hole.

    Default: the flat ring bent with constant thickness (needs support under the arch).
    supportless=True: the underside is straight slopes at support_angle (degrees from
    horizontal) up to a short flat ceiling, so nothing overhangs more than that.
    Both keep the ring round (A + B across) when seen from above.
    """
    o = dict(BEND_DEFAULTS); o.update({k: v for k, v in kw.items() if v is not None})
    lip = ring.DEFAULTS["lip"] if lip is None else lip
    lip_b = lip if lip_bottom is None else lip_bottom   # lip under the groove
    T = B + lip + lip_b                       # ring thickness
    zc = lip_b + B / 2                        # string line height above the bed
    h = zc + C                                # arch underside height over the middle string
    x_end = A / 2 - o["foot_margin"]          # bend must be finished inside this
    Rh = hole / 2
    margin = ring.DEFAULTS["text_margin"]
    mt = 0.3                                  # text to edge of the flat top of the arch
    rho = o["bend_radius"] or T
    min_h = kw.get("min_text_height") or ring.DEFAULTS["min_text_height"]
    max_h = kw.get("max_text_height")
    if supportless:
        th = math.radians(support_angle)
        k = math.tan(th)
        extra = T * (1 / math.cos(th) - 1) / k   # top flat is this much wider than the ceiling

    def plateau_for(text_h):
        # standard: the flat top widens to fit the text; supportless: fixed short ceiling
        if supportless or text_h <= 0:
            return o["plateau"]
        return max(o["plateau"], text_h / 2 + mt)

    def make_path(pl):
        return Path(h, pl, x_end, rho, T, o["min_inner_radius"])

    # ---- label: the number A, as large as fits on the flat top of the arch,
    #      running along the strings (clear of the hole and the groove)
    text = f"{A:g}" if label is None else ("" if str(label).lower() == "none" else label)
    glyphs, text_info, text_h = [], "", 0.0
    if text:
        g_unit, (w_u, h_u) = ring.label_outlines(text, kw.get("font_path") or ring.find_font())
        # rotate so the text runs along +y (letters' height across the strings)
        g_rot = ring._transform(g_unit, lambda p: np.column_stack([-p[:, 1], p[:, 0]]))
        P0 = ring._all_points(g_rot)
        r_out = A / 2 - margin
        if not supportless:
            try:
                base_slope = make_path(o["plateau"]).phi
            except ValueError:
                base_slope = None
            slope_cap = max(math.radians(60), base_slope or 0) + 1e-9

        def place(th_):
            """position of the text centre for digit height th_, or None"""
            P = P0 * (th_ / h_u)
            if supportless:
                half = o["plateau"] + extra
            else:
                pl = plateau_for(th_)
                try:
                    if make_path(pl).phi > slope_cap:
                        return None
                except ValueError:
                    return None
                half = pl
            if th_ / 2 + mt > half + 1e-9:
                return None
            ys = np.linspace(-r_out, r_out, 400) if Rh <= 0 else np.linspace(0, r_out, 300)
            good = []
            for yc in ys:
                r = np.hypot(P[:, 0], P[:, 1] + yc)
                if r.max() <= r_out and (Rh <= 0 or r.min() >= Rh + margin):
                    good.append(yc)
            if not good:
                return None
            return (0.0, 0.0) if Rh <= 0 and min(good) <= 0 <= max(good) else \
                (0.0, (min(good) + max(good)) / 2)

        hi = max_h if max_h else A
        text_h = ring._max_feasible(lambda t_: place(t_) is not None, hi)
        if text_h >= min_h:
            pos = np.array(place(text_h))
            sc = text_h / h_u
            glyphs = ring._transform(g_rot, lambda p: p * sc + pos)
            text_info = f"label '{text}' {text_h:.1f} mm tall"
        else:
            text_h = 0.0
            text_info = "too small for a label"
    plateau = plateau_for(text_h)

    if supportless:
        x_f = plateau + h / k                 # where the underside leaves the bed
        x_t = x_f + extra                     # where the top starts rising
        if x_t > x_end + 1e-9:
            need = 2 * (x_t + o["foot_margin"])
            raise ValueError(f"supportless needs A >= {need:.1f} mm with this groove and "
                             f"clearance (or a smaller --support-angle)")
        top_flat = h + T

        def bottom(x):
            return np.clip((x_f - np.abs(x)) * k, 0, h)

        def top(x):
            return np.clip((x_f - np.abs(x)) * k + T / math.cos(th), T, top_flat)
        bend_lo, bend_hi = 0.0, x_t + 0.01
    else:
        path = make_path(plateau)
        # arc length along the centre line as a function of x, to pre-shape the blank
        ss = np.linspace(0, path.L3 + A + B + 10, 8000)
        xs_, _, _ = path._eval(ss)
        bend_lo, bend_hi = plateau, path.x_foot + 0.01

    tris, info = ring.build_ring(A, B, hole, lip=lip, lip_bottom=lip_b, label_glyphs=(glyphs, text_info),
                                 text_depth=kw.get("text_depth"),
                                 groove_shallow=kw.get("groove_shallow"),
                                 segments=kw.get("segments"))

    def need(p, q):
        u0, u1 = p[:, 0], q[:, 0]
        a0, a1 = np.minimum(np.abs(u0), np.abs(u1)), np.maximum(np.abs(u0), np.abs(u1))
        crosses_zero = (u0 * u1) < 0
        span = np.abs(u1 - u0)
        touches = (a1 > bend_lo) & ((a0 < bend_hi) | crosses_zero)
        return touches & (span > (0.25 if supportless else 0.35))
    tris = refine(tris, need)
    v = tris.reshape(-1, 3).copy()
    if supportless:
        b, t = bottom(v[:, 0]), top(v[:, 0])
        v[:, 2] = b + v[:, 2] / T * (t - b)
    else:
        x0 = v[:, 0]
        u = np.sign(x0) * np.interp(np.abs(x0), xs_, ss)
        X, Z = path.map(u, v[:, 2] - T / 2)
        v[:, 0] = X
        v[:, 2] = Z + T / 2
    out = v.reshape(-1, 3, 3)
    # clearance check over the middle string
    pts = out.reshape(-1, 3)
    near = np.abs(pts[:, 0]) < 0.5
    min_under = float(pts[near, 2].min()) if near.any() else float("nan")
    info.update(path=None if supportless else path, T=T, zc=zc, h=h, A=A,
                supportless=supportless,
                slope=support_angle if supportless else math.degrees(path.phi),
                height=float(out[:, :, 2].max()),
                across=float(out[:, :, 0].max() - out[:, :, 0].min()),
                along=float(out[:, :, 1].max() - out[:, :, 1].min()),
                clearance_measured=min_under - zc)
    return out, info


def fname_for(A, B, C, D):
    f = ring.fmt
    return f"{f(A)} x {f(B)} x {f(C)} x {f(D)}.stl"


def parse_spec(text, default_clearance):
    parts = [p for p in re.split(r"[xX*,;\s]+", text.strip()) if p]
    if len(parts) == 3:
        parts.append(str(default_clearance))
    if len(parts) != 4:
        raise ValueError(f"can't read size '{text}' (expected A x B x C x D)")
    return tuple(float(p) for p in parts)


def read_jobs(item, default_clearance):
    if item.lower().endswith(".txt"):
        jobs = []
        with open(item) as fh:
            for line in fh:
                line = line.split("#")[0].strip()
                if line:
                    jobs.append(parse_spec(line, default_clearance))
        return jobs
    return [parse_spec(item, default_clearance)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sizes", nargs="+", help="'A x B x C x D' sizes and/or .txt files of sizes")
    ap.add_argument("--clearance", type=float, default=5.0,
                    help="clearance for lines that give only A x B x C (default 5)")
    ap.add_argument("--label", default=None, help="override engraved text (none = no label)")
    ap.add_argument("--lip", type=float, help=f"lip above the groove, and below it unless "
                    f"--lip-bottom is given (default {ring.DEFAULTS['lip']})")
    ap.add_argument("--lip-bottom", type=float,
                    help="lip below the groove (default: same as --lip). Thin = feet sit lower")
    ap.add_argument("--groove-shallow", type=float, help="groove slightly less than a semicircle")
    ap.add_argument("--supportless", action="store_true",
                    help="shape the arch so it prints without supports (e.g. metal)")
    ap.add_argument("--support-angle", type=float, default=50.0,
                    help="with --supportless: steepest overhang allowed, degrees from "
                         "horizontal (default 50)")
    ap.add_argument("--bend-radius", type=float,
                    help="centre-line radius of the bends (default = ring thickness)")
    ap.add_argument("--min-text-height", type=float,
                    help=f"leave the label off if digits would be smaller (default {ring.DEFAULTS['min_text_height']})")
    ap.add_argument("--max-text-height", type=float, help="cap the digit height (default: as large as fits)")
    ap.add_argument("--text-depth", type=float, help=f"default {ring.DEFAULTS['text_depth']}")
    ap.add_argument("--out", default="out_bent", help="output folder (default: out_bent)")
    ap.add_argument("--plate", action="store_true", help="put all rings into one STL")
    ap.add_argument("--bed", default="220x220", help="bed size W x D for --plate")
    ap.add_argument("--gap", type=float, default=3.0, help="space between rings on the plate")
    a = ap.parse_args(argv)

    jobs = []
    for item in a.sizes:
        jobs += read_jobs(item, a.clearance)
    os.makedirs(a.out, exist_ok=True)
    failed, built = 0, []
    for A, B, C, D in jobs:
        name = fname_for(A, B, C, D)
        try:
            tris, info = build_bent(A, B, D, C, label=a.label, lip=a.lip, lip_bottom=a.lip_bottom,
                                    supportless=a.supportless, support_angle=a.support_angle,
                                    groove_shallow=a.groove_shallow, bend_radius=a.bend_radius,
                                    min_text_height=a.min_text_height,
                                    max_text_height=a.max_text_height, text_depth=a.text_depth)
        except ValueError as e:
            print(f"SKIPPED {name}: {e}")
            failed += 1
            continue
        ok, vol, msg = ring.check_mesh(tris)
        if a.plate:
            built.append((name[:-4], max(info["across"], info["along"]), tris))
        else:
            ring.write_stl(os.path.join(a.out, name), tris, name[:-4])
        shape = (f"supportless, {info['slope']:.0f} deg underside" if info["supportless"]
                 else f"bend r {info['path'].rho:g}, slope {info['slope']:.0f} deg")
        print(f"{name[:-4] if a.plate else name}: {info['across']:.1f} across x {info['along']:.1f} along "
              f"x {info['height']:.1f} tall; lips {info['lip']:g} top / {info['lip_bottom']:g} bottom; clearance {info['clearance_measured']:.2f}; {shape}; "
              f"{info['label'] or 'no label'}; {msg}")
        if not ok:
            failed += 1
    if a.plate and built:
        bed = ring.parse_spec(a.bed)[:2]
        plates = ring.layout_plates(built, bed[0], bed[1], a.gap)
        for k, placed in enumerate(plates, 1):
            fname = "bent plate.stl" if len(plates) == 1 else f"bent plate {k}.stl"
            tris = np.concatenate([t for _, _, t in placed])
            ring.write_stl(os.path.join(a.out, fname), tris, fname[:-4])
            print(f"\n{fname}: {len(placed)} rings")
            for row in ring._rows_of(placed):
                print("   " + "   |   ".join(row))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
