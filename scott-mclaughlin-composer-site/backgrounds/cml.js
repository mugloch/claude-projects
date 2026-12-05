/*
  Coupled map lattice (Kunihiko Kaneko, 1980s).
  Every cell holds a number between 0 and 1 and runs the logistic map
      x -> r x (1 - x)
  which is chaotic for r near 4. Each cell is also pulled towards its four neighbours
  by a coupling strength (eps). Between them, chaos and coupling make patches that lock
  together, drift, break up and re-form: "spatiotemporal chaos".
  r and eps wander slowly, so the picture moves between calmer and more turbulent states.
  A slight lean in the coupling (ax, ay) makes the patterns travel across the page.
*/
LutinsBackground.add('cml', (api) => {
  const g = api.grid(api.randInt(6, 9));
  const { cols, rows, data } = g, n = cols * rows;
  let x = new Float32Array(n), fx = new Float32Array(n);
  const shown = new Float32Array(n);
  for (let i = 0; i < n; i++) { x[i] = Math.random(); shown[i] = x[i]; }
  let r = api.rand(3.85, 3.97), eps = api.rand(0.32, 0.48);
  const ax = api.rand(-0.5, 0.5), ay = api.rand(-0.5, 0.5);
  const pal = api.ramp(256, { anchors: 3, near: true });

  function iterate() {
    for (let i = 0; i < n; i++) fx[i] = r * x[i] * (1 - x[i]);
    for (let y = 0; y < rows; y++) {
      const up = ((y - 1 + rows) % rows) * cols, dn = ((y + 1) % rows) * cols, row = y * cols;
      for (let c = 0; c < cols; c++) {
        const l = row + (c - 1 + cols) % cols, rr = row + (c + 1) % cols;
        const nb = ((1 + ax) * fx[l] + (1 - ax) * fx[rr] + (1 + ay) * fx[up + c] + (1 - ay) * fx[dn + c]) / 4;
        x[row + c] = (1 - eps) * fx[row + c] + eps * nb;
      }
    }
  }

  function frame() {
    r = api.bounce(r + api.rand(-0.002, 0.002), 3.82, 3.99);
    eps = api.bounce(eps + api.rand(-0.002, 0.002), 0.3, 0.5);
    iterate(); iterate();                       // two steps per frame hides the period-2 flicker
    for (let i = 0, j = 0; i < n; i++, j += 4) {
      shown[i] = shown[i] * 0.75 + x[i] * 0.25; // smooth what's shown, so it drifts rather than flickers
      const c = pal[(shown[i] * 255) | 0];
      data[j] = c[0]; data[j + 1] = c[1]; data[j + 2] = c[2];
    }
    g.put();
  }
  frame();
  return { fps: 12, frame };
});
