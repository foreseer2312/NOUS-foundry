# S1 蒐證：請教工程師清單第 17–22、30 題

查看日期一律 2026-12-31。只列找到什麼，不判對錯、不提修改建議。

- 路徑縮寫：`fab/`＝`halls/semi/fab/`，`mod/`＝`halls/semi/modules/`。
- 層級：**開頁**＝打開原頁或 PDF 讀過；**摘要**＝只讀到期刊摘要、書目庫摘要或搜尋摘錄；**重算**＝自己算的。
- 用掉約 25 次搜尋。沒開成的原頁：ScienceDirect、IEEE Xplore、ACS、core.ac.uk（403），UiB 論文（只回空殼頁），NYCU 三份 PDF（404）。

## 先看：查無，或和來源並排時不一樣的

| 題 | 遊戲寫的 | 找到的 |
|---|---|---|
| 17 | 助聽器核心 0.38 V（教學值）；另一處 0.35 V | 商用助聽器晶片資料表：運作 0.76–0.88 V，自動調壓下限 0.50 V。研究晶片實測 0.5 V；0.40 V 是模擬。0.38 V 的助聽器核心實測：查無 |
| 18 | 多兩週驗證（教學值） | 週數：查無。用軟體關時脈：有三份原廠文件，前提是晶片設計時已做了那個開關 |
| 19 | 劑量約 1 × 10¹²／cm²，活化剩約八成 | 這個劑量的「溫度對活化」數字：查無。最接近的是 1.1 × 10¹⁴ 的曲線 |
| 20 | 用「幾個 9」決定晶圓收不收 | 查到的晶圓規格與出貨證明都列電阻率、摻質等，沒有「幾個 9」欄位；「幾個 9」出現在多晶矽原料的資料 |
| 21 | 晶棒尾段切出的多晶片走到電性測試 | 來源寫：整根重熔、切掉、切片前先驗無差排。流到電性測試的案例：查無 |
| 22 | 相鄰畫素亮度不同，因為碰到的晶界不同 | 晶界造成臨界電壓差異：兩份。另有來源把畫面條紋歸因於雷射能量變動 |
| 30 | 切換比例多半 0.1%–2%；1 fF；μ 固定 1,200 | 課本：邏輯 0.1、記憶體 0.02，而且定義和遊戲差 2 倍；每顆 0.54／0.18 fF（65 nm，不含導線）；μ＝1,200 對應約 0.9–1.2 × 10¹⁶／cm³ |

---

## 第 17 題　助聽器晶片核心電壓 0.38 V

**遊戲原句與位置**

- `fab/u3.yaml:979`：「助聽器晶片的核心電壓，想降到 0.38 V（教學值）。照它的漏電規格，關緊要約 {off} mV。運算量小，但至少要留 100 mV 開大（教學值）」
- `fab/u3.yaml:996`：「關得緊，留的也夠。會慢一點，助聽器付得起。」
- `mod/STD-LP-SEMI-0403.yaml:7`：「廠商想把電壓從 0.6 V 降到 0.35 V 來延長電池（簡化估算……）」；正解「關得住，但運算明顯變慢」。
- `fab/u3.yaml:539`、`:660` 也有 0.38 V，但情境是別的電晶體題（:655 是胎壓感測器），不是助聽器。

