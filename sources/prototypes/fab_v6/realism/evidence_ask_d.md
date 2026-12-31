# 證據包：要問工程師的題目（第 6、23 到 29、31 題）

2026-12-31，S1 蒐證。只列找到什麼，沒有判定，也沒有修改建議。查看日期都是 2026-12-31。

- **開頁**：打開原頁或原檔，讀到這一句。
- **二手**：打開了，但它在轉述別人的規定。
- **摘要**：只看到搜尋結果的摘錄，原頁擋下或讀不出文字。用之前要再核對。
- **重算**：S1 照式子自己算的，式子寫在旁邊。假設也寫出來。
- 專利寫的是「一種做法」或「發明人的說法」，不等於業界規定。
- 括號裡的中文是大意，不是原文。
- 網路搜尋用了 28 次，到上限。

## 先看這裡：兩邊並排，和查無的

| 題 | 遊戲 | 找到的 | 查無的 |
|---|---|---|---|
| 6 | 自家規格，最多缺 5% | 沒有找到導熱膠的公開上限。晶片黏著層有 5%（一篇白皮書對「無空洞」的定義），也有 15% 和 50%（軍規） | 導熱膠（晶片到金屬蓋）的上限數字 |
| 23 | 20 mm 角落 29 μm；12 mm「循環測試做到一半」裂 | 重算 20 mm 28.9 μm、12 mm 17.4 μm；沒填膠的 C4 實驗，約 250 次時全部斷線 | 實際量到的錯開量；12 mm 的實測次數 |
| 24 | 碳化矽用焊錫接在銅板上，銅 17 ppm/°C | 兩種都有：單顆封裝直接接銅導線架；模組接在陶瓷覆銅板上 | 車用單顆產品的明文 |
| 25 | 藍牙耳機「用一般的覆晶封裝」、遙控器「已經做了底部填膠」、電表「凸塊」 | 藍牙晶片：QFN 類或 WLCSP；電表晶片：LQFP、QFN。TI 說它的 WLCSP 不必填膠 | 實際耳機、遙控器裡有沒有填膠 |
| 26 | 陶瓷「係數接近矽」，換到可靠度 | 來源給的理由是耐高壓、密封、讓無線電波通過。膨脹係數的那一句，講的是焊環配陶瓷 | 「因為接近矽才選陶瓷」的原句 |
| 27 | 好幾千條 | 重算：只算資料線 4,096 條；算全部訊號線至少 6,804 條；HBM4 只算資料線 8,192 條 | JEDEC 標準原文的總數 |
| 28 | 今晚先重測幾片；一片約 300 顆、4 個 site | 重算：碰 75 次，每次 1 到 60 秒，一片約 3 到 77 分鐘 | 同樣條件的實際時間 |
| 29 | 只做兩百顆 | ESA：訂量低；一片 20 公分晶圓上，同一款 35 顆 | 一批幾顆的明文 |
| 31 | 100 °C/W、10⁵、80 μm、7 ppm/°C | 98.18、100.2、100.8 °C/W；10⁴ 到 10⁶；約 70 μm、50 到 100 μm；6.9 到 7.5 ppm/K | 直接寫 80 μm 的來源 |

---

## 第 6 題：導熱膠的空洞上限 5%

**遊戲原句**

- `sources/prototypes/fab_v6/story.js:393`「我們自己的規格，最多可以缺 5%。」下兩行：「這一顆，缺 4%。」「那就合格啊！」「合格。可是缺在最熱的地方上面。」
- `sources/prototypes/fab_v6/ops.js:80`「缺口 4% 和 5% 也是教學值，影響放大了一些。」
- `halls/semi/fab/items.yaml:772-774`「第三案和它的證明題：溫度、漏幾格、4% 與 5% 的缺口」
- `halls/semi/teaching.yaml` S13（缺 4%，散熱難度多 15%）、`halls/semi/cards/F-SEMI-0050.yaml`

