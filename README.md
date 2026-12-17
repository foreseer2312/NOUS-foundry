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
python -m foundry quality check   # 學習品質：程式先查（提點洩答、示範沒換數字、驗收和主線同答案、時間、語氣……）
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
  規則卡答「要改」記成 `revise_by`（不記成確認）。2026-12-15 代答（暫定）照 c2 的改寫先用比較嚴的條文（`reason_needs_check`）：
  超過門檻時，理由還要附 `reason_check`（程式算出理由造得出幾倍），扣掉後要回到門檻內才放行；外部專家確認原條文時，改寫會被蓋掉。
- **放權**：`rules/calibration.yaml` 的類別與條件（事實與歷史、教學數值要連續兩批一致 ≥ 90%；前沿判斷、工作實況不放權）。
- **決策卡的版面比照判準卡**：上方寫在哪一館、哪個單元、哪一段，標題用頁面上的那句話；重查卡分成「頁面上的原文」（重查的是一道題時，整題連選項、正解、說明排出來）、
  「重查的意見」、「建議改成」（刪掉的字畫線、新加的字標色）、「看來源原句」（收合）；選項附一行「選了會怎樣」，沒有建議改寫時不給「照建議改」。
  給專家看的文字不出現內部代號（A3 改稱 Agent、規範編號拿掉）。
- 目前的連結：第 1 批判準卡 https://claude.ai/artifact/KBp173f1XEWWSYDXaBJJ61（手工版，程式可重產同一份）；
  量子館決策卡 https://claude.ai/artifact/HXXH34giLDs5TqbQeJsiJM；半導體館決策卡 https://claude.ai/artifact/RK7CBpeLGNUEYEuypMRSAp。

### 內測期：模擬專家先答，MVP 再交外部專家

內測期林教授等外部專家還不參與。要驗的是流程（卡看不看得懂、回答能不能正確寫回、變更單與重驗、統計），
不是專家判斷，所以先由兩個不同家的模型當模擬專家，把整條流程跑通。

回答的人分三層（`rules/calibration.yaml` 的 `tiers`）：

| | 誰 | 算放權 | 記真人時間 | 產生的判例、規則、決定、變更單 |
|---|---|---|---|---|
| 模擬專家 | `sim:claude`（Agent（科學領域專家））、`sim:gemini`；三方一致的套用記成 `sim:panel` | 否 | 否 | 暫定 |
| 內部 | `names` 列的人（敬欽） | 否 | 是 | 暫定 |
| 外部專家 | 其他人（林教授、工程師） | 是 | 是 | 正式；會蓋過暫定的，暫定的不會蓋過它 |

```bash
python -m foundry expert sim export                    # 盲答包 sim/<批次>/packet.md：拿掉產線建議、Agent 的判斷與預測
GEMINI_API_KEY=… python -m foundry expert sim gemini   # 模擬專家 B：每張卡送 Gemini（上網查證）→ sim/<批次>/gemini.json
# 模擬專家 A：另開 Claude 工作階段，以科學領域專家身分只讀 packet.md 作答 → sim/<批次>/claude.json
python -m foundry expert sim panel                     # 三方比對；一致的套用（暫定），其他的組成內部裁決頁
python -m foundry expert build internal-001            # 內部裁決頁（看得到兩位模擬專家各自的答案與引的原句）
python -m foundry expert import internal-001 回覆.json --by 敬欽
python -m foundry expert stats                         # 放權只看外部專家；模擬專家、內部另列和 Agent、和外部專家的一致率
python -m foundry expert provisional                   # 暫定的判例、規則、決策卡、變更單
```

- **盲答**：模擬專家看不到頁面上的「建議」、Agent 的判斷與把握、預測答案、看變動卡每句底下 Agent 的意見；
  看得到卡上的證據、重查的意見與建議改寫（那是要裁決的內容）、相關事實卡的原句與網址。每個回答要引一句原句，引不出來就答不確定。
