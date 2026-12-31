/* 播放器：照 cases.js 一幕一幕演。cases.js 由 Foundry 從 halls/quantum/cases/*.yaml 匯出，要改內容改 yaml。
   一幕是一串步驟，每種步驟一個函式，名字就是 yaml 的欄位名；[誰, 話] 是對話。格式說明見 foundry/cases.py 開頭。 */
const CH = Object.fromEntries(CASES.ch.map(c => [c.id, c])), OT = CASES.ch.filter(c => c.part),   // OT 加班篇：終章以後的委託
  SETS = CASES.sets, setOf = id => SETS.find(s => s.case === id);
Object.assign(CARDS, CASES.cards);
/* 跟貓打賭：看過結果的才算。bet 是誰贏得多，bet.you、bet.cat 是各贏幾次，n. 開頭是貓偷偷數的；note 是第一季結尾學生寫在門口的那句 */
const betOf = c => c.door.steps.find(x => x.bet)?.bet, wager = (b, m) => { const me = b.opts.find(o => o.c === m.cls), cat = b.opts[me.cat]; return { cat: cat.t, win: me.c === b.ans ? 'you' : cat.c === b.ans ? 'cat' : 'none' }; };
const tally = () => { const n = { you: 0, cat: 0, none: 0 }; CASES.ch.forEach(c => { const b = betOf(c), m = b && S.mem[b.key]; if (m?.seen) n[wager(b, m).win]++; }); return n; };
const mem = k => { const [p, w] = k.split('.'); if (k === 'note') return S.note ? { v: S.note, cls: 'has' } : null; if (p !== 'bet') return G[k] || S.mem[k]; const n = tally(); return w ? { v: n[w] } : { cls: n.you + n.cat + n.none ? n.you > n.cat ? 'more' : n.you < n.cat ? 'less' : 'even' : 'other' }; };
const fill = t => t.replace(/\{([\w.]+)\}/g, (_, k) => esc(V[k] ?? mem(k)?.v ?? (k.startsWith('n.') ? '好幾' : '那個')));
const paint = a => a ? ART[a[0]](...a.slice(1)) : '';
/* 條件：「欄位 比較 值」，用 & 連起來，例如 T <= 20 & n = 0。工作台的 goal、tell、grade 都用 */
const cond = c => { const t = c.match(/^(\S+) (=|>=|<=|<|>|!=) (\S+)$/); return s => { const a = s[t[1]], b = isNaN(t[3]) ? t[3] : +t[3]; return t[2] === '=' ? (typeof b === 'number' ? Math.abs(a - b) < 6e-4 : String(a) === b) : t[2] === '!=' ? String(a) !== String(b) : t[2] === '>=' ? a >= b : t[2] === '<=' ? a <= b : t[2] === '<' ? a < b : a > b; }; };
const all = c => { const fs = c.split(' & ').map(cond); return s => fs.every(f => f(s)); };
const next = (html, label = '繼續') => wait(done => { panel(`${html}<button type="button" class="btn" id="next">${label}</button>`, 'wide'); $('#next').onclick = () => done(); });

