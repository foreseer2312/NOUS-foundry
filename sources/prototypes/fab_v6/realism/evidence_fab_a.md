# S1 證據包：畫設計圖、沙子變晶圓、走進無塵室（2027-01-01）

只寫找到什麼，不判對錯，不給建議用哪一句。已有的證據不重查，只寫指向哪裡。

**證據層級**

- 開頁：抓到原頁或 PDF，在原文裡找到那一句。
- 規格格：原廠頁或型錄的數字格，不是句子。
- 摘要：只看到搜尋結果整理的摘錄，原頁沒打開或打不開。不能當原句引用。
- 既有：前面的證據檔查過，這次沒有重開。
- 重算：S1 自己算的。

「獨立來源數」只數不同網域、不互相轉載的。同一家公司的兩頁算一個。

## 先看這裡：來源對不起來的地方

| 題目 | 各家怎麼說 | 可能的原因（來源有寫才寫） | 編號 |
|---|---|---|---|
| 做一根 12 吋晶棒要多久 | Siltronic：五到七天。averroes：一天以上。uptogo 摘要：3 天拉 200 公分（沒寫幾吋） | 來源沒說明。拉身體那段重算約 42 小時，熔化、起頭、冷卻不在裡面 | FA-32a 到 f |
| 晶棒往上拉多快 | 基爾大學、averroes：每分鐘幾毫米。MKS：每小時幾公分。專利摘要：12 吋每分鐘約 0.8 毫米（重算約每小時 4.8 公分） | 換算後 0.8 毫米／分和 MKS 對得上；基爾大學沒限定 12 吋 | FA-32d |
| 晶棒多重 | Siltronic、維基：幾百公斤。PVA TePla：最重可到 1,000 公斤 | 一個是一般的，一個是爐子的上限 | FA-33a 到 c |
| 矽幾度熔化 | 1,412、1,414、1,420、超過 1,421、1,425 °C | 後三個寫的是加熱溫度，不是熔點 | FA-31a 到 c |
| 寫一片光罩要多久 | 調查平均：單束約 8 小時、多束約 12 小時。IMS：不到 10 小時。複雜的 18 到 72 小時；單束寫 EUV 光罩 50 到 100 小時 | 看圖案多複雜。來源說多束平均較久，不代表機器較慢 | FA-11a 到 e |
| 一顆晶片幾片光罩（7 奈米一帶） | 調查平均 76。semiconductorx 估 60 到 70。既有摘要約 87 | 調查是 7 到 11 奈米合在一起算；後兩個是估計 | FA-05a、c、e |
| 5 奈米的光罩比 7 奈米多還是少 | 台積電的人：少。semiconductorx 表格：多（70–80 對 60–70） | 後者自己註明是估計。台積電的理由是改用 EUV | FA-05c、d、e |
| 無塵衣先穿什麼 | 中研院、MIT、史丹佛、IBM、NNCI：頭罩在衣服前面。楊百翰大學：頭罩最後。手套有的最先、有的最後 | MIT 有寫為什麼從頭開始；手套各家自訂 | FA-42a 到 f |
| 人坐著掉多少微粒 | 一分鐘 10 萬顆（0.3 微米以上）。一小時 800 萬顆（1 到 10 微米；重算約一分鐘 13 萬顆） | 算的微粒大小不同 | FA-41a、b |
| 濾網濾掉多少 | 維基：HEPA 99.99%、ULPA 99.999%。MKS：兩種都約 99.9% | MKS 是概略說法 | FA-45b |
| 黃光擋掉多少奈米以下 | 巴斯夫報導：530。既有摘要：500 | 來源沒說明 | FA-47c |
| 天車多快 | 三星：直線每秒 5 公尺。其他系統：每秒 3.3、3.7、4.2 公尺 | 來源沒說明；廠和機型不同 | FA-53a 到 c |
| 一座廠幾台天車 | 三星平澤 P1 約 1,850 台。論文：大廠超過 2,000 台 | 廠不同 | FA-54a、b |

## 一、站一「畫設計圖」

### 順序：設計、檢查、送出設計檔

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-01a | 先寫電路功能，變成邏輯閘，再排位置、拉線，最後檢查、輸出設計檔 | 約克大學電機系講義（2024–25）第 1 圖的順序：「Floorplanning Placement Clock Tree Synthesis (CTS) Routing Static Timing Analysis (STA) DRC / LVS Verification Final GDSII Generation」 | https://wiki.eecs.yorku.ca/lab/teaching/_media/brg334_-_electronics_teaching_lab:4612_project_3_rtl-to-gds_design_flow.pdf | 2027-01-01 | 開頁 |
| FA-01b | 同上（第二來源） | SemiAnalysis：「Signoff : Run final checks that the design meets timing closure (every signal arrives on time), power budgets, and DRC/LVS (manufacturing rule) requirements. Foundry Handoff : The finished layout is exported as a GDSII file, the multi-gigabyte blueprint the foundry uses to create photolithography masks. Known as the “tapeout” milestone.」 | https://newsletter.semianalysis.com/p/the-eda-primer-from-rtl-to-silicon | 2027-01-01 | 開頁 |
| FA-02a | DRC：查線畫得合不合工廠的規則。LVS：查畫出來的和電路圖一不一樣 | 「Design Rule Check (DRC) and Layout vs. Schematic (LVS): Verifies that the design adheres to manufacturing rules and matches the intended functionality.」 | 同 FA-01a | 2027-01-01 | 開頁 |
| FA-02b | 送出前兩項都要過 | 「Check DRC All required DRC rules should pass」「LVS should pass with NO virtual connections」（一份公開的下線檢查表，docs-ee；頁上沒寫是哪個機構） | https://docs-ee.readthedocs.io/en/latest/design/tapeout.html | 2027-01-01 | 開頁 |
| FA-03 | 送出設計檔叫 tape-out（下線），檔案交給晶圓廠做光罩 | FA-01b 那句；約克大學：「The layout is converted into a GDSII format, which is sent to the foundry for fabrication.」 | 同 FA-01a、FA-01b | 2027-01-01 | 開頁 |

### 順序：設計檔變光罩

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-04a | 寫光罩前，先修正圖檔，抵銷光學變形（OPC） | 台積電：「For advanced technology masks, TSMC routinely conducts optical proximity check (OPC) conversions of GDS data.」 | https://www.tsmc.com/english/dedicatedFoundry/services/mask_services | 2027-01-01 | 開頁 |
| FA-04b | 修圖檔→電子束寫→顯影蝕刻→檢查→修補→再檢查→貼保護膜 | 「The design data is corrected for optical effects, written into resist on a mask blank with electron beams, developed and etched, inspected, repaired and checked again before a pellicle goes on.」（產業整理網站，不是原廠） | https://semiconductorx.com/semiconductor-photomasks.html | 2027-01-01 | 開頁 |
| FA-04c | 在塗了光阻的板子上寫圖案，顯影，蝕刻掉鉻，去光阻，清洗，檢查 | 德州大學達拉斯分校：「Step 5: Lithographic Patterning Step 6: Post Bake Step 7: Develop Step 8: Plasma De-scum Step 9: Cr Etch Step 10: Resist Removal and Mask Clean Step 11: Final Inspection」；「transferred to a lithography tool – laser writer or e-beam writer in our case」（大學實驗室，2007 年） | https://cores.research.utdallas.edu/manuals/photomask-making | 2027-01-01 | 開頁 |
| FA-04d | 光罩做好要檢查、修補 | Photronics：「Repair critical defects (CDs) using precision-beam or atomic-force microscope tools.」 | https://www.photronics.com/leading-edge/ | 2027-01-01 | 開頁 |

