/* 量子館的共用函式：狀態、畫面、對話、先猜。七章的故事在 ch/，動手工具在 bench.js，算數在 sim.js。
   學會了沒只看護照（shared/passport.js）；這裡的 S 只存故事走到哪。 */
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const KEY = 'nous.fab.quantum.v1', app = $('#app'), dlg = $('#dlg'), din = $('#dlg-in');
const P = NOUS_PASSPORT.open(window.localStorage), LM = NOUS_LEARNER;
/* ch 每章走到第幾幕、fin 走完的日期、mem 貓記得的事、ev 玩的過程（給內測看） */
const fresh = () => ({ v: 1, node: 'title', ch: {}, fin: {}, mem: {}, days: [], act: 0, ev: [] });
let S; try { S = JSON.parse(localStorage.getItem(KEY)); } catch (e) {} if (!S || S.v !== 1) S = fresh();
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
function stage(art, cls = '') { app.className = cls; app.innerHTML = (art ? `<div class="scene" aria-hidden="true">${art}</div>` : '') + '<div id="panel"></div>'; const s = $('.scene'); if (s) s.onclick = () => $('.box#next')?.click(); }
function panel(html, cls = '') { const first = !drawn; drawn = Date.now(); const p = $('#panel'); p.className = cls; p.innerHTML = `<div class="in" tabindex="-1">${html}</div>`; if (scrollY > 60) scrollTo(0, 0); if (!first) (p.querySelector('.box#next') || p.firstChild).focus({ preventScroll: true }); return p; }   // 換畫面後焦點跟過來，讀屏才會唸，鍵盤才接得下去
const bring = el => el?.scrollIntoView({ block: 'nearest', behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
/* 誰在說話：'*' 是字幕，其他是貓；貓的心情寫在冒號後面，例如 '貓:哼' */
const boxHTML = (who, t, go) => { const cap = who === '*', tag = go ? 'button type="button" id="next"' : 'div'; return `<${tag} class="box ${cap ? 'cap' : ''}">${cap ? '' : `<span class="face">${catFace(who.split(':')[1])}</span>`}<span><p>${t}</p></span>${go ? '<span class="go">繼續 ▸</span>' : ''}</${go ? 'button' : 'div'}>`; };
const say = (who, t) => wait(done => { panel(boxHTML(who, t, 1)); $('#next').onclick = () => done(); });
const cat = (...ts) => ts.reduce((p, t) => p.then(() => Array.isArray(t) ? say('貓:' + t[0], t[1]) : say('貓', t)), Promise.resolve());
const cap = (...ts) => ts.reduce((p, t) => p.then(() => say('*', t)), Promise.resolve());
const press = (html, label = '繼續', cls = '') => wait(done => { panel(html + `<button type="button" class="btn" id="next">${label}</button>`, cls); $('#next').onclick = () => done(); });
const choose = (html, opts, cls = '') => wait(done => { const p = panel(html + opts.map((o, i) => `<button type="button" class="btn ${i ? 'sec' : ''}" data-i="${i}">${o}</button>`).join(''), cls); $$('[data-i]', p).forEach(b => b.onclick = () => done(+b.dataset.i)); });
/* 工具卡：收進「工具卡」清單，隨時翻得到；lp 是這張卡教的學習點 */
const CARDS = {};
const cardHTML = c => `<div class="card"><h2>${c.name}</h2>${c.fig ? FIG[c.fig]() : ''}${c.lines.map(l => `<p>${l}</p>`).join('')}</div>`;
async function card(id, o = {}) { const c = CARDS[id]; for (const lp of c.lp || []) P.rec({ lp, kind: 'teach', item: 'card:' + id }); if (!(S.cards ||= []).includes(id)) S.cards.push(id); save(); log({ ev: 'card', id }); $('#b-card').classList.add('new'); await press(cardHTML(c) + (o.calc ? CALC : ''), o.label || '懂了'); }

/* ── 先猜 ── 按「鎖定」之前不能動手，鎖定後不能改。第一次、不提示才記進護照 */
const taught = lp => P.led.some(e => e.lp === lp && e.kind === 'teach');
const firstTime = item => !P.led.some(e => e.item === item);
const G = {}; let redo = false;   // G 這次猜的；redo 補救：回去再做一次，不計分
function record(o, ok, val, cls, sec) { cls = cls || (ok ? 'ok' : 'other'); G[o.item] = { v: val, cls }; log({ ev: 'guess', item: o.item, kind: o.kind, val, ok, cls, redo }); if (redo) return; if (!S.mem[o.item]) { S.mem[o.item] = { v: val, cls }; save(); } if (!o.lp || !firstTime(o.item)) return; P.rec({ lp: o.lp, kind: o.kind, item: o.item, ctx: o.ctx || o.item, lv: o.lv || '中', g: o.g, ok, hint: 0, try: 1, sec, est: o.est || 20, cls }); }
/* 選一個。回傳選了第幾個；選項照原本的順序放，需要輪換的題目自己給 */
const pick = o => wait(done => { const t0 = Date.now(); let v = null; const p = panel(`${o.ctx0 ? `<p>${o.ctx0}</p>` : ''}${o.fig || ''}<p class="q">${o.q}</p><div class="reply" role="group" aria-label="選一個">${o.opts.map((x, i) => `<button type="button" class="opt" data-i="${i}" aria-pressed="false">${x}</button>`).join('')}</div>${o.calc ? CALC : ''}<button type="button" class="btn" id="ok" disabled>${o.lock || '鎖定'}</button>`, 'focus'); wireCalc();
  $$('[data-i]', p).forEach(b => b.onclick = () => { v = +b.dataset.i; $$('[data-i]', p).forEach(x => { x.classList.toggle('sel', x === b); x.setAttribute('aria-pressed', x === b); }); $('#ok').disabled = false; });
  $('#ok').onclick = () => { record({ g: 1 / o.opts.length, ...o }, o.ans === undefined ? null : v === o.ans, o.opts[v], o.cls?.[v], (Date.now() - t0) / 1000); done(v); }; });
/* 滑桿加兩顆微調鈕：手機上拉不準，一格一格調 */
const range = (id, min, max, step, v, label, off) => `<span class="rng"><button type="button" data-nudge="-1" aria-label="${label}，少一格" ${off ? 'disabled' : ''}>−</button><input type="range" id="${id}" min="${min}" max="${max}" step="${step}" value="${v}" aria-label="${label}" ${off ? 'disabled' : ''}><button type="button" data-nudge="1" aria-label="${label}，多一格" ${off ? 'disabled' : ''}>＋</button></span>`;
const wireRange = r => $$('[data-nudge]', r).forEach(b => b.onclick = () => { const e = $('input', b.parentNode); b.dataset.nudge > 0 ? e.stepUp() : e.stepDown(); e.oninput(); });
/* 拉一個數字。zones：[[下限, 上限, 分類], …]，回傳 {v, cls} */
const slide = o => wait(done => { const t0 = Date.now(), fmt = v => `${o.dp ? v.toFixed(o.dp) : v}${o.unit || ''}`; panel(`${o.ctx0 ? `<p>${o.ctx0}</p>` : ''}${o.fig || ''}<p class="q">${o.q}</p><output class="big" id="sv" for="sl">拉一下</output>${range('sl', o.min, o.max, o.step, o.start ?? (o.min + o.max) / 2, esc(o.q))}<div class="ends"><span>${fmt(o.min)}</span><span>${fmt(o.max)}</span></div>${o.calc ? CALC : ''}<button type="button" class="btn" id="ok" disabled>${o.lock || '鎖定'}</button>`, 'focus'); wireCalc();
  wireRange(app); const s = $('#sl'), show = () => { $('#sv').textContent = fmt(+s.value); $('#ok').disabled = false; }; s.oninput = show; s.onclick = show;
  $('#ok').onclick = () => { const v = +s.value, cls = (o.zones.find(z => v >= z[0] && v <= z[1]) || [, , 'other'])[2], w = o.zones.filter(z => z[2] === 'ok').reduce((a, z) => a + z[1] - z[0], 0); record({ g: Math.max(.05, w / (o.max - o.min)), ...o }, cls === 'ok', v, cls, (Date.now() - t0) / 1000); done({ v, cls }); }; });

/* ── 小計算機：只認數字、+ − × ÷、√ 和括號 ── */
function calc(src) { const s = src.replace(/[０-９．]/g, c => String.fromCharCode(c.charCodeAt(0) - 65248)).replace(/[×xX＊]/g, '*').replace(/[÷／]/g, '/').replace(/[−–－]/g, '-').replace(/＋/g, '+').replace(/（/g, '(').replace(/）/g, ')').replace(/[,，\s=＝]/g, ''); let i = 0;
  const atom = () => { if (s[i] === '-') { i++; return -atom(); } if (s[i] === '√') { i++; return Math.sqrt(atom()); } if (s[i] === '(') { i++; const v = sum(); if (s[i++] !== ')') throw 0; return v; } const m = /^\d*\.?\d+|^\d+\.?/.exec(s.slice(i)); if (!m) throw 0; i += m[0].length; return +m[0]; };
  const mul = () => { let v = atom(); while (s[i] === '*' || s[i] === '/') v = s[i++] === '*' ? v * atom() : v / atom(); return v; };
  const sum = () => { let v = mul(); while (s[i] === '+' || s[i] === '-') v = s[i++] === '+' ? v + mul() : v - mul(); return v; };
  if (!s) return null; try { const v = sum(); return i === s.length && isFinite(v) ? v : null; } catch (e) { return null; } }
const CALC = '<details class="calc"><summary>計算機</summary><div><label class="vh" for="cx">算式</label><input id="cx" inputmode="text" autocomplete="off" placeholder="例如 5 × √(9 ÷ 10)"><button type="button" id="cr" aria-label="加入根號">√</button><output id="co" for="cx"></output></div></details>';
const wireCalc = () => { const x = $('#cx'); if (!x) return; const go = () => { const v = calc(x.value); $('#co').textContent = v === null ? '' : '＝ ' + (+v.toPrecision(6)).toLocaleString('en', { maximumFractionDigits: 6 }); }; x.oninput = go; $('#cr').onclick = () => { x.value += '√('; x.focus(); go(); }; };

/* ── 說給貓聽 ── 貓說一個條件和一個預言；玩家先預測，再示範。
   判定只看兩件事：條件有沒有照做、結果有沒有和預言相反。看過提示就不記成會。
   o：{ g 預測的猜中率, say:[…], conds:[[文字, 檢查(工作台狀態)]…], bet:預言, predict:()=>Promise<bool|null>, bench:(el, 回報)=>工作台, broke:結果=>bool, win:[…], tip } */
async function catTest(o) {
  await cat(...o.say); const guessed = await o.predict(), item = o.item + '.demo', t0 = Date.now(); let hint = 0, miss = 0, done1 = false, first = null;
  await wait(done => {
    const p = panel(`<div class="claim"><p><b>條件</b></p><ul>${o.conds.map((c, i) => `<li data-c="${i}">${c[0]}</li>`).join('')}</ul><p><b>貓的預言</b>${o.bet}</p></div><div id="bench"></div><div id="fb" aria-live="polite"></div>`, 'wide');
    const tick = st => o.conds.map((c, i) => { const ok = !!c[1](st); $(`[data-c="${i}"]`, p).classList.toggle('on', ok); return ok; });
    const fb = (h, end) => { $('#fb').innerHTML = h; if (end) $('#next').onclick = () => done(); bring($('#fb').lastElementChild); };
    o.bench($('#bench'), { change: tick, result: (st, r) => { if (done1) return; const okAll = tick(st).every(Boolean), broke = okAll && o.broke(r, st);
      if (first === null && okAll) first = broke; log({ ev: 'demo', item, ok: broke, conds: okAll });
      if (broke) { done1 = true; if (!redo && firstTime(item)) P.rec({ lp: o.lp, kind: taught(o.lp) ? 'cat' : 'guess', item, ctx: item, lv: '中', g: o.g || 1 / 3, ok: guessed !== false, hint, try: 1, sec: (Date.now() - t0) / 1000, est: 30 }); return fb(`${boxHTML('貓:' + (o.face || '服'), o.win[0])}<button type="button" class="btn" id="next">繼續</button>`, 1); }
      miss++; const li = $$('.claim li:not(.on)', p); li.forEach(x => { x.classList.remove('off'); void x.offsetWidth; x.classList.add('off'); });
      fb(boxHTML('貓', okAll ? (o.same || '跟我說的一樣啊。') : '你沒照我說的做。') + (miss > 1 && !hint ? '<button type="button" class="btn sec" id="tip">要提示嗎？</button>' : hint ? `<p class="fb">${o.tip}</p>` : ''));
      if ($('#tip')) $('#tip').onclick = () => { hint = 1; P.rec({ lp: o.lp, kind: 'hint', item: o.item + '.tip' }); fb(`<p class="fb">${o.tip}</p>`); }; } }); });
  await cat(...o.win.slice(1)); return first;
}

/* ── 小視窗 ── */
const openDlg = h => { din.innerHTML = h + '<button type="button" class="btn sec" id="cl">關閉</button>'; $('#cl').onclick = () => dlg.close(); if (!dlg.open) dlg.showModal(); dlg.scrollTop = 0; };
/* 工具卡清單：點開哪一張，才記那張的學習點「剛看過」（隔天的證明從這時候重新數） */
$('#b-card').onclick = () => { $('#b-card').classList.remove('new'); const ids = S.cards || []; openDlg(`<h2>工具卡</h2>${ids.length ? ids.map(id => `<details class="cd" data-id="${id}"><summary>${CARDS[id].name}</summary>${CARDS[id].lines.map(l => `<p>${l}</p>`).join('')}</details>`).join('') + '<p class="small">今天翻過的卡，隔一天才能拿它的證明。</p>' : '<p>還沒有。拿到的卡都會放在這裡。</p>'}`);
  $$('.cd', din).forEach(d => d.ontoggle = () => { if (d.open && !d.seen) { d.seen = 1; (CARDS[d.dataset.id].lp || []).forEach(lp => P.rec({ lp, kind: 'demo', item: 'reread:' + d.dataset.id })); } }); };
