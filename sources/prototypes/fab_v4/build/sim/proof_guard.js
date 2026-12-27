// 證明題的防刷：第一題送出後重新整理要接第二題；沒過就要等下次；過了再整理不用重考。node build/sim/proof_guard.js
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), G = path.join(__dirname, '../..'), T = { js: 'text/javascript', css: 'text/css', html: 'text/html', webp: 'image/webp', mp4: 'video/mp4' };
const srv = http.createServer((q, r) => { const f = path.join(G, q.url.split('?')[0].replace(/\/$/, '/index.html')); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[f.split('.').pop()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const { ITEMS } = require('../../items.js'), { SCENES } = require('../../story.js'), K = 'nous.fab.v4.prologue.k7m2xq', D = '2026-12-01';
const base = id => ({ v: 3, sc: {}, card: [], sol: { 1: 'a', 2: 'b', 3: 'c', 4: 'd', 5: 'e', 6: 'f' }, fin: {}, due: null, cert: {}, try: {}, bet: {}, bag: [], ways: [], m: {}, ev: [], act: 0, day: D, days: [D], shift: 0, stops: 0, rest: 0, node: id });
let bad = 0; const want = (n, c) => { if (!c) bad++; console.log(c ? '✓' : '✗', n); };
(async () => { const b = await chromium.launch();
  for (const id of ['4-2', '6-2', '10-2']) { const sets = SCENES[id].s.find(x => x.proof).proof;
    const open = async () => { const p = await (await b.newContext({ viewport: { width: 390, height: 844 } })).newPage(); await p.addInitScript(([k, s]) => { localStorage.setItem('nous.fab.v4.sound', '0'); if (!localStorage.getItem(k)) localStorage.setItem(k, s); }, [K, JSON.stringify(base(id))]); await p.goto(`http://localhost:${srv.address().port}/`); return p; };
    const shown = p => p.evaluate(() => document.querySelector('.kind.solo') ? document.querySelector('#panel .q')?.innerHTML : null), st = p => p.evaluate(k => JSON.parse(localStorage.getItem(k)), K);
    const reach = async p => { for (let i = 0; i < 60; i++) { const q = await shown(p); if (q) return q; const n = await p.$('#next'); if (n) await n.click({ timeout: 800 }).catch(() => {}); await p.waitForTimeout(150); } return null; };
    const is = async (p, q) => { const h = await reach(p); return !!h && h === await p.evaluate(t => { const e = document.createElement('p'); e.innerHTML = t; return e.innerHTML; }, ITEMS[q].q); };
    const put = async (p, q, ok) => { const it = ITEMS[q], tap = a => p.click(`#bd [data-a="${a}"]`); if (it.type === 'tier') { await tap(`0-${ok ? it.ans : (it.ans + 1) % 3}`); await tap(`1-${it.rans}`); } else if (it.type === 'rank') for (const i of ok ? it.ans : [...it.ans].reverse()) await tap(`0-${i}`); else for (const c of ok ? it.set : it.set[0] === 'W' ? 'D' : 'W') await tap(`t-${c}`); await p.click('#ok'); await p.waitForTimeout(300); };
    let p = await open(), [A, B] = sets[0]; want(`${id} 從第一題開始`, await is(p, A)); await put(p, A, false); await p.reload(); want(`${id} 第一題送出後重新整理，接第二題`, await is(p, B));
    if (await is(p, B)) await put(p, B, true); let s = await st(p); want(`${id} 沒過：記一次、等下次`, s.try[id] === 1 && s.due?.at === id && !s.cert[{ '4-2': 1, '6-2': 2, '10-2': 3 }[id]]);
    await p.reload(); await p.waitForTimeout(900); want(`${id} 沒過後重新整理，同一天考不到`, !(await reach(p)));
    p = await open(); await is(p, A); await put(p, A, true); await is(p, B); await put(p, B, true); await p.waitForTimeout(200); await p.reload(); await p.waitForTimeout(900); want(`${id} 過了再重新整理，不用重考`, !(await reach(p)));  s = await st(p); want(`${id} 過了只記一次`, s.try[id] === 1); }
  await b.close(); srv.close(); console.log(bad ? `有 ${bad} 項沒過` : '全過'); process.exit(bad ? 1 : 0); })();
