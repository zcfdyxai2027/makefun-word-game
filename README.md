# WORD ANVIL — 6-Turn Tactical Letter-Forging Word Game

[![Bounty](https://make.fun/badge/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01.svg)](https://make.fun/bounty/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01)
[![Rank](https://make.fun/badge/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01/zcfdyxai2027/makefun-word-game/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01)
[![Reward](https://make.fun/badge/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01/zcfdyxai2027/makefun-word-game/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01)

Submitted for the [Build a Word Game People Want to Play bounty on make.fun](https://make.fun/bounty/u-janzen-madsen-2-build-a-word-game-people-want-to-1f4a2f01).

## The Original Twist

**WORD ANVIL** is not Wordle, not a crossword, and not a word chain. Every letter you play is **hammered on the anvil and mutates in place** instead of being discarded:

1. **In-Place Letter Mutation:**
   - Used **vowels** cycle forward (`A → E → I → O → U → A`).
   - Used **consonants** advance to the next consonant (`B → C → D → F … → Z → B`).
   - Every slot displays its **next-letter preview** (`>M`, `>E`, `>S`) so you can plan 2–3 turns ahead.
2. **Heat Chains & Temper Bursts:**
   - Hammering a slot raises its Heat: `.` (cold) → `*` (warm) → `* *` (red-hot) → **TEMPER BURST (+15 bonus pts, then cools to 0)**.
   - Any slot you leave unused cools down by 1 Heat.
3. **Tactical Tension:**
   - Do you grab a safe word right now, or sculpt your anvil to trigger a **4x TEMPER BURST** combo on Turn 3?

## How to Play

Zero dependencies, instant offline startup (Python 3.13 standard library only):

```bash
# Interactive mode (play 6 turns, beat 120 pts)
python3 main.py

# Deterministic auto-demo (plays a full 6-turn showcase game, byte-identical output)
python3 main.py --demo
```

### In-Game Commands
- Type any 3–8 letter English word formed from the 8 anvil slots to forge it.
- `hint` — shows top tactical words available on the current anvil.
- `rules` / `help` — reprints the rules.
- `quit` — exits the forge and prints your summary.

## License

MIT — see [LICENSE](LICENSE).