**已查過**：`fab_v4/realism/evidence_case3.md` E6 到 E8 查的是「有空洞，熱比較難出去」，沒有查上限。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QD-01 | Heller、Indium 等，ECTC 2022，焊錫型導熱材料（晶片到金屬蓋） https://www.smtnet.com/library/files/upload/Solder-TIM.pdf | "There is an increasing trend amongst solder TIM users towards both defining both a lower overall voiding (%max void total), and a maximum allowable void size or areal percentage" | 使用者越來越會訂兩種上限：空洞總面積、單一空洞大小。沒有給數字 | 開頁 |
| QD-02 | 同上，圖 17 到 23 | "Void Rate 1.6%"、"Void Rate 2.2%"、"Void Rate 1.1%"、"Void Rate 2.3%"；另一組 "Void Rate 9.8%"、"Void Rate 13.2%"、"Void Rate 36.4%" | 實驗做出來的空洞率：甲酸回流 1.1% 到 2.3%，加壓回流 9.8% 到 36.4%。是結果，不是規格；材料是焊錫，不是膠 | 開頁 |
| QD-03 | Palomar Technologies 白皮書簡介（晶片黏著） https://newequipment.com/research-and-development/whitepaper/21261193/successful-voidfree-die-attach-using-vacuum-reflow-systems | "Void-free bonding is defined as voids in the bonding material interface, for example, solder, that is equal to or less than 5% of the interface area." | 空洞占介面 5% 以下，就叫「無空洞」接合。講的是晶片黏著層 | 開頁 |
| QD-04 | Circuits Assembly 2013，轉述 MIL-STD-883 方法 2030（超音波檢查晶片黏著） https://circuitsassembly.com/ca/2013-articles/22685-component-qualification.html | "The method defines as rejectable any die attach that has voids covering more than 50% of the intended bond area, a single void covering more than 15% of the intended bond area, or a single corner void covering more than 10% of the intended bond area." | 軍規判退：總空洞超過 50%、單一空洞超過 15%、角落單一空洞超過 10% | 二手 |
| QD-05 | 同上 | "Method 2030 and other standards become more useful when their criteria are modified according to the user's experience with a particular component." | 標準可以照自己的產品經驗改 | 二手 |
| QD-06 | 同上 | "it might also fail in service if only 10% of the die attach area is voided. An acoustic overlay is sometimes made for power devices. When placed over a map of the die, the overlay shows whether any voids lie directly beneath hot spots." | 只有 10% 也可能壞；有人會疊圖看空洞是不是正好在熱點下面 | 二手 |
| QD-07 | Indium 公司部落格 https://www.indium.com/blog/whats-acceptable 、https://www.indium.com/blog/voiding-in-die-attach-electronics-assembly | 摘錄："5% single, 10% total for discrete devices"、"limit voiding to 25% of the solder area under the die – although many people accept nothing more than 10%" | 晶片黏著：單顆 5%、總共 10%；也有 25%、10% 的 | 摘要（原頁 403） |
| QD-08 | TI E2E 論壇 https://e2e.ti.com/support/power-management-group/power-management/f/power-management-forum/757704/tps53355-die-attach-void-guideline | 摘錄："single largest void on any layer cannot be greater than 5% of the die area. Cumulative size of all voids on any one layer cannot be greater than 20% of the die size." | 某一款電源晶片：單一空洞 5%、累計 20% | 摘要（原頁 403；論壇回覆，不是正式規格） |

**缺口**：晶片和金屬蓋之間的導熱「膠」，沒有找到公開的上限數字。QD-03、04、07、08 都是晶片黏著層。MIL-STD-883 原檔（navsea.navy.mil）403，只有二手轉述。

---

## 第 23 題：沒填膠的大晶片，角落錯開幾微米、幾次會裂

**遊戲原句**

- `halls/semi/fab/u7.yaml:376`「溫度循環測試在 125 °C 和 −40 °C 之間來回，溫差 165 °C，所以每一趟都扯動 12.4 × 14.1 × 165 ÷ 1000 ≈ 29 μm。」
- `halls/semi/fab/u7.yaml:377`「29 ÷ 80 ≈ 36%」「沒有算進翹曲、錫本身的變形，也沒有算填膠。」
- `halls/semi/fab/u7.yaml:343`「約 29 微米。球才 80 微米高呢。」、`u7.yaml:1252`「補底部填膠。角落錯開 29 μm，佔凸塊高度 36%」
- `halls/semi/fab/u7.yaml:717`「晶粒 12 mm，接點不密，沒有填膠。循環測試做到一半，角落就裂了。」
- `halls/semi/fab/u7.yaml:712`「在高溫和低溫之間來回幾百次以上」
- `halls/semi/modules/MOD-SEMI-0803-DC.yaml:48`（11 mm，沒做對策，循環後出現裂紋）
- `chip.model.js:46、82`（邊長超過 11.7 mm、沒填膠，「角落的接點裂了」；11.7 不顯示給學生）

