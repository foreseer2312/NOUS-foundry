# S1 證據包：工作站 u5 到 u8（2026-12-31）

範圍：`halls/semi/fab/u5.yaml` 到 `u8.yaml`，加 `sources/prototypes/fab_v6/st/` 的 play.js、mods.js、rules.js 裡玩家看得到的字。位置寫法「u5:55」＝`halls/semi/fab/u5.yaml` 第 55 行；「play.js:78」＝`sources/prototypes/fab_v6/st/play.js` 第 78 行。只寫找到什麼，不判對錯。

共 62 條，其中 19 條列在第一段。一條可能包含好幾個位置。

**層級說明**

- 開頁：打開原頁，在原文裡找到那一句。
- 摘要：只看到搜尋摘要，沒有打開原頁；引用前要再開頁核對。
- 卡片：對照現成事實卡，沒有重查。
- 內部：遊戲自己的兩句話互相比。
- 重算：用程式算的。
- 查無：找過，沒有對得上的來源。
- 常識，未查。／未查：沒有去找。

## 一、和來源對不起來、或查無（S2 先看）

| 編號 | 遊戲原句 | 另一邊原句 |
|---|---|---|
| U5-01 | u5:1762「C 爐今晚重新校正，再跑一片。之前量到 6,500，明天會量到多少？」；u5:1772「五千二！C 爐乖了！」 | ①「電性要等線路做好才量得到，所以今天報表上的偏高，常常是好幾週前某一站留下的」 ②"the four point probe measurement usually is performed after the annealing process… it is primarily used for testing wafers, for process development, qualification and controlling"（四點探針在退火後就能量，主要用在測試片）。遊戲沒說明隔天量的是監控片還是產品的 WAT |
| U5-02 | u5:848「壓力感測器的電阻層：n ＝ {n} × 10¹⁶／cm³」 | ①"Current commercial and research practice uses doping levels several orders of magnitude higher than Smith’s"（Smith 用 1.5–22.7 Ω·cm 的輕摻雜樣品）；"most research and commercial piezoresistive devices are p-type"（多數研究和商用壓阻元件是 p 型） ②"The p-type piezoresistor… is produced by boron implantation into the n-type (100) substrate"。題目帶入 1.5（或 0.75）× 10¹⁶；同一站摻的是磷 |
| U5-03 | u5:1263「公共衛生把這種比法叫做病例對照研究」 | "In investigating a food borne outbreak caused by participation in a common, contaminated meal, one is in fact doing a “retrospective cohort study.”"（同一餐引起的，其實是回溯性世代研究）。同份講義也寫：無法掌握用餐的人時，要找沒生病的對照，做 "Case-control vehicle exposure table"；零星病例用 "case-control study approach" |
| U5-04 | u5:598「濃度 n ＝ 2 × 10¹⁶／cm³，q ＝ 1.6 × 10⁻¹⁹ C，μ ＝ 1,200 cm²/(V·s)」；u5:735「μ ＝ 1,200 cm²/(V·s)」；u5:823「μ ＝ 1,200 cm²/(V·s)」；u5:835「μ ＝ 1,200 cm²/(V·s)」；u5:848「μ ＝ 1,200 cm²/(V·s)」；u5:865「μ ＝ 1,200 cm²/(V·s)」；u5:1683「μ ＝ 1,200 cm²/(V·s)」 | ①「這是教學值，濃度在 10¹⁶／cm³ 附近才適用」，只在這一處寫；左列各題沒寫 ②磷 1E16 → 0.53 Ω·cm（遊戲 0.52）、1E17 → 0.086、1E15 → 4.594。重算 μ：3×10¹⁵ 約 1,300、8×10¹⁵ 約 1,213、1×10¹⁶ 約 1,184、2×10¹⁶ 約 1,074；2×10¹⁶ 的電阻率約 0.29，遊戲 0.26，差約 12% |
| U5-05 | u5:1779「晶片上的元件會持續加倍」 | "the number of components per chip would reach 65,000; a doubling every 12 months"；1975 年改成 "a doubling every two years, rather than every year"。遊戲沒寫 1965 年的速度是每年一倍，下一句才說「修正成大約每兩年一倍」 |
| U5-06 | u5:374「退火的溫度不夠，磷卡在錯的位置，交不出電子，片電阻一樣偏高」；u5:415「退火的溫度不夠，很多磷交不出電子」；u5:1219「溫度不夠，磷交不出電子，片電阻就偏高」 | 方向：常規加熱要遠高於 900 °C，植入原子才成為替位；導電隨退火溫度增加；600 °C 可活化約 80–90%，視劑量而定。數量：「低劑量（10¹² 級）爐溫偏低就少約兩成」（6,500 對 5,208）的數字，查無 |
| U6-01 | u6:325「氣體從哪裡來？只有兩個來源」；u6:537「氣體變多，來源只有兩個：漏進來的空氣，和內壁吐出的水氣」；u6:349「不變慢的，來源用不完」；u6:1039「每段都升 3，是漏氣」；u6:1243「每段一樣多是漏氣」 | "the term includes surface desorption, true outgassing from the bulk of materials of construction, permeation, and virtual leaks"（還有材料本體釋氣、滲透、虛漏）；"Large numbers of O-rings on a small volume chamber can occasionally confound this technique due to the large amount of gas permeating in from the atmosphere"（O-ring 多、腔體小時，大氣滲透會混淆判讀）。同頁也寫："If the pressure continues to rise at a steady rate over time, you've got a leak" |
| U6-02 | u6:606「規格是每分鐘 0.5。今天呢？」；u6:800「規格是每分鐘不超過 0.5 mTorr」；u6:1006「規格是每分鐘 0.5」；u6:1110「規格是後段每分鐘不超過 0.5」；u6:1169「規格是每分鐘 0.5」；u6:1201「規格是後段每分鐘不超過 0.5」；u6:1360「規格是後段每分鐘 0.5」；u6:1383「規格是後段每分鐘 0.5」；u6:1420「超出規格（每分鐘 0.6）」；u6:1432「規格是每分鐘 0.5」；u6:1515「規格是每分鐘 0.5 mTorr」 | ①「規格這裡取每分鐘 0.5 mTorr，是教學值」，只在這一處寫 ②"too variable from system to system to determine any time specs as a universally acceptable test parameter"（各系統差太多，沒有通用規格） ③新機台 0.00 mTorr/min（摘要） ④設備專利常見 0.1–1 mTorr/min；S8 備註「這次沒查到來源」 |
| U6-03 | u6:357「每隔幾分鐘抄一次壓力」；u6:608「我每五分鐘抄一次。你來算。」 | ①"A method for automatically conducting a leak test for a vacuum system…"（自動測漏） ②保養後自動量壓升（摘要）。人工抄表的來源：查無 |
| U6-04 | u6:264「這樣做出來的咖啡豆會怎樣？」；u6:278「裡面還留著原本的空氣，氧氣和水氣會讓咖啡豆變質」 | "Nitrogen gas flushing is essential to coffee packaging"；"it is recommended to maintain a residual oxygen level of no more than 3%"（開頁）。只充氮可到殘氧約 1.5–3%（摘要）。「先抽氣再充氮」和「只充氮」的直接比較：查無 |
| U6-05 | u6:97「空氣沒有抽乾淨，顏色會走樣，甚至點不亮」 | "Heating the glass vaporizes contaminants on the inside of the glass tube so they can be pumped away during evacuation"（要抽走汙染物）。「顏色走樣、點不亮」的原句：查無 |
| U7-01 | u7:17「客戶退回一顆大晶片。角落裂了。」；u7:1252「補底部填膠。角落錯開 29 μm，佔凸塊高度 36%」；u7:1264「好，填膠。接點不密，用不到中介層。」 | ①「底部填膠成本低、效果直接，是覆晶封裝的基本對策」 ②"underfill was required to prevent the solder joints from failing during thermal cycling"（有機基板要填膠，不然循環時會壞） ③"without underfill, even a small chip failed before 300 cycles"（摘要，原檔打不開）。遊戲設定：20 mm 大晶片出貨時沒有填膠 |
| U7-02 | u7:1266「今晚再烤一輪。過了才算數。」；u7:1279「小的那顆測完了。」 | ①「在高溫和低溫之間來回幾百次以上」 ②"typical component level temperature cycle rates are in the range of 1 to 3 cycles per hour" ③"1000 temp cycles are usually performed, with interim… read points at 200X and 500X"（開頁） ④−40/+125 °C，1,000 次（開頁）。重算：500 次約 7 到 21 天 |
| U7-03 | u7:1254「每顆都量，錯開 29 μm 就挑掉」；u7:1261「每一顆都是 29。你要全部挑掉？」；u7:1282「量到 15 左右。差不多一半。」 | ①「這是最簡單的算法，沒有算進翹曲、錫本身的變形，也沒有算填膠」 ②有填膠時 "the average shear strains are reduced by an order of magnitude"（平均剪應變降一個量級）。29 和 14.5 是自由熱脹差的計算值；沒填膠的角落實測微米數：查無 |
| U7-04 | u7:717「晶粒 12 mm，接點不密，沒有填膠。循環測試 500 次後，角落裂了」 | ①"without underfill, even a small chip failed before 300 cycles"（摘要） ②套遊戲的條件，角落應變約 0.22，算出約 7 到 8 次；20 mm 的 0.36 約 2 次；10 mm 的 0.18 約 11 到 12 次。延性係數取 0.325，這次沒查到出處，只能看量級 |
| U7-05 | u7:930「植入體內的心律調節器：一年只做幾千顆」；u7:945「多花的錢換到了可靠度」 | ①2009 年全球新植入 737,840 台，更換 264,824 台（摘要，原頁擋爬蟲；這是全球總數，不是單一型號） ②"high temperature cofired ceramic substrates are common substrate technologies"（開頁，植入式去顫器）。用陶瓷是因為熱膨脹係數接近矽：查無，體內溫度幾乎固定 |
| U8-01 | u8:62「大晶粒沾到一粒，整顆都不能用」；u8:88「晶粒碰到一個致命的缺陷，整顆就不能用」；u8:89「像老式的聖誕燈串，斷一處，整串就不亮」 | ①「碰到一個就壞，是最簡單的起點」 ②"defective cores are disabled or bypassed and functional redundant cores are enabled to provide the intended number of cores"（壞的核心可以關掉，用備用核心補） ③RTX 2060 用同一顆 TU106，只開 30/36 個 SM（摘要） |
| U8-02 | u8:1270「我去清針！今晚整批重測！」；u8:1276「清完針，今晚整批重測」 | "a 300 mm wafer containing 1,200 die would receive 300 touch-downs… such a sequence would typically engage the wafer for several hours"（1,200 顆、一次測 4 顆、碰 300 次，一片要好幾小時）。遊戲一片 300 顆、4 個 site，重算每片碰 75 次；一整批一晚測不測得完：查無 |
| UI-01 | play.js:78「真實世界」；u5:976「情境：騎車上學」；u5:1263「情境：校外教學後」；u5:1523「情境：一件 1,000 元的外套」；u6:715「情境：高速公路的區間測速」；u6:1015「情境：腳踏車的輪胎」；u6:1272「情境：量體溫」；u7:433「生活裡的例子：」；u8:773「生活裡的例子：」；u8:1037「生活裡的例子：」 | 個案一律掛「真實世界」標籤；左列幾則自己寫「情境：」或「生活裡的例子」 |

