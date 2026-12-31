# 證據包：黃燈（小警告）被按掉

2026-12-31，S1 蒐證。只列找到什麼，沒有判定。

- **層級**：
  - 一手＝打開原始文件本身（專利、標準、政府或學校規定、論文、原廠頁）。
  - 二手＝打開了，但它是在轉述別人的規則，或是廠商文章、教材。
  - 摘要＝只看得到論文摘要，看不到全文。
- 表裡的引述都對過抓下來的原文。沒打開成功的，不進表，放在「缺口」。
- 專利寫的是「一種做法」，不等於現場每台機台都這樣。
- 括號裡的中文是我寫的大意，不是原文。

---

## 1. 高度圖能不能自動抓到 chuck spot？警告和停機差在哪？

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| W-01 | 機台用高度圖自動找突起：超過門檻就標出來 | "If such unflatnesses exceed a predefined deviation threshold F, the areas in which these unflatnesses occur, are labelled as focus spots."（不平的地方超過預設門檻，就標成 focus spot） | https://data.epo.org/publication-server/rest/v1.2/patents/EP1457828NWA2/document.html （ASML 專利 EP1457828，[0037] 附近） | 一手 |
| W-02 | **大的停機，小的只記進檔案** | "If relatively large focus spots occur, they may cause processing to immediately cease, while smaller focus spots only need to be reported, in for example an administration file." | 同上，[0015]。美國版 US7012672 有同一句：https://patents.google.com/patent/US7012672B2/en | 一手 |
| W-03 | 可以設兩道門檻，分「嚴重」和「沒那麼嚴重」 | "different deviation thresholds are used to classify, for example, critical and less critical focus spots" | 同 W-01 | 一手 |
| W-04 | 會報給人看 | "a reporting system (9) arranged to report focus spots, for example to a user"（請求項 5） | 同 W-01 | 一手 |
| W-05 | 另一種做法：抓到就停機、亮燈、秀出那片的高度圖，等人處理 | "control signals are generated to the stepper 12 to halt the operation of the stepper 12 and illuminate the light 22" ／ "Execution then proceeds to step 212 to await corrective action on the stepper 12" | https://patents.google.com/patent/US6215896B1/en （步進機的專利，較早期） | 一手 |
| W-06 | 測高資料平常用完就丟，要另外下載才能長期監看 | "Wafer leveling data are usually used inside the exposure tool for ensuring good focus, then discarded."；案例含 "chuck drift monitoring" | https://api.openalex.org/works/doi:10.1117/12.2230389 （SPIE 9778，2016；DOI 10.1117/12.2230389） | 摘要 |
| W-07 | 有論文專門做「用測高資料自動抓 focus spot 和 chuck spot」 | "we present a focus spot monitoring framework to detect focus spots and chuck spots accurately by using wafer leveling data" | https://api.openalex.org/works/doi:10.1117/12.2657970 （SPIE 12494；DOI 10.1117/12.2657970） | 摘要 |
| W-08 | 浸潤式機台有自動清台子的功能，不用人動手 | "the SpotLess 2 Wafer Table Cleaning System automatically cleans excessive focus spots caused by particles on the exposure chuck without the intervention of an operator" | https://www.asml.com/en/products/duv-lithography-systems/twinscan-nxt1980di | 一手 |

**兩種來源不一樣的地方**：W-02 是「小的只記錄，繼續跑」；W-05 是「抓到就停」。兩種都有專利寫過。

---

## 2. 警戒線、管制線、OCAP

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| W-09 | 警戒線在管制線裡面，常設 2σ | "Warning limits on control charts are limits that are inside the control limits." ／ "By default, warning limits are set at 2-sigma." | https://help.sap.com/saphelp_mii150sp04/helpdata/EN/53/3041415f3410dae10000000a42189c/content.htm （SAP 製造軟體說明） | 二手 |
| W-10 | 落在警戒線和管制線之間：**再量一次**。超過管制線：才動手 | "If the mean lies between warning and action limits, take another sample" ／ "If the mean lies outside action limits, take action" | 同 W-09 | 二手 |
| W-11 | 警戒線早一點提醒，但假警報多很多：平均 22 點就會叫一次 | "Although the 2σ warning limits provide an early indication of a process change, they have a very low average run length value of ARL = 22." | https://skoge.folk.ntnu.no/prosessregulering/course-material/seborg-book-extra-material/c21ProcessMonitoring.pdf （Seborg 教科書第 21 章，大學課程放的） | 二手 |
| W-12 | 管制線（3σ）平均 371 點才假警報一次 | "you will have "false alarms" every 371 points on the average" | https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc32.htm （NIST/SEMATECH 手冊） | 一手 |
| W-13 | 一點超過 2σ 不算失控；**三點裡有兩點**超過同一側 2σ，才算 | "2 Out of the Last 3 Points Above +2 Sigma"（WECO 規則圖） | 同 W-12 | 一手 |
| W-14 | 管制線和規格是兩回事 | "Control Limits are used to determine if the process is in a state of statistical control (i.e., is producing consistent output)." ／ "Specification Limits are used to determine if the product will function in the intended fashion." | 同 W-12 | 一手 |
| W-15 | OCAP＝失控時照著查原因的行動表 | "If the process is out-of-control, the process engineer looks for an assignable cause by following the out-of-control action plan (OCAP) associated with the control chart." | https://itl.nist.gov/div898/handbook/pmc/section1/pmc14.htm | 一手 |
| W-16 | OCAP 的用意：小問題不要拖成大問題 | "By systematically addressing issues as they arise, the OCAP helps prevent minor problems from escalating into major defects" | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11360072/ （Sensors 2024，台灣一座半導體廠的晶圓測試站） | 一手 |

