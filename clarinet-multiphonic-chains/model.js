/* Clarinet multiphonic model: a JavaScript port of clarinet_multiphonic.py
   (transfer-matrix bore with tone holes, reed and flared bell; calibrated Oct 2026).
   Usage: const M = ClarinetModel(modelJson); M.predict(tokenSet). */
(function (root) {
"use strict";

function ClarinetModel(J) {
  const C = J.C, RHO = J.RHO, MU = J.MU, A_BORE = J.A_BORE, BELL_LEN = J.BELL_LEN, BELL_R = J.BELL_R;
  const POS = J.POS, GEOM = J.HOLE_GEOM, L_MAIN = J.L_MAIN;
  const TWO_PI = 2 * Math.PI;

  // ---------------------------------------------------------------- complex helpers
  const cx = (r, i) => ({ r, i: i || 0 });
  const add = (a, b) => ({ r: a.r + b.r, i: a.i + b.i });
  const mul = (a, b) => ({ r: a.r * b.r - a.i * b.i, i: a.r * b.i + a.i * b.r });
  const scl = (a, s) => ({ r: a.r * s, i: a.i * s });
  const div = (a, b) => { const d = b.r * b.r + b.i * b.i; return { r: (a.r * b.r + a.i * b.i) / d, i: (a.i * b.r - a.r * b.i) / d }; };
  const inv = (b) => { const d = b.r * b.r + b.i * b.i; return { r: b.r / d, i: -b.i / d }; };
  const ccosh = (z) => ({ r: Math.cosh(z.r) * Math.cos(z.i), i: Math.sinh(z.r) * Math.sin(z.i) });
  const csinh = (z) => ({ r: Math.sinh(z.r) * Math.cos(z.i), i: Math.cosh(z.r) * Math.sin(z.i) });
  const ctanh = (z) => div(csinh(z), ccosh(z));
  const cexp = (z) => { const e = Math.exp(z.r); return { r: e * Math.cos(z.i), i: e * Math.sin(z.i) }; };

  // ---------------------------------------------------------------- fingering -> hole states
  const SIDE = ["TrB", "TrBb", "TrF#"];
  function statesFor(tk) {
    const has = (t) => tk.has(t);
    const st = {};
    for (const h of ["T", "L1", "L2", "L3", "R1", "R2", "R3"]) st[h] = !has(h);
    st["R"] = has("R"); st["A"] = has("A"); st["G#"] = has("G#s") || has("A");   // A key also lifts the G♯ pad
    st["Eb/Bb"] = has("Eb"); st["C#/G#"] = has("C#"); st["B/F#"] = has("Bs");
    st["G#/D#"] = has("G#k");
    st["F/C"] = !(has("E") || has("F") || has("F#"));   // E and F♯ also close the F pad
    st["F#/C#"] = has("F#");                              // closed-standing: only F♯ opens it
    st["E/B"] = !has("E");
    st["Rv"] = !(has("R1") || has("R2") || has("R3"));   // RH ring linkage (all three rings)
    st["Lv"] = !(has("L3") || has("R1") || has("R2") || has("R3"));   // LH ring vent: L3 ring or RH linkage
    for (const t of SIDE) st[t] = has(t);
    return st;
  }

  // ---------------------------------------------------------------- acoustics
  function gammaZc(f, a) {
    const w = TWO_PI * f, k = w / C;
    const rv = a * Math.sqrt(RHO * w / MU), loss = 1.044 / rv;
    return [cx(k * loss, k * (1 + loss)), RHO * C / (Math.PI * a * a)];
  }
  function holeImp(f, name, open) {
    const [b, t] = GEOM[name];
    const d = b / A_BORE, k = TWO_PI * f / C;
    const [gam, zh] = gammaZc(f, b);
    const ti = b * (0.82 - 0.193 * d - 1.09 * d * d + 1.27 * d ** 3 - 0.71 * d ** 4);
    let zs, ta;
    if (open) {
      const zr = cx(zh * 0.25 * (k * b) ** 2, zh * 0.7 * k * b);
      const th = ctanh(scl(gam, t));
      const zhc = cx(zh);
      zs = add(scl(div(add(zr, scl(th, zh)), add(zhc, mul(zr, th))), zh), cx(0, zh * k * ti));
      ta = 0.47 * b * d ** 4 / (Math.tanh(1.84 * t / b) + 0.62 * d * d + 0.64 * d);
    } else {
      zs = add(scl(inv(ctanh(scl(gam, t))), zh), cx(0, zh * k * ti));
      ta = 0.47 * b * d ** 4 / (1 / Math.tanh(1.84 * t / b) + 0.62 * d * d + 0.64 * d);
    }
    return [zs, cx(0, -zh * k * ta)];
  }
  const HOLES = Object.keys(POS).sort((a, b) => POS[a] - POS[b]);
  function elements(st) {
    const out = []; let x = 0;
    for (const name of HOLES) {
      out.push(["cyl", POS[name] - x, A_BORE]);
      out.push(["hole", name, !!st[name]]);
      x = POS[name];
    }
    out.push(["cyl", L_MAIN - x, A_BORE]);
    const n = 10;
    for (let i = 0; i < n; i++) out.push(["cyl", BELL_LEN / n, A_BORE + (BELL_R - A_BORE) * ((i + 0.5) / n) ** 3]);
    return out;
  }
  function radiation(f, a) {
    const k = TWO_PI * f / C, zc = RHO * C / (Math.PI * a * a);
    return cx(zc * 0.25 * (k * a) ** 2, zc * 0.6133 * k * a);
  }
  function reedAdm(f) {
    const k = 1.12 ** ((J.REED_STRENGTH - 3.0) / 0.5);
    const dl = J.REED_DL_AT_3 / k, fr = J.REED_FR_AT_3 * Math.sqrt(k);
    const w = TWO_PI * f, wr = TWO_PI * fr;
    const comp = Math.PI * A_BORE * A_BORE * dl / (RHO * C * C);
    const y = div(cx(0, w * comp), cx(1 - (w / wr) ** 2, w / (J.REED_Q * wr)));
    return cx(0, y.i);
  }
  function inputImpedance(freqs, st) {
    const els = elements(st);
    const out = new Float64Array(freqs.length);
    for (let q = 0; q < freqs.length; q++) {
      const f = freqs[q];
      let z = radiation(f, BELL_R);
      for (let e = els.length - 1; e >= 0; e--) {
        const el = els[e];
        if (el[0] === "cyl") {
          const [gam, zc] = gammaZc(f, el[2]);
          const gl = scl(gam, el[1]);
          const ch = ccosh(gl), sh = csinh(gl);
          z = div(add(mul(ch, z), scl(sh, zc)), add(scl(mul(sh, z), 1 / zc), ch));
        } else {
          const [zs, za] = holeImp(f, el[1], el[2]);
          z = add(z, scl(za, 0.5));
          z = inv(add(inv(z), inv(zs)));
          z = add(z, scl(za, 0.5));
        }
      }
      z = inv(add(inv(z), reedAdm(f)));
      out[q] = Math.hypot(z.r, z.i);
    }
    return out;
  }
  function pressureProfile(f, st, npts = 500) {
    const els = elements(st);
    let p = radiation(f, BELL_R), u = cx(1);
    const total = L_MAIN + BELL_LEN;
    const xs = [total], ps = [p];
    let x = total;
    for (let e = els.length - 1; e >= 0; e--) {
      const el = els[e];
      if (el[0] === "cyl") {
        const L = el[1];
        const [gam, zc] = gammaZc(f, el[2]);
        const steps = Math.max(1, Math.floor(L / total * npts));
        for (let s = 1; s <= steps; s++) {
          const l = L * s / steps, gl = scl(gam, l);
          xs.push(x - l);
          ps.push(add(mul(ccosh(gl), p), scl(mul(csinh(gl), u), zc)));
        }
        const gl = scl(gam, L), ch = ccosh(gl), sh = csinh(gl);
        const pn = add(mul(ch, p), scl(mul(sh, u), zc));
        u = add(scl(mul(sh, p), 1 / zc), mul(ch, u)); p = pn;
        x -= L;
      } else {
        const [zs, za] = holeImp(f, el[1], el[2]);
        p = add(p, mul(scl(za, 0.5), u));
        u = add(u, div(p, zs));
        p = add(p, mul(scl(za, 0.5), u));
      }
    }
    xs.reverse(); ps.reverse();
    const p0 = ps[0];
    const pn = ps.map((v) => div(v, p0));
    let sr = 0, si = 0;
    for (const v of pn) { const s = mul(v, v); sr += s.r; si += s.i; }
    const phase = Math.atan2(si, sr) / 2;
    const rot = cexp(cx(0, -phase));
    let prof = pn.map((v) => mul(v, rot).r);
    if (prof[0] < 0) prof = prof.map((v) => -v);
    const mx = Math.max(1e-9, ...prof.map(Math.abs));
    return [xs, prof.map((v) => v / mx)];
  }

  // ---------------------------------------------------------------- peaks and regimes
  function geomspace(a, b, n) {
    const out = new Float64Array(n), la = Math.log(a), lb = Math.log(b);
    for (let i = 0; i < n; i++) out[i] = Math.exp(la + (lb - la) * i / (n - 1));
    return out;
  }
  const GRID = geomspace(100, 6000, 4000);
  function interp(x, xp, fp) {
    if (x <= xp[0]) return fp[0];
    const n = xp.length;
    if (x >= xp[n - 1]) return fp[n - 1];
    let lo = 0, hi = n - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (xp[m] <= x) lo = m; else hi = m; }
    return fp[lo] + (fp[hi] - fp[lo]) * (x - xp[lo]) / (xp[hi] - xp[lo]);
  }
  function findPeaks(st) {
    const f = GRID, z = inputImpedance(f, st), peaks = [];
    const ratio = f[1] / f[0];
    for (let i = 1; i < f.length - 1; i++) {
      if (z[i] > z[i - 1] && z[i] >= z[i + 1]) {
        const y0 = Math.log(z[i - 1]), y1 = Math.log(z[i]), y2 = Math.log(z[i + 1]);
        const den = y0 - 2 * y1 + y2, off = den ? 0.5 * (y0 - y2) / den : 0;
        peaks.push([f[i] * ratio ** off, z[i]]);
      }
    }
    return { f, z, peaks };
  }
  const cents = (f, ref) => 1200 * Math.log2(f / ref);
  function regimes(fg, zg, peaks, keepHarmonics = false, fmax = 2000) {
    const zmax = Math.max(...peaks.map((p) => p[1]));
    let out = [];
    for (const [f, z] of peaks) {
      if (f > fmax || z < 0.05 * zmax) continue;
      let s = 0;
      for (let n = 1; n <= 5; n++) s += interp(n * f, fg, zg) / n;
      out.push([s, f]);
    }
    out.sort((a, b) => b[0] - a[0] || b[1] - a[1]);
    const best = out.length ? out[0][0] : 1;
    const kept = [];
    for (const [s, f] of out) {
      if (!keepHarmonics && kept.some(([, g]) => f > g && Math.abs(1200 * Math.log2(f / g / Math.round(f / g))) < 35)) continue;
      kept.push([s, f]);
    }
    return kept.map(([s, f]) => [s / best, f]);
  }
  function inharmonicity(f1, f2) {
    const r = f2 / f1; let m = Infinity;
    for (let n = 1; n < 10; n++) m = Math.min(m, Math.abs(1200 * Math.log2(r / n)));
    return m;
  }
  function rankPairs(regs, nPairs, loose = false) {
    const cand = regs.filter(([s]) => s >= (loose ? 0.1 : 0.2)).slice(0, loose ? 10 : 8);
    const pairs = [];
    for (let i = 0; i < cand.length; i++)
      for (let j = i + 1; j < cand.length; j++) {
        const [s1, fa] = cand[i], [s2, fb] = cand[j];
        const f1 = Math.min(fa, fb), f2 = Math.max(fa, fb);
        const d = inharmonicity(f1, f2);
        let w = Math.min(1, Math.max(0, (d - 25) / 50));
        if (loose) w = 0.5 + 0.5 * w;
        const score = Math.min(s1, s2) * w;
        if (score > 0.05) pairs.push([score, f1, f2, d]);
      }
    pairs.sort((a, b) => b[0] - a[0] || b[1] - a[1] || b[2] - a[2]);
    return pairs.slice(0, nPairs);
  }
  function verdict(score) {
    if (score >= 0.55) return "good chance of a multiphonic";
    if (score >= 0.3) return "a multiphonic is possible";
    return "multiphonic unlikely: the fingering strongly favours one note";
  }
  function ordinal(n) {
    const s = n % 10 === 1 && n !== 11 ? "st" : n % 10 === 2 && n !== 12 ? "nd" : n % 10 === 3 && n !== 13 ? "rd" : "th";
    return n + s;
  }
  const NAMES = ["C", "C♯", "D", "E♭", "E", "F", "F♯", "G", "A♭", "A", "B♭", "B"];
  function spell(f, concert) {
    const m = 69 + 12 * Math.log2(f / 440) + (concert ? 0 : 2);
    const n = Math.round(m), name = NAMES[((n % 12) + 12) % 12];
    const alter = name.includes("♯") ? 1 : name.includes("♭") ? -1 : 0;
    return { letter: name[0], alter, octave: Math.floor(n / 12) - 1, n, c: Math.round((m - n) * 100), name };
  }
  function pitchName(f, concert, hz) {
    const s = spell(f, concert);
    let out = `${s.name}${s.octave}`;
    if (s.c !== 0) out += ` ${s.c > 0 ? "+" : "−"}${Math.abs(s.c)}¢`;
    if (hz) out += ` (${f.toFixed(1)} Hz)`;
    return out;
  }
  function pairWarning(f1, f2, regs, concert) {
    const r = f2 / f1;
    let n = 1;
    for (let k = 1; k < 10; k++) if (Math.abs(Math.log2(r / k)) < Math.abs(Math.log2(r / n))) n = k;
    const c = 1200 * Math.log2(r / n);
    const sgn = (x) => `${x >= 0 ? "+" : "−"}${Math.abs(x).toFixed(0)}¢`;
    if (Math.abs(c) < 75) {
      const rel = `f₂ ≈ ${n} × f₁ (${ordinal(n)} harmonic, ${sgn(c)})`;
      if (Math.abs(c) < 35)
        return ["harmonic pair", `Harmonic-series pair: ${rel}. Both are partials of one note, so it is likely to be unstable: it may collapse into one note, flip between them, or need a very precise embouchure.`];
      return ["near-harmonic pair", `Near-harmonic pair: ${rel}. Expect beating or roughness, and an unstable sound that may collapse into one note.`];
    }
    for (const [, g] of regs) {
      if (g >= f1 * 0.97) continue;
      const n1 = Math.round(f1 / g), n2 = Math.round(f2 / g);
      const c1 = n1 ? 1200 * Math.log2(f1 / g / n1) : 999, c2 = n2 ? 1200 * Math.log2(f2 / g / n2) : 999;
      if (n1 >= 2 && Math.abs(c1) < 35 && Math.abs(c2) < 35) {
        const base = pitchName(g, concert).split(" ")[0];
        return ["harmonic pair", `Harmonic-series pair: f₁ and f₂ are the ${ordinal(n1)} and ${ordinal(n2)} harmonics of ${base} (${sgn(c1)}, ${sgn(c2)}). Likely to be unstable: it may collapse into one note or need a very precise embouchure.`];
      }
    }
    return null;
  }
  function combinationTones(f1, f2, fmin = 60, fmax = 5000) {
    const out = new Map();
    for (const order of [1, 2, 3])
      for (let m = -order; m <= order; m++) {
        const na = order - Math.abs(m);
        for (const n of new Set([na, -na])) {
          const f = m * f1 + n * f2;
          if (f < fmin || f > fmax) continue;
          const key = Math.round(f * 10) / 10;
          if (out.has(key)) continue;
          out.set(key, [order, f, label(m, n)]);
        }
      }
    return [...out.values()].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  }
  function label(m, n) {
    const terms = [[m, "f₁"], [n, "f₂"]].filter(([c]) => c).sort((a, b) => (a[0] < 0) - (b[0] < 0));
    let out = "";
    for (const [c, nm] of terms) {
      const sign = c < 0 ? "−" : out ? "+" : "";
      out += sign + (Math.abs(c) === 1 ? "" : Math.abs(c)) + nm;
    }
    return out;
  }
  const HOLE_NAMES = { L1: "LH 1 hole", L2: "LH 2 hole", L3: "LH 3 hole", R1: "RH 1 hole", R2: "RH 2 hole",
    R3: "RH 3 hole", T: "thumb hole", Rv: "RH ring vent", Lv: "LH ring vent", A: "A key hole", "G#": "G♯ key hole",
    "Eb/Bb": "E♭/B♭ key hole", "B/F#": "B-sliver key hole", "C#/G#": "C♯/G♯ key hole",
    "G#/D#": "G♯/D♯ key hole", "F#/C#": "F♯/C♯ key hole", "F/C": "F/C key hole", "E/B": "E/B key hole",
    TrB: "B trill-key hole", TrBb: "B♭ trill-key hole", "TrF#": "F♯ trill-key hole" };
  function waveEnd(f, xs, prof, st) {
    const lam = C / f;
    const tail = new Array(prof.length);
    let m = 0;
    for (let i = prof.length - 1; i >= 0; i--) { m = Math.max(m, Math.abs(prof[i])); tail[i] = m; }
    const idx = tail.findIndex((v) => v < 0.2);
    const fade = idx >= 0 ? xs[idx] : xs[xs.length - 1];
    const j = Math.max(1, Math.round((4 * fade / lam + 1) / 2));
    const xEnd = Math.min((2 * j - 1) * lam / 4, xs[xs.length - 1]);
    const open = Object.keys(POS).filter((n) => st[n] && n !== "R").map((n) => [n, POS[n]]);
    const up = open.filter((h) => h[1] <= xEnd + 0.01);
    let term = null;
    if (up.length) term = up.reduce((a, b) => (b[1] > a[1] ? b : a))[0];
    else if (open.length) term = open.reduce((a, b) => (Math.abs(b[1] - xEnd) < Math.abs(a[1] - xEnd) ? b : a))[0];
    let name = term ? HOLE_NAMES[term] || "bell" : "bell";
    if (xEnd >= L_MAIN) name = "bell";
    return [xEnd, 2 * j - 1, name];
  }

  function predict(tokens, opts = {}) {
    const st = statesFor(tokens);
    const { f, z, peaks } = findPeaks(st);
    const regs = regimes(f, z, peaks, !!opts.harmonic);
    const pairs = rankPairs(regs, opts.pairs || 3, !!opts.harmonic);
    return { states: st, f, z, peaks, regs, pairs };
  }

  return { statesFor, inputImpedance, pressureProfile, findPeaks, regimes, rankPairs, inharmonicity,
    verdict, pitchName, spell, pairWarning, combinationTones, waveEnd, predict, cents, ordinal,
    POS, L_MAIN, BELL_LEN, HOLE_NAMES, NAMES };
}

if (typeof module !== "undefined") module.exports = ClarinetModel;
else root.ClarinetModel = ClarinetModel;
})(this);