/* ── 拿去用 ── 貓照學生的話去做，左邊是照你的話，右邊是真的 */
const duo = (a, b, l = '照你的話', r = '真的') => `<div class="duo"><div><small>${l}</small><b>${a}</b></div><div><small>${r}</small><b>${b}</b></div></div>`, num = n => (+n).toLocaleString('en', { maximumFractionDigits: 5 });
const strip = xs => `<div class="strip">${xs.map(v => `<b class="v${v}">${v}</b>`).join('')}</div>`, stop = (T, want) => duo(`${want} mK`, `${T.toFixed(1)} mK`, '要的溫度', '停在') + thermo(T, 40, want);
const USE = {
  again5: c => `<p class="small">${{ ok: '洗掉再問，問五次：', reask: '只問，不洗，問五次：', loud: '用吼的，問五次：' }[c]}</p>${strip(c === 'ok' ? [1, 0, 1, 1, 0] : [1, 1, 1, 1, 1])}`,
  tag07: c => { V.real = QSIM.shots(.49, 'c0|tag07'); return `<p class="small">換一盒標籤 0.7，重來 1,000 次</p>${duo({ raw: 700, half: 350, ok: 490 }[c] + ' 次', V.real + ' 次')}`; },
  fill: (c, v, g) => stop(QSIM.tempAt(g.heat[v]), g.want), spare: (c, v) => stop(QSIM.fillT(2 + [9, 7, 2][v]), 30),
  blocks: (c, v) => `<p class="chain">1,250${Array.from({ length: v + 4 }, (_, i) => ` → <b>${num(1250 / 10 ** (i + 1))}</b>`).join('')}</p><p class="small">${v + 4} 塊以後。要壓到 0.01 以下。</p>`,
  putback: c => FIG.night(c === 'ok'), survive: (c, v) => bars([['碗', [1350, 900, 500, 0][v] / 1350, `${num([1350, 900, 500, 0][v])} 個`], ['還在', 497 / 1350, '497 個', 1]]),
  sheet4: (c, v) => v[2] ? `<p class="small">隔天，推到 1，等 100 μs，1,000 次還剩</p>${duo('135 次', v[2] === 1 ? '358 次' : '366 次', '昨天', '今天')}` : '<p class="fb">維修單被退回來了。</p>',
  limit: (c, v) => [.9, 1.1].map((p, i) => { const on = p <= v + 1e-9, f = d => QSIM.logical(p, d).toPrecision(2); return `<p class="small">第${'一二'[i]}晚，每顆錯 ${p}%。貓${on ? '加了人' : '自己守'}。</p>${duo(f(on ? 7 : 3) + '%', f(on ? 3 : 7) + '%', '這樣守，出錯', on ? '不加人的話' : '加人的話')}`; }).join(''),
  sharp: () => duo('4.90 GHz', '5.20 GHz', '剛剛', '叫尖、開最大') + `<p class="state">1，<b>${QSIM.shots(QSIM.flip(QSIM.freq(9.75), 5.2, 10), 'c3|sharp')}</b> 次</p>`,
  turn2: () => duo('1,000 次', QSIM.shots(.25, 'c6|turn2') + ' 次', '做一次', '做兩次'), peek: (c, v) => duo(num(v) + ' 次', QSIM.shots(.25, 'c6|peek') + ' 次'),
};
/* 問一題：先猜、拿去用、貓回話。不通可以改一次，第二次還不通，貓示範，然後往下。只有第一次記進護照，通了才把學生的話寫上工具卡 */
async function quiz(g, once) { const n = g.tries || 2;
  for (let i = 1; ; i++) { stage(null); const { cls, v, t } = await once(i > 1 && g.hint ? `<p class="fb">${g.hint}</p>` : ''), ok = cls === 'ok'; V.k = v?.k; if (ok) said1(g.item, '你說的：' + t);
    const html = g.use ? USE[g.use](cls, v, g) : '', re = g.re ? g.re[cls] || g.re.other || [] : []; await play([...re, ...(!ok && i >= n ? g.demo || [] : [])], html); if (ok || i >= n) return cls; } }
