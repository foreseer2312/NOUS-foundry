# S1 證據包：給工程師的問題，第 5、7、11 到 16 題（2026-12-31）

只寫找到什麼，不判對錯，不給修改建議。前面查過的只寫編號，不重查。

**層級**

- 開頁：打開原頁或 PDF，在原文裡找到那一句。
- 摘要：只看到搜尋摘錄，原頁沒打開。不能當原句引用。
- 既有：前面的證據檔查過，這次沒有重開。
- 重算：S1 自己算的。
- 查無：找過，沒有。

共搜尋 25 次。所有列的查看日期都是 2026-12-31。題目行號是今天的 yaml。編號 QB-21 到 23、42、43 沒有用。

## 先看：兩邊並排

| 題 | 遊戲寫的 | 找到的原句 |
|---|---|---|
| 5 | 七成、該有約 88%：「合格的晶粒照常送封裝」是正解（MOD-SEMI-0903-DC.yaml:41）；另一題寫「比預期低超過 5 個百分點才扣住」（u8.yaml:847） | 車用電子的準則：低於平均減 3 個標準差，「shall be flagged for engineering review」；低於減 4 個，「may be quarantined」（QB-01） |
| 7 | 「光罩約兩週，時間也趕得上」（u4.yaml:788） | 有些圖形拆不開，「can only be removed by layout modification」（QB-11）；光罩平均約 11 到 12 天（QB-07、QB-08） |
| 12 | 「45 離極限最近，餘裕最小，所以先糊」（u4.yaml:1205） | 尺寸越小，對焦距越敏感（QB-24）；但打光方式固定時，線距變寬，影像也可能變差（QB-26） |
| 15 | 提示詞裡老師傅戴頭燈，影片一律關著（art.yaml:478） | 大學無塵室：「Cameras (no flash in yellow rooms)」（QB-37）；沒有找到寫到頭燈的規定 |
| 16 | 「轉速調到 3000 左右」，算出來約 100 奈米，三種機台共用（chip.model.js:44、45） | EUV 光阻「typical … between 30 nm and 50 nm」（QB-44，2017 年） |

## 第 5 題　良率掉到七成，照送還是扣住？門檻怎麼訂？

**遊戲原句**

| 位置 | 原句 |
|---|---|
| halls/semi/fab/u8.yaml:722 | 第一步，算該有的良率：和量到的差不多，就沒有異常，好晶粒照常送封裝 |
| u8.yaml:734 | （該有約 90%，量到 78%）好晶粒照常送封裝，把圖交給晶圓廠，請他們查邊緣 |
| u8.yaml:735 | 跳過第一步，連正常的批次也會被扣住 |
| u8.yaml:824 起 | 良率 70%，平常約 88%……【正解】把圖交給晶圓廠查那一區 |
| u8.yaml:847、863、864、875 | 廠內規定：比預期低超過 5 個百分點才扣住。選項：不用扣，照常送封裝／扣住，圖交給晶圓廠 |
| u8.yaml:918 到 925 | 量到 79%，該有約 80%……不用扣，好晶粒照常送封裝 |
| u8.yaml:960 起 | 和預期差 5 個百分點以內算正常 |
| halls/semi/modules/MOD-SEMI-0903-DC.yaml:35、41 | CP 良率 71%，平常約 88%……【正解】合格的晶粒照常送封裝，把 map 和不良分類交給晶圓廠查邊緣的製程 |
| halls/semi/modules/MOD-SEMI-0903-XP.yaml:60 | 合格的照常送封裝，map 和微粒紀錄交給晶圓廠查那道清洗 |
| halls/semi/modules/STD-LP-SEMI-0903.yaml:41、52 | 良率 66%，該有的就在這個水準……【錯誤選項】良率低於七成就一定有問題 |