**已查過**：`evidence_st_a.md` U3-14 只有電池端 0.9／1.25／1.98 V（摘要）。這次把資料表打開，補到核心電壓。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QC-01 | onsemi Ezairo 8510 資料表 E8510/D（Rev. 0），表 2。https://www.onsemi.com/download/data-sheet/pdf/e8510-d.pdf | "VDDC active 0.76 / 0.78 / 0.88 V — Digital supply voltage in active mode; used as upper limit for adaptive voltage scaling"；"VDDC limit 0.50 / 0.51 — Digital supply voltage limit for adaptive voltage scaling"；"VDDC retention 0.50 / 0.53" | 助聽器用晶片。數位核心運作時 0.76–0.88 V；自動調壓的下限，最小 0.50、典型 0.51 V；記憶體保持模式最小 0.50 V | 開頁 |
| QC-02 | onsemi Ezairo 8300 資料表 E8300/D（Rev. 8）。https://onsemi.com/pdf/datasheet/e8300-d.pdf | VDDC active、limit、retention 三列數字同 QC-01 | 同一家的另一款，數字相同（同系列，不算獨立來源） | 開頁 |
| QC-03 | onsemi Ezairo 7160 SL 資料表 E7160/D（Rev. 12），表 3。https://www.onsemi.com/pub/Collateral/E7160-D.PDF | "RECOMMENDED MINIMUM VDDC LEVEL"：1.28–5.12 MHz → 0.73 V；5.13–10.24 → 0.82；10.25–12.8 → 0.85；12.81–15.36 → 0.88 | 較早一款。時脈越低，可用的核心電壓越低；最低建議 0.73 V | 開頁 |
| QC-04 | 陽明交大等，ISCAS 2014，"An Ultra-Low Voltage Hearing Aid Chip using Variable-Latency Design Technique"。https://ir.lib.nycu.edu.tw/handle/11536/124908 | "operates under near-threshold voltage region"；"fabricated in TSMC 65nm LP process. The measured results show that the power consumption achieves 500 μW at 0.5V and 6 MHz" | 助聽器研究晶片，65 nm，實測 0.5 V、6 MHz | 摘要（在機構典藏頁讀到全段摘要） |
| QC-05 | Univ. of Minnesota 等，IEEE TVLSI 2003，"Ultra-low-power DLMS adaptive filter for hearing aid applications"。https://doi.org/10.1109/tvlsi.2003.819573 | "Simulation results show that the DLMS adaptive filter can operate at 22 kHz using a 400-mV supply voltage"；"a … 8×8 carry save array multiplier test chip was fabricated … stable operation at a supply voltage of 0.30 V" | 助聽器用濾波器在 0.40 V 是**模擬**；0.30 V 實測的是一塊乘法器測試晶片，不是整顆助聽器晶片 | 摘要 |
| QC-06 | Zhai 等，IEEE TVLSI 2009，"Energy-Efficient Subthreshold Processor Design"。https://blaauw.engin.umich.edu/wp-content/uploads/sites/342/2017/11/378.pdf | "Silicon measurements of the Subliminal Processor show a maximum energy efficiency of 2.6 pJ/instruction at 360 mV supply voltage and 833 kHz operating frequency" | 感測器用處理器（不是助聽器），0.13 μm，實測在 0.36 V 最省能，時脈 833 kHz | 開頁 |
| QC-07 | "Low-Power Digital Signal Processor Design for a Hearing Aid"（2013）。https://www.researchgate.net/publication/264421227 | "Power consumption reduces by 90% when supply voltage is scaled from 1 V to 0.4 V without errors" | 助聽器 DSP 設計從 1 V 降到 0.4 V；是否為晶片實測，摘錄看不出來 | 摘要（搜尋摘錄） |

**缺口**：0.38 V 的助聽器核心實測或商品規格，查無。QC-04、05、07 沒看到全文；QC-06 證明的是「處理器可以在 0.36 V 工作」，用途不同、時脈也比 QC-01 到 04 低。

---

## 第 18 題　時脈閘控再驗證兩週；做好的晶片能不能用軟體關時脈

**遊戲原句與位置**

- `fab/u1.yaml:1080`：「丙：改設計關掉白工，剩 4.8 W，要多兩週驗證（教學值），時程來得及」；`:1085`「丙，多花兩週做驗證」；`:1100`「代價是兩週驗證，時程付得起」。
- `fab/u1.yaml:979-981`：時脈閘控的代價「改設計、重新驗證」；`:1000`「要改設計、重新驗證，速度不變」。
- `fab/u1.yaml:78`：「把沒事做的電路的時脈關掉，叫時脈閘控」；`:92`「手機系統會盡量讓沒事做的部分停下來」。
- `fab/u1.yaml` 開場：阿碼「手機燙到拿不住！」、沈課長「新晶片預算 5 W，算出來 6.4 W。週五要對策。」
- `mod/STD-LP-SEMI-0204.yaml:41`：「離交件只剩兩週，來不及改設計做時脈閘控」。
- `mod/MOD-SEMI-0204-DC.yaml:40`：「先對相機介面和無線模組做時脈閘控，沒事做時把時脈關掉」（題目沒說是設計中還是已做好的晶片）。

