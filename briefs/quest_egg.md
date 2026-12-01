# Görev Yumurtası

- **İngilizce başlık** · Why Can't You Drop Quest Items?
- **Format** · Insert Disc 2, PS1 görünümlü yatay 16:9 bölüm, hedef 5:10
- **Varlık sürümü** · v2

Şövalye sahipsiz sandığı bir yumurtayı alır. Görev eşyası, gerçek sahibine teslim edilene kadar her bırakışında eline döner. Şövalye kapanan şehir kapısına yetişmeye çalışır. Kapıdaki tüccar yumurtanın kendisine ait olduğunu söyler. Kırık köprünün karşısında ise yavrusunu arayan dev bir kaya kuşu belirir.

| Süre | Hikâye vuruşu |
|---|---|
| 0:00–0:08 | Şövalye yumurtayı atar, yumurta eline döner. `CANNOT DROP`. Kapı inmeye başlar ve köprüde dev bir gölge görünür. |
| 0:08–0:50 | Kısa geri dönüşte şövalyenin yumurtayı yol kenarından aldığını ve `RETURN TO OWNER` görevini görürüz. Şimdi kabuktan iki kısa tık gelir. |
| 0:50–1:40 | Tüccar yumurtayı kendi kasasına alır. Yumurta şövalyenin eline dönünce yalanı anlaşılır. |
| 1:40–2:35 | Kaya kuşu yaklaşınca şövalye kalkanını kaldırır. Anne iki kısa ses çıkarır. Kabuktan aynı ritimde iki tık gelir. Şövalye kalkanını indirir. |
| 2:35–3:35 | Kapıdan bir kişi hâlâ geçebilir. Şövalye içeri bakar, ardından yumurtayla geri döner. Kapı arkasından kapanır. |
| 3:35–4:45 | Kalkan, eksik tahtaların boşluğunu kapatır. Şövalye karşıya geçip yumurtayı anneye uzatır. Bu kez yumurta geri dönmez. `QUEST COMPLETE`. |
| 4:45–5:10 | Yavru açılan kabuktan çıkar ve yerdeki miğfere yerleşir. `NEW QUEST: BABYSIT` görünür. Şövalye miğferi kaldırır ve `ACCEPT`'e kendi basar. |

İki tık anında müziği aşağı çek. Kapıya girme fırsatı görünürken şövalyenin geri döndüğünü tek planda okut. Yumurta tesliminde el, yumurta ve gaga aynı kadrajda kalsın. Finalde oyunun kabul ettiği ilk teslim ile şövalyenin kendi seçtiği yeni görev birbirini tamamlıyor.

## Varlıklar ve önizleme

- `examples/quest_egg_assets.py` modelleri, setleri, HUD kartlarını ve varlık önizleme renderını içeriyor. Şövalye, miğferi ve Thornwood taş köprüsü güncel NightKit deposundan geliyor. Tüccar, anne kaya kuşu, yavru, yumurta, kasa, kalkan, şehir kapısı, kırık tahta geçit ve kaya terası bu paket için hazırlandı.
- `previews/` içinde 15 adet 1920×1080 referans PNG, toplu görünüm ve 12 saniyelik sessiz varlık testi var. Yeni kareler kapalı yumurtayı ve kapı mekanizmasını yakından gösteriyor. Hareket testinde mandal, tambur, zincir ve kapı tek iniş boyunca hareket ediyor.
- `knight(pose, helmet_on=False)` finaldeki miğfersiz halde kullanılabilir. `merchant(pose)` aynı NightKit poz sözlüğünü kullanır. Her ikisi de sözlüğe eklem konumlarını yazar.
- `rock_bird(base, yaw, turn=…, bow=…, call=…, wings=…, step=…)` anne kuşu yönetir. `chick(base, yaw, tilt=…, call=…, pop=…)` yavruyu yönetir. Konumlar metre, Y yukarı, modelin önü +Z. `turn`, `step` ve `tilt` radyan. `bow`, `call` ve `wings` 0–1 aralığında.
- `egg(center, opening=…)` için `0` kapalı, `0.04` civarı ilk çatlak, `0.9` civarı açık kabuk. Zemindeki sağlam yumurta merkezini `y=0.37` kullan. `hatch_layers(progress, center)` önce kabuğu açar, sonra yavruyu ortaya çıkarır. `helmet(center)` yerde açıklığı yukarı dönük miğferi üretir. `crate(base, opening=…)`, `shield(center, r=…)` ve `nest(base, radius=…)` ayrı eşyalardır.
- `gate_walls()` kuleyi ve kızakları, `gate(open_amount)` kapının ahşap gövdesini üretir. `gate_mechanism(open_amount, brake)` aynı açılma değerine göre zincirleri uzatıp kısaltır ve ortak tamburu döndürür. `1` açık, `0` kapalı. Deneme animasyonundaki `gate_position(progress)`, mandalı inişten önce açar ve sona yaklaşınca geri kilitler. `brake_grip(brake)` karakterin el hedefi için kullanılır.
- `stone_bridge()` ve `bridge_span(broken=True)` X ekseninde geçilir. Tahta geçidin boşluğu X=0 çevresinde. `gate_approach()`, `stream_banks()` ve `ridge()` diğer set parçalarıdır. Set parçalarının her biri kendi yerel koordinatlarında sahnelenmiştir.
- `quest_card(img, state)` kartları `return`, `cannot_drop`, `complete` ve `babysit` anahtarlarıyla çizer. `draw_scene(...)` temel 16:9 sahne renderıdır. `handoff(...)` teslim için başlangıç pozu ve kamera örneği sunar.

## NightKit'e ekleme

`quest_egg_assets.py` dosyasını deponun `examples/` dizinine kopyala. Şövalye ve taş köprü, mevcut örneklerin kaynak modellerini çağırır. Bu iki örneğin `tts/dt/script.json` ve `tts/fpo/script.json` zamanlama dosyaları yerinde olmalı. Paket, depoda mevcut olan NumPy, Pillow ve FFmpeg ortamıyla hazırlandı.

```powershell
python examples/quest_egg_assets.py --out out/quest_egg_assets
python examples/quest_egg_assets.py --out out/quest_egg_assets --motion
```

Paketi depo dışında çalıştırırken `NIGHTKIT_ROOT` değişkenine NightKit depo kökünü ver. Bölümün yeni planları için mevcut `sample()` sahnelerini referans alarak modelleri doğrudan çağırabilirsin.
