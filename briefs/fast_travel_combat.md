# Why do fights block fast travel?

Insert Disc 2 · Fast Travel · 3 Aralık 2026 · Codex hikâye ve tasarım brief’i

**Final 34,0 sn**, 9:16, 24 fps, 81 İngilizce kelime. Varsayılan 1,2× hızda ana kurgu 40,8 sn. Aşağıdaki bütün zamanlar final videoya ait. Ton gerilimle açılır, iki karakterin uzlaşmasıyla sıcak bir komediye döner.

## Kapak ve ilk replik

İlk ses 0.00'da başlar. Şövalye kapaktaki soruyu aynen söyler. Kapak ilk 1,8 sn üst güvenli bölgede, şövalyenin yüzünün ve portalın üstünden taşmadan durur.

~~~text
WHY DO FIGHTS
BLOCK FAST
TRAVEL?
~~~

## Hikâye ve oyun kuralı

Şövalye çöken köprüden kaçarken köye açılan portala yetişmek üzeredir. Köprü trolü arkasından koşup sopasıyla önünü kesince ikisi de portalın yerdeki çemberinde kalır, portal çatışmayı algılayıp kapanır. Geriye giden son taş da düşer. Şövalye kalkanını kaldırınca troll kalkanı es geçip şövalyenin kemerindeki madalyona uzanır. Şövalye onu trolün gişesinden almıştır, madalyonu trollün oğlu yapmıştır. Şövalye madalyonu iade eder. Troll sopasını indirince portal yeniden açılır ve ikisini birden köye taşır. Köyde şövalye sendeleyince troll bu kez kalkanının kenarından tutup onu düşmekten kurtarır.

**Oyun kuralı.** Portal aynı çemberdeki herkesi birlikte taşır. Çemberde çatışma başladığında geçişi kapatır, çatışma bittiğinde yeniden açılır. Açılıştaki kovalamaca henüz bir saldırıya dönüşmediği için portal açıktır. Trollün ilk savuruşu çatışmayı başlatır. Madalyon iadesinden sonra sopasını indirmesi çatışmayı bitirir. İki karakterin aynı varış çemberinde belirmesi kuralın amacını gösterir.

**İlk üç saniyedeki risk.** Şövalye koşarken bastığı taşların arkası gözünün önünde boşluğa dökülür. Troll son sağlam bölüme yetişmektedir. Aydınlık portal şövalyenin hemen önündeki çıkıştır.

## Karakterler, nesneler ve mekân

| Öğe | Tasarım ve sahnedeki işlev |
|---|---|
| Şövalye | Serinin 1,84 m şövalyesi. Mavi kumaş, açık çelik, sağ el boş, sol kolda kalkan. İlk karede önden üç çeyrek, kadrajın yaklaşık %60'ı yüksekliğinde. Gözleri önce portala, sonra trollün açık eline gider. |
| Köprü trolü | Mevcut köprü trolü, boy hedefi yaklaşık 2,5 m. Toprak tonlu gövde, açık renk bez omuzluk. Sağ elindeki sopa ve boş sol avuç siluette ayrılır. Madalyonu görünce göz yönü değişir. |
| Madalyon | Yaklaşık 0,26 m dış çap, soluk altın, koyu kenar, el çizimi bir çizme motifi ve belirgin üçgen çentik. Açılışta şövalyenin sağ kemerinde sallanır. İade sırasında aynı yüz kameraya dönük kalır. |
| Köprü ve portal | Gündüz, taş kemerli bir köprü ve nehir. Kıyıya dönüş veren taş bölüm çemberin gerisinde kopar. Portal çatlak bölümün ilerisinde sağlam, çıkıntılı bir taş sahanlıkta. Açık hâli turkuaz halka, kapalı hâli taş kemerin içindeki boşluk ve zeminde kızıl çember. Giriş çemberi iki karakteri yan yana sıkıştırmadan içine alacak kadar geniş, yaklaşık 3,2 m çapında. |
| Köy meydanı | Aynı boy ve halka biçiminde bir varış kemeri, açık gün ışığı, çeşme ve kumaş bayraklar. Kemerin ağzında yaklaşık bir adımlık boş saha bırakılır. Şövalye ve troll derinlikte okunur. |

