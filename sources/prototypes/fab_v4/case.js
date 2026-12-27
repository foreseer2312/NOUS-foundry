/* 故事流程：照 story.js 一幕一幕演。每一幕是一個節點，重新整理會回到這一幕的開頭。
   每走完一章就下班，下一章要過一夜才開（now() 比 due.day 大）。 */
const N = {};
const go = async n => { run++; S.node = n; S.day = now(); if (n !== 'film' && !S.days.includes(now())) { S.days.push(now()); log({ ev: 'visit', n: S.days.length, gap: Math.round((new Date(now()) - new Date(S.days[0])) / 864e5) }); }
  log({ ev: 'enter' }); Snd.node(n); $('#bar').hidden = n === 'film'; $('.film')?.remove(); $('#where').textContent = N[n].w; if (dlg.open) dlg.close(); scrollTo(0, 0); await N[n].f(); };
const chapOf = id => Object.keys(CHAP).find(k => CHAP[k].s.includes(id)), isMore = id => MORE[id] && !(id === '2-2' && S.sc['2-1']);
const dueOut = () => S.due && S.due.day < now(), dueAt = () => CHAP[S.due.ch].s[0];
const betSay = x => x.o[x.by[1][S.bet[x.by[0]]]] || [];   // 對照先前的猜測說話
const chose = id => S.bet[id] === undefined ? '' : ITEMS[id].opts[S.bet[id]];

/* ── 題目 ── */
/* 選擇題：賭注只記下來；兩個選項的揭曉；三個以上的練習，選錯先聽一句提示再選 */
const pick = (id, o) => wait(done => { const it = ITEMS[id], t0 = Date.now(), bet = it.use === 'bet', again = it.use === 'practice' && it.opts.length > 2, low = $('.scene'); if (it.fig) stage(''); else low?.classList.add('low'); let first = null, tries = 0, api;
  const opts = `<div class="reply">${it.opts.map((x, i) => `<button type="button" class="opt" data-i="${i}">${x}</button>`).join('')}</div>`, lab = it.lab ? '<div id="lab"></div>' : '';
  const p = panel(`<span class="kind">${bet ? '今晚的賭注' : again ? '想一想' : '先猜'}</span>${it.fig ? V[it.fig]() : ''}<p class="q">${it.q}</p>${it.lab === 'piles' ? lab + opts : opts + lab}<div id="fb" aria-live="polite"></div>${bet ? '<p class="small">不計分。猜錯也沒關係，明天看結果。</p>' : ''}`, !!it.fig), B = $$('[data-i]', p);
  const end = res => { if (!bet && res === it.ans && first) Snd.play('ok'); const fb = bet ? '<b>記下來了。</b>明天看結果。' : res === it.ans && first ? `<b>${again ? '就是這個。' : '猜對了。'}</b>${it.why}` : it.why; $('#fb').innerHTML = `<div class="fb ok">${fb}</div><button type="button" class="btn" id="next">繼續</button>`; $('#next').onclick = () => done(first); bring($('#next')); };
  if (it.lab === 'piles') api = LABS.piles($('#lab'), () => end(S.tmp));
  B.forEach(b => b.onclick = () => { const i = +b.dataset.i, ok = i === it.ans; tries++; if (first === null) { first = ok; recIt(id, ok, (Date.now() - t0) / 1000); } log({ ev: 'answer', id, lp: it.lp, quad: it.quad, use: it.use, try: tries, ok, ans: it.opts[i], mis: it.mis?.[i] || null, hints: 0, sec: Math.round((Date.now() - t0) / 1000) });
    if (again && !ok) { Snd.play('hint'); b.classList.add('no'); b.disabled = true; $('#fb').innerHTML = (it.against?.[i] ? `<div class="fb hint">${it.against[i]}</div>` : '') + (o.no || []).map(l => boxed(...line(l))).join('') + '<p class="read">再選一次。</p>'; $('#fb').scrollIntoView({ block: 'nearest', behavior: 'smooth' }); return; }
    B.forEach(x => { x.disabled = true; }); b.classList.add('sel'); if (bet) { S.bet[id] = i; save(); return end(i); } if (!it.lab) { B[it.ans].classList.add('ok'); return end(i); }
    B.forEach(x => { if (x !== b) x.hidden = true; }); S.tmp = i; if (api) api.unlock(); else LABS[it.lab]($('#lab'), () => { log({ ev: 'lab', name: it.lab }); end(i); }); $('#lab').scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }); });

/* 結案單：選結論、放證據卡 */
const evCard = (n, tag = 'div', x = '') => `<${tag} class="evc" ${x}>${THUMB[n]}<span>${EV[n]}</span></${tag}>`;
const closing = id => wait(done => { const it = ITEMS[id], t0 = Date.now(); let c = null, sel = [], tries = 0, first = null; stage('');
  const has = it.ev.filter(n => S.card.includes(n)), ids = it.good.every(n => has.includes(n)) || has.filter(n => it.good.includes(n)).length >= it.need ? has : it.ev;
  const p = panel(`<div class="form"><p class="ft0">結案單</p><p class="q">${it.q}</p><div class="reply">${it.opts.map((x, i) => `<button type="button" class="opt" data-i="${i}" aria-pressed="false">${x}</button>`).join('')}</div><p class="ctx">${it.need > 1 ? '放兩張證據卡' : it.good.length > 1 ? '放一張證據卡，對的不只一張' : '放一張證據卡'}</p><div class="evs">${ids.map(n => evCard(n, 'button', `type="button" data-e="${n}" aria-pressed="false"`)).join('')}</div><button type="button" class="btn" id="ok" disabled>交出去</button><div id="fb" aria-live="polite"></div></div>`, 1);
  const draw = () => { $$('[data-i]', p).forEach(b => { b.classList.toggle('sel', +b.dataset.i === c); b.setAttribute('aria-pressed', +b.dataset.i === c); }); $$('[data-e]', p).forEach(b => { const on = sel.includes(+b.dataset.e); b.classList.toggle('sel', on); b.setAttribute('aria-pressed', on); }); const k = it.need - sel.length; $('#ok').disabled = c === null || k > 0; $('#ok').textContent = c === null ? '先選一個答案' : k > 0 ? `再放 ${k} 張證據卡` : '交出去'; };
  draw(); $$('[data-i]', p).forEach(b => b.onclick = () => { c = +b.dataset.i; draw(); }); $$('[data-e]', p).forEach(b => b.onclick = () => { const n = +b.dataset.e; sel = sel.includes(n) ? sel.filter(x => x !== n) : [...sel, n].slice(-it.need); draw(); });
  $('#ok').onclick = () => { const a = c === it.ans, e = sel.every(n => it.good.includes(n)), ok = a && e; tries++; if (first === null) { first = ok; recIt(id, ok, (Date.now() - t0) / 1000); } Snd.play(ok ? 'ok' : 'hint'); log({ ev: 'answer', id, lp: it.lp, quad: it.quad, use: it.use, try: tries, ok, ans: `${it.opts[c]}／${sel.join('、')}`, mis: ok ? null : a ? '證據' : '結論', hints: 0, sec: Math.round((Date.now() - t0) / 1000) });
    if (!ok) { $('#fb').innerHTML = boxed(...line(a ? it.badEv : it.bad[c])); $('#fb').scrollIntoView({ block: 'nearest', behavior: 'smooth' }); return; }
    $$('.opt,.evc', p).forEach(b => { b.disabled = true; }); $('#ok').hidden = true; $('#fb').innerHTML = `<div class="fb ok"><b>站得住。</b>${it.why}</div><button type="button" class="btn" id="next">繼續</button>`; $('#next').onclick = () => done(first); $('#next').scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }; });

