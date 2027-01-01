# S1 證據包：鋪上薄膜、挖溝和摻雜、接線和磨平，與六種設備（2027-01-01）

只寫找到什麼，不判對錯，不給建議用哪一句。已有的證據不重查，只寫指向哪裡。

**證據層級**

- 開頁：抓到原頁、PDF 或原始資料檔，在原文裡找到那一句。
- 工具轉述：網頁讀取工具讀了那一頁，把句子抄回來；直接抓原頁被擋（429），沒有在原文裡核對過。用之前請再對一次。
- 摘要：只看到搜尋結果整理的摘錄，原頁沒打開或打不開。不能當原句引用。
- 既有：前面的證據檔查過，這次沒有重開。
- 重算：S1 自己算的。

層級後面的「2 源」「3 源」是彼此獨立的來源數（不同機構；同一家公司的好幾頁只算 1 源）。「1 源」就是還缺第二個。

**常用來源代號**（網址在文末「來源清單」）：三星 2、5、6＝三星「八大製程」系列第幾篇；海力士 2、4、5、6＝SK 海力士「前段製程」系列第幾篇；CSET＝喬治城大學安全與新興技術中心的供應鏈資料檔。

**來源之間對不起來的地方（先看）**

| 項目 | 兩邊的原句 |
|---|---|
| 一顆晶片的線總長 | IEEE Spectrum（2018）：「tens of kilometers of copper wiring」；應用材料（2024）：「more than 60 miles」（重算約 97 公里）；應用材料另一頁講 AI GPU 是「數千英里」（摘要）；較早的美國專利講六層以上的晶片約「一英里」（摘要）。年代和晶片大小不同，都不是量出來的報告（FB-46） |
| 金屬層數 | 「15 or so layers」（IEEE 2018）；「18 metal layers」（應用材料的人受訪 2024）；英特爾 18A 正面 M0–M14、背面 BM0–BM5，重算是 15＋6 層；「ten or more layers」（科林研發的人 2017）（FB-45） |
| 濕蝕刻快還是慢 | 海力士 4：濕蝕刻「has the advantages of being fast and having a high selectivity」；CSET：濕蝕刻「is slower」，乾蝕刻「they are fast」（FB-24） |
| 離子佈植的能量 | Axcelis（2003）：「from less than 1 keV to more than 3,000 keV」；PAC2013：「ranging from 100 eV to ~10 MeV」；瑞典皇家理工：「200 eV up to several MeV」；海力士韓文專欄：約 300 keV，實際可到「100 ~ 10,000keV」，下限比別家高很多（FB-36） |
| 退火溫度 | Axcelis：最佳「900 to 1,100° C」，早期用「500 to 700° C」；海力士韓文專欄：500 度起越高修得越多，接近 1,000 度大多復原（FB-29） |
| ALD 算哪一類 | CSET 與杜林理工：ALD 是 CVD 的一種；海力士 5：先分 CVD、PVD 兩類，再說 ALD「a unique process」（FB-16） |
| 熱氧化是「鋪上去」還是「長出來」 | 三星 2：「a thin layer composed of various materials is deposited」，同段又說氧擴散進晶圓表面；海力士韓文：氧化會消耗矽的表面，沉積才是在上面另外做一層（FB-01） |
| 應用材料在 CMP 的份額 | CSET 2025 年資料檔 48.8%；CSET 文章（2024 年資料）寫美國整體 60%。年份和口徑不同（FB-55） |
| 研磨液的作用 | TechNews：磨料「輕輕刮除凸起」；海力士：研磨液用來「prevent any scratches on the surface」（FB-51） |
| 研磨顆粒的中文名 | TechNews 寫「氧化銪（Ceria-based slurry）」，中文和英文對不上（英文 ceria 是鈰的氧化物）（FB-52） |
| 光阻轉速 | 中山大學講義：約 3,000 到 5,000 轉；德州大學達拉斯分校：1,500 到 6,000 轉，典型約 3,000（FB-58） |

## 一、站四：鋪上薄膜

### 三種做法，加上原子層沉積

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FB-01 | 熱氧化：把晶圓加熱，通氧氣或水氣，表面的矽自己變成二氧化矽。膜是長出來的，會吃掉一點矽 | 三星 2：「The technique forces oxygen, or vapor, to diffuse into the wafer surface at high temperatures between 800 and 1200°C so that a thin, smooth layer of silicon dioxide can be created.」劍橋大學講義：「reacting with silicon from the」「underlying substrate forming amorphous silicon dioxide」。海力士擴散部門（韓文）：「산화 공정이 고온으로 공정을 진행하면서 실리콘 표면을 소모시키며 산화막을 형성하는 공정」（高溫下消耗矽的表面，形成氧化膜） | 三星 2；劍橋；海力士擴散 | 2027-01-01 | 開頁，3 源 |
| FB-02 | 像鐵生鏽；玻璃的主成分就是二氧化矽 | 三星 2：「just as iron (Fe) rusts when it becomes oxidized in the air」。海力士 2：「it becomes silicon dioxide (SiO₂), otherwise known as glass」「it’s similar to rusting the surface of silicon using high-temperature water」 | 三星 2；海力士 2 | 2027-01-01 | 開頁，2 源 |
| FB-03 | 乾式只用氧氣，慢但膜好；濕式加水氣，快但膜較差 | 三星 2：「Although oxides created by the dry method have excellent electronic properties, they grow much slower when compared to the wet method.」「five or ten times thicker」（同樣時間和溫度）。海力士 2：「the oxide film in the semiconductor gate」「is made by dry oxidation」 | 三星 2；海力士 2 | 2027-01-01 | 開頁，2 源 |
| FB-04 | 化學氣相沉積（CVD）：送進氣體，給能量，氣體反應後在晶圓上變成膜 | 海力士 5：「CVD is a method that deposits materials onto the wafer’s surface using a chemical reaction.」三星 6：「CVD can be used on conductors and nonconductors, as well as semiconductors.」另有哈佛講義（既有 K-043） | 海力士 5；三星 6 | 2027-01-01 | 開頁，3 源（含既有） |
| FB-05 | 濺鍍（PVD 的一種）：用氬離子去撞一塊金屬靶，撞下來的原子落在晶圓上 | 海力士薄膜部門：「When the cations collide with the metal plate, small amounts of metallic elements are spalled. Sputtering is a method of depositing these metallic elements onto the wafer.」哈佛講義：「atoms locked out from the target transport to the」「substrate (momentum transfer, not evaporation!)」（locked 照原文）。CSET：「The primary PVD method is called "sputtering."」 | 海力士薄膜；哈佛；CSET 說明檔 | 2027-01-01 | 開頁，3 源 |
| FB-06 | 原子層沉積（ALD）：兩種氣體輪流進來，中間吹乾淨。一輪只長一層，重複幾輪就有幾層 | ASM：「Layers are formed during reaction cycles by alternately pulsing precursors and reactants and purging with inert gas in between each pulse.」海力士 5：「it also allows only one atomic layer to be produced per ALD cycle」。杜林理工：「the thickness of the film can be precisely controlled by varying the number of cycles」 | ASM；海力士 5；杜林理工 | 2027-01-01 | 開頁，3 源 |
| FB-07 | ALD 最均勻，但是慢 | 海力士 5：「given that the method operates at the atomic-layer level, the downside is that the process is slow」。ASM 說它「even over varied surface topographies」厚度都準，沒有提慢 | 海力士 5；ASM | 2027-01-01 | 開頁，均勻 2 源、慢 1 源 |
| FB-08 | 各自多用在哪裡：濺鍍多鋪金屬，CVD 多鋪絕緣層 | 三星 6：「Physical vapor deposition (PVD) is mainly used for depositing thin metal films and does not involve chemical reactions.」海力士薄膜：CVD「is mainly used for the deposition of dielectric layers」。CSET：CVD「is used to deposit most dielectrics (a type of insulator), silicon, and some metals」 | 三星 6；海力士薄膜；CSET 說明檔 | 2027-01-01 | 開頁，3 源 |

