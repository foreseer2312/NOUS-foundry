// 晶片背後的工程師：十二種工程師、每一段製程的流程、影片和圖。node --test tests/v6/tour.test.js
const test = require('node:test'), assert = require('node:assert/strict'), fs = require('node:fs'), P = __dirname + '/../../sources/prototypes/fab_v6/', D = '../../sources/prototypes/fab_v6/';
const T = require(D + 'tour.data.js'), { DEV } = require(D + 'real.data.js'), ARTS = new Function(fs.readFileSync(P + 'art.data.js', 'utf8') + ';return ARTS')();
const bare = t => t.replace(/<[^>]+>/g, ''), long = t => Math.max(...t.split(/<br>|(?<=[。！？])/).map(x => bare(x).length)), has = f => fs.existsSync(P + f);
const J = Object.entries(T.jobs), C = Object.entries(T.procs), words = o => JSON.stringify(o).replace(/"u":"[^"]*"/g, '');
/* 新圖和新影片先排好位置，還沒到就先跳過，所以每一段至少要有一格現在就看得到 */
const isFilm = n => /^film_/.test(n), okPic = n => isFilm(n) ? has(`film/${n}.mp4`) : has(`img/${n}.webp`), now = n => n in ARTS ? has(ARTS[n].img || ARTS[n].clip || '-') : okPic(n);

test('十二種工程師分成幾類，每一位只出現一次，設計到封裝測試都有', () => {
  const all = T.groups.flatMap(g => g.jobs); assert.equal(J.length, 12); assert.deepEqual([...all].sort(), J.map(x => x[0]).sort());
  for (const k of ['digital', 'analog', 'mask', 'mat', 'fac', 'equip', 'litho', 'thin', 'device', 'integ', 'test', 'pack']) assert.ok(T.jobs[k], k);
  T.groups.forEach(g => { assert.ok(g.t.length <= 8); assert.ok(long(g.l) <= 25, g.l); });
});
test('每一位：定妝照、穿什麼和為什麼、在哪裡、一天做什麼、遊戲裡去哪裡試', () => {
  for (const [k, j] of J) { assert.ok(ARTS[j.pic]?.img && has(ARTS[j.pic].img), k); assert.equal(ARTS[j.pic].img.length > 0, true); assert.ok(j.t && j.say && j.at, k); assert.ok(j.wear.length >= 2 && j.wear.every(w => w.length === 2), k); assert.ok(j.day.length >= 3, k); assert.equal(j.play.length, 3, k); assert.ok(j.src.length, k); assert.match(j.seen, /^20\d\d-\d\d-\d\d$/);
    assert.ok(C.some(([, p]) => p.who.includes(k)), k + ' 沒有負責的製程'); }
});
test('每一段製程：一到兩種工程師、三步以上的流程、影片或圖都真的有、有來源', () => {
  assert.ok(C.length >= 20);
  for (const [k, p] of C) { assert.ok(p.who.length >= 1 && p.who.length <= 2 && p.who.every(w => T.jobs[w]), k); assert.ok(p.steps.length >= 3 && p.steps.every(s => s.length === 2), k); assert.ok(p.media.some(([n]) => now(n)), k + ' 現在沒有圖');
    p.media.forEach(([n, cap]) => { assert.ok(n in ARTS || okPic(n), `${k} 沒有 ${n}`); assert.ok(cap, k + n); }); (p.dev || []).forEach(d => assert.ok(DEV[d], d)); assert.ok(p.src.length, k); [...p.src, ...T.jobs[p.who[0]].src].forEach(s => { assert.match(s.u, /^https?:/); assert.ok(s.t); }); assert.match(p.seen, /^20\d\d-\d\d-\d\d$/); }
});
test('玩過的製程都收進來：八道的影片、十二台設備、從石英到測試和封裝', () => {
  const m = new Set(C.flatMap(([, p]) => p.media.map(x => x[0])));
  for (const n of ['p_film', 'p_coat', 'p_expo', 'p_dev', 'p_etch', 'p_clean', 'p_test', 'p_pack', 'film_e', 'film_f', 'film_saw', 'ship']) assert.ok(m.has(n), n);
  assert.deepEqual([...new Set(C.flatMap(([, p]) => p.dev || []))].sort(), Object.keys(DEV).sort());
});
test('一行二十五個字以內，沒有內部代號，也不寫製作過程', () => {
  const walk = o => typeof o === 'string' ? assert.ok(long(o) <= 25, o) : o && typeof o === 'object' && Object.entries(o).forEach(([q, v]) => q !== 'src' && walk(v)); walk(T.lead); walk(T.jobs); walk(T.procs);
  assert.doesNotMatch(words(T), /待查|fab24hr|——|測試版|原型|企業版|客戶版|[AS][1-7]\b/);
});
test('重新查證後更正的說法：舊的不再出現，新的寫清楚（realism/evidence_tour.md 第二輪）', () => {
  const w = bare(words(T)), all = w + bare(words(require(D + 'real.data.js')));
  for (const x of ['把石英變成又純又圓', '手套和口罩：', '壓力放掉', '一輪長一層，做幾輪就有幾層', '紫色的光是電漿', '叫搬運系統工程師', '扳手、量表', '一顆一顆量，把壞的', '圖案是晶片上的 4 倍大']) assert.ok(!w.includes(x), x);
  assert.ok(!all.includes('十五層'), '接線層數兩邊要一致');
  const p = k => bare(words(T.procs[k])), j = k => bare(words(T.jobs[k]));
  assert.match(p('logic'), /後端工程師/); assert.match(p('sand'), /原料工廠/); assert.match(p('wash'), /專門顧清洗/); assert.match(p('dope'), /擴散/); assert.match(p('move'), /AMHS/); assert.match(p('check'), /故障分析工程師/); assert.match(p('keep'), /大氣壓/);
  assert.match(j('mat'), /工作服和髮帽/); assert.match(j('fac'), /機房/); assert.match(j('thin'), /好幾組/); assert.match(p('move'), /圖裡畫得比較少/);
});
