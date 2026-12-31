# S1 證據包：工作站 u0 到 u4（2026-12-31）

範圍：`halls/semi/fab/u0.yaml` 到 `u4.yaml`。位置寫法「u4:55」＝`halls/semi/fab/u4.yaml` 第 55 行。只寫找到什麼，不判對錯。

**層級說明**

- 開頁：打開原頁或下載 PDF，在原文裡找到那一句。
- 摘要：只看到搜尋結果整理出的摘錄，沒有打開原頁。引用的英文是摘錄，下次要開頁核對。
- 卡片：用現成事實卡，沒有重查；只比對遊戲句子有沒有超出卡片。
- 重算：用程式算的。
- 查無：找過，沒有找到能對上的來源。
- 常識，未查。

## 一、和來源對不起來、超出卡片、或查無（S2 先看）

先列會影響學生答題的，再列其他。「內部」指遊戲自己的兩句話互相比。

| 編號 | 遊戲原句 | 另一邊原句 |
|---|---|---|
| U4-05 | u4:299-309「λ ＝ 193 nm，NA ＝ 0.93」「甲層週期 250 nm，乙層週期 200 nm。哪幾層印得出來？」正解「只有甲」；u4:55 線距 180 nm 整片空白；u4:252-255；u4:331-346（248 nm、NA 0.7、週期 310 nm「印不出來」）；u4:195-212。題目都沒寫「光直直照」 | 內部：u4:391「工程師靠斜著打光、修光罩，把界線再往下推」；u4:933「NA 0.93 時，半間距約 62 nm」（＝週期約 125 nm）。RIT（開頁）：「Physical diffractive laws describing a minimum pitch value as λ/2NA is the only real limitation to pitch.」照 λ/2NA 重算：193/0.93 → 104 nm；248/0.7 → 177 nm |
| U4-06 | u4:84「要救回圖案，有三條路」：線疏、短波長、大 NA | 內部 u4:391 還有「斜著打光」。維基 Off-axis illumination（開頁）：斜射使「all the diffraction orders from the mask are tilted」，高階光較可能進鏡頭 |
| U4-01 | u4:10「替一張新光罩找到印得出它的機台」；u4:19「新光罩到了。下午三點排機台」；u4:674 乾式／浸潤／EUV 三選一；u4:747；u4:863-866 | Reita 2006（開頁）：吸收層和抗反射層「vary depending on the wavelength for which the mask is fabricated, either 248 nm and above or 193 nm」；「The EUV mask … is not transmissive but reflective」。同為 193 nm 的乾式與浸潤式之間，有論文說 OPC 可以互轉（摘要，只講 NA 0.93） |
| U1-24 | u1:1481 選項「電壓降一成：6.4 降到約 5.2 W」；選了之後 u1:1488「5.2，還是超過 5。遊戲也會變慢。」 | 內部：u1:1048「時序過了，降電壓也不會拖慢節拍」；u1:984 代價欄「電晶體變慢，時序可能不過」；u1:988「趕不上就會算錯」。論文摘錄（摘要）：電壓降、頻率不變時「allowing timing violations (and therefore computational errors) to occur」 |
| U0-14 | u0:1000「做太陽能電池的，常用六個 9 到八個 9；做晶片的，要九個 9 到十一個 9。」「太陽能廠不買十一個 9，因為多出來的純度用不到。」 | RatedPower（開頁）：「Solar grade for multi-crystalline cells … (7N) to … (8N)」「Solar grade for monocrystalline cells (mono grade): 9N to 10N」「Electronic grade for semiconductors: 10N to 11N」。另一摘錄：PERC 電池需要「high quality, high-purity (11N) silicon」（摘要）。F-SEMI-0006 只有數字 6、8、9、11，沒有原句也沒有網址 |
| U0-15 | u0:1540「做到十一個 9，一千億個原子裡只剩 1 個雜質」；u0:1555「純到十一個 9，一片裡還是有幾十兆個外人」 | Bernreuter（開頁）：N 數「only refer to the purity regarding the concentration of dopants」「other impurities (carbon, oxygen, hydrogen and metals) are not taken into account」。直拉矽晶圓的氧約 2×10¹⁷ 到 2.2×10¹⁸ 個／cm³（專利，摘要）。重算：一片 12 吋 54.8 cm³，光是氧約 1.1×10¹⁹ 個以上。u0:82 有寫「只算會影響導電的那些」，u0:1540 到 1555 沒有 |
| U1-13 | u1:639-651、677、1343、1402 等：每一拍的切換比例多半取 0.1% 到 2%，沒有標教學值（u1:626 只標了電容 1 fF） | Harris 課本投影片（開頁）：邏輯「typically α ≈ 0.1」；例題「50M logic transistors … Activity factor = 0.1」「950M memory transistors … Activity factor = 0.02」。`teaching.yaml` S6 登記：「1 fF 與 1% 的切換比例這次沒查到來源」 |
| U2-07 | u2:392「熱要穿過封裝才散得掉，散得順不順，用熱阻 θJA 表示」；u2:1024「環境 ＋ 發熱 × θJA」；θJA 100 °C/W 是整站題目的條件，沒標教學值 | TI SLVA422（開頁）：RθJA 是「junction-to-ambient thermal impedance」。TI 其他文件（摘要）：版面好的電路板讓接面溫升少 32% 到 55%，即 θJA 也看電路板。`teaching.yaml` S7 登記的是 200 °C/W，不是 100 |
| U3-09 | u3:352「待機要關小十萬倍。算。」、u3:509「待機要關小 10⁵ 倍」是整站主數字，學生看得到的文字沒有標教學值（只有 u3:1 的程式註解寫「教學值」） | Alon 2011（摘要）：邏輯開關的 Ion/Ioff 約 10⁴ 到 10⁶。數字落在範圍內，差別在有沒有告訴學生 |
| U3-15 | u3:1054「量到最低約 6 mV」；u3:1308「量到最低約 6 mV（每 10 倍），比室溫的牆低得多」 | Si 等 arXiv 1704.06865（開頁）：「SSRev=52.3 mV/dec, SSFor=57.6 mV/dec」；5.6 出現在快速反向掃描的第二個局部最小值：「SSRev,min#2=5.6 mV/dec」，「associated with loss of capacitance matching at high speed」；「In slow sweep mode, no obvious second local minima」 |
| U4-02 | u4:30「光罩上的線從每 400 nm 一條，改成每 200 nm 一條」（開場猜題，在 u4:68「都換算成印在晶圓上的大小」之前） | ASML（v4 evidence_guide_a:45，開頁）：「4X reduction」。光罩上的實際週期是晶圓上的 4 倍 |
| U4-17 | u4:768「EUV 三個月後才有空，產品下個月試產」；正解 u4:772「浸潤式，線拆給兩張光罩」；u4:788「時間也趕得上」 | 查無改成雙重曝光要多久。找到的：eBeam Initiative 舊調查，光罩製作平均約 12 天（10／7 nm），28 nm 約 6 天（摘要）；論文說有些拆分衝突「can only be removed by layout modification」（摘要） |
| U1-23 | u1:1080「丙：關掉白工，剩 4.8 W，要多兩週驗證，時程來得及」；u1:21「我打到最後一關，手機燙到拿不住」（手機已在用） | 來源都把時脈閘控寫在 RTL 或合成階段插入，並需要等價驗證（摘要）。「兩週」查無；已經做出來的晶片能不能這樣改，查無直接說法 |
| U4-16 | u4:673、711：「乾式到 62 nm、浸潤式到 43 nm、EUV 到 13 nm」並排 | 重算：k₁ 都取 0.3 時，乾式 62.3、浸潤式 42.9、EUV（NA 0.33）12.3。13 是 ASML 規格值（F-SEMI-0016、0043），另外兩個是 k₁＝0.3 算出來的 |
| U4-18 | u4:714「乾式最便宜，排程也最鬆」；u4:697-699 浸潤式「機台較貴」 | 查無乾式和浸潤式的單台價格（查過 ASML 2025 年報財務章，只有整類營收增減）。EUV 較貴有來源：平均約 2.27 億歐元一台（摘要）；F-SEMI-0036 |
| U4-19 | u4:719「高階機台有多搶手？」「其他層用 NA 0.33 的 EUV、浸潤式或乾式」 | F-SEMI-0035：「to produce a subset of its Intel® Core™ Ultra Series 3 processors」；備註：這些層 NA 0.55 和 0.33 的機台都能做。卡片沒有「搶手」，也沒有其他層用哪種機台 |
| U4-22 | u4:1216「瑞利在問一個問題：望遠鏡為什麼分不開兩顆靠很近的星？他找到的界線……波長除以收光的能力」 | 瑞利 1879 原文（開頁）：標題「Investigations in Optics, with special reference to the Spectroscope」；文中有「resolving-power of a telescope on a double star」；同時寫「in 1823 Frauenhofer formulated the law of inverse proportionality」 |
| U4-04 | u4:43「印出來一片白」；u4:101「光夠、只是圖案不見，會是一片均勻的亮」，用晶圓來分辨 | 「0 階只帶平均」有來源（U4-03）。晶圓上看起來是一片白還是一片暗，和光阻正負型、劑量有關：查無直接來源；遊戲沒寫光阻是哪一型 |
| U0-17 | u0:856「一片測試晶圓直徑 180 mm」 | WikiChip 尺寸表（摘要）：50、75、100、125、150、200、300 mm，450 mm 未量產；沒有 180 |
| U0-18 | u0:12、1501-1506：收不收一箱晶圓，看標籤「九個 9」和這款晶片的摻雜量 | 晶圓商品規格用摻質種類和電阻率標示，例如「p-type boron … 0.01 – 0.02 Ω-cm」（摘要）。用「幾個 9」標示的來源都在講多晶矽原料 |
| U3-04 | u3:78「越冷，牆越矮」；u3:268-278「冷到很低的溫度」，每 10 倍要改的電壓變小 | Beckers／Bohuslavskyi（摘要）：低於某個溫度後，擺幅「saturates to a value that is independent of temperature」，28 nm FD-SOI 約 35 K。遊戲最低只舉到 77 K |
| U3-14 | u3:979「助聽器想降到 0.38 V」 | onsemi 助聽器晶片（摘要）：電池端工作電壓 0.9／1.25／1.98 V（最小／典型／最大）。核心電壓能不能到 0.38 V，查無 |
| U2-12 | u2:145「拿起來沉沉的，插著就溫溫的」的老式轉接器，用串聯電晶體穩壓，「所以常要配一大片金屬散熱片」 | TDK（摘要）：「the transformer in a linear power supply is inevitably large and heavy」。沉是因為變壓器，遊戲沒有提到 |
| U4-15 | u4:706「一顆晶片有幾十層，大部分的層線很粗，用舊機台就印得好」 | 專利（摘要）：「15-30 lithography layers, of which 2-6 may be considered to be critical」（舊製程）。現在先進製程的比例查無 |
| U4-26 | u4:1205「45 離極限最近，餘裕最小，所以先糊」 | 查無同一片晶圓上三種線寬並列的數據（v4 evidence_1-3_1-4 A 節也註明沒取得）；`teaching.yaml` S11 登記為示意模型 |
| U0-12 | u0:542 手機螢幕相鄰畫素亮度不同，歸因到「晶界數量和位置不同」 | 專利（摘要）只說 LTPS 電晶體的臨界電壓、遷移率不均勻；直接講晶界數量的句子查無 |
| U0-20 | u0:905 起，廠規要雜質至少比摻雜少 10 倍 | 業界對應數字查無；遊戲寫成廠規 |
| U2-09 | u2:457 車內曬到 70 °C，行車記錄器自己關機 | 找到的是儀表板表面平均 68.9 °C、機型上限約 55 到 70 °C（摘要）；車內空氣到 70 °C 查無 |

