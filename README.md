# NOUS Foundry：知識產製的自動化工程

《NOUS Foundry 規劃案》的「之後：自動化工程」欄位，做成可以跑的程式。
人只做兩件事：**設計體驗**（原型頁面）和**定義良率規則**（`rules/` 與各館的 YAML）；其餘由產線跑：
抽內容 → 入庫檢查 → 程式重算 → 風險分流 → 獨立重查 → 決策卡 → 發布、凍結、退版 → 依保存期限定期重查。

第一次接上的是兩館試跑（2026-12-12）的真實資料：半導體館 34 張事實卡、199 題；量子館 29 張卡、194 題；
另有首頁每日一猜 60 題（五館各 12 題）。

## 快速開始

```bash
pip install -e '.[dev]'
npm install && npx playwright install chromium   # 抽取頁面內容用的瀏覽器

python -m foundry gate            # 必過關卡（有 block 就回傳 1）
python -m foundry triage          # 風險分流
python -m foundry expert build    # 產生給專家的作答頁（判準卡＋決策卡）dist/expert/<批次>/index.html
python -m foundry report          # 產線報告 dist/report.html
pytest -q                         # 回歸測試、注入錯誤測試、內容快照一致性
```

## 13 個環節對到哪裡

| 階段 | 環節 | 在這裡怎麼做 | 指令／檔案 |
|---|---|---|---|
| 產製 | 1 蒐集與證據 | 事實卡是 Git 裡的 YAML，一張一檔；從試算表匯入 | `foundry import-cards`、`halls/<館>/cards/` |
| | 2 事實卡 | 入庫檢查：欄位、歸屬、原句、網址、保存期限、來源分級 | `foundry/checks/intake.py`、`foundry/sources.py` |
| | 3 體驗編譯 | 原型頁面是內容的唯一來源；用瀏覽器把每一句、每一題攤平成 JSON 快照 | `foundry extract`、`sources/prototypes/`、`halls/<館>/content/` |
| | 4 圖解與影音 | **還沒做**（互動圖的讀數文字不在擷取範圍內） | |
| 審核 | 5 程式檢查 | 必過關卡：重算每一條文字算式（SymPy）、用另寫的公式與 CODATA 常數重算頁面參數組（Pint 管單位）、和官方規格比對、時效詞、強動詞、禁用寫法、選項等長、答案外洩、教學值前提 | `foundry gate`、`foundry/checks/`、`halls/<館>/formulas.yaml`、`teaching.yaml` |
| | 6 獨立重查 | 送審項目打包給「不是起草那一家」的模型（預設 Gemini），選擇題做盲答；結果自動判讀 | `foundry recheck`、`rules/recheck.yaml` |
| | 7 風險分流 | 決策表寫成資料：A 自動放行／B 放行並排程重查／B-fix 程式可修／C 送審（先重查或直接給專家） | `foundry triage`、`rules/triage.yaml` |
| | 8 專家仲裁 | 專家作答頁（判準卡＋決策卡，見下一節）；每張卡計時；回覆寫回 Git 並觸發重驗 | `foundry expert build｜import｜stats｜link`、`batches/`、`halls/<館>/decisions.yaml` |
| | 9 抽樣稽核 | 抽樣型決策卡（例：H4 抽 3 段「研究者還在問」，每段只答可以／要改） | `decisions.yaml` 的 `kind: sample` |
| 更新維護 | 10 依賴追蹤 | 明示連結（卡片 `used_in`）＋參數組連結＋數字反查 | `foundry impact <卡號>`、`foundry/deps.py` |
| | 11 定期更新 | 依保存期限（長 36／中 12／短 3 個月）排到期清單；短期卡只查最近一季並連對手一起查；每月查 arXiv、自動開待辦 | `foundry due`、`.github/workflows/monthly.yml`、`hall.yaml` 的 `watch`、`arxiv` |
| | 12 錯誤回流 | 錯一次，多一條檢查：每個錯誤留「錯的／改好的」寫法，自動變成測試；卡片的禁用寫法全館生效 | `rules/regressions.yaml`、`tests/test_regressions.py`、卡片 `forbidden` |
| | 13 發布與退版 | 發布前關卡全過；已計分的題目凍結（改到要明寫 unfreeze）；每版存頁面快照，一鍵退回上一版 | `foundry release`、`foundry rollback`、`releases/` |

## 專家作答頁：判準卡與決策卡

兩種卡，同一個作答頁（開場寫目的、請專家配合的三件事、能達到什麼，再一張一張答，最後彙整）：

