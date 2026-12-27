/* 九個工作站的規則：m、接收／輸出比例、85% 引導控制、題目版本、每一步的時間。
   只有純計算，不碰畫面；瀏覽器、檢查器、模擬共用同一份。
   from：規劃案（V4 整體規劃）、LQ（rules/learning_quality.yaml）、V3（V3 引擎參數）、暫定（還沒有依據，等封閉測試校準）。 */
(function (root) {
const P = {
  mLow: .4,          // 規劃案（暫定錨點）：m ≤ 0.4 時接收／輸出＝70／30
  mGate: .8,         // 暫定：驗收門檻的 m。推法：隔天兩題都對要 ≥60%，每題約要 √0.6 ≈ 0.77，取 0.8
  recvLow: .70, recvGate: .40, // 規劃案：70／30 → 40／60，中間線性
  target: .85, band: [.75, .95], // 規劃案：練習第一次成功率
  up: 5, winN: 5, downWrong: 2,  // 規劃案：連續 5 題都對撤一層；5 題錯 2 題以上加一層
  layerStart: 1, firstDayPlus: 1, layerMax: 3, // 平常從第 1 層開始；第一天多一層
  verCut: [.4, .65], // 暫定：m < 0.4 易；0.4–0.65 中；≥ 0.65 難
  b: { 易: -1, 中: 0, 難: 1 }, // 暫定難度
  prior: { mean: -.6, sd: 1.3, k: 3 }, slip: .08, numGuess: .045, // V3：k、數值題猜中 0.045、失手 0.08；mean、sd 暫定
  cps: 400 / 60,     // LQ：高中生讀說明文每分鐘約 400 字
  cpsLearn: 300 / 60, // 暫定：看講解、示範要邊看邊想，比讀說明文慢；上線後用實際秒數校準
  think: { pick: 20, tier: 45, num: 45, dnum: 60, mark: 45 }, // LQ：20–60 秒
  fig: 15, demoStep: 6, lab: 60, // 暫定：看圖 15 秒、示範每步多 6 秒、實驗 60 秒（一半自由操作、一半達成任務）
  runMax: 120,       // 規劃案：只看不做不連續超過約 2 分鐘
  taskMax: 600       // 規劃案：一次任務 ≤ 10 分鐘
};
/* 比例：m → 接收該占多少時間。完全沒證據（null）用 70／30 */
const recv = m => m === null || m <= P.mLow ? P.recvLow : m >= P.mGate ? P.recvGate : P.recvLow + (P.recvGate - P.recvLow) * (m - P.mLow) / (P.mGate - P.mLow);
const ver = m => m === null || m <= P.verCut[0] ? '易' : m < P.verCut[1] ? '中' : '難';
const band = m => m === null || m <= P.mLow ? 'low' : m < P.mGate ? 'mid' : 'high';

/* m：格點貝氏。證據＝[難度 b, 猜中率 g, 對錯]；只收起點題與量測題 */
const GRID = Array.from({ length: 33 }, (_, i) => -4 + i * .25), sig = x => 1 / (1 + Math.exp(-x));
function post(ev, mean) { let w = GRID.map(t => Math.exp(-.5 * ((t - mean) / P.prior.sd) ** 2)); for (const [b, g, ok] of ev) w = w.map((x, i) => { const p = g + (1 - g - P.slip) * sig(1.4 * (GRID[i] - b)); return x * (ok ? p : 1 - p); }); const s = w.reduce((a, x) => a + x); return w.map(x => x / s); }
const theta = (ev, mean) => post(ev, mean).reduce((a, w, i) => a + w * GRID[i], 0);
const mOf = (ev, mean) => post(ev, mean).reduce((a, w, i) => a + w * sig(GRID[i]), 0);
/* 同一站其他學習點的證據，往平均拉回 k 份 */
const priorMean = (L, id) => { const xs = Object.entries(L.ev || {}).filter(([k, e]) => k !== id && k.slice(0, 2) === id.slice(0, 2) && e.length).map(([, e]) => theta(e, P.prior.mean)); return (P.prior.k * P.prior.mean + xs.reduce((a, x) => a + x, 0)) / (P.prior.k + xs.length); };
const m = (L, id) => { if ('fix' in L) return { v: L.fix, guess: false }; const e = (L.ev || {})[id] || [], pm = priorMean(L, id), any = e.length || Object.keys(L.ev || {}).some(k => k.slice(0, 2) === id.slice(0, 2)); return any ? { v: mOf(e, pm), guess: !e.length } : { v: null, guess: true }; };
const gRate = it => it.type === 'pick' ? 1 / it.opts.length : it.type === 'tier' ? 1 / (it.opts.length * it.reasons.length) : it.type === 'num' ? P.numGuess : it.type === 'dnum' ? P.numGuess / it.opts.length : 1 / (2 ** it.lines.length - 1);

/* 引導層級：3 示範＋步驟、2 步驟、1 可以要提示、0 自己來。只看練習的第一次作答 */
const fresh = () => ({ ev: {}, win: [], layer: Math.min(P.layerMax, P.layerStart + P.firstDayPlus), hist: [], first: null });
function practiced(L, ok) { L.win.push(ok ? 1 : 0); if (L.win.length > P.winN) L.win.shift(); L.hist.push([L.layer, ok ? 1 : 0]);
  const wrong = L.win.filter(x => !x).length; let d = 0; if (wrong >= P.downWrong) d = 1; else if (L.win.length === P.up && !wrong) d = -1;
  if (d) { const n = Math.max(0, Math.min(P.layerMax, L.layer + d)); d = n - L.layer; L.layer = n; L.win = []; } return d; }
/* 過了第一天，把第一天多給的那一層拿掉（只拿一次） */
function newDay(L, day) { if (!L.first) L.first = day; else if (day > L.first && !L.day2) { L.day2 = 1; if (L.layer > 0) L.layer--; L.win = []; } }

/* 文字：{k} 代入數據；函式直接執行 */
const tx = (v, d, A) => typeof v === 'function' ? v(d || {}, A) : String(v ?? '').replace(/\{(\w+)\}/g, (s, k) => d && k in d ? d[k] : s);
const plain = s => String(s).replace(/<[^>]+>/g, '');
const read = (s, v) => plain(s).length / (v || P.cps), learn = s => read(s, P.cpsLearn);
const itemText = it => { const d = it.data; return [it.ctx, it.q, ...(it.opts || []), ...(it.reasons || []), ...(it.lines || [])].map(x => tx(x || '', d)).join(''); };
/* 每一步的預估時間：recv 接收秒數、out 輸出秒數 */
function est(kind, x, lay) {
  if (kind === 'x') return { recv: learn(x.t) + (x.fig ? P.fig : 0), out: 0 };
  if (kind === 'demo') return { recv: learn(x.ctx + x.steps.join('') + (x.end || '')) + x.steps.length * P.demoStep, out: 0 };
  if (kind === 'case') return { recv: read(x.t) + (x.fig ? P.fig : 0), out: 0 };
  if (kind === 'say') return { recv: x.reduce((a, l) => a + read(l[1]) + 1, 0), out: 0 };
  if (kind === 'lab') return { recv: P.lab / 2, out: P.lab / 2 };
  if (kind === 'we') return { recv: learn(itemText(x) + x.steps.join('') + tx(x.why, x.data, x.A)) + x.steps.length * P.demoStep, out: 0 };
  return { recv: learn(tx(x.why, x.data, x.A)) + (lay > 1 ? learn(x.steps.join('')) : 0) + (lay > 2 ? P.fig : 0), out: read(itemText(x)) + P.think[x.type] }; // 題目：作答是輸出，看步驟、示範與說明是接收
}
/* 一個學習點的下一步。r：這個學習點走到哪（did、used、run、sec）；bal：整站接收時間減掉該有的接收時間 */
const LV = ['易', '中', '難'];
function choose(list, want, used, tag) { const c = list.map((it, i) => ({ it, i })).filter(o => !used.includes(tag + o.i)); if (!c.length) return null; const w = LV.indexOf(want); c.sort((a, b) => Math.abs(LV.indexOf(a.it.lv) - w) - Math.abs(LV.indexOf(b.it.lv) - w) || a.i - b.i); return c[0]; }
/* 看人做一題（we）：拿一題還沒做過的練習，把步驟與答案攤開來看；只給還需要看示範的人 */
const weOf = (p, r) => { const c = p.prac.map((it, i) => ({ it, i })).filter(o => !r.used.includes('p' + o.i)); return c.filter(o => o.it.lv === '中').pop() || c.find(o => o.it.lv === '難') || null; };
/* x0…：講解；s0、s1：慢一點的講法（生活比方、常見誤會），只給 m 低的人 */
const part = (p, k, r) => k.startsWith('we') ? weOf(p, r) : /^x\d/.test(k) ? p.x[+k[1]] : /^s\d/.test(k) ? (p.slow || [])[+k[1]] : p[k], kd = k => /^[xs]\d/.test(k) ? 'x' : k;
function queue(p, r, b) { const x = p.x.map((_, i) => 'x' + i), all = { low: [x[0], 's0', 'demo', x[1], 'we', x[2], 's1', 'lab', x[3], 'we2', x[4], 'case'], mid: [x[p.key || 0], 'demo', 'case', 'lab', ...x, 'we'], high: ['case', 'lab', ...x, 'demo'] }[b];
  return [...new Set(all)].filter(k => k && !r.did.includes(k) && part(p, k, r)); }
const need = m => ({ prac: m === null || m < .6 ? 2 : 3, meas: m !== null && m >= P.mGate ? 2 : 1 });
const step = (p, r, k) => { if (k.startsWith('we')) { const w = weOf(p, r); return { k: 'we', q: k, it: w.it, u: 'p' + w.i, e: est('we', w.it) }; } return { k, e: est(kd(k), part(p, k, r)) }; };
function next(p, r, L, bal) {
  if (!r.did.includes('enter')) return { k: 'enter' };
  if (!r.did.includes('start')) return { k: 'start', it: p.start };
  const mm = m(L, p.id).v, m0 = r.m0 === undefined ? mm : r.m0, n = need(m0), pn = r.done?.prac || 0, mn = r.done?.meas || 0;
  const k = queue(p, r, band(m0))[0], s = k && step(p, r, k), fit = s && bal < 0 && (r.run + s.e.recv <= P.runMax || r.run < 20) && (r.sec || 0) + s.e.recv + s.e.out <= P.taskMax - 100 * (n.meas - mn) - 90 * Math.max(0, n.prac - pn);
  if (fit && (mn < n.meas || bal < -15)) return s;
  if (pn < n.prac) { const c = choose(p.prac, ver(mm), r.used, 'p'); if (c) return { k: 'prac', it: c.it, u: 'p' + c.i }; }
  if (mn < n.meas) { const c = choose(p.meas, ver(mm), r.used, 'q'); if (c) return { k: 'meas', it: c.it, u: 'q' + c.i }; }
  return { k: 'end' };
}
/* 做完一步：記時間、連續接收、整站的比例差額 */
function did(p, r, L, B, s) { const mm = m(L, p.id).v, e = s.k === 'enter' ? est('say', p.enter) : s.e || est(s.k, s.it || p[s.k], s.k === 'prac' ? L.layer : 0), rr = recv(mm); r.did.push(s.q || s.k); if (s.u) r.used.push(s.u); (r.done = r.done || {})[s.k] = (r.done[s.k] || 0) + 1;
  if (e.out) r.run = e.recv; else r.run = (r.run || 0) + e.recv; B.recv += e.recv; B.out += e.out; B.want += rr * (e.recv + e.out); r.sec = (r.sec || 0) + e.recv + e.out; r.recv = (r.recv || 0) + e.recv; return e; }
const bal = B => B.recv - B.want;
/* 作答後：起點與量測更新 m；練習更新引導層級 */
function answered(L, p, s, ok) { if (s.k === 'start' || s.k === 'meas') { (L.ev[p.id] = L.ev[p.id] || []).push([P.b[s.it.lv || '中'], gRate(s.it), ok ? 1 : 0]); return 0; } if (s.k === 'prac') return practiced(L, ok); return 0; }
/* 四個標記 */
function tag(p, s, L) { const q = { enter: 'Q1', start: 'Q4', prac: L.layer ? 'Q3' : 'Q4', meas: 'Q4', demo: 'Q1', we: 'Q1', lab: 'Q2', case: 'Q2' }[s.k] || 'Q1', u = { start: 'start', prac: 'practice', meas: 'measure' }[s.k] || 'read', e = s.k === 'enter' ? est('say', p.enter) : s.e || est(kd(s.k), s.it || part(p, s.k, { used: [] }), s.k === 'prac' ? L.layer : 0); return { quad: q, use: u, est_sec: Math.round(e.recv + e.out), lp: 'LP-SEMI-' + p.id }; }
const R = { P, recv, ver, band, m, theta, recvOf: recv, gRate, fresh, practiced, newDay, tx, plain, read, est, next, did, bal, answered, tag, sig, need, itemText, weOf, step, part, kd };
if (typeof module !== 'undefined') module.exports = R; else root.RULES = R;
})(this);