## 二、u0 入門：從沙子到晶圓

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| U0-01 | u0:66 | 沙子主要成分是二氧化矽，高溫去氧得粗矽，再提煉、拉棒、切片、磨亮 | TU Delft 教材 https://ocw.tudelft.nl/wp-content/uploads/solar_energy_section_12_1.pdf | 冶金級矽「is around 98%」；再上一級「is called polysilicon」 | 開頁 |
| U0-02 | u0:66 | 純矽在室溫下幾乎不導電；磷、硼是摻質 | 無 | 無 | 常識，未查 |
| U0-03 | u0:75、917、1269、1283 | 矽每立方公分約 5 × 10²² 個原子；晶胞 0.543 nm、8 個原子 | F-SEMI-0029；重算 2.33/28.09×N_A＝4.995×10²²，8/a³＝4.994×10²² | 「Lattice constant: a=0.543 nm」 | 卡片、重算 |
| U0-04 | u0:78-81、917-931 | 6N 約 5×10¹⁶、8N 5×10¹⁴、9N 5×10¹³、10N 5×10¹²、11N 5×10¹¹ | 重算 5×10²²÷10ᴺ | 一致 | 重算 |
| U0-05 | u0:77 | 刻意摻雜（這一站取）10¹⁵ 到 10¹⁶ | 無 | 有標「這一站取」 | 未查 |
| U0-06 | u0:82 | 9N 大約每 10⁹ 個原子有 1 個雜質；只算會影響導電的那些 | Bernreuter https://www.bernreuter.com/newsroom/polysilicon-news/article/a-silicon-purity-of-12n-only-exists-in-the-world-of-marketers/ | 「they only refer to the purity regarding the concentration of dopants」 | 開頁 |
| U0-07 | u0:83、102、204-220 | 同一批 9N：摻 10¹⁵ 差 20 倍、摻 10¹⁴ 差 2 倍；11N 對 10¹² 差 2 倍 | 重算 | 20、2、2 | 重算 |
| U0-08 | u0:106 | 80 億人裡外人 8 個；10¹⁵ 約 5,000 萬個矽原子放 1 個 | 重算 | 8；5.0×10⁷ | 重算 |
| U0-09 | u0:329-345、438、510 | 多晶有晶界，晶界上電性不同 | TU Delft 同上 | 「many small crystalline grains, with random orientations. Between these grains grain boundaries are present.」 | 開頁 |
| U0-10 | u0:347、523 | 提煉出的極純原料本來就是多晶矽；用單晶晶種往上拉 | TU Delft、Bernreuter 同上 | 原料稱 polysilicon | 開頁；拉晶為常識，未查 |
| U0-11 | u0:371 | 藍色碎花的太陽能板是多晶矽的晶粒 | TU Delft 同上 | 「monocrystalline silicon wafer has one uniform color, in multicrystalline silicon, the various grains are clearly visible for the human eye」 | 開頁 |
| U0-12 | u0:527-542 | 手機螢幕的多晶矽薄膜，相鄰畫素亮度不同，因為碰到的晶界不同 | US 9972248 等專利 | 「LTPS TFTs … usually have nonuniformity on electrical parameters such as threshold voltage, mobility」；沒有直接寫晶界數量 | 摘要 |
| U0-13 | u0:576-852（關 0103 全部算式） | 莫耳、質量、體積換算 | 重算，見第七節 | 全部一致 | 重算 |
| U0-14 | u0:1000 | 太陽能 6 到 8 個 9；晶片 9 到 11 個 9；太陽能廠不買 11 個 9 | https://ratedpower.com/glossary/polysilicon/ ；F-SEMI-0006 | 見第一節 | 開頁 |
| U0-15 | u0:1540-1555 | 十一個 9 只剩一千億分之一的雜質；一片剩 27 兆個 | Bernreuter 同上；US 4344815、US 11124893 | 見第一節。27 兆重算一致 | 開頁、摘要、重算 |
| U0-16 | u0:628、683、764、1390 | 6 吋 675 μm、8 吋 725 μm、4 吋 525 μm、12 吋 775 μm；8 吋約 53 g、1.1×10²⁴ 個、一秒一億要三億多年 | F-SEMI-0030（725、775）；重算 53.07 g、1.138×10²⁴、3.6 億年 | 「725μm 20μm 775μm 20μm」 | 卡片、重算；675、525 未查 |
| U0-17 | u0:856 | 測試晶圓直徑 180 mm | https://en.wikichip.org/wiki/wafer_size （開頁失敗 503） | 見第一節 | 摘要 |
| U0-18 | u0:12、1501-1506 | 進料看九個 9 的標籤 | https://svmi.com/wp-content/uploads/2021/01/SV029.pdf | 見第一節 | 摘要 |
| U0-19 | u0:683 | 53 g 差不多是一顆雞蛋 | 無 | 無 | 常識，未查 |
| U0-20 | u0:905-1210（關 0104 全部） | 廠規「至少少 10 倍」；倍數與等級選擇 | 重算；「10 倍」是故事廠規，查不到業界對應數字 | 倍數與正解一致 | 重算 |
| U0-21 | u0:950 | 越純越貴 | 無 | 無 | 常識，未查 |
| U0-22 | u0:1240-1268 | 差 28 倍是忘了除原子量，5.4 倍是乘除弄反 | 重算 2.33²＝5.43 | 一致 | 重算 |
| U0-23 | u0:1344-1361、1390-1409、1441-1448 | 找錯題的正解 | 重算 | 5 cm³＝11.65 g；4.54 莫耳＝2.74×10²⁴；0.166 莫耳＝1.0×10²³（整塊） | 重算 |
| U0-24 | u0:1525-1536 | 6N、9N、11N 三箱，6N 被退 | 重算 5×10¹⁶ 比 10¹⁵ 多 | 一致 | 重算 |
| U0-25 | u0:1541 | 到 2026 年，電子級矽一般說九個 9 到十一個 9 | RatedPower、Bernreuter 同上；F-SEMI-0006 | 「Electronic grade for semiconductors: 10N to 11N」；「more realistic is a level of 11N」；另有摘錄寫 9N 到 11N | 開頁、摘要 |