/* 劇本裡會收進案件簿的每一件。從舊進度接著玩的人，抓包前把缺的補上 */
const KEPT = {}; (function walk(x) { if (Array.isArray(x)) x.forEach(walk); else if (x && typeof x === 'object') { if (x.note?.keep) KEPT[x.note.keep] = `紙條：「${x.note.t.join('')}」`; if (x.keep?.id) KEPT[x.keep.id] = x.keep.t; Object.values(x).forEach(walk); } })(CASES.ch);
const bookIds = p => (S.book || []).filter(x => x.id.startsWith(p));
const triedBars = g => g.tried ? squareRow([40, 30, 20]) : g.floor ? `<div class="sqs"><div>${squares(g.floor[0] * 10, g.floor[1])}<b>${g.floor[0] * 10} mK</b><small>深色是原本就占的</small></div></div>` : '';
/* 拼一句：每個空格選一個。cls 的樣式從上往下比，* 是都可以 */
const spell = (g, tip) => wait(done => { const t0 = Date.now(), ks = Object.keys(g.slots), v = {}, sent = (f = k => `<b class="gap">${v[k] === undefined ? '＿＿＿' : g.slots[k][v[k]]}</b>`) => g.line.replace(/\[(\w)\]/g, (_, k) => f(k));
  const p = panel(`${tip}${g.fig ? FIG[g.fig]() : ''}${g.q ? `<p>${g.q}</p>` : ''}<p class="q" id="sent" aria-live="polite">${sent()}</p>${ks.map((k, i) => `<div class="${ks.length > 1 ? 'chips' : 'reply'}" role="group" aria-label="第 ${i + 1} 格">${g.slots[k].map((t, j) => `<button type="button" class="opt" data-slot="${k}" data-j="${j}" aria-pressed="false">${t}</button>`).join('')}</div>`).join('')}${g.calc ? CALC : ''}<button type="button" class="btn" id="ok" disabled>${g.lock || '拿去用'}</button>`, 'focus'); wireCalc();
  $$('[data-slot]', p).forEach(b => b.onclick = () => { v[b.dataset.slot] = +b.dataset.j; $$(`[data-slot="${b.dataset.slot}"]`, p).forEach(x => { x.classList.toggle('sel', x === b); x.setAttribute('aria-pressed', x === b); }); $('#sent').innerHTML = sent(); $('#ok').disabled = ks.some(k => v[k] === undefined); });
  $('#ok').onclick = () => { const a = ks.map(k => v[k]), hit = Object.entries(g.cls).find(([w]) => w.split(',').every((x, i) => x === '*' || +x === a[i])), cls = hit ? hit[1] : 'other', t = sent(k => g.slots[k][v[k]]), n = ks.reduce((m, k) => m * g.slots[k].length, 1); record({ ...g, g: Object.values(g.cls).filter(c => c === 'ok').length / n }, cls === 'ok', t, cls, (Date.now() - t0) / 1000); done({ cls, v: a, t }); }; });
/* 貼封條：貼掉不准貓碰的，貓照著值一夜 */
const SEAL = [['r0', '讀第 1 顆'], ['r1', '讀第 2 顆'], ['r2', '讀第 3 顆'], ['c0', '比 1 和 2'], ['c1', '比 2 和 3']];
const seals = g => wait(done => { const t0 = Date.now(), on = new Set(); const p = panel(`<p class="q">哪些不准貓碰？點了就貼封條。</p><div class="reply">${SEAL.map(([k, t]) => `<button type="button" class="opt sealb" data-seal="${k}" aria-pressed="false">${t}</button>`).join('')}</div><p class="small">${g.small}</p><button type="button" class="btn" id="ok">${g.lock}</button>`, 'focus');
  $$('[data-seal]', p).forEach(b => b.onclick = () => { const k = b.dataset.seal; on.has(k) ? on.delete(k) : on.add(k); b.classList.toggle('sel', on.has(k)); b.setAttribute('aria-pressed', on.has(k)); });
  $('#ok').onclick = () => { const [cls, k] = QSIM.night([...on]), t = [...on].sort().join(' ') || '沒貼'; record({ ...g, g: 1 / 32 }, cls === 'ok', t, cls, (Date.now() - t0) / 1000); done({ cls, v: { k: k + 1 }, t: '讀的三顆都貼起來，比的留著。' }); }; });