**證據**

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QB-01 | AEC-Q002 Rev B（車用電子協會，2012）第 2.1 節 http://www.aecouncil.com/Documents/AEC_Q002_Rev_B1.pdf | "SYL1 = Mean - 3 Sigma"；"SYL2 = Mean - 4 Sigma"；"Any wafer or lots that fall below SYL1 or exceed SBL1 shall be flagged for engineering review. In addition, lots that fall below SYL2 or exceed SBL2 may be quarantined." | 門檻用自己過去的良率算。低於平均減 3 個標準差，要標出來給工程師審；低於減 4 個，可以隔離 | 開頁 |
| QB-02 | 同上，第 2.1 節 | "Supplier shall perform a risk assessment for disposition of quarantined material. … Material below minimum yield threshold or with high reliability risk shall be scrapped. … For any lots outside of the limits that will be shipped, notification per established agreement between supplier and user/customer shall be given." | 隔離後先評估風險，再決定怎麼處理。低於最低良率或可靠度風險高的要報廢。超出界線還要出貨的，依約定通知客戶 | 開頁 |
| QB-03 | 同上，第 1.1、2.1 節 | "Experience has shown that wafer and assembly lots exhibiting these abnormal characteristics tend to have generally poor quality and can result in significant system reliability and quality problems."；"Collect data from at least six lots" | 良率異常低的批次，經驗上整體品質也較差，會帶來可靠度問題。門檻至少用六批資料算。這份是準則，對象是車用晶片 | 開頁 |
| QB-04 | Spansion 與 Spansion Japan 第三次修訂代工合約（2010-02-02），美國證交會附件 https://www.sec.gov/Archives/edgar/data/0001322705/000119312510097356/dex101a.htm | "Spansion shall have the right to reject any individual Wafer or its entire lot which do not meet the Minimum Yield."；"Spansion Japan shall neither ship nor bill Spansion for any Wafer that, to Spansion Japan's knowledge, fails to meet the Minimum Yield applicable thereto unless specifically instructed in writing by Spansion to do so." | 合約訂「最低良率」。沒達到的晶圓，客戶可以整片或整批退；沒有客戶書面指示，代工廠不能出貨也不能請款。數字被塗掉 | 開頁（網頁工具摘句，原檔 curl 403；第二句是把工具分成兩段的引文接起來） |
| QB-05 | 同上，附件 B | "Spansion shall pay Spansion Japan the actual Yield divided by the Target Yield times the base Wafer price." | 平均良率低於「目標良率」一定幅度，晶圓照比例降價。目標和最低是兩道線 | 開頁（同上） |
| QB-06 | US7567947 測試流程專利 https://patents.google.com/patent/US7567947B2/en | "A statistical bin limit rule is executed at the end of the wafer or at the end of a lot and checks if a specific fail signature (bin, for example) is higher than normal. If the rule is triggered, it can trigger an alarm to perform various actions such as retest the wafer on a different test system (aka resort), hold the wafer for engineering disposition, scrap the wafer, "tag" it for future reference, etc." | 一片或一批測完，系統自動比對。超過平常，可能的動作有：換一台重測、扣住給工程師判斷、報廢、做記號 | 開頁 |

意法半導體在 DigiKey 的車用教材也講 SYL 和 SBL，搜尋摘要寫整片或整批會報廢；原頁 403，只算摘要。

**缺口**：有來源的門檻都是「和自己過去的平均比」。固定七成、固定差 5 個百分點：查無。消費性晶片的公開門檻：查無。扣住的期間，合格晶粒能不能先送封裝：沒有原句直接寫。

## 第 7 題　一層改拆兩張光罩，一個月來得及嗎？線路要重畫嗎？

**遊戲原句**

| 位置 | 原句 |
|---|---|
| halls/semi/fab/u4.yaml:686 | 多重圖案。把密密的線拆給兩張光罩，每張只印隔一條的線，線距放寬成兩倍，舊機台就印得出來。代價是多一張光罩、多一輪曝光，而且兩次要對得非常準 |
| u4.yaml:768、772、784、788 | 這層要 30 nm……做新光罩約兩週（教學值），產品下個月試產。【正解】浸潤式，線拆給兩張光罩。……光罩約兩週，時間也趕得上 |
| u4.yaml:813、851、897；halls/semi/fab/proof2.yaml:787 | 拆成兩張光罩，每張要印的半間距約幾 nm |
| halls/semi/fab/items.yaml:332、336、346、347 | 下個月試產……拆成兩張光罩，分次印……EUV 三個月後才有空，趕不上下個月試產 |
| halls/semi/modules/MOD-SEMI-0503-DC.yaml:48 | 做新光罩約兩週（教學值）……廠裡有一套在浸潤式上用過的兩次圖案流程 |
| halls/semi/modules/FAB.yaml:194 | 拆成兩張光罩……也不必等 EUV |

既有：evidence_st_a U4-17（光罩約 12 天和「layout modification」當時都只有摘要，這次開了原頁）。

