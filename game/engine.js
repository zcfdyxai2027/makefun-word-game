// LETTER REACTOR - core engine (pure logic, no DOM). Classic script, shares globals
// with words.js (loaded first). Everything is deterministic from a single seed.

'use strict';

// ------------------------------------------------------------------ state
var G = {
  seed: 1,
  rng: null,
  slots: [],        // 8 tiles: { letter, charge } charge 0..3 (3 == OVERLOAD)
  queue: [],        // 6 NEXT QUEUE letters
  turn: 1,
  maxTurns: 10,
  score: 0,
  heat: 0,          // 0..2 -> HEAT multiplier 1.0 / 1.5 / 2.0
  swapsLeft: 2,
  ventsLeft: 2,
  selected: [],     // slot indices currently picked (in pick order)
  turns: [],        // committed-turn ledger
  lastResonance: [],// resonance events of the last commit (for the arc layer)
  shot: null,       // 'start' | 'play' | 'end' | null
  ended: false,
  rank: 'C',
  searching: false, // true while the demo beam search is branching (skips ledger)
};

const HEAT_MULT = [1.0, 1.5, 2.0];
const VOWELS = ['A', 'E', 'I', 'O', 'U'];
const ALPHABET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const MIN_VOWELS = 4;   // vowel-safe guarantee across the 8 slots + 6 queue
const MAX_TURNS = 10;

// ---------------------------------------------------------------- PRNG
function mulberry32(seed) {
  let a = seed >>> 0;
  const f = function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  // Expose the internal counter so the demo search can snapshot and branch.
  f.getState = function () { return a; };
  f.setState = function (s) { a = s >>> 0; };
  return f;
}

// ---------------------------------------------------------------- bag
function weightedLetter(rng) {
  let total = 0;
  for (let i = 0; i < 26; i++) total += LETTER_WEIGHTS[ALPHABET[i]];
  let r = rng() * total;
  for (let i = 0; i < 26; i++) {
    r -= LETTER_WEIGHTS[ALPHABET[i]];
    if (r < 0) return ALPHABET[i];
  }
  return 'E';
}

function vowelCountOnTable() {
  let n = 0;
  for (const s of G.slots) if (VOWELS.indexOf(s.letter) >= 0) n++;
  for (const q of G.queue) if (VOWELS.indexOf(q) >= 0) n++;
  return n;
}

function drawVowel() {
  return VOWELS[Math.floor(G.rng() * VOWELS.length)];
}

// Replenishment draw: keep a minimum of vowels on the table so a word is always
// reachable. The initial fill uses weightedLetter() directly (see reset()).
function drawLetter() {
  if (vowelCountOnTable() < MIN_VOWELS) return drawVowel();
  return weightedLetter(G.rng);
}

// ---------------------------------------------------------------- init
function reset(seed) {
  seed = (typeof seed === 'number' && isFinite(seed)) ? seed : 1;
  G.seed = seed;
  G.rng = mulberry32(seed);
  G.turn = 1;
  G.score = 0;
  G.heat = 0;
  G.swapsLeft = 2;
  G.ventsLeft = 2;
  G.selected = [];
  G.turns = [];
  G.lastResonance = [];
  G.ended = false;
  G.rank = 'C';
  G.slots = [];
  G.queue = [];
  for (let i = 0; i < 8; i++) G.slots.push({ letter: weightedLetter(G.rng), charge: 0 });
  for (let i = 0; i < 6; i++) G.queue.push(weightedLetter(G.rng));
  // Guarantee a playable vowel floor, topping up consonants rather than forcing
  // vowels during the fill (which would flood the board with A/E/I/O/U).
  while (vowelCountOnTable() < MIN_VOWELS) {
    for (let i = 0; i < 8; i++) {
      if (VOWELS.indexOf(G.slots[i].letter) < 0) { G.slots[i].letter = drawVowel(); break; }
    }
  }
  return G;
}

// ---------------------------------------------------------------- resonance
// For each non-selected slot, the charge it would gain if `selected` committed:
// 2 for a sandwich (both neighbours consumed), 1 for a single neighbour, 0 else.
function computeResonancePreview(selected) {
  const sel = new Set(selected);
  const deltas = new Array(8).fill(0);
  for (let i = 0; i < 8; i++) {
    if (sel.has(i)) continue;
    const left = sel.has(i - 1);
    const right = sel.has(i + 1);
    if (left && right) deltas[i] = 2;
    else if (left || right) deltas[i] = 1;
  }
  return deltas;
}

// ---------------------------------------------------------------- scoring
function scoreWord(word) {
  let base = 0;
  for (let i = 0; i < word.length; i++) base += LETTER_SCORES[word[i]] || 0;
  return base;
}

function currentWord() {
  return G.selected.map((i) => G.slots[i].letter).join('');
}