### 順序和厚度

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FB-09 | 先洗，再鋪 | 喬治亞理工：「An RCA Clean of wafers should be performed immediately prior to any oxidation process.」海力士清洗與 CMP：清洗「removes pollutants on the wafer surface before and after different steps in the processing」。清洗步數多，既有 K-077 | 喬治亞理工氧化；海力士清洗與 CMP | 2027-01-01 | 開頁，2 源 |
| FB-10 | 鋪完量厚度，用光量 | 喬治亞理工：「Once the wafers have been cooled, the thickness of the oxide layer can be measured using an ellipsometer or a spectrometer.」J.A. Woollam（量測儀器原廠）：「ellipsometry is primarily used to determine film thickness and optical constants」 | 喬治亞理工氧化；Woollam | 2027-01-01 | 開頁，2 源 |
| FB-11 | 「清洗→鋪→量厚度」整條順序 | 同一頁寫完三步的只有喬治亞理工（教學實驗室）。量產廠的整條順序查不到 | 喬治亞理工氧化 | 2027-01-01 | 開頁，1 源 |
| FB-12 | 薄膜是指 1 微米（1,000 奈米）以下 | 三星 6：「The dictionary defines a film thinner than 1 micrometer (μm, one millionth of a meter) as “thin film.”」海力士薄膜：「a very thin film of 1 µm(micrometer) or less」 | 三星 6；海力士薄膜 | 2027-01-01 | 開頁，2 源 |
| FB-13 | 最薄的膜（閘極氧化層）只有幾奈米，甚至約 1 奈米 | 基爾大學教材：「The gate oxide is only around 10 nm thick」，後來到「1.2 nm」就停，改用較厚的二氧化鉿。海力士韓文專欄：氧化層約「1~2nm」。瑞典皇家理工第 5 講圖標「0.8 nm Gate Oxide」。教學實驗室厚很多：喬治亞理工「approximately 40 nm」 | 基爾；海力士植入專欄；皇家理工 5；喬治亞理工氧化 | 2027-01-01 | 開頁，3 源以上 |
| FB-14 | 厚的膜（隔開元件的場氧化層）有幾百奈米 | 基爾大學：「is in the order of 500 nm」。喬治亞理工蝕刻頁：「a 300- to 500nm thick field oxide layer」 | 基爾；喬治亞理工蝕刻 | 2027-01-01 | 開頁，2 源 |
| FB-15 | 銅線外面的襯層和阻擋層，每層約 1.5 到 2 奈米 | 科林研發技術總監：「This requires a minimum thickness of about 1.5 nm to 2 nm for each layer, which leads to a combined thickness of 3-4 nm on both sides of the trench structures.」（2017-12-18） | Semiengineering | 2027-01-01 | 開頁，1 源 |

### 設備「薄膜沉積機」

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FB-16 | 分三大類：CVD、PVD、ALD。ALD 常被算成 CVD 的一種 | CSET：「Atomic layer deposition (ALD) tools are particularly advanced chemical vapor deposition tools」。杜林理工：「Atomic Layer Deposition (ALD) is a modified CVD process」。海力士 5：「deposition methods can also be divided into chemical and physical types」，ALD 另外說是「a unique process」 | CSET 說明檔；杜林理工；海力士 5 | 2027-01-01 | 開頁，3 源 |
| FB-17 | 熱氧化不是用沉積機，是用爐管，一次放幾十片 | 海力士 2：「As dozens of wafers are simultaneously injected into the oxidation equipment」。東京威力科創產品表另列：「Batch thermal processing and deposition system for 300mm wafers.」（沒有寫幾片）。海力士擴散部門：氧化歸爐管組，薄膜另有部門 | 海力士 2；東京威力科創產品表；海力士擴散 | 2027-01-01 | 開頁，爐管 2 源、幾十片 1 源 |
| FB-18 | 做沉積機的公司：應用材料、科林研發、ASM、東京威力科創 | CSET 2025 年份額（全部沉積機）：應用材料 41.2%、科林研發 16.9%、ASM International 10.9%、東京威力科創 9.7%。《先探》轉載於經濟日報：應用材料的核心技術有「薄膜沉積（PVD/CVD）」，科林研發也有「薄膜沉積（CVD/」 | CSET 份額檔；經濟日報 | 2027-01-01 | 開頁，2 源 |
| FB-19 | 分類看：濺鍍類由應用材料領先，ALD 由荷蘭的 ASM 領先 | CSET 2025：PVD 應用材料 82.4%；ALD 是 ASM International 54.5%、東京威力科創 15.5%、科林研發 10.5%；CVD 應用材料 47.0%、科林研發 28.5%。ASM 自述：「ASM is the leading supplier of Atomic Layer Deposition, or ALD, equipment」。ASM 和做曝光機的 ASML 是兩家公司 | CSET 份額檔；ASM | 2027-01-01 | 開頁，ALD 2 源、PVD 和 CVD 1 源 |

