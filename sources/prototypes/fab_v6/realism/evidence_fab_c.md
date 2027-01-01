# S1 證據包：測試和封裝一站、探針台、切割機、四個人看同一張晶圓圖（2027-01-01）

只寫找到什麼，不判對錯，不建議用哪一句。已有的證據不重查，只寫指向哪裡。編號 FC-01 起。

**證據層級**

- 開頁：抓到原頁或 PDF，在原文裡找到那一句。
- 開頁（工具摘句）：頁面由網頁工具讀取，引文是工具摘出來的，S1 沒有在原始檔裡逐字比對。
- 規格格：原廠頁的數值格。這份沒有用到。
- 摘要：只看到搜尋結果整理的摘錄，原頁沒打開或打不開。不能當原句引用。
- 既有：前面的證據檔查過，這次沒有重開。
- 推論：S1 把兩筆資料放在一起看，原文沒有直接這樣說。

查看日期沒有另外寫的，都是 2027-01-01。

**來源之間對不起來的地方（先看）**

| 項目 | 兩邊的原句 |
|---|---|
| 磨薄和切割誰先 | 一般是先磨再切（FC-01、FC-02）。也有反過來的：DISCO 寫「DBG reverses the usual process of fully dicing the wafer after grinding」，先切一半深，再磨到分開（FC-03） |
| 切之前一定先測嗎 | TI、數位時代都寫封裝前先測（FC-05）。維基寫良率很高時「the wafer testing step can be skipped altogether」（既有，guide_b §11） |
| 一張探針卡幾根針 | 同樣是測 300 mm 記憶體晶圓：2002 年「as many as 11,000 probes」；2020 年「more than 150,000 probes per card」；另一篇舉例 12 萬根（FC-14）。邏輯晶片的針數，只有財經媒體的籠統說法 |
| 切溝多寬 | DISCO 寫最細的刀可以切出 10 µm；德州農工寫 35 µm 的刀切出 45 到 55 µm；亞伯達大學寫「10s to 100s of µm」（FC-21、FC-22） |
| 台灣封測占全球多少 | 48%（TVBS，沒寫出處）；46.2%（TechSearch，2023 年，只算前 20 名）；42%（IDC 對 2029 年的預測）（FC-10） |
| 日月光占多少 | 「前十名占比近 45%」（科技新報、數位時代，TrendForce）。同一份資料，有英文部落格寫成「44.6% market share」，漏掉「前十名」。TVBS 寫全球 3 成以上（FC-11） |
| 邊緣一圈壞，是哪一站 | 印度理工教材舉研磨和鍍銅；Rutgers 等校論文寫「uneven polishing or edge-die effects」；檢測軟體公司寫沉積和蝕刻（FC-43）。沒有單一答案 |
| 中央一團壞，是哪一站 | 論文寫「chemical stains or mechanical equipment faults」；檢測軟體公司寫塗佈旋轉不均或腔體中央的影響（FC-44） |
| 單看合格就好嗎 | AEC-Q001 說偏離群體的要拿掉；業界文章也寫有人「don't believe in it」，還有文章說只靠這一招已經不夠（FC-55、FC-57） |

## 一、站八：測試和封裝

