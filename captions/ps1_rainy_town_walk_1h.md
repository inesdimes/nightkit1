# Rainy PS1 RPG Town at 2 AM - 1 hour walk (16:9 ambient, 60:00)

File: `../renders/ps1_rainy_town_walk_1h/ps1_rainy_town_walk_1h_FINAL.mp4` (1920x1080, 24 fps, H.264 CRF 18, AAC 48 kHz stereo, -18 LUFS)
Thumbnail: `../renders/ps1_rainy_town_walk_1h/ps1_rainy_town_walk_1h_thumb.png` (alternatives: `_thumb_alt_porch.png`, `_thumb_alt_alley.png`)
Scripts: `examples/ps1_rainy_town_walk_1h.py` (+ `rtw_cameo.py`), set `scenes/rainy_rpg_town/`, renderer `nightkit/deferred.py`,
audio `audio/rainy_town_ambience_1h.py`, driver `tools/rtw_final.py`, thumbnail `tools/rtw_thumb.py`.

Note on the rules: CLAUDE.md s.1-5 are written for the 28-35 s Shorts. This is a 1-hour sleep / study ambience, so the "Why do..."
title, the 0:00 hook text, engagement baits, the choice box and the like toast are deliberately NOT used (no HUD, no text on screen,
per the brief). Kept: a clear game term in the title, a specific pinned-comment question, a DM line for clips, 3-5 targeted tags.
Loudness is -18 LUFS on purpose (sleep-friendly, the brief), not the Shorts' -14.

## 1. YouTube title (max 60 characters)
Main: **Rainy PS1 RPG Town at 2 AM 🌧️ 1 Hour Walk for Sleep & Study** (59)
Alternatives:
- 1 Hour Rainy Night in a PS1 RPG Town 🌧️ Sleep & Study (54)
- Walking a Rainy PS1 RPG Town at Night | 1 Hour Ambience (55)

## 2. YouTube description
It's 2 AM in Oakhaven (population 42). The rain is soft, the lanterns are warm, and the whole town is asleep - except you.
Walk the quiet streets for an hour: through the old stone gate, past the fountain and the closed market stalls, down the lantern
alley, over the canal bridge, under the dry porch of the Sleepy Slime Inn, past the mage tower and up the hill above the rooftops.
Every ten minutes the night changes a little. No music, no talking, no sudden sounds - just rain, footsteps and a sleeping town.

Original PS1-style 3D game world, coded in Python. Every frame and every sound is made from scratch (procedural rain, no samples).

0:00 Light drizzle, the town is asleep
10:00 Steady rain, warm hearths
20:00 Midnight mist and fireflies over the canal
30:00 Two old friends under the tavern porch
40:00 The rain stops, moonlight on wet stones
50:00 3 AM stillness

#ps1 #rpg #retrogaming #rainsounds #sleepambience

## 3. Pinned comment (YouTube)
Which RPG town from your childhood would you walk through at 2 AM if you could? Name the game. 🌧️

## 4. Instagram Reels / TikTok caption (for a 30-60 s clip of the walk)
Line 1 (first 80 chars): **Send this to the friend who can only fall asleep with rain sounds on. 🌧️**
Line 2: Which old game town felt the coziest at night?
Tags: #ps1 #retrogaming #rpg #cozygames #rainsounds

## 5. Thumbnail concept note
The rainy Oakhaven gate at night (pass 2, steady rain): warm lanterns, the OAKHAVEN sign, rain streaks; big pixel title RAINY PS1 TOWN +
"1 HOUR WALK - SLEEP & STUDY" and the blue [ INSERT DISC 2 ] tag. Differs from the last upload (Punch: sunny meadow / warm orange
macaque) by the night-blue palette, architecture instead of a character, and no character pose at all.

## Production notes (brief vs build)
- Look: 480x270 x4 (nearest 2x + bilinear = "look B", Enes 11 Dec eye-strain note) instead of the brief's 320x180 x6 nearest; no
  vertex wobble / affine warp (PS1 mode rejected 10 Dec). The 15 s test clip was rendered in both looks
  (`_TEST_00-15_lookB_480x270.mp4` vs `_TEST_00-15_brief_320x180_nearest.mp4`); switching = `RTW_LOOK=ps1` and a re-render.
- Route: 814 m closed loop, walking speed 1.25-1.47 m/s per zone (brief ~1.35; zone lengths follow the brief's timestamps), the
  loop's last frame joins frame 0 with one normal step (5.7 cm). Clearance check: no surface closer than 0.8 m at any time
  (min 1.09 m), turns max 11.6 deg/s, pitch max 5.1 deg/s.
- Passes are smooth functions of global time (40 s ramps round the 10-minute marks); the six 10-minute pass files join with the
  brief's 1.5 s crossfades on identical frames, so no seam is visible.
- Audio: procedural only, 2nd-order Butterworth band-pass 220-1450 Hz rain bed + droplets, footsteps < 1200 Hz synced to the
  head-bob heel strikes, zone beds crossfaded by position, hill breeze band-passed 80-400 Hz, master 35 Hz high-pass + 5 kHz low-pass;
  final mix -18.0 LUFS, true peak -1.4 dBTP, LRA 6.9 LU, per-minute level -17.7 to -24.7 dB RMS; >6 kHz energy share ~2e-6 (no hiss).
- QA (17 Dec): `qa_check --mode long --lufs -18` PASS on resolution / fps / 60:00 / loudness / true peak; the only WARN is the
  silent tail, which is the brief's fade to black (59:50-60:00).