/* ── 每種步驟 ── */
const STEP = {
  art: a => { view = paint(a); stage(view); }, card: (id, x) => { if (view) stage(view); return card(id, x); }, keep: k => book(k.id, k.t),
  re: (k, x) => { const m = S.mem[k]; if (m?.day && !m.seen) { m.seen = 1; save(); } return play(x[mem(k)?.cls] || x.other || []); },
  note: async n => { n = { ...n, t: n.t.map(fill) }; if (n.over) view = paint(n.over); if (n.over || view && !$('.scene')) stage(view); if (n.keep) { book(n.keep, KEPT[n.keep]); $('#b-card').classList.add('new'); }
    if (n.still) return wait(done => { panel(`<div class="still">${noteHTML(n)}</div>`); setTimeout(done, n.still * 1000); }); return wait(done => { panel(`<button type="button" class="slip" id="next">${noteHTML(n)}<span class="go">繼續 ▸</span></button>`); $('#next').onclick = () => done(); }); },
  show: s => { if (view && !$('.scene')) stage(view); return press(`<div class="card">${s.name ? `<h2>${s.name}</h2>` : ''}${s.fig ? FIG[s.fig]() : ''}${s.big ? `<p class="huge">${s.big}</p>` : ''}${(s.lines || []).map(l => `<p>${fill(l)}</p>`).join('')}${s.small ? `<p class="small">${s.small}</p>` : ''}</div>`, s.label); },
  /* 學生選一句回。有 key 就記得，有 item 就算一次先猜 */
  me: async m => { const os = m.opts || m, t0 = Date.now(); if (view && !$('.scene')) stage(view); const i = await wait(done => { const p = panel(`<div class="talk" role="group" aria-label="你要怎麼回">${os.map((o, i) => `<button type="button" class="opt" data-i="${i}">${o.t}</button>`).join('')}</div>${m.small ? `<p class="small">${m.small}</p>` : ''}`); $$('[data-i]', p).forEach(b => b.onclick = () => done(+b.dataset.i)); }), o = os[i];
    if (m.key && !redo) { S.mem[m.key] = { v: o.t, cls: o.c || 'other' }; save(); } log({ ev: 'me', key: m.key || m.item, i }); if (m.item) record({ ...m, g: 1 / os.length }, i === m.ans, o.t, i === m.ans ? 'ok' : 'other', (Date.now() - t0) / 1000); await play(o.do || []); },
  /* 挑著來：做過會變淡，隨時可以再做。until 是要先做到什麼，min 是至少幾件；must 沒看過的，走之前自己帶到 */
  menu: async m => { const n = m.items.map(() => 0), run = async i => { const x = m.items[i]; if (x.count && !redo) { S.mem[x.count] = { v: (S.mem[x.count]?.v || 0) + 1 }; save(); } await play(x.seq ? x.seq[Math.min(n[i], x.seq.length - 1)] : x.do); n[i]++; };
    for (;;) { if (view) stage(view); const ok = m.until ? !!S.mem[m.until] || redo && !!G[m.until] : n.filter(Boolean).length >= (m.min || 0);
      const i = await wait(done => { const p = panel(`${m.q ? `<p class="lead">${m.q}</p>` : ''}<div class="menu">${m.items.map((x, i) => x.after === undefined || n[x.after] ? `<button type="button" class="opt ${n[i] ? 'did' : ''}" data-m="${i}">${x.t}</button>` : '').join('')}</div>${ok ? `<button type="button" class="btn" id="leave">${m.done}</button>` : `<p class="small">${m.wait || `還可以再看 ${(m.min || 0) - n.filter(Boolean).length} 件。`}</p>`}`); $$('[data-m]', p).forEach(b => b.onclick = () => done(+b.dataset.m)); if (ok) $('#leave').onclick = () => done(-1); });
      if (i >= 0) { await run(i); continue; } for (const [j, x] of m.items.entries()) if (x.must && !n[j]) await run(j); return; } },
  pick: g => quiz(g, async tip => { const v = await pick({ ...g, q: fill(g.q), fig: tip + triedBars(g) }); return { cls: g.cls ? g.cls[v] : v === g.ans ? 'ok' : 'other', v, t: g.opts[v] }; }),
  slide: g => quiz(g, async tip => { const r = await slide({ ...g, fig: tip + triedBars(g) }); return { ...r, t: `${g.dp ? r.v.toFixed(g.dp) : r.v}${g.unit || ''}` }; }),
  phrase: g => quiz(g, tip => spell(g, tip)), seal: g => quiz(g, () => seals(g)),
  /* 抓包：從案件簿挑一張，拿去對貓說的話。兩次沒中，對的那張自己滑出來 */
  catch: async c => { c.hit.forEach(id => { if (KEPT[id] && !bookIds(id).length) book(id, KEPT[id]); }); const pre = c.hit[0].match(/^c\d\./)?.[0], pool = c.only ? S.book.filter(x => RegExp(c.only).test(x.id)) : pre ? bookIds(pre) : (S.book || []).filter(x => !x.kind).concat((S.book || []).filter(x => x.kind).slice(-2)), hit = id => c.hit.includes(id); let miss = 0;
    for (;;) { stage(null); const slip = miss > 1, id = await wait(done => { let v = slip ? c.add : null; const p = panel(`<div id="catch" class="claim"><b>貓說</b>${c.claim}</div>${slip ? '<p class="fb">有一張，自己從簿子裡滑出來。</p>' : '<p class="lead">哪一張，跟這句話對不起來？</p>'}<div class="reply">${pool.map((x, i) => `<button type="button" class="opt ${x.id === v ? 'sel' : ''}" data-i="${i}" aria-pressed="${x.id === v}">${esc(x.t)}</button>`).join('')}</div><button type="button" class="btn" id="ok" ${v ? '' : 'disabled'}>這張對不起來</button>`, 'focus');
        $$('[data-i]', p).forEach(b => b.onclick = () => { if (slip) return; v = pool[+b.dataset.i].id; $$('[data-i]', p).forEach(x => { x.classList.toggle('sel', x === b); x.setAttribute('aria-pressed', x === b); }); $('#ok').disabled = false; }); $('#ok').onclick = () => done(v); });
      log({ ev: 'catch', id: c.id, pick: id, ok: hit(id) }); if (hit(id)) { if (!redo) { S.mem[c.id] = { v: id, cls: id }; save(); } return play(c.re[id] || c.re.ok); } miss++; await play(c.re[Object.keys(c.re).find(k => id.startsWith(k))] || c.re.other); } },
  bench: b => bench(b.use, { ...b, goal: b.goal === 'ran' ? 'ran' : b.goal }),
  /* 一章中間存一次：不打斷，只說一聲。下次從下一幕接 */
  rest: async () => { if (!redo) toast('存好了，隨時可以關，下次從這裡接。'); },
  /* 跟貓打賭：樓梯口的最後。貓一定押別的；押了什麼會記得，結果在下一道門後面 */
  bet: async b => { const i = await choose(`<p class="lead">${b.q}</p>`, b.opts.map(o => o.t)); S.mem[b.key] = { v: b.opts[i].t, cls: b.opts[i].c, day: P.today() }; save(); log({ ev: 'bet', key: b.key, i }); await play(b.opts[i].do); },
  write: async w => { if (await wait(done => { stage(null); panel(`<label class="q" for="wr">${w.q}</label><input class="ans" id="wr" maxlength="60" autocomplete="off" value="${esc(S.note || '')}"><p class="small">${w.small}</p><button type="button" class="btn" id="next">${w.go}</button><button type="button" class="btn sec" id="no">${w.skip}</button>`, 'focus'); $('#next').onclick = () => { S.note = V.note = $('#wr').value.trim(); save(); done(V.note); }; $('#no').onclick = () => done(''); })) await play(w.do); },
};
/* 演一串步驟。同一個人連著講的，最多三句一個畫面；pre 是放在第一個畫面上面的圖或數字 */
async function play(xs, pre = '') {
  for (let i = 0; i < xs.length; i++) { const x = xs[i];
    if (!Array.isArray(x)) { if (pre) { await next(pre); pre = ''; } const k = Object.keys(STEP).find(k => k in x); await STEP[k](x[k], x); continue; }
    const g = [x], who = w => w[0].split(':')[0]; while (g.length < 3 && Array.isArray(xs[i + 1]) && who(xs[i + 1]) === who(x)) g.push(xs[++i]); await say(g[g.length - 1][0], g.map(l => fill(l[1])), pre); pre = ''; }
  if (pre) await next(pre); }
