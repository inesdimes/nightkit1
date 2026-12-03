# Why do villagers let you loot their houses?  ("Help Yourself")

> **TASLAK (3 Ara gece):** konu kesin, hikâye 4 Ara sabahı Enes ile birlikte yeniden yazılacak.

Insert Disc 2 · 3 Aralık 2026 · Hikâye: Claude (Enes seçti: pitch #3) · asset, set, müzik: Codex · build/render: Claude

**Final ≈35 sn** (1,2× master), 9:16, 24 fps, ≈70 İngilizce kelime. Sesler: **anlatıcı = Betül** (klon), **şövalye = Enes** (klon),
**köylü kadın = Betül** (daha yaşlı, tatlı, yavaş bir take; Betül'ün kendi kaydı olursa daha iyi), **yaşlı adam = Enes klonu pitch-down**.
Ton: tatlı köy komedisi, hafif ürkütücü alt ton (gülümsemeler biraz fazla geniş). Tek kamera, kesme yok; köy değişimi yağmur bulutu silmesi ile.

## Oyun kuralı ve zincir

**Kural (herkesin bildiği RPG kuralı):** Lanetli eşya atılamaz. Ama çalınabilir. Bu köydeki her eşya lanetli; köylüler kurtulmak için
kahramanın evlerini talan etmesini bekler. Twist: bütün köylüler bir zamanlar kahramandı.

**Zincir:** şövalye evi talan ediyor, köylü gülümseyip "Help yourself!" diyor → aldığı her eşyada mor parıltı, her biri görünür bir lanet
(yağmur bulutu, hıçkırık, onu gagalayan tavuk) ve LUCK düşüyor → pencereden: köylüler kucak dolusu eşyayla sıraya girmiş → anlatıcı: lanetli
eşya atılamaz ama çalınabilir → şövalye fark etmeden talana devam → yaşlı adam bir de lanetli bebek veriyor → şövalye bebeği yola atmaya çalışıyor:
`CANNOT DROP CURSED ITEM` → tek çıkış: biri onu talan etmeli → sonraki köyde şövalye masada önlüklü oturuyor, kapı açılıyor, yeni kahraman
→ "Help yourself!" → döngü. İlk karedeki köylü kadının başının üstünde de minik yağmur bulutu ve masanın altında tavuk var (ekilen detay):
o da eski bir kahraman.

## Kapak ve ekran yazıları (Claude 2D overlay)

- **Soru** (0.0–3.5, ortada, 3 satır):
  ~~~text
  WHY DO VILLAGERS
  LET YOU LOOT
  THEIR HOUSES?
  ~~~
- **LUCK barı** (sol üst, 4.5'ten itibaren): `LUCK 10` → 4.5 `9` → 16.5 `6` → 18.5 `3` → 24.5 `0` (kırmızı, titreşir). Her düşüşte eşya pop'u
  (`+1 CURSED RING` vb.) şövalyenin yanında 0,8 sn.
- **Atılamaz** (27.0): ortada kırmızı `CANNOT DROP CURSED ITEM` (Quest Egg'deki `CANNOT DROP QUEST ITEM` tarzı, seri şakası).
- Altyazı: tek kelime pop; renk: şövalye sarı, anlatıcı beyaz, köylüler açık mavi.

## Karakterler, nesneler, mekânlar

| Öğe | Tasarım ve işlev |
|---|---|
| **Şövalye** | Serinin 1,84 m şövalyesi. Açgözlü, neşeli, hiçbir şeyi fark etmeyen tipik kahraman. Lanetler üstünde birikir ve hepsi görünür kalır. Sonda üstüne önlük (zırhın üstüne, komik). |
| **Köylü kadın** | `hd.human` yaşlıca kadın, örgü örüyor, fazla geniş gülümseme. Başının üstünde minik yağmur bulutu, masanın altında tavuk (ekilen detay; ilk karede küçük ama görünür). |
| **Yaşlı adam** | `hd.human`, pencereden bebeği uzatır. |
| **Köylüler (sokak)** | 5–7 `hd.human` (çocuk dahil): kucaklarında mor parıldayan eşyalar, el arabası, biri listeden işaretliyor, sessizce çak yapıyorlar. Sonda konfetiyle uğurlarlar. |
| **Yeni kahraman** | Kırmızı kumaşlı şövalye varyantı veya `hd.human` maceracı; sadece son 2 sn, kapıyı tekmeleyip içeri dalar. |
| **Lanetli eşyalar** | Hepsi mor parıltılı (`fx` küçük mor kıvılcım, sürekli): **yüzük** (testi kırılınca çıkar, el için abartılı ≥0,15 m parlama) → **yağmur bulutu** (başın 0,5 m üstünde, yağmur + ara sıra minik şimşek); **muska** (çekmeceden) → **hıçkırık** (her hıçkırıkta 10 cm zıplama + "hic"); **peynir tekerleği** (≥0,3 m) → **tavuk** (topuklarını gagalar, takip eder); **porselen bebek** (~0,3 m, kafası `turn=0..1` ile döner) → LUCK 0. |
| **Kulübe içi** | Sıcak, renkli: şömine (ateş), raflarda testiler, çekmeceli dolap, masa, sağda kapı, arka duvarda köy sokağına bakan pencere. Her eşyada hafif mor parıltı. İkinci köy için aynı kulübenin renk varyantı. |
| **Köy sokağı** | `village_respawn` / `village_edge` setinin yeniden kullanımı; bayraklar, duman, kuşlar, yürüyen köylüler. |

## Çekim planı (final saniyeler, ≈)

| Zaman | Kamera | Görünen eylem + arka plan | Replik | Ekran |
|---|---|---|---|---|
| **S1 · 0.0–3.5 Talan** | Kulübe içi, masanın yanından alçak açı; kapı sağda. Şövalye %55, köylü kadın sol önde derinlikte. | 0.0'da kapı tekmeyle açılmış, sallanıyor; şövalye rafa atılıyor, bir testiyi kapmış. Kadın örgüsünden başını kaldırıp kocaman gülümsüyor. Şömine yanıyor, her eşyada mor kıvılcım. Kadının başında minik bulut, masanın altında tavuk. | ANLATICI: "Why do villagers let you loot their houses?" | Soru |
| **S2 · 3.5–8.0 İlk eşya** | Şövalyeye yavaş push-in. | Testiyi yere çalar, içinden yüzük fırlar, havada kapar. **STATE CHANGE 4.5:** `+1 CURSED RING`, LUCK 10→9. Kadın el sallar. Şövalye yüzüğü takar, 7.3'te başının üstünde minik yağmur bulutu belirir, fark etmez. | KÖYLÜ KADIN: "Help yourself, dear!" · ŞÖVALYE: "Free stuff! Best village ever!" | 4.5 LUCK |
| **S3 · 8.0–12.5 Pencere** | Kamera şövalyenin yanından pencereye süzülür (kesintisiz). | Şövalye yukarı bakıp omuz silker, çekmecelere yönelir. Pencerenin dışında: kucakları mor parıltılı eşyalarla dolu köylüler sıraya girmiş, sırıtıyor; çocuk el arabası itiyor, biri listeden işaretliyor. | ŞÖVALYE: "Huh. Raining indoors." · ANLATICI: "Everything in this village is cursed. And cursed items can't be thrown away." | — |
| **S4 · 12.5–15.5 Ama** | Pencereden içeri geri süzülür. | Dışarıda köylüler sessizce çak yapar. İçeride kadın gülümseyerek masadaki eşyaları usulca şövalyeye doğru iter. | ANLATICI: "But they can be stolen." | — |
| **S5 · 15.5–22.0 Birikme** | Şövalyeyi odada takip eden kayan kamera. | Çekmece → muska (16.5, LUCK 6): hıçkırık başlar, her "hic"te zıplar. Peynir tekerleği (18.5, LUCK 3): tavuk belirir, topuklarını gagalar. Kollarında eşya yığını, hıçkırarak sevinçle döner. 21.3'te bulutun şimşeği miğferine çarpar, tüyleri diken diken. | ŞÖVALYE: "Mine. Mine. Also mine!" · "*hic*" · "I feel... lucky!" | 16.5 · 18.5 LUCK |
| **S6 · 22.0–26.0 Bebek** | Kapı/pencere önünde orta plan, bebeğe push-in. | Çıkarken pencereden yaşlı adam porselen bebeği uzatır. Şövalye sevinçle alır, kucaklar. 24.5'te bebeğin kafası yavaşça lense döner (LUCK 0, kırmızı). | YAŞLI ADAM: "You missed one!" · ŞÖVALYE: "Aww, thank you!" | 24.5 LUCK 0 |
| **S7 · 26.0–29.5 Atılamaz** | Kapıdan sokağa süzülen kamera, şövalye önde, köy derinlikte. | Bütün köy konfetiyle el sallıyor. Şövalye bebeği yola koyar → `CANNOT DROP CURSED ITEM`, bebek zıplayıp kucağına geri gelir. **Sözsüz an 27.6–29.0:** şövalye bebeğe bakar, bebek ona bakar; yağmur yağar, tavuk gagalar, hıçkırık. | ŞÖVALYE: "...Oh no." (29.0) | 27.0 CANNOT DROP |
| **S8 · 29.5–35.0 Döngü** | Kamera yağmur bulutunun içinden geçer (bulut silmesi) → ikinci köy kulübesi, **S1 ile birebir aynı kadraj**. | Şövalye şimdi masada, zırhın üstünde önlük, başında bulut, masanın altında tavuk, rafta bebek, masada eşyalar; örgü örüyor. 33.0'te kapı tekmeyle açılır, yeni kahraman rafa atılır. Şövalye kocaman gülümser. Kesme → 0.0. | ANLATICI: "So he did what every villager here once did." · ŞÖVALYE: "Help yourself!" | — |

**Like anı:** 21.6–23.1 (şimşek miğfere çarpıp tüyleri diken diken olduktan hemen sonra, ≈%62), sağ üst.
**Döngü:** son kare: önlüklü şövalye masada gülümsüyor, yeni kahraman rafa atılıyor; ilk kare: aynı kadraj, köylü kadın gülümsüyor, bizim
şövalye rafa atılıyor. Ayna döngü (Quest Egg gibi): "kadın da bir zamanlar kahramandı" ekilen detayla okunur.
**Sabit yorum:** `Loot it or leave it? 👇`

## Sayım

| Zaman | Eşya | LUCK | Görünen lanet |
|---|---|---|---|
| 0.0 | — | (gizli, 10) | — |
| 4.5 | yüzük | 9 | yağmur bulutu (7.3) |
| 16.5 | muska | 6 | hıçkırık |
| 18.5 | peynir | 3 | tavuk |
| 24.5 | bebek | 0 | kafası dönüyor |
| 33.0 | hepsi masada / rafta | 0 | bulut + tavuk + bebek hâlâ onda (yeni kahraman henüz almadı) |
| döngü 0.0 | köylü kadının eşyaları | — | kadının bulutu + tavuğu |

## Mantık kontrolü
- S1–S2: köylü talana izin veriyor, ilk eşya lanetli (görünür bulut).
- S3–S4: sebep söyleniyor: lanetli eşya atılamaz, çalınabilir; köylüler bu yüzden sıraya girmiş.
- S5–S6: lanetler birikiyor, köylüler daha da veriyor.
- S7: şövalye de atamıyor (kural ona da işliyor).
- S8: tek çıkış talan edilmek → o da köylü oluyor; ilk karedeki kadın da öyle (bulut + tavuk).

## Kontrol
- [x] "Why do...?" başlık; ilk replik soru; kapak = soru (3 satır).
- [x] İlk kare: şövalye büyük, talan ortasında, aydınlık; STATE CHANGE 4.5 (yüzük + LUCK düşüşü); kare 1'de kapak dışında oyun yazısı yok.
- [x] İkinci talan örneği 15.5'ten sonra (12 sn kuralı). Açıklama 8.0'den sonra, ilk görünür lanetten (görsel ödül) sonra.
- [x] Kanca her 5–7 sn: bulut 7.3, pencere 8.0, muska 16.5, şimşek 21.3, bebek kafası 24.5, CANNOT DROP 27.0, köy değişimi 29.5.
- [x] Ters köşe: köylüler iyi kalpli sanılıyor. Ekilen detay: kadının bulutu + tavuğu. Sözsüz an 27.6–29.0.
- [x] Herkes hep hareketli (kadın örüyor, köylüler kıpırdıyor, tavuk, ateş, yağmur, konfeti); kamera hep kayıyor.
- [x] Like anı 21.6 (≈%62). ≈35 sn, ≈70 kelime.
- [x] Sayım döngüde tutuyor; sonda soru yok; sabit yorum A/B.
- [x] 9:16: kadın ile şövalye derinlikte (kadın sol önde, şövalye arkada raflarda); pencere sahnesinde köylüler derinlikte sıralı.
