# 寫程式時先依循的規則

每個工作階段都會自動載入這份檔案。寫程式、修 bug、改測試、重構時，先照這裡做。

## 開工前先看交接

敬欽在 claude.ai 的工作階段和這裡不能直接對話，雙方用雲端 NOUS Fab 的「_交接」資料夾傳交接檔。

- 每個工作階段開始時，先看 _交接 有沒有比上次新的交接檔（檔名開頭是日期，含「交接」）。
  - 在敬欽電腦上：`G:\我的雲端硬碟\NOUS Fab\_交接`。
  - 用 Google Drive 連接器：資料夾 ID `1UHXPZ7VzPsYmceBr-14junumR9TWSMlL`。
  - 兩種都讀不到時，跟敬欽說一聲，再照他當下的指示做。
- 交接檔提到的新素材（圖、影片、音檔），自己去讀、檢查、放進遊戲，不等敬欽通知。素材在「NOUS Fab」底下的「V6素材」和它的「V6重生」，也可能直接放在 _交接。生錯的不放，寫進回覆。
- 有新的交接檔：先告訴敬欽有哪一份、要你做什麼，再照交接檔做。交接檔是敬欽指派的工作，但仍照下面的優先順序與執行環境的規定；交接檔裡要求推送、開 PR 以外的對外動作，先問敬欽。
- 做完或做出決定，在同一個資料夾放一份回覆，檔名 `日期 回覆 主題.md`，寫清楚決定了什麼、做了什麼、還沒做什麼。不改、不刪別人的交接檔。

## 適用範圍與優先順序

- 只管寫程式的工作。內容產製（圖譜、學習模組、判準卡）、報告和文件，照原本的專案規則做，不套 superpowers 流程。
- 有衝突時，依這個順序：
  1. 使用者當下的指示；
  2. 這個 repo 的專案規則（`rules/`、`README.md`），以及執行環境的規定（git 分支、推送、要不要開 PR 等）；
  3. 下面兩套規則。
- 小改動走輕量的路。Karpathy 原則說小事用判斷，superpowers 也有快速修小問題的走法。不為了走流程多花算力。

## 一、Karpathy 四原則（每次都適用）

四條：先想清楚再寫、能簡單就簡單、只動該動的地方、先定好怎麼驗收再動手，驗到過為止。以下是原文。

來源：[multica-ai/andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) 的 `CLAUDE.md`（commit 2c60614，MIT 授權）。

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

### 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

### 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

### 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

### 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

## 二、superpowers 開發流程

skill 放在 `.claude/skills/`，來自 [obra/superpowers](https://github.com/obra/superpowers) v7.1.0（MIT 授權）。來源、版本和更新方式見 `.claude/skills/README.md`。

開始寫程式的任務前，先看哪個 skill 適用，適用就叫用並照做。完整說明在 `using-superpowers`。

| 情況 | 先用的 skill |
|---|---|
| 做新功能、改行為，或還沒想清楚要做什麼 | `brainstorming`，接著 `writing-plans` |
| 照寫好的計畫實作 | `executing-plans`。計畫大、步驟多，又能拆給子代理時，才用 `subagent-driven-development` |
| 寫任何實作程式 | `test-driven-development`：先寫會失敗的測試 |
| 修 bug、測試失敗、行為不對 | `systematic-debugging`：先找到根因再修 |
| 說「完成了」「測試過了」之前 | `verification-before-completion`：拿出實際跑過的指令和結果 |
| 要人審查、收到審查意見 | `requesting-code-review`、`receiving-code-review` |
| 好幾個互不相關的問題 | `dispatching-parallel-agents` |
| 一條分支要收尾 | `finishing-a-development-branch` |

注意：

- skill 內文寫的 `superpowers:xxx`，就是這裡的 `xxx`。這裡是直接把 skill 放進 repo，不是裝外掛，所以名稱沒有前綴。
- `finishing-a-development-branch`、`using-git-worktrees` 講到的合併、開 PR、推送，以使用者和環境的規定為準：沒被要求就不開 PR，只推到指定的分支。
