/*
  Slime mould (Physarum polycephalum), after Jeff Jones's 2010 agent model.
  Thousands of tiny agents each leave a trail as they move. Each one "smells" ahead,
  ahead-left and ahead-right, and turns towards the strongest trail. Trails spread
  and fade. Following each other, the agents gather into a network of veins that
  constantly reroutes itself, like the real organism searching for food.
*/
LutinsBackground.add('physarum', (api) => {
  const { W, H } = api;
  const g = api.grid(4, { smooth: true });
  const { cols, rows, data } = g, n = cols * rows;
  let trail = new Float32Array(n), tmp = new Float32Array(n);
  const deg = Math.PI / 180;
  const SA = api.rand(20, 50) * deg;        // sensor angle
  const RA = api.rand(15, 45) * deg;        // turn angle
  const SO = api.rand(6, 12);               // sensor distance
  const count = Math.min(16000, (n * 0.12) | 0);
  const ax = new Float32Array(count), ay = new Float32Array(count), ah = new Float32Array(count);
  for (let i = 0; i < count; i++) { ax[i] = Math.random() * cols; ay[i] = Math.random() * rows; ah[i] = Math.random() * Math.PI * 2; }
  const pal = api.ramp(256, { anchors: 3, near: true });

  const at = (x, y) => trail[(((y | 0) % rows + rows) % rows) * cols + (((x | 0) % cols) + cols) % cols];

  function step() {
    for (let i = 0; i < count; i++) {
      const h = ah[i], x = ax[i], y = ay[i];
      const f = at(x + Math.cos(h) * SO, y + Math.sin(h) * SO);
      const l = at(x + Math.cos(h - SA) * SO, y + Math.sin(h - SA) * SO);
      const r = at(x + Math.cos(h + SA) * SO, y + Math.sin(h + SA) * SO);
      if (f >= l && f >= r) { /* keep going */ }
      else if (l > r) ah[i] = h - RA;
      else if (r > l) ah[i] = h + RA;
      else ah[i] = h + (Math.random() < 0.5 ? -RA : RA);
      ax[i] = (x + Math.cos(ah[i]) + cols) % cols;
      ay[i] = (y + Math.sin(ah[i]) + rows) % rows;
      trail[(ay[i] | 0) * cols + (ax[i] | 0)] += 5;
    }
    // spread (3 x 3 blur, done in two passes) and fade
    for (let y = 0; y < rows; y++) {
      const row = y * cols;
      for (let x = 0; x < cols; x++) tmp[row + x] = trail[row + (x - 1 + cols) % cols] + trail[row + x] + trail[row + (x + 1) % cols];
    }
    for (let y = 0; y < rows; y++) {
      const up = ((y - 1 + rows) % rows) * cols, dn = ((y + 1) % rows) * cols, row = y * cols;
      for (let x = 0; x < cols; x++) trail[row + x] = (tmp[up + x] + tmp[row + x] + tmp[dn + x]) / 9 * 0.9;
    }
  }
  function frame() {
    step();
    for (let i = 0, j = 0; i < n; i++, j += 4) {
      const c = pal[(255 * (1 - Math.exp(-trail[i] / 6))) | 0];
      data[j] = c[0]; data[j + 1] = c[1]; data[j + 2] = c[2];
    }
    g.put();
  }
  for (let i = 0; i < 60; i++) step();
  frame();
  return { fps: 20, frame };
});
