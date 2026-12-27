# 1-3、1-4 的蒐證（2026-12-24 到 12-25，三輪）

<!-- 第一輪 -->
# S1 證據包：粗線／細線、機台整體故障、局部失焦、監控晶圓

- 蒐證日（UTC）：2026-12-25。完成 7 次搜尋後依指示停止，未再補搜。
- 本檔只記錄找到與找不到的東西，不下判定。引述都從下載的原文核對過，沒有採用搜尋引擎的摘要文字。
- 「全文」指取得整份文件並核對引述段落，不代表逐頁讀完。
- 這四條是工程原理或工廠實務，不是學習成效宣稱，所以證據包的 [I] 獨立複製、[F] 效果量、[E] 樣本、延遲測驗都不適用。撤稿紀錄未查。

---

## A. 焦距或劑量偏掉時，細線先出問題，粗線容許範圍較大

[S] 狀態：追回

**A1. Chris A. Mack，"Depth of Focus"，The Lithography Tutor，1995 春**（微影教科書作者的專欄）
- URL：https://typeset.io/pdf/depth-of-focus-3pc703zoxh.pdf
- 層級：全文
- 原文：「As feature sizes decrease, their sensitivity to focus errors increases dramatically.」
- 原文（焦距與劑量連動）：「As an image goes out of focus, the process becomes more sensitive to other processing errors such as exposure dose or develop time.」
- 適用條件：講的是線寬縮小、對焦距誤差更敏感。沒有拿同一片晶圓上的粗線和細線做對照。

**A2. Chris A. Mack，"Understanding Focus Effects in Submicrometer Optical Lithography"，Optical Engineering 27(12)，1988**
- URL：https://typeset.io/pdf/understanding-focus-effects-in-submicrometer-optical-2dyc42fd9b.pdf
- 層級：全文（掃描檔，文字層有重複字，下句已去除重複字）
- 原文：「Each decrease in minimum feature size is accompanied by a corresponding decrease in depth of focus (DOF).」
- 適用條件：主詞是「最小線寬」，語境是製程世代演進。論文自述處理的是高解析成像。

**A3. UCSB Nanofab Wiki，"Lithography Calibration - Analyzing a Focus-Exposure Matrix"**（大學無塵室操作文件）
- URL：https://wiki.nanofab.ucsb.edu/wiki/Lithography_Calibration_-_Analyzing_a_Focus-Exposure_Matrix
- 層級：全文
- 原文：「This might be acceptable if you know the litho tool/process is tolerant enough (eg. very large feature sizes), but if you have a small/sensitive process window (eg. small feature sizes), then this could be an issue.」
- 適用條件：原句在談粗測焦距劑量矩陣時沒抓到窗口邊界的後果，順帶把「很大的線寬」對應到容許度高、「小線寬」對應到窗口小。

[D] 參數：未取得「某粗線寬對某細線寬，焦深各是多少」的數值。

缺口
- 沒有取得同一台機、同一次曝光下粗線與細線並列的焦深或劑量寬容度數據。
- 劑量單獨偏掉時粗細線的差別，沒有直接來源。A1 只說失焦會讓製程對劑量更敏感。
- 圖形疏密、照明方式、光罩補強會不會改變粗細線的順序，沒有查證。搜尋結果出現過疏密圖形焦深方向不一的說法，未核對原文。
- SPIE《Field Guide to Optical Lithography》樣章（https://biomedicaloptics.spiedigitallibrary.org/samples/FG06.pdf）兩次下載逾時，未能取得。

---

## B. 偏得很多、故障明顯時，粗線多半也會印壞

[S] 狀態：未檢索到直接來源

已嘗試路徑：以「大幅失焦、大線寬也失敗、焦距劑量矩陣、光阻輪廓」搜尋 1 次，無直接陳述。另一次針對嚴重失焦的搜尋沒有執行（收到停止搜尋的指示）。

相鄰材料（沒有直接說到粗線）
- **B1. 同 A3（UCSB）**，層級：全文。原文：「locate the center of the process window based on the rows/cols that are obviously "Bad"」。說的是焦距或劑量離中心夠遠時，會出現一眼可見的壞格。沒有說是粗線。
- **B2. 同 A1（Mack 1995）**，層級：全文。原文：「DOF can be thought of as the range of focus errors that a process can tolerate and still give acceptable lithographic results.」說的是容許範圍有限。沒有指明粗線。

缺口
- 沒有來源直接寫「粗線在大幅偏移時也會印壞」。
- 沒有「偏多少粗線才壞」的數值。
- 「多半」這個頻率沒有任何來源。

---

## C. 粗線正常可排除明顯的整體故障，但不能排除小偏差或局部問題

這條拆成兩半，證據狀態不同。

### C-前半：用「粗線正常」排除機台整體故障
[S] 狀態：未檢索到。沒有來源把這個推理寫成診斷規則。沒有專門為它搜尋。

### C-後半：局部失焦確實存在，成因包括晶圓背面或載台上的微粒
[S] 狀態：追回（皆為專利）

**C1. US 6,968,288 B2，"Method for detection of photolithographic defocus"**
- URL：https://patents.google.com/patent/US6968288B2/en
- 層級：全文（Google Patents 網頁版）
- 原文：「Defect source 12 in this case, a foreign particulate localized elevation 14 results in what is commonly referred to as a “hotspot”.」（網頁版文字略有缺漏，照錄）
- 原文：「analyzing the focus parameter data can differentiate between defect source 12 residing on the chuck 10 or incoming wafers 2 themselves」
- 適用條件：微粒造成晶圓表面局部凸起，來源可能是載台，也可能是晶圓本身。

