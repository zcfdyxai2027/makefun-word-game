// LETTER REACTOR - UI layer. Classic script; runs after words.js and engine.js.
// Renders the analog-lab bench, draws the SVG resonance arcs, wires keyboard +
// mouse, synthesizes mechanical sounds (silent in ?shot=), and raises the
// start/dossier overlays.

'use strict';

// ---------------------------------------------------------------- geometry
function slotCenterX(i) {
  // 8 slots, 118px wide, 14px gaps, centered in the 1280px bench.
  const total = 8 * 118 + 7 * 14;
  const left = (1280 - total) / 2;
  return left + i * (118 + 14) + 59;
}

// ---------------------------------------------------------------- audio
let audioCtx = null;
function ctx() {
  if (!audioCtx) {
    try { audioCtx = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { audioCtx = null; }
  }
  return audioCtx;
}
function tone(freq, dur, type, gain, when) {
  const c = ctx();
  if (!c) return;
  const t0 = when || c.currentTime;
  const o = c.createOscillator();
  const g = c.createGain();
  o.type = type || 'square';
  o.frequency.value = freq;
  g.gain.setValueAtTime(gain || 0.04, t0);
  g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  o.connect(g); g.connect(c.destination);
  o.start(t0); o.stop(t0 + dur);
}
function sfx(name) {
  if (G.shot) return;           // silent for screenshots
  if (name === 'click') tone(520, 0.05, 'square', 0.025);
  else if (name === 'pick') tone(660, 0.06, 'square', 0.03);
  else if (name === 'valid') { tone(660, 0.08, 'sine', 0.05); tone(880, 0.1, 'sine', 0.05, 0.07); }
  else if (name === 'invalid') tone(160, 0.14, 'sawtooth', 0.05);
  else if (name === 'ignite') { tone(140, 0.25, 'sawtooth', 0.06); tone(420, 0.3, 'square', 0.04, 0.05); }
  else if (name === 'overload') { tone(220, 0.2, 'square', 0.05); tone(330, 0.2, 'square', 0.04, 0.05); }
  else if (name === 'swap') { tone(440, 0.07, 'triangle', 0.05); tone(520, 0.07, 'triangle', 0.05, 0.07); }
  else if (name === 'vent') { tone(300, 0.16, 'sawtooth', 0.04); }
  else if (name === 'end') { tone(523, 0.12, 'sine', 0.05); tone(659, 0.12, 'sine', 0.05, 0.12); tone(784, 0.2, 'sine', 0.05, 0.24); }
}

// ---------------------------------------------------------------- render: header
function pad(n, w) { let s = String(n); while (s.length < w) s = '0' + s; return s; }

function renderHeader() {
  document.getElementById('turn-num').textContent = pad(Math.min(G.turn, G.maxTurns), 2);
  document.getElementById('score-digits').textContent = pad(G.score, 4);
  const segs = document.querySelectorAll('#heat-gauge .seg');
  for (let i = 0; i < segs.length; i++) {
    segs[i].className = 'seg' + (i < G.heat ? (i === 2 ? ' on2' : ' on') : '');
  }
}

// ---------------------------------------------------------------- render: slots
function renderSlots() {
  const box = document.getElementById('slots');
  box.innerHTML = '';
  for (let i = 0; i < 8; i++) {
    const s = G.slots[i];
    const el = document.createElement('div');
    el.className = 'slot' + (G.selected.indexOf(i) >= 0 ? ' selected' : '') + (s.charge === 3 ? ' ov' : '');
    el.dataset.index = i;
    el.innerHTML =
      '<span class="slot-idx">' + (i + 1) + '</span>' +
      '<span class="slot-pts">' + LETTER_SCORES[s.letter] + '</span>' +
      '<span class="slot-ltr">' + s.letter + '</span>' +
      '<div class="leds">' + ledsHtml(s.charge) + '</div>' +
      '<span class="star-tag">' + starTag(s.charge) + '</span>' +
      (s.charge === 3 ? '<span class="ov-tag">OVERLOAD</span>' : '');
    box.appendChild(el);
  }
}
function ledsHtml(charge) {
  let h = '';
  for (let i = 0; i < 3; i++) h += '<span class="led' + (i < charge ? ' on' : '') + '"></span>';
  return h;
}
function starTag(charge) {
  if (charge === 0) return '0\u2605';
  if (charge === 1) return '1\u2605';
  if (charge === 2) return '2\u2605';
  return '3\u2605';
}

function renderQueue() {
  const box = document.getElementById('queue');
  box.innerHTML = '';
  for (let i = 0; i < 6; i++) {
    const l = G.queue[i];
    const el = document.createElement('div');
    el.className = 'q-tile';
    el.innerHTML = '<span class="ql">' + l + '</span><span class="qp">' + LETTER_SCORES[l] + '</span>';
    box.appendChild(el);
  }
}

// ---------------------------------------------------------------- render: chamber
function currentFormula() {
  if (G.selected.length === 0) return null;
  const word = currentWord();
  const base = scoreWord(word);
  let ov = 0;
  for (const i of G.selected) if (G.slots[i].charge === 3) ov++;
  const ovMult = ov >= 2 ? 3 : (ov === 1 ? 2 : 1);
  const heatMult = HEAT_MULT[G.heat];
  const pts = Math.round(base * ovMult * heatMult);
  return { word, base, ov, ovMult, heatMult, pts };
}

function renderChamber() {
  const box = document.getElementById('selected-cards');
  box.innerHTML = '';
  for (const i of G.selected) {
    const s = G.slots[i];
    const el = document.createElement('div');
    el.className = 'sel-card';
    el.innerHTML =
      (s.charge === 3 ? '<span class="st hot">\u2605</span>' : '') +
      '<span class="ltr">' + s.letter + '</span>' +
      '<span class="pts">' + LETTER_SCORES[s.letter] + '</span>';
    box.appendChild(el);
  }

  const lamp = document.getElementById('valid-lamp');
  const f = currentFormula();
  const valid = f !== null && f.word.length >= 3 && isWord(f.word);
  lamp.className = valid ? 'on' : '';
  lamp.textContent = valid ? 'VALID WORD' : (f ? 'NO WORD' : 'SELECT LETTERS');

  const line = document.getElementById('formula-line');
  if (!f) {
    line.innerHTML = '<span class="base">BASE</span> <span class="op">\u00d7</span> <span class="ov">OV</span> <span class="op">\u00d7</span> <span class="ht">HEAT</span> <span class="eq">=</span> <span class="pts">+PTS</span>';
    return;
  }
  const ovTxt = f.ovMult > 1 ? ('\u00d7' + f.ovMult) : '\u00d71';
  line.innerHTML =
    '<span class="base">' + f.base + '</span> ' +
    '<span class="op">\u00d7</span> <span class="ov">' + (f.ov >= 2 ? '\u00d73' : (f.ov === 1 ? '\u00d72' : '\u00d71')) + '</span> ' +
    '<span class="op">\u00d7</span> <span class="ht">' + (f.heatMult === 1 ? '1.0' : f.heatMult.toFixed(1)) + '</span> ' +
    '<span class="eq">=</span> <span class="pts">+' + f.pts + '</span>';
}

// ---------------------------------------------------------------- render: arcs
function renderArcs() {
  const svg = document.getElementById('arcs');
  svg.setAttribute('viewBox', '0 0 1280 64');
  let html = '';
  if (G.selected.length > 0) {
    const sel = new Set(G.selected);
    const deltas = computeResonancePreview(G.selected);
    for (let i = 0; i < 8; i++) {
      if (deltas[i] === 0 || sel.has(i)) continue;
      const cx = slotCenterX(i);
      const big = deltas[i] === 2;
      for (const nb of [i - 1, i + 1]) {
        if (nb < 0 || nb > 7 || !sel.has(nb)) continue;
        const nx = slotCenterX(nb);
        const mid = (cx + nx) / 2;
        html += '<path class="arc' + (big ? ' sandwich' : '') +
          '" d="M ' + nx.toFixed(1) + ' 58 Q ' + mid.toFixed(1) + ' ' + (big ? 6 : 18) + ' ' + cx.toFixed(1) + ' 58"/>';
      }
      html += '<text x="' + cx.toFixed(1) + '" y="' + (big ? 26 : 30) + '" text-anchor="middle" class="arc-label' + (big ? ' sandwich' : '') + '">' +
        (big ? '+2\u26a1 SANDWICH!' : '+1\u26a1') + '</text>';
    }
  }
  svg.innerHTML = html;
}

// ---------------------------------------------------------------- render: log
function renderLog() {
  const box = document.getElementById('log-lines');
  box.innerHTML = '';
  const recent = G.turns.slice(-6);
  for (const t of recent) {
    const el = document.createElement('div');
    el.className = 'log-line';
    el.innerHTML =
      '<span class="w">' + pad(t.turn, 2) + ' ' + t.word + '</span>' +
      (t.overloadCount >= 2 ? ' \u00d73' : t.overloadCount === 1 ? ' \u00d72' : '') +
      ' <span class="p">+' + t.points + '</span>';
    box.appendChild(el);
  }
}

// ---------------------------------------------------------------- render all
function render() {
  renderHeader();
  renderSlots();
  renderQueue();
  renderChamber();
  renderArcs();
  renderLog();
}

// ---------------------------------------------------------------- actions
function ignite() {
  if (G.ended) return;
  const f = currentFormula();
  if (!f || f.word.length < 3) { sfx('invalid'); return; }
  if (!isWord(f.word)) { sfx('invalid'); flashInvalid(); return; }
  const ov = f.ov;
  const r = commitWord();
  if (r.ok) {
    sfx(ov >= 2 ? 'overload' : 'ignite');
    render();
    if (G.ended) { setTimeout(showDossier, 350); }
  }
}

function flashInvalid() {
  const lamp = document.getElementById('valid-lamp');
  lamp.textContent = 'NOT A WORD';
  lamp.className = '';
  setTimeout(render, 400);
}

function doSwap() {
  if (G.swapsLeft <= 0) { flashHint('NO SWAPS LEFT'); return; }
  if (G.selected.length === 2) {
    const r = applySwap(G.selected[0], G.selected[1]);
    if (r.ok) { G.selected = []; sfx('swap'); render(); }
    return;
  }
  flashHint('SWAP: SELECT TWO TILES');
}
function doVent() {
  if (G.ventsLeft <= 0) { flashHint('NO VENTS LEFT'); return; }
  const r = applyVent();
  if (r.ok) { sfx('vent'); render(); }
}

function flashHint(msg) {
  const lamp = document.getElementById('valid-lamp');
  lamp.textContent = msg;
  lamp.className = '';
  setTimeout(render, 700);
}

// ---------------------------------------------------------------- overlays
function showRules() {
  const ov = document.getElementById('overlay');
  ov.className = 'show dim';
  ov.innerHTML =
    '<div id="rules-card">' +
    '<h1>LETTER REACTOR</h1>' +
    '<div class="rules-sub">BRASS &amp; IVORY ANALOG LAB - HOW TO CHAIN A REACTION</div>' +
    '<div id="steps">' +
    stepExtract() +
    stepResonate() +
    stepOverload() +
    '</div>' +
    '<div id="keybar">' +
    '<span class="keycap">A-Z <b>SELECT</b></span>' +
    '<span class="keycap hot">ENTER <b>IGNITE</b></span>' +
    '<span class="keycap">ESC <b>CLEAR</b></span>' +
    '<span class="keycap">TAB <b>SWAP</b></span>' +
    '<span class="keycap">SPACE <b>VENT</b></span>' +
    '</div></div>';
  document.getElementById('bench').classList.add('dimmed');
}

function mechArrow(color) {
  return '<svg class="mech-arrow" viewBox="0 0 140 26" preserveAspectRatio="none"><path d="M 8 13 H 118" stroke="' + color + '" stroke-width="3.5" fill="none"/><path d="M 108 5 L 122 13 L 108 21" stroke="' + color + '" stroke-width="3.5" fill="none"/></svg>';
}

function cell(badge, letter, cls) {
  const b = badge ? '<span class="mini-badge ' + (badge.indexOf('2') === 0 ? 'sandwich' : '') + '">' + badge + '</span>' : '<span class="mini-badge none">&nbsp;</span>';
  return '<div class="mini-cell">' + b + '<span class="mini-tile ' + (cls || '') + '">' + letter + '</span></div>';
}

function stepExtract() {
  return '<div class="step"><h2>STEP 1 EXTRACT</h2><div class="mech">' +
    '<div class="mini-tiles">' + cell(null,'S') + cell(null,'P') + cell(null,'A') + cell(null,'R') + cell(null,'K','hot') + '</div>' +
    mechArrow('#B08434') +
    '<p>Click tiles or type A-Z to spell a 3-8 letter word, then press ENTER to ignite it.</p>' +
    '</div></div>';
}

function stepResonate() {
  return '<div class="step"><h2>STEP 2 RESONATE</h2><div class="mech">' +
    '<div class="mini-tiles">' +
    cell('+1\u26a1','F') + cell(null,'L','used') + cell('+2\u26a1','A','sand') + cell(null,'R','used') + cell('+1\u26a1','E') +
    '</div>' +
    mechArrow('#16696B') +
    '<p>Consumed tiles charge their direct neighbours +1, or +2 SANDWICH when pinned between two.</p>' +
    '</div></div>';
}

function stepOverload() {
  return '<div class="step"><h2>STEP 3 OVERLOAD</h2><div class="mech">' +
    '<div class="mini-tiles">' +
    cell(null,'B') + cell(null,'L') + cell(null,'A') + cell('3\u2605','Z','overload') + cell(null,'E') +
    '</div>' +
    mechArrow('#D84A1B') +
    '<p>Ignite a 3-star OVERLOAD tile for x2, two of them for CHAIN OVERLOAD x3. Heat ramps x1.5, x2.</p>' +
    '</div></div>';
}

function showDossier() {
  const ov = document.getElementById('overlay');
  ov.className = 'show';
  const turns = G.turns;
  const best = turns.reduce((a, b) => (b.points > a.points ? b : a), turns[0]);
  let overloads = 0, sandwiches = 0, maxHeat = 0;
  for (const t of turns) {
    overloads += t.overloadCount;
    for (const r of t.resonance) if (r.delta === 2) sandwiches++;
    if (t.heatLevel > maxHeat) maxHeat = t.heatLevel;
  }
  const maxPts = Math.max.apply(null, turns.map((t) => t.points).concat([1]));
  let bars = '';
  for (const t of turns) {
    const h = Math.max(3, Math.round((t.points / maxPts) * 100));
    bars += '<rect x="' + (t.turn * 56 - 48) + '" y="' + (108 - h) + '" width="30" height="' + h + '" rx="3" fill="' + (t.overloadCount >= 2 ? '#D84A1B' : '#16696B') + '"/>' +
      '<text x="' + (t.turn * 56 - 33) + '" y="120" text-anchor="middle" class="clbl">' + t.turn + '</text>';
  }
  const chart = '<svg id="chart" viewBox="0 0 560 128" preserveAspectRatio="none">' +
    '<line x1="0" y1="108" x2="560" y2="108" stroke="#C8C0AA" stroke-width="1"/>' + bars + '</svg>';
  const col1 = turns.slice(0, 5).map((t) => billLine(t)).join('');
  const col2 = turns.slice(5, 10).map((t) => billLine(t)).join('');
  ov.innerHTML =
    '<div id="dossier">' +
    '<h1>REACTOR PERFORMANCE DOSSIER</h1>' +
    '<div class="d-sub">SEED ' + G.seed + ' / 10 TURN CAMPAIGN / ANALOG LAB TELEMETRY</div>' +
    '<div id="rank-stamp"><span class="r-label">RANK</span><span class="r-rank">' + G.rank + '</span></div>' +
    '<div class="big-score"><span class="bs-label">TOTAL SCORE</span><span class="bs-num">' + G.score + '</span></div>' +
    '<div id="kpis">' +
    '<div class="kpi"><div class="k-label">BEST WORD</div><div class="k-val">' + best.word + '</div></div>' +
    '<div class="kpi"><div class="k-label">OVERLOADS</div><div class="k-val">' + overloads + '</div></div>' +
    '<div class="kpi"><div class="k-label">SANDWICHES</div><div class="k-val">' + sandwiches + '</div></div>' +
    '<div class="kpi"><div class="k-label">MAX HEAT</div><div class="k-val">\u00d7' + (maxHeat >= 2 ? '2.0' : maxHeat === 1 ? '1.5' : '1.0') + '</div></div>' +
    '</div>' +
    '<div id="chart-box"><div class="k-label">10-TURN TELEMETRY (PTS / TURN)</div>' + chart + '</div>' +
    '<div id="bill"><div class="bill-col">' + col1 + '</div><div class="bill-col">' + col2 + '</div></div>' +
    '<div class="d-foot"><span><span class="k">NEW EXPERIMENT</span> [ENTER]</span><span><span class="k">REPLAY SEED</span> [R]</span></div>' +
    '</div>';
  document.getElementById('bench').classList.add('dimmed');
  sfx('end');
}
function billLine(t) {
  return '<div class="bill-line"><span class="tn">' + pad(t.turn, 2) + '</span><span class="wd">' + t.word + '</span><span class="sc">+' + t.points + '</span></div>';
}

// ---------------------------------------------------------------- input
function onSlotClick(e) {
  const el = e.target.closest('.slot');
  if (!el) return;
  const i = parseInt(el.dataset.index, 10);
  toggleSlot(i);
  sfx('pick');
  render();
}

function onKey(e) {
  if (G.shot) return;
  const k = e.key;
  if (k === 'Enter') {
    if (G.ended) { newGame(G.seed); return; }
    e.preventDefault(); ignite(); return;
  }
  if (k === 'Escape') { e.preventDefault(); clearSelection(); sfx('click'); render(); return; }
  if (k === 'Tab') { e.preventDefault(); doSwap(); return; }
  if (k === ' ') { e.preventDefault(); doVent(); return; }
  if (k === 'r' || k === 'R') { newGame(G.seed); return; }
  if (/^[a-zA-Z]$/.test(k)) {
    const ch = k.toUpperCase();
    // find the first unselected slot with this letter
    for (let i = 0; i < 8; i++) {
      if (G.slots[i].letter === ch && G.selected.indexOf(i) < 0) {
        toggleSlot(i); sfx('pick'); render(); return;
      }
    }
  }
}

function newGame(seed) {
  reset(seed);
  G.shot = null;
  document.getElementById('overlay').className = '';
  document.getElementById('overlay').innerHTML = '';
  document.getElementById('bench').classList.remove('dimmed');
  render();
}

// ---------------------------------------------------------------- boot
function boot() {
  initFromQuery();
  if (G.shot === 'start') {
    render();
    showRules();
  } else if (G.shot === 'end') {
    render();
    setTimeout(showDossier, 80);
  } else {
    render();
    if (G.shot === 'play') {
      // freeze with the selected word already previewed
      render();
    }
  }

  document.getElementById('slots').addEventListener('click', onSlotClick);
  document.getElementById('ignite-btn').addEventListener('click', () => { if (!G.shot) ignite(); });
  document.getElementById('clear-btn').addEventListener('click', () => { if (!G.shot) { clearSelection(); sfx('click'); render(); } });
  document.getElementById('swap-btn').addEventListener('click', () => { if (!G.shot) doSwap(); });
  document.getElementById('vent-btn').addEventListener('click', () => { if (!G.shot) doVent(); });
  document.addEventListener('keydown', onKey);
}

if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
else boot();
