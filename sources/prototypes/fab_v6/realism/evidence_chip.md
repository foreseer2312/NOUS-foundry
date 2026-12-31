# 證據檔：我的晶片、首頁、圖解、實驗、測試介面（S1，2026-12-31）

範圍：`chip.js`、`chip.model.js`、`hub.js`、`guide.js`、`labs.js`、`tester.js` 裡玩家看得到的字，加上 `chip.model.js` 的算式。只列說法和來源，不判對錯。

共 148 條。層級：開頁＝打開原頁讀到；摘要＝只看到搜尋摘要；現成＝專案裡已有的事實卡或證據檔；S1 算術＝用 node 實跑 `chip.model.js` 或自己計算；查無＝找過沒找到；未查＝這次沒有找。英文原句後面沒有逐句翻譯的，意思寫在同一格。

## 和來源對不起來、或查無的（S2 先看）

只並列兩邊原句，不寫對錯。

1. **K-019**（chip.model.js:23、chip.js:105）遊戲：「工作時的溫度 約 39 度（EUV 加塑膠封裝，過關）」 來源：環境 37 °C，塑膠封裝 39.49 °C（升 2.49 度），填膠 37.6 °C（升 0.6 度）。兩種都判過關。模型沒有給溫度上限，只檢查功率 ≤ 0.07 W。這是晶片溫度，組織的溫度模型沒算。；**K-018**（chip.model.js:23–24、78）遊戲：「一點都不能燙；晶片貼著大腦，只能熱一點點」 來源：①「thermal damage to the brain may occur in devices that cause a > 2°C temperature rise」②「ISO 14708-1 … active implants must not increase surrounding tissues’ temperature by more than 2◦C」③「an increase in temperature of up to 1–2 °C, approximately 39 °C, may be the upper limit」。
2. **K-011**（chip.model.js:71、chip.js:81）遊戲：「它會遇到的溫度，都要先量過。（選項：零下 40 度／常溫 25 度／高溫 125 度）」 來源：晚上約 −130 °C。遊戲最冷只量到零下 40 度。月球車在夜間有沒有保溫、晶片實際會遇到幾度：沒有查到。；**K-010**（chip.model.js:22）遊戲：「月球的白天很燙，晚上冷到零下。」 來源：白天約 120 °C；晚上「-208 degrees Fahrenheit (-130° C, 140 K)」。
3. **K-038**（chip.model.js:52（月球、腦機選乾式））遊戲：「線太粗，電晶體跟不上這個速度。」 來源：「250 or 150 nm photolithography」「110 to 200 MHz」：真實太空處理器用的線比 62 奈米粗。遊戲設月球晶片要 1.5 GHz；重算 62.3 奈米的上限是 1.4998 GHz，差 0.0002 而判不過。
4. **K-015**（chip.model.js:21）遊戲：「需求三項：沒有空氣也要散熱、只做兩百顆、白天很熱晚上很冷（沒有提輻射）」 來源：「The RAD750 is a radiation-hardened single-board computer」（抗輻射處理器），同頁列出它用在繞月的 Lunar Reconnaissance Orbiter。chip.js、chip.model.js 都沒有出現「輻射」。
5. **K-100**（chip.model.js:79）遊戲：「裝了風扇，機身太重，飛不起來。」 來源：「maximum takeoff weight of 5,300 lb (2,404 kg)」；風扇約 10 到 15 公克（摘要）。
6. **K-004**（chip.model.js:18）遊戲：「停機坪的地面，曬到快六十度。」 來源：NASA 紐約的黑色屋頂夏天量到約 77 到 82 °C（S1 換算）。停機坪地面的數字：查無。
7. **K-001**（chip.js:102）遊戲：「你要做的，是十年後才會用到的晶片。」 來源：① 「Wireless sensor network node and gateway node are designed and deployed in the tea plantation for collecting soil moisture in real time.」（2019 年已在茶園裝無線節點量土壤水分）② 「It's been three years, you can see the weatherbeaten SenseCAP still works」（茶園的感測器已用了三年）③ 「The Yutu-2 rover utilizes a combination of ground-based teleoperation and on-board autonomous control.」（月球車已有地面遙控加車上自主控制）。都不是「每一株一顆」，也不是全程自主。
8. **K-017**（chip.model.js:23–24）遊戲：「2036 年，復健病房；用念頭打出第一句話」 來源：2021 年：「used the system to “type” words on a computer at a rate of 90 characters per minute」。若「第一句話」指這位病人自己的第一句，和來源不衝突；原句沒有說清楚。
9. **K-059**（chip.js:62、chip.model.js:55）遊戲：「沒對準時，不用重塗，直接再推、再「照下去」」 來源：「a misaligned wafer is a metrology finding… even though it triggers the same rework」（同樣要去光阻重來）；專利摘要：重工是移除光阻圖案，再塗新的一層。
10. **K-057**（chip.model.js:55、chip.js:60）遊戲：「推到差 5 以內（紫色是光罩，還差 N 奈米）；三種機台都用 5」 來源：乾式機台：「a matched machine overlay of ≤ 5 nm」；浸潤式 2.5 奈米。EUV 線寬 12 奈米時，5 奈米約是線寬的四成（S1 算術）。
11. **K-061**（chip.model.js:34）遊戲：「倒上顯影液，照到光的地方會洗掉。」 來源：「dissolve either the exposed (in the case of positive resists) or the unexposed (in the case of negative resists) resist areas」。負光阻相反。
12. **K-064**（chip.model.js:56）遊戲：「洗太久。線變得很細，倒了。」 來源：變細：未曝光的光阻也會慢慢被溶掉（dark erosion，開頁）。倒掉：「Pattern collapse is often caused by unbalanced capillary forces that act on features during drying steps」（摘要，沖洗後乾燥時的毛細力）。直接說「顯影過久造成倒線」的來源：查無。
13. **K-054**（chip.model.js:44–45、chip.js:58）遊戲：「三種機台都用約 100 奈米的光阻」 來源：摘要：22 奈米線寬，高寬比約 2 就開始倒。遊戲 EUV 線寬 12.3 奈米配 100 奈米光阻，高寬比約 8。EUV 光阻常見厚度的數字：查無。
14. **K-067**（chip.model.js:35、chip.js:70）遊戲：「電漿裡的離子直直往下撞。／離子由上往下撞」 來源：電漿中主要的反應物是中性自由基，離子轟擊提供方向。遊戲只講離子。
15. **K-070**（chip.model.js:57、chip.js:70）遊戲：「膜的厚度是 100 奈米。深度調到 100 到 120。」 來源：過蝕刻常見 30 到 50% 以上。遊戲最多 20%。教學值沒有註明。
16. **K-043**（chip.model.js:31）遊戲：「真的機台把氣體送進密閉的爐子。氣體在晶圓表面反應，長出一層膜。」 來源：「Film is formed by chemical reaction on the surface of substrate」，講的是 CVD。同份講義另列蒸鍍、濺鍍、氧化、旋塗、電鍍。遊戲原句沒有寫「其中一種做法」。
17. **K-046**（chip.model.js:43）遊戲：「膜太薄。……不用重來，再噴一點就好。」 來源：沒有找到直接說「補鍍」的來源。；**K-047**（chip.model.js:43、chip.js:44）遊戲：「膜太厚。等一下挖不到底。／磨掉，重鋪一層」 來源：沒有找到「磨掉整層再鍍」是標準做法。CMP 重工的文章講的是磨過頭與重磨（摘要）。
18. **K-045**（chip.js:43）遊戲：「厚度，綠色的範圍是 90 到 110 奈米」 來源：90 到 110 這個範圍沒有來源。鍍膜頁沒有註明教學值（曝光頁有註明）。
19. **K-031**（chip.js:58）遊戲：「用哪一台來印？（一顆晶片選一種機台）」 來源：「Designed for mix-and-match use with EUV」（開頁）；N7+ 只有 4 層用 EUV，N5 十幾層，其餘用 DUV（摘要）。
20. **K-027**（chip.js:58）遊戲：「「線寬」約 12 奈米」 來源：「the theoretical optical resolution half-pitch lower limit for k1 is 0.25」。來源講的是半間距（線加空隙的一半）。遊戲叫線寬。線和空隙一樣寬時兩者相同。
21. **K-037**（chip.model.js:52、chip.js:58）遊戲：「線越細，電晶體開關越快。／線越細，晶片越小、越快。」 來源：「since around 2005–2007 Dennard scaling appears to have broken down」；「the resulting improvements in performance are more gradual than the speed-ups resulting from significant frequency increases」。Bohr 2007、Kogge 講義（摘要）：接線的延遲不會跟著縮小。
22. **K-097**（chip.js:95、chip.model.js:79）遊戲：「底部填膠：底下填滿膠，托住接點，熱從板子走／不靠風扇，熱也能往板子走」 來源：托住接點：「used in flip chip applications to reduce the thermal stresses on solder joints」。導熱：LORD 摘要說導熱型填膠「conduct heat from the chip to the substrate」，一般填膠沒有說。TI FCCSP 的 θJB 6.2、θJA 24.7 °C/W（摘要）；模型設 9。；**K-098**（chip.js:95）遊戲：「用哪一種外殼？塑膠封裝／底部填膠／加風扇散熱」 來源：填膠是晶片和基板之間的膠，風扇是外加的散熱件，三者可以同時用。遊戲當成三選一的外殼。
23. **K-101**（chip.model.js:78）遊戲：「沒有空氣，熱只能從底下傳走。」 來源：「In a vacuum, this heat can only dissipate through conduction and radiation」；晶片層級以傳導為主，輻射「almost negligible」。
24. **K-088**（chip.model.js:73、chip.js:92、94）遊戲：「好的留下，壞的做了記號。／這顆有記號，是壞的」 來源：「Historically, non-passing circuits were marked with a small dot of ink … today this information is stored in a file, named a wafermap」。
25. **K-024**（chip.model.js:25、72）遊戲：「茶園的溫度，和這裡差不多。（常溫 25 度量一輪就夠了）」 來源：同檔盆栽的環境溫度設 Ta: 40。茶園實際氣溫：未查。
26. **K-023**（chip.model.js:25）遊戲：「用途名叫「盆栽感測器」，場景是「山坡上的茶園」」 來源：種在茶園的茶樹不在盆子裡。名稱和場景兩邊原句並列，沒有外部來源。
27. **K-091**（chip.model.js:72）遊戲：「測試的錢，比晶片還貴。（盆栽多測兩輪時）」 來源：智慧卡例子：測試 0.15 歐元、封裝 0.08 歐元。重算：矽片約 .011、三溫測試 .06、一輪測試 .02。一輪也比矽片貴，但遊戲判過關。；**K-107**（chip.model.js:83）遊戲：「包裝的錢，比晶片還貴。（盆栽選填膠或風扇時）」 來源：過關的塑膠封裝 .02，也大於矽片約 .011。智慧卡例子：封裝 0.08 歐元。
28. **K-109**（chip.js:105、chip.model.js:86）遊戲：「每片晶圓約可做 N 顆」 來源：N＝63,000÷面積，沒有扣良率。浸潤式飛天電動車：畫面 129 顆，標準公式 115，再乘模型良率 0.48 約 62 顆好的。EUV：1,575 對 1,662；機器人 393 對 389；腦機 31,500 對 34,872。
29. **K-077**（chip.model.js:36）遊戲：「工廠裡，幾乎每一道後面都要洗。」 來源：「wafer cleaning procedures can make up 30% - 40% of the steps in the total manufacturing process」；「a cleaning step before and after nearly every other step」；教科書：最多 20%。另 evidence_guide_b §9：「37 dedicated cleaning steps」（約 400 步）。
30. **K-084**（chip.js:102）遊戲：「這裡挑出最關鍵的八道。」 來源：三星的八步是晶圓、氧化、微影、蝕刻、薄膜、接線、EDS 測試、封裝（名單是 S1 模型知識，沒有開頁），和遊戲的八道不同。「最關鍵」沒有專門搜尋。
31. **K-078**（chip.model.js:36）遊戲：「洗的水比喝的水乾淨很多。」 來源：超純水 18.2 MΩ·cm、總有機碳約 1 µg/L。直接和飲用水比幾倍的來源：查無。
32. **K-092**（chip.model.js:72）遊戲：「常溫量一輪就夠了。」 來源：低價感測器是不是只做常溫針測：沒有來源。
33. **K-105**（chip.model.js:46、81）遊戲：「邊長超過 11.7 毫米就要填膠」 來源：11.7 毫米這個門檻沒有來源。畫面不顯示數字。
34. **K-014**（chip.model.js:21–22）遊戲：「只做兩百顆；探測車很少」 來源：月球車晶片實際做幾顆：沒有來源。
35. **K-113**（chip.model.js:11）遊戲：「良率 exp(−0.15 × 面積(cm²))」 來源：遊戲用 0.15，和登記的 0.1 不同，同量級。
36. **K-114**（chip.model.js:88、chip.js:117）遊戲：「盆栽感測器很需要做微影的人。／這顆晶片，很需要做「X」的人。」 來源：畫面只給結論，沒說原因。五種用途的推薦：飛天→封裝、測試；機器人→數位設計、封裝；月球→元件、測試；腦機→類比設計、封裝；盆栽→元件、微影。盆栽成本低，用的是最舊的乾式機台。「盆栽感測器特別需要微影」沒有專門搜尋。；**K-115**（chip.model.js:31、35、36）遊戲：「鍍膜→設備；蝕刻→製程整合；清洗→材料」 來源：「Collaborate with module owners (lithography, etch, deposition, metrology, etc.)」：蝕刻、鍍膜各有製程模組工程師，整合工程師負責串流程。清洗的職缺叫 wet clean process engineer。清洗歸材料：在這些職缺裡沒有看到。