### 一顆晶片要幾片光罩

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-05a | 越先進，光罩越多：130 奈米以上 25 片，10／7 奈米一代平均 76 片 | 2017 年光罩廠調查：「At 130nm and above, the number of masks per mask set is 25, according to the survey. In comparison, the average number of masks per mask set is 76 at less than 11nm but greater or equal to 7nm …, compared to 65 at less than 16nm but greater or equal to 11nm」 | https://semiengineering.com/survey-optimism-grows-for-euv | 2027-01-01 | 開頁 |
| FA-05b | 前一份調查（2015 年） | 「At 180nm, for example, there was an average of 28 masks per mask set. That has jumped from an average of 49 masks per mask set at 32nm, to 57 at 22nm, and 60 at 16nm」；預估「67 at 11nm and 77 at less than 11nm」。參加的有 AMTC、DNP、GlobalFoundries、Hoya、Photronics、Samsung、SMIC、Toppan | https://semiengineering.com/survey-mask-complexity-to-increase | 2027-01-01 | 開頁 |
| FA-05c | 7 奈米約 60–70、5 奈米約 70–80、3 奈米約 85–100 片 | 表格：「7nm About 60 to 70」「5nm About 70 to 80」「3nm About 85 to 100」。同頁自己註明：「These ranges are carried from industry estimates and are not from one primary source.」 | 同 FA-04b | 2027-01-01 | 開頁（來源自稱估計） |
| FA-05d | 有的超過 100 片，EUV 之後反而少了 | 業界圓桌（D2S 的 Fujimura）：「The number of masks was really exploding, over 100 in some cases, before EUV came in around the 7nm era. That’s actually gotten better now, because EUV can do in single patterning what 193nm requires double or even triple patterning to do.」 | https://semiengineering.com/mask-economics-shape-high-na-euv-adoption/ | 2027-01-01 | 開頁 |
| FA-05e | 5 奈米的光罩比 7 奈米少 | 既有 QB-34（台積電的人說 N5「uses fewer photolithography masks than its predecessor」，IEEE Spectrum，這次重開確認句子還在）；QB-35b（約 87→81，摘要）。這次再試 WikiChip，仍連不上 | https://spectrum.ieee.org/tsmc-5-nanometer-process | 2027-01-01 | 開頁＋既有 |
| FA-05f | 其中用 EUV 的：3 奈米約 20 到 25 層 | ASML 執行長：「I think, on the N5 in logic we are over 10 layers and in N3 we will be over 20」；TrendForce：「Samsung’s 3nm node has 20 EUV mask layers」「TSMC’s standard N3 node includes up to 25 EUV layers」（後一句轉述 AnandTech） | https://www.tomshardware.com/news/asml-and-tsmc-reveal-more-details-about-3nm-process-technology ；https://www.trendforce.com/news/2024/07/22/news-samsungs-2nm-node-will-reportedly-feature-30-more-euv-layers/ | 2027-01-01 | 開頁 |

註：「層」和「片」不一樣。一層拆兩次印，就要兩片光罩（既有 QB 第 7 題、L 檔）。上面的數字都是「片」，FA-05f 是「用 EUV 的層」。

### 誰在這裡上班

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-06a | 數位設計：用電腦設計、模擬電路 | 104 職場力：「工程師的日常工作幾乎都在辦公室內，負責用電腦設計與模擬IC電路，專注於專案的開發與時程控管。」 | https://blog.104.com.tw/icdesign-process-equipment-engineer/ | 2027-01-01 | 開頁 |
| FA-06b | 類比設計：處理聲音、光線這種連續訊號 | 「類比IC設計工程師 處理的是來自現實世界的連續訊號，如聲音、光線等，需將這些訊號轉換為IC可以處理的形式。」 | 同上 | 2027-01-01 | 開頁 |
| FA-06c | 數位設計的另一種說法：用程式語言描述電路 | 「Register Trasfer Level (RTL) design is involves digital system design using a Harware Description Language (HDL) such as Verilog.」（印度 Silicon University 的職涯頁，錯字照原文） | https://silicon-vlsi.github.io/content/careers.html | 2027-01-01 | 開頁 |
| FA-07a | 佈局：把電路圖畫成真的能做的圖形 | 「An Analog Layout Engineer converts circuit schematics into physical chip layouts that can be manufactured on silicon. The role involves device placement, routing, matching, parasitic management, verification」（TalentSprint，教育訓練公司） | https://talentsprint.com/blog/analog-layout-engineer-skills | 2027-01-01 | 開頁 |
| FA-07b | 佈局就是畫光罩要用的那組圖 | 「Layout is what is known as the back-end part of the VLSI Design Flow involving the drwaing of mask sets for final fabrication.」 | 同 FA-06c | 2027-01-01 | 開頁 |
| FA-08 | 光罩廠的人（技術員）：在無塵室操作光罩機台、檢查光罩、回報異常 | 台積電徵才：「台積電電子束作業處的主要業務是製作「光罩」」；「1. 於無塵室內工作，需穿著整套無塵服裝 2. 負責光罩製造機台操作、檢驗光罩品質、異常狀況回報」；「高中(職)以上畢業」 | https://careers.tsmc.com/en_US/careers/JobDetail/440 | 2027-01-01 | 開頁 |
| FA-09 | 光罩廠的工程師：調製程、顧機台，從寫、洗、檢查到修補 | 台積電徵才：「EUV and Optical photomask making including leading edge photomask writing, processing, inspection, repair, cleaning and metrology technology」；「Lead the installation and release of new photomask process equipment」；「optimize photomask processes」（亞利桑那的職缺） | https://careers.tsmc.com/en_US/careers/JobDetail/Photomask-Process-Equipment-Engineer/19771 | 2027-01-01 | 開頁 |