const doScene = async sc => { view = paint(sc.art); stage(view); await play(sc.steps); };

/* ── 節點 ── */
const N = {};
const go = async (n, at) => { run++; redo = false; view = null; V = {}; MISS = {}; S.node = n; const d = P.today(); if (!S.days.includes(d)) { S.days.push(d); } log({ ev: 'enter' }); if (dlg.open) dlg.close(); scrollTo(0, 0); const [k, ...a] = n.split(':'); $('#bar').hidden = k === 'title'; $('#b-card').hidden = /^(proof|chal|back)$/.test(k); $('#b-home').hidden = !/^(ch|redo|proof|chal)$/.test(k); $('#where').textContent = '打開盒子之前'; await N[k](...a, at); };
const opened = i => !i || !!S.fin[CASES.ch[i - 1].id], doorAfter = id => { const i = CASES.ch.findIndex(c => c.id === id); return i === CASES.ch.length - 1 ? !!S.fin[id] : opened(i + 1); };
const due = () => SETS.filter(s => ['ready', 'half', 'week'].includes(NOUS_PROOF.view(P.led, s, P.now()).st));
/* 押了、下一章還沒開的那一注：{ b 押什麼, m 選了哪個, nx 下一章 } */
const waiting = () => { const j = CASES.ch.findIndex(c => !S.fin[c.id]), i = j < 0 ? CASES.ch.length : j, nx = CASES.ch[i], b = i > 0 && !(nx && S.ch[nx.id]) && betOf(CASES.ch[i - 1]), m = b && S.mem[b.key]; return m && !m.seen ? { b, m, nx } : null; };   // 最後一章沒有下一章，看過結果就記 seen
const back = () => due().length || waiting()?.m.day < P.today();   // 隔天了：有證明可以拿，或押的有結果了
const begun = () => !!Object.keys(S.ch).length || !!S.fin.c0, viewOf = id => NOUS_PROOF.view(P.led, setOf(id), P.now()), when = v => NOUS_PROOF.when(v, P.now());
const keep = () => NOUS_KEEP.out(P, openDlg, toast), restore = () => NOUS_KEEP.back(P, openDlg, () => { S = JSON.parse(localStorage.getItem(KEY)) || S; go(back() ? 'back' : begun() ? 'home' : 'title'); toast('接回來了'); });
N.title = async () => { stage(ART.closed()); const i = await choose('<h1>打開盒子之前</h1><p>你第一次值夜班。桌上有個箱子，寫著「別開」。</p><p class="small">NOUS Fab 科學系列　量子館　內測原型</p>', [begun() ? '接著走' : '開始', '接回進度', '回到入口']); if (i === 2) return location.href = '../index.html'; if (i === 1) { go('title'); return restore(); } go(back() ? 'back' : begun() ? 'home' : 'ch:c0'); };
/* 隔天回來的第一個畫面：貓說一句，下面就是證明鈕。考過的內容一個字都不先提 */
N.back = async () => { const d = due(), w = waiting(); if (!back()) return go('home'); stage(fridge(0)); const nx = CASES.ch.find(c => !S.fin[c.id]), st = d.length && viewOf(d[0].case).st;
  const hi = w ? ['你回來了。', `你押「${w.m.v}」，貓押「${wager(w.b, w.m).cat}」。`] : [`你回來了。${nx ? nx.part ? '桌上有一張新的委託單。' : `${nx.year ? nx.year + ' ' : ''}那扇門還開著。` : OT.length ? '今天沒有新的委託單。' : '七扇門都還開著。'}`], opts = [...(d.length ? [st === 'half' ? '把剩下那題做完' : st === 'week' ? '先換金色，兩題' : '先拿證明，兩題'] : []), '往下走'];
  const i = await choose(`${boxHTML('貓', hi)}${w ? boxHTML('*', w.b.out + (w.b.late ? '' : '<br>' + { you: '碗歸貓洗。', cat: '碗歸你洗。', none: '兩個都沒中，一起洗碗。' }[wager(w.b, w.m).win])) : ''}${d.length ? `<p>〈${d[0].name}〉${ST[st]}。</p><p class="small">沒有提示。${d.length > 1 ? `後面還有 ${d.length - 1} 張。` : ''}</p>` : ''}`, opts); if (w && !w.nx) { w.m.seen = 1; save(); } go(d.length && !i ? 'proof:' + d[0].case : w?.nx ? 'ch:' + w.nx.id : 'home'); };
