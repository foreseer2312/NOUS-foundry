/* 共用函式：狀態、畫面、對話框、出題。故事流程在 case.js，九個工作站在 st/play.js。 */
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
/* 重新開始：換新的存檔名稱，從序幕走起。舊存檔 nous.fab.v4.prologue 沒有刪，留在瀏覽器裡 */
const KEY = 'nous.fab.v4.prologue.k7m2xq', app = $('#app'), dlg = $('#dlg'), din = $('#dlg-in');
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
/* sc 走過的幕、card 證據卡、sol 結案章、fin 走完的章、due 下一章（過一夜才開）、cert 解開的證明、try 證明題做過幾次 */
const fresh = () => ({ v: 3, node: 'film', sc: {}, card: [], sol: {}, fin: {}, due: null, cert: {}, try: {}, bet: {}, bag: [], ways: [], m: {}, ev: [], act: 0, day: today(), days: [], shift: 0, stops: 0, rest: 0 });
const today = () => new Date().toLocaleDateString('sv');
const now = () => { const d = new Date(Date.now() + S.shift * 864e5); return d.toLocaleDateString('sv'); };
let S; try { S = JSON.parse(localStorage.getItem(KEY)); } catch (e) {}
if (S && S.v < 3) { const o = S; S = { ...fresh(), node: /^(lp:|rep:|map$)/.test(o.node) ? o.node : 'film' }; for (const k of ['st', 'L', 'm', 'days', 'act', 'ev', 'shift']) if (o[k]) S[k] = o[k]; }   // 舊版的故事從頭走；工作站的紀錄都留著
if (!S || S.v !== 3) S = fresh();
if (S.fin.S2 && !S.sc['6-3']) { delete S.fin.S2; S.due = null; }   // 第三案上線以前就走完第二案的人，從「有人寄來一個箱子」接著走
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} };
const log = o => { S.ev.push({ t: new Date().toISOString(), node: S.node, act: Math.round(S.act), ...o }); if (S.ev.length > 2500) S.ev.shift(); save(); };
/* 實際在玩的時間：畫面開著、60 秒內有動作才算 */
let seen = Date.now(); ['pointerdown', 'keydown', 'input'].forEach(e => addEventListener(e, () => { seen = Date.now(); }, true));
setInterval(() => { if (!document.hidden && Date.now() - seen < 60000) { S.act += 5; save(); } }, 5000);
const toast = t => { const e = $('#toast'); e.textContent = t; e.classList.add('on'); clearTimeout(toast.h); toast.h = setTimeout(() => e.classList.remove('on'), 2200); };
const gain = (kind, name) => { if (!S.bag.includes(name)) { S.bag.push(name); $('#b-log').classList.add('new'); toast(kind === '金環' ? `拿到${name}` : `${kind}：${name}`); save(); } };

const WHO = { guang: '阿光', shen: '沈課長', kui: '小葵', k: '老 K', yan: '炎叔', tel: '電話' };
const PIC = { g_track: '塗佈顯影機緊靠著曝光機', g_base: '掀開高架地板，量水泥底座', g_crate: '卸貨碼頭，堆高機搬出一人多高的木箱', g_fit: '外殼還沒裝上的機台，三個人在接線、核對', g_align: '打開一片面板，用筆電校正機台', g_dice: '薄薄的刀片邊沖水邊切晶圓', g_team: '工程師看著折線圖開會', locker: '更衣室', bay: '黃光區的 3 號機', mask: '阿光的光罩工作台', drawer: '老 K 打開的抽屜', test: '測試區', report: '會議室', sem: '示意圖：電子顯微鏡下的密線，越來越密，最後糊在一起', quarry: '露天石英礦場，前面有兩堆石英砂', refine: '左邊是蒸餾塔，右邊是區熔爐的觀察窗', grow: '長晶廠，前面放著一根矽棒', park: '科學園區裡的晶圓廠', W4: '3 號機', badge: '把識別證放進左胸口袋', book: '案件本', night: '夜裡還在運轉的機台', dust: '台子上的一粒灰塵', tear: '沈課長把拆機單畫掉', phone: '牆上的電話', m5: '5 號機', grain: '放大的灰塵', rod: '一根矽棒' };
const ST = [['mat', '入門：從沙子到晶圓'], ['digital', '數位 IC 設計工程師'], ['analog', '類比 IC 設計工程師'], ['device', '元件工程師'], ['litho', '製程工程師（微影）'], ['integ', '製程整合工程師'], ['equip', '設備工程師'], ['pack', '封裝工程師'], ['test', '測試工程師']];

