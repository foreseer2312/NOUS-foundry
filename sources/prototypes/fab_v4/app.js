/* 序章 Go To Fab：流程。每個節點是一段 async 腳本；重新整理會回到目前節點的開頭。 */
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const KEY = 'nous.fab.v4.prologue', app = $('#app'), dlg = $('#dlg'), din = $('#dlg-in');
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const fresh = () => ({ v: 2, node: 'film', door: '', f: {}, sig: [], clue: {}, bet: {}, bag: [], done: {}, m: {}, ways: [], ev: [], act: 0, day: today(), shift: 0, stops: 0, rest: 0 });
const today = () => new Date().toLocaleDateString('sv');
const now = () => { const d = new Date(Date.now() + S.shift * 864e5); return d.toLocaleDateString('sv'); };
let S; try { S = JSON.parse(localStorage.getItem(KEY)); } catch (e) {} if (S && S.v === 1) { const d = S.done; ['certA', 'certB', 'tryA', 'tryB'].forEach(k => delete d[k]); S = { ...S, v: 2, bet: {}, clue: {}, mid: null, node: /^(lp:|rep:|map$)/.test(S.node) ? S.node : d.A || d.B ? 'stop' : 'film' }; }   // 舊版序章的進度換成新版；工作站的紀錄都留著
if (!S || S.v !== 2) S = fresh();
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} };
const log = o => { S.ev.push({ t: new Date().toISOString(), node: S.node, act: Math.round(S.act), ...o }); if (S.ev.length > 2500) S.ev.shift(); save(); };
/* 實際在玩的時間：畫面開著、60 秒內有動作才算 */
let seen = Date.now(); ['pointerdown', 'keydown', 'input'].forEach(e => addEventListener(e, () => { seen = Date.now(); }, true));
setInterval(() => { if (!document.hidden && Date.now() - seen < 60000) { S.act += 5; save(); } }, 5000);
const like = (k, n = 1) => { S.f[k] = (S.f[k] || 0) + n; };
const toast = t => { const e = $('#toast'); e.textContent = t; e.classList.add('on'); clearTimeout(toast.h); toast.h = setTimeout(() => e.classList.remove('on'), 2200); };
const gain = (kind, name) => { if (!S.bag.includes(name)) { S.bag.push(name); $('#b-log').classList.add('new'); toast(kind === '金環' ? `拿到${name}` : `${kind}：${name}`); save(); } };

const WHO = { guang: '阿光', shen: '沈課長', kui: '小葵', k: '老 K', yan: '炎叔' };
const PIC = { locker: '更衣室', bay: '黃光區與曝光機', mask: '阿光的光罩工作台', drawer: '老 K 打開的抽屜', test: '測試區', report: '會議室', wall: '一道高牆', dunes: '白沙熔原，遠方有一座塔', forge: '煉沙的爐子', canyon: '峽谷邊，一座搭到一半的橋', gate: '晶圓城的城門', doors: '兩扇門' };
const ST = [['mat', '入門：從沙子到晶圓'], ['digital', '數位 IC 設計工程師'], ['analog', '類比 IC 設計工程師'], ['device', '元件工程師'], ['litho', '製程工程師（微影）'], ['integ', '製程整合工程師'], ['equip', '設備工程師'], ['pack', '封裝工程師'], ['test', '測試工程師']];
const top2 = () => ST.map(s => s[0]).filter(k => S.f[k]).sort((a, b) => S.f[b] - S.f[a]).slice(0, 2);

/* ── 畫面 ── */
let pic = null, run = 0;
function stage(p) { pic = p; app.className = p ? 'wide' : ''; app.innerHTML = (p ? `<div class="scene"><img src="img/${p}.webp" alt="${PIC[p]}"></div>` : '') + '<div class="panel" id="panel"></div>'; }
function panel(html, plain) { const p = $('#panel'); p.className = 'panel' + (plain ? ' plain' : ''); p.innerHTML = `<div class="in">${html}</div>`; if (scrollY > 60) scrollTo(0, 0); return p; }
/* 所有等待都綁在這一輪；跳到別的節點後，舊的等待不再回應 */
const wait = f => { const id = run; return new Promise(r => f(v => { if (id === run) r(v); })); };
const boxed = (who, t, go) => who ? `<${go ? 'button type="button"' : 'div'} class="box" ${go ? 'id="next"' : ''}><img src="img/c_${who}.webp" alt=""><span><span class="nm">${WHO[who]}</span><p>${t}</p></span>${go ? '<span class="go">繼續 ▸</span>' : ''}</${go ? 'button' : 'div'}>` : `<${go ? 'button type="button"' : 'div'} class="box nar" ${go ? 'id="next"' : ''}><p>${t}</p>${go ? '<span class="go">繼續 ▸</span>' : ''}</${go ? 'button' : 'div'}>`;
const say = (who, t, opts, extra = '') => wait(done => { $('.scene')?.classList.remove('low'); const p = panel(boxed(who, t, !opts) + extra + (opts ? `<div class="reply">${opts.map((o, i) => `<button type="button" class="opt" data-i="${i}">${o}</button>`).join('')}</div>` : ''));
  if (opts) $$('.opt', p).forEach(b => b.onclick = () => { log({ ev: 'reply', to: t, pick: opts[b.dataset.i] }); done(+b.dataset.i); }); else $('#next').onclick = () => done(); });
const press = (html, label = '繼續', plain) => wait(done => { panel(html + `<button type="button" class="btn" id="next">${label}</button>`, plain); $('#next').onclick = () => done(); });
/* 猜和操作同一頁：先猜，再解鎖互動，回饋留在原頁 */
const trial = (id, o = {}) => wait(done => { const it = ITEMS[id], t0 = Date.now(), pick = it.lab === 'focus'; $('.scene')?.classList.toggle('low', !!it.lab || it.use === 'bet'); let api, res;
  const opts = pick ? '' : `<div class="reply">${it.opts.map((x, i) => `<button type="button" class="opt" data-i="${i}">${x}</button>`).join('')}</div>`;
  const p = panel((it.pre ? boxed(it.who, it.pre) + `<p class="q">${it.q}</p>` : it.who ? boxed(it.who, it.q) : `<p class="q">${it.q}</p>`) + (it.lab === 'piles' ? `<div id="lab"></div>${opts}` : opts + '<div id="lab"></div>') + '<div id="fb" aria-live="polite"></div>');
  const end = () => { const hit = res === it.ans, w = it.use === 'bet' ? `<b>記下來了。</b>${o.bet}` : hit ? it.okx || `猜對了。${it.why}` : it.nox || `和你猜的不一樣。${it.why}`; if (it.lab) log({ ev: 'lab', name: it.lab });
    $('#fb').innerHTML = `${o.fig || ''}<div class="fb ok">${w}</div>${o.tail || ''}<button type="button" class="btn" id="next">${o.next || '繼續'}</button>${o.rem ? '<div id="rm"><button type="button" class="btn sec" id="rmb">提醒我回來看</button></div>' : ''}`; if (o.rem) $('#rmb').onclick = () => { $('#rm').innerHTML = remind(o.rem); wireRemind(); }; if (o.draw) LABS[o.draw]($('#fig'), () => {}); $('#next').onclick = () => done(res); $('#next').scrollIntoView({ block: 'nearest', behavior: 'smooth' }); };
  if (pick || it.lab === 'piles') api = LABS[it.lab]($('#lab'), end);
  const B = $$('[data-i]', p); B.forEach(b => b.onclick = () => { res = +b.dataset.i; B.forEach(x => { x.disabled = true; }); b.classList.add('sel'); if (it.lab) B.forEach(x => { if (x !== b && !x.matches('.pk')) x.hidden = true; });
    log({ ev: 'answer', id, lp: it.lp, quad: it.quad, use: it.use, try: 1, ok: res === it.ans, ans: it.opts[res], mis: it.mis?.[res] || null, hints: 0, sec: Math.round((Date.now() - t0) / 1000) });
    if (it.use === 'bet') { S.bet[id] = res; S.bd = { ...S.bd, [o.rem]: now() }; save(); return end(); } if (!it.lab) { B[it.ans].classList.add('ok'); return end(); } if (api) api.unlock(); else LABS[it.lab]($('#lab'), end); $('#lab').scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }); });
/* 同一個人問、選錯會演出後果，再回來選 */
const probe = async (who, t, opts, back) => { let left = opts.map((_, i) => i); for (;;) { const r = left[await say(who, t, left.map(i => opts[i]))]; if (!back[r]) return r; await say(...back[r]); left = left.filter(i => i !== r); } };

