/* 測試模式：一鍵做對、故意做錯、快轉、直接過關、時間、換玩家、跳到、回報、進度表。整個模式只在這一檔，拿掉 index.html 那一行就沒有了。
   開著的時候用另一份存檔（名稱後面加 .test），自己的進度不會動。這一檔要最先載入，其他檔才讀得到 NOUS_SLOT。 */
(() => {
const ONKEY = 'nous.fab.v6.test', LOGKEY = 'nous.fab.v6.tested', VER = 'V6 第四批';
const get = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch (e) { return d; } }, put = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };
const ON = get(ONKEY, 0) === 1; if (ON) window.NOUS_SLOT = '.test';
const q = s => document.querySelector(s), vis = e => e && !e.disabled && e.offsetParent && !e.closest('[inert]'), qa = s => [...document.querySelectorAll(s)].filter(vis), nap = ms => new Promise(f => setTimeout(f, ms));
const type = (e, v) => { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); };
let T = get(LOGKEY, { seen: {}, notes: [] }); const keepT = () => put(LOGKEY, T), RANK = ['seen', 'skip', 'done'], mark = (n, how) => { if (RANK.indexOf(how) > RANK.indexOf(T.seen[n])) { T.seen[n] = how; keepT(); } };
/* 中途離開的那一刻：回大廳、回案件本、過關、跳到別關。其他換頁都是走到底 */
let out = 0; const leave = () => { out = Date.now(); };

/* ── 做一步 ── 回傳 ok 做了、menu 這一頁要自己選、none 這一頁沒有對錯 */
const range = (min, max, step) => Array.from({ length: Math.round((max - min) / step) + 1 }, (_, i) => +(min + i * step).toFixed(6));
/* 滑桿實驗：先粗找再細找，找到過關的位置 */
const solveLab = L => { const ks = Object.keys(L.vars), grid = ks.map(k => { const v = L.vars[k], a = range(v.min, v.max, v.step), n = ks.length > 2 ? 16 : ks.length > 1 ? 70 : 5000; return a.length > n ? a.filter((_, i) => i % Math.ceil(a.length / n) === 0) : a; });
  const go = (i, d) => { if (i === ks.length) return L.win(d) ? d : null; for (const x of grid[i]) { const r = go(i + 1, { ...d, [ks[i]]: x }); if (r) return r; } return null; }; return go(0, { ...L.consts }); };
const solveBench = s => { const F = Object.keys(s.vars).filter(k => s.vars[k].vals); if (s.to) { Object.entries(s.to).forEach(([k, v]) => type(q(`[data-k="${k}"]`), s.vars[k].vals.indexOf(v))); q('#go').click(); return; }
  const go = i => { if (i === F.length) { q('#go').click(); return /找到了/.test(q('#fb').textContent); } return s.vars[F[i]].vals.some((_, j) => { type(q(`[data-k="${F[i]}"]`), j); return go(i + 1); }); }; go(0); };
const solveForge = it => { const K = Object.keys(it.tools), sets = [1, 2, 3].flatMap(n => Array.from({ length: K.length ** n }, (_, i) => Array.from({ length: n }, (_, j) => K[Math.floor(i / K.length ** j) % K.length]))), out = s => it.base + s.reduce((a, k) => a + it.tools[k].plus, 0), good = sets.find(s => !s.some((k, i) => k === 'D' && s.slice(0, i).includes('Z')) && out(s) >= it.goal && out(s) <= 11);
  qa('button.slot').reverse().forEach(() => qa('button.slot')[0]?.click()); good.forEach(k => q(`.tool[data-k="${k}"]`).click()); q(`.chips [data-n="${out(good)}"]`).click(); q('#fire').click(); };
