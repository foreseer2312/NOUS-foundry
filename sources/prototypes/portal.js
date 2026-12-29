/* 入口（兩館大門）和護照。護照只讀共用紀錄，徽章、證明、挑戰都當場重算；題目在各館裡作答。
   學生畫面只給：我能做什麼、什麼時候證明的、接下來可以做什麼。不給程度、不給比較。 */
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const P = NOUS_PASSPORT.open(localStorage), C = NOUS_CATALOG, B = NOUS_BADGE, PR = NOUS_PROOF, app = $('#app'), dlg = $('#dlg');
const HALL = {
  semi: { name: '半導體館', title: '3 號機之謎', line: '機台印糊三天，明天要被拆。', url: 'fab_v4/index.html', chap: '案子', pre: 'LP-SEMI-', pic: '<img src="fab_v4/img/bay.webp" alt="">' },
  quantum: { name: '量子館', title: '打開盒子之前', line: '第一次值夜班，桌上有個寫著「別開」的箱子。', url: 'fab_quantum/index.html', chap: '章', pre: 'LP-QC-', pic: ART.open() },
};
const setsOf = h => C.sets.filter(s => s.hall === h), played = h => P.led.some(e => e.lp.startsWith(HALL[h].pre)), view = s => PR.view(P.led, s, P.now());
const say = { locked: '還沒走到', wait: '可以拿證明', ready: '可以拿證明', half: '還有一題', repair: '補一次，再考一次', empty: '題目都考過了', held: '證明拿到了', week: '可以換金色', gold: '金色' };
const stOf = v => v.st === 'wait' ? `${PR.when(v, P.now())}起，可以拿證明` : v.st === 'held' && v.empty ? '證明拿到了，隔週題準備中' : say[v.st];
const toast = t => { const e = $('#toast'); e.textContent = t; e.classList.add('on'); setTimeout(() => e.classList.remove('on'), 2200); };
const open = html => { $('#dlg-in').innerHTML = html; if (!dlg.open) dlg.showModal(); dlg.scrollTop = 0; };
$('#dlg-x').onclick = () => dlg.close(); dlg.onclick = e => { if (e.target === dlg) dlg.close(); }; dlg.onclose = () => { if (location.hash === '#passport') passport(); };
/* 極限挑戰要先走到哪一章：讀各館存的故事進度。和館裡同一個條件，免得這裡說開了、進去又被擋 */
const STORY = { quantum: ['nous.fab.quantum.v1', a => a], semi: ['nous.fab.v4.prologue.k7m2xq', a => ({ case1: 'D4', case2: 'S2', case3: 'T4' }[a])] };
const doorOf = c => { if (!c.after) return true; const [k, f] = STORY[c.hall]; try { return !!JSON.parse(localStorage.getItem(k)).fin[f(c.after)]; } catch (e) { return false; } }, chalOf = c => PR.chal(P.led, c, P.now(), doorOf(c));
const todoOf = h => setsOf(h).filter(s => ['ready', 'half', 'week'].includes(view(s).st));
const day = d => d.replace(/-/g, '/'), oldRec = lp => P.led.some(e => e.kind === 'old' && e.lp === lp);

function home() {
  app.innerHTML = `<h1>NOUS Fab 科學系列</h1><p>兩個館，兩個故事。先進哪一個都可以。</p><div class="halls">${Object.entries(HALL).map(([h, x]) => `<a class="hall" href="${x.url}"><div class="pic" aria-hidden="true">${x.pic}</div><div><p class="small">${x.name}</p><h2>${x.title}</h2><p>${x.line}</p><span class="go">${played(h) ? '接著玩' : '進去看看'}</span></div></a>`).join('')}</div>${Object.entries(HALL).map(([h, x]) => `${todoOf(h).slice(0, 1).map(s => `<a class="row" href="${x.url}#proof-${s.case}"><span><b>〈${s.name}〉</b><small class="small">${x.name}，兩題，沒有提示</small></span><span>${say[view(s).st]}</span></a>`).join('')}`).join('')}<a class="btn sec" href="#passport">打開護照</a><p class="small">兩館共用同一本護照。內測原型，進度只存在這台裝置。</p>`;
}