**證據**

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QB-07 | Semiconductor Engineering 轉述 eBeam Initiative 光罩廠調查（頁面沒寫日期，讀者留言是 2017-09） https://semiengineering.com/survey-optimism-grows-for-euv | "The weighted average of the mask turnaround times are approaching 12 days for 10nm and 7nm, compared to 6 days for 28nm, according to the survey." | 光罩製作平均：10 和 7 奈米將近 12 天，28 奈米約 6 天 | 開頁 |
| QB-08 | 同一調查 2019 年版（2020-01-22） https://semiengineering.com/survey-2019-ebeam-initiative-mask-makers-survey-results | "Average mask turnaround time (TAT) for =7nm was 11 days." | 7 奈米平均 11 天（原頁的符號缺了一塊，搜尋摘要寫成「≤7nm」）。11 家公司回報 | 開頁 |
| QB-09 | Semiconductor Engineering〈Battling Fab Cycle Times〉（留言最早 2017-02） https://semiengineering.com/battling-fab-cycle-times | "On average, a fab takes 1 to 1.5 days to process a layer. The best fabs are down to 0.8 days, Leachman said."；"A 28nm device has 40 to 50 mask layers. … the cycle times are increasing from roughly 40 days at 28nm, to 60 days at 14nm/10nm" | 晶圓廠平均 1 到 1.5 天做完一層。28 奈米整片從頭做完約 40 天，14 和 10 奈米約 60 天 | 開頁 |
| QB-10 | UCLA 與 IBM〈A Framework for Double Patterning-Enabled Design〉 https://nanocad.ee.ucla.edu/wp-content/papercite-data/pdf/c59.pdf | "For cells from a commercial 22nm library designed without any DP awareness, our method usually removes all DP conflicts without any area increase; for some complex cells, the method still removes all conflicts with a modest 6.7% average increase in area." | 原本沒考慮拆兩張的電路單元，要用程式移動圖形才能全部拆開。多數不用放大面積，複雜的平均放大 6.7% | 開頁 |
| QB-11 | 德州大學與 IBM〈Layout Optimizations for Double Patterning Lithography〉 https://www.cerc.utexas.edu/utda/publications/ASICON09_August11_1PM.pdf | "decomposition after layout generation may be too late to resolve all the conflicts. … Such an irresolvable conflict is called a native conflict which can only be removed by layout modification." | 線路畫好才拆，可能來不及解掉所有衝突。有一種衝突只能改線路 | 開頁 |
| QB-12 | 加州大學聖地牙哥分校，IEEE TCAD 2010 https://vlsicad.ucsd.edu/Publications/Journals/j98.pdf | "find and report coloring conflicts (i.e., design changes such as layout modifications are needed)" | 找出分不開的地方，代表要改設計 | 開頁 |
| QB-13 | 德州大學〈Bridging the Gap from Mask to Physical Design for Multiple Patterning Lithography〉 https://www.cerc.utexas.edu/utda/publications/C157.pdf | "Since redesigning indecomposable patterns in the final layout requires high ECO efforts, generating multiple patterning friendly layouts, especially at the early design stage, becomes urgent and pivotal." | 定稿後再改拆不開的圖形，很費工，所以要在設計早期就畫成拆得開的樣子 | 開頁 |
| QB-14 | Semiconductor Engineering〈ECO Should Not Stand For Extended Challenge Order〉 https://semiengineering.com/eco-should-not-stand-for-extended-challenge-order | "Two to three days for 7nm designs and four to six days for 3nm designs are typical TAT numbers … On large designs, a single complete iteration may take as long as two weeks. … dozens of iterations are typically required to achieve convergence." | 設計定稿前每改一輪再驗證：7 奈米 2 到 3 天，3 奈米 4 到 6 天，大設計可到兩週，常要改幾十輪。講的是時序等修改，不是專講拆光罩 | 開頁 |

重算：光罩 6 到 12 天（QB-07），加上這一層多做一輪 1 到 1.5 天（QB-09），約 7 到 14 天。這個加總不含改線路、驗證、試做條件，也不含其他層。

**缺口**：從一張臨時改成兩張，整件事花多久：查無。純一維平行線是不是一定不用改：沒有找到直接寫這句的來源；上面的「拆不開」講的是有轉彎、有衝突環的線路。遊戲沒寫這一層是平行線還是一般線路。

