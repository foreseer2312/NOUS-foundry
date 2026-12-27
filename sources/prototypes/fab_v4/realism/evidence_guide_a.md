# 蒐證 s1a：真實晶圓廠圖解（原廠、晶圓廠、材料廠來源為主）

只列找到什麼，不下判定。蒐證日 2026-12-24（UTC）。

**層級（請先看）**
- **開頁**：打開了該網頁，原句由抓取工具從頁面抽出。工具會截短句子，所以多半是片段；我沒有再用原始網頁逐字核對。
- **摘要**：只看到搜尋結果的整理，沒開原頁。英文可能不是逐字，用之前要開原頁核對。
- **摘要（網址未對上）**：摘要沒說清楚句子出自哪一頁，列的是候選網址。
- **既有**：來自 evidence_A.md／evidence_B.md，本輪沒重查，層級照該檔。

---

## 一、曝光機裡面有什麼

### 1. 部件、位置、光的順序

| 說法 | 網址 | 原句（附中文） | 層級 |
|---|---|---|---|
| 光源是 ArF 雷射 | https://www.asml.com/en/products/duv-lithography-systems/twinscan-nxt1980di | "reinforce proven 6 kHz ArF laser technology to provide high power to support high throughput"（用 6 kHz ArF 雷射提供高功率） | 開頁 |
| 波長 193 nm、投影鏡頭 | 同上 | "1.35 NA 193 nm catadioptric projection lens"（193 nm 反射折射式投影鏡頭） | 既有 |
| 雷射放在別的房間 | https://www.laserfocusworld.com/lasers-sources/article/16550829/stable-beam-delivery-expands-excimer-laser-use | "The laser used for these processes is operated in another room to avoid taking"（後文：佔用無塵室空間） | 開頁 |
| 雷射離得很遠 | 同上 | "These tolerances must be maintained with the laser located often as much as 50 to 75 ft away."（常遠達 50–75 英尺，約 15–23 公尺） | 開頁；較舊的一般準分子雷射文章，不是現行浸潤式機台 |
| 光束走封閉管路 | 同上 | "The beam path of the 3D BDS itself is enclosed in thin-walled, 2.5-in.-diameter aluminum tubing"（光路包在鋁管裡，可充氮） | 開頁 |
| 光路外罩要充氣（獨立來源 2） | US7230964／US6704339（Cymer 專利） | "enclose the laser beam path between the laser and the lithography and to purge the enclosure with a gas" | 既有，摘要 |
| 照明系統 | ASML NXT 產品頁 | "FlexRay Prepared Illuminator"（可調照明器） | 摘要（網址未對上） |
| 雙晶圓台 | https://www.asml.com/news/stories/2021/twinscan-20-years-innovation | "…lithography system platform with two complete wafer table modules"（兩個完整的晶圓台模組） | 開頁 |
| 一台曝光、一台量測 | 同上 | "When the wafer on table one is being exposed, another wafer is loaded on table two and then aligned and mapped."（一片曝光時，另一片裝載、對準、測繪） | 開頁 |
| 量測含對焦與對準 | https://www.sec.gov/Archives/edgar/data/0000937966/000095012311013996/u09689e20vf.htm （ASML FY2010 年報） | "Wafer measurement, including focus and alignment, is completed on the dry stage."（量測，包括對焦與對準，在乾的那一台完成） | 開頁 |
| 測高＝曝光前的高度圖 | EP1457828（ASML 專利，S-EP14） | chuck spot 的判斷資料來自曝光前量的高度圖 | 既有，全文 |
| 光罩與晶圓對位（獨立來源 2：Nikon） | https://www.nikon.com/products/semi/technology/story03.htm | "Nikon uses multiple sensors to position the photomask and silicon wafer at the nanometer level with extreme precision."（用多個感測器做奈米級對位） | 開頁 |
| 浸潤水 | https://www.asml.com/en/news/stories/2023/how-immersion-lithography-saved-moores-law | "…containing a layer of water between the lens and wafer"；"adding a layer of purified water under the lens to sharpen the resolution"（鏡頭與晶圓之間有一層純水） | 開頁 |
| 圍住水的環 | 同上 | "this new part of the lithography system formed a ring around the last lens element to control the puddle"（最後一片鏡片外圍的環，控制水） | 開頁 |
| 外殼 | evidence_A A-01、A-05 | 實機與產品圖都是整面平板外殼，鏡頭與台子不外露 | 既有，看圖 |
| 很多感測器 | https://www.asml.com/en/technology/lithography-principles/measuring-accuracy | "Hundreds of sensors, including position, temperature, energy and motion sensors, measure every aspect within the system." | 開頁 |