## 二、設備「光罩寫入機」

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-10a | 用電子束，在光罩上畫出電路圖案 | NuFlare：「electron beam mask writers use electrons emitted electrons from an electron gun to form a circuit pattern on photomask.」（重複字照原文）；同句開頭：「As the same principle of a TV cathode ray tube」 | https://www.nuflare.co.jp/english/products/beam/ | 2027-01-01 | 開頁 |
| FA-10b | 同上（第二來源） | JEOL：「The JBX-3050MV series is an electron beam lithography system for mask/reticle fabrication that meets the design rule of 45 to 32 nm.」 | https://www.jeolusa.com/PRODUCTS/Photomask-Direct-Write-Lithography/Electron-Beam-Lithography/JBX-3050MV | 2027-01-01 | 開頁 |
| FA-11a | 寫一片約 8 小時（單束）、約 12 小時（多束），2020 年光罩廠調查的平均 | 「the average mask write time of approximately 12 hours for multi-beam mask writers versus approximately 8 hours for variable-shaped eBeam (VSB) reported in the Mask Makers survey」 | https://semiengineering.com/ebeam-initiative-surveys-report-upbeat-photomask-market-outlook | 2027-01-01 | 開頁 |
| FA-11b | 平均比較久，不代表多束比較慢，是因為拿去寫比較複雜的 | 「Average write time for multi-beam writers being longer than the average for VSB writers does not mean that multi-beam writers are slower than VSB writers.」 | 同上 | 2027-01-01 | 開頁 |
| FA-11c | 原廠說不到 10 小時 | IMS：「improved productivity, with a mask write time of less than 10 hours」（MBMW-101，7 奈米世代） | https://www.ims.co.at/en/products/ | 2027-01-01 | 開頁 |
| FA-11d | 新機型 10.5 小時 | 搜尋摘錄：「writing time of MBM-3000 now becomes 10.5 hours when exposure dose is 200 μC/cm2」（NuFlare，SPIE 2024）。原頁抓回來是空白 | https://doi.org/10.1117/12.3028706 | 2027-01-01 | 摘要 |
| FA-11e | 複雜的要寫好幾天 | 2015 年調查：「The range is 18 to 72 hours, depending on the respondent」；平均 9.6 小時。同一批報導：用單束寫 EUV 光罩「could range from 50 to 100 hours just for one leading-edge mask」 | https://semiengineering.com/survey-mask-complexity-to-increase ；https://semiengineering.com/multi-beam-market-heats-up | 2027-01-01 | 開頁 |
| FA-12a | 多電子束：一次 26 萬多道一起寫 | IMS 規格：「Programmable beams 512 x 512 (262,144)」「Electron beam energy at mask substrate 50 keV」 | https://www.ims.co.at/en/products/ | 2027-01-01 | 規格格 |
| FA-12b | 同上（第二來源，但作者也是 IMS 的人） | SPIE 文章（2013）：「an 82×82 μm array field containing 262,144 programmable beams of 20nm and 50keV energy」 | https://spie.org/news/5210-a-multibeam-mask-writer-for-nodes-of-11nm-or-less | 2027-01-01 | 開頁 |
| FA-12c | NuFlare 的多束機約 25 萬道 | 記者轉述 NuFlare 的人：「roughly 250,000 beams, according to Hiroshi Matsumoto of NuFlare」（2016 年前後的機型） | https://semiengineering.com/multi-beam-market-heats-up | 2027-01-01 | 開頁 |
| FA-13a | 誰在做：IMS（奧地利），自稱全球多束龍頭 | 「As the global market leader for multi-beam mask writers, we deliver to the world’s leading chip manufacturers.」 | https://www.ims.co.at/en/ | 2027-01-01 | 開頁 |
| FA-13b | 誰在做：NuFlare（日本） | 產品線頁：「Multi-EB Mask Writer " MBM™-4000 " for 14A Node Design Rule」、MBM-3000（2nm+）、MBM-2000（3nm）、EBM-9500PLUS（7nm，單束） | https://www.nuflare.co.jp/english/products/beam/ | 2027-01-01 | 開頁 |
| FA-13c | 誰在做：JEOL（日本） | FA-10b；台灣光罩的設備頁也列 JEOL 機型：「eBeam JBX3200 Technology node : 14 – 40nm JBX3050 Technology node : 40 – 65nm」 | https://www.tmcnet.com.tw/ProductService/TechnologyAndEquipment | 2027-01-01 | 開頁 |
| FA-13d | 產業整理把電子束寫入列給 NuFlare 和 IMS | 「STEP 2 E-beam write NUFLARE, IMS」 | https://semiconductorx.com/semiconductor-photomasks.html | 2027-01-01 | 開頁 |
| FA-13e | 不那麼細的光罩用雷射寫 | 台灣光罩：「Laser Alta4700DP Technology node : 80 – 150nm」；Photronics：「Advanced laser lithography tools provide a lower-cost solution when ultimate resolution is less critical.」 | 同 FA-13c；https://www.photronics.com/leading-edge/ | 2027-01-01 | 開頁 |

### 台灣誰做光罩

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-14a | 台積電自己做光罩，自稱規模全球最大 | 「As the world's largest mask making operation, TSMC's mask service is the interface between designers and our world class fabs.」 | https://www.tsmc.com/english/dedicatedFoundry/services/mask_services | 2027-01-01 | 開頁 |
| FA-14b | 做光罩的單位叫電子束作業處 | FA-08（台積電自述）。第二來源：產業整理頁把 TSMC 列在自有光罩廠，「Captive shops, 63% TSMC, SAMSUNG, INTEL, SMIC AND OTHERS」 | https://careers.tsmc.com/en_US/careers/JobDetail/440 ；https://semiconductorx.com/semiconductor-photomasks.html | 2027-01-01 | 開頁 |
| FA-15a | 台灣光罩：1988 年成立，在新竹科學園區 | 「台灣光罩成立於1988年以光罩製程技術為本」；頁尾「新竹科學園區創新一路11號」 | https://www.tmcnet.com.tw/About/OverView | 2027-01-01 | 開頁 |
| FA-15b | 同上（第二來源） | 中央社 2026-06-18：「光罩廠台灣光罩總經理陳立惇今天表示，14吋大尺寸光罩預計第3季完成裝機」；「至於28奈米等先進製程光罩產品……目前引進少部分設備，預計明年放量」 | https://www.cna.com.tw/news/afe/202606180119.aspx | 2027-01-01 | 開頁 |
| FA-16 | 中華凸版已改名中華科盛德光罩，在桃園八德 | 公司登記查詢：「2024-09-26 中華科盛德光罩股份有限公司」；董事代表「日商 Tekscend Photomask Corp.」。只有這一個來源（資料出自政府登記） | https://info.technews.tw/company/16083358-%E4%B8%AD%E8%8F%AF%E7%A7%91%E7%9B%9B%E5%BE%B7%E5%85%89%E7%BD%A9%E8%82%A1%E4%BB%BD%E6%9C%89%E9%99%90%E5%85%AC%E5%8F%B8 | 2027-01-01 | 開頁 |
| FA-17 | 美商 Photronics 和日本 DNP 的合資廠，在新竹；台中也有廠 | 搜尋摘錄（Photronics 2026 年度 10-K 的廠房表）：新竹一處自有、一處租用，台中自有。原頁拒絕自動工具（403），沒有讀到原句 | https://www.sec.gov/Archives/edgar/data/0000810136/000114036126048501/ef20083462_10k.htm | 2027-01-01 | 摘要 |

光罩尺寸（152 × 152 × 6.35 mm）是既有 A-41。寫入機內部長相沒有來源（evidence_art 第 285 行，既有）。

