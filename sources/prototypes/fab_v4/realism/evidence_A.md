# 證據包 A：黃光區與無塵室

只列找到什麼，沒有判定。

- **層級**：全文＝打開原文並核對到引述；看圖＝我實際打開照片看（描述是我寫的，不是原文）；摘要＝只看到搜尋摘要，引述可能不是原文逐字。
- **來源性質**：大學與研究機構的無塵室規定、IBM 穿衣程序、廠商型錄、專利、媒體參訪都有。台灣量產廠的內部規定幾乎都沒有公開，凡用大學規定的都寫明。專利寫的是「一種做法」，不等於每座廠都這樣做。
- **讀不到、只能標摘要的站**：TSMC 職缺頁（403）、Berkshire、Yale 規定頁（已轉址）、遠見參訪文（內文空白）、SPIE 全文頁、NCTU 論文頁（404）、NARLabs Canon 報告（403）、Intel 節能文件（404）。

## 常用來源代號

| 代號 | 來源 | 層級 |
|---|---|---|
| S-1980 | ASML NXT:1980Di 產品頁與產品圖 https://www.asml.com/en/products/duv-lithography-systems/twinscan-nxt1980di | 全文＋看圖 |
| S-1950 | 二手 ASML XT:1950Hi（浸潤式）在廠內的照片 https://moov.co/marketplace/steppers-scanners/asml/asml-twinscan-xt1950hi/e2eb88d147cb47c8adbb9553e888f631 | 看圖 |
| S-1700 | ASML 工程師與 XT:1700i（第一台量產浸潤式）合照 https://www.asml.com/news/stories/2021/twinscan-20-years-innovation | 全文＋看圖 |
| S-NIK | Nikon NSR-S636E 產品圖 https://www.nikonprecision.com/products-and-technology/immersion-and-multiple-patterning/nsr-s636e/ | 看圖 |
| S-CS | ASML 客服頁，含多張無塵室工作照 https://www.asml.com/en/products/customer-support | 全文＋看圖 |
| S-7370 | 專利 US7370659 https://patents.google.com/patent/US7370659B2/en | 全文 |
| S-1101 | ASML 專利 US11016402 https://patents.google.com/patent/US11016402B2/en | 全文 |
| S-6682 | 專利 US6682406 https://patents.google.com/patent/US6682406 | 全文 |
| S-1228 | 專利 US12287589（EUV）https://patents.google.com/patent/US12287589B2/en | 全文 |
| S-EP14 | ASML 專利 EP1457828 https://data.epo.org/publication-server/rest/v1.2/patents/EP1457828NWA2/document.pdf | 全文 |
| S-USC | 南加大無塵室規定 https://nanofab.usc.edu/files/2023/09/John-OBrien-Nanofabrication-Lab-Policy-Nov2021-1.pdf | 全文 |
| S-MIT | MIT.nano 規定 https://mitnano.mit.edu/sites/default/files/2022-05/Cleanroom%20Protocol%20May%202022_0.pdf | 全文 |
| S-AS | 中研院物理所無塵室規定 https://www.phys.sinica.edu.tw/~qmsf/download/CleanroomRules.pdf | 全文 |
| S-UW | 滑鐵盧大學 QNFCF https://qnfcf.uwaterloo.ca/data/access/operating-policies/maintaining-a-clean-environment | 全文 |
| S-CNF | 康乃爾 CNF 手冊 https://www.cnfusers.cornell.edu/sites/default/files/policies/CNF%20Lab%20Manual%20v10.8.pdf | 全文 |
| S-IBM | IBM 無塵衣穿著程序 https://www.pblprojects.org/wp-content/uploads/2019/03/IBM_CleanroomGowningInstructions.pdf | 全文 |
| S-SYR | 記者參訪 Intel Fab 52 https://mobilesyrup.com/2025/10/22/inside-intel-chip-fabrication/ | 全文 |

---

## 一、曝光機

A-01｜bay｜鏡筒直接露在普通房間中央，沒有外殼
- 找到：浸潤式曝光機三張實機或產品圖（S-1980、S-1950、S-NIK）外觀都是整面平板外殼，鏡頭與晶圓台不外露（看圖）。拆殼是維修動作：清台子要「removing one or more panels of the housing, sliding the wafer chuck out of the housing」（S-7370，全文）。
- 真實細節：鏡頭與台子露出來的畫面，出現在兩種地方：產品頁的剖面示意圖（S-1980，看圖）、原廠組裝或維修的無塵室（S-CS 與 S-1700 頁的照片，看圖：整捆藍色氣管、線束、銀色金屬大圓筒、鋁梯凳、白色無塵衣、白光照明）。
- 缺口：沒有查到量產中打開外殼的現場照片。