缺口：
- 「雷射在樓下（subfab）」：兩次搜尋都沒有來源直接寫。只有「另一個房間」「50–75 英尺外」。
- 「雷射 → 照明 → 光罩 → 鏡頭 → 水 → 晶圓」寫成一整串的原廠句子：沒找到，上表是分段的。
- 光罩台的位置：沒有原廠文字。Canon 頁面打開了，但沒有曝光機說明。

### 2. 縮小倍率、step-and-scan、每小時片數

| 說法 | 網址 | 原句 | 層級 |
|---|---|---|---|
| 縮小 4 倍，一區 26×33 mm | https://www.asml.com/en/products/duv-lithography-systems/twinscan-nxt1980di | "in-line design supporting full 26 x 33 mm field size, 4X reduction and reticle compatibility with existing designs" | 開頁 |
| 倍率 4 或 5（獨立來源 2） | 曝光機專利（美國專利局，候選 US5828573、US6385498） | "smaller (usually by some integer factor such as four or five) than the actual reticle pattern" | 摘要（網址未對上） |
| step-and-scan | NXT:1980Di 同頁 | "this step-and-scan system is a high-productivity, dual-stage immersion lithography tool" | 開頁 |
| 掃描的意思（獨立來源 2） | 同上專利群 | "with 'step-and-scan' steppers, the reticle pattern is scanned to expose each die"（掃過光罩圖案，逐區曝光） | 摘要（網址未對上） |
| 330 片／時 | https://asml.com/en/products/duv-lithography-systems/twinscan-nxt1980fi | 摘要寫 NXT:1980Fi 330 wafers per hour | 摘要 |
| 295 片／時 | https://www.asml.com/products/duv-lithography-systems/twinscan-nxt2050i | 摘要寫 NXT:2050i 295 wafers per hour | 摘要 |
| 超過 300 片／時 | https://www.asml.com/news/stories/2021/twinscan-20-years-innovation | "the first lithography system of any kind capable of processing more than 300 wafers per hour"（指哪一款，抽出的句子沒寫；同頁另提 2020 年中出貨的首台乾式 NXT） | 開頁 |
| 148 片／時（舊機型） | ASML FY2010 年報（網址見第 1 題） | 2009 年 XT:1950i："improved throughput of 148 wafers per hour" | 開頁 |

### 3. 旁邊連著 track

| 說法 | 網址 | 原句 | 層級 |
|---|---|---|---|
| 塗佈顯影機與曝光機連線 | https://www.epfl.ch/research/facilities/cmi/equipment/photolithography/tel-cleantrack-act-8/ | "a coater and developer track in-line with the ASML PAS5500/350C stepper"（與 ASML 步進機連成一線） | 開頁；大學設施、舊機型 |
| 有專門接口 | 同上 | "IFB is the block in charge of connecting the track to the exposure unit." | 開頁 |
| 機械手來回送片 | 同上 | "shuttles wafers between PRB and the ASML stepper" | 開頁 |
| 兩邊速度不同，用暫存區緩衝 | 同上 | "A 25-slot BUFfer … is used to level an eventual difference in speed between the track and the stepper." | 開頁 |
| 獨立來源 2：TEL 與 imec 論文 | SPIE 作者頁（網址未對上） | "the latest inline cluster is evaluated using the ASML NXE:3100 pre-production EUV scanner and the CLEAN TRACK LITHIUS Pro -EUV coater/developer" | 摘要 |

