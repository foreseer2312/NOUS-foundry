// 我的晶片：規則（只有計算）。node --test tests/v6/chip.test.js
const test = require('node:test'), assert = require('node:assert/strict'), C = require('../../sources/prototypes/fab_v6/chip.model.js');
const U = Object.keys(C.USES), ids = C.STEPS.map(s => s.id);
const okPack = (u, h, tc, p) => C.machine(u, h).ok && C.sort(u, tc, 9).ok && C.pack(u, h, tc, p).ok;
const wins = u => [0, 1, 2].flatMap(h => [0, 1].flatMap(t => [0, 1, 2].filter(p => okPack(u, h, t ? ['room', 'cold', 'hot'] : ['room'], p)).map(p => `${h}${t}${p}`)));
const longest = t => Math.max(...t.split(/<br>|(?<=[。！？])/).map(x => x.length));

test('八道，前六道跑完一層', () => { assert.deepEqual(ids, ['film', 'coat', 'expo', 'dev', 'etch', 'clean', 'test', 'pack']); assert.equal(U.length, 5); });
test('五種用途都做得出來，沒有一套能通吃', () => {
  const all = U.map(wins); all.forEach((w, i) => assert.ok(w.length, U[i])); assert.deepEqual(all[0].filter(x => all.every(w => w.includes(x))), []);
  assert.ok(all.every(w => w.length < 9), '隨便選都會過');
});
test('先進的機台不是到處都合用', () => { assert.ok(C.machine('robot', 2).ok); assert.ok(!C.machine('robot', 1).ok); assert.ok(!C.machine('moon', 2).ok); assert.ok(!C.machine('plant', 2).ok); });
test('選到會過的機台，後面一定有路走', () => { for (const u of U) for (const h of [0, 1, 2]) if (C.machine(u, h).ok) assert.ok(wins(u).some(x => x[0] === String(h)), u + h); });
test('鍍膜：太薄可以再補，太厚要重來', () => { assert.ok(C.film(100).ok); const a = C.film(70), b = C.film(130); assert.ok(!a.ok && !a.redo); assert.ok(!b.ok && b.redo); });
test('塗光阻：轉太慢、轉太快都不行；滑桿上的綠色範圍就是會過的範圍', () => { assert.ok(!C.coat(1000).ok); assert.ok(!C.coat(5000).ok); assert.ok(C.coat(3000).ok); const [a, b] = C.RPM; for (let v = 600; v <= 6000; v += 100) assert.equal(C.coat(v).ok, v >= a && v <= b, v); assert.ok(C.thick(1000) > C.thick(3000)); });
test('對準、顯影、蝕刻的好壞', () => {
  assert.ok(C.align(2, 2).ok); assert.ok(!C.align(20, 0).ok);
  assert.ok(!C.dev(20).ok && !C.dev(20).redo); assert.ok(C.dev(60).ok); assert.ok(C.dev(95).redo);
  assert.ok(!C.etch('wet', 105).ok); assert.ok(!C.etch('dry', 60).ok); assert.ok(C.etch('dry', 105).ok); assert.ok(!C.etch('dry', 150).ok);
});
test('清洗：每一步放錯都說得出為什麼', () => {
  const right = C.CLEAN.map(x => x.id); right.forEach((x, i) => assert.ok(C.clean(right.slice(0, i), x).ok));
  for (let i = 0; i < 4; i++) for (const x of right.slice(i + 1)) assert.ok(!C.clean(right.slice(0, i), x).ok);
});
test('測試：沒量完不能走；會曬、會凍的要測冷熱；太貴的測太多也不行', () => {
  assert.ok(!C.sort('fly', ['room', 'cold', 'hot'], 7).ok); assert.ok(!C.sort('fly', ['room'], 9).ok); assert.ok(!C.sort('moon', ['room', 'hot'], 9).ok); assert.ok(C.sort('brain', ['room'], 9).ok); assert.ok(!C.sort('plant', ['room', 'cold', 'hot'], 9).ok);
  assert.ok(C.dies.filter(d => d.room).length > C.dies.filter(d => d.room && d.cold && d.hot).length, '冷熱要測得出常溫量不到的');
});
test('每一種做錯都有三層提示，越來越明白，而且不同', () => {
  const bad = [C.film(70), C.film(130), C.coat(1000), C.coat(5000), C.align(20, 0), C.dev(20), C.dev(95), C.etch('wet', 105), C.etch('dry', 60), C.etch('dry', 150), ...['wash', 'rinse', 'dry'].map(x => C.clean([], x)),
    ...U.flatMap(u => [0, 1, 2].map(h => C.machine(u, h))), ...U.map(u => C.sort(u, ['room'], 5)), C.sort('fly', ['room'], 9), C.sort('plant', ['room', 'cold', 'hot'], 9), ...U.flatMap(u => [0, 1, 2].flatMap(h => C.machine(u, h).ok ? [0, 1, 2].map(p => C.pack(u, h, ['room'], p)) : []))].filter(r => !r.ok);
  assert.ok(bad.length > 25);
  for (const r of bad) { assert.ok(r.say, JSON.stringify(r)); assert.equal(r.hints.length, 3, r.say); assert.equal(new Set(r.hints).size, 3, r.say); [r.say, ...r.hints].forEach(t => { assert.ok(longest(t) <= 25, t); assert.doesNotMatch(t, /——|undefined|NaN/); }); }
});
test('難的那一顆，第一次就給場景', () => { assert.match(C.machine('robot', 1).hints[0], /長輩|養護/); assert.match(C.pack('robot', 2, ['room'], 0).hints[0], /長輩|養護/); });
test('腦機介面：升溫超過兩度就不能過，理由要說是太熱', () => {
  const x = C.pack('brain', 2, ['room'], 0); assert.ok(!x.ok); assert.match(x.say, /熱/); assert.ok(C.pack('brain', 2, ['room'], 1).ok);
  assert.match(C.machine('brain', 0).say, /電/);
});
test('推薦的路：先照自己喜歡的那一道，再照這顆晶片最需要的人', () => {
  assert.deepEqual(C.road('fly', 'pack').map(x => x.k), ['pack', 'test']); assert.deepEqual(C.road('fly', 'expo').map(x => x.k), ['litho', 'pack']); assert.deepEqual(C.road('robot', 'pack').map(x => x.k), ['pack', 'digital']);
  for (const u of U) for (const s of ids) { const r = C.road(u, s); assert.equal(r.length, 2); assert.notEqual(r[0].k, r[1].k); r.forEach(x => assert.ok(x.why)); }
});
test('曝光那句話，三種機台都要說得通：EUV 的光罩是反射的，光不會穿過去', () => { assert.doesNotMatch(C.STEPS.find(s => s.id === 'expo').what, /穿過/); });
test('對準：畫面顯示差幾奈米，就照那個數字判', () => { for (let x = 0; x <= 8; x += .13) for (let y = 0; y <= 8; y += .13) assert.equal(C.align(x, y).ok, C.gap(x, y) <= 5, x + ',' + y); assert.equal(C.gap(3.2, 4.2), 5); });
test('選機台前就知道這顆要多細，而且和規則一致', () => { for (const u of U) { const n = C.fine(u), i = C.HP.findIndex(h => Math.round(h) === n); assert.ok(i >= 0, u); assert.ok(C.machine(u, i).ok, u); if (i) assert.ok(!C.machine(u, i - 1).ok, u + '：再粗一級就不行'); } });
test('沒量完九顆：先說怎麼量，不提溫度', () => { for (const u of U) { const r = C.sort(u, [], 1); assert.match(r.hints[0], /探針/); r.hints.forEach(h => assert.doesNotMatch(h, /度|冷|熱|曬/)); } });

