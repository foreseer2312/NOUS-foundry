// node foundry/extract_runner.js <page.html> [G 字面值檔]：載入原型頁面，執行 extract.js，JSON 印到 stdout。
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
  await p.route('**/*', r => r.request().url().startsWith('http') ? r.abort() : r.continue());
  await p.goto('file://' + path.resolve(html));
  await p.waitForTimeout(500);
  let out = await p.evaluate(js);
  if (!out.kind && literalFile) {
    const lit = fs.readFileSync(literalFile, 'utf8');
    await p.evaluate(L => { window.G = (0, eval)('(' + L + ')'); }, lit);
    out = await p.evaluate(js);
  }
  out.page_errors = pageErrors;
  await b.close();
  process.stdout.write(JSON.stringify(out));
})().catch(e => { console.error(e); process.exit(1); });