---

## 二、曝光機怎麼搭起來

### 4. 原廠組好測試、拆箱運送

| 說法 | 網址 | 原句 | 層級 |
|---|---|---|---|
| 出貨前在原廠無塵室測試 | https://www.sec.gov/Archives/edgar/data/0000937966/000115697308000868/u56735exv99w2.htm （ASML 2008 年 6-K） | "Each system undergoes, prior to shipment, a 'Factory Acceptance Test' in ASML's clean room facilities," | 開頁 |
| 達規格且客戶簽收（或放棄簽收）才出貨 | 同上 | "…only after all specifications are met and customer sign-off is received or waived." | 開頁 |
| High-NA EUV 改在客戶端直接組裝 | https://techpowerup.com/327720/intel-completes-second-asml-high-na-euv-machine-installation （2024-10） | 摘要：新組裝法讓機台直接在客戶端安裝，省去拆開再重組 | 摘要，轉述 |

**運送數字（全部是 EUV）**

| 機型／年份 | 數字 | 網址 | 原句 | 層級 |
|---|---|---|---|---|
| EUV，Intel 愛爾蘭 Fab 34，2022 | 4 架 747、35 輛以上卡車 | https://www.engineersireland.ie/Engineers-Journal/Technology/fab-news-intels-eagle-has-landed-extreme-ultraviolet-lithography-system-arrives-in-leixlip | "It was first transported by four Boeing 747 cargo planes with pieces weighing up to 15 tonnes each."；"…carried by 35-plus trucks." | 開頁。這台是從 Intel 奧勒岡廠運來，不是從 ASML 出廠 |
| 同一台 | 10 萬零件、3,000 條電纜、4 萬顆螺栓 | 同上或 eenewseurope | "100,000 parts, 3,000 cables, 40,000 bolts and more than a mile of hosing" | 摘要（網址未對上） |
| High-NA EUV EXE:5000，2023 年底至 2024 | 約 250 箱，含 13 個大貨櫃 | https://www.tomshardware.com/tech-industry/semiconductors/intel-shares-biggest-unboxing-video-ever-as-asmls-dollar380-million-high-na-lithography-machine-is-installed-in-oregon-fab ；https://www.aol.com/news/asml-ships-first-high-na-171107126.html （路透） | 摘要：250 crates，including 13 large containers | 摘要；兩家媒體同數字，可能同源 |
| 「最新、最大的機台」 | 3 架波音貨機、20 輛卡車 | https://www.dhl.com/global-en/delivered/innovation/focus-on-the-details.html | "require 20 trucks to transport and fill the holds of three Boeing cargo aircraft" | 摘要 |
| EUV | 3 架 747、40 個貨櫃、20 輛卡車 | 某物流文章（候選 https://semiconductor-digest.com/tag/logistic ） | 摘要 | 摘要（網址未對上） |

缺口：**DUV 的箱數、飛機數、卡車數查不到**（三次搜尋）。

### 5. 廠房要先準備什麼

| 項目 | 網址 | 原句 | 層級 |
|---|---|---|---|
| 電、冷卻水、氣體、化學品、排氣、網路 | https://www.exyte.net/About-Us/Innovation-And--Experts/Tool-Install-Meeting-demands-of-complex-semiconductor-projects | "including power, cooling water, process gases, chemicals, exhaust systems, and data networks" | 開頁；泛指各種機台 |
| 天車、底座、加高天花板（EUV） | engineersireland（同第 4 題） | "The standard fab ceiling height had to be increased by 10 feet to house the enormous in situ cranes,"；"installed above the cleanroom so that the machine can be assembled onto its pedestal." | 開頁 |
| 佔四個樓層（EUV） | 同上 | "It spans four levels of the factory, from the basement, through to the Subfab, Fab"（句子被截） | 開頁 |
| 廠房準備 18 個月（EUV） | 同上 | "It has taken 18 months of design and construction activity to prepare the Fab 34 building to receive the machine." | 開頁 |
| 高架地板 | evidence_B B-01 | 針測機照片下方是有孔高架地板（不是曝光機） | 既有，看圖 |

