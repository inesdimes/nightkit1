# Why can't NPCs leave their village? — brief v2 "RESPAWN" (Claude, 1 Dec 2026, rules v30 Nov)

Status: Enes picked plot A ("A'yı deneyelim") after rejecting v1 (village_edge: no plot). Two renders wanted: Betül-clone narrator AND
Enes-clone narrator. Dragon = new `nightkit/dragon.py` (red, from Enes's sprite refs). Script `examples/village_respawn.py`, voice `tools/tts/vr.py`.

## Lessons from v1 (Enes 1 Dec) built in
- everything the narrator names is ON SCREEN (Bram is a real character; the dragon's "bed" is shown)
- no small animals; new houses (timber frame, windows, chimney, porch) + a proper carved sign (text mapped onto the board)
- no helmet over a face (no guard at all); characters face who they talk to
- the narration flows: few long lines, gaps 0.1-0.2 s, no inserted pauses
- a real plot: goal (save the village) -> danger (dragon, hero AFK) -> exploit the rule -> payoff -> twist

## v2 fixes (Enes 1 Dec evening: Betül's voice wins; "everything goes through everything")
- the sign stood ON the road (everyone + the dragon walked through it, its text faced away in the opening) -> a MILLBROOK
  GATE ARCH over the road (posts at x=+-2.8, board bottom 3.62 m > the dragon), text on both faces, depth-tested
- every crossing is filmed the same way: from outside the village looking back through the arch (one visual rule)
- paths are solved so each body passes under the arch exactly on its respawn beat; the dragon's nose stays >= 1 m behind Tam
- suitcase hangs at Bram's side (long side along the walk), barrel = a disguise up to his armpits, head peeking, eyes darting
- new QA: tools/qa/overlap_qa.py (layer-vs-layer voxel overlap per frame)

## Cover (first 1.5-2 s)
WHY CAN'T NPCS / LEAVE THEIR / VILLAGE?   ·   TR: NPC'LER NEDEN / KÖYDEN / ÇIKAMAZ?

## Rule of the story
An NPC who walks past the village sign RESPAWNS: he breaks into pixels and wakes up in his own bed. So nobody can leave.
The twist: the dragon is an NPC too, and its "bed" is its gold hoard three mountains away.
Logic check:
- S1-S2 the rule: Baker Bram runs past the sign with a suitcase -> pixels -> wakes in his bed ("ATTEMPT 4012").
- S3 Tam, the smallest, everyone calls him useless.
- S4 but a dragon lands in the square, and the hero just stands there: AFK. Villagers run past the sign -> all wake up in their beds, still here.
- S5 therefore Tam (wordless beat) looks from the sign to the dragon: the dragon isn't from here either.
- S6 therefore he bonks its nose with Bram's frying pan and runs; the dragon chases him past the sign -> both turn to pixels.
- S7 Tam wakes in his bed; the dragon wakes on its gold pile three mountains away (confused).
- S8 the player comes back: QUEST "SLAY THE DRAGON: 3 MOUNTAINS AWAY", the hero sighs and walks off; the village cheers Tam.
- S9 twist: Tam now strolls past the sign whenever he's late for dinner = fast travel to his bed. Cut to frame 1 (Bram sprinting at the sign).

## Cast (4) + places (3)
- TAM: the dragon_taxes kid (messy red hair, blue tunic), wooden sword on his back. Narrator.
- BAKER BRAM: big, bald, flour-white apron, round belly, moustache, suitcase; later the frying pan. Comic.
- HERO: the series knight, silent, "AFK" speech bubble + "P1" tag; walks out at the end.
- DRAGON: nightkit/dragon.py red dragon (lands, roars, gallops after Tam, wakes on its hoard).
- Places: MILLBROOK square at golden hour (4-5 rebuilt houses, well, the road + the carved MILLBROOK sign);
  bedrooms (one small interior reused for Bram and Tam: bed, quilt, window, candle); the dragon's cave (gold hoard, torch-lit).

## Shot table (FINAL seconds, approx.)
| time | camera | what happens + FX | line | game text |
|---|---|---|---|---|
| S1 0.0-4.5 | medium, low angle, Bram big, running at the lens; the sign behind-right | FRAME 1: Bram sprints out with a suitcase, past the sign -> `fx.dissolve` into pixels -> hard cut: he re-assembles (reverse dissolve) in his bed, sits up, sighs. | TAM (N): In my village, if you walk past the sign, you wake up in your bed. | MILLBROOK (sign) |
| S2 4.5-9.0 | medium in the bedroom, quick push-in; then 2 fast gags at the sign | Bram in bed: "Again." A counter pops ATTEMPT 4012. Gag montage: Bram in a barrel rolling out -> pixels -> bed; Bram on a ladder over the sign -> pixels -> bed. | BRAM: Again. · N: Baker Bram has tried four thousand times. | ATTEMPT 4012 |
| S3 9.0-13.0 | medium, eye level, Tam centre | Tam tries to lift a water bucket, can't; two villagers laugh behind him. | N: I'm Tam. Everyone says I'm useless. | |
| S4 13.0-21.0 | WIDE 2 s (dragon lands, roar, dust), then medium on the hero | The dragon lands in the square (`fx.dust`, `fx.shake`, `sfx.boom`), roars (jaw, wings). The hero stands still with an "AFK" bubble. Villagers run for the sign -> pixels -> cut to a row of beds: everyone sits up at once. | N: Then a dragon came. And our hero... was AFK. · BRAM: We can't even run away! | AFK |
| S5 21.0-23.0 | close on Tam, slow push-in | WORDLESS BEAT: Tam looks at the sign... then at the dragon. Music drops. | (none) | |
| S6 23.0-32.0 | medium -> tracking alongside at ground level | Tam grabs Bram's frying pan, KLANG on the dragon's nose (`fx.zoom_punch`, "-1" `fx.popnum`). The dragon roars and gallops after him (`dragon.run`), Tam runs for the sign, jumps past it, the dragon right behind: BOTH break into pixels. | N: But the dragon wasn't from here either. · TAM: Hey, lizard! · N: So I made it chase me. | -1 |
| S7 32.0-39.0 | bedroom (Tam gasps awake) -> cut to the cave | Tam re-assembles in his bed, runs to the window: the square is empty. Cut: three mountains away the dragon re-assembles on its gold hoard, blinks, looks around. | N: I woke up in my bed. And the dragon woke up in his. Three mountains away. | |
| S8 39.0-46.0 | medium on the hero, then wide square | The AFK bubble pops; QUEST box: SLAY THE DRAGON (3 MOUNTAINS AWAY). The hero's shoulders drop, he trudges out of the village. Villagers lift Tam; Bram hugs him. | N: When the player came back, he had a long walk. · BRAM: Tam saved us! | QUEST: SLAY THE DRAGON · 3 MOUNTAINS AWAY |
| S9 46.0-52.0 | medium at the sign, then the bedroom | Evening. Tam, whistling, strolls past the sign on purpose -> pixels -> plops into bed as Mom calls "Dinner!" off-screen. He grins at us. Cut to 0.0 (Bram sprinting at the sign again). | N: Now when I'm late for dinner... I just take the shortcut. | |

- Planted: the rule + "wake up in your bed" (S1) -> the dragon's own "bed" (S7); the frying pan in Bram's bakery (S2/S3) -> the KLANG (S6).
- Wordless beat: 21.0-23.0. Head fakes: 13.0 the hero will save us -> AFK; 23.0 we expect Tam to hide -> he attacks; 32.0 Tam "died"? -> wakes up.
- Loop: S9's last frame (Tam in bed, grinning) -> frame 1 (Bram running at the sign): the rule again.
- Stakes + urgency: the dragon in the square from 13 s, nobody can flee, the hero AFK.
- Re-hooks: 4.5, 9, 13, 16, 21, 23, 27, 32, 36, 39, 43, 46.

## Lines (EN). Two versions: A = Betül's clone narrates (Tam), B = Enes's clone narrates (Tam +3 st). Bram = Enes's clone in both.
| # | speaker | EN | TR | read |
|---|---|---|---|---|
| 00 | TAM (N) | In my village, if you walk past the sign, you wake up in your bed. | Benim köyümde tabelayı geçersen, kendi yatağında uyanırsın. | hook, matter-of-fact |
| 01 | BRAM | Again. | Yine mi. | tired sigh |
| 02 | N | Baker Bram has tried four thousand times. | Fırıncı Bram bunu dört bin kere denedi. | dry |
| 03 | N | I'm Tam. Everyone says I'm useless. | Ben Tam. Herkes işe yaramaz olduğumu söyler. | small, honest |
| 04 | N | Then a dragon came. And our hero... was AFK. | Sonra bir ejderha geldi. Kahramanımız ise... klavyenin başında değildi. | tense -> deadpan |
| 05 | BRAM | We can't even run away! | Kaçamıyoruz bile! | panic |
| 06 | N | But the dragon wasn't from here either. | Ama ejderha da buralı değildi. | quiet realisation |
| 07 | TAM | Hey, lizard! | Hey, kertenkele! | brave, loud |
| 08 | N | So I made it chase me. | Ben de onu peşimden koşturdum. | fast |
| 09 | N | I woke up in my bed. And the dragon woke up in his. Three mountains away. | Ben yatağımda uyandım. Ejderha da kendi yatağında. Üç dağ ötede. | relieved, smug at the end |
| 10 | N | When the player came back, he had a long walk. | Oyuncu döndüğünde onu uzun bir yürüyüş bekliyordu. | dry |
| 11 | BRAM | Tam saved us! | Tam bizi kurtardı! | joyful |
| 12 | N | Now when I'm late for dinner... I just take the shortcut. | Artık yemeğe geç kalınca... kestirmeden gidiyorum. | cheeky |

~95 EN words + roars/beats -> ~50-55 s final at x1.2. Captions: WordPop (yellow; Bram white). No question at the end.

## Sound + FX (nightkit/fx.py + sfx.py)
- Respawn = `fx.dissolve` out + reversed dissolve in + `sfx.dissolve` / a soft "pop" chime, identical every time.
- Dragon: landing `fx.dust` + `fx.shake` + `sfx.boom`; roar = low growl + `sfx.riser`; gallop thuds; KLANG = metal hit + `fx.zoom_punch`.
- Music: cheerful village loop -> danger drums at the landing -> drop on the wordless beat -> chase tempo -> victory sting at the cheer
  -> village loop again for the twist (loops into frame 1).
- Like toast (cta.py) at the cheer (~44 s).

## Pinned comment (A/B)
**Would you leave the village? Yes or no?** · TR: **Köyden çıkar mıydın? Evet mi hayır mı?**
