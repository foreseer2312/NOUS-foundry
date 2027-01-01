// 第四批：真實的晶圓廠八站和十二台設備、九站的轉折、第一案的教學、黃燈到第三案、四個人看同一張紅點圖。node --test tests/v6/batch4.test.js
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), vm = require('node:vm'), P = __dirname + '/../../sources/prototypes/fab_v6/', D = '../../sources/prototypes/fab_v6/';
const Y = require(D + 'story.js'), { SCENES, CHAP } = Y, R = require(D + 'real.data.js');
const bare = t => t.replace(/<[^>]+>/g, ''), long = t => Math.max(...t.split(/<br>|(?<=[。！？])/).map(x => bare(x).length));
const step = (id, f) => SCENES[id].s.find(f), at = (id, f) => SCENES[id].s.findIndex(f);
const STN = (() => { const c = { STN: {} }; c.window = c; vm.createContext(c); for (let i = 0; i < 9; i++) vm.runInContext(fs.readFileSync(P + `st/u${i}.js`, 'utf8'), c); return c.STN; })();
const WHO = ['*', 'you', 'guang', 'shen', 'k', 'kui', 'yan', 'ma', 'bo', 'zha', 'feng'];
const okLine = ([w, t]) => { assert.ok(WHO.includes(w.split('.')[0]), w); assert.ok(long(t) <= 25, t); assert.doesNotMatch(t, /—|──|不是.+而是/, t); };

test('九件怪事每一件中間都翻一次：演在第二段以後，選一句，報告完有人提起', () => {
  assert.equal(Object.keys(STN).length, 9);
  for (const [k, s] of Object.entries(STN)) { const t = s.turn; assert.ok(t, k); const i = s.lps.findIndex(p => p.id === t.at); assert.ok(i >= 1 && i < s.lps.length - 1, `${k} 要在中間`);
    assert.ok(t.s.length >= 2 && t.o.length >= 2, k); [...t.s, ...t.back].forEach(okLine); assert.ok(long(t.c) <= 25);
    t.o.forEach(([say, re, back]) => { assert.ok(bare(say).length <= 14, say); assert.ok(re.length && back.length, k + say); [...re, ...back].forEach(okLine); });
    assert.doesNotMatch(JSON.stringify([t.s, t.c, t.o.map(x => x[0])]), /\d/, k + ' 轉折不能先給數字'); }
});
test('第一案：找到灰塵以後，三種出錯的地方都動手試過，再講給小葵聽', () => {
  assert.ok(at('3-4', x => x.do === 'faults') > at('3-4', x => x.view === 'lift')); assert.equal(Y.FAULTS.length, 2); Y.FAULTS.forEach(f => { assert.ok(long(f.t) <= 14); assert.ok(long(f.see) <= 25); });
  assert.ok(at('3-5', x => x.do === 'tell') < at('3-5', x => x.snd === 'ring')); assert.equal(Y.TELL.length, 3);
  for (const x of Y.TELL) { assert.match(x.q, /＿/); assert.ok(x.o[x.ans]); assert.ok(long(x.q) <= 25); assert.ok(long(x.no) <= 25); }
  assert.doesNotMatch(JSON.stringify([Y.TELL, Y.FAULTS]), /整片|整台|all/, '5 號機的題目，不能先講');
  assert.doesNotMatch(JSON.stringify(Y.SEATS), /針/, '測試站的謎底，不能先講');
});
test('黃燈到第三案：先跳出來，結案才翻得到，最後一次沒有提示', () => {
  const a = step('7-1', x => x.save === 'warn3'); assert.equal(a.o.length, 2); assert.doesNotMatch(JSON.stringify(a), /元件|封裝|漏電|膠|兩盞|兩站/, '不能先說是哪一站');
  assert.ok(at('7-1', x => x.save === 'warn3') > at('7-1', x => x.do === 'reports')); assert.ok(at('9-3', x => x.do === 'warnlog3') > at('9-3', x => x.stamp));
  const b = step('9-3', x => x.by?.[0] === 'warn3'); assert.equal(b.o.length, 2); assert.notDeepEqual(b.o[0], b.o[1]);
  const c = step('10-1', x => x.save === 'warn4'); assert.equal(c.o.length, 3); c.o.forEach(o => assert.ok(o[1].length)); assert.doesNotMatch(JSON.stringify(c), /失望|怎麼又|錯了/);
  assert.equal(Y.WARN3.length, 2);
});
test('四個人看同一張紅點圖：在填方向卡以前，四個人看的都不一樣', () => {
  assert.ok(at('10-4', x => x.do === 'seats') >= 0 && at('10-4', x => x.do === 'seats') < at('10-4', x => x.dir)); assert.deepEqual(Y.SEATS.map(s => s.who).sort(), ['guang', 'k', 'kui', 'shen']);
  for (const k of ['job', 'see', 'why']) { assert.equal(new Set(Y.SEATS.map(s => s[k])).size, 4); Y.SEATS.forEach(s => assert.ok(long(s[k]) <= 25, s[k])); }
  const c = step('10-4', x => x.save === 'seat'); assert.equal(c.o.length, 5); Y.SEATS.forEach((s, i) => assert.ok(c.o[i][0].includes(s.job))); assert.ok(at('10-4', x => x.save === 'seat') < at('10-4', x => x.dir));
});