A-02｜bay、B1、B7｜紫色的光從鏡頭射出、看得見光錐或紫光
- 找到：人眼可見範圍「A typical human eye will respond to wavelengths from about 380 to about 750 nanometers」（https://en.wikipedia.org/wiki/Visible_spectrum，全文）；這種機台用 193 nm（S-1980「1.35 NA 193 nm catadioptric projection lens」，全文），數值落在該範圍之外。光路有外罩並灌惰性氣體：「enclose the laser beam path between the laser and the lithography and to purge the enclosure with a gas」（US7230964／US6704339，摘要）；另有專利在外罩被拆時讓雷射打不出來（US6891593 系列，摘要）。
- 真實細節：新聞影片裡看得到的紫光是 EUV 光源的錫電漿：「visible as purple plasma ignitions in chamber」（https://tech.yahoo.com/computing/articles/tsmc-gives-ultra-rare-video-162500158.html，全文），是 EUV 機，不是 193 nm 浸潤式。ASML 產品圖的內部光路是插畫（S-1980，看圖）。
- 缺口：沒有查到任何來源直接寫「193 nm 曝光時人眼看不到」，也沒有查到光阻或鏡片在曝光時會不會發出可見螢光。查過：scanner visible glow、excimer invisible、Class 1 enclosure。

A-03｜bay｜鏡頭與晶圓之間是空氣
- 找到：「using a liquid medium, typically water, between the lens and the wafer during exposure」（https://en.wikipedia.org/wiki/Immersion_lithography，全文）；ASML：「Immersion lithography uses a pool of ultra-pure water between the lens and the wafer」（S-1700，全文）。
- 真實細節：水只留在鏡頭底下很窄的縫裡，像一小片水膜，由鏡頭周圍的罩子圍住（US9627203 等，摘要）。
- 缺口：沒有查到實拍的水膜照片。

A-04｜bay｜一片裸晶圓放在開放的圓台上曝光，台子只有一個
- 找到：「two complete wafer table modules (or wafer stages)」；「When the wafer on table one is being exposed, another wafer is loaded on table two and then aligned and mapped」（S-1700，全文）。
- 真實細節：一台量測、一台曝光，然後對調位置（同上）。
- 缺口：量產機內部真實照片查不到（ASML 只公開 EUV 機 NXE:3400 台子的圖，alt「Inside a TWINSCAN NXE:3400 wafer stage during exposure」）。

A-05｜B1、W4｜機身是白色或奶油色的大箱子
- 找到（看圖）：
  - S-1980：白色平板、深藍灰色底座與框邊；長方形長箱，窄的一端是操作面。
  - S-1950（真實廠內、黃光下）：白板在黃光下看起來是橘黃色；側面是從地到近天花板的整片平板，有細直縫；下緣深色。
  - S-1700：上半淺色、下半深灰的直條面板，中間一道黑線。
  - S-NIK：淺灰配深藍面板，一條紅色直條。
- 真實細節：操作面有螢幕、鍵盤架、圓形紅色急停鈕；面板上貼警告貼紙；機旁有深灰色機櫃、地上有吸塵管與小幫浦（S-1950，看圖）。
- 缺口：無。

A-06｜B1、W4｜機台高度是人的兩倍
- 找到：**公開的長寬高與重量查不到**。查過 ASML 各產品頁、Nikon S635E／S636E、Canon、二手機台網站、中英文搜尋。
- 真實細節：S-1700 的合照裡，站著的人在機台前面，機台頂約為站立者身高的 1.6 倍（我從照片粗量，透視未校正，不是公布數字）。二手機照片裡機台接近天花板（S-1950，看圖）。
- 缺口：沒有任何可引用的尺寸。「大如公車」的說法找到的是 EUV 機：「roughly the length of a city bus and extends downward to the floor below」（https://www.theregister.com/2025/10/12/gelsingers_foundry_dream_lives_on/，全文），不是浸潤式。

