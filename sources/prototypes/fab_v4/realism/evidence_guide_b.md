# 蒐證包 S1b：真實晶圓廠圖解（偏重大學、期刊／專利、專業媒體、職缺）

只列找到什麼，沒有判定。查閱日 2026-12-24。

**層級**
- 全文＝打開原頁，引句逐字取自頁面文字。
- 摘要＝只看到搜尋摘要，沒有在原頁核對，引句可能不是逐字。
- 既有＝取自 realism/evidence_A.md 或 evidence_B.md，這次沒有重查。

**來源性質提醒**
- 專利寫的是「一種做法」，不等於每座廠都這樣做。
- 維基百科是二手彙整，不算原始來源。
- 本包 SPIE 論文只讀到摘要；史丹佛新聞、UCSB 規定頁、TSMC 實習職缺頁、O'Reilly 書摘拒絕自動讀取（403），沒有採用全文。

---

## 一、曝光機裡面有什麼

### 1. 主要部件、位置、光走的順序

**1-a 部件清單**
- 維基百科 Stepper｜https://en.wikipedia.org/wiki/Stepper ｜全文
  「A typical stepper has the following subassemblies: wafer loader, wafer stage, wafer alignment system, reticle loader, reticle stage, reticle alignment system, reduction lens, and illumination system.」（晶圓載入、晶圓台、晶圓對準、光罩載入、光罩台、光罩對準、縮小鏡頭、照明系統。）
- 獨立來源 2：SemiconductorX 產業資料站，浸潤式 DUV 剖面圖文字｜https://semiconductorx.com/wfe-lithography.php ｜全文
  「INSIDE A DUV IMMERSION SCANNER Excimer laser 193 NM ARF / Illuminator SHAPES THE BEAM / Reticle stage MASK SCANS / Projection lens ZEISS GLASS ELEMENTS, 4X REDUCTION / WATER FILM UNDER THE LENS RAISES NA TO 1.35 / Stage 1: expose / Stage 2: measure next」（斜線是我加的分隔。）

**1-b 光走的順序**
- SemiconductorX（同上，全文）：「An argon fluoride excimer laser, made by Cymer in San Diego or Gigaphoton in Japan, sends 193 nm pulses through beam delivery optics to the illuminator, which shapes the light.」（雷射 → 光束傳送光學 → 照明系統整形。）
- 維基 Stepper（全文）：「the shot is exposed by light from the stepper's illumination system that passes through the reticle, through a reduction lens, and on to the surface of the wafer.」（照明 → 光罩 → 縮小鏡頭 → 晶圓。）
- IEEE Spectrum 2004｜https://spectrum.ieee.org/chip-makings-wet-new-world ｜全文
  「the light passes through the mask and is focused by the projection lens onto the wafer, which has been coated with a photosensitive material.」（光穿過光罩，由投影鏡頭聚焦到塗了感光材料的晶圓。）
- 三者合起來的順序：雷射 → 光束傳送 → 照明 → 光罩 → 投影鏡頭 → 水 → 晶圓。

**1-c 雷射放在哪裡**
- 加拿大專利申請 CA2458111（微影雷射）｜https://brevets-patents.ic.gc.ca/opic-cipo/cpd/eng/patent/2458111/summary.html ｜摘要（原頁回 429，沒讀到）
  大意：雷射可放在曝光機「one floor below」的房間，用 beam delivery unit（BDU）送光。
- Laser Focus World（講 KrF，不是 ArF）｜https://www.laserfocusworld.com/lasers-sources/article/16549027/excimer-lasers-enable-next-generation-ics ｜全文
  「And remote installation of the laser eliminates unnecessary thermal loading on the stepper or its enclosure.」（雷射裝在遠處，避免把熱帶進機台或外罩。）
- US7190707 光束傳送單元｜https://patents.google.com/patent/US7190707 ｜全文
  「a beam delivery enclosure defining an output laser light pulse beam delivery path from an output of a gas discharge laser to an input of a working apparatus」（封閉光路，從雷射出口接到曝光設備入口。）
- 缺口：「雷射在機台外」有來源；「一定在樓下」只有一則專利摘要，沒有找到現代量產廠的平面圖或比例。

**1-d 雙晶圓台、對準、測高**
- 專利 US10444632（ASML）｜https://patents.google.com/patent/US10444632B2/en ｜全文
  「a so-called dual stage type which has two substrate tables and two stations—an exposure station and a measurement station—between which the substrate tables can be exchanged.」（兩張台子，曝光站與量測站互換。）
  「the preparatory steps may include mapping the surface of the substrate using a level sensor LS and measuring the position of alignment mark on the substrate using an alignment sensor AS.」（測高感測器量表面高低，對準感測器量對準記號。）