## 三、站二「沙子變晶圓」

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-20a | 石英加碳，用電弧爐煉成粗矽（約 98% 純） | MKS：「the conversion of quartz or quartzite sand to “metallurgical grade silicon” (MG-Si), in an electric arc furnace」「It is about 98% pure.」 | https://www.mks.com/n/silicon-wafer-production | 2027-01-01 | 開頁 |
| FA-20b | 同上（第二來源，寫 97% 以上） | 楊百翰大學：「Most silicon now is made by reduction of SiO2 with Carbon in an electric furnace from 1500 to 2000 oC. With carefully selected pure sand, the result is commercial brown Metallurgical Grade Silicon of 97% purity or better.」 | https://cleanroom.byu.edu/ew_formation | 2027-01-01 | 開頁 |
| FA-21a | 粗矽再提純成多晶矽，變成一塊一塊，裝進石英坩堝 | 楊百翰大學：「The Polysilicon is mechanically broken into 1 to 3 inch chunks …. These chunks are then packed into quartz crucibles for meltdown (at 1420 oC) in a CZ furnace.」 | 同 FA-20b | 2027-01-01 | 開頁 |
| FA-21b | 提純的做法（第二來源） | MKS：「There the MG-Si reacts with anhydrous hydrochloric acid gas (HCl), at 575 K (approx. 300ºC)」。蒸餾塔、還原爐、碎料的樣子是既有 B-49 到 B-52（瓦克） | 同 FA-20a | 2027-01-01 | 開頁＋既有 |
| FA-22a | 拉好的晶棒：磨圓、切片、磨邊、磨平、腐蝕、拋光 | MKS：「After the boule has been ground to the desired diameter …, it is cut into thin slices using either a diamond encrusted blade or a steel wire. The edges of the silicon slices are usually rounded at this stage.」「Both surfaces of the unfinished slice are ground and lapped」「followed by chemical mechanical polishing (CMP) to produce a highly reflective, scratch and damage free surface on one side」 | https://www.mks.com/n/crystal-silicon-wafer-manufacturing | 2027-01-01 | 開頁 |
| FA-22b | 切片用鋼線，幾百段線一起切 | 楊百翰大學：「a thin wire is arranged over cylindrical spools so that hundreds of parallel wire segments simultaneously travel through the ingot」；「One mechanical polishing step (lapping) to create flatness followed by a chemical etch to create smoothness.」 | 同 FA-20b | 2027-01-01 | 開頁 |
| FA-22c | 台灣的廠也這樣排 | 環球晶圓中德分公司簡報，產業流程圖：「矽石還原」「反應純化」「還原精製」「多晶矽」「長晶」「切片」「研磨」「磊晶」；影片段落：「長晶：00:02:56」「晶棒：00:15:58」「切割：00:22:37」「拋光：00:39:22」 | https://www.me.ncu.edu.tw/wp-content/uploads/環球晶圓中德分公司公司簡介與職缺說明.pdf | 2027-01-01 | 開頁 |
| FA-23a | 12 吋晶圓（直徑 300 毫米）厚 775 微米，差不多 0.8 毫米 | 供應商規格：「Diameter mm 300±0.20 Thickness µm 775±25」 | https://svmi.com/wp-content/uploads/2021/01/SV029.pdf | 2027-01-01 | 規格格 |
| FA-23b | 同上（第二來源） | 維基：「300 mm (11.8 inch, usually referred to as "12 inch") 775 μm 1999 125 grams」（一片約 125 克） | https://en.wikipedia.org/wiki/Wafer_(electronics) | 2027-01-01 | 開頁 |

### 誰在這裡上班

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-24a | 長晶的人：裝料、看著矽熔化和長大、調爐子的功率、溫度、真空、轉速 | 美國職業辭典：「Loads furnace with seed crystal, dopant, and crystal growing materials, such as polysilicon …」「adjusts furnace controls to regulate operating conditions, such as power level, temperature, vacuum, and rotation speed」「Monitors meltdown of growing material and crystal growth」（舊版辭典，DLU 86） | https://occupationalinfo.org/59/590382014.html | 2027-01-01 | 開頁 |
| FA-24b | 同上（第二來源，美國勞工部資料庫） | O*NET：「load semiconductor material into furnace; saw formed ingots into segments; load individual segment into crystal growing chamber and monitor controls; … saw ingots into wafers; and clean, polish」 | https://www.onetonline.org/link/summary/51-9141.00 | 2027-01-01 | 開頁 |
| FA-25a | 矽晶圓廠的製程工程師：改善製程條件、設定機台參數 | 環球晶圓中德：「負責工作區域的製程改善」「建立和改善製程條件和技術」「設定設備製程參數」；科系「材料工程相關、化學工程相關、化學相關」（2023-11） | 同 FA-22c | 2027-01-01 | 開頁 |
| FA-25b | 設備工程師：保養機台、裝新機台 | 同一份：「建立及維護機台保養系統」「開發新機台裝設及撰寫研究維修計畫」；科系「電機電子工程相關、機械工程相關、電機電子維護相關」。同一份還有品保、廠務、產品整合工程師 | 同 FA-22c | 2027-01-01 | 開頁 |

### 台灣誰做矽晶圓

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-26a | 三大廠：環球晶圓、台勝科、合晶 | 經濟日報 2026-08-24：「台灣三大半導體矽晶圓廠環球晶（6488）、台勝科（3532）與合晶（6182）紛紛啟動擴產」 | https://money.udn.com/money/story/5612/9709536 | 2027-01-01 | 開頁 |
| FA-26b | 同上（第二來源） | 股感：「在台灣方面，依照市值做排序的話排名前三大則為環球晶（中美晶集團子公司）、台勝科及合晶」；全球前五「日本信越（Shin-Etsu）、日本 Sumco、環球 GWC、德國 Siltronic AG……、及韓國 SK Siltron」，合計「超過 90%」 | https://www.stockfeel.com.tw/矽晶圓-矽晶圓三雄-矽晶圓族群/ | 2027-01-01 | 開頁 |
| FA-27a | 環球晶圓在竹科有廠，做 8、12 吋拋光和磊晶片 | 「MEMC / SunEdison Semi.於台灣竹科的生產基地 主要生產的產品為半導體 8、12吋拋光及磊晶矽晶圓材料」（中德分公司） | 同 FA-22c | 2027-01-01 | 開頁 |
| FA-27b | 台勝科在雲林麥寮 | 公司資料：「公司所在地 雲林縣麥寮鄉中興村台塑工業園區1號之1」；時報資訊 2025-11-28：「配合麥寮新廠產能開出」 | https://twincn.com/item.aspx?no=89406518 ；https://wantrich.chinatimes.com/news/20251128900430-420101 | 2027-01-01 | 開頁 |
| FA-27c | 合晶在龍潭、二林 | 「其龍潭廠已有4萬片12吋月產能，二林廠預計今年底12吋月產能將達2萬片」。只有這一個來源 | 同 FA-26a | 2027-01-01 | 開頁 |