### 順序

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| FC-01 | 針測 → 切割 → 黏晶 → 打線 → 封膠 → 成品測試 | TI 原廠頁依序列出：「Wafer probing」「Wafer bumping」「Front of line」「End of line」「Test」。前段內容：「wafer saw, die attach, wire bonding and molding」。第二來源：切割 → 黏晶 → 打線的順序見 FC-02 的論文；四大階段見既有 guide_a §11（瑞薩） | https://www.ti.com/about-ti/manufacturing/assembly-test.html | 開頁 |
| FC-02 | 切割前先從背面磨薄；切完才黏上去，再打線 | 論文：「Wafer back grinding removes material from the backside of a wafer to a desired final target thickness.」「Die attachment is performed after the dicing step in order to fix an IC onto a substrate」（PDF 是雙欄，S1 依欄接回）。維基：「The backsides of the wafers are thus ground prior to wafer dicing」「Wafers thinned down to 75–50 μm are common today.」 | https://arxiv.org/pdf/2206.07481 ；https://en.wikipedia.org/wiki/Wafer_backgrinding | 開頁 |
| FC-03 | 例外：先切一半，再磨薄，磨到就分開 | 「DBG reverses the usual process of fully dicing the wafer after grinding. In DBG, first the wafer is half-cut with a special dicing saw. Then, die singulation occurs when the wafer is thinned below the level of this cut.」Hamamatsu 也有同類做法 SDBG，用在 50 µm 以下的超薄晶片 | https://disco.co.jp/eg/solution/library/dbg/dbg_process.html ；https://www.hamamatsu.com/jp/en/product/lasers/laser-related-products/stealth-dicing-technology.html | 開頁 |
| FC-04 | 中文的流程名稱：研磨、貼片上框、切割、黏晶 | 鉅亨號個人文章，流程依序：「晶圓研磨（Wafer Grinding）」「Wafer Mount」「Wafer Saw」「Die Attach」。作者身分不明，只能當用語參考 | https://hao.cnyes.com/post/85824 | 開頁 |
| FC-05 | 先測再包，壞的不必花錢包 | TI：「The probe process conducts electrical tests on individual chips to test for functionality and performance so that only the good dies proceed to packaging. This results in reduced waste and improved yield.」數位時代：「透過測試，能夠提早淘汰不良晶粒，避免封裝後才發現瑕疵，減少封裝浪費與成本」 | 同 FC-01；https://www.bnext.com.tw/article/84752/probe-card | 開頁 |
| FC-06 | 測試結果也會回頭告訴前面的站 | 數位時代：「測試結果也能回饋給前段製程，協助修正參數、提高良率。」美光測試職缺：「Improve probe test strategies to enhance quality, yield, and process feedback」 | 同 FC-05；https://builtin.com/job/dram-product-engineer-media-health-probe/9393682 | 開頁 |
| FC-07 | 外殼的工作：保護、接電、散熱 | 科技新報：「保護晶片、把訊號和電力可靠地「接出去」、建立良好的散熱路徑」。獨立來源見既有 K-095、guide_b §11 | https://technews.tw/2025/08/18/what-is-packing/ | 開頁＋既有 |
| FC-08 | 包好再測一次，合格才出貨 | TI：「The final test includes an inspection that verifies the electrical performance and reliability of each device. This stage is followed by shipment of the qualified products to customers.」1111 產經新聞（京元電子）：「一顆晶片封裝完成，還不能直接出貨，它得先通過測試這一關：電性對不對、功能正不正常、極端溫度下撐不撐得住」 | 同 FC-01；https://www.1111.com.tw/news/jobns/168746 | 開頁 |
| FC-09 | 壞的不再點墨水，改存成一張晶圓圖，黏晶機照圖只拿好的 | 「today this information is stored in a file, named a wafermap. This wafermap is then sent to the die attachment process which then only selects good dies.」（前半句既有 K-088） | https://en.wikipedia.org/wiki/Wafer_testing | 開頁 |

既有、不重查：四大階段、成品測試（guide_a §11，瑞薩）；切割前針測、可跳過的例外（guide_b §11、K-087）；車用要測的溫度（K-006、K-089）。

### 台灣的位置

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| FC-10 | 台灣的委外封測全球第一，占四成多 | TVBS（2026-02）：「The island controls 48% of the global OSAT market, employs over 130,000 skilled workers, and is home to five of the world's top ten OSAT companies.」（沒寫出處）。財報狗引 TechSearch：「2023 年，全球前 20 名的 OSAT 市場中，台灣以 46.2% 的市場佔有率位居全球第一」。數位時代引 IDC：「以2029年市占來看，台灣以42%居首，其次是中國33%」（預測） | https://news.tvbs.com.tw/english/3121502 ；https://statementdog.com/news/7648 ；https://www.bnext.com.tw/article/85426/idc-2025-semiconductor-predict | 開頁 |
| FC-11 | 世界最大的封測公司是台灣的日月光 | 駐新加坡代表處刊物（2024-01）：「The global top two OSAT companies are Taiwan's Advanced Semiconductor Engineering (ASE) Technology Holding and US-headquartered Amkor Technology.」科技新報：「2024年全球前十大封測廠合計營收為415.6億美元」「營收185.4億美元，前十名占比近45%」。TVBS：「占全球市場3成以上」（2025 年） | https://www.roc-taiwan.org/uploads/sites/86/2024/01/2024-January-Issue_compressed.pdf ；https://technews.tw/2025/05/13/2024-osat-top10/ ；https://news.tvbs.com.tw/tech/3121552 | 開頁 |
| FC-12 | 中國廠追得很快 | 科技新報：「長電科技和天水華天等中國封測廠營收皆呈雙位數成長」。DIGITIMES：「Taiwan continues to dominate the global outsourced semiconductor assembly and test (OSAT) market, but China is catch…」（付費牆切斷） | 同 FC-11；https://apps.digitimes.com/news/a20250723PD231/osat-taiwan-market-2024-market-share.html | 開頁 |

註：OSAT 只算「接別人的單來封裝測試」的公司。台積電、英特爾、三星自己做的封裝不在裡面（FC-11 第一個來源有分這兩種）。