**已查過**：`evidence_st_a.md` U1-23（RTL 或合成階段插入、要等價驗證；兩週查無；量產後做法查無）。這次補量產後的做法。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QC-08 | TI UCD31xx 技術參考手冊 SNIU028E，9.7 節 "Power Disable Control or (Clock Gating Control)"。https://www.ti.com/document-viewer/lit/html/SNIU028D/GUID-88CEB97A-38B2-4E08-A7FC-4E6BD1E06CEB | "provides control bits that can enable or disable arrival of clock to several peripherals … If a specific peripheral is not used in a specific application the clock gate can be disabled in order to block the propagation of clock signal to that peripheral and therefore reduce the overall current consumption of the device" | 晶片裡有暫存器控制位元，寫程式就能擋住某個周邊的時脈，降低耗電 | 開頁 |
| QC-09 | Microchip，23.4.2.4 Peripheral Clock Masking。https://onlinedocs.microchip.com/oxy/GUID-8EEC42D5-8494-4492-9C61-54942C8844FE-en-US-1/GUID-AA642F86-38D1-4DFD-8780-4FB7C7E092DE.html | "All synchronous clocks can then be masked/unmasked individually by writing the corresponding bit in the Clock Mask registers"；"its synchronous clock is gated at the MCLK level, saving power consumption in the clock tree, but making the peripheral registers no more accessible"；"Clocks should only be switched off if it is certain that the module will not be used" | 寫暫存器就能個別關掉時脈，省時脈樹的電；代價是那個周邊的暫存器讀寫不到，確定不用才能關 | 開頁 |
| QC-10 | Microchip，5.1.7 Unused Peripherals。https://onlinedocs.microchip.com/oxy/GUID-496BDDB4-5627-433D-AB86-83A218578BF1-en-US-2/GUID-8361A01C-45AA-43A1-A86E-10127FB80B12.html | "it is recommended to shut down unused peripherals by disabling its clock signal. This is possible by using appropriate power reduction register (PRR) available in the device" | 原廠建議用晶片內建的省電暫存器，關掉沒用到的周邊的時脈 | 開頁 |
| QC-11 | Siemens EDA，Verification Horizons（2020-03-23）。https://blogs.sw.siemens.com/verificationhorizons/2020/03/23/the-many-flavors-of-equivalence-checking-part-3-how-slec-brings-automated-exhaustive-formal-analysis-to-low-power-clock-gating-verification/ | "if there is the slightest mistake in your low power control logic, your IP(s) will be shut down at the wrong times; potentially ruining the chip/system. Hence, the dozens of customers that I've seen use LPCG also add extra logic that can disable the clock gating logic." | 閘控邏輯有錯會在錯的時間關掉電路，所以要驗證；客戶常另外加一個能停用閘控的開關 | 開頁（工具廠商部落格） |
| QC-12 | arXiv 2608.30954，openMSP430 時脈閘控研究。https://arxiv.org/pdf/2608.30954 | "behavioral latch-based RTL gating is functionally correct in ideal RTL simulation (10/10 …) yet fails at gate level" | 手寫的閘控在 RTL 模擬全過，到閘級模擬卻失敗：加了閘控要重驗的一個實例 | 開頁（預印本） |
| QC-13 | Harris，CMOS VLSI Design 4th Ed. 第 7 講。https://pages.hmc.edu/harris/class/e158/lect7-power.pdf | "The best way to reduce the activity is to turn off the clock to registers in unused blocks … Requires determining if block will be used" | 降低切換最好的方法，是關掉沒用到的區塊的時脈；要先能判斷區塊會不會用到 | 開頁 |

**缺口**：「兩週」或任何加閘控後的驗證天數，查無（查過 clock gating verification schedule／ECO／tapeout weeks；Intel 論文 arXiv 1407.6342 的 "3-5 days" 講的是資料路徑證明的跑機時間，不是這件事）。QC-08 到 10 都是微控制器或電源控制器，手機處理器的對應文件沒查到。設計時沒放開關的晶片能不能事後補，沒有直接原句。

---

## 第 19 題　低劑量的磷，爐溫低多少，活化少兩成

**遊戲原句與位置**

- `fab/u5.yaml:374`：「退火的溫度不夠，磷卡在錯的位置，交不出電子，片電阻一樣偏高。」
- `fab/u5.yaml:1219`：「退火爐也說得通：溫度不夠，磷交不出電子，片電阻就偏高。真的會高多少，要看劑量和溫度。」
- `fab/u5.yaml:1744`：「退火爐 C。……有交出電子的磷只剩約八成」；`:1756`「C 爐的溫度真的偏低。」
- `fab/u5.yaml:1762-1765`：同樣劑量，爐子重新校正後 6,500 →「回到約 5,200」。
- `fab/u5.yaml:627`、`mod/FAB.yaml:223`：目標層 n＝1 × 10¹⁶、厚 1 μm，等於劑量 1 × 10¹²／cm²。
- `fab/u5.yaml:1357`：「D 的爐溫比設定低很多」；`mod/MOD-SEMI-0605-RM.yaml:62`：「3 號爐這週溫度偏低；退火不足時……片電阻也會偏高」。
- 遊戲沒有寫出爐溫幾度、低了幾度。

