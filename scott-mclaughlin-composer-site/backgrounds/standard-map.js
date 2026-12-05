/*
  Chirikov standard map (Boris Chirikov, 1969): a kicked rotor.
      p' = p + K sin θ        θ' = θ + p'        (both wrapped round, 0–2π)
  θ runs across the page, p down it. Each orbit (one starting point, iterated many
  times) is drawn as a trail of dots in one colour. Some orbits trace smooth curves
  and "islands" of regular motion; others scatter across the chaotic sea between them.
  K (the kick strength) wanders slowly, so islands shrink, split and dissolve; older
  orbits fade away as new ones are drawn.
*/
LutinsBackground.add('standard', (api) => {
  const { ctx, W, H, rgba } = api;
  const TAU = Math.PI * 2;
  // the original lutins orange as the ground; orbits in nearby oranges, some darker, some lighter
  const ORANGE = [229, 118, 21];
  const pal = api.ramp(64, { anchors: 3, near: true, start: ORANGE })
    .map(c => api.mix(c, Math.random() < 0.6 ? [95, 38, 8] : [255, 232, 196], api.rand(0.35, 0.6)));
  const ground = ORANGE;
  api.fill(ground);
  let K = api.rand(0.75, 1.3);
  const dot = Math.max(1.4, Math.min(W, H) / 500);
  const wrap = (v) => ((v % TAU) + TAU) % TAU;

  const orbits = [];
  const newOrbit = () => ({ th: Math.random() * TAU, p: Math.random() * TAU, left: api.randInt(1500, 4000),
    col: rgba(api.pick(pal), 0.55) });
  for (let i = 0; i < 14; i++) orbits.push(newOrbit());
  let t = 0;

  function frame() {
    t++;
    K = api.bounce(K + api.rand(-0.004, 0.004), 0.6, 1.6);
    if (t % 8 === 0) api.fill(ground, 0.03);
    for (let o = 0; o < orbits.length; o++) {
      let ob = orbits[o];
      ctx.fillStyle = ob.col;
      for (let i = 0; i < 30; i++) {
        ob.p = wrap(ob.p + K * Math.sin(ob.th));
        ob.th = wrap(ob.th + ob.p);
        ctx.fillRect(ob.th / TAU * W, ob.p / TAU * H, dot, dot);
      }
      if ((ob.left -= 30) <= 0) orbits[o] = newOrbit();
    }
  }
  for (let i = 0; i < 80; i++) frame();
  return { fps: 20, frame };
});
