# Review log - waterfall_chests

Every score >= 8 before the final render; at most 3 rounds, then the decision goes to Enes.

## Round 1 - 2026-12-03 - why_do_games_hide_loot_behind_waterfalls_v1.mp4

- duration 33.38 s, 801 frames, 6 cuts at 5.54, 9.58, 15.50, 19.21, 23.46, 28.42
- opening motion (first 1 s): 3.48
- still stretches (>= 2 s): none
- quiet stretches (>= 1.5 s without voice-level sound): none
- longest gap between voice-level sounds: 1.2 s
- sheet: out\qa\waterfall_chests\critique_r1.png

| criterion | score 1-10 | worst problem |
|---|---|---|
| readability (faces, eyes, props) | 8 | the dud chest's nailed patch is small in the wide climb shot (reads in the 30-degree follow) |
| motivation + timing | 8 | the fisherman's baby-chest gag is tiny in the background (flavour only) |
| framing | 8 | cave walk-in: the knight is seen from behind for ~2 s before the reveal opens |
| limbs + contacts | 8 | the held chest touches his forearms (grip); the swipe at 8.6 is a fast 4-frame arm move |
| text | 9 | - |
| cuts | 8 | 5.54 is a soft cut (same axis, closer) |
| sound vs picture | - | Claude cannot listen; Enes judges (measured: -13.7 LUFS, -1.9 dBTP, no silent half-second) |
| pacing | 8 | longest gap between voice-level sounds 1.2 s |

Top 3 fixes this round (done before the master, from TEST stills + overlap checks + body_qa):
1. school chests never leap through the knight (path-vs-knight test), never right next to the lens; splashes skipped near the lens
2. cave: knight starts deeper so the trailing camera stays inside the curtain; cave lights x0.62 (steel knight blew out to white)
3. the caught chest leaves over his right shoulder (it flew through his head), hands blend off it over 0.5 s

