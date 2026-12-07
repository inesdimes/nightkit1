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

## Veriye dayali uretim kurallari (Enes, 7 Dec 2026) - her yeni short bunlara gore
Kaynak: tum_kanal_analizi.json (57 YT video). Enes'in metni, oldugu gibi:

1. SURE KILIDI: Her Shorts kesinlikle 28-35 saniye araliginda olacak. 38 saniyeyi asan hicbir kurgu onaylanmayacak (verideki Top 5 hit'in tamami 31-37 sn bandinda).
2. BASLIK & ILK CUMLE KURALI:
   - Baslik her zaman evrensel bir oyun mekanigi sorusu olacak: "Why do [oyun klisesi]?" veya "What if [oyun mekanigi]?"
   - Sifreli/ic espri baslik ("your turn, dear.", "Gormie...") YASAK.
   - Ilk konusulan cumle (0.0-2.5 sn), baslikdaki soruyu birebir soracak.
   - Surprizi/aciklamayi ilk cumlede SPOIL ETMEK YASAK (Orn. "He was hiring" veya "he's deleted" yasak; merak boslugu son 5 saniyeye kadar korunacak).
3. TON KILIDI:
   - Oncelik: Zeki oyun mantigi komedisi (Loading Tips, Skeleton Archer, Never Attack) veya gerilimli/ironik ters kose (Final Boss, Night Freeze).
   - Yavas, huzunlu/duygusal dram tonu ve oyun disi konular (kedi, bilim, deniz feneri) Shorts hattindan cikarilacak.
4. GORSEL PAYOFF: Espri/ters kose yalnizca anlaticinin cumlesinde kalmayacak; ekranda ses kapaliyken bile anlasilacak tek bir net gorsel saka olacak (orn. iskeletin kendi kaburgasini ok yapmasi, goblinlerin loading bar arkasinda harita ormesi).
5. YORUM TETIKLEYICI & LOOP BITIS:
   - Son cumle, ilk cumleye baglanacak sekilde kesintisiz loop'a uygun bitecek (olu bitis sessizligi max 0.3 sn).
   - Her videonun son 2 saniyesine veya sabitlenmis yorumuna tek bir tartisma sorusu eklenecek (Orn: "Which game trapped you like this?").
6. YAYIN DISIPLINI: Gunde EN FAZLA 1 Shorts yuklenecek. Ayni gun 2 video yukleme ve draft_v1 denemeleri yasak.

Not (Claude, 7 Dec): bu liste 25 Nov-3 Dec kurallarinin (<=40 s, 30 Nov "videonun sonunda soru yok, soru yalniz sabitlenmis yorumda",
CODEX_RULES s.8 narrator-only + "sen" ilk cumle) USTUNE gecer; cakisan yerde bu liste gecerli. Madde 5'te sonda ekran sorusu ile sabitlenmis yorum
arasinda secim acik: Enes baska demedikce soru sabitlenmis yorumda kalir (30 Nov karari).

## End of every session
Update `CONTINUE.md` (video table + newest work) and `ANALYTICS.md` (new numbers, same day), commit, and **push** (changed 20 Nov 2026, Enes's decision: the PC stays the home of the repo, but GitHub is the shared copy so cloud sessions see the same analytics and state). Start of every PC session: `git pull`. Videos are never committed.