## 四、設備「長晶爐」

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-30a | 晶種碰到矽湯，邊轉邊慢慢往上拉，晶體就接著長 | PVA TePla（爐子原廠）：「a rotating monocrystalline silicon seed is immersed into the melt」「As the seed crystal is slowly pulled upward, a cylindrical monocrystalline silicon block forms beneath it」 | https://www.pvatepla.com/products-technologies/crystal-growth/czochralski-process/ | 2027-01-01 | 開頁 |
| FA-30b | 晶種和坩堝反方向轉 | 楊百翰大學：「As the seed pulls the Silicon from the melt, both the crucible and the seed are rotated in opposite directions to allow for an almost round crystal to form.」 | https://cleanroom.byu.edu/ew_formation | 2027-01-01 | 開頁 |
| FA-30c | 拉得快慢決定粗細 | MKS：「The pull speed determines the final diameter of the large crystal.」 | https://www.mks.com/n/crystal-silicon-wafer-manufacturing | 2027-01-01 | 開頁 |
| FA-31a | 矽的熔點 1414°C | 維基「Silicon」：「Melting point 1687 K (1414 °C, 2577 °F)」 | https://en.wikipedia.org/wiki/Silicon | 2027-01-01 | 開頁 |
| FA-31b | 同上（第二來源） | averroes.ai：「The melt sits in a quartz crucible just above 1,414°C, the melting point of silicon, under flowing argon」（檢測軟體公司的說明文） | https://averroes.ai/blog/czochralski-process | 2027-01-01 | 開頁 |
| FA-31c | 其他來源寫的數字不一樣 | PVA TePla「around 1,412°C」；楊百翰大學「1420 oC」；MKS「greater than 1421ºC」；維基「Czochralski method」「1,425 °C」。後三個寫的是加熱溫度，不是熔點 | 見 FA-30a、FA-30b、FA-20a；https://en.wikipedia.org/wiki/Czochralski_method | 2027-01-01 | 開頁 |
| FA-32a | 12 吋晶棒，做一根要五到七天 | Siltronic（德國矽晶圓廠）：「man-sized silicon monocrystals are produced in a process that takes five to seven days」 | https://www.siltronic.com/en/press/press-releases/siltronic-inaugurates-extension-to-crystal-pulling-hall-at-freiberg-site.html | 2027-01-01 | 開頁 |
| FA-32b | 另一個說法：一天以上 | averroes.ai：「Growing and cooling a single 300 mm ingot takes more than a day」 | 同 FA-31b | 2027-01-01 | 開頁 |
| FA-32c | 另一個說法：3 天拉出 200 公分 | 搜尋摘錄：「矽晶棒只需3天即可拉出200公分」（uptogo，沒寫幾吋；原頁 403） | https://uptogo.com.tw/?p=1269974 | 2027-01-01 | 摘要 |
| FA-32d | 拉的速度：12 吋每分鐘約 0.8 毫米 | 搜尋摘錄（專利 US6406981）：「300 mm ingots growth or pull rate is reduced to about 0.8 mm per minute」。averroes：拉速「at millimeters per minute」；基爾大學：「usually a few mm/min」；MKS：「a few cm/hour」 | https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6406981 ；https://www.tf.uni-kiel.de/matwis/amat/semitech_en/kap_4/backbone/r4_1_3.html | 2027-01-01 | 摘要＋開頁 |
| FA-32e | 重算：2 公尺 ÷ 每分鐘 0.8 毫米 ≈ 42 小時，只算拉身體那段，不含熔化、起頭、收尾、冷卻 | — | — | 2027-01-01 | 重算 |
| FA-32f | 拉完還要在爐裡慢慢冷，最多 7 小時 | 楊百翰大學：「the crystal is cooled inside the furnace for up to 7 hours」 | 同 FA-30b | 2027-01-01 | 開頁 |
| FA-33a | 晶棒和人差不多高，重好幾百公斤 | Siltronic：「The so-called ingots have a diameter of around 300 millimeters and weigh several hundred kilograms.」前一句「man-sized」 | 同 FA-32a | 2027-01-01 | 開頁 |
| FA-33b | 最長約 2 公尺 | 維基：「can be up to 2 metres in length, weighing several hundred kilograms」；averroes：「Up to 2 m long, several hundred kg」（兩句很像，可能互相抄） | https://en.wikipedia.org/wiki/Czochralski_method ；同 FA-31b | 2027-01-01 | 開頁 |
| FA-33c | 爐子原廠說最重可到 1,000 公斤 | PVA TePla：「weights of up to 1,000 kg」（既有 B-60，這次重開確認）；averroes 寫一爐裝料「up to 450 kg in production」 | 同 FA-30a、FA-31b | 2027-01-01 | 開頁 |
| FA-34a | 誰做爐子：PVA TePla（德國） | 「The CGS 1218 is a high-performance crystal pulling system for the semiconductor industry」「ingots with diameters from 200 to 300 mm (8 to 12 inches)」（後一句寫的是同頁另一款） | 同 FA-30a | 2027-01-01 | 開頁 |
| FA-34b | 誰做爐子：Linton（美國） | 「LCT was the first company to introduce a 300 mm furnace in 1997.」「The KX320MCZR, is optimized for producing 300 mm crystals with a 1300 mm furnace size.」（公司新聞稿） | https://pv-magazine-usa.com/press-releases/linton-crystal-technologies-introduces-300mm-furnace | 2027-01-01 | 開頁 |

既有、不重查：柴氏爐外觀和區熔爐的差別（B-54、B-60）；晶種浸入熔湯（evidence_guide_a §8）。


## 五、站三「走進無塵室」

### 為什麼要包起來

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-40a | 無塵衣是保護房間和晶圓，不是保護人；人會掉皮屑、頭髮、衣服纖維 | NNCI（美國大學奈米設施聯盟）教材：「It is not to protect the person but the room and what is being made inside it. You give off skin flakes, oil, cosmetics, sweat, lint, fibers (from clothes), and hair.」 | https://nanohub.org/resources/32402/download/bunny_suit_contest.pdf | 2027-01-01 | 開頁 |
| FA-40b | 灰塵、頭髮、皮膚細胞都會讓晶片壞掉 | imec：「Any contamination, whether from dust, hair, or even skin cells, can cause defects in the chips.」 | https://www.imec-int.com/en/semiconductor-education-and-workforce-development/microchips/how-are-microchips-made/cleanroom | 2027-01-01 | 開頁 |
| FA-41a | 人坐著不動，一分鐘也掉約 10 萬顆微粒 | 「When sitting totally still and silent, a human being is generating in average 100 000 particles per minute」（0.3 微米以上；文章轉述 NASA 的資料） | https://cleanroomtechnology.com/implications-of-operator-behaviour-179285 | 2027-01-01 | 開頁 |
| FA-41b | 另一個數字：坐著一小時 800 萬顆 | RSSL：「releases 8 million particles/h in the diameter range 1-10 μm … in a sitting position」；「shed around one billion skin cells each day」 | https://rssl.com/insights/life-science-pharmaceuticals/cleanroom-changing-factors-measures-to-minimise-contamination | 2027-01-01 | 開頁 |

### 穿的順序

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-42a | 從頭往下穿：頭罩→無塵衣→無塵鞋 | 中研院物理所：「(1)頭罩，(2)無塵衣(頭罩下擺必須完全紮入無塵衣之衣領內)，(3)無塵鞋」；脫的時候反過來（既有 A-28） | https://www.phys.sinica.edu.tw/~qmsf/download/CleanroomRules.pdf | 2027-01-01 | 開頁 |
| FA-42b | 為什麼從頭開始：頭最會掉微粒，微粒往下掉 | MIT.nano：「We gown top --> down (hood --> suit --> boots) since the head generates most particles and because particles primarily fall downwards; we degown down --> top for similar reasons」 | https://mitnano.mit.edu/facility-updates/reviewing-mitnano-gowning-procedures | 2027-01-01 | 開頁 |
| FA-42c | 同樣順序（史丹佛），手套先戴 | 「Put on gloves, then gown up. Don the bunnysuit, working from your head down to your feet, in the following order: Hood. … Suit. … Booties.」 | https://snfguide.stanford.edu/node/13771 | 2027-01-01 | 開頁 |
| FA-42d | 業界（IBM）：面罩、手套、頭罩、連身衣、鞋套 | 「THE ORDER OF DRESSING (Donning): is Veil, Gloves, Hood, Jumpsuit, and then Booties」 | https://www.pblprojects.org/wp-content/uploads/2019/03/IBM_CleanroomGowningInstructions.pdf | 2027-01-01 | 開頁 |
| FA-42e | NNCI 教材：鞋套、髮網、口罩、頭罩、衣、靴、手套、護目鏡 | 「Shoe covers, Hair net, Face mask, Hood, Suit, Boots, Gloves, Goggles」 | 同 FA-40a | 2027-01-01 | 開頁 |
| FA-42f | 例外：楊百翰大學先穿衣服和鞋套，頭罩放最後 | 「Put on the bunnysuit.」；之後「Put on safety glasses, plastic gloves, and a paper "snood" over your mouth. Put on your hood and make sure all your hair is covered.」 | https://cleanroom.byu.edu/gowning | 2027-01-01 | 開頁 |