**已查過**：`evidence_st_b.md` U5-06（方向有；兩成的幅度查無）。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QC-14 | Keys，佛羅里達大學博士論文（2001），圖 12 與內文第 28–29 頁，轉引 [Web69]。https://ufdcimages.uflib.ufl.edu/AA/00/03/91/60/00001/phosphorusdefect00keys.pdf | "Figure 12. Isochronal (30 min) study of phosphorus implant activation"；圖例 "20 & 40 keV Phos, nominal dose 1.1x10¹⁴ cm⁻²"；"At 600°C … the implanted dopant has yet to be fully activated" | 磷植入後各溫度退火 30 分鐘，量導電電子數。600 °C 還沒完全活化 | 開頁 |
| QC-15 | 同上，自己從圖 12 讀點 | 450 °C 約 4 × 10¹²；525 約 5 × 10¹²；580 約 2.0 × 10¹³；650 約 3.7 × 10¹³；700 約 4.6 × 10¹³；760 約 3.7 × 10¹³（個／cm²） | 這條曲線上，650 °C 約是 700 °C 的八成；580 °C 約四成。但 760 °C 也比 700 °C 低，不是一路往上；最高點只有標稱劑量的四成多 | 重算（讀圖，誤差約一成） |
| QC-16 | 美國專利 US4584026，實施例 1。https://patents.google.com/patent/US4584026 | "phosphorus ions at 70 keV to a dosage of 10¹⁴ ions/cm² … annealed in nitrogen at 600°, 625°, 650°, 700°, 750°, 800° and 900° … 10 seconds"；"The wafers receiving only the phosphorus implant … did not reach an effective level of conductivity until about 750°. There was a modest increase in conductivity as the temperature was raised to 900°." | 只打磷的晶圓，退火 10 秒：約 750 °C 才到有效的導電程度，再升到 900 °C 只小幅增加。沒給百分比 | 開頁 |
| QC-17 | Nucl. Instrum. Methods B（2002），"Study of phosphorus implanted and annealed silicon by electrical measurements and ion channeling technique"。https://www.sciencedirect.com/science/article/abs/pii/S0168583X02008017 | "two domains of variation of the electrical activation (350–700 °C) and (800–1100 °C). … in order to achieve a complete electrical activation, the annealing temperature must belong to the second domain" | 磷的活化分兩段溫度；要完全活化，得在 800–1100 °C。摘錄提到含 10¹³／cm² 的樣本，數值沒看到 | 摘要（原頁 403） |
| QC-18 | 遊戲數字換算 | 5,200 ÷ 6,500 ＝ 0.80 | 遊戲要的是活化剩 80%（其他條件不變） | 重算 |

**缺口**：10¹² 級劑量的「溫度對活化比例」表或圖，查無（查過 isochronal／1e12／low dose／Hall effect／Crowder Morehead 等組合，書目庫也找過）。QC-14 到 16 的劑量約是遊戲的 100 倍，溫度也低於 QC-17 說的完全活化範圍。

---

## 第 20 題　晶圓進料會不會用「幾個 9」；單晶太陽電池用幾個 9

**遊戲原句與位置**

- 進料收不收：`fab/u0.yaml:12`「決定一箱新到的晶圓，收還是不收」；`:1387`「這箱 12 吋晶圓的檢驗紀錄。標示的純度是九個 9」；`:1505-1506` 選項「收。雜質 5 × 10¹³，少 20 倍；整片是單晶」「收。標籤寫九個 9，已經很純了」；`:1523`「三箱新貨今晚量純度：六個 9、九個 9、十一個 9。……明天哪箱被退？」
- `mod/MOD-SEMI-0104-DC.yaml:38`、`:50`、`mod/STD-LP-SEMI-0104.yaml:24`：進料選 8N／9N／10N／11N。
- 已有的說明：`fab/u0.yaml:82`「真的晶圓規格，多半標摻質種類和電阻率；這一站改看幾個 9，是教學用的簡化。」
- 太陽電池：`fab/u0.yaml:1000`「多晶矽太陽能電池約七到八個 9，單晶矽太陽能電池約九到十個 9，做晶片的約九到十一個 9。」（卡 F-SEMI-0006）

**已查過**：RatedPower（單晶 9N–10N）、Bernreuter、一筆 PERC 11N 摘錄。