## 一、五種用途與年份

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| K-001 | chip.js:102 | 你要做的，是十年後才會用到的晶片。 | ① 茶園土壤感測：https://ideas.repec.org/a/sae/intdis/v15y2019i3p1550147719840182.html ② 四川蒙頂山茶園：https://market.netmoregroup.com/en/listings/1590531-iotea-from-mengding-mountain ③ 玉兔二號：https://isprs-annals.copernicus.org/articles/V-3-2020/595/2020/isprs-annals-V-3-2020-595-2020.pdf ④ 腦機打字：見 K-017 那條 | ① 「Wireless sensor network node and gateway node are designed and deployed in the tea plantation for collecting soil moisture in real time.」（2019 年已在茶園裝無線節點量土壤水分）② 「It's been three years, you can see the weatherbeaten SenseCAP still works」（茶園的感測器已用了三年）③ 「The Yutu-2 rover utilizes a combination of ground-based teleoperation and on-board autonomous control.」（月球車已有地面遙控加車上自主控制）。都不是「每一株一顆」，也不是全程自主。 | 開頁 |
| K-002 | chip.model.js:17 | 2036 年，樓頂停機坪；飛天電動車 | https://www.ainonline.com/aviation-news/futureflight/2026-12-01/year-evtols-2026-brought-real-routes-no-fares | 「Nobody bought an eVTOL air taxi ticket in 2026」（2026 年還沒有人買票搭過）。另有摘要說中國億航的載人機已拿到營運許可。2036 年是未來設定，無法查證。 | 開頁 |
| K-003 | chip.model.js:17 | 一瞬間穩住機身 | 沒有專門查；屬於飛控晶片的用途設定 | — | 未查 |
| K-004 | chip.model.js:18 | 停機坪的地面，曬到快六十度。 | https://science.nasa.gov/earth/earth-observatory/in-the-city-bright-is-the-new-black-77717/ ；找過 apron／tarmac surface temperature，沒有停機坪地面的直接量測 | NASA 紐約的黑色屋頂夏天量到約 77 到 82 °C（S1 換算）。停機坪地面的數字：查無。 | 查無（屋頂的數字是開頁） |
| K-005 | chip.model.js:18 | 早上在地面曬，下午飛到冷空氣裡。 | https://en.wikipedia.org/wiki/Lapse_rate | 「a temperature lapse rate of 6.50 °C/km … from sea level to 11 km」。S1 算術：升高 1 公里約降 6.5 度。空中計程車的巡航高度沒查到。 | 開頁 |
| K-006 | chip.model.js:17、chip.js:81 | 飛天電動車要測零下 40 度與高溫 125 度 | AEC-Q100（車用晶片）Grade 1；https://www.swtest.org/swtw_library/2012proc/PDF/S01_03_Cauwenberghe_SWTW2012.pdf | Grade 1 是 −40 到 125 °C（摘要）；安森美簡報：「Automotive wafer probe requirements: Temperature –55ºC up to 200ºC」（開頁）。航空用的規格沒查。 | 開頁＋摘要 |
| K-007 | chip.model.js:19–20 | 看見就馬上反應；長輩晃了一下，它穩穩扶住 | 沒有專門查；2036 年的情境設定 | — | 未查 |
| K-008 | chip.model.js:20 | 這顆的電晶體，是五種裡最多的。 | 重算 USES 的 size | 160 億個，其他是 40、20、2、0.2 億個。同檔內一致。 | S1 算術 |
| K-009 | chip.model.js:19–20 | 陪一整天不能發燙；它胸口摸起來很燙 | 重算 | EUV 加風扇：17.7 W、49 °C；EUV 配塑膠或填膠都熱失控。人碰到多少度會覺得燙，沒查。 | S1 算術 |
| K-010 | chip.model.js:22 | 月球的白天很燙，晚上冷到零下。 | https://science.nasa.gov/wp-content/uploads/2024/01/lrolitho7temperaturevariation27may2014.pdf | 白天約 120 °C；晚上「-208 degrees Fahrenheit (-130° C, 140 K)」。 | 開頁 |
| K-011 | chip.model.js:71、chip.js:81 | 它會遇到的溫度，都要先量過。（選項：零下 40 度／常溫 25 度／高溫 125 度） | 同上一條 NASA | 晚上約 −130 °C。遊戲最冷只量到零下 40 度。月球車在夜間有沒有保溫、晶片實際會遇到幾度：沒有查到。 | 開頁 |
| K-012 | chip.model.js:21 | 月球的環境溫度設 60 度（Ta: 60，畫面不顯示） | 同上一條 NASA | 白天地表約 120 °C。車內電子箱的溫度沒查。 | 開頁 |
| K-013 | chip.model.js:21–22 | 沒有空氣也要散熱；連一點風都沒有 | https://extapps.ksc.nasa.gov/Reliability/Documents/Preferred_Practices/1411.pdf | 「The heat transferred by radiation and convection is almost negligible」，真空中以傳導為主。 | 開頁 |
| K-014 | chip.model.js:21–22 | 只做兩百顆；探測車很少 | 沒有專門搜尋 | 月球車晶片實際做幾顆：沒有來源。 | 未查 |
| K-015 | chip.model.js:21 | 需求三項：沒有空氣也要散熱、只做兩百顆、白天很熱晚上很冷（沒有提輻射） | https://en.wikipedia.org/wiki/RAD750 | 「The RAD750 is a radiation-hardened single-board computer」（抗輻射處理器），同頁列出它用在繞月的 Lunar Reconnaissance Orbiter。chip.js、chip.model.js 都沒有出現「輻射」。 | 開頁 |
| K-016 | chip.model.js:21–22 | 自己看路、避開大石頭 | https://isprs-annals.copernicus.org/articles/V-3-2020/595/2020/isprs-annals-V-3-2020-595-2020.pdf ；另一篇 https://isprs-archives.copernicus.org/articles/XLIII-B3-2020/1191/2020/isprs-archives-XLIII-B3-2020-1191-2020.pdf | 「a combination of ground-based teleoperation and on-board autonomous control」；另一篇：「In its ground teleoperation mode, the lunar rover usually stopped after very short distance」。 | 開頁 |
| K-017 | chip.model.js:23–24 | 2036 年，復健病房；用念頭打出第一句話 | https://www.brown.edu/news/2021-05-12/handwriting （Nature 2021，Willett 等） | 2021 年：「used the system to “type” words on a computer at a rate of 90 characters per minute」。若「第一句話」指這位病人自己的第一句，和來源不衝突；原句沒有說清楚。 | 開頁 |
| K-018 | chip.model.js:23–24、78 | 一點都不能燙；晶片貼著大腦，只能熱一點點 | https://pmc.ncbi.nlm.nih.gov/articles/PMC10331316 ；https://par.nsf.gov/servlets/purl/10526481 ；https://www.sld.cs.columbia.edu/pubs/eichler_micro25.pdf | ①「thermal damage to the brain may occur in devices that cause a > 2°C temperature rise」②「ISO 14708-1 … active implants must not increase surrounding tissues’ temperature by more than 2◦C」③「an increase in temperature of up to 1–2 °C, approximately 39 °C, may be the upper limit」。 | 開頁 |
| K-019 | chip.model.js:23、chip.js:105 | 工作時的溫度 約 39 度（EUV 加塑膠封裝，過關） | 重算；門檻對照上一條 | 環境 37 °C，塑膠封裝 39.49 °C（升 2.49 度），填膠 37.6 °C（升 0.6 度）。兩種都判過關。模型沒有給溫度上限，只檢查功率 ≤ 0.07 W。這是晶片溫度，組織的溫度模型沒算。 | S1 算術 |
| K-020 | chip.model.js:23–24 | 要放進頭骨下面；頭骨下面，只有薄薄一層空間；晶片貼著大腦 | https://research.contrary.com/report/neuralink ；Columbia 論文同上 | 「a circular portion of the skull is replaced with the device, … nine millimeters thick. Once secured with cranial screws, it sits flush with the skull」（這一家是取代一塊頭骨）；Columbia 的設計放在硬腦膜下、貼著皮質。兩種做法都有。 | 開頁 |
| K-021 | chip.model.js:24 | 手術只有一次，壞的不能放進去。 | 沒有查「只有一次」；植入物可取出更換的案例沒有專門查 | — | 未查 |
| K-022 | chip.model.js:25–26 | 讓茶樹說「我渴了」；每一株都要放一顆 | https://engineering.uga.edu/new-technology-lets-plants-tell-farmers-when-they-are-thirsty/ （打不開，403）；另見 K-001 那條的茶園案例 | 摘要：貼在葉片上的感測器每個幾美元，量植物水分。現有茶園案例是量土壤水分，用少數節點，不是一株一顆。 | 摘要 |
| K-023 | chip.model.js:25 | 用途名叫「盆栽感測器」，場景是「山坡上的茶園」 | 同檔對照 | 種在茶園的茶樹不在盆子裡。名稱和場景兩邊原句並列，沒有外部來源。 | 同檔比對 |
| K-024 | chip.model.js:25、72 | 茶園的溫度，和這裡差不多。（常溫 25 度量一輪就夠了） | 同檔對照；茶園氣溫沒有查 | 同檔盆栽的環境溫度設 Ta: 40。茶園實際氣溫：未查。 | 同檔比對 |
| K-025 | chip.model.js:26 | 茶農一次要買一萬顆。 | 情境設定；重算 | 乾式機台一片約 12,280 顆，一片就超過一萬顆。 | S1 算術 |

