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
python -m foundry decide build    # 產生給專家的決策卡頁 dist/decide/<館>.html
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
| | 8 專家仲裁 | 決策卡頁：30 秒看完、選一個；每張卡計時（量真人審一張卡要多久）；回覆寫回 Git 並觸發重驗 | `foundry decide build｜import`、`halls/<館>/decisions.yaml` |
| | 9 抽樣稽核 | 抽樣型決策卡（例：H4 抽 3 段「研究者還在問」，每段只答可以／要改） | `decisions.yaml` 的 `kind: sample` |
| 更新維護 | 10 依賴追蹤 | 明示連結（卡片 `used_in`）＋參數組連結＋數字反查 | `foundry impact <卡號>`、`foundry/deps.py` |
| | 11 定期更新 | 依保存期限（長 36／中 12／短 3 個月）排到期清單；短期卡只查最近一季並連對手一起查；每月查 arXiv、自動開待辦 | `foundry due`、`.github/workflows/monthly.yml`、`hall.yaml` 的 `watch`、`arxiv` |
| | 12 錯誤回流 | 錯一次，多一條檢查：每個錯誤留「錯的／改好的」寫法，自動變成測試；卡片的禁用寫法全館生效 | `rules/regressions.yaml`、`tests/test_regressions.py`、卡片 `forbidden` |
| | 13 發布與退版 | 發布前關卡全過；已計分的題目凍結（改到要明寫 unfreeze）；每版存頁面快照，一鍵退回上一版 | `foundry release`、`foundry rollback`、`releases/` |

決策卡頁可以直接發布成 claude.ai 的 artifact 給專家：選完會自動存進 artifact 的資料庫（每張卡一列，
`replies/<館>-<卡號>`，含選項與秒數）；把那幾列讀出來存成 JSON，`foundry decide import 回覆.json` 就寫回 Git。
專家要被邀請成可以互動的人（Contributor）才存得進去，否則頁面會請他複製回覆寄回。量子館的頁面記在 `halls/quantum/hall.yaml` 的 `decide_artifact`。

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

- **獨立重查沒有實際跑過**：沒有 Gemini 金鑰。程式、打包、判讀都測過（用假的回覆）；要跑請在 GitHub 設 `GEMINI_API_KEY`。
- **真人時間還沒量**：決策卡頁會計時，等林教授回覆 H1、H2、H4 才有數字。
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