- **為什麼要兩家**：決策卡多半是「Claude 起草、Gemini 重查挑錯」的爭點，只讓一家判都會偏向自己。
  兩家各自作答，再和產線的建議比：判準卡比 Agent 的預測，決策卡比頁面上的建議；獨立重查卡沒有建議，兩家一致就算。
- **套用**：三方一致的以 `sim:panel` 套用：判例、規則（`provisional`）、決策卡結案、變更單都記下層級。
  其他的（兩家不一致、有人不確定、兩家一致但和產線建議不同）寫成 `batches/internal-<編號>.yaml`，交內部裁決；
  內部也拿不準就答不確定，留給 MVP 的外部專家。借來的卡，判例與一致率記回原批。
- **MVP 時**：`foundry expert provisional --reopen` 把模擬與內部決定的決策卡放回待決定（原本的決定收在 `provisional`），
  外部專家照常盲答第 1 批判準卡與各館決策卡；`expert stats` 依類別算「模擬專家和外部專家一致多少」：
  一致率高的類別之後由模擬專家先答、專家抽查；低的類別維持專家答。外部專家的答案和暫定的不同時，照變更單的退版流程改回。

#### 第一輪模擬（2026-12-14）

42 張卡：第 1 批判準卡 10 張、量子館決策卡 21 張（H1 跟著判準卡 c1 決定，不另答）、半導體館決策卡 11 張。

| 批次 | 卡數 | 一致、暫定套用 | 兩家不一致 | 有人不確定 | 兩家一致但和產線建議不同 |
|---|---|---|---|---|---|
| 第 1 批判準卡 | 10 | 6 | 2 | 0 | 2（c2、c9） |
| 量子館決策卡 | 21 | 11 | 7 | 3 | — |
| 半導體館決策卡 | 11 | 7 | 3 | 1 | — |
| 合計 | 42 | 24 | 12 | 4 | 2 |

- **套用了什麼（全部標暫定）**：6 則判例、1 條規則（教學數值沒寫理由時最多放大到 3 倍，寫明理由可以更大）、量子館 H1、
  4 張變更單（量子 R15、R16，半導體 R2、R8），兩館關卡 block 0，線上原型已同步。
- **交內部裁決**：18 張，`batches/internal-001.yaml`，作答頁看得到兩位模擬專家各自的答案與理由。
- **限制**：這一輪的網路只放行少數網站，模擬專家 A 引的原句多半來自搜尋摘要，不是第一手全文；
  模擬專家 A 和起草產線同一家模型，獨立性有限，靠模擬專家 B（Gemini）補。兩家一致不等於對，所以只算暫定。

所有內容修改都走變更單（`foundry change propose｜apply｜export`）：格式和 artifact 的 `edit_version` 一樣，
同一張單可以改 Git 裡的頁面（自動重抽、重跑關卡），也可以匯出給 agent 發布到線上的 artifact。

## 學習品質：A3 審查，疑問累積就找 A2、A6 精進

正確性之外，另一條線審「學得好不好」。標準在 `rules/learning_quality.yaml`（成熟度：假設），
由 A6、A2、A3 一起起草。v0.3 共 29 條，分七層：單元弧線、講解、題目、提點、互動、每日一猜、語氣。每條都標明適用範圍（`applies`）：職業案例單元、每日一猜，或兩者。
每條寫明「設計時問」、合格長什麼樣、館內真實的壞例與好例、誰判（程式或 A3）、等級（擋／改／建議）、誰負責精進。

三層，便宜的先跑：

| 層 | 誰 | 判什麼 | 指令 |
|---|---|---|---|
| 1 程式 | `foundry/quality.py` | 判得穩的：提點算出答案、示範沒換數字或接著本題的中間結果算、驗收和主線同答案、缺口預測用了選擇題、長句、負面詞、沒有說明（進階延伸的逐步題也算）、正解特別長、盲答歧義 | `foundry quality check` |
| 2 A3 | Gemini 依 A3 的審查規格 | 要判斷的：先試後講有沒有一個「咦」、誘答是不是真迷思、示範有沒有替他想完、決定是不是真的取捨、收尾有沒有回到問題 | `foundry quality review <館>` → `import` |
| 3 學生資料 | A1＋A2 | 誘答被選比例、看提示率、隔天驗收通過率（上線後；觸發條件 R5） | 還沒接 |

