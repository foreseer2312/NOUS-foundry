/* 兩館共用的證明、徽章、極限挑戰：只有純計算，全部從護照紀錄重算，不另存狀態。規則正本：rules/proof.yaml。
   一組證明 set：{ id, hall, kind, name, slots:[{id, lp, can}], vers:{ A:{sit, naive, items:[…]}, B, W } }。naive 是沒學過的人兩題都對的比例，跟著版本走。
   A 是第一次考、B 是沒過之後重考、W 是隔週；只發沒看過的版本。還沒有證明的人，A、B 用完可以用 W。
   太好猜的版本（naive 超過 naiveMax）：第一次考、重考照樣發證明，但不列進給別人看的那頁；隔週不發，也不給金色。 */
(function (root) {
const LM = typeof module !== 'undefined' ? require('./learner.js') : root.NOUS_LEARNER, R = (typeof module !== 'undefined' ? require('./rules.data.js') : root.NOUS_RULES).proof;
const last = xs => xs[xs.length - 1], ts = e => +new Date(e.at);
const sitOf = (v, i) => v.sits ? v.sits[i] : v.sit, itemId = (set, i, ver) => set.vers[ver].items[i].src || `${set.id}.${set.slots[i].id}.${ver}`;   // 隔週題沿用量測題的原題號，做過才查得出來
const lpsOf = set => [...new Set(set.slots.map(s => s.lp))];
/* 這一組考過的每一輪 */
function tries(led, set) {
  const own = led.filter(e => e.kind === 'proof' && e.pid && e.pid.startsWith(set.id + '#'));
  return [...new Set(own.map(e => e.pid))].map(pid => { const es = own.filter(e => e.pid === pid); return { pid, es, ver: es[0].ver, full: es.length >= set.slots.length, ok: es.length >= set.slots.length && es.every(e => e.ok), at: last(es).at }; });
}
const easy = (set, ver) => { const n = set.vers[ver]?.naive; return typeof n === 'number' && n > R.naiveMax; };   // 還沒量過的（null）不擋：工作站的題沒有量
const round = (led, set, t) => LM.rounds(led, set.slots[0].lp).find(r => r.pid === t.pid && r.pass);
/* 拿到的證明；沒有就是 null。gold 是隔週又過時實際隔的天數；share 是可不可以列進給別人看的那頁 */
function held(led, set) {
  const ok = tries(led, set).filter(t => t.ok && round(led, set, t)); if (!ok.length) return null;
  const f = ok[0], good = t => { const n = set.vers[t.ver]?.naive; return typeof n === 'number' && n <= R.naiveMax && !t.es.some(e => e.sim); }, w = ok.slice(1).filter(t => !easy(set, t.ver)).map(t => round(led, set, t)).filter(r => r.gap >= R.weekDays);
  return { day: f.es[0].day, gap: round(led, set, f).gap, gold: w.length ? last(w).gap : null, sim: f.es.some(e => e.sim), ...(f.es.some(e => e.imp) ? { imp: true } : {}), share: ok.some(good), ver: f.ver, items: set.slots.map((s, i) => { const e = f.es.find(x => x.item === itemId(set, i, f.ver)); return { can: s.can, q: e?.q, said: e?.said }; }) };
}
const midnight = (day, n) => { const d = new Date(day + 'T00:00'); return d.setDate(d.getDate() + n); };
/* 離上次碰到這組的學習點夠久了沒。還要等：回傳還差幾天、從什麼時候起可以；不用等：null */
function early(led, lps, now, days, pid) {
  const t = Math.max(0, ...led.filter(e => lps.includes(e.lp) && LM.touches(e) && ts(e) <= +now && !(pid && e.pid === pid)).map(ts)), day = LM.dayOf(now), from = LM.dayOf(new Date(t));
  return LM.daysBetween(from, day) >= days && now - t >= R.gapHours * 36e5 ? null : { days: Math.max(0, days - LM.daysBetween(from, day)), at: Math.max(midnight(from, days), t + R.gapHours * 36e5) };
}
/* 現在能做什麼。st：locked 還沒教完、wait 等隔天、ready 可以考、half 考到一半、repair 先補錯的那題、empty 每一版都考過了、held 有證明等隔週、week 可以換金、gold。empty: true 是沒有能發的新版本 */
function view(led, set, now) {
  if (!lpsOf(set).every(lp => led.some(e => e.lp === lp && e.kind === 'teach'))) return { st: 'locked' };
  const T = tries(led, set), t = last(T), n = T.length + 1, h = held(led, set), days = h ? R.weekDays : R.gapDays;
  if (t && !t.full) { const e = early(led, set.slots.slice(t.es.length).map(s => s.lp), now, days, t.pid); return e ? { st: h ? 'held' : 'wait', ...e } : { st: 'half', ver: t.ver, pid: t.pid, step: t.es.length, n: T.length }; }
  if (h?.gold) return { st: 'gold' };
  const free = (h ? ['W', 'A', 'B'] : ['A', 'B', 'W']).find(v => set.vers[v] && !((h || v === 'W') && easy(set, v)) && !T.some(x => x.ver === v)), none = free ? {} : { empty: true };
  if (t && !t.ok && !led.some(e => e.repair && e.item === 'repair:' + set.id && ts(e) >= ts(last(t.es)))) return { st: 'repair', ...none, ver: t.ver, wrong: set.slots.map((_, i) => i).filter(i => !t.es.find(e => e.item === itemId(set, i, t.ver))?.ok) };
  if (!free) return { st: h ? 'held' : 'empty', empty: true };
  const e = early(led, lpsOf(set), now, days); if (e) return { st: h ? 'held' : 'wait', ...e };
  return { st: h ? 'week' : 'ready', ver: free, pid: `${set.id}#${n}#${(+now).toString(36)}`, step: 0, n };   // 帶時間：兩台裝置各考一輪，合併時不會撞號
}
/* 還要等的時候，說得出從什麼時候起：今天 7:30、明天、明天 7:00、1 月 9 日 */
function when(v, now) {
  const d = new Date(Math.ceil(v.at / 6e4) * 6e4), n = LM.daysBetween(LM.dayOf(now), LM.dayOf(d)), h = d.getHours() + d.getMinutes() ? ` ${d.getHours()}:${String(d.getMinutes()).padStart(2, '0')}` : '';
  return n < 1 ? `今天${h}` : n === 1 ? `明天${h}` : `${d.getMonth() + 1} 月 ${d.getDate()} 日`;
}
/* 送出一題。r：{ ok, sec, said, est } */
function answer(p, set, r) {
  p.sync(); const v = view(p.led, set, p.now()), T = tries(p.led, set), ver = v.ver || 'A', i = v.step || 0, it = set.vers[ver].items[i];
  return p.rec({ lp: set.slots[i].lp, kind: 'proof', item: itemId(set, i, ver), ver, ctx: sitOf(set.vers[ver], i), lv: it.lv || '中', g: LM.gRate(it), ok: r.ok, hint: 0, try: 1, sec: r.sec, est: r.est || 60, pid: v.pid || (last(T) && !last(T).full ? last(T).pid : `${set.id}#${T.length + 1}#early`), naive: set.vers[ver].naive, n: v.n || T.length + 1, q: r.q || [it.ctx, it.q].filter(Boolean).join('\n'), said: r.said });
}
/* 點開證明上的原題和答案：算碰到，隔週的天數重新數 */
const peek = (p, set) => lpsOf(set).forEach(lp => p.rec({ lp, kind: 'demo', item: 'peek:' + set.id }));
/* 補救做完：碰到這組的每個學習點，隔天重新數；不進模型 */
const repaired = (p, set) => lpsOf(set).forEach(lp => p.rec({ lp, kind: 'prac', item: 'repair:' + set.id, repair: 1 }));

/* ── 徽章 ── 圓章一段＝一個學習點：none、on、gold */
const seg = (led, lp) => ['none', 'on', 'gold'][Math.max(0, LM.state(led, lp).best - 2)];

/* ── 極限挑戰 ── 一題兩步：選答案、選理由。stuck 寫每個錯答案卡在哪個學習點 */
const took = (led, c) => { const es = led.filter(e => e.kind === 'chal' && e.item === 'chal:' + c.id); return [...new Set(es.map(e => e.pid))].map(pid => es.filter(e => e.pid === pid)); };
function chal(led, c, now, door) {
  const T = took(led, c), t = last(T); if (t && t.some(e => e.win)) return { st: 'done', day: t[0].day, n: T.length };
  if (led.some(e => e.item === `chal:${c.id}.ans`)) return { st: 'shown' };
  if (!door || !c.lp.every(lp => LM.state(led, lp).now >= 3)) return { st: 'locked' };
  return t && LM.dayOf(now) <= t[0].day ? { st: 'wait' } : { st: 'open', n: T.length + 1 };
}
/* 每次作答，每個學習點各留一筆（都算碰到）。選到標在這個點的錯答案是錯；標了這個點的那一步答對是對；兩樣都沒有就是看不出來，不進模型。
   猜中率只算標在這個點的錯答案：另一個點已經有證明，當成會了。win 是整題對，星芒只看它 */
function tryChal(p, c, r) {
  p.sync(); const n = took(p.led, c).length + 1, win = r.a === c.ans && r.r === c.rans, steps = [['opt', r.a, c.ans], ['rsn', r.r, c.rans]], out = [], pid = `${c.id}#${n}#${(+p.now()).toString(36)}`;
  for (const lp of c.lp) {
    const mark = k => c.stuck[lp].filter(x => x.startsWith(k)).length, hit = steps.some(([k, v]) => c.stuck[lp].includes(k + v)), good = steps.filter(([k, v, a]) => v === a && mark(k));
    const ok = hit ? false : good.length ? true : null; out.push([lp, ok]);
    p.rec({ lp, kind: 'chal', item: 'chal:' + c.id, ctx: 'chal:' + c.id, lv: '難', g: (hit ? steps.filter(([k]) => mark(k)) : good).reduce((g, [k]) => g / (1 + mark(k)), 1), ok, win, hint: 0, try: n, sec: r.sec, est: 120, pid });
  }
  const bad = out.filter(x => x[1] === false).map(x => x[0]); return { ok: win, stuck: win ? [] : bad.length ? bad : out.filter(x => x[1] === null).map(x => x[0]) };
}
const showChal = (p, c) => c.lp.forEach(lp => p.rec({ lp, kind: 'demo', item: `chal:${c.id}.ans` }));

const API = { view, when, answer, held, repaired, peek, itemId, lpsOf, seg, chal, tryChal, showChal, tries };
if (typeof module !== 'undefined') module.exports = API; else root.NOUS_PROOF = API;
})(this);