const solve = { tune, forge, example: () => example('我來算一台'), close: closing, dnum: ask, num: ask };
const play = async (id, o = {}) => { const it = ITEMS[id]; if (it.type === 'pick') return pick(id, o); const r = await solve[it.type](id); return r === undefined ? true : r; };

/* ── 三個案子的證明 ── 題目在 proof.data.js（Foundry 從 halls/semi/cases/ 匯出），狀態全部由護照重算 */
/* 選「現在就看」的那天，證明怎麼辦：nextday 當天不考、隔天照樣考；none 選了就不發（舊規則） */
const RUSH_PROOF = 'nextday', RUSH_SAY = RUSH_PROOF === 'nextday' ? '現在看也行，證明一樣明天考。' : '等過一晚再解開的，才有證明。';
/* 哪一幕教了哪個學習點：照 halls/semi/graph/cases.yaml 的 taught，build/check.js 會比對 */
const TAUGHT = { '2-1': ['1001', '1002'], '2-2': ['1001'], '2-3': ['1001'], '3-1': ['1002'], '3-2': ['1002'], '3-3': ['1002'], '5-1': ['1101', '1102'], '5-2': ['1102'], '7-1': ['1201'], '8-1': ['1201', '1202'], '8-2': ['1202'], '8-3': ['1202'], '9-2': ['1201'], '9-3': ['1202'] };
const LPN = c => 'LP-SEMI-' + c, teach = (c, x) => rec(LPN(c), 'teach', x);
/* 沒過的那個點，回去做一題 */
const REDO = { 1001: 'c_case2', 1002: 'c_case3', 1101: 'b_pile', 1102: 'b_forge', 1201: 'c_cold', 1202: 'c_case5' };
const PSC = { 1: '4-2', 2: '6-2', 3: '10-2' }, CCH = { 1: ['D1', 'D2', 'D3'], 2: ['D4', 'S1'], 3: ['S2', 'T1', 'T2', 'T3'] }, CS = [1, 2, 3];
const cset = n => FAB_PROOF.sets[n - 1], heldS = set => NOUS_PROOF.held(P.led, set), stOf = set => NOUS_PROOF.view(P.led, set, P.now()), lastTry = set => NOUS_PROOF.tries(P.led, set).pop();
const oldRec = set => P.led.find(e => e.kind === 'old' && e.lp === set.slots[0].lp), cheld = n => heldS(cset(n)), hasCert = n => cheld(n) || oldRec(cset(n));
const rushed = n => CCH[n].some(k => RUSH_PROOF === 'none' ? S.rush?.[k] : S.rush?.[k] === now()), OPEN_ST = ['ready', 'half', 'week'];
const canCase = n => !rushed(n) && OPEN_ST.includes(stOf(cset(n)).st);
/* 考一輪（案子和工作站共用）：兩題都送出才看結果，每題送出就記進護照，重新整理接著下一題 */
const prove = async set => { const v = stOf(set), n = set.slots.length; for (let i = v.step; i < n; i++) { const it = set.vers[v.ver].items[i]; await quiz(`${set.id}.${i}.${v.ver}`, it, { use: 'proof', fix: set.kind === 'case', no: i + 1, last: i === n - 1, tag: { lp: set.slots[i].lp, quad: 'Q4', use: 'proof' }, onFirst: (ok, sec, said) => { NOUS_PROOF.answer(P, set, { ok, sec, said, est: RU.est('proof', it).out }); } }); }
  const ok = lastTry(set).ok; log({ ev: 'proof', id: set.id, ver: v.ver, n: v.n, ok }); return ok; };
/* 沒過：哪一題、為什麼，再回去做一題那個點的練習。不擋故事 */
const failed = async set => { const t = lastTry(set), w = t.es.filter(e => !e.ok).length; stage('');
  const r = await wait(done => { const p = panel(`<h2>${w > 1 ? '兩題都還沒站穩' : '有一題還沒站穩'}</h2>${t.es.map((e, i) => `<div class="fb ${e.ok ? 'ok' : 'hint'}"><b>第 ${i + 1} 題${e.ok ? '，對了' : ''}</b><span class="pl">${set.vers[t.ver].items[i].why}</span></div>`).join('')}<p>${heldS(set) ? '證明還是你的，什麼都不會少。' : '沒過也不會少任何東西。'}</p><button type="button" class="btn" data-i="1">回去再做一次<small>一小題，不計分。</small></button><button type="button" class="btn sec" data-i="0">先往下走</button>`, 1); $$('[data-i]', p).forEach(b => b.onclick = () => done(+b.dataset.i)); });
  log({ ev: 'redo_pick', id: set.id, pick: r }); if (!r) return;
  for (const c of new Set(stOf(set).wrong.map(i => set.slots[i].lp.slice(-4)))) await (REDO[c] ? play(REDO[c]) : drill(c));
  NOUS_PROOF.repaired(P, set); stage(''); await press(`<h2>補好了</h2>${stOf(set).empty ? NONEW : `<p>${heldS(set) ? '隔一週可以再考' : '明天可以再考'}，會換兩題新的。</p>`}`, '知道了', 1); };
