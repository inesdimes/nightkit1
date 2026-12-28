# OVERENCUMBERED 401 - brief (Gemini, 28 Dec 2026, as sent by Enes)


Produce a brand-new 9:16 PS1-style 3D gaming comedy Short (~29.8s - 30.2s): `overencumbered_401` (slug: `overencumbered_401`).

=== WINNING FORMULA & GLOBAL PRODUCTION LOCKS ===
- Resolution & FPS: 180x320 native PS1 low-poly render, upscaled 6x nearest-neighbor to 1080x1920, 24 fps.
- Duration & Loop: Dynamic 29.8s - 30.2s (hard cap 31.5s). Hard loop cut `0.13s` after the final spoken word (zero trailing silence), bridging directly back into `00:00.08`.
- Progress Bar: DO NOT run `scripts/progress_bar.py` (NO bottom running knight overlay).
- ZERO EXTERNAL NARRATOR: 100% in-world 2-character dialogue skit between **Blue-Caped Knight** (bright, defensive, straining gamer energy) and **Goblin Bob** (deadpan, raspy, exhausted foreman holding a clipboard & coffee mug). Sync clear head/hand/body motion to every line.
- `00:00.0` Framing Lock: NEVER open on a wide empty room. Frame `00:00.00` MUST be a tight medium-close action shot (Knight + comically giant wobbling junk backpack filling >55% of vertical height) with instant movement and punchy SFX at `00:00.00`.
- Audio Mix & Anti-Static Lock: Master cleanly at `-14 LUFS`, `-9 dB` music ducking, 48kHz AAC. Start opening speech at `+0.08s`; maintain `>= 0.08s` breathing gaps at tight cuts. NEVER use unfiltered raw `np.random.randn` white noise or digital bit-crush static.
- Palette & World Diversity: Bright **Sunlit Cream-Marble & Emerald-Crystal Treasure Vault Exit** (`scenes/crystal_vault_exit.py`) — high-contrast bright daylight pouring through the stone archway so it stands out sharply from dark corridors, wooden shops, and turquoise waterfalls.
- Embedded 2D HUD & QA Locks:
  1. ZERO 2D HUD, inventory windows, or text may overlap ANY character's face, helmet visor, or eyes.
  2. Closing Blue PS1 Binary Choice Box MUST be **3 vertically stacked lines** (`Line 1` / `> Option A` / `  Option B`) with large legible pixel font (~1.7x size — NEVER squeezed onto one thin horizontal strip), strictly inside TOP `10%-24%` safe zone (NEVER bottom 15% UI zone).
  3. Separate consecutive 2D popups by at least `0.8s`; zero stray 1-frame HUD flashes; strip any stray single-quote punctuation (`'`) from captions.
  4. Verify zero near-plane clipping and zero prop/wall mesh clipping (especially during the giant backpack collapse and dodge-roll sequence).

=== SCENE-BY-SCENE BREAKDOWN (~30.0s TOTAL) ===

[00:00.0 - 00:03.2] 01_HOOK_OVERENCUMBERED_SLAM (Instant Close-Up Action)
- Visuals: Frame 0.00s ALREADY IN MOTION! Tight medium-close shot in the sunlit marble crystal vault exit: Blue-Caped Knight takes one confident step wearing an absurdly towering, wobbling low-poly junk backpack (`assets/giant_junk_pack.py` — overflowing with wooden spoons, brooms, and iron pots). At `00:00.35`, his knees violently buckle (`*CRUNCH!*`) and he drops to glacial `0.1 MPH` snail speed.
- 2D HUD (top 12%-23%, clear of helmet):
  `WEIGHT: 401 / 400 LB` (flashing bright red)
  `SPEED: 0.1 MPH` (bright yellow)
- SFX: Heavy rattling junk clatter at 00:00.00 -> loud comic knee-buckle *CRUNCH!* + harsh PS1 error buzzer at 00:00.35.
- KNIGHT (starts at 00:00.08, straining dramatically): "Four hundred and one pounds?! I literally cannot move!"

[00:03.3 - 00:07.2] 02_GOBLIN_BOB_INTERVENTION
- Camera: Quick angle-shift to medium two-shot. Backstage Foreman **Goblin Bob** leans casually against a gleaming emerald crystal pillar sipping a steaming coffee mug, staring deadpan at the trembling Knight.
- SFX: Casual coffee slurp + creaking leather backpack straps.
- GOBLIN BOB (00:03.4, deadpan): "Bro, just drop ONE wooden spoon. You're carrying forty-seven of them."

