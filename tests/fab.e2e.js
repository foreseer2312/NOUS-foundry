// 整個 NOUS Fab（入口、護照、半導體館、量子館）放在一起的走查（要有 Playwright）：node tests/fab.e2e.js [截圖資料夾]
// 看的是接在一起的地方：兩館讀同一本護照、互相連得到、練習不會變成證明、手機寬度不會橫向超出。各館自己的內容由 tests/semi、tests/quantum 走。
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), assert = require('node:assert/strict');
const { seed, walk } = require('./semi/mods.e2e.js');
const ROOT = path.join(__dirname, '../sources/prototypes'), MIME = { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html; charset=utf-8', '.webp': 'image/webp' }, shots = process.argv[2];
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURI(q.url.split('?')[0])); fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); }).listen(0);
const base = () => `http://localhost:${srv.address().port}/`, errs = [];
(async () => { const b = await chromium.launch();
  try { const c = await b.newContext({ viewport: { width: 390, height: 844 }, reducedMotion: 'reduce' }), p = await c.newPage(); p.setDefaultTimeout(8000); await c.route(u => !u.href.startsWith(base()), r => r.abort());
    p.on('pageerror', e => errs.push('頁面錯誤 ' + e.message)); p.on('response', r => r.status() === 404 && !/favicon/.test(r.url()) && errs.push('404 ' + r.url()));
    const snap = async f => { if (shots) { await p.waitForTimeout(200); await p.screenshot({ path: path.join(shots, f + '.png'), fullPage: true }); } }, fits = async w => assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), w + ' 橫向超出');
    const semi = async h => { await p.goto(base() + 'fab_v4/index.html' + (h || '')); await p.waitForFunction(() => window.FAB_MODS && typeof MODS === 'object' && S.node); }, qc = async h => { await p.goto(base() + 'fab_quantum/index.html' + (h || '')); await p.waitForFunction(() => typeof CASES === 'object' && S.node); };
    const held = () => p.evaluate(() => NOUS_CATALOG.sets.filter(s => NOUS_PROOF.held(P.led, s)).length);

    /* 1 入口：兩個館都在，都還沒玩 */
    await p.goto(base() + 'index.html'); await p.waitForSelector('.hall'); assert.deepEqual(await p.$$eval('.hall', a => a.map(x => [x.getAttribute('href'), x.querySelector('.go').textContent])), [['fab_v4/index.html', '進去看看'], ['fab_quantum/index.html', '進去看看']]); await fits('入口'); await snap('1-portal');

    /* 2 半導體館：學過之後幫同事一件。只當練習，證明一張都不會多 */
    await p.click('.hall[href^="fab_v4"]'); await p.waitForFunction(() => window.FAB_MODS && typeof MODS === 'object'); await seed(p, .6); const h0 = await held(); await walk(p, '0601-MK', false); await walk(p, '0203-LB', true);
    const led = await p.evaluate(() => P.led.filter(e => /^mod\./.test(e.item)).map(e => e.kind)); assert.ok(led.length >= 2 && led.every(k => ['prac', 'demo', 'hint'].includes(k)), led.join()); assert.equal(await held(), h0, '練習不能變成證明');
    assert.equal(await p.evaluate(() => PASS), '../index.html#passport');

    /* 3 護照：半導體館有紀錄，量子館還沒開始；兩館的連結都在 */
    await p.goto(base() + 'index.html#passport'); await p.waitForSelector('.book'); const book = await p.$eval('.book', e => e.innerText); assert.match(book, /半導體館/); assert.match(book, /量子館\s*還沒開始/); assert.doesNotMatch(book, /undefined|NaN|\[object/);
    assert.ok(await p.$('a[href="fab_v4/index.html"]') && await p.$('a[href="fab_quantum/index.html"]')); await fits('護照'); await snap('2-passport');
    await p.goto(base() + 'index.html'); await p.waitForSelector('.hall'); assert.equal(await p.$eval('.hall[href^="fab_v4"] .go', e => e.textContent), '接著玩');

    /* 4 量子館：同一本護照（讀得到半導體館剛寫的紀錄），自己的故事進度分開存 */
    await p.click('.hall[href^="fab_quantum"]'); await p.waitForFunction(() => typeof CASES === 'object' && S.node); assert.ok(await p.evaluate(() => P.led.some(e => /^mod\.0601-MK/.test(e.item))), '量子館讀不到半導體館的紀錄');
    assert.deepEqual(await p.evaluate(() => [JSON.parse(playlog()).hall, JSON.parse(playlog()).led.length]), ['quantum', 0], '量子館的試玩紀錄不該帶到半導體館的作答'); await fits('量子館'); await snap('3-quantum');
    assert.ok(await p.evaluate(() => !!localStorage.getItem('nous.fab.v4.prologue.k7m2xq') && !!localStorage.getItem('nous.passport.v1')));

    /* 5 從護照直接進兩館：還沒走到的證明、挑戰，不會壞掉 */
    for (const h of ['#proof-case1', '#chal-nope', '']) { await semi(h); await fits('半導體館 ' + h); }
    for (const h of ['#proof-c0', '#chal-nope', '']) { await qc(h); await fits('量子館 ' + h); }
    assert.equal(await p.evaluate(() => JSON.parse(playlog()).hall), 'quantum'); await semi(); assert.equal(await p.evaluate(() => JSON.parse(playlog()).hall), 'semi');

    /* 6 帶著走：存一份再接回，兩館的故事進度和紀錄都在 */
    await p.goto(base() + 'index.html#passport'); await p.waitForSelector('.book'); const dump = await p.evaluate(() => P.dump()), d = JSON.parse(dump); assert.ok(d.story['nous.fab.v4.prologue.k7m2xq'] && d.led.some(e => /^mod\./.test(e.item))); assert.ok(!dump.includes('自動走查寫的字'), '學生寫的字不該被帶走');
    const c2 = await b.newContext(), p2 = await c2.newPage(); await p2.goto(base() + 'index.html#passport'); await p2.waitForSelector('.book'); assert.equal(await p2.evaluate(t => P.load(t), dump), d.led.length); await p2.reload(); await p2.waitForSelector('.book'); assert.match(await p2.$eval('.book', e => e.innerText), /半導體館/);
    assert.deepEqual(errs, []); console.log('✓ 入口、護照、半導體館、量子館接得起來');
  } finally { await b.close(); srv.close(); } })().catch(e => { console.error(e.message, errs.slice(0, 5)); process.exit(1); });
