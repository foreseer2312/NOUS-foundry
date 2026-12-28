// 量子館畫面的自動檢查（要有 Playwright，不在 node --test 的清單裡）：node tests/quantum/play.e2e.js [walk|mash|back]
// walk 照著做走完七章；mash 亂按也要走得完；back 第 1、2、8 天回來、存檔接回、讀屏焦點。
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), assert = require('node:assert/strict');
const ROOT = path.join(__dirname, '../../sources/prototypes'), MIME = { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html; charset=utf-8', '.webp': 'image/webp' };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURI(q.url.split('?')[0])); fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); }).listen(0);
const base = () => `http://localhost:${srv.address().port}/`, errs = [];
async function open(b, w = 390) { const c = await b.newContext({ viewport: { width: w, height: 844 }, reducedMotion: 'reduce' }), p = await c.newPage(); p.setDefaultTimeout(8000); await c.route(u => !u.href.startsWith(base()), r => r.abort());
  p.on('pageerror', e => errs.push('頁面錯誤 ' + e.message)); p.on('response', r => r.status() === 404 && errs.push('404 ' + r.url())); await p.goto(base() + 'fab_quantum/index.html'); return p; }
const jump = (p, ch) => p.evaluate(c => { const i = CASES.ch.findIndex(x => x.id === c); CASES.ch.slice(0, i).forEach(x => { S.fin[x.id] = P.today(); }); S.mem['c0.door'] ||= { v: '睡著', cls: 'asleep' }; S.mem['c0.capsule'] ||= { v: '剩一半', cls: 'other' }; save(); go('ch:' + c); }, ch);
/* 在頁面裡一直按。smart 照工作台該做的做；不 smart 就亂按看得到的鈕。回傳走過的步數，卡住就丟錯 */
const drive = (p, smart, seed, max = 6000) => p.evaluate(async ([smart, seed, max]) => {
  let r = seed; const rnd = n => (r = Math.imul(r ^ r >>> 15, 2246822519) + 0x6D2B79F5 | 0, (r >>> 0) % n), nap = () => new Promise(f => setTimeout(f, 0)), q = s => document.querySelector(s), start = S.node; let stay = 0, last = '', since = 0;
  const vis = e => e && !e.disabled && e.offsetParent, set = (id, v) => { const e = q('#' + id); if (!e || e.disabled) return; const f = () => q('#' + id), st = +e.step; for (let i = 0; i < 2000 && Math.abs(+f().value - v) > st / 2; i++) f().parentNode.querySelector(`[data-nudge="${+f().value < v ? 1 : -1}"]`).click(); };
  for (let n = 0; n < max; n++) {
    await nap(); const head = q('#panel')?.innerText.slice(0, 80) || '', key = S.node + '|' + S.ch[S.node.split(':')[1]] + '|' + !!q('#bench'); since = key === last ? since + 1 : 0; last = key;
    if (document.documentElement.scrollWidth > innerWidth) throw Error('橫向超出：' + head);
    if (S.node.startsWith('door:') && [...document.querySelectorAll('[data-i]')].length === 3 || /^(end|home)/.test(S.node)) return n;
    if (since > (smart ? 260 : 1500)) throw Error(`卡住：${S.node} 第 ${S.ch[S.node.split(':')[1]]} 幕：${q('#panel').innerText.slice(0, 300)}`);
    const nx = q('#next'); if (vis(nx) && (smart || rnd(3))) { nx.click(); continue; }
    if (q('#sl')) { q('[data-nudge="1"]').click(); if (!q('#ok').disabled) q('#ok').click(); continue; }
    if (q('#ok') && q('.opt[data-i]')) { const o = [...document.querySelectorAll('.opt[data-i]')]; o[rnd(o.length)].click(); q('#ok').click(); continue; }
    const E = q('#bench'); if (!E) { const o = [...document.querySelectorAll('#panel .btn[data-i]')].filter(vis); if (o.length) o[smart ? 0 : rnd(o.length)].click(); continue; }
    if (!smart) { const bs = [...document.querySelectorAll('#bench button, #tip')].filter(vis); if (bs.length) bs[rnd(bs.length)].click(); if (since > 300 && since % 60 < 50) hand(since); continue; }
    hand(n);
  }
  throw Error('步數用完');
  function hand(k) { const E = q('#bench'), t = q('#panel').innerText, cat = !!q('.claim'), hit = s => { const e = E.querySelector(s); if (vis(e)) { e.click(); return 1; } };
    if (q('[data-q]')) { const big = cat || /24 條粗線/.test(t); hit(`[data-q="${big ? 0.5 : 0.35}"]`); if (cat) for (let i = 0; i < 12; i++) if (parseInt(q('#v-n').textContent) < 40) hit('[data-s=n][data-d="1"]'); return hit('[data-k=on]'); }
    if (q('.atts')) { const want = cat ? [0, 10, 50] : /全放 4 K/.test(t) ? [60, 0, 0] : /全放混合室/.test(t) ? [0, 0, 60] : [20, 20, 20]; want.forEach((w, i) => { for (let j = 0; j < 8; j++) { const v = parseInt(q('#v-' + i).textContent); if (v !== w) hit(`[data-s="${i}"][data-d="${v < w ? 1 : -1}"]`); } }); return hit('[data-k=go]'); }
    if (q('#kf')) { if (cat) set('kf', /5\.10/.test(t) ? 5.1 : 5); set('kn', cat || /10 格，再推/.test(t) ? 10 : 1 + k % 10); return hit('[data-k=many]'); }
    if (q('#kt')) { if (q('[data-d2]')) hit(`[data-d2="${cat ? 2 : k % 2}"]`); set('kt', /四個點/.test(t) ? k % 9 * 50 : /530/.test(t) ? 530 : 100); return hit('[data-k=many]'); }
    if (q('#km')) { set('km', 100); return hit('[data-k=go]'); }
    if (q('#kp')) { set('kp', .5); return hit('[data-k=go]'); }
    if (q('.code')) { if (!q('[data-w]')) return hit('[data-k=read]'); hit('[data-c="0"]'); hit('[data-c="1"]'); const s = [...E.querySelectorAll('.cmp')].map(e => e.classList.contains('bad')); return hit(`[data-w="${s[0] && s[1] ? 1 : s[0] ? 0 : 2}"]`); }
    if (q('.amp4')) { if (cat) hit('[data-k=reset]'); else if (k % 2 === 0) ['mark', 'over', 'step'].some(x => hit(`[data-k=${x}]`)); return hit('[data-k=many]'); }
    if (q('[data-k=again]')) return hit('[data-k=again]');
    if (q('.rig') && !cat && q('[data-k=one]')) return k % 2 && hit('[data-k=prep]') || hit('[data-k=one]'); return hit('[data-k=many]') || hit('[data-k]'); }
}, [smart, seed, max]);
const CHS = ['c0', 'c1', 'c2', 'c3', 'c4', 'c5', 'c6'];
const T = {
  async walk(b) { for (const w of [360, 1200]) { const p = await open(b, w); for (const c of CHS) { await jump(p, c); const n = await drive(p, true, 7); console.log(w, c, n, '步'); } } },
  async mash(b) { await Promise.all([1, 2, 3].map(async s => { const p = await open(b); for (const c of CHS) { await jump(p, c); try { await drive(p, false, s * 7919); } catch (e) { errs.push(`亂按 ${s} ${c}：${e.message}`); } } })); },
  async back(b) {
    const p = await open(b), txt = () => p.evaluate(() => document.querySelector('#panel').innerText), node = () => p.evaluate(() => S.node), btn = t => p.click(`button:has-text("${t}")`), skip = n => p.evaluate(n => { P.skip(n); }, n), solve = async (ok = true) => { for (let i = 0; i < 2; i++) { await p.waitForSelector('#ok'); await p.waitForTimeout(300); await p.evaluate(ok => { const s = setOf(S.node.split(':')[1]), v = NOUS_PROOF.view(P.led, s, P.now()), it = s.vers[v.ver].items[v.step]; if (it.type === 'num') { document.querySelector('#ans').value = ok ? it.value : 99999; document.querySelector('#ans').oninput(); } else { document.querySelector(`[data-a="${ok ? it.ans : (it.ans + 1) % it.opts.length}"]`).click(); if (it.reasons) document.querySelector(`[data-r="${it.rans}"]`).click(); } document.querySelector('#ok').click(); }, ok); await p.waitForTimeout(300); } };
    assert.match(await txt(), /開始/); await jump(p, 'c0'); await drive(p, true, 3); assert.match(await txt(), /起，〈敲盒子〉有兩題證明/); await p.waitForTimeout(300); await btn('今天到這裡'); await p.waitForTimeout(300); assert.match(await txt(), /鐵盒我看著。你押/);
    await skip(1); await p.reload(); assert.equal(await node(), 'back'); const t = await txt(); assert.match(t, /你回來了。1908 那扇門還開著。/); assert.match(t, /先拿證明，兩題/); assert.doesNotMatch(t, /平方|落定|振幅/);
    await p.waitForTimeout(300); await btn('先拿證明'); await solve(); assert.match(await txt(), /證明是你的了/); assert.ok(await p.evaluate(() => document.querySelector('#panel').contains(document.activeElement)), '焦點沒跟到新畫面');
    await btn('收好'); await p.waitForTimeout(300); await p.evaluate(() => { go('ch:c0'); }); assert.match(await txt(), /要再看一次〈敲盒子〉嗎/); await btn('回樓層');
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
