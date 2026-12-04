# LETTER REACTOR — 6-Turn Tactical Resonance Word Game

[![Bounty](https://make.fun/badge/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01.svg)](https://make.fun/bounty/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01)
[![Rank](https://make.fun/badge/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01/zcfdyxai2027/makefun-word-game/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01)
[![Reward](https://make.fun/badge/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01/zcfdyxai2027/makefun-word-game/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01)

Submitted for the [Build a Word Game People Want to Play bounty on make.fun](https://make.fun/bounty/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01).

## The Original Twist

**LETTER REACTOR** is a 6-turn tactical word-building puzzle played across an 8-slot linear reactor where **the letters you leave behind absorb energy from the words you fire**:

1. **Preview-Driven Tile Cycling:**
   - Every slot displays its active letter and its queued `->X` next tile.
   - Firing a word consumes those slots, cycling them to their previewed `->X` tiles and resetting their Charge to `0`.
2. **Neighbor Resonance & Chain Overload:**
   - Any unused slot directly adjacent to a fired slot absorbs reactor aftershock and gains **+1 Charge** (up to `###`, worth +3 pts per charge).
   - Slots at Charge 2+ (`##.` or `###`, marked with `*`) become **Overcharged**. Firing **2 or more Overcharged slots** in a single word triggers a **x2 / x3 Chain Overload** score multiplier.
3. **Surge Streaks & Tactical Manipulation:**
   - Consecutive **4+ letter words** build a **Surge Streak** (`+5 / +10 / +15...` bonus pts), while 3-letter words vent heat safely to sculpt your board.
   - Use **Mag-Swaps** (`swap A B`, 2 per run) to reposition Overcharged tiles or **Emergency Vent** (`vent A [B C]`, 1 per run) to advance jammed letters.

## How to Play

Pure Python 3.13 standard library only — zero external dependencies and instant offline startup:

```bash
# Interactive 6-turn challenge (beat 150 pts for Reactor Master, 210+ for Critical Genius)
python3 main.py

# Play a reproducible board seed
python3 main.py --seed 42

# Deterministic 6-turn showcase game
python3 main.py --demo

# Verify CLI help & options
python3 main.py --help
```

### Deterministic Verification
Verified across consecutive runs (`python3 main.py --demo`):
- Output length: `5638` bytes (byte-identical)
- SHA-256: `631c0516b06ce201dfda6e52e6c94007c6f001a58e6baa89f47b80771ac73088`
- Showcase result: `235 pts` (`CRITICAL GENIUS!!`)

```bash
python3 main.py --demo > d1.txt && python3 main.py --demo > d2.txt && shasum -a 256 d1.txt d2.txt && rm -f d1.txt d2.txt
```

### In-Game Commands
- `<WORD>` — fire any 3–8 letter word present on the 8 reactor slots.
- `swap A B` — exchange two slots (`1–8`) without spending a turn (2 per run).
- `vent A [B C]` — cycle 1–3 jammed slots to their `->X` tiles (1 per run).
- `hint` — inspect top tactical plays and overload opportunities.
- `rules` / `help` — display the quick-reference rules.
- `quit` — exit early and show your run breakdown.

## License

MIT — see [LICENSE](LICENSE).