**已查過**：`evidence_st_b.md` U7-01、U7-04、U7-08（IBM RC24940 摘要、壽命式重算）。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QD-09 | 重算：錯開 ＝ Δα × 半對角線 × ΔT | (15 − 2.6) × (L÷2×1.414) × 165 ÷ 1000 | 10 mm：14.5 μm；12 mm：17.4 μm；20 mm：28.9 μm。假設兩邊完全自由伸縮，不是量測 | 重算 |
| QD-10 | 查爾姆斯理工大學學士論文 2025（C4 凸塊覆晶） https://odr.chalmers.se/server/api/core/bitstreams/78fa6a65-b143-47f1-9794-670caa9cbccf/content | "Each cycle ranged from minus 40 to 125 degrees Celsius."、"In total was 16 chips (C4) with underfill and 16 without underfill taken through the cycling." | 循環範圍 −40 到 125 °C，和遊戲一樣；有填膠、沒填膠各 16 顆 | 開頁 |
| QD-11 | 同上，6.1.1 | "It only took 250 thermal cycles before all the chips without underfill had lost their daisy chain connection." | 約 250 次時，沒填膠的全部斷線。這是第一次檢查的時間點，實際斷在更早的哪一次不知道 | 開頁 |
| QD-12 | IBM RC24940 https://dominoweb.draco.res.ibm.com/reports/rc24940.pdf | 摘錄："without underfill, even a small chip failed before 300 cycles"；有填膠時 "even large chips with dimensions up to 15 mm survive" 循環測試（−45 到 100 °C，每小時一次） | 沒填膠，小晶片也撐不到 300 次；有填膠，15 mm 也過 | 摘要（這次再試，連線中斷和 503） |
| QD-13 | 重算：Engelmaier 壽命式（`evidence_st_b.md` 用過的式子，這次沒有重開來源） | N ＝ ½ × (F×Δγ ÷ 2ε)^(1/c)；Δγ ＝ 錯開 ÷ 80 μm；ε 取 0.325；c ＝ −0.442 − 0.0006×42.5 + 0.0174×ln(1+每天次數)；每天 24 到 72 次 | 12 mm（Δγ 0.217）：F ＝ 1 約 7 到 8 次，F ＝ 0.5 約 39 到 49 次。20 mm（0.362）：F ＝ 1 約 2 次，F ＝ 0.5 約 11 到 13 次 | 重算（ε 和 F 沒有出處，只看量級） |

**並排看**：QD-11 是第 250 次左右檢查時已經全斷，QD-12 是「不到 300 次」，都沒有說實際幾次；QD-13 算出來是幾次到幾十次。

**缺口**：實際量到的角落錯開量（例如用光學干涉量）查無；QD-10 沒有寫晶片邊長，所以不能換算成 12 mm。試過 "thermal cycles to failure die size"、"measured shear displacement moire"、"characteristic life DNP"。

---

## 第 24 題：車用碳化矽，會不會直接焊或燒結在銅上

**遊戲原句**

- `halls/semi/fab/proof2.yaml:1302`「電動車的功率模組：碳化矽晶粒 4 ppm/°C，用焊錫接在銅板上，銅 17 ppm/°C，溫差 120 °C。角落離中心 {d} mm，焊錫高 {h} μm（教學值）」
- `halls/semi/fab/proof2.yaml:1320`「係數差 17 − 4 ＝ 13。13 × 4.5 × 120 ÷ 1000 ≈ 7.0 μm。」

**已查過**：`evidence_story.md` 證-069 只查了兩個膨脹係數。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QD-14 | onsemi AND90331/D（TO-247 等插件封裝） https://www.onsemi.com/download/application-notes/pdf/and90331-d.pdf | "In the case of SiC JFET and SiC junction-barrier Schottky diode, the chips are attached directly to the lead-frame with either high-temperature solder or silver sintering." | 碳化矽晶片直接接在導線架上，用高溫焊錫或銀燒結 | 開頁 |
| QD-15 | 同上 | "significantly reduced thermal resistance between the chip and the copper lead-frame"；導線架是 "100 % matte tin plated copper lead-frame" | 導線架是鍍錫的銅 | 開頁 |
| QD-16 | 專利 EP3817044A1 https://patents.google.com/patent/EP3817044A1/en | "Semiconductor package with a silicon carbide power semiconductor chip diffusion soldered to a copper leadframe part" | 碳化矽晶片用擴散焊接在銅導線架上 | 開頁（標題與摘要） |
| QD-17 | Bodo's Power，Infineon CoolSiC TO-247 https://www.bodospower.com/pdf/bp_article_2028.pdf | "This technology features an advanced, diffusionsoldering, die attach process. The main benefit … is the significant reduction in the bond line thickness" | 擴散焊的焊層薄很多。文章的例子是電焊機，不是車 | 開頁 |
| QD-18 | JOM 2024，電動車用 1200 V／200 A 碳化矽模組 https://link.springer.com/article/10.1007/s11837-024-06398-5 | "Ag paste printed on a Si 3 N 4 active metal-brazed (AMB) substrate with an Ag finish on a Cu layer … (0.3 (Cu)/0.32 (Si 3 N 4 )/0.3 (Cu) mm)" | 晶片燒結在 0.3 mm 的銅層上，銅下面是 0.32 mm 陶瓷，再一層銅 | 開頁 |
| QD-19 | PCIM News，功率模組封裝 https://news.pcim.mesago.com/beyond-wire-bonds-the-advanced-packaging-revolution-inside-power-modules-a-2f306efa2da0300884cd10470f93f50a/ | "it's why Si3N4 AMB has become the default under high-power SiC" | 高功率碳化矽下面，多半是氮化矽陶瓷覆銅板 | 開頁（產業報導） |