- ASML 歷史頁（原廠）｜https://www.asml.com/en/news/stories/2021/twinscan-20-years-innovation ｜全文
  「TWINSCAN was the first – and is still the only – lithography system platform with two complete wafer table modules」「When the wafer on table one is being exposed, another wafer is loaded on table two and then aligned and mapped.」（一片曝光時，另一片在旁邊對準、測高。）
- 兩者都與 ASML 有關，不算完全獨立。SemiconductorX 剖面圖同樣寫「Stage 1: expose / Stage 2: measure next」。
- 依 ASML 說法，兩張完整晶圓台是該平台的特徵，不是所有廠牌都有。

**1-e 浸潤水**
- IEEE Spectrum（全文）：「adding a tiny film of water between the optical system's projection lens and the silicon wafer」；「Water has a refractive index of 1.4, so the numerical aperture of the system grows by a factor of 1.4」（鏡頭與晶圓之間一層薄水。）
- 獨立來源 2：維基 Immersion lithography｜https://en.wikipedia.org/wiki/Immersion_lithography ｜全文
  「Current immersion lithography tools use highly purified water for this liquid, achieving feature sizes below 45 nanometers.」（用高純度的水。）

**1-f 外罩與環境控制**
- 維基 Stepper（全文）：「The components of the stepper are contained in a sealed chamber that is maintained at a precise temperature to prevent distortions in the printed patterns」（密封艙、精準恆溫，免得圖案變形。）
- 既有：evidence_A，浸潤式機台實機照片外觀是整面平板外殼，鏡頭與晶圓台不外露。

### 2. 縮小倍率、步進掃描、每小時幾片

- 縮小 4 倍：維基 Stepper（全文）「such as 4x reduction on a scanner, compared with 5x reduction on a stepper」（掃描機 4 倍，步進機 5 倍）。獨立來源 2：SemiconductorX（全文）「4X REDUCTION」。
- 掃描方式：維基 Stepper（全文）「moving the reticle stage and wafer stage in opposite directions to each other during the exposure」；「the exposure is made through an "exposure slit" ... (such as a 9x25 mm slit for a 35x25 mm field)」（光罩台與晶圓台反向移動，光從一道窄縫掃過去）。
- 印完一格再移動：IEEE Spectrum（全文）「After one IC site has been exposed to the patterned light, the movable stage that supports the wafer repositions it under the projection lens so that a different IC site can be exposed.」
- 每小時片數：
  - NXT:2100i（浸潤式）：295 片。SemiconductorX（全文）「ArF immersion 295 wafers an hour; 1.3 nm overlay」。
  - ASML 歷史頁（全文）：「the first lithography system of any kind capable of processing more than 300 wafers per hour」。機型要看原頁上下文，這句本身沒寫。
  - 2004 年的 193 nm 機台：IEEE Spectrum（WebFetch 摘錄）「Current 193-nm equipment processes more than 100 wafers of a single circuit level in an hour」。
  - 每小時片數是「印一層」的速度，不是做完整片晶圓的速度（Spectrum 原句寫 of a single circuit level）。

### 3. 旁邊連著塗光阻／顯影機（track）

- 維基 Photolithography｜https://en.wikipedia.org/wiki/Photolithography ｜全文
  「The photolithography process is carried out by the wafer track and stepper/scanner, and the wafer track system and the stepper/scanner are installed side by side.」；「Wafer track systems are also known as wafer coater/developer systems」（塗佈顯影機與曝光機並排安裝。）
- 獨立來源 2：專利 US10746668｜https://patents.google.com/patent/US10746668B2/en ｜全文
  「the lithographic apparatus LA forms part of a lithographic cell LC, also sometimes referred to a 'lithocell' or cluster, which also includes apparatus to perform pre- and post-exposure processes on a substrate.」（曝光機是一組「微影單元」的一部分，曝光前後的處理也在裡面。）

---

## 二、曝光機怎麼搭起來

### 4. 原廠先組裝測試、拆開、分箱運送

**EUV，標準型（NXE），愛爾蘭 Intel Fab 34**
- Engineers Ireland｜https://www.engineersireland.ie/Engineers-Journal/Technology/fab-news-intels-eagle-has-landed-extreme-ultraviolet-lithography-system-arrives-in-leixlip ｜全文（年份未在引句中，需看原頁日期）
  「It was first transported by four Boeing 747 cargo planes with pieces weighing up to 15 tonnes each.」「carried by 35-plus trucks.」（4 架 747、35 輛以上卡車。）

**EUV，High-NA（EXE:5000），奧勒岡 Intel，2024**
- Intel 新聞稿 2024-04-18｜https://newsroom.intel.com/intel-foundry/intel-foundry-opens-new-frontier-chipmaking ｜全文
  「transported to Oregon in more than 250 crates inside 43 freight containers.」（250 多箱、43 個貨櫃。）