A-07｜B1｜側面有一個小窗，透出淡紫光；W4｜三扇高窗看得到內部機構
- 找到（看圖）：S-1980 與 S-1950 的深色小窗在**正面操作端**，窗裡是兩排黑色光罩盒；側面是整片平板，沒有窗。S-NIK 只有左下門上兩個深藍色小窗。
- 真實細節：窗裡看到的是光罩盒，沒有看到發光。
- 缺口：沒有查到側面大玻璃窗的浸潤式機台；不能排除其他機型有。

A-08｜bay、B1、W4、B7｜黃光區是琥珀色燈光
- 找到：「filtered fluorescent lighting, yellow LED or low-pressure sodium lighting in photolithography cleanrooms contains no ultraviolet or blue light… gives virtually all such spaces a bright yellow color」（https://en.wikipedia.org/wiki/Photolithography，全文）；記者「The lighting was weirdly yellow」（S-SYR，全文）；「環境中凡波長低於500 nm的光波都必須被阻絕」（陽明交大論文，摘要）。
- 真實細節：黃光下藍色的東西會變灰或變黑：「Do blue objects in your yellow room look blue instead of grey or black?」（https://www.microchemicals.com/dokumente/application_notes/photoresists_storage_ageing_refilling_dilution.pdf，全文，用來檢查黃光夠不夠純）。白色面板看起來是橘黃色（S-1950，看圖）。天花板是長條燈。維修時有的廠另開白燈：「additional white, 'neutral' room lighting is often provided which can be used during the maintenance work」（https://patents.google.com/patent/US10465878B2/en，全文）。
- 缺口：台灣廠的實際燈色照片沒有另外取得。

A-09｜W4｜琥珀色 FOUP 放在機台的裝載口，天車軌道在頭上
- 找到：晶圓裝在 FOUP 裡，滿載 25 片「between 7 and 9 kilograms」（https://en.wikipedia.org/wiki/FOUP，全文）；「vehicles slightly larger than your average carry-on suitcase zipped along on a monorail system」（S-SYR，全文）。
- 真實細節：FOUP 顏色有「Amber, blue, clear, green, red, black (ESD shell only)」，附彩色把手與標籤夾（https://www.entegris.com/content/dam/product-assets/a300foups/datasheet-a300foups.pdf，全文）；約 416 mm 寬、333 mm 深（Entegris Spectra 型錄，全文）。S-1980 產品圖的左下有一個琥珀色 FOUP（看圖）。曝光機與塗佈顯影機搭配使用的例子：論文用「ASML's XT-1900Gi model and the track of TEL's Lithius Pro-I」（https://pmc.ncbi.nlm.nih.gov/articles/PMC9696816，全文），專利把 FOUP 裝載口畫在塗佈顯影機那一端（US7282675 等，摘要）。
- 缺口：連線機台的 FOUP 裝載口在曝光機側還是塗佈顯影機側，沒有查到現場照片。

A-10｜bay｜FOUP 放在一般檯面上
- 找到：FOUP 由天車送到裝載口或存放架（FOUP 條目與 S-SYR，全文）。
- 缺口：FOUP 能不能暫放桌上，查不到規定。

A-11｜W4、B7｜機台上有紅黃綠訊號燈塔
- 找到（看圖）：S-1980 與 S-1950 的正面都有直立的多色燈塔（紅／橘／綠／藍），裝在正面板上，不是立在機頂。
- 缺口：各顏色在各廠代表什麼，沒有查。

A-12｜W4｜人員穿全白無塵衣、頭罩、口罩、護目鏡、手套，在螢幕前操作
- 找到：「hair and/or beard nets, a body suit, a hood, two pairs of boots, two pairs of gloves, and safety glasses」（S-SYR，全文）；同文照片說明「A worker completes tasks on a computer inside Intel's Fab 52」。
- 真實細節：ASML 照片的白色無塵衣有細格紋（防靜電紗）、手套蓋住袖口、袖上貼黃色防靜電標誌（S-CS，看圖）。
- 缺口：無。

A-13｜B1、bay｜地面空曠、沒有人
- 找到：「everywhere I looked, machines whirred, lights blinked, and people suited up like me bustled」；地板「composed of perforated metal tiles that allow the air to vent out」（S-SYR，全文）。
- 真實細節：地板是一塊塊方形高架地板，部分有孔或格柵（S-1950 看圖；S-SYR 全文）。
- 缺口：台灣廠黃光區平常有幾個人，查不到。

