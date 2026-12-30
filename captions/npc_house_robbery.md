# Why do RPG heroes rob every villager's house? - packaging (30 Dec 2026)
FINAL `renders/npc_house_robbery/npc_house_robbery_FINAL_v2.mp4` (29.88 s, -14.1 LUFS / -1.2 dBTP) · script `examples/npc_house_robbery.py`
(engine `examples/sh_common.py`) · brief `briefs/npc_house_robbery.md` (Gemini) · set `scenes/cold_stone_cottage` (NEW: ice-blue stone cottage, dark
blue plank door, frosty village outside) · assets `assets/family_chest.py`, `assets/wooden_latch.py`, `assets/villager_tom.py` (NEW), `assets/clay_pot.py`
(extended: `tall`, `pot_burst`, `rubble`) · thumbnail `renders/npc_house_robbery/npc_house_robbery_thumb.png`. No bottom runner knight.

No narrator. KNIGHT + VILLAGER TOM = synthetic cast (`tools/tts/nhr.py`: Kokoro reference -> Chatterbox), not Enes's clone.
Baits: Tom says "FIVE pots", the note says `POTS SMASHED: 6` (six broken pots really are in the room); Tom says "TEN gold", the note says
`CONTENTS: 12 GOLD` (12 coins fly out); pause-and-read savings note; the blue 3-row choice box; the jab at players who loot every house.

## 1. YouTube title (max 60 chars)
Why do RPG heroes rob every villager's house? 🏺
(47 characters incl. emoji)

## 2. YouTube description
He smashed grandma's urn, emptied the family chest and still has max karma. If the door was open, it was free loot.
Every RPG villager has met this hero. One of them finally found a latch.
Original PS1-style 3D comedy short coded in Python.
#gaming #rpg #retrogaming #ps1 #shorts

## 3. YouTube pinned comment
Which RPG let you empty a villager's house while they stood there and watched? Name the game 👇

## 4. Instagram Reels & TikTok caption
Send this to your friend who smashes every pot in every NPC's house 🏺
UNLOCKED VILLAGER HOUSE: SMASH EVERY POT or RESPECT PRIVATE PROPERTY? 👇
#rpg #rpgmemes #retrogaming #ps1 #jrpg

## 5. Thumbnail concept note
Composed frame at 0.10 s: the knight with a saint's halo bursts the urn beside horrified Tom, "FREE LOOT?" (yellow); no latch, no locked door, no note.
Ice-blue stone room with orange clay, unlike the warm amber night room of inn_sleep_cure.

## Rules-filter notes (30 Dec)
- The brief sets aside two house rules for this episode: no narrator (characters talk) and separate camera shots with hard cuts instead of one take.
- Six smashed pots: the brief shows only four being smashed, so two already-broken pots lie by the door from frame 0. The note's 6 is now true.
- LOCKED FROM OTHER SIDE ends at 25.93 s (brief ~26.5) and the choice box opens at 26.75 s: the brief's own times broke its 0.8 s popup rule.
- `+12 GOLD` is a chime only: a text popup would sit on top of the savings note.
- The latch needs a short shot from outside (21.92-22.67 s); from inside nobody could see that it is ONE tiny latch.
- Times follow the voices: Tom 3.23 s, badge 6.84, chest kick 9.64, note 11.04-16.46, sunbeam 16.46-21.00, slam 21.74, *click* 22.21,
  THUNK 23.52 / 25.06, last pot 28.57, last word ends 29.75 s.
- Popups: karma HUD 0-2.85 s, KARMA +999 17.57-19.27 s, LOCKED 22.77-25.93 s, choice box 26.75 s - end (y 10.0-20.6 %).
- Plot gap for Gemini (not changed): the last pot stands on the window ledge right between the knight and Tom, and the loop then restarts with the
  urn on its stand and the door open; it reads as "the next house", but nobody says so.
- v2 (30 Dec, 2 fixes): the knight stops at the third pot and holds the sword over the table (no overlap with Tom, 5.2-6.5 s); the lone "I" looked
  like "0", so the caption is "Hey, I" (16.7-17.35 s). Audio stream identical to v1.
- All noise passes a 2nd-order Butterworth band-pass (`SMix.bp`); no ambience bed.
