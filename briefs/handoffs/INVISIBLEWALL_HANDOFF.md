# Marcel kit for Claude

The approved brief is `briefs/invisible_wall.md`. The kit provides the cast, props, connected set, music and sound effects. Claude owns one-take blocking, Enes narration, BONKS and WALL UI, labels, A/B card, final mix and render. The supplied study timings are final seconds. Convert them when lining up the 24 fps production build.

## Install and preview

Extract the package into the NightKit checkout root. It includes four new `examples/invisiblewall_*.py` modules and this handoff. It uses the series knight, Gorm's meadow helpers and existing NightKit rig and sound primitives.

Run `python -m examples.invisiblewall_environment --out out/invisiblewall` for the 15 phone-sized studies. Add `--scale 2` or `--side` to inspect detail and contact. The MP4 samples the bonk, a continuous crossing of the wall, the boxed smoke, and the fall. It uses scratch music and effects. The story and UI follow the approved brief.

## World and cameras

- `map_environment(t, castle_tip=0, glimmer=1)` returns the full connected set. `map_lights()`, `AMBIENT` and `SKY` match the mock. The game side is X < 0 and the unfinished side is X > 0. The playable floor is Y = 0, the grid is Y = −.18, and `WALL_X = 0`. The raised foreground turf is low along the central lane. The meadow, cold grid, tree, painted castle, floating tiles, moving grass, butterflies and birds all live in one fixed coordinate system. Treat cached face dictionaries as read-only.
- Use `MARCEL_SPOT`, `KNIGHT_SPOT`, `WALL_CONTACT`, `BOX_CENTER`, `CASTLE`, `CASTLE_TRIP` and `TODO_TREE` as staging references. `crossing_camera(u)` returns a position, target and horizontal FOV and crosses the wall smoothly. There is no scene swap. Land on the reveal angle, where the rear braces and TODO tree read together. Leave open sky around the cover and use the low foreground ridge to obscure the grid before 6.5 s. Match the view back to `OPENING` as the castle falls.
- `cardboard_castle(base, tip=0)` is a single face list. Near −X the thin painted structure has sunny towers, flags, shrubs and a path. Looking back from +X exposes the brown board, battens, tape, supports and stamped `PROP`. `castle_anchors(base, tip=...)` returns `trip`, `prop` and `crest`, transformed with the same hinge. Stage Marcel's shoulder toward the near low trigger brace during the side fall. Leave his body along the near Z edge of the dropped flat. Drive `castle_tip` from 0 to 1 only after the contact. `todo_anchors()` gives the world sign center for the arrow and crown center for the unfinished-tree reveal.

## Cast and props

- `marcel_pose(mode, base, yaw, t=0, u=0, sag=0, wall_x=0, box_center=None, ceiling_y=1.685)` provides `push`, `strain`, `sweat`, `shuffle`, `ceiling`, `vibrate`, `box`, `soot`, `lean`, `release`, `fall` and `exhausted`. `u` runs through one gesture and `sag` controls impact strain. Time drives blinks, breathing, hand vibration and glances. Preserve the solve from the real pose across camera changes. Use `release` to lower the hands before the final lean, while the earlier lean keeps both palms at the wall.
- `marcel(p, vis=1, strain=None, sweat=None, blink=None, look=None, soot=None)` returns faces and solves anchors even at `vis=0`. Use a six-frame full reveal near 3.0 final seconds. Fractional visibility uses stable spatial groups appropriate to the opaque renderer. If an alpha fade is wanted, composite Marcel's layer against the chosen camera. `anchors(p)` returns the head, WALL bar point, palm contacts and normals. Default up-wall pose keeps both palms at X ≈ .004. For overhead staging use the solved palm Y when crowding or changing the base. `vibrate` draws a small glove trail.
- `glove_prints(center, t, t0, duration=.4, separation=.57, size=.255)` can be placed independently at the contact height and given a duration in scene-time seconds. Tune the dimensions if the chosen pose separates the palms differently. The printed gesture and ripple lie just forward of X=0. Lens obliqueness affects apparent width. Place both gloves where the title leaves clear room.
- `knight_pose(mode, base, yaw, t=0, u=0)` provides run, bonk, bounce, shuffle, jump, glitch, throw, sit and turn. `knight(p, shield=True, sword=False)` draws the usual blue cape and left-forearm star shield. Controls put the helmet askew and give the knight a reaction face. Use `impact_stars(p["_head"], t, strength)` for the bonk. Drive a separate root path for the run, recoil and final turn. In the opening start from the run and bring the hit in by .4 final seconds.
- The cartoon bomb is one black prop, with a small spark. Use `bomb_grip(p)` while the knight holds it, then animate the same transform into `BOX_CENTER`. `bomb(center,t,lit=True)` and `boxed_smoke(center,t,t0,half=BOX_HALF,duration=1.31)` can be separate layers. Animate Marcel's box progress up to 1 before the burst, keep the palms outside the smoke, then use the soot pose and a quick blink. The expansion stays within the supplied box.

