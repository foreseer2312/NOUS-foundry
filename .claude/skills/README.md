# 這個資料夾的 skill

來自 obra/superpowers，直接放進 repo，所以每個工作階段（包括雲端）一開始就有，不用另外裝外掛。什麼時候用哪一個，見根目錄的 `CLAUDE.md`。

- 來源：https://github.com/obra/superpowers
- 版本：v7.1.0，commit 522986dabe61efd8bee711a6ffe30df679cf6195（2026-12-11）
- 收錄：上游 `skills/` 裡除了 `diagnosing-superpowers` 以外的 14 個 skill，內容沒有改。
- 沒收錄：
  - `diagnosing-superpowers`：分析 superpowers 本身出的問題、到上游開 issue 用的，跟寫程式無關。
  - 外掛的 SessionStart hook：它只是在開場時塞入 `using-superpowers` 的說明，這裡改由 `CLAUDE.md` 指引。
- 遙測：`brainstorming` 的視覺輔助頁預設會從作者網站載入 logo（帶版本號）。`.claude/settings.json` 設了 `SUPERPOWERS_DISABLE_TELEMETRY=1` 關掉。

## 更新

在 repo 根目錄執行，完成後把上面的版本和 commit 改成新的：

```bash
git clone --depth 1 https://github.com/obra/superpowers /tmp/superpowers
for s in $(ls /tmp/superpowers/skills); do
  [ "$s" = diagnosing-superpowers ] && continue
  rm -rf ".claude/skills/$s" && cp -a "/tmp/superpowers/skills/$s" .claude/skills/
done
```

## 授權

MIT License

Copyright (c) 2025 Jesse Vincent

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