- SiliconANGLE 2024-04-18｜https://siliconangle.com/2024/04/18/intel-completes-assembly-worlds-advanced-euv-lithography-system/ ｜全文
  「loaded into multiple cargo planes that brought them to Seattle, before being loaded onto 20 trucks」（多架貨機，再 20 輛卡車。轉述 Intel，非獨立。）
- Tom's Hardware｜https://www.tomshardware.com/pc-components/cpus/intel-receives-first-high-na-euv-chipmaking-tool-from-asml-intel-is-the-first-pathfinder-for-revolutionary-new-lithography-tech ｜全文
  「shipped in 250 crates spread across 13 cargo containers on 13 trucks.」（13 個貨櫃、13 輛卡車。**與 Intel 的 43 個不一致**。）

**DUV 浸潤式**
- 查不到分幾箱、幾架飛機、幾輛卡車。兩次英文、一次中文搜尋都沒有。
- 1996 年底一台 DUV 步進機從桃園機場用特殊載具以時速低於 10 公里運到竹科，園區為此鋪路：DIGITIMES 專欄，只看到摘要；打開兩個候選頁（id=1061、16280）都沒有找到這段文字，**出處未確認**。

**「出廠前先組好測試、再拆開」**
- 這次沒有找到寫明這句的獨立來源。運送數字本身表示機台以多箱零件送達。Intel 頁只寫到廠後組裝。

### 5. 廠房端要先準備什麼

- 樓層、天車、底座（EUV）：Engineers Ireland（全文）「It spans four levels of the factory, from the basement, through to the Subfab, Fab and with an inbuilt crane that extends into the ceiling level.」；「The standard fab ceiling height had to be increased by 10 feet to house the enormous in situ cranes, which are installed above the cleanroom so that the machine can be assembled onto its pedestal.」（跨四個樓層，天花板加高 10 英尺裝天車，機台組在底座上。這是 EUV，不是 DUV。）
- 準備時間（EUV）：同頁「It has taken 18 months of design and construction activity to prepare the Fab 34 building to receive the machine.」
- 底座與隔振：專利 US10480611｜https://patents.google.com/patent/US10480611 ｜全文
  「the lithography tool pedestal has demand for higher requirements.」；「Foot traffic over raised floor systems, oscillating pumps, compressors, chillers, and AHUs (air handling units) produce low frequency vibrations transmitted through building and clean room floor structures.」（曝光機底座要求更高；連高架地板上有人走路都會造成低頻振動。）
- 獨立來源 2：Cleanroom Technology｜https://cleanroomtechnology.com/semiconductor-fab-design-why-the-future-fab-starts ｜全文
  「Advanced lithography systems require exceptional vibration control and power reliability; utility architectures depend on ultrapure water, specialty gases and process exhaust」（隔振、穩定供電；純水、特殊氣體、排氣。）
- 要接的管線：Exyte 專訪（建廠工程公司）｜https://www.exyte.net/About-Us/Innovation-And--Experts/Tool-Install-Meeting-demands-of-complex-semiconductor-projects ｜全文
  「Each tool must be connected to a range of utilities, including power, cooling water, process gases, chemicals, exhaust systems, and data networks.」（電、冷卻水、製程氣體、化學品、排氣、資料網路。講的是一般機台。）
- 雷射所在樓層：見 1-c，證據弱。

### 6. 搬入流程與誰做

- 裝機的定義：Exyte（全文）「Tool Install is the process of bringing semiconductor manufacturing equipment into a fab, positioning it, and connecting it to all the systems it needs to operate.」（搬進廠、定位、接上所有系統。）
- 前置與 hook-up：JE Dunn（營造公司）｜https://www.jedunn.com/blog/closing-the-loop-integrating-design-construction-in-semiconductor-manufacturing/ ｜全文（WebFetch 摘錄）
  hook-up 開始於「tools and all equipment have been set in their final locations」；第一級安全簽核「normally includes certification of power and some gases to facilitate tool set up by the owner's and vendor's engineers」；第二級「chemicals and certain other gases are connected to the tools」。（機台定位後才接管線；先簽核電與部分氣體，讓業主與原廠工程師調機；之後才接化學品。）
- 開機、校正、試印（EUV High-NA）：Intel（全文）「Installation is complete and calibration started」；「Groundbreaking images were printed after the tool's optics, sensors and stages completed coarse calibration」（裝完 → 粗校正 → 印出第一批影像 → 繼續校到規格。）
- 驗收與量產資格：馬里蘭大學 FabLab 規範｜https://www.nanocenter.umd.edu/fablab/documents/safety.checklists_for_bringing_fablab_tools_on_line.doc ｜全文
  「An install plan and tool qualification plan shall be developed and implemented by FAB engineering」；「Engineering, the vendor and DES representative will sign-off on checklist on completion of tool installation」（廠內工程訂計畫；工程、原廠、安環三方簽核。大學實驗廠，不是量產廠。）
