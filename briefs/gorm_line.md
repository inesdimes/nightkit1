# Why do enemies give up chasing you?  ("Not Past the Line")

> **ONAYLANDI (4 Ara öğleden sonra, Enes).** Enes'in eklemeleri: (1) Gorm çizgide donunca "So close!" der, arkasını dönüp yürür.
> (2) Sözsüz anda şövalyenin sırıtışı söner, ağzı açık kalır, kılıcını yere düşürür, sonra kalkanını da düşürür.
> Claude'un kural boşluğu doldurmaları (Enes'e raporlandı): kılıç + kalkan döngüye dönsün diye Mama onları şövalyenin arkasından
> fırlatır; Gorm döngüden önce kayanın önündeki "doğma" yerine döner (düşmanlar spawn noktasına döner); çorba kâsesini el geri alır;
> Mama döngüden önce mağara evine geri girer (kare 1'de görünmesin).

Insert Disc 2 · 4 Aralık 2026 · Hikâye: Claude + Enes (6'lı kural testinin 1.'si, CODEX_RULES §7) · asset, set, müzik, sfx: Codex · build/render: Claude

**Final ≈35 sn** (1,2× master), 9:16, 24 fps, ≈70 İngilizce kelime. **Tek plan, kesme yok.** Sesler: **şövalye = Enes** (klon K),
**Gorm = Enes** (klon B, pes), **Mama = Betül** (klon, "warm" kaydı, biraz pes + yavaş). Ton: sıcak çayır komedisi; Mama'nın girişi bir an korkutucu.

## Oyun kuralı ve cevap

**Kural (herkes bilir):** düşman seni bir yere kadar kovalar, sonra vazgeçip yerine döner ve canı dolar.
**Cevap (lore):** her düşmanın bölgesinin sınırına annesi bir çizgi çekmiştir. Çizginin ötesi kahramanların dünyasıdır:
"Past the line, heroes come back. With friends." Çizgide durmak korkaklık değil, annenin kuralı. Geri dönünce canının dolması da
annesinin işi (çorba, burun öpücüğü).

**Zincir:** kovalamaca → şövalye çizgiyi atlar → Gorm çizgide donar, "So close!", geri döner → şövalye bunun büyü olduğunu sanar (ters köşe) →
şövalye kışkırtır, Gorm saldırıp çizgide burun buruna durur → "Says who?" → Mama'nın gölgesi, şövalye kılıcını ve kalkanını düşürür → Mama
oğlunu öper (can dolar), kuralı söyler, şövalyenin partisi uzakta görünür → ama şövalye çizginin bu tarafına uzanılabilecek kadar yakın:
Mama onu kendi tarafına fırlatır → kovalamaca baştan başlar (döngü).
**Ekilen detay:** kayanın arkasından çorba uzatan **altın bilezikli yeşil el** (8.5) → 16.5'ta Mama'nın bileğinde aynı bilezik.

## Kural testi satırları (§7)

| | |
|---|---|
| **FRAME 1** | Bitkin şövalye (HP 1) kameraya doğru koşuyor, arkasında sopası havada dev ogre Gorm. **Garip detay:** ön planda çimenin üstüne boyanmış, kenarına papatya dikilmiş bembeyaz çizgi. |
| **STATE CHANGE (4.1)** | Şövalye çizgiyi atlar; Gorm'un ayağı tam çizgide iner, tek ayak üstünde sallanıp donar, sopa kaska 10 cm kala durur. Yüzü: hayal kırıklığı. Sessizde okunur. |
| **NEXT QUESTION (~8–11)** | Gorm geri yürür, kayanın arkasından bir el ona çorba verir; şövalye çizginin üstündeki havayı kılıçla dürter: büyü mü? İzleyicinin sorusu: onu ne durduruyor, o el kimin? |
| **PAYOFF (16.3–25)** | Mama'nın gölgesi → şövalye silahlarını düşürür → Mama: "Gormy! What did I say about the line?" + "Past the line, heroes come back. With friends." (partinin el sallaması). |

## Kapak ve ekran yazıları (Claude, 2D overlay)

- **Soru** (0.0–3.0, ortada, 3 satır): `WHY DO ENEMIES / GIVE UP / CHASING YOU?`
- **Şövalye HP** (sol üst, 0.0'dan): `HP 1` kırmızı, yanıp söner. (Kare 1'de kapak dışındaki TEK oyun yazısı.)
- **Gorm'un düşman barı** (başının üstünde, 13.9–22.0): 13.9'da görünür, bonk ile `100 → 95`, 20.6'da öpücükle `→ 100` (yeşil parıltı), 22.0'da söner.
- **Like toast** 24.3–25.8 (sağ üst, 1,5 sn).
- Altyazı: tek kelime pop (%64 yükseklik); şövalye sarı, Gorm turuncu, Mama açık pembe.

## Karakterler, nesneler, mekân

| Öğe | Tasarım ve işlev |
|---|---|
| **Şövalye** | Serinin 1,84 m şövalyesi (`quest_egg_assets.knight`), kılıç sağ elde, yıldızlı mavi kalkan sol kolda. HP 1: nefes nefese, kambur, sendeleyen koşu. Arsız, kendini beğenmiş; sözsüz anda ağzı açık kalır. |
| **Gorm** | Genç ogre ~2,4 m (`bridge_troll` trolünden türetilebilir: geniş omuz, göbek, iri eller, küçük sivri kulaklar, alt dişler). Yeşil-zeytin ten, yamalı kahverengi tunik, ip kemer. İri, ahşap, çivili **sopa** (≥1,3 m, sağ elde). Yüz ifadeleri: hırslı, dudak büzme ("So close!"), çorbada mutlu, dişlerini sıkma, annesinin önünde küçülme, sırıtma. |
| **Mama** | Dişi ogre ~4,6 m (Gorm'un iki katı): aynı yeşil ten, topuz saç + saçında **kocaman bir papatya**, çiçekli elbise + **önlük**, sol bileğinde **kalın altın bilezik** (≥0,25 m, uzaktan parlar). Ağır, sakin, sevecen ama korkutucu. Öpmek için eğilir; tek elle şövalyeyi yakasından kaldırır. |
| **Parti** (uzakta) | Şövalyenin arkadaşları: büyücü (mor şapka), okçu (yeşil pelerin), rahip (beyaz cüppe), `hd.human`. Sadece 22–26 arası, çayırın kenarında, ~25 m uzakta el sallıyorlar. Ön planda tanınmaları gerekmez, renkleri okunsun. |
| **Çizgi** | Çayırı boydan boya kesen, ~0,25 m eninde **bembeyaz** boyalı çizgi; kenarı boyunca küçük papatyalar (Mama'nın bahçe kenarı gibi). Kare 1'de telefonda okunmalı. |
| **Çorba kâsesi** | Ahşap kâse ~0,35 m (Gorm'un elinde), buharı tüter. |
| **Mekân** | Güneşli öğleden sonra çayırı. Gorm'un tarafında (-Z): çizgiden ~8 m geride **büyük kaya**, hemen arkasında yamaca oyulmuş **mağara ev** (yuvarlak ahşap kapı çerçevesi, pencere, bacadan duman, çamaşır ipinde dev çoraplar, bahçe). Kayanın önünde çimeni aşınmış bir toprak yer: Gorm'un "doğma" yeri. Şövalyenin tarafında (+Z) açık çayır, uzakta orman kenarı ve parti. Hareket: rüzgârda çimen ve çiçekler, kelebekler, kuşlar, bacadan duman, çamaşırlar, Gorm'un ayaklarında toz. Güneş Gorm'un tarafında alçakta (Mama'nın gölgesi şövalyenin üstüne düşsün). |

## Çekim planı (final saniyeler, ≈; kesin zamanları seslendirme belirler)

Koordinat: çizgi Z=0 boyunca X ekseninde; Gorm'un tarafı -Z, şövalyenin tarafı +Z. Tek kamera; her yer değiştirmesi kayarak.

| Zaman | Kamera | Görünen eylem + arka plan | Replik | Ekran |
|---|---|---|---|---|
| **S1 · 0.0–4.1 Kovalamaca** | Şövalyenin tarafında, çizginin 3 m önünde, alçak (0,6 m), tele (hfov ~18°), hafifçe geri kayar. Şövalye ~%45–50 (kameraya yaklaştıkça büyür), Gorm hemen arkasında derinlikte, aynı boyda. Çizgi kadrajın altında. | Şövalye bitkin koşuyor, kalkan sallanıyor, dönüp arkasına bakıyor. Gorm sopasını kaldırmış, her adımda toz. Arkada kaya + mağara ev, duman, çamaşırlar. 3.6'da şövalye çizginin üstünden balıklama atlar, kameranın önüne yuvarlanır. | ŞÖVALYE: "Why do enemies give up chasing you?!" (0.1) · ŞÖVALYE: "This guy chased me across the whole map!" (2.6) | Soru · HP 1 |
| **S2 · 4.1–8.0 Donma** | Kamera yükselip yana kayar: şövalye ön planda (sırtı 3/4), Gorm çizgide. | **STATE CHANGE 4.1:** Gorm'un ayağı çizgide iner, tek ayakta sallanır, kollar çark, sopa kaska 10 cm kala durur. 4.6 dudak büzer: "So close!", sopayı indirir, arkasını dönüp omuzları düşük kayaya doğru yürür. Şövalye yerde doğrulur, şaşkın. | GORM: "So close!" (4.6) · ŞÖVALYE: "Wait... you were winning!" (5.8) · GORM (dönmeden): "I can't. Not past the line." (7.2) | — |
| **S3 · 8.0–11.8 El ve büyü** | Kamera çizgi hizasına alçalır, yan profil: şövalye yakın, Gorm derinlikte kayanın önünde. | 8.5 kayanın arkasından **altın bilezikli kocaman yeşil el** çıkar, Gorm'a dumanı tüten kâseyi verir; Gorm höpürdetir. Şövalye çizginin önüne çömelir, kılıcın ucuyla çizginin üstündeki havayı dürter: hiçbir şey yok (ters köşe: büyü değil). | ŞÖVALYE: "A curse? Some kind of magic?" (9.2) · GORM (höpürdeterek): "Worse." (10.9) | — |
| **S4 · 11.8–16.2 Kışkırtma** | Yan profil, çizgi kadrajın ortasından dikey geçer; çarpışmada küçük sarsıntı. | 11.8 şövalye sırıtır, kendi tarafında popo sallayıp dil çıkarır ("nyah"). 12.8 Gorm kâseyi kayaya bırakır (el onu hemen geri alır), son hızla koşar. 13.8 çizgide kayarak fren yapar, toz bulutu: burun buruna (araları ~0,4 m). 13.9 şövalye kalkanla burnuna **BONK**: bar `100 → 95`. Gorm dişlerini sıkar. | GORM (dişlerinin arasından): "Not. Past. The line." (14.3) · ŞÖVALYE (sırıtarak): "Says who?" (15.5) | 13.9 bar |
| **S5 · 16.2–17.9 Sözsüz an** | Kamera Gorm'un omzunun yanından şövalyenin YÜZÜNE (önden) döner, sonra yükselerek arkayı açar. | Dev bir gölge çimenin üstünden kayıp şövalyenin üstüne düşer; yer gümler (iki ağır adım), kuşlar havalanır. Şövalye başını kaldırır: **sırıtışı söner, ağzı açık kalır**, 16.9 **kılıcı elinden kayıp düşer** (çınlama), 17.3 **kalkanı da düşer** (tok gümleme). Gorm küçülür, omuzlarını büzer. Kamera yükselir: kayanın arkasından **Mama** doğrulur; 16.5'ta bileğindeki altın bilezik parlar (ödenen detay). | — | — |
| **S6 · 17.9–21.4 Mama** | Kamera Gorm'un arkasından yarım daire: Mama ile Gorm derinlikte (Mama arkada, kadrajın üstünü doldurur), şövalye kenarda küçük. | Mama ellerini beline koyar, eğilir. Gorm ayak ucuyla toprağı eşeler, kollarını arkasında birleştirir. 20.6 Mama oğlunun şişmiş burnunu öper: parıltı, bar `95 → 100`. | MAMA: "Gormy! What did I say about the line?" (18.0) · GORM (minicik): "Stay inside it, Mama." (19.8) | 20.6 bar |
| **S7 · 21.4–25.9 Kural** | Kamera Mama'nın omzunun üstünden şövalyenin tarafına bakar: şövalye ön planda, uzakta çayırın kenarı. | Mama şövalyeye bakıp sakin, ağır konuşur. 22.5 şövalye omzunun üstünden bakar: çayırın kenarında partisi (büyücü, okçu, rahip) el sallıyor. Şövalye de zayıfça el sallar. Gorm annesinin eteğinin arkasından bakar. | MAMA: "Past the line, heroes come back. With friends." (21.5) | 24.3–25.8 LIKE |
| **S8 · 25.9–31.8 Fırlatma** | Kamera yan; fırlatmada şövalyeyi takip eden hızlı yatay kayma (hikâyenin kendi silmesi), kayanın önünde durur. | 26.0 Mama çizginin üstünden uzanır (kural Gorm için), şövalyeyi yakasından kaldırır; ayakları havada sallanır. 28.0 Gorm sırıtır, sopayı kaldırır, sevinçle kayanın önündeki doğma yerine koşar, boğa gibi ayağıyla toprağı eşeler. 29.0 Mama şövalyeyi çuval gibi omzunun üstünden fırlatır; 30.4 şövalye Gorm'un 2,5 m önüne yuvarlanarak düşer. 30.7 Mama kılıcı, 31.0 kalkanı ayağıyla onun arkasından fırlatır: yanına tak tak düşerler. Mama arkasını dönüp mağara evine yürür. | MAMA: "But this one... is on our side." (26.2) · GORM: "Thanks, Mama!" (28.0) | — |
| **S9 · 31.8–35.0 Döngü** | Kamera çizginin üstünden geri, kare 1'in konumuna (alçak, tele, şövalyenin tarafı) kayar. | Şövalye kılıcını ve kalkanını kapar, arkasında sopasını kaldırmış Gorm'u görür. 32.0 "Oh no." Koşmaya başlar, Gorm peşinde. Mama mağaranın kapısından içeri girer (kapı kapanır). 35.0 kare 1 ile birebir aynı: şövalye çizgiden ~4,5 m uzakta kameraya koşuyor, Gorm arkasında. Kesme → 0.0. | ŞÖVALYE: "Oh no." (32.0) | — |

**Like anı:** 24.3–25.8 (parti el salladıktan hemen sonra, ≈%70), sağ üst. Twist repliği ya da son 2 sn ile çakışmaz.
**Döngü:** son kare = kare 1: aynı kamera, şövalye ile Gorm aynı yerde ve aynı koşu fazında, Mama içeride (kapı kapalı), kâse elde değil,
kılıç ve kalkan şövalyede. Mama her seferinde onu geri fırlattığı için kovalamaca bitmez.
**Sabit yorum:** `Gorm or Mama? 👇`

## Sayım

| Zaman | Şövalye HP | Gorm barı | Kılıç / kalkan | Çorba kâsesi | Mama |
|---|---|---|---|---|---|
| 0.0 | 1 | (gizli, 100) | elde / kolda | mağarada | görünmez |
| 8.5 | 1 | — | elde | Gorm'da | sadece eli |
| 12.8 | 1 | — | elde | el geri aldı | sadece eli |
| 13.9 | 1 | 95 | elde | — | görünmez |
| 16.9 / 17.3 | 1 | 95 | yerde (çizginin şövalye tarafında) | — | ortaya çıkar |
| 20.6 | 1 | 100 | yerde | — | çizgide |
| 30.7 / 31.0 | 1 | (gizli) | şövalyenin yanına fırlatıldı | — | eve yürüyor |
| 31.5 | 1 | (gizli) | elde / kolda | — | eve giriyor |
| döngü 35.0 = 0.0 | 1 | (gizli, 100) | elde / kolda | mağarada | görünmez |

## Mantık kontrolü
- S1–S2: düşman kovalamayı bırakıyor (çizgide duruyor, geri dönüyor) = başlıktaki kural.
- S3: geri dönünce canı doluyor (çorba) = kuralın ikinci yarısı; büyü olmadığı gösteriliyor.
- S4: ikinci gösterim 12+ sn'de: kışkırtmaya rağmen geçmiyor.
- S5–S7: sebep: annenin kuralı; ötesi kahramanların dünyası (parti). Öpücük can dolumunu açıklıyor.
- S8–S9: kural Gorm için; şövalye Gorm'un tarafına geçince kovalamaca yeniden başlıyor ve kare 1 oluyor.

## Ses (Claude miks; müzik + sfx Codex)
Kovalamaca müziği (ağır davul + tuba, 0–4.1) → **çizgide plak durması** + "So close" sonrası mızmız tuba (4.1–8) → merak pizzikatosu
(8–11.8) → kışkırtma: hızlı komik vurmalı (11.8–13.8) → bonk → kısa gerilim (14–16.2) → **sessizlik 16.2–17.9** (iki dev adım, çınlama,
gümleme) → Mama teması: sıcak, ağır, tatlı ama dev (17.9–25.9) → fırlatma: yükselen "whoosh" + komik vuruş → kovalamaca müziği geri gelir
ve 0.0'a temiz döner. SFX: ağır ayak sesleri, toz, kayma, bonk, kılıç çınlaması, kalkan gümlemesi, höpürdetme, öpücük "mwah", parıltı,
yaka tutma, whoosh, yere düşme, tak-tak, mağara kapısı.

## Kontrol (§5)
- [x] "Why do...?" başlık; ilk replik soru; kapak = soru (3 satır).
- [x] Kare 1: şövalye + Gorm büyük, hareketli, gün ışığı; garip detay (çizgi) ön planda; kapak dışında tek oyun yazısı (HP 1); açılışta ikinci vuruş = dalış + donma 4.1.
- [x] Riskler 3 sn içinde (HP 1, sopa havada); kanca her 5–7 sn: 4.1 donma, 8.5 el, 13.8 burun buruna, 16.2 gölge, 22.5 parti, 29.0 fırlatma, 32.0 döngü.
- [x] Ters köşe: büyü sanılır, anne çıkar. Ekilen detay: bilezik. Sözsüz an 16.2–17.9. BUT/THEREFORE zinciri.
- [x] STATE CHANGE 4.1; ikinci gösterim 13.8; açıklama 21.5'ta, görsel ödülden (Mama) sonra.
- [x] Herkes sürekli hareketli; çayır, duman, çamaşır, kelebek; kamera hep kayıyor.
- [x] Like 24.3 (≈%70). ≈35 sn, ≈70 kelime (aksiyon ağırlıklı, bütçenin altında).
- [x] Sayım döngüde tutuyor. Sonda soru yok. Sabit yorum A/B.
- [x] 9:16: kovalamaca derinlikte; burun buruna sahne yan profilde (aralık 0,4 m); Mama ve Gorm derinlikte; parti uzakta derinlikte.
- [x] §7: FRAME 1 / STATE CHANGE / NEXT QUESTION / PAYOFF yazıldı; tek plan, kesme yok.