const ST = { locked: '', wait: '可以拿證明', ready: '可以拿證明', half: '還有一題', repair: '補一次，再考一次', empty: '題目都考過了', held: '證明拿到了', week: '可以換金色', gold: '金色' };
const stOf = v => v.st === 'wait' ? `${when(v)}起，可以拿證明` : v.st === 'held' && v.empty ? '證明拿到了，隔週題準備中' : ST[v.st];
const NONEW = '每一組題目都考過了。新題做好，會出現在樓層裡。';
N.home = async () => { stage(fridge(Math.min(4, CASES.ch.filter(c => S.fin[c.id]).length), { full: 1 })); const cur = CASES.ch.findIndex(c => !S.fin[c.id]);
  const to = await wait(done => { const p = panel(`<h2>往下走</h2><div class="floors">${CASES.ch.map((c, i) => { if (c.part && !(CASES.ch.slice(0, i).every(x => x.part || S.fin[x.id]) && opened(i - 1))) return ''; const v = viewOf(c.id); return `${c === OT[0] ? '<h3 class="ot">加班：貓的公司</h3>' : ''}<button type="button" class="floor ${i === cur ? 'now' : ''}" data-g="ch:${c.id}" ${opened(i) ? '' : 'disabled'}><span class="yr">${c.year || c.tag}</span><span><b>${opened(i) ? c.name : c.part ? '下一張單還沒來' : '門還關著'}</b><small>${opened(i) ? S.fin[c.id] ? '走完了' : S.ch[c.id] ? '接著走' : c.odd : ''}</small></span><small>${stOf(v)}</small></button>`; }).join('')}</div>${due().map(s => `<button type="button" class="btn" data-g="proof:${s.case}">〈${s.name}〉${ST[viewOf(s.case).st]}</button>`).join('')}${SETS.filter(s => viewOf(s.case).st === 'repair').map(s => `<button type="button" class="btn sec" data-g="redo:${s.case}">〈${s.name}〉回去再做一次</button>`).join('')}${SETS.filter(s => viewOf(s.case).st === 'empty').map(s => `<button type="button" class="btn sec" data-g="drill:${s.case}">〈${s.name}〉練考過的題，不計分</button>`).join('')}<button type="button" class="btn sec" id="keep">存一份</button><a class="btn sec" href="../index.html#passport">打開護照</a><a class="btn sec" href="../index.html">回到入口</a>`); $('#keep').onclick = keep; $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); }); go(to); };
