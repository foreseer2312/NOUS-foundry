// node foundry/extract_stations.js <原型資料夾>：讀 V4 的題庫檔（序章 items.js＋九站 st/u*.js），攤平成片段與題目，JSON 印到 stdout。
// 路徑：序章 p4.<題>[.<第幾項>]；九站 uN.v4.<guess｜wall｜report｜學習點四碼.<start｜x｜slow｜demo｜lab｜case｜prac｜meas｜proof>>。@v1＝第二組數字（alt）。
const fs = require('fs'), path = require('path');
const dir = path.resolve(process.argv[2]), R = require(path.join(dir, 'st/rules.js')), { ITEMS } = require(path.join(dir, 'items.js'));
const segments = [], items = [], TYPE = { pick: 'G4', num: 'G2', dnum: 'V4D', tier: 'V4T', mark: 'V4M' };
const seg = (p, t) => { t = R.plain(t ?? '').trim(); if (t) segments.push({ path: p, text: t }); };
const tags = (p, it) => ['opts', 'reasons', 'lines', 'steps', 'hints'].forEach(k => (it[k] || []).forEach((s, i) => seg(`${p}.${k}[${i}]`, R.tx(s, it.data, it.A))));
function one(p, it, d, first) {
  const A = it.calc ? it.calc(d || {}) : undefined, T = s => R.plain(R.tx(s, d || {}, A));
  const stem = [it.ctx, it.q].filter(Boolean).map(T).reduce((a, b) => a + (/[。！？」：]$/.test(a) ? '' : '。') + b), why = it.why ? T(it.why) : '';
  if (first) { seg(p + '.stem', stem); tags(p, it); Object.entries(it.against || {}).forEach(([k, v]) => seg(`${p}.against[${k}]`, v)); }
  if (first || why !== R.plain(R.tx(it.why || '', it.data || {}, it.A))) seg(p + '.why' + (first ? '' : '@v1'), why);
  const o = { path: p + (first ? '' : '@v1'), type: TYPE[it.type], stem, options: (it.type === 'mark' ? it.lines : it.opts || []).map(T), answer: it.calc ? A : it.ans, unit: it.unit || '', why };
  if (o.type === 'G4' && o.options.every(x => /^[\d.,×÷＋−（）() ]+$/.test(x))) o.type = 'G1';   // 選項全是算式：長短由式子決定，不比等長
  if (it.calc) o.tol = it.tol;
  if (it.type === 'dnum') o.more = { choice: it.judge(d || {}) };
  if (it.type === 'tier') o.more = { reasons: it.reasons.map(T), reason: it.rans };
  items.push(o);
}
const item = (p, it) => { one(p, it, it.data, true); if (it.alt) one(p, it, it.alt, false); };
const fig = (p, f) => { if (f && f.rows) [f.head, ...f.rows].forEach((r, i) => seg(`${p}.fig[${i}]`, (r || []).join('｜'))); };
/* 序章的新題型攤成單選：rank＝六種排法、each＝每項一題、pack＝四種放法、tune＝每個旋鈕一題 */
const PERM = [[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]];
const flat = it => { const b = { ctx: it.ctx, type: 'pick', data: it.data, why: it.why, use: it.use };
  if (it.type === 'rank') return [['', { ...b, q: [it.q, it.note, ...it.rows].filter(Boolean).join(' '), opts: PERM.map(p => p.map(i => it.rows[i][0]).join('、')), ans: PERM.findIndex(p => p.join() === it.ans.join()) }]];
  if (it.type === 'each') return it.rows.map((r, i) => ['.' + (i + 1), { ...b, q: `${it.q} ${r}。`, opts: it.opts, ans: it.ans[i] }]);
  if (it.type === 'pack') return [['', { ...b, q: `${it.q} 蒸餾塔讓雜質剩千分之一，區熔爐剩百分之一，水洗槽只洗表面。`, ...it.flat }]];
  if (it.type === 'tune') return it.knobs.map((n, i) => ['.' + (i + 1), { ...b, q: `教學模擬，其他條件固定。把${n.name}從 ${n.show[0]} 換成 ${n.show[1]}，機台最細能印的線寬（極限）會怎麼變？`, opts: ['變細', '變粗', '不變'], ans: n.ans, why: n.why }]);
  return [['', it]]; };
for (const [k, it0] of Object.entries(ITEMS)) for (const [sfx, it1] of flat(it0)) { const it = it1.pre ? { ...it1, ctx: it1.pre } : it1; if (TYPE[it.type]) item('p4.' + (it.use === 'proof' ? 'proof.' : '') + k + sfx, it); }
for (const f of fs.readdirSync(path.join(dir, 'st')).filter(x => /^u\d+\.js$/.test(x)).sort((a, b) => parseInt(a.slice(1)) - parseInt(b.slice(1)))) for (const s of Object.values(require(path.join(dir, 'st', f)))) {
  const u = s.code + '.v4';
  seg(u + '.name', s.name); s.open.forEach((l, i) => seg(`${u}.open[${i}]`, l[1])); item(u + '.guess', s.guess);
  [...s.report.lines, ...s.report.end].forEach((l, i) => seg(`${u}.report[${i}]`, l[1])); s.report.opts.forEach((o, i) => seg(`${u}.report.opts[${i}]`, o));
  for (const k of ['by', 'year', 'note', 't', 'now']) seg(`${u}.wall.${k}`, s.wall[k]); item(u + '.wall.item', s.wall.item);
  for (const p of s.lps) {
    const w = `${u}.${p.id}`;
    seg(w + '.name', p.name); [...p.enter, ...p.leave].forEach((l, i) => seg(`${w}.talk[${i}]`, l[1]));
    item(w + '.start', p.start);
    for (const k of ['x', 'slow']) p[k].forEach((x, i) => { seg(`${w}.${k}[${i}]`, x.t); fig(`${w}.${k}[${i}]`, x.fig); });
    seg(w + '.demo.ctx', p.demo.ctx); p.demo.steps.forEach((x, i) => seg(`${w}.demo.steps[${i}]`, x)); seg(w + '.demo.end', p.demo.end);
    if (p.lab) { seg(w + '.lab.goal', p.lab.goal); seg(w + '.lab.done', p.lab.done); }
    seg(w + '.case', p.case.t);
    for (const k of ['prac', 'meas', 'proof']) p[k].forEach((q, i) => item(`${w}.${k}[${i}]`, q));
  }
}
process.stdout.write(JSON.stringify({ segments, items, params: [] }));