## 二、三種曝光機、線寬、光罩

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| K-026 | chip.js:58 | 線寬約 62 奈米／約 43 奈米／約 12 奈米 | F-SEMI-0043、0016、0033；教學值 S1（k₁ 0.3） | 重算 0.3×193÷0.93＝62.3；0.3×193÷1.35＝42.9；0.3×13.5÷0.33＝12.3。原廠標示：乾式 65（57 要偏極光，摘要）、浸潤 40、EUV 13 奈米。 | 現成＋S1 算術 |
| K-027 | chip.js:58 | 「線寬」約 12 奈米 | F-SEMI-0043（ASML） | 「the theoretical optical resolution half-pitch lower limit for k1 is 0.25」。來源講的是半間距（線加空隙的一半）。遊戲叫線寬。線和空隙一樣寬時兩者相同。 | 現成 |
| K-028 | chip.js:58（乾式） | 乾式曝光機，線寬約 62 奈米 | https://www.asml.com/en/products/duv-lithography-systems/twinscan-xt1460k | 「volume production at 65 nm resolution」，NA 0.93。 | 開頁 |
| K-029 | chip.js:58（浸潤） | 浸潤式曝光機，線寬約 43 奈米 | https://www.asml.com/en/products/duv-lithography-systems/twinscan-nxt1980di | 「down to 40 nm (C-quad) and 38 nm (dipole)」，「full 26 x 33 mm field size」。 | 開頁 |
| K-030 | chip.js:58 | 浸潤式最細約 43 奈米（沒有提多重曝光） | 維基 7 nm process：https://en.wikipedia.org/wiki/7_nm_process | 同頁記載台積電 N7 起先用 DUV 浸潤式，目錄列出 pitch splitting、spacer patterning（分次曝光可以做出更密的線）。 | 開頁 |
| K-031 | chip.js:58 | 用哪一台來印？（一顆晶片選一種機台） | https://www.asml.com/en/products/duv-lithography-systems/twinscan-nxt2000i ；台積電 N7+、N5 的 EUV 層數 | 「Designed for mix-and-match use with EUV」（開頁）；N7+ 只有 4 層用 EUV，N5 十幾層，其餘用 DUV（摘要）。 | 開頁＋摘要 |
| K-032 | chip.js:58 | 光罩最便宜／光罩不貴／光罩最貴 | https://newsletter.semianalysis.com/p/the-dark-side-of-the-semiconductor | 「at 90nm to 45nm, mask sets cost on the order of hundreds of thousands of dollars. At 28nm it moves beyond $1M. With 7nm … beyond $10M」（舊製程十萬美元級，28 奈米破百萬，7 奈米破千萬）。順序同向；「不貴」對應約百萬美元。 | 開頁 |
| K-033 | chip.model.js:54 | 最先進的機台，光罩也最貴。 | 同上；SPIE BACUS 2017（摘要） | 同上。BACUS：假設 EUV 光罩不超過浸潤式光罩的 3 倍（單片）。模型用的倍率是 1：2：10。 | 開頁＋摘要 |
| K-034 | chip.model.js:11 | 晶圓成本倍率 1：2：8（畫面不顯示數字） | CSET, AI Chips（2020）：https://www.gwern.net/doc/ai/scaling/hardware/2020-khan.pdf | 65 奈米 $1,937、28 奈米 $2,891、5 奈米 $16,988，約 1：1.5：8.8。 | 開頁 |
| K-035 | chip.model.js:51 | 印不下。晶片比機台一次能印的還大。 | ASML 同上 | 「full 26 x 33 mm field size」；26×33＝858 mm²，和程式門檻相同。 | 開頁 |
| K-036 | chip.model.js:51、chip.js:58 | 線印得越細，晶片就越小 | F-SEMI-0043 之外：https://en.wikipedia.org/wiki/Dennard_scaling | 縮放規則中元件面積隨尺寸平方變小。模型面積 ∝ 線寬²。真實的 SRAM、類比、接點不照這個比例縮，沒有另查。 | 開頁 |
| K-037 | chip.model.js:52、chip.js:58 | 線越細，電晶體開關越快。／線越細，晶片越小、越快。 | https://en.wikipedia.org/wiki/Dennard_scaling | 「since around 2005–2007 Dennard scaling appears to have broken down」；「the resulting improvements in performance are more gradual than the speed-ups resulting from significant frequency increases」。Bohr 2007、Kogge 講義（摘要）：接線的延遲不會跟著縮小。 | 開頁＋摘要 |
| K-038 | chip.model.js:52（月球、腦機選乾式） | 線太粗，電晶體跟不上這個速度。 | https://en.wikipedia.org/wiki/RAD750 ；重算 | 「250 or 150 nm photolithography」「110 to 200 MHz」：真實太空處理器用的線比 62 奈米粗。遊戲設月球晶片要 1.5 GHz；重算 62.3 奈米的上限是 1.4998 GHz，差 0.0002 而判不過。 | 開頁＋S1 算術 |
| K-039 | chip.model.js:53 | 線越細，每次開關越省電。 | https://en.wikipedia.org/wiki/Dennard_scaling | 每次開關的電能 ∝ 電容 × 電壓²，縮小時電容變小。模型功率 ∝ 線寬，方向相同。漏電不會跟著縮，同頁：「leakage current and threshold voltage do not scale with size」。 | 開頁 |
| K-040 | chip.model.js:53 | 線太粗，用電太多，會燙到大腦。 | 重算 | 浸潤式 0.216 W，門檻 0.07 W。 | S1 算術 |
| K-041 | chip.model.js:33、chip.js:58 | 用光把光罩上的圖案，印到光阻上。（三種機台共用這句） | https://en.wikipedia.org/wiki/Extreme_ultraviolet_lithography | 「EUV photomasks work by reflecting light」「in contrast to conventional photomasks which work by blocking light」。遊戲句子沒有說穿過或反射。側面圖畫光由上往下。 | 開頁 |

