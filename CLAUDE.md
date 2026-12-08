# Insert Disc 2 / nightkit - start here

Enes writes in Turkish; answer in Turkish.

## Start of every session
1. Read `CONTINUE.md` (video table, open work, next steps) and `PIPELINE.md` (production + QA). Nothing else unless needed.
2. For a new short or a revision, follow the skill `.claude/skills/nightkit-short` (stop at every STOP gate).

## Two agents (since 1 Dec 2026)
Codex works in this repo too. Follow `AGENTS.md` (lock board `WORKING.md`, `[claude]`/`[codex]` commit prefix, one render at a time,
backward-compatible changes to `nightkit/*.py`, cross-review before a video goes to Enes).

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
7. bölüm önceki kararlardan bu listede olmayıp hâlâ geçerli olanlar (Claude, 8 Dec).

### 1. SÜRE VE RİTİM KİLİDİ
- Her Shorts kesinlikle **28–35 saniye** aralığında olacak (üst sınır 37 sn; 38+ sn kurgu onaylanmaz).
- 0.0 saniye doğrudan hareketli başlayacak; yürüme/bekleme boşlukları kesilecek.
- İlk konuşulan cümle **0.1 sn**'de başlayacak.
- Cümle geçişleri sıkı olacak ancak bir sonraki cümlenin ilk hecesi yutulmayacak (min **0.08 sn** temiz geçiş boşluğu).
- Ölü bitiş sessizliği max **0.2 sn**; son cümle 0.0 sn'deki açılış sorusuna kesintisiz bağlanacak şekilde loop yazılacak (örn. "Just stop and ask yourself..." -> "Why do...").

### 2. BAŞLIK, HOOK VE GLOBAL KİTLE SİNYALİ (KRİTİK)
- Başlık her zaman evrensel bir İngilizce oyun mekaniği sorusu olacak: `"Why do [oyun klişesi]?"` veya `"What if [oyun mekaniği]?"`.
- Şifreli/iç espri başlıklar (örn. `"your turn, dear."`, `"Gormie..."`) KESİNLİKLE YASAK — oyun kelimesi eksik olduğunda YouTube videoyu global oyun havuzu yerine yerel (TR) akışa itiyor ve ilk saniye kalma oranı çöküyor.
- Her başlıkta en az bir net İngilizce oyun terimi bulunacak (`Final Boss`, `RPG`, `NPC`, `Dungeon`, `Loot`, `HP`, `Health Bar`, `Bridge Troll` vb.).
- İlk konuşulan cümle başlıktaki soruyu birebir soracak; sürprizi/ters köşeyi ilk 15 saniyede SPOIL ETMEK YASAK.

### 3. TON VE GÖRSEL PAYOFF
- Öncelik: Zeki oyun mantığı komedisi, kuru meta-mizah veya karanlık/ironik ters köşe.
- Yavaş, hüzünlü duygusal dram ve oyun dışı konular Shorts hattına alınmayacak.
- Ana espri sadece anlatıcının cümlesinde kalmayacak; ses kapalıyken bile ilk bakışta okunan tek bir net görsel şaka içerecek.

### 4. GÖRSEL VE SES QA KİLİTLERİ (RENDER ÖNCESİ ZORUNLU)
- **Alt UI Güvenli Alanı:** Kapanış sorusu ve önemli 2D yazılar ekranın alt %15'lik YouTube/IG arayüz alanına girmeyecek; kapanış sorusu her zaman ekranın **üst %18–22** boşluğuna yerleşecek.
- **Yüz/Göz Temizliği:** Hiçbir 2D HUD, stat kartı veya sayaç karakterin yüzünün/gözlerinin üstüne binmeyecek (üst duvar/boşluk hizası kullanılacak).
- **Popup Çakışması YASAK:** Aynı ekranda iki 2D bildirim/kart (örn. `ACHIEVEMENT` + `PAIN RELIEF`) üst üste binmeyecek; aralarında en az **0.8 sn** ayrım olacak.
- **Kaçak Kare Kontrolü:** İlgisiz saniyede 1 kare görünüp kaybolan HUD/ikon flash'ı olmayacak.
- **Near-Plane Clipping:** Omuz üstü ve yakın çekim kameralarda karakterin miğferi/kafası/boynuzu kesilmeyecek (`clip_start` ve kamera mesafesi kontrol edilecek).
- Standart clipping, teleporting ve 9:16 kadraj QA testleri her render öncesi geçilecek.

