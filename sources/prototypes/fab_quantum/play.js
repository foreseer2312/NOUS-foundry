/* 播放器：照 cases.js 一幕一幕演。cases.js 由 Foundry 從 halls/quantum/cases/*.yaml 匯出，要改內容改 yaml。
   一幕是一串步驟：[誰, 話]、card、pick、slide、bench、cat、re（依先猜的分類回話）、art、show。 */
const CH = Object.fromEntries(CASES.ch.map(c => [c.id, c])), SETS = CASES.sets, setOf = id => SETS.find(s => s.case === id);
Object.assign(CARDS, CASES.cards);
const mem = k => k === 'c0.door' || k === 'c0.capsule' ? S.mem[k] : G[k] || S.mem[k], fill = t => t.replace(/\{([\w.]+)\}/g, (_, k) => esc(mem(k)?.v ?? '那個'));
const paint = a => a ? ART[a[0]](...a.slice(1)) : '';
/* 動手到什麼程度算做到。名字寫在 yaml 的 goal、broke、conds */
const GOAL = {
  any: () => true, ran: (s, r) => 'ones' in r || 'left' in r || 'cat' in r || 'T' in r || 'noise' in r || 'out' in r,
  same: s => s.log.length >= 3, fresh: s => s.log.length >= 4 && s.act === 'one', ten: s => s.log.length >= 10, many: s => s.runs.length >= 1, many2: s => s.runs.length >= 2,
  cool: (s, r) => r.T <= 20, atten: (s, r) => r.ok, found: (s, r) => r.found, top: (s, r) => r.ones >= 900, loud: s => s.n === 10, pts4: s => s.pts.length >= 4, day2: s => Object.keys(s.by).length >= 2,
  ruin: (s, r) => r.ruined, win3: (s, r) => r.win >= 3, below: (s, r) => r.out && s.p < 1, catHit: (s, r) => 'cat' in r, did1: (s, r) => !!r.did, step1: s => s.did.length === 1 && !!s.last, step2: s => s.did.length === 2 && !!s.last,
};
const has = (o, k) => (o || '').split(/\s+/).includes(k);
/* 條件：「欄位 比較 值」，例如 n >= 20、f = 5、act = many。說給貓聽和動手都用 */
const cond = c => { const t = c.match(/^(\S+) (=|>=|<=|<|>|!=) (\S+)$/); return s => { const a = t[1].split('.').reduce((o, k) => o?.[k], s), b = isNaN(t[3]) ? t[3] : +t[3]; return t[2] === '=' ? (typeof b === 'number' ? Math.abs(a - b) < 6e-4 : String(a) === b) : t[2] === '!=' ? String(a) !== String(b) : t[2] === '>=' ? a >= b : t[2] === '<=' ? a <= b : t[2] === '<' ? a < b : a > b; }; };
const all = cs => { const fs = [].concat(cs).map(cond); return s => fs.every(f => f(s)); };
const benchOpt = b => ({ ...b, ...(b.from ? { from: +mem(b.from)?.v || 5 } : {}), ...(b.mark ? { guess: +mem(b.mark)?.v } : {}) });
const guess = g => g.pick ? pick({ ...g.pick, q: fill(g.pick.q), fig: g.pick.fig ? FIG[g.pick.fig]() : '' }) : slide(g.slide);
async function step(x) {
  if (Array.isArray(x)) return say(x[0], fill(x[1]));
  if (x.art) return stage(paint(x.art));
  if (x.card) return card(x.card, x);
  if (x.pick || x.slide) { stage(null); return guess(x); }
  if (x.re) { const m = mem(x.re)?.cls, ls = x[m] || x.other || []; for (const l of ls) await step(l); return; }
  if (x.opt) { if (await choose(`<p class="lead">${x.opt.q}</p>`, [x.opt.go, x.opt.skip])) return; for (const l of x.opt.steps) await step(l); return; }
  if (x.write) return wait(done => { stage(null); panel(`<label class="q" for="wr">${x.write.q}</label><input class="ans" id="wr" maxlength="60" autocomplete="off" value="${esc(S.note || '')}"><p class="small">${x.write.small}</p><button type="button" class="btn" id="next">${x.write.go}</button><button type="button" class="btn sec" id="no">${x.write.skip}</button>`, 'focus'); $('#next').onclick = () => { S.note = $('#wr').value.trim(); save(); done(); }; $('#no').onclick = () => done(); });
  if (x.show) return press(`<div class="card">${x.show.name ? `<h2>${x.show.name}</h2>` : ''}${x.show.lines.map(l => `<p>${fill(l)}</p>`).join('')}</div>`, x.show.label);
  if (x.bench) { const b = x.bench; stage(null); return bench(b.use, { ...benchOpt(b), goal: (s, r) => { const ok = b.goal.includes(' ') ? all(b.goal.split(' & '))({ ...s, ...r }) : GOAL[b.goal](s, r); return ok && (b.say ? fill(b.say) : true); } }); }
  if (x.cat) { const c = x.cat; stage(x.art0 ? paint(x.art0) : null); return catTest({ ...c, conds: c.conds.map(([t, k]) => [t, all(k.split(' & '))]), predict: async () => { stage(null); await guess(c.predict); return mem((c.predict.pick || c.predict.slide).item)?.cls === 'ok'; }, bench: (el, on) => B[c.bench.use](el, { ...benchOpt(c.bench), ...on }), broke: (r, s) => all(c.broke.split(' & '))({ ...s, ...r }) }); }
}
const doScene = async sc => { stage(paint(sc.art)); for (const x of sc.steps) await step(x); };