### 誰在上班

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FB-20 | 薄膜製程工程師：讓膜鋪得穩、鋪得勻，看資料找出問題 | 海力士薄膜：「The Process Part optimizes the process to ensure a stable deposition of thinfilm on the wafer.」工程師自述：「When there is a defect, I analyze the response data and defect data to determine the cause」 | 海力士薄膜 | 2027-01-01 | 開頁，1 源；通用分工另見 L-36 |
| FB-21 | 薄膜設備工程師：排保養、裝新機台、機台出狀況時找原因 | 海力士薄膜：「I establish PM plans for the stable operation of mass production equipment, and I also set up new equipment or transfer surplus equipment.」「we cannot check the inside of the chamber. Therefore, we have to come up with different hypotheses」 | 海力士薄膜 | 2027-01-01 | 開頁，1 源；通用分工另見 L-36 |
| FB-22 | 台灣廠的製程工程師收哪些科系 | 台灣美光記憶體徵才（中興大學轉貼，年份沒寫，內容在併購瑞晶前後）：製程工程師「大學以上，電機、電子、材料、化工、物理、環工相關系所畢業」，「無經驗亦可」，「可配合四班二輪工作者佳」；設備工程師「大學，電機、電子、機械、自控相關科系畢業」 | 中興大學轉貼 | 2027-01-01 | 開頁，1 源（舊公告） |

## 二、站六：挖溝和摻雜

### 蝕刻和去光阻

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FB-23 | 乾蝕刻：氣體變成電漿。帶電的離子直直往下打，活性氣體（自由基）和材料反應，兩個一起挖 | 海力士 4：「the etching gas separates into electrons, positive ions, and radicals」「positive ions can perform physical etching if they accelerate toward the direction of the wafer’s surface with an electric field」「When the radicals that are highly reactive come into contact later on, the front part of the surface is etched even quicker.」瑞典皇家理工第 8 講：「ion-enhanced etching (anisotropic, selective)」「provides」「more than the sum of its components」。遊戲原句只講離子，見 K-067 | 海力士 4；皇家理工 8 | 2027-01-01 | 開頁，2 源 |
| FB-24 | 形狀差別：濕蝕刻往四面八方吃，會挖到光阻底下；乾蝕刻主要往下，溝壁比較直 | 海力士 4：「The liquid moves freely and reacts with the substances when the wafer is dipped in it.」「strongly isotropic」。皇家理工 8：「Isotropic etching removes material equally in all directions」「Wet etching is mostly isotropic.」CSET：乾蝕刻「can etch differently depending on the direction of etch ("anisotropic etching")」；濕蝕刻「it is slower and typically cannot etch differently depending on the direction of etch」 | 海力士 4；皇家理工 8；CSET 說明檔 | 2027-01-01 | 開頁，3 源 |
| FB-25 | 例外：有些藥水挖單晶矽會有方向；純化學的乾蝕刻也會往四面吃 | 皇家理工 8（用 KOH 挖矽）：「Anisotropic wet etching results from surface orientation」。海力士 4：「dry etching that’s performed chemically will be isotropic and physical etching will be anisotropic」。另見 K-068 | 皇家理工 8；海力士 4 | 2027-01-01 | 開頁，各 1 源（濕蝕刻例外加 K-068 為 2 源） |
| FB-26 | 常用氟、氯、溴的氣體；矽碰到氟會變成氣體跑掉 | 海力士 4：「Compounds of the halogen family that have high reactivity rates–including fluorine, chlorine, and bromine–are commonly used.」「it has the tendency to form silicon fluoride, which can be removed quickly as it vaporizes well」。皇家理工 8 舉例的自由基：「(e.g. F, CF3)」 | 海力士 4；皇家理工 8 | 2027-01-01 | 開頁，氟 2 源、氯溴 1 源 |
| FB-27 | 挖完把光阻去掉：常用氧的電漿，像燒掉一樣 | 維基電漿灰化：「plasma ashing is the process of removing the photoresist (light sensitive coating) from an etched wafer」「Oxygen or fluorine are the most common reactive species.」CSET：「The photoresist is then removed and the etched material cleaned off of the layer.」另見 K-074 | 維基 Plasma ashing；CSET 說明檔 | 2027-01-01 | 開頁，2 源 |
| FB-28 | 蝕刻挖錯不能倒回去 | 海力士蝕刻部門：「once something in the etching process goes wrong—it cannot be reversed」。另一源是 EPFL（既有 K-072） | 海力士蝕刻 | 2027-01-01 | 開頁，2 源（含既有） |

