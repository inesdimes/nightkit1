# Continuation note — Insert Disc 2 (18 Nov 2026)

Paste this into a new chat. Repo: `inesdimes/nightkit1`. Shared branch since 20 Nov 2026: `misty-pilot` on the PC; the cloud branch `ccr-91720a78-gihjic` contains all of it (merged 20 Nov) plus the newest analytics. PC: `git pull` at the start, push at the end (see CLAUDE.md). A new session may only be allowed to push to its own branch: create it from this one.
Read first: `HANDOFF.md` (channel, rules, video table), `PIPELINE.md` (production + QA process), `ANALYTICS.md` (data, observations).


## (newest) (2 Jan 2027) - void_ep03_gatekeeper: THE UNRENDERED VOID, part 3 / 10 (9:16 series, story by Gemini)
- `examples/void_ep03_gatekeeper.py` (ve3, 31.33 s): no narrator, KNIGHT + GOBLIN BOB + LORD VEX + MARROW (`tools/tts/ve03.py`). The knight runs flat into the
  INVISIBLE WALL -> Goblin Bob's guard booth -> the Void eats the pines behind them -> four trust plates (Bob says THREE), Barnaby steals the gold pouch -> the wall
  powers down, a violet abyss -> Vex leaps first, choice box, hard cliffhanger cut.
- NEW `scenes/void_series/invisible_wall_border.py`: `barrier(fr, t, hits, off)` computes the hexagon wall per pixel after the 3D frame (z-tested, ripples, cells
  drop out one by one); `world(..., abyss=True)` = out of bounds with floating bridges (reuse in part 4). NEW `assets/void_series/goblin_bob_guard.py`.
- `squash()` in the episode presses a figure flat against a plane without mixing up the order of the faces. `own_i` also stretches words Whisper cut to < 0.16 s.
- QA: `tools/qa/ve3_geo.py` (clipping, wall plane, booth, rocks, joint jumps; ~2.5 min for the whole film, use FRAMES=a:b after a fix), `tools/qa/ve3_screen.py`.
- FINAL `../renders/void_ep03_gatekeeper/void_ep03_gatekeeper_FINAL.mp4` + `_thumb.png` + `verify_t*.png`, captions `captions/void_ep03_gatekeeper.md`, brief
  `briefs/void_ep03_gatekeeper.md`. Committed 2 Jan 2027 with Enes's OK; no verdict on video / sound yet, post date not set. Open plot gaps for Gemini: see the captions file.

## (1 Jan 2027) - void_ep02_alliance: THE UNRENDERED VOID, part 2 / 10 (9:16 series, story by Gemini)
- `examples/void_ep02_alliance.py` (ve2, 32.50 s): no narrator, KNIGHT + LORD VEX + MARROW (new voice) + BARNABY (`tools/tts/ve02.py`). Hero and boss blade to
  blade over a tavern table -> Marrow bursts in, 3 arrows left -> Barnaby sells the map -> party screen -> the map: the Void leaks in over the INVISIBLE WALL ->
  choice box, hard cliffhanger cut.
- NEW `examples/void_common.py` = helpers of part 1 for parts 3-10 (`Shots`, `SMix`, `Badge`, `join_i`, `clip_at_cuts`, `nohead()` = bodies without the face
  mesh for measuring, 3x faster). NEW `scenes/void_series/rainy_stone_tavern.py`, `assets/void_series/skeleton_archer_marrow.py`, `tavern_props.py`.
- `hold(...)` in the episode puts the GRIP of a hand on a world point (solve, measure, correct). `dns_common.decal(plane=0.01)` = exact depth test, so a hand
  on a flat map is not painted over. `uls.PAUSE` / `void_series.main(pause=18)` = shorter pauses inside a line.
- `void_common.clip_at_cuts(SUBS, cuts between two lines)`: fixed 1 Jan, the first word after a cut was cut off ("Ten", "Shut"); part 1 checked, not affected.
- `tools/short_repart.sh` keeps the OLD `out/<prefix>.wav`: after a sound change rebuild the bed and re-mix.
- QA: `tools/qa/ve2_geo.py`, `tools/qa/ve2_screen.py` (FRAMES=a:b, PROCS, STEP). A full render takes ~10 min; after a fix re-render only the parts it touches.
- FINAL `../renders/void_ep02_alliance/void_ep02_alliance_FINAL.mp4` + `_thumb.png` + `verify_t*.png`, captions `captions/void_ep02_alliance.md`, brief
  `briefs/void_ep02_alliance.md`. Committed 1 Jan 2027 with Enes's OK; no verdict on video / sound yet, post date not set. Open plot gaps for Gemini: see the captions file.

## (30 Dec 2026, evening) - void_ep01_silence: THE UNRENDERED VOID, part 1 / 10 (9:16 series, story by Gemini)
- `examples/void_ep01_silence.py` (ve1, 31.25 s): no narrator, BARNABY + KNIGHT + LORD VEX (`tools/tts/void_series.py` = the series cast, `ve01.py` = this
  episode, synthetic). The Void eats the potion stall -> a villager loses textures and voice, music dead -> sword has no hitbox -> notice board 14 / 32 ->
  THOOM, damaged Lord Vex walks OUT of the Void -> plants his sword, wants a truce, choice box, hard cliffhanger cut (no loop).
- REUSE in parts 2-10: `scenes/void_series/village_square_corrupted.py`, `assets/void_series/` (`void_effect`, `shopkeeper_barnaby`, `lord_vex_damaged`,
  `potion_stall`). Wires are drawn after the 3D frame (`VE.draw_wires`, z-tested, real 1 px).
- QA: `tools/qa/ve1_geo.py` (3D clipping + joint jumps) and `tools/qa/ve1_screen.py` (weapons / hands passing in front of a face ON SCREEN); 7 processes, 1-2 min each.
- `clip_at_cuts` in the episode: the last caption of a line must not hang over into the next shot. Copy it into part 2.
- FINAL `../renders/void_ep01_silence/void_ep01_silence_FINAL.mp4` + `_thumb.png` + `verify_t*.png`, captions `captions/void_ep01_silence.md`, brief
  `briefs/void_ep01_silence.md`. Committed 30 Dec with Enes's OK; no verdict on video / sound yet, post date not set.
- Open plot gaps for Gemini: the villager turns fully grey but Vex and the sword only partly; nobody mentions the frozen villager again.

## (30 Dec 2026) - npc_house_robbery: "Why do RPG heroes rob every villager's house?" (9:16 Short, story by Gemini)
- `examples/npc_house_robbery.py` (nhr, 29.88 s): no narrator, KNIGHT + VILLAGER TOM (`tools/tts/nhr.py`, synthetic; TOM is a new voice). Halo knight smashes
  grandma's urn + 3 pots -> kicks the family chest open under the savings note -> sunbeam, "hero tax" -> Tom slams the door, ONE tiny latch, the giant
  sword does nothing -> spots the last pot, choice box, loop into the urn.
- NEW `scenes/cold_stone_cottage.py`, `assets/family_chest.py`, `assets/wooden_latch.py`, `assets/villager_tom.py`; `assets/clay_pot.py` got `tall`,
  `pot_burst`, `rubble` (default pots identical to before, checked).
- `Shots` in the episode = one body.Performer per camera shot, so no pose blend leaks over a hard cut (cuts sit on exact frames: `onframe`).
- `tools/qa/nhr_geo.py` = clipping (blade / bodies x walls, furniture, door, each other) + joint jumps in one pass; run it in 8 FRAMES ranges.
- v2 (Enes, 2 fixes): knight stops left of Tom at the third pot, sword over the table; caption "Hey, I" because a lone "I" in the WordPop font reads as "0"
  (`join_i` in the episode; copy it into the next Short). 3D clipping checks miss ON-SCREEN overlaps: also run `tools/qa/nhr_screen.py`. Audio copied bit for bit.
- FINAL `../renders/npc_house_robbery/npc_house_robbery_FINAL_v2.mp4` (v1 kept) + `_thumb.png` + `verify_t*.png`, captions `captions/npc_house_robbery.md`. Committed 30 Dec with Enes's OK; no verdict on video / sound yet, post date not set.

## (29 Dec 2026) - inn_sleep_cure: "Why does sleeping at an inn cure everything in RPGs?" (9:16 Short, story by Gemini)
- `examples/inn_sleep_cure.py` (isc, 29.83 s): no narrator, KNIGHT + GOBLIN BOB (`tools/tts/isc.py`, the synthetic uls cast). Burning knight with 4 arrows
  belly-flops onto a tiny inn bed -> Bob's extinguisher -> quilt over helmet and arrows, thumbs-up -> 6 HOURS LATER: goblin pit-crew surgery under the
  night shift log -> spotless morning -> Bob wrecked -> BAM, on fire again, choice box, loop into the dive.
- NEW `scenes/cozy_timber_inn.py`, `assets/inn_bed.py` (mattress that gives way + quilt laid over any vertices), `assets/fire_extinguisher.py`,
  `assets/giant_pliers.py` (also `licks` = pixel fire, `zzz`, `bubbles`, medic cap, bandages).
