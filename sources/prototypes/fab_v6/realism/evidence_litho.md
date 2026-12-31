# S1 證據包：印上圖案（微影）一站、曝光機設備卡（2026-12-31）

只寫找到什麼，不判對錯，不給建議用哪一句。已有的證據不重查，只寫指向哪裡。

**證據層級**

- 開頁：抓到原頁或 PDF，在原文裡找到那一句。
- 規格格：原廠頁的動態數字格，從網頁原始碼的數值讀出。畫面上是「數字＋標籤」，不是句子。
- 摘要：只看到搜尋結果整理的摘錄，原頁沒打開或打不開。不能當原句引用。
- 既有：前面的證據檔查過，這次沒有重開。
- 重算：S1 自己算的。

**來源之間對不起來的地方（先看）**

| 項目 | 兩邊的原句 |
|---|---|
| EUV 重量 | 2019 年：「In total, it weighs 180 tons」（L-20）；路透 2026 年：「weighing 150 tons」（L-21）。機型不同或沒寫明，也沒寫是公噸還是美噸 |
| EUV 運送 | 「20 trucks or three fully loaded Boeing 747s」（L-22）；「around 40 containers」（L-23）；英特爾愛爾蘭那台 4 架 747、35 輛以上卡車（既有） |
| 乾式 ArF 解析度 | 同是 NA 0.93：XT:1460K 規格格 ≤ 65 nm，NXT:1470 規格格 ≤ 57 nm。原廠寫 57 要加偏極光（L-10） |
| 曝後烤 | 中山大學列為第 5 步；BYU 寫「This step is generally only for negative resists」；喬治亞理工寫「if needed」（L-03） |
| 硬烤和檢查誰先 | 中山大學：硬烤是第 7 步、檢查第 8 步；喬治亞理工：先檢查再硬烤（L-04、L-05） |

## 一、微影這一站的步驟順序

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| L-01 | 八步的順序：塗底、塗光阻、軟烤、對準和曝光、曝後烤、顯影、硬烤、檢查 | 「1) Vapor prime 2) Spin coat 3) Soft bake 4) Alignment and Exposure 5) Post-exposure bake 6) Develop 7) Hard bake 8) Develop inspect」（中山大學電機系 2005 年講義，第 12 頁，把八格圖的標題依號碼連起來；第 39 頁流程圖的第 1 步旁標 HMDS） | https://ee.nsysu.edu.tw/service/doc/95DD11Y/Chapter%203c-photolithography.pdf | 2026-12-31 | 開頁 |
| L-02 | 塗底（HMDS）是為了讓光阻黏得住 | 「Adhesion promotion is especially useful when dealing with very small features < 1 micron.」同段列出 HMDS（楊百翰大學無塵室；同段也說「not a necessary step」） | https://cleanroom.byu.edu/photoresist-photolithography-process | 2026-12-31 | 開頁 |
| L-03 | 曝光後、顯影前會再烤一次；要不要烤看光阻 | BYU：「Lithography consists of six basic steps: Wafer Preparation, applying the photoresist coat, softbaking, exposing, post-exposure baking, and development.」曝後烤一節：「This step is generally only for negative resists.」喬治亞理工：「A post-exposure bake step can be done before the development, if needed.」兩者都是大學實驗室 | https://cleanroom.byu.edu/photoresist-photolithography-process ；https://sums.gatech.edu/articles/ProPhoto | 2026-12-31 | 開頁 |
| L-04 | 軟烤趕走溶劑；硬烤溫度較高，讓光阻變硬 | 軟烤：「Drives Off Most of Solvent in Photoresist」「Typical Bake Temperatures are 90 to 100 C」「For About 30 Seconds」。硬烤：「Higher Temperature (120 to 140 C) than Soft Bake」「Hardens the Resist」 | 同 L-01 | 2026-12-31 | 開頁 |
| L-05 | 印完先檢查，不合格就去光阻、重做 | 中山大學：「Find Defects before Etching or Implanting」，流程圖上的標示有「Rejected wafers」「Strip and clean」「Rework」。喬治亞理工：「If the inspection results are not good, the photoresist is stripped off by using 1165 remover or acetone.」 | 同 L-01；https://sums.gatech.edu/articles/ProPhoto | 2026-12-31 | 開頁 |
| L-06 | 疊對：這一層和上一層要對準。要量疊對和焦距 | 「key manufacturing parameters such as overlay (the accuracy with which two layers of a chip are aligned) and focus (how sharp the image is) are monitored by measuring how well a particular repeating pattern (the ‘metrology target’) is printed on the wafer.」 | https://www.asml.com/en/technology/lithography-principles/measuring-accuracy | 2026-12-31 | 開頁 |
| L-07 | 量線寬用電子束機台 | 「Our highest resolution e-beam system offers CD metrology and defect detection for chip development and production monitoring.」（CD＝關鍵尺寸） | https://www.asml.com/en/products/metrology-and-inspection-systems | 2026-12-31 | 開頁 |
| L-08 | 疊對容許大約是線寬的三分之一（舊製程的經驗值） | 「In general, the overlay budget is about one-third of the critical dimension. For 0.15µm design rules, the overlay budget is expected to be 50nm.」（2005 年講義） | 同 L-01 | 2026-12-31 | 開頁 |