/* 小計算機：只認數字、+ − × ÷ 和括號 */
function calc(src) { const s = src.replace(/[０-９．]/g, c => String.fromCharCode(c.charCodeAt(0) - 65248)).replace(/[×xX＊]/g, '*').replace(/[÷／]/g, '/').replace(/[−–－]/g, '-').replace(/＋/g, '+').replace(/（/g, '(').replace(/）/g, ')').replace(/[,，\s=＝]/g, ''); let i = 0;
  const atom = () => { if (s[i] === '-') { i++; return -atom(); } if (s[i] === '(') { i++; const v = sum(); if (s[i++] !== ')') throw 0; return v; } const m = /^\d*\.?\d+|^\d+\.?/.exec(s.slice(i)); if (!m) throw 0; i += m[0].length; return +m[0]; };
  const mul = () => { let v = atom(); while (s[i] === '*' || s[i] === '/') v = s[i++] === '*' ? v * atom() : v / atom(); return v; };
  const sum = () => { let v = mul(); while (s[i] === '+' || s[i] === '-') v = s[i++] === '+' ? v + mul() : v - mul(); return v; };
  if (!s) return null; try { const v = sum(); return i === s.length && isFinite(v) ? v : null; } catch (e) { return null; } }
const CALC = '<div class="calc"><label for="cx">計算機</label><input id="cx" inputmode="text" autocomplete="off" placeholder="例如 12 × 3 ÷ 4"><output id="co" for="cx"></output></div>';
const wireCalc = () => { const x = $('#cx'); if (x) x.oninput = () => { const v = calc(x.value); $('#co').textContent = v === null ? '' : '＝ ' + (+v.toPrecision(6)).toLocaleString('en', { maximumFractionDigits: 6 }); }; };
const num = t => calc(String(t).replace(/個\s*9\s*$/, '').replace(/nm|倍|%|％|個/g, ''));
const near = (v, a, tol) => v !== null && Math.abs(v - a) <= Math.max(Math.abs(a) * tol, 1e-9);

/* ── 出題 ── */
const KIND = { predict: '先猜', practice: '一起算', start: '自己來', proof: '驗收' };
async function ask(id, o = {}) {
  const it = ITEMS[id], t0 = Date.now(), isN = it.type !== 'pick', solo = it.use === 'start' || it.use === 'proof'; let tries = 0, hints = 0, first = null, res = { ok: false };
  if (isN || o.plain) stage(null); const kind = it.use === 'practice' && it.quad === 'Q4' ? '換你做' : KIND[it.use];
  const rec = (ok, ans, mis) => { tries++; if (first === null) first = ok; log({ ev: 'answer', id, lp: it.lp, quad: it.quad, use: it.use, try: tries, ok, ans, mis: mis || null, hints, sec: Math.round((Date.now() - t0) / 1000) }); };
  await wait(done => {
    const p = panel(`${o.pre || ''}<span class="kind ${solo ? 'solo' : ''}">${o.kind || kind}</span>${it.ctx ? `<p class="ctx">${it.ctx}</p>` : ''}<p class="q">${it.q}</p>
      ${isN ? `<form id="f" autocomplete="off"><div class="num"><input id="n" inputmode="decimal" aria-label="你的答案，單位 ${it.unit}" placeholder="你的答案"><label for="n">${it.unit}</label></div>${it.type === 'dnum' ? `<div class="two">${it.opts.map((x, i) => `<button type="button" class="opt" aria-pressed="false" data-i="${i}">${x}</button>`).join('')}</div>` : ''}<button class="btn" id="ok" disabled>${it.use === 'proof' ? '送出' : '看看對不對'}</button></form>` : `<div class="reply">${it.opts.map((x, i) => `<button type="button" class="opt" data-i="${i}">${x}</button>`).join('')}</div>`}
      <div id="fb" aria-live="polite"></div>${o.more ? `<button type="button" class="lnk" id="mo">${o.more}</button>` : ''}${isN ? CALC : ''}${solo ? `<p class="small">${it.use === 'proof' ? '驗收不給提示。兩題都對，才拿得到證明。' : '這題不給提示，照你現在會的做。'}</p>` : ''}`, isN || o.plain);
    wireCalc(); const fb = $('#fb'); if ($('#mo')) $('#mo').onclick = () => { res.more = 1; done(); };
    const end = (cls, t, label = o.next || '繼續') => { if ($('#mo')) $('#mo').hidden = true; fb.innerHTML = `${t ? `<div class="fb ${cls}">${t}</div>` : ''}<button type="button" class="btn" id="next">${label}</button>`; $('#next').onclick = () => done(); $('#next').scrollIntoView({ block: 'nearest' }); };
    const hint = () => { const h = it.hints?.[Math.min(hints, 1)]; hints++; return h; };
    if (!isN) $$('.reply .opt', p).forEach(b => b.onclick = () => { const i = +b.dataset.i, ok = i === it.ans; res.pick = i; rec(ok, it.opts[i], it.mis?.[i]);
      if (ok || it.use === 'predict') { $$('.reply .opt', p).forEach((x, j) => { x.disabled = true; if (j === it.ans) x.classList.add('ok'); }); if (!ok) b.classList.add('sel'); res.ok = first; return end('ok', `<b>${ok ? (it.use === 'predict' ? '猜對了。' : '就是這個。') : '答案有點意外。'}</b>${it.why}`); }
      b.classList.add('no'); b.disabled = true; fb.innerHTML = `<div class="fb hint">${it.against?.[i] || hint()} 再選一次。</div>`; });
    else { const f = $('#f'), n = $('#n'); let j = null; const chk = () => { $('#ok').disabled = num(n.value) === null || (it.type === 'dnum' && j === null); }; n.oninput = chk;
      $$('.two .opt', f).forEach(b => b.onclick = () => { j = +b.dataset.i; $$('.two .opt', f).forEach(x => { x.classList.toggle('sel', x === b); x.setAttribute('aria-pressed', x === b); }); chk(); });
      f.onsubmit = e => { e.preventDefault(); if ($('#ok')?.disabled !== false) return; const v = num(n.value), a = it.calc(it.data), nOk = near(v, a, it.tol), jOk = it.type !== 'dnum' || j === it.judge(it.data), ok = nOk && jOk;
        const trap = Object.entries(it.traps || {}).find(([k]) => near(v, +k, .01)); rec(ok, it.type === 'dnum' ? `${v}／${it.opts[j]}` : v, ok ? null : trap?.[1] || (nOk ? '判斷' : '算錯')); res.ok = first;
        const lock = () => { $$('input,button', f).forEach(x => x.disabled = true); $('#ok').remove(); $('.calc').remove(); };
        if (it.use === 'proof') { lock(); return end('', '', o.last ? '看結果' : '下一題'); }
        if (ok) { lock(); return end('ok', `<b>${solo && first ? '自己算出來了。' : '對了。'}</b>${it.why}`); }
        if (!it.hints || tries > 2) { lock(); if (it.type === 'dnum') $$('.two .opt', f)[it.judge(it.data)].classList.add('ok'); return end('hint', `<b>${nOk ? '數字算對了，再看一次判斷。' : it.type === 'dnum' && jOk ? '判斷的方向對，數字再看一次。' : '一起看一次。'}</b>${it.why}`); }
        fb.innerHTML = `<div class="fb hint"><b>還差一點</b>${hint()}</div>`; n.focus(); n.select(); }; }
  });
  log({ ev: 'item_done', id, first, tries, hints, sec: Math.round((Date.now() - t0) / 1000) }); res.first = first; return res;
}

