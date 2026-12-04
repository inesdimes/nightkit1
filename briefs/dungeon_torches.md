# Why do dungeons always have lit torches?  ("Tibs the Lamplighter")

> **ONAYLANDI v2 (4 Ara sabah, Enes: "hikayeyi beğendim").** v2 değişiklikleri: (1) "HE... was... early" + Tibs şövalyeyi gösteriyor,
> (2) S4 kısaldı + aksilik (yüksek meşale, şövalye karanlıkta bekliyor), (3) boss = Tibs'in patronu (karanlıkta "TIBS! I can't see!",
> yanlış yöne pozda yakalanıyor, döngü emrini o veriyor), (4) Tibs'in sesi = Betül klonu.

Insert Disc 2 · 3 Aralık 2026 · Hikâye: Claude (Enes seçti: pitch #2) · asset, set, müzik: Codex · build/render: Claude

**Final ≈35 sn** (1,2× master), 9:16, 24 fps, ≈72 İngilizce kelime. Sesler: **anlatıcı = Betül** (klon, Village Respawn tarifi),
**şövalye = Enes** (klon), **Tibs (goblin) = Betül klonu** (Enes 4 Ara; çocuk kaydı + biraz pitch-up, cırtlak, nefes nefese), **boss = Enes klonu pitch-down**.
Ton: komedi, ilk 8 sn hafif gerilim (ters köşe), sonra slapstick yarış. Tek kamera (one-take), kesme yok; sadece döngüde kesme.

## Oyun kuralı ve zincir

**Kural:** Kahramanlar zindana hiç ışık getirmez. O yüzden her zindan, kahramanın hemen önünden koşup meşaleleri yakan bir goblin tutar: Tibs.
Meşale tam sen gelince yanar, çünkü Tibs bir adım öndedir.

**Zincir (her adım bir öncekinden doğar):** meşaleler tam şövalye gelince yanıyor → şövalye boss'un onu izlediğini sanıyor (duvarda boynuzlu
gölge) → köşede gerçek: gölge Tibs'in minik boynuzlu miğferi, Tibs uzun sopayla meşaleleri yakıyor → şövalye yavaş yürüdükçe sistem işliyor
(bir meşale yüksek kalınca şövalye karanlıkta bekliyor = ışık olmadan kahraman bir adım atamıyor) →
AMA "BOSS ROOM" tabelasını görüp koşmaya ve takla atmaya başlıyor → takla rüzgârı Tibs'in alevini söndürüyor, kibritler azalıyor (3→2→1) →
şövalye Tibs'i geçiyor ve boss odasına ondan önce dalıyor → oda zifiri karanlık, boss bile göremiyor ("TIBS! I can't see!") → Tibs son
kibritle dev mangalı yakıyor, boss yanlış yöne dramatik pozda yakalanıyor, şövalye arkasında → Tibs şövalyeyi gösteriyor: "HE... was... early."
→ patron boss Tibs'e yeni kibrit kutusu atıyor (3): "From the top." → döngü.

## Kapak ve ekran yazıları (Claude 2D overlay)

- **Soru** (0.0–3.4, ekranın ortası, 3 satır, anlatıcı okurken):
  ~~~text
  WHY DO DUNGEONS
  ALWAYS HAVE
  LIT TORCHES?
  ~~~
- **Kibrit sayacı**: 9.6'da Tibs'in kemerindeki kibrit kutusunun yanında küçük oyun etiketi `MATCHES 3`. Her söndürmede kırmızı yanıp
  düşer: 20.0 `2`, 22.0 `1`, 29.4 `0`; döngü öncesi 33.4 `3` (yeni kutu). Tibs kadraj dışındayken sağ üstte sabit durur.
- **Kapı tabelası** (16.0): boss kapısının üstünde boyalı kuru kafa + ok, üzerinde `BOSS ROOM` (asset üstünde yazı, overlay değil).
- Altyazı: tek kelime pop (varsayılan, %64 yükseklik); renk: şövalye sarı, anlatıcı beyaz, Tibs yeşil, boss kırmızı.

