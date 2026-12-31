# 證據包：要問工程師的題目（第 1、2、3、4、8、9、10 題）

2026-12-31，S1 蒐證。只列找到什麼，沒有判定，也沒有修改建議。題號照 `ask_engineers.md`。

- **層級**：
  - 開頁＝打開原頁或原始檔，引述對過抓下來的原文。
  - 摘要＝只看到搜尋結果或資料庫裡的論文摘要，沒看到全文。
- 專利寫的是「一種做法」或「作者說業界常這樣」，不等於每座工廠都這樣。
- 括號裡的中文是大意，不是原文。查看日期全部是 2026-12-31。
- 遊戲位置：`chip.js`、`chip.model.js`、`story.js` 在 `sources/prototypes/fab_v6/`；yaml 在 `halls/semi/`。

## 先看這裡：和遊戲寫法對不齊的地方

| 題 | 遊戲寫的 | 來源寫的 | 編號 |
|---|---|---|---|
| 2 | 常溫 25 度量一輪 | 找到的低價感測標籤晶片，是只在**一個溫度**量，但那個溫度是 35 °C | QA-04 |
| 4 | 每分鐘 0.5 mTorr | 差很多：一份專利舉例 0.1 到 1（含 0.5），另兩份舉例約 0.002 以下；兩份大學機台文件是 10 | QA-13 到 QA-16 |
| 8 | 用強光和放大鏡頭找 | 專利說用手電筒**很難看清楚**，還可能弄壞機台內部；它的做法是機台裡裝固定的平行白光燈 | QA-22、QA-23 |
| 9 | 換過管路接頭，關抽氣閥測 | 典型測法另外會關氣體管路的閥。那個閥之前（上游）的管路和流量控制器，測不到 | QA-25、QA-26 |
| 10 | 洗太久，線一乾就倒 | 有論文確認顯影時間縮短，倒線變少；原因寫的是顯影液滲進光阻底部，和線的側壁角度改變 | QA-29 |

---

## 第 1 題　鍍膜太薄能不能補鍍？太厚怎麼處理？

**遊戲原句**

- `chip.model.js:43`：「膜太薄。等一下一挖就破。」「不用重來，再噴一點就好。」「膜太厚。等一下挖不到底。」「早一點放開。」
- `chip.js`，`DO.film`（重來按鈕）：「換一片，重鋪一層」
- yaml 裡沒有找到補鍍、太厚重做的句子。

**已查過**：`evidence_chip.md` K-046、K-047，兩條都是查無。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QA-01 | US6417014B1，AMD，2002，減少各片鍍膜厚度差異 https://patents.google.com/patent/US6417014 | "If the thickness of the deposited wafer is not within tolerances, the wafer is re-worked (e.g., polished if too thick or subjected to another deposition if too thin)." | 厚度超出容許範圍就重工，例如太厚就磨、太薄就再鍍一次。 | 開頁 |
| QA-02 | 同上 | "This rework is costly because it ties up the tools necessary for the rework to process only a limited number of wafers." | 重工很貴，機台被占住，只為了處理少數幾片。 | 開頁 |
| QA-03 | US5950109A，分次鍍膜再送回機台 https://patents.google.com/patent/US5950109A/en | "substrates from the first run cassette are reloaded back into the apparatus and additional deposition steps are performed so that additional intermediate films may be deposited on the reloaded substrate" | 晶圓送回機台，在原本的膜上再鍍幾層。這是**預先排好的分次鍍膜**，不是救太薄的膜。 | 開頁 |

QA-01 的脈絡：同一份專利的例子是電漿輔助化學氣相沉積（PECVD）。

**缺口**

- 「太薄就再鍍、太厚就磨」只有一份 1999 年申請的專利直接寫，沒有第二個獨立來源。哪些膜可以補、哪些不行，查無。
- 「太厚就整片換掉」或「去掉整層重鍍」當作標準做法，查無。試過：strip and redeposit、thickness rework、re-deposition、second deposition。

