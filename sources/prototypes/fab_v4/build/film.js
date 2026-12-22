const { chromium } = require('playwright'), path = require('path'), fs = require('fs');
(async () => { const b = await chromium.launch(), D = path.join(__dirname, 'frames'); fs.rmSync(D, { recursive: true, force: true }); fs.mkdirSync(D); const N = 720, W = 6;
await Promise.all([...Array(W).keys()].map(async w => { const p = await b.newPage({ viewport: { width: 720, height: 900 }, deviceScaleFactor: 1.2 }); await p.goto('file://' + path.join(__dirname, 'film.html')); await p.waitForLoadState('networkidle');
for (let i = w; i < N; i += W) { await p.evaluate(t => draw(t), i / 24); await p.screenshot({ path: `${D}/${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92 }); } })); await b.close(); })();