## 三、鍍膜、塗光阻

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| K-042 | chip.model.js:31 | 在晶圓上鋪一層薄膜，等一下要刻成線路。 | evidence_guide_a.md §9（ASML） | 「Thin films of conducting, isolating or semiconducting materials」。 | 現成 |
| K-043 | chip.model.js:31 | 真的機台把氣體送進密閉的爐子。氣體在晶圓表面反應，長出一層膜。 | https://www.mrsec.harvard.edu/education/ap298r2004/Erli%20chenFabrication%20II%20-%20Deposition-1.pdf | 「Film is formed by chemical reaction on the surface of substrate」，講的是 CVD。同份講義另列蒸鍍、濺鍍、氧化、旋塗、電鍍。遊戲原句沒有寫「其中一種做法」。 | 開頁 |
| K-044 | chip.js:43–44、chip.model.js:43 | 按住噴，放開就停；像油漆只刷了半層 | 同上講義 | 來源沒有用「噴」描述 CVD。遊戲動作是比喻；同畫面「真的工廠怎麼做」寫的是氣體反應。 | 開頁 |
| K-045 | chip.js:43 | 厚度，綠色的範圍是 90 到 110 奈米 | 沒有專門搜尋 | 90 到 110 這個範圍沒有來源。鍍膜頁沒有註明教學值（曝光頁有註明）。 | 未查 |
| K-046 | chip.model.js:43 | 膜太薄。……不用重來，再噴一點就好。 | 找過 film thickness rework、top-up deposition | 沒有找到直接說「補鍍」的來源。 | 查無 |
| K-047 | chip.model.js:43、chip.js:44 | 膜太厚。等一下挖不到底。／磨掉，重鋪一層 | 找過 film rework strip redeposit；https://semiengineering.com/reducing-rework-in-cmp-an-enhanced-machine-learning-based-hybrid-metrology-approach | 沒有找到「磨掉整層再鍍」是標準做法。CMP 重工的文章講的是磨過頭與重磨（摘要）。 | 查無 |
| K-048 | chip.model.js:32 | 光阻碰到光會變。圖案就印在它上面。 | evidence_guide_a.md §9（ASML） | 「covered with a light-sensitive coating called ‘photoresist’」。 | 現成 |
| K-049 | chip.model.js:32 | 光阻滴在正中間，晶圓高速旋轉。 | https://cores.research.utdallas.edu/manuals/spin-coat-theory | 「depositing a small puddle of a fluid resin onto the center of a substrate and then spinning the substrate at high speed (typically around 3000 rpm)」。 | 開頁 |
| K-050 | chip.model.js:32、44 | 轉得越快，甩得越薄。（厚度 ∝ 1/√轉速，3000 轉＝100 奈米） | https://www.microchemicals.com/dokumente/application_notes/spin_coating_photoresist.pdf ；https://patents.google.com/patent/US6177133B1/en | 「decreases in a good approximation with the reciprocal square root of the spin speed」；「mean thickness is proportional to the inverse square root of the spin speed」。 | 開頁 |
| K-051 | chip.model.js:45、chip.js:51 | 轉速調到 3000 左右。（滑桿 600 到 6000） | 同 UT Dallas；重算 | 1200 轉＝158 奈米；過關約 2,400 到 3,800 轉（88 到 112 奈米）。來源典型值約 3000 轉。3000 轉對應幾奈米，看光阻黏度。 | 開頁＋S1 算術 |
| K-052 | chip.model.js:45 | 光阻太厚，光照不到底。 | US7220680、US5998100 等專利（摘要） | 景深小於光阻厚度加高低差時，底部會留殘膠或線寬跑掉。原廠或教科書沒有找到。 | 摘要 |
| K-053 | chip.model.js:45 | 光阻太薄，蝕刻時撐不住。 | US6071824、US6774043 等專利（摘要） | 光阻太薄，蝕刻時會被吃掉，保護不了下面。 | 摘要 |
| K-054 | chip.model.js:44–45、chip.js:58 | 三種機台都用約 100 奈米的光阻 | https://euvlsymposium.lbl.gov/pdf/2011/pres/Dario%20Goldfarb.pdf （摘要）；重算 | 摘要：22 奈米線寬，高寬比約 2 就開始倒。遊戲 EUV 線寬 12.3 奈米配 100 奈米光阻，高寬比約 8。EUV 光阻常見厚度的數字：查無。 | 摘要＋S1 算術 |
| K-055 | chip.js:53 | 洗掉，重塗一次 | https://www.epfl.ch/research/facilities/cmi/?p=16319 | 「Photolithography is not irreversible and wafers can be easily reworked in case of patterning issues!」 | 開頁 |