function answer(X, bad) { const it = X.it, d = X.d || it.data || {}, A = X.A ?? (it.calc ? it.calc(d) : it.value);
  if (X.close) { const g = it.good.filter(n => q(`[data-e="${n}"]`)).slice(0, it.need), w = qa('[data-e]').map(b => +b.dataset.e).filter(n => !it.good.includes(n)); q(`[data-i="${it.ans}"]`).click(); qa('[data-e].sel').forEach(b => b.click()); (bad && w.length ? [...w, ...g].slice(0, it.need) : g).forEach(n => q(`[data-e="${n}"]`).click()); return q('#ok').click(); }
  if (it.type === 'num' || it.type === 'dnum') { type(q('#n'), bad ? A * 3 + 1 : +A.toPrecision(6)); if (it.type === 'dnum') { const j = it.judge(d); q(`[data-i="${bad ? (j + 1) % it.opts.length : j}"]`).click(); } return q('#ok').click(); }
  if (it.type === 'tier') { q(`[data-i="${bad ? (it.ans + 1) % it.opts.length : it.ans}"]`).click(); q(`[data-r="${it.rans}"]`).click(); return q('#ok').click(); }
  if (it.type === 'mark') { qa('[data-l].sel').forEach(b => b.click()); it.lines.forEach((_, i) => { if (bad ? i === it.lines.findIndex((_, j) => !it.ans.includes(j)) : it.ans.includes(i)) q(`[data-l="${i}"]`).click(); }); return q('#ok').click(); }
  const ks = qa('[data-i]'), a = it.ans ?? 0; return (bad ? ks.find(b => +b.dataset.i !== a) || ks[0] : ks.find(b => +b.dataset.i === a) || ks[0])?.click(); }
const press1 = s => { const e = qa(s)[0]; if (e) e.click(); return !!e; };
function step(bad) {
  const way = q('.ship:not(.out)'); if (way) { way.click(); return 'ok'; }
  if (q('.film')) return press1('.film #go') || press1('.film #next') || press1('.film #skip') ? 'ok' : 'none';
  const X = window.__q;
  if (bad) { if (X?.chip) { if (!X.chip.bad || q('#next')) return 'none'; press1('#re'); X.chip.bad(); return 'ok'; } if (X?.it && !X.forge && !X.tune && !q('#next') && !q('#lab input') && !q('#same')) { answer(X, 1); return 'ok'; } return 'none'; }
  if (press1('#next')) return 'ok';
  if (X?.chip) { if (press1('#re')) return 'ok'; if (q('#ctl')?.inert) return 'ok'; X.chip.ok(); return 'ok'; }
  if (X?.op) { X.op(''); return 'ok'; }
  if (X?.tune) { const g = qa('[data-g]'); if (g.length) g[X.it.knobs[qa('.turn').length].ans].click(); else qa('[data-t$="-1"][aria-pressed="false"]').forEach(b => b.isConnected && b.click()); return 'ok'; }
  if (X?.forge) { solveForge(X.it); return 'ok'; }
  if (X?.lab) { const d = solveLab(X.lab); if (!d) { qa('#go')[0]?.click(); press1('#sk'); return 'ok'; } Object.keys(X.lab.vars).forEach(k => type(q(`[data-k="${k}"]`), d[k])); q('#go').click(); return 'ok'; }
  if (q('#slant input')) { type(q('#slant input'), q('#slant input').min); return 'ok'; }
  if (X?.bench) { if (q('#lb').hidden) qa('[data-i]').find(b => +b.dataset.i === X.bench.ans).click(); else solveBench(X.bench); return 'ok'; }
  if (X?.it) { const r = qa('#lab input')[0], s = qa('#same')[0]; if (s) s.click(); else if (r && !qa('.reply [data-i]').length) type(r, r.min); else answer(X); return 'ok'; }
  if (q('.mclue')) { qa('[data-i]').forEach(b => b.click()); return 'ok'; }
  if (q('#tx') && !q('#why') && !q('.chips')) { type(q('#tx'), '測試用的一句話，長度夠長就可以往下走了，再補幾個字。'); q('#ok').click(); return 'ok'; }
  if (q('.chips.big') && q('#ok')) { if (!q('.chips .sel')) qa('.chips [data-i]')[0]?.click(); return press1('#ok') ? 'ok' : 'none'; }
  if (q('.uses')) { qa('[data-u]')[0].click(); return 'ok'; }
  if (qa('[data-g],[data-k],[data-p]').length) return 'menu';
  const o = qa('.reply .opt,.panel .btn[data-i]'); if (o.length) { const R = S.node.startsWith('rep:') && STN[S.node.slice(4)].report; (R && o.find(b => b.textContent === R.opts[R.ans]) || o[0]).click(); return 'ok'; }
  return 'menu'; }