**Yeniden kullanım.** Şövalye, kalkan, taş köprü ve kıyı için `examples/quest_egg_assets.py`. Troll için `examples/bridge_troll.py`. Köy için `examples/village_respawn.py` içindeki set. Yeni tasarım gereksinimleri madalyon, portal kemeri, yere oturan çember ve köprünün ayrılabilen taş parçası. Kemer geçiş düzlemi, çember sınırı, madalyon tutuş noktası ve düşen köprü parçasının kenarı sahneleme için ayrı tanımlanır.

## Çekim planı

| Final zamanı | Kamera ve okunabilirlik | Görünen eylem ve arka plan hareketi | Ses / oyun yazısı |
|---|---|---|---|
| **S1 · 0.00–4.25** | Orta plan, göz hizasının biraz altında, önden üç çeyrek. Şövalyeyle paralel geri kayış. Şövalye %60, troll bir gerideki derinlik düzleminde %32–38. Turkuaz kapı açıklığı şövalyenin çaprazında. | İlk karede şövalye sağ ayağını öne atmış koşuyor, troll arkada ağır adımlarla yaklaşıyor. Madalyon kemerde bir kez ışığı yakalar. 1.10'da arkadaki bir döşeme taşı aşağı kopar. Nehir akıyor, rüzgâr bayrağı ve tozu sürüklüyor. 3.85'te önce şövalye, ardından troll çemberin içine basıyor. | 00–01. İlk 1,8 sn sadece kapak. |
| **S2 · 4.25–7.35** | Yan orta yakın plana kes. Şövalye %62 ve portal açıklığı aynı kadrajda, troll arka derinlikten %48. Hafif yaklaşma. | **STATE CHANGE: 4.25 s.** Trollün sopası şövalyenin yanındaki taşa vurur. Turkuaz portal içe kıvrılıp söner, zemin çemberi kızıla döner. Şövalye ayaklarını sürterek frenler, troll vuruşun ardından bir adım daha yaklaşır. Taş tozu yan tarafa akar. | 02. `IN COMBAT`, kapı söndükten sonra. |
| **S3 · 7.35–10.60** | Şövalyenin yanından geriye doğru eğilen kamera, kısa düşüş açısının ardından yüzüne yükselir. Şövalye %55, troll arkadan yan profil %52. | Dönüşte kullanılabilecek son taş 8.30'da kopar. Şövalye geri adımını havada kesip çemberin ortasına döner. Troll sağ elinde sopayı kaldırırken bakışını kemerdeki parıltıya kaydırır. Açılan boşluktan nehir ve savrulan çakıllar görünür. | 03. |
| **S4 · 10.60–13.20** | Kalkan seviyesinde orta yakın plan, küçük yan kayış. Şövalye %60, trollün yüzü ve açık eli kadrajın farklı derinliklerinde. | Şövalye kalkanı yukarı çeker ve başını eğer. Troll sağ bileğini durdurur, sol avcunu kalkanın yanından madalyona doğru uzatır. Şövalyenin gözleri sopadan avuca iner. Rüzgâr trollün omuzluğunu ve köprü tozunu oynatır. | 04. |
| **S5 · 13.20–16.50** | Göğüs hizasında çapraz yakın plan. Şövalyenin yüzünden madalyona doğru hafif yaklaşma, trollün bakışı ikinci derinlikte görünür. | Şövalye sağ eliyle madalyonu kemerinden çözüp kaldırır. Çizme motifi görünür. Troll bir adımını geri alır, sol avcunu açar ve sopayı omuz çizgisinden aşağıya indirmeye başlar. Arkada toz seyrelirken kızıl çember akmaya devam eder. | 05–06. |
| **S6 · 16.50–18.00** | Eller arasında göz hizasına yakın yakın plan. Kamera hafifçe yana kayar ve aradaki mesafeyi açar. | **Sözsüz 1,5 sn.** Şövalye çentikli madalyonu kalkanın önünden uzatır. Troll avcunu ona doğru çevirir. Gözleri madalyona inerken sahanlığın üzerindeki bayrak arkada dalgalanır. Madalyon henüz şövalyenin elindedir. | Diyalog yok. Nehir ve kumaş sesi sahneyi taşır. |
| **S7 · 18.00–21.15** | Orta yan iki plan, hafif yay hareketi. Şövalye önde yaklaşık %63, troll arkada %55. Elden ele geçiş siluetin dışında. | 19.20'de troll madalyonu sol eline alır. Şövalye sağ elini geri çekip çemberin merkezine kayar. Troll sağ eliyle sopasının ucunu 20.35'te sahanlığa koyar. Kızıl halka söner, 20.85'te turkuaz ışık geri gelir. Işık tozu ve iki karakterin zırh kenarını aydınlatır. | 07–08. `IN COMBAT` burada kaybolur. |
| **S8 · 21.15–24.40** | Portal ekseninde kısmi yandan orta çekim. İki karakteri yan yana dizmeden ardışık göster. Sonra aynı eksende çeşmeye kes. | Şövalye portala doğru iki hızlı adım atar. Troll madalyonu sol eliyle göğüs hizasında tutup sopasını sağ eliyle kaldırarak peşine basar. Turkuaz çember ikisini aynı geçişte sarar. 24.20'de köy meydanında ikisi de aynı varış çemberine çıkar. Su serpintisi ışıkla birlikte görünür. | 08'in sonu ve 09'un girişi. |
| **S9 · 24.40–27.75** | Köyde orta plan, yüzler derinlikte. Hafif geri kayışla portal ve çeşmenin suyu görünür. | Şövalye sarsılıp dengesini arar. Troll bir adımda dengelenir, madalyona bakar ve gözünü ona çevirir. Arkada bayrak ile çeşme akışı hareketlidir. **LIKE MOMENT: 26.25 s.** Birlikte geçtikleri görüldükten ve replik bittikten sonra bildirim 1,5 sn sağ üstte, yüzlerden ve portal açıklığından uzakta. | 09. `ACHIEVEMENT UNLOCKED` / `LIKE = +1 XP`, 26.25–27.75. |
| **S10 · 27.75–34.00** | Kalkan hizasında orta yakın, yumuşak yayla açılıştaki önden üç çeyrek açıya dön. Son karede şövalye yine %60, troll arkada, portal aynı çaprazda. | Şövalyenin topuğu ıslak taşta kayar. 29.05'te troll, madalyon askısı sol bileğinde dururken, aynı elin parmaklarıyla kalkanın dış kenarını yakalayıp onu doğrultur. Şövalye gülümser ve ileri bir adım atar. Troll repliğini söylerken sopasını sağ omzuna alır. Çeşme ve bayrak hareket eder. Son karede şövalyenin sağ ayağı açılıştaki basışın hemen öncesindedir. | 10–11. 11 biter bitmez ilk kareye kes. |

