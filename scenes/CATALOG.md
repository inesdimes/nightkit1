# Mekan kataloğu (Insert Disc 2) — 10 Dec 2026, v2: 11 Dec 2026 (+3 set, +karakterler), v3: 13 Dec 2026 (+3 set, +karakterler/proplar)

**Kural:** yeni bölüme başlamadan önce bu tabloya bak; üst üste iki bölümde aynı mekanı veya aynı renk paletini seçme
(thumbnail ızgarası kuralı, CLAUDE.md 5.A). Bölümü yayınlayınca "Son kullanım" sütununu güncelle.

Önizlemeler: `..\renders\catalog\<mekan>_16x9.png`, `_9x16.png`, hepsi bir arada `catalog_overview_v2.png` (8 set; v1 = `catalog_overview.png`, 5 set), karakterler `cast_v2.png`.
Yeniden üretmek: `python tools/scene_catalog.py` (tüm preset'ler: `python tools/scene_catalog.py <mekan> --all`).

## Modüler mekanlar (`scenes/`, hazır kamera preset'li)

Her yeni set aynı arayüzü verir: `static()` (layer 0, world-UV doku), `dynamic(t, ...)` (ateş, ekran, sallanma),
`lights(t)`, `FOG` / `FOG_RANGE` / `AMBIENT`, `DECALS` (yazılar 2D decal), `CAMS['9x16' | '16x9'][preset]` (fov yatay).
Tek kare: `scenes.kit.render_still(modül, '9x16', 'hook', t)`. Ortak parçalar: `scenes/kit.py`.

| Mekan | Palet | 9:16 preset | 16:9 preset | Modüler prop'lar | Easter egg tabelası | Son kullanım |
|---|---|---|---|---|---|---|
| `tavern_inn` | sıcak kehribar şömine ışığı + koyu meşe | hook, bar, board | wide, bar, hearth | `ale_mug`, `quest_board` (URGENT: 5 RATS), `wooden_barrel`; bodrum `examples/tavern_rats.py` içinde | ROOMS 10 G = FULL HP | tavern_rats (11 Dec, render; yayın bekliyor) |
| `dungeon_prison` | soğuk zehirli yeşil meşale + ıslak koyu gri taş | hook, corridor, pick | corridor, cell, bars | `iron_cell_door` (+`bar_wall`), `rusty_lockpick`, `prison_tally_wall` (DAY 999) | NEW GAME STARTS HERE | prison_start (11 Dec, render; yayın bekliyor) |
| `moonlit_courtyard` | lacivert ay ışığı + sıcak turuncu nöbetçi meşalesi | hook, sign, torch | wide, bushes, gate | `stealth_bush`, `guard_torch_post`, `warning_sign` (ALARM = OVERTIME) | GUARDS NEVER LOOK UP | escort_speed (11 Dec, render; yayın bekliyor) |
| `snowy_mountain_pass` | parlak buz mavisi + bembeyaz kar fırtınası + kahverengi ahşap | hook, sign, bridge | wide, bridge, peaks | sallanan ip köprü (`bridge_y(z)`), kar başlıklı kaya duvar, uzak buz dağları, yağan kar, tabela INVISIBLE WALL AHEAD | köprü ortasında arada bir parlayan görünmez duvar (`invisible_wall(t, k)`) | wrong_path (26 Dec, render; eklentiler `assets/wrong_path_props`: ampullü ok, DEAD END mağara ağzı, buz odası, kule, boss şezlong köşesi) |
| `save_crystal_shrine` | koyu mor / lacivert taş + parlak camgöbeği kristal | hook, tablet, crystal | wide, crystal, tablet | dönen dev SAVE CRYSTAL (`crystal(t, glow, spin)`), basamaklı kürsü, yerde rün halkası, camgöbeği mangallar, taş tablet ARE YOU SURE? (> YES / NO) | LAST SAVE: 47 HOURS AGO | — (yeni, 11 Dec) |
| `boss_waiting_lobby` | hastane yeşili + bej, düz floresan ışık (+ turuncu plastik koltuk) | hook, chairs, door | wide, counter, door | kırmızı LED sıra numaratörü NOW SERVING: HERO #409 (`led_tex(n)` başka numara için), 3 sıra plastik koltuk (`SEATS`), TAKE A NUMBER makinesi, su sebili, saksı, BOSS ROOM kapısı + kırmızı ışık, titreyen floresan | ilan panosu: PHASE 2 IN PROGRESS - PLEASE WAIT | — (yeni, 11 Dec) |
| `item_shop` | sıcak altın fener + koyu bordo / ahşap raflar | hook, trapdoor, sign | wide, behind, counter | `shop_counter` (+`trapdoor`), `trash_pile_props` (kova, kaşık, peynir), `shop_sign` (NO REFUNDS) | WE BUY ANYTHING | barrel_fight (26 Dec, render; yayın bekliyor; hurda yığını + kova çıkarıldı, perde arkası kılıç duvarı eklendi) |
| `hud_control_room` | siyah-füme oda + parlak kırmızı alarm + yeşil CRT | hook, button, board | wide, desk, board, employee | `big_red_button` (1 HP BEEP), `crt_monitor_stack`, `shift_board` (SHIFT ENDS AT GAME OVER) | EMPLOYEE OF THE MONTH: GOBLIN BOB (+ PHASE 3 SURVIVOR kupası) | — (yeni) |
| `village_square` | parlak gündüz: yeşil çimen + beyaz/ahşap evler + mavi gökyüzü, turkuaz çeşme suyu | `VS.CAMS['9x16']`: hook, fountain, tavern | wide, forge, tavern | taş çeşme (fıskiye + parıltı), 9 ev halkası (pencereler `boards=` ile çaprazlama tahta çakılır), TAVERN tabelalı han + fıçı, demirci tezgâhı (ocak + örs), ağaçlar, çit + saman; `cube_chicken`, `tavern_cat`, `save_floppy`, `village_folk` (FARMER, MAID, BAKER, ELDER, SMITH, kalkan, çekiç, mor-altın `epic_sword`) | VILLAGE PROTOCOL panosu (bölüm kodunda, 4. NEVER MENTION SKYRIM) | quicksave_impulse (13 Dec, render; yayın bekliyor) |
| `apocalypse_pond` | kan kırmızı / turuncu kıyamet göğü + sakin turkuaz gölet + koyu zeytin çimen | hook, shore, hill | wide, pond, hill | düzensiz gölet (sazlık, nilüfer, halkalar), uzakta yanan kale (alev + siyah duman), kor parçacıkları, gölün arkasında düz tepeli kaya (`BOSS_TOP`, dev boss yeri), kuru ağaçlar; `fishing_gear` (hasır şapka, olta / altın olta, şamandıra, kamp sandalyesi, paslı çizme, kol saati, alevli meteor, `map_tex` 40 '?') | — | side_quest_addict (13 Dec, render; yayın bekliyor) |
| `arcane_library` (+ dış avlu) | koyu mor taş + sıcak altın mum ışığı (avlu: güneşli kum taşı + mavi gök) | hook, table, windows | wide, table, court | sekizgen taş sütunlar, renkli sırtlı kitap rafları, altın zemin şeritleri, okuma masası, mum ayakları + uçan mumlar, altın ışıklı kemerli pencereler, toz zerreleri; `COURT_O`'da boş avlu + kütüphanenin büyük kapısı; `library_props` (büyücü WIZARD, parlayan parşömen, dev mavi X tuşu, 3 kat kalın kitap, ters tutulan harita) | CHAPTER 1 OF 14 (kitap kapağı, bölüm kodunda) | dialogue_skipper (13 Dec, render; yayın bekliyor) |
| `boss_vault` | koyu kömür grisi karo + siyah obsidyen (ince altın rün bantlı altıgen sütunlar) + kırmızı boss sancakları, altın mangallar, zehirli yeşil kapak ışığı | hook, pedestal, back | wide, back | boss kaidesi (`PED_C`, ön basamaklar, altın kenar), sağ duvarda parlayan EXIT kemeri (`EXIT_C`), kaidenin arkasında yeşil ışıklı sahne arkası kapağı (`assets/goblin_hatch`, menteşe kaide tarafında), `assets/mythic_loot_beam` (altın mitik ışın), `assets/pink_wizard_wand` (+ bantlı altın glow-stick), `assets/vault_props` (TRASH kovası, şövaleli beyaz tahta, kırmızı iksir, dönen kum saati, mavi hologram envanter, parlayan dev kılıç) | ANTI-PLAYER PROTOCOL tahtası (bölüm kodunda, son madde WORKS 100% ON POE PLAYERS) | wrong_class_loot (16 Dec, render; yayın bekliyor) |
| `skill_tree_void` | koyu gece-lacivert boşluk + elektrik camgöbeği yetenek ağı (altın seçili yol + 5 altın keystone), kırmızı uyarı fenerleri | hook, web, side | wide | yüzen lacivert taş platform + camgöbeği rün halkası, 1.566 düğümlü dev ağ (`web_pt(r, a)`, `NODES`), `node(c, r, col)` yakın katman büyük düğüm, platformdan YÜKSELEN kırmızı fenerler (`dynamic(t, beacons, rise)`), `pulse_nodes(t)`; `assets/nerd_props` (piksel gözlük, parlayan tebeşir, hesap makinesi, demir kalkan, çakıl, gökkuşağı aura halkaları, denklem panosu, minik LVL 1 iskelet) | — | skill_tree_phd (18 Dec, render) |
| `starter_courtyard` | öğle güneşi, tozlu hardal/kiremit toprak, krem sıva duvar + kiremit kapak, adaçayı yeşili kapı kanatları, kobalt gök | hook, gate, wide | wide | kemerli kapı duvarı (`GZ`, açık yeşil kapılar), STARTER ZONE / LVL 1-3 tabelası, sandıklar + saman, antrenman mankeni, çalılar, uzak yeşil tepeler + ağaç | STARTER ZONE - LVL 1-3 | skill_tree_phd (18 Dec, render) |
| `mirror_chamber` | sıcak krem mermer + soluk altın dama, altın pilastrlar, kemerli pencerelerden güneş huzmeleri, gül kırmızısı halı | hook, mirror, wide | wide | PS1 duvar AYNASI: oda camın arkasına kopyalanır (`reflect(Q)`, `reflect_lights(L)`; aktörleri bölüm kodu yansıtır), altın çerçeve + yakut tepelik, toz zerreleri, ayna pırıltıları; `assets/rusty_bucket_helm` (paslı ezik kova kask) | — | character_helmet (18 Dec, render) |
| `dramatic_balcony` | dev kehribar gün batımı güneşi, eflatun-mor gök, sıcak kumtaşı balkon, koyu kırmızı sancaklar, mor dağ siluetleri | hook, sun, wide | wide | korkuluk + sütunlar + lento, saray kapısı, uçuşan kor / yapraklar; `assets/sunset_princess` (taçlı prenses, parlayan muska, piksel gözyaşı) | — | character_helmet (18 Dec, render) |
| `emerald_waterfall` | doygun zümrüt çimen + yosunlu gri-yeşil yarlar, parlak turkuaz gölet ve şelaleler, beyaz serpinti, öğle güneşi | hook, wf2, wide | wide | WF1 (perdenin arkası SOLUK KAYA, `CURTAIN1_Z`), kaya geçit (`CAUSE`) + yar dibi çıkıntısı, WF2 (uzun şelale + arkasında mağara ağzı), `curtain(t, ...)` yeniden kullanılabilir su perdesi, serpinti, pırıltı, ağaçlar; `assets/waterfall_props` (sıçrama, damla, BONK yıldızları, göz parıltısı, ıslak çakıl) | — | waterfall_check (18 Dec, render) |
| `waterfall_cave` | loş arduvaz-yeşil kaya, kalın yosun, parlayan camgöbeği mantarlar, ıslak siyah su birikintileri, ağızda turkuaz ışık duvarı | hook, sign, back | wide | sarkan yosun, yosun tümsekleri, damlalar, ışıklı tabela direği (`sign_corners()`), Bob'un kamp sandalyesi yeri (`CHAIR_C`), çakıl (`PEBBLE_P`) | WATERFALL CHECK LOG: CHECKED BY 4,812 PLAYERS / CHESTS FOUND: 0 | waterfall_check (18 Dec, render) |
| `volcanic_boss_arena` | kızıl / pas kırmızısı volkanik kaya + parlak turuncu-sarı lav hendeği, parlayan magma çatlakları, yeşil STAFF EXIT kapısı; `pause_grade()` = soğuk mavi PAUSED görünümü | hook, wide, exit | wide | yuvarlak taş arena zemini, lav hendeği + iki lav şelalesi (`lava(t, frozen)` donabilir), kaya sivrileri, zincirler, 3 mangal, STAFF EXIT (`EXIT_C`); `assets/cheese_wheel` (dev peynir, ısırılarak azalır, kırıntı, kalça kesesi) | STAFF EXIT | cheese_pause_dialogue (21 Dec, render) |
| `snowy_courtyard` | buz mavisi taş + beyaz kar + lacivert gece, TEK sıcak turuncu duvar meşalesi | hook, torch, wide | wide | karlı avlu, kar şapkalı mazgallar, kale + yuvarlak kule (yanan pencereler), kapalı kemer kapı, karlı sandıklar + fıçı + kuyu, yağan kar, ay; GUARD HANDBOOK posteri (`POSTER`, `poster_decal(rows)`); `assets/iron_pot` (+ sarı ses halkaları), `assets/castle_guard` (gözü görünen muhafız, zırh -> puantiyeli şort, alın oku) | GUARD HANDBOOK: RULE 1: IF THEY CROUCH, THEY DO NOT EXIST. | stealth_crouch_18s (21 Dec, render) |
| `sunset_canyon_cliff` | altın gün batımı + dev alçak güneş, mor / erik kanyon duvarları (altın kenarlı), koyu sarı toz zemin | hook, floor, wide | wide | 22 m uçurum (`EDGE`, `CY`), taş gözetleme kulesi, yarım ahşap korkuluk, kanyon tabanı (`IMPACT`), kıvrılan patika, kayalar, kuşlar; CLIFF INCIDENT REPORT tabelası (`sign_decal(rows)`); `assets/cozy_campfire` (taş halka, odun, küçük alev, siyah kül POOF, `FIRE_AT`) | CLIFF INCIDENT REPORT ("JUST CHECKING": 94%) | fall_damage_crisis (21 Dec, render) |
| `rainy_courtyard` | soğuk alacakaranlık mavisi ıslak arduvaz + tek sıcak turuncu fener | hook | wide, close, side | ahşap sundurma (deck + 4 direk + eğimli çatı), taş arka duvar, alçak avlu duvarları, su birikintileri (halkalar), damla taçları, ıslak zeminde fener yansıması; yağmur bölüm kodunda (`pte_common.rain`, `under_roof`) | — | punch_true_ending act 1 (16 Dec) |
| `sunlit_sanctuary` | bal-altın gün batımı ışığı + sıcak yeşiller + yumuşak gök mavisi | hook | wide, perch, tree, fence | gece kulübesi (kapı +z), tahta tünek + kırmızı elma (`apple(p, bitten)`), tırmanılabilir dallı ağaç (`BRANCH_A/B`), alçak çit + ziyaretçi yolu, çiçekler, 2 kelebek, karahindiba tohumları | — | punch_true_ending act 2 (16 Dec) |
| `autumn_hill` | kehribar gün batımı -> mor alacakaranlık + zeytin-altın çimen + turuncu/kırmızı ağaç | hook | wide, tree, moss | yükseklik alanlı tepe (`hill_y`), tepede büyük sonbahar ağacı, yosun yatağı (`MOSS`), mor ufuk sıradağları, düşen yapraklar, `dusk` ile çıkan yıldızlar, yürüyüş yolu `PATH(u)` | — | punch_true_ending act 3 (16 Dec) |
| `true_ending_meadow` | parlak zümrüt tepeler + gökkuşağı kır çiçekleri + pırıl dere + sıcak mavi gök, bloklu bulutlar | hook | wake, wide, ridge | dalgalı arazi (`ground_y`), sırt `RIDGE_Z`, kıvrımlı dere + parıltılar, ~400 çiçek, uzak yuvarlak ağaçlar, kayan bloklu bulutlar | — | punch_true_ending act 5 (16 Dec) |
| `rainy_rpg_town` (paket: `scenes/rainy_rpg_town/`, deferred renderer) | gece mavisi yağmur + sıcak kehribar fener havuzları, ıslak parke, mavi-mor gözlem penceresi | — | birinci şahıs yürüyüş (`route.Route`, 814 m kapalı döngü, 7 bölge) | OAKHAVEN: taş kapı + ahşap kemer + sallanan fener, çeşmeli meydan + tezgâhlar, eğik ahşap evli fener sokağı (kılıç / iksir / ekmek tabelaları), kanal + kemerli taş köprü (tahta güverte), THE SLEEPY SLIME INN (kapalı sundurma + bank), büyücü kulesi + basamak taşları + parlayan mantarlar, tepe manzarası; `parts.house` / `filler_house` / `stall` / `lantern_post` / `wall_lantern` / `sign_board`, `tex.py` (cobble, flag, brick, plaster, shingle, gravel) | OAKHAVEN - POP. 42 | ps1_rainy_town_walk_1h (16 Dec, 60 dk render) |
| `boss_loot_hall` | soğuk gri-mavi taş + kızıl sancak / halı + turuncu meşale (gizli panel: neon sarı-yeşil) | — | uls_act1 kameraları | tahtlı salon, zemin ızgarası (`GRATE`, `shaft()`), açılan kapı, gizli STAFF ONLY paneli | STAFF ONLY | unpicked_loot_story (perde 1, 3) |
| `despawn_warehouse` | endüstriyel zeytin yeşili + iş sarısı + pas turuncusu | — | uls_act2 kameraları | hareketli iki bant (`belt`), WHITE LOOT konteyneri, damga masası, ROOM 4B kapısı | TOP REASON: "INVENTORY FULL (OF CHEESE)" | unpicked_loot_story (perde 2) |
| `loot_therapy_room` | mercan-kahve duvar + koyu ahşap + petrol yeşili halı | — | uls_act3 kameraları | 7 katlanır sandalye (`SEATS`), pankart, kahve masası, tavan ızgarası, siren ışığı | YOU ARE STILL META TO US | unpicked_loot_story (perde 3) |
| `shop_backroom` | bal rengi ahşap + fener + neon kılıç rafı | — | wide, bench | boya tezgahı, yer kapağı (`hatch`), tavan aralıklarından gün ışığı | PROFIT MARGIN: 9,400% | unpicked_loot_story (perde 4) |
| `crystal_vault_exit` | parlak krem mermer + zümrüt kristal, ince altın, mavi gün ışığı | hook, exit, wide | wide | açık kemerli revak (`ARCH_Z`), zümrüt sütunlar (`PILLARS`), `crystal`, `cluster`, altın yığınları, güneşli çıkış kemeri (`EXIT_C`) | MAX LOAD: 400 LB | overencumbered_401 (28 Dec) |
| `cozy_timber_inn` | sıcak kehribar kütük oda + şömine ışığı, lacivert gece penceresi; `morning=1` -> altın sabah güneşi | hook, wide, board | wide | açılan kapı (`door_leaf(k)`), sallanan lamba (`lamp_pos`), kara tahta (`BOARD`, `board_corners`), pencere (`WIN`), taş şömine, yamalı yuvarlak halı | REST = FULL HP | inn_sleep_cure (29 Dec) |
| `cold_stone_cottage` | buz mavisi / soluk arduvaz taş kulübe, koyu mavi tahta kapı, dışarıda karlı köy | preset yok (bölüm kodunda `shot()`) | preset yok | açılıp çarpan kapı (`dynamic(t, door, jolt)`), pencere + iç pervaz (`WIN`, `LEDGE_Y`), yemek masası (`TABLE`), yatak, halı; dışarıdan da çekilebilir (`ZO`) | duvar yazısı bölümde: FAMILY SAVINGS CHEST | npc_house_robbery (30 Dec) |
| `sunny_item_shop` | krem duvar + turkuaz lambri + sabah güneşi | hook | wide, counter | uzun tezgah, iksir rafları, iki pencere, tekmelenen kapı (`door`) | VILLAGE ITEM SHOP | unpicked_loot_story (perde 4) |
| `obsidian_lava_bridge` | mor-antrasit bazalt + turuncu-kırmızı lav | preset yok (bölüm kodunda `shot()`) | preset yok | `sign_plate` (tabela), `braziers`, `lava`, `embers`, `staff_wall` + `secret_door` + niş; `mega_elixir`, `moldy_apple`, `clay_pot`, `wall_chicken` | NOTHING AFTER THIS (boss tabelası) | Potion Hoarder (10 Dec), DNS act 0/1/3 |
| `backstage_breakroom` | gri beton + floresan beyaz, mavi otomat | preset yok | preset yok | `chair`, `folding_table`, `vending` (MANA COLA), `tubes`, `back_door`, CRT TV; `coffee_mug_boss`, `ice_pack`, `skeleton_steve` | STAFF ONLY - NO COLLISION, DAYS SINCE A POT SURVIVED: 0 | DNS act 2/4 (10 Dec) |
| `dev_void` | koyu mor boşluk + çim blokları + magenta "missing texture" | preset yok | preset yok | `floaters`, `grid`, `memory_card`, ada yuvaları; `iron_dagger_pile`, `tpose_villager`, `potion_crate` | MEMORY CARD etiketi | DNS act 3 (10 Dec) |

## Eski bölümlerin içine gömülü setler (modüler değil, `examples/*_environment.py`)

Tekrar kullanılabilir ama arayüzleri bölüme özel (preset yok). Palet sütunu bölümün genel tonu.

| Dosya | Bölüm | İçerik | Ton |
|---|---|---|---|
| `bossshop_environment.py` | Ten Potions | dükkân + iki portallı taht odası | sıcak iç mekan |
| `fast_travel_environment.py` | Fast Travel | köprülü vadi + varış köyü | gündüz açık hava |
| `gorm_environment.py` | Not Past the Line (Gorm) | canlı çayır, boyalı çizgi | yeşil gündüz |
| `invisiblewall_environment.py` | Marcel / invisible wall | çayır + bitmemiş harita | gündüz + boş harita |
| `lostfound_environment.py` | Lost and Found | nehir, şelale havzası | mavi-yeşil doğa |
| `pausefreeze_environment.py` | Hold Still | alacakaranlık kampı | turuncu-mor akşam |
| `torches_environment.py` | Torches (Tibs) | zindan koridoru + yuvarlak boss odası | meşaleli zindan |
| `villageloot_environment.py` | Help Yourself | kulübe + köy | gündüz köy |
| `waterfall_environment.py` | Waterfall chests | havza, mağara, zindan | mavi mağara |
| `nightkit/scenes.py` | eski kısa bölümler | parametrik mekanlar (asansör vb.) | karışık |

## Karakterler (`assets/`, her biri body.Performer pozuyla çalışır; önizleme `..\renders\catalog\cast_v2.png`)
| Asset | Ne | İlk kullanım |
|---|---|---|
| seri şövalye (`quest_egg_assets.knight`, `dns_common.knight_q`) | Mavi pelerinli kahraman, her bölümde | hepsi |
| `hero_clone` | Aynı şövalye; kırmızı / yeşil / mor / turuncu pelerin (kalabalık, sıra sahneleri) | prison_start (arka hücrelerde uyanan 3 Level 1) |
| `town_guard` | Mızraklı, miğferi gözüne inmiş uykulu muhafız (+ Zzz; `spear='hand' / 'lean'`) | — (yeni) |
| `tavern_keeper` | Kel, sakallı, önlüklü hancı + buharlı kahve kupası (`coffee_mug`) | tavern_rats |
| `tutorial_rat` | Tahta miğferli dev Level 1 fare (yürüme, oturma, kronometre, parlayan göz) | tavern_rats |
| `escort_npc` | Kibirli soylu, tepesinde sarı PROTECT oku, kolunda altın kronometre | escort_speed |
| köylüler `village_folk` (FARMER, MAID, BAKER, ELDER, SMITH) | Gündüz köylüleri + demirci (önlük, kel, siyah sakal) | quicksave_impulse |
| `tavern_cat` | Fıçı üstünde oturan turuncu kübik kedi; `dagger=1` minik hançer çeker | quicksave_impulse |
| `cube_chicken` | Kübik tavuk: peck / walk / panic / held / still | quicksave_impulse |
| `loot_folk` | Yüzlü canlı eşyalar: Gary (paslı hançer, `paint` = mor boya, `flake`), Aurelius (altın asa), Greg (iksir), kalkan, 3 ok, bot; `Face(...)`, `name_tag` | unpicked_loot_story |
| `giant_junk_pack` | Sallanan dev hurda sırt çantası (kazan, kasa, kaşıklar, yanık süpürgeler; `wob`, `squash`), `pack_straps`, `spoon_bundle`, `godslayer` (altın kılıç), `white_feather` | overencumbered_401 |
| `inn_bed` | Küçücük han yatağı: gövdenin altında çöken döşek (`mattress`), her şeyin üstüne serilen yamalı yorgan (`quilt`: okların üstünde çadır yapar, kenarından sarkar), `nightstand` | inn_sleep_cure |
| `fire_extinguisher` | Tombul kırmızı yangın söndürücü + beyaz köpük (`foam_jet`, `foam_puffs`, `foam_blobs`) | inn_sleep_cure |
| `giant_pliers` | İki elle tutulan dev paslı pense, `arrow`, `antidote` + `pour_stream`, `tape_roll`, `medic_cap`, `bandages`, `soot_faces`, `licks` (piksel alev), `zzz`, `bubbles` | inn_sleep_cure |
| `family_chest` | Tekmeyle açılan aile sandığı (`chest(c, lid, coins)`), 12 altın (`coin`, `coin_spots`) | npc_house_robbery |
| `wooden_latch` | Kapının dışındaki tek minik ahşap mandal (`latch(p, k)`, `tip`) | npc_house_robbery |
| `villager_tom` | Köylü Tom: gri-kahve yün tunik, sakal (`TOM`, `tom`), çorba kepçesi (`ladle`), hale (`halo`), altın kahraman rozeti (`badge`) | npc_house_robbery |
| `clay_pot` (30 Dec eki) | `tall`, `pot_burst` (yere / masaya düşen parçalar), `rubble` (hazır kırık çömlek) | npc_house_robbery |
| `uls_props.salesman` | Bıyıklı, önlüklü sarı tişörtlü dükkâncı (+ `spray_can`, `glitter_jar`, `wheelbarrow`, `shop_barrel`) | unpicked_loot_story |
| büyücü `library_props.WIZARD` | Uzun beyaz sakal, mor cüppe, yıldızlı sivri şapka | dialogue_skipper |
| Goblin Bob (`loading_tips.BOB`, `sh_common.bob_q`) | Sarı baretli ustabaşı + pano | DNS, prison_start, tavern_rats |

## Palet rotasyonu (aynı tonu üst üste kullanma)
- Sıcak turuncu: `tavern_inn`, `obsidian_lava_bridge`, `item_shop` (bordo) — arka arkaya ikisini seçme.
- Soğuk: `dungeon_prison` (yeşil), `moonlit_courtyard` (lacivert), `dev_void` (mor).
- Nötr / karşıt: `backstage_breakroom` (beton beyaz), `hud_control_room` (siyah + kırmızı/yeşil), `boss_waiting_lobby` (hastane yeşili/bej).
- Parlak / aydınlık: `snowy_mountain_pass` (buz mavisi + beyaz); karanlık setlerin arasına iyi gider.
- Koyu + neon: `save_crystal_shrine` (mor/lacivert + camgöbeği); `dev_void` (mor) ile arka arkaya kullanma.
- 11 Dec partisinin sırası: prison_start (yeşil) -> tavern_rats (kehribar) -> escort_speed (lacivert).
- 13 Dec partisi: quicksave_impulse (parlak gündüz yeşil/mavi) -> side_quest_addict (kırmızı + turkuaz) -> dialogue_skipper (mor + altın).
- 16 Dec: wrong_class_loot (`boss_vault`: kömür/obsidyen + altın ışın + yeşil kapak).
- 18 Dec partisi (Cuma/Cmt/Paz): skill_tree_phd (lacivert boşluk + camgöbeği/altın ağ; tozlu hardal avlu) -> character_helmet (krem-altın ayna odası; kehribar gün batımı balkonu) -> waterfall_check (zümrüt + turkuaz şelale; loş yosunlu mağara). Sıradaki için öneri: `snowy_mountain_pass` (buz mavisi) veya `boss_waiting_lobby` (hastane yeşili/bej) - koyu bir setten sonra aydınlık.
- 21 Dec partisi (Pzt/Sal/Çar A/B/C testi): cheese_pause_dialogue (kızıl lav arena + mavi PAUSED) -> stealth_crouch_18s (buz mavisi karlı gece + tek meşale) -> fall_damage_crisis (altın gün batımı + mor kanyon).
- 26 Dec: barrel_fight (`item_shop`: koyu bordo + fener altını; `assets/barrel_fight_props`: patlayan fıçı, elma, kırık kılıç, perde, kılıç rafı, portre). Sıradaki için sıcak bordo / kehribar seçme.
- 28 Dec: overencumbered_401 (`crystal_vault_exit`: aydınlık krem mermer + zümrüt kristal, mavi gökyüzüne açılan kemerler). Sıradaki için krem / zümrüt seçme.
- 29 Dec: inn_sleep_cure (`cozy_timber_inn`: sıcak kehribar ahşap + gece mavisi pencere -> altın sabah). Sıradaki için kehribar / ahşap seçme.
- 30 Dec: npc_house_robbery (`cold_stone_cottage`: buz mavisi taş + turuncu kil çömlek + lacivert pelerin). Sıradaki için buz mavisi / gri taş seçme.