既有、不重查：空氣浴塵室（A-26、A-27）。台灣晶圓廠自己寫的穿衣順序查無。

### 風從上往下吹

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-43a | 乾淨空氣從天花板吹下來，從地板的孔抽走 | MKS：「laminar air flow is most often vertical with clean, filtered air introduced at the ceiling level and withdrawn through vents in the sub-floor」 | https://www.mks.com/n/cleanroom-air-delivery | 2027-01-01 | 開頁 |
| FA-43b | 同上（第二來源） | imec：「Air is usually introduced at the ceiling and flows downward in a smooth, consistant manner, known as laminar flow. This steady, uniform airflow sweeps particles out of the cleanroom through vents in the floor.」 | 同 FA-40b | 2027-01-01 | 開頁 |
| FA-43c | 真的工廠（Intel Fab 11，1999 年報導） | The Register：「The air system blows from ceiling to floor, from where the air is ducted, cleaned and re-cycled.」 | https://www.theregister.com/1999/02/28/intel_makes_the_register_sweat_3/ | 2027-01-01 | 開頁 |
| FA-44a | 天花板上一台一台的「風扇加濾網」叫 FFU | 台積電：「the fan filter unit can effectively filter tiny airborne particles」「the fan filter unit (FFU) delivering air in cleanrooms」 | https://esg.tsmc.com/en-US/articles/374 | 2027-01-01 | 開頁 |
| FA-44b | 一間無塵室有幾百到幾千台 | 維基：「FFUs, which in some cases may range from several hundred to several thousand」。規模參考：台積電換新設計，5 個廠期合計「about 44,000 fans」（同 FA-44a；是這次換的數量，不是一座廠的總數） | https://en.wikipedia.org/wiki/Fan_filter_unit | 2027-01-01 | 開頁 |
| FA-45a | 濾網有兩種：HEPA 和更密的 ULPA | imec：「the air is continuously filtered through high-efficiency particulate air (HEPA) or ultra-low penetration air (ULPA) filters」 | 同 FA-40b | 2027-01-01 | 開頁 |
| FA-45b | 濾掉多少：HEPA 99.99%（0.3 微米）、ULPA 99.999%（0.12 微米） | 維基：「HEPA filters remove particles 0.3 μm or larger at 99.99% efficiency, while ULPA filters remove particles 0.12 μm or larger at 99.999% efficiency」。MKS 寫兩種都「roughly 99.9%」 | 同 FA-44b、FA-43a | 2027-01-01 | 開頁 |

### 等級

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-46a | 數字越小越乾淨。ISO 1：每立方公尺空氣，0.1 微米以上的微粒最多 10 顆 | imec：「These cleanroom classes range from ISO Class 1 (the cleanest) to ISO Class 9 (the least clean).」「An ISO Class 1 cleanroom allows no more than 10 particles of 0.1 micrometers per cubic meter.」 | 同 FA-40b | 2027-01-01 | 開頁 |
| FA-46b | ISO 5：0.1 微米以上最多 10 萬顆；0.5 微米以上最多 3,520 顆 | Particle Measuring Systems 的表：「ISO Class 5 100 000 23 700 10 200 3 520 832」（欄位依序 0.1、0.2、0.3、0.5、1 微米以上） | https://www.news-medical.net/whitepaper/20231206/Classification-of-cleanrooms-for-the-pharmaceutical-industry.aspx | 2027-01-01 | 規格格 |
| FA-46c | ISO 5 就是以前說的 Class 100 | MKS 的表：「ISO 5 100,000 23,700 10,200 3,520 832 29 Class 100」 | 同 FA-43a | 2027-01-01 | 規格格 |
| FA-46d | 晶片廠常見 ISO 5，比城市空氣乾淨 1 萬倍 | imec：「An ISO Class 5 cleanroom, commonly used in semiconductor manufacturing」「10,000 times cleaner than the air in a typical urban environment」 | 同 FA-40b | 2027-01-01 | 開頁 |
| FA-46e | 晶片廠的範圍可以從 ISO 3 到 ISO 7 | Semiconductor Digest（約 2000 年）：「The typical cleanroom is defined as having a cleanliness level of ISO Class 3 to 7 (Class 1 to 10,000)」 | https://sst.semiconductor-digest.com/?p=44212 | 2027-01-01 | 開頁 |

### 黃光區為什麼是黃的

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-47a | 光阻怕紫外光和藍光，所以燈裡不放這些光，看起來就是黃的 | 肯塔基大學：「contains no ultraviolet or blue light in order to avoid exposing photoresists. The spectrum of light emitted by such fixtures gives virtually all such spaces a bright yellow color.」這句和維基 Photolithography 一字不差，**兩個只能算一個來源** | https://cense.engr.uky.edu/equipment/cleanroom ；https://en.wikipedia.org/wiki/Photolithography | 2027-01-01 | 開頁 |
| FA-47b | 同上（第二來源，講台積電亞利桑那廠） | 世界日報 2025-10-21：「室內以黃色照明為主，這種燈光能過濾較短波長的光線，防止光阻劑意外曝光」 | https://www.worldjournal.com/wj/story/121172/9083943 | 2027-01-01 | 開頁 |
| FA-47c | 擋掉的是 530 奈米以下的光 | 中時 2026-05-25（巴斯夫）：「傳統黃色螢光燈透過阻隔 530nm 以下的短波來保護敏感製程」。既有 A-08 摘要寫 500 奈米 | https://wantrich.chinatimes.com/news/20260525900343-420101 | 2027-01-01 | 開頁 |