## 四、曝光對準、顯影

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| K-056 | chip.model.js:33 | 每一層都要和下面那層對準。先進的機台，只能差幾奈米。 | evidence_guide_a.md §10（ASML）；https://www.asml.com/en/products/duv-lithography-systems/twinscan-nxt2000i | 「up to 100 layers, which all need to align on top of each other with nanometer precision」；「2.5 nm cross-matching on-product overlay」。 | 現成＋開頁 |
| K-057 | chip.model.js:55、chip.js:60 | 推到差 5 以內（紫色是光罩，還差 N 奈米）；三種機台都用 5 | https://www.asml.com/en/products/duv-lithography-systems/twinscan-xt1460k ；NXT:2000i 同上 | 乾式機台：「a matched machine overlay of ≤ 5 nm」；浸潤式 2.5 奈米。EUV 線寬 12 奈米時，5 奈米約是線寬的四成（S1 算術）。 | 開頁＋S1 算術 |
| K-058 | chip.js:60–62 | 用手把光罩拖到對準 | evidence_guide_b.md §1、guide.js:12 | 真實機台先量晶圓上的記號，再由機台自動修正。遊戲是手動操作的比喻，沒有另外註明。 | 現成 |
| K-059 | chip.js:62、chip.model.js:55 | 沒對準時，不用重塗，直接再推、再「照下去」 | https://averroes.ai/blog/post-develop-inspection ；US9786569（摘要） | 「a misaligned wafer is a metrology finding… even though it triggers the same rework」（同樣要去光阻重來）；專利摘要：重工是移除光阻圖案，再塗新的一層。 | 開頁＋摘要 |
| K-060 | chip.model.js:55 | 沒對準。線會接到旁邊那一條。 | 沒有專門查 | 疊對偏太多會讓上下層接錯或斷開，屬教科書說法。 | 常識，未查 |
| K-061 | chip.model.js:34 | 倒上顯影液，照到光的地方會洗掉。 | https://www.microchemicals.com/dokumente/application_notes/development_photoresist.pdf | 「dissolve either the exposed (in the case of positive resists) or the unexposed (in the case of negative resists) resist areas」。負光阻相反。 | 開頁 |
| K-062 | chip.js:65、chip.model.js:56 | 45 到 75 秒 | https://nanophotonics.spiedigitallibrary.org/conference-proceedings-of-spie/6923/69233W/60-seconds-puddle-time--a-tradition-to-overcome-in/10.1117/12.772558.full | 標題：「60 seconds puddle time: a tradition to overcome」；內文說 25 與 60 秒沒有顯著差異。60 秒是業界習慣。 | 摘要 |
| K-063 | chip.model.js:56 | 太早停。底下還有光阻沒洗掉。……不用重來，接著洗就好。 | https://www.epfl.ch/research/facilities/cmi/?p=16319 | 「In the case of incomplete development … it is advised to perform at least one more development run」。這是大學無塵室的做法，量產線沒查到。 | 開頁 |
| K-064 | chip.model.js:56 | 洗太久。線變得很細，倒了。 | MicroChemicals 同上；https://spiedigitallibrary.org/conference-proceedings-of-spie/5376/0000/The-use-of-surfactant-in-the-rinse-to-improve-collapse/10.1117/12.533776.full | 變細：未曝光的光阻也會慢慢被溶掉（dark erosion，開頁）。倒掉：「Pattern collapse is often caused by unbalanced capillary forces that act on features during drying steps」（摘要，沖洗後乾燥時的毛細力）。直接說「顯影過久造成倒線」的來源：查無。 | 開頁＋摘要 |
| K-065 | chip.model.js:34、chip.js:66 | 這一道做壞了，還可以洗掉重來。所以工廠會在這裡先檢查。 | https://averroes.ai/blog/post-develop-inspection ；EPFL 同上 | 「A reject at PDI costs one strip and recoat. The same defect found after etch is cut into the wafer for good.」 | 開頁 |