**缺口**：「車用等級」的單顆封裝直接接銅，沒有找到寫明車用的原句（QD-14、15 沒有提車用）。銅薄薄一層黏在陶瓷上時，合起來的膨脹係數是多少，這次沒查到。Tesla Model 3 的拆解報告要付費，公開頁把材料遮掉。

---

## 第 25 題：藍牙耳機、遙控器、電表用哪種封裝，有沒有填膠

**遊戲原句**

- `halls/semi/fab/u7.yaml:890`「藍牙耳機的晶片，用一般的覆晶封裝。」正解「做底部填膠就好」；`u7.yaml:900`「底部填膠成本低、效果直接，是覆晶封裝的基本對策。」
- `halls/semi/graph/LP-SEMI-0803.yaml:31`「一顆藍牙耳機用的晶片，採一般的覆晶封裝，晶粒直接接在有機基板上。」
- `halls/semi/fab/u7.yaml:796`「一顆遙控器的晶片，已經做了底部填膠」
- `halls/semi/fab/u7.yaml:773`「戶外電表的晶片：晶粒 8 mm，接點不密，目前沒有任何對策，日夜溫差大，要用十年」；`u7.yaml:793`「填膠便宜又直接」

**已查過**：`evidence_st_b.md` U7-14 寫「沒有逐一查」。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QD-20 | Nordic nRF5340 產品規格（藍牙單晶片） https://docs.nordicsemi.com/r/bundle/ps_nrf5340/page/keyfeatures_html5.html | 封裝："aQFN94™ package, 7x7 mm"、"WLCSP95 package, 4.4x4.0 mm"；用途："True wireless earbuds"、"Remote controls" | 同一顆晶片，用途列了真無線耳機和遙控器；封裝有 QFN 類和晶圓級（WLCSP）兩種 | 開頁（用抓網頁工具讀，沒有另存原檔核對） |
| QD-21 | TI CC2640R2F 資料表（藍牙單晶片） https://www.ti.com/lit/ds/symlink/cc2640r2f.pdf | "2.7-mm × 2.7-mm YFV DSBGA34"、"7-mm × 7-mm RGZ VQFN48"，另有 5 mm 和 4 mm 的 VQFN32 | 三種 QFN，加一種晶圓級封裝（DSBGA 是 TI 的 WLCSP） | 開頁 |
| QD-22 | TI AN-1112（SNVA009AI），晶圓級封裝應用筆記 https://www.ti.com/lit/an/snva009/snva009.pdf | "TI DSBGA products are designed and tested to ensure excellent board-level thermal cycling reliability without the need for underfill in intended applications." | TI 說它的晶圓級封裝，在預定用途下不必填膠，也過得了冷熱循環 | 開頁 |
| QD-23 | 同上 | "If a customer chooses to underfill a DSBGA product, TI recommends following the guidelines below" | 客戶想填也可以，另有指引 | 開頁 |
| QD-24 | TI MSP430F67791（三相電表單晶片）產品頁 https://www.ti.com/product/MSP430F67791 | "Polyphase metering SoC"；"128-Pin LQFP (PEU) Package"、"100-Pin LQFP (PZ) Package"；用途 "3-Phase Electronic Watt-Hour Meter" | 電表晶片用四邊有腳的 LQFP | 開頁 |
| QD-25 | Analog Devices 71M6521（電表晶片） https://www.analog.com/en/products/71m6521fe.html | 摘錄："64-pin LQFP or 68-pin QFN package" | 另一家的電表晶片：LQFP 或 QFN | 摘要（原頁 503） |

**缺口**：實際耳機、遙控器拆開後有沒有填膠，查無。上面的資料表沒有寫 QFN、LQFP 裡面是打線還是覆晶，所以這次也不能確認。「晶粒接在有機基板上的覆晶封裝」用在藍牙耳機的例子，沒有找到，也沒有找到否定的說法。

---

## 第 26 題：植入式裝置用陶瓷，是為熱膨脹還是密封

**遊戲原句**