---

## 第 2 題　便宜的感測器晶片，常溫量一輪夠不夠？

**遊戲原句**

- `chip.model.js:72`：「多測了溫度，一顆就變太貴。」「茶園沒有很冷，也沒有很燙。」「常溫量一輪就夠了。」
- `chip.model.js:71`（對照，其他用途）：「常溫是好的，換個溫度就壞了。」「冷的、熱的，都各量一輪。」
- `chip.js:83`：「零下 40 度／常溫 25 度／高溫 125 度」「溫度是教學值。真的要照用途訂。」
- `chip.model.js:25`：盆栽感測器「要很便宜」「每一株都要放一顆」

**已查過**：`evidence_chip.md` K-092（低價感測器沒有來源）、K-089（AEC-Q100 溫度等級）。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QA-04 | ams SL13A 資料表（內建溫度感測的 RFID 標籤晶片）https://www.mikrocontroller.net/attachment/287172/SL13A_Datasheet.pdf | "Limits are 100% production tested at TA = 35°C. Limits over the operating temperature range are guaranteed by design." | 每一顆出廠都在 35 °C 測；整個工作溫度範圍的規格，由設計保證。 | 開頁 |
| QA-05 | 同上 | "Tested wafer (8”)"；"The real time oscillator frequency is trimmed on wafer sort at 35°C." | 可以整片測好的 8 吋晶圓出貨；晶圓測試時在 35 °C 調校。 | 開頁 |
| QA-06 | ams SL900A 資料表（同一家、同類產品）https://www.mouser.com/datasheet/2/588/AMS_SL900A_Datasheet_EN_v5-1214833.pdf | "Limits are 100% production tested at TA = 35°C. Limits over the operating temperature range are guaranteed by design." | 同 QA-04。 | 摘要（原檔被擋） |
| QA-07 | US8030954B1，Xilinx，用常溫測試篩出冷熱會壞的晶片 https://patents.google.com/patent/US8030954 | "Testing a device at a temperature hotter than room temperature can be twice as costly, and testing a device at a temperature colder than room temperature can be four to six times as costly." | 高溫測試的成本可以是常溫的兩倍，低溫可以是四到六倍。 | 開頁 |
| QA-08 | 同上 | "Other devices are 100% tested at room temperature and high temperature, but are only sampled for testing at cold temperature. Unfortunately, sampling cannot assure the required quality for all IC products, and price constraints often preclude 100% cold testing of high-volume parts." | 有些晶片常溫、高溫全測，低溫只抽測。抽測不能保證品質；大量生產的晶片，常因為價格不能每顆都做低溫測試。 | 開頁 |
| QA-09 | TI LMT90 資料表（類比溫度感測器，列出家電與消費電子用途）https://www.ti.com/lit/gpn/LMT90 | "Trimming and calibration of the LMT90 at the wafer level supports long-term availability, low cost and consistent accuracy (±3°C at 25°C, ±4°C over temperature range)." | 在晶圓上就調校好，成本低。沒有寫測幾種溫度。 | 開頁 |

**缺口**

- 找到「只在單一溫度全測」的實例，只有同一家公司的兩顆晶片，溫度是 35 °C，不是 25 °C。
- 明寫「土壤或農業感測器只測常溫」的來源：查無。茶園實際氣溫沒有查。
- FormFactor 有文章提到早年多半只在兩個溫度做晶圓測試（摘要，原頁被擋），沒有列進表。

---

## 第 3 題　清洗時，機台的蓋子是關著的嗎？

**遊戲原句**

- `chip.js:29`：「示意圖。真的機台清洗時，蓋子是關著的。」
- `chip.model.js:36`：「光阻用完了，要去掉，再把晶圓洗乾淨。」
- `chip.model.js:59-64`：清洗順序「用電漿燒掉光阻、用藥水洗掉碎屑、用純水沖乾淨、高速甩乾」
- `art.yaml:229-241`（`img/p_clean.webp`）、`art.yaml:649-663`（`film/p_clean.mp4`）：單片式清洗機裡面的近景