## 第 11 題　乾式量產機台的 NA，最高是不是 0.93？

**遊戲原句**

| 位置 | 原句 |
|---|---|
| halls/semi/fab/u4.yaml:426 | 超過 0.93，要加水才做得到／乾式機台就做得到 |
| u4.yaml:570 | 超過 0.93，得用浸潤式／乾式機台就夠 |
| u4.yaml:437 | 乾式 NA 0.93 時半間距約 62 nm，加了水、NA 1.35 之後約 43 nm |
| halls/semi/modules/MOD-SEMI-0501-LB.yaml:59、74 | 鏡頭在空氣中（乾式），NA 不超過 0.93 |
| u4.yaml:111、299；items.yaml:285、311、374；proof2.yaml:808 | 題目給 NA 0.93 |

既有：L-09（ASML XT:1460K，0.93）、L-10（NXT:1470，0.93）、U4-11、F-SEMI-0041。

**證據**

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QB-15 | 林本堅（台積電）回顧論文，C. R. Physique 7（2006）858–874 https://comptes-rendus.academie-sciences.fr/physique/item/10.1016/j.crhy.2006.10.005.pdf | "For 193-nm dry system, the theoretical limit of NA is 1. Practically, 0.93 is already quite difficult and expensive. The leverage of further increasing it is low. … the improvement from 0.93 to 0.99 is only 6%." | 乾式的理論上限是 1。實務上 0.93 已經很難、很貴。再往上到 0.99，解析度只好 6% | 開頁 |
| QB-16 | 同上，摘要 | "It has reached a wavelength of 193 nm, a Numerical Aperture (NA) of 0.93 but was facing difficulties to advance further until the debut of immersion lithography." | 走到 193 奈米、NA 0.93 就很難再前進，直到浸潤式出現 | 開頁 |
| QB-17 | ASML NXT:1470 產品頁（現售乾式） https://www.asml.com/en/products/duv-lithography-systems/twinscan-nxt1470 | "features a variable-NA (0.70 – 0.93) Carl Zeiss Starlith 4X reduction lens" | NA 可調，最高 0.93 | 開頁 |
| QB-18 | Canon FPA-6300AS6 產品頁（乾式 ArF） https://global.canon/en/product/indtech/semicon/fpa6300as6.html | "a newly developed projection lens with a numerical aperture, or NA, of 0.93"；規格「0.93~0.60 (Variable)」 | Canon 的乾式 ArF 也是最高 0.93 | 開頁 |
| QB-19 | Nikon 舊機型頁 https://www.nikon.com/business/semi/lineup/archives/ | 「ArF Scanners」下 NSR-S320F、S310F、S308F 三款的 NA 都是「0.92」 | Nikon 三款乾式 ArF 是 0.92 | 開頁 |
| QB-20 | phys.org 轉載 ASML 新聞稿（2005-07） https://phys.org/news/2005-07-asml-industry-highest-na-immersion.html | "The new system has a NA that jumped from 0.93 to 1.2, skipping the perceived, pre-immersion barrier of 1.0." | 浸潤式讓 NA 從 0.93 直接跳到 1.2 | 開頁 |

重算：sin 68.4° ＝ 0.93。

**缺口**：三家的乾式 ArF 都沒看到超過 0.93 的。「歷來最高就是 0.93」沒有逐字原句；Nikon 現售乾式機的單頁打不開（404），只看到 0.92 的舊款。

## 第 12 題　同一片印 62、50、45 奈米，失焦一點，一定 45 先糊？

**遊戲原句**

| 位置 | 原句 |
|---|---|
| halls/semi/fab/u4.yaml:1199、1205 | 你排的機台，今晚印三種線：62、50、45 nm，其他條件都一樣。焦距稍微偏一點，哪一種先糊？……45 離極限最近，餘裕最小，所以先糊。這是簡化的估法，實際還要看線的疏密 |
| u4.yaml:1209、1211 | 45 先糊！62 好好的！／45 離極限最近，一偏就撐不住 |
| halls/semi/fab/items.yaml:172、188、739 | 細線偏一格還清楚，偏兩格就糊了／偏 2 格，才會細線糊、粗線清楚 |
| halls/semi/cases/proof.yaml:109、116 | 焦距偏一點，細線會先糊／焦距偏得不多時，細線先撐不住 |