- `halls/semi/fab/u7.yaml:930`「某一款植入體內的心律調節器：一年只做幾千顆（教學值），壞了要再開刀。現在用陶瓷基板，係數接近矽，但比有機基板貴好幾倍。」
- `halls/semi/fab/u7.yaml:945`「這個產品壞不起，數量也不多，多花的錢換到了可靠度。」

**已查過**：`evidence_st_b.md` U7-05（US7211884 有陶瓷基板；理由查無）。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QD-26 | 專利 US7211884B1（植入式去顫器電路） https://patents.google.com/patent/US7211884B1/en | "the high voltage requirements of an ICD necessitate that the interconnect substrate have a high dielectric strength. Suitable materials typically used are low-temp or high-temp co-fired ceramics." | 去顫器電壓高，基板要耐高壓，所以常用共燒陶瓷 | 開頁 |
| QD-27 | 專利 US5470345A（心律調節器的陶瓷外殼） https://patents.google.com/patent/US5470345A/en | "two ceramic enclosure halves (or shells) 204 and 206 which are joined by weld rings 210 and 212 to form a hermetic seal" | 兩片陶瓷殼加焊環，做成密封；電路直接做在殼上 | 開頁 |
| QD-28 | 同上 | "metal enclosures often cause interference during telemetry"；"higher transparency to radio frequency waves (for telemetry purposes)" | 金屬殼會干擾無線傳輸，陶瓷讓電波通過 | 開頁 |
| QD-29 | 同上 | "The weld ring 210 is chosen to have thermal expansion characteristics sufficiently similar to the ceramic material used to maintain good bonding over a broad temperature range." | 有提膨脹係數，但講的是焊環要配合陶瓷，不是陶瓷配合矽 | 開頁 |
| QD-30 | 專利 US12218458（植入式裝置） https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12218458 | 摘錄："only metal, ceramic, glass, and glass-ceramic seals are considered hermetic" | 只有金屬、陶瓷、玻璃這幾種算密封 | 摘要（檔案是掃描圖） |
| QD-31 | St. Jude Medical，ECTC 2015 簡報 https://www.ectc.net/files/65/3/ECTC2015_Bio-Medical_3_GabrielMouchawar_StJudeMedical.pdf | 摘錄大意：往單面有機基板走，搭配 BGA、LGA、WLCSP | 有廠商的植入式電路改用有機基板 | 摘要（簡報讀不出文字，沒有原句） |
| QD-32 | Kyocera https://global.kyocera.com/prdct/semicon/search_problem/detail/te_matching.html | "it is important to match the CTE between the chip, package, and board materials" | 一般陶瓷封裝（不是植入式）會強調膨脹係數要配合 | 開頁 |

**缺口**：「植入式裝置選陶瓷，是因為膨脹係數接近矽」的原句，查無。QD-26 說的是去顫器；一般心律調節器選陶瓷「基板」的理由，沒有找到另一份。

---

## 第 27 題：四疊 HBM 和處理器之間，總共幾條線

**遊戲原句**

- `halls/semi/modules/MOD-SEMI-0803-DC.yaml:36`「一顆大處理器和四疊高頻寬記憶體並排封在一起，彼此之間要拉好幾千條又細又密的線。」
- `halls/semi/modules/FAB.yaml:337`「晶粒之間要拉好幾千條細線，矽中介層拉得出來。」
- `halls/semi/modules/STD-LP-SEMI-0803.yaml:24`「一顆高階繪圖晶片要和旁邊六疊記憶體用上千條又細又密的線相連」（這題是六疊）
- `halls/semi/fab/u7.yaml:768`（12 層是主力，常接在矽中介層上）

**已查過**：`evidence_st_b.md` U7-12、F-SEMI-0013 只查了層數。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QD-33 | Siemens，HBM3E／HBM4 設計指南，2026-04 https://blogs.sw.siemens.com/semiconductor-packaging/2026/04/24/hbm3e-hbm4-ic-design-guide/ | "delivering over 1.2 TB/s per stack through a 1024-bit wide interface"；"across more than 1,000 I/O connections"；"HBM4 doubles both to a 2048-bit interface across 32 channels" | HBM3E 每疊 1,024 條資料線，HBM4 每疊 2,048 條 | 開頁 |
| QD-34 | 專利 US10467177B2 https://patents.google.com/patent/US10467177B2/en | "the full 8 channel HBM interface includes a minimum of 1701 signal wires, including 5 global signals. This sets a minimum for the base chip to GPU wiring" | 8 通道的 HBM，每疊到處理器至少 1,701 條訊號線（含控制線） | 開頁 |
| QD-35 | Synopsys https://www.synopsys.com/blogs/chip-design/hbm-signal-integrity-after-routing.html | "A PHY-to-memory channel integrates thousands of high-speed signals into a congested bus at near-100% routing utilization." | 處理器到記憶體之間有幾千條高速訊號，幾乎排滿 | 開頁 |
| QD-36 | AnandTech https://www.anandtech.com/show/21088 | 摘錄：HBM3 每疊約 3,982 個微凸塊 | 這是接點數，含電源和接地，不是訊號線數 | 摘要（原頁已轉到論壇） |
| QD-37 | 重算，四疊 | 4 × 1,024 ＝ 4,096；4 × 1,701 ＝ 6,804；4 × 2,048 ＝ 8,192；4 × 3,982 ＝ 15,928；六疊：6 × 1,024 ＝ 6,144，6 × 1,701 ＝ 10,206 | 只算資料線 4,096 條；早期 8 通道版算全部訊號線至少 6,804 條；HBM4 只算資料線 8,192 條；HBM3 的接點約 1.6 萬個 | 重算 |