**C2. US 9,184,042 B1，"Wafer backside particle mitigation"**
- URL：https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9184042
- 層級：全文 PDF（引述在第 1 欄，讀頁面影像核對）
- 原文：「This large area of contact is highly susceptible to semiconductor wafer backside particulate manner and scratches, which can create wafer topography during lithography exposure and lead to “hot spots”. A hot spot in the present context is a lithography term for a localized pattern distortion (i.e., defocus) of which one cause is wafer topography.」（manner 為原文用字）
- 適用條件：該段講的是靜電式載台。

**小偏差不易察覺的相鄰材料：US 7,089,077 B1**（來源細節見 D1）
- 原文：「they are unable to monitor the interactions between components, which can create out-of-spec conditions in the printed pattern even though individual tools are in spec.」
- 適用條件：講的是各項單獨檢查都合格、印出的圖形仍可能不合規格。沒有提到粗線或細線。

缺口
- 沒有來源直接說「粗線正常時，仍可能有小偏差或局部失焦」。
- 局部失焦的來源都是專利，未取得期刊或教科書全文。
- 微粒多大會造成多少失焦，沒有收錄數值。
- KLA-Tencor 的 "Keep it flat" 文章（https://issuu.com/kla-tencor/docs/keepitflat）只抓到網站外框，未能取得內文。

---

## D. 工廠用監控晶圓定期量機台，偏出管制範圍會警示

[S] 狀態：追回

**D1. US 7,089,077 B1，"Monitor wafer purchase and controls database"**
- URL：https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/7089077
- 層級：全文 PDF（引述在第 1–2 欄，讀頁面影像核對）
- 性質：二手。專利自述該段改寫自 IBM Microelectronics 的文章 "Tracking the performance of photolithographic processes with excursion monitoring"，那篇原文未追。
- 原文（每日）：「One solution to this problem is to track each tool's defect and dimensional performance daily with an excursion monitor-a clean wafer that is processed with a unique resist pattern and then inspected for defects and critical dimensions.」
- 原文（管制圖）：「Defect and measurement data are plotted in tool-specific SPC charts to monitor each tool's performance and identify trends.」
- 原文（失控後處置）：「When out-of-control trends are identified, operation of the problem tools is inhibited until the problem can be investigated and resolved.」
- 適用條件：「失控就停用機台」那句的主詞是**產品晶圓**的量測資料，不是監控晶圓。監控晶圓那段只寫到畫進管制圖、看趨勢。每日頻率是 IBM Essex Junction 一座廠的做法。

**D2. US 11,768,441 B2，"Method for controlling a manufacturing process and associated apparatuses"**
- URL：https://patents.google.com/patent/US11768441B2/en
- 層級：全文（Google Patents 網頁版）
- 原文：「At a later time (e.g., periodically), a monitor wafer 305 is exposed on scanner 310 and measured by metrology tool 315 .」
- 原文：「Based on the comparison, stability module 300 calculates correction routines 350 to correct for drift in these parameters which is fed back to the scanner 310 and used when performing further exposures.」
- 適用條件：定期曝監控晶圓、與基準比對、算出校正量回饋給機台。這段寫的是校正，沒有寫警示。

[D] 參數：D1 寫每日；D2 只寫定期。管制界限的數值未取得。

缺口
- 沒有來源在同一段裡直接寫「監控晶圓超出管制界限就發出警示」。
- D1 所改寫的 IBM 原文未追回。
- 沒有取得現行量產廠的監控頻率。

---

## 總缺口
1. B 整條、C 前半沒有直接來源。
2. A 沒有粗線對細線的並列數值。
3. C 後半與 D 都靠專利；專利描述做法，不是同儕審查文獻。
4. 未取得教科書全文（Mack、Levinson）。原訂的 Levinson 查詢因停止搜尋而未執行。

---

<!-- 第二輪 -->
# S1 證據包（第二批）：線與電路、短路斷路、投影機比喻、劑量與失焦、試片測試

- 蒐證日（UTC）：2026-12-25。完成 8 次搜尋。
- 只記錄找到與找不到的東西，不下判定。除標明「沿用」者外，引述都從下載的原文核對，沒有採用搜尋引擎的摘要文字。
- 「全文」指取得整份文件並核對引述段落，不代表逐頁讀完。Google Patents 網頁版的專利，引述取自網頁文字。
- [I] 獨立複製、[F] 效果量、[E] 樣本、延遲測驗不適用（工程原理與實務，非學習成效宣稱）。撤稿紀錄未查。
- 已先看 repo：/workspace/foreseer2312/nous-foundry/sources/prototypes/fab_v4/realism/。E 有兩筆可沿用；F、G、H、I 用關鍵字檢索 evidence 檔，沒有找到可直接沿用的條目（沒有逐檔通讀）。

---

## E. 印出來的線是電（訊號）走的路；線寬是奈米等級

[S] 狀態：追回

**E1. 沿用：維基半導體製程頁**（出處：repo `evidence_guide_b.md` 第 11 節「金屬接線」；URL 見該檔，本次未重開）
- 層級：該檔標全文
- 原文：「Once the various semiconductor devices have been created, they must be interconnected to form the desired electrical circuits.」

