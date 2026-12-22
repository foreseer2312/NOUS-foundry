// 題庫檢查：答案重算、迷思對得到學習點、選項等長、提示不洩答、驗收防猜。node build/check.js
const fs = require('fs'), path = require('path'), { ITEMS, LAYERS } = require('../items.js'); const G = path.join(__dirname, '../../../../halls/semi/graph'); let bad = 0; const no = m => { bad++; console.log('✗', m); };
const want = { a_example: 93, a_calc: 62.258, a_again: 80, w_wall: 35.741, w_wall2: 51.882 };
const wantJ = { a_calc: '不能搬', a_again: '可以' };
const lim = d => .3 * d.lam / d.NA;
const len = s => [...s].reduce((n, c) => n + (/[\x00-\xff]/.test(c) ? .5 : 1), 0), pos = [0, 0, 0, 0];
for (const [id, q] of Object.entries(ITEMS)) {
  for (const k of ['quad', 'use', 'est', 'type']) if (!q[k]) no(`${id} 缺 ${k}`);
  if (q.lp) { const f = path.join(G, q.lp + '.yaml'); if (!fs.existsSync(f)) no(`${id} 學習點不存在 ${q.lp}`); else { const y = fs.readFileSync(f, 'utf8'); for (const m of [...Object.values(q.mis || {}), ...Object.values(q.traps || {})]) if (/^M\d/.test(m) && !y.includes(`- id: ${m}\n`)) no(`${id} 迷思 ${m} 不在 ${q.lp}`); } }
  if (q.calc) { const v = q.calc(q.data); if (!(id in want)) no(`${id} 沒有獨立答案`); else if (Math.abs(v - want[id]) > Math.abs(want[id]) * .001) no(`${id} 算出 ${v}，應為 ${want[id]}`);
    for (const h of q.hints || []) if (h.includes(String(+v.toFixed(1))) && String(+v.toFixed(1)).length > 1) no(`${id} 提示洩答：${h}`);
    for (const t of Object.keys(q.traps || {})) if (Math.abs(t - v) <= q.tol * v) no(`${id} 常見錯答 ${t} 落在容許範圍內`); }
  if (q.judge) { const j = q.opts[q.judge(q.data)]; if (j !== wantJ[id]) no(`${id} 判斷 ${j} ≠ ${wantJ[id]}`); }
  if (q.type === 'pick') { pos[q.ans]++; const L = q.opts.map(len); if (Math.max(...L) - Math.min(...L) > 5) no(`${id} 選項長短差太多 ${L}`); if (L[q.ans] === Math.max(...L) && L.filter(x => x === L[q.ans]).length === 1 && L[q.ans] - [...L].sort((a, b) => b - a)[1] > 1.5) no(`${id} 正解特別長`); q.opts.forEach((o, i) => { if (i !== q.ans && q.lp && !(q.mis || {})[i]) no(`${id} 選項 ${i} 沒標迷思`); }); }
  if (!q.lp && !q.gap && !['x_time', 'x_name'].includes(id)) no(`${id} 沒有學習點，也沒標缺口`);
  if (['proof', 'start', 'bet'].includes(q.use) && q.hints) no(`${id} 不能有提示`);
  if (q.type === 'rank') { const s = q.data.map((d, i) => [q.key(d), i]).sort((a, b) => a[0] - b[0]); if (s.map(x => x[1]).join() !== q.ans.join()) no(`${id} 排序應為 ${s.map(x => x[1])}`); if (s.some((x, i) => i && x[0] / s[i - 1][0] < 1.1)) no(`${id} 相鄰兩項太接近`); if (q.ans.join() === '0,1,2') no(`${id} 照原順序就對`); }
  if (q.type === 'each') q.sets.forEach((s, i) => { const d = { ...q.base, ...s }, r = lim(d) / lim(q.base), a = r < .99 ? 0 : r > 1.01 ? 1 : 2; if (a !== q.ans[i]) no(`${id} 第 ${i + 1} 項應為 ${q.opts[a]}`); });
  if (q.type === 'tier' && Math.max(...q.reasons.map(len)) - Math.min(...q.reasons.map(len)) > 3) no(`${id} 理由長短差太多`);
}
if (LAYERS.reduce((n, l) => n + l[1], 0) !== 200) no('分層數據加總不是 200');
// 調機台：四個數值、每個旋鈕的方向、只有短波長配大鏡頭過關
const T = ITEMS.a_tune, [KL, KN] = ['lam', 'NA'].map(k => T.knobs.find(x => x.k === k)), grid = KL.vals.map(l => KN.vals.map(n => Math.round(lim({ lam: l, NA: n })))); if (JSON.stringify(grid) !== '[[93,55],[72,43]]') no('調機台數值 ' + JSON.stringify(grid)); if (grid.flat().filter(x => x <= T.goal).length !== 1) no('調機台過關的組合不只一種');
T.knobs.forEach(k => { const b = { lam: 248, NA: .8, lum: 1 }, r = lim({ ...b, [k.k]: k.vals[1] }) / lim(b), a = r < .99 ? 0 : r > 1.01 ? 1 : 2; if (a !== k.ans) no('旋鈕方向 ' + k.k); });
// 起點題：2 號機 193 nm、NA 0.93；收光少三成、印不出 45 nm，而且答案沒在調機台出現過
if (Math.abs(1 - .93 / 1.35 - .3) > .03) no('少三成不對'); if (lim({ lam: 193, NA: .93 }) <= 45) no('2 號機應該印不出來'); for (const v of [[193, .93], [248, .93]]) if (grid.flat().includes(Math.round(lim({ lam: v[0], NA: v[1] })))) no('驗收數值在調機台出現過');
// 過夜試片：示意模型每格錯開 0.25，細線 3 格、上一代 5 格清楚
const ok9 = w => [...Array(9)].filter((_, i) => Math.exp(-(((i - 4) * .25) ** 2) * (67.3 / w) ** 4) > .62).length; if (ok9(45) !== 3 || ok9(65) !== 5 || ITEMS.a_strip.opts[ITEMS.a_strip.ans] !== '3 格') no(`試片 ${ok9(45)}/${ok9(65)}`);
const F = ITEMS.b_forge, ok = []; for (const a of 'DZW') for (const b of 'DZW') for (const c of 'DZW') { const s = a + b + c; if (/Z.*D/.test(s)) continue; const n = F.base + [...s].reduce((n, k) => n + F.tools[k].plus, 0); if (n >= F.goal) ok.push(s + n); }
{ const Q = ITEMS.p_b2, hit = []; const rec = (s, a) => { if (s.length && Q.base + [...s].reduce((n, k) => n + F.tools[k].plus, 0) === Q.goal) hit.push([...s].sort().join('')); if (s.length < Q.max) 'DWZ'.slice(a).split('').forEach((k, i) => rec(s + k, a + i)); }; rec('', 0); const m = Math.min(...hit.map(s => s.length)), best = hit.filter(s => s.length === m); if (best.length !== 1 || best[0] !== Q.set) no('p_b2 最少工具 ' + best); }
// 題目有條件（ctx），畫面就要畫出來
{ const src = fs.readFileSync(path.join(__dirname, '../app.js'), 'utf8'), sh = src.slice(src.indexOf('async function sheet('), src.indexOf('const example =')); if (Object.values(ITEMS).some(q => q.ctx && ['tier', 'rank', 'each', 'pack'].includes(q.type)) && !sh.includes('it.ctx')) no('sheet 沒有畫出題目的條件'); }
console.log('煉沙過法', ok.join(' ')); if (ok.length < 2) no('過法少於兩種');
console.log('正解位置', pos.join('/')); if (Math.max(...pos) > .5 * pos.reduce((a, b) => a + b)) no('正解擠在同一個位置');
console.log(bad ? `${bad} 項要改` : `✓ ${Object.keys(ITEMS).length} 題全部通過`); process.exit(bad ? 1 : 0);
