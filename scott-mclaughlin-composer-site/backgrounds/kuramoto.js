/*
  Kuramoto oscillators (Yoshiki Kuramoto, 1975), on a grid.
  Each cell is an oscillator with its own natural speed, slightly different from its
  neighbours'. Each one is nudged towards the phase of the four around it:
      dθ/dt = ω + K/4 · Σ sin(θneighbour − θ)
  Colour shows phase. When the coupling K is weak, the cells drift apart into noise;
  when it is strong, they lock into travelling waves and spirals. K wanders slowly
  either side of that threshold, so the grid falls in and out of synchrony.
*/
LutinsBackground.add('kuramoto', (api) => {
  const g = api.grid(api.randInt(8, 14), { smooth: true });
  const { cols, rows, data } = g, n = cols * rows;
  const TAU = Math.PI * 2;
  const gauss = () => Math.sqrt(-2 * Math.log(1 - Math.random())) * Math.cos(TAU * Math.random());
  const w0 = api.rand(0.15, 0.3), spread = api.rand(0.04, 0.12);
  const theta = new Float32Array(n), omega = new Float32Array(n), next = new Float32Array(n);
  for (let i = 0; i < n; i++) { theta[i] = Math.random() * TAU; omega[i] = w0 + spread * gauss(); }
  let K = api.rand(0.2, 1.2);
  const dt = 0.12;
  const pal = api.ramp(256, { anchors: 4, near: true, cyclic: true });

  function step() {
    for (let y = 0; y < rows; y++) {
      const up = ((y - 1 + rows) % rows) * cols, dn = ((y + 1) % rows) * cols, row = y * cols;
      for (let c = 0; c < cols; c++) {
        const i = row + c, t = theta[i];
        const s = Math.sin(theta[row + (c - 1 + cols) % cols] - t) + Math.sin(theta[row + (c + 1) % cols] - t)
                + Math.sin(theta[up + c] - t) + Math.sin(theta[dn + c] - t);
        next[i] = t + dt * (omega[i] + (K / 4) * s + 0.02 * gauss());
      }
    }
    theta.set(next);
  }

  function frame() {
    K = api.bounce(K + api.rand(-0.01, 0.01), 0.02, 1.6);
    step(); step();
    for (let i = 0, j = 0; i < n; i++, j += 4) {
      const p = theta[i] % TAU, c = pal[(((p < 0 ? p + TAU : p) / TAU) * 256) & 255];
      data[j] = c[0]; data[j + 1] = c[1]; data[j + 2] = c[2];
    }
    g.put();
  }
  for (let i = 0; i < 60; i++) step();
  frame();
  return { fps: 15, frame };
});