### 誰在上班

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| FC-13a | 測試廠裡有哪些人 | 「工作涵蓋測試工程、產品分析、設備、資訊、製造、品質和廠務」「設備和廠務團隊則維持生產環境穩定，機台不能停、環境不能亂」；同頁職缺寫「生產工程師(常日/輪班,竹南)」「產品工程師(輪班,竹南)」 | https://www.1111.com.tw/news/jobns/168746 | 開頁 |
| FC-13b | 技術員把晶圓一批一批放上機台 | 「On a manufacturing test floor, technicians and operators insert wafer lots (typically 25 wafers), or packaged unit lots, into test cells.」美光技術員職缺：「responsible for processing wafers for testing with speed and accuracy」 | https://semiengineering.com/managing-wafer-retest ；https://builtin.com/job/probe-manufacturing-technician/9256266 （已下架） | 開頁 |
| FC-13c | 封裝廠的設備技術師：清潔保養、改機、日夜輪調、穿全套無塵服 | 力成覆晶封裝職缺（104），只看到摘要 | https://www.104.com.tw/job/similar/8uckc?page=3 | 摘要 |

## 二、探針台

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| FC-14 | 一張卡從一萬多根到十幾萬根（記憶體，300 mm） | 2002：「With as many as 11,000 probes, the PH150 probe card…」。2020：「enabling more than 150,000 probes per card at 1Z and 1α tech nodes」。2021 簡報：「fit all ~160,000 probes into the 300mm active area」。舉例：「a one touch DRAM whole wafer probe card in which 120,000 probes touchdown on 120,000 pads, all at the same time」 | https://www.formfactor.com/press-release/formfactor-first-to-introduce-six-touchdown-probe-card-to-test-300mm-dram-wafers/ ；https://www.formfactor.com/press-release/new-smartmatrix-3000xp-probe-card-lowers-dram-test-costs-by-more-than-25/ ；https://www.swtest.org/library/2021proc/pdf/w04_02_ceremuga_swtest_2021.pdf ；https://semiengineering.com/managing-wafer-retest | 開頁 |
| FC-15 | 針碰到接點，通電，看反應 | 維基：「The wafer prober brings an array of microscopic needles or probes called a probe card into electrical contact with the wafer」。股感：「測試機台會把探針卡壓在整片晶圓上，讓每根探針對準晶片上的接點，通電、量測、判讀。」 | https://en.wikipedia.org/wiki/Wafer_testing ；https://www.stockfeel.com.tw/?p=276053 | 開頁 |
| FC-16 | 測完這一格，機台移到下一格 | 「After each test the prober moves the wafer to the next testing location.」（既有 V16-a）。一次測幾顆、一片要碰幾次，見 QD-38 到 QD-40 | 同上 | 既有 |
| FC-17 | 接點很小，總壓力很大 | 「These pads are 40 by 50 microns square or smaller.」同段舉 12 萬根針：「creating about 450 kgs of force (i.e., 1 to 2 grams of force per probe tip)」。FormFactor 簡報也出現「450kg chuck force」 | https://semiengineering.com/managing-wafer-retest ；https://www.swtest.org/library/2021proc/pdf/w04_02_ceremuga_swtest_2021.pdf | 開頁 |
| FC-18 | 針會越用越髒，要常常清 | SWTest 2007 教學：「all types of probes generate, accumulate, and pick up debris to some extent」。「requires a clean of the probe tips after Y number touchdowns, where Y can range from 20 to 100 touchdowns」。數位時代：壽命「通常在約為一百萬次左右」 | https://www.swtest.org/swtw_library/2007proc/PDF/T00_01_Broz_SWTW2007.pdf ；https://semiengineering.com/managing-wafer-retest ；https://www.bnext.com.tw/article/84752/probe-card | 開頁 |
| FC-19 | 誰做探針台：日本東京威力科創、東京精密 | TEL：「Prexa™ Wafer Prober　The latest fully automated 300mm wafer prober.」東京精密型錄：「AP3000/AP3000e is a next-generation ultra-high-performance probing machine」。第三方佐證：FormFactor 新聞稿列出支援的探針台「models from Accretech, Electroglas and Tokyo Electron」 | https://www.tel.com/product/ ；https://www.accretech.com/en/assets/companyprofile_E_1.pdf ；同 FC-14 第一個 | 開頁 |
| FC-20 | 誰做探針卡：美國 FormFactor、台灣旺矽等 | FormFactor 自稱「the world's leading provider of advanced wafer probe cards」（2002）。數位時代稱旺矽、精測、穎崴為「探針卡三雄」。旺矽官網首頁列有「Probe Card」，也做工程用的探針系統（TS3000-DS） | 同 FC-14；同 FC-18 第三個；https://www.mpi-corporation.com/ | 開頁 |

註：「探針台」（搬晶圓、對準的機台）和「探針卡」（有針的那張板子）是兩種東西，做的公司也不同。沒有找到量產探針台的市占數字（都在付費報告裡）。