**證據**

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QB-24 | Chris Mack〈Depth of Focus〉微影專欄（1995） https://typeset.io/pdf/depth-of-focus-3pc703zoxh.pdf | "As feature sizes decrease, their sensitivity to focus errors increases dramatically." | 圖形越小，對焦距誤差越敏感 | 開頁 |
| QB-25 | Mack〈Understanding Focus Effects in Submicron Optical Lithography〉 https://typeset.io/pdf/understanding-focus-effects-in-submicron-optical-lithography-3im0b3ojmu.pdf | "Each decrease in minimum feature size is accompanied by a corresponding decrease in depth of focus (DOF)." | 最小尺寸每縮小一次，焦深也跟著變小（講的是一代一代的趨勢） | 開頁（PDF 的文字層有重字，已整理） |
| QB-26 | RIT，SPIE 5040-36（2003）〈Forbidden Pitch or Duty-Free〉 https://rit.edu/~w-lithography/research/imagetheory/SPIE_5040-36_full.pdf | "Figure 3 shows how normalized image log slope (NILS) changes with pitch for a 0.70 sigma dipole and 0.6λ/NA2 of defocus. … Ideally, all diffraction order energy should be contained at a single radial location in the pupil. This is accomplished in zone B. As pitch progresses to zone C, the separation of diffraction orders moves away from this ideal. … Since equal line/space features produce no second order … Image quality continues to decrease until third order capture." | 雙極照明、有失焦時，影像品質在某一段線距最好。線距再變寬，反而一路變差；線和空隙一樣寬也是如此 | 開頁 |
| QB-27 | 同上，引言 | "There may be particular pitch values that are problematic" | 有些特定線距會特別難印 | 開頁 |
| QB-28 | US6973636 找出「禁用線距」的專利 https://patents.google.com/patent/US6973636B2/en | "if the DOF is not greater than the focus budget, then the current pitch is designated as a forbidden pitch for this exposure tool" | 同一台機台，每一種線距各量焦深；不夠的那幾種列為禁用 | 開頁 |
| QB-29 | US7387854 孤立線專利 https://patents.google.com/patent/US7387854B2/en | "when dense lines and an isolated line are formed on a wafer, the depth of focus (DOF) margin of the dense lines provides a resolution 1.5 times higher than that of the isolated line" | 同一片上，密集線的焦深餘裕比孤立線好 | 開頁 |

重算（193 nm、水 n ＝ 1.44、NA 1.35、線和空隙等寬、只看 0 階和 1 階、只有單一斜角打光）：

- 斜角對準 45 nm 最佳時：45 的兩道光左右對稱，失焦不降對比；62 的對比在失焦約 61 nm 降到 0.71 倍；50 約在 123 nm。順序是 62 先掉。
- 斜角對準 62 nm 最佳時：45 的 1 階光 sinθ ≈ 1.366，超出 1.35，收不到；50 約在 69 nm。順序是 45 先掉。

這是兩道光的簡單算式，沒有算光阻、真實光源形狀和光罩修正。

**缺口**：同一台浸潤式、同一種照明下 62、50、45 奈米三條焦深的實測圖：查無。遊戲沒有寫照明方式。

## 第 13 題　「印出來一片白」？正光阻、負光阻各看到什麼？

**遊戲原句**

| 位置 | 原句 |
|---|---|
| halls/semi/fab/u4.yaml:12、43 | 昨天有一層，為什麼印出來一片白？ |
| u4.yaml:101 | 分辨的方法是看照到晶圓的光：光不夠，整片光阻都沒反應；光夠、只是圖案不見，會是一片均勻的亮。這一站說的「一片白」，指的就是後面這種 |
| u4.yaml:227、241、244、246 | 「這層一片白，圖案全沒了！」……一片均勻的亮，代表光夠，少的是帶圖案的斜射光 |
| halls/semi/modules/MOD-SEMI-0501-EX.yaml:54、62；STD-LP-SEMI-0501.yaml:7；FAB.yaml:163、167 | 晶圓上只剩一片均勻的亮／又一片白的 |
| sources/prototypes/fab_v6/chip.model.js:34 | 這種光阻，照到光就會洗掉。……也有相反的光阻，沒照到光的才會洗掉 |

既有：U4-03（0 階只帶平均亮度）、U4-04（當時查無）、K-061（正負光阻相反）。

