# UNPICKED LOOT STORY - brief (Gemini, 28 Dec 2026, as sent by Enes)

Produce a 16:9 PS1-style low-poly 3D animated gaming comedy short film (~3m 45s / 225s): `unpicked_loot_story` (slug: `unpicked_loot_story`).
Title Concept: "What Happens to RPG Loot You Never Pick Up?"

=== CRITICAL FORMAT & RETENTION LOCKS (16:9 LONG-FORM) ===
- Resolution & FPS: 16:9 widescreen — native PS1 low-poly render at `320x180`, upscaled `6x` nearest-neighbor to `1920x1080`, `24 fps`.
- Progress Bar: DO NOT run `scripts/progress_bar.py` (NO bottom running knight overlay).
- ZERO EXTERNAL NARRATOR: Tell 100% of the story through in-world character dialogue, expressive PS1 body language, and readable environmental comedy (no monotone third-person AI narrator voiceover).
- FIRST 20 SECONDS RETENTION HOOK: Previous long-form uploads lost viewers around 0:22. Frame `00:00.00` MUST open mid-action in a tight medium-close shot (hero + glowing loot explosion filling >50% of screen height) with instant SFX, fast pacing, and the first comedic conflict landing before `00:15`.
- Audio Mix & Anti-Static Lock:
  - Master cleanly at `-14 LUFS`, `-9 dB` music ducking, 48kHz stereo AAC.
  - Start first spoken line at `+0.08s` so initial syllables are never clipped; maintain `>= 0.08s` breathing gaps at tight cuts.
  - NEVER use unfiltered raw `np.random.randn` white noise or digital bit-crush aliasing hiss for dungeon ambience/music. Render retro PS1 synth music & room tone cleanly at 44.1kHz float32 with smooth 2nd-order Butterworth low-pass filtering (`~4500 Hz` for warm retro instruments, `< 1200 Hz` for soft room ambience).

=== VOICE CASTING (DISTINCT US ENGLISH VOICES) ===
Sync subtle low-poly head nods, hand gestures, or item-hop bounces to every spoken line:
1. **KNIGHT (Blue-Caped 1 HP Knight):** Fast, hyper, oblivious gamer energy (bright mid-high pitch).
2. **GOBLIN BOB (Backstage Foreman):** Exhausted, deadpan blue-collar supervisor (raspy mid-low pitch, dry sarcasm).
3. **FINAL BOSS (Exhausted Boss):** Deep, bruised, tired baritone (slight cavern reverb).
4. **RUSTY DAGGER ("Gary"):** Squeaky, heartbroken, overly dramatic tiny voice.
5. **HEALTH POTION ("Greg"):** Anxious, fast-talking neurotic voice.
6. **SHINY GOLD STAFF ("Aurelius"):** Posh, deeply offended theatrical voice.
7. **SHOPKEEPER:** Cheerful, sketchy used-car-salesman energy.

=== MODULAR LOCATIONS & VISUAL PALETTE DIVERSITY ===
Save all new sets/props cleanly under `scenes/` and `assets/`. Keep crisp PS1 silhouettes at 320x180 and zero cluttered tiny noise:
- `scenes/boss_loot_hall.py` (Act 1): Damp slate-grey & crimson dungeon boss chamber littered with glowing white, blue, and gold loot beams (`assets/loot_pile.py`).
- `scenes/despawn_warehouse.py` (Act 2): Harsh fluorescent yellow-green bureaucratic underground warehouse (`DEPARTMENT OF UNPICKED LOOT`) with conveyor belts, rusted bins, and large legible wall signs.
- `scenes/loot_therapy_room.py` (Act 3): Warm dim breakroom circle of metal folding chairs where abandoned items sit propped up with little name tags (`HELLO MY NAME IS: +1 LEATHER BOOTS`).
- `scenes/shop_backroom.py` (Act 4): Warm amber-lit wooden basement beneath the Village Item Shop with paint cans, glitter jars, and wooden barrels.

=== ACT-BY-ACT / SECOND-BY-SECOND BREAKDOWN (~3:45 TOTAL) ===