/* ── 節點 ── */
const N = {};
const go = async (n, at) => { run++; redo = false; S.node = n; const d = P.today(); if (!S.days.includes(d)) { S.days.push(d); } log({ ev: 'enter' }); if (dlg.open) dlg.close(); scrollTo(0, 0); const [k, ...a] = n.split(':'); $('#bar').hidden = k === 'title'; $('#b-card').hidden = k === 'proof' || k === 'chal'; $('#b-home').hidden = !/^(ch|redo|proof|chal)$/.test(k); $('#where').textContent = '打開盒子之前'; await N[k](...a, at); };
const opened = i => !i || !!S.fin[CASES.ch[i - 1].id], doorAfter = id => { const i = CASES.ch.findIndex(c => c.id === id); return i === CASES.ch.length - 1 ? !!S.fin[id] : opened(i + 1); };
const due = () => SETS.filter(s => ['ready', 'half', 'week'].includes(NOUS_PROOF.view(P.led, s, P.now()).st));
const begun = () => !!Object.keys(S.ch).length || !!S.fin.c0, viewOf = id => NOUS_PROOF.view(P.led, setOf(id), P.now()), when = v => NOUS_PROOF.when(v, P.now());
const keep = () => NOUS_KEEP.out(P, openDlg, toast), restore = () => NOUS_KEEP.back(P, openDlg, () => { S = JSON.parse(localStorage.getItem(KEY)) || S; go(due().length ? 'back' : begun() ? 'home' : 'title'); toast('接回來了'); });
N.title = async () => { stage(ART.closed()); const i = await choose('<h1>打開盒子之前</h1><p>1935 年的一個箱子，裡面有一隻貓。</p><p class="small">NOUS Fab 科學系列　量子館　內測原型</p>', [begun() ? '接著走' : '開始', '接回進度', '回到入口']); if (i === 2) return location.href = '../index.html'; if (i === 1) { go('title'); return restore(); } go(due().length ? 'back' : begun() ? 'home' : 'ch:c0'); };
/* 隔天回來的第一個畫面：貓說一句，下面就是證明鈕。考過的內容一個字都不先提 */
N.back = async () => { const d = due(); if (!d.length) return go('home'); stage(fridge(0)); const nx = CASES.ch.find(c => !S.fin[c.id]), st = viewOf(d[0].case).st;
  const i = await choose(`${boxHTML('貓', `你回來了。${nx ? `${nx.year ? nx.year + ' ' : ''}那扇門還開著。` : '七扇門都還開著。'}${S.mem['c0.capsule'] && !S.fin.c4 ? '<br>你的鐵盒，我沒偷看。' : ''}`)}<p>〈${d[0].name}〉${ST[st]}。</p><p class="small">沒有提示。${d.length > 1 ? `後面還有 ${d.length - 1} 張。` : ''}</p>`, [st === 'half' ? '把剩下那題做完' : st === 'week' ? '先換金色，兩題' : '先拿證明，兩題', '先往下走']); go(i ? 'home' : 'proof:' + d[0].case); };
