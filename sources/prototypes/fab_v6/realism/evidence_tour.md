# 晶片背後的工程師：工程師穿什麼、做什麼的來源（2027-01-02）

製程的流程、機台和數字沿用 `real.data.js`，那些已經在 evidence_fab_a／b／c、evidence_litho 查過。這裡只列新加的。

「開頁」是打開原頁；標「對過原句」的，另外用程式在原頁找到那句話。

| 編號 | 說法 | 來源 | 原句 | 層級 |
|---|---|---|---|---|
| T-01 | 光罩工程師要穿無塵衣進廠 | 台積電徵才 https://ro.careers.tsmc.com/job-invite/7567/ | Ability to wear a clean-room suit while standing and or walking in the FAB as needed | 開頁，對過原句 |
| T-02 | 光罩：電子束寫圖、清洗、量、檢查 | Tekscend https://www.photomask.com/en/product/photomask/ | an electron beam is used to create an electronic circuit pattern on a photomask substrate … cleaned, measured, and inspected | 開頁，對過原句 |
| T-03 | 長晶廠裡穿無塵衣 | 大紀元 https://www.epochtimes.com/b5/19/6/14/n11322028.htm | 換上無塵衣進入未向外界公開過的製程廠區（穿的人是訪客） | 開頁 |
| T-04 | 無塵室外面施工要戴安全帽；搬運、搬機台要穿安全鞋 | 昇陽半導體承攬商安全規定，第 4 頁（網址見 `tour.data.js`） | 本公司舉凡於無塵室外進行施工行為皆需配戴安全帽 | 原文 PDF |
| T-05 | 廠務分電力、機械、水處理、氣化儀控、工安環保 | 臺大土木系電子報 https://www.ntuce-newsletter.tw/archives/15099 | 台積電廠務學院包含電力、機械、水處理、氣化儀控與工安環保等六大訓練 | 開頁 |
| T-06 | 元件工程師：用電腦模擬、和各組一起調、量電性 | 聯電新加坡徵才 https://sgcareers.umc.com/jobin.php?mid=322 | Develop, document and calibrate TCAD simulation decks in collaboration with cross-functional project teams | 開頁，對過原句 |
| T-07 | 封裝工程師：選材料、模擬應力和翹曲、可靠度試驗 | 瑞薩徵才 https://jobs.renesas.com/job/principal-package-design-engineer-in-san-jose-california-united-states-jid-6060 | material selection；Mechanical stress / warpage；reliability testing | 開頁，對過原句 |
| T-08 | 類比工程師會到實驗桌旁，看新晶片第一次通電 | eeNews https://www.eenewseurope.com/en/the-four-most-stressful-days-of-an-analog-engineer/ | it is always exciting to be around the bench when power is first applied to a new silicon device | 開頁，對過原句 |
| T-09 | 防靜電外衣擋住衣服的靜電；摸晶片要戴手環 | Desco 手冊，第 18 頁 | ESD Smocks shield ESDS items from charges on your clothing；always wear a wrist strap when seated at an ESD protected workstation | 原文 PDF |
| T-10 | 封裝流程；常溫、低溫、高溫測試 | 力成營運概況，第 82 頁 | 由晶圓產品經由切割、黏合、接線、封膠、切腳、成型等製程完成單顆成品 | 原文 PDF |
| T-11 | 包好再測一次 | 京元電子公司簡介 | 當晶粒(Die)完成封裝後，會進行成品測試，確保出貨晶片符合產品規格需求。 | 開頁，對過原句 |

## 查不到的，怎麼處理

- **廠務工程師巡管線時穿什麼**：只找到施工和搬運的規定。頁面只寫安全帽、工作服、安全鞋；反光背心只有建廠工人的報導，不畫。
- **數位設計工程師穿便服**：沒有公司自己的說法。來源只說幾乎都在辦公室用電腦。
- **長晶的操作人員穿什麼**：第二輪找到了，見 T-12。
- 所以第一頁寫了「穿著是常見的樣子，每家公司規定不同。」
- **類比工程師自己動手量晶片**：來源只說人在實驗桌旁，頁面不寫「自己量」。

## 第二輪：全部說明和圖重新查一次（2027-01-02）

把這一區的每一句話、每一張圖、每一段影片編號，共 344 條，重新上網找來源。判定和更正見 `audit_tour.md`。這裡列更正時新用的來源。

