# Potion Hoarder - "Why do RPG players never use their best potions?" (Enes's Gemini brief, 10 Dec 2026)

Build: `examples/potion_hoarder.py`. New modular set `scenes/obsidian_lava_bridge.py`, new props `assets/mega_elixir.py`,
`assets/moldy_apple.py`. Reuses: the series knight (`quest_egg_assets.knight`, hd + `body.Performer`), the tired Boss Heal boss
(`boss_heal.bmodel`: same universe, his back still hurts), the star shield. Rendered with `nightkit.ps1.render_textured` (textures default).
Voice: `tools/tts/ph.py` (Enes clone narrator, Kokoro bm_george -> ChatterboxVC). Narrator only; characters do not speak.

## Technical locks (brief)
- 30.5-32.0 s (hard 28-35, never 37+), 9:16 1080x1920, 24 fps, 180x320 x6 nearest upscale.
- Voice at 0.1 s; >= 0.08 s clean gap between sentences; dead end <= 0.2 s; the last line runs into the first on the loop.
- Episode-specific SFX (lava bubbling, low-HP beeps, 99 glass clinks, apple crunch, BONK, defeat boom + fanfare, 8-bit credits tune).

## Beats (brief timings; built timings follow the voice, `PART=times`)
| # | brief | built | picture | voice |
|---|---|---|---|---|
| 1 HOOK | 0.0-3.0 | 0.0-3.1 | camera already gliding in over the bridge to the kneeling, trembling knight; title question top; HP 1/100 blinking red + red edge pulse; the moldy apple already on the floor (plant) | "Why do RPG players never use their best potions?" |
| 2 SETUP | 3.0-7.6 | 3.1-8.1 | wide behind the knight: the boss holds the giant sword up and rubs his lower back; LITERAL FINAL BOSS / PHASE 3/3 bar; the sign FINAL BOSS / NOTHING / AFTER THIS on the right column | "Every RPG player follows one sacred rule. Never waste the good stuff." |
| 3 TENSION | 7.6-11.4 | 8.1-11.5 | low over his right shoulder, the boss looming; HP blinks faster; his hand goes to the tiny pouch | "You're at one HP, facing the literal final boss." |
| 4 MIDPOINT | 11.4-16.2 | 11.5-16.8 | 99 glowing MEGA ELIXIRs fly out of the pouch into a heap (card MEGA ELIXIR X99 11.9-13.9); he pushes the heap aside, picks the moldy floor apple, CRUNCH (15.0), +2 HP (15.2) | "Ninety-nine full-heal elixirs spill out... and you eat a moldy floor apple." |
| 5 TWIST | 16.2-21.4 | 16.8-19.9 | he throws the apple core: BONK -1, the boss's last 4 % goes, he topples backwards and bursts into pixel sparks; GAME COMPLETE! (19.0-20.6); credits start rolling (20.8) | "Even after the boss dies and the credits roll, you're still holding all ninety-nine." |
| 6 PAYOFF | 21.4-26.2 | 19.9-27.4 | alone on the empty bridge he gathers all 99 into his arms, snappy nervous looks left / right; HP 3/100; stamp 99 / 99 UNUSED over the heap (22.9-24.5); like toast (25.4-26.9) | "Because deep down, you're terrified a secret phase four might need them." |
| 7 LOOP | 26.2-31.0 | 27.4-31.06 | he lifts one elixir; the camera orbits to his right side and pushes / zooms into it; the glow fills the frame -> frame 0 (warm lava); question top 18-22 % from 27.7 s | "Check your last save file right now, and ask yourself..." |

## QA locks (brief) - `PART=qa`
1. No 2D text on a face (knight face box when turned to the lens, boss helmet box).
2. The closing question inside the top 18-22 % band; nothing in the bottom 15 %.
3. Never two popups at once (>= 0.8 s apart): card 11.9-13.9 / +2 HP 15.2-16.0 / BONK 17.8-18.2 / GAME COMPLETE 19.0-20.6 / stamp 22.9-24.5 / like toast 25.4-26.9 / question 27.7-.
4. Near-plane: knight / boss >= 0.75 m from the lens in every shot.

