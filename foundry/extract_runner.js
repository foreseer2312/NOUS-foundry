// node foundry/extract_runner.js <page.html> [字面值檔：{ 名稱: 原始碼 } 的 JSON]：載入原型頁面，執行 extract.js，JSON 印到 stdout。
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
(async () => {
  const [html, literalFile] = process.argv.slice(2);
  const js = fs.readFileSync(path.join(__dirname, 'extract.js'), 'utf8');
  const b = await chromium.launch();
  const p = await b.newPage();
  const pageErrors = [];
  p.on('pageerror', e => pageErrors.push(String(e).slice(0, 200)));
  /* 頁面引用的私有檔（lib/ 學習引擎、qc/eu/ 驗收題）不進公開 repo：設了 FOUNDRY_PROTO_ROOT（原型工作目錄）與
     FOUNDRY_PROTO_DIR（這一頁在原型裡的資料夾，例如 qc），就從那裡讀；沒設就記成 missing，由 Python 端決定怎麼辦 */
  const missing = [], protoRoot = process.env.FOUNDRY_PROTO_ROOT, protoDir = process.env.FOUNDRY_PROTO_DIR || '';
  await p.route('**/*', r => {
    const url = r.request().url();
    if (url.startsWith('http')) return r.abort();
    if (!url.startsWith('file://')) return r.continue();
    const f = decodeURIComponent(new URL(url).pathname);
    if (fs.existsSync(f)) return r.continue();
    const rel = path.relative(path.dirname(path.resolve(html)), f);
    const alt = protoRoot ? path.join(protoRoot, protoDir, rel) : null;
    if (alt && fs.existsSync(alt)) return r.fulfill({ status: 200, contentType: f.endsWith('.css') ? 'text/css' : 'text/javascript', body: fs.readFileSync(alt) });
    if (f.endsWith('.js')) missing.push(rel);   // 圖片、樣式少了不影響抽取
    return r.abort();
  });
  await p.goto('file://' + path.resolve(html));
  await p.waitForTimeout(500);
  if (missing.length) { await b.close(); process.stdout.write(JSON.stringify({ missing, page_errors: pageErrors })); return; }
  let out = await p.evaluate(js);
  if (!out.kind && literalFile) {
    const lits = JSON.parse(fs.readFileSync(literalFile, 'utf8'));   // { 名稱: 原始碼字面值 }
    await p.evaluate(L => { for (const [k, v] of Object.entries(L)) window[k] = (0, eval)('(' + v + ')'); }, lits);
    out = await p.evaluate(js);
  }
  out.page_errors = pageErrors;
  await b.close();
  process.stdout.write(JSON.stringify(out));
})().catch(e => { console.error(e); process.exit(1); });
