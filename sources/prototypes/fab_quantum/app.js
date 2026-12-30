/* 量子館的共用函式：狀態、畫面、對話、先猜。七章的故事在 cases.js，動手工具在 bench.js，算數在 sim.js。
   學會了沒只看護照（shared/passport.js）；這裡的 S 只存故事走到哪。 */
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const KEY = 'nous.fab.quantum.v1', app = $('#app'), dlg = $('#dlg'), din = $('#dlg-in');
const P = NOUS_PASSPORT.open(window.localStorage), LM = NOUS_LEARNER;
/* ch 每章走到第幾幕、fin 走完的日期、mem 貓記得的事、ev 玩的過程（給內測看） */
const fresh = () => ({ v: 1, node: 'title', ch: {}, fin: {}, mem: {}, days: [], act: 0, ev: [] });
let S; try { S = JSON.parse(localStorage.getItem(KEY)); } catch (e) {} if (!S || S.v !== 1) S = fresh();
if (S.story !== 4) Object.assign(S, { story: 4, ch: {}, mem: {}, n: {}, book: (S.book || []).filter(x => !/^c1\./.test(x.id)), node: /^(ch|door)/.test(S.node) ? 'home' : S.node });   // 換過劇情：走到一半的那章從頭演，走完的章和護照都不動
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} };
const log = o => { S.ev.push({ t: P.now().toISOString(), node: S.node, ...o }); if (S.ev.length > 2500) S.ev.shift(); save(); };
/* 實際在玩的時間：畫面開著、60 秒內有動作才算。連續 45 分鐘，換幕時提醒休息 */
let seen = Date.now(), sit = 0; ['pointerdown', 'keydown', 'input'].forEach(e => addEventListener(e, () => { seen = Date.now(); }, true));
setInterval(() => { if (document.hidden) return; if (Date.now() - seen < 60000) { S.act += 5; sit += 5; save(); } else if (Date.now() - seen > 600000) sit = 0; }, 5000);
const toast = t => { const e = $('#toast'); e.textContent = t; e.classList.add('on'); clearTimeout(toast.h); toast.h = setTimeout(() => e.classList.remove('on'), 2400); };