const NONEW = '<p>新題準備中。<br>題目好了，會出現在這裡。</p>', SELF = '<p>隔一天、換情境、沒提示，兩題都對。</p><p class="small">自主練習紀錄，未經監考。</p>', goldSay = h => `隔了 ${h.gold} 天，還做得出來。`;
/* 解過的原題：收著，點開才看得到。看過就算碰到，金色的天數重新數 */
const ansOf = it => it.type === 'mark' ? it.ans.map(i => it.lines[i]).join('、') : it.type === 'num' || it.type === 'dnum' ? `${it.calc ? '約 ' + +it.calc(it.data || {}).toPrecision(3) : it.value} ${it.unit || ''}${it.judge ? '，' + it.opts[it.judge(it.data || {})] : ''}` : it.opts[it.ans] + (it.reasons ? `。因為：${it.reasons[it.rans]}` : '');
const orig = set => { const h = heldS(set); return !h ? '' : `<details class="aid" data-o="${set.id}"><summary>解過的原題</summary><p class="small">打開看過，金色要從今天重新數 7 天。</p><button type="button" class="btn sec">打開看</button></details>`; };
const wireOrig = (r, set) => { const d = $(`[data-o="${set.id}"]`, r); if (d) $('button', d).onclick = () => { NOUS_PROOF.peek(P, set); log({ ev: 'peek', id: set.id }); const h = heldS(set); d.innerHTML = `<summary>解過的原題</summary>${set.vers[h.ver].items.map((it, i) => `<div class="pq">${it.ctx ? `<p class="ctx">${it.ctx}</p>` : ''}<p class="q">${it.q}</p>${it.opts ? `<ul>${it.opts.map(x => `<li>${x}</li>`).join('')}</ul>` : ''}<p>你選的：${h.items[i].said}</p><details class="real"><summary>看答案</summary><p><b>${ansOf(it)}</b></p><p class="pl">${it.why}</p></details></div>`).join('')}`; }; };

/* ── 演一幕 ── */
const line = l => { if (l.startsWith('* ')) return ['*', l.slice(2)]; const i = l.indexOf(' '); return [l.slice(0, i), l.slice(i + 1)]; };
/* 同一個人、同一個表情連續兩句，放在同一格 */
const lines = async ls => { for (let i = 0; i < ls.length; i++) { const [w, t] = line(ls[i]), n = ls[i + 1] && line(ls[i + 1]); if (n && n[0] === w && w !== '*' && (t + n[1]).length < 34) { i++; await say(w, `${t}<br>${n[1]}`); } else await say(w, t); } };
const take = n => { if (!S.card.includes(n)) { S.card.push(n); S.card.sort((a, b) => a - b); save(); $('#b-log').classList.add('new'); } Snd.play('card'); };
const scene = async (id, once) => { const s = SCENES[id], ch = chapOf(id), pn = +Object.keys(PSC).find(k => PSC[k] === id), next = () => { const L = CHAP[ch].s; let i = L.indexOf(id) + 1; while (L[i] && MORE[L[i]] && S.sc[L[i]]) i++; return L[i]; };
  if (s.held && !cheld(s.held)) { S.sc[id] = now(); save(); return go(next()); }   // 沒有證明就沒有簽名那一幕，故事照走
  /* 這一幕的證明：go 現在考、out 沒過正要看結果、done 考過了、later 今天不考 */
  const pst = pn && stOf(cset(pn)).st, pm = !pn ? '' : cheld(pn) ? 'done' : canCase(pn) ? 'go' : pst === 'repair' ? 'out' : lastTry(cset(pn))?.full ? 'done' : 'later'; stage(s.img); let last = true, buf = []; const flat = [...s.s, null];
  const flush = async () => { const b = buf; buf = []; if (b.length) { if (!$('.scene')) stage(s.img); await lines(b); } };
  for (const x of flat) { if (x?.snd && ['out', 'done'].includes(pm) || x?.tried && !lastTry(cset(1))) continue; if (typeof x === 'string') { buf.push(x); continue; } await flush(); if (!x) break;
    if (x.snd) Snd.play(x.snd, 1);
    else if (x.do) { if (!$('.scene')) stage(s.img); await OPS[x.do](x.t, x.card); log({ ev: 'op', name: x.do }); }
    else if (x.reel) { await reel(REELS[x.reel], '走近看看'); }
    else if (x.film) { if (ART.has(x.film + '.mp4')) { stage(s.img); await clip(x.film, x.cap); } }
    else if (x.pic) { if (ART.has(x.pic) || !SOON.has(x.pic)) stage(x.pic); }
    else if (x.real) { log({ ev: 'real', scene: id }); if (!$('.scene')) stage(s.img); $('.scene')?.classList.add('low'); await press(`<div class="real"><b>真的工廠</b>${x.real.map(t => `<p>${t}</p>`).join('')}</div>`, '繼續'); }
    else if (x.view) { stage(''); await press(V[x.view](x), '繼續', 1); }
    else if (x.ev) { take(x.ev); stage(''); const say = x.by ? x.say[S[x.by] || 0] : x.say; await press(`${say ? boxed(...line(say)) : ''}<p class="ft0">拿到一張證據卡</p>${evCard(x.ev)}`, x.go || '放進案件本', 1); }
    else if (x.stamp) { S.sol[x.stamp[0]] = x.stamp[1]; save(); log({ ev: 'solved', n: x.stamp[0] }); stage(''); Snd.play('stamp'); await press(`<div class="stamp"><b>解開 ${x.stamp[0]}</b><span>${x.stamp[1]}</span></div>`, '繼續', 1); }
    else if (x.q) { if (x.when && last) continue; const ok = last = await play(x.q, x); if (x.each) await flushWith(x.each); else if (ITEMS[x.q].type !== 'pick' || ITEMS[x.q].use !== 'practice' || ITEMS[x.q].opts.length < 3 || ok) await flushWith(ok ? x.ok : x.no); }
    else if (x.tried) { S.told = 1; await flushWith(betSay(x)); }
    else if (x.by && x.o) { const v = x.by[0] === 'wash' ? (S.wash ? 0 : 1) : ['side', 'ask'].includes(x.by[0]) ? S[x.by[0]] : S.bet[x.by[0]]; if (v !== undefined) await flushWith(x.o[x.by[1][v]]); }
    else if (x.c) { if (!$('.scene')) stage(s.img); const r = await say(x.who || '*', x.c, x.o.map(o => o[0])); if (x.save) { S[x.save] = r; log({ ev: x.save, pick: x.o[r][0] }); save(); } await lines(x.o[r][1]); }
    else if (x.first) { if (pm === 'go') await flushWith(pst === 'half' ? [] : x.first); else if (pm === 'later') await (RUSH_PROOF === 'none' && rushed(pn) ? press('<h2>這次不發證明</h2><p>證明只發給隔天回來解的人。案子一樣解開了。</p>', '繼續', 1) : flushWith(x.no)); }
    else if (x.proof) { if (!['go', 'out'].includes(pm)) continue; const ok = pm === 'go' && await prove(cset(pn)); if (pm === 'go') await flushWith(ok ? x.ok : x.no); if (!ok) await failed(cset(pn)); }
    else if (x.write) await writeOne(x);
    else if (x.dir) { await dirForm(); stage(''); await press(dirHTML(S.dir[S.dir.length - 1]), '收進案件本', 1); }
    else if (x.note) { stage(x.from ? s.img : ART.has('book') ? 'book' : ''); if (x.from) $('.scene')?.classList.add('low'); await press(`<div class="note ${x.from ? 'let' : ''}">${x.note}<em>${x.from || 'R.'}</em></div><p class="small">${x.d}。</p>`, '繼續'); }
    else if (x.cert) { if (cheld(x.cert)) { await flushWith(x.sign); await certify(x.cert); } }
    else if (x.bye) { S.sc[id] = now(); finish(ch); return go('bye:' + ch); } }
  S.sc[id] = now(); save(); (TAUGHT[id] || []).forEach(c => teach(c, { item: id })); if (once) return; if (isMore(id)) return go('home'); if (next()) return go(next()); finish(ch); go('home');
  async function flushWith(ls) { if (ls && ls.length) { if (!$('.scene')) stage(s.img); await lines(ls); } } };
