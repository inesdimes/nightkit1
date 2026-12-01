# Why can't NPCs leave their village? — brief v1 (Claude, 1 Dec 2026, rules v30 Nov)

Status: WAITING FOR ENES. Third "Roblox like" story (after npc_line, monsters_level). Idea R2, picked by Enes 1 Dec:
"sonu biraz daha dark olsun, küçük çocuk kaçarken sanki ikinci part gelecekmiş gibi bitsin, ama sona 'part 2' yazmaya gerek yok".
Post: Wednesday 2 Dec. Script `examples/village_edge.py`, voice `tools/tts/ve.py` (planned). First video built on `nightkit/fx.py`.

## Rule clashes (to OK)
- ~60 s vs 30-40 s: same Roblox-format test as npc_line / monsters_level.
- "Close every gap": the last gap (why the ground stays under Tam) stays OPEN on purpose = the part-2 feeling Enes asked for.
  Every other gap closes.

## Cover (first 1.5-2 s)
WHY CAN'T NPCS / LEAVE THEIR / VILLAGE?   ·   TR: NPC'LER NEDEN / KÖYDEN / ÇIKAMAZ?

## Rule of the story
The world only exists around a player (the hero). A village is a fixed "loaded" patch that ends at its sign; past the sign,
nothing is real unless a hero is standing near it. Without players the patch shrinks: the sign moves in, one step a night.
Visual grammar (must read with the sound off):
- VANISHING = `fx.dissolve`: anything past the sign breaks into glowing pixels and drifts up (always the same look + `sfx.dissolve`).
- THE HERO'S CIRCLE = `fx.render_distance`: grass, trees, road pop in at the edge of a soft ring around him and crumble behind him.
- THE EDGE = a black void beyond the sign with floating pixel cubes at the border (render_distance on the village set).
Logic check:
- S1-S3 the rule: a cow, bread, a hat (Uncle Bram) vanish past the sign; the guard never turns round.
- S4 but one thing came in from outside: the hero; the world appeared around him (pop-in) and crumbled behind him.
- S5 but he stopped coming (DAYS SINCE LAST PLAYER rolls up); therefore the sign moves closer every night (bakery dissolves).
- S6 tonight it reaches their door (wordless beat with Mom).
- S7 but a NEW GAME starts: a new hero spawns, the edge pulls back around him; therefore Mom tells Tam to stay close to him.
- S8 therefore Tam walks out with him (head fake: his foot at the sign glitches... he does NOT vanish). First NPC to leave.
- S9 but behind them the village shrinks to Mom's doorway; she waves; the sign is at her feet (dark beat).
- S10 but the hero QUITS: he greys out and dissolves, his circle is gone, black everywhere.
- S11 but the ground stays: a patch of grass flickers in under Tam's feet, his own faint ring. He takes a step; flowers pop in.
  A sign pops in ahead of him, back side, unreadable (glitched). Cut to frame 1. (open = part-2 feeling, nothing written)

## Cast (4) + places (2)
- TAM: the dragon_taxes KID (messy red hair, blue tunic), ~10 years old, big curious eyes. Narrator.
- MOM: VIL2 (long hair, green dress), warm, worried. Betül's voice (female lines = Betül).
- GUARD: SOLDIER/CAPTAIN look, old, grey beard, stands with his BACK to the sign, spear. One line.
- HERO: the series knight, silent. Moves a little stiffly like a player character (straight lines, sudden stops), name tag "P1".
- Extras (silent): a cow (box-cow, or a big chicken if the cow costs too much), a baker throwing bread.
- Places: MILLBROOK — a small square (dragon_taxes square, 3-4 houses, a well, the bakery) + the road to the wooden sign
  "MILLBROOK"; beyond the sign the VOID (black, faint starfield of drifting pixels). Dusk -> night (warm windows, fireflies `fx.fireflies`).