## 二、夜班與燈光

A-14｜B7、動作④｜深夜、黃光區大部分的燈關著
- 找到：量產廠連續運轉。「SkyWater and GlobalFoundries both have to run 24/7 shops」（https://spectrum.ieee.org/amp/heres-what-its-like-inside-a-chip-foundry-during-the-covid19-pandemic-2650279844，全文）；ASML 客戶要機器「running 24 hours a day, seven days a week, 365 days a year」（S-CS，全文）；台積電職缺頁：日班約 7:20–19:20、夜班 19:20–隔日 7:20（https://careers.tsmc.com/en_US/careers/JobDetail/440，摘要）。
- 真實細節：依上述輪班，夜班時段有人上班。
- 缺口：**黃光區夜間會不會關燈，查不到任何來源**（正反都沒有）。查過：夜班關燈、lights-out fab、節能照明、感應照明。最接近的是 Intel 節能文件提到「lighting is on when not truly required」（摘要，沒有指明區域）。

A-15｜B7、動作④｜外套搭在黃光區的椅背上
- 找到：
  - 中研院：「入換衣區不得穿著厚重外套或毛衣，應先脫下再行進入；嚴禁將厚重外套或毛衣置放換衣區內」（S-AS，全文）。
  - 滑鐵盧：「Do not wear shorts, skirts, outerwear (jackets & coats), hoodies, hats, etc.」（S-UW，全文）。
  - 康乃爾：禁止品列有「cloth items」「hats & coats」（S-CNF，全文）。
- 真實細節：便服與私人物品放在更衣室可上鎖的置物櫃：「Secure lockers for clothing and personal property」（https://gotopac.com/art-cr-gowning-room-design ，全文）。
- 缺口：以上是研究機構規定；台灣量產廠的條文查不到。

## 三、紙、筆、撕紙

A-16｜B6、drawer、動作⑤｜泛黃的舊紙本筆記本、手寫紙條放在機台旁
- 找到：
  - 「無塵室內嚴禁使用普通紙本及鉛筆，需使用無塵室專用紙」（S-AS，全文）。
  - 「all paper/cardboard products (specially designated cleanroom paper is permitted), wood, pencils…」為禁止品（S-MIT，全文）。
  - 康乃爾允許「cleanroom paper & notebooks」與「Paper items sealed in plastic」（S-CNF，全文）。
  - 「manuals are normal paper so they are not allowed inside」；改用平板（https://americas.fujielectric.com/?p=23333，全文）。
- 真實細節（無塵筆記本）：藍色護貝封面、線裝，100 張藍色橫線紙（Texwipe TX5708，摘要）；另一種是白紙、塑膠線圈、塑膠封面（TexWrite 22，摘要）；也有淡藍色紙配半透明塑膠封面（摘要）。
- 缺口：台灣量產廠現在還用不用紙本筆記，查不到。

A-17｜B6、動作⑤｜藍色原子筆寫字
- 找到：禁止的是鉛筆、橡皮擦與自己帶的筆：「Pencils, pens, erasers, or tape (cleanroom pens are stocked in the cleanroom)」（S-USC，全文）；「Any form of graphite pencils – use permanent ink ONLY」（S-UW，全文）；「Approved ball point pens shall be the only writing tool used」（Yale，摘要）；「No pencil, erasers or retractable pens」（北德州大學，摘要）。
- 真實細節：無塵原子筆有黑、藍、紅墨水，聚丙烯筆桿、低鈉墨水（Fisher，摘要）。黃光下藍字看起來偏灰黑（見 A-08，全文）。
- 缺口：無。

A-18｜B9、動作②｜在黃光區把紙撕成兩半
- 找到：「Do not rip paper inside the cleanroom」（S-USC，全文）。無塵紙廠商則說撕開也少掉屑：「即使紙纖維被撕斷，也不會產生塵粒」（Misumi，摘要）；剪紙測試裡無塵紙「produced half as many particles as its counterpart: standard printer paper」（https://cando.golighthouse.com/en/?p=8065，全文，是剪不是撕）。
- 真實細節：無塵紙常見白色或淡藍色。
- 缺口：台灣廠有沒有「不准撕紙」的條文，查不到。