---

## 3. 警報怎麼分級？「確認」代表什麼？要不要留名字？

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| W-17 | GEM 的「警報」定義：可能危及人、設備或產品的異常 | "In GEM, an alarm is any abnormal situation on the equipment that may endanger people, equipment, or material being processed." | https://www.pdf.com/secs-gem-series-alarms/ （Cimetrix／PDF Solutions 解說 SEMI E30） | 二手 |
| W-18 | GEM 的警報只有「響著」和「解除」兩種狀態，沒有「有人按過了」 | "GEM alarms only have two states: each alarm is either SET or CLEAR." | 同 W-17 | 二手 |
| W-19 | 警報碼分類裡，警告和錯誤是分開的 | "PersonalSafety, EquipmentSafety, ParameterControlWarning, ParameterControlError, IrrecoverableError, EquipmentStatusWarning, AttentionFlags, DataIntegrity" | https://help.criticalmanufacturing.com/userguide/industrytemplates/semi/equipmentintegration/howto/configuringalarmmanagementbehavior/ （晶圓廠 MES 廠商，列出 SECS/GEM ALCD 分類） | 二手 |
| W-20 | 一份範本的對照：警告類＝不停動作、不停製程、黃燈 | 表格列 "3 (Warning)"：Stop Motion "No"、Stop Process "No"、Flash Beacon "Yellow"；"5 (Irrecoverable)"：兩欄都是 "Immediate"、"Red" | https://secsgem-docs.pages.dev/gem200/11-alarms （程邦系統科技的公開範本，**不是 SEMI 標準原文**，數值是示範用） | 二手 |
| W-21 | 同一份範本：警報歷史存在機台，附時間 | "Alarm history is logged locally with timestamp"；確認方式有 "Local HMI button" | 同 W-20 | 二手 |
| W-22 | 「確認」＝「我看到了」 | "operator action that confirms recognition of an alarm" | https://www.isa.org/documents/d/isa-public/isa-18-2-preview （ISA-18.2-2016 公開預覽，3.1.2） | 一手 |
| W-23 | 「我看到了」和「我處理好了」，可以是兩個不同的動作 | "typically used to differentiate between acknowledging the presence of a Condition and having done something to address the Condition" | https://reference.opcfoundation.org/specs/OPC-10000-9/4.3 （工業通訊標準 OPC UA 第 9 部分，不限半導體） | 一手 |
| W-24 | 後面那個動作叫 Confirm | "Operator action informing the Server that a corrective action has been taken to address the cause of the Alarm" | https://reference.opcfoundation.org/Core/Part9/v104/docs/3 （3.1.10） | 一手 |
| W-25 | 確認時可以寫說明，但**不是必填** | "Acknowledgement and the optional comment will be applied to the state identified with the EventId" | https://reference.opcfoundation.org/specs/OPC-10000-9/5.7.3 | 一手 |
| W-26 | 稽核紀錄會記「誰」和「什麼時候」 | "The ClientUserId identifies the user of the client requesting an action." ／ "ActionTimeStamp identifies the time the user initiated the action" | https://reference.opcfoundation.org/specs/OPC-10000-5/6.4.3 （按確認會產生稽核事件，見 W-25 那頁的 "AuditConditionAcknowledge"） | 一手 |
| W-27 | 學校無塵室：錯誤都要寫進機台紀錄本 | "All errors and issues must be entered in the tool log books." | https://wiki.nanofab.ucsb.edu/wiki/Lab_Rules （加州大學聖塔芭芭拉分校，頁面 2026-06-04 更新） | 一手 |