**A. 晶圓進料**

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QC-19 | SEMI M1 商品頁（拋光單晶矽晶圓規格，公開的範圍與引用清單）。https://store-us.semi.org/products/m00100-semi-m1-specification-for-polished-single-crystal-silicon-wafers | "covers ordering information and certain requirements for high-purity (electronic grade), single crystal polished silicon wafers"；引用的測法含 "MF42 Conductivity Type"、"MF84 Resistivity"、"MF1188 Interstitial Oxygen"、"MF1391 Substitutional Atomic Carbon" | 晶圓訂購規格。整體稱「高純度（電子級）」；引用的測法是導電型、電阻率、氧、碳等。公開頁沒有看到用「幾個 9」分級 | 開頁（標準全文要付費，沒看到） |
| QC-20 | UniversityWafer 出貨證明範本。https://www.universitywafer.com/pdf/silicon-wafer-coc.pdf | 欄位：Wafer Diameter、Thickness、Orientation、Dopant Type、Resistivity Range、Crystal Growth…；量測表：Diameter、Thickness、TTV、Bow、Warp、Resistivity、Surface Roughness | 晶圓出貨證明列的欄位，沒有純度或「幾個 9」 | 開頁（經銷商範本） |
| QC-21 | InTech 專書章節（矽晶圓製造）2.2 節。https://cdn.intechopen.com/pdfs/26201/InTech-Defect_engineering_during_czochralski_crystal_growth_and_silicon_wafer_manufacturing.pdf | "Then the crystal quality (resistivity, oxygen and carbon content, dislocation-free state) is assessed on test wafers." | 晶圓廠自己驗晶體：電阻率、氧碳含量、有沒有差排 | 開頁 |
| QC-22 | Bernreuter Research。https://www.bernreuter.com/newsroom/polysilicon-news/article/a-silicon-purity-of-12n-only-exists-in-the-world-of-marketers/ | "when market participants talk about a silicon purity of x nines, they only refer to the purity regarding the concentration of dopants; other impurities (carbon, oxygen, hydrogen and metals) are not taken into account" | 市場說「幾個 9」只算摻質類雜質；文章講的是多晶矽原料 | 開頁 |

**B. 單晶太陽電池**

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QC-23 | ITIF 報告（2025-09）。https://www2.itif.org/2025-china-polysilicon.pdf | "averaging about 99.9999999 percent pure ("nine nines" or 9N) silicon for solar and 99.9999999999 percent pure (12N) for chips" | 太陽能用平均約 9N（沒分單晶、多晶），晶片用 12N。出處是一份市調報告。晶片 12N 和 QC-22 的說法不同 | 開頁 |
| QC-24 | RatedPower（既有，F-SEMI-0006）。https://ratedpower.com/glossary/polysilicon/ | "Solar grade for monocrystalline cells (mono grade): 9N to 10N" | 單晶電池 9N–10N | 開頁（前次） |
| QC-25 | Targray 太陽能級原生多晶矽規格。https://www.targray.com/solar/virgin-polysilicon | "Acceptors (B, Al) … ppba <2；Donors (P, As, Sb) … ppba <1" | 供應商規格：受子低於 2 ppba、施子低於 1 ppba。沒註明是給單晶還是多晶電池 | 開頁 |
| QC-26 | 換算 QC-25 | 1 ppba ＝ 10⁻⁹ ＝ 9N；兩項上限相加 3 × 10⁻⁹ | 這份規格的上限，換成「幾個 9」約 8.5N；實際出貨值可能更低 | 重算 |

**缺口**：真實晶圓廠的進料檢驗表、SEMI M1 與 PV17（太陽能多晶矽原料規格）全文，都沒看到。「單晶電池用 11N」的可開頁來源，查無。找到的說法分散在約 8.5N 到 10N。

---

## 第 21 題　晶棒長成多晶的那一段，會不會流到電性測試

**遊戲原句與位置**

- `mod/MOD-SEMI-0102-XP.yaml:33-34`：電性測試站「這片晶圓上 400 顆一樣的測試電晶體，有 70 顆的開啟電壓……和其他顆差了一截」。
- `mod/MOD-SEMI-0102-XP.yaml:38`：顯微鏡室「看得到許多不規則的區塊，邊界彎彎曲曲地交錯」；`:40`「這片切自一根晶棒的尾段；紀錄寫著拉到尾段時，爐溫曾經不穩。」；正解「這片長成了多晶」。
- `fab/u0.yaml` 0102 的示範：「一片晶圓上有 400 個相同的測試電晶體，其中 70 個表現不同……這片是多晶。」；`:500`「一片晶圓不小心長成多晶」。
- `fab/proof2.yaml:67`：「一根矽棒拉壞了，整根都是多晶。工廠把它敲碎、重新熔掉」。

