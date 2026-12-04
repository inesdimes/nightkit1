# Tibs v2 handoff — 4 Dec

Approved source: briefs/dungeon_torches.md v2. Tibs kit completed. The story is unchanged. Help Yourself remains on hold.

## Files

Copy the three files under examples/ to the existing NightKit examples/ directory and add this handoff under Notes for the other agent in WORKING.md. Review first if a file already exists. The original checkout was read-only for this session. Commit the three modules after reviewing them as [codex]. The voice and final continuous scene are Claude's build.

- examples/torches_assets.py
- examples/torches_environment.py
- examples/torches_music.py

## Assets

- Coordinate conventions: metres, Y up, local +Z is character front, horizontal FOV. Build time is continuous seconds. Use the series knight from quest_egg_assets.
- `tibs(pose, belt_box=True, sweat=..., t=...)` solves the 0.90 m derived goblin and returns dressed faces. `tibs_pose(base, yaw, action, t=..., progress=...)` gives samples for run, reach, hop, thumbs_up, wipe, panic, spin, collapse, strike, kneeling_point, catch, point_pole. Progress is 0–1. Supply the moving base and edit IK targets for actual choreography. The left hand makes the pointing/wiping cues. The right hand carries the 1.60 m pole.
- Read `tibs_anchors(pose)` after solving for both hands, their axes, helmet and the belt attachment. Passing a world `pole_axis` also returns rotation, grip, tip and butt. `lighter_pole(grip, rotation, flame=..., t=...)` takes local +Y from grip to tip (1.36 m); the butt sits .24 m behind the grip. Use the same transform for the light and wick contact. `matchbox(center, rotation, scale=1, matches=3, slide=0)` gives a .284 m closed box and connected sliding tray. For a hand match, `strike_match(contact, direction, flame=..., t=...)` places the match relative to its grip. Compose the physical match strike and box throw in the scene.
- `manager_pose(base, yaw, action, progress=...)` supports wall_pose, turn, glare, sigh, throw, point. `manager(pose, eyes=0..1, dark=True/False, t=...)` uses the existing boss model. Dark=True returns just the searching eyes. `manager_anchors(pose)` exposes both eye centers and the solved right throw/point hand. Keep the dark looking-around proxy and the lit wall-facing pose in believable screen relationship at the reveal.
- `horn_shadow(pose, light, plane, normal)` projects the actual horn geometry onto a plane. From the tested setup, start Tibs at (.51, .015, 10.91), yaw -pi/2, head (.050, -.03, -.04), light (.181, .738, 10.955), use `env.SHADOW_WALL`. The wall-facing shot starts at (-.25, 1.35, 9.64) toward (1.46, 1.45, 11.04), 57°. Sweep the offscreen Tibs and his light slightly to move the shadow. Keep his physical body outside the frame for the fakeout. This is a hard silhouette. Geometry and lighting around the projected patch still come from the set.

## Sets and staging

- `corridor_environment(t, states=..., door_open=0..1, rat=True)` and `corridor_lights(t, states=..., extra=())`. Torch state values are names or (state, seconds since ignition). States are unlit / poof / lit. Pass consistent states to geometry and lights. 0.25 s POOF with sparks, then lit. `FIXTURES[id]` gives (wall position, inward normal), `torch_wick(*FIXTURES[id])` gives the world wick. `HIGH_TORCH` is .60 m above the others. `CORRIDOR_PATH` and `DOOR` are in one world space with the round room. Use cool fill in the corridor and the `FOG` and `AMBIENT` values as a starting point.
- Hop reference: base (-.78, y, 12.78), yaw -1.22, use hop progress 0–1 for each jump. Multiply the additional base y adjustment (-.14 / -.104 / -.040 m per jump) by sin(pi * hop_progress). Solve Tibs, then aim the pole at the high wick. At the three apexes the wick gaps were .0972 m, .0622 m, .0002 m. Ignite only at the third contact. The knight's initial waiting mark in the mock was (-.29, 0, 14.13).
- `boss_room_environment(t, fire=..., since=..., door_open=...)` and `boss_room_lights(...)`. States unlit / whoomp / lit, 0.25 s WHOOMP. `BRAZIER_CENTER`, `BRAZIER_WICK`, `BOSS_MARK`, `KNIGHT_MARK`, `TIBS_ROOM_MARK`, `DOOR_HINGE` are stage marks. The door leaves the center clear when open. Render corridor and room together during the entrance camera glide. Extend the corridor cooler fill into the doorway only as needed. Use ambient ~.24 for the dark room reference.
- Preview camera starts, horizontal FOV: opening (.57, 1.28, 3.26) toward (.61, 1.32, 5.64), 48° (knight moves toward -Z in this isolated mock). In the continuous scene, mirror the direction of the relevant blocking and ignition if using the +Z path. Hops (.90, 1.31, 11.45) toward (-.58, 1.25, 13.30), 57°. Dark room (14.32, 1.58, 15.63) toward (19.75, 1.69, 14.53), 52°. Reveal (13.99, 1.37, 15.08) toward (17.38, 1.21, 13.84), 67°; the foreground kneeling study puts Tibs at (15.21, 0, 14.76).

## Score and verification

- `score(cues, dur, sr=48000)` returns float32 stereo music and stings. Pass named (name, start, end) rows or a mapping with **build seconds**. DEFAULT_CUES is the nominal 42 s build, master 1.2x to ~35 s. Use actual VO times in staging. Seven cue names: sneak, light_run, chase, heartbeat, blind_sting, whoomp, reset. The heartbeat is in stings and the music stem is silent through that cue. Use one heartbeat track. Thump, strike, POOF and story SFX are scene-owned. The score is original, synthesized with the existing DSP helpers. CLI `python -m examples.torches_music <folder>` writes the default WAV stems and isolated cues.
- Two preview passes at 270 × 480 plus 2x close crops. Fixed mirrored door lettering, box tray separation, obstructed goblin eyes, broad flame sprites, oversized chest flare, silhouette size/profile, and the high-wick contact. Checked 156 goblin and 48 manager pose samples via NightKit bodycheck with zero flags. Verified the grip by preview crops and solved anchors, and the three hop gaps by measurement. Corridor and boss room each have two visibly animated geometry layers. Seven cue WAVs plus both stems pass the 6× local RMS sample-jump test and have zero endpoint jump. Peaks: music −16.87 dBFS, stings −10.87 dBFS; both 42.0 s at 48 kHz.
- Known limits: viewport clips are individual technical studies with proxy poses; stage the full no-cut move and VO timing separately. Crop checks cover the posed prop holds. Do motion overlap QA for the roll, knee plant, pointing, match transfer and boss throw once they are staged. The long pole can sweep into wall props on a wide arm swing. Keep the caught box readable and check the red eyes against the lit boss's screen position.

Local previews, WAV stems and QA: C:/Users/USER/Documents/Codex/2026-12-01/cd-c-users-user-documents-blender/outputs/tibs.
