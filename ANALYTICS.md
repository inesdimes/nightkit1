# ANALİZ & KURGU KURALLARI — Insert Disc 2

Son güncelleme: 16 Kasım 2026. Kaynak: YouTube Studio + TikTok "Video analysis" ekran görüntüleri.

---

## 1. Veriler

### YouTube Shorts
| Video | Süre | Görüntüleme | İzleyen / geçen | Ort. izleme | Abone |
|---|---|---|---|---|---|
| I Stole From The Wrong Rat (Rat King) | 60 sn | 1.073 | **%51,9** / %48,1 | 0:31 (%51) | +1 |
| He left one game after 80… ("I DON'T GET IT") | 27 sn | 1.317 | %37,7 / %62,3 | 0:17 (**%64**) | +2 |
| I was the last player online | 30 sn | ~1.100 (tahmin) | %20,1 / %79,9 | — | ? |
| If this cat was a PS1 fighter | 6 sn | 1.344 | %15,3 / **%84,7** | 0:11 (%162, döngü) | +2 |

- Trafiğin ~%96'sı Shorts akışından geliyor; aramadan gelen pay %2–4.
- Dört video da ~1.000–1.350 görüntülemelik ilk test grubunda takılıp kalmış (grafik: hızlı yükseliş, ardından düz çizgi).
- Rat King: ilk 20 saniyede %100'den ~%45'e düşüyor. 0:20'den 1:00'e kadar seyirci neredeyse hiç azalmıyor.
- He left one game: ~0:04'te ani bir kırılma var.

### TikTok
| Video | Süre | Görüntüleme | Ort. izleme | Sonuna kadar izleyen | Beğeni / yorum / paylaşım / kayıt |
|---|---|---|---|---|---|
| I DON'T GET IT | 26,8 sn | 1.192 | 6,5 sn (%24) | %7,8 | 10 / 0 / 0 / 0 |
| Cat PS1 fighter | 6 sn | 1.076 | 4,4 sn (%73) | %25,7 | 3 / 0 / 0 / 1 |
| Last player online | 30 sn | 374 | 3,1 sn (%10) | %1,9 | 4 / 1 / 0 / 1 |

- "I DON'T GET IT" retention: 0:00–0:03 arasında %100'den ~%30'a iniyor. Bu noktadan sonra eğri neredeyse düz, sonda ~%15–20 kalıyor. TikTok'a göre izleyicilerin çoğu **0:02'de** bırakıyor.
- Beğenilerin %25'i 0:01'de geliyor (açılış karesi: "HE SEARCHED FOR THE TOKEN ALL GAME..."). Ek tepeler 0:05, 0:09, 0:13 ve 0:18'de; 0:19'dan sonra hiç beğeni yok. Toplam 10 beğeni olduğu için istatistik olarak zayıf.

## 2. Teşhis
1. **Sorun içerik değil, ilk 3 saniye.** İlk 3 saniyeyi geçen izleyici videonun sonuna kadar kalıyor.
2. **Sessizlik izleyici kaybettiriyor.** "I DON'T GET IT" videosunda 0:02'de (boş sandık) ve 0:06'da (arkadaşlar gelmeden önce) sessiz anlar var. Uzun formatta komik duraklama işlevi görebilecek bu anlar, Shorts'ta izleyicinin kaydırıp gitmesine yol açıyor.
3. **Karanlık açılış kaydırılıyor.** "Last player" videosunun ilk karesi siyah, üstündeki yazı da okunamayacak kadar küçük ("SERVER STATUS / PLAYERS 2/16").
4. **Vaat ilk karede görünmüyor.** Cat videosunun konsepti "fighting game" ama ilk karede ne can barı ne "ROUND 1" yazısı ne de bir vuruş var.
5. **Etkileşim için çağrı yok.** 0 yorum, 0 paylaşım, 0 takipçi.

## 3. Kurgu kuralları (her yeni video ve her yeniden kurgu için kontrol listesi)
- [ ] **0. kare = hook:** aydınlık, kontrastlı, hareket halinde bir karakter. Yazı büyük olmalı: 5x7 font en az ×3–4 ölçekte.
- [ ] **Ses 0,0 sn'de başlıyor.** İlk cümle sorunu ya da çatışmayı söylüyor; kurulum sahnesi yok.
- [ ] **Hiç sessizlik yok.** 0,3 sn'yi geçen her boşluk SFX, müzik vuruşu ya da bir replikle dolduruluyor.
- [ ] **Videonun vaadi ilk 2 saniyede ekranda.** Örnek: hikâyede bir karşıtlık varsa ("80 HOURS · 0 TOKENS") en baştan gösteriliyor.
- [ ] **Punchline erken ve hızlı geliyor.** Kurulum ile vuruş arası en fazla ~2 sn.
- [ ] **Süre:** TikTok/Reels için 15–25 sn, YouTube Shorts için 25–40 sn. 60 saniyelik hikâyelerde ilk 20 sn sıkıştırılıyor.
- [ ] **Son kare ilk kareye bağlanıyor** (döngü). Cat videosunda kalan izleyiciler videoyu ortalama 1,6 kez izledi.
- [ ] **Finalde tek satırlık bir yorum sorusu** var (ör. "Who's the real NPC here?").
- [ ] Sabit bir seri kartı ("💿 DISC 2") kullanılıyor; abone dönüşümünü artırmak için.

## 4. Yeni videolarda iki tip render (A/B)
Paylaşılmış videolar **yeniden kurgulanmayacak ve yeniden yüklenmeyecek** (reuse içerik riski). Bu A/B testi yalnızca yeni hikâyelere uygulanır: her yeni hikâye iki versiyon olarak çıkar.

| | **Tip A — Hızlı kesim** | **Tip B — Hikâye kesimi** |
|---|---|---|
| Hedef | TikTok + Reels | YouTube Shorts |
| Süre | 15–22 sn | 28–40 sn |
| Açılış | Karşıtlık ya da sonuç ilk karede | Merak sorusu ilk karede |
| Tempo | Sessizlik yok; her 1,5–2 sn'de yeni bir olay | Sessizlik yok; nefes anları müzik veya SFX ile dolu |
| Final | Punchline, ardından döngü | Punchline, tepki, döngü ve yorum sorusu |

Ölçüm: 48. saatte YT izleyen/geçen oranı ve ortalama izleme süresi, TT 3. saniyedeki retention ve sonuna kadar izleme oranı.
Hedefler: YT izleyen oranı ≥ %60; TT 3. saniyede kalan ≥ %50, sonuna kadar izleyen ≥ %20.

## 5. Paylaşılmış videolardan çıkan dersler (yeni videolara uygulanır)
| Video | Ders |
|---|---|
| I DON'T GET IT | 0:02 ve 0:06'daki sessizlik izleyiciyi kaybettirdi. Punchline daha erken gelmeli, karşıtlık ("80 HOURS · 0 TOKENS") ilk karede olmalı. |
| Rat King | Hikâye tuttu, ama giriş 20 sn sürdü. Çatışma 0. saniyede başlamalı. |
| Last player online | Karanlık ilk kare ve küçük yazı kaydırılmaya yol açtı. Horror videolarda da ilk kare aydınlık ve okunur olmalı. |
| Cat PS1 fighter | Döngü çalıştı (%162), ama vaat (can barı, "FIGHT!") ilk karede görünmüyordu. |

## 6. Analiz ritmi
- **Video başına:** 48–72. saatte tek bir kontrol. Shorts'un ilk test dalgası bu sürede biter. 7. günde son bir not alınır. Arada bakılmaz.
- **Haftalık:** Sabit bir günde (ör. Pazar) o haftanın videoları bu dosyaya eklenir.
- **Yön değişikliği:** Ancak ~15–20 video ya da 4–6 hafta veri birikince. Tek bir videoya bakarak format değiştirilmez.
- Her seferinde **tek bir değişkeni** değiştir (açılış, süre ya da tempo); aksi halde neyin işe yaradığı anlaşılmaz.

## 7. Eksik veriler
- "Last player online" videosunun YT retention grafiği ve ortalama izleme süresi
- TikTok "Viewers" sekmesi (trafik kaynağı, ülke dağılımı)
- Instagram Reels metrikleri

## 8. Posting log
| Date (TR) | Time | Video | Platform | First reading |
|---|---|---|---|---|
| 16 Nov 2026 | 20:30 | Guard Forgets — A (30 s) | ? | ~300 views, "viewed" rate 15 % (early, same evening) |
| 16 Nov 2026 | 21:21 | Final Boss — B (60 s) | ? | — |
| 25 Nov 2026 | 20:40 | The First To Ever Ragebait — sorceress adaptation, Enes's 16.6 s cut (`ragebait_vertical_17s.mp4`, source reel audio), EN channel | YT (+IG/TT) | **off-schedule experiment** (Enes): 4 h 20 min before Boss Wanted EN; 48 h check: 27 Nov 20:40 |
| 25 Nov 2026 | 22:00 | Boss Wanted — TR voice (43 s), İkinci Diski Takınız | YT (+IG/TT) | 48 h check: 27 Nov 22:00 |
| 26 Nov 2026 | 01:00 | Boss Wanted — EN voice (43 s) | YT (+IG/TT) | 48 h check: 28 Nov 01:00 |