既有、不重查：塗佈顯影機和曝光機連線（v4 evidence_guide_a §3、K-126）；光阻滴在中間高速旋轉（K-049）；正負光阻顯影相反（K-061）；重做（K-055、K-059）；曝光後圖案還看不到（evidence_art N16-a）。

## 二、曝光機三代

### 原廠規格（ASML）

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| L-09 | 乾式 ArF：193 nm、NA 0.93、65 nm、每小時 205 片 | 「The TWINSCAN XT:1460K 193 nm step-and-scan system is a high-productivity, dual-stage ArF lithography tool designed for volume 300 mm wafer production at 65 nm resolution.」「provides a production throughput of 205 wph (300 mm wafers)」。規格格：193 nm、≤ 65 nm、0.93 NA、≥ 205 | https://www.asml.com/en/products/duv-lithography-systems/twinscan-xt1460k | 2026-12-31 | 開頁＋規格格 |
| L-10 | 較新的乾式：同樣 NA 0.93，到 57 nm、每小時 300 片以上 | 「With polarized illumination, the NXT:1470 can reach production resolutions down to 57 nm.」「the first lithography machine of any kind capable of processing more than 300 wafers per hour」。規格格：193 nm、≤ 57 nm、0.93 NA、≥ 300 | https://www.asml.com/en/products/duv-lithography-systems/twinscan-nxt1470 | 2026-12-31 | 開頁＋規格格 |
| L-11 | 浸潤式 ArF：波長一樣 193 nm，NA 1.35，38 nm，每小時 330 片 | 「the NXT:1980Fi offers a resolution of 38 nm, 2.5 nm machine-matched overlay and a throughput of 330 wafers per hour」。規格格：193 nm、≤ 38 nm、1.35 NA、≥ 330 | https://www.asml.com/en/products/duv-lithography-systems/twinscan-nxt1980fi | 2026-12-31 | 開頁＋規格格 |
| L-12 | 浸潤式（先進製程用）：每小時 295 片；38 nm 要看線的樣子 | 「able to produce 295 wafers per hour」「This system features a 1.35 NA 193 nm catadioptric projection lens that can achieve production resolutions down to 40 nm (C-quad) and 38 nm (dipole)」 | https://www.asml.com/en/products/duv-lithography-systems/twinscan-nxt2050i | 2026-12-31 | 開頁＋規格格 |
| L-13 | EUV：13.5 nm、NA 0.33、13 nm | 「They’re the first systems to use our novel 13.5 nm EUV light source, and they have a numerical aperture (NA) of 0.33. These systems print microchip features with a resolution of 13 nm, which is unreachable with deep ultraviolet (DUV) lithography.」 | https://www.asml.com/en/products/euv-lithography-systems | 2026-12-31 | 開頁 |
| L-14 | EUV 現行機型每小時 220 片以上（有劑量條件） | NXE:3800E 規格格：13.5 nm、13 nm、0.33 NA、「≥ 220 Wafers per hour」「At dose: 30 mJ/cm2」 | https://www.asml.com/en/products/euv-lithography-systems/twinscan-nxe-3800e | 2026-12-31 | 規格格 |
| L-15 | High-NA EUV：波長一樣，NA 0.55，8 nm | EXE:5000：「Its 8 nm resolution will enable chipmakers to print with a single exposure features 1.7 times smaller … than those possible using TWINSCAN NXE systems.」規格格：13.5 nm、8 nm、0.55 NA、≥ 110 片（50 mJ/cm²） | https://www.asml.com/en/products/euv-lithography-systems/twinscan-exe-5000 | 2026-12-31 | 開頁＋規格格 |
| L-16 | High-NA 第二款每小時 175 片以上 | EXE:5200B 規格格：13.5 nm、8 nm、0.55 NA、「≥ 175 Wafers per hour」「At dose: 50 mJ/cm²」 | https://www.asml.com/en/products/euv-lithography-systems/twinscan-exe-5200b | 2026-12-31 | 規格格 |
| L-17 | EUV 連空氣都會吸收，整條光路要抽真空，用鏡子不用透鏡 | 「EUV light is absorbed by everything, even air. So the whole light path and everything the light interacts with – from source to wafer – must be in high vacuum.」鏡子那句見 evidence_art N24-b | https://www.asml.com/en/products/euv-lithography-systems | 2026-12-31 | 開頁 |

