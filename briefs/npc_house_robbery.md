# NPC HOUSE ROBBERY - brief (Gemini, 30 Dec 2026, as sent by Enes)

Produce a brand-new 9:16 PS1-style 3D gaming comedy Short (~29.8s - 30.2s): `npc_house_robbery` (slug: `npc_house_robbery`).

=== WINNING FORMULA & GLOBAL PRODUCTION LOCKS ===
- Resolution & FPS: 180x320 native PS1 low-poly render, upscaled 6x nearest-neighbor to 1080x1920, 24 fps.
- Duration & Loop: Dynamic 29.8s - 30.2s (hard cap 31.5s). Hard loop cut `0.13s` after the final spoken word (zero trailing silence), bridging seamlessly straight into `00:00.00`.
- Progress Bar: DO NOT run `scripts/progress_bar.py` (NO bottom running knight overlay).
- ZERO EXTERNAL NARRATOR: 100% in-world 2-character dialogue skit between **Blue-Caped Knight** (bright, smug, cheerfully oblivious "good guy" hero energy) and **Villager Tom** (stressed, raspy, fed-up peasant in a grey/brown wool tunic holding a wooden soup ladle). Sync clear low-poly head/hand/body motion to every spoken line.
- `00:00.0` Framing Lock: NEVER open on a wide empty room. Frame `00:00.00` MUST be a tight medium-close action shot (Knight kicking the door & smashing a clay pot right next to Villager Tom, filling >55% of vertical height) with instant movement and punchy SFX at `00:00.00`.
- Audio Mix & Anti-Static Lock: Master cleanly at `-14 LUFS`, `-9 dB` music ducking, 48kHz AAC. Start opening speech at `+0.08s`; maintain `>= 0.08s` breathing gaps at tight cuts. NEVER use unfiltered raw `np.random.randn` white noise or digital bit-crush static for pottery shatters or room ambience — always apply clean band-pass/low-pass Butterworth filtering so zero static floor exists.
- Palette & World Diversity: Cold **Ice-Blue & Pale Slate Stone Village Cottage Interior** (`scenes/cold_stone_cottage.py`) lit by crisp pale blue morning window light — 100% distinct from `inn_sleep_cure`'s warm firelit timber/amber inn. Save new props modularly under `assets/` (`assets/clay_pot.py`, `assets/family_chest.py`, `assets/wooden_latch.py`).
- Embedded 2D HUD & QA Locks:
  1. ZERO 2D HUD, wall notes, or status cards may overlap ANY character's face, helmet visor, or eyes.
  2. Closing Blue PS1 Binary Choice Box MUST be **3 vertically stacked lines** (`Line 1` / `> Option A` / `  Option B`) with large legible pixel font (~1.7x size — NEVER squeezed onto one thin horizontal strip), strictly inside TOP `10%-24%` safe zone (NEVER bottom 15% UI zone).
  3. Separate consecutive 2D popups by at least `0.8s`; zero stray 1-frame HUD flashes; strip any stray single-quote punctuation (`'`) from captions.
  4. Verify zero near-plane clipping and zero prop/wall mesh clipping (especially during pot-smashing, chest-looting, and slamming against the latched wooden door).

=== SCENE-BY-SCENE BREAKDOWN (~30.0s TOTAL) ===