// ---------------------------------------------------------------- selection
function toggleSlot(i) {
  if (G.ended || i < 0 || i > 7) return;
  const at = G.selected.indexOf(i);
  if (at >= 0) G.selected.splice(at, 1);
  else if (G.selected.length < 8) G.selected.push(i);
}

function clearSelection() {
  G.selected = [];
}

function selectWord(slots) {
  G.selected = slots.slice();
}

// ---------------------------------------------------------------- board words
function findWordsOnBoard(minLen, maxLen) {
  const board = G.slots.map((s) => s.letter);
  const dict = loadDictionary();
  const results = [];
  for (const word of dict) {
    if (word.length < minLen || word.length > maxLen) continue;
    const used = new Array(8).fill(false);
    const slots = [];
    let ok = true;
    for (let k = 0; k < word.length; k++) {
      const ch = word[k];
      let found = -1;
      for (let i = 0; i < 8; i++) {
        if (!used[i] && board[i] === ch) { found = i; break; }
      }
      if (found === -1) { ok = false; break; }
      used[found] = true;
      slots.push(found);
    }
    if (!ok) continue;
    let base = 0;
    for (let k = 0; k < word.length; k++) base += LETTER_SCORES[word[k]];
    results.push({ word, slots, base });
  }
  return results;
}

// ---------------------------------------------------------------- commit
function commitWord() {
  if (G.ended) return { ok: false, reason: 'ended' };
  if (G.selected.length < 3 || G.selected.length > 8) return { ok: false, reason: 'length' };
  const word = currentWord();
  if (!isWord(word)) return { ok: false, reason: 'invalid', word };
  const sel = G.selected.slice().sort((a, b) => a - b);

  const base = scoreWord(word);
  let overloadCount = 0;
  for (const i of sel) if (G.slots[i].charge === 3) overloadCount++;
  const overloadMult = overloadCount >= 2 ? 3 : (overloadCount === 1 ? 2 : 1);
  const heatMult = HEAT_MULT[G.heat];
  const points = Math.round(base * overloadMult * heatMult);

  const deltas = computeResonancePreview(sel);
  const resonance = [];
  for (let i = 0; i < 8; i++) {
    if (deltas[i] > 0) resonance.push({ index: i, delta: deltas[i] });
  }
  // apply resonance to the surviving (non-consumed) slots
  for (let i = 0; i < 8; i++) {
    if (sel.indexOf(i) === -1) {
      G.slots[i].charge = Math.min(3, G.slots[i].charge + deltas[i]);
    }
  }

  if (!G.searching) {
    G.turns.push({
      turn: G.turn,
      word,
      slots: G.selected.slice(),
      base,
      overloadCount,
      overloadMult,
      heatLevel: G.heat,
      heatMult,
      points,
      resonance: resonance.slice(),
    });
  }

  G.score += points;
  if (overloadCount >= 1) G.heat = Math.min(2, G.heat + 1);
  else G.heat = 0;

  // replenish consumed slots from the NEXT QUEUE, then refill the queue
  for (const i of sel) {
    const letter = G.queue.shift();
    G.slots[i] = { letter, charge: 0 };
    G.queue.push(drawLetter());
  }

  G.selected = [];
  G.lastResonance = resonance;
  G.turn += 1;
  if (!G.searching) {
    if (G.turn > MAX_TURNS) G.ended = true;
    G.rank = computeRank(G.score);
  }
  return { ok: true, word, base, overloadCount, overloadMult, heatMult, points };
}

// ---------------------------------------------------------------- tactics
function applySwap(i, j) {
  if (G.ended) return { ok: false, reason: 'ended' };
  if (G.swapsLeft <= 0) return { ok: false, reason: 'noused' };
  if (i === j || i < 0 || i > 7 || j < 0 || j > 7) return { ok: false, reason: 'bad' };
  const tmp = G.slots[i];
  G.slots[i] = G.slots[j];
  G.slots[j] = tmp;
  G.swapsLeft--;
  return { ok: true, i, j };
}

function applyVent() {
  if (G.ended) return { ok: false, reason: 'ended' };
  if (G.ventsLeft <= 0) return { ok: false, reason: 'noused' };
  let candidates = [];
  for (let i = 0; i < 8; i++) {
    if (LETTER_SCORES[G.slots[i].letter] >= 5) candidates.push(i);
  }
  if (candidates.length === 0) {
    for (let i = 0; i < 8; i++) {
      if (LETTER_SCORES[G.slots[i].letter] >= 4) candidates.push(i);
    }
  }
  const count = Math.min(3, candidates.length);
  const vented = [];
  for (let k = 0; k < count; k++) {
    const i = candidates[k];
    const old = G.slots[i].letter;
    G.slots[i] = { letter: drawLetter(), charge: 0 };
    vented.push({ index: i, old, letter: G.slots[i].letter });
  }
  G.ventsLeft--;
  return { ok: true, vented };
}

