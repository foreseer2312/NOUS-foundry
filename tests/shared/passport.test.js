// 兩館共用的護照：一份存檔、只增不改、匯出匯入。
const test = require('node:test'), assert = require('node:assert/strict'), path = require('path');
const { open, KEY } = require(path.join(__dirname, '../../sources/prototypes/shared/passport.js'));
const mem = (init = {}) => { const d = { ...init }; return { d, getItem: k => d[k] ?? null, setItem: (k, v) => { d[k] = String(v); } }; };
const clock = iso => () => new Date(iso);

test('兩館讀同一份：量子館記的，半導體館打開就看得到', () => {
  const st = mem(), q = open(st, clock('2027-01-01T10:00:00Z')); q.rec({ lp: 'LP-QC-0201', kind: 'teach' });
  const s = open(st, clock('2027-01-01T11:00:00Z')); s.rec({ lp: 'LP-SEMI-0504', kind: 'teach' });
  assert.deepEqual(open(st).led.map(e => e.lp), ['LP-QC-0201', 'LP-SEMI-0504']);
});
test('兩個分頁同時開著，後寫的不會蓋掉先寫的', () => {
  const st = mem(), a = open(st, clock('2027-01-01T10:00:00Z')), b = open(st, clock('2027-01-01T10:01:00Z'));
  a.rec({ lp: 'LP-QC-0201', kind: 'teach' }); b.rec({ lp: 'LP-QC-0305', kind: 'teach' });
  assert.equal(open(st).led.length, 2);
});
test('時鐘往回撥，照實記，不把後來的紀錄都推到未來', () => {
  const st = mem(), a = open(st, clock('2027-01-05T10:00:00Z')); a.rec({ lp: 'LP-QC-0201', kind: 'teach' });
  const b = open(st, clock('2027-01-01T10:00:00Z')); assert.equal(b.rec({ lp: 'LP-QC-0201', kind: 'prac' }).at, '2027-01-01T10:00:00.000Z');
});
test('跳到明天：時間往後一天，之後的紀錄都標 sim', () => {
  const st = mem(), a = open(st, clock('2027-01-01T10:00:00Z')); assert.equal(a.rec({ lp: 'x', kind: 'teach' }).sim, undefined);
  a.skip(1); assert.equal(a.now().toISOString(), '2027-01-02T10:00:00.000Z'); assert.equal(a.rec({ lp: 'x', kind: 'prac' }).sim, 1);
});
test('匯出再匯入到另一台：一樣；壞掉的檔案不收，原本的不動', () => {
  const a = open(mem(), clock('2027-01-01T10:00:00Z')); a.rec({ lp: 'LP-QC-0201', kind: 'teach' });
  const b = open(mem()); assert.equal(b.load(a.dump()), 1); assert.equal(b.load(a.dump()), 0); assert.equal(b.led.length, 1);
  for (const bad of ['', '{}', '{"v":1,"led":[{"lp":3}]}', '<b>']) assert.equal(b.load(bad), null);
  assert.equal(b.led.length, 1);
});
test('存檔壞掉或瀏覽器不給存，也能玩', () => {
  assert.deepEqual(open(mem({ [KEY]: '{oops' })).led, []);
  const no = { getItem() { throw 0; }, setItem() { throw 0; } }; assert.ok(open(no).rec({ lp: 'x', kind: 'teach' }));
});
const QK = 'nous.fab.quantum.v1', story = o => JSON.stringify({ v: 1, node: 'home', ch: {}, fin: {}, mem: {}, cards: [], ev: [], ...o });
test('匯出帶故事進度：清掉瀏覽器，接得回走到哪一幕和貓記得的事', () => {
  const a = open(mem({ [QK]: story({ ch: { c1: 2 }, fin: { c0: '2027-01-01' }, mem: { 'c0.door': { v: '睡著' } } }) })), st = mem(), b = open(st); a.rec({ lp: 'x', kind: 'teach' }); assert.equal(b.load(a.dump()), 1);
  const s = JSON.parse(st.getItem(QK)); assert.deepEqual([s.ch.c1, s.fin.c0, s.mem['c0.door'].v], [2, '2027-01-01', '睡著']);
});
test('匯出不帶學生寫的那句話，也不帶玩的過程', () => {
  const t = open(mem({ [QK]: story({ note: '我的祕密問題', ev: [{ ev: 'guess' }] }) })).dump(); assert.doesNotMatch(t, /祕密/); assert.doesNotMatch(t, /"guess"/);
});
test('這台已經玩過的，接進來是合在一起：走完的章都留著，走到哪裡以這台為準', () => {
  const st = mem({ [QK]: story({ ch: { c2: 3 }, fin: { c0: 'a', c1: 'a' }, note: '留著', cards: ['c0.once'] }) }), b = open(st); b.load(open(mem({ [QK]: story({ ch: { c2: 1 }, fin: { c0: 'b' }, cards: ['c1.power'] }) })).dump());
  const s = JSON.parse(st.getItem(QK)); assert.deepEqual([s.ch.c2, s.fin.c0, s.fin.c1, s.note, s.cards.sort()], [3, 'a', 'a', '留著', ['c0.once', 'c1.power']]);
});
test('舊的匯出文字沒有故事，照樣讀得進來', () => { const b = open(mem()); assert.equal(b.load('{"v":1,"led":[{"lp":"x","kind":"teach","at":"2027-01-01T10:00:00.000Z"}]}'), 1); });