**已查過**：`ask_engineers.md` 註明只查到一份專利。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QA-10 | US8197606B2，東京威力科創（TEL），單片清洗 https://patents.google.com/patent/US8197606B2/en | "Window part 16 is in a close state except when wafer W is loaded or unloaded. the cleaning process of wafer W is performed within external chamber 2." | 除了放進、取出晶圓，窗口都關著；清洗在腔體裡進行。關著可以防止裡面的氣體漏出來。 | 開頁 |
| QA-11 | US7306002B2，單片旋轉清洗 https://patents.google.com/patent/US7306002B2/en | "an upper enclosure structure 102 and a lower enclosure structure 104, which provide an enclosed cleaning chamber 106 when the upper and lower structures are closed" | 上下兩半合起來，變成密閉的清洗腔；上半抬起來才能放晶圓。 | 開頁 |
| QA-11b | US11282728B2，台積電，濕式製程腔門的污染控制 https://patents.google.com/patent/US11282728B2/en | "during the wet processing of wafer 104 and/or after completion of the wet process while processing chamber door 202 is in a closed position" | 濕式製程進行中或剛做完時，腔門是關著的。 | 開頁 |
| QA-12 | FSI International 文章，Solid State Technology，2009 https://sst.semiconductor-digest.com/issue/?id=16350 | "The closed chamber design of FSI's Orion single wafer cleaning system makes it possible to control oxygen levels in the process environment" | 原廠的單片清洗機用密閉腔，才能控制裡面的氧氣。文章把它稱為「unique」（獨特）的設計，當作賣點。 | 開頁 |
| QA-12b | 亞利桑那大學，Semitool ST-2700 沖洗甩乾機操作步驟 https://www.cores.arizona.edu/sites/default/files/attachments-service/spinrinsedryer100-150_0.pdf | "11) Close chamber lid. 12) Press the green START button to initiate processing." | 先蓋上腔蓋，再按開始。 | 開頁 |
| QA-12c | 德州農工 AggieFab，Shellback 沖洗甩乾機操作文件 https://aggiefab.tamu.edu/wp-content/uploads/2026/02/SOP-Shellback-SRD_Rev-A.pdf | "L. Close the chamber lid." | 放好晶圓盒後，蓋上腔蓋，再選配方。 | 開頁 |
| QA-12d | 蒙大拿州立大學，沖洗甩乾機 https://mmf.montana.edu/current-users/processes/miscellaneous/spin-dryer-operation.html | "Close door while still holding the Door Release Latch button until door is secure. Press Start button for desired spin rinse dryer." | 把門關緊，再按開始。 | 開頁 |

**缺口**

- 三份大學文件都是整盒晶圓的沖洗甩乾機，和遊戲圖上的單片式清洗機不同型；都寫「先關再開始」，沒有寫「沒關就不會動」。
- 單片式清洗機的關門狀態，來源是專利和一篇原廠文章；SCREEN、Lam 的產品頁沒有查到相關句子。
- QA-10、QA-11b 寫的是門或窗口，QA-11 寫的是上半蓋，不全是「蓋子」。
- 開放式濕式清洗槽（wet bench）這次沒有查。

---

## 第 4 題　壓升規格每分鐘 0.5 mTorr，與人工抄讀

**遊戲原句：規格**

- `fab/u6.yaml:606`：「這台的規格是每分鐘 0.5。今天呢？」
- `fab/u6.yaml:1001`：「規格這裡取每分鐘 0.5 mTorr，是教學值。真實的機台，每一台的規格都不同。」
- 題目條件：`fab/u6.yaml:800、1006、1110、1169、1201、1360、1383、1432、1515`（0.5）；`u6.yaml:1420`（0.6）
- `fab/proof2.yaml:1183、1202`：「每分鐘在 0.5 以內才合格（教學值）」
- `modules/MOD-SEMI-0704-DC.yaml:35、47`、`MOD-SEMI-0704-XP.yaml:44`：「每分鐘不超過 0.5 mTorr（教學值）」

