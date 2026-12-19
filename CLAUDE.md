# Insert Disc 2 / nightkit - start here

Enes writes in Turkish; answer in Turkish.

## Start of every session
1. Read `CONTINUE.md` (video table, open work, next steps) and `PIPELINE.md` (production + QA). Nothing else unless needed.
2. For a new short or a revision, follow the skill `.claude/skills/nightkit-short` (stop at every STOP gate).

## Üretim altyapısı (10 Dec 2026, Enes)
1. Yeni bölüm üretirken önce `scenes/CATALOG.md` listesine bak; üst üste iki bölümde aynı renk paletini/mekanı seçme (yayından sonra "Son kullanım" sütununu güncelle).
2. Gerçek insan sesi kullanıldığında `scripts/voice_pipeline.py` hattını çalıştır (`--project <slug>`, final için `--mix --video ...`);
   her render sonrasında `scripts/qa_check.py <video> --mode short|long` kontrolünü çalıştır ve `_qa_sheet.png`'ye bak (ön-filtre, QA'nın yerine geçmez).

## Codex retired (10 Dec 2026, Enes)
Codex is no longer used. Claude does everything: story check, design, asset code, build, render, thumbnail, captions.
Stories now come from Enes (written with Gemini): run the rules filter on them as before (skill step 0a), fill gaps, report changes.
`AGENTS.md`, `WORKING.md` and `briefs/CODEX_RULES.md` stay as history; their visual storytelling + narrator rules (CODEX_RULES s.7-8) still apply.
Commit prefix stays `[claude]`.

## This PC (local, not a cloud container)
- Windows 10, NVIDIA RTX 4060 8 GB. Shell: PowerShell (Bash also available).
- Blender 5.3: `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`
  run scripts with `blender -b --factory-startup --python <script>`; settings via env vars (`$env:MODE=...`).