N.ch = async id => { const c = CH[id]; $('#where').textContent = c.year ? `${c.year}　${c.name}` : c.name;
  if (S.fin[id] && !S.ch[id]) { const v = viewOf(id), can = ['ready', 'half', 'week'].includes(v.st);   // 重看會碰到工具卡，證明的時間從今天重新數：先說清楚
    if (can || ['wait', 'held'].includes(v.st) && !v.empty) { stage(null); const i = await choose(`<h2>要再看一次〈${c.name}〉嗎？</h2><p>${can ? `現在就${ST[v.st]}。` : ''}重看以後，${['week', 'held'].includes(v.st) ? '換金色要重新數 7 天。' : '證明要等到明天。'}</p>`, [...(can ? ['先去考，兩題'] : []), '再看一次', '回樓層']); if (can && !i) return go('proof:' + id); if (i === (can ? 2 : 1)) return go('home'); }
    S.ch[id] = 0; }
  if (!S.ch[id] && c.year) { view = paint(['timewin', String(c.year)]); stage(view); await play(c.intro || []); stage(view); await choose(`<h2>${c.name}</h2>`, ['進去']); }
  for (let i = S.ch[id] || 0; i < c.scenes.length; i = S.ch[id]) { if (sit > 2700) { sit = 0; await press('<h2>玩了 45 分鐘了</h2><p>起來走走吧，看看遠的地方。進度都存好了。</p>'); } log({ ev: 'scene', id: c.scenes[i].id, act: S.act }); await doScene(c.scenes[i]); S.ch[id] = i + 1; save(); }
  delete S.ch[id]; S.fin[id] ||= P.today(); save(); go('door:' + id); };