**遊戲原句：人工抄讀**

- `fab/u6.yaml:608`：「我每五分鐘抄一次。你來算。」
- `fab/u6.yaml:357`：「所以每隔幾分鐘抄一次壓力，看它有沒有變慢。」
- `fab/u6.yaml:673、680`：「第一次抄」「第二次抄」

**已查過**：`evidence_st_b.md` U6-02（各系統差太多，沒有通用規格）、U6-03（自動測漏專利；人工抄表查無）。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QA-13 | US11635338B2，應用材料，2023，磊晶等熱製程腔 https://patents.google.com/patent/US11635338B2/en | "the maximum acceptable leak value may be user input and in some embodiments is about 0.1 mTorr/minute to about 1 mTorr/minute, such as about 0.3 mTorr/minute to about 0.7 mTorr/minute, such as about 0.5 mTorr/minute" | 可接受的最大漏率由使用者輸入，例子是 0.1 到 1，其中一個例子是約 0.5 mTorr／分。 | 開頁 |
| QA-14 | US9645125B2，Inficon https://patents.google.com/patent/US9645125B2/en | "No pumping is performed for 2 to 3 minutes of testing. The pressure in the chamber is plotted over time. In an example, <=2000 nTorr/min. is an acceptable rate of rise; more than that indicates a need for corrective action." | 關閥 2 到 3 分鐘；例子是每分鐘 2000 nTorr 以內可接受（換算約 0.002 mTorr）。 | 開頁 |
| QA-14b | US6349589B1，超高真空腔故障診斷 https://patents.google.com/patent/US6349589B1/en | "at a qualifying ROR of 1.5 × 10⁻⁶ torr/2 min or less, then the vacuum system has passed the ROR vacuum test" | 2 分鐘內升不到 1.5 × 10⁻⁶ torr 就合格（換算約 0.00075 mTorr／分）。這種腔體要抽到超高真空，和蝕刻機不同。 | 開頁 |
| QA-15 | 亞利桑那大學，Corial 210IL 電漿蝕刻機操作文件，7.3 節 https://mfc.arizona.edu/sites/default/files/2025-09/Corial_210IL_SOP.pdf | "Operation actions must be stopped if either the reactor leak rate is > 10 mT/min or the load-lock leak rate is > 20 mT/min." | 反應腔超過 10、傳送腔超過 20 mTorr／分，就要停下來保養。 | 開頁 |
| QA-16 | 亞利桑那州立大學，Applied P5000 CVD 操作文件 https://cores.research.asu.edu/sites/default/files/2019-10/Applied%20Materials%20P5000%20CVD%20processes%20and%20procedures_0.pdf | 搜尋結果轉述：製程腔 <10 mt/min、傳送腔 <20 mt/min；"If the Leak Up rates do not meet the specification, contact maintenance" | 每天開工前先量壓升；不合格就找維修。每個讀數記進 MES 系統。 | 摘要（原檔 404） |
| QA-17 | MIT labnetwork 討論串，STS 深矽蝕刻機，2019 https://mtl.mit.edu/pipermail/labnetwork/2019-March/003554.html | "Our LUR is 0.00 mTorr/min when new, but rises to 15-20 mT/m within a week." | 新密封圈是 0.00，一週內升到 15 到 20。這一串講的是**晶圓座的密封圈**，不是整個腔體的保養驗收。 | 開頁 |
| QA-18 | US11635338B2，同 QA-13 | "the pressure difference within a process chamber has limited ability to detect small leaks within the process chamber, such as leaks of less than about 1 mTorr, such as leaks of less than about 0.5 mTorr" | 單看壓力變化，很難看出很小的漏，例如不到約 0.5 mTorr。 | 開頁 |
| QA-19 | 真空系統測漏教學簡報（個人，2004，半導體情境）https://www.slideshare.net/ErnieMarks/interview-presentation-45623668 | "With the Chamber pumped down, close the Vacuum Isolation Valve. 2. Monitor and record the Chamber Pressure for several minutes." | 抽好後關隔離閥，看著並**記錄**腔體壓力幾分鐘；重複三次。 | 開頁 |
| QA-20 | SUNY 真空技術教材，實作 9.1 https://milnepublishing.geneseo.edu/intro-to-vacuum-tech-lab/?p=696 | "Close the roughing valve and start the timer. Take pressure measurements from the absolute pressure vacuum gauge every 5-10 sec for about 2-3 minutes and record them in Table 9.1." | 關閥、按計時器，每 5 到 10 秒讀一次，共 2 到 3 分鐘，填進表格。這是**教學實驗**。 | 開頁 |
| QA-21 | Lam 蝕刻機等保養復機文章，Solid State Technology https://sst.semiconductor-digest.com/issue/?id=17550 | "Finally, the process chamber is isolated from the pump and monitored for rate of rise (or leak-back). If the base pressure and rate-of-rise test are acceptable, the process chamber is considered for process qualification." | 保養後先抽氣，再和幫浦隔開看壓升；兩項都過，才進入製程驗證。沒有給數字。 | 開頁 |