**證據**

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QB-30 | 瑞士洛桑聯邦理工學院無塵室 https://www.epfl.ch/research/facilities/cmi/process/photolithography/introductiontophotolithography/ | "In positive photoresists, the exposed areas become more soluble … This allows the exposed regions to be washed away during development, leaving behind the unexposed areas as the pattern."；"negative photoresists undergo cross-linking when exposed to light, making the exposed regions more resistant to dissolution. As a result, the unexposed areas are washed away" | 正光阻：照到的洗掉。負光阻：照到的留下 | 開頁 |
| QB-31 | 丹麥科技大學無塵室講義（2016）第 6 頁 https://labadviser.nanolab.dtu.dk/images/c/c7/Litho_Tool_Package_-_Development_TARAN.pdf | "no development below a threshold dose; full development above the threshold dose"；"development starts at a dose, D0, but finishes at a higher dose, DC (dose to clear)"；"For a negative resist, the curve is reversed" | 光量有門檻。正光阻：超過就全部洗掉，不到就洗不掉。負光阻反過來 | 開頁 |
| QB-32 | 同上，第 5 頁 | "Forgetting PEB leads to … under-development of positive tone resist … full development (no pattern) of negative tone resist" | 忘了曝後烤：正光阻洗不乾淨；負光阻整片洗光，「沒有圖案」。英文寫的是 no pattern | 開頁 |

推得（把 QB-30、QB-31 套到「整片光量一樣」，不是來源原句）：正光阻，光量過門檻，整片洗光，看到底下那一層；沒過門檻，整片留著。負光阻相反。兩種都沒有圖案。

**缺口**：現場說「一片白」或「白片」：中文搜尋一次，查無。英文講義用的是 no pattern。洗光以後肉眼看起來是白、是亮，還是別的顏色：查無；要看底下是什麼膜。

## 第 14 題　幾層用最細的機台？三種機台的價格順序？

**遊戲原句**

| 位置 | 原句 |
|---|---|
| halls/semi/fab/u4.yaml:685 | 這一關假設越新的機台越貴，排程也越滿 |
| u4.yaml:697 到 706 | 浸潤式：機台較貴／EUV：最貴、排程滿／一顆晶片有幾十層，有不少層的線比較粗，用舊機台就印得好。把貴的機台留給真的需要的那幾層 |
| u4.yaml:714、750、810、863、874 | 乾式最便宜，排程也最鬆／EUV 最貴／全排 EUV 印得出來，但貴很多 |
| halls/semi/modules/MOD-SEMI-0503-DC.yaml:36；STD-LP-SEMI-0503.yaml:7 | 浸潤式每片成本比乾式高；EUV 最貴、排程最滿／KrF……ArF 乾式……浸潤式每片成本更高 |
| sources/prototypes/fab_v6/chip.model.js:33、11 | 最細的幾層用最貴的機台，其他層用別台／算式裡的晶圓成本倍率：乾式 1、浸潤式 2、EUV 8（畫面不顯示） |
| sources/prototypes/fab_v6/chip.js:59 起、105 | 最細的那幾層，用哪一台來印？／先進的，光是曝光就可能超過 80 次 |

既有：K-031（N7+ 4 層、N5 十幾層，摘要）、K-082（曝光 80 次以上，IEEE）、U4-18（價格當時查無）、F-SEMI-0036（High-NA 價格）。

**證據：層數**

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QB-33 | Tom's Hardware，引 ASML 執行長 https://www.tomshardware.com/news/asml-and-tsmc-reveal-more-details-about-3nm-process-technology | "I think, on the N5 in logic we are over 10 layers and in N3 we will be over 20"；"TSMC's 2nd generation 7nm technology uses EUV for up to four layers" | EUV 層數：第二代 7 奈米最多 4 層，5 奈米超過 10 層，3 奈米會超過 20 層 | 開頁 |
| QB-34 | IEEE Spectrum〈TSMC's 5-Nanometer Process〉 https://spectrum.ieee.org/tsmc-5-nanometer-process | "With more than 10 EUV layers, N5 is the first new process "in quite a long time" that uses fewer photolithography masks than its predecessor, Yeap said." | 台積電的人說：5 奈米有 10 層以上用 EUV，光罩總數比前一代少 | 開頁 |
| QB-35 | SemiAnalysis〈TSMC's 3nm Conundrum〉 https://newsletter.semianalysis.com/p/tsmcs-3nm-conundrum-does-it-even | "The number of EUV layers goes from 25 in N3B to 19 on N3E." | 3 奈米兩個版本：25 層、19 層（分析師說法） | 開頁 |
| QB-35b | WikiChip（IEDM 2019 圖表估計） https://fuse.wikichip.org/news/3398/tsmc-details-5-nm/ | 摘要："7 nm is roughly 87 masks, and 5 nm is back down to 81 masks" | 光罩總數估計：7 奈米約 87 張，5 奈米約 81 張。同一次搜尋裡另有人估約 70、約 75 | 摘要（原頁 503） |

