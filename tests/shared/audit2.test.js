// A1 審查（2026-12-27）的 14 條必改，加舊存檔。編號照審查報告。
const test = require('node:test'), assert = require('node:assert/strict'), path = require('path');
const D = '../../sources/prototypes/shared/', [L, PR, { open }] = ['learner', 'proof', 'passport'].map(f => require(path.join(__dirname, D, f + '.js')));
const A = 'LP-QC-0201', B = 'LP-QC-0305', E = 'LP-QC-0905', at = (d, h = 10) => new Date(Date.UTC(2027, 0, 1 + d, h)).toISOString(), run = es => es.reduce(L.add, []);
let n = 0; const teach = (lp, d, h = 9) => ({ lp, kind: 'teach', at: at(d, h) }), both = [teach(A, 0), teach(B, 0)];
const ans = (lp, kind, d, ok, o = {}) => ({ lp, kind, at: at(d, o.h), ok, g: 1 / 3, item: `i${++n}`, ctx: `c${n}`, hint: 0, try: 1, sec: 60, est: 60, ...o });
const proof = (d, a, b, o = {}) => [ans(A, 'proof', d, a, { pid: 'p' + d, g: .2, naive: .2, ...o }), ans(B, 'proof', d, b, { pid: 'p' + d, g: .2, naive: .2, ...o })];
const it = v => ({ type: 'tier', q: '題' + v, opts: [1, 2, 3], reasons: [1, 2, 3], ans: 0, rans: 0 });
const SET = { id: 'qc.c3', slots: [{ id: 'a', lp: A, can: '甲' }, { id: 'b', lp: B, can: '乙' }], vers: Object.fromEntries(['A', 'B', 'W'].map(v => [v, { sit: v, naive: .1, items: [it(v), it(v)] }])) };
function world(set = SET) { const d = {}; let now = 0; const p = open({ getItem: k => d[k] ?? null, setItem: (k, v) => { d[k] = v; } }, () => new Date(now)); const w = { p, set, t(x, h = 10) { now = +new Date(at(x, h)); return w; }, learn() { set.slots.forEach(s => p.rec({ lp: s.lp, kind: 'teach' })); return w; }, take(...oks) { for (const ok of oks) PR.answer(p, set, { ok, sec: 60, said: '' }); return w; }, fix() { PR.repaired(p, set); return w; }, st: () => PR.view(p.led, set, p.now()) }; return w; }

