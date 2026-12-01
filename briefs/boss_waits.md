# Why do bosses wait while you heal? — brief v1 (Claude, 1 Dec 2026, rules v30 Nov)

Status: WAITING FOR ENES. Idea O1, our own format (proven mould: "Why do <boss rule>?" + lore twist, 30-40 s). Enes 1 Dec:
"O1'i de bir renderlayıp görelim". Post: Wednesday 2 Dec. Script `examples/boss_waits.py`, voice `tools/tts/bw.py` (planned).

## Cover (first 1.5-2 s)
WHY DO BOSSES / WAIT WHILE / YOU HEAL?   ·   TR: BOSSLAR NEDEN / SEN İYİLEŞİRKEN / BEKLER?

## Rule of the story
The boss owns the only potion shop in the kingdom. Every potion a hero drinks is money for him, so he never interrupts a heal and
never lets a paying hero die.
Logic check:
- S1 the rule as seen: the boss freezes mid-swing while the hero drinks (`fx.hold_time` look: he is literally paused).
- S2 but it's not honour: a goblin accountant behind a pillar ticks a ledger (POTIONS SOLD 311 -> 312) and coins clink.
- S3 therefore: the shop flashback — a big-hatted shopkeeper with a fake moustache sells 99 potions. The wind lifts the hat: horns.
- S4 but today the hero runs out (POTIONS x0, HP 1); the boss raises his sword (we expect the kill).
- S5 but a dead hero buys nothing; therefore he "drops" a potion ("Oops."), the hero drinks, the ledger writes 313 + "IOU".
- S6 therefore he waits again: "Take your time." -> the hero opens the menu = frame 1.

## Cast (3) + places (2)
- HERO: the series knight, scratched armour, HP bar low and red. Silent, chugging potions (bottle held at chin height, not inside the mouth).
- BOSS: the boss_wanted / wrong_item boss (horns, dark plate, gold trim), a SKULL emblem on his chest. In the shop: the same boss
  under a huge brown hat + a fake moustache, horns hidden; the same red eyes.
- GOBLIN ACCOUNTANT (narrator): small goblin with round glasses, quill, a fat ledger, hiding behind a pillar.
- Places: the boss arena (wrong_item arena, torches, purple light); the potion shop (one counter, shelves of red potions, a sign
  "POTIONS" with the same skull logo, warm light).

## Shot table (FINAL seconds, approx.)
| time | camera | what happens + FX | line | game text |
|---|---|---|---|---|
| S1 0.0-3.5 | medium, low angle, slow push-in; boss big behind, hero front-left | FRAME 1: the boss mid-swing, sword over the hero, FROZEN (slight desat + a pause flicker on him). The hero has the ITEM menu open, drinks: `fx.heal` plus signs, `+50` pop number (`fx.popnum`). PLANT: the potion label has a small SKULL. | GOB (N): Every boss waits while you heal. Even mid-swing. | HP 12/400 -> 62/400 |
| S2 3.5-7.0 | medium on the boss, then a whip to the pillar | The boss even nods politely while frozen (eyes follow the bottle). HEAD FAKE: noble music swell... record scratch (`sfx.scratch`, `fx.freeze`) -> whip pan (`sfx.whoosh`) to the goblin behind a pillar, ticking his ledger; coins clink into a chest (`fx.coins` small). | GOB: Heroes think it's honour. It's business. | POTIONS SOLD: 312 |
| S3 7.0-15.0 | flashback (`fx.tape` look, label "LAST WEEK"), medium over the counter | The potion shop. The shopkeeper (huge hat, moustache) slides 99 potions across. Gold pours into a skull-marked chest. The door opens, wind lifts the hat: HORNS (`fx.zoom_punch` + `sfx.impact`). He slaps the hat back on. | GOB: Every potion in this kingdom comes from one shop. · HERO: Ninety-nine, please. · SHOP (boss, fake accent): Excellent choice, brave hero. · GOB: Guess who owns the shop. | -999 GOLD |
| S4 15.0-21.0 | back in the arena, medium two-shot, low angle | The hero opens the menu again: POTIONS x0 (buzzer). HP 1 blinks red (`fx.vignette` red pulse + `sfx.heartbeat`). The boss raises his sword high (`fx.speed_lines`) — we expect the kill. | GOB: But today, the hero ran out. | POTIONS x0 · HP 1/400 |
| S5 21.0-23.0 | close on the boss's face | WORDLESS BEAT: the sword stops at the top. His eyes go: the hero (HP 1) -> the goblin's ledger -> his sword. A sweat drop. | (none) | |
| S6 23.0-29.0 | medium, slow push-in | The boss swings... and "drops" a potion from his belt: loot sparkle (`fx.sparks` gold + `sfx.sparkle`), `BOSS DROPPED: POTION`. The hero grabs it and drinks (`fx.heal`, `+50`). Goblin writes 313 + "IOU". | BOSS: ...Oops. · GOB: That's two hundred gold. He'll pay later. | BOSS DROPPED: POTION · 313 |
| S7 29.0-33.0 | the frame-1 camera, settling | The boss swings up again and FREEZES mid-swing, smiles politely. The hero opens the ITEM menu -> exactly frame 1. | BOSS (polite, warm): Take your time. | ITEMS |