**數字放在一起看**（單位都換成 mTorr／分）：約 0.00075（QA-14b，超高真空腔）、約 0.002（QA-14）、0.1 到 1（QA-13）、10（QA-15、QA-16）。

**缺口**

- 原廠保養手冊的壓升規格：查無公開版本。0.5 只有一份專利直接寫到。
- 量產廠保養後「人工抄讀」：查無。找到的人工記錄，是一份個人教學簡報和一份學校教材；QA-16 是人把讀數記進電腦系統。
- 每 5 分鐘抄一次、抄 25 分鐘的節奏：查無。找到的測試時間多半是 2 到 10 分鐘（QA-14、QA-20；US6629450B2 的計時器例子是 10 分鐘，https://patents.google.com/patent/US6629450 ，開頁）。

---

## 第 8 題　找台子上的微粒，現場會用強光照著看嗎？

**遊戲原句**

- `story.js:173`：「照著紅點的位置，用強光和放大鏡頭找」
- `story.js:170-185` 前後文：「我打開面板，去看台子」「……就一粒？」「只有頭髮的二十分之一粗。」
- `fab/items.yaml:753、758`：台子上的微粒會把晶圓局部墊高；清潔石可以磨掉（這兩句沒有寫怎麼找）

**已查過**：`fab_v4/realism/evidence_A.md` A-30（人眼約看得到 10 微米；做法查無）、A-31（用高度圖找）；`evidence_story.md` 甲-131。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QA-22 | US7319517B2，三星電子，2008，曝光機晶圓座照明裝置 https://patents.google.com/patent/US7319517B2/en | "As the wafer chuck is in a dark state one can detect whether foreign substances exist thereon by observing the surface of the wafer chuck by projecting light onto the wafer chuck. However, when an instrument such as a flashlight is used to illuminate the surface of the wafer chuck it is difficult to observe the existence of foreign substances and to determine whether to clean the wafer chuck. Furthermore, the interior of the exposure device may be damaged by mistakenly using a flashlight to observe pollutants." | 晶圓座在機台裡很暗，要打光才看得到上面有沒有異物。但用手電筒很難看清楚，也難決定要不要清；不小心還會弄壞機台內部。 | 開頁 |
| QA-23 | 同上 | "the beam of parallel rays penetrated from the collimator lens is diffusedly reflected by foreign substances of the wafer chuck, thus a user can check a position of the foreign substances" | 它的做法：機台內壁裝白光燈，用透鏡變成平行光照晶圓座。異物會把光散開，人就看得到位置，再去清。 | 開頁 |
| QA-24 | US5978078A，曝光機晶圓座微粒檢查 https://patents.google.com/patent/US5978078 | "a laser-scatter inspection subsystem may be used that includes reflecting a laser beam off a surface of the chuck with a light detector receiving scattered light when a particle is encountered" | 另一種做法：用雷射掃晶圓座，偵測器收到散射光，就代表那裡有微粒。也可以用攝影機拍下來比對。 | 開頁 |