缺口：DUV 的底座、隔振、天車、純水、高架地板規格，以及雷射所在樓層，都查不到公開文件。

### 6. 搬入流程與誰做

| 說法 | 網址 | 原句 | 層級 |
|---|---|---|---|
| tool install 的意思 | Exyte（同第 5 題） | "Tool Install is the process of bringing semiconductor manufacturing equipment into a fab"（摘要後半：定位並接上所需系統） | 開頁 |
| 運到後在客戶端重測 | ASML 2008 年 6-K（同第 4 題） | "Although each system's performance is re-tested upon installation at the customer's site," | 開頁 |
| 裝機由原廠安裝工程師做 | https://www.asml.com/en/products/customer-support | "performed by qualified and skilled install engineers and using ASML standard sequences and procedures."（這句在講機台搬遷） | 開頁 |
| 原廠＋承包商＋廠方一起（EUV） | engineersireland | "More than 100 ASML staff are now supporting the build and set up of the system"；"together with teams of trade contractors, Intel engineers and technicians." | 開頁 |
| 組好後還要校正（High-NA） | Tom's Hardware（同第 4 題） | "ASML and Intel engineers will still need to calibrate it" | 摘要 |
| 廠方設備工程師負責裝機與驗證 | TSMC 職缺（候選 https://careers.tsmc.com/en_US/careers/JobDetail/Principal-Equipment-Engineer-Multiple-Positions-9938/19705 ） | "Install and qualify new tool sets according to planned schedules to add capacity in a timely manner." | 摘要（網址未對上） |
| 驗收後才進製程驗證 | https://www.nanocenter.umd.edu/fablab/documents/safety.checklists_for_bringing_fablab_tools_on_line.doc | 摘要：工程、廠商簽核後，確認機台可進行 process qualification；至少跑 20 次建立 SPC | 摘要；大學實驗室，數字是該校的 |
| 有業界標準流程 | SEMI E70（store-dev2.semi.org 的 E70 頁） | 摘要：從採購到驗收的 tool accommodation 通用流程 | 摘要 |

缺口：
- 「SAT」一詞的原廠定義查不到；ASML 文件寫的是「在客戶端重測」。
- move-in、hook-up、開機、試印各自的定義沒有找到官方逐項說明。
- 廠務與製程工程師在裝機時各做什麼，查不到。

### 7. 從搬入到量產多久

| 說法 | 網址 | 原句 | 層級 |
|---|---|---|---|
| High-NA EUV 校正要數週到數月 | Tom's Hardware（同第 4 題） | "This will take weeks if not months." | 摘要，媒體說法 |
| High-NA EUV 約 8–9 個月 | semiwiki 論壇 | "the installation and qualification time is still around 8-9 months" | 摘要；**網友留言，不是官方** |
| 早期 ArF 機強調縮短安裝時間 | https://asml.com/en/news/press-releases/2001/asml-ships-at1100-arf-imaging-system | 摘要：模組化設計縮短安裝時間，沒寫幾週 | 摘要 |

缺口：**DUV 從搬入到量產的時間查不到。** ASML 客服頁沒有寫安裝時間。

---

## 三、晶片的製程流程

### 8. 沙 → 矽 → 矽棒 → 晶圓