## 三、u1 數位 IC

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| U1-01 | u1:66-77、1399 | 充電時一半變熱一半存進電容，放電時存的也變熱；CV² 是從電源拿的 | Harris 第 7 講 https://pages.hmc.edu/harris/class/e158/lect7-power.pdf | 「Half the energy from VDD is dissipated in the pMOS transistor as heat, other half stored in capacitor」 | 開頁 |
| U1-02 | u1:66 | 這一站的「切換一次」指充電一次或放電一次 | 遊戲自訂定義，已寫明；½CV² 相符 | 無 | 重算 |
| U1-03 | u1:78、115 | 關掉沒事做的電路的時脈，叫時脈閘控 | Harris 同上 | 「The best way to reduce the activity is to turn off the clock to registers in unused blocks」 | 開頁 |
| U1-04 | u1:79 | 電晶體關著也漏電，這一站先不算 | F-SEMI-0048 | 有寫明簡化 | 卡片 |
| U1-05 | u1:92 | 手機放口袋發燙，常是背景程式 | 無 | 無 | 常識，未查 |
| U1-06 | u1:138-286（關 0201 全部） | 白工比例算功耗 | 重算 | 一致 | 重算 |
| U1-07 | u1:36、316-340 | E＝½CV²；0.9 倍剩 0.81 | 重算 | 一致 | 重算 |
| U1-08 | u1:351-558 | 5% 對 8%、15% 對 20%、1.1²×0.9 等比較 | 重算 | 9.75% 比 8%；27.8% 比 20%；1.089 | 重算 |
| U1-09 | u1:392 | 1971 年 4004 有 2,300 個電晶體；100 億是四百多萬倍 | F-SEMI-0002；重算 435 萬倍 | 一致 | 卡片、重算 |
| U1-10 | u1:562 | 閃光燈電容充飽 300 V | 無 | 無 | 未查 |
| U1-11 | u1:596 | 加速模式特別燙，電壓高是原因之一 | 重算能量比 1.27、1.65 | 機制和 U1-07 相同 | 重算 |
| U1-12 | u1:626 | 電容取 1 fF（教學值） | `teaching.yaml` S6 | 有標教學值 | 重算 |
| U1-13 | u1:646-651、772、901、925 | 切換比例 0.1% 到 2% | Harris 同上 | 見第一節 | 開頁 |
| U1-14 | u1:654、1248 | 手機晶片幾瓦，筆電幾十瓦，伺服器幾百瓦 | 南安普敦大學 https://eprints.soton.ac.uk/439709/1/tus_accepted_paper.pdf （開頁 403）；Intel；AMD EPYC 9005 datasheet | 手機可持續約 3.5 W，短時可超過 7 W；筆電 15 到 45 W（加速到 115 W）；EPYC 9965 為 500 W | 摘要 |
| U1-15 | u1:661-665、717 | 平板 2.6 W；190 億個全切換約 14,000 W | F-SEMI-0001；重算 2.59 W、13,965 W | 卡片：Apple 發表會影片，沒有文字原句。遊戲寫「Apple 說」 | 卡片、重算 |
| U1-16 | u1:720-942（關 0203 全部） | 功耗計算 | 重算，見第七節 | 一致 | 重算 |
| U1-17 | u1:667-715 | 0.75 V 還不夠，要把切換比例降下來 | 重算 0.75 V、0.1% → 5.625 W | 一致 | 重算 |
| U1-18 | u1:984、988 | 降電壓，電晶體變慢，趕不上就算錯，叫時序不過 | arXiv 2511.23203 | 「lowering the supply voltage results in inflated critical path delays」 | 摘要 |
| U1-19 | u1:989、1026 | 電壓不動時，降時脈只減次數 | Harris 同上（P＝αCV²f） | 一致 | 開頁 |
| U1-20 | u1:1003 | 省電模式多半壓低處理器的時脈，順便停動畫和背景 | Apple https://developer.apple.com/library/prerelease/ios/documentation/Performance/Conceptual/EnergyGuide-iOS/LowPowerMode.html ；三星客服頁 | Apple：「Reduce CPU and GPU performance」「Pause discretionary and background activities」（開頁）；三星：「Limit CPU speed to 70%」（摘要） | 開頁、摘要 |
| U1-21 | u1:994-1203 | 限制、預算、代價的選擇題 | 重算 4.8、4.9、56.25、54.2、6.48 W；0.33 | 正解一致 | 重算 |
| U1-22 | u1:1232-1469（關 0205 全部） | 找錯題 | 重算 | 一致 | 重算 |
| U1-23 | u1:1080、1479 | 多兩週驗證 | Berkeley EECS-2017-122；US 9934342 | 見第一節 | 摘要、查無 |
| U1-24 | u1:1481、1488 | 電壓降一成，遊戲也會變慢 | 內部；arXiv 2511.23203 | 見第一節。6.4×0.81＝5.18 一致 | 重算、摘要 |
| U1-25 | u1:1498-1507 | 4.8 W 再降一成電壓約 3.9 W | 重算 3.888 | 一致 | 重算 |
| U1-26 | u1:1261、1512 | 蘭道爾 1961 年提出、2012 年量到，隔五十一年 | F-SEMI-0018、0019 | 「mean dissipated heat saturates at the Landauer bound」 | 卡片 |
| U1-27 | u1:1512-1527 | 300 K 下限 2.87×10⁻²¹ J；切換能量約 11 萬倍 | F-SEMI-0015；重算 2.871×10⁻²¹、11.15 萬倍 | 一致 | 卡片、重算 |