/* 快轉：一直做到離開這一關，或到了要自己選的地方 */
let busy = 0; async function run(max = 1500, ms = 12) { if (busy) return 'busy'; busy = 1; const at = S.node; let idle = 0, r = 'long';
  try { for (let i = 0; i < max; i++) { if (S.node !== at) { mark(at, 'done'); r = 'left'; break; } const x = step(); if (x === 'menu' || x === 'none') { if (++idle > 12) { r = 'menu'; break; } await nap(40); } else { idle = 0; await nap(ms); } } } finally { busy = 0; } return r; }

/* ── 直接過關 ── 不作答，把這一關該留下的東西補上 */
const sceneDone = id => { for (const x of SCENES[id]?.s || []) { if (x.ev && !S.card.includes(x.ev)) S.card.push(x.ev); if (x.stamp) S.sol[x.stamp[0]] = x.stamp[1]; if (x.q && ITEMS[x.q].use === 'bet' && S.bet[x.q] === undefined) S.bet[x.q] = 0; } S.sc[id] = now(); (TAUGHT[id] || []).forEach(c => { if (!P.led.some(e => e.lp === LPN(c) && e.kind === 'teach')) teach(c, { item: id }); }); };
const chapDone = ch => { CHAP[ch].s.forEach(sceneDone); finish(ch); };
const lpDone = id => { const e = lp(id); e.n++; e.done = e.done || now(); e.last = now(); e.r = null; if (!P.led.some(x => x.lp === LPN(id) && x.kind === 'teach')) rec(LPN(id), 'teach', { item: 'test' }); };
const stDone = k => { const s = sst(k); STN[k].lps.forEach(p => lpDone(p.id)); s.in = 1; s.rep = now(); s.b = s.b ?? 0; s.bd = s.bd || now(); s.wall = now(); S.like = { ...S.like, [k]: S.like?.[k] ?? 0 }; };
const win = set => { for (let i = 0; i < 2; i++) { const v = stOf(set); if (!OPEN_ST.includes(v.st)) return; for (let j = v.step; j < 2; j++) NOUS_PROOF.answer(P, set, { ok: true, sec: 40, said: '測試', est: 60 }); if (stOf(set).st !== 'half') return; } };
const allSets = () => [...CS.map(cset), ...Object.keys(LPS).map(stSet)];
const chipMade = u => { const h = [0, 1, 2].find(i => CHIP.machine(u, i).ok), did = CHIP.USES[u].tc ? ['room', 'cold', 'hot'] : ['room']; return { u, h, p: [0, 1, 2].find(i => CHIP.pack(u, h, did, i).ok), d: now(), name: '測試晶片', like: 'pack' }; };
function skipIt() { const n = S.node, [a, b] = n.split(':'); let to = 'bk'; leave();
  if (n === 'chip' && q('#nm8')) { mark(n, 'skip'); return window.__q.chip.ok(); }
  if (n === 'chip' && q('.let') && q('#next')) { mark(n, 'skip'); return q('#next').click(); }
  if (n === 'film') { S.sc['1-1'] = now(); to = '1-2'; } else if (SCENES[n]) { const ch = chapOf(n), L = ch ? CHAP[ch].s : []; sceneDone(n); to = isMore(n) || !ch ? 'home' : L[L.indexOf(n) + 1]; if (!to) { finish(ch); to = byeOf(ch) ? 'bye:' + ch : 'home'; } }
  else if (a === 'bye') to = 'home'; else if (a === 'lp') { lpDone(b); to = 'at:' + b; } else if (['st', 'rep', 'swall', 'rev'].includes(a)) { stDone(b); sst(b).rev = now(); to = 'map'; } else if (a === 'prf') win(/^case/.test(b) ? cset(+b.slice(4)) : stSet(b)); else if (a === 'mod') { const k = modLp(MODS[b]).k, s = sst(k); s.md = { ...s.md, [b]: now() }; to = 'mods:' + k; }
  else if (n === 'chip' && q('.road')) to = 'free';
  else if (n === 'chip') { const u = S.chip?.u || 'fly', w = chipMade(u); if (S.chip && S.chip.i < 8) S.chip = { u, i: S.chip.i + 1, did: CHIP.USES[u].tc ? ['room', 'cold', 'hot'] : ['room'], miss: {}, h: S.chip.h ?? w.h, p: w.p, up: S.chip.i > 5 ? 1 : 0 }; else S.chip = S.chip || { u, i: 0, did: [], miss: {} }; to = 'chip'; }
  mark(n, 'skip'); save(); go(to); }

