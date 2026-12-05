/*
  Works filter: hides pieces that don't match the visitor's choices.
  It reads each piece's data-instruments and data-forces (see the comment in works.html).
  To add a new instrument word, add it to a group below AND use it in works.html.
*/
(() => {
  const FORCES = [
    ['solo', 'Solo'], ['duo', 'Duo'], ['small-ensemble', 'Small ensemble (3–8)'],
    ['large-ensemble', 'Large ensemble (9+)'], ['orchestra', 'Orchestra'],
    ['electronics', 'Electronics / installation only'],
  ];
  const INSTRUMENTS = [
    ['Woodwind', [['flute', 'Flute'], ['oboe', 'Oboe'], ['clarinet', 'Clarinet'], ['bassoon', 'Bassoon'], ['saxophone', 'Saxophone'], ['recorder', 'Recorder']]],
    ['Brass', [['horn', 'Horn'], ['trumpet', 'Trumpet'], ['trombone', 'Trombone'], ['euphonium', 'Euphonium'], ['tuba', 'Tuba']]],
    ['Strings', [['violin', 'Violin'], ['viola', 'Viola'], ['viola-d-amore', "Viola d'amore"], ['cello', 'Cello'], ['double-bass', 'Double bass'], ['viol', 'Viol'], ['guitar', 'Guitar'], ['harp', 'Harp']]],
    ['Keyboards and percussion', [['piano', 'Piano'], ['organ', 'Organ'], ['synth', 'Synth / keyboard'], ['accordion', 'Accordion'], ['percussion', 'Percussion'], ['gamelan', 'Gamelan']]],
    ['Voice', [['voice', 'Voice']]],
    ['Electronics', [['live-electronics', 'Live electronics'], ['fixed-media', 'Tape / fixed media'], ['feedback', 'Feedback'], ['installation', 'Installation']]],
    ['Other', [['prepared', 'Prepared instruments'], ['open-instrumentation', 'Open instrumentation']]],
  ];

  const panel = document.getElementById('filter');
  const countEl = document.getElementById('filter-count');
  const emptyEl = document.getElementById('filter-empty');
  const works = [...document.querySelectorAll('li.work')].map(li => {
    const linkText = [...li.querySelectorAll('.entry-links a')].map(a => a.textContent.toLowerCase());
    return {
      li,
      inst: new Set((li.dataset.instruments || '').split(/\s+/).filter(Boolean)),
      forces: new Set((li.dataset.forces || '').split(/\s+/).filter(Boolean)),
      score: linkText.some(t => t.includes('score')),
      recording: linkText.some(t => t.includes('audio') || t.includes('video')),
      text: (li.textContent + ' ' + (li.closest('.year-group')?.querySelector('h2')?.textContent || '')).toLowerCase(),
    };
  });
  if (!panel || !works.length) return;

  const chip = (name, value, label) =>
    `<label class="chip"><input type="checkbox" name="${name}" value="${value}"><span>${label}<b class="chip-count"></b></span></label>`;

  panel.innerHTML = `
    <h2 class="filter-title">Find pieces</h2>
    <div class="filter-row">
      <label class="filter-label" for="f-search">Search</label>
      <input type="search" id="f-search" placeholder="Title, performer, festival…" autocomplete="off">
    </div>
    <details class="filter-more" id="f-more">
    <summary>Search by instrument/forces <span class="filter-active" id="f-active"></span></summary>
    <div class="filter-more-body">
    <fieldset class="filter-row">
      <legend class="filter-label">Forces</legend>
      <div class="chips">${FORCES.map(([v, l]) => chip('forces', v, l)).join('')}</div>
    </fieldset>
    <fieldset class="filter-row">
      <legend class="filter-label">Instruments</legend>
      <div class="inst-groups">
        ${INSTRUMENTS.map(([group, list]) => `
          <div class="inst-group">
            <span class="inst-group-name">${group}</span>
            <div class="chips">${list.map(([v, l]) => chip('inst', v, l)).join('')}</div>
          </div>`).join('')}
      </div>
    </fieldset>
    <div class="filter-row filter-options">
      <fieldset class="match">
        <legend class="filter-label">Pieces must include</legend>
        <label><input type="radio" name="match" id="f-match-all" value="all" checked> all selected instruments</label>
        <label><input type="radio" name="match" id="f-match-any" value="any"> any selected instrument</label>
      </fieldset>
      <fieldset class="match">
        <legend class="filter-label">Only show pieces with</legend>
        <label><input type="checkbox" id="f-score"> a score to download</label>
        <label><input type="checkbox" id="f-recording"> a recording or video</label>
      </fieldset>
      <button type="button" class="filter-clear" id="f-clear">Clear all</button>
    </div>
    </div>
    </details>`;
  panel.hidden = false;

  const $ = (sel) => panel.querySelector(sel);
  const checked = (name) => [...panel.querySelectorAll(`input[name="${name}"]:checked`)].map(i => i.value);

  function readState() {
    return {
      q: $('#f-search').value.trim().toLowerCase(),
      forces: checked('forces'),
      inst: checked('inst'),
      any: $('#f-match-any').checked,
      score: $('#f-score').checked,
      recording: $('#f-recording').checked,
    };
  }

  function matches(w, s) {
    if (s.q && !s.q.split(/\s+/).every(word => w.text.includes(word))) return false;
    if (s.forces.length && !s.forces.some(f => w.forces.has(f))) return false;
    if (s.inst.length) {
      const ok = s.any ? s.inst.some(i => w.inst.has(i)) : s.inst.every(i => w.inst.has(i));
      if (!ok) return false;
    }
    if (s.score && !w.score) return false;
    if (s.recording && !w.recording) return false;
    return true;
  }

  function update() {
    const s = readState();
    let shown = 0;
    works.forEach(w => { const ok = matches(w, s); w.li.hidden = !ok; if (ok) shown++; });
    document.querySelectorAll('.year-group').forEach(g => {
      g.hidden = !g.querySelector('li.work:not([hidden])');
    });
    const active = s.q || s.forces.length || s.inst.length || s.score || s.recording;
    countEl.textContent = active ? `Showing ${shown} of ${works.length} pieces` : `${works.length} pieces`;
    emptyEl.hidden = shown > 0;

    // While the instrument/forces box is closed, say how many choices are active in it
    const nChoices = s.forces.length + s.inst.length + (s.score ? 1 : 0) + (s.recording ? 1 : 0);
    $('#f-active').textContent = nChoices ? `(${nChoices} selected)` : '';

    // Each unticked option shows how many pieces you'd see if you ticked it.
    panel.querySelectorAll('.chip input').forEach(input => {
      const out = input.parentElement.querySelector('.chip-count');
      const label = input.parentElement;
      if (input.checked) { out.textContent = ''; label.classList.remove('is-empty'); return; }
      const trial = { ...s, [input.name]: [...s[input.name], input.value] };
      const n = works.filter(w => matches(w, trial)).length;
      out.textContent = ` ${n}`;
      label.classList.toggle('is-empty', n === 0);
    });
  }

  panel.addEventListener('input', update);
  panel.addEventListener('change', update);
  $('#f-clear').addEventListener('click', () => {
    panel.querySelectorAll('input[type="checkbox"]').forEach(i => { i.checked = false; });
    $('#f-match-all').checked = true;
    $('#f-search').value = '';
    update();
  });

  update();
})();