- The lying knight = solved upright, then one rigid turn (`xf(t)`); QA uses a 0.155 m head for him while he lies.
- `SMix.bp` in the episode = 2nd-order Butterworth instead of the FFT brickwall (Gemini's anti-static rule); copy it into the next Short.
- FINAL `../renders/inn_sleep_cure/inn_sleep_cure_FINAL.mp4` + `_thumb.png`, captions `captions/inn_sleep_cure.md`. Committed 29 Dec with Enes's OK (aac0eb8); no verdict on video / sound yet, post date not set.

## (28 Dec 2026, evening) - overencumbered_401: "Why do RPG players hoard junk until they can't move?" (9:16 Short, story by Gemini)
- `examples/overencumbered_401.py` (ovr, 29.88 s): no narrator, KNIGHT + GOBLIN BOB (`tools/tts/ovr.py`, the synthetic uls cast). 401 / 400 lb -> hugs his
  47 spoons -> the Legendary sword lies on the floor -> dodge-rolls out -> rolls over one feather (402) -> stuck upside-down, choice box, loop.
- NEW `scenes/crystal_vault_exit.py`, `assets/giant_junk_pack.py`. The tumble turns the solved knight + pack as one rigid body and rests it on its lowest vertex.
- `sh_common.ChoiceStack`: new opt-in `side`, `tight` (long option rows at sc_opt 7); `WeightStack` in the episode = a box whose title changes over time.
- Geometry this heavy: run PART=qa / jump_check in 6-8 FRAMES ranges (the whole video in one process takes > 10 min).
- FINAL `../renders/overencumbered_401/overencumbered_401_FINAL.mp4` + `_thumb.png`, captions `captions/overencumbered_401.md`. Committed 28 Dec with Enes's OK (1bcd5d2); no verdict on video / sound yet, post date not set.

## (28 Dec 2026) - unpicked_loot_story: "What Happens to RPG Loot You Never Pick Up?" (16:9, 3:38, story by Gemini)
- From 28 Dec Gemini writes all story and structure; Claude builds, reports plot gaps, does not rewrite. Brief: `briefs/unpicked_loot_story.md`.
- `examples/uls_act1-4.py` + `uls_outro.py` on `uls_common.py` (voice-driven act engine: `Lines`, `Act`, `Boss`, `Aud`), 480x270 x4 soft look like
  dungeon_night_shift. 7 voices in `tools/tts/uls.py` (one process at a time: two fill the 8 GB GPU). Living loot = `assets/loot_folk.py`.
- 5 NEW sets: `boss_loot_hall`, `despawn_warehouse`, `loot_therapy_room`, `shop_backroom`, `sunny_item_shop`.
- Render + mix: `python tools/uls_final.py render 7` (resumable 180-frame chunks), then `mix` (-9 dB music duck, per-line report, -14 LUFS, .srt);
  after a fix delete only the chunks it touches in `out/uls/chunks`. `sanity` = first 10 s.
- `uls_common` swaps np.cross for a 3-vector version (frames bit-identical, ~20 % faster). `final_boss.boss` / `dns_common.boss_q`: opt-in `walk_w`.
- FINAL `../renders/unpicked_loot_story/unpicked_loot_story_16x9_FINAL.mp4` + `.srt` + `_thumb.png`, captions `captions/unpicked_loot_story.md`. Committed 28 Dec with Enes's OK; no verdict on sound / jokes yet, post date not set.
- Open plot gaps for Gemini: Gary lies in the boss hall in act 1 but tells the group he was thrown in a swamp; "twelve gold" is 3 coins on the floor.

## (26 Dec 2026, evening) - wrong_path: "Why do RPG players always take the wrong path first?" (story by Claude, text approved by Enes)
- `examples/wrong_path.py` (wrp, 28.17 s): "Look at this idiot" laughs WITH the viewer -> he flees the glowing arrow BOSS: THIS WAY into a DEAD END ->
  5 ice walls while the princess waves -> one-take flight over the bridge: the boss paints that arrow, sits down behind it -> save slot
  SLOT 1: YOU / 61 HOURS / 2% -> CONTINUE -> loops into frame 0. First use of `scenes/snowy_mountain_pass`; NEW `assets/wrong_path_props.py`.
- Voice `tools/tts/shv.py` wpv (speed 1.13) + `tools/tts/wpv.py`, seed 3000; line 07 from pass 1 (1.18), the rest from pass 2.
- GPU memory full (a game is open) -> the VC crawls: `VC_DEVICE=cpu VC_THREADS=4 CUDA_VISIBLE_DEVICES=-1` for vc_whole.py / clip_words.py (~4 min).
- NEW: `FRAMES=a:b` for tools/qa/jump_check.py and PART=qa (ranges in parallel), `PARTS=n` for tools/short_final*.sh (fewer render processes).
- FINAL `../renders/wrong_path/wrong_path_FINAL.mp4` + `wrong_path_thumb.png`, captions `captions/wrong_path.md`. APPROVED by Enes 26 Dec; Enes posts it 27 Dec evening, the next Short is shaped by its first numbers (28 Dec).

## (26 Dec 2026) - barrel_fight: "Why do RPG shops always have so many barrels?" (story by Claude, text approved by Enes)
- `examples/barrel_fight.py` (brf, 28.29 s): insulting "you" narrator (Enes wants the harsh tone, but NOT the Waterfall structure copied; v1 text rejected
  for that). Sword snaps on a barrel -> fists / head / flying kick -> BARRELS: 60 -> the shopkeeper smiles -> sword wall -> CUSTOMER OF THE YEAR ->
  buys a new sword, loops into frame 0. First use of `scenes/item_shop`; NEW `assets/barrel_fight_props.py`.
- Voice `tools/tts/shv.py` bfv (speed 1.25) + `tools/tts/bfv.py`, seed 3000 for all lines, shared pitch -0.69 st.
- FINAL `../renders/barrel_fight/barrel_fight_FINAL.mp4` + `barrel_fight_thumb.png`, captions `captions/barrel_fight.md`. APPROVED by Enes 26 Dec; posted 26 Dec 20:00, weak start (92 YT views at ~17 h, see ANALYTICS.md 27 Dec), read at 48 h.
- QA tip: jump_check / PART=qa on a whole Short take 10+ min in one process; run them as 3-4 frame ranges in parallel.

## (21 Dec 2026) - 3 Shorts for Enes's Mon / Tue / Wed A/B/C test (built end to end, no approvals in between)
- `examples/cheese_pause_dialogue.py` (cpd, MON, 29.96 s) - TEST: NO narrator, 2 in-scene voices: knight = Enes clone +1.5 st (Kokoro
  am_michael 1.25 -> VC), boss = Kokoro am_onyx -2.2 st + gravel + arena reverb, NOT cloned (`tools/tts/cpd_voice.py`). Speakers tied to voices:
  knight mouth/head on his speech envelope, the frozen boss's eyes flare per syllable. NEW set `scenes/volcanic_boss_arena` (+ `pause_grade`),
  NEW `assets/cheese_wheel.py`.
- `examples/stealth_crouch_18s.py` (scr, TUE, 18.12 s) - TEST: ultra-tight runtime, punchline on the cut. NEW set `scenes/snowy_courtyard`,
  NEW `assets/iron_pot.py`, `assets/castle_guard.py` (armour -> polka-dot boxers, forehead arrow).
- `examples/fall_damage_crisis.py` (fdc, WED, 28.83 s) - TEST: accusation opener, no "Why do" in the script. NEW set `scenes/sunset_canyon_cliff`,
  NEW `assets/cozy_campfire.py`, NEW `sh_common.ListPanel` (full-res blue list window; the 360x640 canvas was too coarse for 28-char rows).
- Narrator lines: `tools/tts/shv.py` (cpk = knight lines only via `ONLY`, scv 1.15, fdv 1.28; VC picks: cpk seed 2/3000, scv 04 seed 2, fdv 06 seed 1).
- FINALs `../renders/<slug>/<slug>_FINAL.mp4` + `_thumb.png`; captions `captions/<slug>.md` (rules-filter notes inside). All -14.0/-14.1 LUFS, every
  line >= +18.9 dB over the bed. Own QA 0 issue windows (cpd re-run after the last subtitle move); qa_check: fdc PASS, cpd WARN (frame-0 hook is red),
  scr WARN (18 s duration = the test; white snow in the bottom 15 %).
- 0.8 s popup rule beat the brief's timing twice: scr closing box 16.62 s - end (wind bubble before it), fdc YOU DIED 25.06-25.68 s -> respawn
  before the word "respawn". Not committed yet (CLAUDE.md: commit + push only with Enes's OK).

## (19 Dec 2026) - v2 of the 18 Dec batch (Enes's Gemini fix list) + closing-box band 18-22 % -> 10-25 %
- NEW `sh_common.ChoiceStack`: 3 stacked rows (centred title + `> OPTION A` / `  OPTION B`), ~1.7x font, blue PS1 box at y 10-25 %;
  qa_run checks ChoiceStack against 10-25 % (ChoiceRow still 18-22 %). CLAUDE.md s.4 / s.9.3 + skill updated (Enes OK 19 Dec).
- stp "YOU GOT ONE-SHOTTED:" (box 10.0-19.5 %), chm "UGLY HELMET (+2 DEF):" (8.5-17.8 %, deliberately above 10 % so the lifted bucket clears it),
  wfc "YOU SEE A WATERFALL:" (10-25 %). `voice_subs` strips quoting apostrophes (plus', 'tweak, helmet') but keeps intra-word ones.
- wfc end: wide cut at 29.70 removed; glowing-eyes + speed-lines close-up held to the loop cut at 30.08 (qa_check WARN = the speed lines in the bottom 15 %).
- Everything else locked (voices, SFX, mix, timings, durations 29.62 / 29.71 / 30.08 s). Outputs `../renders/<slug>/<slug>_FINAL_v2.mp4`;
  v1 FINALs untouched + copies in `../renders/_v1_backup/`.

## (18 Dec 2026) - 3 Shorts from Enes's Fri / Sat / Sun brief: skill_tree_phd, character_helmet, waterfall_check (built end to end)
- Scripts on sh_common: `examples/skill_tree_phd.py` (stp), `character_helmet.py` (chm), `waterfall_check.py` (wfc); FINALs via
  `bash tools/short_final_runner.sh <slug> <prefix>` -> `../renders/<slug>/<slug>_FINAL.mp4` + `<slug>_thumb.png`; captions `captions/<slug>.md`.
- NEW sets: `scenes/skill_tree_void` (navy void, 1,566-node cyan web + gold path/keystones, beacons that rise), `starter_courtyard` (dusty ochre,
  cream walls, sage gate), `mirror_chamber` (cream + gold; PS1 mirror = the room copied behind the glass, `reflect(Q)`), `dramatic_balcony` (amber
  sunset), `emerald_waterfall` (emerald cliffs, turquoise pond, WF1 solid rock + causeway, WF2 + cave mouth, `curtain()`), `waterfall_cave` (dim moss,
  WATERFALL CHECK LOG sign). NEW assets: `nerd_props`, `rusty_bucket_helm`, `sunset_princess`, `waterfall_props`. CATALOG.md updated.
- `sh_common.ChoiceRow`: closing box with the options side by side so it fits strictly inside 18-22 % (18.0-21.8 %); old ChoiceBox unchanged.
- Narrator: `tools/tts/shv.py` stv / chv / wfv (am_michael -> Enes clone, seed 3000, one shared pitch -0.55 st), speeds 1.33 / 1.31 / 1.32
  (Kokoro's duration is NOT linear in speed: 1.32 -> 1.33 shortened stv by 1.3 s; measure). VC lines mixed from passes 2 + 3 (see shv.py comment);
  reading-text fixes only ("skill-tree", "Do... you put", "log book", "Then... five minutes").
- QA: PART=qa (STEP=3) 0 issue windows on all three; qa_check PASS (skill_tree_phd 29.62 s, -14.0 LUFS / -1.0 dBTP).
- Committed 19 Dec together with v2.

## (16 Dec 2026, night) - ps1_rainy_town_walk_1h: 60-min 16:9 PS1 rainy town ambient walk (Enes's Gemini brief, built end to end)
- NEW renderer `nightkit/deferred.py`: all triangles rasterised at once with numpy (face id + 1/Z G-buffer, np.maximum.at z-buffer),
  same picture as zrender (0.007 % pixels differ), ~8x faster than render_textured; shading per pixel in the episode script.
- NEW set package `scenes/rainy_rpg_town/` (OAKHAVEN): `route.py` (periodic spline, 814 m closed loop, 7 zones on the brief's
  timestamps, speeds 1.25-1.47 m/s), `town.py` (gate + timber arch + sign + swinging lantern, guardhouse, high street, plaza +
  fountain + stalls, lantern alley + hanging signs, canal + arched bridge, THE SLEEPY SLIME INN + porch, mage tower, hill overlook,
  fillers, horizon), `parts.py` (timber houses, windows as per-pass groups, lamps, stalls, fences, trees, puddles, sign boards),
  `tex.py` (cobble / flag / brick / plaster / shingle / gravel / timber / thatch), `signs.py`.
- Episode `examples/ps1_rainy_town_walk_1h.py`: camera (head-bob with an even step count per loop, smoothed yaw, gentle looks at
  the sign / observatory / rooftops / bench), 6 passes as smooth functions of global time (40 s ramps), per-pixel lantern pools,
  wet sheen, puddle + canal reflections and ripples, fog + rolling height mist, sky with clouds / moon / stars, rain streaks lit by
  the lamps, splashes, eave drips, chimney smoke, halos, window glints, fireflies, mug steam, bloom. Modes: `still`, `seg`, `camcheck`.
  Cameo `examples/rtw_cameo.py` (pass 4): knight + Goblin Bob seated on the porch bench, mugs, sips, Bob's small toast at TPASS 383.4.
- Audio `audio/rainy_town_ambience_1h.py`: procedural (pink/brown noise -> Butterworth filters), footsteps on the heel strikes by
  surface, zone beds by position, -18 LUFS, >6 kHz share ~1e-7. `scripts/qa_check.py` got `--lufs` (default -14).
- Driver `tools/rtw_final.py` (test | all | pass k | assemble | mux | report), thumbnail `tools/rtw_thumb.py` (gate frame T=606),
  captions `captions/ps1_rainy_town_walk_1h.md`. Test clips + tavern audio check in `../renders/ps1_rainy_town_walk_1h/`.
- QA before the full run: camcheck 0 samples < 0.8 m (min 1.09 m), yaw <= 11.6 deg/s, pitch <= 5.1 deg/s, loop seam = one normal step.
- Brief deviations (Enes approved 16 Dec night): look B 480x270 x4 instead of 320x180 nearest, no vertex wobble; no Shorts rules.
- 17 Dec 00:35 FINAL done: `../renders/ps1_rainy_town_walk_1h/ps1_rainy_town_walk_1h_FINAL.mp4` (60:00, 1920x1080, 24 fps, 86400 frames,
  1.89 GB, AAC 48 kHz, -18.0 LUFS, -1.4 dBTP, LRA 6.9). qa_check long PASS (WARN = silent tail = the brief's fade). Full run ~4.7 h
  (7 workers ~0.95 s/frame each, assembly ~23 min). Checked: contact sheet, 10:00 crossfade (both pass files give identical frames),
  cameo visible 36:12-36:21, final fade black. Known small thing: the OAKHAVEN sign aliases for ~1 s while it is ~40 px wide
  (first second of each loop, inside the 10:00 crossfades); readable from then on. Not fixed.
- AUDIO BUG found + fixed 17 Dec: the first hour had brown noise with only a low-pass (breeze, rain_lo) -> energy < 35 Hz that
  K-weighted LUFS barely counts: -18 LUFS on paper, +7.6 dBTP sub-bass swell on the hill every 10 min, wind over the whole pass 6.
  Fix: brown sources band-passed (breeze 80-400, rain_lo inside the brief's 220-1450), master 35 Hz HP, sqrt rain-bed curve (passes
  differ 6.6 LU, was 17), levels set from K-weighted stems (`render(stems=[...])` logs per layer LU + peak per 10 s block),
  master() soft knee above -3 dBFS (479 of 317M samples touched) and refuses > -1 dBTP. LESSON: measure loudness per zone AND
  per pass on the whole loop, and check sample peak, not just integrated LUFS. ffmpeg here has no soxr -> `rtw_final.py mux` uses swr.
- Test clips + tavern WAV in the renders folder re-muxed with the new mix.
- Not committed yet (CLAUDE.md: code/brief/caption files only, with Enes's OK).

## (16 Dec 2026, evening) - punch_true_ending: 16:9 wordless PS1 tribute film for Punch (Enes's Gemini brief, built end to end)
- Real facts checked first: Punch, Japanese macaque, Ichikawa City Zoo, rejected by his mother Jul 2025, orange orangutan plush, died 11 Dec 2026.
- Master `examples/punch_true_ending.py` (3:55 = 5640 frames, look B 480x270 x4, 24 fps; acts = `pte_2d` boot/disc2, `pte_act1` rain, `pte_act2` warm
  days (4 beats, soft dissolves), `pte_act3` sunset, `pte_act5` meadow + outro), engine `pte_common.py` on dns_common (PoemBox = blue PS1 box
  without speaker, y bottom 0.88, CPS 15; full-res glow, low-res bloom, z-tested rain, sun shafts, Mover/keyed, PlushTrack pick-up/set-down).
- NEW assets: `assets/monkey_punch.py` (macaque rig: pink face, big eyes, crest tuft, stub tail; poses sit/sit_hug/stand/stand_hug/wave/show/
  lie_back/curl/climb, gallop(), walk_legs(), alive(), Track; rfree/lfree = one hand leaves the hug), `assets/keepsake_prop.py` (orange
  orangutan plush, no brand), `assets/ps1_fireflies.py` (Swarm drift/rise + glows). NEW sets: `scenes/rainy_courtyard`, `sunlit_sanctuary`,
  `autumn_hill`, `true_ending_meadow`; kit got `terrain()` + `sky_dome()`, textures got `fur`, font got `" [ ]`.
- Music `audio/home_sweet_home_ps1.py`: original SPU-style arrangement of Bishop's 1823 PD melody (notes from Mutopia #435), all synthesised
  (music box, celesta, piano, pan flute, saw strings, FM bells, boot swell), 22.05 kHz -> 44.1 kHz + synthetic hall; F major, act 5 lifts to G.
  Film mix `examples/pte_audio.py` (rain / birds / breeze / crickets / stream, macaque coos, disc click + spin-up, text blips; 163.2-165 silent).
- Render + master: `python tools/pte_final.py` (render_parts x8, two-pass loudnorm -14 LUFS / -1.5 dBTP) -> `../renders/punch_true_ending/
  punch_true_ending_16x9_FINAL.mp4`; thumbnail `python tools/pte_thumb.py`; captions `captions/punch_true_ending.md`.
- Brief changes (reported to Enes): look B instead of 320x180 + vertex jitter (his 11 Dec eye-strain note / PS1 mode rejected 10 Dec);
  macaque-accurate look (pink face, short tail) + the real orange orangutan plush; he never lets go of the plush in Disc 2; no Shorts rules
  (Why-do title, hook text, baits) on a memorial.
- v2 (16 Dec, Enes: background static / hiss): `punch_true_ending_16x9_FINAL_v2.mp4` (v1 kept). Music now rendered at 44.1 kHz float, only a
  2nd-order Butterworth 4.8 kHz LP per bus + hall (no 22.05 kHz stage, flute hiss removed, attack noise band-limited); the 612 note events reuse
  v1's recorded micro-timing/velocity (`audio/home_sweet_home_v1_timing.json`, asserted). Mix: rain 250-1600 Hz Butterworth, -10 dB vs v1;
  breeze (acts 2, 3, 5) 4th-order LP 450 Hz at -28.0 dBFS in the master (`WIND_CAL`); stream 300-1400 Hz. >6 kHz band: rain -14 dB, evening -14 dB.
  Same picture (out/pte_video.mp4). Re-master: `python tools/pte_final.py --skip-video`.
- v2 picture (16 Dec, Enes's 6 geometry notes; audio track copied bit-exact from the clean-audio v2, packet MD5 equal; old v2 kept as
  `_FINAL_v2_audiofix.mp4`): only `pte_act2.py` + `pte_act5.py` changed (shared modules untouched -> unchanged parts are pixel-identical).
  Act 2: walk ends in front of the bench, turns, up-then-across hop onto the seat (same T_HOP for the SFX); fence: plush stays seated on the
  grass during the 89.5-98.5 wave, crouch pick-up into a chest hold (PlushTrack, no snap); visitors mesh-grounded, one plain wave each, child
  moved between the adults. Act 5: wake pose fully on its side, body mesh-grounded + contact shadows (all 4 monkeys), sits by 3:07.5; play beat
  = 4 monkeys hopping round a flower patch (blend in/out, waves), gallop blends in with speed; final skip 0.28 -> 0.1 m, leaning forward.
  Only parts 705/1410/2115/4230/4935 re-rendered (v1 parts in out/v1parts/), concat + `-c:a copy`. Checks: verify_v2_t56/96/204/219.png.
- Not committed yet: waiting for Enes's OK (CLAUDE.md: code/brief/caption files only, with his approval).

## (16 Dec 2026) - wrong_class_loot: "Why do RPG bosses never drop loot for your class?" (Enes's brief, built end to end)
- `examples/wrong_class_loot.py` (prefix wcl) on sh_common; NEW set `scenes/boss_vault` (charcoal tiles, black obsidian pillars with gold rune
  bands, red banners, gold braziers, boss pedestal, glowing EXIT in the right wall, backstage hatch hole behind the pedestal); NEW assets
  `assets/mythic_loot_beam.py`, `assets/pink_wizard_wand.py` (+ taped gold glow-stick), `assets/goblin_hatch.py` (hinge on the pedestal side,
  toxic-green shaft + ladder), `assets/vault_props.py` (TRASH bin, easel whiteboard, red potion, spinning hourglass, hologram inventory, greatsword).
- Story: frame 0 beam + boss crumbling + catch -> MYTHIC WAND / REQ: 99 INT / YOUR INT: 1 -> rewind whip behind the pedestal: Bob kicks the
  glowing greatsword back down the hatch, takes a pink wand out of the TRASH, duct-tapes a gold glow-stick on it -> ANTI-PLAYER PROTOCOL board
  -> present: throw, walk off, freeze, head turn, WHAT IF I ROLL A MAGE?, sprint + dive -> 4 potions out (narrator: three), LVL 98 WAND /
  STASH: 99/100 FULL -> wide: knight frozen + hourglass, boss sits up, high-fives Bob, takes a coffee, both stroll to the EXIT; choice box.
- Narrator `tools/tts/shv.py wcv` (Kokoro am_michael, SPEED_OF wcv = 1.26 because 10 lines must fit ~31 s; trimmed wording, see the rules-filter
  notes in captions/wrong_class_loot.md). VC lines 01-02 + 04-10 from one pass, 03 from a second pass (both seed 3000; kept in tts/wcv_vc2_keep/).
- ChoiceBox got an opt-in `cursor_only=` (one blinking '>' on option A); default unchanged for older episodes.
- QA: PART=qa clean except the choice box 17-23 % (centred on 20 %); jump_check: throw + sprint windows allowed (real speed), rest <= 0.19 m/frame.
- Not committed yet: waiting for Enes's OK (CLAUDE.md: code/brief/caption files only, with his approval).

## (14 Dec 2026, morning) - Enes's fix list for the 3 new Shorts + runner knight OFF
- CLAUDE.md s.11: the bottom runner knight (`scripts/progress_bar.py`) is OFF by default until Enes says otherwise (`RUNNER=1` re-enables it in
  `tools/short_final_runner.sh` / `short_repart.sh`); the nightkit-short skill notes the same.
- quicksave_impulse: no 3D re-render, the pre-overlay `out/qsi_video.mp4` re-mixed without the runner (32.12 s).
- side_quest_addict: rod hand 8 cm further out (`ROD_OUT`) + pole tilted 18 deg outward (`ROD_TILT`) outdoors, YANK/SHOW hands further out
  and SHOW lower, QUEST LOG card moved up to y 10-35 % (tighter rows), closing cam SH_MAP lowered (y 2.7 -> 1.6), LOOK nod 0.5 -> 0.22,
  straw hat tipped back in the closing shot (`straw_hat(P, tilt=...)`, `HAT_BACK`); full re-render, 29.92 s, QA PASS.
- dialogue_skipper: first line `lead=0.19` (speech 0.10 -> 0.19 s, the 'H' clears the 0.0 s sting; DUR unchanged 28.75), DID YOU UNDERSTAND
  box y0 0.30 -> 0.135 (13.5-29 %); full re-render.

## (13 Dec 2026, evening) - 3 new Shorts from Enes's brief: quicksave_impulse, side_quest_addict, dialogue_skipper
Enes's spec (no approvals in between): `../renders/<slug>/<slug>_FINAL.mp4` + `<slug>_thumb.png` + `captions/<slug>.md` for all three.
- quicksave_impulse (32.12 s): new set `scenes/village_square` (bright day), assets cube_chicken, tavern_cat, save_floppy, village_folk
  (FARMER/MAID/BAKER/ELDER/SMITH, round shield, hammer, purple-gold epic_sword); baits SAVE #2 -> #4, VILLAGE PROTOCOL board, choice box.
- side_quest_addict (29.92 s): new set `scenes/apocalypse_pond` (red sky + turquoise pond, burning castle, boss hill) + obsidian_lava_bridge
  as the boss room (gold flash wipe); assets fishing_gear (straw hat, rod/golden rod, float, camp chair, rusty boot, wristwatch, meteor, map_tex '?');
  hill boss = dns_common.boss_q scaled 1.5x; baits PLAYTIME 420:19 vs "forty-two hours", QUEST LOG, choice box.
- dialogue_skipper (28.75 s): new set `scenes/arcane_library` (+ sunlit courtyard at COURT_O), assets library_props (WIZARD, scroll, giant X
  button, 3x book, held map); baits X MASH 97 98 99 101, readable "...THE FINAL BOSS IS YOUR DAD." (1.0 s), choice box. Font got '&'.
- Narrator: brief asked clean US English -> `tools/tts/shv.py` qsv/sqv/dsv use Kokoro am_michael (KVOICE) -> same ChatterboxVC Enes clone
  (seed 3000, one pass) -> one shared pitch (-0.42 st). Beats are tied to the spoken words (`word_t`, voice_words.json).
- Tools: `tools/short_final_runner.sh <slug> <prefix>` (short_final + <slug>_thumb.png + qa_check; runner knight only with RUNNER=1, off since 14 Dec), `tools/short_repart.sh`
  (re-render some of the 7 parts, then concat + mix + QA; runner only with RUNNER=1), jump_check accepts JUMP_ACTORS()/JUMP_ALLOW from the episode.
- QA: qa_check quicksave WARN + dialogue WARN = bottom 15 % in the last 5 s is the knight's white armour / sandstone (no text), side_quest PASS.
  sub_place misses faces under the straw hat (z-test) -> side_quest 01-04 subtitle heights set by eye. Choice boxes are centred on 20 % (0.16-0.24).
- Not committed yet: waiting for Enes's verdict (CLAUDE.md: commit + push code/brief/caption files with his OK).

## (11 Dec 2026, evening) - tight loop ends for the 3 FINALs (Enes: hooks, voice, mix, BUDGET CUT, tavern cut 100 % approved)
- No padding to 31.0 s any more (new CLAUDE.md s.1 rule): `sh_common.place_voice_tight` -> 07_loop starts 0.35 s after the last word of
  06_payoff, the video ends ~0.12 s (<= 0.15, frame-rounded) after the last word; DUR comes from the voice. `measure=True` (escort) takes
  the real word edges from the clean clips (-40 dB of peak) instead of the nominal 0.08 s pad.
- prison_start_FINAL 28.25 s: QUEST card 23.55-24.85, question 25.65 (2.6 s on screen), the push onto NEW GAME STARTS HERE now 24.7-25.6
  (new SH_SIGN_A) so the sign is under the 18-22 % band before the question shows (it overlapped in the first 0.5 s before);
  line 06 subtitle split by time 0.70 / 0.74 / 0.78 / 0.50 ("god" under the sign) from `tools/qa/sub_place.py --table` (LineY now takes
  [(from t, y), ...] inside one line). Gap 0.34 s, tail 0.13 s (measured). Own QA every frame: only box-edge touches (3.29/3.58 line 02,
  unchanged + approved; 22.54 one glide frame, "hero" beside the knight's head). qa_run skips face/bottom checks for '3D ...' boxes
  (tavern's crate label decal is only for the subtitle test).
- tavern_rats_FINAL 29.83 s: only DUR (cut 26.95, question 27.0 = 2.83 s). Gap 0.34 s, tail 0.12 s.
- escort_speed_FINAL 29.62 s: question on 2 rows `WORST ESCORT MISSION` / `IN GAMING?` (22 % side margins) at 26.75 (2.88 s), the pull back
  26.35 -> DUR-0.25, music pad + whoosh moved. Gap 0.35 s, tail 0.145 s.
- qa_check: tavern PASS, escort PASS, prison WARN (bottom 15 % = the knight's white armour at the bottom of the sign shot, false positive).

## (11 Dec 2026, afternoon) - FINALs of the 3 batch Shorts: new 0:00 hook texts + clone narrator + word-pop subtitles
Enes's spec (no approvals in between): `../renders/<slug>/<slug>_FINAL.mp4` (+ `.srt`, `_qa.json`, `_qa_sheet.png`) for prison_start,
tavern_rats, escort_speed; all 31.0 s, 1080x1920, -14.0/-14.1 LUFS, TP -1.1/-1.5 dBTP, dead end 0.00 s, every line +14.4..+22.2 dB over the bed.
- 0:00 hook text (new CLAUDE.md s.2 rule: max 2-4 words / 2 lines): `JAIL AGAIN?!`, `LVL 1: 5 RATS`, `WALK: 2.0` / `NPC: 3.1`.
  Closing questions on 2 rows inside the 18-22 % band (sh_common.BigText got `gap`). YouTube titles in `captions/<slug>.md` = Enes's.
- prison: BUDGET CUT stamp now slams at 17.4 and the clipboard shot holds still to 19.6 (clones 19.85/20.3/20.75, step 21.95, cameras moved).
  tavern: no glide up through the wooden floor - hard cut at 26.95 to the board, slow push back onto frame 0's framing (loop), warm wash removed.
  escort: only the hook text + one bug fix: the 22.1-22.75 camera glide went straight through the NPC's hat (22.38 s, also in the no-voice
  version) -> `orbit` round him (>= 0.95 m from the NPC, >= 1.35 m from the knight).
- Narrator = Enes clone, ONE voice: `tools/tts/shv.py` (Kokoro bm_george, speed 1.20 / same pitch + gain for every line, no stress) ->
  `tools/tts/vc_whole.py <psv|trv|esv> --seeds 1 --lead 0.4 [--sil 0.4]` (seed 3000 only, one pass per video; `--lead` fixes the swallowed first
  word) -> `shv.py pitch` (ONE -1.11 st shift for all 21 lines, every line within 0.83 st of the target) -> `projects/<slug>/audio/voice_raw/` ->
  `scripts/voice_pipeline.py` (pad 0.08, -9 dB ducking, -14 / -1). VC slips fixed only through the Kokoro reading text (punctuation).
- Placement + subtitles: `sh_common.place_voice` (anchors per episode, gap >= 0.15 s, last line ends 0.12 s before the loop),
  `tools/tts/clip_words.py <slug>` (Whisper word times on the clean clips), `sh_common.voice_subs(line_y=...)` (word-pop, height per line),
  `tools/qa/sub_place.py <script>` (finds the height per line with no face / 2D box under the words). One-shot: `bash tools/short_final.sh <slug> <prefix>`.
- QA: own QA (PART=qa) prison 0 / escort 0 / tavern 1 (near-plane at 7.83 s = inside the black hatch dive, invisible); qa_check escort PASS,
  tavern PASS, prison WARN (bottom 15 % at 28.5-30.9 s = the knight's white armour, same false positive as the no-voice version);
  `scripts/qa_check.py` frame-0 title test now counts the house yellow too (it drops under luma 180 after the VHS pass).
- Open: Enes's new first lines do not speak the title question (CLAUDE.md s.2 still asks for it); tavern / escort titles are > 60 characters.

## (11 Dec 2026, morning) - Batch: 3 no-voice Shorts + 3 sets + characters + catalog v2 (+ Crash Court pilot in its own repo)
Enes's Gemini batch brief (5 jobs, no approvals in between). Progress log: `BATCH_PROGRESS.md`.
- Shared 9:16 engine `examples/sh_common.py` (imports dns_common read-only: 180x320 x6, ps1 dither, CamPath, Frame3D, decals, Actor, Mix;
  BigText / Card / label_at HUD, write_timings, make_thumb, qa_run = face boxes + popup gaps + question band + bottom zone + near plane)
  + driver `tools/render_short.py` (parallel parts, two-pass loudnorm -14 / -1, qa_check, thumbnail).
- `examples/prison_start.py` (dungeon_prison, green) -> `renders/prison_start/prison_start_no_voice.mp4` 31.0 s; `examples/tavern_rats.py`
  (tavern_inn + its cellar, amber) -> `renders/tavern_rats/..._no_voice.mp4` 31.0 s; `examples/escort_speed.py` (moonlit_courtyard, navy)
  -> `renders/escort_speed/..._no_voice.mp4` 31.0 s. Each: `projects/<slug>/timings.json` (7 narrator slots + suggested lines),
  `renders/<slug>/thumbnail.png`, `captions/<slug>.md`. NO narrator yet: record one take per slot, then scripts/voice_pipeline.py --project <slug> (--mix).
- New assets: hero_clone, tutorial_rat, tavern_keeper, escort_npc, town_guard. New sets: snowy_mountain_pass, save_crystal_shrine,
  boss_waiting_lobby (+ tools/scene_catalog.py v2 -> renders/catalog/catalog_overview_v2.png, tools/cast_catalog.py -> cast_v2.png); CATALOG.md v2.
- Crash Court (job 5) lives in its own repo `Documents/traffic-shorts` (engine/, assets/vehicles.py, scenes/roads.py, pilot01_left_turn).
- QA added: `tools/qa/jump_check.py <slug>` (head + wrists > 0.15 m/frame). It caught yaw snaps (dns_common.Walker starts a move from the
  previous move's heading, not the facing after a `faces` turn; a yaw switch without a blend) -> fixed with explicit yaw blends + longer pose blends.
- Lessons: iron_cell_door u > 0 swings INTO the cell; keep cameras off the line through a character standing at the foot of stairs (near plane);
  a twist sign must stay out of every shot before the reveal (check each camera's background wall); thumbnails get their own composition.

## (10 Dec 2026, night) - Production infrastructure: voice pipeline, auto pre-QA, 5 new modular sets
- `scripts/voice_pipeline.py`: raw takes (wav/m4a/mp3/ogg) -> PS1 narrator chain (hp 90 / lp 7500, acompressor, dynaudnorm), trim with
  >= 0.06 s pad + 0.015 s fade (soft tails followed to -50 dB), pauses squeezed to 0.40 s (never < 0.08), ffprobe vs `projects/<slug>/timings.json`
  (> 1.0 s -> new "dur" suggested). `--mix --video`: -9 dB ducking, voice-over-bed per line, two-pass -14 LUFS / -1 dBTP, `.srt` (not burned).
- `scripts/qa_check.py <mp4> --mode short|long`: resolution/fps, length (short 28-35, > 37 FAIL), audio, ebur128 LUFS + TP, dead end,
  frame-0 motion + title (short), bottom 15 % text in the last 5 s (short), 4x4 MM:SS sheet `<video>_qa_sheet.png` + `_qa.json`; exit 1 on FAIL.
  Calibrated on Potion Hoarder v3 (PASS) and the DNS final (WARN: 0.88 s silent tail, fine for long-form).
- 5 new sets (`scenes/tavern_inn`, `dungeon_prison`, `moonlit_courtyard`, `item_shop`, `hud_control_room`) + 15 assets + shared `scenes/kit.py`
  (geometry, text decals, CAMS presets, `render_still`); previews `renders/catalog/` via `tools/scene_catalog.py`; index `scenes/CATALOG.md`.
- ffmpeg-skill (kajisho5, v4.31.0) was already in `.claude/skills/ffmpeg-skill`; `python3` on this PC is the Store stub -> use `python`.

## (10 Dec 2026, evening) - Dungeon Night Shift: first 16:9 long-form episode (no narrator yet)
- Enes's Gemini brief "What Happens Inside an RPG Dungeon When You Quit the Game?" - fully automatic, no approvals in between, NO TTS narrator and
  NO narrator subtitles (Enes records the narrator later = Stage 3). 5 acts, 16:9 320x180 x6 = 1920x1080, 24 fps, textured clean look.
- Code: `examples/dns_common.py` (engine: Timeline from `projects/dungeon_night_shift/timings.json`, CamPath, PS1 DialogBox / Menu + 8-bit blips,
  world text decals, Mix with stems), `examples/dns_act0..4.py`, thumbnail `examples/dns_thumb.py`, driver `tools/render_dns.py`.
  New sets `scenes/backstage_breakroom.py`, `scenes/dev_void.py`; lava bridge + staff_wall / secret_door / door_glow / niche (opt-in).
  New assets: clay_pot, wall_chicken, ice_pack, coffee_mug_boss, skeleton_steve, iron_dagger_pile, tpose_villager, potion_crate, goblin_clipboard,
  night_shift_props. `final_boss.boss` got opt-in `sit=` and `sword=None` (defaults unchanged).
- Renders `renders/dungeon_night_shift/` (act0_cold_open .. act4_new_game, preview_full_no_voice, thumbnail_16x9.png, report.json); packaging
  `captions/dungeon_night_shift.md`.
- 11 Dec: look B (DNS_LOOK=soft, default) after Enes found A eye-straining; 4 fixes (act0 door push-in, act1 pot in front of the worker,
  act3 taller door wall + silver daggers, act3 bip loop removed). Stage 3 DONE with Enes's own 13 recordings: tools/tts/dns_voice.py (chain + trim,
  slots fitted -> 232.85 s), tools/tts/dns_words.py (Whisper), tools/dns_final.py -> `dungeon_night_shift_FINAL_1080p.mp4` (-14.0 LUFS / -1.0 dBTP)
  + `dungeon_night_shift.srt` (mishearings fixed by hand, see FIX). Chapters 0:00 / 0:29 / 1:15 / 2:09 / 2:59. Enes posts it on 11 Dec evening.
- Stage 3: set each narrator segment "dur" in timings.json to the recorded length, `python examples/dns_common.py timings`,
  `python tools/render_dns.py --acts <touched>`; remix the stems `out/dns<k>_{bed,mus,fx,ui}.wav` with the voice (music is pre-ducked -6 dB in the slots).

## (10 Dec 2026, afternoon) - Potion Hoarder v1 (first Gemini brief, first textured episode)
- "Why do RPG players never use their best potions?" brief `briefs/potion_hoarder.md` (Enes's Gemini spec + rules filter + 10 titles),
  scene `examples/potion_hoarder.py`, new modular set `scenes/obsidian_lava_bridge.py`, props `assets/mega_elixir.py` + `assets/moldy_apple.py`,
  voice `tools/tts/ph.py` (Enes clone; line 2 "follows one sacred rule"; 1_0 = vc_pick seed 5). Font: '(' ')' glyphs added.
- `renders/potion_hoarder/why_do_rpg_players_never_use_their_best_potions_v1.mp4` 31.04 s, -14.1 LUFS, -1.6 dBTP, check 12/13 (WARN = like
  toast in/out); every line >= +13.9 dB over the beds; `PART=qa` clean (faces, 18-22 % band, popups, near-plane, camera).
  Thumbnail `thumbnail_en.png` (CAM_OVR noted in captions), packaging `captions/potion_hoarder.md` (s.5, 5 blocks).
- **v2 (Enes's 6 QA notes via Gemini, rest untouched)** `..._v2.mp4` 31.54 s, -14.4 LUFS: one-pass VC narrator (`tools/tts/vc_whole.py` +
  `ph.py build vcg`, "two voices" fixed), voice at 0.10 s, sign fully in frame, stamp top right after the credits (like toast dropped for
  this episode), pixel-font question, bottle glints. Details at the end of `briefs/potion_hoarder.md`.
- **v3 (Enes's own voice)** `..._v3.mp4` 32.71 s, -14.3 LUFS / -1.0 dBTP: `tools/tts/voice_raw.py` (his FFmpeg chain + dead-air squeeze +
  atempo 1.214 + word-based sentence cuts), `VOICE=phr`; snap whip to the boss. Raw takes in `../hoarder/` (not in the repo). **APPROVED: Enes posts v3 on 10 Dec at 20:00** (read at 48 h, ~12 Dec 20:00).
- Lesson: run `PART=...` from the repo root (OUT='out' is cwd-relative; from examples/ it writes examples/out).

## (10 Dec 2026) - textures by default, PS1 mode test, new section 5, Codex retired
- Posted: **Boss Heal v2** and **Marcel v2** (Enes, by 10 Dec) - waiting for the 48 h numbers. Crash Court: warm-up continues, no render yet.
- **Rules:** CLAUDE.md s.5 replaced by Enes's "ZORUNLU THUMBNAIL VE PAKETLEME ÇIKTISI" (thumbnail: no spoiler, 3-6 word hook, middle 60 %
  safe frame, grid variety; captions file = 5 blocks incl. IG/TikTok caption + thumbnail concept note). s.7: no brand tag, EN thumbnail only.
- **Codex retired** (Enes): Claude does story check, assets, build, render. Stories come from Enes via Gemini -> rules filter as before.
- **PS1 mode test** (`nightkit/ps1.py` ps1render: vertex snap, affine textures, Gouraud, 135x240 option; demo `examples/ps1_mode_demo.py`,
  clips in `renders/ps1_mode/`): Enes kept our cleaner picture -> NOT used.
- **NEW DEFAULT - hand-drawn material textures** (Enes, 10 Dec): `nightkit/textures.py` (15 pixel-art 32x32 maps: wood, bark, grass, dirt,
  stone, rock, canvas, cloth, leather, metal, bone, skin, slime, pine, membrane; they multiply the face colour, palette unchanged).
  New shorts render with `nightkit.ps1.render_textured` (same call/returns as zrender; identical picture + textures; ~2x slower).
  Faces with `q['mat']` get textured: `hd.human` tags itself from its spec, the series knight (`quest_egg_assets.knight`) re-tags steel
  as metal; tag everything else in the asset code (`textures.tag` / `tag_nearest`); static set = layer 0 (world UVs, pattern runs on).
  Old scripts are unchanged (zrender ignores 'mat'). Test clip: `renders/ps1_mode/final_tex.mp4` / `compare_now_vs_textured.mp4`.
- Next: Enes sends the new episode brief (Gemini story) -> rules filter -> build with textures.

## (8 Dec 2026, morning) - Boss Heal v2 + analytics reads
- Boss Heal v2 (Enes's 2 fixes, rest unchanged): like toast +0.8 s (`CTA_T`), now 23.2-24.7 s after the PAIN RELIEF tag ends (22.8 s);
  last line -> "Just stop and ask yourself..." (only `tts/bh2_src|vc/7_0.wav` regenerated, vc_pick seed 3000 heard exactly; lines 1-6
  byte-identical), word-pop highlight POTION -> ASK. `renders/boss_heal/why_do_final_bosses_let_you_heal_mid_fight_v2.mp4` 30.92 s,
  -14.1 LUFS, -1.4 dBFS peak, every line >= +18.9 dB over the beds; PART=qa = only the toast's slide-in frame. v1 voice backup in
  `../scratch_old/bh2_v1_backup/`. Thumbnails + captions unchanged (they never quoted the last line). Waiting for Enes.
- Analytics 8 Dec: Village Loot stalled (YT 267, 18 engaged; IG 2,336 flat). Gorm (Not Past the Line) best of 3: YT 1.0K / 36 % TR /
  34.5 % stayed / 0:27 of 0:47; IG 2,410, skip 19.4 %, avg 42 s of 47. 0 shares on all three (see ANALYTICS.md).

## (7 Dec 2026, late evening) - Boss Heal end line kept, Marcel packaging
- Boss Heal: Enes asked if the end line sounds cut; measured: "potion" is complete (decays by 31.1 s), only the flat tone reads final.
  Enes: keep it as is. v1 stands.
- Marcel (invisible_wall): new EN + TR thumbnails (17.0 s frame, "THE INVISIBLE WALL / IS A GUY", "GÖRÜNMEZ DUVAR / ASLINDA BIR ADAM"),
  captions refreshed with 10 Why/What-if titles + A/B options + TR block (54b060c). Flagged: 39.3 s > 38 s cap and the first line
  does not ask the title question (7 Dec data rules) - re-cut only if Enes asks.

## (7 Dec 2026, evening) - Boss Heal v1 rendered from Enes's second-by-second spec
- "Why do final bosses let you heal mid-fight?" brief `briefs/boss_heal.md` (Enes's spec + rules filter), scene `examples/boss_heal.py`
  (imports final_boss arena / knight / boss + the skip_speech_v2 cape; one take, the only cut is the loop), voice `tools/tts/bh2.py`
  (Enes clone narrator via Kokoro -> ChatterboxVC; NOT `tools/tts/bh.py` = the posted Boss Waits voice, kept untouched).
- `renders/boss_heal/why_do_final_bosses_let_you_heal_mid_fight_v1.mp4` 31.25 s, -13.9 LUFS, -1.5 dBTP, check 12/13 (WARN pops = head twist,
  word pops, like toast in/out); voice at 0.08 s, sentence gaps 0.06-0.16 s, beats +0.25..+0.62 s; every sentence >= +14 dB over the beds.
- QA: `PART=qa` (Enes's 4 rules per frame: 2D vs boss face box, question band 18-22 %, near-plane >= 0.75 m, camera accel) = clean except the
  like toast's first slide-in frame; `tools/qa/scene_qa.py` no issues; critique round 1 in `reviews/boss_heal.md`.
- Changes vs spec: the payoff is staged from the boss's front-side (a back view made the pale horns read as raised arms), the stat card is 3 rows
  (no '|' glyph, one row too wide), the closing question is one row (2 rows spilled to 16.6-23.7 %), POTIONS counter + "+100 HP" for the cheese.
- New tool `tools/tts/vc_pick.py` (VC seeds + Whisper pick, `--pull` hears it after ss.build's pitch pull, which had turned "Why" into "I").
- Thumbnails `renders/boss_heal/thumbnail_en.png` / `_tr.png`, captions `captions/boss_heal.md`.

## (newest) (6 Dec 2026, noon) - 46-short review, new rules (CODEX_RULES section 8)
- #4 `briefs/invisible_wall.md` "Marcel" ("Why do invisible walls exist?") APPROVED 6 Dec night (story Claude + Enes): the wall is Marcel
  the mime, the map behind him is unfinished, the castle is a cardboard flat; player habits (gap, jump spam, forum glitch, bomb); twist =
  Marcel leans on his own wall. Narrator = **Enes clone**, A/B card again. Codex kit job in WORKING.md; then Claude builds (`tools/tts/iw.py`).
  Kit committed `[codex]` (2fd6550). **Draft v1 rendered 6 Dec night** `renders/invisible_wall/why_do_invisible_walls_exist_draft_v1.mp4` (39.5 s, 1.1x; scene `examples/invisible_wall.py`, voice `tools/tts/iw.py` Enes clone from tts/sp_refs/N_en.wav, thumbnail + `captions/invisible_wall.md`); waiting for Enes.
  **v2 (Enes: v1 ending felt unfinished -> ending B):** Marcel on break, the knight runs through, the castle falls on him; `..._draft_v2.mp4` 39.3 s; absurd captions for strangers; waiting for Enes.
- Enes's Fast Travel + Lost and Found screenshots -> mirror pair: YT dies when first shown to Turkey (FT 93 % TR, 116 views), lives when US (LF 52 % US, 1.1 K); IG ranks them the other way. Enes confirmed: every dead YT video had Turkish viewers.
- Big picture in ANALYTICS.md: 46 Shorts, median 1.1 K, max 3.7 K; no shares / comments / subs. Enes: "apply it" -> CODEX_RULES section 8: EN posts only 01:00 TR, 10 title candidates per brief, player-habit topics (>= 2 of the test), series knight every episode, <= 40 s, one build day + one revision round.
- #3 `briefs/pause_freeze.md` "Hold Still" APPROVED 6 Dec; Codex kit committed; **v1 FINAL 6 Dec evening (Enes: "güzel olmuş", but worries it lacks pull), posting 7 Dec 01:00** `renders/pause_freeze/why_do_enemies_freeze_when_you_pause_v1.mp4` (36.6 s, 1.1x; voice `tools/tts/pf.py` Betul clone, scene `examples/pause_freeze.py`, thumbnail + `captions/pause_freeze.md`); read at 48 h (9 Dec ~01:00): A/B comment count, stayed %, 0:05/0:10 retention, top region; Gorm / Tibs / Help Yourself region % still to read.

## Working agreement
- Posted videos are never re-edited or re-uploaded.
- New videos use the latest observations (ANALYTICS.md sections 9–10): big, close, moving character in frame 0; story starts within ~6 s; no silent stretches; a payoff at the end. Observations, not rules.
- One video per day on YouTube; check stats at 48 h.
- Rendered videos are NOT in the repo (`deliverables/`, `*.mp4` ignored); Enes keeps them on his PC.
- Save tokens: batch feedback into one message, approve a short plan before big changes, only re-check changed scenes.

## Setup in a new container (gitignored, so it is gone)
```bash
pip install scipy soundfile kokoro-onnx
mkdir -p tts/v3 && cp tools/tts/scripts/v3.json tts/v3/script.json   # face_track.py (the woman) reads it at import
mkdir -p tts && cd tts && for f in kokoro-v1.0.int8.onnx voices-v1.0.bin; do curl -sSL -o $f https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f; done; cd ..
python tools/tts/<fb|lr|gf|sz|ap|ap15|cd|cp|um|cb|gb|mc|mc2|lh>.py      # regenerate the voice lines a script needs
```
(For Final Boss B also run A's `PART=audio` first; same for Guard Forgets B.)

## Newest (5 Dec 2026) - Not Past the Line DRAFT v2 (Enes's notes on v1) + analytics read
- Enes on v1: "the shield floats in every scene"; "too rushed, the lines come back to back"; render at 1x. Story structure liked.
- v2 `renders/gorm/why_do_enemies_give_up_chasing_you_draft_v2.mp4` (phone `gorm_draft_v2_phone.mp4`): 47.0 s at 1x (above the 40 s rule,
  Enes chose the test), -14.4 LUFS, -1.5 dBTP, check 10/11 (WARN = word pops), voices >= +12.5 dB over the beds.
  - Shield strapped to the LEFT FOREARM of the posed rig (`shield_state(t, P)`); left-arm targets for the ground scoot, poke crouch,
    taunt (shield out to the side), dive and the bonk (the arm shoves it into Gorm's nose). Frame-by-frame shield/body check clean
    (only 1-voxel grazes).
  - Pauses: `RT(x)` in gorm.py shifts every v1 time; 9 tight gaps opened to >= 0.55 s (0.4 s same speaker) - actions spanning a gap
    run longer, nothing freezes. Meadow wind bed raised so the pauses are never dead silent; Mama cue runs to the toss.
- Analytics 5 Dec (Codex uploaded): Skeleton Archer 59.6 % stayed / 3.1 K (best since Loading Tips), Village Respawn 49.3 % / 1.1 K
  with a 3-12 s cliff (ANALYTICS.md). Tibs + Help Yourself: Enes says ~200 views; read their Studio screens at 48 h.

## Newest (4 Dec 2026 night) - rules test: six topics picked; #1 Not Past the Line DRAFT v1 rendered (waiting for Enes); #2 Ten Potions brief approved
- Six topics (Enes): enemies give up chasing (Gorm + Mama), shop before the boss (merchant = the boss), enemies freeze on pause, invisible
  walls (a mime), dragons sleep on gold, wizards in tall towers. Briefs written WITH Enes one at a time (list in WORKING.md notes).
- #1 `briefs/gorm_line.md` -> Codex kit `examples/gorm_*.py` ([codex] 31324c2) -> `examples/gorm.py` (one take; smooth_switch for all three
  characters; Mama's pinch drives the hanging knight; toss loop = the chase at tau = t - DUR), voice `tools/tts/gorm.py` (K + Gorm = Enes
  clone, Mama = Betul warm take -2.5 st; line 04 -> "I can't. Not past the line."). Draft `renders/gorm/why_do_enemies_give_up_chasing_you_draft_v1.mp4`
  36.7 s, -13.3 LUFS, -2.0 dBTP, voices >= +14 dB over the beds; phone copy `gorm_draft_v1_phone.mp4`; thumbnails EN/TR, `captions/gorm.md`.
  QA: body_qa / overlap_qa run + fixed (kiss, lift, club, boulder, soup arm reach); left = grip contacts, Mama's pinch on the collar.
- #2 `briefs/boss_shop.md` "Ten Potions" approved (story: Claude + Enes, assets and audio kit: Codex, build and render: Claude). Kit delivered 5 Dec; see `briefs/handoffs/BOSSSHOP_HANDOFF.md`. **v2 FINAL 5 Dec night** `renders/boss_shop/why_do_dungeons_have_a_shop_before_the_boss_v2.mp4` (Enes: "güzel olmuş"; v2 fixes his 2 voice notes: natural merchant voice = K ref + 2 st formant-preserved, "Nice" no longer "Nis"; posting 6 Dec 01:00, Gorm 5 Dec 21:00) (42.7 s, 1.1x master = Enes's choice; voices `tools/tts/bs.py`, scene `examples/boss_shop.py`; thumbnails EN/TR + `captions/boss_shop.md`). Next with Enes: story #3 (pause freeze).
- POSTING (Enes, 4 Dec night): Tibs (torches) 4 Dec 22:00, Help Yourself (village loot) 5 Dec 01:00. Read both at 48 h (YT stayed %).
- Open when Enes is back: his verdict on the Gorm draft v1 (sound, "Gormy", muted first 10 s); Codex's Ten Potions kit; story #3 with Enes.

## (was newest) (4 Dec 2026 midday) - Help Yourself APPROVED (Enes: "Güzel olmuş kanka eline sağlık"): draft v1 = final
- `renders/village_loot/why_do_villagers_let_you_loot_their_houses_draft_v1.mp4` (37.5 s at 1.2x, -13.3 LUFS, -2.0 dBTP; check.py 11/13: script length =
  the 1x/1.2x false alarm, frame pops = UI / flash / shake), phone copy `help_yourself_draft_v1_phone.mp4` sent. Script `examples/villageloot.py`
  (one take: cottage -> street loot run -> child's room -> rain-cloud wipe -> mirror loop in the cottage). Key stills approved by Enes before the render.
  Changes vs brief: line 04 split into "Mine." (amulet) / "Mine." (cheese) / "Also mine!" (the chicken); S6 + S7 in the CHILD'S ROOM (he tries to put
  the doll back on the table -> CANNOT DROP; the woman walks in, the old heroes march past the door); Millbrook's well removed (blocked the cottage door).
  QA: body_qa / overlap_qa run and fixed (man sits up in bed, chicken out of the actors, smooth pose switches); left = intended contacts (chair, table,
  hands on items), the fast pot throw, the seated hiccup foot alarm, the seat switch hidden in the 0.3 s cloud plateau.
  Thumbnails `renders/village_loot/thumbnail_en.png` / `_tr.png`, captions `captions/village_loot.md`.
- Rules (Enes 4 Dec): Codex's visual storytelling test = `briefs/CODEX_RULES.md` section 7 for the NEXT SIX new shorts (Help Yourself not counted);
  IG = note only; one take, no hard cuts. ANALYTICS.md has the test table. After the 6th: review the rules with Enes.

## Earlier (4 Dec 2026) - Tibs APPROVED ("çok tatlı olmuş, sesler de güzel video da"); Help Yourself = next build
- Both stories written WITH Enes in the morning: `briefs/dungeon_torches.md` v2 (Tibs) + `briefs/village_loot.md` v2 (Help Yourself: sick villagers heal
  as the knight weakens, open doors, old heroes leave, mirror loop). Voices: `tools/tts/tib.py`, `tools/tts/hy.py` (Tibs = Betül clone per Enes).
- Codex kits (Codex worked in its OWN folder `Documents/Codex/2026-12-01/.../outputs/<tibs|help_yourself>`; Claude committed them as [codex]):
  Tibs c144faa, Help Yourself 84f4737 (+ comedy SFX kit `examples/villageloot_sfx.py`, WAVs in `renders/village_loot/codex_sfx/`).
- **Tibs the Lamplighter APPROVED** = `renders/torches/why_do_dungeons_have_lit_torches_draft_v1.mp4` (38.0 s, -13.6 LUFS, -1.9 dBTP), script
  `examples/torches.py` (one take, torches re-staged via E.TORCHES, staged horned shadow, hop gag, roll race, dark room, WHOOMP, loop tail;
  `smooth_switch()` glides hands/feet/yaw on pose switches). Thumbnails `renders/torches/thumbnail_en.png` / `_tr.png`, captions `captions/torches.md`.
  Phone copy `tibs_draft_v1_phone.mp4` (full file is over the 30 MiB send limit).
- NEXT: build Help Yourself (`examples/villageloot.py`) from the v2 brief + Codex kit + `tts/hy` voices, same pipeline (key stills -> STOP -> QA -> draft).

## (was newest) (3 Dec 2026, late night) - two new stories by Claude, Enes picked them (pitches #2 + #3 of 5)
- `briefs/dungeon_torches.md` "Why do dungeons always have lit torches?" (Tibs the lamplighter goblin, ~34 s).
- `briefs/village_loot.md` "Why do villagers let you loot their houses?" (cursed items can't be dropped, ~35 s, mirror loop).
- Enes (3 Dec late): the TOPICS are fixed, but the stories get written TOGETHER with Enes on 4 Dec morning (before the 11:00 quota reset).
  Both briefs are only DRAFTS. The Codex job in WORKING.md is ON HOLD until the stories are final.
- Unused pitches (keep): guards forget you after 5 s (5-second shifts), shopkeepers never use their legendary gear, keys vanish (doors eat keys).

## (was newest) (3 Dec 2026, night) - Lost and Found v6 APPROVED by Enes ("harika oldu") - posting 01:00 as the 2nd video (after Fast Travel)
- Waterfall v1 (chest-salmon) REJECTED by Enes (story disconnected). New story with Enes: a vain clumsy knight kills a boss, wins a LV 99 sword,
  drops it in the river, chases it over the falls, belly-flops (-999, HP 1), finds the secret area behind the curtain = everything anyone dropped,
  mostly his (blue shields, helmets, tutorial stick); loop: he drops it again. Brief `briefs/waterfall_lost_found.md`.
- Codex: `examples/lostfound_assets.py`, `lostfound_environment.py`, `lostfound_music.py` (20d3508). Claude: `examples/lost_found.py`, voice
  `tools/tts/lof.py` (Betul-clone narrator, Enes-clone knight; screams = `tools/tts/scream.py` stretch until Enes's own takes arrive).
- Silent draft `renders/lost_found/lost_and_found_silent_draft_v1.mp4` (49.2 s). Enes keeps all lines (length ~49 s accepted).
- v2 (Enes's notes on v1): walking feet planted (gait phase from distance), a forward belly dive (no step back), a front-crawl swim,
  the turn back + jump + fall in ONE continuous camera move (no cut), monkey celebration removed from picture + voice (line 14 gone).
  `renders/lost_found/lost_and_found_silent_draft_v2.mp4` 47.9 s.
- FINAL v1 with sound (Enes approved everything, 3 Dec evening): Enes's own takes for 'Noooo', 'Worth it', 'Ha ha ha', 'A secret area! I'm rich!'
  (`tools/tts/lof_own.py`, then `--post` after `lof.py build own` so bh.tighten does not cut his screams); last narrator line + the closing log
  shot cut (Enes: viewers leave after ~42 s) -> a boss-charge TAIL rendered as negative time that flows into frame 0 (seamless loop).
  Mix: VO + Codex score (`lostfound_music.score(cues)`) + SFX (wind whistle on the fall, BAM, crawl strokes, secret jingle...).
  `renders/lost_found/why_do_games_hide_loot_behind_waterfalls_v1.mp4` 45.3 s, -13.7 LUFS, -1.5 dBTP, check 11/13. Thumbnails (cave, arms up),
  captions `captions/lost_found.md`.
- v2 (Enes: his takes sounded different + the ambience buried the voices): his takes EQ-matched to the clone's tone + 2.5:1 compressor
  (`tools/tts/lof_own.py` match()); mix: duck -12 dB, beds/music lower, extra duck under the shouted lines, 'Worth it' cut off by the BAM;
  `MIXREPORT=1 PART=audio` prints voice/background per line (now +12..+22 dB). `..._v2.mp4` 45.3 s, -13.4 LUFS, -1.9 dBTP.
- v3 (Enes: the ending disappoints + ambience still loud) -> ending A: he beats the boss with the TUTORIAL STICK, tosses it in the river for the
  LV 99; in the cave he finds the stick, lays the LV 99 back on top of the heap (the next player's loot), hugs the stick: new line 18
  "Never letting you go again." (clone; Enes may re-record), narrator 16 over the LV 99 on the heap, boss tail with the stick -> frame 0.
  Beds -6 dB more. `..._v3.mp4` 47.9 s, -13.3 LUFS, -2.0 dBTP, check 11/13. NOTE: asr_check --pick overwrites every *_all.wav -> after it,
  restore hand picks (00 take1, 06 take1, 09 take2) and run tools/tts/lof_own.py (+ --post after build).
- v4 (Enes: ambience = static, music way down, NO cuts - one camera): noise beds removed, music x0.1-0.32 (higher only in gaps), a very
  soft tonal floor (no dead air), the fall rush mostly whistle; cam_shot() glides between scenes of one place (arc up, never closer than
  1.9 m to him); the 3 changes of place (pool impact, into the cave, out to the boss tail) hide behind a full-frame water wipe.
  Note: BASIN_FROM_UPPER puts the pool UNDER the upper river (no rotation) - a real one-set join would need a 180-degree turn.
  `..._v4.mp4` 47.9 s, -13.2 LUFS, -1.9 dBTP, check 11/13.
- v5/v6 (Enes: 'extra pops in my takes'; then 're-clone my takes'): the pops were the phone's record/stop button clicks left in the clips
  + a 10 ms-stepped compressor -> load() cuts head/tail clicks (burst detector), per-sample smooth 2:1 compressor, highs +3 dB max.
  ChatterboxVC (`tools/tts/lof_vc.py`, ref tts/lof_refs/K_en.wav) re-voices his takes in the knight clone's timbre: kept for 'Noooo' and the
  laugh; 'Worth it' / 'A secret area' came out garbled in 16 tries -> his own (EQ-matched). `..._v6.mp4` 47.9 s, -13.1 LUFS, -2.0 dBTP.
  Next: Enes's recordings (Noooo, Worth iiit, maybe laugh / monkey / I'm rich) -> own takes -> retime -> audio mix with Codex score -> render + QA.

## (was newest) (3 Dec 2026, afternoon) - Waterfall v1 RENDERED ("Why do games hide loot behind waterfalls?", story by Claude, assets by Codex) - waiting for Enes
- Enes: GPT/Codex stories are weak -> Claude writes the stories now; the first pitch (a dragon chase that ends behind the falls) was rejected
  ("sarmadi"): the story must EXPLAIN the Why-do question. Approved: chests are a salmon-like species, they leap up the falls and lay gold
  eggs behind the water (= the secret area); the ones that never make it become mimics. Deadpan nature-documentary narrator.
- Brief `briefs/waterfall_chests.md`; Codex: `examples/waterfall_assets.py` + `examples/waterfall_environment.py` (+ look pass on Claude's review).
- Build `examples/waterfall_chests.py`, voice `tools/tts/wf.py`. Master `renders/waterfall_chests/why_do_games_hide_loot_behind_waterfalls_v1.mp4`
  33.4 s, -13.7 LUFS, -1.9 dBTP, check 11/13. Thumbnails (build 30.9, chest on his head), captions `captions/waterfall_chests.md`.
- Fast Travel v1 APPROVED by Enes (posting 3 Dec evening).

## (was newest) (3 Dec 2026) - Fast Travel v1 RENDERED ("Why do fights block fast travel?", Codex brief + assets, Claude build) - waiting for Enes + Codex
- Brief `briefs/fast_travel_combat.md` + `examples/fast_travel_assets.py` + `examples/fast_travel_environment.py` by Codex (committed [codex] d78f5ea).
- Build `examples/fast_travel.py`: knight runs the crumbling bridge to a portal, the troll's club hit inside the floor ring locks it (red ring,
  IN COMBAT / FAST TRAVEL LOCKED), the last slab drops, the troll reaches round the shield for the medallion (his son made it), the knight
  returns it, the club goes down, the gate opens, both arrive in the village, the troll catches him on the wet cobbles; last frame = frame 0's
  framing (loop). Voice `tools/tts/ft.py` (Enes clone, knight K + troll B -2 st, 12/12 Whisper exact). Staging mirrored in X vs the brief.
- Master `renders/fast_travel/why_do_fights_block_fast_travel_v1.mp4` 34.1 s, -13.2 LUFS, -1.9 dBTP, check 11/13 (FAIL = 1.2x length, WARN = pops).
  body_qa --step 1 + overlap_qa clean apart from grips / the catch contact. Thumbnails EN/TR (build 6.4), captions `captions/fast_travel.md`.
- Changes vs the brief + Codex cross-review points: WORKING.md. Gaps reported to Enes: the rule is never said in words (HUD only), line 07 is
  in-scene speech in the same voice as the narration, the medallion's boot motif is small at phone size.

## (was newest) (2 Dec 2026, evening) - Skeleton Archer v4 APPROVED by Enes (posting 2 Dec evening; incl. the femur flick from the pile)
- Enes's note on v3: the archer attacks but the knight only waits -> constant movement so the viewer gets curious. Codex v3 notes (WORKING.md):
  closer knight beat at 0:04-0:05, rib hand cropped 0:14.6-0:16, like banner over 1 HP, femur off screen 2.75 s.
- v4 in `examples/skeleton_archer.py`: S1 hit KICKS the shield back (kick(), every shield hit + the femur), two peeks past the shield edge in
  the opening; NEW cut 'react' (T_R, 5.0-7.4 s final): he turns the shield out like a plate and reads the bone arrow, the off-camera crack
  of S2's rib (pull moved to T_B-1.0) snaps his head to the archer; from the volley on he DRIVES the shield across the bridge (STEPS
  shuffle, left foot leads, RECOIL 0.12 m per hit, 1.8 m total), volley camera tracks him, 'leg' = over-the-shoulder right behind his
  helmet as he creeps closer; 'fall' widens the lens by distance so knight + shield sit on frame 0's spot (loop holds); the femur rides
  the hand piece into the pile and the bony hand FLICKS it after "load-bearing" (T_FLICK, low lob 0.75 m, 0.85 s, visible), bounce +
  0.3 s hold, then cut. Rib S3 held up in front of the chest + 'ribs' camera re-aimed (hand in frame). CTA right-aligned.
  Sound: shuffle scrapes / plate clinks / step thuds, skid on hits, peek clinks, shield creak, finger twitch knocks, flick whoosh.
- Master `renders/skeleton_archer/why_do_skeleton_archers_never_run_out_of_arrows_v4.mp4` 32.6 s, -13.2 LUFS, -2.0 dBTP, check 11/13
  (FAIL = 1.2x length, WARN = pops). body_qa: 7 hit flinches only (the step-back leg contacts are gone). Thumbnails re-made (build 20.1).
- Note: render_seq's 1.2x step calls `sh` -> run it from Bash, not PowerShell. Waiting for Enes + Codex.

## (2 Dec 2026) - Skeleton Archer v3 RENDERED (back to 1.2x + slower ending)
- Enes: "1,2x'e donelim mi? cok yavas hissettirdi, ama sonu da acele". v3: SPEED 1.2; ending beats x1.3 (EB), yank 0.35 s after
  "one last shot", wordless gap before "load-bearing" 2.4 s (was 1.4), femur lands 0.6 s after it (flight 3.5 s); skull-roll knocks +
  low swell fill the wordless beat (check.py flagged dead air). Master `..._v3.mp4` 32.1 s, -13.2 LUFS, -2.0 dBTP, check 11/13.
- Enes after v3 (2 Dec): "hala eksiklerimiz var, simdilik bunlar yeter" - he has more notes for the next session; ask for them first.

## (2 Dec 2026) - Skeleton Archer v2 RENDERED (rules fix: spoken "Why do" question + WHY DO cover)
- Enes: "kurallardan saptik mi? Why do sorusu olmayacak miydi" - v1 followed the Codex brief's cover (EMPTY QUIVER / ENDLESS ARROWS) with no
  spoken title. v2: new voice key 'q' "Why do skeleton archers never run out of arrows?" (take1, Whisper exact, tempo 1.08) at 0.1 s under the
  cover WHY DO SKELETONS / NEVER RUN OUT / OF ARROWS? (subs skip 'q'); everything else shifts +3.43 s; zoom punch on the empty quiver at
  "empty" (opening is now ~8 s). Master `..._v2.mp4` 34.0 s, -13.2 LUFS, -2.0 dBTP, check 11/13 (same FAIL/WARN as v1). Thumbnails re-made.

## (2 Dec 2026) - Skeleton Archer v1 RENDERED (EN only, 1.1x master - Enes 2 Dec: "1,1x hizlandirmaya duselim")
- Brief `briefs/skeleton_archer.md` (Enes approved; Codex wrote brief + assets `examples/skeleton_archer_assets.py`, committed as [codex] 8e5e8d9
  after Claude's review). Rib count (Enes OK): 6 ribs = 1 arrow already in the shield + 1 in the air at frame 0 + S2 (pillar) + S3 (on camera)
  + S4/S5 -> empty chest at 0:20 -> the femur. Script `examples/skeleton_archer.py`, voice `tools/tts/sa.py` (Enes clone, K ref, 7 lines, 03 = take3
  for the breath between the sentences).
- Master `renders/skeleton_archer/why_do_skeleton_archers_never_run_out_of_arrows_v1.mp4` 30.9 s, -13.0 LUFS, -2.0 dBTP, check 11/13 (FAIL = sped-up
  length, WARN = planned impact pops). Thumbnails EN/TR, captions `captions/skeleton_archer.md`. Waiting for Enes + Codex cross-review.
- Tools: `render_seq.py --speed` now reaches `speedup_raw.sh` (5th arg, default 1.2; before 2 Dec the raw path always ran 1.2x).
  `bh.tighten(name=...)` reusable. ffmpeg 9.1 is on PATH (Chocolatey).

## Newest (30 Nov 2026, night) - levelup_fairy JAPANESE version (Enes: "benim ve Betul'un sesini klonlayarak japonca versiyonu")
- `renders/levelup_fairy/why_do_you_heal_when_you_level_up_ja.mp4` = 29.9 s, check.py 12/0 failed (-13.2 LUFS, -2.0 dBTP). Thumbnail `thumbnail_ja.png`
  (`tools/thumb_lf_ja.py 22.6`), JA captions appended to `captions/levelup_fairy.md`. Waiting for Enes's verdict (Claude cannot listen; native-speaker check advised).
- Voices: Chatterbox Multilingual `ja`, CROSS-LINGUAL clone: N/K/B from Enes's English refs (`tts/lf_refs/*_ja.wav` = copies of *_en), Lumi from
  `voice/betul_ref.wav`; cfg 0.1 (low cfg = less accent transfer, Chatterbox advice). Text given as KANA + NFKD (pykakasi is not installed in the
  server Python). Gotcha: a word starting with は after other kana is read as the particle "wa" -> put a SPACE before it ('ちいさな はいたついん').
  `tools/tts/lf.py` JA dict (subtitle kanji + clone kana), `refs_ja`, JA_SENT (sentence breaks pinned to the picked takes, picks in `ja_tts/lf_own/picks.json`).
  `clone_lines.py lf ja`, `asr_check.py lf --ja` (whisper-small, char match vs the kanji subtitle; auto-pick was wrong on 00/06 -> picked by hand).
  Voice dir: `TTS_DIR=../renders/levelup_fairy/ja_tts` (contains dt/ + fb/ script.json copies, the script imports them).
- Text: `SUB_LANG=ja` -> `font.jp_*` (Yu Gothic Bold TrueType, black outline) for every overlay, `look.JpSubtitles` (same speaker-coloured box,
  '|' = row break), `cta` 'ja' card (実績解除 / いいね = +1 XP). Rebuild: `SUB_LANG=ja TTS_DIR=../renders/levelup_fairy/ja_tts python tools/tts/lf.py build own`,
  then `render_seq.py examples/levelup_fairy.py --prefix lfja --seqs s1,s2,s3,s4,s5` + `--audio levelup_fairy_ja.wav --master ../renders/levelup_fairy/why_do_you_heal_when_you_level_up_ja.mp4` (sequences in `seq_ja/`).

## Newest (30 Nov 2026, latest) - monsters_level v3 APPROVED by Enes ("harika olmuş") - ready to post
- Notes on v2: sound crackles from the Demon King's landing (25 s) to 57 s and again at 1:09; Pip's apron + the pot still look bad.
- Crackle = the FIRE bed (T_LAND..T_QUEST+0.6, kitchen from T_KIT): it gated single noise SAMPLES (~170 digital clicks/s). Now sparse
  wood-fire pops (~4/s, 3-12 ms bursts, 500-2500 Hz, soft). Lesson: never build crackle from per-sample random gates.
- Pot remodelled: POT_PROF belly + neck, 24 sides, lighter iron + band, thick light rolled rim, loop handles (lug + half ring).
- Apron: hd.py opt-in P['apron_wrap'] = cloth wrapped over the FRONT of the tunic hem (follows hips/crouch; no flat board for legs to poke
  through); sitting keeps apron_sit (lies on the thighs). PIP_STIR z 2.93 (apron hem cleared the pot), T_GRAB 0.95 (slower turn).
- ladle_solve margins (bowl 0.092, 5 shaft samples): props_ml clean, KLANG gaps 0.7 / 0.7 / 2.7 cm.
- Master `renders/monsters_level/why_do_monsters_level_up_with_you_v3.mp4` 74.9 s, -13.5 LUFS, -1.7 dBTP, check 11/13. Thumbnails redone.

## (30 Nov 2026, late night) - monsters_level v2 (Enes's notes on v1) - superseded by v3
- Notes: day-3 knight out of frame; dragon + baby mixed; Pip's pot looked half + his legs odd; bully line rushed; TOWN HP fell before the fight;
  pot inside Pip while running; ladle through the pot on every KLANG; 'Three days' rushed; Pip not really sitting in the kitchen.
- Fixes: day-3 camera wide (both fighters); baby scene restaged (dragon screen-right, head above/behind, baby faces it; the lizard lands on the
  NEAR end rail, never jumps over the baby; the rattle swings down onto it); stove = stone hearth (STOVE_H 0.42) + glowing fire hole, Pip stands
  0.4 m from the pot, lower camera; bully path shoulders past Pip (T_BUMP), slime moved off his path; voice LTEMPO (07/13 bully 0.9,
  21 knight 0.92, 02 1.0) + PAUSE (13 0.3 s, 21 0.5 s) in tools/tts/ml.py, LEAD 07 0.45, GAP 02 0.35, rat2 beats spread (LEAD 21 3.3);
  TOWN HP + roof fire start at the first clash (town_dmg, one chunk per clash); the pot hangs from ONE handle (potk: 0 inward, 0.5 in front,
  1 at his side) - run = at his side, KLANG = held out in front; ladle_solve() = handle direction near the pose that keeps shaft + bowl OUT of the
  pot (and the ground) and pulls the bowl onto the wall at a KLANG (contact gap ~1 cm, all 3 KLANGs); KLANG 1 + 2 cameras side-on at the ladle
  hand; knight tap spot moved (no longer between camera and Pip / not in the pot); sitting: SIT_BASE on the pot axis, seat = pelvis 0.14 above
  the seat surface, hop onto the pot; hd.py opt-in P['apron_sit'] (the apron lies on the thighs); kitchen chair with backrest (chair()).
- New QA `tools/qa/props_ml.py` (pot vs bodies, ladle vs pot, KLANG contact gap, dragon vs baby): clean. body_qa: arm-torso on the stir fixed
  (stir circle on his right + pole); remaining = the old 1-frame pops (demon landing, knight clash).
- Master `renders/monsters_level/why_do_monsters_level_up_with_you_v2.mp4` 74.9 s, -13.6 LUFS, -1.9 dBTP, check 11/13 (FAIL = 1.2x length,
  WARN = word pops; a soft relief pad fills the long 'Three days...' breath). Thumbnails EN/TR redone (frame 54.4). Captions unchanged (-> v2).

## (30 Nov 2026, night) - Why do monsters level up with you? (monsters_level, 2nd Roblox-format story) - v1 RENDERED (superseded by v2)
- Brief `briefs/monsters_level.md` v2 (Enes approved; notes: late danger OK if the opening hooks curiosity -> line 2 = flash-forward promise;
  the bully mocks Pip, never helps; clarity first, length may grow; new ending; "emphasise the flashbacks").
- Rule: a monster is exactly as strong (= level = SIZE) as whoever it is looking at. Pip (LV 1, ladle + pot) KLANGs so the Demon King looks at
  him -> LV 1, chicken size; the knight's charge makes him regrow; KLANG 2 + the pot traps him (LV 0 in the dark); KLANG 3 ends the 3-day rat
  fight; everyone looks at Pip; night kitchen: the lid lifts, the eyes look at the VIEWER -> cut to frame 0 (semantic loop).
- `examples/monsters_level.py`: new HD rat (rear 0..1, any scale), Demon King = boss_wanted boss recoloured (2.9 m, scale from the feet,
  crown slips at LV 1), flame sword, ladle, iron pot (held / flipped / upside down / chained + lid), crib + baby (face rig, head_scale),
  small dtx dragon scaled, barrels, roof fire, inn kitchen set; 2D red dashed LOOK LINES with the LV number flying along them; TOWN HP;
  KLANG text + flash + shake; one shared tape look for both flashes (sepia, scanlines, wobble in/out, >> LATER / << LAST SPRING, PAUSE).
  `scale_faces()` scales any face list about the feet (reusable).
- Voice `tools/tts/ml.py` (25 lines, Enes clone, no female lines; 06 = take1 by hand: the auto pick read "Pit"). Word timings done.
- body_qa: 240 -> 7 small pops (IK poles on every two-hand grip, continuous clash phase, yaw/pose blends at walk ends, sit blend).
- Master `renders/monsters_level/why_do_monsters_level_up_with_you_v1.mp4` 71.8 s, -13.6 LUFS, -1.9 dBTP, check 11/13 (FAIL = 1.2x length,
  WARN = word pops). Thumbnails EN/TR + `captions/monsters_level.md`. Waiting for Enes's verdict.

## Newest (30 Nov 2026, morning) - task list + analytics
- Enes: all pending TR voice takes are OFF the task list (wrong_item, levelup_fairy, tutorial_jump, loading_tips, night_freeze, red_glow). TR sheets stay in briefs/.
- New 48 h screenshots: `analysis 48 hours/night freeze/` + `tutorial jump/` (30kas_YT / 30kas_IG). Night Freeze (YT 28 Nov 23:00): 1,636 views, stayed 49.0 %, 18 likes, US 32 % TR 16 %; IG 1.8K, 16 s avg, 24 likes. Tutorial Jump (YT 29 Nov 01:00): 1,396, stayed 57.8 %, 6 likes, +1 sub; IG 2.1K, 17 s avg, 27 likes. Both pushed on IG.
- npc_line BUILT + rendered (v1): `examples/npc_line.py` (reuses dtx dragon / knight / house / sky; new: bakery stall + stale loaves, spear, revive ring,
  2D name tags + dialogue boxes projected over the heads, Tobin's ??? -> PLAYER 2 - PRESS START -> P2 tag, CONTINUE? 10->1 HUD, P1 HP bar, QUEST COMPLETE),
  voice `tools/tts/nl.py` (28 lines, Whisper all OK; 14/15/19 = copies of 02/05/08; NPC lines get a thin 'game' EQ, dragon -7 st + cave echo; Mom = Betul clone, 08 = take3).
  Brief change: the hero is knocked down by a HEAD swipe (dragon faces the lens; a tail swipe would be hidden behind it). Wordless beat got a low heartbeat (check.py silence rule).
  Master `renders/npc_line/why_cant_npcs_say_anything_new_v1.mp4` 67.6 s, -13.7 LUFS, -1.7 dBTP, check 11/13 (FAIL = 1.2x length, WARN = cuts/flashes).
  Thumbnails EN/TR + `captions/npc_line.md`. Critique r1 sheet out/qa/npc_line/critique_r1.png.
  v2 (body_qa pass): Tobin held Mom's hands with the wrong hands (arm in the body) -> swapped; snap-free walk() (phase ends on k*pi, stride fades),
  kneel_blend() in/out of the kneel, slide yaw blended, knock / wave / spear / sword-raise ramps. Left: 1-3 frame 2-3 cm arm contacts at the knock,
  fast slash + fling (on purpose). foot-ground on the LYING hero is a false positive (bodycheck measures ankles from base y).
  `renders/npc_line/why_cant_npcs_say_anything_new_v2.mp4` 67.6 s, -13.7 LUFS, -1.9 dBTP, check 11/13. (superseded by v3)
- npc_line v3 (Enes's notes, 30 Nov): (1) one-word POP captions like the Roblox TikToks, no black box: new `look.WordPop`
  (Arial Rounded Bold, yellow + thick black outline + shadow, 1.45x -> 1x pop, NPCs white), word timings from Whisper via
  `<chatterbox python> tools/tts/word_times.py nl` (writes script['words'] into tts/nl/script.json; re-run after any voice rebuild).
  (2) No closing question: line 27 + the morning epilogue dropped, the video cuts back to frame 0 0.55 s after Tobin's "Player 2."
  (3) "End with a question" REMOVED from the rules (GPT_STORY_RULES v30 Nov + copy, skill, ANALYTICS s21, memory); the A-or-B
  question stays only in the pinned comment. Master `renders/npc_line/why_cant_npcs_say_anything_new_v3.mp4` 64.3 s, -13.6 LUFS,
  -1.3 dBTP, check 11/13 (frame-pop WARN now also from word pops). Motion unchanged (body_qa from v2 holds). Enes: "harika".
- npc_line v4 (30 Nov, Enes: make the Player 2 moment epic, CONTINUE? was covering him): new 'rise' cut at PRESS START (low hero
  angle, push-in, villagers hidden), CONTINUE? shrinks to the top-left corner in the glitch + rise shots, blinking arcade PRESS START,
  blue charge ring + rising sparks + blue light, at JOIN a blue-white flash, shockwave ring, screen shake, camera kick, fists + power
  stance, big P2 JOINED; sound: riser (sweep + rising noise) -> boom + burst + shimmer. Join beat held 0.4 s longer (GAP 22 = 1.0).
  Master `renders/npc_line/why_cant_npcs_say_anything_new_v4.mp4` 64.7 s, -13.6 LUFS, -1.5 dBTP, check 11/13; body_qa 61.5-66 s clean
  for Tobin. Thumbnails re-made at build 68.3 s. **APPROVED by Enes (30 Nov)** - he noticed the fallen hero's lower body is
  in the ground (body_qa foot-ground was real, not a false positive) and accepted it for this video. Next: new video ideas.

## Newest (29 Nov 2026, night) - "Roblox like" analysis -> brief: Why can't NPCs say anything new? (npc_line, NOT built)
- Enes shared 4 Roblox-style TikToks ("these get good views now"). Analysis in `othercreators/roblox like/RAPOR.md` (outside the repo):
  "In this town, <rule>" world rule in 0-4 s -> funny rule examples -> underdog narrator -> danger -> rule-flip discovery -> weakness wins;
  one narrator, one-word captions, 1.5-2 s cuts, 1-2 min per story. My estimate: Roblox look ~30 % of the views (stop + targeting), story ~70 %.
- Enes picked idea 3 -> `briefs/npc_line.md`: every NPC says one line; Tobin has none ("???" tag) because he is Player 2 nobody started;
  dragon lands, hero falls, CONTINUE? countdown, Tobin presses START and revives P1. ~157 words, ~62-68 s on purpose (format test; title
  keeps the "Why can't..." mould; nightkit HD, subs 64 %). Reuse dragon_taxes square/dragon/woman/kid + knight. Next: build tomorrow
  (Enes: "render'ı yarın yapalım"); Mom = Betül clone stopgap (Enes, 29 Nov night).

## Newest (29 Nov 2026, evening) - Why do heroes equip the wrong item? (wrong_item, Enes's request: absurd comedy, 15-20 s)
- Brief `briefs/wrong_item.md` (pitch B: bread instead of a sword). Enes's notes: loop like Tutorial Jump (last frame = frame 0), drop
  "always" from the title, subtitles near the centre (IG / YT channel name sits at the bottom). "Sen render'ı al, en son tekrar bakarız."
- `examples/wrong_item.py` (reuses never_attack's boss + knight + final_boss arena; new: bread prop, crumbs, equip menu with a cursor that
  races past SWORD and wraps to BREAD, HP overflow 9999/9999, FIGHT! frame 0 + loop), voice `tools/tts/wi.py` (N/K/B clone, Whisper 9/9;
  01 take2 + 08 take0 picked by hand for ! / ? intonation). `look.Subtitles(sub_y=0.64)` = new opt-in (old videos unchanged).
- Master `renders/wrong_item/why_do_heroes_equip_the_wrong_item.mp4` (19.4 s, -13.6 LUFS, -1.9 dBTP, check 8/9: FAIL = 1.2x length).
  body_qa: the bread swing is fast on purpose (7.6 m/s, 3 frames), boss arm 3 cm in the body for 2 frames at the pinch. Thumbnails EN/TR,
  `captions/wrong_item.md`, TR sheet `briefs/wrong_item_voice_sheet.md` (9 lines, all Enes). APPROVED by Enes 29 Nov ("çok beğendim"). Next: his 9 TR takes.

## Newest (29 Nov 2026) - Why do you heal when you level up? (levelup_fairy, queue #6, nightkit HD)
- Brief `briefs/levelup_fairy.md`; script `examples/levelup_fairy.py`; voices `tools/tts/lf.py` (Enes clone N/K/B, Lumi = Betul clone stopgap).
  v4 = 30.0 s (`renders/levelup_fairy/why_do_you_heal_when_you_level_up_v4.mp4`, -13.6 LUFS, check.py 12/0 failed). Changes v1->v4: no overtime / ticket
  confusion / boss complaint / ending question, line 03 "delivered by this tiny lady", strike redesign (boss yanks axe, knight one sword slash, POW, boss flung out),
  ending = BOSS DEFEATED -> office, Lumi drinks coffee -> loops to frame 1. Weak spots: coffee shot close, armour bright, Lumi small in arena; sound not heard.
- Enes approved v4 (29 Nov). Thumbnails EN/TR, `captions/levelup_fairy.md`, TR sheet `briefs/levelup_fairy_voice_sheet.md` done. TR: Enes N/K/B, Betul Lumi lines.
- New tools installed in `.claude/skills/`: ffmpeg-skill (check.py --platform shorts, look.py, loudness.py), ig-reel/ig-human/ig-caption.

## Newest (28 Nov 2026, evening) - Why do bosses glow red before they attack? (red_glow, Enes's seed, TENSION)
- Brief `briefs/red_glow.md`: Enes approved + 3 touches (we read the knight SEES the crystal before the first dodge, the blade hits his old
  spot by 2 s; on "Master?" his stare gives the master away and the boss follows it to his own chest; finale: after the helmet glows the
  shield covers the lens -> frame 0). Last line "Dodge again, or save him?", no extra narrator line. 11 lines / 60 words.
- `examples/red_glow.py` (new: the Hollow King = 2.7 m hd.human + armour, closed horned helmet with eye slits, chest crystal cavity; the master =
  full-size hd.human scaled 0.3 into the window, ember, white sun; round shield with the white sun in the RIGHT hand = camera side; greatsword,
  shards, spark, glass highlight + halo 2D; final_boss arena reused), voice `tools/tts/rg.py` (N/K cloned, M <- B ref + glass / helmet FX,
  H <- N -6 st + iron comb; line 06 cut after "Run, b-"; 04 take 0 picked by hand). 5 sequences ->
  `renders/red_glow/why_do_bosses_glow_red_before_they_attack.mp4` (31.4 s, -13.6 LUFS, -2.0 dBTP, check 11/13: FAIL = 1.2x length,
  WARN = planned cuts). body_qa: 0 contact issues on the main figures (3 one-frame elbow jumps at the slam / lift). Critique r1-r2 in
  `reviews/red_glow.md`. Thumbnails EN/TR, `captions/red_glow.md`, TR sheet `briefs/red_glow_voice_sheet.md` (11 lines, all Enes;
  line 7 must be cut after "Kaç, ev-" too: rg.py cutoff() runs for EN only now).
- Lessons: hd.human sizes are partly absolute (no 0.4 m humans: scale the faces); lathe caps cover openings; a lathe from r = 0 breaks into
  wedges (use flat faces); emissive faces get an 8 cm depth pull (nobias); in 9:16 two fighters facing each other never both read
  (depth-stage + cheat both 3/4); the copied tighten() removed only `keep` s of a pause (fixed in rg.py only); Git Bash heredocs with
  many quotes break -> write patch scripts to the scratchpad. APPROVED by Enes 28 Nov ("güzel olmuş"); TR voice-over cancelled for today (sheet kept for later).

## Newest (28 Nov 2026, noon) - 30-short IG + YT analysis -> NEXT: a new story with the proven mould
- ANALYTICS.md section 24 + `analysis 48 hours/IG_YT_birlesik_28kas.csv`: only 5 shorts won on BOTH platforms (Final Boss A/B, Monster Shop,
  99 Swords, Goblins) = "Why do <game rule everyone noticed>?" about bosses / enemies / inventory / shops + a lore twist, trope in frame 1.
  The last 3 posts (3 knocks, Ragebait, Boss Wanted) failed on both -> the video, not the slot. IG: no slot effect, no middle (stuck or pushed).
- `briefs/GPT_STORY_RULES.txt` (+ copy `../GPT_HIKAYE_KURALLARI.txt`) updated to v28 Nov: proven mould first, 30-40 s, no short loop gags.
- Next session: Enes wants a NEW STORY built on these rules (pitch first, wait for OK; then nightkit HD build).

## Newest (27 Nov 2026, evening) - human performance SKELETON (Enes: "build the skeleton this week, detail later, remember the bugs")
All opt-in; old videos render pixel-identical (fingerprints checked after every step).
1. Face `nightkit/face.py` (P['face'], 11 presets, Track) - approved. 2. Hands `nightkit/hands.py` (P['rfingers'], 18 presets) - approved.
3. Body `nightkit/body.py` (21 GESTURES, point_at, Performer: arcs, distance-timed blends, anticipation, head lag, breath, sway) - approved.
   Soft cloak: `spec(cloak_hd=True)` (22x32 chain-hung cloth, slides over back/skirt/legs, Performer spring -> cape_sway/side/t) - Enes: "Harika".
4. Checks `nightkit/bodycheck.py` + `tools/qa/body_qa.py examples/<x>.py` (no script changes: wraps hd.human): arm/hand/fingers in body or head,
   forearms / fingers through each other, hand in another character, legs crossing, feet in ground, folded elbow, joint jump / pop. In PIPELINE phase 4.
   It already fixed arms_crossed, clap, bow, think. Tutorial Jump has findings (right hand/forearm 2-5 cm in the body at 0.7/13/14/23/26 s;
   NPC h1.72 arms snapping 40-90 cm at 14.8/23.7/25.5 s) - not fixed (video waits for Enes's verdict).
Review sheets: `examples/face_sheet.py`, `hand_sheet.py`, `body_sheet.py` (sheet / clip / cloak / cloakclip) -> `renders/<x>_sheet/`.
5. **Transition pass (28 Nov 2026, night, after the PC switched off mid-scan):** every gesture -> gesture pair (420) through bodycheck:
   102 -> 10 transitions with issues (the 10 left: 2 cm for 1-3 frames, mostly scratch_head fingertips in the hair). Fixes in body.py:
   blend time from the real hand path (arc + wrist turn; a 1.3x lead arm made 7.5 m/s fingertips); crossed arms: the other arm is DELAYED
   (never sped up), the top arm lifts over the other forearm (X_AMP/X_POW/X_UP grid-searched), no anticipation / overshoot when arms
   cross or hands meet; hands keep apart in transit (no inward overshoot); palms that meet turn first; the torso keep-out fades at its
   edges (a hard edge popped the hands); NaN fix in the keep-out when u overshoots 1; head keep-out padded by finger length.
   **Palm parallel transport** (hd opt-in key `palm_tr`, `hd.palm_transport`): the palm rides the forearm and blends ABOUT it - a world-space
   palm blend met a swinging forearm and flipped the hand for a frame (hips/proud <-> shocked). Poses: cry fingers up side by side
   (wrist dev 0.5, hands 0.088), laugh hands wider, point_fwd straight forward, sweat drop 0.62x. bodycheck: Performer's internal still
   poses are not counted as characters (`human.__wrapped__`). 13 hd videos checked pixel-identical vs HEAD (per-script fingerprints).
   Showcase: `python examples/body_sheet.py show` -> `renders/body_sheet/body_showcase_12s.mp4` (12.6 s: all 5 FX, close-ups + full shots, loops).
   Note: `tools/qa/regress.py compare` on many scripts in ONE process skips the P['E'] scripts (sorceress_rage/fox_wind patch hd.head) - run per script.
6. **Bug-list pass (28 Nov 2026, later; Enes: "tamam kanka devam edebilirsin"):**
   - **Head nod sign was flipped** in every gesture: hd.human's head pitch + = looks UP, the GESTURES table meant + = chin down
     (slump / bow / cry looked at the sky, laugh at the floor). Performer.at now negates the nod at its output (one place).
   - Laughing cheeks: opt-in expression key `fill` (facerig.expr_def: the lower cheek bunches forward + out under the lifted apple);
     presets laughing + proud use fill=1. No more V-chin / jaw-line notch.
   - Kneel: torso leans in, head bowed, free arm hangs forward, hand rests on the knee, solemn face, slow breathing sway.
   - **Gestures while walking:** `Performer.at(t, walk=phase, stride=0.3, walk_w=0..1)` - arms near rest swing against the legs,
     gesturing arms keep gesturing, placed feet (kneel) do not step, walk_w eases in/out. Caller moves base ~2*stride/pi per radian.
   - **Hair follow-through:** Performer.hair(t) spring (2 Hz) on the head's motion -> P['hair_lag'] (opt-in hd key): messy tufts, long hair
     sheet + side locks, pony lag; long locks + pony fall toward the ground when the head tips (bow). Walking adds a step bounce.
   - **Cloak mantle** (cloak_hd only): a shoulder piece from the collar over both shoulders to the clasp, pushed by the torso sections
     and the shoulder balls (rides up with cheer / shrug) - hides the cloak's top edge (the 'shell'). Cloak waist collision + 3 cm: the belt
     no longer shows through in bow.
   - Scan again: **9 / 420** transitions with issues. 13 hd videos pixel-identical vs HEAD.
   - Clips: `body_sheet.py show` (12.6 s, re-rendered with all of the above) and NEW `body_sheet.py walkshow` (6.6 s: a long-haired woman
     walks in waving, thinks on the move, stops, bows - hair falls forward - idle; camera travels, 2.4 m = floor period -> loops).
**Known bugs (to detail later):** no wind for running, no forearm-forearm collision in the cloth; faces need a medium close-up at phone size;
9 short transition contacts (scratch_head fingertips 2 cm in the hair from fist_pump/clap/shocked; arms_crossed -> bow/clap/scratch_head,
bow/cry -> arms_crossed, cheer -> slump: 2 cm for 1-3 frames); faint dark specks where the mantle meets the cloak in a deep bow;
walking is straight-line only (no turning / speed change helpers).

## Newest (28 Nov 2026) - Why do loading screens show tips? (queue #3, loading_tips)
- Brief `briefs/loading_tips.md` v2: lines locked by Enes (pasted GPT notes): 14 lines / 73 words, HIRED stamp held 1 s, the hero TAKES
  Bob's coin (Bob is the pot loot), loop = Bob's hammer up (last frame) -> down (frame 0), ending "Read the tips... or skip?", cover
  WHY DO / LOADING TIPS / EXIST?. TR sheet `briefs/loading_tips_voice_sheet.md` (14 lines, all Enes).
- Voice `tools/tts/lt.py` (all cloned Enes; Bob +3 st x1.12, goblin +5 st, door -2 st). "Creak." failed with a leading "..." (4 takes):
  plain "Creak." + 8 takes, take 6 heard as "Creek".
- `examples/loading_tips.py` = first video on the human performance system (body.Performer + face rig; goblins = hd.human with
  head_scale 1.32 + ears / nose / hard hats). New QA tool `tools/qa/props_lt.py` (characters vs set solids: 0 hits); body_qa v1 66 jumps
  -> v3 clean except a few 1-frame startles and the sword strike. Lesson: in a white world the VHS vignette 0.5 turns the corners grey (0.1).
  Lesson: never snap a hand to rh_w; blend a world target into the Performer's chest-frame rhc (to_chest / blend_hc).
- Master `renders/loading_tips/why_do_loading_screens_show_tips_v3.mp4` (33.5 s, -13.3 LUFS, -1.8 dBTP, check 11/13: FAIL = 1.2x length,
  WARN = sparks / flash / whip pans). Thumbnails EN/TR, `captions/loading_tips.md`.
- **v4 after Enes's review** (colours too light, Bob's body vs arm at the tip board, tip box to the TOP, empty tip box at 17 s): darker palette +
  saturation grade, Bob faces the board, tip box at y 96, 'OUT OF TIPS...' -> `..._v4.mp4` (33.5 s). Enes: 'video yeterli gibi' once fixed.
  v1-v3 in scratch_old/loading_tips. Next: Enes's TR takes (14 lines), then queue #6 levelup_fairy.

## Earlier (28 Nov 2026) - Why do NPCs stand still at night? (queue #1, built after the weekly reset)
- Brief `briefs/night_freeze.md` through the rules filter (v27 Nov c): Bram no longer points (he would be seen), the rule is spoken
  ("It only sees what moves.", "But fire never stands still."), Bram RESPAWNS at dawn and says his repeated line -> perfect loop (he is in frame 0).
  Villagers restaged: frozen in the street mid-task (broom, washing, bucket, kid mid-step), not facing the walls (faces visible).
- `examples/night_freeze.py` (new: the Watcher fog giant with lantern eyes + long fingers, cat, red hat, night street with lit windows that
  click off, puddles with THOOM ripples, 2D detection cone + meter, dawn/night time-lapse, respawn), voice `tools/tts/nf.py`
  (N/K/B cloned, Marta = Kokoro whisper placeholder). 5 sequences -> `renders/night_freeze/why_do_npcs_stand_still_at_night_29s.mp4`
  (29.2 s, -13.9 LUFS, -2.0 dBTP, check 11/13: FAIL = 1.2x length, WARN = planned cuts). Thumbnails EN/TR, `captions/night_freeze.md`,
  TR sheet `briefs/night_freeze_voice_sheet.md` (Betül = Marta). Next in the queue: loading_tips.
- **v2 after Enes's review (boss look, light, NPCs in walls, torch, jerky):** see `reviews/night_freeze.md` -> `..._v2_29s.mp4`. New QA habits for every
  short: a per-frame intersection check vs set props, a per-frame joint-jump check, light = glow + ground pool (depth-masked), smooth_pose.
- **v3 after Enes's 2nd review** (cover, arm, DAWN box, walking in place, line 01, why the hat is thrown / put back): see `reviews/night_freeze.md`
  -> `renders/night_freeze/why_do_npcs_stand_still_at_night_v3_32s.mp4` (32.2 s). TR sheet now has 11 lines (Kayıt 11 = Bram 'Buraya bak!').
- Lessons: Whisper small.en hears "respawns" as "responds" (hyphenated text "re-spawns" fixed the clone); long bash heredocs with many quotes
  break in Git Bash: write patch scripts to the scratchpad instead.

## Art direction test (28 Nov 2026) - nightkit vs Blender, same 8 s gag
- Enes's art-direction doc (`briefs/ART_DIRECTION_insert_disc_2.md`): squat knight with a bent ochre plume + loose visor, tall precise
  instructor, painted colour shapes + anchored marks, quiet background. Enes asked for BOTH engines.
- Shared choreography `examples/art_test_chor.py` (positions, phases, visor, fold, cameras, foley events) -> nightkit `examples/art_test.py`
  and Blender `blender/art_test.py` (puppets from primitives, FK from the chor; painted texture atlases made by the SYSTEM python
  (`python blender/art_test.py`, Blender's python has no PIL), Closest filtering, Freestyle ink, 360x640 x3 nearest).
- Renders: `renders/art_test/art_test_nightkit_8s.mp4`, `art_test_blender_8s.mp4`, `art_test_compare_nightkit_vs_blender.mp4`. Waiting for Enes.
- Lessons: Blender front = +Y for chor +z (map chor (x, y, z) -> Blender (x, z, y)); nightkit fov is HORIZONTAL (fpx = W / 2 tan(fov/2)):
  Blender needs sensor_fit HORIZONTAL + angle_x; a full-sphere helmet hides the face: cut the dome above the brows.

## Next (27 Nov 2026): six full briefs by Claude wait in `briefs/QUEUE_27NOV.md` (Enes liked all six; build after the weekly limit resets).

## Newest (27 Nov 2026) - Why do tutorials make you jump? (GPT story with the new rules, full authority to Claude)
- Enes wrote the story with GPT using the new `briefs/GPT_STORY_RULES.txt` (v27 Nov: GPT = story + camera only) and gave Claude full authority.
  Rule: the tutorial gate opens when SOMEONE leaves the ground; the counter does not check who. The knight smashes three hurdles (JUMPS 0/1),
  the instructor steps in to demonstrate, the knight shoulder-charges him over the last hurdle -> JUMPS 1/1 (wordless flight beat), the gate
  opens, he lands on course 2, DOUBLE JUMP, the knight glances: "Want to try that twice?" -> loop: the last frame = frame 0 (course 2 is the
  same layout seen again; checked on stills: frame 0 vs DUR-0.12 s match).
- Claude additions: the spoken title as line 00; PRESS X TO JUMP prompts the knight ignores; TUTORIAL 1-1 HUD counter (pulses on
  "Watch the counter", green pop at 1/1); the classic game jump sound on the launch; smash 1 at 0.9 s (inside the hook).
- `examples/tutorial_jump.py` (new: instructor with bushy brows + white gloves, JUMP road sign with 3D pixel text, breakable hurdles with
  ballistic planks, chunked training yard, gatehouses + portcullis + two-sided counter panel, camera-following sky dome), voice
  `tools/tts/tj.py` (cloned, Whisper 10/10 exact). 5 sequences -> `renders/tutorial_jump/why_do_tutorials_make_you_jump_28s.mp4`
  (28.0 s, -13.5 LUFS, -1.7 dBTP, check 11/13: FAIL = 1.2x length, WARN = planned cuts / subtitle pops). Critique r1-r2 in
  `reviews/tutorial_jump.md`. Thumbnails EN/TR, `captions/tutorial_jump.md`, TR sheet `briefs/tutorial_jump_voice_sheet.md` (10 lines).
- Lessons: a camera outside the yard wall (x > 3) sweeps the banner posts across the lens; a sky dome re-centred in steps makes false cuts
  (now it moves with the camera); look.Path with scalar keys returns a float; pixel text on a board: u = cross(facing, up), not (up, facing).
- 28 s, not GPT's 23 s: the spoken title + the clone's pace. Not watched in motion by Claude (stills + measurements only).

## Newest (26 Nov 2026, night) - Turkish versions with Enes's OWN voice (4 videos)
- Enes recorded all TR lines (`vocal/<bridge toll|mimic shop|never attack|save point> tr/Kayıt (n).m4a`) and edited the TR text in the voice sheets. Takes copied to `renders/<proj>/tr_voice_tts/mix`, `own_prep.py --lines`, then `SUB_LANG=tr <mod>.py build own` (**new:** `multi.main(..., TR)` finds the sentence breaks from the TURKISH sentence lengths when SUB_LANG=tr; with the EN lengths 'Mimikler insan doğasını öğrendi.' split in the wrong pause).
- **Whisper check of his Turkish** (large-v3-turbo, Chatterbox python, language='turkish'; script was in the session scratchpad): he ad-libbed 'Sıra senin', 'Ah, peki', 'İnanabiliyor musun?' (NA), 'saymayı bıraktım' (SP 9); Enes confirmed, TR tables + sheets synced. Whisper heard BT 11 as 'Özür dilerim' but Enes said it is 'Her sikke bir taş' (slow short lines are unreliable). NA 03 sentence break set by hand from Whisper word timestamps (1.56 / 1.73 s).
- **Voice FX** (Enes: "seslerimle biraz da sen oynayabilirsin"): `tools/tts/tr_fx.py <mod>` after the build, clean copy in `<mod>_dry/`: troll = sub-octave shadow + drive + stone slapback; mimic shopkeeper = the monster's real voice (octave down, muffled) growing under the sweet one 01 -> 04 -> 07 ('Arka oda yok.'); final boss = throne-hall reverb, 'Diz çök, ölümlü!' huge (octave double + big hall), whisper dry; save point keeper -2 st warm, hero +1 st. Timing unchanged (script.json untouched). Every video also has a `_kuru` master = same picture, his clean voice (TTS_DIR `tr_voice_tts_kuru/`).
- Masters (x1.2, all check 10/11 except Mimic 8/11 = quiet loop tail + planned black like EN): `renders/mimic_shop/tuccarlar_neden_hurdalarini_satin_alir_TR_seslendirme[_kuru].mp4` 33.4 s; `renders/bridge_troll/kopru_trolleri_neden_gecis_parasi_ister_TR_seslendirme[_kuru].mp4` 41.5 s (over the 40 s rule, his reading is slower); `renders/never_attack/final_bossa_hic_saldirmasan_TR_seslendirme[_kuru].mp4` 33.5 s; `renders/save_point/kayit_noktasindaki_bekci_neden_olumlerini_sayiyor_TR_seslendirme[_kuru].mp4` 37.5 s (old cloned TR files -> `save_point/scratch_old/`). Chain: `renders/tr_chain.sh`.
- **Lesson:** ffmpeg's native AAC at 192k blew one transient in the BT FX master to +4.9 dBTP (the wav before AAC was -2.0); re-encoded at 256k -> -2.0. Always check true peak after mastering.
- Mimic TR hook changed by Enes to 'Tüccarlar neden hurdalarını satın alır?' -> cover 'TÜCCAR NEDEN / HURDA ALIR?', new `thumbnail_tr.png`, captions TR title. Waiting for Enes's verdict (FX vs kuru).

## Newest (26 Nov 2026, evening)
- **What if you never attack the final boss?** (video 4 of 26 Nov, Enes picked it from a data-driven pitch: frame-0 trope + running counter + ladder + loop): the hero moves first, the knight picks WAIT, TURNS WAITED x1 -> x10 -> x100 -> x1000; the boss shouts, taps, sits, offers tea; centuries pass (candles melt, cobwebs, beards); 'You stayed.'; 9,999 -> MAX -> 'Oh no... not again.' -> overflow glitch -> reset to frame 0 -> 'Hey... want some tea again?' (Enes chose the overflow ending; the crown hand-over was too close to Boss Wanted). `examples/never_attack.py`, voice `tools/tts/na.py` (cloned, Whisper-checked; very short lines broke -> lengthened EN text), 5 sequences -> **v2 (Enes, 26 Nov): counter bigger + grows with every jump (pop + punch sound), 'Oh no... not again.' -> 'Oh no... the counter is full!' (it is his first time)** -> `renders/never_attack/what_if_you_never_attack_the_final_boss_v2_37s.mp4` (36.9 s, -13.4 LUFS, -1.8 dBTP, check 11/13: FAIL = 1.2x length, WARN = cuts); v1 `..._37s.mp4` superseded. Thumbnails EN/TR, `captions/never_attack.md`, TR sheet `briefs/never_attack_voice_sheet.md` (Enes records 9 lines tonight). CTA toast 1.5 s (Enes).
- **Why do shopkeepers buy your junk?** (Enes: stop chasing emotion, surprise + curiosity, CREEPY): the shopkeeper is a mimic's lure on its tongue; planted no-blink / breathing counter / wet gold / gulps; SHOP menu turns into SELL: HERO; door bites, the shop's windows open as eyes; loop to the next hero. `examples/mimic_shop.py`, voice `tools/tts/ms.py` (cloned, Whisper-checked), 5 sequences -> `renders/mimic_shop/why_do_shopkeepers_buy_your_junk_32s.mp4` (31.7 s, -13.4 LUFS, check 10/13: FAIL = 1.2x, WARN = planned black after the bite + dark doorway, cuts). Thumbnails EN/TR, `captions/mimic_shop.md`, TR sheet `briefs/mimic_shop_voice_sheet.md` (folder `renders/mimic_shop/tr_voice_tts/` ready). Lessons: lid rotation sign (Rx(+a) lifts a back-hinged lid), the pixel font has no '>' or 'Â'.
- **Why do bridge trolls want tolls?** (Claude pitch, Enes approved): nightkit HD, new TROLL + forget_potion bridge + dragon_taxes knight/woman. EN with Enes's cloned voice (`tools/tts/bt.py`, takes checked with Whisper: new `tools/tts/asr_check.py`), 35.3 s. **New: rendered as 5 separate sequences** (Enes: fixes re-render only one) with `tools/render_seq.py` (`--seqs s1,s3` / `--master out.mp4`). TR waits for Enes's own takes (`briefs/bridge_troll_voice_sheet.md`).
- **v2 hook** (Enes: 'hook yok'): narrator says the title first (line 00, Whisper-checked), the troll looms, then asks us for the coin -> `why_do_bridge_trolls_want_tolls_v2_hook_38s.mp4` (37.8 s). Only s1 + s5 re-rendered: the hook is a whole number of frames (70), `render_seq.py --master` reuses same-length sequences that only shifted (verified: reused frames match a fresh render as closely as fresh ones do).
- **v3 lively hook** (Enes: say it more alive so nobody swipes): 39 hook takes (`tools/tts/hook_variants.py` texts x exaggeration x seeds), scored by `tools/tts/hook_score.py` (Whisper words exact + pitch range + loudness punch): only 3 said the words right (high exaggeration -> 'trolls'/'dolls'/echoes). Picked c_0.9_23 'Why do bridge trolls... want TOLLS?!' (pitch range 13.4 st vs 4.7). Cover punch follows the loudest frame of the take. s1 + s5 re-rendered, s2-s4 reused (+5 frames) -> `..._v3_lively_38s.mp4` (37.95 s). Listening file: `renders/bridge_troll/scratch_old/hook_candidates_1to4.wav`.
- **Enes picked v2** (the calmer hook was better than v3): code + voice + seq/ restored to v2 (master rebuilt from the sequences = v2 file, frame diff 0.0). **FINAL EN = `renders/bridge_troll/why_do_bridge_trolls_want_tolls_v2_hook_38s.mp4`**; v1 + v3 in `scratch_old/`. TR: Enes sends 13 takes tonight (Kayıt (1) = hook), folder `renders/bridge_troll/tr_voice_tts/` ready, recipe in `briefs/bridge_troll_voice_sheet.md`; render_seq writes SUB_LANG=tr sequences to `seq_tr/`.

## Newest (26 Nov 2026)
- Save Point Keeper (new story, Claude brief, Enes approved): EN + TR rendered with Enes's CLONED voice (Enes: generate the voices on the PC from all his recordings). Boss Wanted early reading 84 views / 9 % stayed -> ANALYTICS section 22.

## Newest (25 Nov 2026)
- **Evening session (25 Nov):** Boss Wanted (new HD boss, no-voice EN/TR 40 s, then Enes's EN + TR takes -> 43.3 s voiced, picture warped to the takes); the ragebait reel adaptation `examples/sorceress_rage.py` (v2: sorceress = angry voice, knight = ragebaiter; Enes posts a 16.6 s cut `ragebait_vertical_17s.mp4`); shared `nightkit/facerig.py`; `tools/thumb.py frame` mode. New standing rules: thumbnails + caption package after EVERY render, 3-5 hashtags only. Test week until 2 Dec: EN 01:00 + 18:00, TR 22:00 (ANALYTICS section 8). Posted tonight: ragebait 20:40 (off-schedule), Boss Wanted TR 22:00, EN 01:00 -> 48 h checks 27/28 Nov.
- 48 h analytics of 6 shorts, YouTube + Instagram -> ANALYTICS.md section 21. YouTube: 01:00 TR beats 22:00. New rules: title burned into the first 2 s, <= 40 s, fantasy/RPG tropes, end on a question.
- New `nightkit/cta.py`: like nudge as an 'ACHIEVEMENT UNLOCKED / LIKE = +1 XP' toast plus a chime (`CTA=0` turns it off; SUB_LANG=tr gives the Turkish text). Font gained `+` and `=`. It is in examples/boss_health_bar.py at 15.8 s build (13.2 s final), on screen 0.5 s final (Enes), and audio was rebuilt with the chime. Stills: `test_cta_en.png`, `test_cta_tr.png` (not committed). The full video has not been re-rendered yet: waiting for Enes's OK on the look.

## Videos
| Video | Script | Status |
|---|---|---|
| Final Boss A (30.5 s) | examples/final_boss.py | rendered, not posted |
| Final Boss B (60.25 s) | examples/final_boss_b.py | **posted 16 Nov 21:21** (got ~0 views; 2nd post that evening) |
| Guard Forgets A (30.6 s) | examples/guard_forgets.py | **posted 16 Nov 20:30**: ~300 views, 15 % stayed (early reading) |
| Guard Forgets B (59.6 s) | examples/guard_forgets_b.py | rendered, not posted; open question: post as-is (clean A/B) or remake the first 3 s |
| Loot Restocker A (29.9 s) | examples/loot_restocker.py | rendered, not posted; the 60 s B was never made |
| Safe Zone v2 (52.3 s) | examples/safe_zone.py | rendered, not posted |
| One Apple v4 (30.6 s) | examples/one_apple.py | rendered, not posted; for **YouTube + Instagram** |
| Cat Dodge Boss (15 s) | examples/cat_dodge.py (voice `tools/tts/cd.py`; woman = `face_track.girl()`, new cat model) | **dropped by Enes (17 Nov)**, do not post |
| Cat POV (15 s, TikTok) | examples/cat_pov.py (voice `tools/tts/cp.py`; imports cat/room/pizza from cat_dodge.py) | rendered, not posted |
| The Smallest Umbrella (15 s, wholesome) | examples/umbrella.py (voice `tools/tts/um.py`; own duckling, dog, umbrella, rainy street) | rendered, not posted |
| The Camera Under My Bed (30 s, PS1 horror) | examples/camera_bed.py (voices `tools/tts/cb.py`; own man model, bedroom, CRT feed compositing) | **dropped by Enes (18 Nov): too many errors**, do not post |
| Why Do Ghosts Say Boo? (60 s, PS1 horror-comedy) | examples/ghost_boo.py (voices `tools/tts/gb.py`; own ghost, janitor, lantern, corridor) | v4 rendered: 44.2 s cut, 2x subtitles, camera C colour fixed -> `deliverables/why_do_ghosts_say_boo.mp4` (60 s v2 also kept); not posted; QA + critique round 2 clean |
| Why Do Mirrors Copy Us? (60.0 s, PS1 surreal comedy) | examples/mirror_copy.py (voices `tools/tts/mc.py`; own robot, mirror room, 2D reflection sprite) | rendered 18 Nov: critique rounds 1-2 all >= 8, `check.py` 9/9 -> `deliverables/why_do_mirrors_copy_us_60s.mp4`; not posted |
| Why Do Mirrors Copy Us? **v2** (34 s, closer camera, SYNC HUD) | examples/mirror_copy_v2.py (imports mirror_copy.py; voice `tools/tts/mc2.py`) | rendered 18 Nov: critique round 1 all >= 8, `check.py` 9/9 -> `deliverables/why_do_mirrors_copy_us_v2_34s.mp4`; not posted; the 60 s cut had a glint bug (stripe crossed the robot), fixed in `mirror_copy.glint()` (60 s file not re-rendered) |
| Why Do Lighthouses Blink? (60.0 s, PS1 maritime horror) | examples/lighthouse.py (voices `tools/tts/lh.py 1.0`; captain follows the wrong light, is lost, a megalodon (side profile, boat lying in its open jaws) swallows the boat; subtitles 1.25x at 1080x1920) | FINAL 18 Nov, `check.py` 9/9 -> `deliverables/why_do_lighthouses_blink_60s.mp4` (older cuts kept in deliverables: `_v1_calm_ending`, `_v2_escape_then_shark`, `_v3_front_shark`); not posted |
| Misty Valley pilot (7.0 s, Blender 5.3 EEVEE, no narration, SFX only) | blender/misty_pilot.py (MODE=preview/final/audio/mux; frames + MP4 in `~/Documents/blender-shorts/renders/misty_pilot/`) | FINAL 18 Nov: 1080x1920, 96 samples, motion blur -> `misty_pilot_final.mp4`; not posted. Note: EEVEE world volume blocks sun/sky since 4.2, so haze is a volume box |
| One Small Mistake #01: The Save That Killed Him (41.6 s, PS1 dark comedy) | examples/save_killed.py (voice `tools/tts/sk.py`, Kokoro bm_george speed 1.25; reuses FB knight + L10 hall; new purple crystal, potion, HUD/pause menu) | FINAL 18 Nov (approved by Enes): critique r1-r2 all >= 8, `check.py` 12/13 (WARN = planned flash pops) -> `renders/save_killed/the_save_that_killed_him_41s.mp4`; not posted. 41.6 s not 30 s: the brief's 115 words do not fit Kokoro's pace |
| The Save That Killed Him, TikTok cut (20.5 s) | examples/save_killed_15.py (imports save_killed.py, only voice `sk.py --cut 15` + beat times change) | FINAL 18 Nov (approved by Enes, 20.5 s kept): critique r1 all >= 8, `check.py` 12/13 -> `renders/save_killed/the_save_that_killed_him_tiktok_20s.mp4`; not posted. Captions: `captions/save_that_killed_him.md` |
| One Apple 15 s cut (15.25 s) | examples/one_apple_15.py (imports v4 assets; voice `tools/tts/ap15.py`) | rendered, not posted; for **TikTok** |
| Why do final bosses have three phases? (30.4 s, PS1 comedy) | examples/four_phases.py (voice `tools/tts/fp.py` + `fp_vc.py`, Enes timbre via ChatterboxVC; cloak boss over 3 goblins, reuses knight/arena/goblin) | FINAL 20 Nov (no-stop run): scene_qa clean, critique r1-r3, `check.py` 12/13 (WARN = planned hit flashes) -> `renders/four_phases/why_do_final_bosses_have_three_phases_30s.mp4`; not posted; TikTok 15 s cut not made |
| What happens to the guy whose car you steal? (31.6 s, PS1 comedy) | examples/stolen_car.py (voice `tools/tts/sc.py` + `sc_vc.py` + `sc_check.py`; Gary + driver box humans, car, police car, street/house/sunset) | FINAL 20 Nov (no-stop run): scene_qa clean (one known stand-in false positive), critique r1-r3, `check.py` 12/13 (WARN = police-light flashes) -> `renders/stolen_car/what_happens_to_the_guy_whose_car_you_steal_33s.mp4` (v2 with a 1.0 s cold open of the THANKS GARY scene, Enes's request; v1 without it kept as `v1_no_coldopen_32s.mp4`); not posted; captions in `captions/stolen_car.md` |
| Why do final bosses give a speech before the fight? (40.5 s, 14-day test day 1, **22:00 slot**) | examples/skip_speech.py (voice `tools/tts/ss.py` + `tools/tts/vc.py ss`; locked boss/knight/arena; new scroll, boss cape, candles, happy eyes, skip-prompt HUD) | FINAL 21 Nov (no-stop run): scene_qa clean (planned sword contact), critique r1-r2 all >= 8, `check.py` 12/13 (WARN = planned flashes / subtitle changes) -> `renders/skip_speech/why_do_final_bosses_give_a_speech_40s.mp4`; not posted; captions `captions/skip_speech.md` |
| Why do final bosses give a speech before the fight? **v2 31 s re-cut** (30.58 s, 7 Dec, Enes's spec: 30.5-32 s, <= 0.15 s silences, frame 0 = boss walking down from the throne + giant blinking [X] SKIP, first word at 0.10 s, camera/HUD change every <= 4 s, last 2 s "Be honest — do you skip or listen?", hard cut 0.18 s after the last word -> loop) | examples/skip_speech_v2_31s.py (copy of v1; voice `tools/tts/ss2.py`: new line 1 = title question, line 3 cut, silences squeezed to <= 0.14 s; word-pop subs; PART=qa = dais/throne + knight x boss voxel + camera-jump + 9:16 safe-area checks) | rendered 7 Dec, then Enes QA round 1 (7 Dec): scroll tag to the top rows, no small skip prompt at 3 s, over-shoulder cams C1/C3/C4 pulled back + warm back light (helmet was cut / unreadable), end question to the top 18-22 %, +0.08 s before "He was too happy", word-pop 88 px -> 30.67 s, PART=qa 0, scene_qa 0, check 12/13, voices >= +12.1 dB; **APPROVED by Enes 7 Dec, posting Tue 8 Dec** |
| Why don't enemies ever attack all at once? (32.8 s, **new story 21 Nov**, 02:00 slot) | examples/enemies_queue.py (voice `tools/tts/eq2.py` + `tools/tts/vc.py eq2`; flashback: rookie hero + nine goblins + dogpile + mourning ring + grey elder carving the rule board; LEVEL 2 pop; old ticket story kept in `scratch_old/enemies_queue_v2_ticket.py` outside the repo) | scene_qa clean, `check.py` 12/13 (WARN = planned flashes / subtitle changes) -> `renders/enemies_queue/why_do_enemies_attack_one_at_a_time_33s.mp4`; mux used `acompressor=threshold=0.2:ratio=3:attack=5:release=80,loudnorm=I=-14:TP=-2.0` (the plain loudnorm left a 0.1 dBTP peak); not posted; captions `captions/enemies_queue.md` |

| Why is this potion only 1 gold? (39 s, wordless, pilot for `othercreators/RAPOR.md`, 22 Nov) | examples/one_gold_potion.py (brief `briefs/one_gold_potion.md`; no voice, music box + SFX; 270x480 x4, depth outline, HUD counter, flashback) | draft1 rendered: `check.py` 12/13 -> `renders/one_gold_potion/draft1.mp4`; not posted; Enes must watch + listen; weak spots in `reviews/one_gold_potion.md` |
| Why does the tutorial guy never come with you? (34.6 s final = 41.6 s x 1.2, 14-day test day 3, **22:00 slot**, Format 3.0) | examples/tutorial_guy.py (voices `tools/tts/tg.py` + `multi.py` + `vc.py tg`; new tutorial guide (hat, stick, gold ? patch), fence + gate, field, slime, gold jump trails, seasons) | scene_qa clean, `check.py` 11/13 (FAIL = script length: the file is the 1.2x speed-up; WARN = planned pops), critique r2 in `reviews/tutorial_guy.md` -> `renders/tutorial_guy/why_does_the_tutorial_guy_never_come_with_you_35s.mp4` (1.0x kept in `renders/tutorial_guy/scratch_old/`); not posted; captions `captions/tutorial_guy.md` |
| Why do heroes smash every pot? (32.5 s final = 39 s x 1.2, day 3, **02:00 slot**, Format 3.0) | examples/pots.py (voices `tools/tts/pt.py`; new old woman (bun, apron, shawl, gold brooch), cottage + door shelf + shelf wall + table, pots with lids, shards, boy flashback, tea) | scene_qa: two 3-vertex knight/woman overlaps (28.6-29.0 s), `check.py` 11/13 as above, critique r2 in `reviews/pots.md` -> `renders/pots/why_do_heroes_smash_every_pot_32s.mp4`; not posted; captions `captions/pots.md` |
| The Last Respawn (58 s loop, Blender, 23 Nov) | blender/last_respawn.py (puppets + frame handler, numpy sound, mastered final.wav; voices `tools/tts/lrs.py` PLACEHOLDER) | final rendered -> `renders/last_respawn/last_respawn_final_1080x1920.mp4`; **SHELVED** (Enes did not like the story or the render), not posted |
| The Last Respawn - nightkit version (58 s, same camera / staging / timing) | examples/last_respawn_nk.py (reads the Blender export `MODE=export`; zraster + Format 3.0 look) | final rendered -> `renders/last_respawn/last_respawn_nightkit_1080x1920.mp4`, `check.py` 10/11 (WARN = planned pops); **SHELVED** with the Blender version, not posted |
| What if every healing potion made someone forget you? (36.3 s final = 43.5 s x 1.2, 24 Nov, **nightkit HD figures**) | examples/forget_potion.py (voices `tools/tts/fpo.py` + `vc.py fpo`; new `nightkit/hd.py` many-face humans; camp / battle flashback / inn / stone bridge night + dawn) | FINAL 24 Nov (no-stop, Enes approved): `check.py` 9/11 (WARN = planned cut to black + scene cuts / subtitle pops), look_metrics motion 4.1, brightness 52.8, contrast 35.3 -> `renders/forget_potion/what_if_every_healing_potion_made_someone_forget_you_36s.mp4` (1x in `scratch_old/`); not posted; captions `captions/forget_potion.md` |
| What if the dragon was stealing the king's taxes back? (38.6 s final = 46.3 s x 1.2, 23 Nov, **nightkit HD**) | examples/dragon_taxes.py (voices `tools/tts/dt.py` + `vc.py dt`; new HD dragon (jaw, opening claw, folding wings, roll/pitch for flight), horse + rider, knight plate pieces, old woman, captain, soldiers, villagers, kid, tax sacks with seal / patch, coins, torches; cave with a mouth onto the night road + the Last Castle; Hearthmoor square + gate at dawn) | draft round 2: `check.py` 10/11 (WARN = planned cuts / subtitle pops), look_metrics brightness 59.0, contrast 38.0, motion 2.6 (LOW) -> `renders/dragon_taxes/what_if_the_dragon_was_stealing_the_kings_taxes_back_39s.mp4` (1x in `scratch_old/`); not posted; **waiting for Enes**; captions `captions/dragon_taxes.md`, review `reviews/dragon_taxes.md` |
| What if the boss's health bar was the village's? (**v4 story 19.6 s** = 23.6 s x 1.2, 24 Nov, **nightkit HD**, GPT brief + 4 GPT notes) | examples/boss_health_bar.py (cue sheet `briefs/boss_health_bar_voice_sheet.md`, voice `tools/tts/bhb.py`: 5 lines, PLANNED timings, no voice yet; beats set with `F()` final seconds) | v4: the king siphons the village's life through the chain (gold motes window -> chain -> seal -> his crown + halo), wounds go to the village (purple pulse). Hit -> real window dies + HUD 10->9; woman 'The king's seal sends every wound to us!'; knight 'Why?' + castle shot; king on his wall; seal strike close-up; gold reverses, window relights 10/10; halo shatters, crown falls, king kneels; guardian 'Now the king can bleed again.' -> QUEST COMPLETE / VILLAGE SAVED, end. New: KING spec, king_layers, castle_wall_set, life_faces. `check.py` 10/11 (WARN = cuts/flicker), -14.4 LUFS, -1.7 dBTP -> `renders/boss_health_bar/what_if_the_boss_health_bar_was_the_villages_v4_20s.mp4` (older versions kept); master `sh tools/speedup_raw.sh out/bhb_video.mp4 out/boss_health_bar.wav <out> 19.625`; **waiting for Enes's 5 recordings + verdict** |
| The Last Echo (61.7 s, 24 Nov, **nightkit HD**, no speed-up, pasted brief) | examples/the_last_echo.py (brief `briefs/the_last_echo.md`, cue sheet `briefs/the_last_echo_voice_sheet.md`, voices `tools/tts/le.py` DRAFT AI: narrator Kokoro->VC Enes timbre, brother bm_daniel, Aren am_michael, child af_sky; new Aren/young Aren/brother/child/mother specs, ruined round tower with doorway + rubble mound + low passage, memory interior with beam + dust, candle with flame/smoke, ghost = two-pass blend) | `check.py` 11/13 (WARN = planned end fade + cuts), -14.6 LUFS, -1.3 dBTP -> `renders/the_last_echo/the_last_echo_62s.mp4` (draft1 kept); loop: end CU dead candle = frame 0 framing; **waiting for Enes's verdict + his/Betul's 11 recordings** |
| The Last Echo **v2** (58.75 s, 24 Nov, **nightkit HD**, Enes's revision brief) | examples/the_last_echo.py (v1 in `scratch_old/the_last_echo_v1.py`; voices `tools/tts/le.py` 7 lines DRAFT AI, cue sheet `briefs/the_last_echo_voice_sheet.md`) | hook = child's fist knocks; flame bloom -> YEARS AGO memory (brother trapped, knocks, points past young Aren to the moonlit passage, he leads the others out); pointing-hand composition dissolves to the same passage today; child knocks; flash; doorway rubble shifts on Aren; candle on a rock, crawls through, pulls the child out, lintel collapses; mother; candle dies; silence; dead candle. `check.py` 11/13 (WARN = end fade + cuts), -14.4 LUFS, -1.4 dBTP -> `renders/the_last_echo/the_last_echo_v2_59s.mp4` (v1 62 s kept); **waiting for Enes's verdict + 7 recordings** |
| The Last Echo **v3 polish** (59.5 s, 24 Nov) | examples/the_last_echo.py | Enes's polish brief: hook fist hits the stone 3x with dust; brother pinned under a beam across his legs, straining, stones + dust falling on him; pointing shot = high side angle on his upper body (no giant arm); rescue = one side view (kneels beside the mouth, takes the child's forearm, pulls); reunion = mother runs, kneels, arms open, child into her arms (side view); candle flame dies in CU + ambience ducks 85 % for 1.7 s. `check.py` 11/13, -14.3 LUFS, -1.4 dBTP -> `renders/the_last_echo/the_last_echo_v3_59s.mp4`; **waiting for Enes** |
| Fox Wind Gag (10.0 s, 24 Nov, **nightkit HD**, 30 fps, no speed-up, musical lip-sync gag, pasted brief) | examples/fox_wind.py (song `voice/fox.mp3`, reference `voice/fox.mp4` for timing only; new SIR BRISK: own high-density face rig (lids, brows, jaw, cheeks, mouth with teeth/tongue), nasal helm + chin strap, cape, tabard with fox badge, rampart wall + torches, wind leaves) | drop / tempo / vocal entrance detected from the audio (drop 2.315 s src, 128.0 bpm, vocals 3.946 s; clip = 4 beats before the drop .. last downbeat 4 bars later + 0.62 s); gust on the drop, strap snaps, helmet lifts + spins back out of frame; mouth driven by the vocal band; brow flash in the phrase gap; final beat look + off-screen clank + glance. v1 -> `renders/fox_gag/fox_wind_gag_10s.mp4`. **v2 (Enes's face brief, same wind / helmet / music)**: syllable lip-sync (22 sung syllables from vocal-band dips + onsets, vowel colour -> round / wide / open, strong notes -> big jaw), face channels with springs (independent brows, furrow + creases, wide eyes, squint, cheek lift, jaw, round lips), sequence surprised -> one brow (beat) -> narrow + side smirk (beat) -> sing -> one slow blink on a beat in the gap -> final smirk; push-in to a tight close-up after the helmet leaves frame. Preview `renders/fox_gag/fox_face_preview_v2.mp4`, final `renders/fox_gag/fox_wind_gag_v2_10s.mp4`. **v3 (Enes: 'reads as slightly surprised')**: cause = default lid showed white above the iris + both brows held up + smirk faded when singing. Fixed rig (relaxed lid covers the iris top, low brows with big asymmetric range + arch, one-sided smirk corner + opposite corner sinks, press, stronger cheeks) and acting as named poses DEADPAN -> REACT (0.4 s) -> SMIRK (one brow up, eyes narrowed, head tilt, crooked smirk, lands on beat) -> SING (smirk stays on, lopsided brows, strong vowels lift cheeks / brows, rounded = pucker, longest note = squeeze) -> WINK on the gap beat -> SMUG. Previews `preview_v3_three_poses.png`, `fox_acting_preview_v3.mp4`; final `renders/fox_gag/fox_wind_gag_v3_10s.mp4`. **v4 (Enes: cheeks frozen)**: cause = 14 mm vertex spacing vs a 20 mm cheek blob + hard z>0 mask + cheeks driven by the smirk only. Fix: denser head grid across the face only (~8 mm), cheek vertex groups in `expr_def` (apple up/forward/out with an eye guard, outline widens = silhouette, nasolabial fold, mouth-corner skin, pucker hollow), drivers: smile/smirk side, wide vowels bunch cheeks with the jaw, rounded syllables hollow them, lower lids ride the cheeks; a two-cheek grin after the wink. Preview `CHEEKS=1 NPOSE=3|5` -> `renders/fox_gag/cheeks_preview_3poses.png`; final `renders/fox_gag/fox_wind_gag_v4_10s.mp4`. **FINAL (Enes: render the rest of the song, cheeks should not pull all the time)**: clip runs to the song's last full downbeat (FINAL = drop + 24 beats, 13.75 s, 412 frames); phrase-based cheek gain `cg`: smirk phrases hold the cheek, the phrases in between release it (vowels only), smirk returns in the rests; wink pinned to the first verse gap (7.03 s). `check.py` 11/13 as before, -13.9 LUFS, -3.6 dBTP -> `renders/fox_gag/fox_wind_gag_FINAL_14s.mp4`; not posted |
| **Voiced + Turkish-subtitle versions (24 Nov evening)** | Enes's takes in `vocal/boss_health_bar/`, `vocal/the_last_echo/` (own_prep --lines + build own); `SUB_LANG=tr` env in both scripts = Turkish subtitles + Turkish HUD/labels (voice stays English); Turkish glyphs Ç Ğ İ Ö Ş Ü added to `nightkit/font.py` (write Turkish already upper-case) | The Last Echo voiced 66.25 s (no speed-up): `renders/the_last_echo/the_last_echo_v3_voiced_66s.mp4` + `_TR_altyazi_66s.mp4`, -14.4 LUFS, -1.3 dBTP, check 11/13 (WARN = end fade + cuts). Boss Health Bar voiced 20.27 s (x1.2, speedup_raw): `renders/boss_health_bar/what_if_the_boss_health_bar_was_the_villages_v4_voiced_20s.mp4` + `_TR_altyazi_20s.mp4`, -13.7 LUFS, -1.9 dBTP, check 10/11 (WARN = cuts/flicker); his takes are longer than planned, lines 2/3 push later (L-cut over the 'why' shot), castle cut waits for 'Why?' (T_CASTLE). Captions EN + TR + Turkish voice scripts: `captions/boss_health_bar.md`, `captions/the_last_echo.md`. Thumbnails EN/TR (`tools/thumb.py voiced`). **BHB Turkish voice** (Enes's `vocal/boss_health_bar/türkçe/`): copied as `Kayit (n)` into `renders/boss_health_bar/tr_voice_tts/mix`, TTS_DIR = that folder (+ `dt/script.json` copy, dragon_taxes import needs it), own_prep + build own, SUB_LANG=tr render -> `..._v4_TR_seslendirme_20s.mp4` (20.3 s after the own_prep fix, -14.1 LUFS). **Last Echo Turkish voice** (`vocal/the_last_echo/türkçe/`, same recipe, TTS_DIR `renders/the_last_echo/tr_voice_tts`) -> `the_last_echo_v3_TR_seslendirme_62s.mp4` (62.2 s, -14.4 LUFS, -1.9 dBTP after a limiter re-master). **own_prep.py fix**: the record-click trim accepted any burst before digital zeros, so a phone writing digital zeros between sentences lost the FIRST sentence/word (TR LE 3 + 6, TR BHB 5; scan also flags Dragon Taxes Kayıt(1) 0.67 s (likely a lost word) and Forget Potion Kayıt(1) 0.48 s (quieter, maybe a click) in the already-delivered videos: told Enes). Turkish channel: **İkinci Diski Takınız** (ikincidiskitakiniz on YouTube / TikTok / Instagram), TR captions carry #ikincidiskitakiniz. Not posted |
| Why Does the Final Boss Have a Help Wanted Sign? (40.0 s final = 48 s x 1.2, 25 Nov, **nightkit HD**, GPT brief `briefs/FINAL_BOSS_HELP_WANTED_FULL_BRIEF.txt`, **no voice yet**) | examples/boss_wanted.py (new HD final boss: 2.3 m, plum cloak, horned pale-gold crown, eyes visible; HELP WANTED pole sign with 3D pixel text (TR: ELEMAN ARANIYOR); reuses dtx.knight + FB arena; planned timings `tools/tts/bw.py plan`; cue sheet `briefs/boss_wanted_voice_sheet.md`; captions `captions/boss_wanted.md`) | Enes (25 Nov): rebuild the boss in HD, no voice, render everything without asking. Rendered SFX + original 2-bar boss loop + subtitles: `renders/boss_wanted/why_does_the_final_boss_have_a_help_wanted_sign_novoice_40s.mp4` + `_TR_altyazi_40s.mp4`; loop: last frame = frame 0 camera / charge / music phase (4 s loop divides 48 s). Mastered with the speedup_raw chain at I=-14 + 25 ms fade-in (the plain chain gave a 0 dBFS spike in the first 13 ms). **VOICED 25 Nov evening** (Enes's takes `vocal/boss wanted/eng|tr`): takes ran longer (45.7 s at 1x), so F() now warps the picture beats to the actual line starts (no speed change); DUR rounded to whole 4 s music loops -> 43.33 s final. EN `why_does_the_final_boss_have_a_help_wanted_sign_voiced_43s.mp4` (-13.8 LUFS) + TR voice `son_boss_neden_ise_alim_tabelasi_tasiyor_TR_seslendirme_43s.mp4` (-14.2 LUFS, TTS_DIR `renders/boss_wanted/tr_voice_tts`), check 7/7 both. Thumbnails EN/TR + full captions `captions/boss_wanted.md`. Posting plan: EN YouTube 01:00 TR, TR channel 22:00 next day |
| The First To Ever Ragebait — sorceress adaptation (57.57 s, **30 fps**, 25 Nov, **nightkit HD + face rig**, pasted GPT adaptation brief) | examples/sorceress_rage.py (source reel `voice/snapgram.io_fv3w5zze9dpz.mp4`, analysis in `voice/sorceress_src/`: MediaPipe FaceMesh + Whisper; new shared `nightkit/facerig.py` (fox_wind face rig, set_style); notes `briefs/sorceress_rage_beatmap.md`) | **v2 (Enes: roles were backwards, both stared at the camera):** the SORCERESS is the angry off-screen voice (audio-driven mouth), the KNIGHT the calm on-screen ragebaiter (tracked mouth/head), both on the face rig, facing each other; smug troll vs annoyed -> rage. Helmet tremble 4.97 s / pop 33.43 s / fire in the real pause 44.03–44.40 s after her 'UP!'; v1 kept in `renders/sorceress_rage/scratch_old/`. Audio = the untouched source (verified: lag 0, gain 0.9996, residual -50 dB) + a quiet SFX stem -> `renders/sorceress_rage/the_first_to_ever_ragebait_sorceress_v2_58s.mp4`, -14.1 LUFS, -1.8 dBTP. check.py: fps/silence FAIL by design (30 fps source, source pauses). Audio has strong profanity + is someone else's reel (claim risk). Thumbnails EN/TR + captions `captions/sorceress_rage.md`. **Waiting for Enes** |
| Why does the save point keeper count your deaths? (34.0 s EN / 31.3 s TR final, 26 Nov, **nightkit HD**, Claude brief `briefs/SAVE_POINT_FULL_BRIEF.txt` approved by Enes) | examples/save_point.py (reuses forget_potion camp + ADV; new KEEPER, ladle with side A / side B notches, knife, bowl + stone, bedroll, rusty sword, far red gate, respawn motes; voices = **Enes's cloned voice**: `tools/tts/sp.py refs` (per-speaker refs cut from his own takes: N narrator, B tired boss + guardian, K knight) -> `tools/tts/clone_lines.py sp en|tr --takes 3` (EN original Chatterbox cfg 0.2, TR Chatterbox Multilingual) -> `sp.py build own`) | Cover text mid-frame, no POV line (Enes). EN `renders/save_point/why_does_the_save_point_keeper_count_your_deaths_34s.mp4` (-13.3 LUFS, -1.4 dBTP), TR `kayit_noktasindaki_bekci_neden_olumlerini_sayiyor_TR_seslendirme_31s.mp4` (TTS_DIR `renders/save_point/tr_voice_tts` + a copy of `fpo/script.json`, SUB_LANG=tr, PART_PREFIX=sptr, AUDIO_NAME=save_point_tr.wav; -13.5 LUFS), check 11/13 both (FAIL = 1.2x script length, WARN = cuts), critique r1 `reviews/save_point.md`, thumbnails EN/TR, captions `captions/save_point.md`. Master: `sh tools/speedup_raw.sh out/sp_video.mp4 out/save_point.wav <out> <DUR/1.2>`. **Ladle polish pass (26 Nov, Enes):** real ladle (short handle + solid round bowl, light rim / dark hollow), tally-mark notches in groups of five (side A: 14 old + the 99th = the strike that completes group 3, cut inside the ladle close-up; the 100th starts group 4 during 'Get up, kid.'), side B = packed faded tallies over the handle and the bowl back, the knife is a flat blade always aimed at the ladle (grip placed from the notch point, two-pass IK), game-style counters (DEATHS 98 -> 99, HIS OWN DEATHS rolling to 1012, 99 -> 100), ladle turned back to side A during line 11. Narration / timing / subtitles / shot order / soundtrack unchanged (mix bit-identical). -> `..._34s_v2_ladle.mp4` + `..._31s_v2_kepce.mp4`, check 11/13 as before; before/after `renders/save_point/polish/before_after.png`. **v3 (Enes: odd knife grip at the end; like toast 1.5 s here):** the blade now leaves the thumb side of the fist square to the forearm (palm from cross(forearm, blade), wrist iterated so the tip lands on the notch); CTA dur F(1.5), same start -> EN `..._34s_v3.mp4`, mix still bit-identical, check 11/13. **TR clone rejected (too artificial, few TR refs): Enes records the TR lines tonight** (sheet `briefs/save_point_voice_sheet.md`, he may edit the TR text) -> own_prep + build own + SUB_LANG=tr render with the v3 picture |
| Why do bridge trolls want tolls? (35.3 s final = 42.4 s x 1.2, 26 Nov, **nightkit HD**, Claude brief `briefs/BRIDGE_TROLL_FULL_BRIEF.txt`) | examples/bridge_troll.py (new TROLL = hd.human 2.45 m + nose/ears/tusks/moss (hair colour = skin: 'bald' draws a dark side band), toll bucket with rising coin heap, trowel, toll lantern, crack + mortar patch, falling stone, dust, BRIDGE HP HUD 7 -> 6 -> 3 -> 27; reuses fp bridge + dtx knight/woman/sack/coin; voices `tools/tts/bt.py` refs = sp_refs (troll = B pitched -2 st), `clone_lines.py bt en`, `asr_check.py bt` (Whisper small.en, rejected 'Cross, then.' -> 'Fine. Go ahead and cross.'), `bt.py build own` (+ troll pitch + inner-pause tighten)) | 5 sequences in `renders/bridge_troll/seq/s1..s5.mp4` (+ manifest.json) -> master `renders/bridge_troll/why_do_bridge_trolls_want_tolls_35s.mp4`, check 11/13 (FAIL = 1.2x script length, WARN = cuts / HUD pops), -13.1 LUFS, -1.8 dBTP; loop: last 0.5 s = frame-0 camera, palm rising. Thumbnails EN/TR, captions `captions/bridge_troll.md`. Note: nightkit `fov` is HORIZONTAL. **Waiting for Enes's verdict + TR takes** |
Captions ready: `captions/final_boss.md`, `captions/guard_forgets.md`, `captions/one_apple.md` (`captions/cat_dodge.md` exists but that video was dropped), `captions/cat_pov.md`, `captions/safe_zone.md`, `captions/smallest_umbrella.md`, `captions/camera_under_bed.md`.

## Newest work (18 Nov 2026)
- The Smallest Umbrella (15 s, revised cut): rendered, not posted (`examples/umbrella.py`).
- Cat POV (15 s, TikTok): rendered, not posted (`examples/cat_pov.py`). Cat Dodge Boss and The Camera Under My Bed were dropped by Enes.
- MISS (archer + goblin, `miss/`): standalone project (numpy + Pillow + ffmpeg only), both cuts render with `python render.py --cut master|extended`; steps 1-6 done, README.md and NOTES.md (DEVIATIONS) are written (step 7 done). Narration is skipped (no offline TTS on that machine).
- Start of a new chat: read ONLY this file and `PIPELINE.md` (the skill `.claude/skills/nightkit-short` has the production order). Use `WORKFLOW.md` for the GPT + Claude split, `CHANNEL_PROMPT.md` is the briefing prompt for GPT.
- NEW: `WORKFLOW.md` (GPT + Claude division of work) and `CHANNEL_PROMPT.md` (briefing prompt for GPT).

## Newest work (18 Nov 2026, evening) - Insert Disc 2 sessions
- New videos made this session (all in `examples/`, rendered, not posted): `mirror_copy.py` (60 s) and `mirror_copy_v2.py` (34 s, the better cut; imports the 60 s file), `lighthouse.py` (60 s, final story above). Captions are not written yet for these three.
- Lessons from Enes's feedback (apply to new briefs): big, close character in frame 0; hook with a HUD / danger readout; do not follow a brief literally if it hurts retention (ANALYTICS 9-11: 61 s stories keep 56-58 % on YouTube, the first 10 s decide); subtitles 1.25x drawn at 1080x1920 (`sub_overlay()` in lighthouse.py), not 2x; narration must not be cut mid-sentence.
- Weak spots known in `lighthouse.py`: the megalodon is a blocky low-poly model; the empty-sea hold at 54-57 s is flagged as a still stretch (intentional); Claude cannot listen, so sound was only measured.
- `mirror_copy.glint()` fixed a bug in the 60 s mirror video (stripe crossed the robot); that video was not re-rendered.

## QA tools (added 18 Nov 2026)
- `tools/qa/critique.py` (scored review rounds, log in `reviews/<script>.md`), `tools/qa/check.py` (final-file check),
  `tools/qa/regress.py` (which videos changed after a shared change; baseline `tools/qa/baseline.json`, 13 scripts).
  Process summary: `.claude/skills/nightkit-short/SKILL.md`; details in PIPELINE.md (last section).
- Ghost Boo v4 (2x subtitles, camera C colour fix) cleared critique round 2; log in `reviews/ghost_boo.md`.

## Tools added after reviewing an outside pipeline (18 Nov)
- `tools/qa/script_lint.py`, frame scan in `tools/qa/check.py`, `nightkit.motion` glide/creep/dolly/kick, `nightkit.audio.duck_envelope`; details in the last section of PIPELINE.md. Story shape is in CHANNEL_PROMPT.md.

## In progress: The Lightning Missed (series: What Happens Next?)
- Enes approved a NEW series inside Insert Disc 2 (real science fact + retro-game logic joke; do not repeat old formats). Voice locked (80 words, ~32.8 s), decisions in `briefs/lightning_missed.md`. Next: asset lock (courtyard, shield, poses) -> `examples/lightning_missed.py`.

## In progress: THE LAST 10 SECONDS (series), ep. 1 "The Dungeon Collapse"
- Enes chose the idea (collapsing dungeon, HUD timer 10.0 -> 0.0, loss aversion, ends with one apple). Script `examples/last10_collapse.py` (58 s), voice `tools/tts/l10.py`. Draft 2 rendered, critique round 2 in `reviews/last10_collapse.md`; not posted. Open: pacing of the 19-30 s thought beat.

## Local PC notes (18 Nov 2026, Enes's Windows PC)
- Setup done here: `pip install scipy soundfile kokoro-onnx onnx`, Kokoro files in `tts/`, ffmpeg via `winget install Gyan.FFmpeg`
  (new shells: `$env:Path += ";$env:LOCALAPPDATA\Microsoft\WinGet\Links"` until restart). Renders go to `..\renders\<project>\`.
- kokoro-onnx 0.4.7 has no `create_timed`: `tools/tts/emph.py` now has a fallback that reads the duration output of `kokoro-dur.onnx`.
- `tools/qa/scene_qa.py`: new optional `allow_teleport=[(who,t)]` for planned in-shot resets (respawn under a white flash).
- PowerShell 5.1: `Start-Process -Environment` does not exist; set `$env:PART` before each `Start-Process` for parallel parts.

## Next video (20 Nov 2026): "Why do final bosses have three phases?" - FINAL APPROVED by Enes (video + voice), captions in `captions/four_phases.md`; 5 small fixes listed in `reviews/four_phases_review.md` (optional, not required for posting)
- Brief: `briefs/four_phases.md` (3 goblins in a cloak; the knight joins them -> 4 phases; the old goblin gets a day off). To be built on the PC (nightkit). Voice: Chatterbox cloned Enes but with an Indian-English-sounding accent (Enes does not want it); next = test ChatterboxVC (English source -> Enes timbre) on line 1, see the brief's Voice section for the order.

## Next video (20 Nov 2026): "What happens to the guy whose car you steal?" (trend: new open-world crime game)
- Brief `briefs/stolen_car.md`, captions `captions/stolen_car.md` (game name only as one hashtag in the description: Enes's decision). PC task in `GO.md`.

## 14-day single-format test (from 21 Nov 2026)
- Plan, posting rules and the topic queue: `briefs/SERIES_14_DAYS.md`. Two "Why do <game trope>?" videos a day, scheduled: 22:30-23:30 TR (~60 s story) and ~01:00 TR (~30 s); best videos on weekend evenings; YouTube is the main platform (posting rules in the series plan). Day 1 = `briefs/skip_speech.md` + `briefs/enemies_queue.md` (GO.md).
- **Day 1 built on the PC, 21 Nov (no-stop run)** - both MP4s in the video table. Voice option 1 for both (Kokoro bm_george -> ChatterboxVC -> Enes timbre); new generic `tools/tts/vc.py <name...>` replaces the per-video `*_vc.py` copies; `ss.py` has reusable `src()` / `build()` (`eq.py` imports them; the mixed-sample-rate fix from sc.py is built in). All lines pass `sc_check.py` (pitch +3..+14 % of the reference, no clipping). **Enes must listen.**
- skip_speech: 40.5 s, not the brief's ~32 s (97 words + skip montage + an 11-minute time-lapse; the slot allows 40-60 s). Weak spots: the locked boss has no mouth, so "speaking" is gestures + a filtered murmur; the over-the-shoulder gate shots show the boss's back + cape on the right third; the heroes are the same knight recoloured (orange / green / purple / blue).
- enemies_queue: 29.2 s. Set = the loot_restocker hallway (the brief allowed hall or arena; the last10 hall needs `tts/l10`, not on this PC). Frame 0 shows #47's face + the ticket "47"; the fight at the front is revealed by a camera swing at 0.9-1.9 s (not in frame 0 as the brief said). Font has no '&': the menu says SAVE AND QUIT. Two silent gaps found by `check.py` (15.5 s after the quit, 26.5 s after the last hit) were filled with a low pause hum + torch crackle and a short "defeated" jingle.
- Next (GO.md): Claude writes the day-2 briefs (queue #4 NPC weather, #2 mimic).

- **21 Nov 2026 audio fix (GO.md):** the day-1 crackle line (`rng.random(n)<p` gate) is replaced by `nightkit.audio.soft_fire()` in `skip_speech.py` and `enemies_queue.py`; audio + mux re-run, both MP4s overwritten (picture unchanged), `check.py` 12/13 as before. Jumps > 6x local level: skip_speech 1793 -> 600, enemies_queue 1910 -> 378; the rest are the planned square-wave SFX (the same count with the fire removed: 578 / 351). Fire = -44 / -48 dBFS RMS, voice -12 dBFS. The old line still sits in the already posted `four_phases.py` and `save_killed.py` (not touched). **Enes must listen.**

## Day 2 (21 Nov 2026, PC, no-stop run, Tone 2.0)
- **Why do NPCs repeat the same line?** (40.5 s, 22:00 slot, re-voiced fast 21 Nov): `examples/npc_well.py` (voice `tools/tts/nw.py` + `tools/tts/vc.py nw`; new old villager + wife box humans, stone well + windlass + rope, dusk village, lantern, ring, RPG dialogue box; knight reused, heroes recoloured by cape only). `scene_qa` clean (one planned contact: the old man takes the ring), `check.py` 12/13 (WARN = hard cuts / dialogue box pops) -> `renders/npc_well/why_do_npcs_repeat_the_same_line_40s.mp4`; not posted; captions `captions/npc_well.md`. All 13 lines kept; 0.3 s between lines; the climb is compressed to ~3.4 s. `scene_qa`: one 3-vertex knight/old-man overlap at 32.8-33.3 s (the ring hand-over, not visible).
- **Why do mimics pretend to be chests?** (23.2 s, 02:00 slot, re-voiced fast + picture fixes 21 Nov): `examples/mimic.py` (voice `tools/tts/mm.py` + `vc.py mm`; chest with a hinged lid, teeth/tongue/eyes only after "learned to bite", coin, hero hands, stone alcove, one torch). `scene_qa` clean, `check.py` 12/13 -> `renders/mimic/why_do_mimics_pretend_to_be_chests_23s.mp4`; not posted; captions `captions/mimic.md`.
- Voice for both (re-done 21 Nov per GO.md, four_phases pace): Kokoro bm_george speed 1.22, pauses 0-0.15 s inside a line, ~0.3 s between lines (was 1.0 / 0.45 s) -> ChatterboxVC -> Enes timbre; `sc_check.py` all lines ok (pitch +5..+11 %). **Enes must listen.**
- Sound: new `nightkit.audio.soft_fire()` (day-1 crackle fix) is used in mimic only; npc_well has no fire. Jumps > 6x local level: mimic 379, npc_well 478 (planned SFX; no per-sample gate anywhere).
- Weak spots: see `reviews/npc_well.md` and `reviews/mimic.md` (limbs + contacts scored 7 in both: the ring hand-over and the montage hands in mimic (kneel pose and opening brightness fixed in round 3); the old man glides instead of walking; mimic's quiet stretch is gone (longest voice gap 1.2 s, npc_well 0.8 s). Mimic picture fixes done: big pointed teeth + dark red mouth + tongue, frame 0 lid open a crack with breathing and a tooth glint, the tongue rises when calm so the coin sits visibly on it with a steady glint).

## ONE TAKE (optional extra system, 22 Nov 2026)
- Named by Enes. One continuous take, the camera breathes with the story, bright hero object, counters, loops. Rules `briefs/STYLE_one_take.md`, test `examples/onetake/mimic_v2.py` (26 s), tool `tools/qa/look_metrics.py`. PC final render: GO.md.

## Next steps
Cancelled by Enes (20 Nov 2026): the old list (48 h stats, Loot Restocker caption, Guard Forgets B decision) is dropped.
New briefs as Enes sends them (follow PIPELINE.md; QA with `python tools/qa/scene_qa.py examples/<script>.py`).

## 19 Nov 2026 - Antosiyanin loop short (Sapkali Molekul)
- `examples/anthocyanin_loop.py` (pure Pillow/numpy 2D pixel art, no Blender; Kokoro TTS with lang=tr, SFX synthesized, ffmpeg now on PATH).
  `audio` -> `preview` -> `video` -> `qa`. Output: `renders/anthocyanin/anthocyanin_loop_v1.mp4` (1080x1920, 70 s, 17 MB, -14.2 LUFS).
- QA: frame 0 == frame 2099 pixel-exact (also after H.264: QP 18, forced I-frames at 0 and 2099); palette = 6 colours only; last VO ends 67.9 s.
- Not verified by ear: Turkish pronunciation (English Kokoro voices + espeak-tr) - Enes must listen; swap to ElevenLabs if bad.

## 20 Nov 2026 - Enes's own English voice (Chatterbox)
- Chatterbox TTS server is installed at `D:\chatter\Chatterbox-TTS-Server-2.0.0` (web UI `http://localhost:8004`, `start.bat`). Reference recordings are in its `reference_audio\` (`enes_main/curious/deadpan/excited.wav`) and `voice/enes_ref_main.wav` (gitignored).
- Enes tested 3 ways (VC from Kokoro, TTS with his reference at cfg 0.0/0.2, TTS with a Kokoro reference) and chose **2b**: original Chatterbox, reference `enes_ref_main.wav`, exaggeration 0.5, cfg_weight 0.2, seed 3000 ("harika"). The Turkish accent came through the reference at the default cfg 0.5.
- Tool: `tools/tts/enes.py lines.json <name>` -> `$TTS_DIR/<name>/<key>.wav` + `script.json` (same shape as the Kokoro scripts). Run it with the Chatterbox embedded Python (system Python has no torch/chatterbox); stop the web server first (VRAM). Output matches the approved 2b file exactly.
- Gotchas: Turbo ignores cfg_weight/exaggeration (use the original model); `cfg_weight=0.0` crashes in this chatterbox version (tool uses 1e-6); original model files are in the HF cache (downloaded 20 Nov). Not wired into a video yet; the three tone references (curious/deadpan/excited) are short (5-8 s) and untested.

## 20 Nov 2026 - stolen_car (second GO.md task, no-stop run)
- Built per `briefs/stolen_car.md`: `examples/stolen_car.py` (Gary's car stolen 900 times; lock, alarm, second car, keys + sandwich + note; car returns dented at sunset; Gary at the window; driver with 5 wanted stars, THANKS GARY note, police, he sprints off). No game name/logo/character/map/music in the video. Render: `python tools/render_parts.py examples/stolen_car.py --prefix sc --audio stolen_car.wav --out ../renders/stolen_car/x.mp4` (~50 s).
- Voice: option 1 as in four_phases (Kokoro bm_george -> ChatterboxVC -> Enes timbre), all 11 lines pass `sc_check.py` (pitch +4..+13 % of the reference, no clipping). BUG FOUND + fixed in `sc.py build vc`: sentences pulled by rubberband came back at 48 kHz while the others stayed 24 kHz, so mixed rates were concatenated (line 3 got a 2.5 s hole). `sc.py` now resamples every sentence to one rate. `fp.py` has the same latent code but its checked output was fine; not touched. Enes still has to listen.
- v2 (Enes asked): the video starts with 1.0 s of the end scene (note slapped on, police lights, driver sprints; no voice, FX only), then the story from frame 0 of Gary. `PRE`/`TEASE0` in the script; total 32.6 s; first cut was 2.3 s, Enes: too long.
- Weak spots left (2 scores at 7): Gary is small in the driveway shot (lines 3-4); keys / sandwich / note contact is only suggested by the arm over the cabin; police cars are plain dark boxes; sound judged by measurement only (-14.3 LUFS, -1.5 dBTP, no gap > 0.6 s). script_lint hints (pace 2.97 w/s, no pivot / question beat) ignored on purpose: the brief fixes the narration.
- scene_qa: the driver stand-in jumps at 29.08 s (QA only, he is not drawn before he steps out). Untracked scratch files `test1.png` etc. stay uncommitted.

## 20 Nov 2026 - four_phases (GO.md task, no-stop run)
- Built per `briefs/four_phases.md`: `examples/four_phases.py` (cloak boss 3.6 -> 2.4 -> 1.2 m, three hits, cloak slips, goblin reveal, knight + goblins under the cloak, 4 phases, old goblin day off). Render driver: `tools/render_parts.py` (parallel parts + concat + loudnorm mux, ~1 min).
- **Voice option used: 1 (ChatterboxVC).** Kokoro bm_george speaks each sentence (`tools/tts/fp.py src`), `tools/tts/fp_vc.py` converts to `voice/enes_ref_main.wav` (Chatterbox embedded python), `fp.py build vc` assembles. VC pitch follows the source loosely, so each sentence is pulled to ~+5 % of the reference pitch (clamped +-2.5 st) with rubberband. Automatic checks (`tools/tts/fp_check.py`): no clipping (peak 0.95), longest pause 0.22 s, pitch +5..+9 % of the reference (116 Hz), every line fits its window. Fallbacks 2/3 were not needed. **Enes must listen** (accent, artefacts from VC + pitch shift); the Kokoro-only version is `fp.py build src`.
- Brief inconsistency (kept the brief's picture): the new boss counts 4 phases, but the old goblin sits outside, so only knight + middle + kid are under the cloak (3 members). Cloak height / HUD show 4.8 m / "PHASES: 4" as written.
- Weak spots: sword contact on the cloak reads weakly from the side camera (limbs+contacts 7/10); goblins step into the cloak skirt (a hop hides most of it); the old goblin's cup is a plain white box; sound judged by measurement only (-14.1 LUFS, peak -1.4 dBFS, no gap > 0.6 s between voice-level sounds). Script lint hints (no "Wait...?" beat, no explicit "because") ignored: the narration is fixed by the brief.
- Setup note: `tools/tts/lr.py` must have been run once (loot_restocker.py reads `tts/lr/script.json` at import).

- 20 Nov 2026: Enes scheduled four_phases and stolen_car (TR 23:00 and 21 Nov 02:00, for the Europe / USA evenings); thumbnails made with `tools/thumb.py`. Next: read both at 48 h, fill ANALYTICS.md section 13.

- **21 Nov 2026 (Enes's request, both day-2 videos):** the question (line 1) is now a centred title card (outlined text, no box, ~34 % from the top); every other sentence uses a roomier subtitle box (scale 7.0, letter spacing 6.9, line height 12.8, wider padding, 130 px from the bottom). npc_well dialogue box moved up 18 internal px so a 4-line subtitle never touches it. Mimic bugs fixed: teeth poked through the closing lid (they retract now), the coin glint beam poked through the closed lid, frame-0 title no longer a subtitle. Re-rendered both MP4s, `check.py` 12/13 each (WARN = planned pops).

- **21 Nov 2026 (hooks + own voice):** punchier questions: mimic "Why did this chest learn to bite?", npc_well "Why has this man said the same line for forty years?" (line 2 now "It is the only thing he says."); voices regenerated, mimic line 1 no longer off-pitch (was 209 Hz). Enes may record the lines himself: `briefs/ENES_VOICE_SCRIPTS.md`; put his per-sentence wavs in `tts/<mm|nw>_own/<key>_<i>.wav`, run `python tools/tts/<mm|nw>.py build own`, then `render_parts.py` as usual (ss.build mode `own` only trims silence). Both MP4s re-rendered, `check.py` 12/13.

- **21 Nov 2026 (skip_speech + enemies_queue, Enes's request):** both got the new subtitle style + the question as a centred title card (skip_speech hook now "Why do final bosses give a speech nobody hears?", `tools/tts/ss.py` re-voiced; the PRESS X TO SKIP prompt moved up). enemies_queue got a completely new story (see its row and `briefs/enemies_queue.md` v3). skip_speech.mp4 re-rendered (check.py 12/13). **Enes must listen.**

- **21 Nov 2026 (Enes's own voice, enemies_queue):** Enes recorded the 15 sentences of the new story (`vocal/enemies_queue/Kayit (1..15).m4a`, sentence order = `tools/tts/eq2.py` D order; raw files NOT committed). `tools/tts/own_prep.py eq2 vocal/enemies_queue` removes the record-button click, trims, levels; `python tools/tts/eq2.py build own` assembles (RMS-levelled lines, soft limiter, pauses from the D table) -> `tts/eq2/` (the AI version is kept in `tts/eq2_synth/`). The video re-timed itself: 45.4 s. Final: `renders/enemies_queue/why_do_enemies_attack_one_at_a_time_45s.mp4` (check.py 12/13, -14.6 LUFS, -1.7 dBTP, longest voice gap 1.3 s). Same workflow for the other videos.
- **21 Nov 2026:** enemies_queue final = the own-voice render sped up 1.2x (ffmpeg `setpts=PTS/1.2,fps=24` + `atempo=1.2`, then compressor + loudnorm): `renders/enemies_queue/why_do_enemies_attack_one_at_a_time_38s.mp4` (37.8 s, -14.7 LUFS, -1.7 dBTP). The 1.0x version (45 s) is in `scratch_old/`.

## Day 3 (23 Nov 2026, PC, no-stop run, Format 3.0) - tutorial_guy (22:00) + pots (02:00)
- **New shared tools:** `nightkit/look.py` (`outline()` ported from one_gold_potion.py, which now imports it; `follow_group()` group framing with bisection + ternary search on the blend; `blend_pts()` eased entry/exit of a helper; `Path` = Catmull-Rom camera track whose speed never drops to zero; `smooth_shot()` temporal smoothing of the group framing; `Subtitles` = speaker-coloured subtitles, question = title card (`card_y/card_sc/card_n` options); `hud_counter()`), `tools/tts/multi.py` (several voices: narrator via VC, characters raw Kokoro, `build src|vc|own` with per-sentence Enes takes), `tools/qa/framing.py` (middle third %, camera speed, subject height per time; no render), `tools/speedup.sh` (the 1.2x step). `NW.human()` got optional `hair`, `coat_col`, `acc` and `kind='boy'` (defaults = old output; run `python tools/qa/regress.py compare` after changes).
- **Format 3.0 result:** guide in the middle third in 97 % of frames, woman 100 %; frame 0 subject 52 % / 48 % of the height; the camera is never static (>= 0.09 m/s); cuts: tutorial_guy 1 hard cut + 1 dissolve, pots 2 hard cuts.
- **Voices:** narrator = Kokoro bm_george -> ChatterboxVC (checked with `sc_check.py`: +5..+9 % of the reference). Characters raw: guide bm_fable, hero 1 am_michael (-2 st), hero 2 af_nicole, hero 3 am_adam (+4.5 st), knight am_onyx (soft); pots: woman bf_emma, heroes am_adam / bm_lewis / am_michael, knight am_onyx. `sc_check.py` flags the characters on purpose (different pitch); the pitch tracker is unreliable on short lines. **Enes must listen** to all five voices. Recording lists: `briefs/ENES_VOICE_SCRIPTS.md` (`tts/tg_own/`, `tts/pt_own/`, then `python tools/tts/<tg|pt>.py build own` + `render_parts.py` + `tools/speedup.sh`).
- **Deviations from the briefs:** tutorial_guy is 34.6 s final, not 42 (the story needs less; no padding); the SPACE key cap shows only on the guide's two lines (no tooltip in frame 0: title card + counter already there); hero 2's cape is teal (the knight owns blue); title card sits at 20 % from the top (not 34 %) so it does not cover the face; pots: the "shelf" of the last line is the door shelf where the pot stands, and the woman does not leave her spot at tea (table next to her).
- **Weak spots:** box-human limbs (hop over the gate, lid lift, seated knight legs look like slabs); sound judged by measurement only; a season pop at the end of the rain crane; the hero line `3b` in pots is measured at 92 Hz by an unreliable tracker.
- Rebuild: `python tools/tts/<tg|pt>.py src`, `<chatterbox python> tools/tts/vc.py <tg|pt>`, `python tools/tts/<tg|pt>.py build vc`, `python tools/render_parts.py examples/<tutorial_guy|pots>.py --prefix <tg|pt> --audio <tutorial_guy|pots>.wav --out ../renders/<name>/scratch_old/<name>_1x.mp4`, `sh tools/speedup.sh <1x> <final>`.

- **23 Nov 2026 (later): Enes REJECTED both day-3 videos** (many bugs; stories too simple and boring; emotion does not land) and deleted the renders (the MP4 paths in the video table no longer exist; they are not posted). The code, voices recipe and tools stay in the repo. Enes will review and rewrite the stories himself and send them back; do not rebuild tutorial_guy / pots from the old briefs. Lessons: plant a detail that the twist reverses, give the key emotional beat a wordless 2-3 s, narrator states less; never call a video good from tool output alone (Claude cannot watch/listen).

## 23 Nov 2026 - THE LAST RESPAWN, phases 1-3 (PC, Blender) - STOPPED at the gate
- Merged the cloud branch `ccr-91720a78-gihjic` into `misty-pilot` (ANALYTICS: the PC's Four Phases section is now 20).
- `blender/last_respawn.py` (alley + tower + chamber, puppets posed by a frame handler, numpy sound, loop-time design) and
  `tools/tts/lrs.py` (Kokoro placeholders). Outputs in `renders/last_respawn/`: `frame0_1080x1920.png`, `last_respawn_hook_0001-0192.mp4`,
  `last_respawn_loop_0001-0216.mp4`, `sheet_mid.png`. Details, measurements, problems and the time estimate: `reviews/last_respawn.md`.
- **Waiting for Enes:** continue in Blender or move the episode to nightkit; knight pop at the loop boundary OK or not; his 13 voice takes
  (`briefs/last_respawn_voice_sheet.md` -> `vocal/last_respawn/`).
- **Later (Enes: continue in Blender, keep the knight pop):** the whole film is animated; full preview
  `renders/last_respawn/last_respawn_full_0001-1392.mp4`. Waiting for: Enes's look OK, his voice takes, then the final render.
  **After the Blender film: make the same film in nightkit** (identical camera / timing / staging, only our graphics) - import the
  track data from `blender/last_respawn.py`.
- **Later still (Enes: "visual bugs; the story is good but far too many silent parts"):** script v2 = 23 lines (10 new, all
  placeholder Kokoro; `SCRIPT` in `blender/last_respawn.py` is the source, the voice sheet is updated), a quiet score bed
  (pad + heartbeat, ducked under voices, music-free loop boundary) and a camera/staging pass (11 new cuts, every speaker in frame,
  no camera inside bodies/gears, HUD at the top, shells in a V, emblem above the panel, the 14.6 s wipe no longer flies through
  the knight). Full preview remuxed; details in `reviews/last_respawn.md`. **Enes now has 23 lines to record, not 13.**


## 23 Nov 2026 (late) - The Last Respawn SHELVED, back to nightkit
Enes: "let's go back to the old way; I liked neither this story nor the render. If you can raise the polygon count this much,
we get more detailed visuals with nightkit." Decision: no more Blender episodes for now; next shorts in nightkit, with more
detailed models. Measured on the nightkit port (zraster, 270x480, one process): 2,500-4,900 faces per frame in 0.2-0.4 s per
frame, z-buffered (no painter's-sort errors with interpenetrating parts). The Last Respawn code stays in the repo, unused.
Next: Enes's rewritten stories (tutorial_guy / pots) or a new brief; build the characters/sets with far more faces than before.

## 24 Nov 2026 - Forget Potion in nightkit with HD figures (PC, no-stop to final)
- Enes: "nightkite dön" -> the Forget Potion brief (written for Blender) built in nightkit. New shared module `nightkit/hd.py`:
  many-face humans (~1,300 faces: lofted torso, round limbs, 2-bone IK arms/legs with hand/foot targets, fingers with grip,
  shaped head with eyes/brows/nose/mouth decals and face states incl. 'blank', hair styles short/messy/long/pony/bun/bald,
  beard, helmet, apron, cloak) + props (potion with glowing liquid, wooden horse, sword). Asset sheet: `ASSET=lineup|faces|props`.
- Story changes approved by Enes: the wooden horse is planted in the ring portrait (young Mira holds it); line 13 kept.
- Voices: narrator Kokoro -> ChatterboxVC (line 01 re-made at -1.4 st, was +27 % pitch), characters raw Kokoro per the brief.
  **Placeholders - Enes must listen**; own takes go to `tts/fpo_own/<key>_<i>.wav` then `python tools/tts/fpo.py build own`.
- Rebuild: `python tools/render_parts.py examples/forget_potion.py --prefix fpo --audio forget_potion.wav --out ../renders/forget_potion/scratch_old/forget_potion_1x.mp4 --parts 8`
  then `sh tools/speedup.sh <1x> <final>` (~4 min total on this PC, ~0.5 s/frame per process).
- Known weak spots (only seen on stills, not watched in motion): kneeling legs / sitting skirt clip into the ground, the battle shot
  is small and dark, the inn interior is a flat glowing wall, hand contacts (grab, horse hand-over) are approximate; sound judged by measurement only.

## 23 Nov 2026 - Dragon Taxes in nightkit (PC)
- Enes approved Forget Potion ("güzel") and decided: **every short in nightkit from now on**, even when a brief says Blender.
- Brief riefs/dragon_taxes.md built as examples/dragon_taxes.py, lines exact. Story additions approved by Enes before the build:
  frame-0 HUD "QUEST: SLAY THE DRAGON" (struck through on "I found the real thief", paid off by QUEST UPDATED - PROTECT THE VILLAGE);
  wordless patch beat (the old woman finds her own sewn patch on the torn sack, strokes it, hugs it); wordless kid beat at dawn
  (first coin, waves at the dragon's shadow, the dragon dips a wing).
- Voices PLACEHOLDER: narrator Kokoro -> ChatterboxVC; Knight am_adam, dragon bm_george at -7 st (the brief's -4.5 st measured almost the
  narrator's pitch) + cave echo in the mix, woman bf_emma (same voice as Mira in forget_potion), captain bm_lewis. Own takes: 	ts/dt_own/<key>_<i>.wav, python tools/tts/dt.py build own.
- Rebuild: python tools/render_parts.py examples/dragon_taxes.py --prefix dt --audio dragon_taxes.wav --out ../renders/dragon_taxes/scratch_old/dragon_taxes_1x.mp4 --parts 8
  (~8 min on this PC) then sh tools/speedup.sh <1x> <final>. Asset sheets: ASSET=dragon|cast|horse|props; frames: TEST=t1,t2.
- Weak spots (seen on stills only): hand contacts on sacks / coin approximate, the knight's face pales in torchlight, wing tips cropped in the
  wingbeat, 23 cuts, motion metric LOW; sound judged by measurement only.

## 23 Nov 2026 (later) - Enes's review of Dragon Taxes + Forget Potion -> v2 of both
- Shared fix in `nightkit/hd.py`: right-hand thumbs were mirrored (Mira's wave showed the thumb down); `hand(..., side)` now mirrors the right hand.
  Affects every hd figure (only forget_potion + dragon_taxes use hd).
- **Dragon Taxes v2** -> `renders/dragon_taxes/what_if_the_dragon_was_stealing_the_kings_taxes_back_40s.mp4` (39.9 s, check 10/11, contrast 37.8,
  brightness 57.4, motion 2.6 LOW; v1 in `scratch_old/v1_...`): dragon head rebuilt (closed, rounded snout + jaw; the open half-tube read as a pipe),
  smaller eyes; the woman's hands stay outside the sack; open-faced knight helmet above the brows (eyes visible) with a blue plume; dawn sky dome
  (gradient, clouds, sun halo, birds); flight pose (`fly=True`: tail streams back, legs tucked, slower bigger flaps). **LOOP**: after the last line the
  king's poster "QUEST: SLAY THE DRAGON - REWARD 500 GOLD", then 0.75 s of the cave just before frame 0 (last frame -> frame 0 is one step).
- **Forget Potion v2** -> `renders/forget_potion/what_if_every_healing_potion_made_someone_forget_you_39s.mp4` (38.6 s, check 9/11 = planned black + pops,
  motion 4.0, contrast 35.1; the approved v1 is `scratch_old/v1_approved_..._36s.mp4`): line 08 is now "...he found Mira. The woman he loved. Dying."
  (only 08 re-voiced; old VC files backed up in `tts/fpo_vc_backup_23nov`), the ring portrait shows grown-up Mira, the wooden horse is removed
  everywhere (line 13: her hand rises to his face and stops), the gulp hand sits beside the chin, the ring hand stays in front of the chest.
  **LOOP**: after the black, 1 s of the camp just before frame 0 (he lifts the next potion).

## 23 Nov 2026 (night) - Enes's own voice in Dragon Taxes + Forget Potion
- Enes recorded every line himself, one file per LINE (`vocal/Dragon Taxes/Kayit (1..15).m4a`, `vocal/forget_potion/Kayit (1..16).m4a`; not committed).
- New: `python tools/tts/own_prep.py <dt|fpo> <folder> --lines` -> `tts/<name>_own/<key>_all.wav`; `multi.py build own` uses a whole-line take,
  trims clicks / faint breaths (< 0.06 s or < -33 dB at the ends; quiet spoken words stay), levels quiet parts gently (max +12 dB, pauses untouched)
  and places each sentence break at the pause nearest its text-length position (for subtitle timing). Every dropped part was checked by numbers only.
- Voice totals: dt 40.5 s (AI 33.5), fpo 45.0 s (AI 39.1): his reading is slower with dramatic pauses; the pictures re-time from script.json.
- Forget Potion own voice -> `renders/forget_potion/what_if_every_healing_potion_made_someone_forget_you_enes_44s.mp4` (43.6 s, check 9/11 = planned black + pops,
  -14.1 LUFS, motion 3.7). Dragon Taxes own voice -> `renders/dragon_taxes/what_if_the_dragon_was_stealing_the_kings_taxes_back_enes_45s.mp4`.
- Enes must listen: line fpo 09 ("One potion could save her.") holds only ~0.7 s of loud speech in the raw take; the dragon lines are his natural
  pitch + the cave echo (no pitch shift).

## 23 Nov 2026 (late night) - Betül's voice for the female lines (extra versions)
- Betül recorded Dragon Taxes lines 2, 6, 13 (old woman) and Forget Potion 11, 15 (Mira): `vocal/<folder>/Betül/` (not committed).
- Separate builds with `TTS_DIR=renders/<project>/betul_tts` (mix folder = Enes's takes + hers); Enes's own-voice versions untouched.
  -> `renders/dragon_taxes/what_if_the_dragon_was_stealing_the_kings_taxes_back_betul_45s.mp4` (44.7 s, -14.3 LUFS)
  -> `renders/forget_potion/what_if_every_healing_potion_made_someone_forget_you_betul_43s.mp4` (43.1 s, -14.1 LUFS)
- Fix: `own_prep.py` skipped all speech of takes without the record-button click + digital silence (her phone); now the click is
  skipped only when digital zeros follow in the first half. Enes's takes give identical results.
- DT 06 subtitle split set by hand to the 1.25 s pause (auto split was 0.26 s).
- **Enes chose the Betül versions of both to post** (23 Nov); not posted yet.

## 23 Nov 2026 (late) - thumbnails + captions for Dragon Taxes + Forget Potion (Betül versions)
- `python tools/thumb.py hd dt|dt_b|fpo` (new `make_hd`: frame_low + upscale, no subtitles, Betül timing via TTS_DIR).
  -> `renders/dragon_taxes/thumbnail.png` (0.7 s: knight vs dragon in profile, "THEY SENT HIM / TO SLAY IT / WRONG VILLAIN"),
  alt `thumbnail_b.png` (31.1 s: knight stands in front of the dragon; dragon head front-on reads as a blob);
  `renders/forget_potion/thumbnail.png` (26.75 s: raised potion under the bridge, "ONE POTION / SAVES HER / HE FORGETS HER").
- `captions/dragon_taxes.md` + `captions/forget_potion.md` now full packages (YouTube, TikTok, Instagram, pinned comment).

## 1 Dec 2026 - Quest Egg horizontal pilot asset handoff
- Codex built and rendered the v2 assets for the 5:10 horizontal pilot. The story and integration notes are in
  briefs/quest_egg.md and the reusable models and preview commands are in examples/quest_egg_assets.py.
- v2 shows an opaque closed shell before the hatch, clean rock-bird feathers, and a gate that descends in guides
  as its brake releases and the chains unwind. Claude will stage the episode from these assets.

## 1 Dec 2026 - effects library + two briefs (PC)
- NEW `nightkit/fx.py` (Enes: "efekt üretelim, repoya ekleyelim"): one shared module for effects that every short re-wrote before.
  WORLD (face lists, put in a layer): sparks, puff, dust, flames, embers, shock_ring, pillar, coins, heal, dissolve (breaks into
  glowing pixels), render_distance (world only exists near a point, edge crumbles into cubes), rain, snow, fireflies, lightning,
  magic_circle, slash, fireball. SCREEN (final float frame): flash, shake (edge-held, no roll wrap), zoom/zoom_punch, speed_lines,
  impact frames, glitch, dither_wipe, iris, vignette + heartbeat, tape, freeze, hold_time (hit-stop time remap), ripple, pixelate,
  letterbox, fade, chroma, outline_text, popnum. All pure functions of t + seed (PART-safe, loop-safe with loop=DUR).
- NEW `nightkit/sfx.py`: matching 48 kHz sounds (whoosh, slash, impact, boom, poof, sparkle, heal, coin(s), level_up, magic,
  dissolve, riser, zap, rain_bed, glitch, rewind, scratch, heartbeat, shockwave), all with ramped edges (no clicks).
- Demo reel `examples/fx_demo.py` (32 labelled effects + sounds, 87.2 s, -13.6 LUFS) ->
  `renders/fx_demo/nightkit_fx_demo_87s.mp4` (+ `_telefon.mp4` 720p for the phone). Waiting for Enes's picks/notes.
- Briefs for Wednesday 2 Dec (waiting for OK): `briefs/village_edge.md` (R2 "Why can't NPCs leave their village?", Roblox format
  ~60 s, darker open ending, no "part 2" text) and `briefs/boss_waits.md` (O1 "Why do bosses wait while you heal?", ~33 s).
- Wrong Item posted 30 Nov 22:00, NPC Line 1 Dec 01:00 (EN). One "AI slop" comment on NPC Line (Enes deleted + blocked).
- 1 Dec later: fx 26 (tape) + 28 (ripple) redone per Enes (VHS rewind: chroma bleed, torn bottom band, dropout streaks, running
  SP timecode; ripple: strong refraction band + bright rim + RGB split). Enes OK'd the rest of the catalogue ("başka zaman yenilerini ekleriz").
- O1 boss_waits v1 rendered: `renders/boss_waits/why_do_bosses_wait_while_you_heal_v1.mp4` 28.6 s, -13.4 LUFS, check 11/13
  (FAIL = script length (x1.2 master, expected), WARN = planned pops). Voices `tools/tts/bh.py` (G goblin +4 st, B boss -6 st + echo,
  S shopkeeper, K hero). Thumbnails EN/TR, captions `captions/boss_waits.md`. TR subtitles not wired (WordPop EN only).
- boss_waits v2 = FINAL (Enes: "harika olmuş hikaye", short is OK): 17 s eye slip fixed (look -0.85 slid the iris out; looks now <= 0.4 +
  head turn, blended). `renders/boss_waits/why_do_bosses_wait_while_you_heal_v2.mp4` 28.6 s. Posting Wednesday 2 Dec.
- R2 village_edge v1 rendered (Enes approved the brief 1 Dec; narrator = Betul's clone): `renders/village_edge/why_cant_npcs_leave_their_village_v1.mp4`
  58.9 s, -13.2 LUFS, check 9/13 (FAIL script length = x1.2 master; WARN black/frozen = the planned void + the 1.3 s black after QUIT).
  Voices `tools/tts/ve.py`: refs from `vocal/betül's vocals/` (T Tam <- child.m4a, M Mom <- warm.m4a, X Mom tense <- scared.m4a, G guard <- Enes K -2.5 st).
  One rule drives every picture: `fx.render_zones` (village radius R around VC + the hero's ring; the band crumbles into cubes).
  Thumbnails EN/TR + `captions/village_edge.md`. Waiting for verdict. Known weak: Tam is small in frame 1 (~20 % height).
- R2 v2 = plot A "RESPAWN" (village_edge v1 rejected: no plot, unreadable animals/sign/houses, named-unseen Uncle Bram, helmet face,
  choppy voice). New red dragon `nightkit/dragon.py` v2 (one lofted neck-body-tail, muscle masses, digitigrade legs, membrane into the
  flank; Enes's sprite refs; sheet `examples/dragon_sheet.py`). `examples/village_respawn.py` (VOICE=vr Betul narrator / vrm Enes narrator):
  `renders/village_respawn/why_cant_npcs_leave_respawn_betul_v1.mp4` 41.8 s + `..._enes_v1.mp4` 36.4 s, both -13.3/-13.4 LUFS, no silence.
  New timber-frame `house2()`, carved MILLBROOK sign (text mapped in perspective), bedroom set, dragon cave + hoard, respawn = dissolve
  out + reversed dissolve in. Thumbnails EN/TR + `captions/village_respawn.md`. Waiting for Enes's pick (Betul vs Enes) + notes.
- 1 Dec evening, RESPAWN v1 verdict: **Betül narrator wins**, but "the story is choppy and everything goes through everything":
  suitcase upright inside Bram, everyone + the dragon walked THROUGH the sign (it stood on the road), barrel looked silly, dragon ran
  through Tam. v2 (Betül only, `VOICE=vr`): MILLBROOK **gate arch** over the road (board bottom 3.62 m > dragon, text both faces,
  depth-tested), every crossing filmed from outside looking back through the arch, paths solved to cross on the respawn beat, dragon
  nose locked >= 1 m behind Tam, suitcase at his side, barrel = disguise to the armpits (eyes darting), bed shots reframed frontal +
  patchwork quilt, low landing shot, wordless beat = 4 shots (Tam looks -> POV arch -> POV AFK hero + dragon -> Tam decides),
  Bram holds the frying pan from his first scene and Tam snatches it, runs around the AFK hero, the dragon lowers its head to sniff -> KLANG.
  New QA `tools/qa/overlap_qa.py` (layer-vs-layer voxel overlap; clean except dragon-vs-own-dust and the pan hand-off).
  Render: `renders/village_respawn/why_cant_npcs_leave_respawn_betul_v2.mp4`.
  **Enes 1 Dec: v2 APPROVED ("Ağzını yerim çok tatlı olmuş video").** Posting Wednesday 2 Dec with O1 boss_waits.
- 1 Dec: Codex joins the repo. AGENTS.md + WORKING.md lock board. Role split = option 1 (each agent owns whole videos in parallel, the other cross-reviews before Enes).
- Village Respawn v3 (Codex, two requested fixes): the opening uses a flared wrapped apron for Bram. The chase stays on the
  dragon through its pixel dissolve for eight more frames before Tam reassembles in bed. s1, s3 and s4 were rendered again.
  Master `renders/village_respawn/why_cant_npcs_leave_respawn_betul_v3.mp4` (41.8 s, 1080x1920, 24 fps, -13.3 LUFS, -2.0 dBTP).
  Opening apron clearance checked on every pre-dissolve build frame. The chase overlap scan found 0 windows. EN/TR thumbnails retain the v2 designs.
- Village Respawn v4 (Claude, 2 Dec, Enes: "after 'Tam saved us!' the story is over, viewers leave"): `ENDING=cheer` (default; `ENDING=full` = v3)
  ends on the cheer, drops the shortcut twist + bed3, then a 1.25 s tail = the opening shot BEFORE frame 0 (Bram runs at the sign with
  his suitcase again, opening jig bars + footsteps before beat 0) -> seamless loop. Like toast 1.5 s (was 0.5). Only s5 re-rendered
  (s1-s4 copied from v3 into `renders/village_respawn/v4/seq`). Master `renders/village_respawn/why_cant_npcs_leave_respawn_betul_v4.mp4` 37.1 s.
- 1 Dec: Quest Egg (Claude staging, `examples/quest_egg.py`, no narration: picture + HUD cards + sound). PREVIEW reel before the
  full 4-6 min episode (Enes asked): open (0:00-0:10 cold open: thrown egg snaps back, CANNOT DROP, gate brake releases, run,
  bird shadow over the bridge, feather, title), gate (2:35 beat in one shot: gap still open, mother calls x2, egg clicks x2, he turns
  back, gate slams), hatch (ending: clicks, lid tips over, chick hops into the helmet, NEW QUEST: BABYSIT, he presses ACCEPT).
  `renders/quest_egg/quest_egg_preview_v1.mp4` (36.2 s, 1920x1080, -14.2 LUFS, -1.4 dBTP, check.py 7/7). Enes approved the preview (1 Dec).
- 1-2 Dec: Quest Egg FULL EPISODE v1 (Claude): `examples/quest_egg_episode.py` (imports the approved pieces from quest_egg.py),
  `renders/quest_egg/quest_egg_v1.mp4` (4:19, 1920x1080, 24 fps, -14.0 LUFS, -1.0 dBTP, check.py 9/11: warns = end fade + cuts).
  Pieces: open, flash (sepia EARLIER THAT DAY on the bridge: finds egg, RETURN TO OWNER, sets it down, it returns; >> NOW, two clicks),
  merchant (RPG text boxes: "MY EGG!", crate, the egg returns, "IT'S A VERY LOYAL EGG.", shadow, "NOPE!"), bird (lands on the road,
  shield up, two calls / two clicks, shield down, offer, bell scares her off), gate (approved), after (FAILED, OWNER: THE MOTHER),
  span (board drops, shield laid over the gap), give (hand + egg + beak insert, she draws it in, QUEST COMPLETE, helmet off and set
  down), hatch (approved), end (BABYSIT DAY 1 timer, INSERT DISC 2). Knight = silent hero; shield on his back until the bridge.
  New tech: Q.CUR_T handheld camera drift (no frozen holds), pose smoothing of hand/head targets over 0.2 s (SM/KNX/MER) against
  snaps, font glyphs < >, fast filt_short inside build_audio (Sound.filt_short pads to the whole buffer: 50+ min for a 4-min mix).
  Mastering: compressor + two-pass loudnorm (render_seq's one-pass undershoots). Thumbnails thumbnail_en/tr.png, captions/quest_egg.md.
  Codex cross-review done 2 Dec (WORKING.md).
- 2 Dec: Quest Egg v2 (Claude, Codex review fixes): `renders/quest_egg/quest_egg_v2.mp4` (+ `_720p_phone.mp4` sent to Enes), same 4:19 timing.
  Fixed: listening arm (0:46), merchant handoff egg jump (1:14), merchant run arm pop (1:38), mother's takeoff flip (2:13: hop back,
  turn on the ground), far-bank crowding + turn (3:15), helmet reach elbows (3:45). Re-rendered s1-s4. check.py --size 1920x1080 9/11,
  -14.0 LUFS, -1.5 dBTP. Mastering now ends with alimiter=limit=0.79 (loudnorm alone left TP -0.8). Enes: OK but silent + too slow ->
- 2 Dec: Quest Egg v3 (Claude): narrator (Betül clone, nötr.m4a) + merchant (Enes clone K -1 st), sheet briefs/quest_egg_voice_sheet.md
  (approved), voice tools/tts/qe.py (21 lines, all ASR 1.0). Cut 4:19 -> 3:01 WITHOUT re-timing the animation: quest_egg_episode.py
  KEEP = kept source spans per piece (new2src/src2new), VO = (line, piece, source time); every stem is built on the source clock and cut
  with the same list (20 ms crossfades), voices laid on the new clock with ducking (voice/bg >= 10.3 dB, median 16.7; STEMS=1 exports
  stems). Burned narrator subtitles (balanced 2 rows); merchant keeps his RPG box. `renders/quest_egg/quest_egg_v3.mp4` (+ phone copy
  sent), check.py 9/11, -14.0 LUFS, -1.7 dBTP. Chapters updated in captions/quest_egg.md. Enes: 12 notes -> TR needs his own takes.
- 2 Dec: Quest Egg v4 (Claude), Enes's 12 notes on v3: EARLIER / NOW / the title spoken; the card lines apart (He found it on a bridge /
  Return to owner / Owner... unknown); knight's hands outside the shell in the handoff (wide_hands); merchant turns to the crate and lifts
  the lid with both hands (lid_edge); PLEASURE DOING BUSINESS kept + voiced; the mother sweeps low over the road with heavy wingbeats
  (M_PASS); the refusal reads: a RETURNING ITEM cast bar INTERRUPTED by the bell, THE OWNER LEFT THE AREA, GATE CLOSING!, gate drops for
  real; the gate line voiced (muffled); the nest on a clifftop (nest_world replaces A.ridge: meadow into the haze, rim, cliff, valley,
  mountains, pines, basalt lookout) + a crane-down establishing shot with an OWNER'S NEST marker; HUD box fits its sub rows; the end
  mirrors the cold open (chick set down by the road, snaps back, CANNOT DROP) so the reel loops. 8 new lines + 3 changed (qe.py keys
  21-28). `renders/quest_egg/quest_egg_v4.mp4`, 3:08.
  POSTED 2 Dec ~12:00 TR by Enes on YouTube (EN, long-form 16:9) and TikTok. Read it at 48 h and ~7 days (long-form: watch time, CTR,
  search/browse share). Enes after v4: no more horizontal renders, every new video native vertical 9:16; no vertical cut of Quest Egg.