## Shot table (FINAL seconds, approx.)
| time | camera | what happens + FX | line | game text |
|---|---|---|---|---|
| S1 0.0-4.0 | close-medium, eye level, slow push-in; Tam big on the left, the sign right | FRAME 1: Tam leans on the fence watching a cow plod past the MILLBROOK sign; the cow breaks into glowing pixels from the nose back (`dissolve`) and drifts up. Tam doesn't blink. | TAM (N): In my village, anything that walks past the sign... disappears. | MILLBROOK (sign) |
| S2 4.0-8.0 | medium, side view, track along the sign line | Quick montage: the baker throws stale bread over -> pixels; a chicken -> pixels; a hat lies in the road just inside the sign. | N: Bread. Chickens. Uncle Bram, once. | |
| S3 8.0-12.0 | medium two-shot, low angle | The old guard stands with his BACK to the sign, proud, spear up. Behind him the void, pixels drifting. | GUARD: Forty years I've guarded this sign. Never once looked behind it. | |
| S4 12.0-19.0 | wide 2 s from high angle -> medium tracking the hero | HEAD FAKE: something walks IN from the void: the hero. Road, grass and trees pop in ahead of him inside a soft ring (`render_distance`), and crumble to pixels behind him. Villagers stare. | N: Only one thing ever came in from out there. The hero. Where he walked, the world was there. Where he'd been, it wasn't. | P1 |
| S5 19.0-25.0 | high angle on the square, slow push-in; then night | The hero walks out, the road behind him crumbles. HUD counter rolls DAYS SINCE LAST PLAYER 1 -> 2,190. Night falls; the sign is now at the well; the bakery dissolves into pixels (baker inside, gone). | N: Then he stopped coming. And every night, the sign moved one step closer. | DAYS SINCE LAST PLAYER: 2190 |
| S6 25.0-30.0 | medium in the doorway, eye level | Mom pulls Tam inside by the shoulder (hand on the shoulder only). | MOM: Tam, inside. Don't look at the edge. · N: Tonight, it reached our door. | |
| S7 30.0-32.0 | close on Mom's face, then Tam's | WORDLESS BEAT: the sign stands one metre from their door, pixels drifting past the window light. Mom looks at the sign, then at Tam. Only the low drone. | (none) | |
| S8 32.0-37.0 | wide -> medium, the square | `NEW GAME` chime + text; a new hero spawns in a pillar of light (`pillar`), the void peels back around him (`render_distance` grows), houses come back half-built. | N: Then... a new hero. · MOM: Stay close to him. Whatever happens, don't fall behind. | NEW GAME |
| S9 37.0-43.0 | track alongside at ground level, Tam's feet + the hero's boots | The hero walks out of the village; Tam follows inside his ring. At the sign line Tam's boot flickers (`glitch` 0.3 s, `sfx.glitch`) — HEAD FAKE — and stays solid. He steps past. | N: So when he walked out... I walked with him. The first of us to ever leave. | |
| S10 43.0-47.0 | over Tam's shoulder looking back, slow pull-out | DARK BEAT: the village has shrunk to Mom's doorway in the black; she waves; the sign is right at her feet; the edge eats the last house corner. | (none, 2 s) · N: I didn't look back again. | |
| S11 47.0-51.0 | medium two-shot, then wide | Game UI: `QUIT GAME?  > YES` (cursor click). The hero freezes mid-step, greys out (`freeze` look on him only) and dissolves; his ring collapses, the road crumbles toward Tam (`render_distance` shrinking to 0). Black. | N: Then the hero... quit. | QUIT GAME? > YES |
| S12 51.0-55.0 | close on Tam in black, slow push-in | Silence. A small patch of grass flickers in under HIS feet. A faint ring around HIM now. He looks down at it. | N: But the ground stayed. Under me. | |
| S13 55.0-60.0 | low angle behind Tam, he walks away from camera into the dark | Flowers pop in where he steps. Ahead, a sign pops into existence inside his ring — its back to us, the text on the front glitching unreadable. Tam walks toward it. Hard cut to 0.0. | N: Now I'm the one who walks. | |

- Planted: the hero's ring + pop-in (S4) -> Mom's "stay close" (S8) -> Tam survives past the sign (S9) -> his OWN ring (S12).
- Wordless beats: 30-32 (Mom + the sign at the door), 43-45 (Mom waving in the shrinking doorway).
- Head fakes: 12.0 something comes IN from the void (we expect a monster: it is the hero); 37.0 Tam's foot glitches at the sign but he
  stays; 47.0 we expect the hero to save Tam: he quits.
- Loop: S13 a sign pops in ahead of Tam -> frame 1 opens on the MILLBROOK sign (semantic loop: a sign, someone walking past it).
- Re-hooks: 4, 8, 12, 15, 19, 22, 25, 30, 32, 37, 43, 47, 51, 55.
- Stakes + urgency: Tam's home + Mom vs the edge moving one step a night (S5), reaching the door (S6).