**缺口**：HBM3E、HBM4 加上控制線以後每疊的總數，沒有找到。JEDEC 標準（JESD235、238、270）原文沒有打開。1,701 只有一份專利。

---

## 第 28 題：一片 300 顆、一次測 4 顆，一片和一批各多久

**遊戲原句**

- `halls/semi/fab/u8.yaml:396`「一片 12 吋晶圓約切得出 300 顆（教學值）」
- `halls/semi/fab/u8.yaml:693`「測試機的針一次扎 4 顆晶粒，測完再移到下 4 顆。」、`u8.yaml:737`「探針卡有 4 個 site」
- `halls/semi/fab/u8.yaml:1270`「我去清針！今晚先重測幾片！」、`u8.yaml:1276`「清完針，今晚先重測幾片。……明天會回到多少？」

**已查過**：`evidence_st_b.md` U8-02 用了 QD-38 這份專利，重算出碰 75 次；一批的時間查無。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QD-38 | 專利 US7960986B2（已用過，這次重開核對） https://patents.google.com/patent/US7960986B2/en | "a 300 mm wafer containing 1,200 die would receive 300 touch-downs … such a sequence would typically engage the wafer for several hours." | 1,200 顆、一次 4 顆，碰 300 次，一片要好幾小時 | 開頁 |
| QD-39 | SWTest 2026，減少碰觸次數 https://www.swtest.org/library/2026proc/pdf/T04_03_LO_SWTest-2026.pdf | "GDPW: 546"、"4 active sites with site spacing 2-Die skip in both X and Y directions"、"TDs 175" | 一片 546 顆、一次 4 顆，實際碰 175 次；546 ÷ 4 約 137 次，多出來的是晶圓邊緣湊不滿 | 開頁 |
| QD-40 | SWTest 2019，探針機移動時間 https://www.swtest.org/library/2019proc/pdf/S02_01_Walker_SWTest_2019.pdf | "Low parallelism will always be with us"；移動時間差別 ".035 sec/die"、"1.5 min/wafer" | 一次測一顆或四顆的產品一直都有。移動方式不同，一片可差 1.5 分鐘 | 開頁 |
| QD-41 | arXiv 0710.4687，多顆同測 https://arxiv.org/pdf/0710.4687 | "The index time is the time required to position the probe interface"；摘錄：典型值 0.7 秒 | 移到下一個位置約 0.7 秒 | 定義開頁；0.7 秒是摘要（原檔的式子讀不出來） |
| QD-42 | 專利 US7219422 https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7219422 | 摘錄："T0=(T1+T2)×N+T3" | 一片的時間 ＝（測試 ＋ 移動）× 碰觸次數 ＋ 換片 | 摘要 |
| QD-43 | 重算：碰 300 ÷ 4 ＝ 75 次；移動 0.7 秒；換片 60 秒（假設）；一批 25 片（假設） | 一片 ＝ 75 ×（每次秒數 ＋ 0.7）＋ 60 秒 | 見下表 | 重算 |
| QD-44 | 重算：由 QD-38 反推，「好幾小時」當作 2 到 5 小時（S1 的假設） | 2 小時 ÷ 300 ＝ 24 秒；5 小時 ÷ 300 ＝ 60 秒。乘 75 次 | 一片約 30 到 75 分鐘；25 片約 12.5 到 31 小時 | 重算 |

QD-43 的結果：

| 每碰一次測幾秒 | 一片 | 一批 25 片 |
|---|---|---|
| 1 | 約 3 分鐘 | 約 1.3 小時 |
| 2 | 約 4 分鐘 | 約 1.8 小時 |
| 5 | 約 8 分鐘 | 約 3.4 小時 |
| 10 | 約 14 分鐘 | 約 6 小時 |
| 30 | 約 39 分鐘 | 約 16 小時 |
| 60 | 約 77 分鐘 | 約 32 小時 |