**缺口**

- 直接寫「打光、用眼睛找晶圓座異物」的來源，只有 QA-22、QA-23 這一份專利；它同時證明有人用手電筒，也說手電筒不好用。
- 「放大鏡頭」：查無。
- 專利沒寫看得到多小的異物。遊戲那粒是頭髮的二十分之一，A-30 查到的人眼極限約 10 微米（會散射光的微粒），兩個數字還沒對過。
- 原廠（ASML、Nikon、Canon）維修手冊：查無公開版本。

---

## 第 9 題　換過的接頭在不在壓升測試範圍？關哪個閥？

**遊戲原句**

- `modules/MOD-SEMI-0704-DC.yaml:35`：「一台白天剛換過腔體上管路接頭的蝕刻機，關上抽氣閥做壓升測試。」
- `modules/MOD-SEMI-0704-DC.yaml:41`：「找漏：先查白天換過的管路接頭，再用氦氣測漏儀確認」
- `modules/FAB.yaml:291`：「白天剛動過的接頭最可疑。」
- `fab/u6.yaml:325`：「先抽到很低的壓力，再把抽氣閥關上，看壓力多快升上來。」
- `fab/u6.yaml:176`：「沉積機的進氣接頭鬆了，空氣一直漏進來。」
- `fab/proof2.yaml:1202、1217`：「實驗室的一段真空管，上個月換過接頭」「先查換過的接頭」
- `modules/STD-LP-SEMI-0701.yaml:41`：「腔體側面的接頭鬆了一點」
- 其他換過的零件是密封圈或觀察窗：`fab/u6.yaml:351、1006、1183`、`MOD-SEMI-0704-XP.yaml:40`、`STD-LP-SEMI-0704.yaml:7`

**已查過**：舊證據檔沒有專門查「哪些管路在測試範圍內」。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QA-25 | US12685071B2，台積電，2026，改良的機台測漏 https://patents.google.com/patent/US12685071B2/en | "In a typical leak check, the MFCs of the process gas lines are isolated by closing the upstream and downstream valves which are controlled by a common pneumatic control line to open and close together, thus isolating the downstream components of the semiconductor wafer processing tool such as the mixing manifold and the process chamber. A leak check is then performed on the isolated downstream components" | 典型測漏時，流量控制器前後兩個閥一起關。測得到的是下游：氣體混合管和製程腔。 | 開頁 |
| QA-26 | 同上 | "the leak check is only performed up to the closed downstream valve, and does not leak check the MFC or the upstream valve" | 只測到關著的下游閥為止，流量控制器和上游閥測不到。這份專利的改良，就是讓上游也測得到。 | 開頁 |
| QA-27 | US6349589B1，真空腔故障診斷 https://patents.google.com/patent/US6349589B1/en | "the ROR is measured by closing off the gate valve and measuring the pressure over a period of time, e.g. 2 minutes." | 量壓升時，關的是幫浦和腔體之間的閘閥，例如量 2 分鐘。 | 開頁 |
| QA-27b | US11635338B2，應用材料，同 QA-13 | "a chamber isolation valve 271 is disposed between the exhaust gas outlets 216 and the exhaust pump 257" | 關的是排氣口和幫浦之間的隔離閥。 | 開頁 |
| QA-28 | Solid State Technology 文章，同 QA-21 | "the root cause of the high partial pressure of HCl was a result of Cl2 in the gas manifold, likely due to a leaky MFC valve" | 實例：濕式清潔保養後，壓升測試沒過。技術員先以為是水氣，後來查出氣體管路裡有氯氣，多半是流量控制器的閥關不緊。 | 開頁 |

