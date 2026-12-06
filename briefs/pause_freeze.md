# Why do enemies freeze when you pause?  ("Hold Still", Part 1)

> **ONAYLANDI (6 Ara, Enes: "b'yi deneyelim, betül olsun").** 6'lı kural testinin 3.'sü (CODEX_RULES §7) ve §8'in ilk videosu:
> **sadece narrator** (§8.7, karakterler konuşmaz, sadece kelimesiz sesler), narrator = **Betül klonu**; **oyuncu alışkanlığı** konusu (§8.3: pause'a basmak);
> son = **A/B kartı, çoğunluk Part 2'yi belirler** (30 Kas "sonda soru yok" kuralının bilinçli testi; narrator soru SORMAZ, seçim sadece kartta).
> Diğer içerik üreticilerinden alınanlar (`briefs/OTHER_CREATORS_6DEC.md`): 1. cümle = "sen" + risk, kural = sürekli işleyen HUD, kural + istisna (sinek), etiket şakaları, ekilen detay.

Insert Disc 2 · 6 Aralık 2026 · Hikâye: Claude + Enes · asset, set, müzik, sfx: Codex · ses (narrator), UI, build, render: Claude

**Final ≤ 40 sn** (hedef ≈37), 9:16, 24 fps, ≈68 İngilizce kelime, **tek plan, kesme yok.** Ton: kuru komedi, Grik'e acıyarak gülüyoruz.

## 10 başlık adayı (§8.2)
1. **Why do enemies freeze when you pause?** ← KAZANAN (herkes yaptı, "hep merak etmiştim", seri kapağına oturuyor)
2. What do enemies do while you're paused?
3. **Why does the world stop when you open your inventory?** ← YEDEK ("this is so me")
4. What happens if you pause for 40 minutes?
5. Why do enemies never attack in the pause menu?
6. Who moves while the game is paused?
7. Why do enemies wait for you to unpause?
8. Why do enemies hold still when you check the map?
9. What if you never unpause?
10. Why do monsters hate the pause button?

## Oyun kuralı ve cevap
**Kural (herkes bilir):** pause'a basınca düşmanlar olduğu yerde donar, sen menüde istediğin kadar oyalanırsın.
**Cevap (lore):** donmuyorlar, **kendilerini tutuyorlar**. Pause = tanrıların (oyuncunun) baktığı an; o sırada kıpırdayan canavar **silinir**.
Kuralın istisnası: **sinek canavar değil**, pause onu bağlamaz. Oyuncu ne kadar oyalanırsa canavar o kadar acı çeker.

**Zincir:** pause → Grik havada zıplarken kalmış, kolları titriyor → arkadaki iskelet burnunu kaşır, DELETED → sinek serbestçe uçuyor (istisna)
→ oyuncu iksir sıralar, ayar okur, parlaklıkla oynar, atıştırmalık almaya gider → PAUSED 38:12, GRIP %1 → sinek Grik'in burnuna konar → A/B kartı.
**Ekilen detay:** kare 1'de Grik'in burnunun etrafında dolanan **sinek** → 31 sn'de burnuna konar (Part 2'nin tetiği: hapşırık).