## 四、u2 類比 IC（電源）

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| U2-01 | u2:62-63 | LDO 串一顆電晶體，發熱＝壓差 × 電流，自己用的電流忽略 | TI SLVA422 https://ti.com/lit/SLVA422 | 「PD = (Vin – Vout) × Iout + Vin × Iq」 | 開頁 |
| U2-02 | u2:60、71-79 | 壓差 1.7、5.7、8.7 V；多約 5 倍 | 重算 5.12 倍 | 一致 | 重算 |
| U2-03 | u2:80 | 換一顆別牌的 LDO，熱一樣多；輸入要留 0.3 V（這一站取） | TI LP2981A 文件 | 「For the lowest power dissipation use the minimum input voltage required for correct output regulation.」 | 摘要 |
| U2-04 | u2:98-344（關 0301 全部） | 前後電流、壓差、發熱比較 | 重算 | 0.35 比 0.51 W；7 倍；1.2 W；1.39 倍；0.246 W | 重算 |
| U2-05 | u2:375-391 | 效率 ≈ Vout ÷ Vin：66%、37%、28% | 重算 | 一致 | 重算 |
| U2-06 | u2:392 | 接面溫度＝環境＋發熱 × θJA | TI SLVA422 同上 | 「TJ = TA + RθJA × PD」 | 開頁 |
| U2-07 | u2:392、1024 | θJA 只講封裝；整站取 100 °C/W | TI SLVAE85 等 | 見第一節 | 開頁、摘要 |
| U2-08 | u2:393 | 很多晶片的接面上限訂在 125 °C，這一站也取這個數 | TI LDO 文章 | 「anywhere between -40°C to 125°C」 | 摘要 |
| U2-09 | u2:457 | 行車記錄器夏天在車上自己關機；車內曬到 70 °C | Wolfbox、Nexar 等廠商文章 | 儀表板表面平均 68.9 °C；上限 55 °C 的機型常在夏天關機。車內空氣到 70 °C 的可靠來源查無 | 摘要 |
| U2-10 | u2:705、713-721 | Buck 效率常取 90%（教學值），多一顆電感、有漣波 | TI SSZT239；TDK | 每個 DC/DC 都在切換頻率上有漣波；切換式效率 85% 到 95% | 摘要 |
| U2-11 | u2:723、936 | 先 buck 再接 LDO，又涼又乾淨 | TI SSZTD54、SSZT239 | 敏感類比電源常加 LDO 或濾波器 | 摘要 |
| U2-12 | u2:145 | 老式轉接器沉沉的、溫溫的 | https://www.tdk.com/en/tech-mag/power/02 | 見第一節 | 摘要 |
| U2-13 | u2:736、785 | 切換式電源每秒開關幾萬次以上，AM 收音機聽得到雜音 | ARRL https://www.arrl.org/news/switching-power-supplies-a-more-common-noise-source-than-power-lines-arrl-lab-manager-says ；ARRL 站上的 KM4LHZ 簡報 | 「15-50 kHz」；AM 收音機可用來找干擾源 | 摘要 |
| U2-14 | u2:408-676（關 0302 全部） | 接面溫度與最大電流 | 重算 | 一致 | 重算 |
| U2-15 | u2:738-980（關 0303 全部） | 選 LDO、buck 或接力 | 重算 | 門鈴 41 mW；132.65 °C；160.4、161.6、55.4 °C；132 °C；228 °C | 重算 |
| U2-16 | u2:1009-1260（關 0304 全部） | 效率、發熱、溫升的找錯題 | 重算 | 一致 | 重算 |
| U2-17 | u2:1050 | 10 °C＝50 °F、20 °C＝68 °F，溫度不能直接講幾倍 | 重算 | 一致 | 重算 |
| U2-18 | u2:1268、1288-1292 | 135.5 °C；改 5 V 後剩約三成 | 重算 135.5；1.7÷5.7＝0.298 | 一致 | 重算 |
| U2-19 | u2:1303 | 1928 年強生在貝爾實驗室量到，奈奎斯特算出大小 | F-SEMI-0020 | 「In 1928, J. B. Johnson showed experimentally」；卡片備註：奈奎斯特當時在 AT&T，遊戲只說強生在貝爾 | 卡片 |
| U2-20 | u2:1303-1318 | √(kT÷C)；64 ÷ √C μV；25 pF 約 12.8 μV | F-SEMI-0032；重算 1 pF 64.4 μV、25 pF 12.87 μV | 一致 | 卡片、重算 |
| U2-21 | u2:1304 | 波茲曼常數 2019 年起是定義值 | F-SEMI-0015 | BIPM SI 手冊第 9 版 | 卡片 |