### 離子佈植和退火

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FB-29 | 打完要加熱（退火），溫度約 900 到 1,100 度 | Axcelis（2003）：「found that the optimum annealing temperature ranged from 900 to 1,100° C」。海力士植入專欄（韓文）：最高加熱到接近攝氏 1,000 度。退火不足的既有資料見 QC-14、QC-16、U5-06 | Axcelis；海力士植入專欄 | 2027-01-01 | 開頁，2 源 |
| FB-30 | 退火做兩件事：把撞亂的矽晶格修好；讓磷、硼坐進矽的位置，才會起作用 | MKS：「post-implant annealing is necessary to "activate" the dopant by substituting the dopant atom into crystal lattice sites」「The anneal will also act to repair any damage done to the silicon crystal matrix」。皇家理工第 6 講：「Repairing lattice damage and dopant activation」 | MKS；皇家理工 6 | 2027-01-01 | 開頁，2 源 |
| FB-31 | 離子佈植：把磷、硼、砷這些原子變成離子，打進矽裡，改變它的導電 | 三星 6：「These ions are referred to as “impurities” and include boron (B), phosphorus (P) and arsenic (As).」「to a desired depth」。日新電機：「impurity ions (phosphorus, boron, etc.) are impinged on wafers」 | 三星 6；日新電機 | 2027-01-01 | 開頁，2 源 |
| FB-32 | 磷和硼是兩種相反的摻雜 | 海力士 2：「The process of implanting group 3 or group 5 ions to convert pure silicon wafers into semiconductors」。這句沒有說哪個是 n 型、哪個是 p 型；「磷是 n 型、硼是 p 型」沒有另外開頁找原句 | 海力士 2 | 2027-01-01 | 開頁，1 源 |
| FB-33 | 順序：佈植→去光阻→退火 | 美國專利 US10078266B2（Mattson Technology）：「It can be desirable to cleanly remove the photoresist after ion implantation before the substrate goes to thermal annealing for dopant activation」。皇家理工 6 可以旁證：光阻遮罩只能用到約 120 度，「hardened resist mask can be used up to」（退火是 900 度以上）。另有一件專利說要先去光阻才能退火（摘要） | US10078266B2；皇家理工 6 | 2027-01-01 | 開頁，1 源直接、1 源旁證 |
| FB-34 | 不是每一層都要打離子；挖溝和打離子常是不同層 | 沒有專門的第二源。既有：evidence_guide_b §9「leaving only parts of the wafer exposed for ion implantation, layer deposition, etching, etc」 | 既有 | — | 既有 |

### 設備「離子佈植機」

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FB-35 | 原理：先把原子變成離子，用磁鐵挑出要的那一種，再用電場加速，打進晶圓。整路要抽真空 | MKS：「dopant atoms are first ionized in an ion source」「the ion beam created by the extraction is directed into a mass analyzer」「Ion implanters must be maintained under high vacuum」。海力士植入專欄（韓文）：「양이온을 분류할 때는 자계(magnetic field, 자석)를 이용해 필요한 양이온만을 추출합니다」（用磁場只取出需要的離子） | MKS；海力士植入專欄 | 2027-01-01 | 開頁，2 源 |
| FB-36 | 能量範圍：從不到 1 keV 到幾千 keV | Axcelis（2003）：「Ion energy requirements vary from less than 1 keV to more than 3,000 keV.」PAC2013 論文：「incident ion energies, ranging from 100 eV to ~10 MeV」。皇家理工 6：「200 eV up to several MeV」 | Axcelis；PAC2013；皇家理工 6 | 2027-01-01 | 開頁，3 源 |
| FB-37 | 能量越大，打得越深 | MKS：「it penetrates into the substrate crystal matrix to a depth that is proportional to its energy and angle of incidence」。Axcelis：深度和濃度「are specified directly in the equipment settings for implant dose and energy, respectively」。semi-connect（日文）：「エネルギーが高いほど、イオンはより深く材料に侵入することができます」 | MKS；Axcelis；semi-connect | 2027-01-01 | 開頁，3 源 |
| FB-38 | 深度大約幾十奈米到幾微米 | 海力士植入專欄（韓文）：約 100 奈米到幾百奈米，或到 1 微米。Axcelis 圖 1 的橫軸是 0 到 4 微米，畫出 4 keV、1、2、3 MeV 的曲線（看圖軸，不是句子）。PAC2013：表面層「<100 nm」用不到 1 keV 到幾十 keV | 海力士植入專欄；Axcelis；PAC2013 | 2027-01-01 | 開頁，3 源 |
| FB-39 | 機台分三種：大電流、中電流、高能量 | Axcelis：「the commercial ion-implanter market long ago evolved into three segments」。PAC2013：「High energy — ion energies above 200 keV and up to 10 MeV」 | Axcelis；PAC2013 | 2027-01-01 | 開頁，2 源 |
| FB-40 | 一片晶圓要打幾十次 | Axcelis（2003）：「each wafer requiring 20 to 30 implants」「may contain up to 35 implants」。PAC2013：「over 40 implant steps per device」 | Axcelis；PAC2013 | 2027-01-01 | 開頁，2 源 |
| FB-41 | 做佈植機的公司：應用材料、Axcelis、住友重機械、日新離子。台灣新竹也有一家 | CSET 2025：應用材料 62.6%、Axcelis 22.0%、SMIT（住友重機械離子科技）8.8%、日新離子 1.9%、台灣合計 0.6%。PAC2013：「Applied Materials/Varian Semiconductor Equipment (Gloucester, MA), the market leader」，並列「Advanced Ion Beam Technology (Hsinchu, Taiwan), a new high-current vendor」。中文公司名沒有查證 | CSET 份額檔；PAC2013 | 2027-01-01 | 開頁，2 源 |

### 設備「蝕刻機」

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FB-42 | 原理：腔體抽到低壓，通氣體、加電場，氣體變成電漿。電漿是離子、電子混在一起的氣體 | 皇家理工 8：「High electric field ionizes gas molecules → Plasma!」「Plasma contains neutral radicals AND positive Ions!」三星 5：電漿是「a large number of free electrons, ions and neutrons, or molecules in the form of ionized gas」（neutrons 照原文）。挖的方式見 FB-23 | 皇家理工 8；三星 5 | 2027-01-01 | 開頁，2 源 |
| FB-43 | 做蝕刻機的公司：科林研發、東京威力科創、應用材料 | CSET 2025（乾蝕刻）：科林研發 41.1%、東京威力科創 23.4%、應用材料 17.4%、中微 6.3%、北方華創 5.9%、日立 2.3%。《先探》轉載於經濟日報：科林研發「主要產品包括乾式蝕刻（Dry Etch）」，東京威力科創「乾式蝕刻機」。日本半導體歷史館列 1990 年代推出電漿蝕刻機的公司，也有日立、科林研發、應用材料 | CSET 份額檔；經濟日報；日本半導體歷史館 HDP | 2027-01-01 | 開頁，3 源 |