A-19｜B6｜機台旁的桌子、小檯燈
- 找到：無塵室可以有工作桌與不鏽鋼家具（見 A-31、A-37 型錄）。
- 缺口：一般檯燈能不能帶進黃光區，查不到。普通白光管照光阻「after only a few minutes」就會曝到（microchemicals，全文，指白色螢光管）。

A-20｜drawer、動作⑤｜在櫃子或機台上寫字留紙條
- 找到：「嚴禁在設備、櫃子上書寫」；「任何物品須先經清洗除塵」（S-AS，全文）。
- 缺口：無。

## 四、識別證與更衣

A-21｜B5｜識別證用藍色掛繩掛在胸前、無塵衣外面
- 找到：
  - IBM：識別證「between the shoulders and the elbow for proper display and to avoid interference with tools and product」，可「clipped to the outside of the jumpsuit or to a cleanroom approved lanyard」（S-IBM，全文）。
  - 滑鐵盧：「fastened to their cleanroom coveralls」、隨時配戴（https://qnfcf.uwaterloo.ca/data/general/operating-policies/id-badges-must-be-worn-while-in-cleanroom，全文）。
- 真實細節：ASML 照片裡，識別證（有大頭照）插在無塵衣**左胸的透明口袋**，沒有掛繩；旁邊另掛一把鑰匙（S-CS，看圖）。
- 缺口：台灣廠識別證戴在哪裡，查不到。

A-22｜B5｜白底、上緣藍條的識別證
- 找到：台積電駐廠承攬商用紅色證、正式員工不是紅色（uptogo，摘要）。
- 缺口：台灣廠正職與實習生的證件樣式查不到。

A-23｜B5、W4、B9｜無塵衣白色；領口顏色代表身分
- 找到：Intel 粉紅色衣服代表可碰銅製程（S-SYR，全文）。ASML 照片有白色與淺藍色兩種（S-CS、S-1700，看圖）。
- 缺口：台灣廠用顏色區分身分的規則查不到；「橘色領口」沒有找到對應。

A-24｜locker、B5｜更衣室有藍色金屬置物櫃
- 找到：更衣室設備清單：「Secure lockers for clothing and personal property」「Open garment rack for reusable garments」「Gowning benches for putting on booties」「Cleanroom mirror for final self-inspection (side-by-side with poster showing a correctly garbed model)」（https://gotopac.com/art-cr-gowning-room-design，全文）。
- 真實細節：另有髮帽、口罩、手套的壁掛抽取盒、黏塵墊、鞋架（同上，全文）。
- 缺口：置物櫃顏色沒有規定可查。

A-25｜locker｜木頭長椅與木衣架
- 找到：木頭列在禁止品（S-USC、S-MIT，全文）。型錄上的更衣長椅與衣架是 304 不鏽鋼（Terra Universal、Palbam，摘要）。
- 真實細節：長椅同時是「髒側／乾淨側」分界；穿好鞋套的腳放到乾淨側：「Booties stay on "clean" side」（gotopac，全文）。
- 缺口：禁止品規定指無塵室內；更衣室外側是否同樣禁木頭，沒有查到。

A-26｜locker｜無塵衣用衣架掛著，口罩與手套散放在長椅上
- 找到：IBM 程序把衣物扣好掛回衣架（S-IBM，全文）；口罩、手套由抽取盒取用（gotopac，全文）。
- 缺口：無。

A-27｜動作①｜進黃光區前先吹 air shower
- 找到：
  - 位置在更衣與無塵室之間；「3,000 ft/min (15 m/s) to 7,000 ft/min (36 m/s)」，持續「30–45 seconds」；人「lift their arms and turn their bodies」（https://en.wikipedia.org/wiki/Air_shower_(room)，全文）。
  - 「人員必須站立於空氣洗淨室中央踏腳板上輕微搖動雙手、雙腿」；「不可超過 2 個人同時進入」（S-AS，全文）。
- 真實細節：鋼或塑膠材質的小間，噴嘴裝在牆與天花板，從第二道門出去（同上維基條目，全文）。
- 缺口：台積電等廠現在是否每個入口都有 air shower，查不到；有業界文章質疑效果（cleanroomtechnology，摘要）。

