// 兩館共用的學習者模型。敘述照 A1 的規格一條一條對；跑法：TZ=UTC node --test tests/shared/
const test = require('node:test'), assert = require('node:assert/strict'), path = require('path');
const L = require(path.join(__dirname, '../../sources/prototypes/shared/learner.js'));

const A = 'LP-QC-0201', B = 'LP-QC-0305', S = 'LP-SEMI-0201', E = 'LP-QC-0905';
const at = (d, h = 10) => new Date(Date.UTC(2027, 0, 1 + d, h)).toISOString();
const run = es => es.reduce(L.add, []);
let n = 0;
const teach = (lp, d, h = 9) => ({ lp, kind: 'teach', at: at(d, h) });
const ans = (lp, kind, d, ok, o = {}) => ({ lp, kind, at: at(d, o.h), ok, g: 1 / 3, lv: '中', item: `i${++n}`, ctx: `c${n}`, hint: 0, try: 1, sec: 60, est: 60, ...o });
const proof = (d, a, b, o = {}) => [ans(A, 'proof', d, a, { pid: 'p' + d, g: .2, naive: .2, ...o }), ans(B, 'proof', d, b, { pid: 'p' + d, g: .2, naive: .2, ...o })];
const both = [teach(A, 0), teach(B, 0)];
const r3 = x => x === null ? null : +x.toFixed(3);

test('1 連錯四天，m 低於先驗', () => {
  const l = run([teach(A, 0), ...[0, 1, 2, 3].map(d => ans(A, 'meas', d, false))]);
  assert.equal(r3(L.prior()), .39); assert.equal(r3(L.m(l, A).v), .193);
});
test('2 同一天重做第二輪以後，不加證據', () => {
  const one = run([teach(A, 0), ans(A, 'meas', 0, true)]);
  const more = [2, 3, 4].reduce((l, rd) => L.add(l, ans(A, 'meas', 0, true, { rd })), one);
  assert.equal(r3(L.m(one, A).v), .462); assert.equal(L.m(more, A).v, L.m(one, A).v);
});
test('3、4 練習與看過提示的作答，不改 m', () => {
  const l = run([teach(A, 0), ans(A, 'meas', 0, true)]);
  assert.equal(L.m(L.add(l, ans(A, 'prac', 1, true)), A).v, L.m(l, A).v);
  assert.equal(L.m(L.add(l, ans(A, 'meas', 1, true, { hint: 1 })), A).v, L.m(l, A).v);
});
test('5 只有半導體館的證據，量子館是還沒開始', () => {
  const l = run([1, 2, 3, 4, 5].map(i => ans(`LP-SEMI-020${i}`, 'meas', i, true)));
  assert.equal(L.m(l, A).v, null); assert.equal(L.state(l, A).now, 0);
});
test('6 同單元才借力，兩館的 02 不相混', () => {
  assert.equal(L.m(run([ans(S, 'meas', 0, true)]), 'LP-QC-0202').v, null);
  const x = L.m(run([ans(A, 'meas', 0, true)]), 'LP-QC-0202');
  assert.equal(r3(x.v), .407); assert.equal(x.guess, true);
});
test('7 有了學後證據，起點題就退場', () => {
  const start = ans(A, 'start', 0, false, { lv: '易' });
  assert.equal(r3(L.m(run([start, teach(A, 0), ans(A, 'meas', 0, true)]), A).v), .462);
  assert.ok(L.m(run([start]), A).v < L.prior());
});
test('8 說給貓聽當天就對，只到當下會', () => assert.equal(L.state(run([...both, ans(A, 'cat', 0, true)]), A).now, 2));
test('9 學完同一天考，兩題都對也不升', () => assert.equal(L.state(run([...both, ...proof(0, true, true)]), A).now, 1));
test('10 隔天兩題都對是隔天會；只考一題，證據還不夠', () => {
  const s = L.state(run([...both, ...proof(1, true, true)]), A);
  assert.equal(s.now, 3); assert.equal(s.solid, false);
});
test('11 一對一錯，兩點都不升，m 各自更新', () => {
  const l = run([...both, ...proof(1, true, false)]);
  assert.deepEqual([L.state(l, A).now, L.state(l, B).now], [1, 1]);
  assert.deepEqual([r3(L.m(l, A).v), r3(L.m(l, B).v)], [.495, .298]);
});
test('12 再隔八天換情境又過，是隔週會，證據夠', () => {
  const s = L.state(run([...both, ...proof(1, true, true), ...proof(9, true, true)]), A);
  assert.equal(s.now, 4); assert.equal(s.solid, true); assert.equal(s.gap, 8);
});
test('13 考前一天剛練過，不算隔週', () => assert.equal(L.state(run([...both, ...proof(1, true, true), ans(A, 'prac', 8, true), ...proof(9, true, true)]), A).now, 3));
test('14 隔週沒過：現在退、最高不退；同輪自己對的不退', () => {
  const l = run([...both, ...proof(1, true, true), ...proof(9, false, true)]), a = L.state(l, A);
  assert.deepEqual([a.now, a.best, a.slip], [1, 3, true]); assert.equal(L.state(l, B).now, 3);
  assert.equal(L.state(proof(11, true, true).reduce(L.add, l), A).now, 3);
});
test('15 題目太好猜，過了也不算證據夠', () => {
  const s = L.state(run([...both, ...proof(1, true, true, { naive: .48 }), ...proof(9, true, true, { naive: .48 })]), A);
  assert.equal(s.now, 4); assert.equal(s.solid, false);
});
test('15b 沒測過沒學過的人答對幾成，也不算證據夠', () =>
  assert.equal(L.state(run([...both, ...proof(1, true, true, { naive: undefined }), ...proof(9, true, true, { naive: undefined })]), A).solid, false));
