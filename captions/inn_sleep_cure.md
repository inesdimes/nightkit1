# Why does sleeping at an inn cure everything in RPGs? - packaging (29 Dec 2026)
FINAL `renders/inn_sleep_cure/inn_sleep_cure_FINAL.mp4` (29.83 s, -14.0 LUFS / -1.0 dBTP) · script `examples/inn_sleep_cure.py`
(engine `examples/sh_common.py`) · brief `briefs/inn_sleep_cure.md` (Gemini) · set `scenes/cozy_timber_inn` (NEW: amber log room, hearth, night
window -> golden morning, `REST = FULL HP` over the door) · assets `assets/inn_bed.py`, `assets/fire_extinguisher.py`, `assets/giant_pliers.py` (NEW) ·
thumbnail `renders/inn_sleep_cure/inn_sleep_cure_thumb.png`. No bottom runner knight.

No narrator. KNIGHT + GOBLIN BOB = the synthetic cast of unpicked_loot_story (`tools/tts/isc.py`: Kokoro reference -> Chatterbox), not Enes's clone.
Baits: Bob says "three arrows", four stick out; Bob says "twelve thousand gold", the log says `SECRET SURGERY: 14,000 GOLD`; pause-and-read
`INN NIGHT SHIFT LOG` (`PROFIT: -13,990 GOLD`); the blue 3-row choice box; the jab at players who nap instead of paying a healer.

## 1. YouTube title (max 60 chars)
Why does sleeping at an inn cure everything in RPGs? 🛏️
(55 characters incl. emoji)

## 2. YouTube description
He is on fire, poisoned and has four arrows in his back, so he pays ten gold for a nap. You never see what the innkeeper does all night.
Ten gold for the room, fourteen thousand for the surgery.
Original PS1-style 3D comedy short coded in Python.
#gaming #rpg #retrogaming #ps1 #shorts

## 3. YouTube pinned comment
Which RPG has the most ridiculous inn: the one where a single night fixed poison, curses and 1 HP? Name the game 👇

## 4. Instagram Reels & TikTok caption
Send this to your friend who sleeps at the inn instead of buying a potion 🛏️
1 HP + ON FIRE + POISONED: SLEEP 6 HOURS or VISIT ACTUAL HEALER? 👇
#rpg #rpgmemes #retrogaming #ps1 #jrpg

## 5. Thumbnail concept note
Composed frame at 1.55 s: the burning knight with arrows in his back asleep on the tiny bed, "1 HP? / JUST NAP!" (red / yellow), the board wiped; no Bob,
no surgery log. Warm amber night room, unlike the bright cream + emerald vault of overencumbered_401.

## Rules-filter notes (29 Dec)
- The brief sets aside two house rules for this episode: no narrator (characters talk) and quick angle changes instead of one take. Hard cuts only into
  `6 HOURS LATER...` and into the morning; the other angle changes are 0.3-0.5 s camera moves.
- He lies on his BELLY from the dive to the morning (belly-flop + arrows in the back), so the duct tape goes on the dented BACK plate, not the chest plate.
- Times follow the voices: Bob 3.25 s, blanket 8.35, clock 12.34-13.08, surgery line 13.78, morning 18.67, Bob at the wall 24.24, BAM 27.64
  (brief 27.0), choice box 27.74 s - end (brief 27.1), last word ends 29.69 s. The log is readable 13.1-18.6 s.
- The `HP: 1 / 100` of the second entrance is the first line of the choice box (`1 HP + ON FIRE + POISONED:`), so no two popups share the screen.
- Popups: hook HUD 0-2.87 s, 6 HOURS LATER 12.34-13.08 s, full HP 18.81-20.42 s, choice box 27.74 s - end (y 10.0-20.6 %).
- Plot gap for Gemini (not changed): "fifty gold" is both the healer's price and Bob's new room price; it reads as a callback, but nobody says so.
- All noise (fire, extinguisher, cloth, tape) passes a 2nd-order Butterworth band-pass (`SMix.bp`).