Notes:
- **1-week schedule test (25 Nov – 2 Dec 2026, Enes), FIXED SLOTS:** English channel **2 videos a day at 01:00 and 18:00 TR** (>= 6 h apart so they do not share the first test audience), Turkish channel **1 video at 22:00 TR**. Compare the 48 h numbers per slot at the end of the week.
- These are two different stories, not an A/B pair: each video's own A/B partner (Guard Forgets B, Final Boss A) is still unposted.
- Guard Forgets A, first frame (0.0 s): the guard and the thief are small and far down the corridor, and the hook text covers the top half.
  This is one possible reason for the 15 % (hypothesis, to re-check with more data).

## 9. Lifetime check (17 Nov 2026, YouTube, "since publish")
| Video | Length | Views | Views in first 48 h | Watch time | Stayed / swiped | Likes | Subs | Top audience |
|---|---|---|---|---|---|---|---|---|
| I Stole From The Wrong Rat | 61 s | 1.1K | 156 (steady trickle across all 48 h) | 4.9 h | **52.6 %** / 47.4 % | 15 | +1 | US 50 %, male 13–17 |
| She Hid Her Boyfriend From 10,000… | 35 s | 1.2K | 388 | 3.4 h | 45.7 % / 54.3 % | 7 | 0 | US 26 %, male 13–17 |
| He left one game after 80 hours… | 27 s | 1.3K | 167 | 2.8 h | 37.7 % / 62.3 % | 15 | +2 | US 23 %, TR 19 %, male 13–17 |
| If this cat was a PS1 fighter | 7 s | 1.3K | 219 | 1.0 h | 15.3 % / 84.7 % | 6 | +2 | TR 45 %, female 25–34 |

Reading:
- All four stopped at ~1.1–1.3K = the Shorts test pool; none passed it. Each got one small second wave later.
- The higher the stayed % (a story with a character and a conflict), the more watch time and the more steady traffic.
  The Rat King is the only one still getting views every few hours.
- Story videos reach the target audience (English-speaking male gamers, 13–17). The cat video reached a different audience
  (Turkish women 25–34): it has no story, so it doesn't build the channel's audience.
- Guard Forgets A (15 % stayed, first hours only) sits near the cat's level; first-frame framing is one possible reason. Too early to tell.

(Observations only, not rules: keep producing and re-check as more data comes in.)

## 10. Rat King, first 14 s (re-rendered from the code, 17 Nov; no narration in this render)
Observations only, not rules.
- 0–5 s, hook: from frame 0 the Rat King (LV 99) fills the frame, red eyes; the sword slams at 0.35 s with a screen shake and the boss bar appears at ~1 s.
- At 5.0 s there is a hard cut to a bright forest, "LEVEL 1" (flashback): colour, place and stakes all reset at once.
- 5–9 s: the knight walks in and takes the cheese (+1 CHEESE at ~9 s). Little happens before the steal.
- 10–14 s: the small rat sits alone, small in a wide shot, then a close-up on its sad face.
- The retention curve falls from 100 % to ~45 % in the first ~10 s, then stays flat to the end. That fall overlaps the flashback cut and the slow steal.
- Possible things to test later (one per video): a shorter flashback setup (steal by ~6 s); keeping a hint of the boss / the stakes on screen during the flashback.

## 11. The 15 Nov posts on three platforms (snapshot 17 Nov 2026, ~19:14, read from Enes's screenshots)
Observations only, not rules. Numbers marked ~ are read off charts.

| Video (61 s) | Platform | Views | Likes / saves / shares | Retention | Audience / traffic |
|---|---|---|---|---|---|
| Never Trust The Last Save Point (posted 15 Nov 20:04) | YouTube Shorts | ~1.0K (1,094 in 48 h) | 18 likes, +1 sub, 5.1 h watch time | stayed **58.2 %** / swiped 41.8 %; curve falls to ~40 % by ~0:10, flat to ~0:55, small drop at the end | 13–17 male; US 17 %, TR 4 %, DE 2 %; Shorts feed 1.0K, other YouTube features 63, other 16 |
| Never Trust The Last Save Point | Instagram Reels | 620 (508 viewers) | 9 likes, 0 comments, 1 save, 0 shares | — | 100 % non-followers |
| Never Trust The Last Save Point ("This is me. And that... is also me.") | TikTok | 303 (21 min total play time) | 0 likes, 0 comments, 0 shares, 0 saves, 0 new followers | average watch **4.19 s** (7 % of 61 s); fully watched **1.6 %**; most viewers left at **0:01** | For You 98.4 %, profile 1.0 %, other 0.6 % |
| He Picked The Wrong NPC (posted 15 Nov 22:07) | YouTube Shorts | 492 (all in the first 48 h, most in the first hours) | 14 likes, +1 sub, 2.1 h watch time | stayed **56.2 %** / swiped 43.8 %; curve falls to ~50 % by ~0:10, then declines slowly to ~10 % at 1:00 | 13–17 male; US 38 %, UK 6 %, NL 3 %; Shorts feed 464, other 28 |
| He Picked The Wrong NPC ("One stranger said no. Then the whole street did.") | TikTok | 374 (33 min total play time) | 3 likes, 0 comments, 1 share, 1 save, 0 new followers | average watch **4.79 s** (8 % of 61 s); fully watched **1.2 %**; most viewers left at **0:02** | For You 94.7 %, other 5.3 % |
| He Picked The Wrong NPC | Instagram Reels | 122 (102 viewers) | 0 likes, 0 comments, 0 saves, 0 shares | — | — |

Reading:
- **YouTube:** both 61 s story videos keep 56–58 % "stayed", more than the 15–45 % of the shorter videos in section 9. Both curves drop to ~40–50 % in the first ~10 s and then hold, the same pattern as the Rat King (section 10): once a viewer is past the first ~10 s, most stay.
- **TikTok:** both videos hold viewers far worse than on YouTube: the median viewer is gone at 0:01–0:02 (Save Point: 4.19 s average, 1.6 % finish; NPC: 4.79 s, 1.2 %). The For You page does distribute it (94.7 % of views), so the first 2 s decide, and a 61 s runtime has little chance. This is the reason the TikTok versions are now 15 s with the hook in frame 0.
- **Instagram:** the horror video got 5× the views of the NPC video (620 vs 122); on YouTube the ratio is ~2× (1,094 vs 492). The Instagram NPC reel got no interaction at all. One possible reason (hypothesis): frame 0 of the NPC video is a wide street with two small characters and subtitle text, while the Save Point frame 0 is a close, dark corridor with a red HP bar ("DANGER"). Matches the earlier first-frame observation in section 8.
- **Conversion is ~0 everywhere:** +1 subscriber on each YouTube video, 0 followers on TikTok and Instagram. Reach alone does not build the channel yet.
- **Audience:** YouTube is mostly English-speaking 13–17 male (US 17–38 %); the Save Point video also reached TR (4 %).
- Single videos, small numbers, three different platforms: nothing here is a rule. Re-check with the 16 Nov posts (Guard Forgets A, Final Boss B) and the new 15 s TikTok cuts.

Missing: the 16 Nov posts' 48 h numbers (Enes will post them after 48 h are up).

## 12. Final Boss A vs B on YouTube (read from Enes's screenshots, 20 Nov 2026)
| Video | Age | Views | Engaged views | Unique viewers | Watch time | Avg view | Stayed / swiped | Subs |
|---|---|---|---|---|---|---|---|---|
| Final Boss A, 30.5 s ("Why Do Final Bosses NEVER Leave Their Rooms?") | 34 h | **3.0 K** ("1.8 K above normal") | 1.5 K | 625 (still processing) | 9.4 h ("6.4 h above normal") | 0:20 = **65.7 %** | **64.1 %** / 35.9 % | 0 |
| Final Boss B, 60.25 s | ~3 days | 1.6 K | 918 | 898 (still processing) | 8.3 h | 0:31 = **51.6 %** | **67.5 %** / 32.5 % | **+2** |

Reading:
- The best numbers on the channel so far. Both versions keep 64-68 % "stayed" (earlier best 56-58 %, others 15-45 %). B was "~0 views" on the evening it was posted and recovered later.
- Both retention curves **start above 100 %** (people rewatch the first seconds / loop), drop hard in the first ~7-10 s, then stay almost flat to the end (A ~55 %, B ~60 % -> ~40 %).
- Both got a **second push** a day or more after posting (a step in the views curve): YouTube tested them on a new audience and they passed.
- 30 s: more views, higher % watched. 60 s: more seconds per view (31 s vs 20 s), similar total watch time, and the only one that brought subscribers (+2).
- What is different about this video: the hook is a question gamers already have ("why do final bosses never leave their rooms?") and the answer is a story twist (the knight becomes the next boss), not a science fact. Hypothesis: relatable game tropes + a lore twist work better than explained real-world facts.
- Still small numbers (one topic, two cuts). Unique viewers are marked as still processing.

