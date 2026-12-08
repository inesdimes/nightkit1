# Boss Heal - "Why do final bosses let you heal mid-fight?" (Enes's spec, 7 Dec 2026)

Build: `examples/boss_heal.py` (reuses `examples/final_boss.py` arena / boss / knight + the boss cape from `examples/skip_speech_v2_31s.py`).
Voice: `tools/tts/bh2.py` (Enes asked for `tools/tts/bh.py`, but that file is the voice of the posted Boss Waits short - kept untouched).
Narrator only (Enes clone, same pipeline as Skip Speech v2). Characters do not speak.

## Technical locks
- Length 30.5-32.0 s, 9:16 1080x1920, 24 fps, PS1 180x320 x6 upscale.
- Voice starts at 0.10 s; tight gaps between sentences, but at least 0.08 s of clean gap so no first syllable is swallowed.
- Tone: dry meta comedy. No sad music, no drama.

## Beats (Enes's timings; built timings follow the voice, within ~0.4 s)
| # | time | picture | voice |
|---|---|---|---|
| 1 HOOK | 0.0-2.5 | moving at frame 0: the boss is bringing his giant sword down, the knight raises a hand "STOP" and pulls a bright red potion; the sword freezes in mid-air. HUD (top safe area): BOSS HP: 980/1000, HERO HP: 3/100 (red, blinking) | "Why do final bosses let you heal mid-fight?" |
| 2 SETUP | 2.5-9.2 | the knight chugs potion after potion (GLUG + green "+20 HP" per bottle), then swallows a whole yellow wheel of cheese in one bite; the camera pulls back: the boss still waits, sword frozen in the air | "Three HP. You chug twelve potions right in his face. Eat an entire wheel of cheese. He doesn't swing once." |
| 3 FAKE THEORY | 9.2-12.5 | dramatic low-angle push on the boss, red eyes glow (no 2D text on his face) | "Players think it's honor. Ancient warrior code." |
| 4 PAYOFF | 12.5-18.5 | the camera whips to the boss's side / back: he leans on the giant sword like a cane, holds his lower back, bends backwards. 2D "CRACK!" + crunch SFX. Stat card on the upper wall above his head: ARMOR: 420 LBS / AGE: 64 / BACK: CRITICAL | "No. That armor weighs four hundred pounds. His lower back is screaming." |
| 5 SECOND HIT | 18.5-25.5 | the knight rummages in his bag far away; the boss secretly pulls a tiny white PAIN RELIEF bottle from behind his cape, downs it, knees wobble | "The second you heal, he's stretching behind his cape. Popping painkillers. Begging his knees to hold." |
| 6 RECOVER | 25.5-29.2 | the knight is at HP: 100/100 and draws his sword; the boss hides the bottle and snaps back into the scary pose in one move | "He's not polite. He just needs five seconds to breathe." |
| 7 LOOP | 29.2-31.5 | back to the frame-0 shot: the sword in the air, the knight pulls out a SECOND wheel of cheese. Hard loop cut (dead silence at the end <= 0.2 s). On-screen question for the last 2 s, top 18-22 %: "Which boss waited for your 12 potions?" | "Just stop and ask yourself..." (v2, 8 Dec; v1 was "So next time you drink a potion...") |

## QA (before the render)
1. No 2D text (stat card, HUD, closing question) on the boss's face / eyes.
2. The closing question sits in the top 18-22 % (clear of the Shorts bottom UI).
3. No near-plane clipping in close and over-the-shoulder shots (helmet / horns): check the camera distance.
4. The standard clipping / teleport QA.

## Rules filter (Claude, 7 Dec)
- The title question = the first spoken line, word for word, no spoiler in it (the back-pain reveal waits until 12.5 s): OK.
- One visual gag that reads on mute: the giant boss leaning on his sword like a cane, holding his back, CRACK: OK.
- The last line runs into the first ("So next time you drink a potion... / Why do final bosses let you heal mid-fight?"): OK.
- v2 (8 Dec, Enes): last line -> "Just stop and ask yourself..." so it reads as one sentence with line 1 on the loop; the like toast +0.8 s (after the PAIN RELIEF tag).
- The comment question is on screen in the last 2 s (Enes asked for it here; the 30 Nov "question only in the pinned comment" rule is overridden for this video).
- Built: one take (the camera glides / whips between beats, no hard cuts except the loop), "+20 HP" per potion with the HERO HP bar filling to 100/100 and staying there (extra potions = wasted).
