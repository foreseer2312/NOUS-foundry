// 第二批：被按掉的黃燈、等晶片的人、名詞白話、真實的晶圓廠。node --test tests/v6/batch2.test.js
const test = require('node:test'), assert = require('node:assert/strict'), D = '../../sources/prototypes/fab_v6/';
const C = require(D + 'chip.model.js'), { SCENES, CHAP } = require(D + 'story.js'), T = require(D + 'terms.js'), R = require(D + 'real.data.js');
const bare = t => t.replace(/<[^>]+>/g, ''), long = t => Math.max(...t.split(/<br>|(?<=[。！？])/).map(x => bare(x).length));
const U = Object.keys(C.USES), step = (id, f) => SCENES[id].s.find(f);

test('黃燈：第一天跳出來，後來翻得到，最後有人提起', () => {
  const a = step('1-3', x => x.save === 'warn'); assert.equal(a.o.length, 2);
  const L = CHAP.D3.s; assert.deepEqual(L.slice(L.indexOf('3-4'), L.indexOf('3-5') + 1), ['3-4', '3-6', '3-5']);
  assert.ok(step('3-6', x => x.do === 'warnlog'));
  for (const id of ['1-3', '3-6', '4-1']) { const b = step(id, x => x.by?.[0] === 'warn'); assert.equal(b.o.length, 2, id + ' 兩種選擇都要有人接話'); assert.notDeepEqual(b.o[0], b.o[1]); }
});
test('黃燈跳出來的時候，不能先說破位置，也不能說破 5 號機', () => {
  assert.doesNotMatch(JSON.stringify(step('1-3', x => x.save === 'warn')), /右上|灰塵|台子/);
  assert.doesNotMatch(JSON.stringify(SCENES['4-1']), /5 號機|整台/);
});
test('每顆晶片都有人在等，信裡提得到名字和重做過的那一道', () => {
  for (const u of U) { const w = C.USES[u].wait; assert.ok(w.who && w.say); assert.ok(long(w.say) <= 25, w.say);
    const a = C.letter({ u, name: '甲乙', m: 'expo' }), b = C.letter({ u, name: '甲乙', m: '' }), old = C.letter({ u, name: '甲乙' });
    for (const x of [a, b, old]) { assert.ok(x.length >= 3); assert.match(x.join(''), /甲乙/); x.forEach(t => assert.ok(long(t) <= 25, t)); assert.doesNotMatch(x.join(''), /undefined/); }
    assert.match(a.join(''), /曝光/); assert.notDeepEqual(a, b); assert.doesNotMatch(old.join(''), /一次/, '舊晶片沒有紀錄，不能亂說'); }
  assert.equal(new Set(U.map(u => C.USES[u].wait.who)).size, 5);
});
test('重做最多的那一道', () => { assert.equal(C.most({}), ''); assert.equal(C.most({ coat: 1, etch: 3 }), 'etch'); });
test('名詞：每句最多三個，解釋短，故事裡真的有', () => {
  const all = JSON.stringify(SCENES); for (const [k, v] of Object.entries(T.TERMS)) { assert.ok(all.includes(k), k); v.forEach(t => assert.ok(t.length <= 25, t)); assert.ok(v.length <= 2, k); }
  assert.ok(T.termsIn(Object.keys(T.TERMS).join('、')).length === 3); assert.deepEqual(T.termsIn('今天天氣很好'), []); assert.equal(T.termsIn('晶圓在晶圓盒裡').filter(x => x === '晶圓').length, 1);
});
test('名詞的解釋不能提前說破 3 號機的謎底', () => { assert.doesNotMatch(JSON.stringify(T.TERMS), /高一點|墊高|偏高|灰塵|台子/); });
test('沒跳過黃燈的舊存檔，不會被問「這次怎麼辦」', () => { assert.equal(step('4-1', x => x.save === 'warn2').need, 'warn'); assert.ok(!SCENES['4-1'].s.some(x => typeof x === 'string' && /黃燈/.test(x))); });
test('曝光機卡：兩個以上的來源、有查看日期；每行 25 字內', () => {
  const c = R.DEV.scan; assert.ok(new Set(c.src.map(s => new URL(s.u).host)).size >= 2); c.src.forEach(s => { assert.match(s.u, /^https:/); assert.ok(s.t); }); assert.match(c.seen, /^20\d\d-\d\d-\d\d$/);
  const words = []; const walk = o => { if (typeof o === 'string') { if (!/^https:|^\w[\w.:-]*$/.test(o)) words.push(o); } else if (o && typeof o === 'object') Object.entries(o).forEach(([k, v]) => k !== 'src' && walk(v)); }; walk(R); words.forEach(t => assert.ok(long(t) <= 25, t));
});