## 五、u3 元件

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| U3-01 | u3:34、64 | 電子靠熱翻過堤防；越熱漏越多 | F-SEMI-0048 | 「higher temperature increases the leakage power exponentially」 | 卡片 |
| U3-02 | u3:65、391、454 | 300 K 每 10 倍 59.5 mV；k＝8.617×10⁻⁵ eV/K | F-SEMI-0015、0032；重算 59.53 | 一致 | 卡片、重算 |
| U3-03 | u3:85-90 | 77 K 約 15、400 K 約 79 mV | 重算 15.28、79.37 | 一致 | 重算 |
| U3-04 | u3:78、268 | 越冷，牆越矮 | arXiv 1903.05409、1811.09146 | 見第一節 | 摘要 |
| U3-05 | u3:91、264 | 閘極包緊只能靠近牆，不能低於它 | arXiv 1903.05409 | SS(300 K)＝60 mV/dec 對應 m＝1 | 摘要 |
| U3-06 | u3:147 | 2022 年三星 3 奈米用環繞式；台積電 2025 年第四季量產的 2 奈米用奈米片 | F-SEMI-0022 | 「started initial production of its 3-nanometer (nm) process node applying Gate-All-Around」 | 卡片 |
| U3-07 | u3:95-344（關 0401 全部） | 按絕對溫度比例換算 | 重算 | 一致 | 重算 |
| U3-08 | u3:374-672（關 0402 全部） | 開關比、關緊電壓、剩下的電壓；u3:392 寫明「這是簡化的估算」 | 重算 | 340 K、10⁵ → 337.3 mV；其餘一致 | 重算 |
| U3-09 | u3:352、509 | 待機要關小十萬倍 | https://e3s-center.berkeley.edu/wp-content/uploads/2017/07/Alon_Berkeley_Symposium_2011.pdf | 見第一節 | 摘要 |
| U3-10 | u3:701-717 | 切換耗電和電壓平方成正比：73%、51% | 重算 73.5%、51.0% | 一致 | 重算 |
| U3-11 | u3:719、737 | 只是做小，牆不動，可能漏更多 | 無 | 無 | 常識（短通道效應），未查 |
| U3-12 | u3:742-996（關 0403 全部） | 降電壓的判斷題 | 重算 | 剩 180、150 mV；每截 67.5 mV；(0.45/0.65)²＝0.479 | 重算 |
| U3-13 | u3:800 | 2011 年英特爾發表鰭式電晶體，2012 年上市，三面包住 | F-SEMI-0021 | 「entered high volume production in 2012」；卡片備註有 2011、2012 兩種寫法 | 卡片 |
| U3-14 | u3:979 | 助聽器降到 0.38 V | https://www.onsemi.com/download/data-sheet/pdf/e8510-d.pdf | 見第一節 | 摘要、查無 |
| U3-15 | u3:1054、1308 | 普渡 2017 年負電容電晶體最低約 6 mV | F-SEMI-0023；https://arxiv.org/pdf/1704.06865 | 見第一節 | 卡片、開頁 |
| U3-16 | u3:1025-1262（關 0404 全部） | 找錯題 | 重算 | 270 K 牆 53.6；71.4；400；116.8；1.3 倍 | 重算 |
| U3-17 | u3:1290-1302 | 門高 337 mV 不變，300 K 到 340 K，漏電約 4.6 倍 | 重算 458,512÷98,926＝4.63 | 一致；和 `teaching.yaml` S12（每 18 度兩倍 → 4.7 倍）相近 | 重算 |
| U3-18 | u3:1307 | 能量越高的粒子越少；工程師叫它「波茲曼暴政」 | 無 | 無 | 常識，未查 |
| U3-19 | u3:1312-1322 | 放大 A 倍，每 10 倍變成 59.5÷A | 重算 23.8 | 一致 | 重算 |

