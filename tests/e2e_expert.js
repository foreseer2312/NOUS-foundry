// node tests/e2e_expert.js <作答頁.html> <暫存鍵>：像專家一樣把每張卡答完，印出頁面存的作答（給 test_expert.py 匯入）。
// 每種題型的答法：tri 第一張選「要改」並寫理由、其餘選「可以」；thr 可以→不行（門檻 3 倍）＋追問「可以」；pair 選 B；
// rule 選「對」；diff／sample 第 3 句（或最後一段）要改、其餘不用改；choose 選第一個選項。
const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const [file, key] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto('file://' + path.resolve(file));
  const intro = await page.locator('#intro').innerText();
  await page.click('#start');
  let firstTri = true, n = 0;
  for (;;) {
    n++;
    const type = (await page.getAttribute('.qhead .tag', 'class')).split(' ').find(c => c.startsWith('t-')).slice(2);
    if (type === 'tri') {
      if (firstTri) {
        await page.click('[data-v="要改"]');
        await page.fill('#r', '這個數字請對到文獻');
        firstTri = false;
      } else await page.click('[data-v="可以"]');
    } else if (type === 'thr') {
      await page.click('[data-s="1"]');           // 3 倍：可以
      await page.click('[data-s="0"]');           // 10 倍：不行
      if (await page.locator('[data-f]').count()) await page.click('[data-f="可以"]');
    } else if (type === 'pair') {
      await page.click('[data-v="B"]');
    } else if (type === 'rule') {
      await page.click('[data-v="對"]');
    } else if (type === 'diff' || type === 'sample') {
      const items = await page.locator('.item').count();
      const fixAt = Math.min(2, items - 1);
      for (let k = 0; k < items; k++) {
        await page.locator(`[data-k="${k}"]`).nth(k === fixAt ? 1 : 0).click();
      }
    } else if (type === 'choose') {
      await page.locator('[data-v]').first().click();
    }
    const label = await page.innerText('#next');
    if (await page.isDisabled('#next')) throw new Error(`第 ${n} 張（${type}）答完還不能下一張`);
    await page.click('#next');
    if (label === '看彙整') break;
  }
  const rows = await page.locator('#stbl tr').count();
  const state = await page.evaluate(k => JSON.parse(localStorage.getItem(k)), key);
  console.log(JSON.stringify({ intro, rows, state, errors, done: await page.isVisible('#done') }));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