----------------------------------------------------------------------
ACT 1 [00:00.0 - 00:38.0]: THE LOOT SNOB (Instant Hook & Premise)
Location: `scenes/boss_loot_hall.py`
----------------------------------------------------------------------
[00:00.0 - 00:12.0] 01_LOOT_EXPLOSION_SNUB
- Visuals: Frame 0.00s ALREADY IN MOTION! Tight medium-close shot: Exhausted Final Boss collapses dramatically onto the stone floor, exploding into a sparkling fountain of 25 low-poly items (swords, boots, shields, potions, a massive glowing golden staff, and 12 gold coins).
- Blue-Caped Knight puts on pixel "LOOT FILTER" visor glasses (`[STRICT FILTER: ON]`). Instantly, 23 items turn dull grey with tiny floating `[TRASH]` tags.
- Knight sprints straight over a Rusty Dagger, steps directly on a gleaming Blue Sword, snatches ONLY 3 tiny gold coins, and bolts out the exit door.
- SFX: Boss collapse thud + sparkling PS1 loot chime shower -> harsh mechanical filter *CLICK* -> hurried footsteps -> heavy dungeon door *SLAM!* at 00:11.5.
- KNIGHT (00:00.08, rushing): "Ooh, boss down! Loot explosion! Let's see... garbage, garbage, wrong stats, ew, grey item—ooh, twelve gold! Bye!"

[00:12.0 - 00:26.0] 02_THE_SILENCE_AFTER
- Camera: Hold 1.0s on the dead-quiet hall. Exhausted Final Boss groans, pushes himself up off the floor, rubs his bruised lower back, and stares down at the huge pile of ignored weapons still glittering around him.
- BOSS (00:13.5, genuinely hurt): "He... he didn't even hover over my legendary staff. I farmed three phases for that drop."
- A tiny wooden Rusty Dagger (`assets/rusty_dagger.py`) wobbles upright on the stone floor.
- RUSTY DAGGER (00:21.0, trembling): "He stepped on my handle. Didn't even check my crit roll."

[00:26.0 - 00:38.0] 03_CLEANUP_CREW_ARRIVES
- Visuals: A glowing neon-yellow warning light flashes above a hidden `STAFF ONLY` wall panel. The stone wall slides open with a hydraulic hiss; Backstage Foreman **Goblin Bob** walks in wearing a high-vis orange pixel vest, holding a clipboard, followed by a tiny goblin pushing a squeaky metal wheelbarrow.
- GOBLIN BOB (00:28.5, deadpan sigh): "Alright, everybody stay calm. Player left the chunk. Five-minute despawn timer is live."
- BOSS (00:34.2, confused): "Wait—you guys don't actually delete them?"
- GOBLIN BOB (00:36.2, dryly): "In THIS economy? Follow me."

----------------------------------------------------------------------
ACT 2 [00:38.0 - 01:32.0]: THE DESPAWN DEPARTMENT
Location: `scenes/despawn_warehouse.py`
----------------------------------------------------------------------
[00:38.0 - 00:58.0] 04_CONVEYOR_CHAOS
- Camera: Smooth wide-to-medium tracking shot down a bustling PS1 underground sorting warehouse. Hundreds of abandoned RPG boots, wooden shields, cracked helms, and glowing swords ride along a slow conveyor belt.
- Crisp Wall Sign (unobstructed `00:41.0 - 00:46.0`, high contrast, zero face overlap):
  `DESPAWN & RECLAMATION DEPT.`
  `ITEMS ABANDONED TODAY: 14,892`
  `TOP REASON: "INVENTORY FULL (OF CHEESE)"`
- GOBLIN BOB (00:40.0, walking beside Boss): "Gamers think unpicked loot vanishes into thin air. Nope. Every single wooden club, every 'plus one stamina' shoe—all of it drops straight down the chute to us."
- BOSS (00:52.0, peering into a massive overflowing bin labeled `WHITE LOOT`): "How many cracked leather boots are in here?!"
- GOBLIN BOB (00:55.5): "Enough to outfit three armies. Players won't touch 'em unless they shoot a laser beam into the sky."

