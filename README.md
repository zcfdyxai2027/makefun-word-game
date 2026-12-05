# LETTER REACTOR

**Brass & Ivory Analog Lab** — an original 8-slot word-chain game for the
make.fun bounty **Build a Word Game People Want to Play**.

Spell 3–8 letter words on an 8-tile porcelain reactor. Igniting a word consumes
its tiles and charges the survivors: direct neighbours take **+1⚡ resonance**,
a tile pinned between two consumed tiles takes **+2⚡ SANDWICH!**. Charge a tile
to **3★ OVERLOAD** and igniting it pays **×2** — two of them pays **CHAIN
OVERLOAD ×3**. Consecutive overloads ramp the **HEAT** gauge (×1.0 → ×1.5 →
×2.0). Ten turns, two tactical controls (`SWAP`, `VENT`), one performance
dossier at the end.

[![Bounty](https://make.fun/badge/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01.svg)](https://make.fun/bounty/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01)
[![Rank](https://make.fun/badge/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01/zcfdyxai2027/makefun-word-game/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01)
[![Reward](https://make.fun/badge/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01/zcfdyxai2027/makefun-word-game/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01)

**Bounty page:** https://make.fun/bounty/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01
**Owner / repo:** `zcfdyxai2027` / `makefun-word-game`

## Play

Open `game/index.html` in any desktop browser — static files only, no build
step, no network, no third-party dependencies. 1280×800 single screen.

| Key | Action |
| --- | --- |
| `A–Z` / click | select a tile |
| `ENTER` | ignite the word |
| `ESC` | clear the selection |
| `TAB` | SWAP two selected tiles (×2 per run) |
| `SPACE` | VENT 1–3 low-value tiles (×2 per run) |

Deterministic seed: append `?seed=N` to replay an identical deal. The three
review renders are `?shot=start&seed=1`, `?shot=play&seed=1` (Turn 6 frozen on
a loaded chain-overload preview) and `?shot=end&seed=1` (the full dossier).

## Scoring

```
BASE (letter tiles) × OVERLOAD (×2 / ×3) × HEAT (1.0 / 1.5 / 2.0) = +PTS
```

| Rank | Score |
| --- | --- |
| S | ≥ 300 |
| A | ≥ 200 |
| B | ≥ 110 |
| C | < 110 |

## Layout

```
main.ts          Node 22 entry: copies game/ + screenshots/, writes dossier.json
vendor/          official makefun-game.ts (unmodified)
game/            index.html · style.css · words.js · engine.js · ui.js
screenshots/     1-start.jpg · 2-play.jpg · 3-end.jpg (1280×800 JPEG)
```

`words.js` carries 3,667 common 3–8 letter words front-coded into a single
string literal; `loadDictionary()` decodes it once into a `Set`. No external
fonts, no `http(s)` references, no emoji in the source.