const ST = { locked: '', wait: '可以拿證明', ready: '可以拿證明', half: '還有一題', repair: '補一次，再考一次', empty: '題目都考過了', held: '證明拿到了', week: '可以換金色', gold: '金色' };
const stOf = v => v.st === 'wait' ? `${when(v)}起，可以拿證明` : v.st === 'held' && v.empty ? '證明拿到了，隔週題準備中' : ST[v.st];
const NONEW = '每一組題目都考過了。新題做好，會出現在樓層裡。';
N.home = async () => { stage(fridge(Math.min(4, CASES.ch.filter(c => S.fin[c.id]).length), { full: 1 })); const cur = CASES.ch.findIndex(c => !S.fin[c.id]);
  const to = await wait(done => { const p = panel(`<h2>往下走</h2><div class="floors">${CASES.ch.map((c, i) => { const v = viewOf(c.id); return `<button type="button" class="floor ${i === cur ? 'now' : ''}" data-g="ch:${c.id}" ${opened(i) ? '' : 'disabled'}><span class="yr">${c.year || c.tag}</span><span><b>${opened(i) ? c.name : '門還關著'}</b><small>${opened(i) ? S.fin[c.id] ? '走完了' : S.ch[c.id] ? '接著走' : c.odd : ''}</small></span><small>${stOf(v)}</small></button>`; }).join('')}</div>${due().map(s => `<button type="button" class="btn" data-g="proof:${s.case}">〈${s.name}〉${ST[viewOf(s.case).st]}</button>`).join('')}${SETS.filter(s => viewOf(s.case).st === 'repair').map(s => `<button type="button" class="btn sec" data-g="redo:${s.case}">〈${s.name}〉回去再做一次</button>`).join('')}${SETS.filter(s => viewOf(s.case).st === 'empty').map(s => `<button type="button" class="btn sec" data-g="drill:${s.case}">〈${s.name}〉練考過的題，不計分</button>`).join('')}<button type="button" class="btn sec" id="keep">存一份</button><a class="btn sec" href="../index.html#passport">打開護照</a><a class="btn sec" href="../index.html">回到入口</a>`); $('#keep').onclick = keep; $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); }); go(to); };
N.ch = async id => { const c = CH[id]; $('#where').textContent = c.year ? `${c.year}　${c.name}` : c.name;
  if (S.fin[id] && !S.ch[id]) { const v = viewOf(id), can = ['ready', 'half', 'week'].includes(v.st);   // 重看會碰到工具卡，證明的時間從今天重新數：先說清楚
    if (can || ['wait', 'held'].includes(v.st) && !v.empty) { stage(null); const i = await choose(`<h2>要再看一次〈${c.name}〉嗎？</h2><p>${can ? `現在就${ST[v.st]}。` : ''}重看以後，${['week', 'held'].includes(v.st) ? '換金色要重新數 7 天。' : '證明要等到明天。'}</p>`, [...(can ? ['先去考，兩題'] : []), '再看一次', '回樓層']); if (can && !i) return go('proof:' + id); if (i === (can ? 2 : 1)) return go('home'); }
    S.ch[id] = 0; }
  for (let i = S.ch[id] || 0; i < c.scenes.length; i = S.ch[id]) { if (sit > 2700) { sit = 0; await press('<h2>玩了 45 分鐘了</h2><p>起來走走吧，看看遠的地方。進度都存好了。</p>'); } log({ ev: 'scene', id: c.scenes[i].id, act: S.act }); await doScene(c.scenes[i]); S.ch[id] = i + 1; save(); }
  delete S.ch[id]; S.fin[id] ||= P.today(); save(); go('door:' + id); };