/* ── 畫面 ── */
let run = 0;
/* 場景圖：「新圖|代替圖」，選第一個真的有的 */
const art = p => { const n = (p || '').split('|').find(x => x && (ART.has(x) || !SOON.has(x))); return !n ? '' : !ART.has(n) && pics[n] ? pics[n] : `<img src="img/${n}.webp" alt="${PIC[n] || ''}">`; };
function stage(p) { const h = art(p); Snd.place(p); app.className = h ? 'wide' : ''; app.innerHTML = (h ? `<div class="scene">${h}</div>` : '') + '<div class="panel" id="panel"></div>'; if (h) $('.scene').onclick = () => $('.box#next')?.click(); }
/* 手快連點兩下：新畫面剛出來的四分之一秒內，第二下不算，才不會漏看一句或誤答 */
/* 把下一步捲出來；手指還按著（正在拖）就等放開再捲 */
const UP = ['pointerup', 'pointercancel']; let held = 0, later = null;
addEventListener('pointerdown', () => { held = 1; }, true); UP.forEach(n => addEventListener(n, () => { held = 0; const f = later; later = null; f?.(); }));
const bring = el => { const go = () => { if (el.isConnected) el.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }; if (held) later = go; else go(); };
let drawn = 0; addEventListener('dragstart', e => e.preventDefault());   // 反白的字、圖片被瀏覽器拖走，操作就斷了
addEventListener('focusin', e => { if (e.target.id !== 'n' || !matchMedia('(pointer:coarse)').matches) return; e.target.form.parentElement.style.paddingBottom = '50vh'; setTimeout(() => e.target.scrollIntoView({ block: 'start', behavior: 'smooth' }), 350); });   // 手機鍵盤升起時，把輸入框捲到上面，送出鈕才不會被蓋住
 addEventListener('click', e => { if (e.isTrusted && e.detail && Date.now() - drawn < 250 && e.target.closest?.('#app')) { e.preventDefault(); e.stopPropagation(); } }, true);
function panel(html, plain) { drawn = Date.now(); getSelection()?.removeAllRanges(); const p = $('#panel'); p.className = 'panel' + (plain ? ' plain' : ''); p.innerHTML = `<div class="in">${html}</div>`; Snd.hush(!!$('.kind,.form,form,.lab,#lab,.eg,.slots', p)); if (scrollY > 60) scrollTo(0, 0); return p; }
/* 所有等待都綁在這一輪；跳到別的節點後，舊的等待不再回應 */
const wait = f => { const id = run; return new Promise(r => f(v => { if (id === run) r(v); })); };
/* 誰在說話：名字.心情；* 是旁白，你 是玩家 */
const face = w => { const [n, m] = w.split('.'); return `img/${m && ART.has(`c_${n}_${m}`) ? `c_${n}_${m}` : 'c_' + n}.webp`; };
const boxed = (who, t, go) => { t = t.replace(/R-27/g, '<span class="nb">R-27</span>'); const n = (who || '*').split('.')[0], tag = go ? 'button type="button"' : 'div', me = n === '你', nar = n === '*', im = n === 'tel' && !ART.has('c_tel') ? '<i class="tel" aria-hidden="true"></i>' : `<img src="${face(who || '')}" alt="">`;
  return `<${tag} class="box ${nar ? 'nar' : me ? 'nar me' : ''}" ${go ? 'id="next"' : ''}>${nar ? `<p>${t}</p>` : me ? `<span><span class="nm">你</span><p>${t}</p></span>` : `${im}<span><span class="nm">${WHO[n]}</span><p>${t}</p></span>`}${go ? '<span class="go">繼續 ▸</span>' : ''}</${go ? 'button' : 'div'}>`; };