/* ── 換一種玩家 ── 只動測試用的那份存檔 */
const WHOS = [['new', '剛來的新人', '什麼都沒做過'], ['one', '解開第一案', '還沒拿證明'], ['main', '主線走完', '九件怪事還沒查'], ['all', '全部拿到', '證明、金色、晶片都有']];
function be(w) { leave(); P.clear(); S = fresh(); S.sc = {}; if (w !== 'new') ['D1', 'D2', 'D3', 'D4'].forEach(chapDone); if (w === 'one') S.due.day = '2000-01-01';
  if (w === 'main' || w === 'all') { Object.keys(CHAP).filter(c => !S.fin[c]).forEach(chapDone); S.due = null; ['X-1', 'X-2', 'X-3', 'X-4'].forEach(sceneDone); }
  if (w === 'all') { SK.forEach(stDone); P.skip(1); allSets().forEach(win); P.skip(8); allSets().forEach(win); SK.forEach(k => { sst(k).rev = now(); }); S.chips = Object.keys(CHIP.USES).map(chipMade); S.dir = [{ d: now(), fun: ['動手做實驗'], go: ['pack'], why: '想知道更多', say: '', next: '去那一站，再查一件怪事', chip: { u: 'fly', name: '測試晶片', like: 'pack' } }]; }
  save(); go('hub'); }

/* ── 畫面 ── */
const where = () => `${N[S.node]?.w || S.node}（${S.node}${S.node === 'chip' && S.chip ? (S.chip.i > 7 ? '，做好了' : '，第 ' + (S.chip.i + 1) + ' 道') : ''}）`;
const jumps = () => [['大廳和展示廳', ['intro', 'hub', 'free', 'hall', 'tour', ...Object.keys(N).filter(n => /^(job|proc):/.test(n)), 'real', ...Object.keys(N).filter(n => LOOK_AT.test(n)), 'cab', 'home', 'map', 'about', 'id', 'dir', 'give', 'quiz']], ...Object.entries(CHAP).map(([k, c], i) => [i ? `故事，第 ${i} 次回來` : '故事，第一天', c.s.map(x => x === '1-1' ? 'film' : x)]), ['故事，加碼', ['2-2', 'X-1', 'X-2', 'X-3', 'X-4']], ['換我設計和自由操作台', ['design', 'bench', ...CSTEP.map(s => 'one:' + s.id), ...SK.map(k => 'bench:' + k), ...Object.keys(BENCH).map(i => 'try:' + i)]], ...SK.map(k => [STN[k].name, ['st:' + k, ...STN[k].lps.map(p => 'lp:' + p.id), 'rep:' + k, 'swall:' + k, 'rev:' + k, ...FAB_MODS.mods.filter(m => modLp(m)?.k === k).map(m => 'mod:' + m.id)]]), ['證明', [...CS.map(n => 'prf:case' + n), ...Object.keys(LPS).map(id => 'prf:' + id)]], ['極限挑戰', FAB_PROOF.chal.map(c => 'chal:' + c.id)]];
const nameOf = n => n.startsWith('lp:') || (n.startsWith('prf:') && LPS[n.slice(4)]) ? LPS[n.split(':')[1]].p.name : n.startsWith('prf:case') ? cset(+n.slice(8)).name : N[n]?.w || n;
/* 跳過去以前，把前面該有的東西補好，免得進去是空的 */
function jump(n, i) { leave(); const [a, b] = n.split(':'), ch = SCENES[n] && chapOf(n); if (ch) for (const c of Object.keys(CHAP)) { if (c === ch) { const L = CHAP[c].s; L.slice(0, L.indexOf(n)).forEach(sceneDone); break; } if (!S.fin[c]) chapDone(c); } if (ch) S.due = null; if (Object.values(PSC).includes(n)) P.skip(1); if (SCENES[n]?.held && !cheld(SCENES[n].held)) { P.skip(1); win(cset(SCENES[n].held)); }
  if (a === 'mod') lpDone(MODS[b].lp); if (a === 'rev') { const s = sst(b); s.b = s.b ?? 0; } if (['rep', 'swall'].includes(a)) sst(b).in = 1;
  if (a === 'prf') { const set = /^case/.test(b) ? cset(+b.slice(4)) : stSet(b); if (stOf(set).st === 'locked' || stOf(set).st === 'wait') { if (/^case/.test(b)) Object.keys(CHAP).slice(0, +b.slice(4) * 3).forEach(c => { if (!S.fin[c]) chapDone(c); }); else lpDone(b); P.skip(1); } }
  if (a === 'chal') { allSets().forEach(set => { const l = set.slots.map(s => s.lp); l.forEach(x => { if (!P.led.some(e => e.lp === x && e.kind === 'teach')) P.rec({ lp: x, kind: 'teach' }); }); }); P.skip(1); allSets().forEach(win); P.skip(1); Object.keys(CHAP).forEach(c => { S.fin[c] = S.fin[c] || now(); }); }
  if (['give', 'quiz', 'dir', 'id'].includes(n) && !hasProof()) { ['D1', 'D2', 'D3', 'D4'].filter(c => !S.fin[c]).forEach(chapDone); P.skip(1); win(cset(1)); S.due = null; }
  if (n === 'design' && !S.chips?.length) S.chips = [chipMade('fly')];
  if (n === 'chip') { const u = q('#t-use').value, w = chipMade(u); S.chip = { u, i, did: i > 6 ? (CHIP.USES[u].tc ? ['room', 'cold', 'hot'] : ['room']) : [], miss: {}, ...(i > 2 ? { h: w.h } : {}), p: i > 7 ? w.p : undefined, up: i > 6 ? 1 : 0 }; }
  save(); td.close(); go(n); }