- **A3 每個單元獨立審兩次**（`reviewer.passes`）：兩次都提出的才進待改（`status: open`），只出現一次的進待確認（`unconfirmed`），
  之後的審查再提出就升成待改。同一單元兩次審查抓到的不完全一樣，這是 A3 本身的不穩定，不讓它直接變成別人的工作。
- **只重審改過的**：每個單元記下內容與標準版本的雜湊（`quality/runs.jsonl`），沒變的下次略過；要全部重審加 `--all`。
- **A3 判不了就寫疑問**（不確定／標準沒涵蓋／標準衝突／例外合理），記在 `quality/doubts.jsonl`。
- **疑問累積到門檻，自動開精進單**（`quality/refine/RF-*.yaml`）給該層的負責人：
  R1 同一條標準 ≥3 則；R2 疑問／套用 ≥ 0.2（套用 ≥10 次才算）；R3「標準沒涵蓋」≥3 則（可能要新增標準）；R4 A3 判的被推翻 ≥ 30%。
  同一處的同一則疑問只算一次；同一條標準已有未結的單，新疑問併進去，不另開。
  每月排程把新開的精進單開成 GitHub issue，審查紀錄（`quality/`）直接提交回 main，疑問跨月累積。
- **決定不處理的標準**列在 `refine.ignore`（目前：LQ-U7 一次十分鐘）：程式不報、不送 A3、疑問不開單。
- **A2、A6 處理精進單**：改寫判準、拆成兩條、新增標準，或維持並寫明例外；判準改變換小版號，受影響的單元下次自動重審。
- **抽查 A3**：`foundry quality judge <館> accept|reject --ids … --by … --why …`；推翻比例到門檻（R4）就開精進單。
  處理完精進單用 `foundry quality close <單號> <決定> --by A6,A2 --why …` 結案。
- 標準在「實測通過」以前**只開建議、不擋發布**；A3 的判斷不放進給林教授、高層或團隊看的報告頁面。

第一輪（2026-12-12，五館；量子、半導體各 9 個案例單元＋每日一猜；每單元審兩次，共 46 次；v0.2 重審每日一猜另 10 次）：

| | 結果 |
|---|---|
| 程式 | 擋 4（提點算出的就是答案）、改 9（示範沒換數字，或接著本題的中間結果算） |
| A3 | 兩次都提出 50 個、只出現一次 151 個；抽查 LQ-Q5 的 15 個，推翻 14 個（A3 不知道數量級按鈕、兩格輸入、±10% 容許誤差：審查包已補） |
| 精進單 | 開 8 張，全數結案：每日一猜另立適用範圍（升 v0.2，新增 LQ-D1、LQ-D2）；LQ-Q5 兩張（改審查包，標準不改）；LQ-H1 一張（假警報：A3 把同意寫成疑問）；其餘四張 12-13 結案（升 v0.3，見第二輪） |
| 驗證 | v0.2 重審五館每日一猜：「標準沒涵蓋」從每館都有降到 0；D2 抓到半導體館 g22（導線用什麼金屬，選項放了「鐵」，卻沒放說明裡講的「鋁」） |

第二輪（2026-12-13，v0.3；量子、半導體補說明後各 10 個單元重審兩次，另三館每日一猜重審）：