/* 樓梯口：下一道門。今天到這裡，什麼都不會少 */
N.door = async id => { const c = CH[id], i = CASES.ch.indexOf(c), nx = CASES.ch[i + 1]; view = paint(c.door.art); stage(view); await play(c.door.steps); if (!nx || nx.part && !c.part) return go('end'); if (!$('.scene')) stage(view); const v = viewOf(id); for (;;) { const b = betOf(c), m = b && S.mem[b.key], k = await choose(`${m ? `<p class="small">${b.q}</p><p class="door">你押「${m.v}」，貓押「${wager(b, m).cat}」。</p>` : `<p class="door">${c.door.q.join('<br>')}</p>`}${v.st === 'wait' ? `<p class="small">${when(v)}起，〈${c.name}〉有兩題證明。</p>` : ''}`, [m ? '現在就看' : '往下走', m ? '明天再看' : '今天到這裡', '存一份']); if (k === 2) { keep(); continue; } if (!k) return go('ch:' + nx.id); break; } await play(c.door.bye.map(l => typeof l === 'string' ? ['貓', l] : l)); go('home'); };
/* 七扇門走完（或加班篇的委託都結案）：接下來能做的事。加班篇還有單，就多一顆鈕 */
N.end = async () => { const v = viewOf('c6'), d = due(), ch = CASES.chal.filter(c => NOUS_PROOF.chal(P.led, c, P.now(), !c.after || doorAfter(c.after)).st === 'open'); stage(paint(['end']));
  const ot = OT.find(c => !S.fin[c.id]), i = await choose(`<h2>${OT.length && !ot ? '委託都結案了' : '七扇門都走完了'}</h2><p>${d.length ? `〈${d[0].name}〉${ST[viewOf(d[0].case).st]}。` : v.st === 'wait' ? `${when(v)}起，〈${CH.c6.name}〉有兩題證明。` : '證明都收在護照裡。'}</p><p class="small">晶片怎麼做出來的？半導體館從那裡開始。</p>`, [d.length ? '先拿證明，兩題' : '回樓層', ch.length ? `極限挑戰：${ch[0].title}` : '看護照和極限挑戰', '去半導體館', ...(ot ? [S.ch[ot.id] || ot !== OT[0] ? '接著加班' : '加班：貓的公司開張了'] : [])]);
  if (i === 3) return go('ch:' + ot.id);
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
  const skip = n => () => { P.skip(n); go(back() ? 'back' : 'home'); }; $('#d-day').onclick = skip(1); $('#d-week').onclick = skip(8); $('#d-new').onclick = () => { S = fresh(); save(); go('title'); };
  $$('[data-c]', din).forEach(b => b.onclick = () => { const i = CASES.ch.findIndex(c => c.id === b.dataset.c); CASES.ch.slice(0, i).forEach(c => { S.fin[c.id] ||= P.today(); }); delete S.ch[b.dataset.c]; save(); go('ch:' + b.dataset.c); }); };
/* 網址帶 #chal-題號 或 #proof-章號，從護照直接進來 */
const h0 = location.hash.match(/^#(chal|proof)-([\w-]+)$/); if (h0) history.replaceState(null, '', location.pathname);
go(h0 ? `${h0[1]}:${h0[2]}` : !begun() ? 'title' : back() ? 'back' : /^ch:/.test(S.node) ? S.node : 'home');