## Kural testi satırları (§7)
| | |
|---|---|
| **FRAME 1** | Şövalye kılıcı yukarıda donmuş, Grik ondan 1 m yukarıda sopayla zıplarken havada kalmış, ekranın ortasında **PAUSE** menüsü. **Garip detay:** Grik'in gözleri sağa sola sineği takip ediyor, alnında ter damlası (donmuş bir şey terlemez). |
| **STATE CHANGE (≤5)** | 3.0: Grik'in kolları titremeye başlar, ter damlası düşer, **GRIP** barı belirip erimeye başlar. Sessizde okunur: "donmuş" sandığımız şey zorlanıyor. |
| **NEXT QUESTION (~8–11)** | İskelet burnunu kaşır → **DELETED** damgası + piksel piksel dağılma. Grik'in gözleri dehşetle büyür. İzleyici: "Grik ne kadar dayanacak?" |
| **PAYOFF** | 10.5 sinek istisnası · 13–27 oyuncu alışkanlıkları (her biri Grik'e yeni bir işkence) · 27 sayaç 38:12'ye atlar · 31 sinek burnuna konar · 33.5 A/B kartı. |

## Kapak ve ekran yazıları (Claude, 2D overlay)
- **Kapak** (0.0–2.8, ortada, 3 satır): `WHY DO ENEMIES / FREEZE WHEN / YOU PAUSE?` (seri kalıbı, §8.4)
- **PAUSE menüsü** (0.0–13, ortada, yarı saydam): `PAUSED` · `RESUME` · `INVENTORY` · `SETTINGS` · `QUIT`. İmleç 13.0'te INVENTORY'ye, 18.5'ta SETTINGS'e iner.
- **PAUSED sayacı** (sağ üst, 0.0'dan): `PAUSED 00:00:00` ileri sayar (ekranda gerçek zaman); 13–27 arası hızlanır (×60), 27.0'da **38:12**'ye atlar.
- **GRIP barı** (Grik'in kafasının üstünde, 3.0'ten): %100 → 13'te %70 → 27'de %8 → 31'de **%1** kırmızı, yanıp söner.
- **Etiketler (şakalar):** `DELETED` kırmızı damga (9.0) · `FLY: NOT AN ENEMY` (10.5, sineğe ok) · `SORTING POTIONS: 14 MIN` (14.5) · `BRIGHTNESS ▮▮▮▮▮▮▮▮▮▮` (20.5) · `PLAYER: GETTING SNACK` (24.0).
- **Envanter / ayar panelleri** ekranın alt yarısında; Grik ve sinek üst yarıda hep görünür.
- **A/B kartı** (33.5–37.0): `A  UNPAUSE` (yeşil, ▶ ikonu) / `B  KEEP HIM PAUSED` (mor, ⏸ ikonu) · `COMMENT A OR B` · `THE MAJORITY DECIDES PART 2`.
- **Seri etiketi** (sol üst, küçük, 3.0'ten): `HOLD STILL · PART 1`.
- **Like toast** 12.0–13.5 (sağ üst; DELETED ve sinek ödülünden 1,5 sn sonra). Altyazı: tek kelime pop (%64), narrator beyaz, anahtar kelime sarı, `deleted` / `gone` kırmızı.

## Karakterler, nesneler, mekân
| Öğe | Tasarım ve işlev |
|---|---|
| **Şövalye** | Serinin şövalyesi (`quest_egg_assets.knight`, mavi pelerin, yıldızlı kalkan), kılıç yukarıda vuruş pozunda. Oyuncunun karakteri olduğu için gövde donuk; **canlı kalan:** göz kırpma, gözleri sineği izler, 24'te esner. (§ hero-never-idle istisnası: konu pause; hareket göz, ter, kamera, HUD ve sinekte.) |
| **Grik (goblin)** | ~1,1 m yeşil goblin, büyük kulaklar, iri gözler, tahta sopa; **havada zıplama pozunda** (yerden ~1 m, altında donmuş toz bulutu). Parametreler: `tremble=0..1` (kollar, bacaklar, kulaklar), `sweat=0..1`, `squint=0..1` (parlaklık), `eyes_track` (sineği izler), `nose_twitch=0..1`, `strain` (yüz kasılır, dişler sıkılı), `cheeks_puff` (nefesini tutar). Part 2 için de hazır: `sneeze`, yere düşmüş bitkin poz. `loot_restocker` / `loading_tips` goblini taban olabilir. |
| **İskelet** | Arka planda, kalkanlı, donmuş saldırı pozunda; 8.0'de bir eliyle burun deliğini kaşır (`scratch=0..1`). Silinme efekti: `delete=0..1` = gövde kare kare piksel bloklara ayrılıp yukarı uçar (glitch). |
| **Diğer donmuş canavarlar** (arka plan, şaka) | Zıplarken havada kalmış bir slime (titrer), kanat çırparken kalmış bir yarasa (kanatlar zorlanır), göz göze gelen iki goblin. Hepsi hafifçe titrer: canlı arka plan. |
| **Sinek** | Telefonda okunur boy (~0,08 m model + parlak sarı kanat hareleri), sürekli kanat çırpar, Grik'in burnu etrafında 8 çizer. `path` parametresi + `land=0..1` (31'de burnuna konar). Tek serbest hareket eden şey. |
| **Mekân** | Akşamüstü orman açıklığı, goblin kampı: sıcak kamp ateşi + meşaleler (alevler **donmuş**, pause işareti), arkada çadır, kütükler, yere saplanmış kılıçlar, ön planda çimen. Okunur ışık (QA kuralı): Grik ve sinek parlak, arka plan bir ton koyu. |

## Çekim planı (final saniyeler, ≈; kesin zamanları seslendirme belirler)
| Zaman | Kamera | Görünen eylem | Narrator (Betül) | Ekran |
|---|---|---|---|---|
| **S1 · 0.0–3.0** | Alçak açı, şövalye önde sağda, Grik ortada havada; çok yavaş push-in. | Herkes donmuş; Grik'in gözleri sineği izliyor, ter damlası. | "You hit pause. If this goblin moves now, he's deleted." (0.2) | Kapak · PAUSE · sayaç |
| **S2 · 3.0–6.0** | Push-in Grik'e (bel üstü). | **STATE CHANGE:** kollar titrer, ter damlar, yanaklar şişer; GRIP barı belirir. | "Enemies don't freeze. They hold still." (3.4) | GRIP 100 → |
| **S3 · 6.0–10.5** | Kamera Grik'in yanından arka plana kayar. | İskelet burnunu kaşır (8.0) → DELETED damgası + piksel dağılma (9.0). Slime ve yarasa daha çok titrer; Grik'in gözleri büyür. | "Move during pause… and you're gone." (6.6) | 9.0 DELETED |
| **S4 · 10.5–13.0** | Sineği takip ederek Grik'in yüzüne geri döner. | Sinek Grik'in burnunun etrafında 8 çizer, kulağına konar, uçar. Grik şaşı bakar. | "Except the fly. The fly isn't a monster." (10.6) | FLY: NOT AN ENEMY · 12.0 LIKE |
| **S5 · 13.0–18.5** | Biraz geri çekilir (Grik üstte, panel altta). | Envanter açılır: iksirler tek tek kaydırılıp sıralanır (her tıkta Grik irkilir). Sayaç hızlanır. | "So Grik holds his jump… while you sort your potions…" (13.4) | SORTING POTIONS: 14 MIN |
| **S6 · 18.5–23.5** | Sabit, hafif kayma. | Ayarlar paneli; metin satırları kayar. Parlaklık çubuğu sonuna kadar: sahne bembeyaz olur, Grik gözlerini kısar, terler; sonra karartılır. | "…read every setting…" (18.8) | BRIGHTNESS |
| **S7 · 23.5–27.0** | Yavaş geri çekilme, ekran hafif kararır (ekran koruyucu). | Menü kaybolur; şövalye esner. Grik'in titremesi en üst düzeyde, bir kulağı sarkar. | "…and go get a snack." (23.8) | PLAYER: GETTING SNACK |
| **S8 · 27.0–33.5** | Grik'in yüzüne yavaş push-in (en yakın kadraj). | 27.0 sayaç **38:12**'ye atlar (whoosh), GRIP %8. Kollar artık sallanıyor. 31.0 sinek burnuna konar; burun seğirir, gözler kocaman, yanaklar şişer. GRIP %1 yanıp söner. | "Thirty-eight minutes. His arms are gone." (27.4) · "And the fly just landed." (30.6) | 38:12 · GRIP 1 % |
| **S9 · 33.5–37.0** | Kamera duruyor; sadece burun seğirmesi ve sinek kanatları hareketli. | Kart yukarıdan kayarak gelir; arkada Grik hapşırmak üzere. | "Unpause, and he falls. Keep him paused… and, well." (33.7) | A/B kartı |

**Döngü:** son kare = A/B kartı + donmuş Grik; 0.0'a kesmede sahne aynı (PAUSE menüsü, Grik havada), sinek yine burnun etrafında: temiz loop.
**Sabit yorum:** `A or B? The majority decides Part 2 👇` (TR kanalda: `A mı B mi? Part 2'yi çoğunluk seçecek 👇`)
**Part 2:** 48 saatlik oy sonucuna göre yazılır (A: hapşırık + düşüş + kolay zafer; B: oyuncu pause'da kalır, Grik'in başına gelenler). Kit'ler Part 2'de tekrar kullanılabilir olmalı.

## Sayım
| Zaman | PAUSED sayacı | GRIP | Silinen | Sinek |
|---|---|---|---|---|
| 0.0 | 00:00:00 | gizli | — | burnun etrafında |
| 3.0 | 00:00:03 | 100 % | — | dolanıyor |
| 9.0 | 00:00:09 | 92 % | iskelet | dolanıyor |
| 13.0 | 00:00:13 → hızlanır | 70 % | iskelet | kulağında / uçuyor |
| 27.0 | **00:38:12** | 8 % | iskelet | dolanıyor |
| 31.0 | 00:38:16 | **1 %** | iskelet | **burnunda** |
| 37.0 | 00:38:22 | 1 % | iskelet | burnunda |

## Mantık kontrolü
- Herkes donuk ama Grik terliyor ve titriyor → "donmuyorlar, tutuyorlar" (S2) görsel kanıt, sonra cümle.
- İskelet kıpırdadı → silindi: kuralın bedeli 9 sn'de gösterildi.
- Sinek canavar değil → serbest; bu yüzden tek tehdit o.
- Oyuncu alışkanlıkları gerçek: envanter sıralamak, ayar okumak, atıştırmalığa gitmek (izleyici kendini görür).
- Son seçim oyuncunun elinde (pause tuşu sende): kart bu yüzden mantıklı.

## Ses (Claude miks; müzik + sfx Codex)
**Narrator = Betül klonu** (`tools/tts/pf.py`, village_respawn/lf ayarları), sakin, belgesel tonunda, hafif acıyan. Replikler arası ≥0,5 sn.
Müzik: pause menüsü asansör müziği (sakin, yumuşak synth/bossa, döngü) 0–27; 27'deki zaman atlamasında aynı müzik **yavaşlayıp bozulur**
(tape-slow), 31'de sinek konunca kesilir → sadece vızıltı + titreme gıcırtısı; 33.5 kartla kısa "seçim" motifi, 0.0'a temiz bağlanır.
SFX: pause "blip", menü imleç tıkları, envanter kaydırma/tık, parlaklık çubuğu, ayar sayfası çevirme, sinek vızıltısı (loop, kameraya göre
panlı), DELETED glitch + piksel dağılma, titreme gıcırtısı (deri/eklem), ter damlası "tıp", zaman atlaması "whoosh", ekran dışı cips çıtırtısı,
şövalye esneme (kelimesiz), burun seğirmesi "squeak", Grik'in tutulmuş nefesi (kelimesiz), kart "pop".

## Kontrol
- [x] "Why do...?" başlık; kapak 3 satır ≤16 karakter; 1. söylenen cümle = "sen" + risk (§8 + diğer üreticiler).
- [x] Kare 1: Grik büyük + havada + garip detay (ter, sineği izleyen gözler); kapak dışında PAUSE menüsü ve sayaç.
- [x] STATE CHANGE 3.0 (≤5); 9.0 bedel; 10.5 istisna; her 3–5 sn yeni bir işkence; 27 zaman atlaması; 31 ekilen detayın ödülü.
- [x] Sadece narrator, karakterler konuşmuyor (§8.7); Betül klonu.
- [x] ≤40 sn (≈37), ≈68 kelime; tek plan, kesme yok; kamera hep kayıyor; arka plan canavarları titriyor.
- [x] Like 12.0 (ödülden 1,5 sn sonra). Son: A/B kartı (bilinçli test), narrator soru sormuyor.
- [x] Oyuncu alışkanlığı konusu (§8.3): ANALYTICS'te işaretlenecek.
