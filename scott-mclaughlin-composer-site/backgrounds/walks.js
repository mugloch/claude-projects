/*
  Colour walks: the original lutins sketch and four variations on it.

  The original: "Feedback-based colouring system: each cell is based on the cell before
  +/- a random colour change factor." Rows of semi-transparent squares are drawn across
  the page, each square a small random step in colour from the one before; the next
  row starts from a small step away from this row's start. Nothing is ever cleared,
  so the squares build up into a texture.

  The variations change how one colour steps to the next:
    walk2d    each square comes from the square to its left OR the one above (chosen at random)
    levy      mostly tiny steps, with rare large leaps (a Lévy flight)
    hsl       the walk happens in hue / saturation / lightness, kept within one colour family
*/
(() => {
  const BG = window.LutinsBackground;

  // ---- shared row-by-row drawing, as in the original sketch ----
  // A "walker" says how one colour steps to the next:
  //   start()   a starting state,  copy(s)  a copy of a state,
  //   step(s)   change the state in place,  colour(s)  its [r, g, b]
  function rowWalk(api, walker, { cell = api.randInt(5, 10), alpha } = {}) {
    const { ctx, W, H, rgba } = api;
    const rows = Math.ceil(H / cell), cols = Math.ceil(W / cell);
    const perFrame = Math.min(rows, Math.max(1, Math.floor(14000 / cols)));   // keeps big screens light
    const scale = cell / 5;
    const a = alpha || 0.067;                  // the original: (255 - m/2.2) / 15 at m = 0
    let base = walker.start(), nextRow = 0;
    api.fill(walker.colour(base));

    function drawRow(r) {
      const y = r * cell;
      const rowStart = walker.copy(base);
      walker.step(rowStart);
      ctx.fillStyle = rgba(walker.colour(rowStart), ((r % 4) * 5) / 255);
      const s0 = (5 + Math.random() * 6) * scale;
      ctx.fillRect(0, y, s0, s0);
      const s = walker.copy(base);
      for (let c = 0; c < cols; c++) {
        walker.step(s);
        ctx.fillStyle = rgba(walker.colour(s), a);
        const size = (3 + Math.random() * 2) * scale;
        ctx.fillRect(c * cell, y, size, size);
      }
      base = rowStart;                         // the next row starts from this row's start colour
    }
    function frame() {
      for (let i = 0; i < perFrame; i++) { drawRow(nextRow); nextRow = (nextRow + 1) % rows; }
    }
    for (let i = 0; i < 4 * rows; i += perFrame) frame();   // texture already there on arrival
    return { fps: 10, frame };
  }

  // ---- the original ----
  BG.add('walk', (api) => {
    const k = api.randInt(5, 12);              // colour change factor, smaller = more subtle
    const start = api.startColour();
    return rowWalk(api, {
      start: () => start.map(v => api.bounce(v + Math.random() * 11)),
      copy: (s) => s.slice(),
      step: (s) => { for (let i = 0; i < 3; i++) s[i] = api.bounce(s[i] + k / 2 - Math.random() * k); },
      colour: (s) => s,
    });
  });

  // ---- Lévy flight: heavy-tailed steps (Cauchy distribution) ----
  BG.add('levy', (api) => {
    const scale = api.rand(0.2, 0.45);         // size of a typical small step
    const cauchy = () => Math.max(-160, Math.min(160, scale * Math.tan(Math.PI * (Math.random() - 0.5))));
    const start = api.startColour();
    return rowWalk(api, {
      start: () => start.slice(),
      copy: (s) => s.slice(),
      step: (s) => { for (let i = 0; i < 3; i++) s[i] = api.bounce(s[i] + cauchy()); },
      colour: (s) => s,
    }, { alpha: 0.09 });
  });

  // ---- hue walk: wanders in hue, saturation and lightness, within one colour family ----
  BG.add('hsl', (api) => {
    const h0 = api.rand(0, 360), range = api.rand(30, 70);
    const kh = api.rand(2, 5), ks = api.rand(1, 3);
    const hsl2rgb = (h, s, l) => {
      s /= 100; l /= 100;
      const f = (n) => { const k = (n + h / 30) % 12; return 255 * (l - s * Math.min(l, 1 - l) * Math.max(-1, Math.min(k - 3, 9 - k, 1))); };
      return [f(0), f(8), f(4)];
    };
    return rowWalk(api, {
      start: () => [h0, api.rand(35, 70), api.rand(40, 65)],
      copy: (s) => s.slice(),
      step: (s) => {
        s[0] = api.bounce(s[0] + (Math.random() - 0.5) * kh, h0 - range, h0 + range);
        s[1] = api.bounce(s[1] + (Math.random() - 0.5) * ks * 2, 20, 85);
        s[2] = api.bounce(s[2] + (Math.random() - 0.5) * ks * 2, 30, 78);
      },
      colour: (s) => hsl2rgb(((s[0] % 360) + 360) % 360, s[1], s[2]),
    }, { alpha: 0.1 });
  });

  // ---- 2D walks: each square comes from one of two parents, the square to its left or the one above ----
  // Picking a parent at random each time means colour wanders along branching paths
  // in both directions, so the rows no longer drift apart as they do in the original.
  // noise(c, j) gives the step for channel j at column c.
  function gridWalk(api, makeNoise, { k }) {
    const { ctx, W, H, rgba } = api;
    const cell = api.randInt(5, 9);
    const w = api.rand(0.35, 0.65);            // chance of taking the left neighbour (otherwise the one above)
    const rows = Math.ceil(H / cell), cols = Math.ceil(W / cell);
    // After the first texture is laid down, squares are redrawn one at a time at random places
    // all over the page (not row by row), so there is no visible line sweeping down the screen.
    // About 1/200 of the page changes each frame: everything is redrawn roughly every 20 seconds.
    const perFrame = Math.max(50, Math.round((rows * cols) / 200));
    const scale = cell / 5;
    const val = new Float32Array(rows * cols * 3);
    const start = api.startColour();
    for (let i = 0; i < rows * cols; i++) for (let j = 0; j < 3; j++) val[i * 3 + j] = start[j];
    api.fill(start);
    const noise = makeNoise(k);
    const col = [0, 0, 0];

    function drawCell(r, c) {
      const i = (r * cols + c) * 3, up = (((r - 1 + rows) % rows) * cols + c) * 3;
      const parent = c > 0 && Math.random() < w ? i - 3 : up;
      for (let j = 0; j < 3; j++) col[j] = val[i + j] = api.bounce(val[parent + j] + noise.step(c, j));
      ctx.fillStyle = rgba(col, 0.1);
      const size = (3 + Math.random() * 2) * scale;
      ctx.fillRect(c * cell, r * cell, size, size);
    }
    function frame() {
      for (let i = 0; i < perFrame; i++) drawCell((Math.random() * rows) | 0, (Math.random() * cols) | 0);
    }
    // texture already there on arrival: a few quick passes row by row
    for (let p = 0; p < 4 * rows; p++) for (let c = 0; c < cols; c++) drawCell(p % rows, c);
    return { fps: 10, frame };
  }

  // two-parent walk: plain random steps, as in the original
  BG.add('walk2d', (api) => gridWalk(api, (k) => ({ step: () => k / 2 - Math.random() * k }), { k: api.randInt(4, 8) }));

})();