let td; const kids = () => jumps().flatMap(x => x[1]);
const copy = async (t, b) => { const x = q('#t-out'); x.value = t; x.hidden = false; x.select(); let ok = false; try { await navigator.clipboard.writeText(t); ok = true; } catch (e) { try { ok = document.execCommand('copy'); } catch (_) {} } b.textContent = ok ? '複製好了' : '已選取，請自己複製'; };
const report = () => `NOUS Fab掌上晶圓廠測試回報　${VER}\n走過 ${Object.values(T.seen).filter(x => x === 'done').length} 關\n\n${T.notes.map((n, i) => `${i + 1}. ${n.at}\n   ${n.t}`).join('\n')}`;
function more() { const J = jumps();
  td.innerHTML = `<div class="ghd"><h2>測試模式</h2><button type="button" class="btn sec" id="cl">關閉</button></div><p class="small">用的是測試存檔，你自己的進度不會動。現在在：${where()}</p>
  <h3>這裡有問題</h3><textarea id="t-tx" maxlength="400" placeholder="看到什麼、你覺得應該怎樣"></textarea><button type="button" class="btn" id="t-add">記下來</button>${T.notes.length ? `<ol>${T.notes.map((n, i) => `<li>${esc(n.t)}<br><small>${esc(n.at)}</small> <button type="button" class="lnk" data-x="${i}">刪掉</button></li>`).join('')}</ol><button type="button" class="btn gold" id="t-cp">複製全部回報</button>` : ''}<textarea id="t-out" hidden readonly aria-label="複製用的文字"></textarea>
  <h3>時間</h3><div class="two"><button type="button" class="btn sec" data-d="1">過一晚</button><button type="button" class="btn sec" data-d="7">過一週</button></div>
  <h3>換一種玩家</h3><p class="small">會換掉測試存檔裡的進度。</p><div class="reply">${WHOS.map(w => `<button type="button" class="opt" data-w="${w[0]}"><b>${w[1]}</b>　${w[2]}</button>`).join('')}</div>
  <h3>跳到我的晶片</h3><select id="t-use" aria-label="晶片用途">${Object.entries(CHIP.USES).map(([k, u]) => `<option value="${k}">${u.name}</option>`).join('')}</select><div class="dev" style="margin-top:8px">${[...CHIP.STEPS.map(s => s.name), '做好了'].map((t, i) => `<button type="button" data-c="${i}">${t}</button>`).join('')}</div>
  <h3>跳到任一關</h3>${J.map(([t, ns]) => { const d = ns.filter(n => T.seen[n] === 'done').length; return `<details class="aid"><summary>${t}　${d}／${ns.length}</summary><div class="dev">${ns.map(n => `<button type="button" data-j="${n}">${T.seen[n] === 'done' ? '✓ ' : ''}${nameOf(n)}</button>`).join('')}</div></details>`; }).join('')}<p class="small">✓ 是走到底的。直接過關的不算。</p>
  <h3>給團隊看的</h3><button type="button" class="btn sec" id="t-log">複製這一輪的試玩紀錄</button><details class="aid"><summary>故事裡的事實與出處</summary><ul class="src">${FACTS.map(f => `<li><b>${f.t}</b>（${f.st}）<br>${f.src}</li>`).join('')}</ul></details>
  <button type="button" class="btn" id="t-off">關掉測試模式，回到我的進度</button>`;
  const on = (s, f) => td.querySelectorAll(s).forEach(b => { b.onclick = () => f(b); }); on('#cl', () => td.close()); on('#t-add', () => { const t = q('#t-tx').value.trim(); if (!t) return; T.notes.push({ t, at: `${where()}　${VER}　${new Date().toLocaleString('zh-TW')}　畫面寬 ${innerWidth}` }); keepT(); more(); }); on('[data-x]', b => { T.notes.splice(+b.dataset.x, 1); keepT(); more(); }); on('#t-cp', b => copy(report(), b)); on('#t-log', b => copy(playlog(), b));
  on('[data-d]', b => { P.skip(+b.dataset.d); td.close(); if (!again()) go(S.node); toast(b.dataset.d === '1' ? '過了一晚' : '過了一週'); }); on('[data-w]', b => { td.close(); be(b.dataset.w); }); on('[data-j]', b => jump(b.dataset.j)); on('[data-c]', b => jump('chip', +b.dataset.c)); on('#t-off', () => flip(0)); if (!td.open) td.showModal(); td.scrollTop = 0; }