## 五、蝕刻

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| K-066 | chip.model.js:35 | 沒有光阻蓋住的地方，往下挖。 | evidence_guide_b.md §9；guide.js:28 同義 | 「the pattern is transferred onto the sample through etching …」。guide 另外寫了「有些層不挖，改成把離子打進去」。 | 現成 |
| K-067 | chip.model.js:35、chip.js:70 | 電漿裡的離子直直往下撞。／離子由上往下撞 | Berkeley C245 講義（摘要） | 電漿中主要的反應物是中性自由基，離子轟擊提供方向。遊戲只講離子。 | 摘要 |
| K-068 | chip.model.js:57 | 藥水往旁邊也吃，線斷了。……會往四面八方跑。 | https://www.kth.se/social/upload/4f3b5a85f27654053d000017/Lecture%208%20-%20Spring%202012.pdf ；https://en.wikipedia.org/wiki/Etching_(microfabrication) | 「Isotropic etching removes material equally in all directions」；「Wet etchants are usually isotropic」。例外：單晶矽可以做出「Anisotropic wet etch」。遊戲這層是薄膜，不是單晶矽。 | 開頁 |
| K-069 | chip.js:70 | 藥水　泡進去，慢慢吃掉 | 維基 Etching 同上 | 「they are seldom used in state-of-the-art processes」。「慢慢」沒有查速率。 | 開頁 |
| K-070 | chip.model.js:57、chip.js:70 | 膜的厚度是 100 奈米。深度調到 100 到 120。 | US8877641（摘要） | 過蝕刻常見 30 到 50% 以上。遊戲最多 20%。教學值沒有註明。 | 摘要 |
| K-071 | chip.model.js:57 | 挖過頭，傷到下面的矽了。 | 同上 | 過蝕刻會吃到下層，要靠選擇比保護。遊戲只有一層膜直接在矽上。 | 摘要 |
| K-072 | chip.model.js:35 | 挖錯就回不來了，這一片只能報廢。 | https://www.epfl.ch/research/facilities/cmi/?p=16319 | 「when the substrate has been etched or a thin film deposited, it is generally too late to recover the wafer」。 | 開頁 |
| K-073 | chip.js:72 | 換一片晶圓；前面四道，幫你重跑好了 | 同上 | 流程一致：蝕刻壞了，換一片要從鍍膜開始。 | 開頁 |

## 六、清洗

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| K-074 | chip.model.js:59–64 | 用電漿燒掉光阻 → 用藥水洗掉碎屑 → 用純水沖乾淨 → 高速甩乾 | https://en.wikipedia.org/wiki/Plasma_ashing ；https://patents.google.com/patent/US6503837B2/en ；US5882489、US8058181（摘要） | 「plasma ashing is the process of removing the photoresist … from an etched wafer」；「a spin-drying process is performed on the semiconductor wafer … at the end of the method」；專利摘要：先灰化，再用藥水或水去殘留。 | 開頁＋摘要 |
| K-075 | chip.js:76 | 光阻要先去掉。用過藥水，一定要沖水。水不能留在上面。 | 同上；維基 Ultrapure water | 「it may be used to rinse the wafer after application of chemicals」。 | 開頁 |
| K-076 | chip.model.js:61 | 光阻還在，藥水碰不到下面。 | 沒有專門查 | 也有直接用藥水去光阻的做法（EPFL 同頁列出多種去光阻液）。 | 開頁 |
| K-077 | chip.model.js:36 | 工廠裡，幾乎每一道後面都要洗。 | https://www.mks.com/n/cmos-wafer-cleaning ；https://semiconductorx.com/silicon-wafer-cleaning.html ；Microchip Fabrication 5th（摘要） | 「wafer cleaning procedures can make up 30% - 40% of the steps in the total manufacturing process」；「a cleaning step before and after nearly every other step」；教科書：最多 20%。另 evidence_guide_b §9：「37 dedicated cleaning steps」（約 400 步）。 | 開頁＋摘要 |
| K-078 | chip.model.js:36 | 洗的水比喝的水乾淨很多。 | https://en.wikipedia.org/wiki/Ultrapure_water ；ASTM D5127（摘要） | 超純水 18.2 MΩ·cm、總有機碳約 1 µg/L。直接和飲用水比幾倍的來源：查無。 | 開頁＋摘要 |
| K-079 | chip.model.js:65 | 像洗頭，還沒沖就吹乾。 | 比喻 | — | 常識，未查 |

## 七、疊層、步數

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| K-080 | chip.js:103 | 剛才那幾道，就是一層。 | evidence_guide_b.md §9 | 一層由鍍膜、微影、蝕刻、植入、磨平等反覆組成；「this list does not necessarily imply a specific order」。遊戲沒有烘烤、量測、磨平；guide 的圖註有寫「省略了烘烤和磨平」，我的晶片這裡沒有。 | 現成 |
| K-081 | chip.js:103 | 真的晶片要疊上幾十層。 | evidence_guide_a.md §10（ASML） | 「Chips are made up of dozens of layers.」「up to 100 layers」。 | 現成 |
| K-082 | chip.js:103 | 先進的，光是曝光就可能超過 80 次。 | evidence_guide_b.md §10（IEEE） | 「may pass through the lithographic cycle 80 or more times during its fabrication」。 | 現成 |
| K-083 | chip.js:102 | 真的晶片要幾百道、好幾個月。這裡挑出最關鍵的八道。 | evidence_guide_a/b §10；F-SEMI-0003 | 「involves hundreds of steps」；「about 12 weeks on average but can take up to 14-20 weeks」。 | 現成 |
| K-084 | chip.js:102 | 這裡挑出最關鍵的八道。 | 三星「八大製程」系列（evidence_guide_a §11 摘要） | 三星的八步是晶圓、氧化、微影、蝕刻、薄膜、接線、EDS 測試、封裝（名單是 S1 模型知識，沒有開頁），和遊戲的八道不同。「最關鍵」沒有專門搜尋。 | 未查 |
| K-085 | chip.js:23、103 | 快轉畫面：每層線路一樣厚，疊 12 層 | 遊戲程式畫的示意圖；沒有註明示意 | 真實接線越上層越粗：沒有專門查。 | 未查 |

## 八、測試

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| K-086 | chip.model.js:37 | 探針碰到接點，亮綠燈就是好的。 | evidence_B.md B-07；維基 Wafer testing | 針測有來源；綠燈、紅燈沒有明文慣例（B-07 查不到）。 | 現成 |
| K-087 | chip.model.js:37 | 還沒切開，就先一顆一顆量。壞的不必包，省下封裝的錢。 | evidence_guide_b.md §11 | 針測在切割前。例外：「when WFT yield is so high that wafer testing is more expensive than the packaging cost of defect devices, the wafer testing step can be skipped altogether」。 | 現成 |
| K-088 | chip.model.js:73、chip.js:92、94 | 好的留下，壞的做了記號。／這顆有記號，是壞的 | https://en.wikipedia.org/wiki/Wafer_testing | 「Historically, non-passing circuits were marked with a small dot of ink … today this information is stored in a file, named a wafermap」。 | 開頁 |
| K-089 | chip.js:81 | 零下 40 度／常溫 25 度／高溫 125 度 | ON Semiconductor SWTW 2012，同 K-006；AEC-Q100（摘要） | 「Temperature –55ºC up to 200ºC」；Grade 1 是 −40 到 125 °C。 | 開頁＋摘要 |
| K-090 | chip.model.js:71 | 常溫是好的，換個溫度就壞了。 | 重算 dies | 九顆：常溫好 7、低溫好 6、高溫好 6、三溫都好 5。真實比例沒有來源。 | S1 算術 |
| K-091 | chip.model.js:72 | 測試的錢，比晶片還貴。（盆栽多測兩輪時） | arXiv 2101.10293（摘要）；重算 | 智慧卡例子：測試 0.15 歐元、封裝 0.08 歐元。重算：矽片約 .011、三溫測試 .06、一輪測試 .02。一輪也比矽片貴，但遊戲判過關。 | 摘要＋S1 算術 |
| K-092 | chip.model.js:72 | 常溫量一輪就夠了。 | 沒有專門搜尋 | 低價感測器是不是只做常溫針測：沒有來源。 | 未查 |
| K-093 | chip.js:81–98 | 封裝後直接裝上去（沒有成品測試） | evidence_guide_b.md §11；guide.js:32 | 「The packaging stage is followed by testing of the integrated circuit」；guide 寫「裝進外殼，再測一次」。 | 現成 |