test('16 看過的同一題再考，這輪無效，m 也不加', () => {
  const p = (d, pid, b) => [ans(A, 'proof', d, true, { pid, item: 'same', ctx: 'z', g: .2 }), ans(B, 'proof', d, b, { pid, g: .2 })];
  const l = run([...both, ...p(1, 'x', false), ...p(2, 'y', true)]);
  assert.equal(L.state(l, A).now, 1); assert.equal(L.m(l, A).n, 1);
});
test('17 同一學習點一輪兩題、不同情境都對，一輪就夠', () => {
  const o = { pid: 'e', g: .2, naive: .2 };
  assert.equal(L.state(run([teach(E, 0), ans(E, 'proof', 1, true, o), ans(E, 'proof', 1, true, o)]), E).solid, true);
});
test('18 教之前的先猜、亂按的作答，都不進 m', () => {
  assert.equal(L.m(run([ans(A, 'guess', 0, true)]), A).v, null);
  assert.equal(L.m(run([ans(A, 'meas', 0, true, { sec: 4 })]), A).v, null);
});
test('19 23 點學完、0 點考，不算隔天', () => assert.equal(L.state(run([teach(A, 0, 23), teach(B, 0, 23), ...proof(1, true, true, { h: 0 })]), A).now, 1));
test('19b 提示和看解過的題，都算碰到', () => {
  const l = run([...both, ...proof(1, true, true), { lp: A, kind: 'hint', at: at(8) }, ...proof(9, true, true)]);
  assert.equal(L.state(l, A).now, 3);
});
test('猜中率：單選、答案加理由、排序、放工具、填數字', () => {
  assert.equal(L.gRate({ type: 'pick', opts: [1, 2, 3] }), 1 / 3);
  assert.equal(L.gRate({ type: 'tier', opts: [1, 2, 3], reasons: [1, 2, 3] }), 1 / 9);
  assert.equal(L.gRate({ type: 'rank', rows: [1, 2, 3] }), 1 / 6);
  assert.equal(L.gRate({ type: 'num' }), .045);
  assert.equal(r3(L.gRate({ type: 'pack', kinds: 3, max: 3 })), .053);
  assert.equal(L.gRate({ type: 'pick', opts: [1, 2, 3], naive_item: .48 }), .48);
});
test('20 彙總：少於 5 人只寫人數；過六成要範圍下緣到六成', () => {
  assert.deepEqual([L.rate(3, 4).say, L.rate(23, 30).say, L.rate(24, 30).say], ['4 人', '還不能說', '超過 60%']);
  assert.equal(L.rate(10, 20).say, '樣本不足');
});
test('21 彙總：兩種分母並列，沒回來的也算', () => {
  const learn = [...both], ok = proof(1, true, true), no = proof(1, false, true);
  const all = [...Array(3).fill([...learn, ...ok]), [...learn, ...no], ...Array(6).fill(learn)].map(run);
  const r = L.group(all, [A, B], at(3)).nextDay;
  assert.deepEqual([r.pass, r.all, r.came], [3, 10, 4]);
});
test('21b 用「跳到明天」做的，不算進團隊數字', () => {
  const l = run([...both, ...proof(1, true, true, { sim: 1 })]);
  assert.equal(L.group([l], [A, B], at(3)).nextDay.came, 0);
});
test('22 匯出再匯入一樣；重複匯入兩次也一樣', () => {
  const l = run([...both, ...proof(1, true, true), ...proof(9, true, true)]), back = JSON.parse(JSON.stringify(l));
  for (const x of [L.merge([], back), L.merge(l, back), L.merge(L.merge([], back), back)]) {
    assert.equal(x.length, l.length); assert.deepEqual(L.state(x, A), L.state(l, A)); assert.equal(L.m(x, A).v, L.m(l, A).v);
  }
});
test('極限挑戰進 m，不升階梯', () => {
  const l = run([...both, ...proof(1, true, true)]), k = L.add(l, ans(A, 'chal', 3, true, { g: .11 }));
  assert.ok(L.m(k, A).v > L.m(l, A).v); assert.equal(L.state(k, A).now, 3);
});
test('說給貓聽不進模型：同一次預測已經記過一筆，不能算兩次；當下會照算', () => { const b = L.m(run(both), A).n, led = run([...both, ans(A, 'cat', 0, true)]); assert.equal(L.m(led, A).n, b); assert.equal(L.state(led, A).now, 2); });
