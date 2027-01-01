# S2 審計：真實的晶圓廠八站、十二台設備，第四批的教學和轉折（2027-01-01）

證據：`evidence_fab_a.md`、`evidence_fab_b.md`、`evidence_fab_c.md`，不夠的再找其他 `evidence_*.md`。沒有上網，沒有改遊戲檔。

| 判定 | 幾句 |
|---|---|
| 對 | 615 |
| 要改 | 15（13 處，有兩處各兩句） |
| 錯 | 2 |

- 共 632 句，照句號、問號、驚嘆號切開算，標題、選項、步驟名也算一句。`REAL` 和 `DEV` 468、`story.js` 四段和收尾 47、九站轉折 117。
- `litho` 和 `scan` 的舊句子（78 句）不在裡面。用 `git diff HEAD` 看過：只多了設備清單 `dev` 和表格標題「三代比一比」，其他沒動。
- 無塵室那一站和天車卡，沒有說破 3 號機的謎底。
- 每張卡都有兩個以上獨立來源（最少的是 `REAL.design`，3 個網域）。卡上的網址在證據檔裡都找得到。
- 數字和 `guide.js`、`chip.model.js`、`story.js` 沒有打架。說法打架的有兩處：鋪膜怎麼長（第一節第 1 條）、看到紅點要不要先重測（第二節 `SEATS[0]`）。

## 一、錯

| 位置 | 原句 | 判定 | 理由 | 改成 |
|---|---|---|---|---|
| `REAL.film.s[2].cmp[1].l[0]` | 氣體起反應，變成膜，落在晶圓上。 | 錯 | 像是膜先在空中做好，再掉下來。證據是在晶圓表面反應（K-043「chemical reaction on the surface of substrate」、FB-04）。`chip.model.js` 第 1 道也寫「氣體在晶圓表面反應，長出一層膜」，兩邊打架。 | 氣體在晶圓表面起反應，長出一層膜。 |
| `u7.yaml` `turn.s[3]` | 翻過來一看，角落也裂了。 | 錯 | 裂的是凸塊，夾在晶粒和基板中間（同檔 88 行自己這樣寫），翻過來看不到。論文是看接點通不通電來判斷（QD-11），要看到凸塊得切片（QD-59，切片是拿來量高度）。 | 切開一看，角落的小錫球也裂了。 |

## 二、要改