/* 判斷＋理由、排序、每項三選一、放工具：都是一次作答、不提示 */
async function sheet(id, o = {}) {
  const it = ITEMS[id], t0 = Date.now(), T = ITEMS.b_forge.tools; let v = it.type === 'tier' ? [null, null] : it.type === 'each' ? it.rows.map(() => null) : [], ok = false; stage(null);
  const full = () => it.type === 'rank' ? v.length === it.rows.length : it.type === 'pack' ? v.length > 0 : v.every(x => x !== null);
  const right = () => it.type === 'tier' ? v[0] === it.ans && v[1] === it.rans : it.type === 'pack' ? [...v].sort().join('') === it.set : v.every((x, i) => x === it.ans[i]);
  const said = () => it.type === 'tier' ? `${it.opts[v[0]]}／${it.reasons[v[1]]}` : it.type === 'rank' ? v.map(i => it.rows[i][0]).join('') : it.type === 'each' ? v.map(i => it.opts[i]).join('') : v.join('');
  const btn = (x, a, on) => `<button type="button" class="opt ${on ? 'sel' : ''}" aria-pressed="${!!on}" data-a="${a}">${x}</button>`;
  const body = () => it.type === 'tier' ? `<div class="two">${it.opts.map((x, i) => btn(x, `0-${i}`, v[0] === i)).join('')}</div><p class="ctx">因為</p><div class="reply">${it.reasons.map((x, i) => btn(x, `1-${i}`, v[1] === i)).join('')}</div>`
    : it.type === 'each' ? it.rows.map((x, r) => `<div class="tri3"><p>${x}</p><div>${it.opts.map((y, i) => btn(y, `${r}-${i}`, v[r] === i)).join('')}</div></div>`).join('')
    : it.type === 'rank' ? `<p class="small">照順序點。再點一次可以拿掉。${it.note || ''}</p><div class="reply">${it.rows.map((x, i) => { const n = v.indexOf(i); return `<button type="button" class="opt rk ${n < 0 ? '' : 'sel'}" data-a="0-${i}"><i>${n < 0 ? '' : n + 1}</i><span>${x}</span></button>`; }).join('')}</div>`
    : `<div class="slots"><div class="slot fix" style="display:grid;place-items:center;text-align:center">粗矽<br>${it.base} 個 9</div>${[0, 1, 2].map(i => `<button type="button" class="slot ${v[i] ? 'on' : ''}" data-a="x-${i}" ${v[i] ? `aria-label="拿掉${T[v[i]].name}"` : 'disabled'}>${v[i] ? T[v[i]].name + '<br>✕' : i + 1}</button>`).join('')}</div><div class="tools">${Object.entries(T).map(([k, x]) => `<button type="button" class="tool" data-a="t-${k}" ${v.length > 2 ? 'disabled' : ''}><b>${x.name}</b><span>${x.tip}</span></button>`).join('')}</div>`;
  const r = await wait(done => { const p = panel(`<span class="kind solo">${KIND[it.use]}</span>${it.ctx ? `<p>${it.ctx}</p>` : ''}<p class="q">${it.q}</p><div id="bd"></div><button type="button" class="btn" id="ok" disabled>${it.use === 'proof' ? '送出' : '就這樣'}</button><div id="fb" aria-live="polite"></div><p class="small" id="sn">${it.use === 'proof' ? '驗收不給提示。兩題都對，才拿得到證明。' : '這題不給提示，照你現在會的做。'}</p>`, 1);
    const draw = () => { $('#bd').innerHTML = body(); $('#ok').disabled = !full(); $$('[data-a]', p).forEach(b => b.onclick = () => { const [a, c] = b.dataset.a.split('-');
      if (it.type === 'rank') { const n = v.indexOf(+c); n < 0 ? v.push(+c) : v.splice(n, 1); } else if (a === 't') v.push(c); else if (a === 'x') v.splice(+c, 1); else v[+a] = +c; draw(); }); };
    draw(); $('#ok').onclick = () => { ok = right(); log({ ev: 'answer', id, lp: it.lp, quad: it.quad, use: it.use, try: 1, ok, ans: said(), mis: null, hints: 0, sec: Math.round((Date.now() - t0) / 1000) }); if (it.use === 'proof') return done();
      $('#ok').remove(); $('#sn').hidden = true; $$('[data-a]', p).forEach(b => { b.disabled = true; }); const B = !ok && o.more ? [[o.more, 1], [o.skip, 0]] : [['繼續', 0]];
      $('#fb').innerHTML = `<div class="fb ${ok ? 'ok' : 'hint'}">${ok ? it.okx || it.why : it.why}</div>${B.map(([x, n], i) => `<button type="button" class="btn ${i ? 'sec' : ''}" ${i ? '' : 'id="next"'} data-n="${n}">${x}</button>`).join('')}`; $$('[data-n]', p).forEach(b => b.onclick = () => done(+b.dataset.n)); $('#next').scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }; });
  log({ ev: 'item_done', id, first: ok, tries: 1, hints: 0, sec: Math.round((Date.now() - t0) / 1000) }); return { ok, first: ok, more: r };
}

