/* SVG drawing: fingering charts and the full prediction diagram
   (layout follows clarinet_multiphonic.py draw(): 1920×1080 canvas). */
(function (root) {
"use strict";
const W = 1920, HGT = 1080;
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const Y = (y) => HGT - y;                          // matplotlib y-up -> SVG y-down
const f2 = (v) => Math.round(v * 100) / 100;

// ------------------------------------------------------------------ fingering chart
// keys: [token, x(dx in d from cx or col), y (k in d), w, h, angle, kind, label]
const CHART = [
  ["R", "cx", -0.75, 1.0, 0.42, 1.45, 0, "Register key"],
  ["T", "cx", -0.75, 2.7, 0.9, 0.9, 0, "Thumb hole"],
  ["L1", "col", 0, 2.2, 0.9, 0.9, 0, "Left hand 1"],
  ["L2", "col", 0, 3.3, 0.9, 0.9, 0, "Left hand 2"],
  ["L3", "col", 0, 4.4, 0.9, 0.9, 0, "Left hand 3"],
  ["R1", "col", 0, 5.8, 0.9, 0.9, 0, "Right hand 1"],
  ["R2", "col", 0, 6.9, 0.9, 0.9, 0, "Right hand 2"],
  ["R3", "col", 0, 8.0, 0.9, 0.9, 0, "Right hand 3"],
  ["A", "col", 0, 1.05, 0.62, 0.34, 0, "Throat A key"],
  ["G#s", "col", 0.75, 1.35, 0.5, 0.3, 30, "Throat G♯ key"],
  ["C#", "col", 0.75, 4.85, 0.8, 0.26, 8, "C♯/G♯ key"],
  ["TrB", "cx", -0.5, 3.95, 0.42, 0.24, 0, "Side key 1 (B trill)"],
  ["TrBb", "cx", -0.5, 4.25, 0.42, 0.24, 0, "Side key 2 (B♭ trill)"],
  ["TrF#", "cx", -0.5, 4.55, 0.42, 0.24, 0, "Side key 3 (F♯ trill)"],
  ["Eb", "cx", -0.5, 4.85, 0.42, 0.24, 0, "Side key 4 (E♭/B♭)"],
  ["Bs", "col", -0.62, 7.45, 0.2, 0.5, 0, "B-sliver key"],
  ["F#", "cx", -0.75, 9.15, 1.0, 0.42, 14, "Low F♯/C♯ key"],
  ["E", "cx", -0.75, 9.65, 1.0, 0.42, 14, "Low E/B key"],
  ["G#k", "cx", 0.05, 9.3, 1.0, 0.42, 14, "Low G♯/D♯ key"],
  ["F", "cx", 0.05, 9.8, 1.0, 0.42, 14, "Low F/C key"],
];
const ALWAYS = new Set(["R", "T", "L1", "L2", "L3", "R1", "R2", "R3", "F#", "E", "G#k", "F"]);
const TRILL = ["TrB", "TrBb", "TrF#", "Eb"];

/* Returns SVG markup (no outer <svg>) for a fingering chart in SVG coordinates
   (x, top) = top-left reference as in the script (cx, top), d = hole size.
   mode "print": optional keys only when used (printed-chart style);
   mode "input": every key drawn, clickable (data-key attributes). */
function chartMarkup(tokens, cx, top, d, mode, lw) {
  const col = cx + 0.35 * d;
  const showTrill = mode === "input" || TRILL.some((t) => tokens.has(t));
  let s = "";
  s += `<line x1="${f2(col - 0.45 * d)}" y1="${f2(top + 5.1 * d)}" x2="${f2(col + 0.15 * d)}" y2="${f2(top + 5.1 * d)}" class="ink-stroke" stroke-width="${lw}"/>`;
  for (const [tok, base, dx, k, w, h, ang, label] of CHART) {
    const on = tokens.has(tok);
    const isTrill = TRILL.includes(tok);
    if (mode !== "input" && !ALWAYS.has(tok) && !(isTrill && showTrill) && !on) continue;
    const x = (base === "cx" ? cx : col) + dx * d, y = top + k * d;
    const rx = w * d / 2, ry = h * d / 2;
    const cls = on ? "key on" : "key";
    const shape = `<ellipse cx="${f2(x)}" cy="${f2(y)}" rx="${f2(rx)}" ry="${f2(ry)}" transform="rotate(${-ang} ${f2(x)} ${f2(y)})" class="${cls}" stroke-width="${lw}"/>`;
    if (mode === "input") {
      const hr = Math.max(rx, ry, 0.32 * d);
      s += `<g class="hit" data-key="${tok}" role="button" tabindex="0" aria-pressed="${on}" aria-label="${esc(label)}"><title>${esc(label)}</title>` +
        `<ellipse cx="${f2(x)}" cy="${f2(y)}" rx="${f2(Math.max(rx, hr * 0.9))}" ry="${f2(Math.max(ry, hr * 0.75))}" transform="rotate(${-ang} ${f2(x)} ${f2(y)})" class="hitarea"/>` +
        shape + `</g>`;
    } else s += shape;
  }
  return s;
}
function chartSVG(tokens, opts = {}) {
  const d = opts.d || 30, mode = opts.mode || "print";
  const w = 3.2 * d, h = 10.5 * d;
  const cx = 1.45 * d, top = 0.25 * d;
  return `<svg viewBox="0 0 ${f2(w)} ${f2(h)}" class="chart ${mode}" role="${mode === "input" ? "group" : "img"}" aria-label="Fingering chart">` +
    chartMarkup(tokens, cx, top, d, mode, opts.lw || Math.max(1, d * 0.055)) + `</svg>`;
}

// ------------------------------------------------------------------ the full diagram
function predictionSVG(M, tokens, opts) {
  const concert = !!opts.concert, harmonic = !!opts.harmonic;
  const P = M.predict(tokens, { pairs: 3, harmonic });
  const { states, regs, pairs } = P;
  let { f: fgrid, z: zgrid, peaks } = P;
  const good = pairs.length && pairs[0][0] >= 0.3;
  const pt = 1, unit = 1;
  const parts = [];
  const T = (x, y, txt, o = {}) => {
    const anchor = { left: "start", center: "middle", right: "end" }[o.ha || "left"];
    const base = { top: "hanging", center: "central", bottom: "alphabetic", baseline: "alphabetic" }[o.va || "baseline"];
    let dy = "";
    if (o.va === "bottom") dy = ` dy="-0.18em"`;
    parts.push(`<text x="${f2(x)}" y="${f2(Y(y))}" font-size="${f2(o.size || 16)}" text-anchor="${anchor}" dominant-baseline="${base}"${dy} class="${o.cls || "t-ink"}"${o.bold ? ' font-weight="700"' : ""}${o.italic ? ' font-style="italic"' : ""}${o.mono ? ' font-family="var(--font-mono)"' : ""}${o.music ? ' font-family="var(--font-music)"' : ""}${o.fill ? ` style="fill:${o.fill}"` : ""}>${esc(txt)}</text>`);
  };
  const line = (x1, y1, x2, y2, cls, w, extra = "") =>
    parts.push(`<line x1="${f2(x1)}" y1="${f2(Y(y1))}" x2="${f2(x2)}" y2="${f2(Y(y2))}" class="${cls}" stroke-width="${w}" ${extra}/>`);

  // title
  T(W / 2, HGT - 44, "Clarinet multiphonic prediction", { ha: "center", va: "center", size: 34, cls: "t-ink t-display" });
  T(W / 2, HGT - 86, "Fingering: " + opts.title, { ha: "center", va: "center", size: 21, cls: "t-muted" });
  parts.push(chartMarkup(tokens, W * 0.90, 34, 34, "print", 2.2));

  // clarinet: port of clarinet_wave.draw_clarinet with the model's hole positions
  const total = M.L_MAIN + M.BELL_LEN, frac = (xm) => xm / total;
  const xL = 70 + 160, xR = W * 0.80;
  const X = (x) => xL + (xR - xL) * x, Xb = (xm) => X(frac(xm));
  const H = (xR - xL) * 0.022, yc = HGT - 190;
  const POS = M.POS;
  const MP = [0, frac(0.065)];
  const BAR = [MP[1], frac(Math.min(0.125, POS.R - 0.012))];
  const UPP = [BAR[1], frac((POS["C#/G#"] + POS.Rv) / 2)];
  const LOW = [UPP[1], frac(M.L_MAIN)];
  const BEL = [LOW[1], 1.0];
  const halfH = (x) => {
    if (x < MP[1]) { const t = x / MP[1]; return 0.42 + 0.48 * t ** 0.7; }
    if (x < BAR[1]) return 1.12;
    if (x < BEL[0]) return 1.0;
    const t = (x - BEL[0]) / (BEL[1] - BEL[0]);
    return 1.0 + 1.35 * t ** 2.2;
  };
  {
    let d = "";
    for (let i = 0; i <= 400; i++) { const x = i / 400; d += (i ? " L" : "M") + `${f2(X(x))},${f2(Y(yc + H * halfH(x)))}`; }
    for (let i = 400; i >= 0; i--) { const x = i / 400; d += ` L${f2(X(x))},${f2(Y(yc - H * halfH(x)))}`; }
    d += " Z";
    parts.push(`<path d="${d}" class="cl-body" stroke-width="2.2" stroke-linejoin="round"/>`);
    parts.push(`<path d="${d}" fill="url(#stipple)" stroke="none"/>`);
    for (const xj of [MP[1], BAR[1], UPP[1], LOW[1]]) {
      const hh = H * Math.max(halfH(xj - 1e-3), halfH(xj + 1e-3));
      line(X(xj), yc - hh, X(xj), yc + hh, "cl-edge", 1.8);
    }
    line(X(1), yc - H * halfH(1), X(1), yc + H * halfH(1), "cl-edge", 2.2);
  }
  // HOLES from clarinet_wave.py, plus the ring vent and side keys clarinet_multiphonic.py adds
  const HOLESPEC = [
    ["E/B", "bottom", "key", "E/B"], ["F/C", "bottom", "key", "F/C"], ["F#/C#", "bottom", "key", "F♯/C♯"],
    ["G#/D#", "bottom", "key", "G♯/D♯"], ["R3", "mid", "finger", "3"], ["R2", "mid", "finger", "2"],
    ["B/F#", "top", "key", "B"], ["R1", "mid", "finger", "1"], ["C#/G#", "bottom", "key", "C♯/G♯"],
    ["L3", "mid", "finger", "3"], ["Eb/Bb", "bottom", "key", "E♭"], ["L2", "mid", "finger", "2"],
    ["L1", "mid", "finger", "1"], ["T", "top", "finger", "T"], ["G#", "top", "key", "G♯"],
    ["A", "top", "key", "A"], ["R", "top", "key", "R"], ["Rv", "bottom", "key", ""], ["Lv", "bottom", "key", ""],
    ["TrB", "bottom", "key", "B"], ["TrBb", "bottom", "key", "B♭"], ["TrF#", "bottom", "key", "F♯"],
  ];
  // Display positions: the acoustic position of each hole, except that the thumb
  // hole is drawn beside LH 1 (it sits behind it) and keys on the same edge are
  // spread apart so none overlap (throat A and G♯ are only ~2 mm apart in the bore).
  const disp = {};
  for (const [name] of HOLESPEC) if (POS[name] != null) disp[name] = Xb(POS[name]);
  disp.T = Xb(POS.L1);
  for (const row of ["top", "bottom"]) {
    const items = HOLESPEC.filter(([n, r]) => r === row && disp[n] != null).map(([n]) => n).sort((p, q) => disp[p] - disp[q]);
    const gap = H * 1.05;
    for (let it = 0; it < 30; it++) {
      let moved = false;
      for (let k = 1; k < items.length; k++) {
        const d = disp[items[k]] - disp[items[k - 1]];
        if (d < gap) { const push = (gap - d) / 2; disp[items[k - 1]] -= push; disp[items[k]] += push; moved = true; }
      }
      if (!moved) break;
    }
  }
  // labels: boxes in (x, y-up) so that none overlap; a colliding label drops a line
  const boxes = [];
  const textW = (t, size) => [...t].length * size * 0.62 + 4;
  const clash = (b) => boxes.some((o) => b.x0 < o.x1 && o.x0 < b.x1 && b.y0 < o.y1 && o.y0 < b.y1);
  const place = (x, yTop, t, size, opts, down) => {
    const w = textW(t, size), hgt = size * 1.15;
    let y = yTop;
    for (let tries = 0; tries < 4; tries++) {
      const bx = down ? { x0: x - w / 2, x1: x + w / 2, y0: y - hgt, y1: y } : { x0: x - w / 2, x1: x + w / 2, y0: y, y1: y + hgt };
      if (!clash(bx) || tries === 3) { boxes.push(bx); T(x, y, t, { ha: "center", va: down ? "top" : "bottom", size, ...opts }); return; }
      y += (down ? -1 : 1) * hgt;
    }
  };
  for (const [name, row, kind, label] of HOLESPEC) {
    if (POS[name] == null) continue;
    const x = frac(POS[name]), open = !!states[name], xd = disp[name];
    let w, h, y;
    if (row === "mid") { w = h = H * 0.62; y = yc; }
    else {
      w = H * (0.36 + 0.34 * Math.max(0, (x - 0.3) / 0.55)); h = w * 0.72;
      if (name === "R") { w = H * 0.24; h = H * 0.2; }
      if (kind === "finger") w = h = H * 0.42;
      y = yc + (row === "top" ? 1 : -1) * H * 0.66;
    }
    const wd = w * (kind === "key" && row !== "mid" ? 1.25 : 1.0);
    parts.push(`<g><title>${esc((M.HOLE_NAMES[name] || name) + (open ? ": open" : ": closed"))}</title><ellipse cx="${f2(xd)}" cy="${f2(Y(y))}" rx="${f2(wd / 2)}" ry="${f2(h / 2)}" class="${open ? "cl-open" : "cl-closed"}" stroke-width="1.6"/></g>`);
  }
  // finger-hole numbers first (they have fixed places), then hand labels, then key labels
  for (const [name, row, , label] of HOLESPEC) if (row === "mid") place(disp[name], yc - H * 1.18, label, 15, { cls: "t-muted" }, true);
  {
    const lx = (disp.L1 + disp.L3) / 2, rx = (disp.R1 + disp.R3) / 2;
    for (const [cx, t] of [[lx, "left hand"], [rx, "right hand"]]) place(cx, yc - H * 1.75, t, 15, { italic: true, cls: "t-muted" }, true);
  }
  for (const [name, row, , label] of HOLESPEC) {
    if (row === "mid" || !label || POS[name] == null) continue;
    const x = frac(POS[name]);
    const ly = yc + (row === "top" ? 1 : -1) * H * (halfH(x) + 0.22);
    place(disp[name], ly, label, 15, { cls: name === "R" && states.R ? "t-ink" : "t-muted", bold: name === "R" && states.R }, row !== "top");
  }

  // standing waves
  const waveTop = yc - H * 3.0, waveH = 125;
  const shown = good ? [pairs[0][1], pairs[0][2]] : (regs.length ? [regs[0][1]] : []);
  const COLS = ["var(--f1)", "var(--f2)"];
  shown.forEach((fr, i) => {
    const [xs, prof] = M.pressureProfile(fr, states);
    const y0 = waveTop - waveH * (i + 0.5) - 14 * i, amp = waveH * 0.42, col = COLS[i];
    line(Xb(0), y0, Xb(total), y0, "faint-stroke", 1);
    const [xEnd, harm, term] = M.waveEnd(fr, xs, prof, states);
    for (const sgn of [1, -1]) {
      let inside = "", outside = "";
      for (let k = 0; k < xs.length; k++) {
        const pxy = `${f2(Xb(xs[k]))},${f2(Y(y0 + sgn * amp * prof[k]))}`;
        if (xs[k] <= xEnd + 1e-9) inside += (inside ? " L" : "M") + pxy;
        if (xs[k] >= xEnd - 1e-9) outside += (outside ? " L" : "M") + pxy;
      }
      parts.push(`<path d="${inside}" fill="none" stroke="${col}" stroke-width="2.6"/>`);
      parts.push(`<path d="${outside}" fill="none" stroke="${col}" stroke-width="2.6" stroke-dasharray="3 5" opacity="0.35"/>`);
    }
    const xe = Xb(xEnd);
    line(xe, y0 - amp * 0.35, xe, y0 + amp * 0.35, "", 2.4, `stroke="${col}"`);
    const order = harm === 1 ? "¼ wavelength (fundamental)" : `${harm} quarter-wavelengths (${M.ordinal(harm)} harmonic)`;
    T(xe + 12, y0 + amp * 0.62, `ends just past the ${term}  ·  ${order}`, { va: "center", size: 15, fill: col });
    T(Xb(0) - 14, y0 + 2, `${i === 0 ? "f₁" : "f₂"}  ${M.pitchName(fr, concert)}`, { ha: "right", va: "bottom", size: 19, bold: true, fill: col });
    T(Xb(0) - 14, y0 - 4, `${fr.toFixed(1)} Hz`, { ha: "right", va: "top", size: 15, fill: col });
  });

  // impedance curve (axes [0.06, 0.09, 0.30, 0.33])
  const ax0 = 0.06 * W, ax1 = 0.36 * W, ay0 = 0.09 * HGT, ay1 = 0.42 * HGT;
  const fmin = 100, fmaxP = 3000;
  const keep = [];
  for (let k = 0; k < fgrid.length; k++) if (fgrid[k] <= fmaxP) keep.push(k);
  let zmx = 0; for (const k of keep) zmx = Math.max(zmx, zgrid[k]);
  const lx = (f) => ax0 + (ax1 - ax0) * Math.log(f / fmin) / Math.log(fgrid[keep[keep.length - 1]] / fmin);
  const ly = (v) => ay0 + (ay1 - ay0) * (Math.log10(Math.max(v, 1e-3)) + 3) / (Math.log10(4.5) + 3);
  let dpath = "";
  keep.forEach((k, n) => { if (n % 3 === 0 || n === keep.length - 1) dpath += (dpath ? " L" : "M") + `${f2(lx(fgrid[k]))},${f2(Y(ly(zgrid[k] / zmx)))}`; });
  parts.push(`<path d="${dpath}" fill="none" class="ink-stroke" stroke-width="1.8"/>`);
  line(ax0, ay0, ax1, ay0, "faint-stroke", 1.2);
  const ticksM = [];
  for (let m = 48; m < 100; m += 12) {
    const t = concert ? 440 * 2 ** ((m - 69) / 12) : 440 * 2 ** ((m - 2 - 69) / 12);
    if (t >= fmin && t <= fmaxP) ticksM.push(t);
  }
  for (const t of ticksM) {
    line(lx(t), ay0, lx(t), ay0 - 6, "faint-stroke", 1.2);
    T(lx(t), ay0 - 10, M.pitchName(t, concert).split(" ")[0], { ha: "center", va: "top", size: 14, cls: "t-muted" });
  }
  T(ax0, ay1 + 12, "Resonances of this fingering (input impedance)", { size: 17, cls: "t-muted" });
  for (const [fp, zp] of peaks) if (fp <= fmaxP && zp > 0.08 * zmx)
    parts.push(`<circle cx="${f2(lx(fp))}" cy="${f2(Y(ly(zp / zmx)))}" r="4" class="faint-fill"/>`);
  shown.forEach((fr, i) => {
    let zp = 0; { // interp
      let k = 1; while (k < fgrid.length && fgrid[k] < fr) k++;
      zp = zgrid[k - 1] + (zgrid[k] - zgrid[k - 1]) * (fr - fgrid[k - 1]) / (fgrid[k] - fgrid[k - 1]);
    }
    const x = lx(fr), y = ly(zp / zmx);
    parts.push(`<circle cx="${f2(x)}" cy="${f2(Y(y))}" r="6.5" style="fill:${COLS[i]}"/>`);
    T(x, y + 30, M.pitchName(fr, concert), { ha: "center", va: "bottom", size: 14, bold: true, fill: COLS[i] });
    T(x, y + 13, `${fr.toFixed(1)} Hz`, { ha: "center", va: "bottom", size: 14, bold: true, fill: COLS[i] });
  });

  if (harmonic)
    ["⚠ --harmonic mode", "harmonic-series and unstable", "pairs are included"].forEach((tx, k) =>
      T(30, HGT - 40 - k * 22, tx, { size: 16, cls: "t-warn" }));

  // notation
  let hollow = [], chord, chordLabel, cols;
  if (pairs.length) {
    chord = [pairs[0][1], pairs[0][2]];
    cols = good ? COLS.slice() : [null, null];
    chordLabel = good ? "predicted multiphonic" : "candidate pair (unlikely)";
    const tag = M.pairWarning(chord[0], chord[1], regs, concert);
    if (tag) chordLabel = `⚠ ${tag[0].replace(" pair", "")}\npair (unstable)`;
    const main = regs[0][1];
    if (harmonic && tag && chord.every((g) => Math.abs(1200 * Math.log2(main / g)) > 30)) {
      chord.push(main); cols.push(null); hollow = [main]; chordLabel += "\nhollow = main\nnote";
    }
  } else if (regs.length) { chord = [regs[0][1]]; chordLabel = "main note"; cols = [null]; }
  else { chord = []; chordLabel = ""; cols = []; }
  const others = regs.map((r) => r[1]).filter((f) => chord.every((g) => Math.abs(1200 * Math.log2(f / g)) > 30)).slice(0, 4);
  const nx0 = W * 0.385;
  T(nx0, HGT * 0.42 + 6, `Notation (${concert ? "concert" : "written"} pitch)`, { va: "bottom", size: 17, cls: "t-muted" });
  drawNotation(parts, T, line, M, nx0, HGT * 0.235, 15, chord, chordLabel, others, concert, cols, hollow);

  // prediction text
  const tx = W * 0.63, ty = HGT * 0.49, fs = 16;
  const where = concert ? "concert pitch" : "written pitch, B♭ clarinet";
  const lines = [];
  lines.push([`Notes this fingering supports  (${where})`, "t-muted", false]);
  for (const [sc, f] of regs.slice(0, 3)) lines.push([`  ${M.pitchName(f, concert, true).padEnd(26)} ${String(Math.round(sc * 100)).padStart(3)}%`, "t-ink", false]);
  lines.push(["", "t-ink", false]);
  if (pairs.length) {
    const [s0, f1, f2_, d] = pairs[0];
    const v = M.verdict(s0);
    lines.push([v[0].toUpperCase() + v.slice(1), "t-ink", true]);
    if (!good) lines.push(["Weakest-link candidate pair:", "t-muted", false]);
    lines.push([`f₁ ${M.pitchName(f1, concert, true)}`, good ? "t-f1" : "t-ink", true]);
    lines.push([`f₂ ${M.pitchName(f2_, concert, true)}`, good ? "t-f2" : "t-ink", true]);
    const warn = M.pairWarning(f1, f2_, regs, concert);
    if (warn) {
      for (const wl of wrap("⚠ " + warn[1], 58)) lines.push([wl, "t-warn", true]);
      const m0 = regs[0][1];
      if (harmonic && [f1, f2_].every((g) => Math.abs(1200 * Math.log2(m0 / g)) > 30))
        lines.push([`Strong main note ${M.pitchName(m0, concert, true)} sounds with it (hollow on the staff)`, "t-ink", false]);
    } else lines.push([`${d.toFixed(0)}¢ from a whole-number ratio`, "t-muted", false]);
    lines.push(["Combination tones, lowest order first:", "t-muted", false]);
    for (const [order, f, lab] of M.combinationTones(f1, f2_).filter((t) => t[0] > 1).slice(0, 6))
      lines.push([`  ${lab.padEnd(7)} ${M.pitchName(f, concert, true)}`, "t-ink", false]);
    if (pairs.length > 1 && good) {
      lines.push(["Other possible pairs:", "t-muted", false]);
      for (const [, a, b] of pairs.slice(1)) {
        const tag = M.pairWarning(a, b, regs, concert);
        lines.push([`  ${M.pitchName(a, concert, true)} + ${M.pitchName(b, concert, true)}` + (tag ? `  ⚠ ${tag[0]}` : ""), tag ? "t-warn" : "t-ink", false]);
      }
    }
  } else {
    const v = M.verdict(0); lines.push([v[0].toUpperCase() + v.slice(1), "t-ink", true]);
  }
  if (states.R && regs.length > 1 && regs[0][1] < regs[1][1]) {
    lines.push(["Register key down: players normally get the upper note;", "t-muted", false]);
    lines.push(["the low one mixes in with a loose embouchure.", "t-muted", false]);
  }
  const step = Math.min(16 * 1.45, (ty - 46) / Math.max(1, lines.length - 1));
  lines.forEach(([txt, cls, bold], i) => T(tx, ty - i * step, txt, { va: "top", size: fs, cls, bold, mono: txt.startsWith("  ") }));
  T(W * 0.06, 18, "Model: 14.65 mm bore, reed strength 3.25, calibrated against Heather Roche's recordings. Which pair sounds depends on embouchure, reed and instrument: try it and listen.", { size: 14, cls: "t-muted" });

  const svg = `<svg viewBox="0 0 ${W} ${HGT}" class="diagram" role="img" aria-label="Multiphonic prediction diagram">` +
    `<defs><pattern id="stipple" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="0.9" class="cl-stipple"/><circle cx="4.5" cy="4.5" r="0.9" class="cl-stipple"/></pattern><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="ink-fill"/></marker></defs>` +
    `<rect width="${W}" height="${HGT}" class="diagram-bg"/>` + parts.join("") + `</svg>`;
  return { svg, P };
}

function wrap(text, width) {
  const out = []; let ln = "";
  for (const w of text.split(/\s+/)) {
    if (ln && ln.length + 1 + w.length > width) { out.push(ln); ln = w; } else ln = ln ? ln + " " + w : w;
  }
  if (ln) out.push(ln);
  return out;
}

const LETTERS = "CDEFGAB";
/* place a glyph outline: x anchored left/center/right, y (matplotlib y-up) anchored bottom/middle, height h */
function glyph(name, x, ha, y, va, h) {
  const g = root.GLYPHS[name], [x0, y0, x1, y1] = g.bbox, s = h / (y1 - y0), w = (x1 - x0) * s;
  const left = ha === "center" ? x - w / 2 : ha === "right" ? x - w : x;
  const bot = va === "middle" ? y - h / 2 : y;            // y-up
  const tx = left - x0 * s, ty = Y(bot) + y0 * s;         // svg: Y(gy) = Y(bot) - (gy - y0) * s
  return `<path d="${g.d}" transform="translate(${f2(tx)} ${f2(ty)}) scale(${s.toFixed(5)} ${(-s).toFixed(5)})" class="ink-fill"/>`;
}
function drawNotation(parts, T, line, M, x0, cy, sp, chord, chordLabel, others, concert, chordCols, hollow) {
  const bottom = cy - 2 * sp, top = cy + 2 * sp, lw = 1.4, fsC = 13.5;
  const slot = 5.0 * sp, xClef = x0 + 1.4 * sp, xChord = x0 + 5.6 * sp;
  const xBar = xChord + (chord.length < 3 ? 3.6 : 8.6) * sp;
  const xSeq = others.map((_, i) => xBar + 3.2 * sp + i * slot);
  const x1 = others.length ? xSeq[xSeq.length - 1] + 2.2 * sp : xBar;
  for (let i = 0; i < 5; i++) line(x0, bottom + i * sp, x1, bottom + i * sp, "ink-stroke", lw);
  line(x0, bottom, x0, top, "ink-stroke", lw);
  if (others.length) line(xBar, bottom, xBar, top, "ink-stroke", lw);
  line(x1, bottom, x1, top, "ink-stroke", lw);
  parts.push(glyph("clef", xClef, "center", bottom - 1.9 * sp, "bottom", 7.4 * sp));
  const low = [bottom - 6.4 * sp];
  const place = (f) => {
    const s = M.spell(f, concert);
    let shift = 0, octave = s.octave;
    if (s.n > 96) { shift = 1; octave -= 1; } else if (s.n < 50) { shift = -1; octave += 1; }
    const d = (octave * 7 + LETTERS.indexOf(s.letter)) - (4 * 7 + LETTERS.indexOf("E"));
    return { d, alter: s.alter, c: s.c, shift };
  };
  const centsText = (c) => (c === 0 ? "±0¢" : `${c > 0 ? "+" : "−"}${Math.abs(c)}¢`);
  const note = (x, d, alter, accDx = 0, open = false) => {
    const y = bottom + d * sp / 2;
    const ledgers = [];
    if (d <= -2) for (let L = -2; L >= d; L -= 2) ledgers.push(L);
    if (d >= 10) for (let L = 10; L <= d; L += 2) ledgers.push(L);
    for (const L of ledgers) line(x - 1.05 * sp, bottom + L * sp / 2, x + 1.05 * sp, bottom + L * sp / 2, "ink-stroke", lw);
    if (open) parts.push(`<ellipse cx="${f2(x)}" cy="${f2(Y(y))}" rx="${f2(sp * 0.61)}" ry="${f2(sp * 0.42)}" transform="rotate(-22 ${f2(x)} ${f2(Y(y))})" class="diagram-bg-fill ink-stroke" stroke-width="${f2(sp * 0.13)}"/>`);
    else parts.push(`<ellipse cx="${f2(x)}" cy="${f2(Y(y))}" rx="${f2(sp * 0.66)}" ry="${f2(sp * 0.47)}" transform="rotate(-22 ${f2(x)} ${f2(Y(y))})" class="ink-fill"/>`);
    if (alter > 0) parts.push(glyph("sharp", x - 0.95 * sp - accDx, "right", y, "middle", 2.15 * sp));
    else if (alter < 0) parts.push(glyph("flat", x - 0.95 * sp - accDx, "right", y - 0.38 * sp, "bottom", 1.95 * sp));
    return y;
  };
  const octaveMark = (x, y, shift, above = true) => {
    if (shift) T(x, y, shift > 0 ? "8va" : "8vb", { ha: "center", va: above ? "bottom" : "top", size: fsC * 0.9, italic: true, cls: "t-muted" });
  };
  let chordCap = null;
  if (chord.length) {
    const info = chord.map((f, k) => ({ ...place(f), col: chordCols[k], f })).sort((a, b) => a.d - b.d || a.f - b.f);
    const ys = [];
    info.forEach((it, k) => {
      const dx = k > 0 && it.d - info[k - 1].d === 1 ? 1.25 * sp : 0;
      const accDx = k > 0 && it.alter && info[k - 1].alter && it.d - info[k - 1].d < 6 && !dx ? 1.0 * sp : 0;
      ys.push(note(xChord + dx, it.d, it.alter, accDx, hollow.some((hh) => Math.abs(it.f - hh) < 0.01)));
    });
    const lab = (x, y, c, f, col, above) => {
      const fill = col || null;
      const o1 = { ha: "center", va: above ? "bottom" : "top", size: fsC * (above ? 0.85 : 1), bold: !above, fill, cls: fill ? "" : "t-ink" };
      T(x, y, above ? `${f.toFixed(1)} Hz` : centsText(c), o1);
      const step = 1.25 * sp * (above ? 1 : -1);
      T(x, y + step, above ? centsText(c) : `${f.toFixed(1)} Hz`, { ha: "center", va: above ? "bottom" : "top", size: fsC * (above ? 1 : 0.85), bold: above, fill, cls: fill ? "" : "t-ink" });
      if (!above) low[0] = Math.min(low[0], y + 2 * step - 0.6 * sp);
      return y + 2 * step;
    };
    if (info.length === 1 && info[0].d < -1) {
      const ym = lab(xChord, Math.min(ys[0], bottom) - 1.0 * sp, info[0].c, info[0].f, info[0].col, false);
      octaveMark(xChord, ym - 0.2 * sp, info[0].shift, false);
    } else {
      const last = info[info.length - 1];
      const ym = lab(xChord, Math.max(ys[ys.length - 1], top) + 1.0 * sp, last.c, last.f, last.col, true);
      octaveMark(xChord, ym + 0.2 * sp, last.shift);
    }
    if (info.length > 1) {
      const ym = lab(xChord, Math.min(ys[0], bottom) - 1.0 * sp, info[0].c, info[0].f, info[0].col, false);
      octaveMark(xChord, ym - 0.2 * sp, info[0].shift, false);
    }
    for (let k = 1; k < info.length - 1; k++) {
      const it = info[k];
      const dx = it.d - info[k - 1].d === 1 ? 1.25 * sp : 0;
      T(xChord + dx + 1.1 * sp, ys[k], `${centsText(it.c)}  ${it.f.toFixed(1)} Hz` + (it.shift > 0 ? "  (8va)" : it.shift < 0 ? "  (8vb)" : ""),
        { va: "center", size: fsC * 0.9, bold: true, fill: it.col, cls: it.col ? "" : "t-ink" });
    }
    chordCap = [xChord + 0.5 * sp, chordLabel];
  }
  others.forEach((f, i) => {
    const x = xSeq[i];
    const { d, alter, c, shift } = place(f);
    const y = note(x, d, alter);
    if (d >= -1) {
      const yt = Math.max(y, top) + 1.0 * sp;
      T(x, yt, `${f.toFixed(1)} Hz`, { ha: "center", va: "bottom", size: fsC * 0.85, cls: "t-muted" });
      T(x, yt + 1.25 * sp, centsText(c), { ha: "center", va: "bottom", size: fsC, cls: "t-ink" });
      octaveMark(x, yt + 2.7 * sp, shift);
    } else {
      const yt = Math.min(y, bottom) - 1.0 * sp;
      T(x, yt, centsText(c), { ha: "center", va: "top", size: fsC, cls: "t-ink" });
      T(x, yt - 1.25 * sp, `${f.toFixed(1)} Hz`, { ha: "center", va: "top", size: fsC * 0.85, cls: "t-muted" });
      octaveMark(x, yt - 2.7 * sp, shift, false);
      low[0] = Math.min(low[0], yt - 2.7 * sp - (shift ? 1.2 * sp : 0));
    }
  });
  if (others.length)
    ["other notes it supports,", "most likely first"].forEach((tx, k) => T(xBar + 1.8 * sp, low[0] - 0.6 * sp - k * fsC * 1.3, tx, { va: "top", size: fsC, cls: "t-muted" }));
  if (chordCap) {
    let txt = chordCap[1];
    if (txt.length > 12 && !txt.includes("\n")) txt = txt.replace(" ", "\n");
    txt.split("\n").forEach((tx, k) => T(chordCap[0], low[0] - 0.6 * sp - k * fsC * 1.3, tx, { ha: "center", va: "top", size: fsC, cls: chordCap[1].startsWith("⚠") ? "t-warn" : "t-muted" }));
  }
}

root.Diagram = { chartSVG, predictionSVG, CHART };
})(this);