## 三、切割機

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| FC-21 | 刀很薄：約 15 到 40 微米，最薄 10 微米 | K&S 刀具型錄建議表：切割道 50 µm 用 15 到 20 µm 的刀；89 到 102 µm 用 35 到 41 µm。DISCO：「Ultrathin 10 µm hub blade」「This is an extremely thin blade compared to 20 to 40 µm blades」 | https://mfc.arizona.edu/sites/default/files/2022-02/kulicke_soffa_blade_information.pdf （亞利桑那大學轉存）；https://disco.co.jp/eg/products/blade/zhzz.html | 開頁 |
| FC-22 | 切溝比刀寬一點 | 德州農工大學：「For silicon samples using a 35 µm blade, the expected Kerf width is approximately 45-55 µm.」DISCO：「The ZHZZ series can produce a 10 µm kerf.」亞伯達大學：「typical blade kerfs of 10s to 100s of µm」 | https://aggiefab.tamu.edu/wp-content/uploads/2025/04/Operation-Spec-Disco-DAD3241-RevC2.pdf ；同 FC-21 第二個；https://www.nanofab.ualberta.ca/stealth-dicing-now-at-the-nanofab/ | 開頁 |
| FC-23 | 一邊切一邊沖水：降溫、把粉末沖走 | 南加大操作說明：「Press the Cutting Water button to turn cutting water on.」刀具廠 ADT 講義：水量「Too low - does not provide effective cooling」；加了添加劑「Better washing of dicing dust」。紐約市大：「press CUT WATER key to stop DI water from being wasted」（用的是去離子水） | https://nanofab.usc.edu/files/2023/08/Disco-Dicing-Saw-SOP-v2.pdf ；https://wiki.nanofab.ucsb.edu/w/images/e/e2/ADT-Blade-Part2.pdf （加州大學聖塔芭芭拉分校轉存）；https://asrc.gc.cuny.edu/wp-content/uploads/media/facilities/facilities-demo/nanofabrication/user-resources/instrument-policies-procedures/Dicing-Saw-SOP.pdf | 開頁 |
| FC-24 | 刀轉得很快：每分鐘三萬轉左右 | DISCO 測試條件：「Spindle revolution 30,000 min -1」。ADT 講義：2 吋刀「30-40Krpm」。維基「30,000 RPM」（既有，guide_b C36） | https://www.disco.co.jp/eg/products/blade/zh05.html ；同 FC-23 第二個 | 開頁 |
| FC-25 | 隱形切割：雷射聚焦在晶圓裡面，再把膠膜拉開 | DISCO：「forms a modified layer in the workpiece by focusing a laser inside the workpiece, and then a tape expander is used to separate the die」。亞伯達大學：「stealth dicing is more akin to "controlled cleaving" than sawing」 | https://disco.co.jp/eg/solution/library/laser/stealth.html ；同 FC-22 第三個 | 開頁 |
| FC-26 | 隱形切割不用水，幾乎沒有切溝 | Hamamatsu：「completely dry process」「no kerf loss」。DISCO：「It is a dry process that does not require cleaning」。亞伯達大學：「next to no material being removed from the dicing street (kerf loss)」 | 同 FC-03 第二個；同 FC-25 | 開頁 |
| FC-27 | 誰做切割機：日本 DISCO 最大，還有東京精密 | DIGITIMES（2024-01）：「Japan's Disco Corp, with its 70-80% share of the global wafer cutting and grinding equipment market」（切割和研磨合計，沒寫出處）。SemiAnalysis：「DISCO holds leading market share in the production of wafer grinders, grinding wheels, wafer dicing saws, laser saws」。東京精密型錄有「Fully Automatic Dicing Machines」和雷射切割機。維基寫兩家合計約 90%，標了缺出處 | https://apps.digitimes.com/news/a20240110PD201.html ；https://newsletter.semianalysis.com/p/disco-corporation-the-world-leader ；同 FC-19 第二個；https://en.wikipedia.org/wiki/Dicing_saw | 開頁 |
| FC-28 | 隱形切割的專利在 Hamamatsu 手上，DISCO 是合作夥伴 | 「DISCO is an alliance partner * of Hamamatsu Photonics, which owns the portfolio of patents for Stealth Dicing technology.」 | 同 FC-25 第一個 | 開頁 |

既有、不重查：晶圓貼在膠膜上、外面有金屬框、刀稍微切進膠膜（guide_b C36）。

## 四、四個人看同一張晶圓圖

