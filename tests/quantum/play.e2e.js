// 量子館畫面的自動檢查（要有 Playwright，不在 node --test 的清單裡）：node tests/quantum/play.e2e.js [walk|mash|back]
// walk 照著做走完七章；mash 亂按也要走得完；back 第 1、2、8 天回來、存檔接回、讀屏焦點。
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), assert = require('node:assert/strict');
const ROOT = path.join(__dirname, '../../sources/prototypes'), MIME = { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html; charset=utf-8', '.webp': 'image/webp' };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURI(q.url.split('?')[0])); fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); }).listen(0);
const base = () => `http://localhost:${srv.address().port}/`, errs = [];
async function open(b, w = 390) { const c = await b.newContext({ viewport: { width: w, height: 844 }, reducedMotion: 'reduce' }), p = await c.newPage(); p.setDefaultTimeout(8000); await c.route(u => !u.href.startsWith(base()), r => r.abort());
  p.on('pageerror', e => errs.push('頁面錯誤 ' + e.message)); p.on('response', r => r.status() === 404 && errs.push('404 ' + r.url())); await p.goto(base() + 'fab_quantum/index.html'); await hands(p); return p; }
const jump = (p, ch) => p.evaluate(c => { const i = CASES.ch.findIndex(x => x.id === c); CASES.ch.slice(0, i).forEach(x => { S.fin[x.id] = P.today(); }); save(); go('ch:' + c); }, ch);
/* 在頁面裡一直按。smart 照工作台該做的做；不 smart 就亂按看得到的鈕。until 出現就停。回傳走過的步數，卡住就丟錯 */
const drive = (p, smart, seed, until = '', max = 6000) => p.evaluate(async ([smart, seed, until, max]) => {
  let r = seed; const rnd = n => (r = Math.imul(r ^ r >>> 15, 2246822519) + 0x6D2B79F5 | 0, (r >>> 0) % n), q = s => document.querySelector(s), vis = e => e && !e.disabled && e.offsetParent, qa = s => [...document.querySelectorAll(s)].filter(vis); let last = '', since = 0;
  const nap = () => new Promise(f => setTimeout(f, q('.still') ? 200 : 0)), set = (id, v) => { const f = () => q('#' + id); if (!f()) return; for (let i = 0; i < 2000 && Math.abs(+f().value - v) > +f().step / 2; i++) f().parentNode.querySelector(`[data-nudge="${+f().value < v ? 1 : -1}"]`).click(); };
  for (let n = 0; n < max; n++) {
    await nap(); if (until && q(until)) return n; const head = q('#panel')?.innerText.slice(0, 80) || '', key = S.node + '|' + S.ch[S.node.split(':')[1]] + '|' + (q('#bench')?.dataset.b || ''); since = key === last ? since + 1 : 0; last = key;
    if (document.documentElement.scrollWidth > innerWidth) throw Error('橫向超出：' + head);
    if (S.node.startsWith('door:') && qa('.door').length || /^(end|home)/.test(S.node)) return n;
    if (since > (smart ? 260 : 1500)) throw Error(`卡住：${S.node} 第 ${S.ch[S.node.split(':')[1]]} 幕：${q('#panel').innerText.slice(0, 300)}`);
    const nx = q('#next'); if (vis(nx) && (smart || rnd(3))) { nx.click(); continue; }
    if (q('#sl')) { q('[data-nudge="1"]').click(); if (!q('#ok').disabled) q('#ok').click(); continue; }
    if (q('#ok')) { new Set(qa('[data-slot]').map(e => e.dataset.slot)).forEach(k => { const o = qa(`[data-slot="${k}"]`); o[rnd(o.length)].click(); }); if (qa('[data-seal]').length) qa('[data-seal]')[rnd(5)].click(); const o = qa('.opt[data-i]'); if (o.length) o[rnd(o.length)].click(); if (vis(q('#ok'))) q('#ok').click(); continue; }
    if (!q('#bench')) { const m = qa('[data-m]:not(.did)'), o = smart && q('.menu') ? (m.length ? m : qa('#leave')) : qa('#panel [data-i], [data-m], #leave'); if (o.length) o[smart ? 0 : rnd(o.length)].click(); continue; }
    if (!smart && !(since > 300 && since % 60 < 50)) { const o = qa('#bench button, #out'); if (o.length) o[rnd(o.length)].click(); continue; }
    HAND[q('#bench').dataset.b](smart ? n : since, q('#panel').innerText);
  }
  throw Error('步數用完');
}, [smart, seed, until, max]);
/* 每種工作台，手要怎麼動才過得了 */
const hands = p => p.evaluate(() => { const E = () => document.querySelector('#bench'), hit = s => { const e = E().querySelector(s); if (e && !e.disabled) { e.click(); return 1; } }, set = (id, v) => { const f = () => document.querySelector('#' + id); for (let i = 0; i < 2000 && Math.abs(+f().value - v) > +f().step / 2; i++) f().parentNode.querySelector(`[data-nudge="${+f().value < v ? 1 : -1}"]`).click(); };
  window.HAND = {
    box: k => hit(['[data-k=one]', '[data-k=one]', '[data-k=prep]', '[data-k=one]', '[data-k=many]', '[data-box=B]', '[data-tag="0.6"]', '[data-k=many]', '[data-k=prep]', '[data-box=A]', '[data-tag="0.8"]'][k % 11]),
    cool: k => hit(`[data-t="${[10, 15, 20, 25][k % 4]}"]`), wires: (k, t) => { hit('[data-q="0.35"]'); hit(/拆光/.test(t) && k % 2 ? '[data-k=bare]' : '[data-k=on]'); },
    atten: () => { [0, 1, 2, 0, 1, 2].forEach(i => { for (let j = 0; j < 8; j++) { const v = parseInt(document.querySelector('#v-' + i).textContent); if (v !== 2) hit(`[data-s="${i}"][data-d="${v < 2 ? 1 : -1}"]`); } }); hit('[data-k=go]'); },
    freq: (k, t) => { const [f, n] = /叫尖/.test(t) ? [5.2, 8] : /2 號/.test(t) ? [4.8, 4] : [4.9, 4]; set('kf', f); set('kn', n); hit('[data-k=many]'); }, sweep: () => hit('[data-f="4.8"]'),
    timer: k => { if (document.querySelector('#kd')) set('kd', 1 + k % 12); else { hit('[data-q1="2"]'); set('kt', 100 + k % 4 * 100); } hit('[data-k=many]'); },
    fool: k => { hit('[data-w="0"]'); if (k % 4 > 1) hit('[data-w="1"]'); hit('[data-k=go]'); }, check: k => { if (hit('[data-k=new]')) return; if (!k || k % 7 === 0) return hit('[data-r="0"]'); hit('[data-c="0"]'); hit('[data-c="1"]'); const s = [...E().querySelectorAll('[data-c]')].map(e => e.classList.contains('bad')); hit(`[data-w="${s[0] && s[1] ? 1 : s[0] ? 0 : 2}"]`); },
    dist: k => { set('kp', [0, 3, 6][k % 3]); hit('[data-k=go]'); }, amp: () => { hit('[data-k=x]'); hit('[data-k=M]'); hit('[data-k=O]'); hit('[data-k=go]'); }, many: (k, t) => { set('kk', /144/.test(t) ? 9 : 6); hit('[data-k=go]'); } }; });
const CHS = ['c0', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6'];
const T = {
  async walk(b) { for (const w of [360, 1200]) { const p = await open(b, w); for (const c of CHS) { await jump(p, c); const n = await drive(p, true, 7); console.log(w, c, n, '步'); } } },
  async mash(b) { await Promise.all([1, 2, 3].map(async s => { const p = await open(b); for (const c of CHS) { await jump(p, c); try { await drive(p, false, s * 7919); } catch (e) { errs.push(`亂按 ${s} ${c}：${e.message}`); } } })); },
  /* 說錯會搞砸、說對才寫進卡片；抓包；封條；結局 */
  async story(b) {
    const p = await open(b), txt = () => p.evaluate(() => document.querySelector('#panel').innerText), to = (s, u) => p.evaluate(([s, u]) => { const c = CASES.ch.find(c => c.scenes.some(x => x.id === s)), i = CASES.ch.indexOf(c); CASES.ch.slice(0, i).forEach(x => { S.fin[x.id] = P.today(); }); S.ch[c.id] = c.scenes.findIndex(x => x.id === s); save(); go('ch:' + c.id); }, [s, u]),
      slot = (...v) => p.evaluate(v => { v.forEach((i, k) => document.querySelectorAll(`[data-slot="${'abc'[k]}"]`)[i].click()); document.querySelector('#ok').click(); }, v), nx = async () => { await p.waitForSelector('#next'); await p.evaluate(() => document.querySelector('#next').click()); }, step = f => p.evaluate(f);
    await to('0-3'); await drive(p, true, 1, '[data-slot]'); await slot(0); await p.waitForTimeout(50); assert.match(await txt(), /你這句壞了/); await drive(p, true, 1, '[data-slot]'); await slot(1); await p.waitForTimeout(50); assert.match(await txt(), /這句能用/);
    await drive(p, true, 1, '.card'); assert.match(await txt(), /你說的：它改口，是因為我重新準備過。/); assert.equal(await step(() => P.led.filter(e => e.item === 'c0.again').map(e => e.ok).join()), 'false', '只記第一次');
    await to('0-4'); for (let i = 0; i < 2; i++) { await drive(p, true, 1, '.opt[data-i]'); await step(() => { document.querySelector('.opt[data-i]').click(); document.querySelector('#ok').click(); }); await p.waitForTimeout(50); assert.match(await txt(), /我喊了 700，才跑出 (4|5)\d\d。/); await nx(); } await drive(p, true, 1, '.card'); assert.doesNotMatch(await txt(), /你說的/, '兩次都錯，卡片不寫你說的'); assert.match(await txt(), /自己乘自己，就是機率/);
    await to('1-3'); await drive(p, true, 1, '#catch'); assert.match(await txt(), /底下原本是空的/); assert.match(await txt(), /0 條，14.1 mK/); await step(() => { [...document.querySelectorAll('.opt')].find(e => /0 條，14/.test(e.textContent)).click(); document.querySelector('#ok').click(); }); await p.waitForTimeout(50); assert.match(await txt(), /一條都沒接/);
    await to('5-3'); await drive(p, true, 1, '[data-seal]'); await step(() => { document.querySelector('[data-seal="r0"]').click(); document.querySelector('#ok').click(); }); await p.waitForTimeout(50); assert.match(await txt(), /隔天早上，三顆都落定了/); await nx(); await p.waitForTimeout(50); assert.match(await txt(), /我只看了第 2 顆/);
    await drive(p, true, 1, '[data-seal]'); await step(() => { ['r0', 'r1', 'r2'].forEach(k => { const e = document.querySelector(`[data-seal="${k}"]`); if (e.getAttribute('aria-pressed') !== 'true') e.click(); }); document.querySelector('#ok').click(); }); await p.waitForTimeout(50); assert.match(await txt(), /那份還在/);
    await to('6-5'); await drive(p, true, 1, '#catch'); const t = await txt(); assert.match(t, /沒人在。真的。/); assert.match(t, /你也沒睡嗎/); assert.match(t, /三萬多天/); await drive(p, true, 4, '.still'); assert.match(await txt(), /沒人在/); assert.ok(await step(() => /box_end/.test(document.querySelector('.scene').innerHTML)));
    await step(() => document.querySelector('#b-card').click()); const bk = await p.innerText('#dlg-in'); assert.match(bk, /案件簿/); assert.match(bk, /工具卡/); assert.match(bk, /沒人在。真的。/);
    /* 每章開場亮一張那年的圖；三張工作台把看不懂的地方畫出來 */
    await step(() => { delete S.ch.c1; }); await jump(p, 'c1'); await p.waitForTimeout(50); assert.ok(await step(() => /t1908/.test(document.querySelector('.scene').innerHTML)), '開場是 1908 年的圖'); assert.match(await txt(), /往下/); await step(() => document.querySelector('#panel [data-i]').click()); await p.waitForTimeout(50); assert.match(await txt(), /我卡住了/);
    await to('1-3'); await drive(p, true, 1, '#v-n'); assert.match(await txt(), /加上線，一共 21.5/, '還沒接，就看得到會不會超過'); await to('6-2'); await drive(p, true, 1, '.amp4'); await step(() => { document.querySelector('[data-k=M]').click(); document.querySelector('[data-k=O]').click(); }); assert.match(await txt(), /0\.5 翻過去，變 0。\n?-0\.5 翻過去，變 1。/);
    await to('5-4'); await drive(p, true, 1, '.bars'); assert.match(await txt(), /17 顆守\s*碼距 3/); await to('5-4'); await drive(p, true, 1, '#kp'); const run = () => step(() => document.querySelector('#bench [data-k=go]').click()); await run(); assert.doesNotMatch(await txt(), /從哪裡開始變糟/, '第一次先不提示'); await run(); assert.match(await txt(), /從哪裡開始變糟/);
    /* 舊進度：走到一半的那章從頭演，走完的章和護照都還在 */
    const o = await open(b); await o.evaluate(() => { localStorage.setItem('nous.fab.quantum.v1', JSON.stringify({ v: 1, node: 'ch:c2', ch: { c2: 5 }, fin: { c0: '2026-12-01', c1: '2026-12-02' }, mem: { 'c0.capsule': { v: 'x', cls: 'other' } }, cards: ['c0.settle', 'c9.gone'], days: [], act: 0, ev: [] })); }); await o.reload(); assert.deepEqual(await o.evaluate(() => [S.ch, Object.keys(S.fin)]), [{}, ['c0', 'c1']]); await o.evaluate(() => { document.querySelector('#b-card').click(); }); assert.match(await o.innerText('#dlg-in'), /量完就落定/);
    console.log('講錯、講對、抓包、封條、結局、舊進度都對');
  },
  async back(b) {
    const p = await open(b), txt = () => p.evaluate(() => document.querySelector('#panel').innerText), node = () => p.evaluate(() => S.node), btn = t => p.click(`button:has-text("${t}")`), skip = n => p.evaluate(n => { P.skip(n); }, n), solve = async (ok = true) => { for (let i = 0; i < 2; i++) { await p.waitForSelector('#ok'); await p.waitForTimeout(300); await p.evaluate(ok => { const s = setOf(S.node.split(':')[1]), v = NOUS_PROOF.view(P.led, s, P.now()), it = s.vers[v.ver].items[v.step]; if (it.type === 'num') { document.querySelector('#ans').value = ok ? it.value : 99999; document.querySelector('#ans').oninput(); } else { document.querySelector(`[data-a="${ok ? it.ans : (it.ans + 1) % it.opts.length}"]`).click(); if (it.reasons) document.querySelector(`[data-r="${it.rans}"]`).click(); } document.querySelector('#ok').click(); }, ok); await p.waitForTimeout(300); } };
    assert.match(await txt(), /開始/); await jump(p, 'c0'); await drive(p, true, 3); assert.match(await txt(), /起，〈敲箱子〉有兩題證明/); await p.waitForTimeout(300); await btn('今天到這裡'); await p.waitForTimeout(300); assert.match(await txt(), /我卡在這裡等你/);
    await skip(1); await p.reload(); assert.equal(await node(), 'back'); const t = await txt(); assert.match(t, /你回來了。1908 那扇門還開著。/); assert.match(t, /先拿證明，兩題/); assert.doesNotMatch(t, /平方|落定|振幅/);
    await p.waitForTimeout(300); await btn('先拿證明'); await solve(); assert.match(await txt(), /證明是你的了/); assert.ok(await p.evaluate(() => document.querySelector('#panel').contains(document.activeElement)), '焦點沒跟到新畫面');
    await btn('收好'); await p.waitForTimeout(300); await p.evaluate(() => { go('ch:c0'); }); assert.match(await txt(), /要再看一次〈敲箱子〉嗎/); await btn('回樓層');
    await skip(7); await p.reload(); assert.match(await txt(), /先換金色/); await p.waitForTimeout(300); await btn('先換金色'); await solve(); assert.match(await txt(), /隔了 7 天，還做得出來/);
    const dump = await p.evaluate(() => P.dump()), q = await open(b); await q.evaluate(t => { P.load(t); }, dump); await q.reload(); assert.equal(await q.evaluate(() => S.fin.c0 && NOUS_PROOF.held(P.led, setOf('c0')).gold), 7, '清掉瀏覽器接得回來');
    await q.goto(base() + 'index.html#passport'); await q.click('[data-b="qc.c0"]'); assert.match(await q.innerText('#dlg-in'), /由匯入帶來/);
    /* 三版都沒過：說實話、可以練 */
    const z = await open(b); await z.evaluate(() => { const s = setOf('c1'); s.slots.forEach(x => P.rec({ lp: x.lp, kind: 'teach' })); CASES.ch.slice(0, 2).forEach(c => { S.fin[c.id] = P.today(); }); for (const _ of 'ABW') { P.skip(2); s.slots.forEach(() => NOUS_PROOF.answer(P, s, { ok: false, sec: 60, said: '' })); NOUS_PROOF.repaired(P, s); } save(); go('home'); });
    assert.match(await z.evaluate(() => document.querySelector('#panel').innerText), /練考過的題，不計分/); await z.waitForTimeout(300); await z.click('[data-g="drill:c1"]'); await z.waitForSelector('#ok'); assert.match(await z.evaluate(() => document.querySelector('#panel').innerText), /共 6 題。不計分/);
    /* 結尾頁 */
    const e = await open(b); await jump(e, 'c6'); await drive(e, true, 5); assert.equal(await e.evaluate(() => S.node), 'end'); assert.match(await e.evaluate(() => document.querySelector('#panel').innerText), /去半導體館/);
    /* 試玩紀錄不含學生寫的那句話 */
    await e.evaluate(() => { S.note = '只有我知道'; save(); }); const g = await e.evaluate(() => playlog()); assert.doesNotMatch(g, /只有我知道/); assert.match(g, /"ev":"scene"/); if (process.env.OUT) fs.writeFileSync(process.env.OUT, g); console.log('回來、存檔、練習、結尾頁都對');
  },
};
(async () => { const b = await chromium.launch(), only = process.argv[2]; try { await Promise.all(Object.entries(T).filter(([k]) => !only || k === only).map(async ([k, f]) => { try { await f(b); } catch (e) { errs.push(`${k}：${e.message}`); } })); } finally { await b.close(); srv.close(); } console.log(errs.length ? [...new Set(errs)].join('\n') : '沒有錯誤'); process.exit(errs.length ? 1 : 0); })();
