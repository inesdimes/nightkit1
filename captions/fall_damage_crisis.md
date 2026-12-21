# Why do RPG players jump off every cliff first? - packaging (21 Dec 2026, WEDNESDAY upload, A/B/C test 3/3)
FINAL `renders/fall_damage_crisis/fall_damage_crisis_FINAL.mp4` (28.83 s, -14.0 LUFS / -1.0 dBTP, qa_check PASS) · script `examples/fall_damage_crisis.py`
(engine `examples/sh_common.py`, new `sh_common.ListPanel` = full-res blue list window) · set `scenes/sunset_canyon_cliff` (NEW: golden sunset sky +
huge low sun, violet / plum canyon walls with gold rims, ochre dust floor, the 22 m cliff + stone watchtower, the CLIFF INCIDENT REPORT sign) ·
new asset `assets/cozy_campfire.py` (stone ring, logs, small flame, black ash POOF) · cast: the series knight + Goblin Bob · thumbnail
`renders/fall_damage_crisis/fall_damage_crisis_thumb.png`. No bottom runner knight.

**TEST VARIABLE: direct accusation opener, NO "Why do..." anywhere in the script** ("You didn't slip. You jumped off a three-hundred-foot cliff
on purpose."). Baseline kept: the clone narrator (Kokoro am_michael 1.28 -> ChatterboxVC seed 3000 pass, 06 from seed 1; shared pitch -0.46 st),
~29 s, pause-and-read sign, micro-error, stacked choice box.
Loop: "...and try to tell yourself -" -> "You didn't slip." Cut 0.13 s after "yourself".
0.0 s sting: heroic jump whoosh + rising retro blip. Canyon wind = Gaussian noise through a smooth 120-700 Hz band-pass; the campfire crackle =
tiny band-passed ticks (no raw white noise).
Baits: narrator "two minutes" + "ninety-eight health" vs `PLAYTIME: 00:01:47` + `-99 HP`; the CLIFF INCIDENT REPORT sign (`"JUST CHECKING": 94%`,
`SURVIVORS: BARELY`, on screen 9.4-13.6 s; Bob's hat touches the last row at times); the blue PS1 choice box (3 stacked rows, y 10.0-17.7 %); the jab at fall-damage testers.

## 1. YouTube title (max 60 chars)
Why do RPG players jump off every cliff first? 🧗
(48 characters incl. emoji) - kept as a "Why do" title so only the spoken opener changes in this test.
Alternative if Enes wants the accusation in the title too: `You jumped off that RPG cliff on purpose. 🧗` (43 characters)

## 2. YouTube description
Brand-new RPG, first two minutes: no boss chased you, no treasure was down there, you just had to check if fall damage is on.
Then you saw a campfire.
Original PS1-style 3D comedy short coded in Python.
#gaming #rpg #retrogaming #ps1 #shorts

## 3. YouTube pinned comment
What's the first thing YOU test in a new RPG - and which game punished you for it? 👇

## 4. Instagram Reels & TikTok caption
Send this to your friend who jumps off the highest cliff in every new game 🧗
First 2 minutes in an RPG: CLIFF or CAMPFIRE? 👇
#rpg #rpgmemes #retrogaming #ps1 #eldenring

## 5. Thumbnail concept note
Composed frame at 0.55 s: the knight mid-leap off the golden sunset cliff, the violet drop below (no crater, no Bob, no fire); "ON / PURPOSE?!"
(white / yellow) under him in the middle band - warm gold + violet, unlike the icy night courtyard of stealth_crouch_18s.

## Rules-filter notes (21 Dec)
- Popups (0.8 s rule) forced the brief's end timing: YOU DIED 25.06-25.68 s, so the boot touches the flame at 25.01 s (on "You'll step straight
  into...") and the respawn flash is at 25.70 s, slightly before the word "respawn"; the closing box runs 26.48 s - end (2.35 s).
  The "IS FIRE DAMAGE ON?" thought bubble shows 22.97-23.92 s (the eyes lock-on), checklist 14.68-18.87 s, hook 0-3.4 s.
- "-99 HP" (impact) and "HP: 1 / 100" (over his back) are world billboards, the CLIFF INCIDENT REPORT is a 3D sign.
- The 300 ft drop is a 22 m cliff with a fast follow-down camera (impact 2.2 s as briefed).
- Own QA: 0 face / popup / near-plane issues; qa_check PASS.