### 先講這張圖

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| FC-29 | 壞點聚在一起，多半有原因；零星散開的，比較像隨機 | 「These spatial patterns like center, zone, or donut, wherein defective chips "cluster" to form distinct shapes are referred to as systematic patterns since they correspond to an assignable root cause. In contrast, randomly scattered defective chips … are called random patterns」。橡樹嶺國家實驗室也用圖樣分類找原因（只看摘要頁）。印度理工：多片同樣圖樣，「it indicates that some process shows non uniform behavior」 | https://ar5iv.labs.arxiv.org/html/2006.13824 （Rutgers、多倫多、柏克萊、德州農工）；https://www.osti.gov/biblio/3922 ；https://archive.nptel.ac.in/content/storage2/courses/103106075/Courses/Lecture37.html | 開頁 |
| FC-30 | 圖只說哪裡壞，沒說為什麼壞 | 檢測軟體公司：「A bin map shows electrical outcome, not physical cause.」印度理工：「Many such hypothesis are possible, since the number of processes for making the chip is large.」 | https://averroes.ai/blog/wafer-probe-test ；同 FC-29 第三個 | 開頁（工具摘句）＋開頁 |

### 1. 測試工程師

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| FC-31 | 先分清楚：是晶片壞，還是測試這一端有問題 | 「test factories can proactively manage the wafer test process to promptly identify yield issues and quickly determine if it's a product or wafer test cell issue」「Yield issues can point to bad probe cards, test plan setup problems, or device stability issues」。專利 US9435847：「a test machine probably has a false judgement due to a setting error of the test machine」「misuse of the probe card or damage of the probe card」 | https://semiengineering.com/managing-wafer-retest ；https://patents.google.com/patent/US9435847B2/en | 開頁；專利是開頁（工具摘句） |
| FC-32 | 重測有用的時機：問題在測試這端 | 「Retest is valid and beneficial if it is related to a test setup problem, but not if the device is actually bad」（PDF Solutions 主管受訪）。專利 US7453261：找到壞的針位後，「retesting selected semiconductor dies of a wafer with a different probe, or retesting an entire wafer」 | 同 FC-31 第一個；https://patents.google.com/patent/US7453261B1/en | 開頁 |
| FC-33 | 換一個零件試試，看問題跟著誰走 | 「Swap sockets or instruments across sites, and watch whether the error follows the hardware or stays with the location.」換探針重測見 FC-32 專利 | https://semiengineering.com/when-the-test-cell-lies/ | 開頁 |
| FC-34 | 針造成的壞點，會照著針走的步伐重複 | 「At probe, regular patterns of failures can show up clearly in the wafer map」「The exact pattern will depend on the probe stepping pattern, but it is often apparent to the human eye.」（同一段話既有 U8-06）。US7453261：比較各針位的壞率，差太多就判定那個針位有問題 | 同 FC-33；同 FC-32 第二個 | 開頁 |
| FC-35 | 針尖的髒東西，會讓好晶片被測成壞的 | US7202683：「may be interpreted by the test apparatus as a failure of the die under test even though the die is functioning correctly」（既有 U8-06）。「Dirt increases contact resistance (CRES), which adversely impacts retest rate, yield and equipment up time.」 | https://patents.google.com/patent/US7202683B2/en ；https://semiengineering.com/cleaning-up-during-ic-test | 開頁 |
| FC-36 | 平常的工作：寫測試程式、分析數據、處理異常 | 美光：「Develop, modify, and debug probe programs」「Analyze probe and test data to debug failures and identify root causes」。京元電子：「測試工程師要理解產品特性、分析數據、處理異常，從一堆數字裡找出問題出在哪」 | https://builtin.com/job/dram-product-engineer-media-health-probe/9393682 ；https://www.1111.com.tw/news/jobns/168746 | 開頁 |

註：FC-31 第一個來源同時寫，探針卡出問題時由「test floor operator/technician」去查。美光那則的職稱是 DRAM Product Engineer，不是 test engineer。

### 2. 設備工程師

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| FC-37 | 平常的工作：排保養、修故障、盯機台表現 | 美光維吉尼亞廠：「scheduling and performing preventative maintenance, and using mechanical, electronic, and software skills to diagnose and resolve equipment issues」。三星奧斯汀：「Author preventive-maintenance schedules based on usage hours, manufacturer recommendations, and failure-mode analyses」「Perform root-cause investigations for abnormal equipment failures」 | https://www.builtinboston.com/job/equipment-engineer/12095865 ；https://www.dice.com/job-detail/71f7d266-0f70-4b2c-bfd3-53a3e47932b1 | 開頁 |
| FC-38 | 也要讓同型的腔體表現一樣、減少缺陷、提早通報良率損失 | 美光同一則：「Developing new methods and techniques to reduce defectivity.」「Assisting Process Owners with chamber matching.」「Communicate proactively regarding potential yield loss, excursions, defects, tool restrictions, or output loss」。三星德州：查缺陷來自機台零件、管線還是環境（摘要，開頁時職缺內容已撤） | 同上；https://www.dice.com/job-detail/8042b006-3ffc-4922-8813-88ebe0e60ce1 | 開頁；三星是摘要 |
| FC-39 | 好幾片都壞在同一個位置，先懷疑晶圓台髒了 | 既有 W-42、W-45：「If focus spots are detected at a consistent location on several wafers, the wafer chuck is likely contaminated and must be cleaned.」 | 見 evidence_warn 第 6 節（ASML 專利 EP1457828、美光專利 US7370659） | 既有 |
| FC-40 | 刮痕的位置和弧度，常對得上某一台機器 | 「handler paths produce lines, and rotating processes such as CMP produce arcs. The arc's curvature and position often match one specific tool's geometry」 | https://averroes.ai/blog/wafer-defect-map-analysis （檢測軟體公司） | 開頁 |