| | 判準卡（校準卡） | 決策卡 |
|---|---|---|
| 問什麼 | 一類內容的判斷標準（教學數值放大幾倍可以、動詞要多強） | 一個項目怎麼處理（u3 的 0.5 μW 要不要改） |
| 什麼時候送 | Agent 沒把握、影響大、還沒有判例；Agent 和 Gemini 一致又有把握的不送 | 程式和另一個模型都解不了的爭議 |
| 卡上有什麼 | Agent 的判斷＋把握（高／中／低） | Agent 的建議選項＋理由、這張卡擋住幾題 |
| 題型 | 三選一、找門檻、二選一、確認規則、看變動 | 選一個、逐段抽查 |
| 回答變成什麼 | 規則（`rules/calibrated.yaml`）、判例（`rules/precedents.yaml`）、教學值審查紀錄；套用到全館 | 寫回 `decisions.yaml`，開變更單、重驗蓋到的題目 |
| 量什麼 | 真人秒數＋Agent 和專家的一致率（依類別決定放權） | 真人秒數 |
| 資料 | `batches/<批次>.yaml` | `halls/<館>/decisions.yaml`（程式自動組成 `decide-<館>`） |

一張判準卡可以順便結掉決策卡：第 1 批的 c1（教學數值放大幾倍）答完，量子館 H1 就照答案結案，不再另外問。

```bash
python -m foundry expert build                    # 還沒回覆的判準卡批次＋各館待決定的決策卡
python -m foundry expert build calib-001          # 指定批次；decide-quantum 是量子館的決策卡
python -m foundry expert link calib-001 <slug>    # 發布後把 artifact 記回批次檔，之後重產更新同一個連結
python -m foundry expert import calib-001 回覆.json --by 林教授
python -m foundry expert stats                    # 各類別的一致率與放權狀態
```

- **連結**：`build` 產生 `index.html` 和 `publish.json`（標題、要宣告的資料庫規則、已發布的 slug 與網址）。
  發布是 agent 的步驟：用 `publish_files` 發布、`declare_capabilities` 宣告資料庫，再 `expert link` 記下 slug；
  網址由 slug 算出來（base58）。分享給專家（含 `?sk=` 的分享連結）要由擁有者在 claude.ai 分享。
- **讓專家直接存回答**：用 email 邀請專家，權限給「可互動（Contributor）」；選單沒有的話給「編輯者」。
  公開連結進來的外部訪客、Viewer、Commenter 在資料庫只有「檢視」層級，平台規定檢視層級不能寫（規則也放不寬）。
  頁面一打開就用 `user.can("data.write")` 判斷：沒登入、或只能檢視時，開場最上方直接說明，專家照常作答、答完按「複製全部回答」。
  （2026-12-12 實測：檢視層級寫入被擋、可互動層級寫得進自己那份、寫別人那份被擋。）
- **回覆**：每位專家的作答存在 artifact 資料庫的 `answers/<使用者 id>`，只有自己和擁有者讀得到，專家之間互相看不到；中途離開回來接著答。
  回收：`db_list`（collection＝answers，as_file）存成檔案 → `foundry expert import <批次> <檔案>`；一批只有一份作答時，回覆者預設是批次檔的 `expert`。
  也接受頁面「複製全部回答」的文字（最後一行 `FOUNDRY-REPLY` 給程式讀）。
- **新的一批**：照 `batches/calib-001.yaml` 開頭的欄位說明寫一個新檔（例如 `calib-002.yaml`，`expert:` 寫專家），
  `foundry expert build calib-002` → 發布 → `foundry expert link calib-002 <slug>` → 在 claude.ai 用 email 邀請專家。
- **回答怎麼生效**：找門檻的答案寫成 `R-teaching-ratio`，前提檢查（P1）改用專家的門檻；情境寫明理由（`teaching.yaml` 的 `reason`）
  而專家說寫了理由就可以時放行。教學值卡寫回 `reviewed`；「要改」照卡上的 `change` 開變更單；重匯入不會重複開單。
- **放權**：`rules/calibration.yaml` 的類別與條件（事實與歷史、教學數值要連續兩批一致 ≥ 90%；前沿判斷、工作實況不放權）。
- 目前的連結：第 1 批判準卡 https://claude.ai/artifact/KBp173f1XEWWSYDXaBJJ61（手工版，程式可重產同一份）；
  量子館決策卡 https://claude.ai/artifact/HXXH34giLDs5TqbQeJsiJM。

所有內容修改都走變更單（`foundry change propose｜apply｜export`）：格式和 artifact 的 `edit_version` 一樣，
同一張單可以改 Git 裡的頁面（自動重抽、重跑關卡），也可以匯出給 agent 發布到線上的 artifact。

## 第一次跑的結果（2026-12-12，用試跑後的版本）

