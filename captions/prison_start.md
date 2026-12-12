# Why do RPG heroes ALWAYS start in prison? - packaging (11 Dec 2026)
FINAL video `renders/prison_start/prison_start_FINAL.mp4` (28.25 s, tight loop end, narrator + word-pop subtitles; 11 Dec 2026, Enes's 0:00 hook rewrite) · script `examples/prison_start.py` (engine `examples/sh_common.py`)
· set `scenes/dungeon_prison` (cold green) · timings `projects/prison_start/timings.json` (7 narrator slots + suggested lines)
· thumbnail `renders/prison_start/thumbnail.png`.
v2 (12 Dec 2026, Enes): `renders/prison_start/prison_start_FINAL_v2.mp4` - same picture / timing / voice + iron CLANG at 0.0 s (not ducked),
the closing question is a blue PS1 choice box (FIRST MOVE IN JAIL: > LOOT THE CELL / > RUSH THE DOOR), bottom runner knight (scripts/progress_bar.py).
Narrator (FINAL): Enes clone, one voice for every line (`tools/tts/shv.py`: Kokoro -> ChatterboxVC, ONE pass, seed 3000, ONE shared pitch shift),
clean + mix `scripts/voice_pipeline.py --project prison_start --mix` (pad >= 0.06 s, ducking -9 dB, -14 LUFS / -1 dBTP), 0:00 hook text "JAIL AGAIN?!".
Rules: CLAUDE.md s.5: 5 blocks, no brand tag, EN thumbnail only. EN YouTube: post 01:00 TR, video language English.

## 1. YouTube title (max 60 chars)
You just started an RPG and you're ALREADY in jail ⛓️🎮
(Enes's title, 11 Dec; 54 characters incl. emoji)

## 2. YouTube description
Morrowind on a prison ship, Oblivion in a cell, Skyrim on the prisoner cart: the classic RPG opening is always a jail at Level 1.
Turns out it's not lore - somebody cut the tutorial tavern from the budget.
Original PS1-style 3D comedy short coded in Python.
#gaming #rpg #retrogaming #ps1 #shorts

## 3. YouTube pinned comment
Be honest—first second in an RPG jail cell: LOOT THE CELL or RUSH THE DOOR? 👇

## 4. Instagram Reels & TikTok caption
Send this to your friend who always starts every RPG in a jail cell. ⛓️
Which game locked you up first: Oblivion, Skyrim, or something older?
#rpg #elderscrolls #retrogaming #ps1 #rpgmemes

## 5. Thumbnail concept note
9.4 s frame, straight through the green door bars: the blue-caped knight gripping the bars, confused, with NEW GAME STARTS HERE over the door
+ "JAIL AGAIN?!" in the middle band (no spoon, no Bob, no budget stamp); cold green bars and stone - unlike Potion Hoarder (orange lava,
kneeling knight in a pile of glowing bottles).