### 誰在上班

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FB-44a | 蝕刻：製程組顧條件和良率，設備組顧機台 | 海力士蝕刻：「The responsibility of manufacturing roles is to manage and improve the unit production process.」設備工程師自述：「I’m in charge of the maintenance, repair, set-up, and removal of equipment」。政府就業金卡網站列有美光蝕刻設備技術員（摘要） | 海力士蝕刻 | 2027-01-01 | 開頁，1 源＋摘要 |
| FB-44b | 佈植：工程師把條件調好，讓產線 24 小時不停；出問題就分析資料找原因 | 海力士擴散（韓文）：「Implant 공정 파트의 엔지니어로서 24시간 차질 없이 생산이 진행될 수 있도록 공정을 최적화해 관리」。台灣：美光 F16 廠徵「Manager, F16 Process Engineer DIFF/IMP」（擴散／佈植是同一組），內容是「Drive process simplification projects」和改善效率 | 海力士擴散；builtin 7327573 | 2027-01-01 | 開頁，2 源（第二源只證明有這一組） |

## 三、站七：接線和磨平

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FB-45 | 金屬層數：現在的先進晶片大約 15 層上下 | IEEE Spectrum（2018-01-31）：「built up in 15 or so layers」。應用材料產品行銷總監受訪（VentureBeat，2024）：「18 metal layers」。SemiAnalysis 拆解英特爾 18A：「The frontside comprises the M0-M14 signal stack, while the backside comprises the BM0-BM5 power stack.」（重算：正面 15 層、背面 6 層）。科林研發技術總監：「complex ICs can have ten or more layers of wiring」。早期：2002 年常見五、六層（維基 Interconnect） | IEEE；VentureBeat；SemiAnalysis；Semiengineering | 2027-01-01 | 開頁 3 源；VentureBeat 是工具轉述 |
| FB-46 | 一顆晶片裡的銅線接起來有幾十公里 | IEEE Spectrum：「Today’s computer chips contain tens of kilometers of copper wiring」。應用材料（VentureBeat 引）：「more than 60 miles of microscopic copper wiring」（重算 60 × 1.609 ≈ 97 公里）。應用材料台灣新聞稿中文寫「超過96.5公里的微型銅線」（摘要，原頁 403） | IEEE；VentureBeat | 2027-01-01 | 2 源：IEEE 開頁、VentureBeat 工具轉述；中文版是摘要 |
| FB-47 | 銅製程順序：先鋪絕緣層→挖溝→襯層→一層薄銅（種子）→電鍍把銅填滿→磨掉多的 | 海力士 6：「the dielectric is deposited first and then etched afterwards using photolithography. A copper seed layer is then created, and the copper is filled in between the dielectric before the remaining copper is grinded away.」「electroplating」。維基銅互連：「A thick coating of copper that significantly overfills the trenches is deposited on the insulator, and chemical-mechanical planarization (CMP) is used to remove the copper」，襯層是「Ta, TaN, SiN or SiC」。IBM：最後選「electrolytic plating」 | 海力士 6；維基銅互連；IBM | 2027-01-01 | 開頁，3 源 |
| FB-48 | 為什麼要襯層：銅會往外跑，弄壞絕緣層和矽 | 海力士 6：「copper has the tendency of diffusing into silicon dioxide」「a metal called tantalum (Ta) is used to create a boundary」。IBM：「copper effectively leaks atoms and corrupts silicon’s electrical properties」 | 海力士 6；IBM | 2027-01-01 | 開頁，2 源 |
| FB-49 | 為什麼不直接挖銅：銅和氣體反應後的東西不容易變成氣體，挖不走，所以先挖溝再填 | 海力士 4：「the evaporation point of its by-products from reacting with gas is over 1,000 degrees Celsius」。維基銅互連：「The inability to plasma etch copper called for a drastic rethinking of the metal patterning process」 | 海力士 4；維基銅互連 | 2027-01-01 | 開頁，2 源 |
| FB-49b | 名字 damascene 來自大馬士革的金屬鑲嵌工藝；IBM 在 1997 年宣布用銅 | IBM：「Named for the metallurgists of old Damascus, Syria, who perfected a process to inlay metal」「IBM wowed the world in 1997 with a new breed of semiconductor made with copper」。維基：「They were first introduced by IBM , with assistance from Motorola , in 1997.」 | IBM；維基銅互連 | 2027-01-01 | 開頁，2 源 |
| FB-50 | 為什麼要磨平：一層一層往上疊，不平的話下一層疊不好，曝光也對不到焦 | TechNews：「每蓋完一層，地面──也就是晶圓表面──會變得凹凸不平。如果不先刨平，下一層就會失去平衡。」CSET：「makes layers produced during fabrication flat so lithography can successfully be performed on them」。維基 CMP：「CMP can bring the entire surface within the depth of field of a photolithography system」。磨的次數：CSET 文章「dozens of times during the fabrication process」（1 源） | TechNews；CSET 說明檔；維基 CMP；CSET 文章 | 2027-01-01 | 開頁，3 源 |

### 設備「研磨機（CMP）」

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FB-51 | 磨料加藥液一起作用：藥液把表面變軟，磨料把凸起刮掉 | TechNews：「化學反應軟化表層材料，機械拋光輕輕刮除凸起，凹凸逐漸消失。」維基 CMP：「a process of smoothing surfaces with the combination of chemical and mechanical forces」「abrasive and corrosive chemical slurry」。海力士清洗與 CMP：「using a combination of chemical or mechanical forces」，凸的地方壓力大、先被磨平 | TechNews；維基 CMP；海力士清洗與 CMP | 2027-01-01 | 開頁，3 源（軟化那句 1 源） |
| FB-52 | 磨料是很細的氧化物顆粒，例如二氧化矽、氧化鋁 | TechNews：「二氧化矽（Silica-based slurry）、氧化鋁（Alumina-based slurry）、氧化銪（Ceria-based slurry）」（第三個中文名照原文） | TechNews | 2027-01-01 | 開頁，1 源 |
| FB-53 | 晶圓面朝下，壓在轉動的墊子上，兩個都在轉 | TechNews：「晶圓正面朝下貼向拋光墊，兩者同步旋轉。研磨液緩緩滴落」。維基 CMP：「The wafer that is being polished is mounted upside-down in a carrier/spindle」「Both the plate and the carrier are then rotated」。另見 evidence_art N37-b | TechNews；維基 CMP | 2027-01-01 | 開頁，2 源 |
| FB-54 | 磨完馬上刷洗、弄乾，同一台機器裡做 | 海力士清洗與 CMP：「The CMP process is performed by two parts – the polisher part and the cleaning part.」「wet cleaning is performed using a brush」。TechNews：「晶圓會進入清洗程序，洗去所有磨粒與殘留物」 | 海力士清洗與 CMP；TechNews | 2027-01-01 | 開頁，2 源（「同一台」沒有原句直接寫） |
| FB-55 | 做 CMP 機台的公司：應用材料、日本的荏原 | CSET 2025：應用材料 48.8%、荏原 36.1%、中國的 Hwatsing 12.3%。維基 CMP：「equipment vendors such as Applied Materials and Ebara Corporation」。《先探》轉載於經濟日報：應用材料有「化學機械平坦CMP」 | CSET 份額檔；維基 CMP；經濟日報 | 2027-01-01 | 開頁，3 源 |
| FB-56 | CMP 工程師：把磨的條件調穩，顧良率和品質 | 海力士清洗與 CMP：「As a process engineer at DRAM CMP Technology Team, I optimize and manage the process for stable and reliable production.」設備組見 FB-21、L-36。美光台中 CMP 製程工程師徵才寫建立、改善製程條件和降低成本（摘要，原頁打不開） | 海力士清洗與 CMP | 2027-01-01 | 開頁 1 源＋摘要 |