/* 樓梯口：下一道門。今天到這裡，什麼都不會少 */
N.door = async id => { const c = CH[id], i = CASES.ch.indexOf(c), nx = CASES.ch[i + 1]; stage(paint(c.door.art)); for (const x of c.door.steps) await step(x); if (!nx) return go('end'); const v = viewOf(id); for (;;) { const k = await choose(`<p>${c.door.q.join('<br>')}</p>${v.st === 'wait' ? `<p class="small">${when(v)}起，〈${c.name}〉有兩題證明。</p>` : ''}`, ['往下走', '今天到這裡', '存一份']); if (k === 2) { keep(); continue; } if (!k) return go('ch:' + nx.id); break; } for (const l of c.door.bye) await say('貓', fill(l)); go('home'); };
/* 七扇門走完：接下來能做的三件事 */
N.end = async () => { const v = viewOf('c6'), d = due(), ch = CASES.chal.filter(c => NOUS_PROOF.chal(P.led, c, P.now(), !c.after || doorAfter(c.after)).st === 'open'); stage(paint(['end']));
  const i = await choose(`<h2>七扇門都走完了</h2><p>${d.length ? `〈${d[0].name}〉${ST[viewOf(d[0].case).st]}。` : v.st === 'wait' ? `${when(v)}起，〈${CH.c6.name}〉有兩題證明。` : '證明都收在護照裡。'}</p><p class="small">晶片怎麼做出來的？半導體館從那裡開始。</p>`, [d.length ? '先拿證明，兩題' : '回樓層', ch.length ? `極限挑戰：${ch[0].title}` : '看護照和極限挑戰', '去半導體館']);
  if (i === 2) return location.href = '../fab_v4/index.html'; if (i === 1) return ch.length ? go('chal:' + ch[0].id) : location.href = '../index.html#passport'; go(d.length ? 'proof:' + d[0].case : 'home'); };

/* ── 證明題 ── 沒有角色、沒有工具卡、沒有提示。兩題都送出才看結果 */
const near = (v, a, tol) => v !== null && Math.abs(v - a) <= Math.max(Math.abs(a) * tol, 1e-9);
const ask = (it, o) => wait(done => { const t0 = Date.now(); let a = null, r = null; const p = panel(`<p class="small">${o.head}</p>${it.ctx ? `<p class="ctx">${it.ctx}</p>` : ''}<p class="q">${it.q}</p>${it.type === 'num' ? `<label for="ans">你的答案（${it.unit}）</label><input class="ans" id="ans" inputmode="decimal" autocomplete="off">` : `<div class="reply">${it.opts.map((x, i) => `<button type="button" class="opt" data-a="${i}" aria-pressed="false">${x}</button>`).join('')}</div>`}${it.reasons ? `<p class="lead">因為</p><div class="reply">${it.reasons.map((x, i) => `<button type="button" class="opt" data-r="${i}" aria-pressed="false">${x}</button>`).join('')}</div>` : ''}${CALC}<button type="button" class="btn" id="ok" disabled>${o.label}</button>`, 'focus'); wireCalc();
  const chk = () => { $('#ok').disabled = (it.type === 'num' ? calc($('#ans').value) === null : a === null) || (it.reasons && r === null); }, mark = (k, v) => $$(`[data-${k}]`, p).forEach(b => { const on = +b.dataset[k] === v; b.classList.toggle('sel', on); b.setAttribute('aria-pressed', on); });
  $$('[data-a]', p).forEach(b => b.onclick = () => { a = +b.dataset.a; mark('a', a); chk(); }); $$('[data-r]', p).forEach(b => b.onclick = () => { r = +b.dataset.r; mark('r', r); chk(); }); if ($('#ans')) $('#ans').oninput = chk;
  $('#ok').onclick = () => { const v = it.type === 'num' ? calc($('#ans').value) : a, ok = it.type === 'num' ? near(v, it.value, it.tol) : a === it.ans && (!it.reasons || r === it.rans); done({ ok, a, r, sec: (Date.now() - t0) / 1000, said: it.type === 'num' ? `${v}${it.unit === '%' ? '' : ' '}${it.unit}` : it.opts[a] + (it.reasons ? `。因為：${it.reasons[r]}` : '') }); }; });
N.proof = async id => { const set = setOf(id); $('#where').textContent = '證明題'; let v = NOUS_PROOF.view(P.led, set, P.now()); if (!['ready', 'half', 'week'].includes(v.st)) return go('home'); const { ver, pid } = v, n = set.slots.length; stage(null);
  for (let i = v.step; i < n; i++) { const r = await ask(set.vers[ver].items[i], { head: `第 ${i + 1} 題，共 ${n} 題。這裡沒有提示。`, label: i < n - 1 ? '送出，下一題' : '送出，看結果' }); NOUS_PROOF.answer(P, set, r); }
  go(`out:${id}:${ver}`); };
