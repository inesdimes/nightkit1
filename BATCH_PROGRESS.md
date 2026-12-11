# BATCH_PROGRESS - 11 Dec 2026 batch (Enes's Gemini brief: 5 jobs, no approvals in between)

[DONE] İş 1 - prison_start ("Why do RPG heroes ALWAYS start in prison?", scenes/dungeon_prison, green): `../renders/prison_start/prison_start_no_voice.mp4`
(31.0 s, 1080x1920, 24 fps, -14.1 LUFS, TP -1.0 dBTP), `projects/prison_start/timings.json` (7 narrator slots + suggested lines),
`../renders/prison_start/thumbnail.png` (JAIL AGAIN?!), `captions/prison_start.md`. Code: `examples/prison_start.py` on the new shared 9:16 engine
`examples/sh_common.py` + `tools/render_short.py`; new asset `assets/hero_clone.py` (made here for the 3 clones, part of job 4's list).
QA: scripts/qa_check.py = WARN only "bottom 15 % in the last 2 s" (false positive: the knight's white armour under the sign push, no text there);
own QA (face boxes / popups / question band / near plane): clean after moving QUEST: KILL GOD to end 0.85 s before the closing question.
[DONE] İş 2 - tavern_rats ("Why does EVERY RPG start with basement rats?", scenes/tavern_inn + its cellar, amber): `../renders/tavern_rats/tavern_rats_no_voice.mp4`
(31.0 s, -14.1 LUFS, TP -1.0), `projects/tavern_rats/timings.json`, `../renders/tavern_rats/thumbnail.png` (BASEMENT RATS AGAIN? + red eyes in the shadow),
`captions/tavern_rats.md`. Code `examples/tavern_rats.py`; new assets `assets/tutorial_rat.py` (wooden-helmet giant rat, walk / sit / stopwatch / glowing eyes),
`assets/tavern_keeper.py` (bald bearded innkeeper, apron, rag, steaming coffee). QA: qa_check PASS; own QA found the cellar cameras grazing the knight
(near plane) + the twist sign visible too early -> cellar re-staged (action left of the stairs, cameras on the right, sign high between beams), re-rendered.
[DONE] İş 3 - escort_speed ("Why do RPG escort NPCs walk at THAT speed?", scenes/moonlit_courtyard, navy): `../renders/escort_speed/escort_speed_no_voice.mp4`
(31.0 s, -14.1 LUFS), `projects/escort_speed/timings.json`, `../renders/escort_speed/thumbnail.png` (WALK: 2.0 / NPC: 3.1), `captions/escort_speed.md`.
Code `examples/escort_speed.py`; new asset `assets/escort_npc.py` (arrogant noble, spinning yellow PROTECT arrow, gold forearm stopwatch).
QA: qa_check PASS; own QA 0 issues; the two yard torch posts stood on the tracking-camera route -> left out of this episode, re-rendered.
[DONE] İş 4 - 3 new sets + 2 characters + catalog v2: `scenes/snowy_mountain_pass.py` (ice blue + white storm + rope bridge, INVISIBLE WALL AHEAD,
egg: the flickering invisible wall), `scenes/save_crystal_shrine.py` (purple/navy + spinning cyan SAVE CRYSTAL, ARE YOU SURE? > YES / NO, egg: LAST SAVE:
47 HOURS AGO), `scenes/boss_waiting_lobby.py` (hospital green/beige, orange plastic chairs, red LED NOW SERVING: HERO #409, egg: PHASE 2 IN PROGRESS);
all with 9:16 + 16:9 presets. `assets/town_guard.py` (spear, helmet over the eyes, Zzz), `assets/hero_clone.py` (red/green/purple/orange capes).
Previews `../renders/catalog/<set>_16x9.png` / `_9x16.png` (+ all presets), `../renders/catalog/catalog_overview_v2.png` (8 sets),
`../renders/catalog/cast_v2.png` (tools/cast_catalog.py); `scenes/CATALOG.md` v2 (sets, characters, palette rotation, last-use column).
[DONE] İş 5 - Crash Court skeleton + Pilot 01 (silent), in the channel's own isolated repo `C:\Users\USER\Documents\traffic-shorts` (= the brief's `crashcourt/`;
it already had Crash Court's CLAUDE.md with the same rules, so nothing was put inside nightkit1): CLAUDE.md section 9 (rules restated + kit),
`engine/boxcar3d.py`, `assets/vehicles.py` (sedan_blue, suv_red, hatchback_yellow, pickup_gray: headlights, blinking orange signals, brake lights),
`scenes/roads.py` (us_4way_intersection with working signals, us_highway_merge, us_roundabout, us_parking_lot), `tools/catalog_roads.py` ->
`renders/catalog_roads.png` (top + 3/4 of all 4), `episodes/pilot01_left_turn/pilot01_left_turn.py` -> `renders/pilot01_left_turn_no_voice.mp4`
(30.0 s, -14.2 LUFS, TP -1.1), `episodes/pilot01_left_turn/timings.json`, `qa_report.json` PASS + `qa_sheet.png`, `renders/pilot01_left_turn_cover.png`,
`captions/pilot01_left_turn.md`. Generic qa_check: WARN only "bottom 15 %" = the white crosswalk bars in the verdict shot (road paint, no HUD).

## Summary (11 Dec 2026, 09:30)
| Job | Status | Main outputs | QA |
|---|---|---|---|
| 1 prison_start | DONE | renders/prison_start/prison_start_no_voice.mp4 (31.0 s) + thumbnail.png, projects/prison_start/timings.json, captions/prison_start.md | qa_check WARN (false positive, last 2 s), own QA clean |
| 2 tavern_rats | DONE | renders/tavern_rats/tavern_rats_no_voice.mp4 (31.0 s) + thumbnail.png, projects/tavern_rats/timings.json, captions/tavern_rats.md | qa_check PASS, own QA clean after the cellar re-stage |
| 3 escort_speed | DONE | renders/escort_speed/escort_speed_no_voice.mp4 (31.0 s) + thumbnail.png, projects/escort_speed/timings.json, captions/escort_speed.md | qa_check PASS, own QA 0 issues |
| 4 sets + cast + catalog v2 | DONE | scenes/snowy_mountain_pass, save_crystal_shrine, boss_waiting_lobby; assets/town_guard, hero_clone; renders/catalog/catalog_overview_v2.png, cast_v2.png; scenes/CATALOG.md v2 | all presets rendered and looked at |
| 5 Crash Court | DONE | traffic-shorts: engine/, assets/vehicles.py, scenes/roads.py, renders/catalog_roads.png, pilot01_left_turn (mp4 30.0 s, timings, QA, cover), captions/pilot01_left_turn.md | pilot QA PASS (overlap, safe zones, near >= 1.8 m, teleport, SFX sync); generic WARN = road paint |
All three Shorts: 1080x1920, 24 fps, -14.1 LUFS, TP <= -1.0 dBTP, frame 0 moving + title, closing question in the 18-22 % band, popups >= 0.8 s apart,
no narrator and no narrator subtitles (record per timings.json, then scripts/voice_pipeline.py --project <slug> [--mix --video ...]).

### Extra QA pass (09:40-10:15): joint jumps
`tools/qa/jump_check.py <slug>` (head + wrists, > 0.15 m/frame) found yaw snaps (a character turning 180 deg in one frame: prison 6.3 s and 21.6 s,
tavern 4.4 s / 14.0 s / 16.4 s, escort 11.3 s) and a few too-fast pose blends (escort NPC freeze / watch / trip). Fixed with explicit yaw blends and
longer blends; the affected parts of all three Shorts were re-rendered and re-muxed (prison WARN = the same false positive, tavern PASS, escort PASS).
What is left above 0.15 m/frame is intended fast motion: running arms, the sword strike, Bob hurrying in, the stairs.
