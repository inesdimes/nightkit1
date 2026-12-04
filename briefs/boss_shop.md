# Why do dungeons have a shop before the boss?  ("Ten Potions")

> **ONAYLANDI (4 Ara akşam, Enes: "2. hikayeyi de beğendim").** Twist değişti: tüccar boss'un annesi DEĞİL (1. video Gorm'da anne var),
> **boss'un kendisi**: kılık değiştirip iksir satıyor, yan tünelden koşup tahtına yetişiyor, kahramanı öldürüyor, kahraman checkpoint'te
> doğup yine dükkâna geliyor. Claude'un eklemeleri (pitch'e göre): montajda tüccarın iki kısa "Welcome back!" repliği (her seferinde daha
> nefes nefese); son replik soru değil ("Only one hundred gold!", §1.6); kapak sorusu "Why do dungeons have a shop before the boss?" (kural: "Why do...?" kalıbı, ≤16 karakter satır).

Insert Disc 2 · 4 Aralık 2026 · Hikâye: Claude + Enes (6'lı kural testinin 2.'si, CODEX_RULES §7) · asset, set, müzik, sfx: Codex · build/render: Claude

**Final ≈35 sn** (1,2× master), 9:16, 24 fps, ≈52 İngilizce kelime. **Tek plan, kesme yok.** Sesler: **şövalye = Enes** (klon K),
**tüccar = boss'un yapmacık ince sesi** (Enes; klon B +5 st, burundan, tatlı satıcı) ve **boss = gerçek sesi** (Enes; klon B −4 st, gürleyen).
İkisi aynı aktör: şaka bu. Enes kendi kaydederse en iyisi (tüccar sesini abartarak). Ton: hızlı zindan komedisi, iş adamı boss.

## Oyun kuralı ve cevap

**Kural (herkes bilir):** her zindanda boss kapısının tam önünde bir tüccar, bir de checkpoint olur.
**Cevap (lore):** tüccar boss'un ta kendisi. Kahraman iksir alır, içeri girer, boss onu tek vuruşta öldürür, kahraman checkpoint'te doğar,
yine iksir alır. Dükkân kapının dibinde, çünkü boss iki ölüm arasında **koşarak** tezgâha yetişmek zorunda. "Every hero dies here ten
times. That's ten potions." Bossların hazinesindeki altın da aslında senin altının (son vuruş).

**Zincir:** şövalye (HP 12) dükkâna gelir → iksir alır, HP dolar, tüccarın kuyruğu sevinçten sallanır → altınlar kurukafalı sandığa →
kapı: taht BOŞ → boss nefes nefese yan kapıdan dalar, dudağında sahte bıyık → "Nice mustache." → tek kuyruk savuruşu: YOU DIED →
boss bıyığı takıp tünelden tezgâha koşar → şövalye kristalde doğar, tüccar yamuk bıyıkla yetişir → boss kameraya fısıldar: on ölüm, on
iksir → montaj: ölüm 3…10, sandık taşar → şövalye: GOLD 0, sandıktaki kendi altını → "Only one hundred gold!" → döngü.
**Ekilen detaylar:** pelerinin altından sallanan **kırmızı dikenli kuyruk** (kare 1) → boss'un kuyruğu; **kurukafalı sandık** (5 sn) → taşan altın (31 sn).

## Kural testi satırları (§7)

| | |
|---|---|
| **FRAME 1** | HP 12 şövalye karanlık koridordan sendeleyerek fenerli, sıcak bir tezgâha geliyor; tüccar el sallıyor. **Garip detay:** pelerinin altından kırmızı, dikenli dev bir kuyruk sallanıyor (tezgâhın yanından, telefonda okunur boyda). |
| **STATE CHANGE (4.5)** | Altın tezgâha çarpar (GOLD 1000 → 900), iksir içilir: yeşil patlama, HP 12 → 100; tüccarın kuyruğu sevinçten çılgınca sallanır, raftan bir kavanoz düşürür. Sessizde okunur. |
| **NEXT QUESTION (~8–11)** | Şövalye dev kapıyı iter: taht BOŞ. Boss nerede? Yanda gümbürtü. |
| **PAYOFF** | 11–15: boss dudağında bıyıkla tahta dalar ("Nice mustache."); 15.5–17 tünel tezgâhın arkasına çıkar; 21–25 fısıltı: "Every hero dies here ten times. That's ten potions."; 31: kendi altını. |

## Kapak ve ekran yazıları (Claude, 2D overlay)