// ---------------------------------------------------------------- rank
function computeRank(score) {
  if (score >= 300) return 'S';
  if (score >= 200) return 'A';
  if (score >= 110) return 'B';
  return 'C';
}

// ---------------------------------------------------------------- demo driver
// The ?shot= screenshots drive the game with a small beam search over the turns
// so the deterministic seed produces a genuinely strong, rank-S run. It runs only
// for the demo; normal play never touches it.

function searchSnapshot() {
  return {
    slots: G.slots.map((s) => ({ letter: s.letter, charge: s.charge })),
    queue: G.queue.slice(),
    turn: G.turn,
    score: G.score,
    heat: G.heat,
    rng: G.rng.getState(),
  };
}

function searchRestore(s) {
  G.slots = s.slots.map((x) => ({ letter: x.letter, charge: x.charge }));
  G.queue = s.queue.slice();
  G.turn = s.turn;
  G.score = s.score;
  G.heat = s.heat;
  G.rng.setState(s.rng);
}

function beamSearch(turnsLeft, beamWidth) {
  G.searching = true;
  let beam = [{ state: searchSnapshot(), words: [] }];
  for (let t = 0; t < turnsLeft; t++) {
    const candidates = [];
    for (const b of beam) {
      const moves = (searchRestore(b.state), findWordsOnBoard(3, 8));
      for (const m of moves) {
        searchRestore(b.state);
        G.selected = m.slots.slice();
        const r = commitWord();
        if (r.ok) candidates.push({ state: searchSnapshot(), words: b.words.concat(m.word), score: G.score });
      }
    }
    candidates.sort((a, b) => b.score - a.score);
    beam = candidates.slice(0, beamWidth);
  }
  beam.sort((a, b) => b.score - a.score);
  G.searching = false;
  return beam.length ? beam[0].words : [];
}

function replayWords(words) {
  for (const target of words) {
    if (G.ended) break;
    const moves = findWordsOnBoard(3, 8);
    const hit = moves.find((m) => m.word === target) || moves[0];
    if (!hit) break;
    G.selected = hit.slots.slice();
    commitWord();
  }
}

// A valid 5-letter word on the board carrying exactly two 3-star letters.
function findIdealWord() {
  const five = findWordsOnBoard(5, 5);
  for (const w of five) {
    let ov = 0;
    for (const i of w.slots) if (G.slots[i].charge === 3) ov++;
    if (ov === 2) return w;
  }
  return null;
}

// Five real commits that build two 3-star letters, so Turn 6 can freeze on a
// 5-letter word with a 2-overload chain preview.
function playShotSearch() {
  G.searching = true;
  let beam = [{ state: searchSnapshot(), words: [] }];
  for (let t = 0; t < 5; t++) {
    const cand = [];
    for (const b of beam) {
      const moves = (searchRestore(b.state), findWordsOnBoard(3, 8));
      for (const m of moves) {
        searchRestore(b.state);
        G.selected = m.slots.slice();
        const r = commitWord();
        if (!r.ok) continue;
        const iw = findIdealWord();
        // Prefer plans that still carry heat into Turn 6 so the frozen preview
        // shows a live HEAT multiplier next to the chain-overload factor.
        const key = (iw ? 100000 : 0) + (t === 4 ? G.heat * 2000 : 0) + G.score;
        cand.push({ state: searchSnapshot(), words: b.words.concat(m.word), key });
      }
    }
    cand.sort((a, b) => b.key - a.key);
    beam = cand.slice(0, 200);
  }
  beam.sort((a, b) => b.key - a.key);
  G.searching = false;
  return beam.length ? beam[0].words : [];
}

function driveDemo(shot) {
  const seed = G.seed;
  if (shot === 'end') {
    const plan = beamSearch(MAX_TURNS, 60);
    reset(seed);
    replayWords(plan);
  } else if (shot === 'play') {
    const plan = playShotSearch();
    reset(seed);
    replayWords(plan);
    setupPlaySelection();
  }
}

function setupPlaySelection() {
  const choice = findIdealWord() || (findWordsOnBoard(5, 5)[0] || null);
  if (choice) G.selected = choice.slots.slice();
}

function initFromQuery() {
  let seed = 1;
  let shot = null;
  try {
    const q = new URLSearchParams(window.location.search);
    shot = q.get('shot');
    const s = parseInt(q.get('seed') || '1', 10);
    if (isFinite(s) && s >= 0) seed = s;
  } catch (e) { /* non-browser context */ }
  reset(seed);
  G.shot = shot;
  if (shot === 'play' || shot === 'end') driveDemo(shot);
  return G;
}
