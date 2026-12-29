# INN SLEEP CURE - brief (Gemini, 29 Dec 2026, as sent by Enes)

Produce a brand-new 9:16 PS1-style 3D gaming comedy Short (~29.8s - 30.2s): `inn_sleep_cure` (slug: `inn_sleep_cure`).

=== WINNING FORMULA & GLOBAL PRODUCTION LOCKS ===
- Resolution & FPS: 180x320 native PS1 low-poly render, upscaled 6x nearest-neighbor to 1080x1920, 24 fps.
- Duration & Loop: Dynamic 29.8s - 30.2s (hard cap 31.5s). Hard loop cut `0.13s` after the final spoken word (zero trailing silence), bridging seamlessly straight into `00:00.00`.
- Progress Bar: DO NOT run `scripts/progress_bar.py` (NO bottom running knight overlay).
- ZERO EXTERNAL NARRATOR: 100% in-world 2-character dialogue skit between **Blue-Caped Knight** (bright, drowsy, shameless gamer energy) and **Goblin Bob** (raspy, exhausted innkeeper/night-shift medic). Sync clear low-poly head/hand/body motion to every spoken line.
- `00:00.0` Framing Lock: NEVER open on a wide empty room. Frame `00:00.00` MUST be a tight medium-close action shot (burning Knight + wooden inn bed filling >55% of vertical height) with instant movement and SFX at `00:00.00`.
- Audio Mix & Anti-Static Lock: Master cleanly at `-14 LUFS`, `-9 dB` music ducking, 48kHz AAC. Start opening speech at `+0.08s`; maintain `>= 0.08s` breathing gaps at tight cuts. NEVER use unfiltered raw `np.random.randn` white noise or digital bit-crush static for fire crackle or fire extinguisher hiss — always apply smooth 2nd-order Butterworth band-pass/low-pass filtering so zero harsh static floor exists.
- Palette & World Diversity: Warm **Cozy Firelit Timber & Deep Amber Night Inn Room** (`scenes/cozy_timber_inn.py`) shifting to golden morning window light at `00:18.9` — totally distinct from `overencumbered_401`'s sunlit cream-marble emerald vault. Save new props modularly under `assets/` (`assets/inn_bed.py`, `assets/fire_extinguisher.py`, `assets/giant_pliers.py`).
- Embedded 2D HUD & QA Locks:
  1. ZERO 2D HUD, status cards, or wall signs may overlap ANY character's face, helmet visor, or eyes.
  2. Closing Blue PS1 Binary Choice Box MUST be **3 vertically stacked lines** (`Line 1` / `> Option A` / `  Option B`) with large legible pixel font (~1.7x size — NEVER squeezed onto one thin horizontal strip), strictly inside TOP `10%-24%` safe zone (NEVER bottom 15% UI zone).
  3. Separate consecutive 2D popups by at least `0.8s`; zero stray 1-frame HUD flashes; strip any stray single-quote punctuation (`'`) from captions.
  4. Verify zero near-plane clipping and zero mesh/prop clipping (especially when Knight dives onto the bed, pulls the blanket, and during the pliers arrow-pull animation).

=== SCENE-BY-SCENE BREAKDOWN (~30.0s TOTAL) ===