## 六、u4 微影

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| U4-01 | u4:10、19、674、747、863 | 新光罩到了，再從乾式、浸潤、EUV 選機台 | Reita，C. R. Physique 7 (2006) https://comptes-rendus.academie-sciences.fr/physique/item/10.1016/j.crhy.2006.10.006.pdf ；乾濕機台 OPC 互轉見 SPIE 6154 | 見第一節 | 開頁、摘要 |
| U4-02 | u4:30 | 光罩上的線每 400 nm 一條 | v4 evidence_guide_a:45（ASML NXT:1980Di） | 見第一節 | 開頁（先前） |
| U4-03 | u4:66、83 | sinθ＝λ÷p；斜射光出鏡頭後只剩平均亮度 | https://en.wikipedia.org/wiki/Off-axis_illumination | 「the 0th diffraction order only contains the average of the photomask pattern」 | 開頁 |
| U4-04 | u4:43、101、241 | 一片白、一片均勻的亮 | 查過 zero order、positive resist、dose to clear | 見第一節 | 查無 |
| U4-05 | u4:55、144、195、252、299、331 | 週期小於 λ÷NA 就印不出來 | RIT SPIE 5040-36 https://rit.edu/~w-lithography/research/imagetheory/SPIE_5040-36_full.pdf | 見第一節 | 開頁、重算 |
| U4-06 | u4:84 | 救回圖案有三條路 | 同 U4-03 | 見第一節 | 開頁 |
| U4-07 | u4:70-82、102-108 | sinθ 0.32、0.48、0.77、0.62 | 重算 | 一致 | 重算 |
| U4-08 | u4:146 | 2002 年林本堅主張 193 nm 加水取代 157 nm；等效波長約 134 nm | F-SEMI-0024；重算 193/1.44＝134.0 | 「The effective wavelength in water at 193nm becomes 193/1.44 or 134nm」 | 卡片、重算 |
| U4-09 | u4:387-390 | KrF 0.80 → 310 nm；ArF 乾式 0.93 → 208 nm | F-SEMI-0042、0043；重算 310、207.5 | 一致；這裡有寫「光直直照」 | 卡片、重算 |
| U4-10 | u4:391 | k₁ 理論上最低 0.25；這一站取 0.3，教學用 | F-SEMI-0043 | 「the theoretical optical resolution half-pitch lower limit for k1 is 0.25」 | 卡片 |
| U4-11 | u4:426、435 | 乾式最高 0.93，超過要加水 | F-SEMI-0043（ArF 乾式 NA 0.93）、0041 | 卡片有 0.93 機型；「最高就是 0.93」沒有原句 | 卡片 |
| U4-12 | u4:437 | 2006 年第一台量產浸潤式；2007 年 NA 1.35；62 → 43 nm，細三成 | F-SEMI-0033；重算 31% | 「in 2006 the first volume production machine for immersion」 | 卡片、重算 |
| U4-13 | u4:440-656（關 0502 全部） | 半間距與 NA 計算 | 重算 | 一致 | 重算 |
| U4-14 | u4:686、788、860、913 | 拆成兩張光罩，每張線距變兩倍；代價是多曝一次、要對準 | cerc.utexas.edu C133 等 | 「LELE needs two exposures, two masks, two etches」 | 摘要 |
| U4-15 | u4:706 | 一顆晶片幾十層，大部分的層用舊機台就印得好 | 專利與產業文章 | 「15-30 lithography layers, of which 2-6 may be considered to be critical」（舊） | 摘要 |
| U4-16 | u4:673、711、746 | EUV 到 13 nm，和 62、43 並排 | F-SEMI-0016、0043 | 見第一節 | 卡片、重算 |
| U4-17 | u4:768-788 | 下個月試產，拆兩張來得及 | https://semiengineering.com/survey-optimism-grows-for-euv | 見第一節 | 摘要、查無 |
| U4-18 | u4:697-705、714 | 乾式最便宜，浸潤式較貴，EUV 最貴 | ASML 2025 年報財務章；F-SEMI-0036 | 見第一節 | 開頁、查無 |
| U4-19 | u4:719 | 英特爾用 NA 0.55 量產，只用在部分層 | F-SEMI-0035 | 見第一節 | 卡片 |
| U4-20 | u4:743、847 | 光源變亮只是曝得快，不會變細 | F-SEMI-0044 | 「in as short a time as possible」 | 卡片 |
| U4-21 | u4:833 | k₁ 0.27 → 38.6 nm | 重算；F-SEMI-0043（範圍約 0.28 到 0.45，反推值有到 0.27） | 一致 | 重算、卡片 |
| U4-22 | u4:1216 | 瑞利與望遠鏡 | https://zenodo.org/records/1431143/files/article.pdf | 見第一節 | 開頁 |
| U4-23 | u4:878-893 | 望遠鏡分辨力看 λ ÷ 口徑 | 同 U4-22 | 「the advantage of a large aperture in separating the components of close double stars」 | 開頁 |
| U4-24 | u4:942-1173（關 0504 全部） | 找錯題 | 重算 | 一致 | 重算 |
| U4-25 | u4:969 | 3 奈米是世代代號；一次曝光最細約 8 nm | F-SEMI-0007、0016 | 「considerably larger than 7 nm」；「will provide 8 nm resolution」 | 卡片 |
| U4-26 | u4:1199-1211 | 焦距偏一點，45 nm 先糊，因為離極限最近 | v4 evidence_1-3_1-4 A 節；`teaching.yaml` S11 | 該檔註明：同一片粗線和細線並列的數據沒有取得，疏密的影響未查 | 先前證據 |
| U4-27 | u4:1217 | NA 0.75 在開發，到 2025 年還沒正式決定 | F-SEMI-0038 | 「no formal decision has been made」；卡片標「待查核（日期）」 | 卡片 |
| U4-28 | u4:1221-1231 | k₁ 0.25、NA 0.55 → 6.1 nm | 重算 6.136 | 一致 | 重算 |

