# Ten Potions kit for Claude

Approved story and shot plan: `briefs/boss_shop.md`. The four modules supply Grimbold, his props, the continuous dungeon, and procedural audio. Claude owns the one-take build, voices, counters, final mix and render.

## Build entry points

- `examples.bossshop_assets`: `boss(P, disguise=0, mustache=0, mustache_tilt=0, cloak_scrap=0, tail_wag=0, tail_swipe=0, tail_target=None, expression=None)` uses the NightKit human rig. Draws a red armoured demon or the same character crouched in the shop disguise. A full costume change can happen while the hero cannot see him. `tail_wag` is a phase in radians, and `tail_swipe` runs from 0 to 1. Use `tail_sweep_plane`, `tail_points` and `tail_tip` to time the knight hit. For the shelf gag, ease the world-space `tail_target` towards `JAR_TAIL_CONTACT` at the jar's shoulder.
- `boss_pose(mode, base, yaw, t=0, u=0, disguise=0)` provides 16 blocking poses. Build continuous transitions in the scene. In the tunnel, use `run` or the lower `crawl` pose. Use face values or a `face.Track` for the mouth motion. Named expressions are grin, roar, pant, whisper and neutral.
- Solve each actor once and use `anchors(P)` for hands, mouth and tail. For the moustache, start the pinch at `mustache_rip_target`. Switch the mounted moustache off and draw `mustache(P["mustache_in_hand"], P["_RH"], tilt=...)` as the hand pulls away. `knight(P)` reuses the series knight. `knight_shield(P)` attaches the star shield to the solved left forearm, and `knight_sword(P)`, `potion_grip(P, side="r")` use the solved right grip.
- `potion(grip, rotation, fill)` has its cork on local +Y, with the grip at the bottle's shoulder. `coin`, `coin_stack`, `coins`, `skull_chest`, `shop_bell`, `jar` and `star_purse` can be placed independently. The chest fills progressively, and the visible full chest with an open lid includes the spill and star purse. Turn Grimbold toward the chest for the pour and choose the nearest solved hand or a world-space hand target. For the jar fall, call the set with `jar_present=False` and carry a loose `jar()` into the fall at the shelf. Its `broken` argument advances the shards after the hit.

## Set and camera

- `examples.bossshop_environment.dungeon_environment(t, door=0, crystal=0, fill=0, lid=0, bell=0, jar_present=True, hanging_cloak=False)` returns one face list. Use `dungeon_lights(t, crystal=..., extra=...)` for the scene lights. The shop side is +Z. The throne room is -Z. Floor is `FLOOR_Y=0`.
- `COUNTER`, `COUNTER_TOP`, `BEHIND_COUNTER`, `SHOP_BELL`, `CHEST`, `CHEST_YAW`, `SHELF_JAR`, `CRYSTAL`, `DOOR`, `THRONE_ACTOR`, `THRONE_SEAT`, `SIDE_DOOR`, `TUNNEL_MOUTH`, `TUNNEL_PATH`, `KNIGHT_ARRIVE` and `MONTAGE_CAMERA` are in metres. The tunnel route from the throne-room side door to the back of the counter is approximately 7.86 m along its waypoints. Smooth around the corners and use the tail-trailing run pose until he exits.
- The main door's two leaves rotate inward. `door_leaves(open_amount)` also returns solved handle positions. At the shop, keep the on-screen counter front, the approaching knight and the tail tip in different parts of frame. For the montage use `MONTAGE_CAMERA` as a starting point: entrance and tunnel read as two different arches, with the crystal beside the boss door.
- Opening reference camera `pos=(2.62,1.58,7.22)`, `target=(1.57,1.35,3.24)`, horizontal FOV 46 degrees. The knight is in the right foreground and the tail clears the left end of the counter. The raised shield hides too much on that axis, so the mock lowers it and turns it partly edge-on. For the purse reveal, look down behind the counter, aiming at `CHEST`. Keep the lantern away from the knight's hand and face during the potion handoff.
- Animated set dressing includes torch and lantern flames, drips, dust, webs, a bottle glint, crystal movement and throne-room embers. Let the optional hanging cloak take over only when Grimbold has left the shop.

## Music and foley

- `examples.bossshop_music.score(cues, dur, sr=48000)` returns stereo `music` and `stings` arrays. Default cues are 42 s build time for 35 s at 1.2x. Sound is original synthesis. The shop pizzicato/reed motif returns in the outro and speeds up across seven montage repeats. The music and stings are silent from final 15.5 to 17 s, with foley left for the run and pant.
- `examples.bossshop_sfx.one_shot(name)` gives mono 48 kHz samples. `tail_swish_loop(duration, rate=2)` is a loopable texture. `mix(cues, dur, include_stings=False)` makes stereo foley. The score contains the death and record-stop stings. Leave their foley copies muted if both stems are loaded. Retiming the story in the edit also means moving the cue table to the actual picture contacts.
- Effects: `shop_bell`, `coin_clink`, `coin_pour`, `potion_gulp`, `heal_fwoosh`, `tail_swish`, `jar_smash`, `door_creak`, `throne_land`, `mustache_rip`, `roar`, `tail_wham`, `you_died`, `respawn_chime`, `claw_step`, `counter_slide`, `pant`, `record_stop`.

## Review and limits

- Checked the opening, counter, all three chest fills, empty throne, moustached throne pose, tunnel, montage and prop contacts at 270×480 and at 2×. Also checked the isolated outfits and the potion shelf.
- The first pass caught wide floor artifacts from stone trim and pedestal profiles. Corrected the profile axes, separated the doorway from the shop sign and moved the knight inside frame. The next pass changed the shield angle, opened space around the tail, fixed dark armour and purse facets, and adjusted the hood, bell and moustache contacts.
- The pose sweep checks 144 rig poses with `nightkit.bodycheck` and returned zero collision flags. In the sampled close poses the bell-finger offset is 0.7 cm and the moustache pinch offset is 1.0 cm. Run scene-level body and overlap QA across the final one-take, especially during the chamber turn, handoff, impact and montage.
- Music, ends, and foley peaks were checked numerically. The score seam is zero at the sample boundary. The scene needs the actual voices, HUD, count animation, hit/contact timing and full-mix pass. All kit visuals are independent samples for staging.