/* 過場影片：沒有聲音，字幕跟著時間走；隨時可以跳過，放不出來也不會卡住 */
const clip = (f, caps) => wait(done => { const el = document.createElement('div'), calm = matchMedia('(prefers-reduced-motion: reduce)').matches; el.className = 'film clip';
  el.innerHTML = `<div class="fr"><div class="shot"><video src="film/${f}.mp4" muted playsinline preload="auto" ${calm ? 'controls' : 'autoplay'}></video></div><div class="cap" aria-live="polite">${caps[0][1]}</div><button type="button" class="fbtn" id="next">跳過</button></div>`; app.append(el);
  const v = $('video', el), b = $('.fbtn', el), cap = $('.cap', el), end = () => { cap.textContent = caps[caps.length - 1][1]; b.textContent = '繼續 ▸'; b.classList.add('on'); };
  v.ontimeupdate = () => { const t = caps.filter(c => c[0] <= v.currentTime).pop()[1]; if (cap.textContent !== t) cap.textContent = t; }; v.onended = end; v.onerror = end; if (!calm) v.play().catch(end);
  b.onclick = () => { log({ ev: 'clip', name: f, at: Math.round(v.currentTime) }); el.remove(); done(); }; });
/* 不等一晚：馬上看結果。測學生會不會選它 */
const rush = () => { const ch = S.due && Object.keys(CHAP).find(k => CHAP[k].next === S.due.ch); S.rush = S.rush || {}; if (ch) S.rush[ch] = now(); log({ ev: 'rush', ch }); if (!S.due) return go('home'); S.due.day = '2000-01-01'; save(); go(dueAt()); };
const finish = ch => { S.fin[ch] = now(); S.due = CHAP[ch].next ? { ch: CHAP[ch].next, day: now() } : null; save(); log({ ev: 'chapter_done', ch, min: +(S.act / 60).toFixed(1) }); };

/* ── 證明 ── */
const BY = { 1: '沈課長 簽', 2: '炎叔 手印', 3: '三人合簽' };
const certHTML = n => { const set = cset(n), h = cheld(n), o = oldRec(set); return `<figure class="cert"><p>解開的證明</p><h2>R-27 親手解開了<br>${set.name}</h2>${h ? `<ol>${set.slots.map(s => `<li>我${s.can}</li>`).join('')}</ol>${h.gold ? `<p><b>${goldSay(h)}</b></p>` : ''}${SELF}` : '<p><b>舊版紀錄</b></p><p>題目換新了。隔天再考一次，就換成新的證明。</p>'}<footer><b>${BY[n]}</b><span class="small">${h ? h.day : o.was}　原型測試用</span></footer></figure>`; };
const cert = n => wait(done => { stage(''); Snd.music('mus_cert'); const p = panel(`${certHTML(n)}${orig(cset(n))}<button type="button" class="btn" id="next">收進案件本</button><button type="button" class="btn sec" id="sh">考考朋友</button><div id="qz"></div>`, 1); $('#next').onclick = () => done(); wireOrig(p, cset(n));
  $('#sh').onclick = () => { $('#sh').hidden = true; quizIn($('#qz'), n); }; });