## 四、設備「塗佈顯影機」

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FB-57 | 一台做三件事：塗光阻、烤、顯影 | CSET：「coat photoresists on wafers (typically by spin-coating, which spins the wafer to spread deposited photoresist), develop them (dissolve portions hit by light), and bake them」。中山大學講義的步驟見 L-01。SCREEN 產品頁：「coat / develop / bake track solutions」 | CSET 說明檔；SCREEN DT-3000 | 2027-01-01 | 開頁，3 源（含既有 L-01） |
| FB-58 | 轉速每分鐘幾千轉 | 中山大學講義第 15 頁：「Slow spin ~ 500 rpm」「Ramp up to ~ 3000 to 5000 rpm」。德州大學達拉斯分校：「Typical spin speeds for this step range from 1500-6000 rpm」「typically around 3000 rpm」（見 K-049） | 中山大學講義（同 L-01）；德州大學達拉斯 | 2027-01-01 | 開頁，2 源（大學資料，量產機台轉速查不到） |
| FB-59 | 和曝光機連在一起，晶圓在兩台之間來回 | SemiAnalysis：「The wafer goes to an ASML photolithography tool」「The wafer is shuffled back into the Tokyo Electron coater/developer tool.」SCREEN：「keeping the coat/develop process running so that expensive photolithography exposure scanner time is not wasted」。既有：EPFL「in-line with the ASML」（v4 evidence_guide_a §3）、並排安裝（v4 evidence_guide_b） | SemiAnalysis TEL；SCREEN DT-3000 | 2027-01-01 | 開頁，4 源（含既有） |
| FB-60 | 做塗佈顯影機的公司：東京威力科創佔絕大多數，另有 SCREEN、韓國 SEMES | CSET 2025：東京威力科創 92.6%、SCREEN 2.6%、SEMES 1.9%、科林研發 1.4%；「Japan is the sole producer of the most advanced tracks for EUV and ArF immersion photolithography」。SemiAnalysis：東京威力科創「having 100% share of EUV photoresist coaters and developers」。兩家自己的產品頁都有這種機台 | CSET 份額檔、說明檔；SemiAnalysis TEL；東京威力科創 LITHIUS；SCREEN DT-3000 | 2027-01-01 | 開頁，3 源以上 |

誰在上班：塗佈顯影機的製程工程師見 L-35（既有，美光台中），微影設備和製程見 L-33、L-34、L-36。這次沒有新的。

## 五、設備「電子顯微鏡（CD-SEM）」

| 編號 | 我們想說的事 | 證據（原文引述） | 網址 | 查看日期 | 證據層級 |
|---|---|---|---|---|---|
| FB-61 | 電子也是波，波長比光短很多：1 keV 的電子約 0.039 奈米 | 台夫特理工線上教材：「an electron travelling with 1kev energy has \(\lambda = 39 \: pm\)」，可見光的繞射極限約「250-300 \: nm」。重算：1.226 ÷ √1000 ＝ 0.0388 奈米，和教材一致；約是 193 奈米的五千分之一。奧克拉荷馬大學有同一條公式的推導，沒有 1 keV 的數字 | 台夫特理工；奧克拉荷馬大學 | 2027-01-01 | 開頁＋重算，2 源（數字 1 源） |
| FB-62 | 波長那麼短，實際看得清楚的程度沒有那麼小，受鏡頭像差等限制 | 奧克拉荷馬大學（講穿透式）：「If aberrations and distortions are present, they will determine the practical limit to resolution.」日立 CD-SEM 解析度從 15 奈米進步到 1.8 奈米（摘要，Hitachi Review 2011，原頁改版打不開） | 奧克拉荷馬大學 | 2027-01-01 | 開頁 1 源＋摘要 |
| FB-63 | 線細到光學顯微鏡量不準，才改用電子 | 日本半導體歷史館：「dimension measurement and control using the conventional optical microscope method became unsuitable」。光學極限的數字見 FB-61 | 日本半導體歷史館 CD-SEM；台夫特理工 | 2027-01-01 | 開頁，2 源 |
| FB-64 | 第一台 CD-SEM 是日立 1984 年的 S-6000；電子能量壓低到約 1 keV，才不會傷到晶圓 | 日本半導體歷史館：「CD-SEM (Critical Dimension Scanning Electron Microscope) system (S-6000 CD-SEM) in 1984」「using a low acceleration voltage of approximately 1 KeV」「in order to prevent charging and element damaging」。日立官網說明電子束 1 keV 以下（摘要，原頁打不開） | 日本半導體歷史館 CD-SEM | 2027-01-01 | 開頁 1 源＋摘要 |
| FB-65 | 在廠裡怎麼用：顯影後量一次，蝕刻後再量一次，把結果回饋給機台 | 台積電專利 US7306746B2：「there is an etch bias between the after develop inspection (ADI) dimension and the after etch inspection (AEI) dimension」，量測用「scanning electron microscope (SEM)」。應用材料寫的手冊章節說顯影後和蝕刻後都是常見的量測點，結果拿來做製程管制（摘要，原頁 403）。恩荷芬理工：「Automated CD measurements for inline process control and process development.」ASML 也把電子束量線寬用在量產監控（L-07） | US7306746B2；恩荷芬理工 | 2027-01-01 | 開頁，3 源（含既有；「顯影後、蝕刻後」開頁 1 源） |
| FB-66 | 不是每一片都量，一批抽幾片 | 一件舊專利說檢查機台只抽一批裡的幾片（摘要）。現在量產線抽幾片查不到 | — | 2027-01-01 | 摘要，1 源 |
| FB-67 | 畫面自動找位置、自動量 | 恩荷芬理工：「SEM with programmable addressing, pattern recognition and measurement algorithms for various structures. Automated waferloading on 8-inch wafers.」日本半導體歷史館：「high-throughput automated inspection」 | 恩荷芬理工；日本半導體歷史館 CD-SEM | 2027-01-01 | 開頁，2 源 |
| FB-68 | 做量線寬機台的公司：日立先端科技，再來是應用材料 | CSET 2025（關鍵尺寸量測，含光學式）：日立 71.9%、應用材料 27.5%。日本半導體歷史館：日立。ASML 也有電子束量測（L-07）。應用材料的第二源沒有開到頁 | CSET 份額檔；日本半導體歷史館 CD-SEM | 2027-01-01 | 開頁，日立 2 源、應用材料 1 源 |
| FB-69 | 量測工程師：顧量測機台，告訴大家有沒有做歪，像工廠的眼睛 | 海力士 DMI（韓文）：「정량적 데이터를 제공하는 Fab의 눈과 같은 역할」（提供數據，像 Fab 的眼睛）。台灣美光徵才（舊公告）的即時缺陷分析工程師：「量測機台程式建立與資料解讀」，收「電機、電子、物理、化學、材料等理工相關系所」 | 海力士 DMI；中興大學轉貼 | 2027-01-01 | 開頁，2 源 |