### 5. ZORUNLU PAKETLEME ÇIKTISI (`captions/<proje>.md`)
Her yeni bölümde `captions/<proje>.md` dosyası şu 4 bloğu eksiksiz içerecek:
1. **YouTube Başlığı:** Evrensel İngilizce soru + net oyun terimi + 1-2 emoji.
2. **YouTube Açıklaması:** 1-2 kısa İngilizce oyun bağlamı cümlesi + 3-4 etiket (`#gaming #rpg #retrogaming #ps1`) — global oyun havuzu sinyali için zorunlu.
3. **YouTube Sabitlenmiş Yorum (Pinned Comment):** İzleyiciye kendi oyun anısını sorduran tek bir spesifik tartışma sorusu.
4. **Instagram DM-Paylaşım Açıklaması (IG Caption):** Instagram'da izlenme süresi yüksek ama paylaşım %0 olduğu için, mutlaka arkadaş etiketleme/DM gönderme tetikleyicisi içeren tek cümle (`"Send this to your friend who..."` / `"Tag the friend who..."`) + kısa etiketler.

### 6. YAYIN DİSİPLİNİ
- Günde **EN FAZLA 1 Shorts** yüklenecek (aynı gün 2. video yükleme yasak).
- YouTube'a atılan eski recut videolar Instagram'a tekrar atılmayacak.
- Draft (`draft_v1`) sürümler yayınlanmayacak.

### 7. EKSİK KALANLAR - önceki kararlardan, hâlâ geçerli (Claude, 8 Dec; kaynak tarihleri parantezde)
Üretim
- Motor her zaman nightkit HD figürler (`nightkit/hd.py`), brief "Blender" dese bile (23 Nov). Sadece dikey 9:16 1080x1920, 16:9 bölüm yok (2 Dec).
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
- Her render'dan sonra (yeni versiyon dahil) istenmeden: kapak EN + TR (`tools/thumb.py`) + `captions/<proje>.md` (25 Nov).
- Etiketler toplam 3-5: marka etiketi önce (`#pleaseinsertdisc2`), sonra madde 5'teki oyun etiketleri; `#shorts #funny #memes` gibi boş etiketler yok (25 Nov).
Yayın ve ölçüm
- İngilizce YouTube yüklemesi 01:00 TR; ilk saatte Türkiye'den trafik gönderilmez; YouTube video dili English (6-7 Dec).
- Testler YouTube'da: video başına tek değişiklik, 48. saatte "izlemeye devam edenler" %; IG/TikTok A/B yok (28 Nov).
  YouTube kalma oranı Türkiye payını izliyor: sadece TR payı benzer videolar karşılaştırılır (7-8 Dec).

Önceki kurallarla çakışanlar (bu bölüm geçerli): ölü bitiş 0.3 -> 0.2 sn; spoil yasağı "son 5 sn'ye kadar" -> "ilk 15 sn";
30 Nov "videonun sonunda soru yok" kalktı (kapanış sorusu üst %18-22'de + sabitlenmiş yorumda); <= 40 sn -> 28-35 sn (üst sınır 37).

## End of every session
Update `CONTINUE.md` (video table + newest work) and `ANALYTICS.md` (new numbers, same day), commit, and **push** (changed 20 Nov 2026, Enes's decision: the PC stays the home of the repo, but GitHub is the shared copy so cloud sessions see the same analytics and state). Start of every PC session: `git pull`. Videos are never committed.
Her yeni bölüm veya kural değişikliği tamamlandığında kullanıcı onayıyla sadece kod/brief/caption/kural dosyalarını commit edip push et.