**E2. 維基 Interconnect (integrated circuits)**
- URL：https://en.wikipedia.org/wiki/Interconnect_(integrated_circuits) ；層級：全文
- 原文：「In integrated circuits (ICs), interconnects are structures that connect two or more circuit elements (such as transistors) together electrically.」
- 原文：「The width and thickness of the interconnect, as well as the material from which it is made, are some of the significant factors that determine the distance a signal may propagate.」
- 適用條件：講的是金屬接線。該頁掛有「需要補來源」的標示。

**E3. 沿用：維基 3 nm process**（出處：repo `evidence_B.md` 第 135 行）
- URL：https://en.wikipedia.org/wiki/3_nm_process ；層級：該檔標全文
- 原文：「contacted gate pitch of N3 is 45 nm, minimum metal pitch of N3E is 23 nm」；「The term "3 nanometer" has no direct relation to any actual physical feature」
- 適用條件：pitch 是「線加縫」，不是單一線寬。製程名稱的數字不是線寬。

**E4. US 9,721,854 B2**（線路測試結構專利）
- URL：https://patents.google.com/patent/US9721854B2/en ；層級：全文
- 原文：「For advanced integrated circuit process, the wiring line width can be tens of nanometers.」
- 適用條件：限先進製程的接線。

缺口
- 微影直接印出來的是**光阻**圖形，後續蝕刻、填金屬才成為導線。沒有取得一句原文同時說明「印出的線」與「導線」的關係。
- 不是每一層的線都是導線（例如閘極層），也不是每一層都是奈米級寬度；沒有收錄各層線寬範圍。
- E1、E2、E3 都是維基，獨立性弱。

---

## F. 相鄰線連在一起造成短路，斷線造成斷路，晶片可能不能用

[S] 狀態：追回

**F1. Chu, Luo, Gupta，"Design Impacts of Back-End-Of-Line Line Edge Roughness"（UCLA，稿號 TSM-19-0141）**
- URL：https://nanocad.ee.ucla.edu/wp-content/papercite-data/pdf/j65.pdf ；層級：全文（作者版）
- 原文：「protrusions at two neighboring wire edges can connect and cause short circuits」
- 原文：「LER at the two edges of an interconnect segment may also cutoff the interconnect and cause open circuit, resulting in errors. All of these issues can lead to catastrophic chip malfunction and increase yield loss.」
- 適用條件：成因是線邊粗糙（LER），不是失焦或「印糊」。對象是 EUV 金屬線。

**F2. "Defect Detection Strategies and Process Partitioning for SE EUV Patterning"（Semiconductor Engineering 刊載的技術論文）**
- URL：https://semiengineering.com/defect-detection-strategies-and-process-partitioning-for-se-euv-patterning ；層級：全文
- 原文：「these fluctuations can manifest as scumming that leads to increasing microbridges (MB) as lines widen when resist is underdosed, and as line breaks (OP) from variations in resist top loss as the lines thin when overdosed.」
- 適用條件：EUV、30 與 32 nm 週期的線與縫。成因是劑量與隨機波動，不是失焦。

**F3. US 9,721,854 B2**（同 E4）
- 原文：「electrical opens occur due to defects such as hollow metal, stress voiding, missing patterns and other process errors. Additionally, electrical shorts occur due to defects such as metal debris or out-diffusion between wiring lines.」
- 適用條件：短路與斷路還有微影以外的成因。

缺口
- 沒有取得「失焦 → 相鄰線相連 → 短路」整條因果寫在同一處的原文。
- 沒有取得「一處短路讓整顆晶片報廢的機率」。冗餘或修補設計能否救回，未查。

---

## G. 「像印表機或投影機」的比喻，設備商或大學教材怎麼說

[S] 狀態：投影機類追回；印表機類未檢索到

**G1. ASML，"Lithography principles"（設備商）**
- URL：https://www.asml.com/en/technology/lithography-principles ；層級：全文
- 原文：「A lithography (more formally known as ‘photolithography’) system is essentially a projection system. Light is projected through a blueprint of the pattern that will be printed (known as a ‘mask’ or ‘reticle’).」
- 原文：「the system’s optics shrink and focus the pattern onto a photosensitive silicon wafer.」
- 適用條件：用的是「投影系統」與動詞「印」。頁面沒有出現 projector 或 printer 這兩個字。