## 二、逐條證據

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| U5-01 | u5:1762<br>u5:1772 | 「C 爐今晚重新校正，再跑一片。之前量到 6,500，明天會量到多少？」<br>「五千二！C 爐乖了！」 | ①內部 u5:387 ②US6777251B2 https://patents.google.com/patent/US6777251B2/en | ①「電性要等線路做好才量得到，所以今天報表上的偏高，常常是好幾週前某一站留下的」 ②"the four point probe measurement usually is performed after the annealing process… it is primarily used for testing wafers, for process development, qualification and controlling"（四點探針在退火後就能量，主要用在測試片）。遊戲沒說明隔天量的是監控片還是產品的 WAT | 內部＋開頁 |
| U5-02 | u5:848 | 「壓力感測器的電阻層：n ＝ {n} × 10¹⁶／cm³」 | ①Barlian 等 2009 回顧 https://pmc.ncbi.nlm.nih.gov/articles/PMC2829857 ②PMC7013386 https://pmc.ncbi.nlm.nih.gov/articles/PMC7013386 | ①"Current commercial and research practice uses doping levels several orders of magnitude higher than Smith’s"（Smith 用 1.5–22.7 Ω·cm 的輕摻雜樣品）；"most research and commercial piezoresistive devices are p-type"（多數研究和商用壓阻元件是 p 型） ②"The p-type piezoresistor… is produced by boron implantation into the n-type (100) substrate"。題目帶入 1.5（或 0.75）× 10¹⁶；同一站摻的是磷 | 開頁 |
| U5-03 | u5:1263 | 「公共衛生把這種比法叫做病例對照研究」 | 加州 CDFA／UC Davis PHR 250 講義 https://www.cdfa.ca.gov/ahfss/Animal_Health/PHR250/2007/VMPHR_250_O6.pdf | "In investigating a food borne outbreak caused by participation in a common, contaminated meal, one is in fact doing a “retrospective cohort study.”"（同一餐引起的，其實是回溯性世代研究）。同份講義也寫：無法掌握用餐的人時，要找沒生病的對照，做 "Case-control vehicle exposure table"；零星病例用 "case-control study approach" | 開頁 |
| U5-04 | u5:598<br>u5:735<br>u5:823<br>u5:835<br>u5:848<br>u5:865<br>u5:1683 | 「濃度 n ＝ 2 × 10¹⁶／cm³，q ＝ 1.6 × 10⁻¹⁹ C，μ ＝ 1,200 cm²/(V·s)」<br>「μ ＝ 1,200 cm²/(V·s)」<br>「μ ＝ 1,200 cm²/(V·s)」<br>「μ ＝ 1,200 cm²/(V·s)」<br>「μ ＝ 1,200 cm²/(V·s)」<br>「μ ＝ 1,200 cm²/(V·s)」<br>「μ ＝ 1,200 cm²/(V·s)」 | ①內部 u5:610 ②BYU 計算器（Masetti 1983 模型）https://cleanroom.byu.edu/ResistivityCal ＋重算 ③teaching.yaml S2（沒有參考範圍） | ①「這是教學值，濃度在 10¹⁶／cm³ 附近才適用」，只在這一處寫；左列各題沒寫 ②磷 1E16 → 0.53 Ω·cm（遊戲 0.52）、1E17 → 0.086、1E15 → 4.594。重算 μ：3×10¹⁵ 約 1,300、8×10¹⁵ 約 1,213、1×10¹⁶ 約 1,184、2×10¹⁶ 約 1,074；2×10¹⁶ 的電阻率約 0.29，遊戲 0.26，差約 12% | 內部＋開頁＋重算 |
| U5-05 | u5:1779 | 「晶片上的元件會持續加倍」 | ①F-SEMI-0009 ②電腦歷史博物館 https://www.computerhistory.org/siliconengine/moores-law-predicts-the-future-of-integrated-circuits/ | "the number of components per chip would reach 65,000; a doubling every 12 months"；1975 年改成 "a doubling every two years, rather than every year"。遊戲沒寫 1965 年的速度是每年一倍，下一句才說「修正成大約每兩年一倍」 | 卡片＋開頁 |
| U5-06 | u5:374<br>u5:415<br>u5:1219 | 「退火的溫度不夠，磷卡在錯的位置，交不出電子，片電阻一樣偏高」<br>「退火的溫度不夠，很多磷交不出電子」<br>「溫度不夠，磷交不出電子，片電阻就偏高」 | US4584026；1972 Phil. Mag. 佈植矽退火論文；RIT 論文 | 方向：常規加熱要遠高於 900 °C，植入原子才成為替位；導電隨退火溫度增加；600 °C 可活化約 80–90%，視劑量而定。數量：「低劑量（10¹² 級）爐溫偏低就少約兩成」（6,500 對 5,208）的數字，查無 | 摘要；數量查無 |
| U5-07 | u5:26<br>u5:32<br>u5:124 | 「每五百萬個矽原子，只換一個成磷」<br>「導電能力卻好了幾十萬倍」<br>「矽每立方公分約有 5 × 10²² 個原子」 | F-SEMI-0029（4.995×10²²）＋重算 | 5×10²² ÷ 10¹⁶ ＝ 5,000,000；純矽到 10¹⁶ 的導電能力約 6.4 × 10⁵ 倍 | 卡片＋重算 |
| U5-08 | u5:359 | 「會在測試用的圖案上量一輪電性，叫 WAT」 | US11121046B2 https://patents.google.com/patent/US11121046B2/en | "wafer acceptance testing (WAT) method, which is used to monitor the fabrication process deviations through testing some dummy features. The WAT method may provide several test patterns in a scribe line"（切割道上的測試圖案） | 開頁 |
| U5-09 | u5:387 | 「美國半導體產業協會（SIA）2021 年說明，一片晶圓從投料到做完，平均約 12 週」 | F-SEMI-0003 | 卡片同為 SIA 2021、平均約 12 週；遊戲有寫出處和年份 | 卡片 |
| U5-10 | u5:374<br>u5:610 | 「濃度不變時，層越薄，電子能走的路越窄，片電阻越高」<br>「q × n × μ ＝ 1.6 × 1.2 ＝ 1.92」 | 重算 | 1 ÷ 1.92 ＝ 0.5208 Ω·cm；厚 1 μm 時 5,208 Ω/□ | 重算 |
| U5-11 | u5:1218 | 「工程師用共通性分析：先把貨分成兩堆，異常的、正常的」 | Semiconductor Engineering https://semiengineering.com/correlation-commonality-analysis-in-complex-semiconductor-ecosystems/ ；US6701204 | "correlation and commonality analysis between Design, Manufacturing/Process, Wafer Sort, and Final Test data has become… a mission-critical requirement"（開頁）；US6701204：直接比較好批和壞批（摘要） | 開頁＋摘要 |
| U5-12 | u5:1248 | 「劑量打多了，片電阻會變低，解釋不了偏高；爐溫偏低，才會變高」 | 公式 R＝1/(q n μ t) | n 變大，R 變小；活化變少，n 變小，R 變大 | 重算 |
| U5-13 | u5:976<br>u5:1523 | 「快了 25%，時間是 24 分鐘，只少了 20%」<br>「漲完是 960 元。要漲 25% 才回得去」 | 重算 | 10÷25×60＝24；800×1.2＝960；1,000÷800＝1.25 | 重算 |
| U5-14 | u5:1779<br>u5:1780 | 「縮到後來，通道裡的磷或硼只剩幾顆」<br>「業界的做法是讓通道幾乎不摻雜」 | US9847404 | 無摻雜的鰭 "highly immune to threshold variations arising from the random dopant variations" | 摘要 |
| U5-15 | u5:1780 | 「三星在 2022 年宣布…3 奈米製程開始生產；台積電官網說，用奈米片的 2 奈米製程在 2025 年第四季量產」 | F-SEMI-0022 | 年份和說法與卡片相同 | 卡片 |
| U5-16 | u5:1794 | 「平均 6 顆。多一顆少一顆，就差了快兩成」 | 重算 | 6×10⁻¹⁸ × 10¹⁸ ＝ 6；1 ÷ 6 ＝ 16.7% | 重算 |
| U6-01 | u6:325<br>u6:537<br>u6:349<br>u6:1039<br>u6:1243 | 「氣體從哪裡來？只有兩個來源」<br>「氣體變多，來源只有兩個：漏進來的空氣，和內壁吐出的水氣」<br>「不變慢的，來源用不完」<br>「每段都升 3，是漏氣」<br>「每段一樣多是漏氣」 | Normandale 社區學院真空課程 https://normandale.edu/academics/degrees-certificates/vacuum-and-thin-film-technology/articles/rate-of-rise-curves-as-a-diagnostic-tool.html | "the term includes surface desorption, true outgassing from the bulk of materials of construction, permeation, and virtual leaks"（還有材料本體釋氣、滲透、虛漏）；"Large numbers of O-rings on a small volume chamber can occasionally confound this technique due to the large amount of gas permeating in from the atmosphere"（O-ring 多、腔體小時，大氣滲透會混淆判讀）。同頁也寫："If the pressure continues to rise at a steady rate over time, you've got a leak" | 開頁 |
| U6-02 | u6:606<br>u6:800<br>u6:1006<br>u6:1110<br>u6:1169<br>u6:1201<br>u6:1360<br>u6:1383<br>u6:1420<br>u6:1432<br>u6:1515 | 「規格是每分鐘 0.5。今天呢？」<br>「規格是每分鐘不超過 0.5 mTorr」<br>「規格是每分鐘 0.5」<br>「規格是後段每分鐘不超過 0.5」<br>「規格是每分鐘 0.5」<br>「規格是後段每分鐘不超過 0.5」<br>「規格是後段每分鐘 0.5」<br>「規格是後段每分鐘 0.5」<br>「超出規格（每分鐘 0.6）」<br>「規格是每分鐘 0.5」<br>「規格是每分鐘 0.5 mTorr」 | ①內部 u6:1001 ②Normandale（同上）③MIT labnetwork 討論串 ④rules/precedents.yaml P-calib-001-c5、teaching.yaml S8 | ①「規格這裡取每分鐘 0.5 mTorr，是教學值」，只在這一處寫 ②"too variable from system to system to determine any time specs as a universally acceptable test parameter"（各系統差太多，沒有通用規格） ③新機台 0.00 mTorr/min（摘要） ④設備專利常見 0.1–1 mTorr/min；S8 備註「這次沒查到來源」 | 內部＋開頁＋摘要 |
| U6-03 | u6:357<br>u6:608 | 「每隔幾分鐘抄一次壓力」<br>「我每五分鐘抄一次。你來算。」 | ①TSMC US6629450B2 https://patents.google.com/patent/US6629450B2/en ②Applied US12072267B2 | ①"A method for automatically conducting a leak test for a vacuum system…"（自動測漏） ②保養後自動量壓升（摘要）。人工抄表的來源：查無 | 開頁＋摘要；人工抄表查無 |
| U6-04 | u6:264<br>u6:278 | 「這樣做出來的咖啡豆會怎樣？」<br>「裡面還留著原本的空氣，氧氣和水氣會讓咖啡豆變質」 | Rovema https://www.rovema-na.com/blog/the-importance-of-a-low-residual-oxygen-level-in-coffee-packaging ；專利與 CFD 論文 | "Nitrogen gas flushing is essential to coffee packaging"；"it is recommended to maintain a residual oxygen level of no more than 3%"（開頁）。只充氮可到殘氧約 1.5–3%（摘要）。「先抽氣再充氮」和「只充氮」的直接比較：查無 | 開頁＋摘要；比較查無 |
| U6-05 | u6:97 | 「空氣沒有抽乾淨，顏色會走樣，甚至點不亮」 | Signs of the Times 霓虹燈製程問答 https://signsofthetimes.com/neon-processing-faqs/amp/ | "Heating the glass vaporizes contaminants on the inside of the glass tube so they can be pumped away during evacuation"（要抽走汙染物）。「顏色走樣、點不亮」的原句：查無 | 開頁；後半查無 |
| U6-06 | u6:14<br>u6:1509 | 「密封圈夾到一根線，空氣從那裡鑽進來」<br>「夾到一根線。……是我手套上的。」 | ①High Vac Depot https://highvacdepot.com/?p=48554 ②Veeco MS40 手冊 ③test-o-ring.pages.dev（個人部落格） | ①檢查 O-ring 時 "hair or debris should also be removed"（開頁）②用不掉纖維的布擦（摘要）③"a small bit of dirt or a curly hair over the o-ring, the vacuum will pull air through that gap"（摘要，來源權威性低） | 開頁＋摘要 |
| U6-07 | u6:84 | 「氧和水氣會跟著反應，蝕刻的速率和均勻度就跑掉了」 | 韓國期刊 JAKO201324947257605（koreascience）；US8393197B2 https://patents.google.com/patent/US8393197B2/en | "A misprocessing is reported for significantly reduced silicon etch rate with chlorine gas"；"can be significantly degraded with even very small amounts of oxygen, moisture, and/or nitrogen" | 開頁 |
| U6-08 | u6:89 | 「沉積機剛換過一瓶製程氣體」 | US7264013；Air Products Gasguard 450 手冊（換瓶流程） | 換瓶前後要反覆加壓、排氣，把接管裡的殘氣和汙染物清掉；手冊列有 "Full Process Cylinder Purge (After Installation)" | 摘要 |
| U6-09 | u6:326<br>u6:327 | 「漏進來的速率幾乎固定，壓力會一直線往上」<br>「壓力先升得快，後來越來越慢」 | Normandale（同上） | 見上列；直線上升是漏，曲線變平是釋氣 | 開頁 |
| U6-10 | u6:404<br>u6:1000 | 「放幾個月就淡了」<br>「加熱烘烤，讓水氣早點跑完」 | — | 新車味未查；烘烤除水氣為真空工程常識 | 常識，未查 |
| U6-11 | u6:631 | 「這一段是 3.5 ÷ 5 ＝ 0.7 mTorr／分鐘。從頭平均會得到 0.98」 | Bühler 測漏文件＋重算 | 漏率只用後面的直線段算（摘要）；讀數 2, 11.2, 15.8, 19.5, 23, 26.5，全段平均 24.5÷25＝0.98 | 摘要＋重算 |
| U6-12 | u6:715 | 「平均時速是 90 公里」 | 重算 | 6 km ÷ 4 min ＝ 90 km/h；1.5 min＋2.5 min＝4 min | 重算 |
| U6-13 | u6:1000 | 「在外面可疑的地方噴一點氦氣，接在腔體上的儀器測到氦，就是那裡在漏」 | Pfeiffer https://www.pfeiffer-vacuum.com/us/en/applications/helium-leak-detection/index.html | "A pressure rise or decay test often indicates that a leak exists – the next step is to detect the location quickly and reliably. That is where helium spraying becomes essential" | 開頁 |
| U6-14 | u6:1015<br>u6:1272 | 「再把輪胎壓進水裡，看哪裡冒泡泡」<br>「大小回答「多嚴重」」 | — | 生活比喻 | 常識，未查 |
| U6-15 | u6:1532 | 「1928 年，朗繆爾替這種發光的氣體取名「電漿」。更早的 1923 年」 | F-SEMI-0026 | 1923 鞘層、1928 電漿，與卡片相同 | 卡片 |
| U6-16 | u6:1533 | 「SK 海力士在 2024 年 11 月宣布 321 層的快閃記憶體量產；TrendForce 報導，三星在 2026 年 8 月發表了超過 400 層的版本」 | F-SEMI-0014；TrendForce 2026-08-05 https://www.trendforce.com/news/2026/08/05/news-samsung-unveils-industry-first-400-layer-v10-bv-nand-memory-density-up-58-vs-v9/ | "Samsung Unveils Industry-First 400+ Layer V10 BV-NAND"；321 層的日期依卡片 | 卡片＋開頁 |
| U6-17 | u6:1538 | 「比例約 4 ÷ (3 × 深寬比)，這是教學用的近似」 | 密西根大學 JVSTA 35, 05C301 https://cpseg.eecs.umich.edu/pub/articles/JVSTA_35_05C301_2017.pdf ＋重算 | 深寬比 100:1 時孔底通量約 1.3%（摘要；原 PDF 開了，只核到它用 Clausing 傳輸機率驗證模型，沒核到 1.3% 原句）。4÷300＝1.33%；深寬比 70 時 1.905% | 摘要＋重算 |
| U7-01 | u7:17<br>u7:1252<br>u7:1264 | 「客戶退回一顆大晶片。角落裂了。」<br>「補底部填膠。角落錯開 29 μm，佔凸塊高度 36%」<br>「好，填膠。接點不密，用不到中介層。」 | ①內部 u7:900 ②Ansys https://ansys.synopsys.com/blog/enhancing-solder-joint-reliability-with-underfill ③IBM RC24940 https://dominoweb.draco.res.ibm.com/reports/rc24940.pdf | ①「底部填膠成本低、效果直接，是覆晶封裝的基本對策」 ②"underfill was required to prevent the solder joints from failing during thermal cycling"（有機基板要填膠，不然循環時會壞） ③"without underfill, even a small chip failed before 300 cycles"（摘要，原檔打不開）。遊戲設定：20 mm 大晶片出貨時沒有填膠 | 內部＋開頁＋摘要 |
| U7-02 | u7:1266<br>u7:1279 | 「今晚再烤一輪。過了才算數。」<br>「小的那顆測完了。」 | ①內部 u7:712 ②JESD22-A104（摘要）③eesemi https://eesemi.com/TCT.htm ④格拉斯哥大學論文 | ①「在高溫和低溫之間來回幾百次以上」 ②"typical component level temperature cycle rates are in the range of 1 to 3 cycles per hour" ③"1000 temp cycles are usually performed, with interim… read points at 200X and 500X"（開頁） ④−40/+125 °C，1,000 次（開頁）。重算：500 次約 7 到 21 天 | 內部＋開頁＋摘要＋重算 |
| U7-03 | u7:1254<br>u7:1261<br>u7:1282 | 「每顆都量，錯開 29 μm 就挑掉」<br>「每一顆都是 29。你要全部挑掉？」<br>「量到 15 左右。差不多一半。」 | ①內部 u7:377 ②CALCE，Cho 與 Han 2002 https://web.calce.umd.edu/articles/abstracts/2002/bumps.htm | ①「這是最簡單的算法，沒有算進翹曲、錫本身的變形，也沒有算填膠」 ②有填膠時 "the average shear strains are reduced by an order of magnitude"（平均剪應變降一個量級）。29 和 14.5 是自由熱脹差的計算值；沒填膠的角落實測微米數：查無 | 內部＋開頁；實測查無 |
| U7-04 | u7:717 | 「晶粒 12 mm，接點不密，沒有填膠。循環測試 500 次後，角落裂了」 | ①IBM RC24940（同上）②Engelmaier 式（維基 Solder fatigue 頁）＋重算 | ①"without underfill, even a small chip failed before 300 cycles"（摘要） ②套遊戲的條件，角落應變約 0.22，算出約 7 到 8 次；20 mm 的 0.36 約 2 次；10 mm 的 0.18 約 11 到 12 次。延性係數取 0.325，這次沒查到出處，只能看量級 | 摘要＋重算（參數未證實） |
| U7-05 | u7:930<br>u7:945 | 「植入體內的心律調節器：一年只做幾千顆」<br>「多花的錢換到了可靠度」 | ①2009 世界心律調節器調查 https://pubmed.ncbi.nlm.nih.gov/21707667/ ②US7211884B1 https://patents.google.com/patent/US7211884B1/en | ①2009 年全球新植入 737,840 台，更換 264,824 台（摘要，原頁擋爬蟲；這是全球總數，不是單一型號） ②"high temperature cofired ceramic substrates are common substrate technologies"（開頁，植入式去顫器）。用陶瓷是因為熱膨脹係數接近矽：查無，體內溫度幾乎固定 | 摘要＋開頁；理由查無 |
| U7-06 | u7:618 | 「衛星上的感測器：陶瓷基板 7 ppm/°C，矽 2.6 ppm/°C，軌道上的溫差 200 °C」 | Design News；DigiKey；TE Connectivity；Avnet（四頁都擋下，只看到摘要）；Engineering Toolbox | 低軌溫差：−60 到 +60 °C（差 120）；向陽 +125、背陽 −65 °C（差 190）；感測器 −100 到 +250 °C（差 350）；電路板 40–80 °C。範圍很寬，題目沒寫是哪一種、也沒標教學值。氧化鋁 8.1 ppm（開頁） | 摘要＋開頁 |
| U7-07 | u7:63<br>u7:137 | 「矽是 2.6，有機基板約 15（教學值）」<br>「歐洲核子研究組織（CERN）的矽偵測器資料表，寫的就是 2.6×10⁻⁶/K」 | F-SEMI-0029；封裝專利 | 卡片：CERN "熱膨脹 2.6×10⁻⁶/K"；專利：矽約 3、有機基板約 16 ppm（摘要）。300 mm × 100 °C：0.078 與 0.45 mm，差 0.37 mm | 卡片＋摘要＋重算 |
| U7-08 | u7:376<br>u7:377 | 「每一趟都扯動 12.4 × 14.1 × 165 ÷ 1000 ≈ 29 μm」<br>「29 ÷ 80 ≈ 36%」 | 重算；teaching.yaml S4（凸塊 80 μm，教學值） | 14.14 mm → 28.9 μm、36%；10 mm 晶粒 14.5 μm。凸塊高度：專利寫站高超過 100 μm 會有電性損失、填膠不順（摘要），直接給 80 μm 的來源沒找到 | 重算＋摘要 |
| U7-09 | u7:433<br>u7:299 | 「鋼每升降 1 °C，長度變化約百萬分之 12…長度就差約 24 mm」<br>「上層黃銅（約 19 ppm/°C）、下層鋼（約 12）」 | Engineering Toolbox https://www.engineeringtoolbox.com/linear-expansion-coefficients-d_95.html | 黃銅 18–19、鋁 23、平板玻璃 9.0；50 m × 12 × 40 ＝ 24 mm | 開頁＋重算 |
| U7-10 | u7:693<br>u7:711 | 「力由整片膠分擔」<br>「填膠能分散受力」 | Ansys（同上） | "provides load sharing that reduces the stresses" | 開頁 |
| U7-11 | u7:768<br>u7:839 | 「它要和運算晶片靠得很近，中間的線又細又密，所以常和運算晶片一起接在矽中介層上」<br>「矽上做得出細密的線」 | Tom’s Hardware https://www.tomshardware.com/tech-industry/semiconductors/ai-chip-design-is-pushing-2-5d-packaging-to-its-limits | "pad pitches shrink. Silicon handles this comfortably, but organic materials do not, at least not yet" | 開頁 |
| U7-12 | u7:768<br>u7:1290 | 「到 2026 年，量產的主力是 12 層」<br>「16 層已經發表，還在客戶驗證」 | F-SEMI-0013；Herald Business https://biz.heraldcorp.com/article/10849578 | "HBM4 12-layer product is currently in mass production and… the 16-layer product has entered the qualification stage" | 卡片＋開頁 |
| U7-13 | u7:1030 | 「接合溫度從 220 °C 降到 170 °C」 | Flextronics 低溫焊錫報告 | 錫鉍峰值 165–195 °C、SAC305 235–245 °C | 摘要 |
| U7-14 | u7:890<br>u7:773 | 「藍牙耳機的晶片，用一般的覆晶封裝」<br>「戶外電表的晶片」 | — | 產品情境，沒有逐一查 | 未查 |
| U7-15 | u7:1289 | 「1822 年，傅立葉發表熱傳導定律」 | F-SEMI-0027 | 年份與卡片相同 | 卡片 |
| U7-16 | u7:1294<br>u7:1304 | 「熱阻是 0.15 °C/W（教學值）」<br>「60 ÷ 0.15 ＝ 400 W」 | 重算 | 400 W；遊戲已標教學值 | 重算 |
| U8-01 | u8:62<br>u8:88<br>u8:89 | 「大晶粒沾到一粒，整顆都不能用」<br>「晶粒碰到一個致命的缺陷，整顆就不能用」<br>「像老式的聖誕燈串，斷一處，整串就不亮」 | ①內部 u8:86 ②US9612988B2 https://patents.google.com/patent/US9612988B2/en ③Maximum PC | ①「碰到一個就壞，是最簡單的起點」 ②"defective cores are disabled or bypassed and functional redundant cores are enabled to provide the intended number of cores"（壞的核心可以關掉，用備用核心補） ③RTX 2060 用同一顆 TU106，只開 30/36 個 SM（摘要） | 內部＋開頁＋摘要 |
| U8-02 | u8:1270<br>u8:1276 | 「我去清針！今晚整批重測！」<br>「清完針，今晚整批重測」 | US7960986B2 https://patents.google.com/patent/US7960986B2/en | "a 300 mm wafer containing 1,200 die would receive 300 touch-downs… such a sequence would typically engage the wafer for several hours"（1,200 顆、一次測 4 顆、碰 300 次，一片要好幾小時）。遊戲一片 300 顆、4 個 site，重算每片碰 75 次；一整批一晚測不測得完：查無 | 開頁＋重算；整批時間查無 |
| U8-03 | u8:65<br>u8:86 | 「下表的 D 取 0.1 個／cm²（教學值）」<br>「真實的產線上，缺陷有時會成群出現」 | AnandTech 2020（TSMC 技術論壇） | N7 量產三季後 0.09／cm²，N5 約 0.10–0.11／cm² | 摘要 |
| U8-04 | u8:135 | 「平均約 12 週，先進製程可能要 14 到 20 週」 | F-SEMI-0003 | 與卡片相同，遊戲有寫 SIA 2021 | 卡片 |
| U8-05 | u8:396 | 「一片 12 吋晶圓約切得出 300 顆（教學值），該有 300 × 82% ＝ 246 顆好的」 | 重算 | 12 吋、2 cm² 粗估約 306 顆；e^(−0.2)＝81.9%；246、192，差 54 | 重算 |
| U8-06 | u8:714<br>u8:912 | 「那一格的針髒了或磨損」<br>「這些晶粒很可能是好的，清針重測就救得回來」 | US7202683B2 https://patents.google.com/patent/US7202683B2/en ；Semiconductor Engineering 探針卡專文 | "may be interpreted by the test apparatus as a failure of the die under test even though the die is functioning correctly"；"regular patterns of failures can show up clearly in the wafer map… The exact pattern will depend on the probe stepping pattern" | 開頁 |
| U8-07 | u8:723<br>u8:723 | 「按 site 拆開算良率」<br>「只有 site 3 剩 10%，平均起來剛好 64%」 | Semiconductor Engineering（同上）＋重算 | "Yield also can decrease as debris accumulates at contact sites, in particular when comparing the yield on different test sites on a multi-site board"；(82×3＋10)÷4＝64 | 開頁＋重算 |
| U8-08 | u8:716 | 「邊緣一圈或固定一塊，每片都有」 | Minitab 晶圓圖範例 | 邊緣一圈可能是快速熱退火溫度不均（頁面有開，原句沒 grep 到） | 摘要 |
| U8-09 | u8:773<br>u8:1037 | 「換一份原稿再印，黑點還在同一個地方，就是影印機的玻璃沾到東西」<br>「每人變成 250 元，漲了 25%」 | — | 8,000÷40＝200；8,000÷32＝250 | 常識，未查＋重算 |
| U8-10 | u8:1293 | 「1837 年，卜瓦松寫下一條分布」 | F-SEMI-0028 | 年份與卡片相同 | 卡片 |
| U8-11 | u8:1294 | 「一款手機晶片裡已經有約 190 億個電晶體（Apple 發表會的說法）」 | F-SEMI-0001 | 與卡片相同，遊戲有寫是 Apple 的說法 | 卡片 |
| U8-12 | u8:1298 | 「約是「沒查到的比例 × D × A」」 | Williams–Brown 1981，DL＝1−Y^(1−T) | T＝99%、D×A＝0.2：1−e^(−0.002)＝1,998 ppm，近似值 2,000 ppm | 摘要＋重算 |
| UI-01 | play.js:78<br>u5:976<br>u5:1263<br>u5:1523<br>u6:715<br>u6:1015<br>u6:1272<br>u7:433<br>u8:773<br>u8:1037 | 「真實世界」<br>「情境：騎車上學」<br>「情境：校外教學後」<br>「情境：一件 1,000 元的外套」<br>「情境：高速公路的區間測速」<br>「情境：腳踏車的輪胎」<br>「情境：量體溫」<br>「生活裡的例子：」<br>「生活裡的例子：」<br>「生活裡的例子：」 | 內部比對 | 個案一律掛「真實世界」標籤；左列幾則自己寫「情境：」或「生活裡的例子」 | 內部 |