- 獨立來源 2：Cleanroom Technology（全文）把階段列為「commissioning, system qualification, tool installation, tool qualification and process qualification」（試運轉、系統資格、裝機、機台資格、製程資格）。
- 誰做：
  - 原廠＋廠內＋工班（EUV）：Engineers Ireland（全文）「More than 100 ASML staff are now supporting the build and set up of the system together with teams of trade contractors, Intel engineers and technicians.」
  - 設備工程師（DUV）：Micron 職缺｜https://www.builtinchicago.org/job/scanner-equipment-engineer-photolithography-duv/9855296 ｜全文（職缺已下架）「Lead the installation, start-up, and performance evaluation of photolithography scanner equipment」（主導曝光機的安裝、開機與性能評估。）
- 缺口：沒有找到用「SAT／site acceptance test」講曝光機的公開來源。

### 7. 從搬入到能量產多久

- EUV High-NA EXE:5000：Tom's Hardware｜https://www.tomshardware.com/tech-industry/semiconductors/intel-shares-biggest-unboxing-video-ever-as-asmls-dollar380-million-high-na-lithography-machine-is-installed-in-oregon-fab ｜全文
  「it will take 250 ASML and Intel engineers about six months to install the machine completely.」「even when ... fully assembled, ASML and Intel engineers will still need to calibrate it.」（250 人、約半年裝完，之後還要校正。）
  對照：同機型 Intel 在 2024-04-18 宣布安裝完成。另有 2023 年 12 月 ASML 出貨的報導（只看到搜尋結果標題，沒讀全文）。
- EUV 一般：SemiconductorX（全文）「Lead times for an EUV scanner run 18 to 24 months from order to qualified tool, and each tool takes months to install.」（下單到可用 18–24 個月，安裝要幾個月。）
- DUV 浸潤式：查不到安裝時間。

---

## 三、晶片的製程流程

### 8. 沙 → 矽 → 矽棒 → 晶圓

- 拉晶：維基 Monocrystalline silicon｜https://en.wikipedia.org/wiki/Monocrystalline_silicon ｜全文
  「The most common production technique is the Czochralski method, which dips a precisely oriented rod-mounted seed crystal into the molten silicon.」（把晶種浸到熔融的矽裡拉出單晶。）
  「Ingots made by the Czochralski method are sliced into wafers about 0.75 mm thick and polished to obtain a regular, flat substrate」（切成約 0.75 mm 厚，再拋光。）
- 純度與尺寸：維基 Wafer｜https://en.wikipedia.org/wiki/Wafer_(electronics) ｜全文
  「single crystalline material, with a purity of 99.9999999% (9N) or higher」；目前最先進的直徑「300 mm (12 in)」、厚「775 μm (for 300 mm)」。
- 中間步驟（既有，evidence_B B-43、B-68）：石英在電弧爐還原成約 99% 的矽 → 轉成三氯矽烷蒸餾 → 沉積成多晶矽 → 長成單晶。來源 Elkem、Wacker、PVA TePla。
- 「沙」的說法（既有，B-43）：Wacker「Ultrapure polysilicon is produced from quartz sand.」；另一來源說煉矽爐料是「Lump size (typically 10–150 mm)」的石英塊（https://www.mdpi.com/2075-4701/11/4/670 ）。EarthDate 說多數沙灘與沙漠的沙不合要求。兩邊並列。

### 9. 一層怎麼做

- 曝光前後的順序：維基 Semiconductor device fabrication｜https://en.wikipedia.org/wiki/Semiconductor_device_fabrication ｜全文
  「Photoresist coating ... Photoresist baking ... Exposure (in a photolithography stepper, scanner or mask aligner) Post-Exposure Baking (PEB) ... Development (removal of parts of the resist by application of a liquid developer, leaving only parts of the wafer exposed for ion implantation, layer deposition, etching, etc)」（塗光阻 → 烤 → 曝光 → 再烤 → 顯影，露出的部分再去植入、沉積或蝕刻。）
  去光阻：「Plasma ashing (for complete photoresist removal/photoresist stripping ...) to allow wafers to undergo another round of photolithography」（電漿去光阻，讓晶圓能進下一輪微影。）
  同頁提醒：「this list does not necessarily imply a specific order」（清單不代表固定順序。）