/* ── 畫面 ── */
let run = 0, drawn = 0;
const wait = f => { const id = run; return new Promise(r => f(v => { if (id === run) r(v); })); };   // 跳到別的節點後，舊的等待不再回應
addEventListener('click', e => { if (e.isTrusted && e.detail && Date.now() - drawn < 250 && e.target.closest?.('#panel')) { e.preventDefault(); e.stopPropagation(); } }, true);   // 手快連點兩下，第二下不算
/* 場景：上面一張圖，下面一塊面板。focus 是作答畫面：沒有圖、沒有角色 */
let view = null, V = {};   // view 這一幕的圖；V 工作台剛跑出來的數字，貓的話裡用 {名字} 叫
function stage(art, cls = '') { app.className = cls; app.innerHTML = (art ? `<div class="scene" aria-hidden="true">${art}</div>` : '') + '<div id="panel"></div>'; const s = $('.scene'); if (s) s.onclick = () => $('.box#next')?.click(); }
function panel(html, cls = '') { const first = !drawn; drawn = Date.now(); const p = $('#panel'); p.className = cls; p.innerHTML = `<div class="in" tabindex="-1">${html}</div>`; if (scrollY > 60) scrollTo(0, 0); if (!first) (p.querySelector('.box#next') || p.firstChild).focus({ preventScroll: true }); return p; }   // 換畫面後焦點跟過來，讀屏才會唸，鍵盤才接得下去
const bring = el => el?.scrollIntoView({ block: 'nearest', behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
/* 誰在說話：'*' 是字幕，學姊用對講機講，其他是貓；貓的心情寫在冒號後面，例如 '貓:哼' */
const boxHTML = (who, t, go) => { const cap = who === '*', sis = who === '學姊', tag = go ? 'button type="button" id="next"' : 'div'; return `<${tag} class="box ${cap ? 'cap' : sis ? 'sis' : ''}">${cap ? '' : `<span class="face">${sis ? RADIO + '<b>學姊</b>' : catFace(who.split(':')[1])}</span>`}<span>${[].concat(t).map(x => `<p>${x}</p>`).join('')}</span>${go ? '<span class="go">繼續 ▸</span>' : ''}</${go ? 'button' : 'div'}>`; };
/* 紙條。paw 是貓代筆，右下有爪印 */
const noteHTML = n => `<div class="note"><small>${n.by}</small>${n.t.map(t => `<p>${t}</p>`).join('')}${n.paw ? '<span class="paw" aria-hidden="true">🐾</span>' : ''}</div>`;
const line = ([who, t]) => who === 'note' ? noteHTML({ by: '箱縫', t: [fill(t)] }) : boxHTML(who, fill(t)), hintHTML = h => /^貓：/.test(h) ? boxHTML('貓', h.slice(2)) : /^紙條：/.test(h) ? line(['note', h.slice(3)]) : `<p class="fb">${h}</p>`;
/* 同一個人連著講的，最多三句放在同一個畫面，點一下就過；pre 是放在上面的圖或數字 */
const say = (who, ts, pre = '') => wait(done => { if (view && !$('.scene')) stage(view); panel(pre + boxHTML(who, [].concat(ts), 1), pre ? 'wide' : ''); $('#next').onclick = () => done(); });
const press = (html, label = '繼續', cls = '') => wait(done => { panel(html + `<button type="button" class="btn" id="next">${label}</button>`, cls); $('#next').onclick = () => done(); });
const choose = (html, opts, cls = '') => wait(done => { const p = panel(html + opts.map((o, i) => `<button type="button" class="btn ${i ? 'sec' : ''}" data-i="${i}">${o}</button>`).join(''), cls); $$('[data-i]', p).forEach(b => b.onclick = () => done(+b.dataset.i)); });
/* 工具卡：收進「工具卡」清單，隨時翻得到；lp 是這張卡教的學習點 */
const CARDS = {};
const cardHTML = c => `<div class="card"><h2>${c.name}</h2>${c.fig ? FIG[c.fig]() : ''}${c.lines.map(l => `<p>${l}</p>`).join('')}</div>`;
async function card(id, o = {}) { const c = CARDS[id], mine = (S.said || {})[o.said]; for (const lp of c.lp || []) P.rec({ lp, kind: 'teach', item: 'card:' + id }); if (!(S.cards ||= []).includes(id)) S.cards.push(id); save(); log({ ev: 'card', id }); $('#b-card').classList.add('new'); await press((mine ? `<p class="mine">${esc(mine)}</p>` : '') + cardHTML(c), '收好'); }

/* 案件簿：貓說過的話、留下的紙條、自己量到的數字。同一筆只留最新的 */
const book = (id, t, kind) => { const L = (S.book ||= []), i = L.findIndex(x => x.id === id); if (i >= 0) L[i].t = t; else L.push({ id, t, kind }); if (L.length > 60) L.splice(L.findIndex(x => x.kind === 'run'), 1); save(); }, jot = (id, t) => book(id, t, 'run');
/* 學生自己做到的那一句，寫在工具卡上面。只有拿去用、真的通了才寫 */
const said1 = (k, t) => { if (!redo) { (S.said ||= {})[k] = t; save(); } };

/* ── 先猜 ── 按「鎖定」之前不能動手，鎖定後不能改。第一次、不提示才記進護照 */
const firstTime = item => !P.led.some(e => e.item === item);
const G = {}; let redo = false;   // G 這次猜的；redo 補救：回去再做一次，不計分
function record(o, ok, val, cls, sec) { cls = cls || (ok ? 'ok' : 'other'); G[o.item] = { v: val, cls }; log({ ev: 'guess', item: o.item, kind: o.kind, val, ok, cls, redo }); if (redo) return; if (!S.mem[o.item]) { S.mem[o.item] = { v: val, cls }; save(); } if (!o.lp || !firstTime(o.item)) return; P.rec({ lp: o.lp, kind: o.kind, item: o.item, ctx: o.ctx || o.item, lv: o.lv || '中', g: o.g, ok, hint: 0, try: 1, sec, est: o.est || 20, cls }); }
/* 選一個。回傳選了第幾個；選項照原本的順序放，需要輪換的題目自己給 */
const pick = o => wait(done => { const t0 = Date.now(); let v = null; const p = panel(`${o.ctx0 ? `<p>${o.ctx0}</p>` : ''}${o.fig || ''}<p class="q">${o.q}</p><div class="reply" role="group" aria-label="選一個">${o.opts.map((x, i) => `<button type="button" class="opt" data-i="${i}" aria-pressed="false">${x}</button>`).join('')}</div>${o.small ? `<p class="small">${o.small}</p>` : ''}${o.calc ? CALC : ''}<button type="button" class="btn" id="ok" disabled>${o.lock || '鎖定'}</button>`, 'focus'); wireCalc();
  $$('[data-i]', p).forEach(b => b.onclick = () => { v = +b.dataset.i; $$('[data-i]', p).forEach(x => { x.classList.toggle('sel', x === b); x.setAttribute('aria-pressed', x === b); }); $('#ok').disabled = false; });
  $('#ok').onclick = () => { record({ g: 1 / o.opts.length, ...o }, o.ans === undefined ? null : v === o.ans, o.opts[v], o.cls?.[v], (Date.now() - t0) / 1000); done(v); }; });
/* 滑桿加兩顆微調鈕：手機上拉不準，一格一格調 */
const range = (id, min, max, step, v, label, off) => `<span class="rng"><button type="button" data-nudge="-1" aria-label="${label}，少一格" ${off ? 'disabled' : ''}>−</button><input type="range" id="${id}" min="${min}" max="${max}" step="${step}" value="${v}" aria-label="${label}" ${off ? 'disabled' : ''}><button type="button" data-nudge="1" aria-label="${label}，多一格" ${off ? 'disabled' : ''}>＋</button></span>`;
const wireRange = r => $$('[data-nudge]', r).forEach(b => b.onclick = () => { const e = $('input', b.parentNode); b.dataset.nudge > 0 ? e.stepUp() : e.stepDown(); e.oninput(); });
/* 拉一個數字。zones：[[下限, 上限, 分類], …]，回傳 {v, cls} */
const slide = o => wait(done => { const t0 = Date.now(), fmt = v => `${o.dp ? v.toFixed(o.dp) : v}${o.unit || ''}`; panel(`${o.ctx0 ? `<p>${o.ctx0}</p>` : ''}${o.fig || ''}<p class="q">${o.q}</p><output class="big" id="sv" for="sl">拉一下</output>${range('sl', o.min, o.max, o.step, o.start ?? (o.min + o.max) / 2, esc(o.q))}<div class="ends"><span>${fmt(o.min)}</span><span>${fmt(o.max)}</span></div>${o.calc ? CALC : ''}<button type="button" class="btn" id="ok" disabled>${o.lock || '鎖定'}</button>`, 'focus'); wireCalc();
  wireRange(app); const s = $('#sl'), show = () => { $('#sv').textContent = fmt(+s.value); $('#ok').disabled = false; }; s.oninput = show; s.onclick = show;
  $('#ok').onclick = () => { const v = +s.value, cls = (o.zones.find(z => v >= z[0] && v <= z[1]) || [, , 'other'])[2], w = o.zones.filter(z => z[2] === 'ok').reduce((a, z) => a + z[1] - z[0], 0); record({ g: Math.max(.05, w / (o.max - o.min)), ...o }, cls === 'ok', v, cls, (Date.now() - t0) / 1000); done({ v, cls }); }; });

/* ── 小計算機：只認數字、+ − × ÷、√、次方（^）和括號 ── */
function calc(src) { const s = src.replace(/[０-９．]/g, c => String.fromCharCode(c.charCodeAt(0) - 65248)).replace(/[×xX＊]/g, '*').replace(/[÷／]/g, '/').replace(/[−–－]/g, '-').replace(/＋/g, '+').replace(/（/g, '(').replace(/）/g, ')').replace(/＾/g, '^').replace(/[,，\s=＝]/g, ''); let i = 0;
  const atom = () => { if (s[i] === '-') { i++; return -atom(); } if (s[i] === '√') { i++; return Math.sqrt(atom()); } if (s[i] === '(') { i++; const v = sum(); if (s[i++] !== ')') throw 0; return v; } const m = /^\d*\.?\d+|^\d+\.?/.exec(s.slice(i)); if (!m) throw 0; i += m[0].length; return +m[0]; };
  const pow = () => { const v = atom(); if (s[i] !== '^') return v; i++; return Math.pow(v, pow()); };
  const mul = () => { let v = pow(); while (s[i] === '*' || s[i] === '/') v = s[i++] === '*' ? v * pow() : v / pow(); return v; };
  const sum = () => { let v = mul(); while (s[i] === '+' || s[i] === '-') v = s[i++] === '+' ? v + mul() : v - mul(); return v; };
  if (!s) return null; try { const v = sum(); return i === s.length && isFinite(v) ? v : null; } catch (e) { return null; } }
const CALC = '<details class="calc"><summary>計算機</summary><div><label class="vh" for="cx">算式</label><input id="cx" inputmode="text" autocomplete="off" placeholder="例如 5 × √(9 ÷ 10)"><button type="button" id="cr" aria-label="加入根號">√</button><button type="button" id="cp" aria-label="加入次方">^</button><output id="co" for="cx"></output></div></details>';
const wireCalc = () => { const x = $('#cx'); if (!x) return; const go = () => { const v = calc(x.value); $('#co').textContent = v === null ? '' : '＝ ' + (+v.toPrecision(6)).toLocaleString('en', { maximumFractionDigits: 6 }); }; x.oninput = go; $('#cr').onclick = () => { x.value += '√('; x.focus(); go(); }; $('#cp').onclick = () => { x.value += '^'; x.focus(); go(); }; };

/* ── 小視窗 ── */
const openDlg = h => { din.innerHTML = h + '<button type="button" class="btn sec" id="cl">關閉</button>'; $('#cl').onclick = () => dlg.close(); if (!dlg.open) dlg.showModal(); dlg.scrollTop = 0; };
/* 案件簿：證物，加上工具卡。點開哪一張卡，才記那張的學習點「剛看過」（隔天的證明從這時候重新數） */
$('#b-card').onclick = () => { $('#b-card').classList.remove('new'); const ids = (S.cards || []).filter(id => CARDS[id]), L = S.book || [], row = x => `<li>${esc(x.t)}</li>`, run = L.filter(x => x.kind === 'run').slice(-6);
  openDlg(`<h2>案件簿</h2>${mem('bet').cls === 'other' ? '' : `<p>洗碗：貓 ${tally().you} 次，你 ${tally().cat} 次。</p>`}<p class="lead">${S.mem['c6.me'] ? '貓從頭到尾都醒著。' : '貓說：「關著的時候，我又醒又睡。」是假的，還缺證據。'}</p>${L.some(x => !x.kind) ? `<h3>證物</h3><ul class="ev">${L.filter(x => !x.kind).map(row).join('')}</ul>` : ''}${run.length ? `<h3>你量到的</h3><ul class="ev">${run.map(row).join('')}</ul>` : ''}<h3>工具卡</h3>${ids.length ? ids.map(id => `<details class="cd" data-id="${id}"><summary>${CARDS[id].name}</summary>${CARDS[id].lines.map(l => `<p>${l}</p>`).join('')}</details>`).join('') + '<p class="small">今天翻過的卡，隔一天才能拿它的證明。</p>' : '<p>還沒有。拿到的卡都會放在這裡。</p>'}`);
  $$('.cd', din).forEach(d => d.ontoggle = () => { if (d.open && !d.seen) { d.seen = 1; (CARDS[d.dataset.id].lp || []).forEach(lp => P.rec({ lp, kind: 'demo', item: 'reread:' + d.dataset.id })); } }); };
