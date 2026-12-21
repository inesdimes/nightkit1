# Why do RPG guards go blind when you crouch? - packaging (21 Dec 2026, TUESDAY upload, A/B/C test 2/3)
FINAL `renders/stealth_crouch_18s/stealth_crouch_18s_FINAL.mp4` (18.12 s, -14.1 LUFS / -2.3 dBTP) · script `examples/stealth_crouch_18s.py`
(engine `examples/sh_common.py`) · set `scenes/snowy_courtyard` (NEW: ice-blue stone + snow, navy night, keep + round tower, ONE warm wall torch,
GUARD HANDBOOK poster) · new assets `assets/iron_pot.py` (black iron pot + yellow comic sound rings), `assets/castle_guard.py` (eyes-visible guard,
steel armour -> white undershirt + red polka-dot boxers, forehead arrow, the yoinked armour bundle) · thumbnail
`renders/stealth_crouch_18s/stealth_crouch_18s_thumb.png`. No bottom runner knight.

**TEST VARIABLE: ultra-tight runtime (18.12 s) + the punchline on the cut, zero summary.** Baseline kept: the clone narrator (Kokoro am_michael
1.15 -> ChatterboxVC seed 3000 pass, 04 from seed 2; shared pitch -0.46 st) + the spoken "Why do..." opening.
Loop: "...lets you steal his armor - seriously," -> "Why do RPG guards go completely blind...". Cut 0.13 s after "seriously".
0.0 s sting: crunchy snow crouch + stealth chime. Wind = Gaussian noise through a smooth 150-900 Hz band-pass (no raw white noise).
Baits: narrator "ninety decibels" vs HUD `NOISE: 98 dB`; the GUARD HANDBOOK poster (`RULE 1: IF THEY CROUCH, THEY DO NOT EXIST.`, clear 9.4-11.3 s);
the blue PS1 choice box (3 stacked rows, y 10.0-18.8 %); the jab at crouch-walking stealth players.

## 1. YouTube title (max 60 chars)
Why do RPG guards go blind when you crouch? 🥷
(46 characters incl. emoji)

## 2. YouTube description
You glow under the only torch, kick an iron pot and get stepped on - and the guard still blames the wind.
Crouching: the strongest spell in every RPG.
Original PS1-style 3D comedy short coded in Python.
#gaming #rpg #retrogaming #ps1 #shorts

## 3. YouTube pinned comment
Which game has the blindest guards you've ever snuck past? Name the game 👇

## 4. Instagram Reels & TikTok caption
Send this to your friend who crouch-walks through every single level 🥷
Arrow in his forehead: MUST BE THE WIND or TURN AROUND? 👇
#rpg #rpgmemes #retrogaming #ps1 #skyrim

## 5. Thumbnail concept note
Composed frame at 1.8 s: the knight crouched glowing under the torch with the [HIDDEN] icon, the guard leaning in 3 ft away (no arrow, no boxers);
"HE CANT / SEE ME?!" (white / yellow) in the middle band - icy blue + warm orange, unlike the crimson-blue boss arena of cheese_pause_dialogue.

## Rules-filter notes (21 Dec)
- 18.12 s is under CLAUDE.md s.1 (28-35 s) ON PURPOSE (the brief's test variable); qa_check WARN "duration" is expected.
- 0.8 s popup rule vs the brief's timing: the wind bubble (14.65-15.82 s) and the closing box could not overlap, so the box starts 16.62 s
  (1.5 s on screen, the brief asked 16.2 - end). Hook text 0-3.4 s, NOISE HUD 5.45-9.23 s.
- The [HIDDEN] eye icon and the guard's "?" are world billboards over the heads (not 2D popups), the GUARD HANDBOOK is a 3D poster.
- "MUST HAVE BEEN THE WIND." is a speech bubble beside the helmet (raised so it clears his face). The guard's "?" sits over the helmet.
- Own QA: 0 face / popup / near-plane issues. qa_check WARN "bottom 15 %" at 13-16 s = the white snow floor (no text there);
  WARN "frame 0 title text" = the hook is red/cyan (the checker counts yellow / white only).
