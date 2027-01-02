# THE UNRENDERED VOID, part 3: void_ep03_gatekeeper - brief (Gemini, 2 Jan 2027, as sent by Enes)

Produce Episode 3 of the 10-part serialized 9:16 PS1-style 3D gaming comedy-adventure mini-series ("THE UNRENDERED VOID"): `void_ep03_gatekeeper` (slug: `void_ep03_gatekeeper`).

=== SERIES CONTINUITY & NEW MODULES ===
Reuse from `assets/void_series/`: `void_effect.py`, `shopkeeper_barnaby.py`, `lord_vex_damaged.py`, `skeleton_archer_marrow.py`, plus recurring **Goblin Bob** (orange high-vis vest, clipboard, coffee mug).
- Continuity Locks: Knight's steel sword tip is STILL flat grey wireframe; Lord Vex's left pauldron/cape edge is STILL flat grey wireframe; Marrow's quiver clearly holds **3 arrows**.
- Build new scene: `scenes/void_series/invisible_wall_border.py` — Misty emerald-green ancient pine forest edge abruptly cut off by a towering translucent shimmering crimson/magenta hexagonal **INVISIBLE WALL** barrier, a red-and-white striped wooden guard booth (`MAP EDGE SECURITY`), and **4 glowing stone pressure plates** laid in a row on the mossy ground. (100% distinct palette from Part 2's dark-slate rainy tavern.)

=== GLOBAL TECHNICAL & QA LOCKS ===
- Resolution & FPS: `180x320` native PS1 low-poly render, upscaled `6x` nearest-neighbor to `1080x1920`, `24 fps`.
- Duration & Ending: Dynamic `31.0s - 32.5s` (hard cap `34.0s`). Hard dramatic cliffhanger cut `0.15s` after final spoken word, zero trailing silence.
- Progress Bar: DO NOT run `scripts/progress_bar.py`.
- ZERO EXTERNAL NARRATOR: 100% in-world dialogue (distinct US English voices: **Knight** bright/cocky, **Goblin Bob** raspy deadpan bureaucrat, **Lord Vex** deep baritone, **Marrow** dry/rattly, **Barnaby** shrill/greedy).
- `00:00.0` Framing Lock: Tight medium-close action shot (>55% vertical height), instant motion & SFX at `00:00.00`, speech starts at `+0.08s`, `>= 0.08s` cut breathing gaps.
- Audio Mix: `-14 LUFS`, `-9 dB` music ducking, 48kHz AAC. Smooth Butterworth low-pass/band-pass filtered forest wind & barrier hum (ZERO unfiltered `np.random.randn` static).
- 2D HUD & QA Locks: Top-left `PART 3 / 10` badge (`y ≈ 7%-10%`, `00:00.0 - 00:03.6`); ZERO overlap on ANY face/visor/horns/skull; separate consecutive 2D popups by `>= 0.8s`; solid uppercase `I` (never `0`); strip stray `'` in subtitles; closing Blue PS1 3-line vertically stacked choice box strictly in TOP `10%-24%` safe zone (~1.7x legible font); generous character/weapon spacing for zero mesh clipping.

=== SCENE-BY-SCENE BREAKDOWN (~32.0s TOTAL) ===

[00:00.0 - 00:04.2] 01_HOOK_WALL_FACEPLANT (Instant Physical Action)
- Visuals: Frame 0.00s ALREADY IN MOTION! Tight medium-close shot: Blue-Caped Knight sprints heroically straight into the shimmering invisible crimson barrier (`*BONK-BZZZT!*`), flattening comically against thin air with bright red hex ripples exploding outward, bouncing backward onto the mossy grass.
- 2D HUD (top 8%-22%, clear of Knight's helmet):
  Small corner badge: `PART 3 / 10`
  2-line hook title (`00:00.0 - 00:03.4`):
  `NOBODY CROSSES` (bright yellow)
  `THE INVISIBLE WALL.` (bright red with black outline)
- SFX: Loud retro forcefield *BZZZT-BONK!* + clanking armor tumble at 00:00.00.
- KNIGHT (00:00.08, groaning on the ground): "Ow! Who puts an invisible wall in the middle of a forest?!"

[00:04.3 - 00:09.6] 02_GOBLIN_BOB_SECURITY (Bureaucracy Twist)
- Camera: Whip-pan to a tiny striped wooden booth right beside the barrier. **Goblin Bob** leans out sipping his coffee mug, tapping a bright yellow clipboard. Behind Knight, Lord Vex, Marrow, and Barnaby step out of the emerald mist.
- SFX: Casual coffee slurp + clipboard tap.
- GOBLIN BOB (00:04.5, deadpan): "Map Edge Security. You're trying to go out of bounds, buddy. Nobody crosses without all four trust plates lit."
- LORD VEX (00:08.0, growling): "Move aside, goblin, before I—"
- GOBLIN BOB (00:09.0, pointing behind them): "Check behind you."

[00:09.7 - 00:14.2] 03_VOID_CLOSING_IN
- Camera: Quick reverse shot: behind the emerald pines, the massive pitch-black wireframe Void wave is swallowing trees and turning them flat dull grey only yards away!
- SFX: Deep filtered sub-bass Void surge + creaking pine trees turning silent.
- MARROW (00:10.0, rattling nervously): "Great! Let's step on the glowing rocks before my ribs get deleted!"

[00:14.3 - 00:21.2] 04_MIDBEAT_TRUST_PLATES (Pause-and-Read Bait #1 + Micro-Error Bait #2)
- Camera: Medium shot of all 4 rivals reluctantly stepping onto the **4 glowing floor plates** (well-spaced left-to-right: Knight, Barnaby, Marrow, Vex). As each steps on, their plate glows emerald green (`1/4` -> `2/4` -> `3/4` -> `4/4`).
- Crisp Wooden Booth Sign (upper-right, unobstructed `00:14.8 - 00:18.6`, clear of all heads):
  `MAP EDGE CHECKPOINT`
  `TRUST PLATES: 4 / 4`
  `SURVIVAL RATE: 0.0%`
  `SHIFT ENDS IN: 12 MIN`
  `NO REFUNDS`
- Visual Gag (`00:17.2 - 00:19.4`): While everyone stares forward at the opening barrier, Barnaby sneakily reaches over on his plate and pickpockets a shiny gold coin pouch straight off Knight's belt (`+15 GOLD` tiny sparkle)!
- SFX: 4 rising PS1 chime tones + subtle sneaky coin clink.
- GOBLIN BOB (00:15.2, reading clipboard dryly): "Alright, all THREE plates active—honestly shocked you idiots trusted each other. Door's open."
  (INTENTIONAL MICRO-ERROR BAIT: Bob says "all THREE plates active", while **4** characters are clearly standing on `TRUST PLATES: 4 / 4`!)

[00:21.3 - 00:26.5] 05_BARRIER_DROPS_TO_ABYSS (Awe & Dread)
- Visuals: The shimmering crimson hex wall dissolves with a heavy mechanical *POWER-DOWN*. Beyond the green forest edge is NO ground at all—just an endless deep cosmic violet void with broken low-poly stone bridges floating in mid-air under a giant rotating wireframe grid sky!
- Goblin Bob casually pulls down his booth shutter (`CLOSED`).
- SFX: Deep sci-fi power-down + eerie hollow wind beyond the edge.
- GOBLIN BOB (00:22.0, waving lazily): "Good luck out of bounds. My shift ends in twelve minutes."
- KNIGHT (00:24.8, patting his empty belt in shock): "Wait—where's my gold pouch?!"

[00:26.6 - 00:32.0] 06_CLIFFHANGER_JUMP (Stacked Choice Box Bait #3)
- Camera: Push-in on the 4 rivals lined up on the crumbling forest cliff edge as the black Void surges right up to their boots (frame characters in lower 65% so top 25% stays crystal clear!). Barnaby grins guiltily hugging the stolen pouch; Lord Vex leaps first onto the nearest floating stone island!
- 2D HUD (`00:28.8 - 00:32.0`, strictly TOP `10%-24%` safe zone, 3 vertically stacked lines, large crisp pixel font, ZERO face overlap):
  `OUT OF BOUNDS UNLOCKED:`
  `> JUMP INTO THE VOID (PART 4)`
  `  SEARCH BARNABY'S POCKETS`
- SFX: Dramatic heavy Void roar behind them + retro PS1 cursor blip at `00:28.9`.
- LORD VEX (00:27.0, leaping off the edge): "Argue later! JUMP!"
- MARROW (00:29.8, mid-leap): "I don't even have fall damage resistance!"
- Hard cut `0.15s` after `"resistance"` (around `00:31.95`). Zero trailing silence.

Extract verification PNGs at `t=0.4s`, `t=16.5s`, `t=24.0s`, and `t=30.2s`. Export as `void_ep03_gatekeeper_FINAL.mp4` and save metadata to `captions/void_ep03_gatekeeper.md`.