const say = (who, t, opts, extra = '') => wait(done => { $('.scene')?.classList.remove('low'); const p = panel(boxed(who, t, !opts) + extra + (opts ? `<div class="reply">${opts.map((o, i) => `<button type="button" class="opt" data-i="${i}">${o}</button>`).join('')}</div>` : ''));
  if (opts) $$('.opt', p).forEach(b => b.onclick = () => { log({ ev: 'reply', to: t, pick: opts[b.dataset.i] }); done(+b.dataset.i); }); else $('#next').onclick = () => done(); });
const press = (html, label = '繼續', plain) => wait(done => { panel(html + `<button type="button" class="btn" id="next">${label}</button>`, plain); $('#next').onclick = () => done(); });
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
/* 算式題：作答一次，之後一起看一次 */
async function ask(id) {
  const it = ITEMS[id], t0 = Date.now(), solo = it.use === 'start'; let first = null; stage(null);
  await wait(done => {
    const p = panel(`<span class="kind ${solo ? 'solo' : ''}">${solo ? '自己來' : '換你做'}</span>${it.ctx ? `<p class="ctx">${it.ctx}</p>` : ''}<p class="q">${it.q}</p>
      <form id="f" autocomplete="off"><div class="num"><input id="n" inputmode="decimal" aria-label="你的答案，單位 ${it.unit}" placeholder="你的答案"><label for="n">${it.unit}</label></div>${it.type === 'dnum' ? `<div class="two">${it.opts.map((x, i) => `<button type="button" class="opt" aria-pressed="false" data-i="${i}">${x}</button>`).join('')}</div>` : ''}<button class="btn" id="ok" disabled>看看對不對</button></form>
      <div id="fb" aria-live="polite"></div>${CALC}${solo ? '<p class="small">這題不給提示，照你現在會的做。</p>' : ''}`, 1);
    wireCalc(); const f = $('#f'), n = $('#n'); let j = null; const chk = () => { $('#ok').disabled = num(n.value) === null || (it.type === 'dnum' && j === null); }; n.oninput = chk;
    const end = (cls, t) => { Snd.play(cls); $$('input,button', f).forEach(x => x.disabled = true); $('#ok').hidden = $('.calc').hidden = true; $('#fb').innerHTML = `<div class="fb ${cls}">${t}</div><button type="button" class="btn" id="next">繼續</button>`; $('#next').onclick = () => done(); $('#next').scrollIntoView({ block: 'nearest' }); };
    $$('.two .opt', f).forEach(b => b.onclick = () => { j = +b.dataset.i; $$('.two .opt', f).forEach(x => { x.classList.toggle('sel', x === b); x.setAttribute('aria-pressed', x === b); }); chk(); });
    f.onsubmit = e => { e.preventDefault(); if ($('#ok').disabled) return; const v = num(n.value), nOk = near(v, it.calc(it.data), it.tol), jOk = it.type !== 'dnum' || j === it.judge(it.data), trap = Object.entries(it.traps || {}).find(([k]) => near(v, +k, .01)); first = nOk && jOk;
      log({ ev: 'answer', id, lp: it.lp, quad: it.quad, use: it.use, try: 1, ok: first, ans: it.type === 'dnum' ? `${v}／${it.opts[j]}` : v, mis: first ? null : trap?.[1] || (nOk ? '判斷' : '算錯'), hints: 0, sec: Math.round((Date.now() - t0) / 1000) });
      if (it.type === 'dnum') $$('.two .opt', f)[it.judge(it.data)].classList.add('ok');
      end(first ? 'ok' : 'hint', `<b>${first ? (solo ? '自己算出來了。' : '對了。') : nOk ? '數字算對了，再看一次判斷。' : it.type === 'dnum' && jOk ? '判斷的方向對，數字再看一次。' : '一起看一次。'}</b>${it.why}`); };
  });
  return first;
}

