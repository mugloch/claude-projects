/*
  Background animations for lutins.co.uk.

  This file is the switcher. The processes themselves live in the backgrounds/ folder,
  one family per file, and only the one being shown is loaded.

  - "Background off / on" turns the animation off (plain grey) or on.
  - "New background" (added next to it by this script, so no page needs editing)
    picks a different process at random.
  Both choices are remembered in the visitor's browser, so the background stays the
  same from page to page until they press the button. A first-time visitor gets one
  picked at random. Visitors whose device asks for reduced motion start with it off.

  To add a process: write backgrounds/<file>.js (copy one of the others), then add a
  line to the BACKGROUNDS list below. To retire one, delete or comment out its line.

  Every page needs:  <canvas id="bg" aria-hidden="true"></canvas>
  and the header button:  <button type="button" class="bg-toggle" id="bg-toggle">
*/

//  id            name shown in the button's tooltip                      file in backgrounds/
const BACKGROUNDS = [
  ['walk',        'Random colour walk (the original lutins sketch)',       'walks'],
  ['walk2d',      'Two-parent colour walk',                                'walks'],
  ['levy',        'L\u00e9vy flight colour walk',                               'walks'],
  ['hsl',         'Hue walk',                                              'walks'],
  ['cml',         'Coupled logistic maps (Kaneko)',                        'cml'],
  ['kuramoto',    'Kuramoto oscillators',                                  'kuramoto'],
  ['standard',    'Chirikov standard map',                                 'standard-map'],
  ['grayscott',   'Reaction\u2013diffusion (Gray\u2013Scott)',                       'gray-scott'],
  ['physarum',    'Slime mould (Physarum)',                                'physarum'],
];