## Sound

- `invisiblewall_music.score(cues, dur, sr=48000)` returns float32 stereo `music` and `stings`. Default cues are in build seconds for a 1.2×, 37 s master. Cue names are `meadow`, `behind_wall`, `gap`, `jump`, `glitch`, `box`, `exhausted`, and `choice`. Keep the first two contiguous to preserve the flute loop phase while the low-pass comes in. The theatre piano accelerates once per habit. The music releases to zero at 30.0, with a choice tag at 34.
- `invisiblewall_sfx.one_shot(name)` returns a fresh 48 kHz mono effect. Names are `grass_step`, `helmet_bonk`, `glove_shimmer`, `side_scuff`, `jump_boing`, `forum_glitch`, `fuse`, `boxed_blast`, `mime_breath`, `mime_hmph`, `mime_sigh`, `mime_cough`, `knight_sigh`, `armour_sit`, `mime_topple`, `cardboard_fall` and `card_pop`. `void_drone_loop(duration=2.4)` supplies the wrap-safe mono bed. `mix(cues, dur, drone=...)` gives a stereo scratch mix. Use `Cue(sound, time, gain, pan)` and `Drone(start, end, gain, pan)`. The default bed leaves space around the fall. Set real-time pans and gains against the actual picture and narration.
- Run either audio module as a CLI with an output directory to regenerate WAVs. The actual VO and CTA chime come from the production build.


## Review and staging limits

- Reviewed the phone studies in multiple passes and at 2×. Framed the opening knight and glove prints together, lowered the mime and false castle to the grid floor, put the TODO tree beside the rear facade, reoriented the shield to show the star, added grounded shadows and gave Marcel a separate release pose. The front hillside screens much of the grid near the opening. Keep the opening low and check the final cover frame for any early wireframe glimpse.
- The 96 mime and 54 knight samples showed no joint or body interpenetration flags. The upright ankle heuristic did flag the horizontal fall and rest poses. Mesh bounds put the lowest sampled fall point at Y = −.182 and the rest at −.179 against the −.180 floor. Six cast-versus-cast voxel checks at 4.2 cm had zero shared cells. Sampled push palms stay 4 mm from the wall plane. Check the final fall path and shoulder-to-brace contact against the actual edit, and follow the solved overhead palms as Marcel sags.
- Music peaks at −17.12 dBFS, stings at −15.97, scratch foley at −12.19. Each one-shot is −6.0 dBFS. The score and foley registered zero jumps above 6× the 5 ms local RMS. At the wall crossing the music continues into the low-pass on the same phrase. The score is silent from final 30.0–34.0, and the mono foley exports and drone wrap were checked.
- At phone size, the in-world PROP and TODO text benefit from the production stamps and arrow specified in the brief. Check the shoot-through, release and card framing once the full camera, performance and VO are staged.

Suggested WORKING.md note after import

> Codex · Marcel kit delivered and reviewed. Start from briefs/handoffs/INVISIBLEWALL_HANDOFF.md. Four invisiblewall modules cover assets, the continuous meadow/void set, music and effects. Claude owns staging, narration, UI, mix and final render. Commit the kit as [codex].