## İngilizce replikler

| No | Final zamanı | Konuşan | İngilizce |
|---|---|---|---|
| 00 | 0.00–2.55 | Şövalye / anlatıcı | Why do fights block fast travel? |
| 01 | 2.62–4.14 | Şövalye / anlatıcı | Home in one jump. |
| 02 | 4.64–7.08 | Şövalye / anlatıcı | The gate saw both of us. |
| 03 | 7.50–10.25 | Şövalye / anlatıcı | That was the last stone back to shore. |
| 04 | 10.68–13.05 | Şövalye / anlatıcı | I raised my shield. He reached around it. |
| 05 | 13.28–15.20 | Şövalye / anlatıcı | I took it from his toll post. |
| 06 | 15.30–16.42 | Troll | My son made that. |
| 07 | 18.06–20.40 | Şövalye | Take it. We can still make it. |
| 08 | 20.76–23.05 | Şövalye / anlatıcı | He lowered his club. The gate opened. |
| 09 | 24.05–26.05 | Şövalye / anlatıcı | It had room for both of us. |
| 10 | 27.75–30.75 | Şövalye / anlatıcı | For once, he caught me before I hit the ground. |
| 11 | 31.25–33.92 | Troll | Next time, just ask for a ride. |

İki karakterin sesi Enes. Şövalyenin anlatımı koşu anında başlar. Trollün iki cümlesi kısa ve doğrudan.

## Nesne ve durum sürekliliği

