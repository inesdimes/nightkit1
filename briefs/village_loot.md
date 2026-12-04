# Why do villagers let you loot their houses?  ("Help Yourself")

> **ONAYLANDI v2 (4 Ara sabah, Enes: "böyle bi deneyelim").** v2 değişiklikleri: (1) Enes: eşyası alınan köylü önce hasta, kahraman
> topladıkça iyileşir; kahraman AYNI ORANDA güçten düşer (`STR` sayacı, `+1 CURSED` ↔ `CURED!` aynı anda). (2) Enes: köylüler sıraya
> girmez (şüphe çeker); her evin kapısı açık, kahraman dalar. Yaşlı adam + pencere sahnesi çıktı. (3) Lanet gözle el değiştirir
> (bulut süzülüp geçer, tavuk peşine takılır). (4) Twist: iyileşen köylüler eski kahraman teçhizatıyla maceraya çıkar; kadın
> "Your turn, dear."; şövalye AYNI kulübede, kadının sandalyesinde (ikinci kulübe yok, ayna döngü). (5) Anlatım tek replik.

Insert Disc 2 · 4 Aralık 2026 · Hikâye: Claude + Enes (pitch #3) · asset, set, müzik: Codex · build/render: Claude

**Final ≈37 sn** (1,2× master), 9:16, 24 fps, ≈55 İngilizce kelime. Sesler: **anlatıcı = Betül** (klon, nötr), **yaşlı kadın = Betül**
(klon, "elder woman" kaydı; önce hasta/zayıf, sonda sıcak ve dinç), **şövalye = Enes** (klon; gittikçe bitkin). Hıçkırık, hapşırık,
çocuk kahkahası = SFX. Ton: tatlı köy komedisi, hafif ürkütücü alt ton (bebek). Tek kamera, kesme yok; döngüye dönüş yağmur bulutu silmesi ile.

## Oyun kuralı ve zincir

**Kural (herkesin bildiği RPG kuralı):** Lanetli eşya atılamaz. Ama çalınabilir. Bu köyde herkesin evinde bir lanetli eşya var ve
sahibini hasta ediyor. O yüzden bütün kapılar açık: kahraman dalsın, alsın, köylü kurtulsun. Twist: bütün köylüler bir zamanlar kahramandı.

**Zincir:** şövalye ilk eve dalıyor, hasta kadın "Help yourself!" → yüzüğü alınca kadının bulutu ona geçiyor, kadın iyileşiyor, şövalyenin
gücü düşüyor → sokak: bütün kapılar açık, içeride hasta köylüler → anlatıcı: lanetli eşya atılamaz ama çalınabilir → şövalye evden eve dalıyor,
her eşyada bir köylü iyileşiyor, şövalye bir lanet daha kazanıyor ve çöküyor → son ev: bebek, STR 1 → bebeği bırakmaya çalışıyor:
`CANNOT DROP CURSED ITEM` → iyileşen köylüler eski kahraman zırhlarıyla maceraya çıkıyor, kadın örgüsünü veriyor: "Your turn, dear." →
şövalye artık kadının sandalyesinde, hasta; kapı açık, yeni kahraman dalıyor → "Help yourself!" → döngü.
**Ekilen detaylar:** kadının başındaki bulut (lanetin kendisi), şöminenin üstündeki eski kılıç (S7'de kadın onu alır).

## Kapak ve ekran yazıları (Claude 2D overlay)

- **Soru** (0.0–3.5, ortada, 3 satır):
  ~~~text
  WHY DO VILLAGERS
  LET YOU LOOT
  THEIR HOUSES?
  ~~~
- **Güç sayacı** (sol üst, 4.5'ten itibaren): `STR 99` + kısa bar. 4.5 `75` · 14.5 `50` · 17.5 `25` · 22.0 `1` (kırmızı, titreşir).
- **Eşleşen pop'lar** (her el değiştirmede AYNI ANDA, 0,9 sn): şövalyenin yanında kırmızı `+1 CURSED RING` / `AMULET` / `CHEESE` / `DOLL`,
  köylünün başının üstünde yeşil `CURED!`.
- **Atılamaz** (25.0): ortada kırmızı `CANNOT DROP CURSED ITEM` (Quest Egg'deki `CANNOT DROP QUEST ITEM` tarzı, seri şakası).
- Altyazı: tek kelime pop (%64 yükseklik); renk: şövalye sarı, anlatıcı beyaz, kadın açık mavi.

## Karakterler, nesneler, mekânlar

| Öğe | Tasarım ve işlev |
|---|---|
| **Şövalye** | Serinin 1,84 m şövalyesi. Açgözlü, neşeli, hiçbir şeyi fark etmeyen tipik kahraman. Lanetler üstünde birikir ve hepsi görünür kalır. **Çöküş (STR'ye bağlı, `weak=0..1`):** sırt kamburlaşır, kılıç yerde sürüklenir, kalkan aşağı sarkar, adımlar ağırlaşır, ten solar. Sonda zırhın üstünde önlük + battaniye. Yüzü hep görünür. |
| **Yaşlı kadın** | `hd.human` yaşlı kadın, sallanan sandalyede örgü örer. **Hasta hali:** solgun yeşilimsi ten, battaniye, titreme, hapşırık, başının 0,5 m üstünde minik yağmur bulutu. **İyileşme:** renk geri gelir, battaniyeyi atar. **S7:** şalını atar, altında paslı eski kahraman zırhı; şöminenin üstündeki kılıcı alır. |
| **Hasta köylüler** | `hd.human`: (a) yatakta hıçkıran adam (muska), (b) tavuğun gagaladığı çiftçi (peynir), (c) raftaki bebeğe korkuyla bakan çocuk. Hepsi solgun, loş evlerde. İyileşince doğrulur, gerinir, güneşe çıkar. S7'de eski teçhizat: çiftçi paslı miğfer, adam yay, çocuk tahta kılıç. |
| **Yeni kahraman** | Kırmızı kumaşlı şövalye varyantı veya `hd.human` maceracı; sadece son 2,5 sn, kapıdan dalıp rafa atılır. |
| **Lanetli eşyalar** | Hepsi sürekli küçük mor kıvılcımlı (`fx`). **Yüzük** (testiden fırlar, el için abartılı ≥0,15 m parlama) → **yağmur bulutu** (başın 0,5 m üstünde, yağmur + minik şimşek `zap=0..1`; kadından şövalyeye SÜZÜLEREK geçer); **muska** → **hıçkırık** (her "hic"te 10 cm zıplama); **peynir tekerleği** (≥0,3 m) → **tavuk** (gagalama + takip; çiftçiyi bırakıp şövalyeye koşar); **porselen bebek** (~0,3 m, kafası `turn=0..1` ile döner). |
| **Kulübe içi (kadının evi)** | Sıcak ama hasta haliyle loş: şömine (ateş) + üstünde asılı eski kılıç, raflarda testiler, sallanan sandalye, masa, sağda açık kapı. İyileşince ışık ısınır. S1 ve S8 aynı kadraj (ayna döngü). |
| **Köy sokağı** | `village_respawn` sokağı + ön yüzü açık kapılı 3 ev (kapıdan içerisi görünür: yatak, çiftlik köşesi, çocuk odası). Bayraklar, duman, kuşlar. Hasta evler loş/soğuk ışık; iyileşince sıcak ışık. Uzakta köy kapısı (S7'de eski kahramanlar oraya yürür). |

## Çekim planı (final saniyeler, ≈; kesin zamanları seslendirme belirler)

| Zaman | Kamera | Görünen eylem + arka plan | Replik | Ekran |
|---|---|---|---|---|
| **S1 · 0.0–3.5 İlk ev** | Kulübe içi, masanın yanından alçak açı; açık kapı sağda. Şövalye %55, kadın sol önde derinlikte. | 0.0'da şövalye açık kapıdan dalmış, rafa atılıyor, bir testiyi kapmış. Kadın sandalyede battaniyede, solgun, hapşırıyor, titreyen ellerle örüyor, başında minik yağmur bulutu; zayıf bir gülümsemeyle bakar. Şöminenin üstünde eski kılıç. Her eşyada mor kıvılcım. | ANLATICI: "Why do villagers let you loot their houses?" | Soru |
| **S2 · 3.5–8.0 El değiştirme** | Şövalye + kadın ikilisine yavaş push-in. | Testiyi yere çalar, yüzük fırlar, kapar. **STATE CHANGE 4.5:** `+1 CURSED RING` + kadında `CURED!`, STR 99→75. 5.5–7.0 bulut kadının başından süzülüp şövalyenin başına geçer. Kadın battaniyeyi atar, yanakları renklenir. Şövalye hapşırır, fark etmez. | KADIN (zayıf): "Help yourself, dear!" · ŞÖVALYE: "Free stuff! Best village ever!" | 4.5 STR + pop'lar |
| **S3 · 8.0–12.5 Açık kapılar** | Kamera şövalyenin peşinden kapıdan sokağa süzülür, açık kapıların önünden yan kayar. | Sokakta bütün kapılar ardına kadar açık. İçeriler loş: yatakta hıçkıran adam, tavuğun gagaladığı çiftçi, raftaki bebeğe bakan çocuk. Şövalye ellerini ovuşturur, burnunu çeker. | ANLATICI: "Everything in this village is cursed. And cursed items can't be thrown away. But they can be stolen." | — |
| **S4 · 12.5–20.0 Talan turu** | Sokakta kapıdan kapıya yan takip; kapı eşiklerinden içerisi görünür. | Muska (14.5): hıçkırık şövalyeye geçer, adam yatakta doğrulup el sallar (STR 50). Peynir (17.5): tavuk çiftçiyi bırakıp şövalyenin peşine düşer, çiftçi gerinerek güneşe çıkar (STR 25). Her evden iyileşen biri çıkar; şövalye çöker: kamburlaşır, kılıç sürüklenir, hapşırık + hıçkırık. 19.0'da bulutun şimşeği miğferine çarpar, tüyleri diken diken. | ŞÖVALYE: "Mine. Mine. Also mine!" · (bitkin) "I feel... great!" | 14.5 · 17.5 STR + pop'lar |
| **S5 · 20.0–24.0 Bebek** | Çocuğun evinin kapısında orta plan, bebeğe push-in. | Şövalye bebeği raftan alır. Çocuk `CURED!`, gülerek dışarı fırlar. 22.0 bebeğin kafası yavaşça lense döner: STR 1 (kırmızı). | ŞÖVALYE: "Oh, so cute!" | 22.0 STR 1 |
| **S6 · 24.0–28.0 Atılamaz** | Sokakta şövalye önde, köy derinlikte; yavaş push-in. | Şövalye bebeği yere koyar → `CANNOT DROP CURSED ITEM`, bebek zıplayıp kucağına geri gelir. **Sözsüz an 25.8–27.2:** şövalye bebeğe bakar, bebek ona; yağmur yağar, tavuk gagalar, hıçkırık. | ŞÖVALYE: "...Oh no." (27.3) | 25.0 CANNOT DROP |
| **S7 · 28.0–33.0 Twist** | Kamera hafif yükselip şövalyenin arkasındaki sokağı açar, köylüler derinlikte ona doğru yürür. | İyileşen köylüler evlerinden eski kahraman teçhizatıyla çıkar: kadın şalını atar (paslı zırh), şöminedeki kılıç elinde; çiftçi paslı miğfer, adam yay, çocuk tahta kılıç. Ekip halinde şövalyenin yanından geçip köy kapısına yürürler. Kadın şövalyenin omzuna vurup örgüsünü eline tutuşturur. | KADIN (sıcak, dinç): "Your turn, dear." · ANLATICI: "Every villager here was a hero once." | — |
| **S8 · 33.0–37.5 Döngü** | Kamera şövalyenin başındaki yağmur bulutunun içinden geçer (bulut silmesi) → kulübe içi, **S1 ile birebir aynı kadraj**. | Şövalye kadının sallanan sandalyesinde: zırhın üstünde önlük, battaniye, solgun, titreyen ellerle örüyor; başında bulut, ayağının dibinde tavuk, rafta bebek, hıçkırık. Kapı açık. 35.5 yeni kahraman dalıp rafa atılır. Şövalye zayıf bir gülümsemeyle bakar. Kesme → 0.0. | ŞÖVALYE (zayıf): "Help yourself!" | — |

**Like anı:** 19.3–20.8 (şimşek miğfere çarpıp tüyleri diken diken olduktan hemen sonra, ≈%52), sağ üst.
**Döngü:** son kare: önlüklü şövalye sandalyede, yeni kahraman rafa atılıyor; ilk kare: aynı kadraj, sandalyede kadın, bizim şövalye
rafa atılıyor. Ayna döngü (Quest Egg gibi); "kadın da bir zamanlar kahramandı" S7'de görüldüğü için döngü okunur.
**Sabit yorum:** `Loot it or leave it? 👇`

## Sayım

| Zaman | Eşya | Şövalye STR | Kimde lanet | İyileşen |
|---|---|---|---|---|
| 0.0 | — | (gizli, 99) | kadın: bulut · adam: hıçkırık · çiftçi: tavuk · çocuk: bebek | — |
| 4.5 | yüzük | 75 | bulut → şövalye (5.5–7.0) | kadın |
| 14.5 | muska | 50 | hıçkırık → şövalye | adam |
| 17.5 | peynir | 25 | tavuk → şövalye | çiftçi |
| 22.0 | bebek | 1 | bebek → şövalye | çocuk |
| 25.0 | (bırakamaz) | 1 | hepsi şövalyede | — |
| 35.5 | — | 1 | hepsi şövalyede (yeni kahraman henüz almadı) | — |
| döngü 0.0 | — | 99 (yeni tur) | kadın: bulut (ayna) | — |

## Mantık kontrolü
- S1–S2: köylü talana izin veriyor çünkü lanet eşyayla birlikte gidiyor (bulut gözle geçiyor, kadın iyileşiyor).
- S3: sebep söyleniyor: lanetli eşya atılamaz, çalınabilir; bu yüzden kapılar açık (sıra yok, şüphe yok).
- S4–S5: her eşyada bir köylü iyileşir, şövalye aynı oranda düşer (pop'lar aynı anda).
- S6: şövalye de atamıyor (kural ona da işliyor).
- S7–S8: tek çıkış talan edilmek; köylüler eski kahramanlar → şövalye de köylü oluyor; ilk karedeki kadın da öyleydi.

## Kontrol
- [x] "Why do...?" başlık; ilk replik soru; kapak = soru (3 satır).
- [x] İlk kare: şövalye büyük, talan ortasında; STATE CHANGE 4.5 (yüzük + STR + CURED); kare 1'de kapak dışında oyun yazısı yok.
- [x] Açıklama 8.0'den sonra, ilk görünür el değiştirmeden (görsel ödül) sonra. İkinci talan 14.5'te.
- [x] Kanca her 5–7 sn: bulut geçişi 5.5, açık kapılar 8.0, muska 14.5, tavuk 17.5, şimşek 19.0, bebek kafası 22.0, CANNOT DROP 25.0, zırhlar 28.0, bulut silmesi 33.0.
- [x] Ters köşe: köylüler cömert sanılıyor, aslında lanetten kurtuluyorlar; asıl twist eski kahramanlar. Ekilen detay: bulut + şömine kılıcı. Sözsüz an 25.8–27.2.
- [x] Herkes hep hareketli (kadın örüyor, köylüler kıpırdıyor, tavuk, ateş, yağmur); kamera hep kayıyor.
- [x] Like anı 19.3 (≈%52). ≈37 sn (≤40), ≈55 kelime.
- [x] Sayım döngüde tutuyor; sonda soru yok; sabit yorum A/B.
- [x] 9:16: kadın ile şövalye derinlikte (kadın sol önde, şövalye arkada raflarda); sokakta evler derinlikte sıralı, köylüler sırada DEĞİL.