| 位置 | 原句 | 判定 | 理由 | 改成 |
|---|---|---|---|---|
| `REAL.design.s[3].f` | 他們坐辦公室，不用穿無塵衣。 | 要改 | FA-06a 只說數位設計「幾乎都在辦公室內」。類比和佈局沒有來源，「不用穿無塵衣」也沒有。 | 他們多半在辦公室，用電腦工作。 |
| `REAL.sand.s[0].guess[2][1]` | 壓得再緊，還是一粒一粒的。要先熔化，再慢慢拉。 | 要改 | 讀起來像沙子熔化就能拉。沙子要先加碳煉成矽、再提純（FA-20a、FA-21a），同一站「走一圈」也這樣寫。 | 壓得再緊，還是一粒一粒的沙。`<br>`要先煉成矽，熔化以後再慢慢拉。 |
| `REAL.film.s[1].steps[2][1]` | 用光照，就知道膜有多厚。 | 要改 | FB-10 量的是氧化層這類透光的膜。這一站也教鋪金屬，金屬膜沒有這個依據。 | 很多膜用光一照，就知道有多厚。 |
| `REAL.film.s[3].f` | 以前的徵才寫：電機、材料、化工、物理都收。 | 要改 | 這是製程工程師的條件。同一份公告，設備工程師只收電機、電子、機械、自控（FB-22）。上面並排兩種人，會以為都一樣。 | 製程工程師的舊徵才寫：`<br>`電機、材料、化工、物理都收。 |
| `REAL.etch.s[1].f` | 簡化的順序。真的晶圓廠，這兩段常常分開做。 | 要改 | 步驟是去光阻、摻雜、加熱，像是摻雜時沒有光阻。證據的順序是佈植、去光阻、退火（FB-33），光阻用來擋住不打的地方（FB-34）。 | 簡化的順序。摻雜也要先印光阻，`<br>`擋住不打的地方，打完再去掉。 |
| `DEV.depo.maker[1]` | 荷蘭的 ASM，最會做一輪一層的。 | 要改 | 證據是份額 54.5% 和自稱領先（FB-19），說的是賣得多。「最會做」沒有依據。 | 荷蘭的 ASM，一輪一層的機台做得最多。 |
| `DEV.sem.how[0]` | 線太細，用一般的光量不準。 | 要改 | 來源說的是光學顯微鏡（FB-63）。線寬也有用光量的機台（FB-68 的份額就含光學式）。 | 線太細，用光學顯微鏡量不準。 |
| `DEV.dicer.how[3]` | 也有用雷射的，切的時候不用水。 | 要改 | 不用水的是隱形切割這一種（FC-25、FC-26），證據沒有說所有雷射都這樣。 | 有一種雷射切法，不用沖水。 |
| `story.js` `TELL[1].no` | 三片晶圓都換過了。誰沒有換？ | 要改 | 選「光源」的人也會看到這句，可是光源同樣沒有換，提示推不出台子。同位置的糊，要查台子（W-42、W-45）。 | 晶圓每片都換了。光源有事，會糊一整片。 |
| `story.js` `SEATS[0]` 的 `see`、`why` | 先重測，看是不是真的壞／探針髒了，好的也會變紅點。 | 要改 | 和測試站打架：0903 的計分題，壞的固定在同一塊，選「清針，重測」算錯。針造成的壞點會照針的步伐重複（FC-34），重測只在問題出在測試端才有用（FC-32）。 | `see`：看紅點有沒有跟著針走<br>`why`：針髒了，壞的位置會一格一格重複。 |
| `ops.js:55`（`seats` 的收尾） | 真的工廠，四個人會一起看。 | 要改 | 證據檔寫明查無這種資料（evidence_fab_c 缺口「查不到」第 2 條）。有依據的是把各站資料合起來看（FC-48）。 | 真的工廠，會把各站的資料合起來看。 |
| `u1.yaml` `turn.s[0]` | 隔壁組傳來訊息：把時脈調慢，過了！ | 要改 | 演在 0204 前面，接著遊戲就卡住，等於先說「調慢時脈會變慢」。0204 的計分題「哪一招違反限制，要先劃掉？」答案就是「把整顆的時脈調慢」，開頭那題也少一個選項。 | 隔壁組傳來訊息：功耗過了！ |
| `u3.yaml` `turn.o[1][1]` | 對。門壞了，冰了也沒用。 | 要改 | 說得太滿。沒有證據說壞掉的電晶體冰了不會少漏。能說的是溫度低，漏電就少（F-SEMI-0048，見 evidence_story 甲-041）。 | 對。冷了就少漏，是熱在搞鬼。 |

## 三、提醒（不算在要改裡）

- `SEATS[2].see`「量右上角的線寬和焦距」：紅點圖是做完才測的，那時已經量不到當初的焦距。寫「調出右上角的線寬和焦距紀錄」比較穩。repo 裡沒有直接的證據。
- `TELL[2].no`「沾在台子上，就不會換位置。」：選「光源」的人看到，會答非所問。可以改「台子和光源都沒換，位置就不會變。」
- `SEATS[0]` 如果照改，`10-4` 小葵那句「我們先重測！」也要跟著改。
- `u0.yaml` `turn.back[2]` 寫「同一箱矽」，前面說的是「同一批」。箱子在你這邊，寫「同一批矽」才對得上。耐高電壓的晶片摻得少，方向對，但 repo 裡沒有寫出處。
- `u8.yaml` `turn.o[1]`「合格也會出事」、沈課長答「會」：同一站沒有洩題。可是第三案的答案就是「兩個都合格的小偏差」，先走到這裡的人會提早聽到。
- 其他轉折（u0、u2、u4、u5、u6、u7、u8）沒有先講出同一站後面計分題的答案。u6 只先排除「壓力計壞了」，沒有說是漏氣還是水氣。

## 四、src 要補的

卡上的話有證據，可是列的來源裡找不到。

