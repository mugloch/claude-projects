/*
  Reaction–diffusion (Gray–Scott model; after Alan Turing's 1952 idea of morphogenesis).
  Two chemicals, U and V, spread through the page at different speeds. V feeds on U
  (U + 2V -> 3V); U is topped up at a "feed" rate F and V is removed at a "kill" rate k.
  Depending on F and k, small seeds of V grow into spots that split, coral, mazes or worms.
  F wanders slowly around its starting value, and now and then a new seed is dropped,
  so the pattern never quite settles.
*/
LutinsBackground.add('grayscott', (api) => {
  const { W, H } = api;
  const cell = Math.max(4, Math.ceil(Math.sqrt((W * H) / 60000)));
  const g = api.grid(cell, { smooth: true });
  const { cols, rows, data } = g, n = cols * rows;
  //            name,        F,      k
  const presets = [
    ['coral',      0.0545, 0.062],
    ['mitosis',    0.0367, 0.0649],
    ['maze',       0.029,  0.057],
    ['worms',      0.046,  0.063],
    ['fingerprint',0.037,  0.06],
    ['spots',      0.03,   0.062],
  ];
  const [, F0, k] = api.pick(presets);
  let F = F0;
  let u = new Float32Array(n).fill(1), v = new Float32Array(n);
  let u2 = new Float32Array(n), v2 = new Float32Array(n);
  const pal = api.ramp(256, { anchors: 3, near: true });

  function seed() {
    const cx = api.randInt(0, cols - 1), cy = api.randInt(0, rows - 1), r = api.randInt(2, 5);
    for (let y = -r; y <= r; y++) for (let x = -r; x <= r; x++) {
      const i = ((cy + y + rows) % rows) * cols + (cx + x + cols) % cols;
      u[i] = 0.5; v[i] = 0.25 + Math.random() * 0.1;
    }
  }
  for (let i = 0, count = Math.max(12, (n / 2500) | 0); i < count; i++) seed();

  function step() {
    for (let y = 0; y < rows; y++) {
      const up = ((y - 1 + rows) % rows) * cols, dn = ((y + 1) % rows) * cols, row = y * cols;
      for (let x = 0; x < cols; x++) {
        const l = (x - 1 + cols) % cols, r = (x + 1) % cols, i = row + x;
        const lu = 0.2 * (u[row + l] + u[row + r] + u[up + x] + u[dn + x])
                 + 0.05 * (u[up + l] + u[up + r] + u[dn + l] + u[dn + r]) - u[i];
        const lv = 0.2 * (v[row + l] + v[row + r] + v[up + x] + v[dn + x])
                 + 0.05 * (v[up + l] + v[up + r] + v[dn + l] + v[dn + r]) - v[i];
        const uvv = u[i] * v[i] * v[i];
        u2[i] = u[i] + lu - uvv + F * (1 - u[i]);
        v2[i] = v[i] + 0.5 * lv + uvv - (k + F) * v[i];
      }
    }
    [u, u2] = [u2, u]; [v, v2] = [v2, v];
  }
  function frame() {
    F = api.bounce(F + api.rand(-0.00006, 0.00006), F0 - 0.002, F0 + 0.002);
    if (Math.random() < 0.01) seed();
    for (let s = 0; s < 8; s++) step();
    for (let i = 0, j = 0; i < n; i++, j += 4) {
      const c = pal[Math.min(255, (v[i] * 700) | 0)];
      data[j] = c[0]; data[j + 1] = c[1]; data[j + 2] = c[2];
    }
    g.put();
  }
  for (let s = 0; s < 400; s++) step();
  frame();
  return { fps: 20, frame };
});