| | 結果 |
|---|---|
| 四張精進單 | LQ-U7 十分鐘：不處理（`refine.ignore`）；LQ-U2：計算機有鍵、題目給的 ln、e^x、三角函數、√ 與單元直接給的公式不算超出地板；LQ-Q6：進階延伸逐步題也要說明；三則標準沒涵蓋：只新增 LQ-I5 缺口預測用填充或簡答 |
| 變更單 | 共 12 張、都已同步線上原型：第一輪的「擋」7 張（含 1 張修正單；CR-QC-0001..0004、CR-SEMI-0001..0003）；兩館進階延伸 80 題補說明（CR-QC-0005、CR-SEMI-0004）；新說明用了事實卡禁用寫法「顆原子」，關卡擋下，改掉（CR-SEMI-0005）；14 處「看示範」換一組數字（CR-QC-0006、CR-SEMI-0006） |
| 程式 | 擋 0。重審時量子改 2、半導體改 14，多半是「看示範」用了本題的數字或算到一半的結果（程式從說明讀出中間結果，進階延伸逐步題補上說明後，原本就有的 7 個才看得到）；14 處都改成另一組數字示範後，剩半導體改 2（每日一猜正解比其他選項長、缺口型開場的判斷表格沒有說明）、建議 4 |
| A3 | 量子兩次都提出 15 個、只出現一次 67 個；半導體 22 個、58 個；疑問 3 則 |
| 精進單 | 新開 1 張 LQ-I5：A3 把「講解前先猜」（選擇題）當成缺口預測。照「只設缺口預測」的決定，合格條件補寫範圍、審查包標出 guess 不在這條，結案 |

- 要改用 Claude 當 A3：`foundry quality review <館> --provider manual` 匯出審查包，由 Claude 工作階段以 A3 身分填 `response`，再 `import`。

## 知識圖譜產線：學習點、先備、工具

第二條線，照《知識圖譜產線 細部流程架構》。內容線管「說的對不對」，這條線管「學生要先會什麼」：
從原型頁面的驗收題長出學習點，畫先備、工具、起點邊，程式檢查後交另一家模型獨立重建、逐條比對；
兩家不一致、規則庫也沒有判例的邊才送判準卡；答過的判例累積成規則，一樣的情形下次照規則走。

| 節點 | 代號 | 放哪裡 |
|---|---|---|
| 學習點（概念點或能力指標） | `LP-館別-單元序-流水號`，例 `LP-QC-0502`（單元序用頁面上的單元編號） | `halls/<館>/graph/LP-*.yaml` |
| 工具（跨館共用） | `TL-0001`…；各館的 T1、T5 名稱一樣就合併成同一個代號，別名記下各頁的代碼 | `graph/tools/` |
| 起點（高一生本來就會的） | `ST-0001`…；附課綱代碼與年級 | `graph/starts/`、`country/tw.yaml` |
| 骨幹 | 五個原理 `PR-01..05`、四種思考方式 `WY-01..04` | `graph/backbone.yaml` |

邊：先備（硬：不會它這題做不出來／軟：會了比較順）、用到工具、從起點出發；每條邊記來源（起草、重建、判準、學生資料、規則 GR-xx）與可信度。
年級與課綱放國家設定檔 `country/<國>.yaml`，換國家只換這一層；程度地板預設高一（`rules/graph.yaml` 的 `floor`）。
和地板比有兩級：`grade` 大於地板＝超出；各校排法不同（`grade_max` 大於地板）或課綱條文沒有、只在手冊或教科書（`in_curriculum: partial`）＝不保證。量子館用到的工具已核對（`verified: true`，`verified_by` 記查證方法：搜尋引文，PDF 沒有逐字開）。

