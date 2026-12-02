# Quest Egg v3: narrator + merchant voice, cut to ~2:50 (2 Dec 2026, draft, waiting for Enes)

Enes (2 Dec, after v2): "is it going to stay silent?" + "the pace is very slow, I doubt viewers will like it".
Decided: narrator = Betül clone (the RESPAWN narrator Enes liked), merchant = Enes clone (Chatterbox 2b settings), knight stays silent.
Target 2:45-3:00 (v2 is 4:19). Merchant text boxes stay as his subtitles; the narrator gets a plain subtitle line at the bottom.
Turkish upload: Enes records the TR lines himself (the TR clone was too artificial, 26 Nov); TR text below.

Rules applied: hook + title in the first seconds, a new beat every 5-7 s, the narrator only names what is on screen,
lines flow (gaps 0.1-0.2 s, no chopped narration), no question at the end.

## Cut plan (new length per piece)

| piece | v2 | v3 | what goes |
|---|---|---|---|
| open | 10.4 | 10.4 | approved, unchanged |
| flash | 40.6 | ~22 | the slow approach + inspection, the long walk-away; one look-around |
| merchant | 50.0 | ~30 | "PLEASURE DOING BUSINESS", the knight's walk around, half of each hold |
| bird | 43.2 | ~28 | landing hold, shield draw, the long lower/offer |
| gate | 10.8 | 10.8 | approved, unchanged |
| after | 12.0 | ~6 | one tracker beat |
| span | 36.0 | ~22 | the test step, the shield look, the walk on the far bank |
| give | 32.4 | ~24 | the wait before QUEST COMPLETE, the helmet set-down |
| hatch | 15.0 | 15.0 | approved, unchanged |
| end | 9.0 | ~6 | shorter pull-back |
| total | 4:19 | ~2:54 | |

## Lines (N = narrator / Betül, M = merchant / Enes)

| # | where | who | EN | TR |
|---|---|---|---|---|
| 1 | open, egg snaps back | N | You can't drop a quest item. Every player knows that rule. | Görev eşyası atılamaz. Bunu her oyuncu bilir. |
| 2 | open, gate brake, title | N | But this quest item is an egg... and the city gate closes at sunset. | Ama bu görev eşyası bir yumurta... ve şehir kapısı gün batımında kapanıyor. |
| 3 | flash, the egg on the bridge, card | N | This morning he found it on a bridge. Return to owner. Owner: unknown. | Bu sabah onu bir köprüde buldu. Sahibine geri ver. Sahibi: bilinmiyor. |
| 4 | flash, sets it down, it returns | N | So he set it down and walked away. It didn't take the hint. | O da yere bıraktı ve yürüdü gitti. Yumurta bunu kabul etmedi. |
| 5 | NOW, two clicks | N | And now... it's knocking. | Ve şimdi... içeriden tıklıyor. |
| 6 | merchant arrives | M | Ah, there it is! My egg! | Aa, işte burada! Benim yumurtam! |
| 7 | | M | It rolled off my cart this morning. | Bu sabah arabamdan düşmüş. |
| 8 | handoff | M | I'll take it from here, sir. | Gerisini ben hallederim, efendim. |
| 9 | crate empty, egg back in the knight's hands | N | Quest items only stay with their real owner. | Görev eşyaları sadece gerçek sahibinde kalır. |
| 10 | the merchant opens the crate | M | ...It's a very loyal egg. | ...Çok sadık bir yumurta. |
| 11 | the shadow | M | Nope! | Yok, ben kaçtım! |
| 12 | the mother lands | N | The real owner had come looking. | Gerçek sahibi onu aramaya gelmişti. |
| 13 | calls + clicks | N | She called twice. The egg answered twice. | İki kez seslendi. Yumurta iki kez cevap verdi. |
| 14 | the offer, then the bell | N | One step from finishing the quest... and then the sunset bell rang. | Görevi bitirmeye bir adım kalmıştı... ve gün batımı çanı çaldı. |
| 15 | gate, before the turn | N | He could still make it inside. Alone. | Hâlâ içeri yetişebilirdi. Tek başına. |
| 16 | after, FAILED | N | Quest failed. But now he knew the owner. | Görev başarısız. Ama artık sahibini biliyordu. |
| 17 | span, the broken bridge | N | Her nest was across the old bridge. Half of it was gone. | Yuvası eski köprünün karşısındaydı. Köprünün yarısı yoktu. |
| 18 | shield laid over the gap | N | Good thing a knight's shield is basically a plank. | Neyse ki şövalye kalkanı aslında bir tahta. |
| 19 | give, he sets the egg down | N | You can't drop a quest item... | Görev eşyası atılamaz... |
| 20 | QUEST COMPLETE | N | ...but you can give it back. | ...ama sahibine geri verilebilir. |
| 21 | hatch, BABYSIT | N | Of course, in an RPG, every finished quest starts a new one. | Tabii, RPG'de biten her görev yenisini başlatır. |

The "...THE GATE OPENS AT DAWN, SIR!" line behind the gate stays a muffled text box (no voice) or becomes a muffled Enes line (cheap).

## v4 changes (2 Dec, Enes's notes on v3)

Changed lines: 2 -> "But this one is an egg. And the city gate closes at sunset." / "Ama bu bir yumurta. Ve şehir kapısı gün batımında kapanıyor."
3 -> "He found it on a bridge." / "Onu bir köprüde buldu." (the card lines are separate lines now, with pauses)
5 -> "...and it's knocking." / "...ve içeriden tıklıyor."

New lines (key in tools/tts/qe.py):

| key | where | who | EN | TR |
|---|---|---|---|---|
| 25 | open, the title card | N | Why can't you drop quest items? | Görev eşyaları neden atılamaz? |
| 21 | flash, << EARLIER THAT DAY | N | Earlier that day. | Aynı günün sabahı. |
| 23 | flash, the RETURN TO OWNER card | N | Return to owner. | Sahibine geri ver. |
| 24 | flash, OWNER: ??? | N | Owner... unknown. | Sahibi... bilinmiyor. |
| 22 | flash, >> NOW | N | Back to now. | Şimdiye dönelim. |
| 26 | merchant, the box after the crate | M | Pleasure doing business! | Sizinle iş yapmak bir zevkti! |
| 27 | bird, she flies off (THE OWNER LEFT THE AREA) | N | The owner flew off... and the gate was closing. | Sahibi uçup gitti... ve kapı kapanıyordu. |
| 28 | after, behind the shut gate (muffled) | M | The gate opens at dawn, sir! | Kapı şafakta açılır, efendim! |

The end is now a mirror of the cold open (no voice): he sets the chick down by the road, it snaps back - CANNOT DROP - and the reel loops to 0:00.
