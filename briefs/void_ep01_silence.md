# THE UNRENDERED VOID, part 1: void_ep01_silence - brief (Gemini, 30 Dec 2026, as sent by Enes)


Produce Episode 1 of a 10-part serialized 9:16 PS1-style 3D gaming comedy-adventure mini-series ("THE UNRENDERED VOID"): `void_ep01_silence` (slug: `void_ep01_silence`).

=== SERIES ARCHITECTURE LOCK (MODULAR REUSE FOR PARTS 1-10) ===
Because this is Part 1 of a 10-episode arc, build clean reusable series modules under `scenes/void_series/` and `assets/void_series/`:
- `assets/void_series/void_effect.py`: Signature "Unrendered Void" visual style — pitch-black creeping abyss with sharp glowing dim-green/white PS1 wireframe grid lines; any prop or limb touched by it turns into flat untextured dull grey low-poly geometry.
- `assets/void_series/shopkeeper_barnaby.py`: Recurring Village Shopkeeper Barnaby (brown apron, round glasses, stressed greedy merchant energy).
- `assets/void_series/lord_vex_damaged.py`: Recurring Exhausted Final Boss Lord Vex (battered armor, cracked greatsword, left pauldron & cape edge visibly corrupted into flat grey untextured wireframe).
- `scenes/void_series/village_square_corrupted.py`: Bright sunlit golden-green medieval village square whose right side is actively being swallowed by the pitch-black wireframe Void.

=== WINNING FORMULA & GLOBAL PRODUCTION LOCKS ===
- Resolution & FPS: 180x320 native PS1 low-poly render, upscaled 6x nearest-neighbor to 1080x1920, 24 fps.
- Duration & Ending: Dynamic `31.0s - 32.5s` (hard cap `34.0s`). Hard dramatic cliffhanger cut `0.15s` after the final spoken word (`"talk"`), zero trailing silence.
- Progress Bar: DO NOT run `scripts/progress_bar.py` (NO bottom running knight overlay).
- ZERO EXTERNAL NARRATOR: 100% in-world character dialogue with distinct US English voices and synced head/hand gestures:
  1. **BARNABY (Shopkeeper):** Fast, greedy, shrill, perpetually annoyed merchant voice.
  2. **KNIGHT (Blue-Caped 1 HP Hero):** Bright, cocky, slightly reckless hero voice.
  3. **LORD VEX (Exhausted Final Boss):** Deep, bruised, gravely baritone with subtle low reverb — genuinely shaken for the first time ever.
- `00:00.0` Framing Lock: NEVER open on a wide empty shot. Frame `00:00.00` MUST be a tight medium-close action shot filling >55% of vertical height with immediate motion and punchy SFX at `00:00.00`.
- Audio Mix & Anti-Static Lock: Master cleanly at `-14 LUFS`, `-9 dB` music ducking, 48kHz AAC. Start opening speech at `+0.08s`; maintain `>= 0.08s` breathing gaps at tight cuts. NEVER use unfiltered raw `np.random.randn` white noise or digital hiss for the Void hum — use smooth low-pass Butterworth filtered sub-bass drone (`< 400 Hz`) and clean retro synth chimes.
- Palette Diversity: Sunlit Golden-Green Medieval Village Square violently bisected by Pitch-Black Neon-Wireframe Void — 100% distinct from `npc_house_robbery`'s cold pale-blue stone cottage interior.
- Embedded 2D HUD & QA Locks:
  1. ZERO 2D HUD, series badges, alert signs, or dialogue boxes may overlap ANY character's face, helmet visor, horns, or eyes.
  2. Keep a tiny crisp retro `PART 1 / 10` badge strictly in the top-left safe corner (`y ≈ 7%-10%`) for `00:00.0 - 00:03.6` (clear of faces/titles).
  3. Closing Blue PS1 Binary Choice Box MUST be **3 vertically stacked lines** (`Line 1` / `> Option A` / `  Option B`) with large legible pixel font (~1.7x size — NEVER squeezed onto one thin horizontal strip), strictly inside TOP `10%-24%` safe zone (NEVER bottom 15% UI zone).
  4. Separate consecutive 2D popups by at least `0.8s`; zero stray 1-frame HUD flashes; strip any stray single-quote punctuation (`'`) from burned-in captions; verify zero mesh clipping or near-plane clipping across all sword swings and character spacing.

=== SCENE-BY-SCENE BREAKDOWN (~31.8s TOTAL) ===

[00:00.0 - 00:03.8] 01_HOOK_THE_ERASURE (Instant Spectacle + Existing Grudge)
- Visuals: Frame 0.00s ALREADY IN MOTION! Tight medium-close shot in the sunlit green village square: Shopkeeper Barnaby waves a wooden broom angrily at Blue-Caped Knight outside his colorful wooden potion stall—while literally 2 feet behind Barnaby, a towering wall of pitch-black glowing wireframe Void surges forward, instantly turning the right half of Barnaby's stall and glowing red potions into dead flat grey untextured blocks!
- 2D HUD (top 8%-22%, clear of both heads):
  Small corner badge: `PART 1 / 10` (clean cyan/white)
  2-line shock title (`00:00.0 - 00:03.2`):
  `THE WORLD IS` (bright yellow)
  `DELETING ITSELF.` (bright red with thick black pixel outline)
- SFX: Cheerful retro town lute chord abruptly glitches & warps down + deep filtered sub-bass Void surge at 00:00.00.
- BARNABY (starts at 00:00.08, furious -> mid-sentence horror as he spins around): "Hey! Get away from my pots, you—WAIT, MY STALL?!"