| 說法 | 網址 | 原句 | 層級 |
|---|---|---|---|
| 沙熔化、純化、結晶成矽棒 | https://news.samsungsemiconductor.com/global/inside-the-chip-the-fascinating-journey-of-semiconductor-manufacturing-part-1/ | "heating sand until it melts and then purifying and crystallizing it into a silicon ingot" | 開頁 |
| 切成薄片 | 同上 | "The ingot is sliced into ultra-thin discs known as wafers." | 開頁 |
| 多晶矽熔化（獨立來源 2：MKS） | https://www.mks.com/n/crystal-silicon-wafer-manufacturing | "The charged crucible is electrically heated to a temperature sufficient to melt the polysilicon (greater than 1421ºC)." | 開頁 |
| 晶種浸入熔湯拉晶 | 同上 | "a small seed crystal, mounted on a rod, is lowered into the molten silicon." | 開頁 |
| 切片 | 同上 | "it is cut into thin slices using either a diamond encrusted blade or a steel wire." | 開頁 |
| 拋光後單面如鏡 | 同上 | "It has a highly reflective, scratch and damage free surface on one side on which semiconductor devices can be fabricated." | 開頁 |

另見 evidence_B B-43 至 B-70（既有）：原料是沙漠沙或高純石英、三氯矽烷蒸餾、西門子還原爐、柴氏爐。
缺口：SUMCO、信越、Siltronic 的官方頁沒搜到。

### 9. 一層怎麼做

ASML 六步驟頁：https://www.asml.com/en/news/stories/2021/semiconductor-manufacturing-process-steps （開頁）

| 步驟 | 原句 |
|---|---|
| 沉積 | "Thin films of conducting, isolating or semiconducting materials"（導電、絕緣或半導體薄膜鋪上晶圓） |
| 塗光阻 | "The wafer is then covered with a light-sensitive coating called 'photoresist', or 'resist' for short." |
| 曝光 | "Lithography is a crucial step in the chipmaking process,"（用 DUV 或 EUV 光照晶圓） |
| 烘烤、顯影 | "the wafer is baked and developed, and some of the resist is washed away to reveal a 3D pattern of open channels." |
| 蝕刻 | "The next step is to remove the degraded resist to reveal the intended pattern."（該頁把顯影也寫在蝕刻這一節） |
| 離子植入 | "Directing electrically charged ions into the silicon crystal allows the flow of electricity to be controlled," |
| 去光阻 | "the remaining sections of resist that were protecting areas that should not be modified are removed." |

| 說法 | 網址 | 原句 | 層級 |
|---|---|---|---|
| 氧化 | 三星 part 1（同第 8 題） | "oxygen or water vapor is sprayed on the wafer surface to form a uniform oxide film." | 開頁 |
| 光刻順序（獨立來源 2：日本半導體歷史館） | https://shmj.or.jp/english/pdf/em/exhibi2455E.pdf | "photolithography was processed in the order of photoresist coating, pre-bake, exposure, development, post-bake, and UV cure" | 摘要 |
| 蝕刻（三星） | 三星半導體新聞室系列（候選 https://news.samsungsemiconductor.com/global/?p=2742 ） | "uses a liquid or gas etchant to selectively remove unnecessary parts" | 摘要（網址未對上） |

缺口：每層之後的清洗與 CMP，本輪沒有找到原廠一句話說明（MKS 的 CMP 是講裸晶圓拋光）。

### 10. 層數、步驟數、時間

| 說法 | 網址 | 原句 | 層級 |
|---|---|---|---|
| 最多約 100 層 | https://www.asml.com/en/technology/all-about-microchips/how-microchips-are-made | "Modern chips can have up to 100 layers, which all need to align on top of each other with nanometer precision" | 開頁 |
| 幾十層；3D NAND 到 175 層 | ASML 六步驟頁（2021） | "Chips are made up of dozens of layers."；"reaching up to 175 layers" | 開頁 |
| 數百步 | ASML how-microchips-are-made | "The microchip manufacturing process involves hundreds of steps" | 開頁 |
| 數百步（獨立來源 2：瑞薩） | https://www.renesas.com/us/en/blogs/semiconductor-device-manufacturing-process-challenges-and-opportunities | "The wafer may be subjected to hundreds of different process steps." | 開頁 |
| 最多 4 個月 | ASML how-microchips-are-made | "can take up to four months from design to mass production"（**起點寫的是「設計」**） | 開頁 |
| 晶圓製造最多 16–18 週，封測 8–10 週 | 瑞薩 | "The entire wafer fabrication process can take up to 16 - 18 weeks."；"The packaging and testing process can take up to 8-10 weeks." | 開頁 |
| 平均 11–13 週，最多 15 週 | https://wikipedia.com/wiki/Device_yield （維基 Semiconductor device fabrication） | "fabrication can take up to 15 weeks, with 11–13 weeks being the industry average" | 摘要 |

