/* 播放器：照 cases.js 一幕一幕演。cases.js 由 Foundry 從 halls/quantum/cases/*.yaml 匯出，要改內容改 yaml。
   一幕是一串步驟：[誰, 話]、card、pick、slide、bench、cat、re（依先猜的分類回話）、art、show。 */
const CH = Object.fromEntries(CASES.ch.map(c => [c.id, c])), SETS = CASES.sets, setOf = id => SETS.find(s => s.case === id);
Object.assign(CARDS, CASES.cards);
const mem = k => k === 'c0.door' || k === 'c0.capsule' ? S.mem[k] : G[k] || S.mem[k], fill = t => t.replace(/\{([\w.]+)\}/g, (_, k) => esc(mem(k)?.v ?? '那個'));
const paint = a => a ? (ART[a[0]] || { timewin, fridge }[a[0]])(...a.slice(1)) : '';
/* 動手到什麼程度算做到。名字寫在 yaml 的 goal、broke、conds */
const GOAL = {
  any: () => true, ran: (s, r) => 'ones' in r || 'left' in r || 'cat' in r || 'T' in r || 'noise' in r || 'out' in r,
  same: s => s.log.length >= 3, fresh: s => s.log.length >= 4 && s.act === 'one', ten: s => s.log.length >= 10, many: s => s.runs.length >= 1, many2: s => s.runs.length >= 2,
  cool: (s, r) => r.T <= 20, atten: (s, r) => r.ok, found: (s, r) => r.found, top: (s, r) => r.ones >= 900, loud: s => s.n === 10, pts4: s => s.pts.length >= 4, day3: s => (s.tour ||= new Set()).add(s.day).size >= 3 && s.pts.length > 0,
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
const go = async (n, at) => { run++; redo = false; S.node = n; const d = P.today(); if (!S.days.includes(d)) { S.days.push(d); } log({ ev: 'enter' }); if (dlg.open) dlg.close(); scrollTo(0, 0); const [k, ...a] = n.split(':'); $('#bar').hidden = k === 'title'; $('#b-card').hidden = k === 'proof' || k === 'chal'; $('#where').textContent = '打開盒子之前'; await N[k](...a, at); };
const opened = i => !i || !!S.fin[CASES.ch[i - 1].id], doorAfter = id => { const i = CASES.ch.findIndex(c => c.id === id); return i === CASES.ch.length - 1 ? !!S.fin[id] : opened(i + 1); };
const due = () => SETS.filter(s => ['ready', 'half', 'week'].includes(NOUS_PROOF.view(P.led, s, P.now()).st));
N.title = async () => { stage(ART.closed()); const i = await choose('<h1>打開盒子之前</h1><p>1935 年的一個箱子，裡面有一隻貓。</p><p class="small">NOUS Fab 科學系列　量子館　內測原型</p>', S.days.length > 1 || S.ch.c0 ? ['接著走', '回到入口'] : ['開始', '回到入口']); if (i) return location.href = '../index.html'; go(due().length ? 'back' : S.ch.c0 || S.fin.c0 ? 'home' : 'ch:c0'); };
/* 隔天回來，第一個畫面先問要不要做證明題；不做也能往下走 */
N.back = async () => { const d = due(); if (!d.length) return go('home'); stage(null); const i = await choose(`<h2>昨天學的，今天還會嗎？</h2><p>〈${d[0].name}〉有兩題新的。沒有提示，兩題都對，證明就是你的。</p>`, ['開始作答', '先往下走']); go(i ? 'home' : 'proof:' + d[0].case); };
const ST = { locked: '', wait: '明天可以拿證明', ready: '可以拿證明', half: '還有一題', repair: '補一次，隔天再考', empty: '新題準備中', held: '證明拿到了', week: '可以換金色', gold: '金色' };
N.home = async () => { stage(fridge(Math.min(4, CASES.ch.filter(c => S.fin[c.id]).length))); const cur = CASES.ch.findIndex(c => !S.fin[c.id]);
  const to = await wait(done => { const p = panel(`<h2>往下走</h2><div class="floors">${CASES.ch.map((c, i) => { const v = NOUS_PROOF.view(P.led, setOf(c.id), P.now()); return `<button type="button" class="floor ${i === cur ? 'now' : ''}" data-g="ch:${c.id}" ${opened(i) ? '' : 'disabled'}><span class="yr">${c.year || c.tag}</span><span><b>${opened(i) ? c.name : '門還關著'}</b><small>${opened(i) ? S.fin[c.id] ? '走完了，可以再看一次' : S.ch[c.id] ? '接著走' : c.odd : ''}</small></span><small>${ST[v.st]}</small></button>`; }).join('')}</div>${due().map(s => `<button type="button" class="btn" data-g="proof:${s.case}">〈${s.name}〉${ST[NOUS_PROOF.view(P.led, s, P.now()).st]}</button>`).join('')}${SETS.filter(s => NOUS_PROOF.view(P.led, s, P.now()).st === 'repair').map(s => `<button type="button" class="btn sec" data-g="redo:${s.case}">〈${s.name}〉回去再做一次</button>`).join('')}<a class="btn sec" href="../index.html#passport">打開護照</a>`); $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); }); go(to); };