## Karakterler, nesneler, mekânlar

| Öğe | Tasarım ve işlev |
|---|---|
| **Şövalye** | Serinin 1,84 m şövalyesi (mavi kumaş, yıldızlı kalkan). Elinde ışık YOK (kuralın kendisi). Tipik oyun kahramanı: her yere koşar, durmadan takla atar. Yüzü ve gözleri hep görünür. |
| **Tibs** | `boss_waits` goblininden türeyen ~0,9 m lambacı goblin: minik **iki boynuzlu miğfer** (gölgesi duvarda dev boss boynuzu gibi düşer = ters köşenin cevabı), kemerde büyük okunur kibrit kutusu, elinde ~1,6 m ince **yakma sopası** (ucunda küçük alev; söndürülebilir: `flame=0..1`). Ter damlaları, dil dışarıda, sürekli koşar/ayak parmakları üstünde yükselir. |
| **Boss** | `boss_wanted.boss(P)` yeniden kullanım. Tibs'in **patronu**: karanlıkta o da göremiyor (gözler yanlış yöne bakınır), ışık gelince duvara dönük dramatik pozda yakalanmış, sinirli; döngü emrini o verir. |
| **Duvar meşaleleri** | Demir aplik + meşale; durumlar: söndü (soğuk), **POOF** (0,25 sn alev patlaması + kıvılcım), yanıyor (titreyen alev, duman). Her meşale kendi ışığını yakar (yanınca koridorun o kısmı aydınlanır). |
| **Koridor** | Taş zindan koridoru, ~3 m genişlik, ~14 m düz + sağa köşe + ~12 m ikinci koridor, sonunda boss kapısı. Canlı: damlayan su, yarasalar, örümcek ağı sallanması, toz, sıçan koşuşu. Okunur ışık kuralı: yanmış kısım sıcak turuncu + soğuk mavi dolgu ışık, karanlık kısım tam siyah değil koyu lacivert. |
| **Boss odası** | Geniş yuvarlak salon, ortada ~2,5 m çaplı **dev mangal** (söndü / WHOOMP / yanıyor). Karanlıkken sadece boss gözleri + kapıdan gelen ince ışık şeridi şövalyenin silüetinde. |
| **Yeni kibrit kutusu** | Boss'un attığı, Tibs'inkinin aynısı, havada dönerek okunur (≥0,25 m, abartılı). |

## Çekim planı (final saniyeler, ≈; kesin zamanları seslendirme belirler)