註：FC-39 的原始資料是曝光前量的高度圖，不是針測的良率圖。「良率圖上同一處壞 → 看晶圓台」是 S1 的推論。沒有找到一句原文寫「設備工程師看到晶圓圖會先查保養紀錄」，只找到他們負責保養紀錄（FC-37），以及良率團隊會把機台歷史拿來對（FC-48）。

### 3. 製程工程師

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| FC-41 | 平常的工作：顧好一站的參數，每天看趨勢圖，決定有問題的貨怎麼處理 | 三星奧斯汀微影製程工程師（2023-09）：「Own a critical module of the process flow: investigate quality issues, improve process margins, and maintain high level of process control」「daily process monitoring for SPC trends and change point monitoring」「Disposition lots, identifying the critical failures that imply bigger problems.」美光微影：「Successfully implement and optimize DUV processes」 | https://simplify.jobs/p/d8b9f417-5fd3-409d-94a4-f278a0a24995/Photo-Process-Engineer ；https://builtin.com/job/photo-duv-pe-engineer/8805350 | 開頁 |
| FC-42 | 微影這一站看：對準、焦距、曝光量、線寬 | 三星同一則：「Ability to understand and manipulate overlay process control/strategies」。新加坡微影職缺列出焦距、曝光量、對準、疊對（摘要，開頁 403）。ASML 寫要量疊對和焦距（既有 L-06）；量線寬用電子束（既有 L-07） | 同 FC-41；https://sg.jobstreet.com/job/93430281 | 開頁＋既有；新加坡是摘要 |
| FC-43 | 邊緣一圈壞：想到那些「邊緣和中央做得不一樣」的站 | 印度理工：「In CMP, the edge may be polishing faster than the center. … Or, the Cu deposition process may deposit more at the edge than at the center.」論文：邊緣一區「can be traced to uneven polishing or edge-die effects」。檢測軟體公司：「deposition and etch edge effects and the hardware that frames the wafer rim」。另見既有 U8-08（Minitab，快速熱退火） | 同 FC-29 第三個、第一個；同 FC-40 | 開頁 |
| FC-44 | 中央一團、甜甜圈：塗光阻、腔體中央、化學污漬，說法不一 | 論文：中央「often corresponds to chemical stains or mechanical equipment faults」，甜甜圈「due to possible tooling problems」。檢測軟體公司：中央「commonly traced to dispense and spin nonuniformity or chamber center effects」 | 同 FC-29 第一個；同 FC-40 | 開頁 |
| FC-45 | 每一個曝光格的同一個位置都壞：先查光罩 | 「A defect that lands at the same field position in every exposure is the photomask's fingerprint」「The first check is reticle requalification, not the wafer tools.」另一來源說曝光格會在圖上形成棋盤：「stepper patterns have also been observed … They impose a checkerboard effect across the wafer」 | 同 FC-40；https://semiengineering.com/geo-spatial-outlier-detection | 開頁 |
| FC-46 | 只壞在一個角落：先想到搬運碰到、邊緣局部問題 | 檢測軟體公司：「A cluster at one edge zone implicates something that touched that zone: handling contact is the usual suspect.」論文把「邊緣一區」歸到研磨不均或邊緣晶粒（FC-43）。**專講「右上角」的文獻查無** | 同 FC-40；同 FC-29 第一個 | 開頁 |