[00:07.3 - 00:11.6] 03_SPOON_DEFENSE (Player Roast Escalation)
- Visuals: Knight whips his head toward Bob in sheer horror, wrapping both arms protectively around his towering pile of junk like it's solid gold.
- SFX: Dramatic metal-armor squeak + protective backpack hug thud.
- KNIGHT (00:07.5, deeply offended): "Drop them?! What if I need forty-seven spoons to craft a mythic spoon later?!"

[00:11.7 - 00:17.4] 04_MIDBEAT_BACKPACK_AUDIT (Pause-and-Read Bait #1 + Micro-Error Bait #2)
- Camera: Knight positioned left-of-center while a crisp, high-contrast Blue PS1 Inventory Window opens cleanly in upper-right/center (unobstructed `00:12.2 - 00:13.8`, zero overlap on faces):
  `HERO INVENTORY (401 / 400 LB)`
  `47x WOODEN SPOON (0 GOLD)`
  `12x BURNT BROOM (0 GOLD)`
  `1x GODSLAYER SWORD (DROPPED)`
  `REGRETS: 0`
- Visuals: Goblin Bob points his thumb down at a blazing golden **Godslayer Sword** lying abandoned on the marble floor behind Knight.
- SFX: Classic PS1 menu open chime + frustrated clipboard tap.
- GOBLIN BOB (00:11.9, baffled): "You literally threw a Legendary Godslayer Sword on the floor to keep forty-six burnt brooms?!"
  (INTENTIONAL MICRO-ERROR BAIT: Bob says "forty-six burnt brooms", while crisp inventory clearly reads `47x WOODEN SPOON` and `12x BURNT BROOM`!)

[00:17.5 - 00:21.4] 05_LOOT_SNOB_LOGIC
- Camera: Tight close-up on Knight wagging one armored finger smugly while still unable to lift his foot off the floor.
- SFX: Smug retro blip + faint heavy metallic wobble.
- KNIGHT (00:17.7, completely serious): "That sword had bad crit rolls! These spoons sell for two gold each!"

[00:21.5 - 00:26.8] 06_THE_DODGE_ROLL_SOLUTION (Mute-Readable Physical Comedy Peak)
- Camera: Medium tracking shot down the bright sunlit exit hallway. Refusing to drop a single spoon, Knight launches himself sideways into a frantic, clattering **dodge-roll** (`*CLANK-THUD-CLANK!*`) — giant junk backpack smashing noisily into the marble floor every rotation as he inches painfully toward the distant sunlit doorway.
- Goblin Bob slowly turns his head watching the human wrecking ball roll away at 1 mile per hour.
- SFX: Loud rhythmic pot-and-spoon metal clatter on each roll (`*CLANK!* *CRASH!* *CLANK!*`).
- GOBLIN BOB (00:22.0, deadpan disbelief): "The nearest town is four miles away, dude."
- KNIGHT (00:24.2, muffled mid-roll): "I will dodge-roll all four miles before I drop a single spoon!"

[00:26.9 - 00:30.0] 07_FEATHER_FREEZE_AND_LOOP (Stacked Choice Box Bait #3)
- Visuals: Mid-roll at `00:27.0`, Knight accidentally rolls right over ONE tiny floating white feather on the marble floor (`+1 LB` popup -> `402 / 400 LB` flashing red). He freezes solid upside-down under his giant pack like an overturned turtle!
- 2D HUD (00:27.0 - 00:30.0, strictly TOP 10%-24% safe zone, 3 vertically stacked lines, large crisp pixel font, completely clear of Knight/backpack in lower 65%):
  `WEIGHT: 401 / 400 LB:`
  `> DODGE-ROLL 4 MILES`
  `  DROP 1 WOODEN SPOON`
- SFX: Tiny gentle feather *sparkle* -> instant stone-freeze *THUD* + PS1 cursor blip at 00:27.1.
- KNIGHT (00:27.8, groaning upside-down): "Wait—did I just pick up a FEATHER?!"
- Hard cut `0.13s` after `"FEATHER"` (around `00:29.95`), bridging cleanly into `00:00.08` -> `"Four hundred and one pounds?! I literally cannot move!"`

Before finishing, extract quick verification PNGs at `t=0.4s`, `t=12.8s`, and `t=28.5s` to verify 0:00 close-up framing, crisp inventory legibility, and stacked 3-line choice box clearance. Export as `overencumbered_401_FINAL.mp4` and save metadata to `captions/overencumbered_401.md`.