## 九、切割、封裝、散熱

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| K-094 | chip.model.js:38、chip.js:93 | 切開，挑一顆好的，包起來裝上去。／沿著四條線，切開晶圓 | evidence_guide_a.md §11（ASML） | 「it is sliced and diced with a diamond saw into individual chips」。 | 現成 |
| K-095 | chip.model.js:38 | 晶片太脆，要有外殼保護。外殼還要把電接出來、把熱送出去。 | evidence_guide_b.md §11 | 「a die is encapsulated in a case that prevents physical damage and corrosion」。接電、散熱兩項是封裝的通用功能。 | 現成 |
| K-096 | chip.js:95 | 塑膠封裝：最輕、最便宜，熱散得慢（模型 40 °C/W） | https://onlinedocs.microchip.com/oxy/GUID-5A56DB3A-31E1-4F46-984F-39186535C84E-en-US-7/GUID-D8C3A2AD-7D9E-4A4D-A6FF-F6643B587CEB.html | θJA：20 腳 SOIC 44、14 腳 SOIC 58、20 腳 VQFN 79.7 °C/W。 | 開頁 |
| K-097 | chip.js:95、chip.model.js:79 | 底部填膠：底下填滿膠，托住接點，熱從板子走／不靠風扇，熱也能往板子走 | https://ansys.com/blog/enhancing-solder-joint-reliability-with-underfill ；Parker LORD 白皮書（摘要，頁面 403）；TI SPRA953 | 托住接點：「used in flip chip applications to reduce the thermal stresses on solder joints」。導熱：LORD 摘要說導熱型填膠「conduct heat from the chip to the substrate」，一般填膠沒有說。TI FCCSP 的 θJB 6.2、θJA 24.7 °C/W（摘要）；模型設 9。 | 開頁＋摘要 |
| K-098 | chip.js:95 | 用哪一種外殼？塑膠封裝／底部填膠／加風扇散熱 | 同上 | 填膠是晶片和基板之間的膠，風扇是外加的散熱件，三者可以同時用。遊戲當成三選一的外殼。 | 開頁 |
| K-099 | chip.js:95 | 加風扇散熱：吹風帶走熱，比較重，也比較貴（模型 0.8 °C/W） | https://noctua.at/en/nf-a4x10-flx/specification （開頁 429，摘要） | 40 mm 風扇約 10 到 15 公克。0.8 °C/W 對應的散熱器大小沒查。 | 摘要 |
| K-100 | chip.model.js:79 | 裝了風扇，機身太重，飛不起來。 | https://evtol.news/joby-aviation-s4-production-prototype ；風扇同上 | 「maximum takeoff weight of 5,300 lb (2,404 kg)」；風扇約 10 到 15 公克（摘要）。 | 開頁＋摘要 |
| K-101 | chip.model.js:78 | 沒有空氣，熱只能從底下傳走。 | https://technology.nasa.gov/patent/MFS-TOPS-134 ；NASA PT-TE-1411 同 K-013 | 「In a vacuum, this heat can only dissipate through conduction and radiation」；晶片層級以傳導為主，輻射「almost negligible」。 | 開頁 |
| K-102 | chip.model.js:78 | 風扇在轉，熱卻一點都沒走。 | 同上 | 真空沒有對流。模型裡真空加風扇的熱阻設 9，和填膠一樣，熱仍會走（重算）。 | 開頁＋S1 算術 |
| K-103 | chip.model.js:80 | 風扇太高，放不進頭骨下面。 | https://research.contrary.com/report/neuralink | 現有裝置整個約 9 毫米厚。 | 開頁 |
| K-104 | chip.model.js:81 | 一冷一熱，角落的接點裂了。大晶片和板子，脹得不一樣多。 | https://www.circuitnet.com/programs/55102.html ；教學值 S3 | 「determining the maximum DNP at critical corner joint locations」（離中心最遠的角落最關鍵）；基板熱膨脹 15 ppm/K（S3），矽約 2.6（模型知識）。 | 開頁＋現成 |
| K-105 | chip.model.js:46、81 | 邊長超過 11.7 毫米就要填膠 | 沒有專門搜尋 | 11.7 毫米這個門檻沒有來源。畫面不顯示數字。 | 未查 |
| K-106 | chip.model.js:82 | 裝上去越來越燙，自己關掉了。 | F-SEMI-0048 | 「higher temperature increases the leakage power exponentially, and leads to a positive feedback」；卡片備註：多數情況會停在一個溫度，實際產品通常先降速或關機保護。 | 現成 |
| K-107 | chip.model.js:83 | 包裝的錢，比晶片還貴。（盆栽選填膠或風扇時） | 重算；arXiv 2101.10293（摘要） | 過關的塑膠封裝 .02，也大於矽片約 .011。智慧卡例子：封裝 0.08 歐元。 | S1 算術＋摘要 |
| K-108 | chip.model.js:83 | 這顆不燙也不大，不必包得很講究。 | 重算 | 2.3 毫米見方、0.0105 W、40 °C。 | S1 算術 |

## 十、做好以後、方向卡

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| K-109 | chip.js:105、chip.model.js:86 | 每片晶圓約可做 N 顆 | 重算；標準公式 πr²/S − πd/√(2S) | N＝63,000÷面積，沒有扣良率。浸潤式飛天電動車：畫面 129 顆，標準公式 115，再乘模型良率 0.48 約 62 顆好的。EUV：1,575 對 1,662；機器人 393 對 389；腦機 31,500 對 34,872。 | S1 算術 |
| K-110 | chip.js:105 | 工作時的溫度　約 T 度；數字是教學值，由簡化的算式算出。 | 重算 | 飛天 71 到 111、機器人 49、月球 80、腦機 38 到 39、盆栽 40。畫面有註明教學值。 | S1 算術 |
| K-111 | chip.model.js:9 | 漏電隨溫度上升（算式） | 教學值 S12（每 10 到 47 度變兩倍） | 重算：40、60、80 °C 附近分別是 21、24、27 度變兩倍。 | 現成＋S1 算術 |
| K-112 | chip.model.js:8 | 每平方毫米 1 億個電晶體（EUV） | S1 模型知識：A17 Pro 190 億個、約 104 mm² | 約 1.8 億個／mm²，同一個量級。沒有附來源。 | S1 算術 |
| K-113 | chip.model.js:11 | 良率 exp(−0.15 × 面積(cm²)) | 教學值 S5（0.1 個/cm²） | 遊戲用 0.15，和登記的 0.1 不同，同量級。 | 現成 |
| K-114 | chip.model.js:88、chip.js:117 | 盆栽感測器很需要做微影的人。／這顆晶片，很需要做「X」的人。 | 同檔對照 | 畫面只給結論，沒說原因。五種用途的推薦：飛天→封裝、測試；機器人→數位設計、封裝；月球→元件、測試；腦機→類比設計、封裝；盆栽→元件、微影。盆栽成本低，用的是最舊的乾式機台。「盆栽感測器特別需要微影」沒有專門搜尋。 | 未查 |
| K-115 | chip.model.js:31、35、36 | 鍍膜→設備；蝕刻→製程整合；清洗→材料 | evidence_guide_b.md §16；半導體職缺（摘要） | 「Collaborate with module owners (lithography, etch, deposition, metrology, etc.)」：蝕刻、鍍膜各有製程模組工程師，整合工程師負責串流程。清洗的職缺叫 wet clean process engineer。清洗歸材料：在這些職缺裡沒有看到。 | 現成＋摘要 |
| K-116 | chip.js:117 | 十年後，也許有你。 | 願景句 | — | 不查 |

## 十一、hub.js

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| K-117 | hub.js:22 | 八道，約 5 分鐘；選一個十年後的用途 | 產品說明；「十年後」同 K-001 | — | 不查 |
| K-118 | hub.js:27–28 | 機台長什麼樣、怎麼搭、晶片怎麼做。／二十秒，看它怎麼印出來 | story.js:40–43（ABOUT）；ffprobe | film_c 是 8 秒，後面接兩張圖。影片內容不在本檔。 | S1 算術 |
| K-119 | hub.js:11 | 3 號機印糊了三天，明天要被拆。 | 劇情 | — | 不查 |

