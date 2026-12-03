# Why do games hide loot behind waterfalls?  ("Lost and Found")

Insert Disc 2 · 3 Aralık 2026 · Hikâye: Claude + Enes (Enes onayladı: "harika oldu, komik oldu") · asset, set, müzik: Codex · build/render: Claude
Önceki Waterfall v1 (sandık-somon) iptal: hikâye kopuktu. Bu sürümde tek bir neden-sonuç zinciri var.

**Final ≈40 sn** (1,2× master), 9:16, 24 fps, ≈115 İngilizce kelime. Sesler: **anlatıcı = Betül** (klon, Village Respawn tarifi), **şövalye = Enes**
(klon; "Ha ha ha!" ve maymun sesleri Enes'in kendi kaydı önerilir). Ton: absürt komedi, kendini çok seven, dramatik, sakar bir şövalye.

## Oyun kuralı ve zincir

**Kural:** Nehre düşen her şeyi akıntı şelaleye taşır ve şelalenin arkasındaki oyukta toplar. Oyunların "gizli ganimet" dediği şey, insanların
nehre düşürdükleri. Ve bu krallıkta düşürülenlerin çoğu tek bir sakar şövalyenin.

**Zincir (her adım bir öncekinden doğar):** boss'u yener, LV 99 kılıcı alır → kılıçla övünürken nehre düşürür → akıntı kılıcı şelaleye taşır →
peşinden atlar, havuza yüzüstü çakılır → akıntı kılıcı şelalenin arkasına emer → arkada herkesin düşürdükleri: SECRET AREA → yığındakilerin çoğu
kendi eşyası → kılıcıyla köprüye döner, yine düşürür → başa.

## Kapak ve ekran yazıları (Claude 2D overlay)

- **Soru:** ekranın TAM ORTASINDA kocaman, 3 satır, anlatıcı soruyu okurken (≈4.0–6.3):
  ~~~text
  WHY DO GAMES
  HIDE LOOT BEHIND
  WATERFALLS?
  ~~~
- **Eşya kartı** (≈2.3–4.0, ortada, altın çerçeve, açılış animasyonlu; sonda 37.0'de tekrar):
  ~~~text
  SWORD OF LEGENDS
  LV 99
  ATK 9999
  CRIT 100%
  +50 CHARISMA
  ~~~
- **Kayıp** (≈8.2–9.8): ekran kararır, ortada kocaman kırmızı `LEGENDARY SWORD LOST`, altında `ATK 9999 -> 12`, ağır dramatik vuruş.
- **Çakılma** (≈21.2): ekran sarsılır, kocaman kırmızı `-999` fırlar, sol üst HP barı bir anda `HP 1`'e iner (HP barı 21.0'den itibaren görünür).
- **Gizli alan** (≈25.0): ortada jingle ile `SECRET AREA FOUND`.
- Altyazı: tek kelime pop (varsayılan); konuşan rengi şövalye sarı, anlatıcı beyaz/açık mavi.

## Karakterler, nesneler, mekânlar

| Öğe | Tasarım ve işlev |
|---|---|
| **Şövalye** | Serinin 1,84 m şövalyesi, mavi kumaş, mavi-altın yıldızlı kalkan. Kendini çok seven, kılıcıyla evcil hayvanıyla konuşur gibi konuşan, dramatik, sakar. Yüzü ve gözleri hep görünür; her an bir şey yapar (poz verir, kılıcı okşar, koşar, zıplar). Açılışta elinde sıradan kılıcı var; LV 99 kılıcı alınca eskisini umursamadan omzunun üstünden arkaya fırlatır (eski kılıç nehre düşer → sonra mağaradaki yığında görünür, ufak bir şaka). |
| **Boss** | Mevcut bir boss modeli (ör. Demon King / boss_wanted). Dev, açılışta şövalyenin karşısında. Son darbeyle ışık parçalarına dağılıp kaybolur. |
| **Sword of Legends** | Abartılı efsanevi kılıç, ~1,3 m: kristal gibi parlayan bıçak, altın süslü dev kabza, mor/altın ışıma. Işık sütununun içinde dönerek süzülür; havaya kaldırılınca kör edici parlar. Suda da hafifçe parlar ki akıntıda takip edilebilsin. |
| **Tahta alıştırma kılıcı ("tutorial stick")** | Küçücük (~0,55 m), kaba yontulmuş tahta kılıç, sapında çocukça bir yıldız oyması (kalkanındaki yıldızın çocukça hali). Sözsüz anın nesnesi. |
| **Ganimet yığını** | Mağarada tavana kadar: bir sürü **serinin mavi-altın yıldızlı kalkanından**, şövalyenin **aynı miğferlerinden**, kılıçlar (az önce fırlattığı eski kılıç dahil), altın paralar, bir taç, birkaç saçma eşya (çaydanlık, tek bot, lavta). Mavi kalkanlar ve miğferler yığında ilk bakışta fark edilecek kadar çok ve önde. |
| **Yukarı nehir + kütük köprü** | Güneşli orman nehri, üstünde devrilmiş kalın bir kütük köprü. Kıyıda açıklık: boss dövüşü burada, köprünün dibinde. Nehir ~20–25 m sonra şelalenin köpüklü kenarında biter (kenarın arkası gökyüzü + aşağıdaki vadi). Kıyı boyunca atlanabilir kayalar. Canlı: akan su, köpük, sazlar, çiçekler, kelebekler, kuşlar, rüzgâr. |
| **Şelale havzası** | Mevcut Waterfall havzası (gökkuşağı, havuz, perde). Şövalyenin yüzüstü çakılacağı havuz + perdenin dibinde akıntının eşyaları emdiği girdap. |
| **Şelale arkası mağara** | Mevcut sıcak yosunlu mağara; yuvalar yerine ganimet yığınları. Altın ışık, damlalar, ışık bantları. |

## Çekim planı (final saniyeler, ≈; kesin zamanları seslendirme belirler)

| Zaman | Kamera | Görünen eylem + arka plan | Replik | Ekran yazısı |
|---|---|---|---|---|
| **S1 · 0.0–2.3 Boss** | Alçak açı, şövalye havada büyük (%55), boss karşıda dev; vuruşta hızlı push-in + sarsıntı. | 0.0'da şövalye kılıcı başının üstünde, boss'a doğru inerken. 0.4 son darbe, ışık patlaması; boss ışık parçalarına dağılır. Gökten ışık sütunu iner, içinde LV 99 kılıç döner. Arkada nehir ve kütük köprü. | ŞÖVALYE: "And STAY down!" (0.1–0.9) | — |
| **S2 · 2.3–4.0 Kılıç** | Orta yakın, alçak açı, kılıca doğru yükselen kamera. | Şövalye eski kılıcını omzunun üstünden arkaya fırlatır (nehre *plop*), LV 99 kılıcı kapıp havaya kaldırır; kılıç kör edici ışıldar, ışık hüzmeleri. | ŞÖVALYE: "Level ninety-nine. Finally. Mine." | Eşya kartı (ortada) |
| **S3 · 4.0–6.3 Soru** | Şövalye kütük köprüye çıkarken önden orta plan, yavaş geri kayış. | Kılıcı göğsüne bastırıp seviyor, kütük üstünde dengeli yürüyor. Nehir köpürerek akıyor. | ANLATICI: "Why do games hide loot behind waterfalls?" | Soru, ortada kocaman |
| **S4 · 6.3–10.6 Kayıp** | Köprüde orta plan; düşüşte suya tilt; kayıp anında ekran kararır. | "You are!" ile kılıcı göstermek için tur atar, "Ha ha ha!" diye güler. 8.1'de kılıç elinden kayıp nehre düşer (*şlap*). Şövalye donar, eller havada. | ŞÖVALYE: "Who's a shiny sword? You are! Ha ha ha!" · uzun çığlık "Noooooo!" · ANLATICI: "A level ninety-nine sword. Gone in four seconds." | 8.2 `LEGENDARY SWORD LOST` + `ATK 9999 -> 12` |
| **S5 · 10.6–15.5 Kovalamaca** | Kıyı boyunca takip eden yan kamera; dalışta su seviyesi. | Kılıç akıntıda parlayarak sürüklenir; şövalye kıyıda koşar, taştan taşa seker. 13.0'te suya dalar, parmakları sapa değer, kılıç kayar. Miğferinde bir yosun sarkarak doğrulur. | ŞÖVALYE: "Come back! I just got you!" · ANLATICI: "Rivers only flow one way. Toward the waterfall." | — |
| **S6 · 15.5–20.0 Kenar** | Şelale kenarında, şövalyenin önünden alçak açı; arkada boşluk + aşağıda vadi/gökkuşağı. | 15.6 kılıç kenardan aşağı uçar. Şövalye kenarda kollarını çırparak durur, aşağı bakar. Dönüp iki adım uzaklaşır (ters köşe), durur, geri döner. 19.2'de koşup atlar. | ŞÖVALYE: "Nope. Not for a sword." · "…It's a level ninety-nine sword, though." | — |
| **S7 · 20.0–23.0 Düşüş + çakılma** | Havada yandan takip; çakılmada havuz seviyesinde, sarsıntı. | Kollarını açmış düşer, bağırır. 21.2'de havuza yüzüstü, dümdüz çakılır (**BAM**, dev su patlaması). Bir saniye yüzüstü hareketsiz süzülür, sonra başını kaldırır. | ŞÖVALYE: düşüş boyunca bağırarak "Worth iiiiit!" (rüzgâr ıslığı + uğultu) · (çakılmadan sonra) "God damn!" | 21.2 `-999`, HP barı `HP 1` |
| **S8 · 23.0–25.0 Girdap** | Havuzdan perdeye bakan orta plan. | Kılıç suyun üstünde dönerek perdenin dibine çekilir, düşen suyun arkasında kaybolur. Şövalye topallayarak yüzüp perdeden dalar. | ANLATICI: "The current carries everything behind the falls." | — |
| **S9 · 25.0–28.8 Gizli alan** | Mağara reveal: perdeden içeri geçiş, geri çekilip yükselen kamera; yığın tavana kadar. | Altın ışıklı yığın. Şövalye kameraya dönüp kollarını açarak sevinçle zıplar. Yığına tırmanıp kılıcını kucaklar. (Maymun sevinci Enes'in isteğiyle çıkarıldı, 3 Ara.) | ŞÖVALYE: "A secret area! I'm rich!" | 25.0 `SECRET AREA FOUND` |
| **S10 · 28.8–34.4 Fark ediş** | Yığına yakın plan, şövalyenin yüzü + elindeki eşyalar; yavaş push-in. | Bir mavi-yıldızlı kalkan çeker: kendi kalkanının aynısı. Bir tane daha. Bir miğfer: kafasındakinin aynısı. Gülümsemesi söner. En son küçücük tahta kılıç çıkar. **Sözsüz an (32.8–34.0):** tahta kılıcı avucunda tutup bakar, küçük mahcup gülümseme. | ŞÖVALYE: "Wait. That's my shield. And my helmet. And… my tutorial stick?" · ANLATICI: "Most of the loot in this kingdom was his." (34.0–36.0) | — |
| **S11 · 36.0–40.0 Döngü** | İlk sahnedeki köprü kadrajı (S3–S4 ile aynı açı). | Şövalye yine kütük köprüde, kılıcı havaya kaldırır, ışıldar, eşya kartı yine açılır. Tur atar… kılıç yine elinden kayar → 8.1'deki kaymanın ilk karesine değil, videonun 0.0'ına kesilir (boss vuruşu). | ANLATICI: "Games call it a secret area. He calls it lost and found." | 37.0 eşya kartı |

**Like anı:** 28.0–29.5 ("I'm RICH!" ve maymun sevinci bittikten hemen sonra, ≈%70), sağ üst.
**Döngü:** son karede kılıç elinden kayarken kesilir; ilk karede aynı şövalye bir sonraki boss'a iniyor: "yine yeni bir kılıç kazanacak ve yine kaybedecek" okunur.
**Sabit yorum:** `Jump after it or let it go? 👇`

## Sayım

| Zaman | Elindeki kılıç | Eski kılıç | HP |
|---|---|---|---|
| 0.0 | eski kılıç | elinde | dolu |
| 2.6 | LV 99 | nehre fırlatıldı | dolu |
| 8.1 | yok (nehirde) | nehirde | dolu |
| 21.2 | yok | — | **1** |
| 27.0 | LV 99 (yığından) | yığında görünür | 1 |
| 36.0 | LV 99 | yığında | 1 → döngüde dolu |

## Kontrol

- [x] "Why do…?" sorusu ekranın ortasında kocaman ve anlatıcı tarafından soruluyor (Enes: açılış boss vuruşu, soru ≈4 sn'de).
- [x] İlk kare büyük, hareketli, aydınlık; ilk sonuç 0.4'te (boss ölüyor), asıl olay 8.1'de (kılıç kayboluyor).
- [x] Tek neden-sonuç zinciri; açıklanmamış detay yok; kuralın cevabı 23–25'te hem görünüyor hem söyleniyor.
- [x] Ters köşe (kenarda vazgeçer gibi yapıp atlıyor), planted detail (mavi kalkan, eski kılıç), sözsüz an, like anı, döngü.
- [x] ≈40 sn, ≈115 kelime (üst sınır). Uzun gelirse ilk kısaltılacaklar: "Come back! I just got you!", "A level ninety-nine sword. Gone in four seconds."

## Final değişikliği (Enes, 3 Aralık akşam): "A - tahta kılıç"

- **Açılış:** Şövalye boss'a son darbeyi **tahta alıştırma kılıcıyla** vuruyor (eski çelik kılıç yerine). LV 99'u alınca tahta kılıcı omzunun üstünden nehre fırlatıyor.
- **Mağara sonu:** "…my tutorial stick?" → sözsüz an (önce tahta kılıca, sonra LV 99'a bakar) → LV 99'u yığının tepesine geri koyar → tahta kılıcı göğsüne bastırır:
  ŞÖVALYE: **"Never letting you go again."** → ANLATICI: "Most of the loot in this kingdom was his." (kamera yığının tepesinde parlayan LV 99'a yükselir: sıradaki oyuncunun ganimeti)
- **Döngü:** kapanış köprü sahnesi ve son anlatıcı cümlesi ("Games call it a secret area...") çıkarıldı. Boss açıklığına kesme: tahta kılıçla boss'a koşar, sıçrar → aynı kamera ile 0.0'daki son darbe (kesintisiz döngü).
- Maymun sevinci çıkarıldı. Enes'in kendi kayıtları: "Noooo!", "Worth it!", "Ha ha ha", "A secret area! I'm rich!".
