// 半導體館「同事找你幫忙」的自動走查（要有 Playwright）：node tests/semi/mods.e2e.js [截圖資料夾] [entry 只看入口]
// 每一件在易、中、難三種程度各走一次：一次照答案做，一次先答錯。看有沒有卡住、橫向超出、頁面錯誤，紀錄有沒有只當練習。
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), assert = require('node:assert/strict');
const ROOT = path.join(__dirname, '../../sources/prototypes'), MIME = { '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html; charset=utf-8', '.webp': 'image/webp' }, shots = process.argv[2];
const MAIN = require.main === module, srv = MAIN && http.createServer((q, r) => { const f = path.join(ROOT, decodeURI(q.url.split('?')[0])); fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); }).listen(0);
const errs = [], base = () => `http://localhost:${srv.address().port}/`;
async function open(b, w) { const c = await b.newContext({ viewport: { width: w, height: 844 }, reducedMotion: 'reduce' }), p = await c.newPage(); p.setDefaultTimeout(8000); await c.route(u => !u.href.startsWith(base()), r => r.abort());
  p.on('pageerror', e => errs.push('頁面錯誤 ' + e.message)); p.on('response', r => r.status() === 404 && !/favicon/.test(r.url()) && errs.push('404 ' + r.url())); await p.goto(base() + 'fab_v4/index.html'); await p.waitForFunction(() => window.FAB_MODS && typeof runMod === 'function'); return p; }