**已查過**：`audit_story.md` 模-020、模-021 列為待問，沒有外部來源。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QC-27 | Hendawi 等，SiliconPV 2023（NTNU／SINTEF）。https://www.tib-op.org/ojs/index.php/siliconpv/article/download/888/953 | "a considerable proportion of the Si ingots are remelted due to the generation of dislocations or the so-called structure loss"；"Remelting the failed ingots is the only available solution in the industry"；"Three ingots have a clear particle hit on the surface, which caused an immediate transition to a multi-crystalline silicon structure" | 晶棒失去單晶結構的情況不少見，業界做法是重熔；有的從那一點起立刻轉成多晶。研究對象是太陽能產業的晶棒 | 開頁 |
| QC-28 | Hansson，Luleå 理工大學論文（2003），"Czochralski grown crystalline silicon: how to minimize and use material with structure loss"。http://urn.kb.se/resolve?urn=urn:nbn:se:ltu:diva-53053 | "In average about 15 kg may be lost from a SL ingot"；"The accuracy of the 30 mm cut, where the SL block is cut away, from the rest of the ingot, varied in relation to the point where slip could be detected."；"SL material sold for recycling" | 出事的那一段會從晶棒切掉、賣去回收；切的位置和看得到滑移的位置之間有誤差。文中材料含電子級 | 摘要 |
| QC-29 | InTech 專書章節 2.2 節（同 QC-21） | "First, the crystal crown and tail are cut off and the crystal body is divided into several pieces. Then the crystal quality (resistivity, oxygen and carbon content, dislocation-free state) is assessed on test wafers. … Silicon wafers are sliced from the crystal sections" | 先切掉頭尾，再用測試片驗電阻率、氧碳、有沒有差排，之後才大量切片 | 開頁 |
| QC-30 | 信越半導體專利 US10113247B2。https://patents.google.com/patent/US10113247B2/en | "since single-crystallization of a crystal formed in a subsequent process is impaired, a value as a product is lost. Thus, if a dislocation is generated in an early stage …, a single crystal manufactured thus far is again molten" | 出現差排後面就長不成單晶，失去產品價值；早期發生就整根熔回去重拉 | 開頁 |
| QC-31 | 專利 US12467877B2（單晶矽缺陷偵測）。https://patents.google.com/patent/US12467877B2/en | "It is advantageous to detect such defects at the crystal stage and before wafer manufacturing, e.g., prior to slicing individual wafers." | 這類缺陷最好在晶棒階段、切片之前就抓出來 | 開頁 |

**缺口**：多晶片混進出貨、一路走到客戶端電性測試的公開案例，查無；「絕對不會流出」的原句也查無。漏檢率查無。

---

## 第 22 題　螢幕相鄰畫素亮度不均，主因是不是晶界

**遊戲原句與位置**

- `fab/u0.yaml:527`：「有些手機螢幕的電晶體，做在玻璃上的一層多晶矽薄膜裡。工程師發現，相鄰的畫素亮度有一點不同」。
- `fab/u0.yaml:542`：「薄膜由許多小晶粒組成。每個電晶體碰到的晶界數量和位置不同，電流就有大有小，亮度跟著不同。」（正解「每個電晶體碰到的晶界不同」；另兩個選項是「原子大小不一」「表面沒磨亮」）

**已查過**：`evidence_st_a.md` U0-12，只有專利說電性不均勻，沒寫晶界數量。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QC-32 | Ho、Panagopoulos 等，IEEE Trans. Electron Devices 2012，"A Physical Model for Grain-Boundary-Induced Threshold Voltage Variation in Polysilicon Thin-Film Transistors"。https://doi.org/10.1109/ted.2012.2205387 | "Grain boundaries (GBs) in the channel region of polysilicon thin-film transistors (poly-Si TFTs) lead to large variations in the performance of TFTs"；"considering not only the number but also the position and orientation of each GB in 3-D space. The estimated threshold voltage variations show a good agreement with experimental data" | 通道裡的晶界讓電晶體表現差很多；模型把晶界的數量、位置、方向都算進去，和實驗相符 | 摘要（全段） |
| QC-33 | SID 論文 P-231（AMOLED 畫素電路）。https://sid.org/Portals/sid/Files/SID-Digest/docs/P-231.pdf | "deviation of the threshold voltage (VTH) caused by randomly formed grain boundaries in LTPS TFTs, which negatively affect the driving performance and reliability of AMOLED display"；"AMOLED displays also have to solve other problems … degradation of OLEDs … IR Drop" | 隨機形成的晶界造成臨界電壓偏差，影響 AMOLED。同一段也列出別的不均來源：OLED 老化、電源線壓降 | 開頁 |
| QC-34 | LG.Philips LCD，IMID 2007。https://koreascience.kr/article/CFKO200724282630990.pdf | "the light intensity of each pixel in an AMOLED is very sensitive to the characteristics of driving transistors"；"we can conclude that the variations are originated from laser … the variation along the laser scan comes from the fluctuation of excimer laser energy during the exposure and scan" | 每個畫素的亮度對驅動電晶體很敏感；這篇看的是週期性條紋，歸因於準分子雷射的能量變動 | 開頁 |
| QC-35 | 專利 US7199397B2。https://patents.google.com/patent/US7199397B2/en | "Mura defects … are attributed to pulse-to-pulse variations in the laser beam energy that is used to crystallize the amorphous silicon film" | 畫面的不均條紋（mura）歸因於每一發雷射能量不同 | 開頁 |
| QC-36 | Coherent，IMID 2007。https://koreascience.kr/article/CFKO200724282631339.pdf | "current driven AMOLED devices are susceptible to threshold voltage variations that are challenging to eliminate in polycrystalline material" | 臨界電壓的差異，在多晶材料裡很難完全消除 | 開頁 |