| Final zamanı | Madalyon (1) | Sopa (1) | Geçiş |
|---|---|---|---|
| 0.00 | Şövalyenin sağ kemerinde | Trollün sağ elinde | Açık, köprüde |
| 4.25 | Şövalyede | Sağ elle taş zemine vurur | Kapalı, `IN COMBAT` |
| 14.00–19.19 | Şövalyenin sağ elinde | Trollün sağ elinde, inmeye başlar | Kapalı |
| 19.20 | Aynı nesne trollün sol avcuna geçer | Trollün sağ elinde | Kapalı, saldırı duruşu çözülüyor |
| 20.35–20.85 | Trollün sol elinde | Troll sopasını sağ elle yere dayar | 20.85'te yeniden açık |
| 24.20 | Troll ile köy meydanına varır | Troll ile köy meydanına varır | İki yolcu, tek geçiş |
| 28.40–34.00 | Askı trollün sol bileğinde, madalyon kalkanın dışında | Sağ elde, finalde omuzda | Köyde açık |
| Döngü kesmesi | Açılışa dönüldüğünde yeniden şövalyenin kemerinde | Açılıştaki koşu pozunda | Açılıştaki turkuaz portal |

Sol koldaki kalkan hikâye boyunca şövalyede. İki karakter de köprüden çıkar. Şövalyenin kılıca ihtiyacı olan bir aksiyon yok. 13.20–19.20 arası madalyon askısı bilekle çakışmadan, tek parça olarak el değiştirir.

## Kural kontrolü

- **S1** Portal açık, çemberde başlamış bir saldırı henüz yok.
- **S2** Sopa vuruşu portalın içindeki çatışmayı tetikliyor, açıklık kapanıyor.
- **S3** Portal kapalı ve geri dönüş taşı düşüyor.
- **S4** Trollün eli madalyona yöneliyor, şövalye hâlâ savunmada.
- **S5** Madalyonun önemi anlaşılırken ikisi çemberin içinde kalıyor.
- **S6** İlk uzlaşma hamlesi görünür, portal kapalı.
- **S7** Madalyon iade edilip sopa yere inince geçişe yeniden izin veriliyor.
- **S8** Aynı çemberdeki iki karakter aynı geçişte taşınıyor.
- **S9** İkisi de köyde, varış çemberi ve iki karakter aynı görüntüde.
- **S10** Troll yardım ediyor, köyde çatışma işareti yok.

## Akış, döngü ve sabit yorum

- İlk sonuç 4.25. Sonraki merak noktaları 8.30'da dönüş yolunun kopması, 13.20–15.30'da madalyonun hikâyesi, 20.85'te portalın yeniden açılması, 24.20'de iki yolcunun görünmesi ve 29.05'te trolün şövalyeyi tutması.
- Başta kemerde sallanan madalyon kimin ne istediğini açıklıyor. Seyirci sopanın şövalyeye ineceğini beklerken trolün açık avcu kalkanın etrafından madalyona uzanıyor.
- **Döngü** Son karede ve ilk karede şövalye aynı üç çeyrek açı, boy ve koşu ekseninde. Sağa çapraz düşen portal ışığı ile kalkan yüksekliği eşleşir. Köyde başlayan sağ ayak adımı köprüdeki ilk adımın basışına kesilir. Trollün son cümlesinden sonra görüntü ilk kareye döner.
- **Sabit yorum** `Return it or risk it?`

## Teslim öncesi brief kontrolü

- [x] Başlık, ilk replik ve üç satırlı kapak aynı soruyu kullanıyor.
- [x] İlk karede şövalye büyük ve hareketli. Portal, yaklaşan troll ve çöken taşlar ilk üç saniyede okunuyor.
- [x] İlk görünür sonuç 4.25. Kuralın açıklaması bu olayın ardından. İkinci geçiş denemesi çember yeniden açılınca başlıyor.
- [x] Her çekimde iki karakter için hareket veya tepki, arka plan hareketi ve kamera hareketi yazıldı.
- [x] Sahne zinciri portalın kapanışı, kopan geri dönüş yolu, iade, açılış ve ortak varış üzerinden ilerliyor.
- [x] Madalyon önceden görülüyor. Kalkanın çevresindeki açık avuç sürprizi ve 1,5 sn sözsüz an planlandı.
- [x] 34,0 sn final, 81 kelime. 1,5 sn beğeni bildirimi finalin yaklaşık %77'sinde ve ortak varış repliğinin ardından.
- [x] Kalkan, sopa, madalyon ve iki yolcunun sürekliliği planlandı.
- [x] Dikey kompozisyonda derinlik, bakış ve tutuş yönleri belirtilmiş.
- [x] Son replikten ilk kareye eşleşme var. Yorum sorusu sabit yorumda.