## Lines (EN; male = Enes clone, female = Betül clone)
| # | speaker | EN | TR | read |
|---|---|---|---|---|
| 00 | TAM (N) | In my village, anything that walks past the sign... disappears. | Benim köyümde tabelayı geçen her şey... yok olur. | calm, matter-of-fact |
| 01 | N | Bread. Chickens. Uncle Bram, once. | Ekmek. Tavuklar. Bir keresinde Bram Amca. | dry, beat between items |
| 02 | GUARD | Forty years I've guarded this sign. Never once looked behind it. | Kırk yıldır bu tabelayı bekliyorum. Arkasına bir kez bile bakmadım. | proud, old |
| 03 | N | Only one thing ever came in from out there. | Oradan içeri sadece tek bir şey geldi. | low |
| 04 | N | The hero. | Kahraman. | |
| 05 | N | Where he walked, the world was there. Where he'd been, it wasn't. | Yürüdüğü yerde dünya vardı. Geçtiği yerde yoktu. | wonder |
| 06 | N | Then he stopped coming. | Sonra gelmeyi bıraktı. | flat |
| 07 | N | And every night, the sign moved one step closer. | Ve her gece tabela bir adım daha yaklaştı. | slower, creepy |
| 08 | MOM | Tam, inside. Don't look at the edge. | Tam, içeri. Kenara bakma. | tense, quiet |
| 09 | N | Tonight, it reached our door. | Bu gece kapımıza dayandı. | very quiet |
| 10 | N | Then... a new hero. | Sonra... yeni bir kahraman. | hope |
| 11 | MOM | Stay close to him. Whatever happens, don't fall behind. | Ona yakın dur. Ne olursa olsun geride kalma. | urgent, loving |
| 12 | N | So when he walked out... I walked with him. | O dışarı yürüdüğünde... ben de onunla yürüdüm. | brave |
| 13 | N | The first of us to ever leave. | Bizden çıkan ilk kişi. | |
| 14 | N | I didn't look back again. | Bir daha arkama bakmadım. | quiet |
| 15 | N | Then the hero... quit. | Sonra kahraman... oyundan çıktı. | shock, flat |
| 16 | N | But the ground stayed. Under me. | Ama zemin kaldı. Ayaklarımın altında. | whisper |
| 17 | N | Now I'm the one who walks. | Artık yürüyen benim. | quiet, determined |

~140 EN words -> ~58-62 s final at x1.2 with the beats. Voices: TAM = Enes clone +3 st (kid), GUARD = clone -2 st older + rasp,
MOM = Betül clone. Captions: WordPop (yellow; MOM white). No question at the end.

## Sound + FX (nightkit/fx.py + sfx.py, first full use)
- Bed: soft village dusk loop (birds, a far well bucket) -> crickets at night -> a low drone under the edge from S5 -> music box
  for Mom (S6-S7) -> hopeful pad at NEW GAME -> everything cut at QUIT -> just Tam's footsteps + one sparkle per flower at the end.
- Every vanishing: `fx.dissolve` + `sfx.dissolve` (same sound every time so the viewer learns it). Hero pop-in: soft `sfx.sparkle` ticks.
- DAYS counter: a fast tick roll; NEW GAME: chime (`sfx.level_up` softened) + `fx.pillar`; foot at the sign: `fx.glitch` + `sfx.glitch`;
  QUIT: a menu click, `sfx.scratch`-like tape stop, then `sfx.dissolve` on the hero, then silence (1 s).
- Night: `fx.fireflies` around the square in S5-S7, `fx.vignette` (dark blue) creeping in as the edge closes.
- Like toast (cta.py) at NEW GAME (~34 s), not on a wordless beat.

## Clipping watch
- Mom's hand on Tam's shoulder only. The guard's spear clear of his helmet. The hero walks on flat ground (no foot sink).
- Dissolve faces never leave stray floating triangles: run TEST stills on every vanishing.

## Pinned comment (A/B)
**Follow the hero or stay with Mom?** · TR: **Kahramanı mı takip ederdin, annenle mi kalırdın?**

## Self-check
[x] mould: "Why can't NPCs leave their village?" (map edge / render distance, every gamer knows it) + lore twist
[x] frame 1 big + moving (Tam + a cow dissolving), hook by 2 s, one game text (the sign)
[~] stakes at 19 s (Roblox format, like npc_line); the strange rule + "Uncle Bram, once" carry 0-12 s
[x] BUT / THEREFORE every beat; every gap closed except the open ending (Enes asked for it)
[~] ~60 s, ~140 words (format test)
[x] planted ring/pop-in -> Tam's own ring; two wordless beats; loop sign -> sign
[x] ends on "Now I'm the one who walks." (no question, no "part 2" text)