[00:58.0 - 01:32.0] 05_THE_INSPECTION_DESK (Visual Comedy Escalation)
- Visuals: Bob stops at a sorting desk where a tired goblin stamps items with giant red stamps (`SHRED`, `RE-ROLL`, `THERAPY`).
- First on the belt: A blindingly bright **Golden Legendary Staff ("Aurelius")** rolls up, vibrating with golden particles.
- SHINY STAFF (01:02.0, posh & furious): "Outrageous! I am an Ancient Relic of the Seventh Dawn! Why am I in the trash chute?!"
- GOBLIN BOB (01:08.0, checks clipboard): "Let's see... says here you rolled 'plus four percent mana regen' instead of 'plus five percent crit damage'."
- SHINY STAFF (01:14.5, scandalized): "ONE PERCENT?! He dropped me in a puddle for ONE PERCENT?!"
- GOBLIN BOB (01:19.0, stamps clipboard): "Yeah, tough break, pal. Take a number—you're heading to Room 4B."
- BOSS (01:24.5, squinting down the corridor): "What's in Room 4B?"
- GOBLIN BOB (01:27.0): "The ones who took it personally."

----------------------------------------------------------------------
ACT 3 [01:32.0 - 02:34.0]: ABANDONED LOOT SUPPORT GROUP
Location: `scenes/loot_therapy_room.py`
----------------------------------------------------------------------
[01:32.0 - 01:54.0] 06_THE_CIRCLE (Mid-Film Emotional-Comedy Peak)
- Visuals: Door opens into a warm dimly lit basement circle of 6 folding chairs. On the chairs sit propped-up low-poly items with tiny tape name tags: **Rusty Dagger**, **Cracked Wooden Shield**, **Shiny Gold Staff**, a **Pile of 3 Arrows**, and a **Red Health Potion**. A banner on the back wall reads clearly (`01:34 - 01:39`, zero overlap):
  `UNPICKED LOOT SUPPORT GROUP`
  `"YOU ARE STILL META TO US"`
- Goblin Bob sits in the moderator chair holding a coffee mug.
- GOBLIN BOB (01:38.5, gentle therapist voice): "Welcome back, everyone. Gary, you're new here. Want to tell the circle what happened?"
- RUSTY DAGGER (01:44.0, wobbling sadly on its chair): "I spawned in the tutorial chest... I gave him plus three attack... and twenty minutes later he threw me into a swamp to make room for a cabbage."
- ALL ITEMS IN UNISON (01:51.5, soft chorus): "Hi, Gary."

[01:54.0 - 02:14.0] 07_THE_POTION_MELTDOWN (Player Roast Highlight)
- Camera: Cut to the **Red Health Potion ("Greg")** vibrating nervously on its chair.
- GOBLIN BOB (01:55.5): "Wait a second—Greg? Why are YOU here? You aren't even unpicked loot."
- HEALTH POTION (01:59.5, spiraling fast): "He DID pick me up! Eighty-four hours ago! I've been sitting in slot nine through SIXTEEN boss fights! He died at TWO HP yesterday saying 'I might need this later'! JUST DRINK ME ALREADY!"
- Camera cuts to Shiny Gold Staff leaning over awkwardly to pat the potion bottle with its wooden tip.
- SHINY STAFF (02:11.0, dryly): "There, there, Greg. At least he put you in his pocket."

[02:14.0 - 02:34.0] 08_THE_RETURN_FALSE_HOPE (Classic Bait-and-Switch)
- Visuals: Suddenly a red ceiling siren blinks (`ALERT: PLAYER RE-ENTERED CHUNK!`). Every item in the room gasps and hops excitedly toward a floor grate looking up into the Boss Hall.
- RUSTY DAGGER (02:20.0, hopeful): "He came back! He realized he needs us!"
- Camera looks up through the grate: Blue-Caped Knight jogs back into the Boss Hall, leans right over the glowing loot pile... picks up ONE single stray silver coin that rolled under a rock, mutters `"Nice,"` and teleports away in a blue flash.
- Heavy dead silence for `1.2s`.
- SHINY STAFF (02:30.5, soul crushed): "...Just send me to the shredder, Bob."