/* ── 煉沙：先排、再猜、才啟動 ── */
async function forge() {
  const it = ITEMS.b_forge, T = it.tools; stage('forge'); $('.scene').classList.add('low'); let sl = [], guess = null, hintN = 0;
  await wait(done => { const draw = (msg = '', bar = 0) => { const y = scrollY;
    const p = $('#panel'); p.className = 'panel'; p.innerHTML = `<p class="q">把矽煉到 ${it.goal} 個 9。最多放三座工具。</p>
      <div class="slots"><div class="slot fix" style="display:grid;place-items:center;text-align:center">粗煉的矽<br>${it.base} 個 9</div>${[0, 1, 2].map(i => `<button type="button" class="slot ${sl[i] ? 'on' : ''}" data-i="${i}" ${sl[i] ? `aria-label="拿掉${T[sl[i]].name}"` : 'disabled'}>${sl[i] ? T[sl[i]].name + '<br>✕' : i + 1}</button>`).join('')}</div>
      <div class="tools">${Object.entries(T).map(([k, t]) => `<button type="button" class="tool" data-k="${k}" ${sl.length > 2 ? 'disabled' : ''}><b>${t.name}</b><span>${t.tip}</span><small>${t.note}</small></button>`).join('')}</div>
      ${sl.length ? `<p class="ctx" style="margin-bottom:0">啟動前先猜：出來是幾個 9？</p><div class="chips">${[2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map(n => `<button type="button" data-n="${n}" class="${guess === n ? 'sel' : ''}" aria-pressed="${guess === n}">${n}</button>`).join('')}</div>` : ''}
      <button type="button" class="btn gold" id="fire" ${guess && sl.length ? '' : 'disabled'}>啟動爐子</button>
      <div aria-live="polite">${bar ? `<div class="nines" role="img" aria-label="${bar} 個 9">${Array.from({ length: 11 }, (_, i) => `<i class="${i < bar ? 'on' : ''} ${i === it.goal - 1 ? 'goal' : ''}">9</i>`).join('')}</div>` : ''}${msg}</div>
      <p class="small">找到 ${S.ways.length}/3 種過法。工具的效果是教學值。<button type="button" class="lnk" id="call">問阿光</button></p>${S.ways.length ? '<button type="button" class="btn" id="next">帶著這批矽往前走</button>' : ''}`;
    scrollTo(0, y);
    $$('.tool', p).forEach(b => b.onclick = () => { sl.push(b.dataset.k); guess = null; draw(); }); $$('button.slot', p).forEach(b => b.onclick = () => { sl.splice(+b.dataset.i, 1); guess = null; draw(); });
    $$('.chips button', p).forEach(b => b.onclick = () => { guess = +b.dataset.n; draw(msg, bar); });
    $('#call').onclick = () => { const h = ['還差幾個 9？先看哪一座去得最多。', '一座去到千分之一，等於多幾個 9？', '蒸餾塔吃液體，區熔爐吃矽棒。誰先？'][Math.min(hintN++, 2)]; log({ ev: 'hint', id: 'b_forge', n: hintN }); draw(boxed('guang', h)); };
    if ($('#next')) $('#next').onclick = () => done();
    $('#fire').onclick = () => { const bad = sl.some((k, i) => k === 'D' && sl.slice(0, i).includes('Z')), out = it.base + sl.reduce((a, k) => a + T[k].plus, 0), key = [...sl].join(''), hit = guess === out && !bad, win = hit && out >= it.goal;
      log({ ev: 'forge', id: 'b_forge', lp: it.lp, quad: it.quad, use: it.use, set: key, guess, out: bad ? null : out, ok: win }); let m;
      if (bad) m = '<div class="fb hint"><b>爐子停住了</b>矽已經長成棒子，進不了蒸餾塔。換一下順序。</div>';
      else if (win) { const neu = !S.ways.includes(key); if (neu) { S.ways.push(key); like('mat'); } m = `<div class="fb ok"><b>${out} 個 9，猜得準，也過了。</b>${neu ? (S.ways.length < 3 ? '還有別的過法，想找就繼續。' : '三種過法都找到了。') : '這種過法找過了。'}</div>`; }
      else if (out >= it.goal) m = `<div class="fb hint"><b>到了 ${out} 個 9，你猜 ${guess} 個。</b>每一座各多了幾個 9？再猜一次，猜準才算。</div>`;
      else m = `<div class="fb hint"><b>${guess === out ? '猜得準，' : ''}出來是 ${out} 個 9。</b>離 ${it.goal} 個 9 還差 ${it.goal - out} 個。</div>`;
      save(); draw(m, bad ? 0 : out); $('.fb')?.scrollIntoView({ block: 'nearest' }); }; }; draw(); });
}

/* ── 劇情節點 ── */
const go = async n => { run++; S.node = n; S.day = now(); if (n !== 'film') day1(); log({ ev: 'enter' }); $('#bar').hidden = n === 'film'; $('.film')?.remove(); $('#where').textContent = N[n].w; if (dlg.open) dlg.close(); scrollTo(0, 0); await N[n].f(); };
const clue = (k, t) => { S.clue[k] = t; save(); };
const clues = () => `<ul class="cl">${Object.values(S.clue).map(t => `<li>${t}</li>`).join('')}</ul>`;
const note = t => `<div class="note">${t}<em>R.</em></div>`;
const N = {
  film: { w: 'Go To Fab', f: film },
  /* 門 A */
  A1: { w: '更衣室', async f() { S.door = S.door || 'A'; stage('locker'); await say('guang', '新來的？3 號機又印糊了。穿好，跟我來。'); gain('新任務', '找出 3 號機卡住的原因'); go('A2'); } },
  A2: { w: '黃光區', async f() { stage('bay'); if (S.done.B && !S.done.join) { S.done.join = 1; await say('shen', '外面走進來的？剛好，3 號機缺人。'); gain('新任務', '找出 3 號機卡住的原因'); }
    await trial('a_focus'); go('A6'); } },
  A2b: { w: '黃光區', async f() { stage('bay'); const r = await say('shen', '三個人查了三天，都說機台壞了。你信嗎？', ['信，去找管機台的老 K', '不信，去找阿光看線', '先找小葵看壞晶片']);
    like(['equip', 'litho', 'test'][r], 2); S.trust = r === 0; S.first = ['k', 'guang', 'kui'][r]; S.sig.push(['聽到機台壞了，你先去查機台', '大家都說是機台，你先去看線', '你想先看壞掉的晶片'][r]); go('C_' + S.first); } },
  C_guang: { w: '調查　光罩工作台', async f() { stage('mask'); await trial('a_mask'); clue('guang', '線變密，光散得很斜，擠在鏡頭邊緣。'); go('hub'); } },
  C_k: { w: '調查　3 號機旁', async f() { stage('drawer'); await trial('a_same', S.clue.guang ? {} : { next: '去看新設計的光罩' }); clue('k', '上一代在同一台機器，良率正常。'); go('hub'); } },
  C_kui: { w: '調查　測試區', async f() { stage('test'); await trial('a_layer', { fig: '<div id="fig"></div>', draw: 'layers', tail: boxed('kui', '十顆壞的，九顆在最細那層。我先發現的喔。'), next: S.clue.guang ? '繼續' : '去看新設計的光罩' }); clue('kui', '十顆壞的，九顆壞在最細那層。'); go('hub'); } },
  hub: { w: '調查', async f() { const all = [['guang', '找阿光', '新設計的光罩'], ['k', '找老 K', '3 號機的狀況'], ['kui', '找小葵', '壞掉的晶片']], left = all.filter(x => !S.clue[x[0]]), n = 3 - left.length; stage(null);
    if (!left.length) return go('A3'); if (n && !S.clue.guang) return go('C_guang'); if (n > 1) return go('A3');
    const r = await wait(done => { const p = panel(`<h2>${n < 2 ? '再找一個人問問' : '線索夠了'}</h2><p>${n < 2 ? '光知道這個還不夠。還差一條線索。' : '可以去推理，也可以再查一處。'}</p>${clues()}${n > 1 ? '<button type="button" class="btn" data-k="A3">我要推理了</button>' : ''}${left.map(x => `<button type="button" class="stop" data-k="${x[0]}"><img src="img/c_${x[0]}.webp" alt="" style="object-fit:contain;background:var(--bg)"><span><b>${x[1]}</b>${x[2]}</span></button>`).join('')}`, 1); $$('[data-k]', p).forEach(b => b.onclick = () => done(b.dataset.k)); });
    log({ ev: 'hub', pick: r, have: n }); if (r === 'A3') return go('A3'); if (n > 1) { S.sig.push('線索夠了，你還是多查了一處'); like('integ'); } like({ guang: 'litho', k: 'equip', kui: 'test' }[r]); go('C_' + r); } },
  A3: { w: '推理', async f() { const x = [['k', '再去問老 K'], ['kui', '再去問小葵']].find(q => !S.clue[q[0]]); const r = await ask('a_deduce', { plain: 1, pre: clues(), next: '極限在哪裡？去調調看', more: x && Object.keys(S.clue).length < 3 ? x[1] : '' });
    if (r.more) { S.sig.push('線索夠了，你還是多查了一處'); like('integ'); return go('C_' + x[0]); } go('A4'); } },
  A4: { w: '調機台', async f() { await tune(); go('A4s'); } },
  A4s: { w: '2 號機', async f() { const r = await sheet('a_solo', { more: '再試一台', skip: '先去回報' }); if (S.m.A === undefined) S.m.A = r.first ? 1 : 0; save(); if (r.more) { log({ ev: 'again', id: 'a_more', pick: 1 }); await ask('a_more', { plain: 1 }); } go('A5'); } },
  A5: { w: '回報', async f() { stage('report'); await probe('shen', '十分鐘到了。你說問題在光，證據呢？', ['上一代在同一台很正常', '2 號機也印不出來', '極限 43，設計只有 45'], { 0: ['shen', '這說明機台沒壞。可是，為什麼是光？'], 1: ['shen', '那是另一台。這一台為什麼會糊？'] }); await say('shen', '三天，三個人，沒有人這樣講。' + (S.trust ? '你進門時也說是機台，看了證據會改口，很好。' : '')); go('A7'); } },
  A6: { w: '過夜試片', async f() { stage('bay'); if (S.bet.a_strip === undefined) await trial('a_strip', { bet: '試片明天出來。', rem: 'A' }); go('A2b'); } },
  A7: { w: '一張字條', async f() { stage('drawer'); gain('道具', 'R. 的字條'); await press(boxed('k', '抽屜裡翻到一張紙條，跟你講的一樣。') + note('不是機器，是光。')); await say('k', '上一個這樣講的人，後來去推那道牆了。'); S.done.A = now(); go('card'); } },
  /* 門 B */
  B1: { w: '白沙熔原　沙丘', async f() { S.door = S.door || 'B'; stage('dunes'); await say('yan', '想進那座城？城裡只收夠純的矽。先看你眼力。'); await trial('b_pile'); $('.scene').classList.remove('low'); await trial('b_nines'); like('mat', 2); S.sig.push('你從一粒沙開始，先走了一趟'); gain('新任務', '把矽煉到 9 個 9'); go('B3b'); } },
  B2: { w: '白沙熔原　煉沙', async f() { stage('forge'); await say('yan', '粗矽只有 2 個 9，城門要 9 個 9。工具在這，你來排。'); await forge(); go('B3'); } },
  B3: { w: '白沙熔原　三批矽', async f() { const r = await sheet('b_solo'); if (S.m.B === undefined) S.m.B = r.first ? 1 : 0; save(); go('B4'); } },
  B3b: { w: '白沙熔原　過夜', async f() { stage('forge'); if (S.bet.b_rod === undefined) await trial('b_rod', { bet: '矽棒明天切開。', rem: 'B' }); go('B2'); } },
  B4: { w: '霧鏡峽谷　橋邊', async f() { stage('canyon'); gain('道具', '峽谷邊的字條'); await press(boxed(null, '峽谷上有座橋，只搭到一半。橋頭釘著一張字條。') + note('霧鏡峽谷的光，<br>比你想的還細。')); S.done.B = now(); gain('地圖', '白沙熔原'); go('card'); } },
  /* 共用 */
  card: { w: '實習日誌', async f() { stage(null); await wait(done => { panel(cardHTML() + `<h3>證明櫃</h3>${cabHTML()}<button type="button" class="btn" id="next">收進日誌</button>`, 1); $('#next').onclick = () => done(); }); go('stop'); } },
  stop: { w: '停一下', f: stop }, 
  next: { w: '下一個班', async f() { stage('report'); await say('shen', '下一代產品來了。線寬 30 nm，下個月試產。'); await say('shen', '3 號機最細約 43 nm。你排給我看。'); await ask('n_plan', { plain: 1 }); like('integ', 2); S.sig.push('你留下來排了下一代產品的製程');
    stage('report'); await say('shen', '兩張光罩，兩次印。可以，照你的排。'); await say('k', '兩次要對準。差一點點，線就黏在一起。'); S.done.next = 1; go('stop'); } },
  how: { w: '43 是怎麼算出來的？', async f() { await example('換 2 號機，我來算'); const r = await ask('a_calc'); S.done.how = 1; S.calc = r.first ? 1 : 0; save();
    if (!r.first) { const c = await wait(done => { panel('<h2>要再試一台嗎？</h2><p>換 1 號機，同樣的算法。也可以先回停點。</p><button type="button" class="btn" data-i="1">再試一台</button><button type="button" class="btn sec" data-i="0">回停點</button>', 1); $$('[data-i]').forEach(b => b.onclick = () => done(+b.dataset.i)); }); log({ ev: 'again', id: 'a_again', pick: c }); if (c) await ask('a_again'); }
    like('litho', 2); go('stop'); } },
  wall: { w: '牆　第一輪', async f() { stage('wall'); await say('guang', '這道牆，是光給的。先找出它在哪裡。'); if (!S.done.how) await example('我來找牆'); let r = await ask('w_wall'); if (!r.ok) { await press('<h2>換一台再找一次</h2><p>同樣的牆，換一顆鏡頭。</p>', '再試一次', 1); r = await ask('w_wall2'); }
    await ask('w_push', { plain: 1 }); stage('wall'); like('litho', 2); S.done.wall = 1; if (r.ok) { S.done.ring = 1; gain('金環', '第一道牆的金環'); }
    await press(`${r.ok ? '<div class="fb hint"><b>你拿到第一道牆的金環</b>牆的位置，是你自己算出來的。</div>' : '<div class="fb hint"><b>牆還在這裡</b>下次再來，自己算出位置，金環就是你的。</div>'}<div class="clue"><b>R. 是誰</b>瑞利（Lord Rayleigh），英國物理學家。1879 年，他提出一個標準，判斷兩個光點能不能分開。今天算最細線寬的式子，就從這裡延伸。<span class="small">字條是故事裡編的，人是真的。</span></div>`);
    S.done.riddle = 1; await say('guang', '他量出牆在哪裡。後來的人，一直在推它。'); go('stop'); } },
  map: { w: '晶圓城　九個工作站', async f() { stage(null); const t = top2(); await wait(done => { const draw = () => { panel(`<h2>進廠，九個工作站</h2><p>${t.length ? '亮起來的兩站，最像你今天先看的方向。' : '走過序章，這裡會為你亮起兩站。'}想先去哪一站？點一下。</p><div class="sts">${ST.map(([k, n]) => `<button type="button" class="st ${t.includes(k) ? 'top' : ''} ${S.want === k ? 'want' : ''}" data-k="${k}" aria-pressed="${S.want === k}">${n}<small>${S.want === k ? '想先去' : '改版中'}</small></button>`).join('')}</div>
      <h3>走過的地圖</h3><div class="cab"><div class="slotc ${S.done.B ? 'on' : ''}">白沙熔原<br>${S.done.B ? '點亮了' : '還沒走'}</div><div class="slotc">霧鏡峽谷<br>建造中</div><div class="slotc">雷鳴高原<br>建造中</div></div><button type="button" class="btn" id="next">回到停點</button>`, 1);
      $$('.st').forEach(b => b.onclick = () => { S.want = b.dataset.k; log({ ev: 'want', k: S.want }); const y = scrollY; draw(); scrollTo(0, y); }); $('#next').onclick = () => done(); }; draw(); }); S.done.map = 1; go('stop'); } },
  pref: { w: '讓偏好卡更準', async f() { for (const id of ['x_time', 'x_name']) { stage(null); await ask(id, { plain: 1 }); const r = await wait(done => { panel(`<h2>這個現象，你想多看一點嗎？</h2><p>${ITEMS[id].why}</p><div class="reply">${['想，還有很多想問的', '還好，知道就好', '先看別的'].map((x, i) => `<button type="button" class="opt" data-i="${i}">${x}</button>`).join('')}</div>`, 1); $$('.opt').forEach(b => b.onclick = () => done(+b.dataset.i)); }); log({ ev: 'interest', id, r }); if (r === 0) { like(ITEMS[id].field, 3); S.sig.push(id === 'x_time' ? '你想多看晶圓怎麼走完上千道步驟' : '你想多看電晶體真正的大小'); } }
    S.done.pref = 1; go('card'); } },
  bye: { w: '今天先到這', f: bye }, back: { w: '歡迎回來', f: back },
  proofA: { w: '隔天驗收', f: () => proof('A') }, proofB: { w: '隔天驗收', f: () => proof('B') },
  sawA: { w: '試片出來了', async f() { S.done.sawA = now(); save(); const b = S.bet.a_strip, hit = b === 1; stage(null); await wait(done => { panel(`<h2>${hit ? '你猜中了，3 格' : b === undefined ? '出來是 3 格' : `出來是 3 格，你猜 ${ITEMS.a_strip.opts[b]}`}</h2><div id="lab"></div><div class="fb ok">${ITEMS.a_strip.why}</div><button type="button" class="btn" id="next">${ready('A') ? '拿給沈課長看' : '繼續'}</button>`, 1); LABS.strip($('#lab'), () => {}); $('#next').onclick = () => done(); });
    if (!S.done.A) return go(S.mid && N[S.mid] && /^(A|C_|hub)/.test(S.mid) ? S.mid : 'A2b'); if (!ready('A')) return go('stop'); if (S.done.tryA) return go('noteA'); stage('report'); go(await invite('shen', '機台沒壞。老產線看到這片，也來找你判。') ? 'stop' : 'proofA'); } },
  sawB: { w: '矽棒切開了', async f() { S.done.sawB = now(); save(); const b = S.bet.b_rod, hit = b === 2; stage(null); await wait(done => { panel(`<h2>${hit ? '你猜中了，尾端' : b === undefined ? '最多的是尾端' : `最多的是尾端，你猜${ITEMS.b_rod.opts[b]}`}</h2><div id="lab"></div><div class="fb ok">${ITEMS.b_rod.why}</div><button type="button" class="btn" id="next">${ready('B') ? '拿給炎叔看' : '繼續'}</button>`, 1); LABS.rod($('#lab'), () => {}); $('#next').onclick = () => done(); });
    if (!S.done.B) return go(S.mid && N[S.mid] && /^B/.test(S.mid) ? S.mid : 'B2'); if (!ready('B')) return go('stop'); if (S.done.tryB) return go('noteB'); stage('dunes'); go(await invite('yan', '城裡又送來三批料，指名找你看。') ? 'stop' : 'proofB'); } },
  noteA: { w: '抽屜最底下', async f() { stage('drawer'); gain('道具', '抽屜底的字條'); const w = S.done.wall, r = await wait(done => { panel(boxed('k', '抽屜最底下，還有一張。') + note(w ? '牆會往後退。<br>看你用哪一種光。' : '光有一道牆。<br>我量過它在哪裡。') + `${w ? '' : '<button type="button" class="btn" data-i="1">去看那道牆</button>'}<button type="button" class="btn sec" data-i="0">回到停點</button>`); $$('[data-i]').forEach(b => b.onclick = () => done(+b.dataset.i)); }); S.done.note2 = S.done.note2 || 1; if (r) S.via = 'riddle'; go(r ? 'wall' : 'stop'); } },
  noteB: { w: '橋頭又一張', async f() { stage('canyon'); gain('道具', '橋頭的第二張字條'); const w = S.done.note2 || S.done.wall, a = S.done.A, r = await wait(done => { panel(boxed('yan', '橋頭又多了一張。') + note(w ? '牆會往後退。<br>看你用哪一種光。' : '光有一道牆。<br>我量過它在哪裡。') + `${a ? '' : '<button type="button" class="btn" data-i="1">走進城門</button>'}<button type="button" class="btn sec" data-i="0">回到停點</button>`); $$('[data-i]').forEach(b => b.onclick = () => done(+b.dataset.i)); }); S.done.note2 = 1; go(r ? 'A2' : 'stop'); } },
  day: { w: '今天的一猜', async f() { const k = dayPick(); if (!k) return go('stop'); const st = STN[k];
    const a = await quiz(st.code + '.guess', st.guess, { pre: boxed(st.who, '來得正好。幫我猜一題。'), use: 'guess', tag: { quad: 'Q3', use: 'predict', est_sec: 30, lp: null } }); S.pk = now(); sst(k).g = a.first ? 1 : 0; save();
    if (S.days.length > 2 && S.done.note2 && !S.done.note3) { S.done.note3 = 1; stage('drawer'); gain('道具', 'R. 的最後一張字條'); await press(boxed('k', '你第三天來了。這張，本來就是留給你的。') + note('牆還在。<br>現在，換你去推。')); }
    stage(null); go(await wait(done => { panel(`<h2>想知道為什麼嗎？</h2><p>這是${st.name}每天在想的事。</p>${week()}<button type="button" class="btn" data-g="st:${k}">進這一站看看</button><button type="button" class="btn sec" data-g="stop">看看其他的</button><p class="small">換一天來，會有另一站的一題。</p>`, 1); $$('[data-g]').forEach(b => b.onclick = () => done(b.dataset.g)); })); } },
  redoA: { w: '調機台', async f() { await tune(); go('noteA'); } }, redoB: { w: '白沙熔原　煉沙', async f() { await forge(); go('noteB'); } }
};

/* 共用的段落 */
const example = label => { stage(null); const d = ITEMS.a_example.data; log({ ev: 'example', id: 'a_example', lp: ITEMS.a_example.lp, quad: 'Q1' });
  return press(`<span class="kind">看示範</span><div class="eg"><b>一台老機台，最細能印幾 nm？</b><table class="sp"><tr><td>光的波長 λ</td><td>${d.lam} nm</td></tr><tr><td>NA：鏡頭收光的能力</td><td>${d.NA}</td></tr><tr><td>k₁：製程做得多精細</td><td>${d.k1}</td></tr></table>
      <p class="f">最細線寬 ＝ k₁ × λ ÷ NA</p><ol><li>波長越短，線越細，所以 λ 乘在上面。</li><li>鏡頭收的光越多，線越細，所以 NA 放在除號後面。</li><li>0.3 × 248 ＝ 74.4</li><li>74.4 ÷ 0.8 ＝ <b>93 nm</b></li></ol></div>`, label, 1); };
const tune = () => wait(done => { stage(null); const it = ITEMS.a_tune; panel(`<h2>${it.q}</h2><p>${it.ctx}</p><div id="lab"></div><div id="tail" aria-live="polite"></div>`, 1);
  LABS.tune($('#lab'), () => { log({ ev: 'lab', name: 'tune' }); $('#tail').innerHTML = `<div class="fb ok">${it.why}</div><p class="small">教學模擬，其他製程條件固定。真實機台的光和鏡頭成套，有些組合買不到。</p><button type="button" class="btn" id="next">繼續</button>`; $('#next').onclick = () => done(); setTimeout(() => $('#next')?.scrollIntoView({ block: 'end', behavior: 'smooth' }), 500); }, log); });
const invite = (who, t) => say(who, t, ['去看看', '晚點再說'], '<p class="small">兩題，沒有提示。都對就拿到證明。</p>');
/* 自己設提醒：連結由學生自己按，頁面不送出任何資料 */
const PAGE = 'https://claude.ai/artifact/8UXZjdkhwBZNZyy6JLrBmo', BET = { A: '試片出來了', B: '矽棒切開了' };
const remind = k => { const d = new Date(Date.now() + 864e5), f = `${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, '0')}${String(d.getDate()).padStart(2, '0')}`, t = k ? `NOUS Fab：${BET[k]}` : 'NOUS Fab：3 號機還在等你', s = k ? '打開看你猜對了沒。' : '線索都留著，接著走。';
  return `<div class="rem"><a class="btn sec" id="cal" target="_blank" rel="noopener" href="https://calendar.google.com/calendar/render?action=TEMPLATE&text=${encodeURIComponent(t)}&dates=${f}T200000/${f}T201000&recur=${encodeURIComponent('RRULE:FREQ=DAILY;INTERVAL=2;COUNT=3')}&details=${encodeURIComponent(s + '\n' + PAGE)}">加進 Google 日曆，提醒三次</a><button type="button" class="btn sec" id="cpy" data-t="${esc(t + '。' + s + ' ' + PAGE)}">複製提醒，傳給自己</button><p class="small">明天、三天後、五天後，晚上 8 點。進度存在這台裝置的瀏覽器，用同一個打開。</p></div>`; };
const wireRemind = () => { $('#cal').onclick = () => log({ ev: 'remind', by: 'cal' }); $('#cpy').onclick = async e => { const b = e.target; log({ ev: 'remind', by: 'copy' }); let ok = false; try { await navigator.clipboard.writeText(b.dataset.t); ok = true; } catch (x) {} b.textContent = ok ? '複製好了，貼給自己吧' : b.dataset.t; }; };
const ready = k => S.done[k] && S.done[k] < now();   // 走完那扇門、而且過了一夜：可以驗收
const betDay = k => S.bd?.[k] || S.done[k], out = k => betDay(k) && betDay(k) < now() && !S.done['saw' + k];   // 猜過、而且過了一夜：結果出來了

/* 一週：哪一天來都算，不用連續。每個不同的日子有一題還沒猜過的工作站題目 */
const day1 = () => { S.days = S.days || [...new Set(Object.values(S.done).filter(x => /^\d{4}-/.test(x)).concat(Object.values(S.bd || {})))].sort(); if (!S.days.includes(now())) { S.days.push(now()); log({ ev: 'visit', n: S.days.length, gap: Math.round((new Date(now()) - new Date(S.days[0])) / 864e5) }); } };
const dayPick = () => S.days?.length > 1 && S.pk !== now() && (S.done.A || S.done.B) ? [...top2(), ...SK].find(k => STN[k] && S.st?.[k]?.g === undefined) : null;
const week = () => `<div class="cab">${[['第一天', '走進 Fab', 1], ['第二天', '看你猜的結果', S.done.sawA || S.done.sawB], ['第三天', 'R. 的最後一張字條', S.done.note3]].map(x => `<div class="slotc ${x[2] ? 'on' : ''}">${x[0]}<br><small>${x[1]}</small></div>`).join('')}</div><p class="small">哪一天來都算，不用連續。</p>`;

const CERT = { A: ['看得出哪台機台印得更細', '沒看過的機台和改法，沒有提示，自己判斷極限怎麼變，也排出誰印得最細。'], B: ['看得出哪批矽比較純', '沒看過的三批矽，沒有提示，自己排出純度，也選對了要用的工具。'] };
function cardHTML() { const t = top2().map(k => ST.find(s => s[0] === k)[1]); return `<div class="pcard"><header><p>初版偏好卡</p><h2>${t.length ? '你好像對這裡有興趣' : '還在認識你'}</h2></header><section>${t.length ? `<ul>${t.map(x => `<li><b>${x}</b></li>`).join('')}</ul>` : ''}${S.sig.length ? `<h3>我是這樣看出來的</h3><ul>${[...new Set(S.sig)].slice(-3).map(x => `<li>${x}</li>`).join('')}</ul>` : ''}<p class="small">這張卡只寫興趣，不寫能力。你走得越多，它越準。</p></section></div>`; }
function cabHTML() { return `<div class="cab">${['A', 'B'].map(k => `<div class="slotc ${S.done['cert' + k] ? 'on' : ''}">${CERT[k][0]}<br><small>${S.done['cert' + k] ? '拿到了' : S.done[k] ? (ready(k) ? '可以驗收' : '明天驗收') : '走完這扇門就開放'}</small></div>`).join('')}<div class="slotc ${S.done.ring ? 'on' : ''}">牆　第一輪<br><small>${S.done.ring ? '金環' : '自己找出牆的位置'}</small></div></div>`; }

/* ── 停點：可選的拉力隨機抽三種，記錄出現過哪些、選了哪個 ── */
function pulls() { const d = S.done, coin = Math.random() < .5, p = [], fix = [];
  const g = dayPick(); if (g) fix.push(['daily', 'day', STN[g].pic, '今天的一猜', `${STN[g].name}，一分鐘。`]);
  for (const k of ['A', 'B']) if (out(k) || ready(k) && !d['try' + k]) fix.unshift(!out(k) ? ['proof', 'proof' + k, k === 'A' ? 'report' : 'dunes', k === 'A' ? '老產線來找你判' : '三批料，指名找你看', '兩題，沒有提示。都對就拿到證明。'] : ['bet', 'saw' + k, k === 'A' ? 'report' : 'forge', BET[k], '看看你猜對了沒。']);
  if (d.A && !d.how) fix.push(['how', 'how', 'mask', '43 是怎麼算出來的？', '換 2 號機，你自己算。約 3 分鐘。']); if (!d.A) fix.push(['door', 'A2', 'gate', '走進城門', '3 號機出了狀況，正缺人。']);
  if (d.A && !d.next) p.push(['story', 'next', 'report', '下一代產品，線寬 30 nm', '3 號機印不出來。沈課長在等你。']);
  if (d.A && !d.wall) p.push(coin ? ['riddle', 'wall', 'drawer', 'R. 到底是誰？', '老 K 說，他後來去推那道牆了。'] : ['wall', 'wall', 'wall', '去看看那道牆', '第一輪，今天就能挑戰。']);
  if (!d.B) p.push(['door', 'B1', 'dunes', '走走看另一扇門', '從一粒沙開始，走到晶圓城。']);
  const w = stNext(); if (w) p.push(w);
  if (!d.map) p.push(['collect', 'map', 'gate', '進廠看九個工作站', '有兩站，已經為你亮起來。']);
  if (!d.pref) p.push(['pref', 'pref', 'doors', '讓偏好卡更準', '兩個現象，一分鐘。']);
  if (d.map && !w) p.push(['work', 'map', 'gate', '回到九個工作站', '每一站都有一件事在等人。']);
  return p.map(x => [Math.random(), x]).sort((a, b) => a[0] - b[0]).slice(0, Math.max(0, 3 - fix.length)).map(x => x[1]).reduce((a, x) => [...a, x], fix.slice(0, 3)); }
async function stop() { stage(null); if (S.act - S.rest > 2700) { S.rest = S.act; log({ ev: 'rest_card' }); await press('<h2>休息一下？</h2><p>你已經玩了一陣子。起來走走，喝口水，進度都在。</p>', '知道了', 1); }
  const p = pulls(), w8 = ['A', 'B'].filter(k => betDay(k) === now()).map(k => k === 'A' ? '試片還在印，明天看得到。' : '矽棒還在爐子裡，明天切開。'); S.stops++; log({ ev: 'stop', n: S.stops, shown: p.map(x => x[0]), min: +(S.act / 60).toFixed(1) });
  const r = await wait(done => { panel(`<h2>${p.length ? '接下來，你想去哪裡？' : '序章都走完了'}</h2>${w8.length ? `<p>${w8.join('')}</p>` : ''}${p.map((x, i) => `<button type="button" class="stop" data-i="${i}"><img src="img/${x[2]}.webp" alt=""><span><b>${x[3]}</b>${x[4]}</span></button>`).join('')}<button type="button" class="btn sec" data-i="-1">今天先到這</button>`, 1); $$('[data-i]').forEach(b => b.onclick = () => done(+b.dataset.i)); });
  log({ ev: 'stop_pick', n: S.stops, pick: r < 0 ? 'bye' : p[r][0], pos: r }); if (r < 0) { S.wait = p[0] || null; return go('bye'); } S.via = p[r][0]; go(p[r][1]); }
async function bye() { stage(null); const d = S.done, did = [d.A && '找出 3 號機卡住的原因', S.m.A && '不看提示，判斷 2 號機能不能用', S.calc && '自己算出 2 號機的極限', d.next && '排了 30 nm 產品的製程', d.ring && '自己找出牆的位置，拿到金環', d.B && `把矽煉到 9 個 9，找到 ${S.ways.length} 種過法`, S.m.B && '不看提示，排出三批矽的純度', ...stDid()].filter(Boolean);
  const w = ['A', 'B'].filter(k => betDay(k) && !d['saw' + k]), bet = k => k === 'A' ? `試片出來。${S.bet.a_strip === undefined ? '' : `你猜 ${ITEMS.a_strip.opts[S.bet.a_strip]}清楚。`}` : `矽棒切開。${S.bet.b_rod === undefined ? '' : `你猜雜質在${ITEMS.b_rod.opts[S.bet.b_rod]}。`}`, st = stDid().slice(0, 3);
  await wait(done => { const p = panel(`<h2>今天，你做到了</h2><ul>${did.map(x => `<li><b>${x}</b></li>`).join('') || '<li>走進了 Fab</li>'}</ul>${w.map(k => `<div class="clue"><b>明天</b>${bet(k)}</div>`).join('')}${week()}${st.length ? `<h3>明天可以驗收</h3><ul>${st.map(x => `<li>${x}</li>`).join('')}</ul>` : ''}${remind(w[0])}
    <form id="why"><h3>今天為什麼停在這裡？</h3><div class="chips">${['時間到了', '累了', '這裡剛好一段落', '有點難', '沒那麼想看'].map(x => `<button type="button">${x}</button>`).join('')}</div><label for="tx"><b>用一句話說，你剛才在做什麼？</b></label><textarea id="tx" maxlength="200"></textarea><button class="btn">送出</button></form><button type="button" class="lnk" id="rt">回到停點</button>`, 1); let y = null; wireRemind();
    $$('.chips button', p).forEach(b => b.onclick = () => { y = b.textContent; $$('.chips button', p).forEach(x => x.classList.toggle('sel', x === b)); });
    $('#why').onsubmit = e => { e.preventDefault(); log({ ev: 'bye', why: y, say: $('#tx').value.trim() }); $('#why').innerHTML = '<div class="fb ok"><b>收到，謝謝你。</b>進度都存好了，隨時可以關掉。</div>'; }; $('#rt').onclick = () => done(); }); go('stop'); }
/* 再打開：過了一夜先看結果；沒走完就從原地接 */
async function back() { stage(null); const over = ['A', 'B'].filter(out).sort((a, b) => betDay(a) < betDay(b) ? -1 : 1)[0], g = dayPick(), mid = S.mid && N[S.mid] && !['stop', 'bye', 'back', 'film', 'card'].includes(S.mid) ? S.mid : null, dr = mid && /^(A|C_|hub)/.test(mid) ? 'A' : mid && /^B/.test(mid) ? 'B' : '', prf = stProof().slice(0, 3);
  const stop = (g, im, a, b) => `<button type="button" class="stop" data-g="${g}"><img src="img/${im}.webp" alt=""><span><b>${a}</b>${b}</span></button>`, keep = S.wait && N[S.wait[1]] && !S.done[S.wait[1]] ? S.wait : null;
  if (over) stage(over === 'A' ? 'report' : 'forge');
  const r = await wait(done => { panel(over ? `<h2>${over === 'A' ? '早。昨晚印的試片好了' : '早。爐子走完一趟了'}</h2><button type="button" class="btn gold" data-g="saw${over}">${BET[over]}</button>${dr ? '<button type="button" class="lnk" data-g="mid">先接著上次的地方</button>' : '<button type="button" class="lnk" data-g="stop">看看其他的</button>'}`
    : dr ? `<h2>${dr === 'A' ? '3 號機還在等你' : '爐子還熱著'}</h2>${dr === 'A' ? `<p>你查到這裡：${Object.keys(S.clue).length ? '' : '剛走進黃光區。'}</p>${Object.keys(S.clue).length ? clues() : ''}` : `<p>上次走到「${N[mid].w.split('　').pop()}」。</p>`}<button type="button" class="btn" data-g="mid">${dr === 'A' ? '接著查' : '接著走'}</button><button type="button" class="btn sec" data-g="${dr === 'A' ? 'B1' : 'A1'}">換一扇門</button>`
    : `<h2>歡迎回來</h2>${week()}${g ? `<button type="button" class="btn gold" data-g="day">今天的一猜：${STN[g].name}</button>` : ''}<p>${mid ? `上次你走到「${N[mid].w.replace('　', '，')}」。` : '上次的進度都在。'}</p>${mid ? '<button type="button" class="btn" data-g="mid">接著上次的地方</button>' : ''}${prf.map(id => stop('prf:' + id, STN[LPS[id].k].pic, '驗收：' + LPS[id].p.name, '兩題，沒有提示。都對就拿到證明。')).join('')}${keep ? stop('keep', keep[2], keep[3], keep[4]) : ''}<button type="button" class="btn sec" data-g="stop">看看其他的</button>`, !over); $$('[data-g]').forEach(b => b.onclick = () => done(b.dataset.g)); });
  log({ ev: 'back_pick', pick: r }); if (r === 'keep') S.via = keep[0]; go(r === 'mid' ? mid : r === 'keep' ? keep[1] : r); }
async function proof(k) { const x = k.toLowerCase(), a = await sheet(`p_${x}1`), b = await sheet(`p_${x}2`), ok = a.ok && b.ok; S.done['try' + k] = now(); if (ok) { S.done['cert' + k] = now(); gain('證明', CERT[k][0]); } log({ ev: 'proof', k, ok, how: S.calc !== undefined, wall: !!S.done.wall }); stage(null);
  const r = await wait(done => { panel((ok ? `<div class="cert"><p>NOUS Fab 證明</p><h2>${CERT[k][0]}</h2><p>${CERT[k][1]}</p><p class="small">${now()}　原型測試用</p></div>` : `<h2>今天先看懂這兩題</h2>${[a, b].map((r, i) => `<div class="fb ${r.ok ? 'ok' : 'hint'}"><b>第 ${i + 1} 題${r.ok ? '，對了' : ''}</b>${ITEMS[`p_${x}${i + 1}`].why}</div>`).join('')}<p>位置幫你留著。新的兩題準備好，就會放在這裡。</p>`) + `<button type="button" class="btn" data-g="note${k}">${ok ? '收進日誌' : '繼續'}</button>${ok ? '' : `<button type="button" class="btn sec" data-g="redo${k}">${k === 'A' ? '再調一次機台' : '再開一次爐子'}</button>`}`, 1); $$('[data-g]').forEach(b => b.onclick = () => done(b.dataset.g)); }); go(r); }

/* ── 開頭影片與兩扇門 ── */
const CAP = [[0, 4, '一顆手機處理器裡，<br>有將近兩百億個開關。'], [4, 9, '平均一個，<br>比一顆流感病毒還小。'], [9, 14, '它們從沙子開始。'], [14, 20, '<small>沈課長</small>「3 號機的試產又卡住了。<br>新人到了沒？」'], [20, 25, '塔頂那一層，<br>人類還沒推過去。']];
function film() { app.innerHTML = ''; app.className = ''; const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, el = document.createElement('div'); el.className = 'film';
  el.innerHTML = `<div class="fr"><video src="film/opening.mp4" poster="film/poster.jpg" muted playsinline preload="auto" aria-label="30 秒開頭影片"></video><div class="cap" aria-live="polite"></div><button type="button" class="fbtn" id="snd">開聲音</button><button type="button" class="fbtn" id="skip">跳過</button><button type="button" class="fbtn" id="play" hidden>看 30 秒開頭</button></div>`; app.append(el);
  const v = $('video', el), cap = $('.cap', el); let end = false, cur = '';
  const gate = skip => { if (end || !el.isConnected) return; end = true; log({ ev: skip ? 'film_skip' : 'film_end', at: +v.currentTime.toFixed(1) }); v.pause(); cap.remove(); $('#skip').remove(); $('#snd').remove(); $('#play')?.remove();
    v.insertAdjacentHTML('afterend', '<img src="img/doors.webp" alt="兩扇門" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">');
    $('.fr', el).insertAdjacentHTML('beforeend', `<div class="gate in"><h1>GO TO<br>FAB</h1><div><div class="two"><button type="button" data-d="A">直接上工<small>實習第一天，3 號機卡住了</small></button><button type="button" data-d="B">先走一趟<small>從一粒沙，走到晶圓城</small></button></div><p>內測原型。進度只存在這台裝置上。</p></div></div>`);
    $$('[data-d]', el).forEach(b => b.onclick = () => { S.door = b.dataset.d; log({ ev: 'door', pick: S.door }); go(S.door + '1'); }); };
  v.ontimeupdate = () => { const c = CAP.find(x => v.currentTime >= x[0] && v.currentTime < x[1])?.[2] || ''; if (c !== cur) cap.innerHTML = cur = c; if (v.currentTime >= 26.5) gate(); };
  v.onended = () => gate(); v.onerror = () => gate(1); $('#skip').onclick = () => gate(1); $('#snd').onclick = e => { v.muted = !v.muted; e.target.textContent = v.muted ? '開聲音' : '關聲音'; log({ ev: 'film_sound', on: !v.muted }); };
  const P = $('#play'); P.onclick = () => { P.hidden = true; v.play(); }; if (calm) P.hidden = false; else v.play().catch(() => { if (!end) P.hidden = false; });
  setTimeout(() => ['locker', 'bay', 'dunes', 'c_guang', 'c_kui', 'c_yan', 'c_shen', 'c_k', 'mask'].forEach(n => { new Image().src = `img/${n}.webp`; }), 1500); }

/* ── 日誌與測試面板 ── */
const open = h => { din.innerHTML = h + '<button type="button" class="btn sec" id="cl">關閉</button>'; $('#cl').onclick = () => dlg.close(); if (!dlg.open) dlg.showModal(); dlg.scrollTop = 0; };
$('#b-log').onclick = () => { $('#b-log').classList.remove('new'); const d = S.done, has = S.bag; open(`<h2>任務日誌</h2><ul>${has.includes('找出 3 號機卡住的原因') || d.A ? `<li>${d.A ? '✓ ' : ''}找出 3 號機卡住的原因</li>` : ''}${has.includes('把矽煉到 9 個 9') ? `<li>${d.B ? '✓ ' : ''}把矽煉到 9 個 9</li>` : ''}<li>${d.riddle ? '✓ R. 是瑞利' : 'R. 是誰？'}</li></ul>${Object.keys(S.clue).length ? '<h3>線索</h3>' + clues() : ''}<h3>道具</h3><p>${has.filter(x => !/^(找出|把矽|算得出|看得出)/.test(x)).join('、') || '還沒有'}</p>${has.includes('R. 的字條') ? note('不是機器，是光。') : ''}${has.includes('峽谷邊的字條') ? note('霧鏡峽谷的光，<br>比你想的還細。') : ''}${S.sig.length ? cardHTML() : ''}<h3>證明櫃</h3>${cabHTML()}${stCab()}<button type="button" class="btn sec" id="pz">先停在這裡</button><div id="pzz"></div>`); $('#pz').onclick = () => { log({ ev: 'pause' }); $('#pzz').innerHTML = `<p>線索都幫你留著，隨時接著走。</p>${remind(['A', 'B'].find(k => betDay(k) && !d['saw' + k]))}`; wireRemind(); $('#pz').remove(); $('#pzz').scrollIntoView({ block: 'nearest' }); }; };
$('#b-dev').onclick = () => { const J = [['film', '影片'], ['A1', '更衣室'], ['A2', '黃光區'], ['C_guang', '阿光'], ['C_k', '老 K'], ['C_kui', '小葵'], ['A3', '推理'], ['A4', '調機台'], ['A4s', '2 號機'], ['A6', '試片'], ['A5', '回報'], ['A7', '字條'], ['B1', '沙丘'], ['B3b', '矽棒'], ['B2', '煉沙'], ['B3', '三批矽'], ['day', '今天的一猜'], ['B4', '峽谷'], ['how', '43 怎麼算'], ['stop', '停點'], ['next', '下一個班'], ['wall', '牆'], ['map', '九站'], ['pref', '偏好卡']];
  const a = S.ev.filter(e => e.ev === 'answer' && e.try === 1), used = { predict: '先猜', practice: '練習', start: '起點', proof: '驗收', bet: '明天看結果' };
  open(`<h2>測試面板</h2><p class="small">給測試的人看，正式版沒有這一塊。</p><h3>這次的紀錄</h3><p>玩了 ${(S.act / 60).toFixed(1)} 分鐘，經過 ${S.stops} 個停點，第一次作答對 ${a.filter(e => e.ok).length}/${a.length} 題。</p><div class="dev"><button type="button" id="d-day">模擬隔天回來</button><button type="button" id="d-copy">複製紀錄</button><button type="button" id="d-new">全部重來</button></div><textarea id="d-json" readonly aria-label="紀錄 JSON" style="margin-top:8px;font-size:12.5px">${esc(JSON.stringify(S))}</textarea>
  <h3>跳到</h3><div class="dev">${J.map(x => `<button type="button" data-j="${x[0]}">${x[1]}</button>`).join('')}</div>
  ${devRules()}
  <h3>序章的題目標記</h3><ul class="src">${Object.entries(ITEMS).map(([k, i]) => `<li><b>${k}</b>　${i.quad}　${used[i.use]}　約 ${i.est} 秒　${i.lp || i.gap || '不連學習點'}</li>`).join('')}</ul>
  <h3>事實與出處</h3><ul class="src">${FACTS.map(f => `<li><b>${f.t}</b>（${f.st}）<br>${f.src}${f.url ? `<br><a href="${f.url}" target="_blank" rel="noopener">${f.url}</a>` : ''}<br>${f.card}</li>`).join('')}</ul>`);
  devWire(); $('#d-day').onclick = () => { S.shift++; if (S.node !== 'back') S.mid = S.node; log({ ev: 'sim_next_day' }); go('back'); }; let sure = 0;
  $('#d-new').onclick = e => { if (!sure++) { e.target.textContent = '再按一次，清掉全部'; return; } S = fresh(); save(); go('film'); };
  $('#d-copy').onclick = async () => { const t = $('#d-json'); t.select(); let ok = false; try { await navigator.clipboard.writeText(t.value); ok = true; } catch (e) { try { ok = document.execCommand('copy'); } catch (_) {} } $('#d-copy').textContent = ok ? '複製好了' : '已選取，請手動複製'; };
  $$('[data-j]', din).forEach(b => b.onclick = () => { log({ ev: 'jump', to: b.dataset.j }); if (b.dataset.j[0] === 'A' && !Object.keys(S.clue).length && b.dataset.j === 'A3') { S.clue = { guang: '線變密，光散得很斜，擠在鏡頭邊緣。', k: '上一代在同一台機器，良率正常。' }; } go(b.dataset.j); }); };