[00:00.0 - 00:03.4] 01_HOOK_POT_SMASH_ENTRANCE (Instant Close-Up Action)
- Visuals: Frame 0.00s ALREADY IN MOTION! Tight medium-close shot inside the cold pale-blue stone cottage: Blue-Caped Knight—with a glowing golden pixel halo floating cleanly above his helmet—swings his sword straight through a tall clay pot (`assets/clay_pot.py`, `*CRASH!*` clean low-poly pottery shards flying) right beside horrified Villager Tom, snatching 2 sparkling coins from the rubble.
- 2D HUD (top 12%-23%, clear of Knight's halo/helmet):
  `KARMA: +999 (SAINT)` (bright gold)
  `YOUR POTS: SMASHED.` (bright red with black outline)
- SFX: Crisp ceramic pot shatter *CRASH!* + shiny PS1 coin pickup chime at 00:00.00.
- KNIGHT (starts at 00:00.08, cheerful & heroic): "Greetings, citizen! Just checking your pots for evil!"

[00:03.5 - 00:07.8] 02_VILLAGER_OUTRAGE (Rapid Physical Comedy)
- Camera: Medium two-shot. Villager Tom drops his wooden soup ladle in pure shock while Knight casually marches past his dinner table smashing 3 more clay pots in rhythm (`*CRASH!*` `*CRASH!*` `*CRASH!*`) like it's completely normal.
- SFX: Wooden ladle clatter + 3 rhythmic clay pot smashes.
- VILLAGER (00:03.7, panicked & furious): "That was my grandmother's urn! Get out of my house, you psycho!"

[00:07.9 - 00:12.4] 03_HERO_LAW_EXCUSE (Player Roast Escalation)
- Camera: Tight close-up on Knight smugly flashing a shiny golden hero badge while casually kicking open the wooden lid of Tom's bedside chest (`assets/family_chest.py`).
- SFX: Heroic trumpet sparkle blip + heavy wooden chest lid *CREAK-BANG!*
- KNIGHT (00:08.1, self-righteous & oblivious): "Relax! If it wasn't free loot, your door would be locked. Basic hero law!"

[00:12.5 - 00:18.2] 04_MIDBEAT_SAVINGS_NOTE (Pause-and-Read Bait #1 + Micro-Error Bait #2)
- Camera: Medium shot. Knight stands left-of-center aggressively scooping every gold coin out of the wooden family chest. Directly above the chest (upper-right, unobstructed `00:12.9 - 00:14.8`, high-contrast parchment note, strictly clear of both faces):
  `FAMILY SAVINGS CHEST`
  `CONTENTS: 12 GOLD`
  `RENT DUE: TOMORROW`
  `PLEASE DO NOT STEAL`
  `POTS SMASHED: 6`
- Visuals: Knight pauses for 0.4s to read the note, nods solemnly with respect, and pockets all 12 gold anyway (`+12 GOLD` chime).
- SFX: Rapid coin scoop jingle + devastated villager gasp.
- VILLAGER (00:13.2, voice cracking in disbelief): "You broke FIVE pots and stole my last TEN gold! How do you have max karma?!"
  (INTENTIONAL MICRO-ERROR BAIT: Villager yells "FIVE pots" and "last TEN gold", while the crisp parchment note clearly reads `POTS SMASHED: 6` and `CONTENTS: 12 GOLD`!)

[00:18.3 - 00:22.2] 05_SAINT_JUSTIFICATION
- Camera: Close-up on Knight wiping his gauntlets proudly as a dramatic golden sunbeam shines down on his spinning halo (`KARMA: +999` tiny sparkle above halo).
- SFX: Soft angelic PS1 choir chord + smug armor clink.
- KNIGHT (00:18.5, noble & shameless): "Hey, I killed five rats in your tavern last week! Call it a hero tax. Bye!"

[00:22.3 - 00:26.8] 06_WOODEN_LATCH_TRAP (Mute-Readable Twist Payoff)
- Camera: Medium shot at the cottage doorway. Before Knight can exit, Villager Tom sprints outside, slams the thin wooden door shut, and calmly flicks ONE tiny flimsy wooden latch (`assets/wooden_latch.py`, `*CLICK*`) from the outside!
- Instantly a crisp red PS1 system alert pops cleanly above the door (`00:23.6 - 00:26.5`, clear of faces): `LOCKED FROM OTHER SIDE`.
- Knight swings his giant sword straight at the flimsy wooden door (`*THUNK!* *THUNK!*`)—zero scratches! He frantically rattles the doorknob in total defeat while Tom casually peers in through the small cold-blue glass window.
- SFX: Door slam -> tiny wooden latch *CLICK* -> harsh PS1 locked-door error buzz -> metallic *THUNK-THUNK!*
- VILLAGER (00:23.8, cold deadpan through window): "Oh no. A tiny wooden latch. Guess you're trapped forever."

[00:26.9 - 00:30.0] 07_LOOP_PAYOFF (Stacked Choice Box Bait #3)
- Visuals: Knight bangs frantically on the unbreakable wooden door, suddenly freezes at `00:28.1` as he spots ONE last intact clay pot sitting on the window ledge, his eyes light up greedily, and he raises his sword high to smash it!
- 2D HUD (`00:27.0 - 00:30.0`, strictly TOP `10%-24%` safe zone, 3 vertically stacked lines, large crisp pixel font, completely clear of Knight in lower 65%):
  `UNLOCKED VILLAGER HOUSE:`
  `> SMASH EVERY POT (+12G)`
  `  RESPECT PRIVATE PROPERTY`
- SFX: Frantic door bang -> greedy discovery sparkle -> sword wind-up whoosh + retro PS1 cursor blip at 00:27.1.
- KNIGHT (00:27.2, panicked -> instantly distracted): "Hey, unlock it! Let me—ooh, missed a pot!"
- Hard cut `0.13s` after `"pot"` (around `00:29.95`), right on the downward sword swing -> bridging seamlessly straight into `00:00.00` pot shatter `*CRASH!*` and `"Greetings, citizen! Just checking your pots for evil!"`

Before finishing, extract quick verification PNGs at `t=0.3s`, `t=13.8s`, and `t=28.5s` to confirm tight 0:00 action framing, crisp wall note legibility, and stacked 3-line choice box clearance. Export as `npc_house_robbery_FINAL.mp4` and save metadata to `captions/npc_house_robbery.md`.