```bash
python -m foundry graph tools                   # 從各館頁面的工具表同步工具節點，列跨館合併建議（名稱相似或共用公式，例：E=hf）
python -m foundry graph starts --hall quantum   # 每個單元的開場題 → 起點節點
python -m foundry graph check --hall quantum -v # 程式檢查（有 block 回傳 1）
python -m foundry graph gaps --hall quantum     # 硬先備鏈上超出程度地板（超出）或地板的學生不一定學過（不保證）的工具、起點；標出頁面有沒有當場補
python -m foundry graph rebuild --hall quantum  # 另一家模型（Gemini，不上網）看單元原文，獨立畫邊；看不到起草的邊
python -m foundry graph snapshot --hall quantum # 判準前存一份起草的邊（試點報告用）
python -m foundry graph compare --hall quantum  # 逐條比對並分流：自動通過／照規則／規則待確認／送判準／已判準
python -m foundry expert sim export graph-001 graph-002          # 判準卡盲答包，給兩家模擬專家
python -m foundry graph panel graph-001 graph-002 --hall quantum --internal  # 兩家答案一致的暫定套用，其他交內部裁決
python -m foundry graph propose --hall quantum  # proposals.yaml 裡待判準的邊 → 下一批判準卡（卡上不標哪個看法是現狀）
python -m foundry graph settle --hall quantum   # 兩家一致的邊標可信度中；暫定或確認的規則落到節點
python -m foundry graph report graph-001 graph-002 --hall quantum --json graph/runs/quantum/report.json
python -m foundry graph spec --hall quantum     # 補出貨規格的起草包：每個單元一份（格式、規則、學習點、驗收題、事實卡數字、教學值、原文）
python -m foundry graph solve --hall quantum    # 量測題盲解包（拿掉正解、算式、說明、誘答標註），給另一家模型解
python -m foundry graph solve --hall quantum --file graph/runs/quantum/solve/answers-<日期>.json  # 對正解：選錯、差超過 10%、說題目有問題的列出來
python -m foundry graph toolcheck --hall quantum # 每個單元的工具檢查，從圖譜算兩層：進單元前檢查（硬用到的工具＋它們要的工具）、順手複習（只軟用到的工具）
python -m foundry graph export --hall quantum --json out.json # 學習引擎讀的圖譜：學習點、工具、起點、量測題，每條邊標引擎怎麼用（擋／建議／排序／確認／不用）
```

工具檢查分兩層之後（頁面的單元有 `review`），G6 會擋硬用到卻沒列的工具，提醒「列在檢查卻沒有硬用到」的工具與「順手複習卻沒有軟用到」的工具；驗收題文字用到順手複習的工具只記 info，要確認題目把那一步的值給了。同一件工具在不同館寫法不同時，別名可以帶自己的 `needs`（例：半導體館的光子能量寫 E = hc／λ，要先會波速 c = fλ；量子館不用）。

| 程式檢查 | 查什麼 |
|---|---|
| G0 代號 | 格式、懸空的邊 |
| G1 循環 | 先備不能繞回自己 |
| G2 孤兒 | 每個學習點至少接到起點、工具或別的學習點 |
| G3 出貨規格 | 名稱寫成做得到的事、類型、量測題易中難、迷思、驗收題、程度地板、出處；只有一版驗收題的列為提示 |
| G4 程度地板 | 硬鏈上超出地板、頁面又沒當場教＝擋；地板的學生不一定學過（看學校排法或教科書）、頁面又沒當場教＝提醒 |
| G5 深度 | 硬先備鏈最長幾步（暫定 4） |
| G6 工具 | 硬用到的工具沒列在單元的工具檢查＝擋；列了沒用到、驗收題字面用到卻沒列＝提示 |
| G7 重複 | 名稱太像、代號不同（暫定 0.72） |
| G8 驗收題歸屬 | 一題驗收題只屬於一個學習點 |
| G9 順序 | 先備不能在後面的單元 |
| G10 兩輪 | 同一個目標，兩輪驗收題用到的工具不一樣 |
| G11 量測題 | 易中難各一；數字都要有來源（事實卡的 numbers、教學值、頁面參數、情境）；答案用程式算（`calc`，換成題目的單位比，差 2% 內）；錯的選項和正解差 15% 以上；不提示；和驗收題太像（0.75）擋 |
| G12 迷思 | 每個錯的選項標迷思代號或「算錯」；迷思沒對到任何誘答提醒 |
| G13 量到別的能力 | 字數（易 90、中 120、難 150）與算式步數（2、4、6）超過提醒；用到沒連、又超出地板的工具擋 |
| G14 起點題 | 起點只確認：正解的數字題幹裡就有（照抄就答對），擋 |