const certify = async n => { const h = cheld(n); gain(h.gold ? '金環' : '證明', `${h.gold ? '金環' : '解開'}「${cset(n).name}」`); await cert(n); if (S.sc['7-3']) { stage(''); await lightUp('c' + n, `「${cset(n).name}」${h.gold ? '換成金色了' : '亮了'}`); await press(backHTML(), '繼續', 1); } };
/* 從案件本或護照進來考。故事裡沒考的（現在就看、沒過），都從這裡考 */
const caseProof = async n => { const set = cset(n), sc = SCENES[PSC[n]], f = sc.s.find(x => x.first), pr = sc.s.find(x => x.proof), old = cheld(n), say = async ls => { stage(sc.img); await lines(ls); }; if (stOf(set).st === 'repair') { await failed(set); return go('home'); } if (!canCase(n)) return go('home');
  if (!old && stOf(set).st === 'ready') await say(lastTry(set) ? f.again : f.first); const ok = await prove(set); if (!old) { await say(ok ? pr.ok : pr.no); const b = sc.s.find(x => x.tried); if (b && !S.told) { S.told = 1; await say(betSay(b)); } }
  if (ok) { if (!old) await say(SCENES[PSC[n]].s.concat(...['4-3', '10-3'].filter(k => SCENES[k].held === n).map(k => SCENES[k].s)).find(x => x.cert).sign); await certify(n); } else await failed(set); go('home'); };

/* ── 極限挑戰 ── 一題兩步，入口在護照。流程和量子館一樣 */
const PASS = '../index.html#passport', CEND = { case1: 'D4', case2: 'S2', case3: 'T4' };
const chalPage = async c => { const v = NOUS_PROOF.chal(P.led, c, P.now(), !c.after || !!S.fin[CEND[c.after]]); if (v.st !== 'open') { S.node = 'home'; save(); return location.href = PASS; }
  let o; await quiz('chal.' + c.id, c, { use: 'chal', fix: 1, last: 1, tag: { lp: c.lp.join(), quad: 'Q4', use: 'chal' }, onFirst: (ok, sec, said, a, r) => { o = NOUS_PROOF.tryChal(P, c, { a, r, sec }); } });
  const out = () => { S.node = 'home'; save(); location.href = PASS; }; stage('');
  if (o.ok) { await press(`<h2>${v.n > 1 ? `想了 ${v.n} 次，解開了。` : '解開了'}</h2>${v.n > 1 ? '' : `<p><b>${c.can}</b></p>`}<p class="pl">${c.why}</p>`, '收進護照', 1); return out(); }
  const lp = o.stuck[0], k4 = lp.slice(-4), scn = { 1001: '2-3', 1002: '3-3', 1101: '5-1', 1102: '5-2', 1201: '9-2', 1202: '8-2' }[k4], nm = scn ? cset(+k4[1] + 1).name : LPS[k4].p.name;
  const k = await wait(done => { const p = panel(`<h2>卡在這一步</h2>${o.stuck.map(x => `<p><b>${c.hints[c.lp.indexOf(x)]}</b></p>`).join('')}<p>沒過也不會少任何東西。</p><button type="button" class="btn" data-i="0">我再想想</button><button type="button" class="btn sec" data-i="1">直接看解答</button><button type="button" class="btn sec" data-i="2">回去看〈${nm}〉</button>`, 1); $$('[data-i]', p).forEach(b => b.onclick = () => done(+b.dataset.i)); }); log({ ev: 'chal_pick', id: c.id, pick: k });
  if (k === 1) { NOUS_PROOF.showChal(P, c); await press(`<h2>解答</h2><p><b>${ansOf(c)}</b></p><p class="pl">${c.why}</p>`, '回護照', 1); }
  if (k === 2 && !scn) return go('lp:' + k4); if (k === 2) { await scene(scn, 1); return go('home'); } out(); };

/* ── 下班、案件本 ── */
const byeOf = ch => { const x = SCENES[CHAP[ch].s[CHAP[ch].s.length - 1]].s.find(x => x.bye); return x && x.bye; };
const alarm = () => { const c = S.due && CHAP[S.due.ch], prev = S.due && Object.keys(CHAP).find(k => CHAP[k].next === S.due.ch), b = prev && chose(CHAP[prev].bet); return c ? [c.alarm, b ? `你猜「${b}」。打開看看。` : '打開看看。'] : S.fin.T4 && !S.sc['X-4'] ? ['阿哲回信了', '第一句寫什麼？打開看看。'] : ['案件本還開著', '園區有九件怪事在等人查。']; };
const bye = ch => wait(done => { const b = byeOf(ch), my = chose(CHAP[ch].bet), nx = CHAP[ch].next; stage({ D4: 'quarry', S1: 'grow', S2: 'parcel|report', T1: 'oven|W3', T2: 'csam|W7', T3: 'lab3|test' }[ch] || 'night|W4'); $('.scene').classList.add('low');
  const p = panel(`<div class="bye"><h2>${b.t}</h2>${my ? `<p class="t">${b.bet.replace('〈你的選擇〉', my.replace(/[「」]/g, ''))}</p>` : ''}<p class="a">${b.a}</p><p class="b">${b.b}</p></div>
    <button type="button" class="btn gold" data-p="wait">${nx ? '明天看結果' : '明天看回信'}<small>進度都存好了，哪天回來都行。</small></button>
    ${nx ? `<button type="button" class="btn sec" data-p="rush">現在就看<small>${RUSH_SAY}</small></button>` : ''}
    <h3 class="pick">要提醒你嗎？</h3>${remind(...alarm())}
    <p class="more">${b.more}<button type="button" class="lnk" data-p="home">打開案件本</button></p>`); wireRemind();
  $$('[data-p]', p).forEach(x => x.onclick = () => { const g = x.dataset.p; log({ ev: 'bye_pick', ch, pick: g }); done(g === 'wait' ? 'off' : g); }); }).then(go);