- 曝光之後：維基 Photolithography（全文）「After development, the pattern is transferred onto the sample through etching, chemical vapor deposition, physical vapor deposition, plating, or ion implantation processes.」
- 獨立來源 2：專利 US7113256｜https://patents.google.com/patent/US7113256B2/en ｜全文
  「Such a patterned layer may then undergo various processes such as etching, ion-implantation (doping), metallization, oxidation, chemo-mechanical polishing, etc., all intended to finish off an individual layer.」（有圖案的一層再經蝕刻、植入、金屬化、氧化、研磨，完成這一層。）
- 獨立來源 3：IEEE 主題頁｜https://technav.ieee.org/topic/semiconductor-device-manufacture/ ｜全文
  「It combines thin-film deposition, photolithographic patterning, etching, ion implantation, thermal annealing, and chemical-mechanical planarization, cycling through these unit operations many times」（反覆循環這些步驟很多次。）
- CMP 的用途：維基製程頁（全文）「planarization of the previous layers is required to ensure a flat surface prior to subsequent lithography.」（磨平上一層，下一次曝光才有平的表面。）
- 清洗次數：基爾大學課程｜https://www.tf.uni-kiel.de/matwis/amat/semitech_en/kap_5/backbone/r5_2_1.html ｜全文
  「37 dedicated cleaning steps are built in; wet chemistry occurs 150 times altogether.」（16 Mbit DRAM 的例子。）

### 10. 重複幾層、多少步、多久

| 項目 | 數字 | 來源與層級 |
|---|---|---|
| 微影次數（先進邏輯） | 80 次以上 | IEEE 主題頁，全文：「may pass through the lithographic cycle 80 or more times during its fabrication.」 |
| 微影次數（舊製程 16 Mbit DRAM） | 約 19 道光罩、400 步 | 基爾大學，全文：「A 16 Mbit DRAM needs about 19 masks and 400 process steps.」 |
| 微影次數（最簡單） | 5 道光罩、約 100 步 | 基爾大學，全文：「Even the most simple 5 mask process requires about 100 process steps.」 |
| 總步數 | 數百步 | IEEE 主題頁，全文：「The process spans hundreds of individual steps」 |
| 總步數 | 300 步以上 | 維基製程頁，全文：「Modern chips have up to eleven or more metal levels produced in over 300 or more sequenced processing steps.」 |
| 總步數 | 最多 600 步 | 專利 US12451381，摘要：「may pass through up to 600 process steps」 |
| 總步數（先進） | 500–1,000 步、80–120 層 | LinkedIn 貼文，摘要，來源弱 |
| 時間 | 2–4 個月 | IEEE 主題頁，全文：「can take two to four months from wafer start to finished chip.」 |
| 時間（14/10/7 nm） | 平均 11–13 週，最多 15 週 | 維基製程頁，全文：「fabrication can take up to 15 weeks, with 11–13 weeks being the industry average.」 |
| 時間（教材說法） | 不等待是幾週，實際是幾個月 | 基爾大學，全文：「weeks if everything always works and you never have to wait, and months considering that there is no such thing as an uninterrupted process flow all the time.」 |

### 11. 金屬接線 → 針測 → 切割 → 封裝 → 成品測試

- 金屬接線：維基製程頁（全文）「Once the various semiconductor devices have been created, they must be interconnected to form the desired electrical circuits. This occurs in a series of wafer processing steps collectively referred to as BEOL (not to be confused with back end of chip fabrication, which refers to the packaging and testing stages).」（BEOL 是晶圓上的接線，和「後段封測」是兩回事。）
- 針測：維基 Wafer testing｜https://en.wikipedia.org/wiki/Wafer_testing ｜全文
  「When all test patterns pass for a specific die, its position is remembered for later use during IC packaging.」（通過的晶粒記下位置，封裝時用。）
  例外：「when WFT yield is so high that wafer testing is more expensive than the packaging cost of defect devices, the wafer testing step can be skipped altogether」（良率很高時可以跳過針測。）
- 切割：維基製程頁（全文）「Individual dies are separated from a finished wafer in a process called die singulation, also called wafer dicing.」
- 封裝與成品測試：維基 IC packaging｜https://en.wikipedia.org/wiki/Integrated_circuit_packaging ｜全文
  「a die is encapsulated in a case that prevents physical damage and corrosion.」「The packaging stage is followed by testing of the integrated circuit.」；Wafer testing 頁「After IC packaging, a packaged chip will be tested again during the IC testing phase」（封裝後再測一次。）
- 獨立來源：這題的全文來源都是維基，獨立性弱。既有 evidence_B 的 B-01、B-03 有針測機專利可佐證針測這一段。

---

## 四、真實工程師怎麼工作

### 12. 機台異常怎麼被發現

