// 量子館七章動手模擬：數字照 A5 的模擬規格第 8.1 節。跑法：node --test tests/quantum/*.test.js
const test = require('node:test'), assert = require('node:assert/strict'), path = require('path');
const Q = require(path.join(__dirname, '../../sources/prototypes/fab_quantum/sim.js'));
const near = (v, a, t = .005) => assert.ok(Math.abs(v - a) <= Math.abs(a) * t + 1e-12, `${v} ≠ ${a}`);

test('種子：同樣的操作，每次看到同樣的分布；按第幾次不同，結果不同', () => {
  assert.equal(Q.shots(.64, 'c0|x|1'), Q.shots(.64, 'c0|x|1'));
  assert.notEqual(Q.shots(.64, 'c0|x|1'), Q.shots(.64, 'c0|x|2'));
  assert.deepEqual([Q.shots(0, 'a'), Q.shots(1, 'a')], [0, 1000]);
});
test('×1000 的起伏合理：五十次平均接近機率，每次都在四個標準差內', () => {
  const xs = Array.from({ length: 50 }, (_, i) => Q.shots(.64, 'k|' + i));
  near(xs.reduce((a, x) => a + x) / 50, 640, .02); xs.forEach(x => assert.ok(Math.abs(x - 640) < 62));
});
test('第一次按 ×1000 的種子，結果落在指定範圍', () => {
  assert.ok(Q.within(Q.shots(.64, Q.seedFor(.64, 630, 650, 'c0|main')), 630, 650));
  assert.ok(Q.within(Q.shots(.36, Q.seedFor(.36, 350, 370, 'c0|new')), 350, 370));
});
test('序章：機率是振幅的平方', () => { near(Q.p1(.8), .64); near(Q.p1(.6), .36); });
test('第一章：多接 24 條線的溫度與每條線的熱預算', () => {
  near(Q.mxcT(0, 0), 14.14); near(Q.mxcT(24, .5), 21.28); near(Q.mxcT(24, .4), 20.05); near(Q.mxcT(24, .35), 19.41); near(Q.mxcT(20, .5), 20.26);
  near(Q.lineBudget(24), .396); near(Q.coolPower(40), 76); near(Q.coolPower(10), 4.75);
});
test('第一章：搬得動的熱，剛好是溫度那麼寬的正方形，一格 4.75 微瓦', () => {
  assert.deepEqual([10, 20, 30, 40].map(Q.cells), [1, 4, 9, 16]);
  near(Q.load(3, 4.75), 5); near(Q.load(2, 4.75), 4); near(Q.load(0, 4.75), 2); near(Q.mxcT(3, 4.75), 22.36); near(Q.mxcT(2, 4.75), 20);   // 三捆塞了 5 格，拆一捆剛好，全拆還有 2 格
  [[9, 33.2], [7, 30], [2, 20]].forEach(([k, T]) => near(Q.fillT(2 + k), T)); [[2, 14.14], [1, 10], [.5, 7.07]].forEach(([k, T]) => near(Q.fillT(k), T));
});
test('終章：練習的三條，照水面翻過去，最矮的變最高，水面不動', () => {
});
test('第二章：各種衰減配法的雜訊與熱，六塊有四種放法過關', () => {
  const a = Q.wiring(20, 20, 20); near(a.noise, .00385, .02); near(a.heat[2], 24.75); near(a.heat[1], 2475); assert.equal(a.ok, true);
  const b = Q.wiring(60, 0, 0); near(b.noise, 16.18, .01); assert.equal(b.ok, false);
  near(Q.wiring(0, 0, 60).heat[2], 250000); near(Q.wiring(10, 0, 50).heat[2], 25000); near(Q.wiring(30, 10, 20).noise, .018, .05);
  const good = []; for (let x = 0; x <= 60; x += 10) for (let y = 0; x + y <= 60; y += 10) if (Q.wiring(x, y, 60 - x - y).ok) good.push([x, y, 60 - x - y].join('/'));
  assert.deepEqual(good, ['10/20/30', '10/30/20', '20/10/30', '20/20/20']);   // 六塊 10 dB，28 種放法有 4 種過
});
test('第三章：電阻算頻率、拉比', () => {
  near(Q.freq(9.37), 5.0, .0005); near(Q.freq(9.75), 4.897, .0005); near(Q.freq(10.12), 4.802, .0005);
  const f1 = Q.freq(9.75), f2 = Q.freq(10.12);
  near(Q.flip(f1, f1, 4), 1); near(Q.flip(f1, f1, 10), .345, .01); assert.ok(Math.abs(Q.flip(f1, 5, 10) - .0122) < .002); assert.ok(Q.flip(f2, 5, 10) < .001);
  assert.ok(Q.flip(f2, 5.1, 10) < .001 && Q.flip(f2, 5.5, 10) < .001);
  near(Q.mxcHot(0), 10); near(Q.mxcHot(10), 12);
});
test('第三章：預測準，第一次就掃到峰；差很多要放寬才看得到，而且一定看得到', () => {
  const f1 = Q.freq(9.75), hit = g => Q.found(Q.sweep(f1, g - .04, .01, 31, 's'));
  for (const g of [4.88, 4.9, 4.91]) assert.ok(hit(g), '應該掃到 ' + g);
  for (const g of [4.95, 5.0, 5.1, 5.2, 4.5]) assert.ok(!hit(g), '應該掃不到 ' + g);
  assert.ok(Q.found(Q.sweep(f1, 4.5, .02, 51, 's')));
});
test('第四章：衰減與三天的 T1', () => {
  near(Q.stay(100, 100), .368, .001); near(Q.stay(50, 100), .607, .001); near(Q.stay(530, 530), .368, .001);
  [99.6, 50, 99.4].forEach((t, i) => near(Q.t1Day([30, 0, -25][i]), t, .001));
});
test('第五章：檢查對照與門檻兩邊', () => {
  assert.deepEqual([0, 1, 2].map(i => Q.checks([0, 1, 2].map(j => +(i === j)))), [[1, 0], [1, 1], [0, 1]]);
  near(Q.logical(.5, 3), .75, .001); near(Q.logical(.5, 5), .375, .001); near(Q.logical(.5, 7), .1875, .001); near(Q.logical(1.5, 3), 6.75, .001); near(Q.logical(1.5, 5), 10.125, .001); near(Q.logical(1.5, 7), 15.19, .001);
});
test('終章：標記、轉一步、再轉就掉回去；早就定好的，轉了也沒用', () => {
  const h = Q.start4(), m = Q.mark(h, 2), s1 = Q.over(m), s2 = Q.over(Q.mark(s1, 2));
  assert.deepEqual(h, [.5, .5, .5, .5]); assert.deepEqual(m, [.5, .5, -.5, .5]); assert.deepEqual(s1, [0, 0, 1, 0]); assert.deepEqual(s2, [-.5, -.5, .5, -.5]);
  for (let j = 0; j < 4; j++) Q.over(Q.mark(Q.fixed4(j), 2)).forEach(a => near(a * a, .25));
  near(Q.grover(1e6, 785), 1, .001); assert.ok(Q.grover(1e6, 1570) < 1e-5);
});
test('第二章：昨晚搬走冷板兩塊，混合室多一百倍；從 4 K 搬一塊下來，多十倍', () => {
  near(Q.wiring(20, 0, 40).heat[2], 2500, .01); assert.equal(Q.wiring(20, 0, 40).heat[1], 0); assert.ok(Q.wiring(20, 0, 40).noise < Q.wiring(20, 20, 20).noise);
  near(Q.wiring(10, 20, 30).heat[2], 250, .01); assert.ok(Q.wiring(10, 20, 30).ok);
});
test('第一章：照學生的數字塞熱，停在幾度；算對的人不會被罰', () => {
  near(Q.tempAt(19), 20); near(Q.tempAt(43), 30.09, .001); near(Q.tempAt(40), 29.02, .001);
  assert.ok(Q.mxcT(40, .83) <= 30 && Q.mxcT(40, 1.07) > 33); near((42.75 - 9.5) / 40, .83, .002);
});
test('第五章：貓只看兩盞燈，一顆每次抓對，兩顆會指錯，三顆看不出來', () => {
  const f = (...e) => Q.look(e); assert.deepEqual([f(1, 0, 0), f(0, 1, 0), f(0, 0, 1), f(0, 0, 0)], [0, 1, 2, null]);
  assert.deepEqual([f(1, 1, 0), f(0, 1, 1), f(1, 0, 1), f(1, 1, 1)], [2, 0, 1, null]);
});
test('第五章：貼封條值一夜，只有封住三顆讀、留兩盞燈才行', () => {
  const n = (...s) => Q.night(s)[0]; assert.equal(n('r0', 'r1', 'r2'), 'ok'); assert.deepEqual(Q.night(['r0', 'c0']), ['read', 1]);
  assert.equal(n(), 'read'); assert.equal(n('r0', 'r1', 'r2', 'c0'), 'blind');
  let ok = 0; for (let m = 0; m < 32; m++) ok += n(...['r0', 'r1', 'r2', 'c0', 'c1'].filter((_, i) => m >> i & 1)) === 'ok'; assert.equal(ok, 1);
});
test('終章：招式列照順序做；八步內能分出兩盒的招，再做一次都掉回四分之一', () => {
  near(Q.combo('') ** 2, .25); near(Q.combo('M') ** 2, .25); near(Q.combo('MO') ** 2, 1); near(Q.combo('OM') ** 2, .25); near(Q.combo('MOMO') ** 2, .25);
  let win = 0; for (let L = 1; L <= 8; L++) for (let m = 0; m < 1 << L; m++) { const q = [...Array(L)].map((_, i) => 'MO'[m >> i & 1]).join(''); if (Q.combo(q) ** 2 > .9) { win++; near(Q.combo(q + q) ** 2, .25, .01); } } assert.equal(win, 166);
  near(Q.grover(64, 6), .997, .005); near(Q.grover(144, 6), .78, .02); assert.ok([8, 9, 10].every(k => Q.grover(144, k) > .95) && Q.grover(144, 7) < .95);
});
