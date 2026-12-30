# What if your RPG world started deleting itself? - packaging (30 Dec 2026)
THE UNRENDERED VOID, part 1 of 10. FINAL `renders/void_ep01_silence/void_ep01_silence_FINAL.mp4` (31.25 s, -14.0 LUFS / -1.1 dBTP) · script
`examples/void_ep01_silence.py` (engine `examples/sh_common.py`) · brief `briefs/void_ep01_silence.md` (Gemini) · set
`scenes/void_series/village_square_corrupted` (NEW) · series assets `assets/void_series/` (NEW: `void_effect`, `shopkeeper_barnaby`,
`lord_vex_damaged`, `potion_stall`) · thumbnail `renders/void_ep01_silence/void_ep01_silence_thumb.png`. No bottom runner knight.

No narrator. BARNABY + KNIGHT + LORD VEX = synthetic series cast (`tools/tts/void_series.py` + `ve01.py`: Kokoro reference -> Chatterbox), not Enes's clone.
Baits: Barnaby says "THIRTEEN villages", the board says `CHUNKS ERASED: 14 / 32`; pause-and-read notice board; the blue 3-row choice box; the jab at a
shopkeeper who only mourns the lost customer.

## 1. YouTube title (max 60 chars)
What if your RPG world started deleting itself? 🕳️
(49 characters incl. emoji)

## 2. YouTube description
The village is losing its textures, the hero's sword has no hitbox, and the shopkeeper is only worried about his customers.
Part 1 of 10: THE UNRENDERED VOID. Something is erasing this RPG world, one chunk at a time.
Original PS1-style 3D comedy short coded in Python.
#gaming #rpg #retrogaming #ps1 #shorts

## 3. YouTube pinned comment
Which game glitch actually scared you as a kid: MissingNo., falling out of the map, or something worse? 👇

## 4. Instagram Reels & TikTok caption
Send this to your friend who would still attack it at 1 HP 🕳️
THE FINAL BOSS WANTS A TRUCE: HEAR HIM OUT or FIGHT HIM AT 1 HP? 👇
#rpg #rpgmemes #retrogaming #ps1 #jrpg

## 5. Thumbnail concept note
Barnaby (broom) and the wide-eyed knight with the pot in front of the potion stall, half of it already grey, black wireframe wall behind; "WORLD DELETED?!" (yellow / red). No Lord Vex, no truce.
Sunny golden-green village cut by pitch black, unlike the ice-blue stone room of npc_house_robbery.

## Rules-filter notes (30 Dec)
- The brief sets aside three house rules for this series: no narrator (characters talk), hard cuts instead of one take, and no loop (cliffhanger cut).
- Times follow the voices: whip-pan 3.67 s, villager erased 4.42 (music dead until 5.0), slash 10.88, grey blade 12.9, board 14.38-18.79,
  first THOOM 18.18, Vex out 20.23, sword planted 25.46, choice box 28.51 s - end, hard cut 0.14 s after "talk".
- The brief's order put the NULL card (10.4) before the blow; the card now follows the slash (10.98-13.93 s), so it reads as its result.
- Popups are at least 0.8 s apart: title + badge 0-3.6, speech box 4.44-9.25, NULL card 10.98-13.93, choice box 28.51 s (y 10.0-20.6 %).
- Plot gaps for Gemini (not changed): (1) the tendril's touch turns the villager completely grey, but Lord Vex and the knight's sword only lose the part that
  touched it: is a living NPC weaker than a boss? (2) The villager stands frozen in the square and nobody mentions him again; part 2 could.
- All noise passes a 2nd-order Butterworth band-pass; the Void hum is pure low sines through a 4th-order 380 Hz low-pass (0.03 % of its energy above 1 kHz).