A-28｜動作①｜新人把頭罩戴反
- 找到：正確做法「Put the hood on front to back, snaps on outside… Adjust so that face opening is below chin and veil is snug against face」（S-IBM，全文）；「頭罩下擺必須完全紮入無塵衣之衣領內」（S-AS，全文）。常見錯誤之一是「not utilising a mirror or gowning buddy」（https://cleanroomtechnology.com/top-4-cleanroom-donning-mistakes，全文）。
- 真實細節：頭罩後腦有扣帶可調（ASML 照片，看圖）；穿的順序是頭罩→無塵衣→無塵鞋（S-AS）。
- 缺口：「戴反」這個具體錯誤沒有找到紀錄。

## 五、晶圓檯上的微粒

A-29｜B8｜台面布滿規則的小圓凸點
- 找到：凸點約一萬顆，直徑數百微米、高約 100 微米：「on the order of 10,000 burls, each having a diameter on the order of hundreds of microns and a height the order of 100 microns」（US11953838，摘要）；清潔時「the only surface that is actively cleaned is the burl top area」（S-1101，全文）。
- 真實細節：材料是矽碳化矽類陶瓷（US10898955，摘要；EP3334560 寫反應燒結碳化矽，全文）。
- 缺口：台面的真實顏色查不到。依上述尺寸，肉眼看到的顆粒感和圖中「一顆顆圓點」差多少，沒有找到照片可對照。

A-30｜B8、動作③｜強光斜照，台面出現一顆亮點，用眼睛找到
- 找到：
  - 會散射光的微粒，人眼大約看得到 10 微米：「a healthy human eye can see down to about Dp = 10 μm」；一般物體約 70 微米（https://www.me.psu.edu/cimbala/me433web_Spring_2015/Lectures/Slides_Particles.pdf，全文，課堂投影片）。
  - 「Small particles, although not visible by eye…」（EPFL，https://www.epfl.ch/research/facilities/cmi/equipment/photolithography/asml-pas-5500-350c/，全文）。
  - 斜光或暗視野讓刮傷與微粒變亮是檢測常用原理（Keyence，摘要）。
- 缺口：**維修人員用手電筒或斜光檢查晶圓台的做法，查不到來源**。

A-31｜動作③（怎麼發現）｜微粒怎麼被找到
- 找到：
  - 「If focus spots are detected at a consistent location on several wafers, the wafer chuck is likely contaminated and must be cleaned」（S-7370，全文）。
  - 「When focus spots appear at identical or near-identical positions for different wafers, this is most likely caused by substrate holder contamination (so-called 'chuck-spots')」，資料來自曝光前量的高度圖（S-EP14，全文）。
- 真實細節：畫面是電腦上的整片晶圓高度圖，一個小點連續幾片都在同一位置。業界叫 chuck spot、focus spot、hot spot（S-6682、US7572342，全文）。
- 缺口：高度圖用什麼顏色顯示（例如紅點），查不到。

A-32｜動作③、B8｜手拿清潔石，只擦那一點
- 找到：
  - 手持真的有：「the cleaning abrasive is typically hand held and abrading action applied to the wafer chuck surface」；先用沾溶劑（丙酮）的海綿擦（S-6682，全文）。該專利另提圓柱形氧化鋁石、約 3–5 公分、接不鏽鋼握把與真空吸塵。
  - 機內自動也有：「an in-situ granite cleaning stone was used… This in-situ cleaning is more time-efficient (order of minutes) than manual cleaning (4 hours), but is less thorough」（S-1101，全文）。
  - 「SpotLess 2 Wafer Table Cleaning System automatically cleans excessive focus spots caused by particles on the exposure chuck without the intervention of an operator」（S-1980，全文）。
  - 台積電專利（EUV）：石頭在台子上方，台子在底下移動；「the stone is composed of marble」；也有「manually performed by an operator」（S-1228，全文）。
- 真實細節：自動清潔的範圍是整面：「until the entire surface area of the wafer clamp 322 has been treated」（S-1228，全文）；灰塵可能只是「displaced… in between the burls」（S-1101，全文）。
- 缺口：只擦單一點的做法，查不到。

A-33｜動作③｜清台子時機器怎麼停、誰做、要多久
- 找到：
  - 「shutting down the stepper or scanner machine, removing one or more panels of the housing, sliding the wafer chuck out of the housing, and cleaning the chuck manually」，之後「must be recalibrated」，可能還要跑測試片（S-7370，全文）。
  - 手動約 4 小時（S-1101，全文）；EPFL：「wearing, time-consuming, and needs re-calibration」（全文）。
  - 開機殼可能再帶進微粒、動到機械設定（US7572342，全文）。
