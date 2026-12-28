/* 兩館共用的學習者模型：只有純計算，不碰畫面。瀏覽器、檢查器、模擬共用同一份。
   分兩本帳：m（0 到 1）只決定接下來給什麼；學會了沒只看隔天、隔週的證明題，用階梯記。
   參數和規則的依據：rules/proof.yaml。貝氏公式沿用 fab_v4/st/rules.js，搬到這裡共用。
   m 不發證明、不給學生看、不跨館借力。 */
(function (root) {
const DATA = typeof module !== 'undefined' ? require('./rules.data.js') : root.NOUS_RULES;
const P = DATA.model, KINDS = DATA.kinds, PROOF = DATA.proof;

/* ── 程度 m：格點貝氏 ── */
const GRID = Array.from({ length: 33 }, (_, i) => -4 + i * .25), sig = x => 1 / (1 + Math.exp(-x));
/* 證據＝[難度 b, 猜中率 g, 對錯] */
function post(ev, mean) {
  let w = GRID.map(t => Math.exp(-.5 * ((t - mean) / P.prior.sd) ** 2));
  for (const [b, g, ok] of ev) w = w.map((x, i) => { const p = g + (1 - g - P.slip) * sig(1.4 * (GRID[i] - b)); return x * (ok ? p : 1 - p); });
  const s = w.reduce((a, x) => a + x); return w.map(x => x / s);
}
const theta = (ev, mean) => post(ev, mean).reduce((a, w, i) => a + w * GRID[i], 0);
const mOf = (ev, mean) => post(ev, mean).reduce((a, w, i) => a + w * sig(GRID[i]), 0);
const prior = () => mOf([], P.prior.mean);
/* 同單元其他學習點的證據，往平均拉回 k 份 */
const pull = evs => { const xs = evs.filter(e => e.length).map(e => theta(e, P.prior.mean)); return (P.prior.k * P.prior.mean + xs.reduce((a, x) => a + x, 0)) / (P.prior.k + xs.length); };
/* 亂猜會對的機率；沒學過的人答對得更多，就用那個比例 */
const fact = n => n < 2 ? 1 : n * fact(n - 1), choose = (n, k) => fact(n) / fact(k) / fact(n - k);
function gRate(it) {
  const g = it.type === 'pick' ? 1 / it.opts.length : it.type === 'tier' ? 1 / (it.opts.length * it.reasons.length) : it.type === 'num' ? P.numGuess
    : it.type === 'dnum' ? P.numGuess / it.opts.length : it.type === 'rank' ? 1 / fact(it.rows.length)
    : it.type === 'pack' ? 1 / Array.from({ length: it.max }, (_, i) => choose(it.kinds + i, i + 1)).reduce((a, x) => a + x) : 1 / (2 ** it.lines.length - 1);
  return Math.max(g, it.naive_item || 0);
}

/* ── 紀錄：只增不改，兩館同一份 ── */
const DAY = 864e5, dayOf = at => new Date(at).toLocaleDateString('sv'), daysBetween = (a, b) => Math.round((new Date(b) - new Date(a)) / DAY);
const touches = e => !!KINDS[e.kind]?.touch, last = xs => xs[xs.length - 1];
/* 補算欄位：day、gap 離上次碰到這個點幾天、gapH 幾小時、seen 同一題做過、novel 情境沒見過、rd 同一天第幾次走（run 是這次走的代號）。
   同一輪（pid）的題不算彼此碰到；時間比這筆還晚的紀錄（時鐘曾誤撥）不拿來算間隔 */
function add(led, e) {
  const same = led.filter(x => x.lp === e.lp && !(e.pid && x.pid === e.pid)), prev = same.filter(x => touches(x) && x.at <= e.at).reduce((a, x) => !a || x.at >= a.at ? x : a, null), day = e.day || dayOf(e.at);
  const runs = new Set(same.filter(x => x.run && x.day === day).map(x => x.run)), rd = e.run ? (runs.has(e.run) ? 1 + [...runs].indexOf(e.run) : runs.size + 1) : e.rd || 1;
  return [...led, { ...e, day, rd,
    gap: prev ? Math.max(0, daysBetween(prev.day, day)) : null,
    gapH: prev ? Math.max(0, (new Date(e.at) - new Date(prev.at)) / 36e5) : null,
    seen: !!e.item && same.some(x => x.item === e.item),
    novel: !!e.ctx && !same.some(x => x.ctx === e.ctx) }];
}
/* 第一次、沒提示、沒亂按的作答。進不進 m 再看種類（說給貓聽不進：同一次預測已經記過一筆） */
const fair = e => typeof e.ok === 'boolean' && !e.hint && e.try === 1 && !e.seen && e.rd === 1 && e.g <= P.guessMax && e.sec >= P.fast * e.est;
const enters = e => !!KINDS[e.kind]?.m && fair(e);
function evidence(led, lp) {
  const all = led.filter(e => e.lp === lp && enters(e)), after = all.filter(e => e.kind !== 'start');   // 起點題量的是教之前：有學後證據就退場
  return (after.length ? after : all).map(e => [P.b[e.lv || '中'], e.g, e.ok ? 1 : 0]);
}
const unitOf = lp => lp.slice(0, -2);
/* 回傳 v（沒有任何證據是 null）、n 自己的證據數、guess 是不是用同單元推估的 */
function m(led, lp) {
  const ids = [...new Set(led.map(e => e.lp))].filter(x => unitOf(x) === unitOf(lp) && x !== lp), mine = evidence(led, lp), near = ids.map(x => evidence(led, x));
  return mine.length || near.some(e => e.length) ? { v: mOf(mine, pull(near)), n: mine.length, guess: !mine.length } : { v: null, n: 0, guess: true };
}

/* ── 階梯：0 沒碰過、1 碰過、2 當下會、3 隔天會、4 隔週會 ── */
/* 有效的一輪證明：至少兩題、同一輪、沒提示、第一次作答、題目和情境都沒見過、離上次碰到隔了夠久 */
function rounds(led, lp) {
  const pids = [...new Set(led.filter(e => e.lp === lp && e.kind === 'proof').map(e => e.pid))];
  return pids.map(pid => { const its = led.filter(e => e.pid === pid && e.kind === 'proof'), mine = its.filter(e => e.lp === lp);
    return { pid, day: its[0].day, gap: Math.min(...its.map(e => e.gap ?? 0)), pass: its.every(e => e.ok), own: mine.every(e => e.ok), ctxs: mine.map(e => e.ctx),
      easy: !its.every(e => typeof e.naive === 'number' && e.naive <= PROOF.naiveMax), sim: its.some(e => e.sim),
      valid: its.length >= PROOF.items && new Set(its.map(e => e.item)).size === its.length && its.every(e => !e.hint && e.try === 1 && e.item && e.ctx && !e.seen && e.novel && e.gap >= PROOF.gapDays && e.gapH >= PROOF.gapHours) }; }).filter(r => r.valid);
}
/* now 現在（會退，團隊看）、best 最高（不退，徽章看）、slip 最近一次沒過、solid 證據夠：上次沒過以後，在兩個以上的情境做對，題目也守得住、
   gap 最近一次通過隔了幾天、day 通過的日期 */
function state(led, lp) {
  const mine = led.filter(e => e.lp === lp), first = mine.find(e => e.kind === 'teach');
  const now0 = mine.filter(e => KINDS[e.kind]?.now && fair(e) && first && e.day === first.day);
  let now = now0.length && now0.every(e => e.ok) ? 2 : mine.some(touches) ? 1 : 0, best = now, slip = false, passed = false, right = new Set(), gap = null, day = null;
  for (const r of rounds(led, lp)) {
    if (r.pass) { now = Math.max(slip ? 1 : now, passed && r.gap >= PROOF.weekDays ? 4 : 3); best = Math.max(best, now); slip = false; passed = true; if (!r.easy) r.ctxs.forEach(c => right.add(c)); gap = r.gap; day = r.day; }
    else if (!r.own) { now = 1; slip = true; right.clear(); }
  }
  best = Math.max(best, ...mine.filter(e => e.kind === 'old').map(e => e.best));   // 舊存檔的證明只墊高徽章
  return { now, best, slip, solid: now >= 3 && right.size >= PROOF.items, gap, day };
}

/* ── 匯入：同一筆不重複，照時間排 ── */
const keyOf = e => [e.at, e.lp, e.kind, e.item || '', e.pid || ''].join('|');
const raw = ({ gap, gapH, seen, novel, ...e }) => e;   // 補算欄位丟掉，合併後照時間從頭重算
const merge = (a, b) => [...new Map([...a, ...b].map(e => [keyOf(e), e])).values()].sort((x, y) => x.at < y.at ? -1 : x.at > y.at ? 1 : 0).map(raw).reduce(add, []);

/* ── 給團隊看的彙總 ── */
const wilson = (k, n) => { const z = 1.96, p = k / n, d = 1 + z * z / n, c = p + z * z / (2 * n), h = z * Math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return [(c - h) / d, (c + h) / d]; };
function rate(k, n) {
  if (n < 5) return { k, n, say: `${n} 人` };
  const [lo, hi] = wilson(k, n), T = PROOF.passTarget;
  return { k, n, p: k / n, lo, hi, say: n < 30 ? '樣本不足' : lo >= T ? `超過 ${Math.round(T * 100)}%` : hi < T ? `不到 ${Math.round(T * 100)}%` : '還不能說' };
}
/* 隔天會：分母並列兩種，沒回來的也算。lps 是同一張證明上的學習點；到期日看每個點第一次教的那天，之後重看不延；只看第一輪 */
function group(people, lps, at) {
  const day = dayOf(at), real = people.map(l => l.filter(e => !e.sim)).filter(l => lps.every(lp => l.some(e => e.lp === lp && e.kind === 'teach')));
  const due = real.filter(l => Math.min(...lps.map(lp => daysBetween(l.find(e => e.lp === lp && e.kind === 'teach').day, day))) >= 1);
  const firsts = due.map(l => rounds(l, lps[0]).find(r => lps.every(lp => l.some(e => e.pid === r.pid && e.lp === lp)))).filter(Boolean), pass = firsts.filter(r => r.pass).length;
  return { nextDay: { pass, all: due.length, came: firsts.length, ofAll: rate(pass, due.length), ofCame: rate(pass, firsts.length) } };
}

const API = { P, touches, prior, theta, mOf, gRate, dayOf, daysBetween, unitOf, add, raw, enters, m, rounds, state, merge, rate, group };
if (typeof module !== 'undefined') module.exports = API; else root.NOUS_LEARNER = API;
})(this);