## 三、算式重算

- 用程式掃過 u5 到 u8 共 209 題，其中 135 組要計算的數據（含替換數據）。公布的答案和重算一致；沒有錯誤選項的值落進容許範圍；「為什麼」裡的數字也相符。
- 11 個實驗都有解。最少的只有一組：0601（D＝1.4）、0606（77）、0803（2）、0901（0.04）。
- 四道牆題：u5 平均 6 顆、u6 1.905%、u7 400 W、u8 2,000 ppm，都相符。
- 以上是照遊戲給的條件算。條件本身（例如 μ ＝ 1,200）的來源見第二段。

## 四、沒做到的

- 這些頁面打不開，只能標「摘要」：PubMed 21707667、IBM RC24940、JESD22-A104、AnandTech、DigiKey、TE、Avnet、Design News、US9847404。
- 沒有逐一查：藍牙耳機、遙控器、監視器、電表這些產品實際上用不用底部填膠；新車味；換氣瓶情境只有摘要。
- mods.js、rules.js 沒有玩家看得到的敘述句，沒有列條目。play.js 的中文字串已全部抽出來看過，除了「真實世界」標籤，其餘是介面用語。
- 標「摘要」的來源，有幾筆只寫了專利號或文件名稱，沒有附網址，引用前要先補。
- 沒讀 `mods.data.js`，不在這次範圍。