- **誰判什麼**（`rules/graph.yaml` 的 `judges`）：依賴（硬／軟／沒有）給領域專家；顆粒度、學習順序、起點給 LXA。
  一類判準卡連續 2 批和專家一致率 ≥ 90%，那一類就放權給規則（`delegate`）；先放依賴，顆粒度與順序等學生資料能驗證後再放。
- **規則庫** `rules/graph_rules.yaml`：候選 → 暫定（模擬或內部同意）→ 確認（外部專家同意）；退回的附改寫意見。
  候選規則蓋得到的邊不另外出卡，歸到那張規則卡。答過「沒有」的邊記在節點的 `rejected`，下次比對不再送審。
  兩位模擬專家一致、但和暫定或確認的規則判得不一樣時，不自動套用，送內部裁決（規則可能有漏洞）。
- 不同意見照內容線的模擬流程走（`sim/<批次>/`：Claude、Gemini 盲答 → panel → 內部裁決），標暫定，等外部專家。
- `graph check` 已接 CI（量子館）：45 個學習點的量測題、迷思、量到別的能力檢查補齊後，G3、G11–G13 沒有 block。
- **出貨規格怎麼補**：`graph spec` 出起草包 → A3（agent）照包寫 `measure`、`misconceptions`、`measures_other`，跑 `graph check` 修到沒有 block → `graph solve` 出盲解包，另一家模型看不到正解自己解 → `graph solve --file` 對答案，對不上或說題目有問題的回頭改；改過的題要重解。填數字的題把常見錯解寫在 `traps`：錯解落在頁面的 ±10% 內會擋，用 `tol` 收緊（只能收緊，要寫 `tol_why`，判分也照它）。起草時發現的邊（例：該連沒連的工具）不直接改，記在 `halls/<館>/graph/proposals.yaml`，下一批判準卡出卡。

量子館試點（2026-12-15，步驟 1–5；步驟 6 接學習引擎、7 重跑 sim100 在 Fab）：

| 指標 | 結果 |
|---|---|
| 學習點 | 45 個（概念點 14、能力指標 31）；另 7 件事目標寫了、驗收沒驗，不成點（`missing.yaml`；第 6 件是代答的模擬專家找到的，第 7 件是代答的內部裁決找到的：u6 的兩版驗收題都直接給碼距，沒考到「估得出碼距要加到多大」）；9 個目標兩輪驗收考的是不同的事，各拆成 2 點 |
| 工具、起點 | 工具 11 個（量子 7、半導體 7，3 個跨館合併）；起點 9 個 |
| **缺口重現** | **dB（TL-0007）與 e 的次方（TL-0005）都標出來了**：起草 7 個學習點、Gemini 獨立重建 4 個，兩家都抓到。2026-12-15 核對 108 課綱後分兩級：e 在數B（高二）才教＝**超出**；分貝課綱條文沒有、數學手冊建議在高一常用對數（N-10-4）當例子＝**不保證**。核對時多抓到 E = hf（必修物理排高一或高二，各校不同）＝不保證，6 個學習點。頁面都有當場補的工具卡，所以 G4 不擋 |
| 邊一致率 | 117 條邊，起草和重建一致 55 條（47%）：強度不同 15、只有起草 33、只有重建 14 |
| 送判準比例 | 判準前：送判準 16 條（13.7%）、候選規則蓋得到 46 條、自動通過 55 條。三批判準卡與內部裁決落地後：119 條邊，一致 70 條（59%），送判準 9 條（7.6%），已判準 14、照規則 7（GR-03）、規則待確認 19（候選 GR-08、09、10）。比上一版的 3.4% 高：GR-02 退回、改寫成 GR-09 後，同一單元的起點邊不再照規則走，8 條改送判準；從嚴，寧可多送 |
| 判準卡 | 3 批 39 張（graph-003 是起草量測題時提的 7 條邊），預估 37 分鐘；兩位模擬專家各自盲答，一致的暫定套用；兩位一致、但和暫定規則衝突的不自動套用，改送內部裁決。內部裁決 3 批（`internal-001` 18 張、`002` 14 張、`003` 4 張）由 Claude 照「嚴格」代答 |
| 規則套用 | 14 條。GR-03 暫定，但 `internal-003` 判它的偵測和條文矛盾（只看到 μW 就記硬），整句改寫成 GR-14，照它記硬的 0302、0403、0404 待重判；GR-01、02、04、05、06、07 退回，改寫成候選 GR-08–13。照規則落地、規則後來退回的邊標「規則退回」，不刪，等新規則確認。候選規則下一批（graph-004）出卡 |
| 出貨規格 | 45 個學習點 × 易中難共 135 題量測題、迷思、量到別的能力檢查；程式檢查 G3、G11–G13 沒有 block。盲解第 1 輪 135 題和正解一致，17 題說題目有問題，改 7 題、留 10 題。第 2 輪：內部裁決改寫 2 題（0503 難題不必換單位、0605 中題改考處置判斷），連同第 1 輪改過的 7 題重解，每輪換一個新的解題者，修到沒有新問題：再改 5 題，0303 中題判分收緊到 ±3%（常見錯解只差 6%），135 題全部一致（`graph/runs/quantum/solve/`）。出題和盲解都是 Claude，一致率可能偏高，Gemini 恢復後重跑。起草時提的 6 條邊記在 `proposals.yaml` |
| sim100 改善 | 等 Fab |