重算：5 奈米若 10 到 15 層 EUV、總數 70 到 81 張，EUV 約占一到兩成。3 奈米的光罩總數沒有找到。

**證據：價格**

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QB-36 | ASML 2024 年第四季投資人簡報第 11 頁附近的全年圖 https://ourbrand.asml.com/m/62a213cac2117ee6/original/2025_01_29-Presentation-Investor-Relations-Q4-FY-2024.pdf | 2024 全年「Net system sales €21,769 million」；占比 EUV 38%、ArFi 44%、ArF Dry 4%、KrF 9%、I-line 2%；台數 EUV 44、ArFi 129、ArFdry 28、KrF 152、I-line 65 | 每一種曝光機的營收占比和台數 | 開頁（圓餅圖和長條圖，抽文字後對位） |
| QB-36a | 同上，2023 全年 | 「€21,939 million」；42%、41%、4%、10%、1%；53、125、32、184、55 台 | 同上 | 開頁 |
| QB-36b | 用 QB-36、36a 重算 | 2024 每台平均：EUV 約 1.88 億歐元、浸潤式約 7,400 萬、乾式 ArF 約 3,100 萬、KrF 約 1,290 萬、i-line 約 670 萬。2023：1.74 億、7,200 萬、2,700 萬、1,190 萬、400 萬 | 兩年的順序都是 EUV ＞ 浸潤式 ＞ 乾式 ArF ＞ KrF ＞ i-line。占比四捨五入到 1%，乾式誤差約一成多，i-line 更大 | 重算 |
| QB-36c | Tom's Hardware〈ASML's roadmap〉 https://www.tomshardware.com/tech-industry/semiconductors/asml-lithograpy-roadmap-examined-from-duv-to-hyper-na | "Each NXE:3800E costs roughly $180 million."；"Priced at approximately $380 million, the EXE:5200B" | 現行 EUV 約 1.8 億美元，High-NA 約 3.8 億美元 | 開頁 |

**缺口**：其餘幾十層裡，浸潤式、乾式 ArF、KrF 各幾層：查無。每片曝光成本（加上折舊和片數）的三種機台比較：沒有專門查。「乾式排程最鬆」：查無。上面的單台價是平均營收，不是牌價。

## 第 15 題　黃光區能戴頭燈、開白光嗎？

**遊戲原句**

| 位置 | 原句 |
|---|---|
| sources/prototypes/fab_v6/story.js:47 | 黃光區。老 K 擋在 3 號機前面 |
| sources/prototypes/fab_v6/story.js:173 | 照著紅點的位置，用強光和放大鏡頭找（編號甲-131） |
| sources/prototypes/fab_v6/art.yaml:14、478、479 | 年長的設備師傅，戴頭燈；「頭燈沒有亮」 |

遊戲文字沒有寫「可以開白光」，只有圖和影片裡的頭燈。

既有：A-34（頭燈規定查無）、A-19（白色螢光管「after only a few minutes」就會曝到光阻，microchemicals）。