**反例**：有一家整合軟體寫，SECS 的機台警報在機台上不能按確認。"Alarms are not acknowledgeable on the equipment and therefore should not be acknowledgeable in WinCC OA"（https://www.winccoa.com/documentation/WinCCOA/latest/en_US/Secs/topics/secs_eq_alarms.html ，二手）。所以「機台螢幕上有一顆『知道了』」這件事，在 GEM 這一層沒有對應；機台自己的畫面怎麼做，見缺口。

---

## 4. 警報疲勞

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| W-28 | 晶圓廠：門檻沒人調，警報就變成噪音，沒人理 | "FDC systems need regular staff to monitor and adjust thresholds or else the alerts become a nuisance and are ignored" | https://semiengineering.com/new-frontiers-in-fault-detection-and-classification/ （引 Cohu 的 Herlocker） | 二手 |
| W-29 | 太緊會被洗版，太鬆會漏 | "if the thresholds are too tight, you get spammed with alerts, and if they are too generous, faults are missed" | 同 W-28 | 二手 |
| W-30 | 假警報多了，人就不信系統 | "teams get nuisance alarms. And after enough of those, people stop trusting the system." | https://blogs.sw.siemens.com/electronics-semiconductors/2026/08/13/ai-driven-predictive-maintenance-solving-semiconductor-fab-uptime-challenges/ | 二手 |
| W-31 | 製程工業：警報太多，會漏看重要的 | "an operator unintentionally missing or ignoring important alarms because they are overwhelmed by the number of alarms" | https://orf.od.nih.gov/TechnicalResources/Documents/Technical%20Bulletins/22TB/Alarm%20Management%20%20May%202022%20Technical%20Bulletin_508%20.pdf （美國 NIH 技術通報） | 一手 |
| W-32 | 真實事故：爆炸前 11 分鐘，兩個人要處理 275 個警報 | "In the last 11 minutes before the explosion the two operators had to recognise, acknowledge and act on 275 alarms." | https://www.hse.gov.uk/pubns/chis6.pdf （英國 HSE，1994 年 Texaco 煉油廠） | 一手 |
| W-33 | HSE 教人自查：是不是一整排警報被連著按掉？ | "Are there nuisance alarms, eg are large numbers of alarms acknowledged in quick succession, or are audible alarms regularly turned off?" | 同 W-32 | 一手 |
| W-34 | 每個警報都該有定好的處理方式 | "Every alarm should be useful and relevant to the operator, and have a defined response" | https://www.hse.gov.uk/humanfactors/topics/alarm-management.htm | 一手 |
| W-35 | EEMUA 對「確認」的定義，也只到「認出來了」 | "The operator action that indicates recognition of a new alarm." | https://eemua.org/glossary/a/acknowledge | 一手 |
| W-36 | 晶圓廠：小異常比大異常更容易拖很久 | "Catastrophic excursions have a large initial impact but are almost always detected quickly. By contrast, smaller “micro-excursions” sometimes last for weeks" | https://www.semiconductor-digest.com/?p=1934 （講的是檢測抓異常，不是警報被按掉） | 二手 |

---

## 5. 新人看到小警告，該怎麼做？

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| W-37 | **沒受過訓練，不准自己清掉錯誤** | "Without proper training or posted procedures, users may not clear out errors or try undocumented procedures to get samples out of machines. They must contact the responsible engineer for assistance." | https://wiki.nanofab.ucsb.edu/wiki/Lab_Rules （那間無塵室有 ASML 步進機） | 一手 |
| W-38 | 機台一響：先回報，再找負責的工程師，不要自己修 | "Do not attempt to fix the problem unless you have training from the responsible engineer." ／ "Please note in the log books that there is a problem with the tool and that the staff has been contacted." | 同 W-37 | 一手 |
| W-39 | **犯錯可以，藏起來不行** | "Mistakes are tolerated and may result in required retraining, but hiding mistakes is immediate grounds for lab suspension." | 同 W-37 | 一手 |
| W-40 | 另一所學校：有問題馬上報 | "If you encounter any problems while operating the machine, report them immediately in CORAL so that the staff can address them in a timely fashion." | https://web.mit.edu/mitnano-sops/www/sops/rie-2chamber-amat-p5000-sop.pdf （MIT.nano，蝕刻機） | 一手 |
| W-41 | 台灣一座半導體廠的 OCAP：作業員停機，並馬上報給製程工程師和維修 | "the operator immediately shuts down the wafer probing test equipment and reports the situation to the process engineer and maintenance team" | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11360072/ （條件是良率低於門檻，**不是小警告**） | 一手 |

---