## 13. Scheduled posts, 20-21 Nov 2026 (Enes scheduled both, no numbers yet)
| Video | Scheduled (Turkey time) | Version posted |
|---|---|---|
| Why Do Final Bosses Always Have Three Phases? (`four_phases`) | 20 Nov 23:00 or 21 Nov 02:00 (Enes: one at 23:00, the other 21 Nov 02:00; which is which not stated) | 30 s final, `why_do_final_bosses_have_three_phases_30s.mp4` |
| What Happens to the Guy Whose Car You Steal? (`stolen_car`) | the other slot | v2 with 1 s cold open (THANKS GARY), `..._33s.mp4`; #GTA6 only as a hashtag in the description |

- Why these hours (Enes's decision): they target the evening of Europe (23:00 TR) and the evening of the USA (02:00 TR); earlier notes assumed a Turkish 19:00-21:00 slot. First time the channel posts at these hours, so compare against the earlier posts with that in mind.
- To do: read both at 48 h (views, engaged views, stayed %, subs, and the country split if YouTube shows it), then fill in this section. Also note whether the #GTA6 hashtag changed the first-hours views of `stolen_car`.

## 13. Lighthouse and the red-cabbage (anthocyanin) loop, first 2 days (Enes, 21 Nov 2026; views only, platform assumed YouTube)
| Video | Type | Views after ~2 days |
|---|---|---|
| Why Do Lighthouses Blink? (60 s, maritime horror, real-world fact) | real fact + horror twist | ~500 |
| Anthocyanin loop (red cabbage, 2D pixel art, science loop) | real science, no game | ~100 |
| (for comparison) Final Boss A (30 s, game trope + lore twist) | game trope | 3.0 K in 34 h (section 12) |
| (for comparison) Final Boss B (60 s, same story) | game trope | 1.6 K in ~3 days |

Reading:
- Supports the section 12 hypothesis: game tropes with a story twist get 3-6x the views of real-world fact videos (500) and ~15-30x
  the science loop without a game (100). Still a handful of videos, and only views (no stayed %, no retention curve yet).
- Missing for both: stayed / swiped %, average view duration, retention curve, subscribers. Ask Enes for the screenshots.

## 14. Early numbers: Stolen Car and Four Phases (Enes, 21 Nov 2026, a few hours after posting)
| Video | Posted (TR time) | Views so far |
|---|---|---|
| What Happens to the Guy Whose Car You Steal? (#GTA6 in the description) | 23:00 | ~70 |
| Why Do Final Bosses Always Have Three Phases? | 02:00, ~3 h after the car video | ~150, "stuck" |

Reading (too early to judge; hypotheses only):
- Final Boss B also had "~0 views" on its first evening and reached 1.6 K later; Final Boss A got its second push after ~28 h.
  So a few hours of views says little; the 48 h check decides.
- Two posts ~3 h apart on the same channel: the same pattern as 16 Nov (Final Boss B was the 2nd post of the evening and started at ~0).
  The rule in CONTINUE.md is one video per day; keep it.
- #GTA6 on a video with no footage of that game may bring viewers who expect the game and swipe away early, which would lower "stayed".
  Check the car video's stayed % against Four Phases before using a trend hashtag again.
- Needed: stayed / swiped %, average view, retention curve and traffic source for both.

## 15. Purple Cabbage (anthocyanin, 52 s) and Cats Knock Things (15 s) - YouTube, read from Enes's screenshots 21 Nov 2026
| Video | Age | Views | Engaged | Unique | Avg view | Stayed / swiped | Subs | YouTube's verdict |
|---|---|---|---|---|---|---|---|---|
| Why Does Purple Cabbage ...? (52 s, science loop, no game) | 38 h | 123 | 52 | 41 | 0:16 = **30.8 %** | **41.1 %** / 58.9 % | 0 | "807 below normal" |
| Why Do Cats Knock Things ...? (15 s) | 2 days | **1.1 K** | 264 | 257 | 0:15 = **96.8 %** | **24.1 %** / 75.9 % | +1 | "about the same as usual" |
| Why Do Lighthouses Blink? (60 s, real fact + horror) | ~2 days | 447 | 201 | 171 | 0:30 = **49.8 %** (avg time "at normal") | **45.8 %** / 54.2 % | 0 | "553 below normal" |

Retention curves:
- Cabbage: 100 % for ~2 s, then a cliff at ~3-5 s down to ~40 %, slow decline to ~5 % at 0:52. The hook and the first seconds lose most viewers.
- Lighthouse: starts at ~115 %, drops to ~65 % by ~6 s, then a slow decline to ~45 % at mid-video and ~10 % at 1:00.
- Cats: starts at ~125 % (rewatching / looping), declines evenly to ~55 % at 0:15. Few people stay (24 %), but those who stay watch it all and loop.

Reading:
- YouTube's "normal" for this channel at ~38 h is now ~930 views (123 + 807): the channel is being shown; single videos fail or pass on their own.
- Two different ways to get views: (1) high **stayed %** with a story (Final Boss A: 64 %, 3.0 K); (2) a very short loop where few stay but they rewatch (Cats: 24 % stayed, 97 % avg view, 1.1 K).
- The non-game science video fails on both: 59 % swipe and a 3-5 s cliff. Lighthouse (real fact + horror) is in between: 46 % stayed,
  a strong middle (people who stay watch ~half), but half of the feed swipes. Both fact videos sit far under the game-trope story (64 %).
- For the 14-day test: watch **stayed %** first (target >= 60 % like Final Boss), then avg view %. Hypothesis to test later: a 02:00 video
  that is short and loops (end flows into the start) may collect rewatches like the cat video.

## 16. Boss speech (day 1, 22:00 slot), first 17 minutes (YouTube Studio desktop, 21 Nov 2026 22:12)
| Video | Age | Views | Stayed / swiped | Source |
|---|---|---|---|---|
| Why Do Final Bosses Give a Speech Before the Fight? (40 s) | 17 min | 59 | **5.1 %** / 94.9 % | Shorts feed 59 / other 0 |

Reading (only ~59 viewers, i.e. 3 people stayed; very early):
- 95 % swiped is far worse than any earlier video (Final Boss A 36 %, Purple Cabbage 59 %). The feed shows frame 0 first, so look there.
- Frame 0 (cloud check): a dark red-brown close-up of the boss's torso, the head cut by the top of the frame, nothing moves for ~1.5 s,
  and a blinking **"PRESS X TO SKIP"** prompt is on screen from the first frame - in a swipe feed that literally asks people to skip.
- Lesson for every next video: frame 0 must read at a glance (clear silhouette, bright enough, a face or an action), must move in the
  first second, and must never show a skip / exit / "loading" style prompt.
- Re-check at 48 h before concluding; YouTube sometimes tests a new Short on a small random group first.

## 17. YouTube vs Instagram, same video (Enes, 22 Nov 2026)
| Video (22:00 slot) | YouTube views | Instagram views | Instagram likes |
|---|---|---|---|
| Why Do Final Bosses Give a Speech Before the Fight? (posted 21 Nov ~22:00) | ~100 | **~2,000** | **~50** (~2.5 % of views) |
| the earlier 22:00 post (Enes: "74 views") | 74 | - | - |

Reading:
- The same video gets ~20x more views on Instagram: the content itself is not the problem. On YouTube this video had 95 % swiped in the
  first minutes (section 16); YouTube's Shorts feed distributes on "stayed to watch", so it stopped showing it.
- No evidence that YouTube is "telling us to post less": YouTube says it does not penalise posting often, and the drop matches this
  video's own first-second numbers. Small channel + 2 posts a night may still split the small test audience (sections 14, 16) - a hypothesis.
- Needed from Instagram for a real comparison: average watch time and the skip rate (Reels insights), plus shares and saves.
Instagram insights for the speech video (Enes, 22 Nov 16:36, ~18 h after posting):
| Views | Viewers | Avg watch | Follows | Skip rate | Curve |
|---|---|---|---|---|---|
| 1,816 | 1,273 | 18 s of ~41 s (~44 %) | +1 | **26.8 %** ("lower than usual") | ~1.8 K within the first hours, then flat; ~2.6x a typical Reel of this account at 1 day |
- Instagram's skip rate (swiped in the first seconds) was 26.8 %; YouTube's first sample swiped 95 % (only 59 viewers, section 16).
  Same frame 0, very different reaction: the frame-0 hypothesis is weaker than it looked; the YouTube sample was tiny. Wait for its 48 h numbers.
- Instagram is currently the better platform for these videos. KPI per Reel from now on: skip rate (target < 30 %) and avg watch %.

## 18. YouTube channel audience, last 28 days (Enes's screenshots, 22 Nov 2026)
- **Location (views):** US 24.3 %, Türkiye 15.4 %, Indonesia 4.5 %.
- **Age:** 13-17 17.3 %, 18-24 16.3 %, **25-34 37.8 %**, 35-44 21.1 %, 45-54 6.7 %, 55-64 0.8 %. **Gender:** male 80.8 %, female 19.2 %.
- **Device (watch time):** phone 75.9 %, computer 9.1 %, tablet 7.7 %, TV 7.2 %.
- **Subtitle language:** none 91.5 %, English 1.7 % (our subtitles are burned in, so this only means the YouTube CC track is unused).
- **When viewers are on YouTube (TR time):** strongest **18:00-01:00**, brightest on **Saturday and Sunday evenings (18:00-24:00)**;
  weakest ~05:00-12:00.
Reading:
- Correction to an earlier assumption: the audience is mostly **25-34**, not 13-17, so "US teens are in school at 22:00 TR" is a weak argument.
- 22:00 TR sits inside the active window; 23:00-23:30 adds the US East afternoon (15:00-15:30) while Europe is still in its evening.
  02:00 TR is at the edge of the active band; ~01:00 is safer. Best videos -> Saturday/Sunday evenings.
- Türkiye is 15 % of views: the channel is already mostly foreign; keep everything English (titles, captions, hashtags).

## 19. TikTok viewers, last 7 days (Enes's screenshots, 22 Nov 2026)
- **Locations:** **Türkiye 81.9 %**, Malaysia 3.4 %, Philippines 1.1 %, Azerbaijan 0.9 %, Serbia 0.9 %.
- **Most active:** Monday 18:00-19:00; daily curve low 02:00-07:00, plateau 12:00-23:00, highest 18:00-21:00 (device time, TR).
- **Creators your viewers also watched:** Typical Gamer, PUBG Mobile, GothamChess, Mobile Legends -> a gaming audience (fits the niche).
Reading:
- TikTok distributes mostly inside the uploader's country: 82 % Türkiye even with English videos. Posting time alone will not move it
  to Europe/US. YouTube is the platform that already reaches abroad (US 24 %, TR 15 %, section 18).
- Instagram shows no country split for these Reels (Instagram usually needs enough followers/reach before it shows audience demographics).

## 20. Four Phases and Stolen Car, 48 h+ (YouTube Studio desktop, Enes's screenshots, 23 Nov 2026 07:47, "since publish"; folder `analysis 48 hours/`)
| Video | Posted (TR) | Views | Last-48 h views | Watch time | Stayed / swiped | Likes | Subs | Source | YouTube's verdict |
|---|---|---|---|---|---|---|---|---|---|
| Why Do Final Bosses Always Have Three Phases? (31 s) | 21 Nov 02:00 | **1.1 K** | 798 | 3.0 h | **34.0 %** / 66.0 % | 13 | 0 | Shorts feed (almost all) | inside the "normal performance" band |
| What Happens to the Guy Whose Car You Steal? (33 s, #GTA6 in the description) | 20 Nov 23:00 | **74** | **1** | 0.0 h | **6.4 %** / 93.6 % | 0 | 0 | YouTube search 1 (last 48 h) | "1.0 K below normal" |

Retention (four_phases): starts ~140 % (rewatch of the first seconds), falls to ~50 % by ~0:10, ~35-40 % at 0:30. The views graph is flat at ~330 for about a day, then a second push to 1.1 K (the same pattern as Final Boss A / B).
The car video never got a second push: the graph is flat from the first hours.
(The right-hand column of the four_phases screenshot is cropped: country / traffic detail not visible.)

Reading (observations, not rules):
- Four Phases passes the pool (1.1 K, second push) but only 34 % stay; Final Boss A (dark story, the hero becomes the next prisoner) kept 64 % and got 3.0 K. A comedy-trope video lands at about the channel's normal; a story with a human twist lands far above it. This supports Tone 2.0 (briefs/SERIES_14_DAYS.md).
- Stolen Car is the weakest video of the channel by stayed % (6.4 %) and views. Three possible causes, not separable with one video: (1) not a "Why do <trope>" title; (2) #GTA6 attracts viewers who expect that game and swipe; (3) the 1 s cold open of the ending. The test queue already drops the trend hashtag and keeps the "Why Do ..." title.
- Both videos were posted in the 23:00 / 02:00 pair 3 h apart; the 20 Nov 23:00 slot was the weaker one (as on 16 Nov, the later post recovered, the earlier one did not).

At most 3 changes for the next videos (all already in the day-3 briefs):
1. Keep Tone 2.0 stories with one human truth and a quiet last line; no pure gags.
2. Frame 0: subject >= 50 % of frame height, moving in the first second (RAPOR Aşama A), one accent colour, one HUD counter, last frame = frame 0.
3. "Why Do <trope>?" titles only, no trend hashtag.

Still missing: 48 h screenshots of day 1 (skip_speech posted 21 Nov 22:00 -> due 23 Nov 22:00; enemies_queue 22 Nov 02:00 -> due 24 Nov 02:00) and day 2 (npc_well, mimic).

## 24 Nov 2026 (evening)
No new numbers today. New Turkish channel **İkinci Diski Takınız** (ikincidiskitakiniz) opened on YouTube / TikTok / Instagram. It gets the Turkish-voiced shorts (Boss Health Bar 20.3 s, The Last Echo 62.2 s) and Enes posts gradually during the warm-up. Track it separately from the English channel once it has 48 h numbers.

## 21. Six shorts at 48 h+, YouTube vs Instagram (Enes's screenshots, 25 Nov 2026 ~07:00; folder `analysis 48 hours/`)
Slots as Enes labelled them in Turkish time: `22` = 22:00, `01` = 01:00. Studio's graph axes show the same posts one hour later (02:00 / 23:00), which looks like a time-zone offset.

| Video | Slot | YT views | YT stayed | YT likes | YT top region | IG views | IG skip | IG avg watch | IG likes / saves |
|---|---|---|---|---|---|---|---|---|---|
| enemies_queue (goblins all in) | 01 | 1.2 K (normal) | 53.3 % | 11 | US 35 % | 1,949 | 21.4 % (lower) | 17 s / 37 | 20 / 1 |
| four_phases | 01 | 1.1 K (normal) | 34.2 % | 13 | US 38 % | 1,044 | 43.5 % (lower) | 15 s / 30 | 10 / 1 |
| npc_well (40 years) | 01 | 912 (normal, still growing) | 45.3 % | 10, +1 sub | US 46 % | 391 | 37.5 % (higher) | 15 s / 52 | 2 / 0 |
| mimic | 22 | 795 (below) | 30.8 % | 3, +1 sub | TR 13 %, KR 12 %, US 10 % | 1,690 | 24.7 % (lower) | 13 s / 26 | 18 / 4 |
| skip_speech (boss skipped) | 22 | 120 (far below) | 13.6 % | 0 | TR only | 1,820 | 26.8 % (lower) | 18 s / 40 | 46 / 5, 1 repost, +1 follow |
| stolen_car | 22 | 74 (far below) | 6.4 % | 0 | TR only | 205 | 58.2 % (higher) | 6 s / 32 | 0 / 0 |

Comments and shares: 0 on every video, on both platforms. Instagram views come about 95 % from the Reels tab.

Reading (observations, not rules):
- YouTube: all three 01:00 posts reached the normal band; the three 22:00 posts did not, and the two dead ones were first shown in Turkey. 22:00 TR = early afternoon in the US, so the English video seems to be tested on the wrong audience first.
- Skip Speech is the best video on Instagram (most likes, saves, the only repost and follow) but dead on YouTube. The content works, so its YouTube result points to the slot and the first test, not to the video.
- Instagram did not punish 22:00 (mimic and skip_speech were 2nd and 3rd there).
- Stolen Car failed on both platforms, so the cause is the video: the only non-fantasy topic, and the opening frame (sunset car park, tiny character) does not read.
- npc_well is good on YouTube but weak on Instagram: it is the longest (52 s) and its opening frame is a dark screen with an empty dialogue box.
- The opening frames of the winners show the trope at once (boss + PRESS X TO SKIP, knight + goblin queue). The cover's title text is not in the opening frame of any video.

Changes agreed with Enes (25 Nov):
1. Burn the cover title into the first 1.5–2 s; frame 1 shows the trope close up, action already started.
2. Keep it to 40 s or under; stay with fantasy/RPG game tropes.
3. End with a question that invites comments. **(Dropped 30 Nov by Enes: no question at the end of the video; the question goes in the pinned comment only, and the video loops straight back after the last line.)**
4. YouTube (English): upload at 01:00 TR. Instagram: the slot does not seem to matter.
5. A small like nudge as an in-game toast: `nightkit/cta.py` ("ACHIEVEMENT UNLOCKED / LIKE = +1 XP", TR "BAŞARIM AÇILDI / BEĞEN = +1 XP"). Placed at 65 % of the video, top of the frame, 0.5 s final (Enes: it must not stay on screen). First used in boss_health_bar.py.

## 22. Early readings, 26 Nov 2026 (Enes, in chat; YouTube, English channel)
- Boss Wanted (voiced by Enes, posted 26 Nov 01:00 TR): **84 views at ~6 h, 9 % stayed** (swiped away by 91 %).
- The short posted 25 Nov 01:00 TR: ~200 views (which one + whose voice not stated yet).
- Read: a 9 % stay rate is decided in the first 1-2 s, before much of the voice is heard, so the frame-0 picture is the first suspect.
  Boss Wanted frame 0 (checked on stills): very dark arena, the knight's back fills the left third, the boss small, title + sign both
  say WANTED, the joke only lands at ~3 s ('He was hiring'). Asked Enes for the retention graph (drop at 0-1 s = picture; at the first
  line = voice). 6 h is early; compare at 48 h.
- Applied to Save Point Keeper: bright fire-lit close frame 0, cover text mid-frame next to the action (Enes), no POV line (Enes).
- **26 Nov, later (Enes, in chat):** the English shorts posted at **01:00 TR on the last two days got very few views** (numbers and
  48 h screenshots not sent yet). Reading: the "01:00 beats 22:00" finding (section 21) rested on 3 vs 3 videos, and the three 01:00
  posts were also the stronger videos, so slot and content were confounded. With two weak 01:00 posts the slot is NOT a reliable
  lever; the first 1-2 s (stayed %) stays the main suspect. Keep the slot fixed until the test week ends (2 Dec) so only one thing
  changes; judge videos by stayed % at 48 h, not by the slot. Needed per video: views + stayed % + the 0-3 s retention curve.

## 23. All 22 English shorts, posting time vs result (Studio screenshots 27 Nov 2026 ~06:55; folder `analysis 48 hours/`)
Posting times were read from the start of each Studio views graph (matches logged times within ~3 min). Full list:
`analysis 48 hours/paylaşım saatleri - tam liste.txt`. Several of the earlier 22/01 labels were off (stolen car 23:00, four_phases and
enemies_queue 02:00, mimic + one potion 22:30, 3 knocks 01:30).

| Period | Videos | Median views | Videos >= ~900 | Median stayed % |
|---|---|---|---|---|
| 15-19 Nov | 11 | ~1.2 K | 8 / 11 | **55.8 %** |
| 20-25 Nov | 11 | ~800 | 5 / 11 | **33.2 %** |

- Slot: evening (19-23 TR) median ~1.1 K vs after midnight (01-04 TR) ~1.0 K. No slot effect; the best video (Final Boss A, 3.7 K) was a 23:00 post.
- Stayed % fell from a ~56 % median to ~33 %: viewers swipe more in the first seconds. That is what changed, not the feed.
- Dead videos (stolen car 6.4 %, boss speech 13.6 %, dragon taxes 15.4 %) show no country data ("Türkiye %0" = placeholder); they were
  swiped in the first test batch. There is no sign they were sent to "the wrong feed".
- Region does follow the clock a little: 19:00-21:00 TR posts got big TR shares (guards forget TR 38 %, pizza cat TR 33 %, knight TR 19 %),
  22:30+ posts mostly US. Those TR-heavy videos still reached ~1.2-1.4 K, so it does not decide success, but the test week's 18:00 slot
  sits in the TR-heavy window.
- Titles: "Why do <game trope>?" titles median ~1.1 K; the late story titles ("What if every healing potion...", "What if the dragon...",
  "The Last Time He Heard...") 26-391 views. The weak videos of 20-25 Nov are mostly the longer nightkit HD emotional stories (44-67 s).
  Exceptions that survived: very short loops (knight 14 s, BHB 21 s, cats 15 s, pizza cat 16 s) live on rewatches with low stayed %.
- 82-96 % of viewers are new on every video: no returning audience yet, each video stands alone in the feed test.

## 24. All 30 shorts, Instagram + YouTube together (Enes's screenshots 28 Nov 2026 ~12:20; folder `analysis 48 hours/`)
Instagram = Meta Business Suite insights, lifetime (every IG curve is flat after ~1 day, so lifetime ~= 48 h). YouTube = section 23
list + 3 new Studio screens (3 knocks, Ragebait, Boss Wanted EN). Merged table: `analysis 48 hours/IG_YT_birlesik_28kas.csv`.
(The file `tutorial guy.jpg` is actually 40 years / the well NPC. 1 HP Boss is on IG only; there are no YT numbers for it.)

| Video | Posted (TR) | IG views | IG avg watch | IG likes / saves | YT views | YT stayed |
|---|---|---|---|---|---|---|
| Final Boss never leave B (60 s) | 16 Nov 21:24 | **2.3 K** | 27 s | 54 / 3 | 1.5 K | 66.5 % |
| Monsters never attack in shops | 18 Nov 02:01 | **2.2 K** | 28 s | 23 / 0 | 1.3 K | 69.2 % |
| Final Boss never leave A (30 s) | 18 Nov 23:01 | **2.1 K** | 18 s | 31 / 2 | 3.7 K | 64.6 % |
| Goblins all at once | 22 Nov 02:01 | 1.9 K | 17 s | 20 / 1 | 1.2 K | 53.3 % |
| 99 swords | 17 Nov 22:48 | 1.8 K | 17 s | 15 / 0 | 1.4 K | 58.9 % |
| Boss speech skip | 21 Nov 21:56 | 1.8 K | 18 s | 46 / 5 | 120 | 13.6 % |
| Boss health bar village | 24 Nov 22:16 | 1.8 K | 12 s | 8 / 0 | 1.0 K | 19.3 % |
| Mimic | 22 Nov 22:30 | 1.7 K | 14 s | 18 / 4 | 795 | 30.8 % |
| One potion | 23 Nov 22:31 | 1.6 K | 20 s | 11 / 1 | 175 | 46.4 % |
| Pizza cat (POV) | 17 Nov 19:04 | 1.4 K | 10 s | 8 / 0 | 1.4 K | 34.7 % |
| Four phases | 21 Nov 02:01 | 1.0 K | 15 s | 10 / 1 | 1.1 K | 34.2 % |
| Never trust the last save point | 15 Nov 20:02 | 620 | 13 s | 9 / 1 | 1.1 K | 58.0 % |
| 40 years (well NPC) | 23 Nov 01:00 | 391 | 15 s | 2 / 0 | 912 | 45.3 % |
| 1 HP boss | 20 Nov 02:00 | 347 | 12 s | 3 / 0 | - | - |
| Cats knock things | 19 Nov 04:01 | 302 | 8 s | 5 / 0 | 1.1 K | 24.3 % |
| Dragon taxes | 24 Nov 01:00 | 229 | 12 s | 1 / 0 | 26 | 15.4 % |
| Stolen car | 20 Nov 23:00 | 205 | 7 s | 0 / 0 | 74 | 6.4 % |
| Cat PS1 fighter | 13 Nov 20:29 | 198 | 5 s | 1 / 0 | 1.3 K | 15.3 % |
| Boss Wanted EN | 26 Nov 01:00 | 198 | 14 s | 0 / 0 | 160 | 27.0 % |
| Streamer boyfriend | 14 Nov 20:14 | 191 | 18 s | 0 / 1 | 1.2 K | 45.7 % |
| What does the knight say | 24 Nov 19:32 | 167 | 5 s | 0 / 0 | 1.2 K | 41.6 % |
| Guards forget (30 s) | 16 Nov 20:34 | 163 | 13 s | 2 / 0 | 1.2 K | 37.1 % |
| Rat King | 14 Nov 22:24 | 144 | 16 s | 0 / 0 | 1.1 K | 52.6 % |
| Ragebait (mad mad) | 25 Nov 20:49 | 140 | 6 s | 2 / 0 | 437 | 23.1 % |
| 3 knocks (Last Echo) | 25 Nov 01:16 | 139 | 8 s | 0 / 0 | 391 | 33.2 % |
| Lighthouse blink | 19 Nov 02:01 | 135 | 29 s | 0 / 0 (+1 follow) | 450 | 45.9 % |
| Token (I DON'T GET IT) | 13 Nov 21:52 | 130 | 10 s | 0 / 0 | 1.3 K | 37.7 % |
| Anthocyanin | 19 Nov 23:00 | 130 | 5 s | 1 / 1 | 120 | 42.2 % |
| Last player online | 12 Nov 23:14 | 125 | 6 s | 1 / 0 | ~1.1 K | 20.1 % |
| Wrong NPC | 15 Nov 22:04 | 122 | 13 s | 0 / 0 | 499 | 55.8 % |

Totals: IG 23.7 K views, YT 27.4 K. IG 271 likes, 20 saves, 3 shares, ~4 real comments (the rest are our own), 2 follows over 30 reels.
Audience on IG: 18-24 men first (men 86-97 %); only the cat / cabbage videos reached women (22-33 %).

Reading (observations, not rules):
- **Instagram has two outcomes only:** a reel either stays at ~120-400 views or gets pushed to 1.0-2.3 K. Nothing in between except Save Point (620).
  11 of 30 were pushed, all posted 16-24 Nov. 0 of 7 before 16 Nov (new account) and 0 of the last 3 (25-26 Nov).
- **5 videos win on both platforms** (IG >= 1.8 K, YT >= 1.2 K, YT stayed >= 53 %): Final Boss A, Final Boss B, Monster Shop, 99 Swords,
  Goblins. All five are a "Why do <game rule everyone knows>?" question about bosses / enemies / inventory, answered with a lore twist,
  21-60 s, title or trope visible in frame 1. This is the channel's proven format.
- **Both platforms dropped the same videos at the same time.** The last three (3 knocks, Ragebait, Boss Wanted) are weak on IG
  (139-198) and YT (160-437, 23-33 % stayed). Dragon Taxes, Stolen Car, Anthocyanin are dead on both. When two separate feeds reject
  the same video, the cause is the video (opening, topic, title), not the posting slot or one platform.
- **IG and YT disagree in two cases:** (1) Boss Skip, One Potion, Mimic: strong on IG, weak on YT (all three posted 21:56-22:31; YT
  "first test" failed, stayed 14-46 %). Only 3 videos, and 99 Swords (22:48) / BHB (22:15) passed on YT, so the slot is still a weak
  lever. (2) Short loops / gags (Cat PS1, Cats Knock, Knight, Ragebait: IG avg watch 5-8 s) live on YT through rewatches but die on IG.
  This supports Enes's 28 Nov decision: no 5-20 s loop clips.
- Posting time on IG: winners were posted at 02:01, 19:04, 21:24, 21:56, 22:30, 22:48, 23:01. No slot effect.
- IG avg watch: pushed reels median 17 s, stuck reels 12 s (rank correlation with views 0.54). Like rate is highest on the boss-lore
  stories (Boss Skip 2.6 %, Final Boss B 2.3 %, Final Boss A 1.5 %).
- Conversion is still ~0: 2 IG follows in 30 reels, comments ~0. The end-question has not produced comments yet (Ragebait: 0 real).

Missing: the posts after 26 Nov 01:00 (test week, not 48 h old yet or no screenshots), the Turkish channel, IG skip rate (not shown
in Meta Business Suite; it is in the Instagram app insights), TikTok.

## Update 29 Nov 2026 (19:05 snapshot) - the 4 voiced videos of 26-28 Nov

| Video | Posted (TR) | Len | IG views / avg watch / likes | YT views | YT stayed | Note |
|---|---|---|---|---|---|---|
| Save Point Keeper (counts deaths) | 26 Nov 18:46 | 35 s | 1.9 K / 17 s / 31 | 287 | 38.7 % | below the normal band, 59 % of YT views from Turkey |
| Bridge Troll (tolls) | 26 Nov 23:01 | 38 s | 2.0 K / 19 s / 34 | 70 | 6.0 % | 2 views in 48 h, YT search only, never reached the Shorts feed |
| Mimic Shop (shops buy junk) | 27 Nov 22:50 | 32 s | 2.1 K / 20 s / 25 | 1.0 K | 42.7 % | inside the normal band, US 25 % / TR 21 % |
| Never Attack (final boss) | 28 Nov 01:00 | 37 s | 1.9 K / 18 s / 27 | 1.9 K (+758 late) | 51.5 % | above the normal band, +1 subscriber, US 19 % |

Reading (observations, not rules):
- IG gives every video the same 1.9-2.1 K, 17-20 s, ~0 follows, 96-98 % men: no signal there.
- YT separates them: Never Attack (final boss + "do nothing") best; Bridge Troll died like Stolen Car (6 % stayed = first-seconds swipe).
- The emotional one (Save Point Keeper) stayed weak; the "final boss + inaction" family is 3 for 3 (3.7 K, 1.5 K, 1.9 K).
- Hypothesis, 2-3 data points only: when the first YT test group is Turkish the video dies, when it is US it takes off.
- Merged CSV (`analysis 48 hours/IG_YT_birlesik_28kas.csv`) now has 34 videos.

## Update 30 Nov 2026 (morning) - Night Freeze + Tutorial Jump at ~48 h (folders `analysis 48 hours/night freeze/`, `tutorial jump/`, files 30kas_YT / 30kas_IG)

| Video | Posted YT (TR) | YT views | YT stayed | YT likes / subs | IG views / avg watch / likes | Note |
|---|---|---|---|---|---|---|
| Night Freeze | 28 Nov 23:00 | 1,636 | 49.0 % | 18 / 0 | 1.8 K / 16 s / 24 | US 32 % / TR 16 % |
| Tutorial Jump | 29 Nov 01:00 | 1,396 | 57.8 % | 6 / +1 | 2.1 K / 17 s / 27 | best stayed % of the recent batch |

Reading (observations, not rules):
- Both inside or above the normal YT band after three weak ones (Save Point Keeper, Bridge Troll, Mimic Shop); both pushed on IG.
- Tutorial Jump (28 s, GPT-rules story) has the highest stayed % since Never Attack: short + tutorial trope everyone knows.
- 30 Nov decisions (Enes): no question at the end of the video any more (pinned comment only); one-word pop subtitles (Roblox-story style) from npc_line on.

## Update 1 Dec 2026 (07:12 snapshot) - Night Freeze + Tutorial Jump at ~3 days (files `1ara_YT` / `1ara_IG` in the same folders)

| Video | Len | YT views (30 Nov -> 1 Dec) | Last-48 h views | YT stayed | Likes / like rate | Subs | Watch h / avg | Top regions | IG |
|---|---|---|---|---|---|---|---|---|---|
| Night Freeze ("Why do NPCs stand still at night?") | 33 s | 1,636 -> 2.0 K | 875 | 49.1 % | 22 / 1.1 % | 0 | 5.7 h / ~10 s | US 36, TR 11, UK 4 | 1.8 K / 16 s / 24 likes / 1 save (flat since day 1) |
| Tutorial Jump ("Why do tutorials make you jump?") | 29 s | 1,396 -> 1.4 K | 261 | 58.4 % | 6 / 0.4 % | +1 | 4.8 h / ~12 s | US 35, TR 8, PH 8 | 2.1 K / 17 s / 27 likes (flat since day 1) |

Reading (observations, not rules):
- Night Freeze got a second push on YT (+~400 after 48 h) and sits clearly above the normal band; Tutorial Jump spiked in the first hours then went flat at the top of the band.
- The one with the BETTER stayed % (TJ 58 %) stalled, the one with more likes (NF 1.1 % vs 0.4 %) kept growing. One pair only, but likes/engagement may decide the second wave more than stayed %.
- Both retention curves start above 100 % (loop replays). IG: both stuck at their day-1 number, as always (pushed once, then flat).
- Night Freeze = NPC/night world rule; Tutorial Jump = tutorial rule. Both "Why do <game rule>?" -> format still holds.

Posted 30 Nov night (Enes): Wrong Item 30 Nov 22:00, NPC Line 1 Dec 01:00 (EN). Read them at 48 h (2-3 Dec morning). Slot test ends 2 Dec.

Posted 2 Dec ~12:00 TR (Enes): Quest Egg / "Why Can't You Drop Quest Items?" - the first LONG-FORM (16:9, 3:08) on the EN YouTube channel,
also on TikTok. Not a Short (horizontal). Read at 48 h (4 Dec) and ~7 days: views, avg view duration / % viewed, CTR, traffic sources.
Enes's expectation is low; it decides whether long-form continues. Decision 2 Dec: no more horizontal videos.

## Update 3 Dec 2026 - Loading Tips, Red Glow (2 Dec 15:30 snapshot), Wrong Item, NPC Line (3 Dec 07:35 snapshot), ~48-72 h
Folders `analysis 48 hours/loading tips|red glow|wrong item|npc line/` (files `2ara_*` / `3ara_*`). IG now shows the skip rate
("Geçme oranı") in the app insights.

| Video | Len | YT views | YT stayed | YT avg | Subs | Top region | IG views / avg / skip / like rate |
|---|---|---|---|---|---|---|---|
| Loading Tips ("Why do loading screens show tips?") | 34 s | **2,777** (band 350-940, still rising day 3) | **67.2 %** | 23 s | - | 13-17 y 37 %, 25-34 y 38 % | 2,112 / 19 s / **17.7 % (lower)** / **2.1 % (higher)**, 31 likes, 1 save |
| Wrong Item ("Why do heroes equip the wrong item?") | 19 s | 1.2 K (+423 vs band) | 60.2 % | 19 s (loops) | +1 | US 47.5 % | 2,214 / 12 s / 26.1 % (higher) / 1.1 % |
| NPC Line ("Why can't NPCs say anything new?") | 65 s | 878 (inside band) | 52.9 % | 35 s | +1 | US 54.3 % | 1,706 / 22 s / **30.1 % (higher)** / 0.8 % |
| Red Glow ("Why do bosses glow red before they attack?") | 31 s | 1.1 K (+319 vs band) | 49.8 % | 16 s | +1 | US 29.5 % | **1,115** / 12 s / 24.1 % (lower) / 0.7 % |

Retention read off the YT curves (approx., the curves start above 100 % because of replays, so compare the ratio 12 s / 3 s):

| Video | 3 s | 12 s | 12 s / 3 s | Where it falls |
|---|---|---|---|---|
| Loading Tips | ~111 % | ~79 % | **0.71** | smooth slope, no cliff |
| Wrong Item | ~121 % | ~86 % | **0.71** | 0-5 s, flat after the bread beat |
| NPC Line | ~100 % | ~65 % | 0.65 | 0:02-0:08 (baker / guard examples), slow bleed to 0:30 (45 %) |
| Red Glow | ~108 % | ~46 % | **0.43** | 0:03-0:12 = tiny master in the crystal + exposition lines |

Reading (observations, not rules):
- Median YT stayed: last 4 = 57 % vs the 6 before (Save Point .. Tutorial Jump) = 46 %. The opening fixes (spoken Why-do question,
  cover = question, trope in frame 1) are working.
- Loading Tips is the best video since Final Boss A: best stayed %, lowest IG skip, highest IG like rate, second wave on YT
  (views and daily stayed % kept rising for 3 days). Same pattern as Night Freeze (1 Dec): engagement -> second push.
- Red Glow: frame 1 = the white-sun shield wiping across the lens (the title promises a red glow, the frame shows a shield),
  then the biggest 3-12 s fall of the four. Weakest on IG too (1.1 K, the first "middle" IG result, 0.7 % likes).
- NPC Line: three villagers show the same rule (S2 baker 3.5-9, S3 guard 9-13, S4 mom 13-17.5) -> early bleed; 65 s is far above
  the 30-40 s story rule, and its IG skip rate is the highest of the four.
- Wrong Item + Loading Tips change the state by ~4 s (boss lowers the hammer at "Is that... bread?"; the bar jumps 12 -> 47 % and
  the hero appears at the door). Both also are comedy and short, so tone / length / early state change are confounded (n = 4).
- Codex analysis (3 Dec) checked against the briefs: all its scene claims are correct. Proposed test: the next new shorts show the
  first concrete consequence of the rule by 5 s, no second example of the same rule, exposition only after a visual payoff;
  judge YT stayed % + the 12 s / 3 s ratio (baseline 0.71 / 0.71 / 0.65 / 0.43) at 48 h.
- Already posted, built before this test (baseline, read at 48 h): Village Respawn, Boss Waits, Skeleton Archer (2 Dec).

## Update 5 Dec 2026 (13:36-13:41 snapshot, ~3 days) - Skeleton Archer + Village Respawn (baseline, built before the test)
Screenshots uploaded by Codex: `analysis 48 hours/skeleton archer/`, `analysis 48 hours/village edge/` (files `5ara_YT_*`, `5ara_IG_*`).
Retention values are read off the phone curves (+-3 points).

| Video | YT views | Stayed % | AVD / length | Ret. 3 s | 5 s | 10 s | 12 s | 12 s / 3 s | End | Subs | IG |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Skeleton Archer (33 s) | 3.1 K ("1.4 K above normal"), 10.0 h watch | **59.6 %** | 0:20 / 0:33 (61 %) | ~105 % | ~90 % | ~68 % | ~64 % | **0.61** | ~40 % | +4 | 2,261 views, skip 20.8 % (lower than typical), 0.9 % likes, AVD 19 s, 47 % at 0:27 |
| Village Respawn (37 s) | 1.1 K ("about normal"), 2.8 h | 49.3 % | 0:17 / 0:37 (46 %) | ~106 % | ~84 % | ~57 % | ~47 % | **0.44** | ~20 % | +1 | 183 views, skip 29.6 % (higher), 0 likes, AVD 9 s, 19 % at 0:16 |

Both audiences: men 93-100 %, USA first (46 % / 33 %), Philippines second, Canada third.

Reading (observations, not rules):
- Skeleton Archer = the best stayed % since Loading Tips, above the 57 % baseline; a smooth slope, no cliff, and a second YT push
  (views rose again after day 1). Frame 1 = the trope itself (skeleton + quiver, the knight with HP 1), the question is spoken.
- Village Respawn = a cliff between 0:03 and 0:12 (106 -> 47 %), the same shape as Red Glow (0.43). Its frame 1 is a villager
  walking AWAY with a suitcase (back to the lens), the trope (the dragon / the respawn) comes later. IG confirms (skip 29.6 %, 9 s AVD).
- Same lesson as Red Glow: when frame 1 does not SHOW the rule from the title, the 3-12 s window bleeds.
- Not in the screenshots: Tibs + Help Yourself (Enes, 5 Dec: both stuck near ~200 views, retention fell early). Ask for their
  Studio screens at 48 h (6-7 Dec) before drawing a conclusion.

## Update 6 Dec 2026 (12:08 snapshot, ~2.5 days) - Fast Travel ("Why do fights block fast travel?", 34 s, posted 3 Dec evening)
Screenshots: `analysis 48 hours/fast travel/` (files `6ara_YT_*`, `6ara_IG_*`). Built before the test, does not count in the six.

| Platform | Views | Swipe / skip | AVD / length | Likes | Top region | Note |
|---|---|---|---|---|---|---|
| YouTube | **116** ("724 below normal"), 17 engaged views, 16 unique viewers, 0.1 h, 0 subs | **stayed 11.9 %** (88.1 % swiped) | 0:19 / 0:34 | - | **Türkiye 93 %** | computer 16.8 % + tablet 8 % (odd for Shorts) |
| Instagram | 1,955 (1,337 viewers), 100 % non-followers, 94.7 % Reels tab | **skip 19.0 % (lower than typical)** | 20 s; 84 % at 0:03, ~54 % at 0:13, ~38 % at the end | 14 (1.0 %, higher) | US 53.3 %, CA 6.2, AU 4.5, UK 3.4, PH 2.8 | 0 shares / saves / comments |

Reading (observations, not rules):
- Same video, two results: on IG (US audience) it sits with the best group (skip 19.0 % vs Loading Tips 17.7 %, Skeleton Archer 20.8 %);
  on YT the first test batch was 93 % Turkish viewers and 88 % swiped. The ~17 people who did watch stayed 19 s of 34 s, same as IG.
  The YT retention curve rests on ~17 viewers (1 person = ~6 points): do not read its shape.
- Second clear case of "good on IG, dead on YT, YT audience = Türkiye" after Boss Skip (25 Nov, 22:00 slot, TR only, 120 views).
  Recent evening posts were all weak on YT (Fast Travel evening, Tibs 22:00, Gorm 21:00); Help Yourself (01:00) too, so not proven.
- Check next: top-region % of Tibs, Help Yourself, Gorm, Lost and Found. If the dead ones are TR-heavy and the living ones US, the
  seed audience (evening TR slot / first viewers from Türkiye) is the lever, not the content.

### Same snapshot - Lost and Found ("Why do games hide loot behind waterfalls?", 48 s, posted 4 Dec 01:00)
Screenshots: `analysis 48 hours/lost and found/` (`6ara_YT_*`, `6ara_IG_*`).

| Platform | Views | Swipe / skip | AVD / length | Likes | Top region |
|---|---|---|---|---|---|
| YouTube | **1.1 K ("about normal")**, 563 engaged, 529 unique, 4.1 h, 0 subs | **stayed 53.7 %** | 0:24 / 0:48 | - | **US 52.2 %**, CA 5, ID 5; men 100 % |
| Instagram | 428 (316 viewers) | **skip 30.4 % (higher)** | 17 s; ~50 % by 0:07, 31 % at 0:34 | 3 (0.9 %, average) | US 43.6 %, UK 6.9, TR 5.0 |

YT retention (approx.): 3 s ~115 %, 5 s ~98 %, 10 s ~68 %, 12 s ~60 % (12 s / 3 s = **0.52**), flat ~37-40 % from 0:22, end ~31 %.

**Fast Travel vs Lost and Found = a mirror pair (posted 6 h apart):**
- Instagram (no slot effect, 28 Nov) ranks the content: Fast Travel strong (skip 19 %), Lost and Found weak (skip 30 %; frame 1 = two
  figures in a forest, no waterfall / no loot, the same "frame 1 does not show the trope" lesson as Red Glow and Village Respawn).
- YouTube ranks them the other way: Fast Travel (evening, **TR 93 %**) dead at 116, Lost and Found (01:00, **US 52 %**) normal at 1.1 K.
- So on YouTube the seed region beat the content here. Together with Boss Skip (22:00, TR only, dead on YT, best on IG) that is 2 clear cases.
  The 27 Nov check (22 videos) found no slot effect, so this may be newer (the Turkish channel started ~26 Nov on the same phone / account?).
- Consequence for the six-short test: Gorm (#1) was posted 5 Dec 21:00; its 9.6 % stayed may be the seed region, not the rules.
  Need the top-region % of Gorm, Tibs (22:00) and Help Yourself (01:00) to confirm.

## Big picture, 6 Dec 2026 - all 46 English Shorts with YouTube numbers (12 Nov - 5 Dec)
Total ~46 K views, median 1.1 K, max 3.7 K (Final Boss A). Distribution:
- **5 above the band (1.9-3.7 K):** Final Boss A, Skeleton Archer, Loading Tips, Night Freeze, Never Attack. All "Why do <known game
  rule>?", boss / enemy / game-system lore, 30-37 s, the trope visible in frame 1, comedy tone.
- **23 in the test band (0.9-1.6 K) + 2 just under it:** YouTube's first test pool; the curve rises fast and goes flat.
- **16 dead (< 500):** 5 had good content (IG 1.6-2.0 K: Boss Speech, One Potion, Save Point Keeper, Bridge Troll, Fast Travel), ALL posted
  in the evening (18:46-23:01) and the ones with region data were TR-seeded; 8 were dead on IG too (content: Cabbage, Stolen Car, Dragon
  Taxes, 3 Knocks, Ragebait, Boss Wanted, Lighthouse, Wrong NPC); 3 unknown (Tibs, Help Yourself, Gorm).
- Stayed % vs views: >= 55 % stayed -> median 1.4 K (10 videos); 40-55 % -> 1.1 K (15); < 40 % -> 437 (19). Stayed % decides whether a
  video gets the ~1 K test, but even 64-69 % stayed did not get past ~3.7 K.
- What no video has: shares (~0), comments (~0), subscribers (~0-4 per video). 82-96 % new viewers each time: no returning audience.
- Production polish rose a lot since 18 Nov (HD figures, lip sync, FX, one take); the max did not. The best video is still an early,
  simple one. Views follow the idea + the first 2 s, not the polish.

**Enes, 6 Dec:** "every dead video had Turkish viewers" on YouTube -> confirmed from his side. Decisions -> briefs/CODEX_RULES.md section 8.

## Posted 4-5 Dec 2026 (Enes) - read at 48 h
- Tibs the Lamplighter ("Why do dungeons have lit torches?", 38.0 s): 4 Dec 22:00.
- Help Yourself (village loot, 37.5 s): 5 Dec 01:00. Neither counts in the six-short rules test below.
- Test #1 Not Past the Line / Gorm ("Why do enemies give up chasing you?", 47 s at 1x): 5 Dec 21:00. Early reading by Enes in chat (~1.5 h,
  5 Dec ~22:30): **170 views, stayed 9.6 %**, far under the 57 % baseline. Too early to judge (Final Boss B was ~0 on its first evening and
  recovered). Read again at 48 h, together with the 0:05 / 0:10 retention. If it stays low, look at the first 2 s first: the hook, and
  the length above the 40 s rule.
- Test #2 Ten Potions ("Why do dungeons have a shop before the boss?", v2, 42.7 s at 1.1x): 6 Dec 01:00. Read at 48 h.

## Visual storytelling test - the next six shorts (Codex proposal, Enes approved 4 Dec 2026; rules: briefs/CODEX_RULES.md section 7)
YouTube only (Instagram may be noted, never decides). One package test: judge the six as a group against the baseline (median stayed
of the last 4 before the test = 57 %); only differences > ~5-6 points count. After the 6th is read at 48 h: review the rules with Enes.

| # | Video | First visual gag | Views | Stayed % | Ret. 0:05 | Ret. 0:10 | AVD / length | IG note |
|---|---|---|---|---|---|---|---|---|
| 1 | Not Past the Line (Gorm) | | early: 170 @ 1.5 h | early: 9.6 % @ 1.5 h | | | | | posted 21:00 = evening slot, Enes 6 Dec: dead videos all TR-seeded -> likely slot-contaminated, judge with care |
| 2 | Ten Potions | | | | | | | |
| 3 | | | | | | | | |
| 4 | | | | | | | | |
| 5 | | | | | | | | |
| 6 | | | | | | | | |


## 8 Dec 2026 - Village Loot re-read + Gorm (Not Past the Line), from Enes's screenshots
| | Torches | Village Loot | Gorm |
|---|---|---|---|
| YT views | 335 | 267 (18 engaged) | 1.0K (350 engaged, 47 below normal) |
| YT Türkiye share | 41.5 % | 94.4 % | 36.1 % (US 24.9, PH 5.3) |
| YT stayed | 37 % | 5.6 % | 34.5 % |
| YT avg watch | 0:24 / 38 s | 0:11 / 38 s | 0:27 / 47 s |
| IG views | 2,071 | 2,336 | 2,410 |
| IG skip rate | 27.5 % | 21.4 % | 19.4 % |
| IG avg watch | 20 s | 22 s | 42 s / 47 s (replays) |
| IG likes / saves / shares | 33 / 0 / 0 | 32 / 1 / 0 | 35 / 1 / 0 |
- Village Loot has stalled (YT +1 view in a day, IG flat since day 1). IG views go flat after day 1 for every reel.
- Gorm: YT curve starts above 100 % (opening replayed = loop works), slides to ~33 % at the end, no cliff; IG ~50 % at the end, US 59 %.
- YT stayed % follows the Türkiye share again. Gorm is 47 s at 1x with spoken character lines and still won on watch time (one video, no rule change).
- 0 shares on all three: shares are the missing lever, not retention.

## 11 Dec 2026 - Skip Speech v2 (posted Tue 8 Dec 01:00), read at ~3 days from Enes's screenshots
Screenshots + Turkish note: `../analysis 48 hours/skip speech v2/` (11ara_YT_1..5 + 11ara_analiz.md).
First video built under the 7 Dec data rules (spoken title question at 0.1 s, throne + blinking [X] SKIP at frame 0, on-screen end question, loop, 30.6 s).

| | Torches | Village Loot | Gorm | **Skip Speech v2** |
|---|---|---|---|---|
| Length | 38 s | 38 s | 47 s | **31 s** |
| YT views | 335 | 267 | 1.0K | **1.0K** ("about the same as usual") |
| Engaged / unique viewers | - | 18 / - | 350 / 337 | **416 / 400**, watch time 3.7 h |
| Türkiye share | 41.5 % | 94.4 % | 36.1 % | **15.0 %** (US 16.4, UK 2.4) |
| Stayed | 37 % | 5.6 % | 34.5 % | **40.3 %** (59.7 % swiped) |
| Avg watch | 0:24 | 0:11 | 0:27 | **0:29 / 0:31 (~94 %)** |
| Curve end | - | - | ~33 % | **~82-85 %** |
- Curve: starts ~125 % (the opening is replayed = the loop works), reaches 100 % at ~0:08, then almost flat to ~82-85 % at 0:31. No cliff.
  Whoever stays watches to the end: the 31 s length, <= 0.15 s silences and the on-screen end question hold.
- The lever left is the first second: 59.7 % still swipe. Next improvements go to frame 0 + the first word, not the middle.
- Lowest TR share so far and the first video where the US beats Türkiye: stayed % still tracks the TR share (one video; the English
  video language + question title setup of 7 Dec looks right, keep it).
- 0 subs, 0 Hype, reach stuck in the ~1K test band again: good retention alone did not push it out. 100 % male; 97.7 % no captions, 2.3 % English.
- Next: add Boss Heal + Marcel 48 h reads to this table (does stayed stay > 40 % with TR share < 20 %?).

## 25 Dec 2026 - whole channel, 27 Nov - 24 Dec (YouTube Studio export `../analysis 48 hours/analiz.xlsx`)
YouTube only: no Instagram, no Türkiye share, no traffic sources, no retention curves in this file. Dates are Studio dates (US time).
Channel, 28 days: 56,928 views, 25,977 engaged, 192.3 h, +27 subs, 546 likes, 6 shares, 12 comments.

| Shorts posted | n | Median views | Median stayed | Median avg % watched | Under 400 views | Best | Subs |
|---|---|---|---|---|---|---|---|
| 27 Nov - 2 Dec | 12 | 1,265 | 52.6 % | 63 % | 0 | 3,209 | 12 |
| 3 - 10 Dec | 12 | 691 | 33.5 % | 55 % | 6 | 1,615 | 5 |
| 11 - 17 Dec | 7 | 1,766 | 53.3 % | 70 % | 0 | 3,008 | 4 |
| 19 - 24 Dec | 6 | 1,551 | 54.1 % | 70 % | 0 | 2,229 | 1 |

- The 3-10 Dec dip is over; no dead Short since 11 Dec. The ceiling is not broken: ~3.2K best, 92 % of engaged views come in the first 2 days.
- Views track stayed % (rank correlation 0.72 over 37 Shorts).
- 21-23 Dec A/B/C (one video each): cheese, no narrator 57.4 % stayed / 1,480 views; crouch, 18 s 54.0 % / 1,276;
  cliff, accusation opener 46.5 % / 1,274 (cliff only ~2 days old).
- Waterfall check (24 Dec): 59.2 % stayed, 81 % watched, 2,015 views, 38 likes (most in the table) after ~1 day. Re-read later.
- Long-form: Quest Items 2,295 views / 13.8 h / 36 % watched; Dungeon Night Shift 1,997 / 12.2 h / 25 %. Together 26 h = 14 % of watch time, 4 subs.
  Punch 1 view (90 impressions), Rainy Walk 0 views (288 impressions).
- Tone check (scripts of the 13 Shorts since 11 Dec): 4 direct "you" roasts 59.2 (waterfall) / 54.1 (helmet) / 47.1 (glass cannon) / 46.5 % (cliff) stayed, median 50.6;
  other 9 median 54.0. Harsh tone alone is not the lever. Waterfall adds an impact by ~1 s, a spoken why + answer, and a universal habit.

## 27 Dec 2026 - Barrel Fight early read, ~17 h (export `../analysis 48 hours/27.12.26.xlsx` + public vidIQ counts)
Not a 48 h read. The export has no stayed %, no Türkiye share, no retention curve, no Instagram.
- Posted 26 Dec 20:00 TR. 45 views at ~10 h, 92 at ~17 h, 1 like. Same age, same channel: dialogue 1,546 / prison 1,503 / cheese 1,339 / cliff 1,178 / crouch 1,127.
- Slot is not the difference: public timestamps show most Shorts since 10 Dec went out at ~20:00-21:15 TR (quicksave 3,008, escort 2,642, helmet 2,229 at 20:00).
- Avg watch per view (watch time / views): barrel 6.7 s = 23 % of 29 s. Waterfall 13.8 s = 44 %, helmet 37 %, cliff 31 %, fishing 23 % (769 views), potions 19 % (210 views). n = 89, rough.
- Opening vs Waterfall (hypotheses): the title question is never spoken; after the sword snaps (~0.4 s) the picture is nearly still until ~3 s; dark brown barrel on a dark brown room.
- To confirm: stayed %, Türkiye share, IG numbers at 48 h (28 Dec 20:00).
