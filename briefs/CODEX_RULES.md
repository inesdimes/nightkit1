# Codex rules: story, design and assets (Enes, 2 Dec 2026)

Codex writes the **story, the design and the asset code**; Claude **builds and renders** the video. Read this file together with
`briefs/GPT_STORY_RULES.txt` (story rules + the data behind them) and `AGENTS.md` (lock board, commits).
Reply to Enes in Turkish. Title, spoken lines and on-screen game text in English.

## 0. Who does what
| Codex | Claude |
|---|---|
| 5-10 one-line pitches, then the chosen pitch (wait for Enes's OK) | rules filter of every approved brief (fills gaps, reports changes to Enes) |
| the brief `briefs/<name>.md`: story + shot table + self-check | staging, animation, poses, cameras in the engine |
| design: characters, props, set (look, colours, sizes) | voice (Enes's clone / Betül), sound, music, game UI, subtitles, cover text |
| asset module `examples/<name>_assets.py` + preview + API note | render (`render_seq.py`), QA, thumbnails, captions, commits for Codex |
| cross-review of Claude's render before Enes sees it | |

A rule broken in the brief is not "Enes approved it": Claude fixes it in the build (Skeleton Archer v1 had to be re-rendered
because the brief's cover was a slogan and the title question was never spoken).

## 1. Story: hard rules (Claude checks every one)
1. **Title = "Why do <game rule everyone has noticed>?"** about bosses / enemies / inventory / shops / NPCs, answered with a lore twist.
   "What if..." only when Enes asks for it.
2. **Opening (standard since 2 Dec 2026):**
   - the **first spoken line is the title question itself**, said over frame 1 (~3 s);
   - the **cover text is the same question** in max 3 lines (~16 characters each), e.g. `WHY DO SKELETONS / NEVER RUN OUT / OF ARROWS?`.
     Never a slogan or a teaser instead of the question;
   - the first story line comes right after the question. Plan the first shot for question + first line (~7-8 s at 1x): it needs
     the frame-1 action AND a second beat around 4-5 s (a reveal, a hit, a push-in on the plant), or a cut.
3. **Frame 1:** the trope readable at a glance, the main character big (at least half the frame height), already moving, well lit.
   Never dark, never a tiny figure, never only a back. Max ONE game text besides the cover (one counter OR one prompt).
4. **Length:** final 30-40 s. The master is sped up **1.2x by default** (Skeleton Archer: 1.1x, Enes decides per video).
   Words incl. the question: ~80-95 for 33 s, max ~16 words per line, every line has a speaker (male = Enes, female = Betül).
5. Stakes + urgency in the first 3 s, a re-hook every 5-7 s, at least one head fake, BUT/THEREFORE beats (no "and then"),
   one planted detail paid off by the twist, one wordless beat of 1-2 s.
6. **Ending:** the last story line lands, then cut straight to frame 1 (loop). No question spoken or shown at the end. Describe
   exactly how the last frame matches the first.
7. **Pinned comment question** only (never in the video): one word or A-or-B.
8. **Count everything the story uses up** (arrows, ribs, potions, coins, HP, lives): a small table with the count at frame 0,
   every use with its final second, and what is left at the end. It must match what is on screen, also at the loop point.
9. **Logic check:** one line per scene showing the title rule still holds.
10. **First consequence by 5 s (3 Dec 2026 data):** by 5.0 s the rule must already DO something visible on screen (a number jumps,
    a weapon is lowered, someone appears / vanishes). Mark it in the shot table as `STATE CHANGE:`. No second example of the same
    rule before 12 s (NPC Line showed it three times and bled viewers); lore / explanation only AFTER a visual payoff
    (Red Glow lost half its viewers at 3-12 s on explanation over a close-up). Frame 1 shows the thing the title promises;
    nothing covers the lens at frame 0.
11. **Constant motion, a living world (Enes, 3 Dec):** nobody waits in place. In every shot every visible character is doing or
    reacting to something (acting, looking around, shifting weight, fidgeting with a prop, flinching, stepping); no character
    holds a still pose for 2 s or more, also while someone else talks. The background is alive the whole time (villagers
    walking past, fire, smoke, wind in cloth / grass / flags, birds, dust, sparks, water) and the camera always drifts a little
    (push-in, slow orbit, sway). In the shot table, write for every shot what each character DOES and what moves in the background.
12. **Like moment (Enes, 3 Dec):** the ACHIEVEMENT UNLOCKED / LIKE = +1 XP toast stays **1.5 s** on screen. Pick its second in the
    brief (`LIKE MOMENT: x.x s`): right after a payoff the viewer enjoys (a joke lands, a satisfying hit, a reveal), between ~50 % and
    ~80 % of the video. Never over the title question, the twist line, the wordless beat or the last 2 s.

## 2. Camera plan for 9:16 (vertical)
- Times are FINAL-video seconds. For every shot: distance, angle, movement, who is in frame, **who must be readable and how big**
  (fraction of the frame height), where they look.
- The vertical frame is narrow. Two characters more than ~2 m apart **side by side** cannot both be readable: put them
  **in depth** (one near, one far along the lens axis) or give them separate shots. Skeleton Archer's side-by-side bridge plan
  (5.7 m apart) could not be framed as written.
- Screen left/right must agree with handedness and facing. If you name a side, name the hand too (e.g. "right-handed archer,
  bow in his left hand, facing the lens -> he stands screen-left"). If unsure, write what matters (who faces whom) and leave
  the sides to Claude.
- Eyes visible at key moments. Hands at a clear distance from the body where possible; if a hand must touch the body or go
  inside something (a rib pulled out, a hand in a quiver), say why it matters and expose the grip point in the asset (section 4).
- Slow camera moves; hard cuts on place or size changes; a wide shot only for a reveal, ~2 s max.

## 3. Design
- PS1 low-poly look, **nightkit procedural only** (no Blender, no AI images or video, no external meshes or textures).
- **Reuse first:** series knight `quest_egg_assets.knight(pose)` (1.84 m), merchant, rock bird / chick / egg, stone bridge, gate
  (`examples/quest_egg_assets.py`), `nightkit/hd.py` `human()` figures, troll (`examples/bridge_troll.py`), goblin
  (`examples/boss_waits.py`), red dragon (`nightkit/dragon.py`). A new model only when the story needs one.
- Sizes in metres next to the knight (1.84 m). Hand props must read at 270x480 (long side >= ~0.25 m, exaggerate if needed).
- Few flat colours, strong silhouette contrast with the background, readable daylight, eyes visible.

## 4. Asset module `examples/<name>_assets.py`
- Pure functions that return zrender face lists / layers. Deterministic (seeded randomness only), no file I/O, no rendering at
  import, cheap to import (`lru_cache` for static meshes).
- Docstring states the conventions: metres, world Y up, characters face local +Z. Engine facts: from a camera at +Z looking -Z,
  **+X is screen-LEFT**; a character's 'r' side is local +X; `fov` is horizontal.
- **One model function per character**; poses are parameters (an `hd.human` pose dict or an explicit rig), never a second model.
- **Expose every anchor Claude needs:** hand grip points and axes for held props, sockets, nock / tip points, attach frames,
  named removable parts (like `RIB_ORDER`), damage / opening stages as 0..1 parameters.
- Sets: floor height, walkable area and key dimensions as constants (like `BRIDGE_EDGE`, `PARAPET_TOP`).
- No parts inside each other in the preview poses (`tools/qa/body_qa.py`, `tools/qa/overlap_qa.py` when you pose characters).
- Shared `nightkit/*.py`: only backward-compatible additions; prefer your own asset file.
- **Preview:** running the module (or `TEST=...`) writes a still sheet to `out/` (not committed): each asset front + side and a
  9:16 frame-1 mock, checked for readability at 270x480.
- **Handoff note** in `WORKING.md`: changed files, API list (function, arguments, units), known limits, what Claude must stage.
  Your sandbox cannot write `.git`: Claude commits your files as `[codex] ...` after a quick review.

## 5. Self-check (answer each in one line at the end of the brief)
- [ ] "Why do...?" title; first spoken line = the question; cover = the question (3 lines)
- [ ] frame 1 big + moving + bright, hook clear within 2 s, max one game text besides the cover; second beat in the opening shot
- [ ] stakes + urgency in 3 s, re-hook every 5-7 s, head fake, BUT/THEREFORE, planted detail, wordless beat
- [ ] STATE CHANGE by 5 s; no second example of the rule before 12 s; explanation only after a visual payoff
- [ ] every character moves / reacts in every shot (no 2 s still pose), background alive, camera never fully static
- [ ] LIKE MOMENT second chosen (after a payoff, 50-80 %, toast 1.5 s)
- [ ] 30-40 s final at the planned speed, word count in budget (incl. the question)
- [ ] item count table adds up, also at the loop point
- [ ] every shot fits 9:16 (who is readable, how big); sides agree with handedness
- [ ] loop described exactly; no question at the end; pinned A-or-B question
- [ ] assets: preview sheet made, anchors exposed, conventions in the docstring, handoff note written

## 6. Self-review before every handoff (Enes, 3 Dec 2026)
Enes: previews must never look broken, missing or half-done. Never hand off a first version. At least two rounds of:
- look at every preview at the real size (270x480) and a 2x crop, as Enes would on a phone;
- check the brief line by line: every object / beat it names is present and readable at its shot size;
- hunt for floating or detached parts, holes, parts through each other, flat bare slabs, empty ground or walls, wrong scale next to
  the 1.84 m knight, silhouettes that merge with the background, anything unfinished;
- pose the characters with your props (grips, holds) and check them (body_qa / overlap_qa or close-up renders): hands hold, never float or sink;
- motion clips: everything that should move moves (water, plants, cloth, light, particles);
- audio you write (music / sfx): check peaks and clicks numerically, fades at cue edges, the loop seam;
- in the handoff write what you found and fixed, and the KNOWN LIMITS honestly (what is still weak).
