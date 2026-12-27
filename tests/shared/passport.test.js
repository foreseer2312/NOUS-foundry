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
