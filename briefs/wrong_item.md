# Why do heroes equip the wrong item? — full brief (Claude, 29 Nov 2026, rules v28 Nov)

Status: BUILT 29 Nov (Enes: "sen render'ı al, en son tekrar bakarız"). Script `examples/wrong_item.py`, voice `tools/tts/wi.py`.

## Enes's notes (29 Nov, locked)
1. LOOP like Tutorial Jump: the last frame IS frame 0. -> the cursor races past SWORD, wraps to BREAD, the fresh loaf pops into his
   hand, both blend into the frame-0 poses and the camera glides back to frame 0's start (checked on stills: 0.00 vs DUR-1 frame).
   The fish ending is gone (it could not loop). New line 07 "The menu is alphabetical. Bread comes first." answers the title.
   Last line "Feed him, or fight him?" (pinned comment: Feed or fight?).
2. "always" dropped from the title: it was a comic exaggeration, not a real rule.
3. Subtitles at 64 % of the height (look.Subtitles sub_y), clear of the IG / YT channel-name strip at the bottom.
Seed idea by Enes (29 Nov): absurd comedy, a FAIL, one silly situation, 15-20 s. Option B of the pitch (equip the wrong item -> bread).
Tone: ABSURD COMEDY. Final ~18 s (x1.2 post). Spoken words: 35 (budget for 15-20 s: 35-45).
Build: nightkit HD, ONE place, 2 characters, cloned EN voice (all lines male, Enes), TR = Enes's own takes.

## Rule clash (told to Enes)
Section 3 of the rules says 30-40 s and "no 5-20 s gag clips" (Enes, 28 Nov). Enes asked for 15-20 s this time, so length wins.
To keep it from dying like the short loop gags: it is a mini-STORY, not a one-joke loop: new beat every 3-4 s, one head fake,
a twist (the boss eats the bread = heals himself), a wordless beat, and the title is the proven "Why do <game rule>?" mould
(inventory, like "99 swords", 58.9 % stayed). If it flops (<40 % stayed on YT at 48 h), 15-20 s is the reason, not the idea.

## Cover (first 1.5-2 s)
WHY DO HEROES / EQUIP THE / WRONG ITEM?   ·   TR: KAHRAMANLAR NEDEN / YANLIŞ EŞYAYI / KUŞANIR?

## Rule of the story
Heroes equip the wrong item because the equip menu is alphabetical and the boss countdown never waits: BREAD comes before SWORD.
Logic check:
- S1 the boss fight already started, the hero holds BREAD where the sword should be -> he is panicking, he blames the menu.
- S2 therefore he swings it anyway -> "CRIT! 1" and the bread loses a chunk (it works a little: that is the absurd part).
- S3 but the boss never attacks: his stomach growls (planted at 0.5 s) and he stares at the bread.
- S4 therefore the hero holds it out, the boss eats it -> boss HP overflows, the hero just healed the boss.
- S5 but the hero learned nothing: he opens the menu again and equips the next wrong item (a fish). Loop.

## Stakes + urgency
- Root for: the knight (one heart on the HUD from 3 s). Can lose: his last heart.
- Urgency: the boss has already raised the hammer in frame 1 and the fight bar says FIGHT!

## Cast (2 characters, 1 place)
- HERO: the nightkit HD knight, open helmet, eyes visible, big in frame 1. Panicky, proud, a bad liar.
- THE BOSS: reuse the final_boss boss (nightkit HD), 2.5x the hero, huge hammer, a round belly under the armour plate.
  Polite, slow, a bit sad about his stomach. No mouth contact with hands (see clipping watch).
- PROPS (new, hand-sized): BREAD (a long golden loaf, soft crumb ends, readable at a glance), FISH (silver, with a stare), a
  CHEESE wheel only on the menu list.
- Place: the boss arena (reuse final_boss arena): cold blue hall, two lit braziers, floor pool of warm light.

## Shot table (FINAL seconds)
| time | camera | what happens + FX | line | game text |
|---|---|---|---|---|
| S1 0.0-3.0 | medium, low angle, slow push-in | FRAME 1: the hero big in the left foreground, his right arm raised, a LOAF OF BREAD where the sword should be, eyes on it, mouth open in horror. The boss towers centre-right, hammer already raised. At 0.5 s the boss's belly GROWLS (plant): he glances down, embarrassed. Cover title in the clear top-right area. | N: Why do heroes always equip the wrong item? · HERO: That's not my sword! | FIGHT! (one text only) |
| S2 3.0-6.5 | over the hero's shoulder, slow orbit | The boss lowers the hammer and leans in, squinting at the bread. HEAD FAKE: we expect the smash. The hero stammers, then swings the bread with a loud war cry: a wet THWACK on the boss's knee. Crumbs fly. | BOSS: Is that... bread? · HERO: It's my sword. Very sharp bread. | CRIT! 1 (pops, then HP bar: 99%) |
| S3 6.5-9.0 | close-up on the boss's face, then cut to the bread, slow push-in | The boss freezes. His belly growls long and loud. A crumb falls off the loaf. WORDLESS BEAT (1.5 s, 7.0-8.5): the hero's eyes go from the belly to the bread to the boss; the boss's eyes do the same. Music drops to a hum. | BOSS: Is it fresh? | |
| S4 9.0-12.5 | medium side two-shot, static | The hero, slowly, holds the bread out at arm's length. The boss takes it between two fingers and tosses it up; it lands in his mouth with a CHOMP (his hands never touch his face). Sparkles, a happy rumble. The boss bar floods green and OVERFLOWS the top of the frame. | BOSS: Thanks. Healing item. | BOSS HP 9999/9999 |
| S4 12.5-14.0 | close-up on the hero, eye level, quick push-in | The hero looks at his own empty hand, then at the boss bar, then at us. Tiny shiver of the plume. | HERO: Oh no. | |
| S5 14.0-18.0 | = FRAME 1 framing (medium, low angle, slow push-in) | The hero snaps open the equip menu with a flash, scrolls fast, presses X: a SILVER FISH appears in his hand. The boss's belly growls again, he lifts the hammer, the hero braces: back to 0.0. | N: Next wrong item: fish or cheese? | |