既有、不重查：CD-SEM 影像是黑白直條紋（A-43、N34-a）；檢查和重做（L-05、K-065）。

## 六、可以放在卡上的延伸閱讀

都在 2027-01-01 從這裡打開過。

| 編號 | 內容 | 網址 |
|---|---|---|
| FB-70 | 科技新報：晶片的「打磨師傅」CMP（中文） | https://technews.tw/2025/08/04/what-is-cmp/ |
| FB-71 | SK 海力士：沉積（英文、原廠） | https://news.skhynix.com/en/semiconductor-front-end-process-episode-5/ |
| FB-72 | SK 海力士：蝕刻（英文、原廠） | https://news.skhynix.com/en/semiconductor-front-end-process-episode-4/ |
| FB-73 | SK 海力士：接線（英文、原廠） | https://news.skhynix.com/en/semiconductor-front-end-process-episode-6/ |
| FB-74 | IBM：銅線的故事（英文、原廠） | https://www.ibm.com/history/copper-interconnects |
| FB-75 | 日本半導體歷史館：CD-SEM（英文） | https://shmj.or.jp/english/pdf/em/exhibi2448E.pdf |

中文的開頁來源很少，只有科技新報、經濟日報，和中興大學轉貼的徵才公告。

## 來源清單

| 代號 | 網址 |
|---|---|
| 三星 2 | https://news.samsung.com/global/eight-major-steps-to-semiconductor-fabrication-part-2-the-oxidation-process |
| 三星 5 | https://news.samsung.com/global/eight-major-steps-to-semiconductor-fabrication-part-5-etching-a-circuit-pattern |
| 三星 6 | https://news.samsung.com/global/eight-major-steps-to-semiconductor-fabrication-part-6-the-addition-of-electrical-properties |
| 海力士 2、4、5、6 | https://news.skhynix.com/en/semiconductor-front-end-process-episode-2/ （結尾數字換成 4、5、6） |
| 海力士薄膜 | https://news.skhynix.com/en/people-who-put-a-uniform-drawing-paper-on-a-wafer-thinfilm-technology/ |
| 海力士蝕刻 | https://news.skhynix.com/en/details-defined-a-look-at-etch-technology/ |
| 海力士清洗與 CMP | https://news.skhynix.com/en/creating-defectless-wafers-a-look-at-clean-cmp-technology/ |
| 海力士擴散（韓文） | https://news.skhynix.co.kr/diffusion-technical-manager/ |
| 海力士植入專欄（韓文，頁尾註明外部專家撰寫，不代表公司立場） | https://news.skhynix.co.kr/ion-implantation-method/ |
| 海力士 DMI（韓文） | https://news.skhynix.co.kr/meet-dmi-group/ |
| CSET 說明檔、份額檔（網頁版 https://chipexplorer.eto.tech/ ；份額是 CSET 分析 TechInsights 的 2025 年資料） | https://raw.githubusercontent.com/georgetown-cset/eto-supply-chain/main/data/inputs.csv ；https://raw.githubusercontent.com/georgetown-cset/eto-supply-chain/main/data/provision.csv |
| CSET 文章 | https://cset.georgetown.edu/article/inside-beijings-chipmaking-offensive/ |
| 經濟日報（轉載《先探投資週刊》） | https://money.udn.com/money/story/5607/9601005/ |
| ASM | https://www.asm.com/our-technology-products/ald |
| 杜林理工課程筆記 | https://quantum-engineering-polito.github.io/CourseNotes/FTP/07_CVD/CVD |
| 劍橋 | https://www.cpds.eng.cam.ac.uk/sites/default/files/4B6_L1_Introduction_2016.pdf |
| 哈佛 | https://www.mrsec.harvard.edu/education/ap298r2004/Erli%20chenFabrication%20II%20-%20Deposition-1.pdf |
| 喬治亞理工氧化、蝕刻 | https://sums.gatech.edu/articles/ProOxide ；https://sums.gatech.edu/articles/ProEtch |
| Woollam | https://www.jawoollam.com/resources/ellipsometry-tutorial/what-is-ellipsometry |
| 基爾 | https://www.tf.uni-kiel.de/matwis/amat/elmat_en/kap_6/backbone/r6_2_1.html |
| 皇家理工 5、6、8 | https://www.kth.se/social/upload/51029fc0f276540764a5c298/Lecture%205.pdf ；https://www.kth.se/social/upload/5102a019f2765408df3843b7/Lecture%206.pdf ；https://www.kth.se/social/upload/4f3b5a85f27654053d000017/Lecture%208%20-%20Spring%202012.pdf |
| Semiengineering（作者是科林研發技術總監，2017-12-18） | https://semiengineering.com/all-about-interconnects/ |
| MKS | https://www.mks.com/n/ion-implantation |
| Axcelis（2003 年期刊文章，原廠網站） | https://www.axcelis.com/wp-content/uploads/2019/02/Ion_Implantation_in_Silicon_Technology.pdf |
| PAC2013 | https://proceedings.jacow.org/PAC2013/papers/weyb2.pdf |
| 日新電機 | https://nissin.jp/e/product/i_i/ |
| semi-connect（日文，第三方整理站） | https://semi-connect.net/ion-implant-makers/ |
| US10078266B2、US7306746B2 | https://patents.google.com/patent/US10078266B2 ；https://patents.google.com/patent/US7306746B2/en |
| 維基 | https://en.wikipedia.org/wiki/Plasma_ashing ；https://en.wikipedia.org/wiki/Copper_interconnects ；https://en.wikipedia.org/wiki/Chemical-mechanical_polishing ；https://en.wikipedia.org/wiki/Interconnect_(integrated_circuits) |
| IBM | https://www.ibm.com/history/copper-interconnects |
| IEEE | https://spectrum.ieee.org/cobalt-could-untangle-chips-wiring-problems |
| VentureBeat | https://venturebeat.com/ai/applied-materials-reveals-chip-wiring-innovations-for-energy-efficient-computing |
| SemiAnalysis | https://newsletter.semianalysis.com/p/intel-panther-lake-teardown |
| SemiAnalysis TEL | https://newsletter.semianalysis.com/p/lam-research-tokyo-electron-jsr-battle |
| TechNews | https://technews.tw/2025/08/04/what-is-cmp/ |
| 東京威力科創產品表、LITHIUS | https://www.tel.com/product/all/index.html ；https://www.tel.com/product/lithius.html |
| SCREEN DT-3000 | https://www.screen.co.jp/spe/en/products/dt-3000 |
| 中山大學講義 | https://ee.nsysu.edu.tw/service/doc/95DD11Y/Chapter%203c-photolithography.pdf |
| 德州大學達拉斯 | https://cores.research.utdallas.edu/manuals/spin-coat-theory/ |
| 日本半導體歷史館 CD-SEM、HDP | https://shmj.or.jp/english/pdf/em/exhibi2448E.pdf ；https://www.shmj.or.jp/english/pdf/process/exhibi431E.pdf |
| 台夫特理工 | https://interactivetextbooks.tudelft.nl/basic-principles-of-biological-electron-microscopy/content/3_basics-of-electron-microscopy.html |
| 奧克拉荷馬大學 | https://www.ou.edu/research/electron/bmz5364/resolutn.html |
| 恩荷芬理工 | https://www.tue.nl/en/research/research-institutes/research-institutes/nanolabtue/list-of-equipment/characterization-equipment/hitachi-s-9920-cd-sem |
| builtin 7327573 | https://builtin.com/job/mgr-f16-process-engineer-diff-imp/7327573 |
| 中興大學轉貼 | https://www.nchu.edu.tw/upfile/news/abc5a3cbd6923749e51a71dbbf9bac415c4cd3c5.docx |