[00:03.9 - 00:08.8] 02_THE_SILENCE_WAVE (Eerie World Rule Demonstration)
- Camera: Quick whip-pan to a nearby pixel Villager running in panic across the cobblestones. A tendril of black wireframe Void brushes his shoulder -> INSTANTLY his clothes turn flat untextured grey, he freezes mid-stride like a mannequin, his mouth opens silently, and a crisp empty PS1 speech box `[ . . . ]` pops cleanly above his head.
- Audio Design Moment: The exact millisecond the Villager turns grey (`00:04.7`), cut ALL background town music dead silent for `0.6s`, leaving only a chilling soft low-pass sub-hum!
- BARNABY (00:05.1, genuinely horrified & selfish): "He lost his textures! And his voice! Untextured customers can't buy potions!"

[00:08.9 - 00:14.2] 03_NO_HITBOX (Knight Attacks The Void — Mute-Readable Comedy + Dread)
- Camera: Medium-close action shot. Blue-Caped Knight steps forward cockily, draws his gleaming steel sword, and delivers a heroic full-power slash straight into the black wireframe wall (`*SWOOSH!*`). Zero resistance—his blade passes straight through empty black air!
- Crisp 2D System Popup (`00:10.4 - 00:13.8`, upper-right cleanly off Knight's helmet):
  `TARGET: NULL`
  `DAMAGE: 0 (NO HITBOX)`
- Visual Beat (`00:12.6`): Knight pulls his sword back and stares in shock—the top third of his steel blade has turned flat dull grey wireframe!
- SFX: Heroic sword swing whoosh -> hollow dead-air silence -> sharp retro PS1 system error buzz.
- KNIGHT (00:09.1, heroic bravado -> sudden panic): "Stand back! I'll slay this dark—wait, why is there no health bar?!"

[00:14.3 - 00:19.4] 04_MIDBEAT_CORRUPTION_BOARD (Pause-and-Read Bait #1 + Micro-Error Bait #2)
- Camera: Medium shot as Knight and trembling Barnaby back up past the village wooden notice board while the black wireframe crawls over its right wooden post.
- Crisp High-Contrast Village Board (unobstructed `00:14.6 - 00:16.5`, upper-right/center, strictly clear of both faces):
  `ROYAL SYSTEM ALERT`
  `CHUNKS ERASED: 14 / 32`
  `TEXTURE MEMORY: 2%`
  `STATUS: DISC 1 CORRUPTING`
- SFX: Creeping low sub-bass pulse + hurried retreating footsteps on stone.
- BARNABY (00:14.7, panicking): "Thirteen villages gone already! Even the dungeon road is completely blank!"
  (INTENTIONAL MICRO-ERROR BAIT + SERIES FORESHADOWING: Barnaby says "Thirteen villages", while the crisp board reads `CHUNKS ERASED: 14 / 32` and hides the `STATUS: DISC 1 CORRUPTING` clue!)

[00:19.5 - 00:25.2] 05_THE_IMPOSSIBLE_ARRIVAL (Heavy Tension Build)
- Visuals: Deep rhythmic armored footsteps shake the camera (`*THOOM... THOOM...*`). Two glowing crimson eyes pierce through the pitch-black wireframe fog. Out stumbles **Exhausted Final Boss (Lord Vex)**—his massive crimson cape half-erased into flat grey wireframe, one pauldron untextured, dragging his cracked greatsword behind him.
- Knight snaps into a defensive crouch raising his half-grey sword (ensure generous clearance between characters so zero mesh/sword clipping occurs); Barnaby dives behind Knight's cape.
- SFX: Heavy booming armored footsteps + tense retro boss-sting chord that cuts off awkwardly mid-note.
- KNIGHT (00:21.6, hostile & tense): "Lord Vex?! You did this?! I'm at one HP, let's go!"

[00:25.3 - 00:31.8] 06_CLIFFHANGER_TRUCE (Series Hook + Stacked Choice Box Bait #3)
- Camera: Slow dramatic push-in on battered Lord Vex (framed in the lower 65% of screen so top safe zone stays completely clear above his horns!). Vex doesn't raise his weapon—he drives his cracked greatsword heavily into the cobblestones, stares dead into Knight's visor, and jerks one trembling gauntleted thumb back toward the endless pitch-black wireframe abyss behind him.
- 2D HUD (`00:28.5 - 00:31.8`, strictly TOP `10%-24%` safe zone, 3 vertically stacked lines, large crisp pixel font, ZERO overlap with Vex's horns/head):
  `THE FINAL BOSS WANTS A TRUCE:`
  `> HEAR HIM OUT (PART 2)`
  `  FIGHT HIM AT 1 HP`
- SFX: Heavy sword plant *THUD!* -> dead-quiet eerie Void low hum -> single crisp PS1 cursor blip at `00:28.6`.
- LORD VEX (00:25.5, deep, bruised, deadly serious): "It just erased my entire dungeon—and my boss music. Drop your sword, idiot... we need to talk."
- Hard dramatic cut `0.15s` after `"talk"` (around `00:31.75`). Zero trailing silence.

Before finishing, extract quick verification PNGs at `t=0.4s`, `t=15.4s`, `t=23.0s`, and `t=30.0s` to confirm tight 0:00 framing, crisp notice board legibility, zero character/sword clipping, and clean stacked 3-line choice box clearance above Lord Vex's horns. Export as `void_ep01_silence_FINAL.mp4` and save metadata to `captions/void_ep01_silence.md`.