| 編號 | 說法 | 來源 | 原句 | 層級 |
|---|---|---|---|---|
| T-12 | 長晶區穿白色工作服、網狀髮帽、黑色安全鞋，露臉 | Siltronic 新聞稿照片 https://www.siltronic.com/en/press/press-releases/siltronic-inaugurates-extension-to-crystal-pulling-hall-at-freiberg-site.html | 照片：兩位操作人員在長晶爐旁 | 看照片 |
| T-13 | 人手包裝矽料要戴手套，汗會弄髒矽 | 專利 US8802208 https://patents.justia.com/patent/8802208 | operators must wear gloves to avoid contaminating high-purity silicon | 摘要 |
| T-14 | 煉矽、提純是原料產業，長晶、切片、研磨才是矽晶圓廠 | 環球晶圓中德分公司簡介 https://www.me.ncu.edu.tw/wp-content/uploads/環球晶圓中德分公司公司簡介與職缺說明.pdf | 多晶矽…矽石還原 反應純化 還原精製／矽晶圓 長晶 切片 研磨 磊晶 | 原文 PDF |
| T-15 | 進廠務機房就要戴安全帽、穿安全鞋 | SK 海力士 https://news.skhynix.co.kr/sk-hynixs-utility-facility-operation/ | 機房門牌：안전모착용、안전화착용 | 看照片 |
| T-16 | 製程工程師分黃光、蝕刻、擴散、薄膜 | 比薪水 https://salary.tw/insights/article/TSMC_engineer | 晶圓製程分成黃光、蝕刻、擴散、薄膜四大階段，PE 依站點分工 | 開頁，求職媒體整理 |
| T-17 | 清洗有自己的工程師 | SK 海力士 https://news.skhynix.com/en/creating-defectless-wafers-a-look-at-clean-cmp-technology/ | As a process engineer at DRAM Cleaning Technology Team | 開頁 |
| T-18 | 天車由自動搬運（AMHS）工程師負責 | 台積電徵才 https://careers.tsmc.com/zh_TW/careers/JobDetail/Automatic-Material-Handling-System-AMHS-Engineer/12139 | planning and sustain AMHS devices such as OHT, Stocker, Sorter | 摘要，原頁 403 |
| T-19 | 排位置、拉線常由後端工程師做 | https://uptogo.com.tw/?p=657041 | 後端工程師(APR Engineer)負責將前端寫好的程式碼，轉變成晶圓廠可以生產的光罩圖形 | 摘要，原頁 403 |
| T-20 | 晶圓測試一次同時測很多顆 | SK 海力士 https://news.skhynix.co.kr/dram-and-nand-test-manager/ | 웨이퍼 테스트는 대량의 칩들을 동시에 점검해야 해 | 開頁 |
| T-21 | 探針卡的針面，戴手套也不能碰 | Cascade 手冊 https://www.manualsdir.com/manuals/794775/cascade-microtech-p800-s.html | Do not touch the membrane, even with gloved hands. | 開頁 |
| T-22 | 接線層數：14、18、21 層 | heise https://heise.de/en/news/Chip-technology-Intel-presents-its-latest-FinFET-process-family-9771288.html | customers can now use Intel 3 processors with 14, 18 and 21 | 開頁 |
| T-23 | 開腔前，把腔體灌氣回到大氣壓 | 專利 US11508560B2 https://patents.google.com/patent/US11508560B2/en | the technician can vent the vacuum processing chamber | 開頁 |
| T-24 | 用超音波、X 光找封裝的問題，是故障分析工程師常做的事 | IPC 論文（網址見 `tour.data.js`） | device package failure analysis engineers routinely utilize both x-ray and acoustic imaging technologies | 原文 PDF |
| T-25 | 量電性時，箱子要關上 | Electronic Design https://www.electronicdesign.com/home/article/21199885/probing-femtoamps-at-high-temperatures-successfully | Close the door fully and engage light locks for each measurement. | 開頁 |
| T-26 | 量產的成品測試，用會控溫的自動機台 | Cohu 型錄（網址見 `tour.data.js`） | Full tri-temp range: -55°C to +175°C | 原文 PDF |
| T-27 | 曝光完先烤，是讓光阻反應完成 | 中山大學講義 https://ee.nsysu.edu.tw/service/doc/95DD11Y/Chapter%203c-photolithography.pdf | PEB is necessary for chemically amplified DUV resists to catalyze critical | 原文 PDF |
