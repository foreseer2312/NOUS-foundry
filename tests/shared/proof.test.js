// 兩館共用的證明、徽章、極限挑戰：照 A6 定案（2026-12-27）乙、丙、丁。全部從護照紀錄重算。
const test = require('node:test'), assert = require('node:assert/strict'), path = require('path');
const D = '../../sources/prototypes/shared/', { open } = require(path.join(__dirname, D, 'passport.js')), PR = require(path.join(__dirname, D, 'proof.js')), LM = require(path.join(__dirname, D, 'learner.js'));

const A = 'LP-QC-0201', B = 'LP-QC-0305';
const it = (s, v) => ({ type: 'tier', q: `題${s}${v}`, opts: [1, 2, 3], reasons: [1, 2, 3], ans: 0, rans: 0 });
const SET = { id: 'qc.c3', hall: 'quantum', kind: 'chapter', name: '對上頻率', slots: [{ id: 'pitch', lp: A, can: '甲' }, { id: 'ohm', lp: B, can: '乙' }], vers: Object.fromEntries(['A', 'B', 'W'].map(v => [v, { sit: '情境' + v, naive: .1, items: [it('甲', v), it('乙', v)] }])) };
/* 假的瀏覽器：時鐘自己撥。t(天, 時) */
function world(set = SET) { const d = {}; let now = +new Date(2027, 0, 1, 10); const p = open({ getItem: k => d[k] ?? null, setItem: (k, v) => { d[k] = v; } }, () => new Date(now));
  const w = { p, set, t(day, h = 10, m = 0) { now = +new Date(2027, 0, 1 + day, h, m); return w; }, teach() { set.slots.forEach(s => p.rec({ lp: s.lp, kind: 'teach' })); return w; }, st: () => PR.view(p.led, set, p.now()), take(...oks) { for (const ok of oks) PR.answer(p, set, { ok, sec: 60, said: '我選的' }); return w; }, fix() { PR.repaired(p, set); return w; } }; return w; }

test('還沒教完，不能考', () => { const w = world(); assert.equal(w.st().st, 'locked'); w.p.rec({ lp: A, kind: 'teach' }); assert.equal(w.st().st, 'locked'); });
test('教完當天等隔天；換了日期又滿 8 小時才開', () => {
  const w = world().t(0, 20).teach(); assert.equal(w.st().st, 'wait');
  assert.equal(w.t(1, 0, 10).st().st, 'wait'); assert.equal(w.t(1, 3).st().st, 'wait'); assert.equal(w.t(1, 4).st().st, 'ready');
});
test('跨午夜 20 分鐘，考不到；硬送答案也不算證明', () => {
  const w = world().t(0, 23, 50).teach().t(1, 0, 10); assert.equal(w.st().st, 'wait'); w.take(true, true); assert.equal(PR.held(w.p.led, SET), null);
});
test('兩題第一次都對，拿到證明：有日期、隔幾天、原題和自己選的答案', () => {
  const c = PR.held(world().teach().t(1).take(true, true).p.led, SET);
  assert.equal(c.gap, 1); assert.deepEqual(c.items.map(x => [x.can, x.q, x.said]), [['甲', '題甲A', '我選的'], ['乙', '題乙A', '我選的']]);
});
test('第一題送出後重新整理，接第二題，同一輪', () => { const w = world().teach().t(1).take(true), v = w.st(); assert.deepEqual([v.st, v.step, v.ver], ['half', 1, 'A']); assert.ok(PR.held(w.take(true).p.led, SET)); });
test('一對一錯：沒有證明，先補錯的那題，補完隔天考 B 版兩題', () => {
  const w = world().teach().t(1).take(true, false), v = w.st(); assert.deepEqual([v.st, v.wrong], ['repair', [1]]);
  assert.equal(w.t(3).st().st, 'repair', '沒補就不開放重考'); w.fix(); assert.equal(w.st().st, 'wait');
  const r = w.t(4).st(); assert.deepEqual([r.st, r.ver, r.n], ['ready', 'B', 2]); assert.ok(PR.held(w.take(true, true).p.led, SET));
});
test('補救不進模型', () => { const w = world().teach().t(1).take(true, false), b = LM.m(w.p.led, B).v; w.fix(); assert.equal(LM.m(w.p.led, B).v, b); });
test('看了解說或工具卡，隔天重新數', () => { const w = world().teach().t(1); w.p.rec({ lp: A, kind: 'demo' }); assert.equal(w.st().st, 'wait'); assert.equal(w.t(2).st().st, 'ready'); });
test('隔週：離最後一次碰到滿 7 天，用 W 版；過了兩格都換金，寫實際隔幾天', () => {
  const w = world().teach().t(1).take(true, true); assert.equal(w.t(7).st().st, 'held'); w.p.rec({ lp: A, kind: 'demo' });
  assert.equal(w.t(9).st().st, 'held', '中間看過卡，重新數'); const v = w.t(15).st(); assert.deepEqual([v.st, v.ver], ['week', 'W']);
  w.take(true, true); const c = PR.held(w.p.led, SET); assert.equal(c.gold, 8); assert.equal(w.st().st, 'gold'); assert.equal(PR.seg(w.p.led, A), 'gold');
});
test('隔週沒過：證明和徽章不收回，現在的程度會退', () => {
  const w = world().teach().t(1).take(true, true).t(9).take(false, true); assert.ok(PR.held(w.p.led, SET)); assert.equal(PR.seg(w.p.led, A), 'on'); assert.equal(LM.state(w.p.led, A).now, 1); assert.equal(w.st().st, 'repair');
});
test('一次作答，兩處同時亮：六角章和兩段圓章', () => { const w = world().teach(); assert.deepEqual([PR.seg(w.p.led, A), PR.held(w.p.led, SET)], ['none', null]); w.t(1).take(true, true); assert.deepEqual([PR.seg(w.p.led, A), PR.seg(w.p.led, B)], ['on', 'on']); });
test('只有證明題點得亮：其他每一種紀錄都不行', () => { const w = world(); for (const kind of Object.keys(require(path.join(__dirname, D, 'rules.data.js')).kinds).filter(k => k !== 'proof' && k !== 'old')) for (const d of [0, 1, 9]) { w.t(d); w.p.rec({ lp: A, kind, ok: true, hint: 0, try: 1, g: .1, sec: 60, est: 60, item: kind + d, ctx: kind + d, pid: kind }); } assert.equal(PR.seg(w.p.led, A), 'none'); });
test('題目太好猜：證明照發，但不列進給別人看的那頁', () => {
  for (const [naive, shown] of [[.1, true], [.48, false], [undefined, false]]) { const w = world({ ...SET, vers: { ...SET.vers, A: { ...SET.vers.A, naive } } }).teach().t(1).take(true, true), c = PR.held(w.p.led, w.set); assert.equal(c.share, shown); }
});
test('兩版的情境要不同：同一個情境再考，不算', () => { const s = { ...SET, vers: { A: SET.vers.A, B: { ...SET.vers.B, sit: '情境A' } } }, w = world(s).teach().t(1).take(true, false).fix().t(3).take(true, true); assert.equal(PR.held(w.p.led, s), null); });

