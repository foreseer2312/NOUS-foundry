# NOUS Fab V4：還缺的音樂與音效，提示詞清單

2026-12-24。**四首音樂 M1 到 M4 都到了，已放進遊戲，不用再生。** 只剩音效 E1 到 E5，有空再做，現在用程式合成的頂著，沒補也能玩。

## 一、現在用了什麼

| 放在哪裡 | 檔名 | 來源 |
|---|---|---|
| 序幕 | `mus_open` | The Threshold at Dusk，開頭 52 秒 |
| 查案的對話，兩首輪流 | `mus_case`、`mus_case2` | 星空閣樓 90 秒；Between the Pages（M2）90 秒 |
| 3 號機出事 | `mus_alarm` | Unfinished Inventory（M1），64 秒 |
| 第二案，沙之謎 | `mus_sand` | The Logic of Sand（M3），90 秒 |
| 照到灰塵的那一刻 | `mus_found` | The Last Hidden Key（M4），第 14.4 到 30.6 秒接上原曲的尾音，20 秒 |
| 九站的對話 | `mus_base` | V3 的 base，58 秒 |
| 九站的證明 | `mus_fan` | V3 的 fanfare，9 秒 |
| 案件本、下班 | `mus_night` | Open Books at Midnight，69 秒 |
| 拿到證明 | `mus_cert` | 乘風旅行，後段 33 秒 |
| V6 的開場影片、首頁轉盤、探索模式、展示廳 | `mus_hub`（只在 V6） | Unfinished Inventory（M1）原曲，從第 2 秒起，中段在拍點上重複一次，99 秒；開頭加 5 dB；低音落在影片第 8.7 秒「它來自一座平常進不去的工廠」 |
| 黃光區、長晶廠、礦場的底聲 | `amb_fab`、`amb_grow`、`amb_wind` | 程式合成 |
| 吹風、印晶片、清潔石、電話、爐子、3 號機 | `blow`、`print`、`stone`、`ring`、`fire`、`m3` | 程式合成 |
| 旋鈕、證據卡 | `dial`、`card` | 程式合成 |
| 答對、提示、結案章 | `ok`、`hint`、`stamp` | V3 的 X04、X05、X03 接 X02 |

剪輯設定在 `build/mix.py`。V3 還沒用到的：`theme`（序幕已經有曲子）、`focus`（作答時不放音樂）、`X08`（沒有對應的畫面）。

音樂只在劇情、過場和案件本播。計算、實驗、結案單、證明題都沒有音樂。

## 二、怎麼做、怎麼交

1. 開一個新對話，一次貼一段英文提示詞。生成工具用你平常做「M1與D1」那些曲子的就行。
2. 不滿意就再生一次，或在最後加一句想改的地方。
3. 下載成 **mp3**，檔案小於 10 MB。太大我這邊讀不到。
4. 檔名照下面寫的，放進「M1與D1」資料夾。跟我說一聲，我來剪、調音量、放進遊戲。

長度不用剛好，多的我會剪掉。

## 三、音樂四首（都到了，提示詞留著備查）

### M1　`mus_alarm`　3 號機出事

- **放哪裡**：第一天，走進黃光區，老 K 擋在 3 號機前面。
- **感覺**：有事發生了。緊，但不恐怖。
- **長度**：20 到 40 秒。

```
Instrumental underscore for a detective story set in a modern factory. Something has gone wrong and people are arguing about it. Low pulsing cello ostinato, soft muted piano notes, a light brushed percussion pattern, one unresolved chord at the end. Tense and curious, never scary. 90 BPM, D minor. Starts immediately with no long intro. 30 seconds. No vocals, no choir, no sirens, no ticking clock, no heartbeat, no big cinematic hits.
```

### M2　`mus_case2`　查案第二首

- **放哪裡**：和「星空閣樓」輪流播。查案有好幾天，只有一首會聽膩。
- **感覺**：安靜地想事情，有點頑皮。
- **長度**：80 到 100 秒，音量從頭到尾差不多。

```
Instrumental background music for a light mystery game where a curious newcomer collects clues. Warm fingerpicked nylon guitar, soft upright bass, occasional vibraphone, very light brushes. Thoughtful and slightly playful, with small question-like phrases. G minor, 76 BPM. Even volume from start to finish, no drops, no climax, plenty of space so people can read text over it. 90 seconds, starts right away. No vocals, no humming, no lead synth.
```

### M3　`mus_sand`　沙之謎

- **放哪裡**：第二案，石英礦場的炎叔、煉矽、長晶廠。
- **感覺**：開闊、溫暖、有手藝人的味道。和第一案聽得出不同。
- **長度**：80 到 100 秒。