只有摘要、沒有開頁的：應用材料 2024-07-09 台灣新聞稿 https://www.appliedmaterials.com/tw/zh_tw/news-and-media/press-releases/240709-chip-wiring-innovations-tw.html ；應用材料互連技術頁（「數千英里」）https://www.appliedmaterials.com/tw/zh_tw/semiconductor/markets-and-inflections/advanced-logic/interconnect.html ；「約一英里」的專利，搜尋摘錄沒有對上是哪一件；手冊章節 https://www.globalspec.com/reference/76679/203279/chapter-33-cd-metrology-and-cd-sem 。

## 缺口

1. **量產廠「清洗→鋪膜→量厚度」整條順序**：查不到。只有喬治亞理工教學實驗室寫全（FB-11）。
2. **「佈植→去光阻→退火」的教科書或原廠流程表**：查不到，只有專利直接寫（FB-33）。柏克萊 EE143 講義要登入。
3. **各種膜在現在量產晶片裡到底幾奈米**：只有閘極氧化層和場氧化層有兩個以上來源，閘極那幾個數字多半是 2007 年以前的。一般絕緣層、金屬層的厚度查不到。
4. **線總長的原廠中文頁**：應用材料官網 403（直接抓和網頁工具都試過），投資人頁、TechPowerUp、Nasdaq、TipRanks 也打不開。英文那句是網頁工具從 VentureBeat 轉述的。沒有找到哪一家晶片廠公布自己晶片的線長。
5. **台灣廠各組職缺**：台積電、104 沒有再試（L 檔已記 403）。美光的 CMP、蝕刻、擴散職缺大多下架或 404。工作內容主要靠 SK 海力士一家（韓國），台灣的只有一份舊徵才公告和一則主管職缺。
6. **原廠設備頁**：應用材料、科林研發、荏原、日立先端科技、Axcelis 首頁都擋下或轉走（403、302）。這幾家「有做這種機台」靠 CSET、經濟日報、日本半導體歷史館和維基，沒有他們自己的產品頁。只有 ASM、東京威力科創、SCREEN、日新電機開得到。
7. **份額數字只有一個底**：CSET 的資料來自 TechInsights，沒有第二家的細項份額可以對。寫公司名有兩源，寫百分比只有 1 源。
8. **CD-SEM 在現在量產線抽幾片、多久量一次**：查不到。
9. **CMP 墊子和晶圓的轉速、壓力**：沒有專門查。
10. **量產塗佈顯影機的轉速**：查不到，只有大學資料（FB-58）。
11. **AIBT、Hwatsing 等公司的中文名**：沒有查證。搜尋摘錄曾把 Hwatsing 寫成「漢辰」，原頁沒有這樣寫，不要照用。