(() => {
  const canvas = document.getElementById('bg');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // where this script lives, so pages inside works/ find backgrounds/ too
  const here = (document.currentScript && document.currentScript.src) || '';
  const base = here.replace(/background\.js(\?.*)?$/, '');

  const load = (key) => { try { return localStorage.getItem(key); } catch (e) { return null; } };
  const save = (key, value) => { try { localStorage.setItem(key, value); } catch (e) {} };

  const ids = BACKGROUNDS.map(b => b[0]);
  const info = (id) => BACKGROUNDS.find(b => b[0] === id);
  const randomId = (not) => {
    const choices = ids.filter(id => id !== not);
    return choices[Math.floor(Math.random() * choices.length)];
  };

  let bgOn = load('lutins-background') ? load('lutins-background') === 'on' : !reduceMotion;
  let current = load('lutins-background-process');
  if (!ids.includes(current)) { current = randomId(); save('lutins-background-process', current); }

  const factories = {};      // filled in by the files in backgrounds/
  const loading = {};
  let proc = null, timer = null, W = 0, H = 0, procId = null;

  // ---------- helpers handed to every process ----------
  const rand = (lo, hi) => lo + Math.random() * (hi - lo);
  const randInt = (lo, hi) => lo + Math.floor(Math.random() * (hi - lo + 1));
  const pick = (list) => list[Math.floor(Math.random() * list.length)];
  // reflect a value back inside lo..hi (the "bounce" from the original sketch)
  const bounce = (v, lo = 10, hi = 245) => {
    for (let i = 0; i < 4 && (v < lo || v > hi); i++) v = v < lo ? 2 * lo - v : 2 * hi - v;
    return Math.min(hi, Math.max(lo, v));
  };
  const rgba = (c, a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
  const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
  const startColour = () => [randInt(20, 220), randInt(20, 220), randInt(20, 220)];

  // A palette made the way the original sketch makes colour: a few anchor colours,
  // each a big random step from the last, joined by a small meandering walk.
  // { near: true } keeps it close to one colour, like the original sketch's palettes
  function ramp(n, { anchors = 3, jump = 90, grain = 2, cyclic = false, start, near = false } = {}) {
    if (near) { jump = 38; grain = 2.5; }
    const pts = [start || startColour()];
    for (let i = 1; i < anchors; i++) pts.push(pts[i - 1].map(v => bounce(v + rand(-jump, jump), 15, 240)));
    if (cyclic) pts.push(pts[0]);
    const out = [], off = [0, 0, 0], segs = pts.length - 1;
    for (let i = 0; i < n; i++) {
      const t = (i / (cyclic ? n : n - 1 || 1)) * segs, s = Math.min(segs - 1, Math.floor(t));
      const c = mix(pts[s], pts[s + 1], t - s);
      for (let k = 0; k < 3; k++) off[k] = Math.max(-12, Math.min(12, off[k] + rand(-grain, grain)));
      out.push(c.map((v, k) => bounce(v + (cyclic ? off[k] * Math.sin(Math.PI * i / n) : off[k]), 0, 255) | 0));
    }
    return out;
  }

  // A low-resolution pixel grid, scaled up to fill the window (one pixel = one cell).
  function grid(cell, { smooth = false } = {}) {
    const cols = Math.ceil(W / cell), rows = Math.ceil(H / cell);
    const off = document.createElement('canvas');
    off.width = cols; off.height = rows;
    const octx = off.getContext('2d');
    const img = octx.createImageData(cols, rows), data = img.data;
    for (let i = 3; i < data.length; i += 4) data[i] = 255;
    return {
      cols, rows, cell, data,
      set(i, c) { const j = i * 4; data[j] = c[0]; data[j + 1] = c[1]; data[j + 2] = c[2]; },
      put() {
        octx.putImageData(img, 0, 0);
        ctx.imageSmoothingEnabled = smooth;
        ctx.drawImage(off, 0, 0, cols * cell, rows * cell);
      },
    };
  }

  const api = () => ({ canvas, ctx, W, H, rand, randInt, pick, bounce, rgba, mix, startColour, ramp, grid,
    fill(c, a = 1) { ctx.fillStyle = rgba(c, a); ctx.fillRect(0, 0, W, H); } });

  // ---------- running a process ----------
  function stopTimer() { clearInterval(timer); timer = null; }
  function startTimer() {
    stopTimer();
    if (!proc || !bgOn || document.hidden) return;
    timer = setInterval(() => {
      try { proc.frame(); } catch (e) { console.error(e); stopTimer(); }
    }, 1000 / (proc.fps || 10));
  }

  function build() {
    stopTimer();
    if (!factories[current]) return;
    W = window.innerWidth; H = window.innerHeight;
    canvas.width = W; canvas.height = H;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
    try { proc = factories[current](api()); procId = current; } catch (e) { console.error(e); proc = null; }
    startTimer();
  }

  function ensureLoaded(id, then) {
    if (factories[id]) return then();
    const file = info(id)[2];
    if (!loading[file]) {
      loading[file] = [];
      const s = document.createElement('script');
      s.src = base + 'backgrounds/' + file + '.js';
      s.onload = () => { loading[file].forEach(f => f()); loading[file] = null; };
      s.onerror = () => console.error('Could not load ' + s.src);
      document.head.appendChild(s);
    }
    if (loading[file]) loading[file].push(then); else then();
  }

  function show(id) {
    if (!ids.includes(id)) return;
    current = id;
    save('lutins-background-process', id);
    updateButtons();
    document.dispatchEvent(new CustomEvent('lutins-background', { detail: id }));
    if (!bgOn) return;
    ensureLoaded(id, () => { if (current === id) build(); });
  }

  // ---------- the header buttons ----------
  const bgToggle = document.getElementById('bg-toggle');
  let nextBtn = null;
  if (bgToggle) {
    const wrap = document.createElement('span');
    wrap.className = 'bg-controls';
    // stacked, at the far right of the header row (also when the row wraps on narrow screens)
    wrap.style.cssText = 'display:inline-flex;flex-direction:column;align-items:stretch;gap:6px;margin-left:auto;align-self:flex-start';
    bgToggle.parentNode.insertBefore(wrap, bgToggle);
    nextBtn = document.createElement('button');
    nextBtn.type = 'button';
    nextBtn.className = 'bg-toggle';
    nextBtn.id = 'bg-next';
    nextBtn.textContent = 'New background';
    wrap.append(nextBtn, bgToggle);
    nextBtn.addEventListener('click', () => {
      if (!bgOn) turnOn();
      show(randomId(current));
    });
    bgToggle.addEventListener('click', () => {
      bgOn = !bgOn;
      save('lutins-background', bgOn ? 'on' : 'off');
      applyOnOff();
    });
  }

  function updateButtons() {
    if (nextBtn) nextBtn.title = 'Now showing: ' + info(current)[1] + '. Press for a different one.';
    if (bgToggle) {
      bgToggle.textContent = bgOn ? 'Background off' : 'Background on';
      bgToggle.setAttribute('aria-pressed', String(!bgOn));
    }
  }

  // switch on without starting anything yet (show() then builds the new process)
  function turnOn() {
    bgOn = true; save('lutins-background', 'on');
    canvas.hidden = false; document.body.classList.remove('plain');
  }

  function applyOnOff() {
    canvas.hidden = !bgOn;
    document.body.classList.toggle('plain', !bgOn);
    updateButtons();
    if (!bgOn) { stopTimer(); return; }
    if (proc && procId === current) startTimer();
    else ensureLoaded(current, build);
  }

  document.addEventListener('visibilitychange', startTimer);

  let resizeTimer;
  window.addEventListener('resize', () => {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(() => {
      if (window.innerWidth !== W || Math.abs(window.innerHeight - H) > 120) { if (bgOn) build(); }
    }, 200);
  });

  // used by the files in backgrounds/, and by the preview page's picker
  window.LutinsBackground = {
    add(id, factory) { factories[id] = factory; },
    list: BACKGROUNDS.map(b => ({ id: b[0], name: b[1] })),
    current: () => current,
    show(id) { if (!bgOn) turnOn(); show(id); },
    restart() { if (bgOn) build(); },
  };

  applyOnOff();
})();