### 4. 製程整合／良率工程師

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| FC-47 | 找出壞的那幾片共同走過哪裡 | 專利 US6701204（茂矽、茂德、英飛凌北美）：「an operator may locate the defective process by finding a common process that all of the defective wafers have passed through」。台大、元智論文：「Tool commonality analysis (TCA) is an immerging topic for the effective identification of tool excursions using end-of-line yield data.」（immerging 為原文用字） | https://patents.google.com/patent/US6701204B1/en ；https://www.informs-sim.org/wsc12papers/includes/files/inv221.pdf | 開頁 |
| FC-48 | 把晶圓、機台、量測、電性測試的資料放在一起看 | 是德科技良率工程師（做封裝用的中介基板）：「Combine wafer and defect review, process and equipment history, statistical analysis, targeted experiments, and failure analysis to test hypotheses.」美光新加坡：「Through daily analysis of inline/param/probe/experiments data」。美光桃園（已下架）：「Correlate electrical signals with probe signatures and data-mining insights.」 | https://semiwiki.com/job/rd-semiconductor-yield-enhancement-engineer/ ；https://builtinsingapore.com/job/engineer-yield-enhancement/10858601 ；https://www.builtinaustin.com/job/omt-ye-engineer/8806155 | 開頁 |
| FC-49 | 整合工程師真的會做這種比對 | 台大和台積電作者的論文：「To identify problems that cause the low yield, integration engineers usually conduct three types of correlation」（PDF 是雙欄，S1 依欄接回），第三種是良率和電性測試的相關。第二來源：當過整合工程師的作者自述，見 FC-50 | https://scholars.lib.ntu.edu.tw/bitstream/123456789/82266/1/01243335.pdf | 開頁 |
| FC-50 | 整合工程師和各站的負責人協調整條流程，也找良率能改善的地方 | 既有 guide_b §16（應材職缺）：「Collaborate with module owners (lithography, etch, deposition, metrology, etc.)」。Synopsys 作者自述：「During my earlier career as a process integration engineer, one of my primary responsibilities was to find yield enhancement opportunities」 | 見 guide_b §16；https://semiengineering.com/improving-fab-engineering-efficiency-with-autonomous-data-analytics | 既有＋開頁 |
| FC-51 | 比對不一定一次就中 | US6701204：機台時好時壞時，「the process-based commonality analysis is likely to fail」。台大、元智論文：傳統統計方法「often result in high rates of false positive and false negative in yield analysis」，要花工程師很多時間複查 | 同 FC-47 | 開頁 |
| FC-52 | 良率圖要和各站的缺陷圖疊起來看，看得到缺陷不等於兇手 | 印度理工的例子：微影的缺陷集中在中央，但中央的晶片都通過測試，「we can conclude that the defects seen in litho process are benign defects」；蝕刻的缺陷在邊緣，「they may be causing the yield loss」。Synopsys 文章：「Is it possible to overlay these maps and find meaningful correlations among these critical parameters?」 | 同 FC-29 第三個；https://semiengineering.com/improving-fab-engineering-efficiency-with-autonomous-data-analytics | 開頁 |

## 五、各站都合格，合在一起出問題

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| FC-53 | 每一站都在管制線內，良率還是可能掉，因為站和站會互相影響 | Rudolph Technologies（2009）：「Even processes within traditional SPC control limits can negatively affect yields due to interactions between different process aspects.」專利 US6580960：單看每台都正常，兩台連著走就出事，「This kind of failure is a consequence of two cascaded tools being in an odd condition」 | https://sst.semiconductor-digest.com/issue/?id=16373 ；https://patents.google.com/patent/US6580960B1/en | 開頁；專利是開頁（工具摘句） |
| FC-54 | 一次只查一台的方法，抓不到「兩台加起來」的問題 | 台大、元智論文：「When the root cause of product yield loss is tool combination instead of a single tool, the greedy-search-oriented TCA algorithm usually results in both high false and high miss identification rates.」FC-53 專利也說兩台組合比單台複雜 | https://www.informs-sim.org/wsc12papers/includes/files/inv222.pdf ；同 FC-53 第二個 | 開頁；專利是開頁（工具摘句） |
| FC-55 | 零件平均測試（PAT）：每顆都合格，但離大家太遠的先拿掉 | AEC-Q001 Rev-D（2011）：「a statistically based method, called part average testing (PAT), for removing parts with abnormal characteristics (outliers)」。「even if the DUT passes the data sheet limits, if it is outside your distribution the part is marked as "fail."」 | http://www.aecouncil.com/Documents/AEC_Q001_Rev_D.pdf ；https://semiengineering.com/part-average-tests-for-auto-ics-not-good-enough | 開頁 |
| FC-56 | 為什麼要拿掉：怪怪的零件，之後比較容易出事 | AEC：「History has shown that parts with abnormal characteristics significantly contribute to quality and reliability problems.」業者受訪：「weed out the outliers based on a higher probability of failure down the road」 | 同 FC-55 第一個；https://semiengineering.com/improving-yield-reliability-with-data | 開頁 |
| FC-57 | 這件事有爭議：丟掉的是合格品 | 「You're asking people to throw away parts that pass all of their specifications and seem like otherwise perfectly good parts, but which are just a little bit different from parts in the same wafer or lot. Some people do it even though they don't believe in it because their customers demand it.」AEC 也寫明「PAT and AEC-Q002 (Statistical Yield Analysis) are not intended to be a requirement.」 | 同 FC-56 | 開頁 |
| FC-58 | 界線怎麼畫：用自己這批的平均，加減 6 個標準差 | 「Dynamic PAT Limits = Robust Mean ± 6 Robust Sigma」「PAT test limits shall not exceed the device specification limits.」舊的固定界線至少用六批資料 | 同 FC-55 第一個（一個來源，是準則原文） | 開頁 |
| FC-59 | 壞鄰居裡的好晶片也要懷疑 | 圖說：「Good die in a bad neighborhood based upon x-y location」。「They can be assigned outlier and then either failed at wafer sort or marked for additional testing」。第二來源 IEEE HIR 2023 第 17 章只看到摘要（開頁 404） | https://semiengineering.com/geo-spatial-outlier-detection ；https://eps.ieee.org/images/files/HIR_2023/ch17/Ch17-9-A.pdf | 開頁；IEEE 是摘要 |
| FC-60 | 從設計、晶圓廠到成品測試，資料要連起來比 | yieldWerx 贊助文章：「correlation and commonality analysis between Design, Manufacturing/Process, Wafer Sort, and Final Test data」。工作內容的佐證見 FC-48、FC-49 | https://semiengineering.com/correlation-commonality-analysis-in-complex-semiconductor-ecosystems/ | 開頁（廠商文章） |

