# Mekan kataloğu (Insert Disc 2) — 10 Dec 2026, v2: 11 Dec 2026 (+3 set, +karakterler)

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
| `snowy_mountain_pass` | parlak buz mavisi + bembeyaz kar fırtınası + kahverengi ahşap | hook, sign, bridge | wide, bridge, peaks | sallanan ip köprü (`bridge_y(z)`), kar başlıklı kaya duvar, uzak buz dağları, yağan kar, tabela INVISIBLE WALL AHEAD | köprü ortasında arada bir parlayan görünmez duvar (`invisible_wall(t, k)`) | — (yeni, 11 Dec) |
| `save_crystal_shrine` | koyu mor / lacivert taş + parlak camgöbeği kristal | hook, tablet, crystal | wide, crystal, tablet | dönen dev SAVE CRYSTAL (`crystal(t, glow, spin)`), basamaklı kürsü, yerde rün halkası, camgöbeği mangallar, taş tablet ARE YOU SURE? (> YES / NO) | LAST SAVE: 47 HOURS AGO | — (yeni, 11 Dec) |
| `boss_waiting_lobby` | hastane yeşili + bej, düz floresan ışık (+ turuncu plastik koltuk) | hook, chairs, door | wide, counter, door | kırmızı LED sıra numaratörü NOW SERVING: HERO #409 (`led_tex(n)` başka numara için), 3 sıra plastik koltuk (`SEATS`), TAKE A NUMBER makinesi, su sebili, saksı, BOSS ROOM kapısı + kırmızı ışık, titreyen floresan | ilan panosu: PHASE 2 IN PROGRESS - PLEASE WAIT | — (yeni, 11 Dec) |
| `item_shop` | sıcak altın fener + koyu bordo / ahşap raflar | hook, trapdoor, sign | wide, behind, counter | `shop_counter` (+`trapdoor`), `trash_pile_props` (kova, kaşık, peynir), `shop_sign` (NO REFUNDS) | WE BUY ANYTHING | — (yeni; `trapdoor` tavern_rats'ta, `rusty_spoon` prison_start'ta kullanıldı) |
| `hud_control_room` | siyah-füme oda + parlak kırmızı alarm + yeşil CRT | hook, button, board | wide, desk, board, employee | `big_red_button` (1 HP BEEP), `crt_monitor_stack`, `shift_board` (SHIFT ENDS AT GAME OVER) | EMPLOYEE OF THE MONTH: GOBLIN BOB (+ PHASE 3 SURVIVOR kupası) | — (yeni) |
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
| Goblin Bob (`loading_tips.BOB`, `sh_common.bob_q`) | Sarı baretli ustabaşı + pano | DNS, prison_start, tavern_rats |

## Palet rotasyonu (aynı tonu üst üste kullanma)
- Sıcak turuncu: `tavern_inn`, `obsidian_lava_bridge`, `item_shop` (bordo) — arka arkaya ikisini seçme.
- Soğuk: `dungeon_prison` (yeşil), `moonlit_courtyard` (lacivert), `dev_void` (mor).
- Nötr / karşıt: `backstage_breakroom` (beton beyaz), `hud_control_room` (siyah + kırmızı/yeşil), `boss_waiting_lobby` (hastane yeşili/bej).
- Parlak / aydınlık: `snowy_mountain_pass` (buz mavisi + beyaz); karanlık setlerin arasına iyi gider.
- Koyu + neon: `save_crystal_shrine` (mor/lacivert + camgöbeği); `dev_void` (mor) ile arka arkaya kullanma.
- 11 Dec partisinin sırası: prison_start (yeşil) -> tavern_rats (kehribar) -> escort_speed (lacivert). Sıradaki bölüm için öneri: `snowy_mountain_pass` veya `boss_waiting_lobby`.
