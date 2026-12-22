/* 序章 Go To Fab：流程。每個節點是一段 async 腳本；重新整理會回到目前節點的開頭。 */
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const KEY = 'nous.fab.v4.prologue', app = $('#app'), dlg = $('#dlg'), din = $('#dlg-in');
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const fresh = () => ({ v: 1, node: 'film', door: '', f: {}, sig: [], clue: {}, bag: [], done: {}, m: {}, ways: [], ev: [], act: 0, day: today(), shift: 0, stops: 0, rest: 0 });
const today = () => new Date().toLocaleDateString('sv');
const now = () => { const d = new Date(Date.now() + S.shift * 864e5); return d.toLocaleDateString('sv'); };
let S; try { S = JSON.parse(localStorage.getItem(KEY)); } catch (e) {} if (!S || S.v !== 1) S = fresh();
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
const lab = (name, head, tail = '') => wait(done => { $('.scene')?.classList.add('low'); panel(`<p class="q">${head}</p><div id="lab"></div><div id="tail" aria-live="polite"></div>`); LABS[name]($('#lab'), () => { log({ ev: 'lab', name }); $('#tail').innerHTML = `${tail}<button type="button" class="btn" id="next">繼續</button>`; $('#next').onclick = () => done(); setTimeout(() => $('#next')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }), 700); }, log); });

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
      <div id="fb" aria-live="polite"></div>${isN ? CALC : ''}${solo ? `<p class="small">${it.use === 'proof' ? '驗收不給提示。兩題都對，才拿得到證明。' : '這題不給提示，照你現在會的做。'}</p>` : ''}`, isN || o.plain);
    wireCalc(); const fb = $('#fb');
    const end = (cls, t, label = '繼續') => { fb.innerHTML = `${t ? `<div class="fb ${cls}">${t}</div>` : ''}<button type="button" class="btn" id="next">${label}</button>`; $('#next').onclick = () => done(); $('#next').scrollIntoView({ block: 'nearest' }); };
    const hint = () => { const h = it.hints?.[Math.min(hints, 1)]; hints++; return h; };
    if (!isN) $$('.reply .opt', p).forEach(b => b.onclick = () => { const i = +b.dataset.i, ok = i === it.ans; res.pick = i; rec(ok, it.opts[i], it.mis?.[i]);
      if (it.late) { b.classList.add('sel'); $$('.reply .opt', p).forEach(x => x.disabled = true); return end('', '', '算算看'); }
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
const go = async n => { run++; S.node = n; S.day = now(); log({ ev: 'enter' }); $('#bar').hidden = n === 'film'; $('.film')?.remove(); $('#where').textContent = N[n].w; if (dlg.open) dlg.close(); scrollTo(0, 0); await N[n].f(); };
const clue = (k, t) => { S.clue[k] = t; save(); };
const clues = () => Object.values(S.clue).map((t, i) => `<div class="clue"><b>線索 ${i + 1}</b>${t}</div>`).join('');
const note = t => `<div class="note">${t}<em>R.</em></div>`;
const N = {
  film: { w: 'Go To Fab', f: film },
  /* 門 A */
  A1: { w: '第 1 場　更衣室', async f() { S.door = S.door || 'A'; stage('locker');
    await say('guang', '新來的？先穿好，三分鐘後進去。'); await lab('dress', '幫自己穿上無塵衣'); 
    await say('kui', '你也是今天報到？我是小葵，測試組。'); await say('kui', '聽說 3 號機試產卡三天了，良率上不去。');
    const r = await say('guang', '進去之前，你想先知道什麼？', ['哪裡出了問題？', '這件事誰在負責？']);
    like(r ? 'integ' : 'litho'); S.sig.push(r ? '進廠前，你先問誰在負責' : '進廠前，你先問哪裡出了問題');
    await say('guang', r ? '沈課長。他就在裡面等你。' : '所有人都說是機台。你猜呢？'); gain('新任務', '找出 3 號機卡住的原因'); go('A2'); } },
  A2: { w: '第 2 場　黃光區', async f() { stage('bay'); if (S.done.B && !S.done.join) { S.done.join = 1; await say('shen', '外面走進來的？剛好，3 號機缺人。'); gain('新任務', '找出 3 號機卡住的原因'); }
    await say('shen', '新設計在 3 號機試產，良率上不去。'); await say('shen', '三個人查了三天。給你十分鐘。');
    const r = await say('shen', '告訴我，你想先看哪裡？', ['光罩上的圖案', '3 號機的運轉紀錄', '壞掉晶片的測試數據']);
    const k = ['litho', 'equip', 'test'][r]; like(k, 2); S.first = ['guang', 'k', 'kui'][r]; S.sig.push(`進黃光區，你第一個想看${['光罩上的圖案', '機台的運轉紀錄', '測試數據'][r]}`);
    await say('shen', ['好，阿光那裡有光罩。去吧。', '好，老 K 管機台。去找他。', '好，小葵手上有數據。去吧。'][r]); go('C_' + S.first); } },
  C_guang: { w: '調查　光罩工作台', async f() { stage('mask'); await say('guang', '這張是新設計的光罩。線密了不少。'); await ask('a_mask'); await lab('diffraction', '把線距拉密，看光往哪裡走', '<div class="fb ok">線排得越密，光散得越斜。鏡頭收不到兩旁的光，就印不出圖案。</div>');
    clue('guang', '新設計的線密很多，光散得很斜，剛好擠在鏡頭邊緣。'); await say('guang', '光擠在邊緣，會發生什麼事？你猜呢？'); go('hub'); } },
  C_k: { w: '調查　3 號機旁', async f() { stage('drawer'); await say('k', '又來一個說我機台壞掉的？來，自己看。'); await say('k', '上一代產品今天也在這台跑，良率正常。'); await ask('a_focus'); await lab('focus', '把焦距拉偏一點點', '<div class="fb ok">同樣的偏移，粗線還看得清楚，細線已經糊了。</div>');
    clue('k', '上一代產品在同一台機器上一切正常。焦距偏一點點，細線先糊。'); await say('k', '對了，抽屜裡有張紙條，不曉得誰留的。'); gain('道具', 'R. 的字條');
    await press(note('不是機器，是光。') + boxed('k', '這個 R. 是誰，我也想知道。')); go('hub'); } },
  C_kui: { w: '調查　測試區', async f() { stage('test'); await say('kui', '壞掉的 200 顆我都拆開看了，厲害吧。'); await ask('a_layer'); await lab('layers', '小葵的數據'); await ask('a_share'); stage('test');
    clue('kui', '200 顆壞掉的晶片，有 180 顆壞在最細的 45 nm 那一層。'); await say('kui', '九成都在最細的那層。欸，我先發現的喔。'); go('hub'); } },
  hub: { w: '第 3 場　調查', async f() { const all = [['guang', '找阿光', '光罩上的圖案'], ['k', '找老 K', '3 號機的運轉紀錄'], ['kui', '找小葵', '測試數據']], left = all.filter(x => !S.clue[x[0]]), n = 3 - left.length; stage(null);
    if (!left.length) return go('A3');
    const r = await wait(done => { const p = panel(`<h2>${n < 2 ? '還差一塊線索' : '線索夠了'}</h2><p>${n < 2 ? '再找一個人，就能開始推理。' : '可以去推理，也可以再多查一處。'}</p>${clues()}${n > 1 ? '<button type="button" class="btn" data-k="A3">我要推理了</button>' : ''}${left.map(x => `<button type="button" class="stop" data-k="${x[0]}"><img src="img/c_${x[0]}.webp" alt="" style="object-fit:contain;background:var(--bg)"><span><b>${x[1]}</b>${x[2]}</span></button>`).join('')}`, 1); $$('[data-k]', p).forEach(b => b.onclick = () => done(b.dataset.k)); });
    log({ ev: 'hub', pick: r, have: n }); if (r === 'A3') return go('A3'); if (n > 1) { S.sig.push('線索夠了，你還是多查了一處'); like('integ'); } like({ guang: 'litho', k: 'equip', kui: 'test' }[r]); go('C_' + r); } },
  A3: { w: '第 3 場　推理', async f() { stage(null); await ask('a_deduce', { plain: 1, pre: clues() }); stage('mask'); await say('guang', '說得通。可是沈課長只看數字。'); go('A4'); } },
  A4: { w: '第 4 場　算一次', async f() { stage('mask'); S.guess = (await ask('a_guess')).pick; save(); const r = await say('guang', '猜完了，換算的。你想怎麼開始？', ['先看你怎麼算', '我直接算']); go(r ? 'A4d' : 'A4x'); } },
  A4x: { w: '第 4 場　看阿光算', async f() { stage(null); const d = ITEMS.a_example.data; log({ ev: 'example', id: 'a_example', lp: ITEMS.a_example.lp, quad: 'Q1' });
    await press(`<span class="kind">看示範</span><div class="eg"><b>一台老機台，最細能印幾 nm？</b><table class="sp"><tr><td>光的波長 λ</td><td>${d.lam} nm</td></tr><tr><td>NA：鏡頭收光的能力</td><td>${d.NA}</td></tr><tr><td>k₁：製程做得多精細</td><td>${d.k1}</td></tr></table>
      <p class="f">最細線寬 ＝ k₁ × λ ÷ NA</p><ol><li>波長越短，線越細，所以 λ 乘在上面。</li><li>鏡頭收的光越多，線越細，所以 NA 放在除號後面。</li><li>0.3 × 248 ＝ 74.4</li><li>74.4 ÷ 0.8 ＝ <b>93 nm</b></li></ol></div>`, '換 3 號機，我來試', 1);
    await ask('a_s1', { plain: 1 }); await ask('a_s2'); await ask('a_s3'); go('A4m'); } },
  A4d: { w: '第 4 場　直接算', async f() { const r = await ask('a_direct'); if (r.ok) return go('A4m'); await press('<h2>看一次阿光怎麼拆</h2><p>三個數各站哪裡，看一台老機台的例子就清楚了。</p>', '看示範', 1); go('A4x'); } },
  A4m: { w: '第 4 場　43 和 45', async f() { stage(null); await wait(done => { panel('<h2>3 號機的極限，和這次的設計</h2><div id="lab"></div><button type="button" class="btn" id="next">繼續</button>', 1); LABS.margin($('#lab'), () => {}); if (S.guess === 1) $('#lab').insertAdjacentHTML('beforeend', '<div class="fb ok">你一開始猜「勉強印得出來」，猜對了。</div>'); $('#next').onclick = () => done(); }); go('A4s'); } },
  A4s: { w: '第 4 場　2 號機', async f() { const r = await ask('a_solo'); if (S.m.A === undefined) S.m.A = r.first ? 1 : 0; save();
    if (!r.first) { const c = await wait(done => { panel('<h2>要再試一台嗎？</h2><p>換一台機台，同樣的算法。也可以先去回報。</p><button type="button" class="btn" data-i="1">再試一台</button><button type="button" class="btn sec" data-i="0">先去回報</button>', 1); $$('[data-i]').forEach(b => b.onclick = () => done(+b.dataset.i)); }); log({ ev: 'again', id: 'a_again', pick: c }); if (c) await ask('a_again'); }
    go('A5'); } },
  A5: { w: '第 5 場　回報', async f() { stage('report'); let r = await say('shen', '十分鐘到了。先查哪裡？', ['查光：最細的線太靠近極限', '查機台：再調一調就好']);
    if (r) { await say('shen', '上一代在同一台機器上很正常。再想想？'); await say('shen', '好，再說一次。先查哪裡？', ['查光：最細的線太靠近極限']); }
    await say('shen', '證據呢？', ['極限約 43 nm，設計是 45 nm，只剩一點餘裕']); await say('shen', '三天，三個人，沒有人這樣講。'); await say('shen', '明天開始，你跟阿光。'); await say('k', '上一個這樣講的人，後來去推那道牆了。');
    S.done.A = now(); gain('道具', '實習日誌'); go('card'); } },
  /* 門 B */
  B1: { w: '白沙熔原　沙丘', async f() { S.door = S.door || 'B'; stage('dunes'); await say(null, '眼前全是白沙。遠方有一座塔，塔頂藏在霧裡。'); await say('yan', '想進那座城？城裡只收夠純的矽。'); await ask('b_nines');
    const r = await say('yan', '你腳下的沙，就是起點。先看什麼？', ['沙子怎麼變純', '那座塔是什麼']); like(r ? 'integ' : 'mat', 1); S.sig.push(r ? '站在沙丘上，你先問遠方的塔' : '站在沙丘上，你先問沙子怎麼變純'); like('mat', 1);
    await say('yan', r ? '晶圓城。塔頂那層，還沒有人上去過。' : '用火、用塔、用耐心。跟我來。'); await ask('b_read'); gain('新任務', '把矽煉到 9 個 9'); go('B2'); } },
  B2: { w: '白沙熔原　煉沙', async f() { stage('forge'); await say('yan', '沙子先用高溫變成粗矽，才 2 個 9。'); await say('yan', '城門要 9 個 9。工具在這，你來排。'); await forge(); await say('yan', '這爐燒得漂亮。有張訂單，你自己看。'); go('B3'); } },
  B3: { w: '白沙熔原　訂單', async f() { const r = await ask('b_solo'); if (S.m.B === undefined) S.m.B = r.first ? 1 : 0; save();
    if (!r.first) { const c = await wait(done => { panel('<h2>要再試一批嗎？</h2><p>換一批料，同樣的比法。也可以先往前走。</p><button type="button" class="btn" data-i="1">再試一批</button><button type="button" class="btn sec" data-i="0">先往前走</button>', 1); $$('[data-i]').forEach(b => b.onclick = () => done(+b.dataset.i)); }); log({ ev: 'again', id: 'b_again', pick: c }); if (c) await ask('b_again'); }
    go('B4'); } },
  B4: { w: '霧鏡峽谷　橋邊', async f() { stage('canyon'); await say(null, '峽谷上有座橋，只搭到一半。橋頭釘著一張字條。'); gain('道具', '峽谷邊的字條'); await press(note('霧鏡峽谷的光，<br>比你想的還細。')); await say('yan', '橋還在搭。R. 在城裡也留過一張。'); S.done.B = now(); gain('地圖', '白沙熔原'); go('card'); } },
  /* 共用 */
  card: { w: '實習日誌', async f() { stage(null); await wait(done => { panel(cardHTML() + `<h3>證明櫃</h3>${cabHTML()}<button type="button" class="btn" id="next">收進日誌</button>`, 1); $('#next').onclick = () => done(); }); go('stop'); } },
  stop: { w: '停一下', f: stop }, 
  next: { w: '下一個班', async f() { stage('report'); await say('shen', '下一代產品來了。線寬 30 nm，下個月試產。'); await say('shen', '3 號機最細約 43 nm。你排給我看。'); await ask('n_plan', { plain: 1 }); like('integ', 2); S.sig.push('你留下來排了下一代產品的製程');
    stage('report'); await say('shen', '兩張光罩，兩次印。可以，照你的排。'); await say('k', '兩次要對準。差一點點，線就黏在一起。'); S.done.next = 1; go('stop'); } },
  wall: { w: '牆　第一輪', async f() { if (S.via === 'riddle') { stage('drawer'); await say('k', '抽屜最底下，還有一張。字跡一樣。'); await press(note('光有一道牆。<br>我量過它在哪裡。')); }
    stage('wall'); await say('guang', '這道牆，是光給的。先找出它在哪裡。'); let r = await ask('w_wall'); if (!r.ok) { await press('<h2>換一台再找一次</h2><p>同樣的牆，換一顆鏡頭。</p>', '再試一次', 1); r = await ask('w_wall2'); }
    await ask('w_push', { plain: 1 }); stage('wall'); like('litho', 2); S.done.wall = 1; if (r.ok) { S.done.ring = 1; gain('金環', '第一道牆的金環'); }
    await press(`${r.ok ? '<div class="fb hint"><b>你拿到第一道牆的金環</b>牆的位置，是你自己算出來的。</div>' : '<div class="fb hint"><b>牆還在這裡</b>下次再來，自己算出位置，金環就是你的。</div>'}<div class="clue"><b>R. 是誰</b>瑞利（Lord Rayleigh），英國物理學家。1879 年，他提出一個標準，判斷兩個光點能不能分開。今天算最細線寬的式子，就從這裡延伸。</div>`);
    S.done.riddle = 1; await say('guang', '他量出牆在哪裡。後來的人，一直在推它。'); go('stop'); } },
  map: { w: '晶圓城　九個工作站', async f() { stage(null); const t = top2(); await wait(done => { const draw = () => { panel(`<h2>進廠，九個工作站</h2><p>${t.length ? '亮起來的兩站，最像你今天先看的方向。' : '走過序章，這裡會為你亮起兩站。'}想先去哪一站？點一下。</p><div class="sts">${ST.map(([k, n]) => `<button type="button" class="st ${t.includes(k) ? 'top' : ''} ${S.want === k ? 'want' : ''}" data-k="${k}" aria-pressed="${S.want === k}">${n}<small>${S.want === k ? '想先去' : '改版中'}</small></button>`).join('')}</div>
      <h3>走過的地圖</h3><div class="cab"><div class="slotc ${S.done.B ? 'on' : ''}">白沙熔原<br>${S.done.B ? '點亮了' : '還沒走'}</div><div class="slotc">霧鏡峽谷<br>建造中</div><div class="slotc">雷鳴高原<br>建造中</div></div><button type="button" class="btn" id="next">回到停點</button>`, 1);
      $$('.st').forEach(b => b.onclick = () => { S.want = b.dataset.k; log({ ev: 'want', k: S.want }); const y = scrollY; draw(); scrollTo(0, y); }); $('#next').onclick = () => done(); }; draw(); }); S.done.map = 1; go('stop'); } },
  pref: { w: '讓偏好卡更準', async f() { for (const id of ['x_time', 'x_name']) { stage(null); await ask(id, { plain: 1 }); const r = await wait(done => { panel(`<h2>這個現象，你想多看一點嗎？</h2><p>${ITEMS[id].why}</p><div class="reply">${['想，還有很多想問的', '還好，知道就好', '先看別的'].map((x, i) => `<button type="button" class="opt" data-i="${i}">${x}</button>`).join('')}</div>`, 1); $$('.opt').forEach(b => b.onclick = () => done(+b.dataset.i)); }); log({ ev: 'interest', id, r }); if (r === 0) { like(ITEMS[id].field, 3); S.sig.push(id === 'x_time' ? '你想多看晶圓怎麼走完上千道步驟' : '你想多看電晶體真正的大小'); } }
    S.done.pref = 1; go('card'); } },
  bye: { w: '今天先到這', f: bye }, back: { w: '歡迎回來', f: back },
  proofA: { w: '隔天驗收', f: () => proof('A') }, proofB: { w: '隔天驗收', f: () => proof('B') }
};

const CERT = { A: ['算得出一台機台能印多細', '換兩台沒看過的機台，沒有提示，自己算出最細線寬，也判斷了能不能接。'], B: ['看得出一批矽夠不夠純', '換兩種沒看過的元件，沒有提示，自己比出雜質和摻雜差幾倍，也判斷了能不能用。'] };
function cardHTML() { const t = top2().map(k => ST.find(s => s[0] === k)[1]); return `<div class="pcard"><header><p>初版偏好卡</p><h2>${t.length ? '你好像對這裡有興趣' : '還在認識你'}</h2></header><section>${t.length ? `<ul>${t.map(x => `<li><b>${x}</b></li>`).join('')}</ul>` : ''}${S.sig.length ? `<h3>我是這樣看出來的</h3><ul>${[...new Set(S.sig)].slice(-5).map(x => `<li>${x}</li>`).join('')}</ul>` : ''}<p class="small">這張卡只寫興趣，不寫能力。你走得越多，它越準。</p></section></div>`; }
function cabHTML() { return `<div class="cab">${['A', 'B'].map(k => `<div class="slotc ${S.done['cert' + k] ? 'on' : ''}">${CERT[k][0]}<br><small>${S.done['cert' + k] ? '拿到了' : S.done[k] ? '明天可以來驗收' : '走完這扇門就開放'}</small></div>`).join('')}<div class="slotc ${S.done.ring ? 'on' : ''}">牆　第一輪<br><small>${S.done.ring ? '金環' : '自己找出牆的位置'}</small></div></div>`; }

/* ── 停點：可選的拉力隨機抽三種，記錄出現過哪些、選了哪個 ── */
function pulls() { const d = S.done, coin = Math.random() < .5, p = [];
  if (d.A && !d.next) p.push(['story', 'next', 'report', '下一代產品，線寬 30 nm', '3 號機印不出來。沈課長在等你。']);
  if (d.A && !d.wall) p.push(coin ? ['riddle', 'wall', 'drawer', 'R. 到底是誰？', '老 K 的抽屜裡，還有一張字條。'] : ['wall', 'wall', 'wall', '去看看那道牆', '第一輪，今天就能挑戰。']);
  if (!d.A) p.push(coin ? ['riddle', 'A2', 'drawer', 'R. 的另一張字條', '有人說，在 3 號機旁邊的抽屜裡。'] : ['door', 'A2', 'gate', '走進城門', '廠裡的 3 號機出了狀況，正缺人。']);
  if (!d.B) p.push(['door', 'B1', 'dunes', '走走看另一扇門', '從一粒沙開始，走到晶圓城。']);
  const w = stNext(); if (w) p.push(w);
  if (!d.map) p.push(['collect', 'map', 'gate', '進廠看九個工作站', '有兩站，已經為你亮起來。']);
  if (!d.pref) p.push(['pref', 'pref', 'doors', '讓偏好卡更準', '兩個現象，一分鐘。']);
  if (d.map && !w) p.push(['work', 'map', 'gate', '回到九個工作站', '每一站都有一件事在等人。']);
  return p.map(x => [Math.random(), x]).sort((a, b) => a[0] - b[0]).slice(0, 3).map(x => x[1]); }
async function stop() { stage(null); if (S.act - S.rest > 2700) { S.rest = S.act; log({ ev: 'rest_card' }); await press('<h2>休息一下？</h2><p>你已經玩了一陣子。起來走走，喝口水，進度都在。</p>', '知道了', 1); }
  const p = pulls(); S.stops++; log({ ev: 'stop', n: S.stops, shown: p.map(x => x[0]), min: +(S.act / 60).toFixed(1) });
  const r = await wait(done => { panel(`<h2>${p.length ? '接下來，你想去哪裡？' : '序章都走完了'}</h2>${p.length ? '' : '<p>明天先來驗收，把證明帶走。</p>'}${p.map((x, i) => `<button type="button" class="stop" data-i="${i}"><img src="img/${x[2]}.webp" alt=""><span><b>${x[3]}</b>${x[4]}</span></button>`).join('')}<button type="button" class="btn sec" data-i="-1">今天先到這</button>`, 1); $$('[data-i]').forEach(b => b.onclick = () => done(+b.dataset.i)); });
  log({ ev: 'stop_pick', n: S.stops, pick: r < 0 ? 'bye' : p[r][0], pos: r }); if (r < 0) { S.wait = p[0] || null; return go('bye'); } S.via = p[r][0]; go(p[r][1]); }
async function bye() { stage(null); const d = S.done, did = [d.A && '找出 3 號機卡住的原因', S.m.A && '不看提示，算出 2 號機的極限', d.next && '排了 30 nm 產品的製程', d.ring && '自己找出牆的位置，拿到金環', d.B && `把矽煉到 9 個 9，找到 ${S.ways.length} 種過法`, S.m.B && '不看提示，判斷了一張訂單', ...stDid()].filter(Boolean), can = ['A', 'B'].filter(k => d[k] && !d['cert' + k]);
  await wait(done => { const p = panel(`<h2>今天，你做到了</h2><ul>${did.map(x => `<li><b>${x}</b></li>`).join('') || '<li>走進了 Fab</li>'}</ul>${can.length || S.wait || stDid().length ? `<h3>明天有什麼在等你</h3><ul>${can.map(k => `<li>驗收：${CERT[k][0]}</li>`).join('')}${stDid().slice(0, 3).map(x => `<li>驗收：${x}</li>`).join('')}${S.wait ? `<li>${S.wait[3]}</li>` : ''}</ul>` : ''}
    <form id="why"><h3>今天為什麼停在這裡？</h3><div class="chips">${['時間到了', '累了', '這裡剛好一段落', '有點難', '沒那麼想看'].map(x => `<button type="button">${x}</button>`).join('')}</div><label for="tx"><b>用一句話說，你剛才在做什麼？</b></label><textarea id="tx" maxlength="200"></textarea><button class="btn">送出</button></form><button type="button" class="lnk" id="rt">回到停點</button>`, 1); let w = null;
    $$('.chips button', p).forEach(b => b.onclick = () => { w = b.textContent; $$('.chips button', p).forEach(x => x.classList.toggle('sel', x === b)); });
    $('#why').onsubmit = e => { e.preventDefault(); log({ ev: 'bye', why: w, say: $('#tx').value.trim() }); $('#why').innerHTML = '<div class="fb ok"><b>收到，謝謝你。</b>進度都存好了，隨時可以關掉。</div>'; }; $('#rt').onclick = () => done(); }); go('stop'); }
async function back() { stage(null); const can = ['A', 'B'].filter(k => S.done[k] && S.done[k] < now() && !S.done['cert' + k] && !S.done['try' + k]), keep = S.wait && !S.done[S.wait[1]] ? S.wait : null, mid = S.mid && !['stop', 'bye', 'back', 'film', 'card'].includes(S.mid) ? S.mid : null;
  const r = await wait(done => { panel(`<h2>歡迎回來</h2><p>${mid ? `上次你走到「${N[mid].w.replace('　', '，')}」。` : '上次的進度都在。'}</p>${mid ? '<button type="button" class="btn" data-g="mid">接著上次的地方</button>' : ''}${can.map(k => `<button type="button" class="stop" data-g="proof${k}"><img src="img/${k === 'A' ? 'mask' : 'forge'}.webp" alt=""><span><b>驗收：${CERT[k][0]}</b>兩題，沒有提示。都對就拿到證明。</span></button>`).join('')}${stProof().slice(0, 3).map(id => `<button type="button" class="stop" data-g="prf:${id}"><img src="img/${STN[LPS[id].k].pic}.webp" alt=""><span><b>驗收：${LPS[id].p.name}</b>兩題，沒有提示。都對就拿到證明。</span></button>`).join('')}${keep ? `<button type="button" class="stop" data-g="keep"><img src="img/${keep[2]}.webp" alt=""><span><b>${keep[3]}</b>${keep[4]}</span></button>` : ''}<button type="button" class="btn sec" data-g="stop">看看其他的</button>`, 1); $$('[data-g]').forEach(b => b.onclick = () => done(b.dataset.g)); });
  log({ ev: 'back_pick', pick: r }); if (r === 'keep') S.via = keep[0]; go(r === 'mid' ? mid : r === 'keep' ? keep[1] : r); }
async function proof(k) { const x = k.toLowerCase(), a = await ask(`p_${x}1`), b = await ask(`p_${x}2`, { last: 1 }), ok = a.ok && b.ok; S.done['try' + k] = now(); if (ok) { S.done['cert' + k] = now(); gain('證明', CERT[k][0]); } log({ ev: 'proof', k, ok }); stage(null);
  await press(ok ? `<div class="cert"><p>NOUS Fab 證明</p><h2>${CERT[k][0]}</h2><p>${CERT[k][1]}</p><p class="small">${now()}　原型測試用</p></div>` : `<h2>今天先看懂這兩題</h2>${[a, b].map((r, i) => `<div class="fb ${r.ok ? 'ok' : 'hint'}"><b>第 ${i + 1} 題${r.ok ? '，對了' : ''}</b>${ITEMS[`p_${x}${i + 1}`].why}</div>`).join('')}<p>位置幫你留著。新的兩題準備好，就會放在這裡。</p>`, '收進日誌', 1); go('stop'); }

/* ── 開頭影片與兩扇門 ── */
const CAP = [[0, 4, '一顆手機處理器裡，<br>有將近兩百億個開關。'], [4, 9, '平均一個，<br>比一顆流感病毒還小。'], [9, 14, '它們從沙子開始。'], [14, 20, '<small>沈課長</small>「3 號機的試產又卡住了。<br>新人到了沒？」'], [20, 25, '塔頂那一層，<br>人類還沒推過去。']];
function film() { app.innerHTML = ''; app.className = ''; const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, el = document.createElement('div'); el.className = 'film';
  el.innerHTML = `<div class="fr"><video src="film/opening.mp4" poster="film/poster.jpg" muted playsinline preload="auto" aria-label="30 秒開頭影片"></video><div class="cap" aria-live="polite"></div><button type="button" class="fbtn" id="snd">開聲音</button><button type="button" class="fbtn" id="skip">跳過</button><button type="button" class="fbtn" id="play" hidden>看 30 秒開頭</button></div>`; app.append(el);
  const v = $('video', el), cap = $('.cap', el); let end = false, cur = '';
  const gate = skip => { if (end) return; end = true; log({ ev: skip ? 'film_skip' : 'film_end', at: +v.currentTime.toFixed(1) }); v.pause(); cap.remove(); $('#skip').remove(); $('#snd').remove(); $('#play')?.remove();
    v.insertAdjacentHTML('afterend', '<img src="img/doors.webp" alt="兩扇門" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover">');
    $('.fr', el).insertAdjacentHTML('beforeend', `<div class="gate in"><h1>GO TO<br>FAB</h1><div><div class="two"><button type="button" data-d="A">直接上工<small>實習第一天，3 號機卡住了</small></button><button type="button" data-d="B">先走一趟<small>從一粒沙，走到晶圓城</small></button></div><p>內測原型。進度只存在這台裝置上。</p></div></div>`);
    $$('[data-d]', el).forEach(b => b.onclick = () => { S.door = b.dataset.d; log({ ev: 'door', pick: S.door }); go(S.door + '1'); }); };
  v.ontimeupdate = () => { const c = CAP.find(x => v.currentTime >= x[0] && v.currentTime < x[1])?.[2] || ''; if (c !== cur) cap.innerHTML = cur = c; if (v.currentTime >= 26.5) gate(); };
  v.onended = () => gate(); v.onerror = () => gate(1); $('#skip').onclick = () => gate(1); $('#snd').onclick = e => { v.muted = !v.muted; e.target.textContent = v.muted ? '開聲音' : '關聲音'; log({ ev: 'film_sound', on: !v.muted }); };
  const P = $('#play'); P.onclick = () => { P.hidden = true; v.play(); }; if (calm) P.hidden = false; else v.play().catch(() => { if (!end) P.hidden = false; });
  setTimeout(() => ['locker', 'bay', 'dunes', 'c_guang', 'c_kui', 'c_yan', 'c_shen'].forEach(n => { new Image().src = `img/${n}.webp`; }), 1500); }

/* ── 日誌與測試面板 ── */
const open = h => { din.innerHTML = h + '<button type="button" class="btn sec" id="cl">關閉</button>'; $('#cl').onclick = () => dlg.close(); if (!dlg.open) dlg.showModal(); dlg.scrollTop = 0; };
$('#b-log').onclick = () => { $('#b-log').classList.remove('new'); const d = S.done, has = S.bag; open(`<h2>任務日誌</h2><ul>${has.includes('找出 3 號機卡住的原因') || d.A ? `<li>${d.A ? '✓ ' : ''}找出 3 號機卡住的原因</li>` : ''}${has.includes('把矽煉到 9 個 9') ? `<li>${d.B ? '✓ ' : ''}把矽煉到 9 個 9</li>` : ''}<li>${d.riddle ? '✓ R. 是瑞利' : 'R. 是誰？'}</li></ul>${Object.keys(S.clue).length ? '<h3>線索</h3>' + clues() : ''}<h3>道具</h3><p>${has.filter(x => !/^(找出|把矽|算得出|看得出)/.test(x)).join('、') || '還沒有'}</p>${has.includes('R. 的字條') ? note('不是機器，是光。') : ''}${has.includes('峽谷邊的字條') ? note('霧鏡峽谷的光，<br>比你想的還細。') : ''}${S.sig.length ? cardHTML() : ''}<h3>證明櫃</h3>${cabHTML()}${stCab()}`); };
$('#b-dev').onclick = () => { const J = [['film', '影片'], ['A1', '更衣室'], ['A2', '黃光區'], ['C_guang', '阿光'], ['C_k', '老 K'], ['C_kui', '小葵'], ['A3', '推理'], ['A4', '算一次'], ['A4s', '2 號機'], ['A5', '回報'], ['B1', '沙丘'], ['B2', '煉沙'], ['B3', '訂單'], ['B4', '峽谷'], ['stop', '停點'], ['next', '下一個班'], ['wall', '牆'], ['map', '九站'], ['pref', '偏好卡']];
  const a = S.ev.filter(e => e.ev === 'answer' && e.try === 1), used = { predict: '先猜', practice: '練習', start: '起點', proof: '驗收' };
  open(`<h2>測試面板</h2><p class="small">給測試的人看，正式版沒有這一塊。</p><h3>這次的紀錄</h3><p>玩了 ${(S.act / 60).toFixed(1)} 分鐘，經過 ${S.stops} 個停點，第一次作答對 ${a.filter(e => e.ok).length}/${a.length} 題。</p><div class="dev"><button type="button" id="d-day">模擬隔天回來</button><button type="button" id="d-copy">複製紀錄</button><button type="button" id="d-new">全部重來</button></div><textarea id="d-json" readonly aria-label="紀錄 JSON" style="margin-top:8px;font-size:12.5px">${esc(JSON.stringify(S))}</textarea>
  <h3>跳到</h3><div class="dev">${J.map(x => `<button type="button" data-j="${x[0]}">${x[1]}</button>`).join('')}</div>
  ${devRules()}
  <h3>序章的題目標記</h3><ul class="src">${Object.entries(ITEMS).map(([k, i]) => `<li><b>${k}</b>　${i.quad}　${used[i.use]}　約 ${i.est} 秒　${i.lp || i.gap || '不連學習點'}</li>`).join('')}</ul>
  <h3>事實與出處</h3><ul class="src">${FACTS.map(f => `<li><b>${f.t}</b>（${f.st}）<br>${f.src}${f.url ? `<br><a href="${f.url}" target="_blank" rel="noopener">${f.url}</a>` : ''}<br>${f.card}</li>`).join('')}</ul>`);
  devWire(); $('#d-day').onclick = () => { S.shift++; if (S.node !== 'back') S.mid = S.node; log({ ev: 'sim_next_day' }); go('back'); }; let sure = 0;
  $('#d-new').onclick = e => { if (!sure++) { e.target.textContent = '再按一次，清掉全部'; return; } S = fresh(); save(); go('film'); };
  $('#d-copy').onclick = async () => { const t = $('#d-json'); t.select(); let ok = false; try { await navigator.clipboard.writeText(t.value); ok = true; } catch (e) { try { ok = document.execCommand('copy'); } catch (_) {} } $('#d-copy').textContent = ok ? '複製好了' : '已選取，請手動複製'; };
  $$('[data-j]', din).forEach(b => b.onclick = () => { log({ ev: 'jump', to: b.dataset.j }); if (b.dataset.j[0] === 'A' && !Object.keys(S.clue).length && b.dataset.j === 'A3') { S.clue = { k: '上一代產品在同一台機器上一切正常。焦距偏一點點，細線先糊。', kui: '200 顆壞掉的晶片，有 180 顆壞在最細的 45 nm 那一層。' }; } go(b.dataset.j); }); };