註：ASML 頁面寫的是「resolution」，沒有寫「half-pitch（半節距）」。半節距的說法來自 k₁ 公式（K-027、F-SEMI-0043）。

### 電力、重量、運送

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| L-18 | 一台 EUV 要約 1 百萬瓦（1,000 千瓦）的電，照到晶圓的只有一點點 | 「The whole system needs a 1 MW power supply. As only the tiny fraction of 200 W of power is used for processing the wafer, cooling is a major issue.」同頁：「consumes more than 1 MW electrical power」（Laser Focus World，2019-08-29，NXE:3400 世代；不是 ASML 官方） | https://www.laserfocusworld.com/blogs/article/14039015/how-does-the-laser-technology-in-euv-lithography-work | 2026-12-31 | 開頁 |
| L-19a | EUV 每曝一片的耗電比 2018 年少 57% | 「Today, the energy consumption per wafer pass has fallen by 57% since the shipment of the first system for high-volume manufacturing in 2018」（ASML 2025 年報，策略報告） | https://ourbrand.asml.com/m/8ab959d4926657b/original/asml-2025-annual-report-strategic-report-section.pdf | 2026-12-31 | 開頁 |
| L-19b | 每曝一片約 5.5 度電 | 搜尋摘錄說 ASML 2025 年報永續章寫 NXE:3800E 2025 年量到 5.5 kWh，2024 年 5.9 kWh。原頁 403，沒有讀到原句。重算：5.5 × 220 片 ≈ 1,210 千瓦，和 L-18 同一個量級，但「每片」和「每小時片數」的條件是否相同不知道 | https://www.asml.com/investors/annual-report/2025/sustainability | 2026-12-31 | 摘要＋重算 |
| L-20 | EUV 重 180 噸、零件超過 10 萬個（2019 年） | 「With more than 100,000 components, such an EUV lithography system is one of the most complex machines ever built. … In total, it weighs 180 tons」 | 同 L-18 | 2026-12-31 | 開頁 |
| L-21 | EUV 像校車一樣大、重 150 噸（2026 年） | 「The machines, the size of a school bus and weighing 150 tons, use a complex system of lasers, mirrors and magnets」（路透，2026-01-28） | https://finance.yahoo.com/news/explainer-250-million-asml-printer-050227041.html | 2026-12-31 | 開頁 |
| L-22 | 運一台要 20 輛卡車或 3 架 747 | 「the NXE:3400B, weighs 180 tons and needs 20 trucks or three fully loaded Boeing 747s for shipment」（原句是「或」） | 同 L-18 | 2026-12-31 | 開頁 |
| L-23 | 在荷蘭組裝，拆進約 40 個貨櫃，用 747 運到台積電等客戶 | 「EUV machines are assembled in the Netherlands, then packed into around 40 containers, and taken on 747 cargo planes to plants owned by TSMC of Taiwan」 | 同 L-21 | 2026-12-31 | 開頁 |

既有、不重查：愛爾蘭那台的 4 架 747、35 輛卡車、跨四個樓層，和 High-NA 的 250 箱（v4 evidence_guide_a §4、§5）；價格（F-SEMI-0036）；鏡頭下的水（A-03）；浸潤式等效波長 134 nm（F-SEMI-0024）；縮小 4 倍、一次 26×33 mm（evidence_guide_a §2）。

