# AI Session Log — LETTER REACTOR

**Task:** build an original word game for the make.fun bounty
`u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01` ($100).
**Constraint frame:** no reading of any starter/reference source; everything
hand-written from the written specification; official `vendor/makefun-game.ts`,
`LICENSE`, `shots.json` left untouched; no dossier/out artifacts inside the repo.

## 1. Dictionary (game/words.js)

Built from `/usr/share/dict/words` with a throwaway generator kept outside the
repo. First attempt ranked candidates purely by letter-weight, which flooded the
list with long common-letter words while missing basics (`HELLO`, `WORLD`) and
admitting web2 obscurities (`AER`, `OII`, `RAS`). Fixed in two rounds:

1. Wrote a curated common-word core (~3,100 entries) plus a dedicated 7–8 letter
   pass (375 seven-letter, 220 eight-letter words).
2. Dropped the heuristic fill entirely — the curated core alone is 3,667 words,
   inside the 3,200–4,000 spec band and free of obscure entries.

Front-coding: first word whole, then `[shared-prefix digit 0-8][suffix]` per
word, one string literal. Round-trip verified in both Python and the shipped
`loadDictionary()` (an early JS decoder bug skipped a byte after the first word;
rewrote the decode loop cleanly).

## 2. Engine (game/engine.js)

`mulberry32(seed)`, weighted letter bag with a vowel floor (top-up after fill
instead of forcing vowels mid-fill — the first version flooded the opening board
with 7 vowels because the floor test ran against an empty table), adjacency /
sandwich resonance, ×2/×3 overload, heat streak ×1.0→×1.5→×2.0, SWAP/VENT,
10-turn ledger, rank S/A/B/C.

Key correctness fix: `commitWord()` originally sorted the selected slots before
reading the word, so picking `ZOO` evaluated as `OZO`. The word must be read in
pick order; sorted order is only for replenishment.

## 3. Demo driver (deterministic screenshots)

`shots.json` fixes `seed=1`, so the three renders are driven by two small beam
searches that replay through the real `commitWord()`:

- end shot — beam 60 over 10 turns maximizing score; lands on 318 (RANK S) with
  YARN LIKE OXIDE CAROL SIZE FINE FORK RAZOR DEGREE CEDAR.
- play shot — beam 200 over 5 turns maximizing "board contains a 5-letter word
  with exactly two 3★ tiles", tie-broken by heat carried into Turn 6; lands on
  ALIEN with formula `5 × ×3 × 1.5 = +23` and two SANDWICH arcs.

Both searches snapshot/restore the full mutable state including the PRNG
counter (mulberry32 got `getState`/`setState`), and set a `searching` flag so
branch commits skip the ledger and the `ended` transition — without that flag
the first branch hitting Turn 11 poisoned every later branch.

Rank thresholds (S ≥ 300 / A ≥ 200 / B ≥ 110) were calibrated against the
searched optimum for seed=1 (~337 ceiling) so S is earned, not gifted.

## 4. UI (index.html / style.css / ui.js)

Brass & Ivory Analog Lab, 1280×800, four functional bands (76 / 164 / 340 /
220). Slot tiles: 54px letter, base score, 3-segment LED bar, 0★–3★ tags,
OVERLOAD ribbon at 3★. Resonance arcs are inline SVG beziers drawn from slot
centre geometry, teal 3.5px for +1⚡, amber for +2⚡ SANDWICH!. Rules card grew a
second pass so each step diagram shows the actual mechanic (consumed tiles,
+1/+2 badges, glowing 3★ tile) instead of plain word tiles. Web Audio blips are
skipped entirely in `?shot=` mode.

## 5. Packaging (main.ts)

Copies `game/` + `screenshots/` into the output dir (`--output` /
`MAKEFUN_OUTPUT_DIR`, default `/output`), writes `dossier.json` via the vendored
`buildDossier`, then verifies: rebuild is byte-identical, schema is
`makefun/dossier/v1`, every image's SHA-256 matches its file, and the text
contains no `[Cut at` marker (nothing truncated → full source reproduces).

## Final verification

- Double run (env dir + flag dir): both exit 0, identical 500,666-byte dossier,
  SHA-256 `b45ff134…abdc8835` on both.
- game/ sources 63,360 bytes (55–110 KiB band); dictionary 3,667 words.
- All three renders 1280×800, inspected: no overlap, no truncation.
- Scratch (generator, simulators, screenshot harness, Chrome profile) kept in
  `/tmp` and out of the repository.