缺口：「1000 步以上」沒有找到來源。

### 11. BEOL → 針測 → 切割 → 封裝 → 成品測試

| 說法 | 網址 | 原句 | 層級 |
|---|---|---|---|
| 四大階段 | 瑞薩（同上） | "The process typically involves four major stages"（晶圓製造、晶圓測試、組裝封裝、成品測試） | 開頁 |
| 切割 | ASML 六步驟頁 | "To get the chips out of the wafer, it is sliced and diced with a diamond saw into individual chips." | 開頁 |
| 金屬接線 | 三星系列（網址未對上） | 摘要：常用鋁、銅、鎢 | 摘要 |
| 切割前先測每顆晶粒 | 三星系列（網址未對上） | "EDS is a quality control phase where each chip is tested to ensure it functions as intended." | 摘要 |
| 封裝後高溫成品測試 | https://news.samsung.com/global/eight-major-steps-to-semiconductor-fabrication-part-9-packaging-and-package-testing （開頁逾時） | "final test examines the products' electrical characteristics and functions at high temperatures" | 摘要 |
| 針測在製造與組裝之間 | 美國專利 US7218093（候選） | 摘要：晶圓切割前逐顆做電性檢查 | 摘要（網址未對上） |

---

## 四、真實工程師怎麼工作

### 12. 異常怎麼被發現

| 說法 | 網址 | 原句 | 層級 |
|---|---|---|---|
| FDC 看機台自己的感測訊號 | https://www.pdf.com/products/exensio-analytics-platform/modules/process-control/ | "judging a tool's health from its own sensor traces instead of the finished wafer." | 開頁；軟體廠商 |
| SPC 逐點比對界限 | 同上 | "Statistical process control (SPC) rules compare each trace point to proven limits." | 開頁 |
| 觸發規則就擋貨 | 同上 | "An out-of-control action plan (OCAP) holds the lot the moment a rule trips." | 開頁 |
| 數秒內警報 | 同上 | "An alarm reaches the floor within seconds of a tool's faulting trace." | 開頁 |
| 自動暫停、擋貨、停機 | https://www.sap.com/products/scm/partners/pdf-solutions-inc-exensio-process-control.html | "pause processing, hold lots, and halt tools when an excursion is detected" | 摘要；**同一廠商，不算獨立** |
| OCAP 教技術員排除問題（獨立來源 2：應用材料） | https://www.appliedmaterials.com/us/en/nanochip-fab-solutions/nanochip-fab-solutions-july-2019/ai-will-enable-next-generation-quality-systems.html | "OCAPs instruct technicians on how to troubleshoot specific tool issues" | 摘要（網址未完全對上） |
| 點都在界限內，連續趨勢也是警訊 | https://siliconsemiconductor.net/article/124532/Available_is_not_in_control_Balancing_output_quality_and_risk_in_high-volume_fabs | 摘要：單點都在 3 個標準差內，持續的趨勢本身就是警告 | 摘要 |
| 管制規則 | https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc32.htm | "Any Point Above +3 Sigma" 等 | 既有，全文 |

缺口：每天／每批跑監控片的做法，本輪沒找到來源。

### 13. 晶圓台微粒造成局部失焦

