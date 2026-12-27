// S2 審查（2026-12-27）的必改項：每一條都是實際跑得出來的漏洞。
const test = require('node:test'), assert = require('node:assert/strict'), path = require('path');
const D = '../../sources/prototypes/shared/', [LM, PR, { open }] = ['learner', 'proof', 'passport'].map(f => require(path.join(__dirname, D, f + '.js')));
const A = 'LP-QC-0201', B = 'LP-QC-0305', at = (d, h = 10) => new Date(Date.UTC(2027, 0, 1 + d, h)).toISOString();
const it = (v, src) => ({ type: 'tier', q: '題' + v, opts: [1, 2, 3], reasons: [1, 2, 3], ans: 0, rans: 0, src });
const SET = { id: 'qc.c3', slots: [{ id: 'a', lp: A, can: '甲' }, { id: 'b', lp: B, can: '乙' }], vers: { A: { sit: 'A', naive: .1, items: [it('A'), it('A')] }, B: { sit: 'B', naive: .1, items: [it('B'), it('B')] }, W: { sit: 'W', naive: .1, items: [it('W', 'LP-QC-0201#難'), it('W', 'LP-QC-0305#中')] } } };
function world(set = SET) { const d = {}; let now = 0; const p = open({ getItem: k => d[k] ?? null, setItem: (k, v) => { d[k] = v; } }, () => new Date(now)); return { p, t(x, h = 10) { now = +new Date(at(x, h)); return this; }, learn() { p.rec({ lp: A, kind: 'teach' }); p.rec({ lp: B, kind: 'teach' }); return this; }, take(a = true, b = true) { PR.answer(p, set, { ok: a, sec: 60, said: '' }); PR.answer(p, set, { ok: b, sec: 60, said: '' }); return this; }, day: () => new Date(now) }; }

test('證明題沒寫情境或題號，這一輪無效', () => {
  for (const cut of ['ctx', 'item']) { const e = lp => { const x = { lp, kind: 'proof', pid: 'p', item: 'i' + lp, ctx: 'c', ok: true, g: .1, hint: 0, try: 1, sec: 60, est: 60, naive: .1, at: at(1) }; delete x[cut]; return x; };
    const l = [{ lp: A, kind: 'teach', at: at(0) }, { lp: B, kind: 'teach', at: at(0) }, e(A), e(B)].reduce(LM.add, []); assert.equal(LM.state(l, A).now, 1, cut); }
});
test('naive 是 null：不算證據夠', () => { const s = { ...SET, vers: Object.fromEntries(Object.entries(SET.vers).map(([k, v]) => [k, { ...v, naive: null }])) }, w = world(s).t(0).learn(); for (const d of [1, 9]) { w.t(d); PR.answer(w.p, s, { ok: true, sec: 60 }); PR.answer(w.p, s, { ok: true, sec: 60 }); } assert.equal(LM.state(w.p.led, A).best, 4); assert.equal(LM.state(w.p.led, A).solid, false); assert.equal(PR.held(w.p.led, s).share, false); });
test('點開證明的原題，一小時後考隔週題，不換金', () => { const w = world().t(0).learn().t(1).take().t(9, 9); PR.peek(w.p, SET); assert.equal(PR.view(w.p.led, SET, w.t(9, 10).day()).st, 'held'); w.take(); assert.equal(LM.state(w.p.led, A).best, 3); });
test('隔週題沿用原題號：學的時候做過同一題，就不算', () => { const w = world().t(0).learn(); w.p.rec({ lp: A, kind: 'meas', item: 'LP-QC-0201#難', ok: true, hint: 0, try: 1, g: .1, sec: 60, est: 60 }); w.t(1).take().t(9).take(); assert.equal(LM.state(w.p.led, A).best, 3); });
test('兩台裝置合併：當天看過講解的證明，重算後無效', () => {
  const a = world().t(0).learn().t(1, 12).take(), b = world().t(1, 9); b.p.rec({ lp: A, kind: 'demo' }); assert.equal(LM.state(a.p.led, A).now, 3);
  a.p.load(b.p.dump()); assert.equal(LM.state(a.p.led, A).now, 1); assert.equal(PR.held(a.p.led, SET), null);
});
test('匯入別人的檔，不帶進對方的跳日天數', () => { const a = world().t(0), b = world().t(0); b.p.skip(9); b.p.rec({ lp: A, kind: 'teach' }); a.p.load(b.p.dump()); assert.equal(a.p.shift, 0); });
test('用跳日拿到的證明標成測試用，不給別人看', () => { const w = world().t(0).learn(); w.p.skip(1); w.take(); const c = PR.held(w.p.led, SET); assert.equal(c.sim, true); assert.equal(c.share, false); });
const CH = { id: 'x', lp: [A, B], opts: [1, 2, 3], reasons: [1, 2, 3], ans: 2, rans: 0, stuck: { [A]: ['opt1'], [B]: ['opt0'] } };
test('極限挑戰：第一次就過才寫「我能」；試了幾次才過，寫想了幾次', () => {
  const w = world().t(0).learn().t(1).take(); PR.tryChal(w.p, CH, { a: 0, r: 0, sec: 60 }); w.t(2); PR.tryChal(w.p, CH, { a: 2, r: 0, sec: 60 }); assert.deepEqual([PR.chal(w.p.led, CH, w.day(), true).st, PR.chal(w.p.led, CH, w.day(), true).n], ['done', 2]);
});
test('極限挑戰看現在還會不會：隔週剛答錯的人，先不開', () => { const w = world().t(0).learn().t(1).take().t(9).take(false, true); assert.equal(PR.chal(w.p.led, CH, w.day(), true).st, 'locked'); });