const off = () => wait(done => { stage(''); const wt = S.due && !dueOut(), rb = wt ? `<button type="button" class="btn sec" id="ru">現在就看<small>${RUSH_SAY}</small></button>` : '';
  if (S.offd === now()) { const p = panel(`<h2>今天就到這裡</h2><p>${wt ? '結果明天揭曉。隔幾天回來都一樣，什麼都不會少。' : '進度都存好了，可以關掉。'}</p>${rb}<button type="button" class="lnk" id="rt">回案件本</button>`, 1); $('#rt').onclick = () => done('home'); if (wt) $('#ru').onclick = () => done('rush'); return; }
  S.offd = now(); save(); const p = panel(`<h2>進度都存好了，可以關掉</h2><p>${S.due ? '下次打開，直接看結果。隔幾天回來都一樣，什麼都不會少。' : '案件本會一直在這裡。'}</p><form id="why"><h3>今天為什麼停在這裡？</h3><div class="chips">${['時間到了', '累了', '這裡剛好一段落', '有點難', '沒那麼想看'].map(x => `<button type="button">${x}</button>`).join('')}</div><label for="tx"><b>用一句話說，你剛才在做什麼？</b></label><textarea id="tx" maxlength="200"></textarea><button class="btn">送出</button></form><button type="button" class="lnk" id="rt">回案件本</button>`, 1); let y = null;
  $$('.chips button', p).forEach(b => b.onclick = () => { y = b.textContent; $$('.chips button', p).forEach(x => x.classList.toggle('sel', x === b)); });
  $('#why').onsubmit = e => { e.preventDefault(); log({ ev: 'bye', why: y, say: $('#tx').value.trim() }); $('#why').innerHTML = '<div class="fb ok"><b>收到，謝謝你。</b></div>'; }; $('#rt').onclick = () => done('home'); }).then(go);

const row = (g, pic, a, b) => `<button type="button" class="stop" data-g="${g}">${art(pic) || art('W4')}<span><b>${a}</b>${b}</span></button>`;
const moreList = () => Object.entries(MORE).filter(([k, m]) => S.fin[m.after] && !(m.night && S.fin[m.after] >= now()) && !S.sc[k] && !(m.until && S.fin[m.until]) && !(k === '2-2' && S.sc['2-1']));
/* 案子的證明走到哪：故事演過那一幕才出現在案件本 */
const caseRows = () => { const T = { ready: ['拿證明：', '兩題，沒有提示。都對就拿到。'], half: ['接著考：', '第一題答過了，還有一題。'], week: ['換金色：', '隔了一週，看看還會不會。'], repair: ['回去再做一次：', '一小題，不計分。'] };
  return CS.filter(n => S.sc[PSC[n]] && !(RUSH_PROOF === 'none' && rushed(n))).map(n => { const v = stOf(cset(n)), t = T[v.st], nm = cset(n).name; return t && (v.st === 'repair' || canCase(n)) ? `<button type="button" class="stop" data-g="prf:case${n}">${hexB(n)}<span><b>${t[0]}${nm}</b>${t[1]}</span></button>` : cheld(n) ? '' : v.empty ? `<p class="small">${nm}：新題準備中。題目好了，會出現在這裡。</p>` : `<p class="small">${nm}的證明，明天可以考。</p>`; }).join(''); };
/* 案件本：主案走到哪、今天還能做什麼、九件怪事、證明 */
const caseHome = async () => { if (S.act - S.rest > 2700) { S.rest = S.act; log({ ev: 'rest_card' }); stage(''); await press('<h2>休息一下？</h2><p>你已經玩了一陣子。起來走走，喝口水，進度都在。</p>', '知道了', 1); }
  stage(''); S.stops++; const cs = S.fin.S2 || S.sc['6-2'] ? 3 : S.fin.D4 ? 2 : 1, sol = Object.entries(S.sol).filter(([n]) => (n > 3) === (cs === 3)).map(x => x[1]), m = moreList(), wait1 = S.due && !dueOut(), [al] = alarm(), st = stNext();
  const c0 = Object.keys(CHAP).find(k => !S.fin[k]), on = !S.due && c0 && CHAP[c0].s.find(x => !S.sc[x] && !MORE[x]);   // 主線走到一半（或還沒開始）
  const main = on ? `<button type="button" class="btn gold" data-g="${on === '1-1' ? 'film' : on}">${on === '1-1' ? '開始查' : '接著查'}</button>` : dueOut() ? `<button type="button" class="btn gold" data-g="due">${al}</button>` : wait1 ? `<p class="t">${al.replace('了', '以後，再接著查。')}</p><button type="button" class="btn sec" data-g="rush">現在就看<small>${RUSH_SAY}</small></button>` : m.some(x => x[0] === 'X-4') ? `<button type="button" class="btn gold" data-g="X-4">${al}</button>` : '';
  const r = await wait(done => { const p = panel(`<h2>案件本</h2><section class="cs1"><p class="ft0">第${['一', '二', '三'][cs - 1]}案</p><h3>${cset(cs).name}</h3>${cs === 2 ? `<p>${S.sc['6-2'] ? '解開了。' : '還沒解開：一堆沙，怎麼變成晶片？'}</p>` : sol.length ? `<ul>${sol.map(x => `<li>${x}</li>`).join('')}</ul>` : cs === 3 ? `<p>${S.sc['6-3'] ? '還沒解開：為什麼偏偏是下午三點？' : '有人寄來一個箱子，指名要給你們看。'}</p>` : ''}${S.fin.T4 ? '<p>解開了。</p>' : ''}${main}</section>
    ${caseRows()}${hasProof() || S.sc['7-3'] ? `<button type="button" class="stop idb" data-g="id">${hexB(1)}<span><b>識別證背面</b>${CS.filter(cheld).length} 枚案件徽章，站徽亮了 ${litAll()} 段</span></button>` : ''}${canDir() ? `<button type="button" class="btn sec" data-g="dir">${dirName()}</button>` : ''}<h3>${wait1 ? '結果要等一晚。這些現在就能做' : '還可以做的'}</h3>${m.filter(x => x[0] !== 'X-4').map(([k, x]) => row(k, x.pic, x.t, x.d)).join('')}${st ? row(st[0], st[1], st[2], st[3]) : ''}${row('map', 'park', '園區的九件怪事', '九個工作站，每站一個案子。')}<button type="button" class="stop" id="gd">${art('bay')}<span><b>圖解：真實的晶圓廠</b>曝光機怎麼蓋、晶片怎麼做。</span></button>${row('about', 'W0', '影片：晶片是什麼', '二十秒，看它怎麼印出來。')}<button type="button" class="btn sec" data-g="off">下班</button>`, 1); $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); $('#gd').onclick = () => guide(); });
  log({ ev: 'stop_pick', n: S.stops, pick: r }); go(r === 'due' ? dueAt() : r); };