----------------------------------------------------------------------
ACT 4 [02:34.0 - 03:30.0]: THE RECYCLING TWIST (Where It REALLY Goes)
Location: `scenes/shop_backroom.py`
----------------------------------------------------------------------
[02:34.0 - 02:56.0] 09_THE_BACKROOM_REVEAL
- Visuals: Goblin Bob leads the Boss and the wheelbarrow of rejected items through a wooden trapdoor up into the warm amber basement of the Village Item Shop.
- A cheerful **Village Shopkeeper** is wearing a paint apron, spray-painting a rusty iron sword bright neon purple (`assets/paint_can.py`) and sprinkling cheap glitter on Gary the Rusty Dagger.
- BOSS (02:40.0, eyes wide): "Wait... THAT'S where our unpicked loot goes?!"
- GOBLIN BOB (02:44.0, grinning tiredly): "You think village shopkeepers forge ten thousand swords a week? We hose off whatever the hero left on the dungeon floor, slap a coat of purple paint on it, and double the price."
- SHOPKEEPER (02:52.0, holding up newly painted neon-purple Gary): "Boom! 'Rusty Dagger' is now 'VOID-TOUCHED SHADOW BLADE'! Four thousand gold!"

[02:56.0 - 03:20.0] 10_THE_BARREL_SECRET & PAYOFF
- Visuals: Shopkeeper tosses the remaining rejected leather boots and cracked shields into fresh wooden shop barrels and crates (`assets/shop_barrel.py`) while sealing the lids.
- Camera cuts upstairs to the sunny Village Item Shop counter (`03:03.0`). Blue-Caped Knight kicks the shop door open, immediately locks eyes on the gleaming neon-purple `VOID-TOUCHED SHADOW BLADE` (literally Gary with glitter still flaking off!).
- Crisp Floating Item Card (upper-left, cleanly off faces, `03:07.0 - 03:11.0`):
  `VOID-TOUCHED SHADOW BLADE`
  `ATK: +3 (SAME STATS)`
  `GLITTER: +100%`
  `PRICE: 4,000 GOLD`
- KNIGHT (03:08.0, starry-eyed): "WHOA! A purple shadow blade?! Take all my gold!"
- Shopkeeper cheerfully hands over the dagger; a tiny piece of purple paint flakes off Gary, revealing the rusty metal underneath.
- RUSTY DAGGER (03:16.5, whispered glee): "I'm finally equipped, baby!"

[03:20.0 - 03:33.0] 11_FINAL_BUTTON (Classic Insert Disc 2 Stinger)
- Camera: Cut back downstairs to the shop backroom. Exhausted Boss watches through the floorboards in total disbelief while Goblin Bob sips his coffee beside a chalkboard: `PROFIT MARGIN: 9,400%`.
- BOSS (03:22.0, shaking his head): "He just paid four thousand gold... for the exact starter dagger he threw in a swamp."
- GOBLIN BOB (03:27.5, raises coffee mug): "Never underestimate the power of a purple glow, big guy."

----------------------------------------------------------------------
OUTRO [03:33.0 - 03:45.0]: CLEAN END-SCREEN CARD (For YouTube 16:9 End Elements)
----------------------------------------------------------------------
- Visuals: Smooth fade to deep retro PS1 midnight-blue menu screen with subtle drifting pixel sparkles. Leave clean space on the left and right thirds for YouTube's 16:9 End Screen video/subscribe cards!
- Top-center crisp retro pixel text (never covered by end-screen cards):
  `INSERT DISC 2`
  `CHECK YOUR GROUND LOOT NEXT RUN.`
- SFX: Soft nostalgic retro RPG town chord resolving cleanly at `03:44.5` -> fade to black at `03:45.0`.

=== EMBEDDED QA LOCKS ===
1. ZERO 2D HUD, item cards, or signs may overlap ANY character's face, helmet visor, or eyes.
2. Verify zero near-plane clipping and zero mesh/prop clipping (especially when Knight walks over loot, items sit on therapy folding chairs, and Shopkeeper paints the dagger).
3. Separate consecutive 2D popups by at least 0.8s; zero stray 1-frame HUD flashes; strip any stray single-quote punctuation (`'`) from subtitles if burned in.
4. Before full 3:45 render, run a quick 10-second audio/visual sanity check on `00:00 - 00:10` to confirm crisp 320x180 -> 1920x1080 visuals, zero static floor, and clear voice separation between Knight, Boss, and Goblin Bob.
5. Export final master as `unpicked_loot_story_16x9_FINAL.mp4` and save metadata in `captions/unpicked_loot_story.md`.