## Rules filter (Claude, 10 Dec) - what was added / changed and why
- OK as written: the title question is the first spoken line and the cover text; hook by 2 s (1 HP + the boss's world); state change by 5 s (the wide reveal + boss bar); the twist (he never uses them, even after the credits) lands after 15 s; one visual joke that reads on mute (a glowing mountain of elixirs vs a moldy apple, then 99 / 99 UNUSED); the loop line; series knight as the hero; length.
- Line 2 "lives by one sacred rule" -> "follows one sacred rule": the clone merged "player lives" into "play alives" (Whisper check).
- How the boss dies (the brief only says he is defeated): the knight throws the apple core, BONK, -1, the boss's last 4 % goes. Reads on mute and keeps the joke: he beats the final boss without one potion.
- The boss is the tired Boss Heal boss (same universe): in the wide he rubs his lower back while holding the sword up.
- The like toast (CLAUDE.md s.7) was not in the brief: 25.4 s, 0.85 s after the stamp, 0.8 s before the question; the credits end at 25.0 s so they never sit under it.
- The stamp sits over the heap (bottom, above the 15 % UI band), not mid-frame: the knight's face is mid-frame in that shot.
- The last push ends at his right side on the one elixir: from the front the zoom pushed his face into the question band.
- "LITERAL FINAL BOSS (PHASE 3/3)" is two rows (one row does not fit 180 px); the sign text is a 2D warp onto the 3D plate (3D letters would be 4 px tall).
- Picture: the clean textured renderer (Enes 10 Dec), not PS1 wobble. Pinned comment + closing question are the same.

## Title candidates (10)
1. Why do RPG players never use their best potions? 🧪  <- spoken line + cover (chosen)
2. Why do RPG players finish the game with 99 elixirs?
3. Why do gamers save every Mega Elixir for "later"?
4. Why do RPG players beat the final boss with 99 potions?
5. Why do RPG heroes eat floor food instead of potions?
6. What if you never used a single potion in an RPG?
7. Why do we hoard the good potions in every RPG?
8. Why are RPG players scared of a secret phase 4?
9. Why does every RPG inventory end full of elixirs?
10. Why do RPG players save potions for a boss that never comes?

## v2 (10 Dec, Enes / Gemini QA - everything else unchanged)
1. One consistent narrator: the whole narration goes through ChatterboxVC in ONE pass (`tools/tts/vc_whole.py`, per-sentence best of 6 seeds by
   Whisper + pitch stability; forced 1_0=2 "Why", 3_0=1 "1 HP", 6_1=5 "four") and ONE global pitch shift (`ph.py build vcg`; the one outlier
   sentence 3_0 pulled to the median). Pitch spread inside sentences 110-139 Hz -> <= 34 Hz. v1 voice kept in tts/ph_v1_backup, ph_vc_v1_backup.
2. First syllable at >= 0.10 s, no second beep under it; "spill out..." -> "and you eat" has > 0.5 s clean gap and "and" is heard (Whisper).
3. Sign 2.3 x 1.36 -> 2.05 x 1.21 m, WIDE shot moved: the whole sign inside the frame (0.62-0.92 of the width) during 3.5-8.0 s.
4. 99 / 99 UNUSED: two rows on a dark see-through plate, top right where the credits box was, right after the credits end (25.5-27.2 s);
   the like toast is dropped for this episode (Enes allowed it), the question follows >= 0.8 s later.
5. Closing question in the opening title's pixel font, thick black outline, white + yellow HOARD FOREVER?, same 18-22 % band.
6. Elixirs: white glass glints + bright emissive gold necks (the heap reads as bottles, not embers).
7. MEGA ELIXIR X99 card pops in place 0.1 s later (its slide-in frame touched the boss's helmet mid-orbit).
v2: 31.54 s, -14.4 LUFS, -1.5 dBTP, check 12/13 (WARN = the 'ninety-nine' word pop), every line >= +13.1 dB over the beds.

## v3 (10 Dec, Enes): his OWN recordings instead of TTS (`../hoarder/1.ogg`..`7.ogg`, one per line, WhatsApp voice notes)
- `tools/tts/voice_raw.py phr --folder ../hoarder --target 30.5` (module `tools/tts/phr.py` = ph lines as he said them, line 6 "you are"):
  FFmpeg highpass=f=90, lowpass=f=7500, acompressor + dynaudnorm; head/tail trimmed relative to the peak (measured BEFORE the compressor,
  which lifts the pauses) with 0.10 s of air; inner pauses > 0.22 s shortened (8.6 s of dead air out); his reading was still 37.0 s ->
  atempo 1.214 (pitch kept, close to the old 1.2x format); `word_times.py phr`, then `voice_raw.py phr --finish` cuts the sentences at the
  quietest 10 ms between the words (the scene places sentences). Speech RMS -13.9..-15.8 dB per line, pause floor -39..-44 dB.
- Render `VOICE=phr ... render_parts.py --tp -1.0` -> -14.3 LUFS, true peak -1.0 dB. 32.71 s (28-35 OK; the brief's 30.5-32 aim is
  exceeded by 0.7 s because of the slower read). Every line >= +14.5 dB over the beds.
- The whip to the boss (before the throw) now locks the aim on the boss at once (a snap whip, "hızlı kesme"): with the slower timing his
  helmet slid under the boss bar / HP text for 1-3 frames mid-whip.
