/* 量子館七章的動手模擬：只有純計算，不碰畫面。瀏覽器和測試共用同一份。
   公式出自 halls/quantum/formulas.yaml；標「教學值」的參數登記在 halls/quantum/teaching.yaml。 */
(function (root) {
/* ── 固定種子：同樣的操作，每個人看到同樣的分布；亂數只用在量測結果 ── */
function hash(s) { let h = 2166136261; for (const c of s) { h ^= c.codePointAt(0); h = Math.imul(h, 16777619); } return h >>> 0; }
function rng(key) { let a = hash(key); return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const shots = (p, key, n = 1000) => { const r = rng(key); let k = 0; for (let i = 0; i < n; i++) if (r() < p) k++; return k; };
const within = (v, a, b) => v >= a && v <= b;
/* 第一次按 ×1000 要接劇情：從頭找第一個讓結果落在範圍裡的種子 */
const seedFor = (p, a, b, key) => { for (let i = 0; ; i++) if (within(shots(p, `${key}~${i}`), a, b)) return `${key}~${i}`; };

/* ── 序章 ── */
const p1 = amp => amp * amp;

/* ── 第一章：冷卻功率跟溫度平方走。單位 μW、mK。原有負載是教學值 ── */
const P20 = 19, L0 = 9.5;
const coolPower = T => P20 * (T / 20) ** 2, tempAt = L => 20 * Math.sqrt(L / P20);
const CELL = 4.75, cells = T => (T / 10) ** 2, load = (n, q) => (L0 + n * q) / CELL, fillT = k => tempAt(k * CELL);   // 一格 4.75 μW，就是 10 mK 搬得動的熱
const mxcT = (n, q) => tempAt(L0 + n * q), lineBudget = n => (P20 - L0) / n;

/* ── 第二章：三層衰減器。層溫 K；功率 nW；預算是教學值 ── */
const LAYERS = [4, .1, .01], BUDGET = [1e6, 30000, 300], CHIP = .25, SOURCE = 1e6, NOISE = .01, N300 = 1250;
const thermal = T => 1 / (Math.exp(.0479924 * 5 / T) - 1);   // hf／k ＝ 0.048 K（每 GHz）
function wiring(...dB) {
  const a = dB.map(x => 10 ** (-x / 10)); let noise = N300; const after = a.map((x, i) => noise = noise * x + thermal(LAYERS[i]) * (1 - x));
  const heat = []; let P = CHIP; for (let i = 2; i >= 0; i--) { P /= a[i]; heat[i] = P * (1 - a[i]); }
  return { noise, after, heat, source: P, ok: noise <= NOISE && heat.every((h, i) => h <= BUDGET[i]) && P <= SOURCE };
}

/* ── 第三章：電阻 kΩ 算頻率 GHz；功率 0 到 10 格；脈衝固定 40 ns、最大拉比頻率 20 MHz（教學值） ── */
const freq = R => Math.sqrt(8 * 133 / R * .242) - .242;
function flip(fq, f, n) { const W = 20 * Math.sqrt(n / 10), D = (f - fq) * 1000, S = Math.hypot(W, D); return S ? (W / S) ** 2 * Math.sin(Math.PI * S * .04) ** 2 : 0; }
const mxcHot = n => tempAt(4.75 + .209 * n);
const sweep = (fq, from, step, count, key) => Array.from({ length: count }, (_, i) => { const f = +(from + i * step).toFixed(3); return [f, shots(flip(fq, f, 1), `${key}|${f}`) / 1000]; });
const found = pts => pts.some(([, p], i) => i && p >= .25);

/* ── 第四章：μs、MHz。T1 底值與缺陷強度是教學值 ── */
const stay = (t, T1) => Math.exp(-t / T1), t1Day = d => 1 / (1 / 100 + .01 * 4 / (4 + d * d));

/* ── 第五章：錯誤率用 %，門檻 1%，A ＝ 0.03（教學值） ── */
/* 貓只看兩盞燈：兩盞都亮是中間那顆，亮一盞是旁邊那顆，都不亮就當沒事 */
const look = e => { const [a, b] = checks(e); return a && b ? 1 : a ? 0 : b ? 2 : null; };
/* 貼封條值一夜：r0–r2 是讀、c0 c1 是比。留了能讀的，貓就會讀；比的被封，就找不出翻掉的那顆 */
const night = seal => { const k = ['r0', 'r1', 'r2'].findIndex(x => !seal.includes(x)); return k >= 0 ? ['read', k] : [seal.some(x => x[0] === 'c') ? 'blind' : 'ok']; };
const checks = e => [+(e[0] !== e[1]), +(e[1] !== e[2])], logical = (p, d) => 3 * p ** ((d + 1) / 2);

/* ── 終章：四個編號的振幅 ── */
const start4 = () => [.5, .5, .5, .5], fixed4 = j => [0, 1, 2, 3].map(i => +(i === j)), mark = (a, k) => a.map((x, i) => i === k ? -x : x);
const over = a => { const m = a.reduce((s, x) => s + x) / a.length; return a.map(x => 2 * m - x); };
/* 招式列：M 標記、O 翻到平均另一邊。回傳做完以後 3 號的振幅 */
const combo = q => [...q].reduce((a, k) => k === 'M' ? mark(a, 2) : over(a), start4())[2];
const grover = (N, k) => Math.sin((2 * k + 1) * Math.asin(1 / Math.sqrt(N))) ** 2;

const API = { rng, shots, within, seedFor, p1, coolPower, tempAt, cells, load, fillT, mxcT, lineBudget, P20, L0, thermal, wiring, BUDGET, NOISE, freq, flip, mxcHot, sweep, found, stay, t1Day, checks, look, night, logical, start4, fixed4, mark, over, combo, grover };
if (typeof module !== 'undefined') module.exports = API; else root.QSIM = API;
})(this);