## 三、誰做曝光機

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| L-24 | EUV 只有 ASML 做 | 中文官網：「ASML是全世界唯一採用極紫外光的微影設備製造商。」英文：「The technology, which is unique to ASML, prints microchips using light with a wavelength of just 13.5 nm」（都是 ASML 自述） | https://www.asml.com/zh-tw/technology ；https://www.asml.com/en/products/euv-lithography-systems | 2026-12-31 | 開頁 |
| L-25 | DUV 的主要對手是 Canon 和 Nikon | 「We compete primarily with Canon and Nikon in respect of DUV systems.」（2025 年報） | 同 L-19a | 2026-12-31 | 開頁 |
| L-26 | Nikon 有浸潤式、乾式 ArF、KrF、i-line | 產品線頁的分類：「ArF Immersion Scanners」（≦ 38 nm、NA 1.35、193 nm）「ArF Scanners」（≦ 65 nm）「KrF Scanners」（≦ 110 nm、248 nm）「i-line Steppers」（≦ 280 nm、365 nm）。頁上沒有 EUV | https://www.nikon.com/business/semi/lineup/ | 2026-12-31 | 開頁 |
| L-27 | Nikon 浸潤式每小時 280 片以上 | NSR-S636E：「≤ 38 nm」「ArF 193 nm」「≥ 280 wafers/hour (96 shots)」 | https://www.nikon.com/company/news/2023/1206_01/ | 2026-12-31 | 開頁 |
| L-28 | Canon 有乾式 ArF、KrF、i-line；頁上沒有浸潤式和 EUV | 產品線頁的分類：「ArF Dry Scanners」「KrF Scanners / Steppers」「i-line Steppers for Front-End-Of-the-Line (FEOL) Applications」「Nanoimprint Lithography」 | https://global.canon/en/product/indtech/semicon/index.html | 2026-12-31 | 開頁 |
| L-29 | Canon 另走一條路：像蓋印章一樣壓出圖案（奈米壓印） | 「the new product does it by pressing a mask imprinted with the circuit pattern on the resist on the wafer like a stamp」「enables patterning with a minimum linewidth of 14 nm」 | https://global.canon/en/product/indtech/semicon/fpa1200nz2c.html | 2026-12-31 | 開頁 |

## 四、曝光機旁的工作

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| L-30 | 原廠在台灣有 1,600 多名客戶支援工程師，裝機、升級、維護 | 「ASML在台灣有超過1,600名客戶支援工程師，主要服務半導體大廠台積電，及其他邏輯和記憶體晶片客戶。在最前線負責客戶端機台的安裝、升級及維護」 | https://www.asml.com/zh-tw/workintechtaiwan | 2026-12-31 | 開頁 |
| L-31 | EUV 裝機工程師：在無塵室拆裝機台、測試、找問題、修 | 「在無塵室中安裝和拆卸ASML機台。」「透過測試設備及測試軟體檢測產品的運行狀況及功能。」「評估、診斷問題，並做出適當的修復。」（中山大學轉貼的 ASML 台南徵才） | https://ccd-osa.nsysu.edu.tw/p/404-1091-250610.php?Lang=zh-tw | 2026-12-31 | 開頁 |
| L-32 | 什麼科系：工程、數學、機械、電子、應用物理 | 「具備工程、量測、數學、機械、機械電子、電子、應用物理或其他相似領域經驗。」（同一則，裝機工程師） | 同 L-31 | 2026-12-31 | 開頁 |
| L-33 | 微影製程工程師：找出印得好的條件、把疊對調準、挑材料、改良率 | 「Perform advanced process development tasks, including material evaluations, reticle and layout design, OPC development, process window analysis, and overlay optimization.」「focusing on yield improvement, cycle time reduction, and tool expansion」（美光台中，EUV 製程工程師；已於 2025-10-27 下架） | https://builtin.com/job/engineer-euv-process/7131859 | 2026-12-31 | 開頁（轉載站） |
| L-34 | DUV 製程工程師：盯製程表現，一直找可以改的地方 | 「Successfully implement and optimize DUV processes to improve production quality and efficiency.」「Carefully observe and analyze process performance, finding opportunities for continuous improvement.」（美光台中；已於 2026-10-11 下架） | https://builtin.com/job/photo-duv-pe-engineer/8805350 | 2026-12-31 | 開頁（轉載站） |
| L-35 | 塗佈顯影機的製程工程師：設定機台參數 | 「Set up process parameters for a variety of semiconductor equipment, ensuring efficient performance.」（美光台中，Photo Track PE；已於 2026-01-04 下架） | https://builtin.com/job/engineer-photo-track-pe/7619761 | 2026-12-31 | 開頁（轉載站） |
| L-36 | 設備工程師面對機台：修故障、定期保養；和製程工程師合作 | 「台積電設備工程師（EE）的工作內容，簡單說就是「面對機台」：處理機台故障、定期維護設備、確保設備穩定運轉，並和 PE 協作解決機台問題。」製程：「管理製程，改善生產效率和良率」（比薪水網文章，非官方，講全廠不限微影） | https://salary.tw/insights/article/TSMC_engineer | 2026-12-31 | 開頁（二手） |