N.ch = async id => { const c = CH[id]; $('#where').textContent = c.year ? `${c.year}　${c.name}` : c.name; if (S.fin[id] && !S.ch[id]) S.ch[id] = 0;
  for (let i = S.ch[id] || 0; i < c.scenes.length; i = S.ch[id]) { if (sit > 2700) { sit = 0; await press('<h2>玩了 45 分鐘了</h2><p>起來走走吧，看看遠的地方。進度都存好了。</p>'); } await doScene(c.scenes[i]); S.ch[id] = i + 1; save(); }
  delete S.ch[id]; S.fin[id] ||= P.today(); save(); go('door:' + id); };
/* 樓梯口：下一道門。今天到這裡，什麼都不會少 */
N.door = async id => { const c = CH[id], i = CASES.ch.indexOf(c), nx = CASES.ch[i + 1]; stage(paint(c.door.art)); for (const x of c.door.steps) await step(x); if (!nx) return go('home'); const k = await choose(`<p>${c.door.q.join('<br>')}</p><p class="small">明天回來，有〈${c.name}〉的兩題證明。</p>`, ['往下走', '今天到這裡']); if (!k) return go('ch:' + nx.id); for (const l of c.door.bye) await say('貓', l); go('home'); };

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
  if (t.ok && h) { stage(NOUS_BADGE.setHex(set, P.led)); await press(`<h2>${ver === 'W' && h.gold ? `隔了 ${h.gold} 天，還做得出來。` : '證明是你的了。'}</h2>${set.slots.map(s => `<p class="lead">${s.can}</p>`).join('')}<p>${ver === 'W' ? '同一件事，換了情境，沒有提示。' : '隔一天、換情境、沒提示，兩題都對。'}</p><p class="small">自主練習紀錄，未經監考。</p>`, '收進護照'); return go('home'); }
  const v = NOUS_PROOF.view(P.led, set, P.now()); const k = await choose(`<h2>${t.ok ? '兩題都對，可是還不到隔天。' : '有一題還沒站穩'}</h2>${t.es.map((e, i) => `<div class="fb ${e.ok ? 'ok' : ''}"><b>第 ${i + 1} 題${e.ok ? '，對了' : ''}</b><span class="ctx">${set.vers[ver].items[i].why}</span></div>`).join('')}<p>${h ? '證明還是你的，什麼都不會少。' : '回去再做一次，三到五分鐘，不計分。隔天會換兩題新的。'}</p>`, v.st === 'repair' ? ['回去再做一次', '先往下走'] : ['好']); go(v.st === 'repair' && !k ? 'redo:' + id : 'home'); };