/* 證明題：判斷＋理由、排序、放工具。一次作答、不提示、做完才看結果 */
async function sheet(id, o = {}) {
  const it = ITEMS[id], t0 = Date.now(), T = ITEMS.b_forge.tools; let v = it.type === 'tier' ? [null, null] : [], ok = false; stage(null);
  const full = () => it.type === 'rank' ? v.length === it.rows.length : it.type === 'pack' ? v.length > 0 : v.every(x => x !== null);
  const right = () => it.type === 'tier' ? v[0] === it.ans && v[1] === it.rans : it.type === 'pack' ? [...v].sort().join('') === it.set : v.every((x, i) => x === it.ans[i]);
  const said = () => it.type === 'tier' ? `${it.opts[v[0]]}／${it.reasons[v[1]]}` : it.type === 'rank' ? v.map(i => it.rows[i][0]).join('') : v.join('');
  const btn = (x, a, on) => `<button type="button" class="opt ${on ? 'sel' : ''}" aria-pressed="${!!on}" data-a="${a}">${x}</button>`;
  const body = () => it.type === 'tier' ? `<div class="reply">${it.opts.map((x, i) => btn(x, `0-${i}`, v[0] === i)).join('')}</div><p class="ctx">因為</p><div class="reply">${it.reasons.map((x, i) => btn(x, `1-${i}`, v[1] === i)).join('')}</div>`
    : it.type === 'rank' ? `<p class="small">照順序點。再點一次可以拿掉。${it.note || ''}</p><div class="reply">${it.rows.map((x, i) => { const n = v.indexOf(i); return `<button type="button" class="opt rk ${n < 0 ? '' : 'sel'}" data-a="0-${i}"><i>${n < 0 ? '' : n + 1}</i><span>${x}</span></button>`; }).join('')}</div>`
    : `<div class="slots"><div class="slot fix" style="display:grid;place-items:center;text-align:center">粗矽<br>${it.base} 個 9</div>${[0, 1, 2].map(i => `<button type="button" class="slot ${v[i] ? 'on' : ''}" data-a="x-${i}" ${v[i] ? `aria-label="拿掉${T[v[i]].name}"` : 'disabled'}>${v[i] ? T[v[i]].name + '<br>✕' : i + 1}</button>`).join('')}</div><div class="tools">${Object.entries(T).map(([k, x]) => `<button type="button" class="tool" data-a="t-${k}" ${v.length > 2 ? 'disabled' : ''}><b>${x.name}</b><span>${x.tip}</span></button>`).join('')}</div>`;
  await wait(done => { const p = panel(`<span class="kind solo">自己解</span>${it.ctx ? `<p>${it.ctx}</p>` : ''}${it.fig ? V[it.fig]() : ''}<p class="q">${it.q}</p><div id="bd"></div><button type="button" class="btn" id="ok" disabled>${o.last ? '送出，看結果' : '送出，下一題'}</button><p class="small">這裡沒有提示。兩題都對，就拿到證明。</p>`, 1);
    const draw = () => { $('#bd').innerHTML = body(); $('#ok').disabled = !full(); $$('[data-a]', p).forEach(b => b.onclick = () => { const [a, c] = b.dataset.a.split('-');
      if (it.type === 'rank') { const n = v.indexOf(+c); n < 0 ? v.push(+c) : v.splice(n, 1); } else if (a === 't') v.push(c); else if (a === 'x') v.splice(+c, 1); else v[+a] = +c; draw(); }); };
    draw(); $('#ok').onclick = () => { ok = right(); log({ ev: 'answer', id, lp: it.lp, quad: it.quad, use: it.use, try: 1, ok, ans: said(), mis: null, hints: 0, sec: Math.round((Date.now() - t0) / 1000) }); done(); }; });
  return ok;
}