照 QD-39 的比例（實際碰的次數約是理想的 1.28 倍），75 次會變成約 96 次，時間也跟著多。

**缺口**：每碰一次要幾秒，看產品和測試項目，沒有找到「300 顆、4 個 site」的實際時間。遊戲沒有寫每次測幾秒。

---

## 第 29 題：太空用晶片，一批幾顆

**遊戲原句**

- `sources/prototypes/fab_v6/chip.model.js:21` 需求「只做兩百顆」；`chip.model.js:22`「探測車很少，晶片只要兩百顆。」（程式裡 `few: 200`，把光罩的錢分到每一顆）

**已查過**：`evidence_chip.md` K-014 寫「沒有專門搜尋」。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QD-45 | ESA 太空微電子技術 https://www.esa.int/Enabling_Support/Space_Engineering_Technology/Microelectronics/Microelectronics_Technologies_for_Space | "The specific constraints of space projects (e.g. radiation environment, high reliability, low order quantities, long product lifetimes and long development cycles) have to be considered." | 太空案子的特點之一是訂量低。沒有給數字 | 開頁 |
| QD-46 | 同上 | "low chip quantities makes it more and more difficult to justify dedicated developments" | 顆數少，專門開發越來越划不來 | 開頁 |
| QD-47 | ESA 圖說，2018 https://www.esa.int/ESA_Multimedia/Images/2018/12/Space_chips_etched_in_silicon | "These 20-cm diameter wafers each contain 35 replicas of five different space chips" | 一片 20 公分晶圓上有五款太空晶片，每款 35 顆 | 開頁 |
| QD-48 | 同上 | "To save money on the high cost of fabrication, various chips designed by different companies and destined for multiple ESA projects are crammed onto the same silicon wafers" | 為了省錢，好幾家公司的晶片擠在同一片 | 開頁 |
| QD-49 | NASA／JPL ASIC 指南 https://parts.jpl.nasa.gov/asic/Sect.4.1.html | "If quantities allow, the parts should be from the same lot to assure a similar form, fit, and function." | 工程件和飛行件，數量許可的話要同一批。有些件會拿去做破壞性測試，沒有給數字 | 開頁 |
| QD-50 | Microchip 太空產品頁 https://www.microchip.com/en-us/solutions/aerospace-and-defense/products/microcontrollers-and-microprocessors/cots-to-radiation-tolerant-and-radiation-hardened-devices | 摘錄："Low MOQ level (Ceramic: 5, Plastic 100)" | 最低訂購量：陶瓷封裝 5 顆，塑膠 100 顆。這是買現成品，不是一批做幾顆 | 摘要（原頁 403） |
| QD-51 | 重算 | 200 ÷ 35 ≈ 5.7 | 照 QD-47 那種拼片，要 200 顆約用 6 片晶圓，還沒扣壞的和拿去測試的 | 重算 |

**缺口**：「一款太空晶片一批做幾顆」的明文，查無。MIL-PRF-38535 的批量條文沒有打開。試過 "flight models tens to hundreds"、"QML Class V lot size"、"flight parts per lot"。

---

## 第 31 題：四個教學值

### 31-1 熱阻 100 °C/W

**遊戲原句**：`halls/semi/fab/u2.yaml:419、510、739、834、857、963、1042、1103、1196`（θJA 100 °C/W）；`u2.yaml:392`「換封裝或電路板，θJA 都會變，這一站取教學值。」；`halls/semi/modules/MOD-SEMI-0302-LB.yaml:81`；`proof2.yaml:441`。`teaching.yaml` S7 登記的是 200。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QD-52 | TI LM317L 資料表 https://www.ti.com/lit/ds/symlink/lm317l.pdf | "Junction-to-ambient thermal" RθJA：SOIC 8 腳 97.1、96.5、98.18；SOT-89 為 43.7 到 51.5；TO-92 為 139.5、156.7（°C/W） | 小型穩壓晶片，SOIC 約 97 到 98 | 開頁 |
| QD-53 | TI TLV755P 資料表（LDO） https://www.ti.com/lit/ds/symlink/tlv755p.pdf | RθJA：SOT-23-5 在 EVM 板 100.8，在 JEDEC 板 231.1；WSON 在 JEDEC 板 100.2（°C/W） | 同一個封裝，換電路板就從 231 變成 101 | 開頁 |
| QD-54 | TI UA78L 資料表 https://www.ti.com/lit/ds/symlink/ua78l.pdf | RθJA：SOIC 115、TO-92 143.6、SOT-89 54.7；"Thermal resistance (RθJA) is highly dependent on the heat-spreading capability built into the particular PCB design" | 數字從 55 到 144，和電路板很有關係 | 開頁 |
| QD-55 | TI LM1117、TLV702 資料表 https://www.ti.com/lit/ds/symlink/lm1117.pdf 、https://www.ti.com/lit/ds/symlink/tlv702.pdf | LM1117 SOT-223 為 61.6、TO-252 為 45.1；TLV702 SOT-23 為 249.2、WSON 為 321.3 | 其他 LDO：從 45 到 321 | 開頁 |