- ffmpeg 9.1 + ffprobe on PATH since 2 Dec 2026 (Chocolatey, `C:\ProgramData\chocolatey\bin\`). Older scripts still mux with Blender's sequencer (`mux()` in `blender/misty_pilot.py`).
- System Python has numpy + Pillow (contact sheets, checks).
- Renders and MP4s live outside the repo in `C:\Users\USER\Documents\blender-shorts\renders\<project>\` (never commit them).

## Blender work
- Scripts in `blender/`. Always: low-res preview first (50 %, few samples), show Enes, final only after his OK.
- EEVEE (4.2+): do not use a world volume - it blocks sun and sky light. Use a large volume box for haze.
- Do not pipe Blender output through `Select-Object -First N`; it kills the render.
- Claude cannot listen: report sound by measurement (RMS / peak), Enes judges it.

## VERİYE DAYALI ÜRETİM, QA VE PAKETLEME KURALLARI (INSERT DISC 2)
Ana kural seti (Enes, 8 Dec 2026). 7 Dec "Veriye dayali uretim kurallari" listesinin yerine geçer. 1-6 Enes'in metni, olduğu gibi;
7. bölüm önceki kararlardan bu listede olmayıp hâlâ geçerli olanlar (Claude, 8 Dec). 8-11 Enes'in 12 Dec eklemesi, olduğu gibi.

### 1. SÜRE VE RİTİM KİLİDİ
- Her Shorts kesinlikle **28–35 saniye** aralığında olacak (üst sınır 37 sn; 38+ sn kurgu onaylanmaz).
- 0.0 saniye doğrudan hareketli başlayacak; yürüme/bekleme boşlukları kesilecek.
- İlk konuşulan cümle **0.1 sn**'de başlayacak.
- Cümle geçişleri sıkı olacak ancak bir sonraki cümlenin ilk hecesi yutulmayacak (min **0.08 sn** temiz geçiş boşluğu).
- Shorts videolarını yapay olarak 31.0 sn'ye doldurmak için son 2 cümle arasına veya son kelimenin arkasına sessizlik ekleme;
  `06_payoff` -> `07_loop` arası max **0.40 sn**, son kelimeden video/müzik kesimine kadar tam **0.12–0.15 sn** olsun (toplam süre 28–35 sn aralığında dinamik bitsin; 12 Dec teyit, madde 10)
  (Enes, 11 Dec 2026; `sh_common.place_voice_tight`: 0.35 sn + 0.12 sn).
- Ölü bitiş sessizliği max **0.2 sn**; son cümle 0.0 sn'deki açılış sorusuna kesintisiz bağlanacak şekilde loop yazılacak (örn. "Just stop and ask yourself..." -> "Why do...").

### 2. BAŞLIK, HOOK VE GLOBAL KİTLE SİNYALİ (KRİTİK)
- Başlık her zaman evrensel bir İngilizce oyun mekaniği sorusu olacak: `"Why do [oyun klişesi]?"` veya `"What if [oyun mekaniği]?"`.
- Şifreli/iç espri başlıklar (örn. `"your turn, dear."`, `"Gormie..."`) KESİNLİKLE YASAK — oyun kelimesi eksik olduğunda YouTube videoyu global oyun havuzu yerine yerel (TR) akışa itiyor ve ilk saniye kalma oranı çöküyor.
- Her başlıkta en az bir net İngilizce oyun terimi bulunacak (`Final Boss`, `RPG`, `NPC`, `Dungeon`, `Loot`, `HP`, `Health Bar`, `Bridge Troll` vb.).
- ~~İlk konuşulan cümle başlıktaki soruyu birebir soracak~~ -> 12 Dec: ilk cümle "sıfır ısınma", ilk 4 kelimede absürtlük (madde 8). Sürprizi/ters köşeyi ilk 15 saniyede SPOIL ETMEK YASAK.
- **0:00 ekran yazısı (kanca) max 2-4 kelime / max 2 satır** (4 satırlık uzun "Why do..." bloğu yasak): dev, yüksek kontrastlı, tek bakışta okunur
  (örn. `JAIL AGAIN?!`, `LVL 1: 5 RATS`, `WALK: 2.0` / `NPC: 3.1`) (Enes, 11 Dec 2026).

### 3. TON VE GÖRSEL PAYOFF
- Öncelik: Zeki oyun mantığı komedisi, kuru meta-mizah veya karanlık/ironik ters köşe.
- Yavaş, hüzünlü duygusal dram ve oyun dışı konular Shorts hattına alınmayacak.
- Ana espri sadece anlatıcının cümlesinde kalmayacak; ses kapalıyken bile ilk bakışta okunan tek bir net görsel şaka içerecek.

### 4. GÖRSEL VE SES QA KİLİTLERİ (RENDER ÖNCESİ ZORUNLU)
- **Alt UI Güvenli Alanı:** Kapanış sorusu ve önemli 2D yazılar ekranın alt %15'lik YouTube/IG arayüz alanına girmeyecek; kapanış sorusu her zaman ekranın **üst %10–25** boşluğuna yerleşecek (19 Dec 2026, Enes: eski %18–22 tek satırlık kutu yerine 3 satırlık `sh_common.ChoiceStack`; altı kafa/prop'a binmiyorsa).
- **Yüz/Göz Temizliği:** Hiçbir 2D HUD, stat kartı veya sayaç karakterin yüzünün/gözlerinin üstüne binmeyecek (üst duvar/boşluk hizası kullanılacak).
- **Popup Çakışması YASAK:** Aynı ekranda iki 2D bildirim/kart (örn. `ACHIEVEMENT` + `PAIN RELIEF`) üst üste binmeyecek; aralarında en az **0.8 sn** ayrım olacak.
- **Kaçak Kare Kontrolü:** İlgisiz saniyede 1 kare görünüp kaybolan HUD/ikon flash'ı olmayacak.
- **Near-Plane Clipping:** Omuz üstü ve yakın çekim kameralarda karakterin miğferi/kafası/boynuzu kesilmeyecek (`clip_start` ve kamera mesafesi kontrol edilecek).
- Standart clipping, teleporting ve 9:16 kadraj QA testleri her render öncesi geçilecek.

### 5. ZORUNLU THUMBNAIL VE PAKETLEME ÇIKTISI (`captions/<proje>.md` + thumbnail)

#### A. THUMBNAIL (KAPAK GÖRSELİ) KURALLARI
- **Ters Köşeyi SPOIL ETME:** Kapak görselinde final cevabı, sürpriz karakter veya punchline yazısı KESİNLİKLE yer almaz (örn. "THE INVISIBLE WALL IS A GUY" yerine gerilim/soru anı kullanılır). Kapak merak uyandırır, cevabı vermez.
- **Okunaklı Kısa Kanca Yazısı:** Kapakta mobilde küçük boyutta bile okunan, yüksek kontrastlı 3–6 kelimelik piksel soru veya kanca bulunur (tamamen yazısız düz kare kullanılmaz).
- **IG 4:5 + YT 9:16 Güvenli Çerçeve:** Instagram profil ızgarası 9:16 kapağı ortadan 4:5 kırptığı için, kapak yazısı ve ana karakter kesinlikle dikeyin **orta %60'lık** alanında (üst ve alt %20'ye taşmadan) konumlanır.
- **Kanal Izgarası Çeşitliliği:** Üst üste iki bölümün thumbnail'ı aynı arka plan rengini, aynı mekanı veya aynı karakter pozunu kullanmaz; kanal sayfasına uzaktan bakıldığında her bölüm farklı bir hikâye gibi görünür.

#### B. PAKETLEME DOSYASI (`captions/<proje>.md`)
Her yeni bölümde şu 5 blok eksiksiz üretilir:
1. **YouTube Başlığı:** Evrensel İngilizce soru + en az bir net oyun terimi (`Final Boss`, `RPG`, `NPC`, `Health Bar`, `Loot` vb.) + max 1–2 emoji. Mobilde kesilmemesi için **max 60 karakter**.
2. **YouTube Açıklaması:** Her video için kopya şablon değil, **o bölüme özel** 1–2 kısa İngilizce oyun bağlamı cümlesi + kısa üretim imzası (`Original PS1-style 3D comedy short coded in Python.`) + 3–5 net oyun etiketi (`#gaming #rpg #retrogaming #ps1 #shorts`).
3. **YouTube Sabitlenmiş Yorum (Pinned Comment):** Genel soru ("What do you think?") yasak; izleyiciyi spesifik bir oyun adı veya kendi oyun anısını yazmaya zorlayan tek cümlelik tartışma sorusu.
4. **Instagram Reels & TikTok Caption:**
   - **1. Satır (ilk 80 karakter):** "Daha fazla"ya basmadan görünen, doğrudan arkadaşa DM göndermeyi tetikleyen cümle (`"Send this to your friend who..."` / `"Tag the gamer who..."`).
   - **2. Satır:** Kısa taraf seçtirme veya oyun anısı sorusu.
   - **Etiketler:** 4–5 hedefli İngilizce retro/RPG etiketi (`#fyp`, `#viral` gibi çöp etiketler yasak).
5. **Thumbnail Konsept Notu:** Kapakta hangi sahne karesinin/pozun kullanıldığı, üzerindeki kısa yazı ve bir önceki bölümden nasıl görsel olarak ayrıldığı tek satırda belirtilir.

### 6. YAYIN DİSİPLİNİ
- Günde **EN FAZLA 1 Shorts** yüklenecek (aynı gün 2. video yükleme yasak).
- YouTube'a atılan eski recut videolar Instagram'a tekrar atılmayacak.
- Draft (`draft_v1`) sürümler yayınlanmayacak.

### 7. EKSİK KALANLAR - önceki kararlardan, hâlâ geçerli (Claude, 8 Dec; kaynak tarihleri parantezde)
Üretim
- Motor her zaman nightkit HD figürler (`nightkit/hd.py`), brief "Blender" dese bile (23 Nov). Sadece dikey 9:16 1080x1920, 16:9 bölüm yok (2 Dec).
- Yeni bölümler `nightkit.ps1.render_textured` ile çizilir (zrender yerine; aynı temiz görüntü + malzeme dokuları `nightkit/textures.py`).
  Her asset yüzeyi `q['mat']` taşır: `hd.human` ve seri şövalye kendini etiketler, diğer asset'ler asset kodunda `textures.tag`/`tag_nearest`;
  sabit set layer 0. PS1 modu (titreme/affine/240 satır) kullanılmaz - Enes temiz görüntüyü seçti (10 Dec).
- Kare 1'de oyun klişesi tek bakışta okunur: karakter yakın, aksiyon başlamış; karanlık / boş / geniş açılış yok. Başlık 0-2 sn ekranda yazılı. 5. saniyeye kadar bir durum değişimi (25 Nov).
- Tek anlatıcı, karakterler konuşmaz; nefes/gülme/homurtu olur. Anlatıcı sesi (Enes veya Betül klonu) her brief'te birlikte seçilir (6 Dec).
  Farklı konuşanlar olursa aralarında >= 0.5 sn boşluk (Gorm v1 "acele" bulundu, 5 Dec).
- Kimse 2+ sn sabit poz tutmaz; arka plan canlı (ateş, rüzgar, toz, figüranlar), kamera hep hafif kayar (2-3 Dec).
- Tek plan kamera: kesme yok, beat'ler arası ~1 sn kayma; set değişimi wipe arkasında; tek kesme loop noktası (3 Dec).
- Altyazı: WordPop (tek kelime, sarı + kalın siyah kontur, kutu yok, `look.WordPop`); her ses yeniden kurulumunda `tools/tts/word_times.py` tekrar (30 Nov).
- Like toast: `nightkit/cta.py` ACHIEVEMENT toast + chime, payoff'tan ~1.5 sn sonra, kadrajın üstünde; diğer popup'lardan 0.8 sn ayrı (3 + 8 Dec).
- Her brief 10 başlık / kare-1 adayıyla başlar ("hep merak etmiştim" + "arkadaşıma atarım" testi); seri şövalye her bölümde kahraman;
  bir build günü + bir revizyon turu (buglar her zaman düzelir, ekstra cila yok) (6 Dec).
Ses QA
- Her replik arka plandan >= +12 dB (`MIXREPORT` ile satır satır ölç); gürültü yatağı yok, müzik sesin altında kısık (3 Dec).
- Claude dinleyemez: sesi ölçümle raporla (LUFS, tepe, satır oranları), kulak kararı Enes'in.
- Enes'in telefon kayıtlarında baş/son tık temizlenir, klon sese EQ ile eşlenir (3 Dec).
Görsel QA (madde 4'e ek)
- Kare kare: karakter x prop/duvar kesişmesi 0; kafa/bilek sıçraması > ~0.15 m/kare yok; el/kol gövde veya kafa içinden geçmez (28 Nov, 23 Nov).
- Eldeki prop el boyunda ve bileği/önkolu takip eder, gövde ofseti değil (Gorm kalkanı, 5 Dec). Gözler görünür (miğfer siperi gözü kapatmaz).
- Işık okunur: kaynakta parıltı + zeminde yumuşak ışık havuzu (28 Nov).
Paketleme (madde 5'e ek)
- Her render'dan sonra (yeni versiyon dahil) istenmeden: sadece EN kapak (`tools/thumb.py`, TR kapak yok - 10 Dec) + `captions/<proje>.md` (25 Nov).
- Marka etiketi (`#pleaseinsertdisc2`) kullanılmaz (10 Dec); etiket sayısı ve türü madde 5'teki gibi.
Yayın ve ölçüm
- İngilizce YouTube yüklemesi 01:00 TR; ilk saatte Türkiye'den trafik gönderilmez; YouTube video dili English (6-7 Dec).
- Testler YouTube'da: video başına tek değişiklik, 48. saatte "izlemeye devam edenler" %; IG/TikTok A/B yok (28 Nov).
  YouTube kalma oranı Türkiye payını izliyor: sadece TR payı benzer videolar karşılaştırılır (7-8 Dec).

Önceki kurallarla çakışanlar (bu bölüm geçerli): ölü bitiş 0.3 -> 0.2 sn; spoil yasağı "son 5 sn'ye kadar" -> "ilk 15 sn";
30 Nov "videonun sonunda soru yok" kalktı (kapanış sorusu üst %10-25'te (19 Dec; önce %18-22) + sabitlenmiş yorumda); <= 40 sn -> 28-35 sn (üst sınır 37).

### 8. YENİ 0:00 HOOK KURALI (KAYDIRMA ORANINI DÜŞÜRME) (Enes, 12 Dec 2026)
- **0:00 Karesinde Boş Oda / Tabela Yasak:** Videonun ilk karesinde (0.0s) boş mekan, boş duvar veya tek başına tabela açılışı kesinlikle YASAK. İlk karede mutlaka yakın veya orta planda ana karakter + anlık hareket/aksiyon veya dikkat çeken bir görsel tuhaflık olacak.
- **0:00 Sert Retro SFX:** İlk 0.1 saniyede yumuşak ortam sesi yerine akışı kesen tek bir sert retro SFX ile gir (kılıç çınlaması, demir kapı gümlemesi, PS1 hata bıp sesi, ahşap kırılması vb.).
- **Kısa Şok Başlık (Max 2–4 Kelime / Max 2 Satır):** 0:00 ekran yazısı 0.3 saniyede okunan dev, yüksek kontrastlı piksel metin olsun (ör. `JAIL AGAIN?!`, `WALK: 2.0 / NPC: 3.1`). 4 satırlık uzun `"Why do..."` metin blokları YASAK.
- **Sıfır Isınma Cümlesi:** Anlatıcı sesi `0.0–0.1s` aralığında hemen başlasın; fantezi girişi yapmadan ilk 4 kelimede doğrudan absürtlüğü vursun.

### 9. GİZLİ ENGAGEMENT BAIT KURALLARI (HER BÖLÜMDE EN AZ 2 TANESİ ZORUNLU) (Enes, 12 Dec 2026)
Ucuz 4. duvar dilenciliği ("Like & subscribe if you agree!") KESİNLİKLE YASAK. Tüm etkileşim tuzakları PS1 oyun mizahının doğal parçası gibi gizlenecek:
1. **Kasıtlı Mikro Hata (Sayım/Stat Tuzağı):** İzleyiciyi yorumda düzeltmeye ve emin olmak için geri sarmaya itecek 1 doğal sayısal/görsel çelişki bırak (ör. tabelada `5 RATS` yazarken 6 fare çıkması, seste `1 HP` denirken HUD'da `2 / 100 HP` görünmesi — ana şakayı bozmadan).
2. **Durdur-Oku Arka Plan Notu (~0.8–1.0 sn):** Sahnedeki pano, tabela, görev listesi veya HUD kartında 0.8–1.0 sn net okunabilen, son maddesi alakasız/absürt bir oyun şakası (ör. `4. Leak GTA 6 delay`) bulundur.
3. **Mavi PS1 İkili Seçim Kapanışı:** Uzun hafıza soruları yerine son 2.5–3 saniyede üst %10–25 güvenli alanda (19 Dec 2026; önce %18–22) (alt %15 UI temiz, kenarlardan en az %8 boşluk) klasik mavi PS1 RPG seçim kutusuyla 1 kelimelik taraf seçimi sun (`> SEÇENEK A` / `> SEÇENEK B`).
   19 Dec 2026 (Enes): varsayılan biçim 3 satır alt alta `sh_common.ChoiceStack` (başlık satırı + `> SEÇENEK A` + `  SEÇENEK B`, yazı ~1.6–1.8x); `PART=qa` onu %10–25 bandında kontrol eder.
4. **Hafif Oyuncu Sataşması (Yorum & DM Paylaşım Tetikleyicisi):** Bölüm ortasında veya küçük PS1 alt notunda belirli bir oyuncu alışkanlığına/oyun tipine tatlı-sert sataşma ekle ki izleyici arkadaşına DM atsın veya yorumda kendini savunsun.

### 10. DİNAMİK FİNAL & SIKI LOOP KURALI (TEYİT) (Enes, 12 Dec 2026)
- Videoyu yapay olarak `31.0 sn` tutmak için sona sessizlik ekleme; toplam süre `28–35 sn` aralığında konuşma nerede bitiyorsa orada dinamik bitsin.
- `06_payoff` ile `07_loop` arasında max `0.40 sn`, son kelimeden video/müzik kesimine kadar tam `0.12–0.15 sn` olsun.

Not (Claude, 12 Dec): 8-10 eklendi, eski kurallar duruyor. Madde 2'deki "ilk cümle başlık sorusunu birebir sorar" açılışı madde 8'in
"sıfır ısınma" cümlesiyle değiştirildi; başlık yine "Why do / What if" sorusu (madde 2). Madde 9.3 kullanılırsa kapanış sorusu mavi seçim
kutusu biçimini alır. "PS1" sadece 2D kutu/not stilidir; render PS1 modu kapalı kalır (madde 7). `nightkit/cta.py` like toast'ı
(`ACHIEVEMENT UNLOCKED / LIKE = +1 XP`) oyun içi gibi gizlendiği için kalıyor; Enes onu da 4. duvar dilenciliği sayarsa kaldırılır.

### 11. ALT KENARDA KOŞAN PİKSEL ŞÖVALYE (Enes, 12 Dec 2026; aynı günkü üst y = 8.5 % çubuk + "yazılar y >= 14 %" kuralının yerine)
- **14 Dec 2026 (Enes): VARSAYILAN OLARAK KAPALI.** Yeni ikinci bir talimata kadar hiçbir yeni Short'a `scripts/progress_bar.py` koşan şövalye
  overlay'i eklenmez (`tools/short_final_runner.sh` / `tools/short_repart.sh` onu sadece `RUNNER=1` ile ekler). Aşağıdaki metin, kural tekrar açılırsa diye duruyor.
- Tüm 9:16 Shorts videolarında `scripts/progress_bar.py` ile en alt kenara yaslı (`y = 98.8%`, çizilmiş bar olmadan) soldan sağa koşan kalın dış hatlı piksel Mavi Şövalye eklenir; üst hook/HUD yerleşimi bozulmaz.
- Kullanım (Claude, 12 Dec): render içinde `RUNNER = PB.Runner(DUR)` + `frame_final` sonunda `arr = RUNNER.apply(arr, t)`;
  bitmiş videoya `python scripts/progress_bar.py --input in.mp4 --output out.mp4 [--goal none|chest]` (varsayılan none; ses kopyalanır).
  Kontrol: `--preview <video> --sheet <png>` (0 / 50 / 98 % kareleri; camgöbeği çizgi = 98.8 % ayak hizası).
  Şövalye ~96 px boyunda, sol kenarı 2.5 %'ten sağ kenarı 94 %'e lineer koşar; kapladığı bant y ~89.7-98.8 %. Bu bantta başka 2D yazı/kart olmaz.

## End of every session
Update `CONTINUE.md` (video table + newest work) and `ANALYTICS.md` (new numbers, same day), commit, and **push** (changed 20 Nov 2026, Enes's decision: the PC stays the home of the repo, but GitHub is the shared copy so cloud sessions see the same analytics and state). Start of every PC session: `git pull`. Videos are never committed.
Her yeni bölüm veya kural değişikliği tamamlandığında kullanıcı onayıyla sadece kod/brief/caption/kural dosyalarını commit edip push et.