- 模擬作答時 Gemini 的預付額度用完（HTTP 402），graph-002 的 5 張規則卡由 Claude 代 Gemini 盲答補上 B（`sim/graph-002/standin.json`），一致的只算暫定。
- 兩批借來的卡代號撞名（兩批都有 r2）時，內部裁決頁改用「批次:代號」；匯入時圖譜的卡寫回節點、規則庫或 `halls/<館>/graph/decisions.yaml`。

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
  付費專案用的是預付額度：用完會回 HTTP 402（prepayment credits are depleted），要到 AI Studio 的專案帳務加值；加值後重跑同一個指令，只補沒答到的。
- **Gemini 暫停時由 Claude 代答**（2026-12-15 起，預付額度用完）：`rules/recheck.yaml` 的 `stand_in.active: true` 時，
  要叫 Gemini 的指令都改成匯出代答包，由另一個 Claude 工作階段填答再匯入：
  獨立重查 `foundry recheck <館>`（→ `recheck/<館>/<日期>-manual.jsonl`，填 `response` 後 `--judge`）、
  A3 審查 `foundry quality review <館>`（→ 填 `response` 後 `quality import`）、
  模擬專家 B `foundry expert sim gemini <批次>`（盲答 `packet.md`，寫到 `sim/<批次>/standin.json`；panel 只拿它補 Gemini 沒答到的卡）、
  圖譜重建 `foundry graph rebuild`（每單元的 prompt 寫進重建檔，代答填 `lps`）。
  代答的結果都標 `stand_in`，作答頁標「模擬專家 B（claude（代 Gemini））」，一致率另記 `sim:claude-b`。
  代答和起草是同一家模型，「另一家」的獨立性變弱：兩邊一致仍只算暫定。加值後把 `active` 改成 false，再重跑標了 `stand_in` 的部分。
- **內部裁決由 Claude 代答**（2026-12-15 起，測試期，本人沒空）：`rules/recheck.yaml` 的 `internal_proxy.active: true` 時，
  內部裁決頁改由 Claude 照本人的原則（`principle`，現在是「嚴格：選嚴謹、嚴格、周全的那個做法」）代答：
  `foundry expert sim proxy <批次> [--skip 本人答過的卡]` 出代答包（`sim/<批次>/proxy-packet.md`：卡、兩位模擬專家的答案、原則），
  另一個 Claude 工作階段寫 `sim/<批次>/proxy.json`，再加 `--file` 匯入。匯入走內部層（暫定），名字記成 `Claude（代敬欽・嚴格）`，
  不記作答時間（不是真人）；本人自己答過的卡不代答、不蓋過。「嚴格」落成五條：說法要有出處才算對、硬軟拿不準選硬、
  規則有漏洞就要改並寫出整句改寫、決策選最周全的做法、每張都寫理由。本人回來後可以照名字找出代答的，逐張改。