既有、不重查：美光曝光機設備工程師主導安裝和開機（v4 evidence_guide_b §6）；停機每分鐘損失數千歐元（v4 evidence_guide_a，ASML 客服頁）。

## 五、高中生能自己做的對應實驗

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| L-37 | 雷射筆照光碟，量角度，就能算出軌道間距 | 「By measuring θ and using the given value of λ, you can use this equation to calculate the distance between rows of pits.」公式：「dsin(θ)=mλ」。材料有量角器和紅或綠雷射筆（休士頓大學編，TeachEngineering，標「Grades 11 - 12」） | https://www.teachengineering.org/activities/view/uoh_diffraction_activity1 | 2026-12-31 | 開頁 |
| L-38 | 同一個實驗的步驟版，附安全提醒 | 「how you can use a laser pointer and a protractor to measure the microscopic spacing of data tracks on a CD」「Adult supervision recommended. Even low-power lasers can cause permanent eye damage.」 | https://www.sciencebuddies.org/science-fair-projects/project-ideas/Phys_p011/physics/using-a-laser-pointer-to-measure-the-data-track-spacing-on-cds-and-dvds | 2026-12-31 | 開頁 |
| L-39 | 答案對照：CD 間距 1.6 微米，DVD 0.74 微米 | 「These rows are spaced 1.6 micrometers from one another on a CD and 0.74 micrometers on a DVD.」（喬治亞理工，美國國家奈米基礎設施網路）。中文來源：「CD(Compact Disc)光碟片是將資料記錄在間距 1.6 微米」（彰化高中游大立，科學教育月刊 295 期，2006） | https://www.nisenet.org/sites/default/files/catalog/uploads/Karen_rama_TG_part1_0.pdf ；https://www.sec.ntnu.edu.tw/uploads/asset/data/6826b31e0e0b30d5625f2fc4/04.pdf | 2026-12-31 | 開頁 |
| L-40 | 線越密，光散得越開（和曝光機要大 NA 是同一件事） | 重算（垂直照、第一階）：紅光 650 nm 照 CD 24.0 度、照 DVD 61.4 度；綠光 532 nm 照 CD 19.4 度、照 DVD 46.0 度。「和 NA 是同一件事」沒有找到教學來源直接這樣連 | 用 L-37 公式、L-39 間距 | 2026-12-31 | 重算 |
| L-41 | 雷射安全：不照人，連繞射和反射的光也算 | 「Make sure you have a clear space to shine a laser without striking anyone in the eye, either with direct, diffracted, or reflected beams.」（加拿大西門菲莎大學物理演示） | https://www.sfu.ca/physics/demos/demos-experiments/grating-laser-burnaby.html | 2026-12-31 | 開頁 |
| L-42 | 不用雷射的版本：光碟做摺紙光譜儀，看燈光的顏色 | 「主原是利用反射光柵的原理」；教具「本教具榮獲 2006 思源 E-Teaching:金獅獎-高中優良科學教案徵選物理科金牌」（「主原」照原文） | https://www.sec.ntnu.edu.tw/uploads/asset/data/6826b31e0e0b30d5625f2fc4/04.pdf | 2026-12-31 | 開頁 |
| L-43 | 瑞利公式：CD = k1·λ/NA，k1 的極限是 0.25 | 「CD = k1 • λ / NA」「The physical limit lithography is k1 = 0.25.」「Smaller critical dimension can be achieved by using a combination of smaller light wavelength and larger numerical aperture (NA), while pushing k1 as close as possible to the physical limit.」 | https://www.asml.com/en/technology/lithography-principles/rayleigh-criterion | 2026-12-31 | 開頁 |
| L-44 | 真的動手印一次圖案：省電燈泡加光阻 | 「Position the compact fluorescent bulb about 12 cm above the mask. d. Expose the wafer for two minutes.」「The pattern should gradually become visible.」顯影用稀氫氧化鈉（「a dilute solution of sodium hydroxide」）（明尼蘇達大學，網址在 K-12 推廣區） | https://cse.umn.edu/college/k-12-outreach/photolithography-laboratory-patterning-wafer | 2026-12-31 | 開頁 |