- 真實細節：原廠現場工程師穿「smock or jumpsuit, gloves, foot coverings, head covering, eye safety equipment」（ASML／Cymer 職缺，摘要）。維修現場：面板拆下、蓋鋁箔防塵布、地上有吸塵管與小幫浦、鋁梯凳、筆電放在機台框架上（S-CS，看圖）。
- 缺口：台灣廠由設備工程師還是原廠工程師做，查不到。

A-34｜B9｜戴頭燈、橘色領口的人把手放在機台上
- 缺口：無塵室維修戴頭燈、黃光區能不能用白光頭燈，查不到。

## 六、晶圓、光罩、工具

A-35｜B11、動作⑥｜三片晶圓裸放在黃光區桌上並排
- 找到：
  - 晶圓平常密封在 FOUP 裡，由天車搬（A-09）；Spectra FOUP「sealed wafer environment that provides static protection, white-light shielding」（全文）。
  - 人工目視有：「A wafer is handled by hands and is visually inspected by eye-sight for large defects」（https://patents.google.com/patent/US6166801A/en，全文）；「manually observe the wafer under bright light while it is being rotated and nutated」（US6407809，摘要）。
  - 300 mm 用目視檢查機：晶圓由機器夾著轉動、傾斜，用搖桿調（Nikon OPTISTATION 3000，摘要）；300 mm 產線把自動巨觀檢查做進黃光機台（IBM，摘要）。
- 真實細節：與「比對多片」相近、有來源的畫面有兩種：電腦上多片晶圓的高度圖（A-31）、檢查機裡夾著轉動的晶圓（本條）。取片用真空吸筆，不用鑷子（US6072157，摘要）。
- 缺口：「裸晶圓不可放桌上」的明文規定查不到（中研院只寫用完儘速移走）。

A-36｜B11｜另一座廠的舊機台，形狀不同、淺灰色
- 找到：Nikon 機是淺灰配深藍（S-NIK，看圖）；ASML 早期浸潤式 XT:1700i 是上淺下深灰的直條面板（S-1700，看圖）。
- 缺口：無。

A-37｜drawer｜灰色鋼製工具車，散放螺絲起子、六角扳手、鑷子、螺絲
- 找到：中研院「無塵室允許攜入各自的工具箱」（S-AS，全文）；無塵室工具車是電解拋光 304 不鏽鋼、可上鎖抽屜、桌面有擋邊「防滾落」、無塵室輪子（Palbam，https://www.gotopac.com/palbam-toolcart.html，全文）。
- 真實細節：ASML 照片有紅色塑膠工具箱（看圖）。
- 缺口：工具要不要形跡管理（每把一格），沒有查到半導體來源。

A-38｜drawer｜機台螢幕顯示一條鐘形曲線
- 缺口：沒有專門查。找到的真實畫面是晶圓圖（A-31；Nikon S636E 螢幕也顯示晶圓圖，看圖）與 CD-SEM 影像（A-43）。

A-39｜mask｜兩片裸光罩放在開放桌面的灰墊上
- 找到：
  - 光罩一片一盒：RSP150 盒「reduce particle contamination within the lithography bay」，容量 1 片，盒 214.6 × 230 × 142 mm，透明外殼、黑色底（https://www.entegris.com/content/dam/product-assets/150mmreticlesmifpods/datasheet-rsp150-single-reticle-smif-pod-5621.pdf，全文）。
  - 「Reticles are encapsulated in the sealed pod to avoid particulate contamination in storage, as well as in manual or automatic transport」（SPIE 3748，摘要）。
  - 存放在自動光罩倉儲（Brooks，摘要），有的灌氮氣或乾淨空氣（US9772563，摘要）。
- 真實細節：機台正面窗裡就看得到兩排黑色光罩盒（S-1980、S-1950，看圖）。另有可放六片的透明罩盒，附把手（https://www.entegris.com/content/dam/product-assets/multiplereticlepods/datasheet-multiplereticlepods.pdf，全文）。
- 缺口：「裸光罩不可放桌上」的明文規定查不到。

A-40｜mask｜用鑷子夾光罩；桌燈照光罩
- 找到：「Handling masks only by the edges or alternatively using a mask pick」（Compugraphics，摘要）；人手與手套的靜電會傷光罩（SEMI E163 相關，摘要）。
- 缺口：用桌燈看光罩的做法查不到。