test('1 同一題送兩次，不算兩題都對', () => assert.equal(L.state(run([teach(A, 0), ...[0, 1].map(() => ans(A, 'proof', 1, true, { pid: 'p', item: 'same', ctx: 'c', naive: .1 }))]), A).now, 1));
test('3 一輪兩題同一個情境：隔天會，但證據還不夠；換情境再過一輪才夠', () => {
  const r = (d, c) => [1, 2].map(() => ans(E, 'proof', d, true, { pid: 'p' + d, ctx: c, naive: .2, g: .2 })), l = run([teach(E, 0), ...r(1, 'x')]);
  assert.deepEqual([L.state(l, E).now, L.state(l, E).solid], [3, false]); assert.equal(L.state(r(9, 'y').reduce(L.add, l), E).solid, true);
});
test('4 過過一次太好猜的舊題，之後再過兩輪好題，證據就夠', () => assert.equal(L.state(run([...both, ...proof(1, true, true, { naive: .48 }), ...proof(9, true, true), ...proof(17, true, true)]), A).solid, true));
test('5 合併後照時間重算間隔；日期沿用原本存的', () => {
  const pc = run([...both, ...proof(1, true, true), ...proof(9, true, true)]), ph = run([ans(A, 'prac', 8, true)]); assert.equal(L.state(L.merge(pc, ph), A).now, 3);
  const far = run([teach(A, 0)]).map(e => ({ ...e, day: '2026-12-31' })); assert.equal(L.merge([], far)[0].day, '2026-12-31');
});
test('6 兩台各考一輪再合併，先拿到的證明還在', () => { const a = world().t(0).learn(), b = world(); b.p.load(a.p.dump()); b.t(1).take(true, true); a.t(2).take(false, true); a.p.load(b.p.dump()); assert.ok(PR.held(a.p.led, SET)); });
test('7 時鐘誤撥到未來一次，改回來還能考', () => { const w = world().t(1095).learn().t(0).learn(); assert.equal(w.st().st, 'wait'); assert.equal(w.t(31).st().st, 'ready'); w.take(true, true); assert.equal(PR.held(w.p.led, SET).gap, 31); });
test('8 隔天沒過的人今天回來重看，分母還算他', () => { const r = L.group([run([...both, ...proof(1, true, false), teach(A, 3)])], [A, B], at(3, 12)).nextDay; assert.deepEqual([r.all, r.came, r.pass], [1, 1, 0]); });
test('9 同一天再走幾輪，只有第一輪進 m', () => { const l = run([teach(A, 0), ...['a', 'b', 'c', 'd', 'e'].map(r => ans(A, 'meas', 0, true, { run: r }))]); assert.equal(L.m(l, A).n, 1); assert.equal(+L.m(l, A).v.toFixed(3), .462); });
test('10 考到一半翻了另一題的工具卡：等隔天再接著答', () => { const w = world().t(0).learn().t(1).take(true); w.p.rec({ lp: B, kind: 'demo' }); assert.equal(w.st().st, 'wait'); assert.equal(w.t(2).st().st, 'half'); w.take(true); assert.ok(PR.held(w.p.led, SET)); });
test('11 naive 跟著版本走：隔週版沒測，證據不算夠', () => { const s = { ...SET, vers: { ...SET.vers, W: { sit: 'W', items: SET.vers.W.items } } }, w = world(s).t(0).learn().t(1).take(true, true).t(9).take(true, true), x = L.state(w.p.led, A); assert.deepEqual([x.now, x.solid], [4, false]); });
const CH = { id: 'x', lp: [A, B], opts: [1, 2, 3], reasons: [1, 2, 3], ans: 2, rans: 0, stuck: { [A]: ['opt1'], [B]: ['rsn1'] } }, ready = () => world().t(0).learn().t(1).take(true, true);
test('12 極限挑戰選到沒標的錯答案：照樣留紀錄，隔天才能再試，m 不變', () => { const w = ready(), a = L.m(w.p.led, A).v; PR.tryChal(w.p, CH, { a: 0, r: 2, sec: 60 }); assert.equal(PR.chal(w.p.led, CH, w.p.now(), true).st, 'wait'); assert.equal(L.m(w.p.led, A).v, a); assert.equal(PR.chal(w.t(2).p.led, CH, w.p.now(), true).n, 2); });
test('13 極限挑戰兩個學習點都算碰到', () => { const w = ready().t(5); PR.tryChal(w.p, CH, { a: 1, r: 0, sec: 60 }); w.t(8); w.p.rec({ lp: B, kind: 'prac' }); assert.equal(w.p.led.at(-1).gap, 3); });
test('挑戰的對錯照卡點記：錯在哪個點記哪個點；猜中率只算標了這個點的錯答案', () => {
  const w = ready(), r = PR.tryChal(w.p, CH, { a: 1, r: 0, sec: 60 }), [x, y] = w.p.led.slice(-2); assert.deepEqual([x.ok, y.ok, y.g, r.stuck], [false, true, 1 / 2, [A]]);
  const v = ready(), o = PR.tryChal(v.p, CH, { a: 2, r: 0, sec: 60 }); assert.equal(o.ok, true); assert.deepEqual(v.p.led.slice(-2).map(e => [e.ok, e.g, e.win]), [[true, 1 / 2, true], [true, 1 / 2, true]]);
});
test('A、B 都沒過，還沒看過的隔週版也能發證；W 也沒過才是新題準備中', () => { const w = world().t(0).learn().t(1).take(false, true).fix().t(3).take(true, false).fix().t(5), v = w.st(); assert.deepEqual([v.st, v.ver], ['ready', 'W']); assert.equal(w.take(false, true).fix().t(8).st().st, 'empty'); });
test('舊存檔的證明：只墊高徽章，不算現在會，也不算證據夠', () => { const s = L.state(run([teach(A, 0), { lp: A, kind: 'old', best: 3, at: at(0) }]), A); assert.deepEqual([s.best, s.now, s.solid], [3, 1, false]); });