const flip = v => { put(ONKEY, v); location.reload(); };
const said = { none: '這一頁沒有對錯', menu: '這一頁要自己選', busy: '還在快轉' };
addEventListener('load', () => {
  if (!ON) { document.body.insertAdjacentHTML('beforeend', '<button type="button" id="ton" hidden>測試模式</button>'); q('#ton').onclick = () => flip(1); setInterval(() => { q('#ton').hidden = !['hub', 'free', 'hall'].includes(S.node); }, 300); return; }
  document.body.classList.add('testing'); document.body.insertAdjacentHTML('beforeend', '<dialog id="tdlg" aria-label="測試模式"></dialog><div id="tbar"><p id="tnow"></p><button type="button" data-a="ok">做對</button><button type="button" data-a="bad">做錯</button><button type="button" data-a="run">快轉</button><button type="button" data-a="skip">過關</button><button type="button" data-a="more">更多</button></div>'); td = q('#tdlg');
  let last = ''; setInterval(() => { q('#tnow').textContent = '測試中：' + where(); if (S.node !== last) { if (last) mark(last, S.node === 'off' || Date.now() - out < 900 ? 'seen' : 'done'); last = S.node; } }, 300);
  document.addEventListener('click', e => { if (e.target.closest?.('#b-hub,#b-log,#rt,[data-g="bk"]')) leave(); }, true);
  const A = { ok: () => { const r = step(); if (said[r]) toast(said[r]); }, bad: () => { const r = step(1); if (said[r]) toast(said[r]); }, run: async () => { const r = await run(); toast(said[r] || '快轉好了'); }, skip: skipIt, more };
  document.querySelectorAll('#tbar button').forEach(b => { b.onclick = () => A[b.dataset.a](); });
});
window.NOUS_TESTER = { step, run, skip: skipIt, be, jump: (n, i) => { if (!q('#t-use')) more(); jump(n, i); }, nodes: () => kids(), log: () => T };
})();