const CH = { id: 'x_qc2', hall: 'quantum', lp: [A, B], opts: [1, 2, 3], reasons: [1, 2, 3], ans: 2, rans: 0, stuck: { [A]: ['opt1', 'rsn1'], [B]: ['opt0', 'rsn2'] } };
const ready = () => world().teach().t(1).take(true, true);
test('極限挑戰：兩個學習點都有證明、下一扇門也開了，才出現', () => { const w = world().teach(); assert.equal(PR.chal(w.p.led, CH, w.p.now(), true).st, 'locked'); const r = ready(); assert.equal(PR.chal(r.p.led, CH, r.p.now(), false).st, 'locked'); assert.equal(PR.chal(r.p.led, CH, r.p.now(), true).st, 'open'); });
test('過了：星芒，兩個學習點都進模型，階梯不動', () => { const w = ready(), m = LM.m(w.p.led, A).v, r = PR.tryChal(w.p, CH, { a: 2, r: 0, sec: 90 }); assert.equal(r.ok, true); assert.equal(PR.chal(w.p.led, CH, w.p.now(), true).st, 'done'); assert.ok(LM.m(w.p.led, A).v > m); assert.equal(LM.state(w.p.led, A).best, 3); });
test('沒過：說得出卡在哪個學習點；選再想想，隔天同一題，過了照算', () => {
  const w = ready(), r = PR.tryChal(w.p, CH, { a: 0, r: 0, sec: 90 }); assert.deepEqual([r.ok, r.stuck], [false, [B]]); assert.equal(PR.chal(w.p.led, CH, w.p.now(), true).st, 'wait');
  w.t(2); assert.equal(PR.chal(w.p.led, CH, w.p.now(), true).st, 'open'); assert.equal(PR.tryChal(w.p, CH, { a: 2, r: 0, sec: 90 }).ok, true); assert.equal(PR.chal(w.p.led, CH, w.p.now(), true).st, 'done');
});
test('重試不再進模型', () => { const w = ready(); PR.tryChal(w.p, CH, { a: 0, r: 0, sec: 90 }); const b = LM.m(w.p.led, B).v; w.t(2); PR.tryChal(w.p, CH, { a: 2, r: 0, sec: 90 }); assert.equal(LM.m(w.p.led, B).v, b); });
test('看了解答：收進看過的難題，不再發，也不扣任何東西', () => { const w = ready(); PR.tryChal(w.p, CH, { a: 0, r: 0, sec: 90 }); PR.showChal(w.p, CH); assert.equal(PR.chal(w.t(30).p.led, CH, w.p.now(), true).st, 'shown'); assert.ok(PR.held(w.p.led, SET)); assert.equal(PR.seg(w.p.led, A), 'on'); });