## 七、算式重算

- 有算式的題目：直接載入遊戲的 `st/u0.js` 到 `u4.js`，把 data 和 alt 兩組數字都跑過，共 158 次（u0 31、u1 42、u2 27、u3 28、u4 30）。算出的值和寫死的答案 A 都一致；判斷題（夠不夠、站不站得住）的選項和「為什麼」的句子一致。
- 沒有算式的選擇題、找錯題、結尾和明天見：另外把題目裡寫死的數字代進算式重算約 70 項，再和遊戲文字人工對照，沒有看到不一致。
- 物理常數用 CODATA 值獨立重算：矽原子密度、12 吋晶圓、次臨界擺幅（77 到 400 K）、蘭道爾下限、kT/C 雜訊、微影的 λ÷NA 和 k₁λ÷NA。
- `st/u0.js` 到 `u4.js` 和 yaml 的中文字句用程式比過：yaml 第 4 行以後、非程式的長句，在 js 裡都找得到。
- 沒查：答錯時的誤解代碼（traps、mis）對應得對不對。
- u3 有一處要留意取整：遊戲用 59.5 × T ÷ 300，精確值是 59.53，差在 0.1% 以內，不影響答案。
- u0:852 寫 20.9 莫耳，精確值是 20.85；用 586 g 去除是 20.86。不影響答案。

