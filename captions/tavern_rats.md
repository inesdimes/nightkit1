# Why does EVERY RPG start with basement rats? - packaging (11 Dec 2026)
FINAL video `renders/tavern_rats/tavern_rats_FINAL.mp4` (29.83 s, tight loop end, narrator + word-pop subtitles; 11 Dec 2026, Enes's 0:00 hook rewrite) · script `examples/tavern_rats.py` (engine `examples/sh_common.py`)
· set `scenes/tavern_inn` (warm amber) + its cellar (built in the script) · new assets `assets/tutorial_rat.py`, `assets/tavern_keeper.py`
· timings `projects/tavern_rats/timings.json` (7 narrator slots + suggested lines) · thumbnail `renders/tavern_rats/thumbnail.png`.
Narrator (FINAL): Enes clone, one voice for every line (`tools/tts/shv.py`: Kokoro -> ChatterboxVC, ONE pass, seed 3000, ONE shared pitch shift),
clean + mix `scripts/voice_pipeline.py --project tavern_rats --mix` (pad >= 0.06 s, ducking -9 dB, -14 LUFS / -1 dBTP), 0:00 hook text "LVL 1: 5 RATS".

## 1. YouTube title (max 60 chars)
Every RPG starts with 5 basement rats... here's the dark reason 🐀⚔️
(Enes's title, 11 Dec; 67 characters incl. emoji - over the 60-character mobile limit, may be cut on phones)

## 2. YouTube description
Every RPG hero's first quest: clear the rats out of the tavern cellar, armed with a sword and zero experience.
Ever wondered why there are always exactly five of them? Somebody has to restock the basement.
Original PS1-style 3D comedy short coded in Python.
#gaming #rpg #retrogaming #ps1 #shorts

## 3. YouTube pinned comment
What was the very first Level 1 enemy you killed in an RPG - rat, slime, or something weirder? 👇

## 4. Instagram Reels & TikTok caption
Send this to your friend who's still proud of killing their first giant rat. 🐀
Rats, slimes or wolves: what was your first Level 1 kill?
#rpg #retrogaming #ps1 #rpgmemes #jrpg

## 5. Thumbnail concept note
A frame built only for the thumbnail: the blue-caped knight with his sword drawn in front of the URGENT: 5 RATS board by the fire, red rat eyes
glowing in the shadow under a table + "BASEMENT RATS / AGAIN?" in the middle band (no Bob, no crate, no delivery joke). Warm amber
wood after the cold green prison of prison_start.