```
Instrumental background music for the second chapter of a science mystery: an old craftsman at an open quartz quarry shows how sand becomes a perfect crystal. Kalimba and marimba over warm acoustic guitar, soft hand percussion, a slow low string pad. Open air, patient, handmade, quietly full of wonder. C major with gentle suspended chords, 84 BPM. Even volume, no climax, leaves room for reading. 90 seconds, starts right away. No vocals, no chanting, no ethnic stereotypes, no nature sound effects.
```

### M4　`mus_found`　找到了

- **放哪裡**：第三天，用強光照到台子上那一粒灰塵的那一刻。
- **感覺**：「啊，原來是這樣。」
- **長度**：8 到 15 秒，有清楚的結尾。

```
A short instrumental musical cue for the moment a detective finally spots the tiny clue. Begins with two seconds of a quiet held string note, then a rising celesta and harp figure opens into one warm major chord with soft strings, and rings out naturally. Delight and relief, small and intimate, not a fanfare. 10 seconds with a clear ending. No vocals, no drums, no brass, no cymbal crash.
```

## 四、音效五個（還缺，有空再做）

這些要像真的，放進遊戲前我會先查證、審過，再換掉合成的版本。
生成工具要選能做「音效」的。每個請生 2 到 3 個版本讓我挑。

### E1　`blow`　更衣室外的空氣浴塵室

```
Realistic sound effect, close perspective: a cleanroom air shower. Strong air jets switch on quickly, a steady broadband rush of air for two and a half seconds, then the jets stop, half a second of near silence, then one soft mechanical door-latch release. No alarm, no beep, no voice, no music. 4 seconds, mono.
```

### E2　`stone`　清潔石推過平台

```
Realistic sound effect, close perspective: a small, smooth, flat stone block pushed gently by a gloved hand across a hard polished flat surface, one single slow stroke. Quiet, dry, fine and even friction, no scratching, no squeak, no impact. 1 second, mono, no background noise, no music.
```

### E3　`amb_fab`　黃光區的底聲

```
Realistic seamless ambience loop: inside a semiconductor cleanroom. A steady, soft, broadband airflow from ceiling fan filter units, with a low constant hum of large enclosed machines in the distance. Perfectly even, no rhythm, no beeps, no alarms, no footsteps, no voices, no clanking, no vacuum-cleaner whine, no music. 30 seconds, start and end at the same level.
```

### E4　`amb_grow`　長晶廠的底聲

```
Realistic seamless ambience loop: a quiet industrial hall with a row of tall, sealed, electrically heated crystal-growing furnaces. Soft low electrical hum and gentle ventilation. Calm and even. Absolutely no fire, no flames, no roar, no steam, no hammering, no beeps, no voices, no music. 30 seconds, start and end at the same level.
```

### E5　`amb_wind`　石英礦場的風

```
Realistic seamless ambience loop: an open quartz quarry on a calm dry day, nobody working. Gentle wind moving across bare rock, slowly rising and falling. No machines, no explosions, no trucks, no birds, no water, no voices, no music. 30 seconds, start and end at the same level.
```

## 五、先不要生成的

這些查不到真實的聲音是什麼樣子，生了也沒辦法審，會教錯。

- 曝光機一發一發的「射擊聲」。真的光源每秒幾千次脈衝，數不出來。
- 爐子的火焰聲。長晶爐是用電加熱的。
- 天車的旋律、機台的警報、蒸餾塔、測試機、打線機。

如果你或認識的工程師能在廠裡錄到，那比生成的好。先確認公司允許錄音。

## 六、我怎麼驗收

- **音樂**：沒有人聲；一開始就有聲音；M2、M3 從頭到尾音量差不多；M4 有結尾。
- **音效**：和提示詞說的動作一樣；沒有多出來的嗶聲、人聲、音樂；循環的頭尾接得起來。
- **真實性**：E1 到 E5 都對照 `realism/evidence_sound.md` 再審一次，沒過就留著合成的版本。

## 七、合成音效的依據

- 黃光區：研究型無塵室實測 65 到 80 分貝，持續的風扇聲加低沉嗡嗡聲。遊戲裡刻意放得很輕。
- 浴塵室：吹完、停、等一下，門才解鎖。正常結束沒有警報。
- 長晶爐：電加熱，爐內是真空或惰性氣體，所以沒有火焰聲。
- 礦場的風、清潔石、電話鈴、3 號機旁的聲音：查無資料，依場景圖與動作推測，遊戲裡不說是真實錄音。

出處在 `realism/evidence_sound.md`，審計在 `realism/audit_sound_a.md`、`audit_sound_b.md`。