**缺口**：把「相鄰兩個畫素的亮度差」直接量出來、並算出晶界占多少的來源，查無，所以「主因」沒有量化依據。來源大致分兩類：晶界講的是電晶體之間的隨機差異（QC-32、33），雷射能量講的是成條的條紋（QC-34、35）。

---

## 第 30 題　切換比例 0.1% 到 2%、節點電容 1 fF、遷移率固定 1,200

### 30-A 切換比例與 1 fF

**遊戲原句與位置**

- `fab/u1.yaml:626`：「這一站的電容取 1 fF（教學值）」；`:639`「這一站的切換比例，都取教學值」。
- 定義：`fab/u1.yaml:905`、`fab/proof2.yaml:268`「只算切換，充電或放電各算一次」；式子 `½ × C × V² × 電晶體數 × 切換比例 × 時脈`。
- 比例：`u1.yaml:677` 滑桿 0.05–0.15%；`:659` 0.8%；`:828` 1.2／0.5%；`:890` 1.5%；`:905` 0.1%；`:925` 1%；`:1153` 1.2→0.9%；`:1402` 2%；`proof2.yaml:268` 0.2%、`:286` 2%；`mod/MOD-SEMI-0203-SV.yaml:38` 1.2%；`mod/MOD-SEMI-0205-RM.yaml:36` 約 1%。
- 電容：多為 1 fF，另有 0.5、0.6、0.8、1.2、1.5、2 fF（`u1.yaml:659`、`:1414`、`:890`、`proof2.yaml:286`、`u1.yaml:877`、`:1389`）。
- `halls/semi/teaching.yaml` S6：「1 fF 與 1% 的切換比例這次沒查到來源」。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QC-37 | Harris，CMOS VLSI Design 4th Ed. 第 7 講（既有來源，這次重讀定義）。https://pages.hmc.edu/harris/class/e158/lect7-power.pdf | "If the signal is a clock, α = 1；If the signal switches once per cycle, α = ½"；"Pswitching = αCVDD²f"；"Depends on design, but typically α ≈ 0.1" | 課本的 α：每拍切換一次算 ½，功耗用 αCV²f。一般邏輯約 0.1 | 開頁 |
| QC-38 | 同上，例題 | "1 billion transistor chip；50M logic transistors … Activity factor = 0.1；950M memory transistors … Activity factor = 0.02；1.0 V 65 nm process；C = 1 fF/μm (gate) + 0.8 fF/μm (diffusion)"；Clogic = 27 nF，Cmem = 171 nF；"Neglect wire capacitance" | 10 億顆電晶體的例子：邏輯 0.1、記憶體 0.02；不含導線 | 開頁 |
| QC-39 | 換算 QC-38 的每顆電容 | 27 nF ÷ 5,000 萬 ＝ 0.54 fF；171 nF ÷ 9.5 億 ＝ 0.18 fF | 65 nm、不含導線：邏輯每顆約 0.54 fF，記憶體約 0.18 fF | 重算 |
| QC-40 | 換算 α 的定義 | 遊戲：P ＝ ½CV² × N × s × f；課本：P ＝ αCV²f → s ＝ 2α | 同一件事，遊戲的「切換比例」是課本 α 的 2 倍。α 0.1 → s 20%；α 0.02 → s 4%。照顆數平均，QC-38 整顆 α 2.4% → s 4.8% | 重算 |
| QC-41 | Harris 2004 版第 18 講。https://pages.hmc.edu/harris/class/e158/04/lect18.pdf | "Static CMOS logic gates: activity factor = 0.1；Memory arrays: activity factor = 0.05 (many banks!)"；"1.2 V 100 nm process；Cg = 2 fF/μm" | 舊版例題：記憶體取 0.05（同一作者，不算獨立來源） | 開頁 |