- **Gemini 金鑰放哪裡**（不要寫進 repo）：
  - GitHub 月排程：repo 的 Settings → Secrets and variables → Actions，新增 `GEMINI_API_KEY`。
  - Claude 雲端環境：環境設定的「網路密鑰」（Network secrets）存一筆，主機 `generativelanguage.googleapis.com`、標頭 `x-goog-api-key`、不加前綴；
    再加一個環境變數 `GEMINI_API_KEY=proxy`（佔位字，不是金鑰），送出時 proxy 會換成真的金鑰。之後每個新 session 都能直接跑。
- **真人時間還沒量**：作答頁會計時，等林教授回覆第 1 批判準卡與決策卡才有數字；量滿 5 筆後，開場的「約幾分鐘」改用實測中位數。
- **來源快照**：這個環境連不到大部分網站，沒有存來源網頁的快照；月排程會在 GitHub Actions 上查 arXiv。
- **來源分級是用規則猜的**（`foundry/sources.py`）；卡片可以用 `tiers` 欄位直接寫。
- 圖解與影音（環節 4）、互動圖讀數、領綱代碼，都還沒接；A3 只看得到互動元件的文字說明，看不到圖與動畫本身。
- AI、太空、機器人三館只有每日一猜，沒有事實卡，所以帶年份的說法都被標成 C9（待建卡）。

## 加一個新館

1. `foundry.yaml` 加頁面與館；`halls/<館>/hall.yaml` 寫代碼、名稱、要追的對手與 arXiv 查詢。
2. `foundry extract` 抽內容，`foundry import-cards <館>` 匯入事實卡（或直接寫 YAML）。頁面引用的私有檔（學習引擎、驗收題）不放公開 repo：抽取時設 `FOUNDRY_PROTO_ROOT` 指到原型工作目錄，`foundry.yaml` 的 `proto_dir` 寫這一頁在原型裡的資料夾；沒設的環境（例如 CI）不重抽，只核對內容快照的 sha256 和頁面原始檔一致。

**學習引擎讀的圖譜（`graph export`）**：嚴格用法。只有 conf 中的硬先備、硬工具邊能「擋」（決定先後、要先補完才往下）；暫定、低的硬邊，以及送判準中或規則被挑戰而待重判的邊，一律只「建議」先補、不擋；軟邊只排順序；起點邊只拿來確認；規則退回的邊照樣輸出、標「不用」，邊數和 `graph check` 對得上。量測題輸出時拿掉 `vars`、`calc` 等內部檢查欄位；原型把它們當不計分的練習題，不更新學習者模型。輸出記下 repo 的 commit，有未提交的改動時會註明。
3. 有計算的單元寫 `formulas.yaml`（另寫一份公式重算頁面參數組），教學值寫 `teaching.yaml`（附參考範圍）。
4. `foundry gate` 看結果；誤報改 `rules/research.yaml` 的豁免，不要改程式。

## 檔案

```
foundry.yaml              全域設定：五館、原型頁面
rules/                    良率規則：research（研究規範的機器版）、triage（分流表）、recheck、regressions（錯誤回流）、learning_quality（學習品質標準）
quality/                  學習品質：<館>/findings.yaml（問題）、doubts.jsonl（疑問）、runs.jsonl（審過什麼）、refine/（精進單）
halls/<館>/               hall.yaml、cards/（事實卡）、content/（內容快照）、formulas.yaml、teaching.yaml、decisions.yaml
sources/prototypes/       原型頁面原始檔（內容的唯一來源）
data/sheets/              試跑試算表的原始匯出（出處紀錄）
foundry/                  程式；checks/ 是必過關卡
templates/                決策卡頁與產線報告
tests/                    回歸、注入錯誤、真內容、維護流程、抽取一致性
.github/workflows/        gate（每次推送）、monthly（每月 1 日）
```