| | 半導體館 | 量子館 |
|---|---|---|
| 重算的文字算式／公式重算的量 | 198／132 | 184／91 |
| 算錯、和頁面不一致 | 0 | 0 |
| 必過關卡擋下（block） | 0 | 0 |
| 待處理（warn） | 67 | 77 |
| 檢查單位 | 266 | 263（試跑人工算 254） |
| 送審 | 42（15.8%） | 63（24.0%） |
| 其中直接給專家 | 0 | 20 個單位，合成 3 張決策卡（H1、H2、H4） |

- 已知問題都抓到：0.5 μW 比公開量測高 20 到 38 倍（P1，H1）、職缺句「目前」（C2，H2）、k₁ 取 0.3 和 ASML 8 nm 規格差 8%（R3，已寫明教學值，放行）、市場報告沒有原句（I2）。
- 試跑「修改與待辦」裡改過的錯（「接近一毫秒」「鉭、藍寶石」「世界上最大的超級電腦」「目前對付這些缺陷」等）和半導體館的錯誤紀錄，共 15 條，全部寫成回歸測試：錯的寫法被抓、改好的放行。
- 注入錯誤測試：在真內容裡把 159 μs 改成 195 μs、把頁面參數算錯 10%、拿掉「k₁ 取 0.3」的聲明、塞進禁用寫法，關卡都會擋下。
- 這一輪修掉的抽取錯誤：隔天驗收題原本用學習參數組去算，題幹和答案對不上；現在照頁面用各自的參數組（`U.params(P.set)`）。

## 還沒做、或沒驗證的

- **獨立重查用 Gemini 3.8 Flash＋上網查證**（2026-12-12 起，金鑰的專案已開付費）：模型自己搜尋（google_search）、讀起草者列的網址（url_context），每包約 30 秒。
  `rules/recheck.yaml` 的 `tools` 改成 `[]` 就不上網，事實卡改問「說法和原句是否一致＋依自己所知」。
  不上網會出錯：同一題問 Willow 碼距 7 用幾顆，不上網答 97（理論值），上網讀論文答 101（含 4 顆洩漏消除位元），後者才對。
  免費層級每個模型每天只有 20 次、也不能上網；遇到每日額度用完，程式直接停，沒送的包隔天用 `foundry recheck <館> --retry <結果檔>` 補。
- **Gemini 金鑰放哪裡**（不要寫進 repo）：
  - GitHub 月排程：repo 的 Settings → Secrets and variables → Actions，新增 `GEMINI_API_KEY`。
  - Claude 雲端環境：環境設定的「網路密鑰」（Network secrets）存一筆，主機 `generativelanguage.googleapis.com`、標頭 `x-goog-api-key`、不加前綴；
    再加一個環境變數 `GEMINI_API_KEY=proxy`（佔位字，不是金鑰），送出時 proxy 會換成真的金鑰。之後每個新 session 都能直接跑。
- **真人時間還沒量**：作答頁會計時，等林教授回覆第 1 批判準卡與決策卡才有數字；量滿 5 筆後，開場的「約幾分鐘」改用實測中位數。
- **來源快照**：這個環境連不到大部分網站，沒有存來源網頁的快照；月排程會在 GitHub Actions 上查 arXiv。
- **來源分級是用規則猜的**（`foundry/sources.py`）；卡片可以用 `tiers` 欄位直接寫。
- 圖解與影音（環節 4）、互動圖讀數、領綱代碼、九大原則符合度，都還沒接。
- AI、太空、機器人三館只有每日一猜，沒有事實卡，所以帶年份的說法都被標成 C9（待建卡）。

## 加一個新館

1. `foundry.yaml` 加頁面與館；`halls/<館>/hall.yaml` 寫代碼、名稱、要追的對手與 arXiv 查詢。
2. `foundry extract` 抽內容，`foundry import-cards <館>` 匯入事實卡（或直接寫 YAML）。
3. 有計算的單元寫 `formulas.yaml`（另寫一份公式重算頁面參數組），教學值寫 `teaching.yaml`（附參考範圍）。
4. `foundry gate` 看結果；誤報改 `rules/research.yaml` 的豁免，不要改程式。

## 檔案

```
foundry.yaml              全域設定：五館、原型頁面
rules/                    良率規則：research（研究規範的機器版）、triage（分流表）、recheck、regressions（錯誤回流）
halls/<館>/               hall.yaml、cards/（事實卡）、content/（內容快照）、formulas.yaml、teaching.yaml、decisions.yaml
sources/prototypes/       原型頁面原始檔（內容的唯一來源）
data/sheets/              試跑試算表的原始匯出（出處紀錄）
foundry/                  程式；checks/ 是必過關卡
templates/                決策卡頁與產線報告
tests/                    回歸、注入錯誤、真內容、維護流程、抽取一致性
.github/workflows/        gate（每次推送）、monthly（每月 1 日）
```
