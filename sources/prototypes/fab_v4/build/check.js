// 題庫檢查：答案重算、迷思對得到學習點、選項等長、提示不洩答、驗收防猜。node build/check.js
const fs = require('fs'), path = require('path'), { ITEMS, LAYERS } = require('../items.js'); const G = path.join(__dirname, '../../../../halls/semi/graph'); let bad = 0; const no = m => { bad++; console.log('✗', m); };
const want = { a_share: 90, a_example: 93, a_s2: 57.9, a_s3: 42.889, a_direct: 42.889, a_solo: 62.258, a_again: 80, w_wall: 35.741, w_wall2: 51.882, b_read: 5, b_solo: 50, b_again: 200, p_a1: 14.318, p_a2: 108.5, p_b1: 50, p_b2: 80 };
const wantJ = { a_solo: '不能搬', a_again: '可以', b_solo: '不能交', b_again: '可以交', p_a1: '可以', p_a2: '接不下', p_b1: '能用', p_b2: '不能用' };
const len = s => [...s].reduce((n, c) => n + (/[\x00-\xff]/.test(c) ? .5 : 1), 0), pos = [0, 0, 0, 0];
for (const [id, q] of Object.entries(ITEMS)) {
  for (const k of ['quad', 'use', 'est', 'type']) if (!q[k]) no(`${id} 缺 ${k}`);
  if (q.lp) { const f = path.join(G, q.lp + '.yaml'); if (!fs.existsSync(f)) no(`${id} 學習點不存在 ${q.lp}`); else { const y = fs.readFileSync(f, 'utf8'); for (const m of [...Object.values(q.mis || {}), ...Object.values(q.traps || {})]) if (/^M\d/.test(m) && !y.includes(`- id: ${m}\n`)) no(`${id} 迷思 ${m} 不在 ${q.lp}`); } }
  if (q.calc) { const v = q.calc(q.data); if (!(id in want)) no(`${id} 沒有獨立答案`); else if (Math.abs(v - want[id]) > Math.abs(want[id]) * .001) no(`${id} 算出 ${v}，應為 ${want[id]}`);
    for (const h of q.hints || []) if (h.includes(String(+v.toFixed(1))) && String(+v.toFixed(1)).length > 1) no(`${id} 提示洩答：${h}`);
    for (const t of Object.keys(q.traps || {})) if (Math.abs(t - v) <= q.tol * v) no(`${id} 常見錯答 ${t} 落在容許範圍內`); }
  if (q.judge) { const j = q.opts[q.judge(q.data)]; if (j !== wantJ[id]) no(`${id} 判斷 ${j} ≠ ${wantJ[id]}`); }
  if (q.type === 'pick') { pos[q.ans]++; const L = q.opts.map(len); if (Math.max(...L) - Math.min(...L) > 5) no(`${id} 選項長短差太多 ${L}`); if (L[q.ans] === Math.max(...L) && L.filter(x => x === L[q.ans]).length === 1 && L[q.ans] - [...L].sort((a, b) => b - a)[1] > 1.5) no(`${id} 正解特別長`); q.opts.forEach((o, i) => { if (i !== q.ans && q.lp && !(q.mis || {})[i]) no(`${id} 選項 ${i} 沒標迷思`); }); }
  if (q.use === 'proof' && (q.hints || q.type !== 'dnum')) no(`${id} 驗收題不能有提示，且要數值＋判斷`);
}
if (LAYERS.reduce((n, l) => n + l[1], 0) !== 200) no('分層數據加總不是 200');
const F = ITEMS.b_forge, ok = []; for (const a of 'DZW') for (const b of 'DZW') for (const c of 'DZW') { const s = a + b + c; if (/Z.*D/.test(s)) continue; const n = F.base + [...s].reduce((n, k) => n + F.tools[k].plus, 0); if (n >= F.goal) ok.push(s + n); }
console.log('煉沙過法', ok.join(' ')); if (ok.length < 2) no('過法少於兩種');
console.log('正解位置', pos.join('/')); if (Math.max(...pos) > .5 * pos.reduce((a, b) => a + b)) no('正解擠在同一個位置');
console.log(bad ? `${bad} 項要改` : `✓ ${Object.keys(ITEMS).length} 題全部通過`); process.exit(bad ? 1 : 0);