**證據**

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QB-37 | 蒙大拿州立大學微製造中心的物品規定 https://mmf.montana.edu/current-users/safety.html | 允許欄："Cameras (no flash in yellow rooms)" | 相機可以帶，但黃光室不能開閃光燈 | 開頁 |
| QB-38 | 佛羅里達大學無塵室主任，MIT labnetwork 討論串（2017-07） https://mtl.mit.edu/pipermail/labnetwork/2017-July/002711.html | "Typical positive resist (example is AZ1500 series) is photosensitive in the violet-blue light spectrum and white LEDs have a very strong blue emission. Your best bet is to use the standard amber filters" | 一般正光阻怕紫光和藍光，白光 LED 藍光很強。建議加琥珀色濾片 | 開頁（論壇，專業人員） |
| QB-39 | 同一論壇（2023-02） https://mtl.mit.edu/pipermail/labnetwork/2023-February/005959.html | 勞倫斯利佛摩國家實驗室的人問："our resist is getting exposed under ambient light within the litho bays within 5-15 minutes"；回覆："we learned that wavelengths below 500 nm must be avoided"；"If we leave our coated substrates on the desk in front of the monitor, the resist is typically exposed within a few hours." | 換了 LED 燈以後，光阻 5 到 15 分鐘就被環境光曝到。要避開 500 奈米以下的光；放在螢幕前幾小時也會曝到 | 開頁（論壇） |
| QB-40 | 肯塔基大學無塵室 https://cense.engr.uky.edu/equipment/cleanroom | "The filtered fluorescent lighting in photolithography cleanrooms contains no ultraviolet or blue light in order to avoid exposing photoresists." | 黃光區的燈濾掉紫外光和藍光，避免曝到光阻 | 開頁 |
| QB-41 | US10465878 無塵室 LED 照明專利 https://patents.google.com/patent/US10465878B2/en | "the yellow fluorescent lamps can be exchanged for white lamps before maintenance work. After completing the maintenance work, a further exchange must be carried out back to the yellow lamps." | 維修前可以把黃燈管換成白燈管，修完再換回來。專利的發明就是讓維修時能切成白光 | 開頁 |

**缺口**：寫明「頭燈」或「手電筒」可不可以的規定，中英文各搜一次，查無。上面多是大學無塵室和 i-line 一類的光阻；193 nm 和 EUV 光阻怕不怕白光、量產廠晶圓在密封盒和機台裡時怎麼規定：查無。

## 第 16 題　EUV 光阻實際多厚？

**遊戲原句**

| 位置 | 原句 |
|---|---|
| sources/prototypes/fab_v6/chip.model.js:44、45 | 厚度算式：每分鐘 3,000 轉時 100（奈米）；超過 112「光阻太厚，光照不到底」；低於 88「光阻太薄，蝕刻時撐不住」 |
| chip.js:53（塗光阻那一步） | 畫面只顯示轉速，切面圖用 100 奈米當底。之後三種機台都接這一步 |

既有：K-054（高寬比約 2 就開始倒；EUV 厚度當時查無）。

**證據**

| 編號 | 來源與網址 | 原句 | 中文大意 | 層級 |
|---|---|---|---|---|
| QB-44 | imec，Adv. Opt. Techn. 6（2017）163–172，EUV 光阻教學文 https://www.frontiersin.org/articles/10.1515/aot-2017-0021/pdf | "A typical resist film thickness range is between 30 nm and 50 nm; in the future, this will be even lower." | 一般厚 30 到 50 奈米，以後會更薄 | 開頁 |
| QB-45 | 同上，圖 5 說明 | "13-nm half-pitch dense line-space pattern. Left: advanced chemically amplified resist 25-nm thick … Right: metal oxide-based resist developed by Inpria Corporation, 18-nm thick" | 印 13 奈米的線：一種光阻 25 奈米厚，另一種 18 奈米厚 | 開頁 |
| QB-46 | 同上，第 164 頁 | "The critical aspect ratio, at which patterns begin to collapse, is approximately 2 (for 22-nm features)." | 高是寬的約 2 倍就開始倒 | 開頁 |
| QB-47 | 光阻廠 Irresistible Materials 等，SPIE 13428（2025） https://pure-oai.bham.ac.uk/ws/files/266703959/SPIE_2025_v2.pdf | "lines of 18.4 nm width at pitch 40 nm can be patterned using a 38 nm film thickness"；"The spun film thickness for L/S was 20–22 nm"（印 14 奈米的線） | 線寬 18 奈米用 38 奈米厚；線寬 14 奈米用 20 到 22 奈米厚 | 開頁 |
| QB-48 | imec〈High-NA EUVL〉 https://www.imec-int.com/en/articles/high-na-euvl-next-major-step-lithography | "printing lines with widths as small as 8nm. This calls for resist films thinner than 20nm to maintain the ideal aspect ratio of 2:1" | 要印 8 奈米的線，光阻要薄於 20 奈米，才守得住 2 比 1 | 開頁 |

重算：100 奈米厚配 12.3 奈米的線，高寬比約 8；30 到 50 奈米配 12.3 奈米，約 2.4 到 4。

**缺口**：找到的是研究機構和光阻廠的數字。台積電等量產線實際用幾奈米：查無。