### 31-2 開關比 10⁵

**遊戲原句**：`halls/semi/fab/u3.yaml:352`「待機要關小十萬倍。」、`u3.yaml:374`「這一站的開關比，都是教學值。」、`u3.yaml:509、620、874、897、1046、1160、1198`；`MOD-SEMI-0403-DC.yaml:35`；`STD-LP-SEMI-0403.yaml:24`；`proof2.yaml:593`

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QD-56 | Alon，柏克萊研討會 2011（之前只有摘要，這次打開） https://e3s-center.berkeley.edu/wp-content/uploads/2017/07/Alon_Berkeley_Symposium_2011.pdf | "So optimal Ion/Ioff ~ 10⁴ – 10⁶"、"This is really the logic switch requirement"（檔案轉出的文字把次方寫成 104、106） | 邏輯開關最省電的開關比約 10⁴ 到 10⁶ | 開頁 |
| QD-57 | UCSB ECE225 講義，Banerjee https://courses.ece.ucsb.edu/ECE125/125-W09Banerjee/Lecture/Lecture11.pdf | "Ion > 700 μA/μm"、"Ioff < 1000 pA/μm"、"low operating power logic" | 低功耗邏輯：開大於 700 μA/μm，關小於 1,000 pA/μm | 開頁 |
| QD-58 | 重算 | 700×10⁻⁶ ÷ 1000×10⁻¹² ＝ 7×10⁵ | QD-57 換成開關比，至少約 7×10⁵ | 重算 |

### 31-3 凸塊高 80 微米

**遊戲原句**：`halls/semi/fab/u7.yaml:343、377、390、489、1012、1017`；`MOD-SEMI-0802-LB.yaml:82、113`；`MOD-SEMI-0804-RM.yaml:38`；`teaching.yaml` S4

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QD-59 | 查爾姆斯論文（同 QD-10），切片量測 | "the total stand-off distance from substrate to chip is measured to be around 69,51 μm" | 接好以後，晶片到基板約 69.5 μm。凸塊直徑量到 0.092 mm；同一段又寫 bump height 約 131.6 μm，論文沒有解釋兩個數字的差別 | 開頁 |
| QD-60 | 專利 US7615865B2 https://patents.google.com/patent/US7615865B2/en | "too high (for example, greater than 100 um)"、"too low (for example, under 50 um)" | 太高（超過 100）有電性損失、填膠不順；太低（不到 50）會留殘渣、疲勞應力變大 | 開頁 |
| QD-61 | 同上 | "the standoff solder bumps have a height 70-90% of a height of the second solder bumps prior to reflow" | 接合後的高度約是原本的七到九成 | 開頁 |

### 31-4 陶瓷基板 7 ppm/°C

**遊戲原句**：`halls/semi/fab/u7.yaml:74-76`「陶瓷基板　約 7」、`u7.yaml:618`；`proof2.yaml:1388`；`STD-LP-SEMI-0801.yaml:7`

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QD-62 | Kyocera 陶瓷封裝型錄 https://americas.kyocera.com/assets_kii/001/5249.pdf | "CTE (ppm/K) (RT – 400°C)"：A473 為 6.9、A440 為 7.1、A443 為 6.9、AO600 為 7.2、AO700 為 7.2 | 封裝用氧化鋁，室溫到 400 °C 約 6.9 到 7.2 | 開頁 |
| QD-63 | Kyocera 氧化鋁材料頁 https://global.kyocera.com/prdct/semicon/search_material/detail/alumina.html | 表列 7.1、6.9、6.9、6.9、7.2、7.5、7.2 | 同一家的另一張表，最高 7.5 | 開頁 |

之前查到的另一個數字：Engineering Toolbox 氧化鋁 8.1 ppm（`evidence_st_b.md` U7-06，開頁）。

**第 31 題缺口**：直接寫「凸塊高 80 μm」的來源查無，80 落在 QD-59 到 QD-60 的數字之間。陶瓷的兩份都是 Kyocera，不算兩家獨立來源。