- Planted detail: the boss's growl at 0.5 s -> the stare at the bread (6.5 s) -> he eats it (10.5 s).
- Wordless beat: 7.0-8.5, both look from belly to bread.
- Head fake: 3.0-4.5, the boss leans in as if to smash; he only inspects the bread.
- Loop: the last frame = frame 1 (same framing, hero raised right arm, boss hammer raised, belly growl). Only the item changes
  (fish -> bread on the flash cut), so the video starts over as another wrong equip.
- Re-hooks: 0.5 growl, 3.0 "Is that bread?", 4.5 the THWACK, 6.5 the long growl, 9.0 the boss takes it, 10.5 chomp + bar overflow,
  12.5 "Oh no", 14.0 the fish + question.

## Lines (EN = Enes's cloned voice; TR = Enes records)
| # | speaker | EN | TR | read |
|---|---|---|---|---|
| 00 | N | Why do heroes always equip the wrong item? | Kahramanlar neden hep yanlış eşyayı kuşanır? | hook, clear |
| 01 | HERO | That's not my sword! | Bu benim kılıcım değil! | panicked whisper-shout |
| 02 | BOSS | Is that... bread? | Bu... ekmek mi? | deep, slow, puzzled |
| 03 | HERO | It's my sword. Very sharp bread. | Kılıcım bu. Çok keskin ekmek. | a bad liar, too proud |
| 04 | BOSS | Is it fresh? | Taze mi? | quiet, hungry |
| 05 | BOSS | Thanks. Healing item. | Sağ ol. İyileştirici eşya. | warm, grateful |
| 06 | HERO | Oh no. | Eyvah. | small, flat |
| 07 | N | Next wrong item: fish or cheese? | Sıradaki yanlış eşya: balık mı peynir mi? | direct to the viewer |

Total 35 words. Voice treatment: BOSS = pitched down + a light stone reverb. HERO = Enes's own register, a notch higher.

## Sound + FX
- Bed: hall drone, brazier crackle, a slow drum that STOPS at 7.0 (wordless beat), a happy marching tune at 10.5.
- Growl = a real stomach rumble, low and long (0.5 s short, 6.5 s long, 14.0 s short). THWACK = a wet bread slap + crumbs tinkling.
- Chomp = one big crunch + a satisfied "mmm". Boss HP overflow = rising chime ding-ding-ding + a green flash.
- Menu flash at 14.0: a quick "pi-pi-pi" scroll + the equip click.
- Visual FX: crumb particles, a green bar overflow, soft green sparkles around the boss, the flash equip (white bloom 0.2 s).
- Like toast (cta.py) at ~65 % = ~11.7 s; ask Enes 0.5 s or 1.5 s.

## Clipping watch (Enes spots these)
- The boss eating: the bread flies to his mouth, his hands stay away from his face (no hand-to-face contact).
- The hero's grip on the bread: fingers wrap the loaf's middle, the loaf points forward and does not sink into the palm.
- The boss's fingers taking the bread: pinch at the very end of the loaf, no intersection.
- The hammer vs the boss's body and the floor: no sinking, a clear lower arc at 3.0 s.
- The belly under the plate: the growl is a small plate shake + a sound, not a mesh squash.
- Joint-jump + intersection checks per frame (tools/qa).

## Captions / comment
Pinned comment (A/B): **Fish or cheese?** · TR: **Balık mı peynir mi?**

## Self-check
[x] proven mould: "Why do <inventory rule>?" (like 99 swords) + a comic twist; logic holds in every scene
[x] frame 1 big + moving (the panic) + bright; ONE game text (FIGHT!) besides the cover
[x] stakes (one heart) + urgency (the hammer already raised) in 3 s; re-hooks every 2-3 s; head fake at 3.0
[x] every beat BUT/THEREFORE (swings it -> but the boss does not attack -> therefore he eats it -> but he learns nothing); every gap closed (the growl pays off)
[~] ~18 s, 35 words: the user's choice, overrides "30-40 s"; risk written above
[x] planted growl, wordless beat 7.0-8.5, loop to frame 1
[x] ending + pinned comment = a choice question (fish or cheese?)