[00:00.0 - 00:03.6] 01_HOOK_FLAMING_BED_DIVE (Instant Close-Up Action)
- Visuals: Frame 0.00s ALREADY IN MOTION! Tight medium-close shot inside the warm firelit timber inn bedroom: Blue-Caped Knight—actively on fire with rising pixel flames, **4 wooden arrows** sticking clearly out of his chest/back, and green poison bubbles floating up—tosses 10 gold coins onto the nightstand and belly-flops face-first onto the tiny wooden inn bed (`assets/inn_bed.py`), immediately snoring (`ZZZ`).
- 2D HUD (top 12%-23%, clear of Knight's helmet):
  `HP: 1 / 100 (ON FIRE)` (flashing bright red)
  `CURE: 10-GOLD NAP` (warm bright gold)
- SFX: Filtered cozy fire crackle + coin clink at 00:00.00 -> wooden bed spring *BOING-THUD!* + instant loud snore at 00:00.45.
- KNIGHT (starts at 00:00.08, rushing & drowsy): "Ten gold for the bed! Wake me up at full health!"

[00:03.7 - 00:08.4] 02_GOBLIN_BOB_EXTINGUISHER (Instant Conflict)
- Camera: Fast angle-shift to medium two-shot. **Goblin Bob** kicks the bedroom door open wearing a crooked white pixel medic cap over his foreman vest, frantically blasting the snoring Knight's flames with a chunky red PS1 fire extinguisher (`assets/fire_extinguisher.py`, clean white pixel foam puffs).
- SFX: Door burst + smooth band-pass filtered extinguisher *PSSSSSH!* (zero raw white noise static).
- GOBLIN BOB (00:03.9, panicked & exhausted): "Dude, you're literally on fire with three arrows in your ribs! Go to a healer!"
  (INTENTIONAL MICRO-ERROR SETUP: Bob says "three arrows", while **4 arrows** are clearly visible sticking out of the Knight!)

[00:08.5 - 00:12.6] 03_BLANKET_LOGIC (Player Roast Escalation)
- Camera: Tight close-up on the bed. Without even opening his eyes, Knight casually yanks the cozy patchwork quilt right up over his smoking helmet and arrows, flashing one lazy armored thumbs-up from under the blanket.
- SFX: Soft cloth rustle + smug muffled snore.
- KNIGHT (00:08.7, shameless & sleepy): "Healers cost fifty gold, Bob. An inn nap cures everything. Goodnight."

[00:12.7 - 00:18.8] 04_MIDBEAT_SECRET_SURGERY (Pause-and-Read Bait #1 + Micro-Error Bait #2 + Mute-Readable Comedy Peak)
- Visuals:
  - `00:12.7 - 00:13.4`: Crisp retro `6 HOURS LATER...` fast-forward clock spin overlay (upper center, clean 0.7s beat).
  - `00:13.5 - 00:18.8`: Medium shot under a harsh swinging overhead lamp. While Knight snores blissfully (`ZZZ`) on the bed, Goblin Bob and two tiny silent goblin assistants work like a frantic pit crew: yanking all **4 arrows** out with giant rusty pliers (`assets/giant_pliers.py`, `*POP!* *POP!*`), pouring green antidote into Knight's visor, and slapping silver duct tape onto his dented chestplate.
- Crisp Wooden Wall Chalkboard behind them (unobstructed `00:13.8 - 00:15.6`, upper-right, high-contrast, strictly clear of all characters' faces):
  `INN NIGHT SHIFT LOG`
  `ROOM FEE: 10 GOLD`
  `ARROWS REMOVED: 4`
  `SECRET SURGERY: 14,000 GOLD`
  `PROFIT: -13,990 GOLD`
- SFX: Fast clock-tick whoosh -> frantic cartoon pliers *POP-POP!* + duct tape *RIP!* + exhausted goblin panting.
- GOBLIN BOB (00:14.0, straining hard with pliers): "Twelve thousand gold in emergency surgery—every single night—for a ten-gold room?!"
  (INTENTIONAL MICRO-ERROR BAIT: Bob says "three arrows" earlier and "Twelve thousand gold" here, while the crisp chalkboard clearly shows `ARROWS REMOVED: 4` and `SECRET SURGERY: 14,000 GOLD`!)

[00:18.9 - 00:24.2] 05_MORNING_MIRACLE (Classic RPG Payoff)
- Camera: Warm golden morning sunlight floods through the timber window. Knight springs upright completely spotless, armor sparkling (`HP: 100 / 100` crisp green flash cleanly above him, zero overlap), stretches happily, and struts out the wooden door whistling.
- SFX: Iconic nostalgic PS1 5-note *INN SLEEP FULL-HEAL JINGLE* at 00:19.0 + cheerful footsteps + door latch click.
- KNIGHT (00:19.7, bright & refreshed): "Ah! Nothing beats a good night's sleep. See ya, Bob!"

[00:24.3 - 00:26.8] 06_BOB_BREAKING_POINT
- Camera: Pan to completely wrecked Goblin Bob slumped against the timber wall, covered in soot and bandages, holding bent pliers with one twitching eye.
- SFX: Heavy defeated exhale + metal pliers dropping to floor (`*clink*`).
- GOBLIN BOB (00:24.5, broken deadpan): "That's it... tomorrow I'm raising the room to fifty gold."

[00:26.9 - 00:30.0] 07_LOOP_PAYOFF (Stacked Choice Box Bait #3)
- Visuals: At `00:27.0`, *BAM!* The wooden inn door flies right back open! Blue-Caped Knight staggers straight back in—actively on fire AGAIN with 4 fresh arrows sticking out (`HP: 1 / 100`)—tossing 10 gold coins toward the bed! Goblin Bob throws both hands to his head in pure horror.
- 2D HUD (`00:27.1 - 00:30.0`, strictly TOP `10%-24%` safe zone, 3 vertically stacked lines, large crisp pixel font, completely clear of Knight/Bob in lower 65%):
  `1 HP + ON FIRE + POISONED:`
  `> SLEEP 6 HOURS (10 GOLD)`
  `  VISIT ACTUAL HEALER`
- SFX: Loud door kick *BAM!* at 00:27.0 -> filtered flame whoosh + coin clink + retro PS1 cursor blip at 00:27.2.
- GOBLIN BOB (00:27.6, pure horror): "IT'S BEEN FOUR SECONDS—"
- Hard cut `0.13s` after `"SECONDS"` (around `00:29.95`), bridging seamlessly back into `00:00.00` Knight belly-flopping onto the bed -> `"Ten gold for the bed! Wake me up at full health!"`

Before finishing, extract quick verification PNGs at `t=0.4s`, `t=14.6s`, and `t=28.5s` to verify 0:00 close-up framing, crisp chalkboard legibility, and stacked 3-line choice box clearance. Export as `inn_sleep_cure_FINAL.mp4` and save metadata to `captions/inn_sleep_cure.md`.