**G2. 德國基爾大學教材，6.5.3 Summary（Lithography）**
- URL：https://www.tf.uni-kiel.de/matwis/amat/semitech_en/kap_6/backbone/r6_5_3.html ；層級：全文
- 原文（拼字照錄）：「Expose the resist to light only where you want the structure by a "slide projector" called stepper (always demagnify the "slide" called reticle .」
- 適用條件：直接用了幻燈機的比喻，並註明是**縮小**，不是放大。

**G3. 基爾大學教材，6.6 Lithography**
- URL：https://www.tf.uni-kiel.de/matwis/amat/elmat_en/kap_6/backbone/r6_6_1.html ；層級：全文
- 原文：「In principle, it is like projecting a slide on some photosensitive paper with some special development. However, we have some very special requirements.」

**G4. Cornell CNF，Stepper Training Overview（Garry J. Bordonaro，2020）**
- URL：https://www.cnfusers.cornell.edu/sites/default/files/Equipment-Resources/Stepper%20Training%20Manual20.pdf ；層級：全文
- 原文：「A Wafer Stepper is a reduction projection exposure tool.」
- 適用條件：是定義，不是比喻。

缺口
- 沒有找到設備商或大學教材說曝光機「像印表機」。本批的搜尋字串沒有單獨針對印表機比喻，只在取得的頁面內找過。

---

## H. 加劑量改變線的粗細；失焦的糊不會因加劑量變清楚

[S] 狀態：兩個半句各有來源；「劑量加倍」的情境未檢索到

**H1. US 8,144,970 B2（Canon）**
- URL：https://patents.google.com/patent/US8144970B2/en ；層級：全文
- 原文（劑量管粗細）：「When the exposure changes, the line width changes.」
- 原文（劑量救不了失焦）：「since displacement caused by defocus cannot be corrected by correcting only the exposure, the resist can have no normal sectional shape.」
- 適用條件：第二句講的是光阻**剖面形狀**不正常，沒有用「糊」或「清楚」這類字。同段另有一句：「the line width rarely changes, even when the focus changes. However, when the focus changes, the sectional shape of the resist changes」，和「失焦時細線線寬明顯改變」的講法不同，照錄。

**H2. F2 同篇（EUV 論文）**
- 原文：「lines widen when resist is underdosed … the lines thin when overdosed」（中間省略斷線與殘留的說明，完整句見 F2）
- 適用條件：該文的光阻條件下，劑量不足線變寬、劑量過多線變細。方向會隨光阻種類與「線」指的是留下或去除的部分而反過來；反向情況未收來源。

**H3. 與宣稱方向不同的材料：F2 同篇**
- 原文：「The MB defect density decreases exponentially with increasing dose and ultimately overlaps with formation of line breaks resulting in a lack of process window.」
- 適用條件：加劑量時，相鄰線的微小相連變少，但斷線開始出現。談的是隨機缺陷，沒有談失焦。

**H4. Mack，"Depth of Focus"，1995**（同第一批 A1）
- URL：https://typeset.io/pdf/depth-of-focus-3pc703zoxh.pdf ；層級：全文
- 原文：「As an image goes out of focus, the process becomes more sensitive to other processing errors such as exposure dose or develop time.」

缺口
- 沒有「劑量加倍，細線會怎樣」的直接來源或數值。
- 沒有原文用「影像對比／清晰度不會因加劑量恢復」這種說法。
- SPIE 0772 論文（https://www.spiedigitallibrary.org/conference-proceedings-of-spie/0772/1/Focus---The-Critical-Parameter-For-Submicron-Optical-Lithography/10.1117/12.967030.pdf）可能講到對比與失焦，下載逾時，未能取得全文。

---

## I. 線印壞時，拿劑量或焦距做試片測試，一次只改一個條件

[S] 狀態：試片測試與「只改一個」都追回；多數語境是建立製程，不是故障排查

**I1. Cornell CNF，Stepper Training Overview**（同 G4，全文）
- 原文（兩個旋鈕）：「Steppers themselves only have two controllable parameters: focus and dose.」
- 原文（先兩個一起掃）：「It is recommended that at least two test wafers be prepared for any new process, one for Focus/Dose Matrix testing, and a second for fine Exposure Array tests.」
- 原文（只改劑量）：「A second test of exposure dose only using small steps in dose and fixed at the selected focus should determine the final dose values.」
- 原文（只改焦距）：「In a Focus Array test the layout is the same as in the exposure array, but each exposure has a different focus value while all die have the same dose value.」
- 適用條件：大學共用無塵室；語境是新製程。順序是先做焦距劑量矩陣（同時改兩個），再做單一條件的細掃。

**I2. Cornell CNF，DUV Techniques**
- URL：https://www.cnfusers.cornell.edu/sites/default/files/Equipment-Resources/DUV%20Techniques.pdf ；層級：全文
- 原文：「Determination of best focus must be done in combination with dose testing as each can influence the other.」
- 適用條件：DUV 機台。這句說兩者要合著測，和「一次只改一個」並列照錄。

**I3. UCSB Nanofab Wiki**（同第一批 A3，全文）
- URL：https://wiki.nanofab.ucsb.edu/wiki/Lithography_Calibration_-_Analyzing_a_Focus-Exposure_Matrix
- 原文：「you can now keep the Focus constant according to the central Focus value from your Coarse FEM, and do only an Energy serpentine.」

**I4. US 10,684,557 B2（量產語境的試片）**
- URL：https://patents.google.com/patent/US10684557B2/en ；層級：全文
- 原文：「Traditionally, optimal settings were determined by “send-ahead wafers” i.e. substrates that are exposed, developed and measured in advance of a production run. In the send-ahead wafers, test structures are exposed in a so-called focus-energy matrix (FEM)」
- 適用條件：是量產**之前**找最佳設定。同段也寫這種做法會中斷或延後生產。

**I5. US 8,144,970 B2（Canon，量產中尺寸不合時）**（同 H1）
- 原文：「dimensional values, such as a line width are checked by using measuring SEM. If the dimensional values do not meet the standards, the exposure is corrected.」
- 適用條件：尺寸不合標準時改的是劑量；原文沒有說先做試片。

缺口
- 沒有取得「量產廠遇到線印壞，照規定先跑劑量或焦距試片」的流程文件。
- 沒有來源把「一次只改一個條件」寫成故障排查規則；I1、I3 是單一條件掃描的步驟描述。

---

## 附：順帶找到、可補第一批缺口的原文

**補 A（粗線焦深較大）：Cornell CNF，Stepper Training Overview**（同 G4，全文）
- 原文：「DOF varies with feature size, so the stated values are measured when printing the minimum feature size but become larger as the feature size increases.」
- 適用條件：直接說同一機台的焦深隨線寬變大；沒有給粗細線並列數值。

**補 C（背面汙染）：Cornell CNF，DUV Techniques**（同 I2，全文）
- 原文：「Any contamination on the back of the wafer will result in either poor exposure results or wafer handler failure, and can contaminate the wafer chuck for all users.」
- 適用條件：該中心 DUV 機台的使用須知；沒有說是局部失焦。

## 總缺口
1. G 的「印表機」比喻、H 的「劑量加倍」、I 的故障排查流程，沒有直接來源。
2. F 的來源成因是線邊粗糙、劑量或其他製程缺陷，沒有一筆把失焦連到短路。
3. H 的核心句靠一件專利；教科書全文未取得。

---

## J. 掃描機把劑量控制在設定值；光源變亮時，主要是曝光變快、產能提高

（追加，共 3 次搜尋。repo 的 realism 資料夾以關鍵字檢索，只找到相鄰條目 `evidence_guide_a.md` 第 19 行：ASML NXT:1980Di 頁「to provide high power to support high throughput」，沿用、未重開。）

[S] 狀態：追回（專利三件、回顧論文一篇、設備商規格一筆）

**J1. US 5,986,742（ASML Netherlands，掃描式曝光機）**
- URL：https://patents.google.com/patent/US5986742 ；層級：全文
- 原文：「A controller (13) controls both the energy of the radiation pulses and the scanning speed in dependence on the required exposure dose on the substrate and the repetition rate of the radiation pulses.」
- 原文：「controls the energy of the pulses and the scanning speed in such a way that the required exposure dose on the radiation-sensitive layer is deposited in as short a time as possible」
- 原文：「The maximum throughput of the apparatus is determined by the repetition rate of the radiation source and the maximum energy per radiation pulse.」
- 適用條件：脈衝雷射的掃描機。

**J2. US 5,892,573（Canon）：掃描速度公式與上限**
- URL：https://patents.google.com/patent/US5892573A/en ；層級：全文
- 原文：「the scan speed V of the wafer stage 11 is V=Ep×f/E W (cm/sec)」（Ep 是每個脈衝到晶圓的光量，f 是脈衝頻率，E W 是單位面積要給的曝光量）
- 原文：「the light source control system 103 operates to assure that the light quantity per pulse as detected by the first light detector 12 becomes equal to Ep.」
- 原文（到上限時）：「If V>V MAX , it is necessary to reduce the irradiation light quantity per pulse.」
- 適用條件：依公式，E W 固定時 Ep 變大則 V 變大；但載台到最高速後，改為把光調弱，不會再變快。

**J3. US 6,798,495 B2（Nikon）：量測與脈衝數**
- URL：https://patents.google.com/patent/US6798495B2/en ；層級：全文
- 原文：「perform pulse emission at a frequency F so that an average value of the respective pulse energy on the wafer W detected by the integrator sensor 41 becomes S 0 /N」（S 0 是目標累積劑量，N 是脈衝數）
- 適用條件：以感測器量每個脈衝的能量，把平均值維持在目標值。

**J4. Fomenkov 等，"Light sources for high-volume manufacturing EUV lithography"，Adv. Opt. Techn. 2017; 6(3-4): 173–186**
- URL：https://www.frontiersin.org/articles/10.1515/aot-2017-0029 ；層級：全文
- 原文：「As the source power is increased, the time to scan a full field decreases, making the overhead time to step between fields a more significant part of the overall throughput budget.」
- 適用條件：EUV。同句說功率越高，換區移動的時間占比越大（原文沒有寫產能增加的比例）。

**J5. ASML NXE:3400C 產品頁**
- URL：https://www.asml.com/en/products/euv-lithography-systems/twinscan-nxe3400c ；層級：全文
- 原文：「larger than or equal to 170 wafers per hour at a dose of 20 mJ/cm2. Throughput is larger than or equal to 135 wafers per hour at a dose of 30 mJ/cm2.」
- 適用條件：產能規格是配著指定劑量寫的；設定劑量較高，產能較低。沒有談光源變亮。

[D] 參數：J2 的速度公式；J5 的兩組劑量與產能。

缺口
- J1 到 J3 是專利，沒有取得現行機台的操作文件。
- J1 講的是依設定劑量選脈衝能量與掃描速度，J4 講的是光源功率規格提高。光源在生產中**意外**變亮時，J2、J3 描述的是把每個脈衝的能量拉回目標值，沒有說會因此自動加快掃描。
- 沒有取得「劑量感測失準時會怎樣」的來源。
- 一篇 Photonics.com 文章可能有「光子越多，劑量越快送達、產能越高」的直接說法（https://photonics.com/a63492/Extreme_UV_Keeps_Pace_with_Moores_Law），網頁擋下（403），未能核對原文，不列為證據。

---

## K. 劑量遠低於需要的量時，圖案打不開或印不出來；粗線細線都會嗎

（追加，K、L 合計 4 次搜尋。）

[S] 狀態：機制追回；「粗細線都會」沒有一句原文直接說，只有大小圖形所需劑量不同的原文

**K1. US 9,275,449 B2（dose-to-clear 的定義）**
- URL：https://patents.google.com/patent/US9275449B2/en ；層級：全文
- 原文：「Dose-to-clear is the amount of energy (dose) to which a photoresist must be exposed in order to dissolve the entire exposed area of the photoresist when the photoresist is developed.」

**K2. US 11,194,254 B2（IBM）：劑量不足會留下光阻**
- URL：https://patents.google.com/patent/US11194254B2/en ；層級：全文
- 原文：「if the dosage level of the EUV radiation during exposure is less than that required for full dissolution, the residual thickness depends on the dosage of the EUV radiation.」
- 適用條件：EUV，無圖案的整片曝光（open frame）。原文講的是殘留厚度，隨劑量而變。

**K3. US 8,273,523 B2（Texas Instruments）：孔打不開**
- URL：https://patents.google.com/patent/US8273523B2/en ；層級：全文
- 原文：「Underexposed deformities in the semiconductor devices and features can result in via holes that are either not fully opened or not opened at all.」
- 適用條件：晶圓邊緣的孔，不是線。

**K4. US 5,866,283（US Philips）：大小圖形需要的劑量不同**
- URL：https://patents.google.com/patent/US5866283A/en ；層級：全文
- 原文：「The dose necessary for rendering the photoresist just capable of development in addition depends on the size of the pattern imaged on the photoresist. Small patterns must be irradiated longer than large ones.」
- 原文：「To render a test pattern imaged in the form of a rectangle having sides of, for example, 2 and 4 mm on the photoresist capable of development, an irradiation dose is necessary which is only half as great as that which is necessary for rendering sub-micron patterns」
- 適用條件：比的是毫米級矩形和次微米圖形，不是同為微米以下的粗線與細線。

[D] 參數：K4 的「一半」（毫米級矩形對次微米圖形）。

缺口
- 沒有原文直接說「劑量低於門檻時，粗線和細線都印不出來」。K1 的定義涵蓋整個曝光區，K4 說大圖形仍有自己的最低劑量；兩者都沒有點名粗線。
- 沒有粗線、細線各自在多少劑量下打不開的並列數值。
- 上述都是曝光處會被洗掉的情形（正型光阻）；負型光阻劑量不足時的結果未收來源。
- Louisville 與 Georgia Tech 的無塵室操作文件可能有曝光不足的描述，前者下載到的是網頁不是文件，後者未開，都不列為證據。

---

## L. 顯影後是光阻圖形，還不能通電；光阻階段相連，做成金屬線後會短路

[S] 狀態：前半追回；後半有來源，但結果是短路還是斷路，來源說法不只一種

**L1. 光阻是絕緣膜：F2 同篇（Semiconductor Engineering 刊載的 EUV 論文）**
- URL：https://semiengineering.com/defect-detection-strategies-and-process-partitioning-for-se-euv-patterning ；層級：全文
- 原文：「SEM-based defect detection techniques can suffer from local charging when imaging insulating films like photoresists」

**L2. 顯影後還要蝕刻，光阻之後會去掉：ASML 六步驟頁**（沿用 repo `evidence_guide_a.md` 第 148–158 行；去光阻那句本次重開核對）
- URL：https://www.asml.com/en/news/stories/2021/semiconductor-manufacturing-process-steps ；層級：全文
- 原文（沿用，本次已核對）：「the wafer is baked and developed, and some of the resist is washed away to reveal a 3D pattern of open channels.」
- 原文（重開）：「the remaining sections of resist that were protecting areas that should not be modified are removed.」
- 適用條件：第二句在該頁接在離子植入之後。

**L3. US 10,658,180 B1（IBM）：光阻相連，蝕刻後變成斷路或短路**
- URL：https://patents.google.com/patent/US10658180B1/en ；層級：全文
- 原文：「Micro-bridging defects include small connections between two adjacent lines in a photo-resist pattern, which can cross-link two or more resist patterns in close proximity leading to the creation of single-line openings or adjacent-line electrical shorts after etching.」
- 適用條件：EUV 光阻。原文把「單線斷開」與「相鄰線短路」並列。

**L4. 與宣稱方向不同的材料：F2 同篇的電性量測**
- 原文：「Comparison to electrical test measurements (Figure 2b) demonstrates not only shorts-limited yield at large DCD space, corresponding to the OP defects post develop that are detected with e-beam inspection, but also open-limited yield at the smallest DCD spaces, which should correspond to the MBs」
- 原文（圖 2 說明）：「short-limited yield at large DCD space due to line breaks, and open-limited yield due to MB at small DCD space.」
- 縮寫：MB 是光阻的微小相連（microbridge），OP 是光阻的斷線（line break），DCD space 是顯影後量到的縫寬。
- 適用條件：該文的後段金屬線結構（L/S BEOL structures）、30 nm 週期。在這個做法裡，**光阻相連對應金屬斷路，光阻斷線對應金屬短路**，和「光阻相連 → 短路」相反。

[D] 參數：無。

缺口
- 沒有原文用「還不能通電」描述剛顯影完的晶圓；L1 只說光阻是絕緣膜，晶圓下方已做好的層能否導電未查。
- 沒有取得說明「哪一種金屬線做法會讓光阻相連變短路、哪一種會變斷路」的教材原文。

**對前面 F2 的補註**：F2 引的「微小相連／斷線」指的是光阻圖形，不是金屬線。依 L4，同一篇量到的電性結果是光阻相連對應斷路、光阻斷線對應短路；引用 F2 時請一併看 L4。F1 講的是金屬線邊緣相連造成短路，不受影響。

---

<!-- 第三輪 -->
# S1 證據包（第三批）：同一台機輪流印不同產品、用不同圖形判讀機台、導線橋接與手機晶片

- 蒐證日（UTC）：2026-12-25。完成 8 次搜尋。
- 只記錄找到與找不到的東西，不下判定。引述從下載的原文核對；沿用舊證據者註明出處。
- 「全文」指取得整份文件並核對引述段落，不代表逐頁讀完。Google Patents 的引述取自網頁文字。
- 工程原理與工廠實務，[I] 獨立複製、[F] 效果量、[E] 樣本、延遲測驗不適用。撤稿紀錄未查。

---

## 1. 同一台曝光機會不會輪流印不同產品或不同層；換的單位是批還是片

[S] 狀態：「輪流印不同產品、要換光罩、以批為單位」追回（兩個獨立來源）；「同一台一天內既印粗線層又印細線層」未檢索到直接原文

**1a. Deenen 等，"Scheduling a Real-World Photolithography Area With Constraint Programming"，IEEE Trans. Semiconductor Manufacturing 36(4)，2023（Nexperia 實廠）**
- URL：https://pure.tue.nl/ws/portalfiles/portal/312407041/Scheduling_a_Real-World_Photolithography_Area_With_Constraint_Programming.pdf ；層級：全文
- 原文（批）：「The wafers travel through these areas in batches of a maximum of 25 wafers, so-called lots, and are built layer by layer.」
- 原文（工作的單位）：「A specific reticle is needed for processing each layer type in a lot. The processing of a certain layer type of the lot is referred to as a job.」
- 原文（多產品多層）：「Many different products with various layer types are produced simultaneously on parallel machines, so reticles have to be constantly rearranged between the steppers.」
- 原文（換批的準備時間）：「There is also a setup time that depends on the current and succeeding lot loaded on a machine and the machine itself. Changing a reticle or pod increases the setup time.」
- 原文（不是每台都能做每件）：「not every stepper is eligible to process all jobs.」
- 數值（表 III，看頁面影像核對）：13 台機；最少一例 292 件工作、119 種產品、116 片光罩；最多一例 823 件工作、246 種產品、215 片光罩。
- 數值：「For the largest problem instance with 823 jobs, the processing times range between 37 and 1881 seconds, setup times between 1 and 325 seconds」
- 適用條件：Nexperia 的一座廠，用 stepper。823 件分給 13 台，平均每台約 63 件（本檔自算）；論文沒有寫每台每天換幾次。

**1b. Sivasubramanian 等，"DTFab: A Digital Twin based Approach for Optimal Reticle Management in Semiconductor Photolithography"，J. Syst. Sci. Syst. Eng. 32(3)，2023（亞利桑那州立大學等）**
- URL：https://par.nsf.gov/servlets/purl/10433196 ；層級：全文（雙欄 PDF，已依欄位重組，斷字已接回）
- 原文（批與片）：「Wafers do not move through the system independently, rather, they are transported in lots with a determined size that groups wafers of the same type. When a lot reaches an equipment to receive a specific coating-scanning step, the wafers are separated from the lot and are processed sequentially.」
- 原文（一台放多片光罩）：「a single scanner typically holds mulitple reticles. Each reticle can only perform a specific print, henceforth can only process a specific step of a specific product type.」（mulitple 為原文拼字）
- 原文（產品數，論文轉引 Park et al. 1999，二手）：「a photolithography process will have hundreds different product types, each requiring tens of unique reticles」
- 適用條件：論文描述的是模擬模型所依據的系統。移動以批為單位，機台內一片一片處理。

**1c. 與「同一台印粗也印細」方向不同的材料：ASML，"How microchips are made"**
- URL：https://www.asml.com/en/technology/all-about-microchips/how-microchips-are-made ；層級：全文
- 原文：「The size of the features printed on the chip varies depending on the layer, which means that different types of lithography systems are used for different layers. Our latest-generation EUV (extreme ultraviolet) machines are used for the most critical layers with the smallest features, and our DUV (deep ultraviolet) machines for the less critical layers with larger features.」
- 適用條件：講的是不同**類型**的機台分工。沒有說同一類型內的一台機只印一種線寬。

[D] 參數：一批最多 25 片；1a 的件數、產品數、準備時間。

缺口
- 沒有原文直接寫「同一台機在同一天印線寬較粗的層和較細的層」。1a 說不同產品、不同層同時在多台機上生產，沒有列各層線寬。
- 沒有「一天換幾次光罩」的數值。
- 同一批內會不會分片用不同光罩，未查。

---

## 2. 工廠會不會用同一台機印的不同圖形互相比較，來判斷機台狀況

[S] 狀態：「量兩種圖形來分辨焦距或劑量」追回；「細線有問題、粗線正常時怎麼判讀」未檢索到

**2a. US 6,414,326 B1，"Technique to separate dose-induced vs. focus-induced CD or linewidth variation"**
- URL：https://patents.google.com/patent/US6414326B1/en ；層級：全文
- 原文（做法）：「The linewidths of the isolated and non-isolated structures corresponding to the same point in the image field are then used to distill the variations due to focus variations from those due to changes in illumination dose」
- 原文（道理）：「differences in the linewidth changes of such structures (e.g. the ISO/DENSE bias) occur when the focus varies while variations in the illumination dose have substantially no impact thereon.」
- 適用條件：比的是**孤立線和密集線**，不是粗線和細線。用途寫的是幫製程設計者找出線寬變動的來源。

**2b. US 6,063,531，"Focus monitor structure and method for lithography process"**
- URL：https://patents.google.com/patent/US6063531A/en ；層級：全文
- 原文：「By measuring the CD of the densely packed lines 14a and isolated line 14b it can be determined whether the line widths fall within an acceptable range」
- 原文（限制）：「it does not provide information relating to whether or not the pattern is in focus. Consequently, a separate test pattern must be used to monitor the focus.」
- 適用條件：同樣是孤立線對密集線。該文說這種舊圖形看不出焦距，和 2a 的用法不同，兩者照錄。

**2c. US 11,803,127 B2（用各層的機台量測指紋找良率問題出在哪一層）**
- URL：https://patents.google.com/patent/US11803127B2/en ；層級：全文
- 原文：「the pattern of the fingerprint for the immediately preceding layer 510 b is largely dissimilar to the sort map fingerprint 500 , it is likely that the root cause issue for the out of specification probe measurements 505 are caused during processing of the layer corresponding to fingerprint 510 c .」
- 適用條件：比的是同一片晶圓前後不同層的量測指紋，用來定位是哪一層出問題；不是比兩個產品，也不是判斷機台好壞。

**細線對焦距比較敏感（沿用，未重查）**
- Mack 1995：「As feature sizes decrease, their sensitivity to focus errors increases dramatically.」（../s14/s1_evidence.md，A1）
- Cornell CNF 手冊：「DOF varies with feature size, so the stated values are measured when printing the minimum feature size but become larger as the feature size increases.」（../s14/s1_evidence13.md，附錄「補 A」）

[D] 參數：無。

缺口
- 沒有來源寫「同一台機上，細線層出問題、粗線層正常」時的判讀步驟。
- 沒有來源寫工廠拿**兩個不同產品**在同一台機的結果互相比較。搜尋結果出現過良率公司的 "commonality analysis" 頁與一份 NASA 網站上的演講稿，前者 404、後者連線中斷，都沒有核對原文，不列為證據。
- 2a、2b 都是專利，沒有取得工廠作業文件。

---

## 3. 相鄰導線橋接會不會讓一個訊號傳到另一條線上；手機晶片是否同時管相機和聲音

### 3-1 橋接對訊號的影響
[S] 狀態：追回（兩個來源）

**3a. Sar-Dessai、Walker，"Accurate Fault Modeling and Fault Simulation of Resistive Bridges"（Texas A&M，檔名標 1998）**
- URL：https://people.engr.tamu.edu/d-walker/pubs/sardessai98.pdf ；層級：全文
- 原文：「shorts between normally unconnected nodes are expected to be the main type of manufacturing defect」
- 原文（不一定改變邏輯）：「Some resistive bridges can degrade the voltage level and circuit timing without affecting the logical function.」
- 原文：「two gates tied to the same bridged node can interpret the voltage at the bridged node as different logical values」

**3b. 維基 Bridging fault**
- URL：https://en.wikipedia.org/wiki/Bridging_fault ；層級：全文
- 原文：「a bridging fault consists of two signals that are connected when they should not be. Depending on the logic circuitry employed, this may result in a wired-OR or wired-AND logic function.」
- 原文：「If one driver dominates the other driver in a bridging situation, the dominant driver forces the logic to the other one」
- 適用條件：3b 的說法是一條線把另一條的邏輯值蓋過去，或兩者混成 AND／OR 的結果。

**3c. 沿用 F1（UCLA）**：相鄰線邊緣相連造成短路、可能導致晶片失效（../s14/s1_evidence13.md，F1）。

### 3-2 手機系統單晶片同時管相機和聲音
[S] 狀態：追回（兩個來源）；聲音編解碼器是否在同一顆晶粒上，未確認

**3d. Qualcomm，Snapdragon 8 Elite Mobile Platform Product Brief**
- URL：https://www.qualcomm.com/content/dam/qcomm-martech/dm-assets/documents/Snapdragon-8-Elite-SM8750-3-AB-Product-Brief.pdf ；層級：全文
- 原文（相機）：「Qualcomm Spectra™ Image Signal Processor」；「AI-ISP, Triple 18-bit ISPs」
- 原文（聲音）：「Dual Micro NPUs for audio and sensors」；「Qualcomm Aqstic™ audio codec」；「Qualcomm Aqstic smart speaker amplifier」
- 適用條件：這是「行動平台」的規格表，列出的項目不一定都在同一顆晶片上；文件沒有說明編解碼器與喇叭放大器是不是另外的晶片。

**3e. Android Authority，"What is an SoC?"（科技媒體）**
- URL：https://www.androidauthority.com/what-is-an-soc-telephone-chipsets-explained-1051600/ ；層級：全文
- 原文：「Image Processing Unit (ISP) — Converts data from the phone's camera into image and video files. Digital Signal Processor (DSP) — Handles more mathematically intensive functions than a CPU. Includes decompressing music files and analyzing gyroscope sensor data.」
- 適用條件：列的是「系統單晶片裡最常見的組成」。聲音部分講的是解壓縮音樂檔，不是推動喇叭。

[D] 參數：無。

缺口
- 沒有來源描述「相機的訊號因為橋接跑到聲音線路上」或任何使用者聽得到、看得到的症狀。
- 沒有來源說明相機電路和聲音電路的導線在晶片裡是不是相鄰。
- 3d 沒有寫明聲音編解碼器與放大器是否和相機處理器在同一顆晶粒。搜尋摘要有一件專利（US 10,012,691）說編解碼器可在晶片外或晶片內，網頁三度回應 503，未核對原文，不列為證據。

---

## 總缺口
1. 第 1 題：同一台機同一天印粗線層與細線層，沒有直接原文；ASML 說不同層用不同類型的機台。
2. 第 2 題：找到的都是孤立線對密集線、或同一片晶圓各層的比較；粗線對細線、產品對產品的判讀沒有找到。
3. 第 3 題：橋接影響訊號有來源；「相機影響聲音」這種具體情境沒有來源。