/* 過了一夜，上次停在工作站：先說故事有結果了，也可以接著做 */
const back = () => wait(done => { stage('W4'); const p = panel(`<h2>${alarm()[0]}</h2><p>${alarm()[1]}</p><button type="button" class="btn gold" data-g="${dueAt()}">去看結果</button><button type="button" class="btn sec" data-g="${S.mid}">先接著「${N[S.mid].w.split('　')[0]}」</button>`); $$('[data-g]', p).forEach(b => b.onclick = () => { log({ ev: 'back_pick', pick: b.dataset.g }); done(b.dataset.g); }); }).then(go);

/* ── 序幕與過場：一格一格的圖加字幕，有影片就放影片；點一下換下一格，隨時可以跳過 ── */
const reel = (seq, btn, h1) => wait(done => { const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, el = document.createElement('div'); el.className = 'film'; let i = -1, k = 0, tm, end = false;
  el.innerHTML = `<div class="fr"><div class="shot"></div><div class="cap" aria-live="polite"></div><button type="button" class="fbtn" id="skip">跳過</button></div>`; app.append(el); const shot = $('.shot', el), cap = $('.cap', el);
  const fin = skip => { if (end || !el.isConnected) return; end = true; clearTimeout(tm); log({ ev: skip ? 'reel_skip' : 'reel_end', at: i, btn }); $('#skip', el).hidden = true;
    const last = cap.innerHTML; cap.hidden = true; $('.fr', el).insertAdjacentHTML('beforeend', `<div class="gate in">${h1 ? `<h1>${h1}</h1>` : '<span></span>'}<div><p class="gcap">${last}</p><button type="button" class="btn gold" id="go">${btn}</button>${h1 ? '<p>內測原型。進度只存在這台裝置上。</p>' : ''}</div></div>`); $('#go', el).onclick = e => { e.stopPropagation(); el.remove(); done(); }; };
  const quiet = () => shot.querySelectorAll('video').forEach(v => { v.ontimeupdate = v.onended = v.onerror = null; });
  const swap = h => { shot.querySelectorAll('video').forEach(v => v.pause()); shot.innerHTML = h; };
  const show = () => { clearTimeout(tm); if (++i >= seq.length) return fin(); const x = seq[i]; quiet();
    if (x.clip) { if (!ART.has(x.clip + '.mp4')) return show(); shot.dataset.p = x.clip; swap(`<video src="film/${x.clip}.mp4" muted playsinline autoplay></video>`); const v = $('video', shot); k = 0; cap.innerHTML = x.cap[0][1];
      v.ontimeupdate = () => { const n = x.cap.filter(c => c[0] <= v.currentTime).length - 1; if (n > k) cap.innerHTML = x.cap[k = n][1]; }; v.onended = () => { if (seq[i] === x) show(); }; v.onerror = () => { if (seq[i] === x) show(); }; v.play().catch(() => {}); return; }
    const [im, l] = x; Snd.place(im); const [w, t] = line(l), tok = im.split('|')[0], mv = /^film_/.test(tok) && ART.has(tok + '.mp4');
    if (mv) { if (shot.dataset.p !== tok) { shot.dataset.p = tok; swap(`<video src="film/${tok}.mp4" muted playsinline autoplay></video>`); } }
    else if (shot.dataset.p !== im) { shot.dataset.p = im; swap(`<div class="in ${calm ? '' : 'pan'}">${art(im)}</div>`); }
    cap.innerHTML = w === '*' ? t : `<small>${WHO[w]}</small>「${t}」`; if (i === seq.length - 1) return fin(); tm = setTimeout(show, 3400); };
  $('.fr', el).onclick = e => { if (end || e.target.id === 'skip') return; const v = $('video', shot), x = seq[i];
    if (x && x.clip && v && k < x.cap.length - 1) { cap.innerHTML = x.cap[++k][1]; v.currentTime = x.cap[k][0]; return; }   // 字幕自己往前走，影片跳不動也不會卡在開頭
    show(); }; $('#skip', el).onclick = e => { e.stopPropagation(); log({ ev: 'reel_skip', at: i }); i = seq.length - 2; show(); }; show(); });
const REELS = { OPEN };
async function film() { app.innerHTML = ''; app.className = ''; setTimeout(() => ['park', 'W0', 'zoom', 'locker', 'badge'].forEach(n => { new Image().src = `img/${n}.webp`; }), 600);
  await reel(INTRO, '去報到', 'GO TO<br>FAB'); S.sc['1-1'] = now(); save(); go('1-2'); }

Object.assign(N, { film: { w: 'Go To Fab', f: film }, about: { w: '晶片是什麼', f: async () => { await reel(ABOUT, '回案件本'); go('home'); } }, home: { w: '案件本', f: caseHome }, off: { w: '下班', f: off }, back: { w: '歡迎回來', f: back }, rush: { w: '接著查', f: rush }, map: { w: '園區的九件怪事' } });
Object.keys(SCENES).forEach(id => { N[id] = { w: SCENES[id].w, f: () => scene(id) }; });
Object.keys(CHAP).filter(byeOf).forEach(ch => { N['bye:' + ch] = { w: '下班', f: () => bye(ch) }; });
CS.forEach(n => { N['prf:case' + n] = { w: '拿證明', f: () => caseProof(n) }; }); FAB_PROOF.chal.forEach(c => { N['chal:' + c.id] = { w: c.title, f: () => chalPage(c) }; });

/* ── 案件本小視窗與內測面板 ── */
/* 學生在每章結束時怎麼選：明天再來、現在就看、先停 */
const choiceSum = () => { const P = S.ev.filter(e => e.ev === 'bye_pick'), R = S.ev.filter(e => e.ev === 'rush'), W = S.ev.filter(e => e.ev === 'bye' && e.why), nm = { wait: '明天看結果', rush: '現在就看', off: '先停', home: '回案件本' };
  return `<h3>學生的選擇</h3>${P.length ? `<ul>${P.map(e => `<li>${e.ch}：${nm[e.pick] || e.pick}</li>`).join('')}</ul>` : '<p class="small">還沒走完任何一章。</p>'}<p class="small">選「現在就看」${R.length} 次${W.length ? `；停下來的原因：${W.map(e => e.why).join('、')}` : ''}。</p>`; };