/* ── 換我設計 ── */
const grid = u => { const g = C.KNOB(u), all = []; for (const size of g.size) for (const f of g.f) for (const V of g.V) for (const h of [0, 1, 2]) for (const p of [0, 1, 2]) all.push({ size, f, V, h, p }); return all; };
test('設計：每種用途都有好幾種做得出來的設計，而且做得出來的不到一成', () => { for (const u of U) { const all = grid(u), ok = all.filter(d => C.design(u, d).ok); assert.ok(ok.length >= 20, `${u} 只有 ${ok.length} 種`); assert.ok(ok.length < all.length * .1, `${u} 隨便調都會過`); assert.ok(new Set(ok.map(d => d.size)).size >= 3, `${u}：大小有得選`); assert.ok(new Set(ok.map(d => d.V)).size >= 3, `${u}：電壓有得選`); } });
test('設計：和八道用同一套算式，同樣的設定結論一樣', () => { for (const u of U) { const x = C.USES[u].x, did = C.USES[u].tc ? ['room', 'cold', 'hot'] : ['room']; for (const h of [0, 1, 2]) for (const p of [0, 1, 2]) assert.equal(C.design(u, { size: x.size, f: x.f, V: x.V, h, p }).ok, C.machine(u, h).ok && C.pack(u, h, did, p).ok, `${u} ${h} ${p}`); } });
test('設計：一開始那一版撐不住，要自己改', () => { for (const u of U) { const d = C.START(u), g = C.KNOB(u); assert.ok(!C.design(u, d).ok, u); assert.ok(g.size.includes(d.size) && g.f.includes(d.f) && g.V.includes(d.V), u); } });
test('設計：真的取捨。電晶體多一倍、速度減半，同樣的工作，電壓可以更低、更省電，可是更大更貴', () => { const a = C.design('robot', { size: 160, f: 3, V: .8, h: 2, p: 2 }), b = C.design('robot', { size: 320, f: 1.5, V: .6, h: 2, p: 2 }); assert.ok(a.ok && b.ok); assert.equal(a.done, b.done); assert.ok(b.W < a.W); assert.ok(b.mm > a.mm && b.cost > a.cost); });
test('設計：結果只講發生什麼，不說該改哪裡；想要方向時講原理，不給數字', () => { for (const u of U) { const seen = new Set(); for (const d of grid(u)) { const r = C.design(u, d); for (const k of ['mm', 'T', 'W', 'cost', 'done']) assert.ok(Number.isFinite(r[k]), k); if (r.ok) { assert.equal(r.why, ''); continue; } if (seen.has(r.why)) continue; seen.add(r.why); assert.ok(r.say && r.tip); assert.ok(longest(r.say) <= 25, r.say); assert.ok(longest(r.tip) <= 25, r.tip); assert.doesNotMatch(r.say, /改用|調到|試試|應該|要把|換成/); assert.doesNotMatch(r.tip, /\d/); } assert.ok(seen.size >= 4, u); } });
test('設計：畫面上的數字和判斷是同一個，不會顯示剛好卻說超過', () => { for (const u of U) { const t = C.TOP[u]; for (const d of grid(u)) { const r = C.design(u, d); assert.equal(r.W, +r.W.toPrecision(2)); assert.equal(r.T, +r.T.toFixed(1)); if (r.ok) assert.ok(r.done >= 100 && r.T <= t.T && !(r.W > t.W) && !(r.cost > t.cost)); if (r.why === 'hot' && !r.run) assert.ok(r.T > t.T); if (r.why === 'watt') assert.ok(r.W > t.W); if (r.why === 'cost') assert.ok(r.cost > t.cost); if (r.why === 'work') assert.ok(r.done < 100); } } });
test('設計：月球沒有空氣，裝風扇一定不行，和八道說的一樣', () => { const fan = grid('moon').filter(d => d.p === 2).map(d => C.design('moon', d)); assert.ok(fan.every(r => !r.ok)); assert.ok(fan.some(r => /風扇/.test(r.say))); });