const RK = ['design', 'sand', 'clean', 'film', 'litho', 'etch', 'wire', 'test'], DK = ['writer', 'puller', 'oht', 'depo', 'track', 'scan', 'sem', 'etcher', 'implant', 'cmp', 'prober', 'dicer'];
test('真實的晶圓廠：八站、十二台，每張卡兩個以上獨立來源，寫查看日期', () => {
  assert.deepEqual(Object.keys(R.REAL), RK); assert.deepEqual(Object.keys(R.DEV).sort(), [...DK].sort());
  const site = u => new URL(u).host.split('.').slice(/\.(com|edu|org|gov)\.tw$/.test(new URL(u).host) ? -3 : -2).join('.');
  for (const [k, x] of [...Object.entries(R.REAL), ...Object.entries(R.DEV)]) { assert.ok(new Set(x.src.map(s => site(s.u))).size >= 2, k + ' 來源不夠'); x.src.forEach(s => { assert.match(s.u, /^https?:/); assert.ok(s.t); }); assert.match(x.seen, /^20\d\d-\d\d-\d\d$/); assert.doesNotMatch(JSON.stringify(x), /fab24hr|待查/); }
});
test('每一站都先猜、走一圈、看誰在上班；每台都寫做什麼、怎麼做到、誰在顧', () => {
  for (const [k, x] of Object.entries(R.REAL)) { const g = x.s[0]; assert.ok(g.guess?.length >= 3 && g.guess[g.ans], k); assert.ok(x.s.some(s => s.steps?.length >= 3), k); assert.ok(x.s.some(s => s.cmp?.length >= 2 || s.gens), k); assert.ok(x.s.at(-1).jobs?.length >= 2, k); assert.ok(x.dev.length && x.dev.every(d => R.DEV[d]), k); }
  for (const [k, x] of Object.entries(R.DEV)) { assert.ok(x.job && x.how.length >= 2 && x.who.length && x.maker.length && x.big.length, k); }
  assert.deepEqual(Object.values(R.REAL).flatMap(x => x.dev).sort(), [...DK].sort(), '每台設備剛好在一站裡');
});
test('真實的晶圓廠：每行 25 字內；無塵室不說破 3 號機的謎底', () => {
  const walk = (o, f) => { if (typeof o === 'string') { if (!/^https?:|^[\w.:-]*$/.test(o)) f(o); } else if (o && typeof o === 'object') Object.entries(o).forEach(([k, v]) => !['src', 'en'].includes(k) && walk(v, f)); };
  walk([R.REAL, R.DEV], t => { assert.ok(long(t) <= 25, t); assert.doesNotMatch(t, /—|──|不是.+而是/, t); });
  assert.doesNotMatch(JSON.stringify([R.REAL.clean, R.DEV.oht]), /墊高|台子|焦距|對不到焦/);
});
test('數位站的轉折，不先講出後面計分題要劃掉的那一招', () => { const y = require('fs').readFileSync(require('path').join(__dirname, '../../halls/semi/fab/u1.yaml'), 'utf8'), i = y.indexOf('    turn:'); assert.doesNotMatch(y.slice(i, y.indexOf('      back:', i)), /時脈/); });
test('往元件站的連結，不說破「熱了就漏」', () => { assert.doesNotMatch(require('fs').readFileSync(require('path').join(__dirname, '../../sources/prototypes/fab_v6/real.js'), 'utf8'), /一熱|越熱/); });