| 卡 | 哪一句 | 補哪個網址 |
|---|---|---|
| `REAL.design` | 光罩 25、57、76 片，兩年的調查（整格都沒有出處） | FA-05a https://semiengineering.com/survey-optimism-grows-for-euv ；FA-05b https://semiengineering.com/survey-mask-complexity-to-increase |
| `REAL.design` | 佈局工程師 | FA-07a https://talentsprint.com/blog/analog-layout-engineer-skills |
| `REAL.sand` | 純度有九個 9 以上 | U0-25 https://ratedpower.com/glossary/polysilicon/ |
| `REAL.sand` | 直徑 30 公分，厚度不到 1 毫米 | FA-23a https://svmi.com/wp-content/uploads/2021/01/SV029.pdf |
| `REAL.clean` | 光阻怕紫外光和藍光（世界日報只說波長較短的光） | FA-47a https://cense.engr.uky.edu/equipment/cleanroom |
| `REAL.clean` | 設備工程師 | FA-48a https://blog.104.com.tw/icdesign-process-equipment-engineer/ |
| `REAL.etch` | 用氧的電漿去光阻 | FB-27 https://en.wikipedia.org/wiki/Plasma_ashing |
| `REAL.etch` | 照第二節改了註腳以後 | FB-33 https://patents.google.com/patent/US10078266B2 |
| `REAL.wire` | 銅用電漿很難挖走 | FB-49 https://news.skhynix.com/en/semiconductor-front-end-process-episode-4/ |
| `REAL.wire` | 製程整合工程師 | FC-50 https://semiengineering.com/improving-fab-engineering-efficiency-with-autonomous-data-analytics |
| `REAL.wire`、`DEV.cmp` | 設備工程師排保養、找原因 | FB-21 https://news.skhynix.com/en/people-who-put-a-uniform-drawing-paper-on-a-wafer-thinfilm-technology/ |
| `REAL.test` | 技術員把晶圓一批一批放上機台 | FC-13b https://semiengineering.com/managing-wafer-retest |
| `DEV.writer` | 有廠說要寫好幾天 | FA-11e https://semiengineering.com/survey-mask-complexity-to-increase |
| `DEV.writer` | 鋪鉻、塗光阻、挖掉多的鉻 | FA-04c https://cores.research.utdallas.edu/manuals/photomask-making |
| `DEV.writer` | 台積電自己也做光罩（現在只有徵才頁） | FA-14a https://www.tsmc.com/english/dedicatedFoundry/services/mask_services |
| `DEV.puller` | 設備工程師保養機台 | FA-25b https://www.me.ncu.edu.tw/wp-content/uploads/環球晶圓中德分公司公司簡介與職缺說明.pdf |
| `DEV.depo` | 最薄的只有一兩奈米 | FB-13 https://www.tf.uni-kiel.de/matwis/amat/elmat_en/kap_6/backbone/r6_2_1.html |
| `DEV.track` | 設備工程師修故障、做保養 | L-36 https://salary.tw/insights/article/TSMC_engineer |
| `DEV.sem` | 量測工程師寫量測程式 | FB-69 https://www.nchu.edu.tw/upfile/news/abc5a3cbd6923749e51a71dbbf9bac415c4cd3c5.docx |
| `DEV.prober` | 測完一格，移到下一格 | FC-16 https://en.wikipedia.org/wiki/Wafer_testing |
| `DEV.dicer` | 晶圓先貼在膠膜上 | guide_b C36 https://en.wikipedia.org/wiki/Wafer_dicing |

## 五、處理結果（2027-01-01）

- 兩句「錯」、十三處「要改」都照改。`TELL[1].no` 改成「晶圓每片都換。光照到全部，糊的只有一塊。」，因為「糊一整片」是 5 號機的題目，不能先講。
- `DEV.depo.how[0]` 和「錯」的第一句同一個說法，一起改。
- 第四節要補的 21 筆來源都補上。
- 第三節的提醒也改了：`SEATS[2]` 改「調出…紀錄」、`TELL[2].no`、`u0` 統一寫「同一批」、`u8` 不再先說「合格也會出事」。
- `u0`「耐高電壓的摻得少」是課本說法，這裡還沒有附出處，下次蒐證補。
- 「錯」剩下 0 句。