## 六、可以放在卡上的延伸閱讀

四個網址都在 2026-12-31 從這裡打開過（HTTP 200）。

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| L-45 | ASML 台灣官網：微影怎麼運作（中文、原廠） | 「微影系統本質上是一個投影系統，利用光線穿透印有電路圖的光罩，在矽晶片上投印出電路圖。」「光罩上的電路圖是實際在晶片上呈現圖案的4倍大。」 | https://www.asml.com/zh-tw/technology | 2026-12-31 | 開頁 |
| L-46 | 中研院「研之有物」：林本堅院士談怎麼把 IC 變小（中文，科技新報轉載全文） | 「林本堅提出的浸潤式微影技術，將鏡頭與晶圓的介質從折射率 n~1 的空氣，改成ｎ= 1.44 的水（對應波長為 193 奈米光），形同將波長等效縮小為 134 奈米。」 | https://technews.tw/2022/08/29/optical-lithography-burn-jeng-lin/ （中研院訊有同題頁 https://newsletter.sinica.edu.tw/28905/ ，打得開，但抓到的只有標題，沒看到內文） | 2026-12-31 | 開頁（轉載） |
| L-47 | 科學教育月刊：光碟摺紙光譜儀（中文，臺師大網站） | 見 L-42 | https://www.sec.ntnu.edu.tw/uploads/asset/data/6826b31e0e0b30d5625f2fc4/04.pdf | 2026-12-31 | 開頁 |
| L-48 | ASML：瑞利公式（英文、原廠） | 見 L-43 | https://www.asml.com/en/technology/lithography-principles/rayleigh-criterion | 2026-12-31 | 開頁 |

## 缺口

1. **EUV 用電的原廠數字**：ASML 沒有公開整台幾千瓦（產品頁沒寫）。1 MW 只有 2019 年一家雜誌，講的是舊機型。年報永續章的 5.5 kWh 打不開（asml.com 轉到 investor.asml.com，403；歐洲申報檔 filings.xbrl.org 連不上；SEC 的 2024 年報 403）。
2. **EUV 重量、貨機、貨櫃的原廠頁**：查不到，只有雜誌和路透。DHL 頁兩次都打不開（逾時、503）。彭博標題寫 High-NA 165 噸，只看到搜尋結果標題。
3. **乾式和浸潤式曝光機的重量、用電、運送數字**：這次沒有專門查。尺寸和重量 v4 evidence_A A-06 已記「公開的長寬高與重量查不到」。
4. **台積電、聯電、力積電、華邦電等的微影職缺原頁**：台積電官網 403，104 頁 403，GoodJob 403。只找到美光台中（英文、轉載站、都已下架）和 ASML 台灣。台灣廠講曝光機設備工程師日常的官方中文說明：查不到。
5. **量產廠「塗底到量線寬、疊對」一條龍的原廠步驟表**：查不到。L-01 是大學講義，最後一步寫「Develop inspect」，沒有把量線寬和疊對列成單獨步驟；量測是用 ASML 兩頁（L-06、L-07）補的。
6. **硬烤、曝後烤在現在的量產線是不是每一層都做**：查不到。找到的都是大學實驗室或 2005 年講義。
7. **MIT OCW、國立科教館、國研院的對應教材**：國研院和科技大觀園搜過一次，沒有對上的頁；雷射照光碟搜過兩次，沒有科教館的頁。MIT OCW 只在找光碟實驗時一起搜過，沒有出現；沒有專門查 OCW 的微影課。
8. **中文版的「雷射筆量光碟間距」步驟**：查不到。中山大學的中文頁是看光譜，不量間距；步驟版只有英文（L-37、L-38）。
9. **NXT:2150i（最新浸潤式）**：總覽頁有列，單頁網址 404，沒有拿到規格。