- 每天的監控片：專利 US10746668（全文）
  「the scanner stability module may automatically reset the system to a pre-defined baseline each day. To do this it retrieves standard measurements taken from a monitor wafer using a metrology tool.」「From that day's measurements, the scanner stability module determines how far the system has drifted from its baseline.」（每天量監控片，算機台偏了多少，自動拉回基準。項目是對焦與疊對。）
- SPC 規則（既有，B-32）：NIST 手冊「Control Limits are used to determine if the process is in a state of statistical control」（https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc32.htm ）。
- SPC 是實際工作：伊利諾大學材料系，學生在 Micron 實習｜https://matse.illinois.edu/news/micron-internship ｜全文
  「I created process control charts to increase inline monitoring, readjusted control limits based on data」（做管制圖、依資料調整管制界限。）
- FDC 與自動停機：專利 US11056365｜https://patents.google.com/patent/US11056365B2/en ｜全文
  廠內網路連著「an advanced process control (APC) system 50, a fault detection and classification (FDC) system 60」；「the APC system 50 (based on inline metrology data) shouts down the operation of the fabrication tool 30 so as to stop a process event」（原文拼成 shouts down；系統依量測資料讓機台停下。）
- 擋貨（hold lot）：SAP／PDF Solutions 產品頁｜https://www.sap.com/products/scm/partners/pdf-solutions-inc-exensio-process-control.html ｜摘要
  「Real-time automated OCAP disposition at the tool (alarm, hold lot, hold wfr, etc;)」（自動警報、擋下整批或單片。軟體商說法。）
- 不是每次都立刻發現：Semiconductor Digest（作者 Price、Sutherland）｜https://www.semiconductor-digest.com/?p=1934 ｜全文
  「Catastrophic excursions have a large initial impact but are almost always detected quickly. By contrast, smaller "micro-excursions" sometimes last for weeks, exposing hundreds or thousands of lots to suppressed yield.」（大異常很快抓到，小異常可能拖好幾週。）
- 現場人員：SkyWater 晶圓廠｜https://www.skywatertechnology.com/a-day-in-the-life-of-a-cleanroom-technician/ ｜全文
  「if the tool's alarm indicates that it's down, send a message to support staff, maintenance or engineering.」（機台警報顯示停機時，通知支援、維修或工程人員。）

### 13. 晶圓台微粒造成局部失焦

- 原理：專利 US6682406｜https://patents.google.com/patent/US6682406 ｜全文
  「a particles smaller than 1 micron resting under the wafer surface between the stage and the wafer are enough to create a non-planer discontinuity」；「This effect is typically referred to as a "hotspot", a "chuck spot" or a "chuck ring".」（晶圓底下不到 1 微米的顆粒就夠讓表面不平。）
- 機台測高看得到：專利 US9829806（台積電）｜https://patents.google.com/patent/US9829806B2/en ｜全文
  「The focus spot monitor 120 may detect height variations (e.g., peaks) in a wafer map that may be caused by contamination or irregularities on the substrate 106 or the wafer chuck, where the height variations may result in out-of-focus exposures.」（從晶圓高度圖找突起，來源可能是晶圓背面，也可能是晶圓台。）
  「local misalignments of the substrate position ... may not be corrected in this manner.」（整體高低可以靠台子調，局部突起不行。）
- 獨立來源 2：SPIE 摘要（focus spot monitoring，作者頁 Alberto Lopez Gomez）｜https://biomedicaloptics.spiedigitallibrary.org/profile/Alberto.Lopez-Gomez-4437712 ｜摘要（打開原頁是空白）
  大意：用晶圓測高資料偵測 focus spot 與 chuck spot、分類，並引導校正與重工決定。
- 怎麼分辨是晶圓還是台子（既有，evidence_A）：US7370659「If focus spots are detected at a consistent location on several wafers, the wafer chuck is likely contaminated and must be cleaned」；EP1457828 同義。
- 怎麼清、誰做：
  - 手動：US6682406（全文）「use for example, a sponge to first wipe the wafer chuck manually with a solvent such as acetone prior to manually applying a cleaning abrasive, for example solid piece of Al2O3」（先用海綿沾溶劑擦，再用氧化鋁塊磨。）
  - 機內清潔石（既有，US11016402）：「This in-situ cleaning is more time-efficient (order of minutes) than manual cleaning (4 hours), but is less thorough」。
  - 自動（既有，ASML NXT:1980Di 頁）：「automatically cleans excessive focus spots ... without the intervention of an operator」。
  - 開機殼清（既有，US7370659）：停機、拆外殼板、把晶圓台滑出來手動清，之後「must be recalibrated」。
- 重工比例：US7045019 說沒有有效背面清潔時微影重工約 10–20%，摘要，早期專利。
- 缺口：由哪一種職務的人清（設備工程師、技術員或原廠），沒有找到寫明的來源；專利只寫 operator 或 manually。