## 十二、guide.js（以前審過，核對有沒有改完）

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| K-120 | guide.js 全檔 | （89 行） | diff ../fab_v4/guide.js guide.js | 沒有任何差異。V6 沒有新增句子。 | S1 算術 |
| K-121 | guide.js:6–7 | 波長 193 奈米，眼睛看不到。它放在機台外面，光走密封的管子進來。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-122 | guide.js:8–9 | 線路的模板。光穿過它，就帶著圖案。／把圖案縮成四分之一。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-123 | guide.js:10 | 鏡頭和晶圓中間，夾著一層很純的水。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-124 | guide.js:11 | 新款同類機台一小時印近三百片，一次一層。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-125 | guide.js:12 | 量高低，也量記號，和上一層對得很準。只有放過髒台子的晶圓，才會糊在同一處。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-126 | guide.js:13 | 塗光阻、烘烤、顯影，在隔壁這台做。曝光完，再送回來顯影。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-127 | guide.js:14–16 | 公開資料多半在講更新型的 EUV 機台。／連有人走過高架地板，都會帶來振動。／先在原廠的無塵室測過，合格才出貨。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-128 | guide.js:17 | 有一台更新的 EUV 機台，裝了 250 多箱。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-129 | guide.js:18–20 | 原廠工程師和廠裡的工程師一起做。／分階段接上，每一段都要簽核。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-130 | guide.js:21 | 新型 EUV 機台，光安裝就要好幾個月。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-131 | guide.js:22 | 示意圖，省略了烘烤和磨平。每層步驟不全一樣。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-132 | guide.js:23–28 | 石英煉成純矽，拉成矽棒，再切片、磨亮。／有些層不挖，改成把離子打進去。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-133 | guide.js:29 | 先進的晶片，曝光可能要 80 次以上。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-134 | guide.js:30 | 接線也要疊很多層，做法和上面那圈很像。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-135 | guide.js:31–32 | 還在晶圓上，就一顆一顆量，記下好壞。／從空白晶圓算起，約兩到四個月，有的更久。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-136 | guide.js:34 | 有一家廠，光是跟著前輩就要六週。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-137 | guide.js:35 | 偏得太多，系統會警告，先把貨擋下來。小偏差不好抓，有時拖好幾週才發現。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-138 | guide.js:36 | 理想上先找根本原因，必要時請原廠幫忙。機台一停，常常先忙著救急。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-139 | guide.js:37 | 別台能先接一些，可是停機很花錢。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-140 | guide.js:38 | 打開來用手清，真的大約要四小時。有些新機台會自己清，不用打開。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-141 | guide.js:39 | 設備工程師，顧機台。製程工程師，顧製程和良率。整合工程師，把整條流程串起來。 | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |
| K-142 | guide.js:48–75 | 三張圖（機台剖面、搭建、製程圈） | evidence_guide_a.md、evidence_guide_b.md；audit_guide_a.md、audit_guide_b.md | 已逐條對過審計檔：當時要改的都已改成現在這句（圖的部分：雙向箭頭、站名「接線，也繞圈」、封裝小圓點都在）。 | 現成 |

## 十三、labs.js

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| K-143 | labs.js:28–38 | 線距越小，兩旁的光越斜；光跑出鏡頭，圖案不見了。（截止線距 86 奈米） | 教學值 S1、S10、S11；F-SEMI-0043 | 86＝2×43（k₁ 0.3）。圖畫光垂直照下來；垂直照時的極限是 193÷1.35＝143 奈米（S1 算術）。小字：「示意圖。實際機台會讓光斜著打，多收一點光。」檔案和 V4 相同。 | 現成＋S1 算術 |
| K-144 | labs.js:37 | 光擠在鏡頭邊緣，差一點就出去了。 | 同上 | 線距 86 到 92 奈米時顯示。 | S1 算術 |
| K-145 | labs.js:44 | 左邊 100 粒，髒的 1 粒；右邊 1,000 粒，髒的 2 粒；湊成一樣多：10 粒對 2 粒 | 重算 | 1% 對 0.2%。湊成 1,000 粒時是 10 對 2，一致。 | S1 算術 |
| K-146 | labs.js:50–51；items.js（a_tune） | 最細能印 N 奈米；要印 45 | 重算；教學值 S10 | 248÷0.8→93；248÷1.35→55；193÷0.8→72；193÷1.35→43（k₁ 0.3）。248 配 1.35 是教學組合。調完後的小字在 app.js:114。 | 現成＋S1 算術 |
| K-147 | labs.js 全檔 | （62 行） | diff ../fab_v4/labs.js labs.js | 沒有任何差異。 | S1 算術 |

## 十四、tester.js

| 編號 | 位置 | 遊戲原句 | 來源與網址 | 來源原句 | 層級 |
|---|---|---|---|---|---|
| K-148 | tester.js 全檔 | （113 行，只給團隊測試用） | 從頭讀完 | 沒有事實說法。第 98 行列出 items.js 的 FACTS，那份不在這次負責的檔案裡。 | 不查 |

## 算式重算表（node 實跑 chip.model.js）

| 用途 | 乾式 62.3 奈米 | 浸潤 42.9 奈米 | EUV 12.3 奈米 |
|---|---|---|---|
| 飛天電動車 | 1,026 mm²，印不下 | 487 mm²、4.35 W、填膠 99 °C、良率 .48、129 顆，過 | 40 mm²、1.25 W、塑膠 111 °C／填膠 71 °C、1,575 顆，過 |
| AI 機器人 | 4,105 mm²，印不下 | 1,946 mm²，印不下 | 160 mm²、17.7 W、風扇 49 °C、良率 .79、393 顆，過 |
| 月球探測車 | 速度上限 1.4998，要 1.5，不過 | 243 mm²、2.17 W、填膠 80 °C、258 顆、成本 3.8，過 | 成本 10.7，太貴 |
| 腦機介面 | 速度上限 1.4998，要 1.5，不過 | 0.216 W，太耗電 | 2 mm²、0.062 W、塑膠 39.5 °C／填膠 37.6 °C、31,500 顆，過 |
| 盆栽感測器 | 5.1 mm²、0.0105 W、40 °C、12,280 顆、成本 .056，過 | 成本 .060，過 | 成本 .107，太貴 |

趨勢：線越細，面積、功率變小，單片成本變高，和來源同向。速度 ∝ 線寬^−0.25，62 到 12 奈米只快 1.5 倍。

## 打不開、只看到摘要的

- 打不開：UGA 植物感測（403）、IBM 光阻乾燥（403）、Parker LORD 填膠白皮書（403）、Noctua 風扇規格（429）、US8129841 與 US5882489 的 Google 專利頁（503）、MIT 6.152J lecture16（404）、fuse.wikichip、TU Delft 論文。
- 只有摘要、還需要第二來源的重點：顯影 60 秒、倒線的毛細力、過蝕刻比例、EUV 光阻高寬比、中性自由基、台積電 EUV 層數、封裝與測試成本、風扇重量。

## 來源互相不一致

- 清洗占比：MKS 說 30% 到 40% 的步驟；教科書摘要說最多 20%；semiconductorx 說幾乎每一步前後都洗，先進邏輯超過 200 次。
- 腦部升溫上限：多數寫 2 °C；也有寫 1 到 2 °C、約 39 °C；ISO 14708-3 的引用寫不超過 39 °C。
- 腦機的位置：取代一塊頭骨並和頭骨齊平，或放在硬腦膜下貼著皮質。

## 沒有查的

- 標「未查」的條目：這次沒有專門搜尋，不代表沒有來源。
- 茶園的實際氣溫、飛控與養護機器人的情境細節。
- 圖片和影片（`film/`、`img/`）不在這次的範圍。`tester.js` 顯示的 FACTS 在 `items.js`，也不在範圍。