### 誰在這裡上班

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-48a | 設備工程師：顧機台，不讓它停。製程工程師：調機台設定，想辦法提高良率 | 104 職場力：「半導體設備工程師 ：專職維護與操作生產設備，確保機台穩定運作，避免停機」「半導體製程工程師 ：掌控整條生產流程，優化機台的設定，思考如何提升良率。」另有既有 L-30 到 L-33 | https://blog.104.com.tw/icdesign-process-equipment-engineer/ | 2027-01-01 | 開頁＋既有 |
| FA-48b | 技術員：裝卸晶圓、看機台數字、清洗、記錄 | O*NET：「Monitor operation and adjust controls of processing machines and equipment」「Clean semiconductor wafers using cleaning equipment」；台積電光罩技術員見 FA-08 | https://www.onetonline.org/link/summary/51-9141.00 | 2027-01-01 | 開頁 |
| FA-48c | 廠務：顧空調、水、電、氣，讓無塵室一直乾淨 | 環球晶圓中德：「執行廠務系統運轉與維護作業」；104 職場力（洋基工程）：「電力如何穩定供應？無塵室的溫度、濕度與潔淨度如何維持？製程所需的純水、氣體與化學品，如何安全送到正確的位置？」（後者是蓋廠的工程公司） | FA-22c 的網址；https://blog.104.com.tw/yankey/ | 2027-01-01 | 開頁 |
| FA-48d | 搬運系統工程師：裝天車、調天車、找塞車的地方 | 台積電徵才：「Responsible for the installation of automated equipment, assembly of power systems, equipment tuning, testing, and trouble shooting」「Analysis and optimize AMHS transportation bottleneck」。只有這一個來源 | https://careers.tsmc.com/zh_TW/careers/JobDetail/AMHS-Installation-Engineer/16660 | 2027-01-01 | 開頁 |

## 六、設備「天車與晶圓盒」

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FA-50a | 天車（OHT）沿著天花板的軌道搬晶圓盒（FOUP），自己跑 | 三星：「These autonomous vehicles, gliding along ceiling-mounted tracks, are responsible for the rapid and precise delivery of wafers, housed in specialized pods called FOUPs」 | https://news.samsungsemiconductor.com/global/the-invisible-highways-tracing-the-journey-inside-a-semiconductor-fab/ | 2027-01-01 | 開頁 |
| FA-50b | 同上（第二來源） | SK 海力士：「공장 천장에 설치된 레일을 따라 FOUP(Front Opening Unified Pod)에 담긴 웨이퍼를 생산 공정별 제조 설비에 운반하는 역할을 담당합니다」（沿工廠天花板的軌道，把 FOUP 裡的晶圓送到各製程的設備） | https://news.skhynix.co.kr/carrying-wafers/ | 2027-01-01 | 開頁 |
| FA-50c | 用皮帶把盒子吊上吊下 | 村田：「It utilizes a belt-driven hoisting mechanism to carry FOUPs」。夾住盒頂凸緣是既有 R-OHT1、R-OHT2 | https://www.muratec-usa.com/product-lines/cleanroom-transport-systems | 2027-01-01 | 開頁＋既有 |
| FA-51a | 一盒裝 25 片 | Digital Today：「A FOUP is a carrier that holds 25 wafers」 | https://www.digitaltoday.co.kr/en/view/4405/semiconductor-wafer-carrier-foup-emerges-as-key-component-in-hbm-era | 2027-01-01 | 開頁 |
| FA-51b | 裝滿 25 片重 7 到 9 公斤；也有 13 格的盒子 | 維基：「The weight of a fully loaded 25 wafer FOUP is between 7 and 9 kilograms」「13 slot FOUPs」（既有 A-09、N29） | https://en.wikipedia.org/wiki/FOUP | 2027-01-01 | 開頁＋既有 |
| FA-52a | 盒裡可以充氮氣，把濕度從 45% 壓到 5%，免得晶圓長氧化膜 | 「N2 Purge that injects nitrogen into FOUPs to lower humidity from 45 percent to 5 percent」「If humidity inside a FOUP is high, an oxide film can form on the wafer surface」 | 同 FA-51a | 2027-01-01 | 開頁 |
| FA-52b | 充氮氣，或充乾淨的乾空氣 | 專利：「A cleaning gas, such as nitrogen gas (N2) or clean dry air (CDA), can be introduced into the interior volume 116 of the FOUP」 | https://patents.google.com/patent/US12051609B2/en | 2027-01-01 | 開頁 |
| FA-52c | 在哪裡充：放在存放架上，或靠在機台上的時候。沒有來源說每一盒一路都在充 | 維基：「FOUPs can be purged inside a FOUP stocker or at the equipment accessing the FOUP.」；大福的產品列有「nitrogen purge storage systems」 | 同 FA-51b；https://www.daifuku.com/solution/cleanroom/ | 2027-01-01 | 開頁 |
| FA-53a | 直線平均每秒 5 公尺（時速 18 公里），彎道每秒 1 公尺 | 三星台灣新聞室：「沿著直線軌道行進時，OHT車輛的平均行駛速度可達每秒5公尺(時速18公里)；彎道的平均速度則為每秒1公尺(時速3.6公里)」 | https://news.samsung.com/tw/%e8%87%aa%e9%a7%95%e8%bb%8a%e5%a6%82%e4%bd%95%e5%9c%a8%e4%b8%89%e6%98%9f%e5%8d%8a%e5%b0%8e%e9%ab%94%e7%94%9f%e7%94%a2%e7%b7%9a%e7%a9%bf%e6%a2%ad%e8%87%aa%e5%a6%82 | 2027-01-01 | 開頁 |
| FA-53b | 同樣的數字，但可能同源 | 模擬研討會論文（2022）表 1：「Stright Speed 5.0m/s Curve Speed 1.0m/s」，資料來自「'S' company in Korea」；亞洲經濟：「The speed is fast at 5 meters per second」（同篇講三星） | https://informs-sim.org/wsc22papers/339.pdf ；https://www.asiae.co.kr/en/article/2023020601115719602 | 2027-01-01 | 規格格＋開頁 |
| FA-53c | 別的系統比較慢：每秒 3.3 到 4.2 公尺 | 模擬研討會論文（2017）：「Max speed (meter/second) 3.33」（規格格）。摘要：村田 Sky RAV 每分鐘 722 英尺（重算約每秒 3.7 公尺）；第三方網站寫大福「up to 250 m/min」（重算約每秒 4.2 公尺，該站自註不是原廠給的） | https://www.informs-sim.org/wsc17papers/includes/files/301.pdf | 2027-01-01 | 規格格＋摘要＋重算 |
| FA-54a | 一座大廠約 1,850 台（三星平澤 P1） | 亞洲經濟：「Samsung Electronics’ Pyeongtaek Campus Line 1 (P1) reportedly has about 1,850 OHT units」 | https://www.asiae.co.kr/en/article/2023020601115719602 | 2027-01-01 | 開頁 |
| FA-54b | 大廠超過 2,000 台 | 模擬研討會論文：「a massive FAB with more than 1,000 pieces of equipment and over 2,000 overhead hoist transports (OHT)」；另一篇：「most semiconductor fabs now operate thousands of OHT vehicles」 | https://informs-sim.org/wsc22papers/339.pdf ；https://www.informs-sim.org/wsc22papers/337.pdf | 2027-01-01 | 開頁 |
| FA-55a | 一台一天跑約 100 公里 | 三星：「A single OHT vehicle travels approximately 100 kilometers per day」 | 同 FA-50a | 2027-01-01 | 開頁 |
| FA-55b | 台積電：全廠區的天車一天加起來可以繞地球 20 圈 | 世界日報：「台積電2021年時透露，當時廠區內的天車一天行走的距離，就可以繞地球20圈」（全部加起來，和 FA-55a 的一台不同） | https://www.worldjournal.com/wj/story/121172/9083943 | 2027-01-01 | 開頁 |
| FA-56 | 一座廠的軌道總長 | **查無**。見缺口 | — | 2027-01-01 | — |
| FA-57a | 誰做：村田機械、大福（日本） | 世界日報：「村田一度獨霸台積電天車供應商寶座，其後日商大福加入分食OHT市場」。原廠頁：村田「Muratec's automated material handling systems for semiconductor fab maximizes inter-process transport efficiency through overhead transport」；大福「Daifuku provides cleanroom AMHSs … that automate semiconductor and flat panel production」 | https://www.worldjournal.com/wj/story/121172/9083944 ；https://www.muratec.net/cfa/ ；https://www.daifuku.com/solution/cleanroom/ | 2027-01-01 | 開頁 |
| FA-57b | 韓國：三星用自家子公司 SEMES 的 | 亞洲經濟：「Samsung Electronics uses OHTs made by its subsidiary Semes. For example, all OHTs in Pyeongtaek Campus P1 are supplied by Semes.」 | 同 FA-54a | 2027-01-01 | 開頁 |
| FA-57c | 台灣：盟立 | 世界日報：「台灣半導體自動化設備大廠盟立是關鍵供應商之一」（講台積電美國廠）；盟立官網產品列有「OHT 空中走行式無人搬運車」 | 同 FA-57a；https://www.mirle.com.tw/ | 2027-01-01 | 開頁 |