### 14. 要拆機或大修的決定怎麼做

沒有找到完整寫出「誰核准拆曝光機」的公開文件。找到的片段：
- 原廠支援與合約：Semiconductor Engineering｜https://semiengineering.com/why-fabs-worry-about-tool-parts ｜全文
  「Some fabs do their own maintenance, which are groups often called 'Equipment Engineering,'」；「Many fabs buy their tools with 'vendor maintenance contracts,' which means if the tool goes down for unexpected reasons, the vendor is required to come to service it.」（有的廠自己修，有的買原廠維修合約。）
- 備援機台：同頁「In any fab, there are many of the same tools to permit high-volume manufacturing to flow through the factory, even with 'tool-downs.'」（同型機台有好幾台，一台停了還能繼續。）
- 換一個零件也要重新驗證：同頁「Think about this in terms of the cost and the qualifications we have to go through every time an O-ring is changed and the validation.」
- 停機很貴：Semiconductor Engineering 2024-05-14｜https://semiengineering.com/using-predictive-maintenance-to-boost-ic-manufacturing-efficiency ｜全文
  「Unscheduled tool downtime is one of the biggest issues in the fab.」
- 處理後要報告：104 職場力，整理前台積電營運效率部門主管彭建文的分享｜https://blog.104.com.tw/icdesign-process-equipment-engineer/ ｜全文
  「設備異常時需快速判斷、拆解問題」「無法獨立處理時還需聯繫供應商（vendor）協助排除故障」「處理完後還要撰寫報告，向廠長說明原因與改善方式」
- 根因分析：Micron 職缺（全文）「Perform systematic troubleshooting of equipment-related issues and conduct Root Cause Analysis (RCA) to ensure effective recurrence prevention」。
- 每日會議：INFICON（既有，B-33，摘要轉述）幾乎每座廠都有每日狀況會議，生產、設備、製程主管參加。
- 審查委員會存在：Micron 職缺「Staff Process Control Review Board (PCRB) Engineer」｜https://www.dice.com/job-detail/d0653c74-6549-4ddd-b587-55103ec3445f ｜全文只讀到職稱，內容為摘要。
- 變更管制：O'Reilly 書摘｜https://www.oreilly.com/library/view/strategies-to-the/9781118275467/xhtml/sec10.html ｜摘要（403）
  大意：半導體廠多有變更管制委員會，各家規定差很多；三星分三級，最重大的變更要完整重新驗證。
- 反面證據：McKinsey｜https://www.mckinsey.com/industries/semiconductors/our-insights/need-to-boost-semiconductor-fab-efficiency-look-to-maintenance ｜摘要（全文沒讀到）
  「managers focus on firefighting in 40 to 70 percent of the instances in which a tool goes down」（機台當機時，主管有 40–70% 的情況在救火。）也就是實務不總是照理想流程走。
- 「單一主管說拆就拆」：沒有找到直接說「可以」或「不可以」的原文。

### 15. 實習生／新人進黃光區

- 新人訓練：SkyWater（全文）「New hires will go to their assigned bay with a mentor for six weeks.」；「All cleanroom technicians learn to operate support tools first」；「Once you are certified on support tools, you will learn how to operate wafer production tools.」；「For every tool set on which you are trained, you take a basic open-book test」（跟著導師六週；先學輔助設備，通過後才學生產機台；每種機台要考試。講的是正職技術員，不是實習生，也不是黃光區專屬。）
- 無塵衣：SkyWater（全文）「Outside of each cleanroom is a gowning room where employees put on lightweight cleanroom apparel over their own clothing.」；順序為手套 → 髮網 → 頭套 → 護目鏡 → 無塵衣 → 鞋套，並註明不可戴隱形眼鏡。
- 獨立來源 2（既有）：IBM 穿衣程序、USC、MIT.nano、中研院無塵室規定，見 evidence_A。
- 實習生做什麼：伊利諾大學（全文）實習生做管制圖、解決設備造成的品質問題、整理新機台資格資料：「I worked on compiling data for new tool qualifications that enable production to run matching other like tools」。
- 缺口：「實習生能不能操作曝光機」沒有找到寫明的來源。

### 16. 各種工程師分工

- 三種角色對照：104 職場力（全文）
  - 設備工程師：「專職維護與操作生產設備，確保機台穩定運作，避免停機、達預期數量產出。」
  - 製程工程師：「掌控整條生產流程，優化機台的設定，思考如何提升良率。」
  - 整合工程師：「是較廣義的角色，需了解製程、設備等不同面向，具備跨領域協調與整合的能力。」
  - 設備工程師待命：「半夜接到機台異常的電話是常態，甚至需即刻返廠處理。」