| 說法 | 網址 | 原句 | 層級 |
|---|---|---|---|
| 高度圖看得到，同位置重複＝台面髒 | EP1457828（ASML） | "When focus spots appear at identical or near-identical positions for different wafers, this is most likely caused by substrate holder contamination (so-called 'chuck-spots')" | 既有，全文 |
| 獨立來源 2 | https://patents.google.com/patent/US7370659B2/en | "If focus spots are detected at a consistent location on several wafers, the wafer chuck is likely contaminated and must be cleaned" | 既有，全文 |
| 微粒把晶圓局部頂高 | US7572342 等專利 | 摘要：台面污染使晶圓表面變形，產生失焦點（hot spots） | 摘要 |
| 自動清潔，不需操作員 | NXT:1980Di 產品頁 | "SpotLess 2 Wafer Table Cleaning System automatically cleans excessive focus spots"（既有全文後半："without the intervention of an operator"） | 開頁＋既有 |
| 機內清潔石約幾分鐘，手動約 4 小時 | US11016402（ASML） | "This in-situ cleaning is more time-efficient (order of minutes) than manual cleaning (4 hours), but is less thorough" | 既有，全文 |
| 手動要停機、拆板、拉出台子、重新校正 | US7370659 | "shutting down the stepper or scanner machine, removing one or more panels of the housing, sliding the wafer chuck out of the housing, and cleaning the chuck manually"；之後 "must be recalibrated" | 既有，全文 |
| 清潔片（犧牲片） | US7572342 | 摘要：拋光面朝下的晶圓走機台自動傳送，把台面微粒黏走；適用 ASML 5500 系列等 | 摘要 |

缺口：平常多久檢查一次、台灣廠由設備工程師還是原廠工程師清，都查不到。

### 14. 拆機或大修怎麼決定（只列原文）

| 說法 | 網址 | 原句 | 層級 |
|---|---|---|---|
| 升級要有明確規則與層級 | "The Fab Whisperer: How Great Fabs Escalate Problems"（LinkedIn，https://at.linkedin.com/in/didier-fuin-784234 ） | "Define clear, rule-based non-optional escalation triggers. If → Then → Tier." | 摘要；個人專欄 |
| 找供應商、原廠一起找根因 | https://www.mckinsey.com/industries/semiconductors/our-insights/need-to-boost-semiconductor-fab-efficiency-look-to-maintenance （開頁 503） | 摘要：可組臨時小組，必要時納入供應商與機台原廠，開工作坊找根因 | 摘要 |
| 主管常在救火 | 同上 | "managers focus on firefighting in 40 to 70 percent of the instances in which a tool goes down" | 摘要 |
| 每日狀況會議 | https://www.inficon.com/en/news/what-makes-an-effective-daily-fab-status-meeting | 廠長主持，生產、設備、製程主管參加 | 既有，摘要 |
| 生產端可能不願整台停下 | https://www.inficon.com/en/news/what-do-we-mean-when-we-refer-to-tool-availability | "production being unwilling or unable to take the whole tool down for repair" | 摘要 |
| 停機很貴，原廠全天候支援 | ASML 客服頁 | "A machine that's 'down' can cost customers thousands of euros per minute, so our service engineers work hard to make sure that doesn't happen." | 開頁 |

缺口：**沒有任何來源直接說「單一主管能不能決定拆機」**；變更管制（change control）與備援機台的流程也查不到。

### 15. 新人、實習生進黃光區

| 說法 | 網址 | 原句 | 層級 |
|---|---|---|---|
| 新進技術員有在職訓練 | https://www.bls.gov/ooh/production/semiconductor-processing-technicians.htm （美國勞工統計局） | "Newly hired semiconductor processing technicians typically receive on-the-job training." | 開頁 |
| 訓練 1 個月到 1 年 | 同上 | "Length of training varies but typically lasts from 1 month to 1 year." | 開頁 |
| 穿無塵衣 | 同上 | "Semiconductor processing technicians wear special lightweight garments, called 'bunny suits,' over their clothes." | 開頁 |
| 輪班 | 同上 | "Shift work is common and may include early mornings, nights, and weekends." | 開頁 |
| 原廠有訓練中心（獨立來源 2） | ASML 客服頁 | "Our training centers in the Netherlands and Taiwan offer formal learning programs" | 開頁 |
| 大學與 IBM 的穿衣、進場規定 | evidence_A 第四節 | 見該檔 | 既有 |

