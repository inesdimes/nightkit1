# Why do RPG players hoard junk until they can't move? - packaging (28 Dec 2026)
FINAL `renders/overencumbered_401/overencumbered_401_FINAL.mp4` (29.88 s, -14.0 LUFS / -1.3 dBTP) · script `examples/overencumbered_401.py`
(engine `examples/sh_common.py`) · brief `briefs/overencumbered_401.md` (Gemini) · set `scenes/crystal_vault_exit` (NEW: sunlit cream marble +
emerald crystal, open arcade onto a blue sky, `MAX LOAD: 400 LB` over the exit) · asset `assets/giant_junk_pack.py` (NEW: the wobbling junk tower,
spoon bundle, golden Godslayer sword, white feather) · thumbnail `renders/overencumbered_401/overencumbered_401_thumb.png`. No bottom runner knight.

No narrator. KNIGHT + GOBLIN BOB = the synthetic cast of unpicked_loot_story (`tools/tts/ovr.py`: Kokoro reference -> Chatterbox), not Enes's clone.
Baits: Bob says "forty-six burnt brooms", the inventory says `47x WOODEN SPOON` / `12x BURNT BROOM`; pause-and-read inventory (`REGRETS: 0`);
spoons are `0 GOLD` in the window but "sell for two gold each" in his mouth; the blue 3-row choice box; the jab at hoarders.

## 1. YouTube title (max 60 chars)
Why do RPG players hoard junk until they can't move? 🥄
(54 characters incl. emoji)

## 2. YouTube description
He is one pound over the carry limit, so he leaves the Legendary sword on the floor and keeps all forty-seven wooden spoons.
The nearest town is four miles away. He has a plan.
Original PS1-style 3D comedy short coded in Python.
#gaming #rpg #retrogaming #ps1 #shorts

## 3. YouTube pinned comment
What is the most useless item you carried through an entire RPG "just in case"? Name the game + the item 👇

## 4. Instagram Reels & TikTok caption
Send this to your friend who is always over-encumbered and never drops a thing 🥄
401 / 400 LB: DODGE-ROLL 4 MILES or DROP 1 SPOON? 👇
#rpg #rpgmemes #retrogaming #ps1 #skyrim

## 5. Thumbnail concept note
Composed frame at 1.95 s: the knight buckling under the junk tower in the bright vault, "401 LB / CAN'T MOVE?!" (red / yellow); no dodge-roll, no
feather, no Bob. Bright cream + emerald, unlike the ice-blue wrong_path and the burgundy barrel_fight.

## Rules-filter notes (28 Dec)
- The brief sets aside two house rules for this episode: no narrator (characters talk) and quick angle changes instead of one take. The only hard
  cut is into the dodge-roll; the other angle changes are 0.3-0.5 s camera moves.
- The brief asks for a `+1 LB` popup AND the choice box at 27.0 s, but also for 0.8 s between popups: solved in ONE box whose title is the live
  scale: `401 / 400 LB:` -> `401 +1 LB` (green) -> `402 / 400 LB:` flashing red.
- The +1 lb feather and the "one pound over" logic are the brief's; plot unchanged.
- Popups: weight + speed HUD 0-3.10 s, inventory 11.74-16.77 s, choice box 27.12 s - end (y 10.0-20.1 %).
- QA: 0 face / popup / near-plane / bottom-zone issues; 0 joint jumps > 0.15 m/frame; no character or pack through floor, pillars or walls.
- Sound: -14.0 LUFS / -1.3 dBTP, every line >= +16.8 dB over the bed (lowest: line 06 during the roll).
- qa_check WARN "frame 0 title text": the 0.0 s hook text is the red `WEIGHT: 401 / 400 LB` (the checker counts bright/yellow pixels only).