## 八、教學值有沒有告訴學生

| 位置 | 值 | 學生看得到標示嗎 |
|---|---|---|
| u0:77 | 摻雜 10¹⁵ 到 10¹⁶ | 有，「這一站取」 |
| u0:905 起 | 雜質少 10 倍 | 寫成「廠規」，沒說是故事設定 |
| u1:626 | 電容 1 fF | 有，「教學值」 |
| u1:646 起 | 切換比例 0.1% 到 2% | 沒有 |
| u1:392 | 手機晶片 100 億個電晶體 | 有，「這一站取」 |
| u2:80 | LDO 最少壓差 0.3 V | 有，「這一站取」 |
| u2:393 | 接面上限 125 °C | 有，「這一站也取這個數」 |
| u2:419、510 等 | θJA 100 °C/W、盒內 50 °C | 沒有，當題目條件給 |
| u2:705 | Buck 效率 90% | 有，「教學值」 |
| u3:352、509 | 關小 10⁵ 倍 | 沒有，只在程式註解 |
| u3:392 | 剩下的電壓拿來開大 | 有，「簡化的估算」 |
| u3:534、979 | 至少留 150、100 mV | 有，「教學值」；u3:418、655 沒有 |
| u4:391 | k₁ 取 0.3 | 有，「教學用的值」；u4:673、711 的 62、43 nm 沒再提 |

## 九、讀完範圍

- u0 到 u4 五個檔從頭到尾都讀過；條目共 120 條（u0 25、u1 27、u2 21、u3 19、u4 28），其中 28 條列在第一節。多題算式相同的關卡併成一條。
- 沒有逐條核對：誤解代碼（traps、mis）的對應；純劇情台詞；標「常識，未查」的條目；標「摘要」的來源沒有開頁核對原句。