| Zaman | Kamera | Görünen eylem + arka plan | Replik | Ekran |
|---|---|---|---|---|
| **S1 · 0.0–3.6 Koridor** | Şövalyenin önünde geri geri kaçan kamera, göz hizası, şövalye %55, yüzü lense dönük. | 0.0'da koşuyor (tam adım ortası). **STATE CHANGE 0.5:** lensin yanındaki meşale POOF diye yanar, sonra her ~0,9 sn'de bir sonraki, hep şövalye ulaşmadan hemen önce. Önü karanlık, arkası yanmış. Her POOF'tan önce kadraj dışından minik "fsst" kibrit sesi (ekilen detay). 2.4'te karanlık duvarda minik bir gölge kayar. | ANLATICI: "Why do dungeons always have lit torches?" | Soru |
| **S2 · 3.6–8.0 Şüphe** | Yavaşlayıp köşede durunca yavaş push-in, gözlerine. | Durur, az önce yanan meşaleye döner, dumanını koklar, etrafına bakınır, kalkanını kaldırır. 5.8'de köşenin ötesindeki duvara **dev boynuzlu bir gölge** düşer ve kayar (ters köşe). Davul gümbürtüsü. Yarasalar kaçışır. | ŞÖVALYE (fısıltı): "Every torch lights up right when I get here." · "He knows I'm coming." | — |
| **S3 · 8.0–11.0 Reveal** | Kamera şövalyenin omzunun üstünden köşeyi döner (kesintisiz kayış). Tibs önde yakın (%40), şövalye arkada derinlikte. | Gölgenin sahibi: Tibs, ayak parmaklarında yükselip sopayla meşaleyi yakar (POOF), boynuzlu miğferi ışıkta; arkasına bakmadan bir sonrakine koşar, nefes nefese. Şövalye arkada ağzı açık. | ANLATICI: "He doesn't. Tibs does." | 9.6 `MATCHES 3` |
| **S4 · 11.0–16.0 Mekanizma + aksilik** | Yan takip (dolly), Tibs önde-yakın, şövalye derinlikte rahat yürüyüşte. | Tibs: yak, koş, yak, koş; arkaya bakıp başparmak kaldırır. **13.2 aksilik:** sıradaki meşale yüksek, Tibs ayak ucunda yetişemiyor, iki kez zıplıyor. Şövalye karanlığın kenarında **duruyor**, tek adım atmıyor, ayağıyla yere vuruyor, bekliyor. Tibs üçüncü zıplamada yakar (POOF), şövalye "teşekkürler" diye başını sallayıp yürümeye devam eder; Tibs alnını siler. Sıçan geçer, su damlar. | TIBS: "Light, run. Light, run." · ANLATICI (zıplamalar sırasında): "Heroes never bring a light. So every dungeon hires a goblin to run ahead." | — |
| **S5 · 16.0–19.5 AMA** | Kamera kalkıp ilerideki kapıyı gösterir, sonra şövalyenin yüzüne iner. | Koridorun sonunda kapı + `BOSS ROOM` tabelası. Şövalyenin gözleri parlar, kılıcını çeker, koşmaya başlar, ilk taklası. Tibs dönüp dehşetle kollarını sallar. | ŞÖVALYE: "Boss room! Let's goooo!" · TIBS: "No no no! Walk! WALK!" | — |
| **S6 · 19.5–25.5 Yarış** | Hızlı yan takip, ikisi derinlikte (Tibs önde, şövalye arkadan yaklaşıyor). | Şövalye takla, takla, takla. 19.8 takla rüzgârı Tibs'in alevini söndürür → Tibs titreyen ellerle yeni kibrit (2). 21.8 şövalye takla ile Tibs'in **yanından geçer**, rüzgâr alevi tekrar söndürür, Tibs topaç gibi döner (1). Önde meşaleler artık yanmıyor: şövalye karanlığa takla atıyor. | ANLATICI: "Heroes never walk either." (22.6–24.0) | 20.0 `2` · 22.0 `1` |
| **S7 · 25.5–29.0 Karanlık** | Kamera şövalyenin arkasından kapıdan içeri süzülür, sonra yanına geçip yavaş push-in. | Şövalye kapıyı itip zifiri karanlık salona dalar, durur. **Sözsüz an 25.8–27.2:** yukarıda iki kırmızı göz açılır, kalp atışı gibi gümbürtü, şövalye yutkunur, kalkanı yavaşça kalkar. 27.3: kırmızı gözler sağa sola bakınır (yanlış yöne), boss da göremiyor. | BOSS (fısıltıyla bağırarak): "Tibs? ...TIBS! I can't see!" (27.3–28.8) | — |
| **S8 · 29.0–32.5 Son kibrit** | Kapıda Tibs yakın, sonra mangal patlarken kamera yükselip boss + şövalyeyi derinlikte gösterir. | Tibs kapıya yığılır, son kibriti çakar (0), dev mangala fırlatır: **WHOOMP**, salon aydınlanır. Boss dramatik pozun ortasında yakalanmış ama **duvara dönük** (yanlış yöne poz vermiş); şövalye tam arkasında, burnunun dibinde. Boss yavaşça döner, şövalyeyi görür, sinirle Tibs'e bakar. Tibs dizleri üstünde, titreyen parmağıyla şövalyeyi gösterir. Boss ile Tibs birlikte şövalyeye döner; şövalye kılıcını mahcup indirir. | TIBS: "Last match..." · BOSS: "Tibs! My entrance!" · TIBS (şövalyeyi göstererek): "HE... was... early." | 29.4 `0` |
| **S9 · 32.5–35.0 Döngü** | Kapıya dönük orta plan, kamera hafif geri kayar. | Patron boss iç çekip Tibs'e yeni kibrit kutusu fırlatır (3), pençesiyle koridoru gösterir. Tibs yakalar, şövalyeye sopayla işaret eder. Şövalye mahcup kapıya yürür, koridora döner, eğilir ve... koşmaya başlar (YİNE yürümüyor). Kesme → 0.0 (koridorda koşan şövalye). | BOSS: "From the top." · TIBS: "And WALK!" | 33.4 `3` |