## 七、每一項有幾個獨立來源

只數這次打開過的頁，加上既有證據檔裡打開過的。摘要不算。

| 項目 | 獨立來源數 | 夠不夠（2 個以上） |
|---|---|---|
| 設計流程的順序 | 2 | 夠 |
| DRC、LVS 是什麼 | 2 | 夠 |
| 下線就是把設計檔交給晶圓廠 | 2 | 夠 |
| 設計檔變光罩的順序 | 3 | 夠 |
| 越先進光罩越多（到 7 奈米為止） | 2 | 夠 |
| 5 奈米比 7 奈米少 | 1 | 不足 |
| 3 奈米約 20 到 25 層用 EUV | 2 | 夠 |
| 數位設計做什麼 | 2 | 夠 |
| 類比設計做什麼 | 1 | 不足 |
| 佈局做什麼 | 2 | 夠 |
| 光罩廠的人做什麼 | 1（台積電） | 不足 |
| 光罩寫入機用電子束畫 | 2 | 夠 |
| 寫一片大約 8 到 12 小時 | 2 | 夠 |
| 多電子束約 25 到 26 萬道 | 2 | 夠 |
| 寫入機誰做 | 3 | 夠 |
| 台積電自己做光罩 | 2 | 夠 |
| 台灣光罩 | 2 | 夠 |
| 中華科盛德光罩 | 1 | 不足 |
| Photronics 和 DNP 的台灣廠 | 0（只有摘要） | 不足 |
| 石英變粗矽 | 2 | 夠 |
| 粗矽變多晶矽 | 2 | 夠 |
| 磨、切、拋光 | 3 | 夠 |
| 12 吋厚 775 微米 | 2 | 夠 |
| 長晶的人做什麼 | 2 | 夠 |
| 矽晶圓廠工程師做什麼 | 1（環球晶圓） | 不足 |
| 台灣三大矽晶圓廠 | 2 | 夠 |
| 環球晶圓在竹科 | 1 | 不足 |
| 台勝科在麥寮 | 2 | 夠 |
| 合晶在龍潭、二林 | 1 | 不足 |
| 晶種邊轉邊往上拉 | 3 | 夠 |
| 矽的熔點 1,414°C | 2 | 夠 |
| 做一根要多久 | 2，但兩家不一樣 | 夠，但沒有一致的數字 |
| 晶棒好幾百公斤 | 2 | 夠 |
| 晶棒最長約 2 公尺 | 1（維基和 averroes 可能互抄） | 不足 |
| 長晶爐誰做 | 各 1（都是自述） | 不足 |
| 無塵衣保護房間，不是保護人 | 2 | 夠 |
| 人坐著也掉微粒 | 2，數字不同 | 夠 |
| 從頭往下穿 | 3 以上 | 夠 |
| 風從上往下吹 | 3 | 夠 |
| 天花板上的 FFU | 2 | 夠 |
| HEPA 和 ULPA 兩種濾網 | 3 | 夠 |
| ISO 1、ISO 5 的數字 | 3 | 夠 |
| 黃光區為什麼黃 | 2 | 夠 |
| 設備、製程工程師做什麼 | 2（含既有） | 夠 |
| 技術員做什麼 | 2 | 夠 |
| 廠務做什麼 | 2 | 夠 |
| 搬運系統工程師做什麼 | 1（台積電） | 不足 |
| 天車在天花板搬晶圓盒 | 2 以上 | 夠 |
| 一盒 25 片 | 2 | 夠 |
| 盒裡充氮氣或乾空氣 | 2 | 夠 |
| 直線每秒 5 公尺 | 1（其他可能同源） | 不足 |
| 一座大廠約兩千台 | 2 | 夠 |
| 一台一天約 100 公里 | 1（三星） | 不足 |
| 天車誰做：村田、大福 | 2 以上 | 夠 |
| 天車誰做：盟立 | 2 | 夠 |
| 天車誰做：SEMES | 1 | 不足 |
| 軌道總長 | 0 | 不足 |

合計 57 項：42 項有兩個以上，15 項不足。

## 八、缺口

| 沒查到或不夠 | 試過的路 |
|---|---|
| 一座廠的天車軌道總長 | 中、英、韓文搜尋台積電、聯電、力積電、美光、三星、Intel、SK 海力士；三星和 SK 海力士的新聞室、兩篇模擬論文。只有「一台一天跑多遠」，沒有軌道長度 |
| 台積電一座廠有幾台天車、跑多快 | 搜尋中文媒體；有「一天繞地球 20 圈」，沒有台數和速度 |
| 天車速度的第二個獨立來源 | 村田頁沒有速度；materialhandling247 403；大福頁沒有速度 |
| 台積電無塵室是幾級 | 搜尋、台積電 ESG 頁。查無現在的官方說法 |
| 台灣晶圓廠自己寫的穿衣順序 | 只有中研院（研究單位）；台積電供應商手冊的連結打開是空頁 |
| 12 吋晶棒做一根的完整時間表 | Siltronic、PVA TePla、Linton、Fraunhofer、averroes；uptogo 403；專利 US6406981 503。環球晶圓和台勝科沒有公開數字 |
| 台灣矽晶圓廠用誰的長晶爐 | 沒有找到 |
| 長晶爐其他廠家（Ferrotec、三菱、S-TECH） | 搜尋沒有官方頁；Linton 在 SEMI 的頁 403；PVA TePla 型錄 403 |
| 7、5、3 奈米光罩片數的原廠數字 | 晶圓廠沒有公開。WikiChip 兩次連不上；semiconductorx 自稱估計 |
| NuFlare 新機寫一片的時間 | SPIE 頁是空白，只有摘要 |
| Photronics 和 DNP 台灣廠的原句 | 美國證管會網站拒絕自動工具 |
| 中華科盛德、合晶廠址、SEMES 的第二來源 | 這次只找到一個，沒有再往下找 |
| 類比設計、光罩工程師、搬運系統工程師的第二來源 | 104、1111 的職缺頁多半 403；cake.me 403 |
| 光罩寫入機裡面長什麼樣 | 既有缺口（evidence_art 第 285 行），這次沒有新的 |
