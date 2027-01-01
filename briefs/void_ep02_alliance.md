# THE UNRENDERED VOID, part 2: void_ep02_alliance - brief (Gemini, 1 Jan 2027, as sent by Enes)

Produce Episode 2 of the 10-part serialized 9:16 PS1-style 3D gaming comedy-adventure mini-series ("THE UNRENDERED VOID"): `void_ep02_alliance` (slug: `void_ep02_alliance`).

=== SERIES CONTINUITY & MODULAR ASSET LOCKS ===
Reuse the existing series modules from Part 1 (`assets/void_series/void_effect.py`, `assets/void_series/shopkeeper_barnaby.py`, `assets/void_series/lord_vex_damaged.py`) and preserve exact Part 1 visual continuity:
- **Knight's Sword:** Top third of Knight's steel blade MUST still be flat dull grey untextured wireframe from slashing the Void in Part 1.
- **Lord Vex:** Left pauldron & crimson cape edge still visibly corrupted into flat grey wireframe; cracked greatsword.
- Build 2 new reusable series modules:
  1. `assets/void_series/skeleton_archer_marrow.py`: Recurring Skeleton Archer **Marrow** (cracked iron guard helmet, tattered dark cape, wooden bow, and a back quiver clearly holding ONLY **3 visible arrows**—no infinite ammo anymore).
  2. `scenes/void_series/rainy_stone_tavern.py`: Moody rainy dark-slate stone tavern interior lit by two warm flickering wall torches, with heavy rain streaking outside a leaded glass window and a sturdy wooden round table in the center. (100% distinct palette from Part 1's sunlit golden-green village square.)

=== WINNING FORMULA & GLOBAL PRODUCTION LOCKS ===
- Resolution & FPS: 180x320 native PS1 low-poly render, upscaled 6x nearest-neighbor to 1080x1920, 24 fps.
- Duration & Ending: Dynamic `31.0s - 32.5s` (hard cap `34.0s`). Hard dramatic cliffhanger cut `0.15s` after the final spoken word, zero trailing silence.
- Progress Bar: DO NOT run `scripts/progress_bar.py` (NO bottom running knight overlay).
- ZERO EXTERNAL NARRATOR: 100% in-world 4-character dialogue with distinct US English voices and synced head/hand/weapon gestures:
  1. **KNIGHT (Blue-Caped 1 HP Hero):** Bright, cocky, defensive gamer energy.
  2. **LORD VEX (Exhausted Final Boss):** Deep, bruised, gravely baritone (slight stone-room reverb).
  3. **MARROW (Skeleton Archer):** Rattly, dry, deeply bitter underpaid-employee voice (crisp bone-click cadence).
  4. **BARNABY (Village Shopkeeper):** Fast, shrill, greedy merchant voice.
- `00:00.0` Framing Lock: NEVER open on a wide empty tavern. Frame `00:00.00` MUST be a tight medium-close action shot across the wooden table (Knight & Lord Vex locking weapons inches apart, filling >55% of vertical height) with instant movement and SFX at `00:00.00`.
- Audio Mix & Anti-Static Lock: Master cleanly at `-14 LUFS`, `-9 dB` music ducking, 48kHz AAC. Start opening speech at `+0.08s`; keep `>= 0.08s` breathing gaps at cuts. NEVER use unfiltered raw `np.random.randn` white noise for rain or torches — apply smooth 2nd-order Butterworth low-pass/band-pass filtering (`< 1600 Hz`) for warm, static-free rainy tavern ambience.
- Embedded 2D HUD & QA Locks:
  1. ZERO 2D HUD, badges, map overlays, or alerts may overlap ANY character's face, helmet visor, horns, skull, or eyes.
  2. Keep a tiny crisp retro `PART 2 / 10` badge strictly in the top-left safe corner (`y ≈ 7%-10%`) for `00:00.0 - 00:03.6`.
  3. Closing Blue PS1 Binary Choice Box MUST be **3 vertically stacked lines** (`Line 1` / `> Option A` / `  Option B`) with large legible pixel font (~1.7x size — NEVER squeezed onto one thin horizontal strip), strictly inside TOP `10%-24%` safe zone (NEVER bottom 15% UI zone).
  4. Separate consecutive 2D popups by at least `0.8s`; zero stray 1-frame HUD flashes; verify uppercase `I` renders as a solid crisp `I` (never hollow `0`); strip stray single quotes (`'`) from burned-in captions.
  5. **STRICT SPACING & CLIPPING LOCK:** Maintain generous X/Z spacing around the tavern table so Knight's sword, Vex's greatsword, and Marrow's drawn bow/arrow NEVER clip into any character's face, torso, or table geometry.

=== SCENE-BY-SCENE BREAKDOWN (~31.8s TOTAL) ===

[00:00.0 - 00:04.2] 01_HOOK_HOSTILE_TABLE (Instant Stand-Off — Works Standalone In Feed)
- Visuals: Frame 0.00s ALREADY IN MOTION! Tight medium-close shot across the torchlit wooden tavern table: Blue-Caped Knight slams his half-grey sword onto the wood pointing toward Lord Vex while Vex points his cracked greatsword right back—both leaning forward furiously (`*CLANG!*`). Rain streaks darkly outside the window behind them.
- 2D HUD (top 8%-22%, strictly clear of Knight's visor and Vex's horns):
  Small corner badge: `PART 2 / 10` (clean cyan/white)
  2-line hook title (`00:00.0 - 00:03.4`):
  `WORST ALLIANCE` (bright yellow)
  `IN RPG HISTORY.` (bright red with thick black outline)
- SFX: Filtered soft rain + sharp metallic sword-on-table *SLAM-CLANG!* at 00:00.00.
- KNIGHT (starts at 00:00.08, hostile & loud): "Team up with YOU?! You killed me forty times!"
- LORD VEX (00:02.1, furious baritone): "You paused my final phase to eat forty-eight wheels of cheese!"

[00:04.3 - 00:09.6] 02_MARROW_KICKS_THE_DOOR (3rd Enemy Joins — Comedy + Lore)
- Camera: Quick cut to the heavy wooden tavern door bursting open (`*BAM!*`) into the rainy night! **Skeleton Archer Marrow** marches in soaking wet, instantly drawing his wooden bow and aiming straight at **Lord Vex's** chest (clean clear line-of-sight, zero mesh clipping).
- Close-up beat (`00:06.8 - 00:08.0`): Marrow shakes his back quiver upside down slightly—clearly showing ONLY **3 wooden arrows** left.
- SFX: Heavy door kick *BAM!* + dry skeleton bone rattle + taut bowstring *CREAK*.
- MARROW (00:04.6, bitter & rattly): "Ten years guarding your tower for ZERO gold—and the Void just deleted my infinite arrows!"
- LORD VEX (00:08.2, squinting annoyed): "Wait... you're the guy who missed every single shot?"

[00:09.7 - 00:14.8] 03_BARNABY_MONETIZES_THE_APOCALYPSE (4th Enemy Joins)
- Camera: Pan across the table as **Shopkeeper Barnaby** shoves a glowing red health potion and a rolled parchment map onto the center of the table, pushing everyone's weapons aside.
- SFX: Glass potion clink + coin pouch jingle.
- BARNABY (00:09.9, fast & greedy): "Shut up, all of you! Nobody has a map except me—and healing potions are now FIVE HUNDRED GOLD!"
- KNIGHT (00:13.1, outraged): "Five hundred?! The world is literally ending!"
- BARNABY (00:14.0, deadpan): "Supply and demand!"

[00:14.9 - 00:21.4] 04_MIDBEAT_PARTY_ROSTER (Pause-and-Read Bait #1 + Micro-Error Bait #2)
- Camera: Medium wide-two-step shot showing all 4 miserable rivals glaring at each other around the table (well-spaced left-to-right: Knight, Barnaby, Marrow, Lord Vex — zero overlapping meshes).
- Crisp Blue PS1 Party Status Screen pops cleanly in the upper-right/center (`00:15.3 - 00:19.6`, strictly above their heads/clear of faces):
  `PARTY FORMED (RELUCTANTLY)`
  `HERO: 1 HP (BROKE)`
  `BOSS: 0 DUNGEONS`
  `ARCHER: 3 ARROWS LEFT`
  `MERCHANT: GREED LVL 99`
- SFX: Classic discordant PS1 "party joined" chime (slightly off-key for comedic dread) + rain rumble.
- MARROW (00:15.6, pointing a bony finger at Vex): "If I'm burning my last TWO arrows to save this world, you owe me back pay!"
  (INTENTIONAL MICRO-ERROR BAIT: Marrow yells "my last TWO arrows", while both his quiver and the crisp PS1 party screen clearly read `ARCHER: 3 ARROWS LEFT`!)
- KNIGHT (00:19.5, groaning): "Wait—if swords don't work on the Void, where are we even going?"

[00:21.5 - 00:26.4] 05_THE_FORBIDDEN_MAP (Serious Tone Shift)
- Camera: Tight overhead/angled cut onto the weathered parchment map unrolled on the wooden table under flickering torchlight. Half the map is already black wireframe (`ERASED`). Lord Vex's armored finger drags across the surviving green forest edge and stabs straight past a glowing crimson dotted boundary labeled **`INVISIBLE WALL`** into a pitch-black void labeled **`OUT OF BOUNDS`**.
- Audio Moment (`00:23.0`): Tavern rain fades slightly as a deep, eerie low-pass retro synth chord swells.
- LORD VEX (00:21.7, deadly serious): "The Void isn't coming from inside the kingdom. It's leaking from the edge of the map."

[00:26.5 - 00:31.8] 06_CLIFFHANGER_REVEAL (Series Hook + Stacked Choice Box Bait #3)
- Camera: Quick reaction cut across all three stunned faces (Knight's helmet tilting back, Marrow's jaw dropping literally off-hinge for a second, Barnaby hugging his coin sack), ending on a dramatic tight push-in on Lord Vex framed in the lower 65% of the screen (keeping top 25% completely clear above his horns!).
- 2D HUD (`00:28.6 - 00:31.8`, strictly TOP `10%-24%` safe zone, 3 vertically stacked lines, large crisp pixel font, ZERO overlap with Vex's horns/head):
  `BEYOND THE MAP EDGE:`
  `> CROSS THE INVISIBLE WALL (PT 3)`
  `  STAY AND GET DELETED`
- SFX: Heavy dramatic low bass thud at 00:27.4 + single crisp PS1 cursor blip at 00:28.7.
- LORD VEX (00:26.7, cold & resolute): "To stop it... we have to cross the Invisible Wall."
- KNIGHT (00:29.8, pure disbelief): "Wait—NOBODY can cross the Invisible Wall!"
- Hard dramatic cut `0.15s` after `"Wall"` (around `00:31.75`). Zero trailing silence.

Before finishing, extract quick verification PNGs at `t=0.4s`, `t=7.2s`, `t=16.5s`, `t=23.5s`, and `t=30.2s` to confirm tight 0:00 weapon stand-off framing, zero weapon/character clipping around the table, crisp `ARCHER: 3 ARROWS LEFT` party card legibility, clear `INVISIBLE WALL` map label, and clean 3-line stacked choice box above Lord Vex's horns. Export as `void_ep02_alliance_FINAL.mp4` and save metadata to `captions/void_ep02_alliance.md`.

---
Build notes, real times and plot gaps: `captions/void_ep02_alliance.md`.