**Like anı:** 22.4–23.9 (şövalye takla ile Tibs'i geçip Tibs topaç gibi döndükten hemen sonra, ≈%66), sağ üst.
**Döngü:** son kare: şövalye koridora dönüp koşuya kalkıyor; ilk kare: aynı şövalye koridorda lense doğru koşuyor, meşaleler önünde yanıyor.
"Yine yürümedi, Tibs yine önden koşuyor" okunur.
**Sabit yorum:** `Walk or run in dungeons? 👇`

## Sayım

| Zaman | Kibrit | Tibs'in alevi | Boss odası |
|---|---|---|---|
| 0.0 | 3 (kadraj dışında) | yanıyor | karanlık |
| 19.8 | 2 | söndü → yeniden yandı | karanlık |
| 21.8 | 1 | söndü → yeniden yandı → koşarken söndü | karanlık |
| 29.4 | 0 | — | mangal yanıyor |
| 33.4 | 3 (yeni kutu) | — | yanıyor |
| döngü 0.0 | 3 | yanıyor (kadraj dışında, meşaleler POOF) | karanlık (yeni tur) |

## Mantık kontrolü (her sahnede kural geçerli)
- S1–S2: meşaleler tam şövalye gelince yanıyor (Tibs bir adım önde, görünmüyor).
- S3–S4: kuralın cevabı görünüyor: Tibs yakıyor, kahramanda ışık yok.
- S5–S6: kahraman koşunca Tibs yetişemiyor → meşaleler yanmıyor (kural bozulunca ne olduğu = kuralın kanıtı).
- S7–S8: kahraman Tibs'ten önce gelince oda karanlık; Tibs gelince yanıyor.
- S7: boss bile karanlıkta göremiyor = ışık işi tamamen Tibs'te.
- S9: patron boss Tibs'e kibrit veriyor = "zindan goblin tutuyor" kanıtı.

## Kontrol
- [x] "Why do...?" başlık; ilk replik soru; kapak = soru (3 satır).
- [x] İlk kare: şövalye büyük, koşuyor, aydınlık; 0.5'te meşale POOF (STATE CHANGE); kare 1'de kapak dışında oyun yazısı yok.
- [x] 3 sn'de gerilim (karanlık koridor, kim yakıyor?), her 5–7 sn yeni kanca (gölge 5.8, reveal 8.0, tabela 16.0, söndürme 19.8, karanlık 25.5, WHOOMP 29.3).
- [x] Ters köşe: boynuzlu gölge = boss değil Tibs. AMA/O YÜZDEN zinciri. Ekilen detay: "fsst" sesi + kayan minik gölge + `MATCHES 3`.
- [x] Sözsüz an 26.0–27.5. Açıklama ancak reveal'den (görsel ödül) sonra.
- [x] Herkes her an hareket ediyor; arka plan canlı (alev, duman, damla, yarasa, sıçan); kamera hep kayıyor.
- [x] Like anı 22.4 (≈%64), 1,5 sn. ≈35 sn, ≈72 kelime.
- [x] Sayım tablosu döngüde de tutuyor. Sonda soru yok; sabit yorum A/B.
- [x] 9:16: Tibs ile şövalye hep derinlikte (önde/arkada), yan yana değil. Tibs sopayı sağ elinde tutar.