A-41｜mask｜光罩是方形玻璃，肉眼看得到粗細線條；沒有保護膜
- 找到：152 × 152 × 6.35 mm 方片（RSP150 型錄，全文）。保護膜（pellicle）讓灰塵離開焦點（摘要）。
- 缺口：量產光罩肉眼看起來是什麼樣子（線條看不看得到），沒有專門查到。

## 七、其他場景

A-42｜B12｜顯微鏡下一顆米色半透明有稜角的砂粒
- 找到：無塵室微粒先用光學顯微鏡篩，再用電子顯微鏡加元素分析（Thermo Fisher，摘要）；光罩微粒用拉曼加電子顯微鏡（RSC 2022，摘要）；石英零件會掉屑（專利，摘要）。
- 缺口：廠內石英或砂粒的真實顯微照片查不到。

A-43｜wall｜一道發光高牆代表「光學的極限」；要換成真實現場
- 找到的真實畫面（只列候選，不排序）：
  1. **CD-SEM 螢幕上的密線影像**：論文圖 1a「is a CD-SEM of a 1:1 line and space pattern with a 38 nm critical dimension」，「38 nm can be obtained at an NA of 1.35」（PMC9696816，全文＋看圖）。
  2. 線條糊在一起：最小的線「pattern in resist without excessive collapse or fusing」（OSTI 等，摘要）。
  3. 鏡頭、水、晶圓（A-03、A-04）。
- 真實細節：CD-SEM 影像是黑白、有雜訊，幾條淺灰直條隔著深灰溝，畫面上有虛線框、量測數字、底部白色強度曲線與比例尺（看圖）。同篇圖 1b 是「鏡頭數值孔徑越大、能印的線越細」的曲線，1.35 時約 38 nm。產品頁：「production resolutions down to 40 nm (C-quad) and 38 nm (dipole)」（S-1980，全文）。
- 缺口：「剛好印不出來」的一系列對照照片（線寬逐步縮小到糊掉）沒有取得全文圖。

A-44｜wall、動作｜人穿帽T、牛仔褲、背包站在現場
- 找到：禁帽T、外套、背包：「hoodies」「Backpacks, fabric or leather pouches/bags」（S-UW，全文）；「不得攜入手提袋、書籍」（S-AS，全文）。Intel 參訪「We couldn't bring in any wireless devices like phones or even smartwatches」（S-SYR，全文）；台積電廠區多年禁用智慧手機（https://www.cna.com.tw/news/afe/201901140294.aspx，全文）。
- 缺口：無。

A-45｜B10｜走廊牆上一支舊式有線話筒電話在響
- 找到：無塵室電話是平面貼膜、免持、壁掛或嵌牆：「Completely smooth front panel is sealed with an overlay that keeps the phone particulate-free」；「Oversized buttons allow easy operation for gloved hands」（GAI-Tronics，https://hubbellcdn.com/ohwassets/HCE/gai-tronics/gai-tronics-US/product%20literature/Telephones/GTC-PUB-891200.pdf，全文）；另一款裝在「gowning rooms, airlocks, corridors」（https://cleanroomspecialists.squarespace.com/cleanroom-communications/analog-telephones，全文）。
- 真實細節：沒有話筒，一塊平板加大按鍵，自動接聽。
- 缺口：台灣廠內用什麼電話（分機、PHS、公務手機）查不到；「話筒震動」沒有對應來源。大學廠有人說允許手機（labnetwork 郵件論壇，全文），與 Intel、台積電做法不同。

A-46｜B10、B2｜走廊或會議室的玻璃窗看得到琥珀色的黃光區
- 缺口：查不到。查過：參觀走道、viewing window、TSMC／UMC／Intel。唯一相近的是 ASML 原廠組裝區的照片，走道側有一排玻璃窗（S-CS，看圖，白光、不是黃光區）。

A-47｜B2｜會議室桌上有紅筆、晶圓照片、冷掉的咖啡
- 找到：無塵室禁飲食（S-UW「Food, drinks, chewing gum, candy, etc.」，全文）。會議室在無塵室外的場景沒有規定可查。
- 缺口：檢討會用紙本照片還是螢幕，查不到。

A-48｜B11｜好幾個穿白色無塵衣的人站在遠處
- 找到：現場有多人走動（A-13）；ASML 訓練照是一群人圍著機台（S-CS，看圖）。
- 缺口：無。
