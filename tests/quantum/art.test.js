// 量子館的圖：劇本裡叫得到的每一幕，都要有檔案；檔案也都要有人用。
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('fs'), path = require('path');
const DIR = path.join(__dirname, '../../sources/prototypes/fab_quantum'), { ART, FIG, squares, catFace } = require(path.join(DIR, 'art.js')), CASES = require(path.join(DIR, 'cases.js'));
const arts = []; (function walk(x) { if (Array.isArray(x)) x.forEach(walk); else if (x && typeof x === 'object') for (const [k, v] of Object.entries(x)) k === 'art' ? arts.push(v) : walk(v); })(CASES.ch); arts.push(...CASES.ch.filter(c => c.year).map(c => ['timewin', String(c.year)]));   // 每章開場的那年
const imgs = h => [...h.matchAll(/img\/([\w-]+\.webp)/g)].map(m => m[1]), draw = a => ART[a[0]](...a.slice(1));
const used = new Set([...arts.map(draw), ...['', '哼', '疑', '服', '睡'].map(catFace)].flatMap(imgs));

test('劇本的每一幕都畫得出來，圖檔都在', () => {
  assert.ok(arts.length > 45);
  for (const a of arts) { const f = imgs(draw(a)); assert.equal(f.length, 1, a.join()); assert.ok(fs.existsSync(path.join(DIR, 'img', f[0])), f[0]); }
  for (const m of ['', '哼', '疑', '服', '睡']) assert.ok(fs.existsSync(path.join(DIR, 'img', imgs(catFace(m))[0])), m);
});
test('沒有用不到的圖檔', () => assert.deepEqual(fs.readdirSync(path.join(DIR, 'img')).filter(f => !used.has(f)), []));
test('方塊：畫出幾格就是幾格；塞不下的畫在外面', () => {
  const n = (h, c) => (h.match(new RegExp(`class="${c}"`, 'g')) || []).length;
  assert.equal(n(squares(30), 'cell'), 9); assert.equal(n(squares(20, 2), 'base'), 2); assert.equal(n(squares(20, 2), 'more'), 0);
  const w = squares(20, 2, 3); assert.equal(n(w, 'more'), 2); assert.equal(n(w, 'spill'), 1); assert.match(w, /塞了 5 格，搬得動 4 格/);
  assert.equal(n(FIG.cool(), 'cell'), 1 + 4 + 9);
});
test('序章的圖：實驗室不標溫度，銅板分清楚兩種', () => {
  assert.deepEqual(imgs(ART.lab()), ['fridge.webp']); assert.doesNotMatch(ART.lab(), /300 K/);
  assert.match(FIG.coin(), /早就定了/); assert.match(FIG.coin(), /還沒定/);
});
test('年份和溫度由程式寫上去', () => {
  assert.match(ART.timewin('1908'), /1908 年/); assert.match(ART.fridge(2, { door: '1928' }), /1928/);
  for (const t of ['約 300 K', '約 50 K', '約 4 K', '約 0.1 K', '約 10 mK']) assert.ok(ART.fridge(0).includes(t), t);
});