- Planted: skull on the potion label (S1) -> skull on the shop sign + the boss's chest (S3); the ledger count (S2 -> S6).
- Wordless beat: 21.0-23.0 (the boss doing the maths).
- Head fakes: 3.5 noble music -> scratch, it's business; 15.0 sword raised for the kill -> he drops a potion.
- Loop: S7 ends on the frozen mid-swing + open ITEM menu = frame 1.
- Stakes + urgency: HP 12/400 under a raised sword in frame 1; HP 1 + POTIONS x0 at 15 s.
- Re-hooks: 3.5, 7.0, 11.0 (horns), 15.0, 21.0, 23.0, 29.0.

## Lines (EN; all male = Enes clone)
| # | speaker | EN | TR | read |
|---|---|---|---|---|
| 00 | GOB (N) | Every boss waits while you heal. Even mid-swing. | Her boss sen iyileşirken bekler. Kılıcı havadayken bile. | hook, sly |
| 01 | GOB | Heroes think it's honour. | Kahramanlar bunu onur sanır. | mock-noble |
| 02 | GOB | It's business. | Bu iş. | flat, after the scratch |
| 03 | GOB | Every potion in this kingdom comes from one shop. | Bu krallıktaki her iksir tek bir dükkandan gelir. | conspiratorial |
| 04 | HERO | Ninety-nine, please. | Doksan dokuz tane lütfen. | cheerful |
| 05 | SHOP | Excellent choice, brave hero. | Harika seçim, cesur kahraman. | boss voice, bad fake accent |
| 06 | GOB | Guess who owns the shop. | Bil bakalım dükkan kimin. | smug |
| 07 | GOB | But today, the hero ran out. | Ama bugün kahramanın iksiri bitti. | tense |
| 08 | BOSS | ...Oops. | ...Hay aksi. | deep, fake innocent |
| 09 | GOB | That's two hundred gold. He'll pay later. | O iki yüz altın. Sonra öder. | dry |
| 10 | BOSS | Take your time. | Acele etme. | polite, warm, deep |

~62 EN words + the beats -> ~32-34 s final at x1.2 (inside 30-40 s). GOB = Enes clone +4 st, nasal; BOSS = clone -6 st + reverb;
SHOP = the same boss voice, higher and with a silly accent; HERO = clone natural. Captions: WordPop.

## Sound + FX (nightkit/fx.py + sfx.py)
- Bed: boss battle loop -> noble swell (S2) cut by `sfx.scratch` -> shop jingle (S3, tape look + `sfx.rewind` in/out) -> battle loop
  with a heartbeat (S4) -> silence on the wordless beat -> comic "oops" sting -> battle loop again (loops with frame 1).
- Heal = `fx.heal` + `sfx.heal` + `fx.popnum('+50')`; coins = `fx.coins` + `sfx.coins`; horns reveal = `fx.zoom_punch` + `sfx.impact`;
  sword raise = `fx.speed_lines` + `sfx.riser`; HP 1 = `fx.vignette` red with `fx.heartbeat`; menu blips = `sfx.coin` pitched down.
- Like toast (cta.py) after "Guess who owns the shop" (~15 s), not on the wordless beat.

## Clipping watch
- Drinking: bottle at the chin, tilted, never inside the face. The frozen sword stays clear of the hero's helmet (>= 30 cm).
- The dropped potion falls from the belt to the floor, the hero picks it up by the neck. The hat sits ON the horns (no horn through it).

## Pinned comment (A/B)
**Would you still buy from him? Yes or no?** · TR: **Ondan yine iksir alır mıydın? Evet mi hayır mı?**

## Self-check
[x] mould: "Why do bosses wait while you heal?" (boss trope everyone noticed) + lore twist (he owns the shop)
[x] frame 1 big + moving (frozen boss over a drinking hero), hook by 2 s, one game text (HP)
[x] stakes in 3 s (HP 12 under the sword), re-hooks every 3-6 s, two head fakes
[x] BUT / THEREFORE every beat; every gap closed (skull, ledger, horns)
[x] ~33 s, ~62 words + beats
[x] planted skull + ledger, wordless beat 21-23 s, loop to frame 1
[x] ends on "Take your time." (statement, no question)