## 6. 怎麼判斷是台子，不是晶圓？

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 證據層級 |
|---|---|---|---|---|
| W-42 | 不同晶圓都在同一位置 → 多半是台子髒 | "When focus spots appear at identical or near-identical positions for different wafers, this is most likely caused by substrate holder contamination (so-called "chuck-spots")." | https://data.epo.org/publication-server/rest/v1.2/patents/EP1457828NWA2/document.html （[0007] 附近） | 一手 |
| W-43 | 方法：把好幾片的高度圖拿來比 | "Comparing wafer height maps from several wafers can indicate focus spots due to contamination or unflatness of the substrate table." | 同 W-42 | 一手 |
| W-44 | 只出現在一片 → 另一類，也認得出來 | "Focus spots occurring on a single wafer may also be identified." | 同 W-42 | 一手 |
| W-45 | 同位置、好幾片 → 台子多半髒了，要清 | "If focus spots are detected at a consistent location on several wafers, the wafer chuck is likely contaminated and must be cleaned." | https://patents.google.com/patent/US7370659B2/en （美光專利） | 一手 |
| W-46 | 灰塵黏在台子上，會一片接一片害下去 | "In many cases, the particle that caused the defect adheres to the chuck itself, causing the defocusing error to be multiplied over several wafers until detected by visual or automated optical inspection." | https://patents.google.com/patent/US6682406 | 一手 |
| W-47 | 沒有即時抓到，可能影響上百片 | "it is not unlikely that hundreds of wafers could be detrimentally affected before the problem is corrected" | https://patents.google.com/patent/US6215896B1/en | 一手 |

---

## 缺口

**查不到（試過的路徑）**

1. **量產曝光機真正的畫面和文案**：ASML、Nikon、Canon 的 chuck spot 警告長什麼樣、叫什麼名字、門檻幾奈米、會不會亮黃燈，查不到。試過搜尋 `ASML TWINSCAN "chuck spot" "focus spot" monitoring alert warning limit`，只有專利和產品頁。W-02 只說小的「記進檔案」，沒說會跳燈或要人按。
2. **機台本機畫面有沒有「知道了」鈕、會不會留名字**：查不到曝光機的來源。W-22 到 W-26 是一般工業標準；W-20、W-21 是範本。
3. **「有人按掉小警告，幾天後出事」的半導體公開案例**：查不到。只有「警報太多會被忽略」的說法（W-28、W-30），都是廠商或業界受訪者講的，沒有同儕審查的數據。
4. **半導體廠「超過警戒線（還沒到管制線）要做什麼」的 OCAP 原文**：查不到。W-10 是軟體說明的通則。
5. **真正晶圓廠給新人的「不要自己清警報」規定**：查不到。W-37 到 W-40 都是大學無塵室。
6. **要連續幾片同一位置才算台子**：查不到片數。來源只寫 "several wafers"。
7. **把晶圓轉個角度再量一次，看高點跟誰走**：這次沒有專門搜尋，手上的來源也沒寫到。
8. **SEMI E5、E30、E10 原文**：要付費，沒打開。E10 搜過一次，只看到它在定義停機時間和可靠度，沒看到講警報分級。

**沒打開成功，只有搜尋摘要（不算證據，要用得先補開）**

- 亞利桑那州立大學的 P5000 鍍膜機操作文件：摘要說紅色是故障、會停、要通知維修；**黃色是警告，常會自己恢復、機台繼續跑，但仍要通知維修；碰一下黃色那行就清掉**。這和我們的劇情最像，可是原檔打開是 404。https://cores.research.asu.edu/sites/default/files/2019-10/Applied%20Materials%20P5000%20CVD%20processes%20and%20procedures_0.pdf
- Geo SCADA 的「確認並附註」說明頁：擋掉（403／503）。
- 台積電專利 US9829806（focus spot monitor）：這次回 503。舊檔 `fab_v4/realism/evidence_guide_b.md` 第 13 節有引述。
- ISA-18.2 對「nuisance alarm」的定義：公開預覽沒收這一條。

**和劇情對照時，兩邊並排（沒有判定）**

| 劇情 | 來源 |
|---|---|
| 小警告跳出來，機台繼續跑 | W-02：小的只記錄。W-05：另一種做法是抓到就停 |
| 有人按「知道了」 | W-22、W-35：確認＝認出來了。W-18：GEM 層沒有「確認」這個狀態 |
| 「還在規格內」 | W-14：警戒線、管制線和規格是不同的線 |
| 玩家在紀錄裡找到 | W-02 記進檔案；W-21 警報歷史附時間；W-26 有「誰」「何時」。W-25：說明可以不寫 |
| 三天沒人管，台子還是髒的 | W-08：有的浸潤式機台會自動清台子 |
| 約 4 微米的灰塵，三天前只有「一小點偏高」 | US6682406（已打開）："a particles smaller than 1 micron resting under the wafer surface between the stage and the wafer are enough to create a non-planer discontinuity"（不到 1 微米就夠了）。同一粒灰塵先小後大的過程，沒有專門搜尋，手上的來源也沒寫到 |