const open = h => { din.innerHTML = h + '<button type="button" class="btn sec" id="cl">關閉</button>'; $('#cl').onclick = () => dlg.close(); if (!dlg.open) dlg.showModal(); dlg.scrollTop = 0; };
$('#b-log').onclick = () => { $('#b-log').classList.remove('new'); const sol = Object.values(S.sol); open(`<h2>案件本</h2>${sol.length ? `<h3>解開了</h3><ul>${sol.map(x => `<li>${x}</li>`).join('')}</ul>` : ''}<h3>證據卡</h3>${S.card.length ? `<div class="evs">${S.card.map(n => evCard(n)).join('')}</div>` : '<p>還沒有。查到什麼，就會放進這裡。</p>'}${S.sc['1-6'] ? '<h3>第一頁的字</h3><div class="note">3 號機又糊了。我覺得它沒壞。可是沒有人信。<em>R.</em></div>' : ''}${CS.filter(hasCert).map(n => certHTML(n) + orig(cset(n))).join('')}${stCab()}${hasProof() || S.sc['7-3'] ? '<button type="button" class="btn" id="idb">識別證背面</button>' : ''}<button type="button" class="btn sec" id="gd2">圖解：真實的晶圓廠</button><button type="button" class="btn sec" id="pz">先停在這裡</button><div id="pzz"></div>`);
  CS.forEach(n => wireOrig(din, cset(n))); $('#gd2').onclick = () => guide(); if ($('#idb')) $('#idb').onclick = showBack;
  $('#pz').onclick = () => { log({ ev: 'pause' }); $('#pzz').innerHTML = `<p>線索都幫你留著，隨時接著走。</p>${remind('案子查到一半', '線索都留著，接著走。')}`; wireRemind(); $('#pz').hidden = true; $('#pzz').scrollIntoView({ block: 'nearest' }); }; };
$('#b-dev').onclick = () => { const a = S.ev.filter(e => e.ev === 'answer' && e.try === 1), used = { predict: '先猜', practice: '練習', start: '起點', bet: '賭注' };
  open(`<h2>內測面板</h2><p>給內測的人用的工具，學生的正式版看不到這一塊。可以：<b>跳過等待</b>（模擬過了一夜，直接看結果）、<b>跳到任一段</b>不用照順序玩、看這台裝置留下的紀錄。</p><button type="button" class="btn gold" id="d-day2">跳到明天：模擬過了一夜</button>${devModel()}${choiceSum()}<h3>這次的紀錄</h3><p>玩了 ${(S.act / 60).toFixed(1)} 分鐘，來過 ${S.days.length} 天，第一次作答對 ${a.filter(e => e.ok).length}/${a.length} 題。</p><div class="dev"><button type="button" id="d-day">模擬隔天回來</button><button type="button" id="d-copy">複製紀錄</button><button type="button" id="d-new">半導體館故事重來（護照不動）</button></div><textarea id="d-json" readonly aria-label="紀錄 JSON" style="margin-top:8px;font-size:12.5px">${esc(JSON.stringify(S))}</textarea>
  <h3>跳到</h3>${[...Object.entries(CHAP).map(([k, c], i) => [i ? `第 ${i} 次回來` : '第一天', c.s]), ['加碼', ['X-1', 'X-2', 'X-3', 'X-4']]].map(([t, s]) => `<p class="small">${t}</p><div class="dev">${s.map(x => `<button type="button" data-j="${x === '1-1' ? 'film' : x}">${x === '1-1' ? '開場' : SCENES[x].w}</button>`).join('')}</div>`).join('')}<div class="dev" style="margin-top:8px"><button type="button" data-j="home">案件本</button><button type="button" data-j="map">九件怪事</button></div>
  ${devRules()}
  <h3>故事裡的題目標記</h3><ul class="src">${Object.entries(ITEMS).map(([k, i]) => `<li><b>${k}</b>　${i.quad}　${used[i.use]}　約 ${i.est} 秒　${i.lp || i.gap || '不連學習點'}</li>`).join('')}</ul>
  <h3>事實與出處</h3><ul class="src">${FACTS.map(f => `<li><b>${f.t}</b>（${f.st}）<br>${f.src}${f.url ? `<br><a href="${f.url}" target="_blank" rel="noopener">${f.url}</a>` : ''}<br>${f.card}</li>`).join('')}</ul>`);
  devWire(); $('#d-day2').onclick = () => $('#d-day').click(); $('#d-day').onclick = () => { P.skip(1); log({ ev: 'sim_next_day' }); dlg.close(); if (!again()) go(S.node); }; let sure = 0;
  $('#d-new').onclick = e => { if (!sure++) { e.target.textContent = '再按一次，故事從頭來'; return; } S = fresh(); save(); go('film'); };
  $('#d-copy').onclick = async () => { const t = $('#d-json'); t.select(); let ok = false; try { await navigator.clipboard.writeText(t.value); ok = true; } catch (e) { try { ok = document.execCommand('copy'); } catch (_) {} } $('#d-copy').textContent = ok ? '複製好了' : '已選取，請手動複製'; };
  /* 跳過去的時候，把前面該有的證據卡、結案章、教過的紀錄補上；跳到考證明那一幕，當成過了一夜 */
  $$('[data-j]', din).forEach(b => b.onclick = () => { const j = b.dataset.j, all = Object.values(CHAP).flatMap(c => c.s), at = all.indexOf(j); log({ ev: 'jump', to: j }); if (at > 0) for (const id of all.slice(0, at)) for (const x of SCENES[id]?.s || []) { if (x.ev && !S.card.includes(x.ev)) S.card.push(x.ev); if (x.stamp) S.sol[x.stamp[0]] = x.stamp[1]; } if (at > 0) { for (const c of new Set(all.slice(0, at).flatMap(id => TAUGHT[id] || []))) if (!P.led.some(e => e.lp === LPN(c) && e.kind === 'teach')) teach(c, { sim: 1 }); if (Object.values(PSC).includes(j)) P.skip(1); } go(j); }); };
addEventListener('keydown', e => { if (['Enter', ' ', 'ArrowRight'].includes(e.key) && !dlg.open && !/^(BUTTON|INPUT|TEXTAREA|A|SUMMARY)$/.test(document.activeElement?.tagName)) { const b = $('.box#next'); if (b) { e.preventDefault(); b.click(); } } });