註：PAT 比的是同一種零件之間的差別，是在測試端抓離群的晶粒。FC-53、FC-54 講的是站和站、機台和機台的組合。兩件事的來源是分開的，沒有找到一篇把兩者說成同一件事。良率整批異常低時怎麼扣貨，見既有 QB-01、QB-06（AEC-Q002）。

## 缺口

**只有一個來源，或獨立性不夠（62 筆裡有 13 筆）**

1. FC-04（中文流程用語）：一篇個人文章。
2. FC-09（晶圓圖交給黏晶機）：只有維基。
3. FC-13a（測試廠有哪些人）：一篇京元電子的報導。
4. FC-13c（封裝廠技術師的工作）：只有搜尋摘要。104 開頁 403。
5. FC-16（測完移到下一格）：既有的維基兩頁，同一個網域。
6. FC-28（隱形切割的專利歸屬）：一家原廠。
7. FC-33（換零件看問題跟著誰）：一篇文章；專利只佐證「換探針重測」。
8. FC-38（腔體表現一致、減少缺陷）：美光一則；三星那則只有摘要。
9. FC-40（刮痕對應機台）：一家軟體公司的部落格。查過 WM-811K 相關論文，多半只寫分類名稱，沒寫刮痕的原因。
10. FC-45（曝光格重複 → 光罩）：「先查光罩」只有同一家部落格；第二來源只說會有棋盤圖樣。
11. FC-46（一個角落壞 → 搬運碰到）：同一家部落格；論文講的是別的原因。
12. FC-58（6 個標準差）：準則原文一個。
13. FC-59（壞鄰居裡的好晶片）：第二來源只有摘要。

另外，很多筆的其中一個來源是 semiengineering.com。同一網站的不同文章，這份不算互相獨立。FC-03 的 DISCO 和 Hamamatsu 網域不同，但兩家是合作夥伴（FC-28），獨立性較弱。FC-27 的「最大」有兩個來源，「70 到 80%」只有 DIGITIMES 一個。

**查不到**

1. 「右上角聚集」對應哪一類原因的文獻。找到的都是「邊緣一區」，沒有分哪個方向。試過中英文關鍵字、arXiv、專利。
2. 一份寫明「四種工程師看到同一張晶圓圖，各自先看什麼」的資料。這份是用各職務的職缺，加上技術文章拼起來的，先後順序沒有來源。
3. 設備工程師看到晶圓圖先查保養紀錄的原文（見 FC-39 下面的註）。
4. 晶圓廠自己的職缺寫出「commonality analysis」這個詞：搜尋摘要說有一則，來源沒有對上，開頁的幾則都沒有這個詞。
5. 台灣封測廠測試工程師的職缺全文，和台灣晶圓廠製程、設備工程師的職缺全文。104、cake.me、日月光官網都是 403。找到的是美光、三星在海外的職缺、美光桃園的良率職缺一則，和京元電子的報導。
6. 台灣封測市占的官方數字（經濟部、工研院、國發會）。找到的都是研究公司或媒體。SEMI 的封測廠報告 403。
7. 邏輯晶片探針卡的實際針數。財經媒體只寫「動輒上萬個接點」（股感）。
8. 量產探針台、切割機的市占原始資料。都在付費報告裡。

**打不開、只能靠摘要或別的站**

- 403：日月光、104、cake.me、globenewswire（TEL 新聞稿）、semi.org、justia、photonics.com、臺師大論文系統。
- 連線中斷：NASA 上的 Intel 圖樣分析講義、卡內基美隆的論文。這兩份的摘要都提到「多數良率問題在圖上有特定樣子」，值得之後再試。
- 404：陽明交大的針測圖樣論文。
- Google Patents 有時回 503，改用網頁工具讀的兩件（US6580960、US9435847）已標「工具摘句」。
- 美國專利局的 PDF 是掃描圖，抽不出文字。

**沒有用的來源**：fab24hr.com 沒有搜、沒有開、沒有引用。