/* ── 護照 ── */
const btn = (id, art, name) => `<button type="button" class="bdg" data-b="${id}">${art}${name}</button>`;
function hallHTML(h) {
  const x = HALL[h]; if (!played(h)) return `<h2>${x.name}</h2><p>還沒開始</p><a class="btn sec" href="${x.url}">進去看看</a>`;
  const ss = setsOf(h), todo = todoOf(h), us = C.units.filter(u => u.hall === h && (h === 'quantum' || u.lps.some(l => P.led.some(e => e.lp === l.lp))));
  return `<h2>${x.name}</h2>${todo.map(s => `<a class="row" href="${x.url}#proof-${s.case}"><span><b>${s.name}</b><small class="small">兩題，沒有提示</small></span><span>${say[view(s).st]}</span></a>`).join('')}
    <h3>解開的謎</h3><div class="grid">${ss.filter(s => s.kind !== 'station').map(s => btn(s.id, B.setHex(s, P.led, C.chal), s.name)).join('')}</div>
    ${us.length ? `<h3>證明過的能力</h3><div class="grid">${us.map(u => btn(u.id, B.unitRound(u, P.led), u.name)).join('')}</div>` : ''}<a class="btn sec" href="${x.url}">回${x.name}</a>`;
}
const chalRow = c => { const v = chalOf(c), t = { locked: c.lp.every(lp => PR.seg(P.led, lp) !== 'none') ? '故事再往下走才開' : '兩件事都證明過才開', open: '去試試', wait: '明天可以再想', done: v.n > 1 ? `想了 ${v.n} 次，解開了。` : '解開了' }[v.st]; return v.st === 'open' ? `<a class="row" href="${HALL[c.hall].url}#chal-${c.id}"><span><b>${c.title}</b><small class="small">${HALL[c.hall].name}</small></span><span>${t}</span></a>` : `<div class="row ${v.st === 'done' ? '' : 'off'}"><span><b>${c.title}</b><small class="small">${v.st === 'done' && v.n < 2 ? c.can : HALL[c.hall].name}</small></span><span>${t}</span></div>`; };
function passport() {
  P.sync(); const shown = C.chal.filter(c => chalOf(c).st === 'shown'), dia = C.skills.map(s => [s, B.both(s, C.sets, P.led)]).filter(x => x[1]);
  app.innerHTML = `<a class="btn sec" href="#">回到入口</a><div class="book"><div class="cover"><h1>NOUS Fab 科學系列護照</h1><p>今天是 ${day(P.today())}${P.shift ? '（測試用的日期）' : ''}</p></div>
    ${Object.keys(HALL).map(hallHTML).join('')}
    ${dia.length ? `<h2>兩館都證明過</h2><div class="grid">${dia.map(([s]) => btn('sk:' + s.id, B.diamond(s.name), s.name)).join('')}</div>` : ''}
    <h2>極限挑戰</h2><p>把兩件學過的事，用在沒見過的地方。</p><p class="small">不計分，沒過也不會少任何東西。<br>卡住了，可以明天再想，也可以看解答。</p>${C.chal.filter(c => !shown.includes(c)).map(chalRow).join('')}
    ${shown.length ? `<h2>看過的難題</h2>${shown.map(c => `<div class="row off"><span><b>${c.title}</b></span><span>看過解答</span></div>`).join('')}` : ''}
    <h2>帶著走</h2><div class="keys"><button type="button" class="btn" data-x="show">給別人看的一頁</button><button type="button" class="btn sec" data-x="out">存一份</button><button type="button" class="btn sec" data-x="in">接回進度</button></div>
    <h2>徽章怎麼看</h2><ul class="keys2">${[[B.round('qc.u2', ['on', 'none'], '圓章'), '圓章：一段，就是一句做得到的事。'], [B.hex('qc.c3', 'on', '六角章'), '六角章：一個謎，隔天兩題都做對。'], [B.round('qc.u2', ['gold'], '金色'), '金色：隔了一週，還做得到。'], ...(C.skills.length ? [[B.diamond('菱形章'), '菱形章：兩館都證明過。']] : []), [B.hex('qc.c3', 'on', '星芒', true), '星芒：極限挑戰過關。']].map(([a, t]) => `<li>${a}<span>${t}</span></li>`).join('')}</ul></div>`;
  $$('[data-b]').forEach(b => b.onclick = () => badge(b.dataset.b)); $$('[data-x]').forEach(b => b.onclick = () => ({ show, out, in: load }[b.dataset.x])());
}
/* 一張證明：我能……、日期、條件；原題收著，點開算碰到（隔週重新數） */
const proofHTML = s => { const h = PR.held(P.led, s); if (!h) return ''; return `<p class="small">${day(h.day)}　隔一天、換情境、沒提示，兩題都對。${h.sim ? '　測試用' : ''}${h.imp ? '　由匯入帶來' : ''}</p>${h.gold ? `<p><b>隔了 ${h.gold} 天，還做得出來。</b></p>` : ''}<details data-peek="${s.id}"><summary>看原題和我的答案</summary>${h.items.map((x, i) => `<p class="q"><b>第 ${i + 1} 題</b>\n${esc(x.q || '')}</p><p>我的答案：${esc(x.said || '')}</p>`).join('')}<p class="small">看過以後，換金色要從今天重新數 7 天。</p></details><p class="small">自主練習紀錄，未經監考。</p>`; };
function badge(id) {
  const s = C.sets.find(x => x.id === id), u = C.units.find(x => x.id === id), sk = id.startsWith('sk:') && C.skills.find(x => 'sk:' + x.id === id);
  if (sk) open(`<div class="big">${B.diamond(sk.name)}</div><h2>${sk.name}</h2>${B.both(sk, C.sets, P.led).map(t => `<p class="seg on">${t}</p>`).join('')}<p class="small">兩館各證明過一次。</p>`);
  else if (s) { const v = view(s), h = PR.held(P.led, s), old = !h && s.slots.every(x => oldRec(x.lp)); open(`<div class="big">${B.setHex(s, P.led, C.chal)}</div><h2>${s.name}</h2><p>${old && v.st !== 'ready' ? '舊版紀錄' : stOf(v)}</p>${h ? s.slots.map(x => `<p class="seg ${h.gold ? 'gold' : 'on'}"><b>${x.can}</b></p>`).join('') + proofHTML(s) : ''}`); }
  else if (u) open(`<div class="big">${B.unitRound(u, P.led)}</div><h2>${u.name}</h2>${u.lps.map(l => { const st = PR.seg(P.led, l.lp), of = C.sets.find(x => x.slots.some(y => y.lp === l.lp) && PR.held(P.led, x)); return st === 'none' ? `<div class="seg"><b>${oldRec(l.lp) ? l.can : '還沒點亮'}</b><small class="small">${oldRec(l.lp) ? '舊版紀錄' : ''}</small></div>` : `<div class="seg ${st}"><b>${l.can}</b>${of ? proofHTML(of) : ''}</div>`; }).join('')}`);
  $$('[data-peek]', dlg).forEach(d => d.ontoggle = () => { if (d.open && !d.dataset.done) { d.dataset.done = 1; PR.peek(P, C.sets.find(x => x.id === d.dataset.peek)); } });
}
/* 給別人看的一頁：只列守得住的證明，不列測試用的 */
function show() { const ls = C.sets.map(s => [s, PR.held(P.led, s)]).filter(([, h]) => h?.share); open(`<h2>我做得到的事</h2>${ls.length ? `<ul class="can">${ls.flatMap(([s, h]) => [...new Map(s.slots.map(x => [x.can, x])).values()].map(x => `<li><b>${x.can}</b><br><small class="small">${HALL[s.hall].name}　${day(h.day)}${h.gold ? `　隔了 ${h.gold} 天，還做得出來。` : ''}${h.imp ? '　由匯入帶來' : ''}</small></li>`)).join('')}</ul><p>每一句都是隔一天、換情境、沒提示，兩題都對。</p>` : `<p>${C.sets.some(s => PR.held(P.led, s)?.sim) ? '用「跳到明天」拿到的是測試用，不列在這裡。' : '拿到第一張證明，就會出現在這裡。'}</p>`}<p class="small">自主練習紀錄，未經監考。</p>`); }
const out = () => NOUS_KEEP.out(P, open, toast), load = () => NOUS_KEEP.back(P, open, n => { $('#msg').textContent = `接回來了，多了 ${n} 筆紀錄。`; });

const route = () => { scrollTo(0, 0); location.hash === '#passport' ? passport() : home(); }; addEventListener('hashchange', route); route();