/* 補救：回到教它的那一幕，再動手一次，不計分 */
N.redo = async id => { const set = setOf(id), v = NOUS_PROOF.view(P.led, set, P.now()); if (v.st !== 'repair') return go('home'); redo = true; for (const s of new Set(v.wrong.flatMap(i => set.slots[i].redo))) await doScene(CASES.ch.flatMap(c => c.scenes).find(x => x.id === s)); NOUS_PROOF.repaired(P, set); redo = false; stage(null); await press('<h2>補好了</h2><p>明天可以再考，會換兩題新的。</p>'); go('home'); };
/* 極限挑戰：一題兩步，入口在護照 */
N.chal = async id => { const c = CASES.chal.find(x => x.id === id), v = NOUS_PROOF.chal(P.led, c, P.now(), !c.after || doorAfter(c.after)); if (v.st !== 'open') return location.href = '../index.html#passport'; stage(null); $('#where').textContent = c.title;
  const r = await ask(c, { head: '把兩件學過的事，用在沒見過的地方。不計分。做完這題，金色從今天重新數 7 天。', label: '送出' }), o = NOUS_PROOF.tryChal(P, c, r); if (o.ok) { await press(`<h2>${v.n > 1 ? `想了 ${v.n} 次，解開了。` : '解開了'}</h2>${v.n > 1 ? '' : `<p class="lead">${c.can}</p>`}<p class="ctx">${c.why}</p>`, '收進護照'); return location.href = '../index.html#passport'; }
  const at = SETS.flatMap(s => s.slots.map(x => [s, x])).filter(([, x]) => o.stuck.includes(x.lp)), k = await choose(`<h2>卡在這一步</h2>${o.stuck.map(lp => `<p class="lead">${c.hints[c.lp.indexOf(lp)]}</p>`).join('')}<p>沒過也不會少任何東西。</p>`, ['我再想想', '直接看解答', ...(at[0] ? [`回去看〈${at[0][0].name}〉`] : [])]);
  if (k === 1) { NOUS_PROOF.showChal(P, c); await press(`<h2>解答</h2><p class="lead">${c.opts[c.ans]}。${c.reasons[c.rans]}。</p><p class="ctx">${c.why}</p>`); } if (k === 2) return go('ch:' + at[0][0].case); location.href = '../index.html#passport'; };

/* ── 內測面板 ── */
$('#b-dev').onclick = () => { openDlg(`<h2>內測面板</h2><p>給內測的人用，學生的正式版看不到。</p><button type="button" class="btn" id="d-day">跳到明天</button><button type="button" class="btn sec" id="d-week">跳到一週後</button><p class="small">現在算是 ${P.today()}。用跳的做出來的紀錄會標記，不算進團隊數字。</p><h3>跳到哪一章</h3>${CASES.ch.map(c => `<button type="button" class="btn sec" data-c="${c.id}">${c.tag}　${c.name}</button>`).join('')}<h3>學習者模型</h3><p class="small">程度只給內測看，用來決定接下來給什麼。學會了沒，只看隔天和隔週。</p>${[...new Set(SETS.flatMap(s => s.slots.map(x => x.lp)))].map(lp => { const m = LM.m(P.led, lp), t = LM.state(P.led, lp); return `<p class="small"><b>${lp}</b>　程度 ${m.v === null ? '還沒有' : m.v.toFixed(2)}　證據 ${m.n} 筆　現在：${['沒碰過', '碰過', '當下會', '隔天會', '隔週會'][t.now]}</p>`; }).join('')}<button type="button" class="btn sec" id="d-new">量子館故事重來（護照不動）</button>`);
  const skip = n => () => { P.skip(n); go(due().length ? 'back' : 'home'); }; $('#d-day').onclick = skip(1); $('#d-week').onclick = skip(8); $('#d-new').onclick = () => { S = fresh(); save(); go('title'); };
  $$('[data-c]', din).forEach(b => b.onclick = () => { const i = CASES.ch.findIndex(c => c.id === b.dataset.c); CASES.ch.slice(0, i).forEach(c => { S.fin[c.id] ||= P.today(); }); delete S.ch[b.dataset.c]; save(); go('ch:' + b.dataset.c); }); };
/* 網址帶 #chal-題號 或 #proof-章號，從護照直接進來 */
const h0 = location.hash.match(/^#(chal|proof)-([\w-]+)$/); if (h0) history.replaceState(null, '', location.pathname);
go(h0 ? `${h0[1]}:${h0[2]}` : /^(title|proof|out|chal|redo|door)/.test(S.node) ? (S.node === 'title' || due().length ? 'title' : 'home') : due().length ? 'back' : S.node);