**缺口**：整顆晶片平均 0.1%–2% 的實測或原廠數字，查無；先進製程每個節點的電容（fF）也查無（Intel 論壇只回覆 Cdyn 不公布，摘要）。課本例題是 65 nm、100 nm。

### 30-B 電子遷移率固定 1,200

**遊戲原句與位置**

- `fab/u5.yaml:610`：「μ 取 1,200 cm²/(V·s)，這是教學值，濃度在 10¹⁶／cm³ 附近才適用。這一站的題目都用它算。真實的 μ 會隨濃度變，算出來會差一點。」
- `fab/u5.yaml:598`、`:735`、`:823`、`:835`、`:848`、`:865`、`:1683`，`fab/proof2.yaml:917`、`:931`：n 從 0.3 到 2.5 × 10¹⁶／cm³。
- `mod/MOD-SEMI-0603-SV.yaml:38`、`:82`、`:98`：劑量 ÷ 厚度 ＝ 5 × 10¹⁶、1 × 10¹⁷、1.29 × 10¹⁷／cm³，μ 都用 1,200（標教學值）。
- `mod/MOD-SEMI-0602-LB.yaml:75`：「遷移率固定用 1,200（教學值；濃度很高時實際會變小）」。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QC-42 | CERN Allpix Squared 文件，Masetti 模型，參數取自 Masetti 等 1983 年論文表 I（磷）。https://allpix-squared.docs.cern.ch/docs/06_models/02_carrier_mobility | "taken from Table I of [masetti] for phosphorus"：μ₀ 68.5、μmax 1414、Cr 9.20 × 10¹⁶、α 0.711、μ₁ 56.1、Cs 3.41 × 10²⁰、β 1.98 | 摻磷矽的電子遷移率公式與參數（300 K） | 開頁（轉引，原論文沒看到） |
| QC-43 | 同頁，Arora 模型 | μmin 88.0；μ₀ 7.40 × 10⁸ × T^−2.33；Nref 1.26 × 10¹⁷；α 0.88（300 K） | 另一組獨立發表的公式 | 開頁（轉引） |
| QC-44 | 用 QC-42、43 算 | 見下表 | — | 重算 |

式子（N 是每立方公分的磷濃度，300 K）：

- Masetti：μ ＝ 68.5 ＋ (1414 − 68.5) ÷ [1 ＋ (N ÷ 9.2×10¹⁶)^0.711] − 56.1 ÷ [1 ＋ (3.41×10²⁰ ÷ N)^1.98]
- Arora：μ ＝ 88 ＋ 7.4×10⁸ × 300^−2.33 ÷ [1 ＋ (N ÷ 1.26×10¹⁷)^0.88]
- 電阻率差 ＝ 1,200 ÷ μ − 1（正的代表模型算出的電阻率比遊戲高）

| N（／cm³） | 用在哪 | Masetti μ | Arora μ | 電阻率差（Masetti／Arora） |
|---|---|---|---|---|
| 3 × 10¹⁵ | u5:865 | 1,306 | 1,295 | −8%／−7% |
| 5 × 10¹⁵ | u5:735 | 1,263 | 1,271 | −5%／−6% |
| 8 × 10¹⁵ | u5:823 | 1,213 | 1,238 | −1%／−3% |
| 1 × 10¹⁶ | u5:610、627 | 1,184 | 1,218 | ＋1%／−1% |
| 2 × 10¹⁶ | u5:598 | 1,074 | 1,133 | ＋12%／＋6% |
| 2.5 × 10¹⁶ | proof2:917 | 1,032 | 1,097 | ＋16%／＋9% |
| 5 × 10¹⁶ | 0603-SV:38 | 885 | 955 | ＋36%／＋26% |
| 1 × 10¹⁷ | 0603-SV:82 | 721 | 777 | ＋66%／＋54% |
| 1.29 × 10¹⁷ | 0603-SV:98 | 662 | 708 | ＋81%／＋69% |

μ 剛好 1,200 的濃度：Masetti 約 0.9 × 10¹⁶，Arora 約 1.2 × 10¹⁶。

**缺口**：兩個模型都是從同一頁轉引，1982、1983 年原論文沒打開。沒有另外查 ASTM／SEMI 的電阻率換算標準。
