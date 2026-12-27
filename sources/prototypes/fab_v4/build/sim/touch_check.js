// 真觸控：3-1 按在縫上、一路滑；左右比較拖到底時，手指沒放開頁面不動，放開才捲
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const G = path.join(__dirname, '../../..'), T = { js: 'text/javascript', css: 'text/css', html: 'text/html', webp: 'image/webp' };
const srv = http.createServer((q, r) => { const f = path.join(G, q.url.split('?')[0].replace(/\/$/, '/index.html')); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[f.split('.').pop()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
(async () => {
  const b = await chromium.launch(), c = await b.newContext({ viewport: { width: 360, height: 330 }, hasTouch: true, isMobile: true }), p = await c.newPage(), er = [];
  p.on('pageerror', e => er.push(e.message)); await p.addInitScript(() => localStorage.setItem('nous.fab.v4.sound', '0'));
  await p.goto(`http://localhost:${srv.address().port}/fab_v4/`); await p.waitForTimeout(400); await p.addStyleTag({ content: '.film{display:none!important}' });
  const s = await c.newCDPSession(p), t = (type, x, y) => s.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }] });
  const op = async k => { await p.evaluate(k => { stage(''); OPS[k]('測'); }, k); await p.waitForTimeout(400); }, left = () => p.evaluate(() => document.querySelectorAll('.cells button').length / 2), box = q => p.evaluate(q => { const r = document.querySelector(q).getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }, q);
  await op('strip'); let [x, y, w, h] = await box('.cells');
  await t('touchStart', x + w / 9 - 1, y + h / 2); await t('touchEnd'); await p.waitForTimeout(100); console.log('按在縫上，剩', await left(), '欄');
  await t('touchStart', x + 4, y + h / 2); for (let i = 1; i <= 24; i++) await t('touchMove', x + w * i / 24 - 3, y + h / 2); await t('touchEnd'); await p.waitForTimeout(100); console.log('一路滑，剩', await left(), '欄，有繼續鈕', await p.evaluate(() => !!document.querySelector('#next')));
  await op('cmpA'); [x, y, w, h] = await box('.cmp'); await t('touchStart', x + w * .1, y + 60); for (let i = 1; i <= 12; i++) await t('touchMove', x + w * (.1 + i * .07), y + 60);
  await p.waitForTimeout(700); console.log('還按著：捲動、有繼續鈕', await p.evaluate(() => [scrollY, !!document.querySelector('#next')]));
  await t('touchEnd'); await p.waitForTimeout(800); console.log('放開後：捲動、看得到繼續鈕', await p.evaluate(() => [scrollY, document.querySelector('#next').getBoundingClientRect().bottom <= innerHeight + 1])); console.log('錯誤', er.length, er[0] || '');
  await b.close(); srv.close();
})();