- **Soru** (0.0–3.0, ortada, 3 satır): `WHY DO DUNGEONS / HAVE A SHOP / BEFORE THE BOSS?`
- **Şövalye HP** (sol üst, 0.0'dan): `HP 12` kırmızı; 4.5'te `100` yeşil; ölünce `0`; doğunca `12`. (Kare 1'de kapak dışındaki TEK oyun yazısı.)
- **GOLD** (HP'nin altında, ilk alışverişte 4.5'te belirir): 1000 → her alışverişte −100 (sayı yuvarlanır, altın tıkırtısı).
- **YOU DIED** (14.6, kırmızı, ortada, 1 sn; montajda küçük ve hızlı). **DEATHS** sayacı (17'den itibaren sağ üst): 1 → 10.
- **Like toast** 25.0–26.5 (sağ üst). Altyazı: tek kelime pop (%64); şövalye sarı, tüccar açık mor, boss kırmızı.

## Karakterler, nesneler, mekân

| Öğe | Tasarım ve işlev |
|---|---|
| **Şövalye** | Serinin 1,84 m şövalyesi, kılıç + yıldızlı kalkan. HP 12: sendeler, kalkan sarkık; iksirden sonra dimdik ve kendinden emin. Her doğuşta yine sendeleyerek gelir; hiçbir şeyi fark etmez (son ana kadar). |
| **Boss ("Grimbold")** | ~2,7 m kırmızı iblis-lord: boynuzlar, sarı gözler, siyah zırh omuzlukları, **kalın, dikenli, uzun kırmızı kuyruk** (`tail_wag`, `tail_swipe`), pençeler. `boss_wanted.boss` tabanı kullanılabilir. Yüz ifadeleri: sinsi gülümseme (tüccar), gürleyen boss, nefes nefese, fısıldayan. |
| **Tüccar kılığı** | Aynı boss + `disguise=0..1`: kahverengi **kapüşonlu pelerin** (boynuzlar kapüşonu iki tümsek gibi kaldırır), kocaman siyah **sahte bıyık** (`mustache=0..1`, yamukluğu `mustache_tilt`), küçük gözlük; kambur durur (~2,0 m) ki tezgâhın arkasına sığsın. Kuyruk pelerinin altından HEP görünür. Pelerinden bir parça (`cloak_scrap`) boynuzuna takılı kalabilir (11–15 sn). |
| **Tezgâh** | Ahşap tezgâh ~2,2 m, üstünde çan, iksir rafları (kırmızı/yeşil şişeler, düşebilen bir kavanoz), iki fener, "SHOP" tabelası, sağlam yeşil **iksir** prop'u (≥0,2 m, içilebilir). Arkasında **kurukafalı siyah sandık** (`fill=0..1` altın seviyesi; 1'de taşar). |
| **Checkpoint kristali** | Tezgâhın yanında, yerde dönen mavi kristal (~1 m) + ışık halkası; doğuşta parlar (`spawn=0..1`). |
| **Mekân** | Taş zindan koridoru (soğuk mavi-gri) → tezgâh ve kristalin olduğu sıcak köşe → **dev boss kapısı** (çift kanat, kurukafa, `open=0..1`) → **taht odası** (kırmızı ışık, tahtta boşluk, sütunlar) → taht odasının yan kapısından **tezgâhın arkasına çıkan kısa tünel** (~6–8 m; boss iki kez buradan koşar). Canlı: meşaleler, damlalar, toz, örümcek ağları, tezgâhta dönen bir şişe ışıltısı, kristalin dönüşü. |

## Çekim planı (final saniyeler, ≈; kesin zamanları seslendirme belirler)

| Zaman | Kamera | Görünen eylem + arka plan | Replik | Ekran |
|---|---|---|---|---|
| **S1 · 0.0–4.5 Dükkân** | Tezgâhın yanında, alçak 3/4; şövalye %50, tüccar derinlikte tezgâhın arkasında; arkada dev kapı. Yavaş push-in. | Şövalye sendeleyerek gelir, kalkanı sürükler. Tüccar el sallar, çanı çalar; **kuyruk** pelerinin altından sallanır. Meşaleler, toz. | ŞÖVALYE: "Why do dungeons have a shop right before the boss?" (0.1) · TÜCCAR (ince, tatlı): "Welcome, hero! Potion? Only one hundred gold!" (2.9) | Soru · HP 12 |
| **S2 · 4.5–8.0 Alışveriş** | Tezgâha push-in; sonra şövalyeyi takip ederek kapıya döner. | **STATE CHANGE 4.5:** altın tezgâhta, GOLD 900, şövalye iksiri içer, yeşil patlama, HP 100. Kuyruk çılgınca sallanır, kavanoz düşer (şangır). 5.5 tüccar altını kurukafalı sandığa döker. Şövalye dimdik kapıya yürür. | ŞÖVALYE: "Best shop ever." (6.0) | 4.5 GOLD + HP |
| **S3 · 8.0–11.0 Boş taht** | Kamera şövalyenin omzunun üstünden kapıdan içeri süzülür. | Şövalye kapıyı iter (gıcırtı); taht odası: kırmızı ışık, **taht boş**. Arkada (izleyici görebilir, şövalye görmez) tezgâhın arkası boş, pelerin sallanıyor. Yan kapıdan gümbürtü, tıkırtı. | — | — |
| **S4 · 11.0–15.5 Bıyık** | Kamera taht ile şövalye arasında; boss büyük, şövalye ön planda. | 11.0 boss yan kapıdan fırlayıp tahta zıplar; nefes nefese, ter, boynuzunda pelerin parçası, dudağında bıyık. Şövalye gözlerini kısar. Boss bıyığı söker ("ah!"), kükrer, **kuyruğunu savurur**: şövalye uçar, HP 0, **YOU DIED** (14.6). | BOSS (soluyarak): "You dare... challenge... me?" (11.5) · ŞÖVALYE: "...Nice mustache." (13.4) | 14.6 YOU DIED |
| **S5 · 15.5–17.0 Sözsüz an** | Kamera boss'u takip eder: yan kapı, tünel, tezgâhın arkası. | Boss etrafına bakar, bıyığı geri yapıştırır (yamuk), pelerini kapar, tünelde koşar (kuyruk en son), tezgâhın arkasına kayarak girer. | — | — |
| **S6 · 17.0–21.0 Tekrar** | Tezgâh köşesi, S1'e yakın kadraj. | Kristal parlar, şövalye doğar (HP 12), sendeleyerek tezgâha gelir. Tüccar nefes nefese, bıyığı yamuk, gülümser. Şövalye yine alır: GOLD 800, HP 100, kuyruk sallanır. | TÜCCAR (soluyarak): "Welcome... back... hero! Potion?" (17.8) | DEATHS 1 · GOLD 800 |
| **S7 · 21.0–25.0 Fısıltı** | Tüccar kameraya eğilir (yakın, gözler büyük); arkada şövalye iksir içiyor. | Tüccar elini ağzına siper edip izleyiciye fısıldar. Kuyruğu arkada sallanıyor. | BOSS (gerçek sesi, fısıltı): "Every hero dies here ten times. That's ten potions." (21.2) | 25.0–26.5 LIKE |
| **S8 · 26.5–31.0 Montaj** | Tezgâh köşesinde, kapıyı ve tüneli de gören biraz geniş açı; hafif sallanarak kayar. | Tek planda hızlanan döngü: şövalye alır → kapıya girer → içeride kırmızı flaş + küçük YOU DIED → kristalde doğar → boss tünelden tezgâha kayar. DEATHS 3…9, GOLD 700…100, sandık doluyor ve taşıyor; tüccar her seferinde daha bitkin. | TÜCCAR (bitkin): "Welcome back!" (27.2) · (daha bitkin) "Welcome... back..." (29.4) | DEATHS + GOLD |
| **S9 · 31.0–33.0 Fark ediş** | Şövalyenin omzunun üstünden tezgâhın arkasına. | DEATHS 10, GOLD 0, HP 12. Şövalye tezgâhın üstünden eğilir: altın taşan sandık, en üstte onun yıldızlı kesesi. | ŞÖVALYE: "Hey! That's MY gold!" (31.2) | GOLD 0 |
| **S10 · 33.0–35.0 Döngü** | Kamera S1'in kadrajına geri kayar. | Tüccar bıyığının altından gülümser, bir iksir uzatır; kuyruk sallanır. Kesme → 0.0. | TÜCCAR (tatlı, iksiri sallayarak): "Only one hundred gold!" (33.4) | — |

**Like anı:** 25.0–26.5 (fısıltıdan hemen sonra, ≈%71), sağ üst; twist repliğinin ÜSTÜNE gelmez.
**Döngü:** son kare tezgâh kadrajı + tüccarın uzattığı iksir; ilk kare aynı kadraj, şövalye sendeleyerek geliyor. Yeni tur (Help Yourself
gibi): GOLD/DEATHS sayaçları kare 1'de görünmez, HP 12 aynı.
**Sabit yorum:** `Buy or skip? 👇`

## Sayım

| Zaman | HP | GOLD | DEATHS | Sandık | Boss nerede |
|---|---|---|---|---|---|
| 0.0 | 12 | (1000, gizli) | — | boş | tezgâhta (tüccar) |
| 4.5 | 100 | 900 | 0 | 100 (5.5) | tezgâhta |
| 11.0 | 100 | 900 | 0 | 100 | tahtta |
| 14.6 | 0 | 900 | 1 | 100 | tahtta |
| 17.0 | 12 | 900 | 1 | 100 | tezgâhta (16.8) |
| 19.5 | 100 | 800 | 1 | 200 | tezgâhta |
| 26.5–31.0 | döngü | 700 → 0 | 2 → 10 | 300 → 1000 (taşar) | gidip gelir |
| 31.0 | 12 | 0 | 10 | 1000 | tezgâhta |
| döngü 0.0 | 12 | (yeni tur) | — | — | tezgâhta |

(10 iksir = 1000 altın = 10 ölüm; fısıltıdaki "ten" ile aynı.)

## Mantık kontrolü
- S1–S2: dükkân kapının dibinde, iksir canı dolduruyor (kural).
- S3–S4: taht boş çünkü boss tezgâhtaydı; bıyık + pelerin parçası kanıt.
- S5–S6: tünel tezgâhın arkasına çıkıyor: dükkânın yeri koşu mesafesi; kahraman checkpoint'te, yani dükkânın yanında doğuyor.
- S7–S9: her kahraman 10 kez ölür = 10 iksir; boss'un hazinesi kahramanın kendi altını.
- S10: tüccar yeni turu başlatıyor.

## Ses (Claude miks; müzik + sfx Codex)
Sinsi-neşeli dükkân müziği (pizzikato + akordeon, 0–8) → kapı gıcırtısı + boş taht: gerilimli org (8–11) → boss teması: ağır, gülünç
dramatik org + davul (11–14.6) → YOU DIED çanı → **sessizlik 15.5–17** (sadece koşan ayaklar + nefes) → dükkân müziği geri (17–21) → fısıltıda
müzik çekilir (21–25) → montaj: dükkân müziği her turda biraz daha hızlı ve yüksek (26.5–31) → "That's MY gold!"da plak durması → tatlı
dükkân motifi, 0.0'a temiz döner. SFX: dükkân çanı, altın şıngırtısı, iksir içme + yeşil "fwoosh", kuyruk sallanma (hışırtı), kavanoz
kırılması, ağır kapı, boss'un tahta oturuşu, kuyruk savuruşu "WHAM", YOU DIED çanı, kristal doğma sesi, koşan pençe ayaklar, sandığa
dökülen altın, bıyık "yırtılma".

## Kontrol (§5)
- [x] "Why do...?" başlık; ilk replik soru; kapak = soru (3 satır, ≤16 karakter).
- [x] Kare 1: şövalye büyük + sendeliyor + sıcak ışık; garip detay (kuyruk); kapak dışında tek oyun yazısı (HP 12); açılışta ikinci vuruş = 4.5 alışveriş.
- [x] Risk 3 sn içinde (HP 12, dev kapı); kanca: 4.5 HP, 8 boş taht, 11 bıyıklı boss, 14.6 YOU DIED, 17 tekrar, 21 fısıltı, 26.5 montaj, 31 altın.
- [x] Ters köşe: tüccar yardımsever sanılır → boss. Ekilen detaylar: kuyruk + sandık. Sözsüz an 15.5–17.
- [x] STATE CHANGE 4.5; ikinci gösterim 17+; açıklama 21'de, görsel ödülden (bıyık + tünel) sonra.
- [x] Herkes sürekli hareketli (kuyruk hiç durmaz); meşale, toz, kristal; kamera hep kayıyor.
- [x] Like 25.0 (≈%71). ≈35 sn, ≈52 kelime.
- [x] Sayım tutuyor (10 = 10 = 1000). Sonda soru yok (son replik "Only one hundred gold!", kare 1'deki satış cümlesinin yankısı). Sabit yorum A/B.
- [x] 9:16: tezgâh + şövalye derinlikte; taht sahnesinde boss arkada, şövalye önde; montaj kapı + tezgâh + tünel tek kadrajda.
- [x] §7: FRAME 1 / STATE CHANGE / NEXT QUESTION / PAYOFF yazıldı; tek plan, kesme yok.