/* 學過全部學習點，程度固定在 m */
const seed = (p, m) => p.evaluate(m => { Snd.on = 0; S.sc = { x: 1 }; Object.keys(LPS).forEach(id => { lp(id).done = now(); }); SK.forEach(k => { sst(k).in = 1; sst(k).rep = now(); sst(k).wall = now(); }); lrn().fix = m; Object.keys(LPS).forEach(id => rec(LPN(id), 'teach', { item: 'seed' })); save(); }, m);
/* 走一件。wrong：每題先答錯一次再答對 */
const walk = (p, id, wrong) => p.evaluate(async ([id, wrong]) => {
  const q = s => document.querySelector(s), qa = s => [...document.querySelectorAll(s)].filter(e => !e.disabled && e.offsetParent), nap = () => new Promise(f => setTimeout(f, 0)), seen = [], m = MODS[id];
  const cap = window.__cap; let steps = [], tried = null; S.mb = 'home'; go('mod:' + id);
  for (let n = 0; n < 400; n++) {
    await nap(); if (S.node !== 'mod:' + id) return { n, kinds: seen }; if (document.documentElement.scrollWidth > innerWidth) throw Error(`${id} 橫向超出 ${document.documentElement.scrollWidth}：${q('#panel').innerText.slice(0, 80)}`);
    const kd = q('.kind')?.textContent || ''; if (kd && seen[seen.length - 1] !== kd) seen.push(kd); if (/undefined|NaN|\[object/.test(q('#panel').innerText)) throw Error(`${id} 沒代入的字：${q('#panel').innerText}`);
    const nx = q('#next'); if (nx && !nx.disabled && nx.offsetParent) { nx.click(); continue; }
    if (q('.mclue')) { qa('[data-i]').forEach(b => b.click()); continue; }
    if (q('#tx')) { q('#tx').value = '這是自動走查寫的字，長度夠了就可以，再多寫幾個字補滿。'; q('#tx').dispatchEvent(new Event('input')); q('#ok').click(); qa('[data-c]').slice(0, 1).forEach(b => b.click()); continue; }
    if (q('#lb')) { if (q('#lb').hidden) { qa('[data-i]')[wrong ? 0 : 1].click(); continue; }
      const s = m.steps.find(s => s.k === 'bench' && q('.q').textContent === s.ask), put = (k, i) => { const e = q(`[data-k="${k}"]`); e.value = i; e.dispatchEvent(new Event('input', { bubbles: true })); };
      if (s.to) { if (!q('#go').disabled) throw Error(id + ' 還沒拉就能看結果'); Object.entries(s.to).forEach(([k, v]) => put(k, s.vars[k].vals.indexOf(v))); if (q('#go').disabled) throw Error(id + ' 拉到了還不能看'); q('#go').click(); }
      else { const mv = Object.keys(s.vars).filter(k => s.vars[k].vals); let hit = 0; const go = i => { if (hit) return; if (i === mv.length) { if (/找到了/.test(q('#fb').textContent)) hit = 1; else { q('#go').click(); if (/找到了/.test(q('#fb').textContent)) hit = 1; } return; } for (let j = 0; j < s.vars[mv[i]].vals.length && !hit; j++) { put(mv[i], j); go(i + 1); } }; go(0); if (!hit) throw Error(id + ' 目標找不到'); }
      continue; }
    const { it } = window.__q, bad = wrong && tried !== it; tried = it;
    if (it.type === 'num') { q('#n').value = bad ? it.value * 3 : it.value; q('#n').dispatchEvent(new Event('input')); q('#ok').click(); }
    else if (it.type === 'mark') { qa('[data-l].sel').forEach(b => b.click()); it.lines.forEach((_, i) => { if (bad ? i === 0 : it.ans.includes(i)) q(`[data-l="${i}"]`).click(); }); q('#ok').click(); }
    else q(`[data-i="${bad ? (it.ans + 1) % it.opts.length : it.ans}"]`).click();
  }
  throw Error(id + ' 步數用完：' + q('#panel').innerText.slice(0, 200));
}, [id, wrong]);
/* 畫面剛換的四分之一秒內，遊戲不收點擊 */
const tap = async (p, q) => { await p.waitForSelector(q); await p.waitForTimeout(300); await p.click(q); };
module.exports = { seed, walk };   // 兩館合在一起的走查（tests/fab.e2e.js）也用
if (MAIN) (async () => { const b = await chromium.launch(); let n = 0;
  try { const part = async (m, w, half) => { const p = await open(b, w); await seed(p, m); const all = await p.evaluate(() => FAB_MODS.mods.map(x => x.id)), ids = all.filter((_, i) => i % 2 === half); assert.equal(all.length, 59);
      const m0 = await p.evaluate(() => { const L = { led: P.led }; return Object.keys(LPS).map(id => RU.m(L, id).v); });
      for (const id of ids) for (const wrong of [false, true]) { await walk(p, id, wrong); n++; }
      const r = await p.evaluate(() => { const L = { led: P.led }, xs = P.led.filter(e => /^mod\./.test(e.item)); return { m: Object.keys(LPS).map(id => RU.m(L, id).v), kinds: [...new Set(xs.map(e => e.kind))].sort(), cover: new Set(xs.map(e => e.item.slice(4, 11))).size, done: SK.reduce((a, k) => a + Object.keys(S.st[k].md || {}).length, 0), enters: xs.filter(LM.enters).length }; });
      assert.deepEqual(r.m, m0, '模組不能改變程度'); assert.equal(r.enters, 0); assert.ok(r.kinds.every(k => ['demo', 'hint', 'prac'].includes(k)), r.kinds.join()); assert.equal(r.done, ids.length); assert.equal(r.cover, ids.length); console.log(`程度 ${m}、寬 ${w}：${ids.length} 件各走兩次`); await p.context().close(); };
    const t0 = Date.now(); if (!process.argv.includes('entry')) await Promise.all([[.2, 360], [.6, 390], [.9, 1200]].flatMap(([m, w]) => [0, 1].map(h => part(m, w, h)))); console.log(Math.round((Date.now() - t0) / 1000), '秒');
    /* 入口：學完一段的停點、站首頁、清單；可以拿證明時先不給 */
    const p = await open(b, 390); await seed(p, .6); await p.evaluate(() => { go('at:0101'); }); await tap(p, '[data-g^="mod:0101"]'); await p.waitForFunction(() => S.node.startsWith('mod:') && S.mb === 'at:0101');
    await p.evaluate(() => { go('st:mat'); }); await tap(p, '[data-g="mods:mat"]'); assert.equal(await p.locator('.task').count(), 7);
    await p.evaluate(() => { P.skip(1); go('mods:mat'); }); await p.waitForSelector('text=先拿證明'); assert.equal(await p.locator('.task').count(), 0);
    /* 試玩紀錄：和量子館同一個格式，模組的紀錄帶著是哪一站；學生寫的字不在裡面 */
    { const q = await open(b, 390); await seed(q, .6); await walk(q, '0601-MK', false); await walk(q, '0604-XP', true); const log = JSON.parse(await q.evaluate(() => playlog())); assert.equal(log.kind, 'nous.playlog'); assert.equal(log.hall, 'semi');
      assert.deepEqual(log.ev.filter(e => e.ev === 'mod_done').map(e => [e.id, e.c]), [['0601-MK', 'integ'], ['0604-XP', 'integ']]); assert.ok(!JSON.stringify(log).includes('自動走查寫的字')); assert.ok(log.led.some(e => e.item === 'mod.0604-XP#question' && e.kind === 'prac'));
      if (shots) fs.writeFileSync(path.join(shots, 'playlog.json'), JSON.stringify(log)); await q.context().close(); }
    if (shots) { const s = await open(b, 390); await seed(s, .6); const snap = async f => { await s.waitForTimeout(150); await s.screenshot({ path: path.join(shots, f + '.png'), fullPage: true }); }; await s.evaluate(() => { go('st:integ'); }); await s.waitForSelector('[data-g="mods:integ"]'); await snap('1-home'); await tap(s, '[data-g="mods:integ"]'); await snap('2-list');
      await s.evaluate(() => { go('at:0602'); }); await snap('3-stop'); await s.evaluate(() => { stage(null); bench(MODS['0203-LB'].steps[1], MODS['0203-LB']); }); await tap(s, '[data-i="1"]'); await snap('4-bench'); await s.evaluate(() => { bench(MODS['0602-LB'].steps[2], MODS['0602-LB']); }); await snap('5-goal');
      await s.evaluate(() => { look(MODS['0604-XP'].steps[0], MODS['0604-XP'], '易'); }); await tap(s, '[data-i="0"]'); await snap('6-look'); await s.evaluate(() => { writeUp(MODS['0601-MK'].steps[0], MODS['0601-MK'], '易'); }); await snap('7-write'); await s.evaluate(() => { quiz('x', MODS['0605-RM'].steps.find(x => x.id === 'text').it, { use: 'prac', layer: 1, tag: {} }); }); await snap('8-mark'); }
    assert.deepEqual(errs, []); console.log(`✓ 走了 ${n} 次，沒有卡住`);
  } finally { await b.close(); srv.close(); } })().catch(e => { console.error(e.message, errs.slice(0, 5)); process.exit(1); });