另有一份氣體管路專用的測漏專利（US12031885B2，https://patents.google.com/patent/US12031885B2/en ，開頁）：靠開關不同的閥，分段檢查管路是否漏氣；用流量控制器自己的壓力讀數，不是用腔體的壓力計。

**缺口**

- 遊戲寫的是「腔體上管路接頭」。照 QA-25，接頭在下游閥和腔體之間就在範圍內，在閥的上游就不在。遊戲沒有寫是哪一段，哪一種接頭在保養時最常換也查無。
- 進氣接頭漏氣時，漏進來的是外面空氣還是管路裡的氣體，QA-28 只有氯氣的例子。

---

## 第 10 題　顯影太久，光阻線真的會倒嗎？

**遊戲原句**

- `chip.model.js:56`：「洗太久。線變得很細，一乾就倒了。」「早一點喊停。這一道還能重來。」「45 到 75 秒之間，就喊停。」
- `chip.js:67`：「時間，綠色的範圍是 45 到 75 秒」
- yaml 裡沒有找到倒線的句子。

**已查過**：`evidence_chip.md` K-064（變細有來源；倒掉是乾燥時的毛細力；「顯影過久造成倒線」查無）。

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QA-29 | Tamada、Sanada，SPIE 5039，2003，〈Improvement of resist process margin with short develop time process〉https://api.openalex.org/works/doi:10.1117/12.483752 （DOI 10.1117/12.483752） | "It was also confirmed that the pattern collapse was reduced by shortening develop time. It is suggested this phenomenon is correlated to the penetration of developer into the resist-substrate interface as well as the change in pattern wall angle as a function of develop time." | 實驗確認：顯影時間縮短，倒線變少。推測是顯影液會滲進光阻和底層之間，線的側壁角度也會隨時間改變。用的是兩種 193 奈米正光阻。 | 摘要 |
| QA-30 | US8202682B2，東京威力科創（TEL）https://patents.google.com/patent/US8202682 | "The collapse of the resist pattern 3c is because the BARC 2 formed under the resist pattern 3c is eroded by the developer." | 另一個實驗：線倒掉，是因為**底下的抗反射層**被顯影液侵蝕，不是線變太細。那是第二次顯影、顯影液溫度過高的情況。 | 開頁 |
| QA-31 | US8716139B2，台積電 https://patents.google.com/patent/US8716139 | "in some instances, small or narrow photoresist structures peel away from an underlying layer during development" ／ "Undercutting reduces an amount of contact between the photoresist and the underlying layer, thereby further reducing the adhesion therebetween." | 細小的光阻在顯影時會從底層剝離；底部被掏空，接觸面積變少，更黏不住。沒有提到時間太久。 | 開頁 |
| QA-32 | 極紫外光阻倒線研究，SPIE，2005，DOI 10.1117/12.598763 https://doi.org/10.1117/12.598763 | "Adhesion failure occurs when capillarity pressure on the pattern become stronger than the attractive Van der Walls forces assuring the pattern adhesion on the substrate. Mechanical failure occurs once the lines deflection exceeds the mechanical breaking resistance of the resist." | 乾燥時水的拉力，會讓線整條脫離底層，或彎到折斷。兩種倒法。 | 摘要 |

**缺口**

- 「顯影時間越長，越容易倒」目前只有 QA-29 直接寫到，而且只看到摘要，沒有看到比較了幾秒和幾秒。
- 45 到 75 秒是不是倒線的界線：查無。
- 教科書或光阻原廠的除錯表：沒有找到直接寫「過顯影會倒線」的句子。喬治亞理工的頁面說過顯影會讓線變細、角變圓（摘要，原頁已經 404）。

---

## 這次試過、沒有用上的

- 網路搜尋 21 次。Google Patents 有幾份被擋，後來有重抓成功的才標「開頁」。
- US12072267B2（保養後自動復機）這次打不開，沒有新內容，沿用 `evidence_st_b.md` U6-03。
- US7611825、US6569692（光阻倒線、顯影時間控制）沒有打開，沒有引用。