/* ── 煉沙：先排、再猜、才啟動 ── */
async function forge() {
  const it = ITEMS.b_forge, T = it.tools; stage('refine'); $('.scene').classList.add('low'); let sl = [], guess = null, hintN = 0;
  await wait(done => { const draw = (msg = '', bar = 0) => { const y = scrollY; drawn = Date.now();
    Snd.hush(true); const p = $('#panel'); p.className = 'panel'; p.innerHTML = `<p class="q">把矽煉到 ${it.goal} 個 9。最多放三座工具。</p>
      <div class="slots"><div class="slot fix" style="display:grid;place-items:center;text-align:center">粗煉的矽<br>${it.base} 個 9</div>${[0, 1, 2].map(i => `<button type="button" class="slot ${sl[i] ? 'on' : ''}" data-i="${i}" ${sl[i] ? `aria-label="拿掉${T[sl[i]].name}"` : 'disabled'}>${sl[i] ? T[sl[i]].name + '<br>✕' : i + 1}</button>`).join('')}</div>
      <div class="tools">${Object.entries(T).map(([k, t]) => `<button type="button" class="tool" data-k="${k}" ${sl.length > 2 ? 'disabled' : ''}><b>${t.name}</b><span>${t.tip}</span><small>${t.note}</small></button>`).join('')}</div>
      ${sl.length ? `<p class="ctx" style="margin-bottom:0">啟動前先猜：出來是幾個 9？</p><div class="chips">${[2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map(n => `<button type="button" data-n="${n}" class="${guess === n ? 'sel' : ''}" aria-pressed="${guess === n}">${n}</button>`).join('')}</div>` : ''}
      <button type="button" class="btn gold" id="fire" ${guess && sl.length ? '' : 'disabled'}>啟動爐子</button>
      <div aria-live="polite">${bar ? `<div class="nines" role="img" aria-label="${bar} 個 9">${Array.from({ length: 11 }, (_, i) => `<i class="${i < bar ? 'on' : ''} ${i === it.goal - 1 ? 'goal' : ''}">9</i>`).join('')}</div>` : ''}${msg}</div>
      <p class="small">找到 ${S.ways.length}/3 種過法。工具的效果是教學值。<button type="button" class="lnk" id="call">問炎叔</button></p>${S.ways.length ? '<button type="button" class="btn" id="next">就用這批矽</button>' : ''}`;
    scrollTo(0, y);
    $$('.tool', p).forEach(b => b.onclick = () => { sl.push(b.dataset.k); guess = null; draw(); }); $$('button.slot', p).forEach(b => b.onclick = () => { sl.splice(+b.dataset.i, 1); guess = null; draw(); });
    $$('.chips button', p).forEach(b => b.onclick = () => { guess = +b.dataset.n; draw(msg, bar); });
    $('#call').onclick = () => { const h = ['還差幾個 9？先看哪一座去得最多。', '一座去到千分之一，等於多幾個 9？', '蒸餾塔吃液體，區熔爐吃矽棒。誰先？'][Math.min(hintN++, 2)]; log({ ev: 'hint', id: 'b_forge', n: hintN }); draw(boxed('yan', h)); };
    if ($('#clr')) $('#clr').onclick = () => { sl = []; guess = null; draw(); $('.slots').scrollIntoView({ block: 'center', behavior: 'smooth' }); };
    if ($('#next')) $('#next').onclick = () => done();
    $('#fire').onclick = () => { if (sl.includes('W')) S.wash = 1; const bad = sl.some((k, i) => k === 'D' && sl.slice(0, i).includes('Z')), out = it.base + sl.reduce((a, k) => a + T[k].plus, 0), key = [...sl].join(''), hit = guess === out && !bad, win = hit && out >= it.goal; Snd.play(bad ? 'hint' : sl.includes('Z') ? 'fire' : 'dial');   // 有區熔爐才有爐子聲
      log({ ev: 'forge', id: 'b_forge', lp: it.lp, quad: it.quad, use: it.use, set: key, guess, out: bad ? null : out, ok: win }); let m;
      if (bad) m = '<div class="fb hint"><b>爐子停住了</b>矽已經長成棒子，進不了蒸餾塔。換一下順序。<button type="button" class="btn sec" id="clr">清空重排</button></div>';
      else if (win) { const neu = !S.ways.includes(key); if (neu) { S.ways.push(key); } m = `<div class="fb ok"><b>${out} 個 9，猜得準，也過了。</b>${neu ? (S.ways.length < 3 ? '還有別的過法，想找就繼續。' : '三種過法都找到了。') : '這種過法找過了。'}</div>`; }
      else if (out >= it.goal) m = `<div class="fb hint"><b>到了 ${out} 個 9，你猜 ${guess} 個。</b>每一座各多了幾個 9？再猜一次，猜準才算。</div>`;
      else m = `<div class="fb hint"><b>${guess === out ? '猜得準，' : ''}出來是 ${out} 個 9。</b>離 ${it.goal} 個 9 還差 ${it.goal - out} 個。</div>`;
      save(); draw(m, bad ? 0 : out); $('.fb')?.scrollIntoView({ block: 'nearest' }); }; }; draw(); });
}

/* ── 共用段落 ── */
const example = label => { stage(null); const d = ITEMS.a_example.data; log({ ev: 'example', id: 'a_example', lp: ITEMS.a_example.lp, quad: 'Q1' });
  return press(`<span class="kind">看示範</span><div class="eg"><b>3 號機，最細能印幾奈米？</b><table class="sp"><tr><td>光的波長 λ</td><td>${d.lam} nm</td></tr><tr><td>NA：鏡頭收光的能力</td><td>${d.NA}</td></tr><tr><td>k₁：製程做得多精細</td><td>${d.k1}</td></tr></table>
      <p class="f">最細線寬 ＝ k₁ × λ ÷ NA</p><ol><li>波長越短，線越細，所以 λ 乘在上面。</li><li>鏡頭收得到越斜的光，線越細，所以 NA 放在除號後面。</li><li>${d.k1} × ${d.lam} ＝ ${+(d.k1 * d.lam).toFixed(1)}</li><li>${+(d.k1 * d.lam).toFixed(1)} ÷ ${d.NA} ≈ <b>${Math.round(d.k1 * d.lam / d.NA)} nm</b></li></ol></div>`, label, 1); };
const tune = () => wait(done => { stage(null); const it = ITEMS.a_tune; panel(`<h2>${it.q}</h2><p>${it.ctx}</p><div id="lab"></div><div id="tail" aria-live="polite"></div>`, 1);
  LABS.tune($('#lab'), () => { log({ ev: 'lab', name: 'tune' }); $('#tail').innerHTML = `<div class="fb ok">${it.why}</div><p class="small">教學模擬，其他製程條件固定。真實機台的光和鏡頭成套，有些組合買不到。</p><button type="button" class="btn" id="next">繼續</button>`; $('#next').onclick = () => done(); setTimeout(() => $('#next')?.scrollIntoView({ block: 'end', behavior: 'smooth' }), 500); }, log); });
/* 自己設提醒：連結由學生自己按，頁面不送出任何資料 */
const PAGE = 'https://claude.ai/artifact/8UXZjdkhwBZNZyy6JLrBmo';
const remind = (a, b) => { const d = new Date(Date.now() + 864e5), f = `${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, '0')}${String(d.getDate()).padStart(2, '0')}`, t = `NOUS Fab：${a}`, s = b;
  return `<div class="rem"><a class="btn sec" id="cal" target="_blank" rel="noopener" href="https://calendar.google.com/calendar/render?action=TEMPLATE&text=${encodeURIComponent(t)}&dates=${f}T200000/${f}T201000&recur=${encodeURIComponent('RRULE:FREQ=DAILY;INTERVAL=2;COUNT=3')}&details=${encodeURIComponent(s + '\n' + PAGE)}">加進 Google 日曆，提醒三次</a><button type="button" class="btn sec" id="cpy" data-t="${esc(`${t}。${s} ${PAGE}`)}">複製提醒，傳給自己</button><p class="small">明天、三天後、五天後，晚上 8 點。進度存在這台裝置的瀏覽器，用同一個打開。</p></div>`; };
const wireRemind = () => { $('#cal').onclick = () => log({ ev: 'remind', by: 'cal' }); $('#cpy').onclick = async e => { const b = e.target; log({ ev: 'remind', by: 'copy' }); let ok = false; try { await navigator.clipboard.writeText(b.dataset.t); ok = true; } catch (x) {} b.textContent = ok ? '複製好了，貼給自己吧' : b.dataset.t; }; };