- 曝光機設備工程師：Micron 職缺（全文）「Drive optimization and sustainment of equipment performance in terms of availability, productivity, and accuracy」；「Collaborate with equipment suppliers to drive performance improvements」。
- 整合工程師：Applied Materials 職缺｜https://builtin.com/job/process-integration-engineer/7153861 ｜全文（已下架）
  「Define and optimize process flows to achieve performance, yield, and reliability targets.」「Collaborate with module owners (lithography, etch, deposition, metrology, etc.)」（訂整條流程，和微影、蝕刻、沉積、量測各模組協調。這家是設備商，不是晶圓廠。）
- 原廠駐廠：職缺彙整摘要，「attending and contributing in daily tactical meetings with ASML and internal teams」「weekly strategic meetings with ASML on equipment metrics」（每天與每週和原廠開會）｜摘要，搜尋結果沒有標明是哪一則職缺，**出處未確認**。
- 廠務工程師：查不到職缺全文。側面資料：Exyte 列出機台要接的管線（見第 5 題）。

---

## 查不到

1. 浸潤式 DUV 分幾箱、幾架飛機、幾輛卡車（第 4 題）。
2. 浸潤式 DUV 從搬入到能量產多久（第 7 題）。
3. 寫明「出廠前先組好測試、再拆開運送」的獨立來源（第 4 題）。
4. 現代量產廠 ArF 雷射在哪一層樓；只有一則專利摘要（第 1、5 題）。
5. 曝光機的 SAT 公開說明（第 6 題）。
6. 清晶圓台由哪個職務負責（第 13 題）。
7. 誰有權核准拆曝光機；有沒有單一主管可決定的例子（第 14 題）。
8. 實習生能不能操作曝光機（第 15 題）。
9. 廠務工程師的職缺全文（第 16 題）。

## 來源互相不一致

1. **High-NA EUV 貨櫃與卡車數**：Intel 新聞稿 43 個貨櫃，SiliconANGLE 轉述 20 輛卡車；Tom's Hardware 寫 13 個貨櫃、13 輛卡車。250 箱三方一致。
2. **EUV 的兩組運送數字是不同機型**：4 架 747＋35 輛以上卡車是愛爾蘭的標準型；250 箱是奧勒岡的 High-NA。不是矛盾，但混用會錯。
3. **總步數**：300 以上／400（舊 DRAM）／數百／最多 600／500–1,000，隨製程世代而異。
4. **製造時間**：11–13 週（維基）對 2–4 個月（IEEE）。範圍重疊，起訖點不同；IEEE 寫「到成品晶片」，維基寫 fabrication。
5. **矽的原料**：Wacker 說石英砂；冶煉文獻說石英塊；EarthDate 說多數沙灘與沙漠的沙不合用。
6. **清晶圓台的方式**：手動、機內清潔石、全自動三種都有來源，效率與徹底程度說法不同。
7. **異常多快被發現**：自動偵測立即停機（專利）對小異常可拖數週（Semiconductor Digest）。

## 補查：切割晶圓（C36，2026-12-24）

- 貼在切割膠膜、由薄金屬框撐著：維基 Die singulation｜https://en.wikipedia.org/wiki/Wafer_dicing ｜全文「During dicing, wafers are typically mounted on dicing tape which has a sticky backing that holds the wafer on a thin sheet metal frame.」（該頁註明這句缺出處。）
- 獨立來源 2，大學無塵室操作說明（DISCO 切割機）｜搜尋摘要，候選頁 https://nanofab.usc.edu/files/2023/08/Disco-Dicing-Saw-SOP-v2.pdf 、https://asrc.gc.cuny.edu/wp-content/uploads/media/facilities/facilities-demo/nanofabrication/user-resources/instrument-policies-procedures/Dicing-Saw-SOP.pdf ｜「The Ultron Tape Mounter mounts wafers to dicing tape and a metal frame to be used with the Disco Dicing Saw.」；膠膜要繃緊，不能有皺褶。
- 膠膜是藍色：同上，摘要「Set the "Blade Height" to 0.060 mm when using the blue tape. The cut will go through the top 15 μ of tape」（刀子切穿晶圓，稍微切進膠膜。）
- 鑽石刀、用去離子水冷卻：維基，全文「Dicing saws may use a dicing blade with diamond particles, rotating at 30,000 RPM and cooled with deionized water.」
- 水柱對著刀口：同上操作說明，摘要「Check that the water jet is spraying on the blade by pressing the Cut Water (J4). The jet should split across the blade.」
- 切在晶片之間的走道：維基，全文「The areas that have been cut or sawn away, called die streets」
- 查不到：「薄的圓形刀片垂直立著」的逐字說法（搜尋摘要寫 thin diamond blade on a high-speed spindle）；DISCO 原廠頁讀不到內文。