缺口：**實習生能不能操作量產機台，查不到。** 晶圓廠自己的新人規定也沒有公開。

### 16. 工程師分工

| 角色 | 網址 | 原句 | 層級 |
|---|---|---|---|
| 設備工程師 | TSMC 職缺（候選 https://careers.tsmc.com/en_US/careers/JobDetail/Equipment-Engineer-EE/11869 ，開頁 403） | "Equipment Engineer (EE) is focusing on improving tool performance and availability while meeting uptime and cycle time requirements." | 摘要（網址未對上） |
| 製程工程師 | TSMC 職缺（候選 https://ro.careers.tsmc.com/job/Phoenix-Engineering-Positions-Equipment-Engineer-and-Process-Engineer-AZ-85001/1050597466/ ，開頁後職缺已關閉） | "Process Engineer (PE) is responsible for delivering a robust and efficient semiconductor manufacturing process with data driven analytics and systematic problem-solving skills." | 摘要（網址未對上） |
| 整合工程師 | TSMC 職缺（同上候選） | "Process Integration Engineer (PIE) is focusing on helping customers achieve a successful full lifecycle on their products, including New Product Introduction (NPI), device performance, yield, and reliability." | 摘要（網址未對上） |
| 原廠駐廠 | ASML 客服頁 | "With around 10,000 customer support employees, including service engineers and applications specialists," | 開頁 |

缺口：廠務工程師的職缺沒搜到。分工三條都只有台積電一家的摘要，沒有第二家晶圓廠。

---

## 查不到（彙整）

1. 雷射明確寫在樓下（subfab）的來源；寫成一整串的光路原廠句（第 1 題）
2. DUV 運送的箱數、飛機、卡車（第 4 題）
3. DUV 的底座、隔振、天車、純水、高架地板需求（第 5 題）
4. SAT 的原廠定義；move-in、hook-up、試印逐項定義；廠務與製程工程師在裝機時的角色（第 6 題）
5. DUV 從搬入到量產的時間（第 7 題）
6. 矽晶圓三大廠官方頁（第 8 題）；每層的清洗與 CMP 說明（第 9 題）；「1000 步」（第 10 題）
7. 每日／每批監控片（第 12 題）；台面檢查頻率、台灣廠由誰清（第 13 題）
8. 單一主管能否決定拆機；變更管制；備援機台（第 14 題）
9. 實習生能否操作機台（第 15 題）；廠務工程師職責（第 16 題）

打不開：TSMC 職缺（403）、McKinsey（503）、三星 part 9（逾時）。Canon 頁打開但沒有相關內容。ASML FY2010 年報只讀了前約三分之一。

## 來源互相不一致

1. **EUV 運送量**：4 架 747＋35 輛以上卡車（Intel，2022，從奧勒岡轉運）；3 架＋20 輛（DHL）；3 架＋40 貨櫃＋20 輛（物流文章）；約 250 箱、13 大貨櫃（High-NA，機型不同）。
2. **先組再拆，還是到現場才組**：ASML 2008 年文件寫每台出貨前都在原廠做驗收測試；2024 年報導說 High-NA 改成直接在客戶端組裝。年代與機型不同。
3. **層數**：ASML 一頁寫「up to 100 layers」，另一頁寫「dozens of layers」，3D NAND 到 175。同頁又寫晶片「goes through this process hundreds of times」。
4. **時間**：最多 4 個月（ASML，寫「從設計到量產」）；平均 11–13 週（維基）；晶圓製造最多 16–18 週，另加封測 8–10 週（瑞薩）。計算起訖不同。
5. **每小時片數**：148（2009 年 XT:1950i）、295（NXT:2050i）、300 以上、330（NXT:1980Fi）。機型不同。
6. **縮小倍率**：ASML 寫 4 倍；較舊的步進機專利寫 4 或 5 倍。
7. **清晶圓台**：ASML 產品頁寫自動、不需操作員；專利寫手動停機拆板約 4 小時；ASML 專利說機內清潔較快但較不徹底。