N.out = async (id, ver) => { const set = setOf(id), t = NOUS_PROOF.tries(P.led, set).find(x => x.ver === ver), h = NOUS_PROOF.held(P.led, set); stage(null);
  if (t.ok && h) { stage(NOUS_BADGE.setHex(set, P.led)); await press(`<h2>${ver === 'W' && h.gold ? `隔了 ${h.gold} 天，還做得出來。` : '證明是你的了。'}</h2>${set.slots.map(s => `<p class="lead">${s.can}</p>`).join('')}<p>${ver === 'W' ? '同一件事，換了情境，沒有提示。' : '隔一天、換情境、沒提示，兩題都對。'}</p><p class="small">自主練習紀錄，未經監考。</p>`, '收好，往下走'); return go('home'); }
  const v = NOUS_PROOF.view(P.led, set, P.now()); const k = await choose(`<h2>${t.ok ? '兩題都對，可是還不到隔天。' : '有一題還沒站穩'}</h2>${t.es.map((e, i) => `<div class="fb ${e.ok ? 'ok' : ''}"><b>第 ${i + 1} 題${e.ok ? '，對了' : ''}</b><span class="ctx">${set.vers[ver].items[i].why}</span></div>`).join('')}<p>${h ? '證明還是你的，什麼都不會少。' : v.empty ? `${NONEW}現在可以回去補，也能練考過的題。` : '回去再做一次，三到五分鐘，不計分。隔天會換兩題新的。'}</p>`, v.st === 'repair' ? ['回去再做一次', '先往下走'] : ['好']); go(v.st === 'repair' && !k ? 'redo:' + id : 'home'); };
/* 補救：回到教它的那一幕，再動手一次，不計分 */
N.redo = async id => { const set = setOf(id), v = NOUS_PROOF.view(P.led, set, P.now()); if (v.st !== 'repair') return go('home'); redo = true; for (const s of new Set(v.wrong.flatMap(i => set.slots[i].redo))) await doScene(CASES.ch.flatMap(c => c.scenes).find(x => x.id === s)); NOUS_PROOF.repaired(P, set); redo = false; stage(null); const n = viewOf(id); await press(`<h2>補好了</h2><p>${n.empty ? NONEW : `${when(n)}起可以再考，會換兩題新的。`}</p>`); go('home'); };
/* 每一版都考過、還沒拿到證明：練考過的題。每題做完就看解說，不計分、不發證明 */
N.drill = async id => { const set = setOf(id); $('#where').textContent = '練習'; stage(null); const its = [...new Set(NOUS_PROOF.tries(P.led, set).map(t => t.ver))].flatMap(v => set.vers[v].items);
  for (const [i, it] of its.entries()) { const r = await ask(it, { head: `練習第 ${i + 1} 題，共 ${its.length} 題。不計分。`, label: '看解說' }); const k = await choose(`<div class="fb ${r.ok ? 'ok' : ''}"><b>${r.ok ? '對了' : '還沒對'}</b><span class="ctx">${it.why}</span></div>`, i < its.length - 1 ? ['下一題', '今天到這裡'] : ['回樓層']); if (k) break; } go('home'); };
/* 極限挑戰：一題兩步，入口在護照 */
N.chal = async id => { const c = CASES.chal.find(x => x.id === id), v = NOUS_PROOF.chal(P.led, c, P.now(), !c.after || doorAfter(c.after)); if (v.st !== 'open') return location.href = '../index.html#passport'; stage(null); $('#where').textContent = c.title;
  const r = await ask(c, { head: '把兩件學過的事，用在沒見過的地方。不計分。做完這題，金色從今天重新數 7 天。', label: '送出' }), o = NOUS_PROOF.tryChal(P, c, r); if (o.ok) { await press(`<h2>${v.n > 1 ? `想了 ${v.n} 次，解開了。` : '解開了'}</h2>${v.n > 1 ? '' : `<p class="lead">${c.can}</p>`}<p class="ctx">${c.why}</p>`, '收進護照'); return location.href = '../index.html#passport'; }
  const at = SETS.flatMap(s => s.slots.map(x => [s, x])).filter(([, x]) => o.stuck.includes(x.lp)), k = await choose(`<h2>卡在這一步</h2>${o.stuck.map(lp => `<p class="lead">${c.hints[c.lp.indexOf(lp)]}</p>`).join('')}<p>沒過也不會少任何東西。</p>`, ['我再想想', '直接看解答', ...(at[0] ? [`回去看〈${at[0][0].name}〉`] : [])]);
  if (k === 1 && await choose('<h2>看了解答，這題的星芒就不再發</h2><p>其他的都不會少。也可以明天再想。</p>', ['我再想想', '看解答'])) { NOUS_PROOF.showChal(P, c); await press(`<h2>解答</h2><p class="lead">${c.opts[c.ans]}。${c.reasons[c.rans]}。</p><p class="ctx">${c.why}</p>`); } if (k === 2) return go('ch:' + at[0][0].case); location.href = '../index.html#passport'; };