test('證明上的原題連情境一起留，只留問句看不懂在問什麼', () => {
  const s = JSON.parse(JSON.stringify(SET)); s.vers.A.items[0].ctx = '科學營的情境'; s.vers.A.items[0].q = '會怎樣？';
  const led = []; const p = { get led() { return led; }, sync() {}, now: () => new Date('2027-01-02T10:00:00'), rec(e) { led.push({ ...e, at: this.now().toISOString(), day: '2027-01-02' }); return led[led.length - 1]; } };
  for (const lp of PR.lpsOf(s)) led.push({ lp, kind: 'teach', at: new Date('2027-01-01T10:00:00').toISOString(), day: '2027-01-01' });
  PR.answer(p, s, { ok: true, said: 'x' });
  assert.match(led[led.length - 1].q, /科學營的情境\n會怎樣？/);
});

/* 2026-12-28 檢視定案：太好猜的題不換金、不發；三版用完說實話；同一次預測只算一次 */
const easyW = n => ({ ...SET, vers: { ...SET.vers, W: { ...SET.vers.W, naive: n } } });
test('隔週題太好猜：不發這一版，改用還沒考過、守得住的那一版', () => {
  const w = world(easyW(.44)).teach().t(1).take(true, true).t(9), v = w.st(); assert.deepEqual([v.st, v.ver], ['week', 'B']);
});
test('守得住的版本都用完了：說隔週題準備中，不給金色', () => {
  const s = easyW(.44); s.vers.B.naive = .5; const w = world(s).teach().t(1).take(true, true).t(9), v = w.st(); assert.deepEqual([v.st, v.empty], ['held', true]); s.vers.B.naive = .1;
});
test('以前考過太好猜的隔週題：金色不算，也不說隔了幾天', () => {
  const w = world().teach().t(1).take(true, true).t(9).take(true, true); assert.equal(PR.held(w.p.led, SET).gold, 8); assert.equal(PR.held(w.p.led, easyW(.44)).gold, null);
});
test('給別人看的隔週：只看那一版守不守得住，第一次太好猜的不靠它混過去', () => {
  const s = { ...SET, vers: { ...SET.vers, A: { ...SET.vers.A, naive: .48 } } }, w = world(s).teach().t(1).take(true, true); assert.equal(PR.held(w.p.led, s).share, false);
  w.t(9).take(true, true); const c = PR.held(w.p.led, s); assert.deepEqual([c.share, c.gold], [true, 8]);
});
test('每一版都考過、還沒有證明：補救時先說沒有新題，補完是「用完了」，不再等', () => {
  const w = world().teach().t(1).take(false, true); assert.equal(w.st().empty, undefined); w.fix().t(3).take(false, true).fix().t(5).take(false, true);
  assert.deepEqual([w.st().st, w.st().empty], ['repair', true]); w.fix(); assert.deepEqual([w.st().st, w.t(9).st().st], ['empty', 'empty']);
});
test('什麼時候可以考：說得出今天幾點、明天、哪一天', () => {
  const w = world().t(0, 23).teach(), say = () => PR.when(w.st(), w.p.now()); assert.equal(say(), '明天 7:00');
  w.t(1, 5); assert.equal(say(), '今天 7:00'); assert.equal(PR.when(world().t(0, 10).teach().st(), new Date(2027, 0, 1, 10)), '明天');
  const h = world().teach().t(1).take(true, true); assert.equal(PR.when(h.st(), h.p.now()), '1 月 9 日'); assert.equal(h.t(9, 0, 1).st().st, 'week');
});
test('匯入的證明看得出來：標由匯入帶來；自己這台考的不標', () => {
  const a = world().teach().t(1).take(true, true), b = world(); assert.ok(!PR.held(a.p.led, SET).imp); b.p.load(a.p.dump()); assert.equal(PR.held(b.p.led, SET).imp, true); a.p.load(a.p.dump()); assert.ok(!PR.held(a.p.led, SET).imp);
});