/* 試玩紀錄：給團隊算「卡在哪一步、隔天有沒有回來」。只挑需要的欄位，學生寫的那句話（S.note）不在裡面 */
const playlog = () => JSON.stringify({ kind: 'nous.playlog', v: 1, hall: 'quantum', id: (S.id ||= Math.random().toString(36).slice(2, 10)), at: P.now().toISOString(), days: S.days, act: S.act, fin: S.fin, ch: S.ch, ev: S.ev, led: P.led.filter(e => e.lp.startsWith('LP-QC')).map(({ lp, kind, item, ok, day, at, pid, ver, sec, sim, imp, repair }) => ({ lp, kind, item, ok, day, at, pid, ver, sec, sim, imp, repair })) });

/* ── 頂端的鈕、內測面板 ── */
$('#b-home').onclick = () => go('home');
$('#b-dev').onclick = () => { openDlg(`<h2>內測面板</h2><p>給內測的人用，學生的正式版看不到。</p><button type="button" class="btn" id="d-day">跳到明天</button><button type="button" class="btn sec" id="d-week">跳到一週後</button><p class="small">現在算是 ${P.today()}。用跳的做出來的紀錄會標記，不算進團隊數字。</p><h3>跳到哪一章</h3>${CASES.ch.map(c => `<button type="button" class="btn sec" data-c="${c.id}">${c.tag}　${c.name}</button>`).join('')}<h3>學習者模型</h3><p class="small">程度只給內測看，用來決定接下來給什麼。學會了沒，只看隔天和隔週。</p>${[...new Set(SETS.flatMap(s => s.slots.map(x => x.lp)))].map(lp => { const m = LM.m(P.led, lp), t = LM.state(P.led, lp); return `<p class="small"><b>${lp}</b>　程度 ${m.v === null ? '還沒有' : m.v.toFixed(2)}　證據 ${m.n} 筆　現在：${['沒碰過', '碰過', '當下會', '隔天會', '隔週會'][t.now]}</p>`; }).join('')}<h3>試玩紀錄</h3><p class="small">每一步的時間、選了什麼、證明對錯。不含名字和終章寫的那句話。</p><button type="button" class="btn sec" id="d-rec">複製試玩紀錄</button><button type="button" class="btn sec" id="d-new">量子館故事重來（護照不動）</button>`);
  $('#d-rec').onclick = () => NOUS_KEEP.text(openDlg, toast, '試玩紀錄', ['整段複製，存成一個 .json 檔。'], playlog());
  const skip = n => () => { P.skip(n); go(due().length ? 'back' : 'home'); }; $('#d-day').onclick = skip(1); $('#d-week').onclick = skip(8); $('#d-new').onclick = () => { S = fresh(); save(); go('title'); };
  $$('[data-c]', din).forEach(b => b.onclick = () => { const i = CASES.ch.findIndex(c => c.id === b.dataset.c); CASES.ch.slice(0, i).forEach(c => { S.fin[c.id] ||= P.today(); }); delete S.ch[b.dataset.c]; save(); go('ch:' + b.dataset.c); }); };
/* 網址帶 #chal-題號 或 #proof-章號，從護照直接進來 */
const h0 = location.hash.match(/^#(chal|proof)-([\w-]+)$/); if (h0) history.replaceState(null, '', location.pathname);
go(h0 ? `${h0[1]}:${h0[2]}` : !begun() ? 'title' : due().length ? 'back' : /^ch:/.test(S.node) ? S.node : 'home');
