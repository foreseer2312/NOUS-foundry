/* 同事找你幫忙：學完一段以後，把同一件事用在別的地方。資料在 mods.data.js（正本在 Foundry 的 halls/semi/modules/，不要手改）。
   作答記成練習：不進程度、不發證明。故事只放進場前和做完後各一句。題目用 quiz，其他四種畫面在這裡。 */
const MODS = Object.fromEntries(FAB_MODS.mods.map(m => [m.id, m])), modLp = m => LPS[m.lp];
const modAt = id => S.st?.[modLp(MODS[id]).k]?.md?.[id];
/* 該拿證明的時候先拿證明：現在再碰一次，隔天的證明又要重新等 */
const PROOF_FIRST = ['ready', 'half', 'repair', 'week'], modOpen = m => !!lpOf(m.lp).done && !PROOF_FIRST.includes(pst(m.lp).st);
/* 最後那題沒做對的，先給講解、實驗、走一圈；做對的，先給要自己判斷的 */
const HELP = ['同事來問', '動手試', '走一圈'], modNext = id => { const ok = P.led.filter(x => x.lp === LPN(id) && x.kind === 'meas').pop()?.ok, xs = FAB_MODS.mods.filter(m => m.lp === id && modOpen(m) && !modAt(m.id)); return xs.find(m => HELP.includes(m.kind) === !ok) || xs[0]; };
const modsOf = k => FAB_MODS.mods.filter(m => modLp(m)?.k === k && lpOf(m.lp).done), modLeft = k => modsOf(k).filter(m => modOpen(m) && !modAt(m.id));
const modStop = m => m ? `<button type="button" class="stop" data-g="mod:${m.id}"><img src="img/c_${m.who}.webp" alt="" style="object-fit:contain"><span><b>${WHO[m.who]}找你幫忙</b>${m.ask}</span></button>` : '';

/* 數字：太大太小寫成 10 的次方 */
const SUP = n => String(n).replace(/./g, c => '⁰¹²³⁴⁵⁶⁷⁸⁹'[c] || '⁻');
const sig = (x, n = 4) => { const a = Math.abs(x); if (!a) return '0'; if (a >= 1e6 || a < 1e-3) { const [m, e] = x.toExponential(2).split('e'); return `${+m} × 10${SUP(+e)}`; } return (+x.toPrecision(n)).toLocaleString('en', { maximumFractionDigits: 6 }); };
const withU = (x, v) => `${sig(x * v.by)}${v.unit ? (v.unit === '%' ? '' : ' ') + v.unit : ''}`;

/* 先猜，再把滑桿拉過去看；沒有選項的是挑戰：自己找到目標 */
const bench = (s, m) => wait(done => { stage(null); const F = FAB_MODS.calc[m.id], ks = Object.keys(s.vars), t0 = Date.now(), at = {}, d = {}; let guess = null, moves = 0, miss = 0, over = false;
  ks.forEach(k => { const v = s.vars[k]; at[k] = v.at; d[k] = v.vals ? v.vals[v.at] : v.fix; }); const d0 = { ...d }, mv = ks.filter(k => s.vars[k].vals), val = (o, x) => F[o](x);
  const inR = (v, g) => (g.min === undefined || v >= g.min) && (g.max === undefined || v <= g.max), hit = () => s.to ? Object.entries(s.to).every(([k, v]) => d[k] === v) : inR(val(s.read, d), s.goal) && Object.entries(s.goal.need || {}).every(([k, g]) => inR(k in d ? d[k] : val(k, d), g));
  const p = panel(`<span class="kind">${s.opts ? '先猜，再動手' : '換你找'}</span><p class="q">${s.ask}</p>${s.tip ? `<p class="small">${s.tip}</p>` : ''}${s.opts ? `<div class="reply" id="os">${order(m.id + s.id, s.opts.length).map(i => `<button type="button" class="opt" data-i="${i}">${s.opts[i]}</button>`).join('')}</div>` : ''}
    <div class="lab" id="lb" ${s.opts ? 'hidden' : ''}>${s.to ? `<p class="t">記下來了。現在把${Object.entries(s.to).map(([k, v]) => `${s.vars[k].label}調到 ${withU(v, s.vars[k])}`).join('、')}。</p>` : ''}
      <div class="tw"><table class="sp ft"><tr><th></th><th>一開始</th><th>現在</th></tr>${ks.map(k => `<tr><td>${s.vars[k].label}</td><td>${withU(d0[k], s.vars[k])}</td><td id="n_${k}"></td></tr>`).join('')}${Object.keys(s.outs).map(o => `<tr class="${o === s.read ? 'rd' : ''}"><td>${s.outs[o].label}</td><td>${withU(val(o, d0), s.outs[o])}</td><td id="n_${o}" ${o === s.read ? 'aria-live="polite"' : ''}></td></tr>`).join('')}</table></div>
      ${mv.map(k => `<div class="rng fine"><span>${s.vars[k].label}</span><b id="v_${k}"></b>${track(`data-k="${k}" min="0" max="${s.vars[k].vals.length - 1}" step="1" value="${at[k]}" aria-label="${s.vars[k].label}"`, k)}</div>`).join('')}
      <button type="button" class="btn" id="go">${s.to ? '到了，看結果' : '停在這裡，看看對不對'}</button></div><div id="fb" aria-live="polite"></div>${s.premise ? `<details class="aid"><summary>這個實驗怎麼算的</summary><p>${s.premise}。</p></details>` : ''}`, 1);
  const end = (cls, h) => { over = true; $('#go').remove(); $$('[data-k],.pm', p).forEach(x => { x.disabled = true; }); if (cls) Snd.play(cls); $('#fb').innerHTML = `<div class="fb ${cls}">${h}</div><button type="button" class="btn" id="next">繼續</button>`; $('#next').onclick = () => done({ ok: s.opts ? guess === s.ans : cls === 'ok', sec: (Date.now() - t0) / 1000, moves }); $('#next').scrollIntoView({ block: 'nearest' }); };
  const draw = () => { ks.forEach(k => { const x = withU(d[k], s.vars[k]); $('#n_' + k).textContent = x; if ($('#v_' + k)) { $('#v_' + k).textContent = x; $(`[data-k="${k}"]`, p).setAttribute('aria-valuetext', x); } }); Object.keys(s.outs).forEach(o => { $('#n_' + o).textContent = withU(val(o, d), s.outs[o]); }); if (s.to) $('#go').disabled = !hit(); };
  $$('[data-k]', p).forEach(x => { x.oninput = () => { if (over) return; const k = x.dataset.k; d[k] = s.vars[k].vals[+x.value]; moves++; draw(); }; });
  $$('[data-i]', p).forEach(b => { b.onclick = () => { guess = +b.dataset.i; $$('[data-i]', p).forEach(x => { x.disabled = true; }); b.classList.add('sel'); log({ ev: 'mod_guess', id: m.id, step: s.id, ok: guess === s.ans }); $('#lb').hidden = false; $('#lb').scrollIntoView({ block: 'nearest' }); }; });
  $('#go').onclick = () => { if (s.to) { $$('[data-i]', p).forEach(b => { if (+b.dataset.i === s.ans) b.classList.add('ok'); }); const o = s.outs[s.read]; return end(guess === s.ans ? 'ok' : 'hint', `<b>${guess === s.ans ? '猜對了。' : '答案有點意外。'}</b>${o.label}從 ${withU(val(s.read, d0), o)} 變成 ${withU(val(s.read, d), o)}。${s.opts[s.ans]}。`); }
    if (hit()) return end('ok', '<b>找到了。</b>再看一眼上面的表：哪個數跟著變，哪個沒動？'); miss++; Snd.play('hint'); $('#fb').innerHTML = `<div class="fb hint"><b>還沒到</b>${miss > 2 ? '一次只動一個，慢慢靠近目標。也可以先往前走。' : '再調一點，看看數字往哪邊走。'}</div>${miss > 2 ? '<button type="button" class="lnk" id="sk">先往前走</button>' : ''}`; if ($('#sk')) $('#sk').onclick = () => done({ ok: false, sec: (Date.now() - t0) / 1000, moves }); };
  draw(); });

/* 走一圈：每一站看一條線索，該看的都看過才能下結論 */
const look = (s, m, lv) => wait(done => { stage(null); const got = new Set(), names = s.places.map(x => x[0]);
  const p = panel(`<span class="kind">走一圈</span><p class="q">先去看哪裡？</p>${s.guide && lv === '易' ? `<p class="small">${s.guide}</p>` : ''}<div class="reply">${names.map((n, i) => `<button type="button" class="opt" data-i="${i}" aria-expanded="false">${n}</button><p class="mclue" id="cl${i}" hidden>${s.places[i][1]}</p>`).join('')}</div><button type="button" class="btn" id="next" disabled>我有想法了</button>`, 1);
  $$('[data-i]', p).forEach(b => { b.onclick = () => { const i = +b.dataset.i; got.add(names[i]); b.classList.add('sel'); b.setAttribute('aria-expanded', true); $('#cl' + i).hidden = false; $('#next').disabled = !s.need.every(n => got.has(n)); }; });
  $('#next').onclick = () => { log({ ev: 'mod_look', id: m.id, n: got.size }); done(); }; });
const clues = s => `<details class="aid"><summary>剛才看到的線索</summary><ul>${s.places.map(([n, t]) => `<li><b>${n}</b>：${t}</li>`).join('')}</ul></details>`;

/* 自己寫，再自己對。寫的字不存、不送 */
const writeUp = (s, m, lv) => wait(done => { stage(null); const min = s.long ? 20 : 6, t0 = Date.now(), finish = x => done({ ...x, sec: (Date.now() - t0) / 1000 });
  const p = panel(`<span class="kind">${s.long ? '換你講' : '說說理由'}</span><p class="q" id="wq">${s.ask}</p>${s.eg && lv === '易' ? `<details class="aid" open><summary>先看一個別的例子</summary><p>${s.eg}</p></details>` : ''}${s.frame && lv !== '難' ? `<div class="aid st2"><b>可以照這個順序</b><ol>${s.frame.map(x => `<li>${x}</li>`).join('')}</ol></div>` : ''}
    <textarea id="tx" maxlength="400" rows="${s.long ? 6 : 3}" aria-labelledby="wq" placeholder="用自己的話寫"></textarea><p class="small">只給自己看，不會存下來，也不計分。</p><div id="fb" aria-live="polite"></div><button type="button" class="btn" id="ok" disabled>寫好了，對一對</button><button type="button" class="lnk" id="sk">先跳過</button>`, 1);
  $('#tx').oninput = () => { $('#ok').disabled = $('#tx').value.trim().length < min; }; $('#sk').onclick = () => finish({ skip: 1 });
  $('#ok').onclick = () => { const n = $('#tx').value.trim().length; $('#tx').readOnly = true; $('#ok').remove(); $('#sk').remove();
    $('#fb').innerHTML = `${s.ref ? `<div class="fb ok"><b>可以這樣想</b>${s.ref}</div>` : `<p class="q2">回頭看你寫的，做到的就點一下。</p><div class="reply">${s.check.map(([a, b], i) => `<button type="button" class="opt" data-c="${i}" aria-pressed="false"><b>${a}</b><br><small>${b}</small></button>`).join('')}</div>`}<button type="button" class="btn" id="next">繼續</button>`;
    $$('[data-c]', p).forEach(b => { b.onclick = () => { const on = b.classList.toggle('sel'); b.setAttribute('aria-pressed', on); }; }); $('#next').onclick = () => finish({ n, got: $$('[data-c].sel', p).length, of: s.check?.length }); $('#fb').scrollIntoView({ block: 'nearest' }); }; });

async function runMod(id) { const m = MODS[id], { k } = modLp(m), st = STN[k], L = lrn(), lv = RU.ver(RU.m(L, m.lp).v), tag = { lp: LPN(m.lp), quad: 'Q4', use: 'practice', mod: id }, t0 = Date.now(), note = (x, o) => rec(LPN(m.lp), 'prac', { item: `mod.${id}#${x}`, ...o }); let q = 0, right = 0, seenAt = '';
  log({ ev: 'mod_start', id, lv }); stage(st.pic); await say(m.who, m.ask);
  for (const s of m.steps.filter(s => !s.lv || s.lv.includes(lv))) {
    if (s.k === 'read') { await showDemo({ ctx: s.ctx || `<b>${m.name}</b>`, steps: s.steps, end: s.end }, m.who); rec(LPN(m.lp), 'demo', { item: `mod.${id}#read` }); }
    else if (s.k === 'look') { await look(s, m, lv); seenAt = clues(s); }
    else if (s.k === 'bench') { const r = await bench(s, m); q++; right += r.ok ? 1 : 0; note(s.id, { ok: r.ok, hint: 0, try: 1, sec: r.sec }); log({ ev: 'mod_bench', id, step: s.id, ok: r.ok, moves: r.moves }); }
    else if (s.k === 'write') { const r = await writeUp(s, m, lv); log({ ev: 'mod_write', id, step: s.id, ...r }); if (!r.skip) note(s.id, { sec: r.sec }); }
    else { const item = `mod.${id}#${s.id}`, r = await quiz(`mod.${id}.${s.id}`, s.it, { use: s.use, layer: s.it.steps && L.layer > 1 ? 2 : 1, tag, who: m.who, pre: seenAt, ...(s.use === 'prac' ? { lp: m.lp, item, onFirst: (ok, sec) => note(s.id, { ok, hint: 0, try: 1, sec }) } : {}) }); if (s.use === 'prac') { q++; right += r.first ? 1 : 0; } }
  }
  const b = sst(k); b.md = { ...b.md, [id]: now() }; log({ ev: 'mod_done', id, lv, q, right, sec: Math.round((Date.now() - t0) / 1000) }); save(); stage(st.pic); await say(m.who, m.done); const to = N[S.mb] ? S.mb : 'mods:' + k; delete S.mb; go(to); }

async function modsHome(k) { const all = modsOf(k), ms = all.filter(modOpen); stage(STN[k].pic);
  const c = await wait(done => { panel(`<h2>同事找你幫忙</h2><p>都是你學過的，換個地方用。不計分，想做哪件都可以。</p><div class="tasks">${ms.map(m => { const h = heldS(stSet(m.lp)); return `<button type="button" class="task ${modAt(m.id) ? 'on' : ''}" data-g="mod:${m.id}"><small>${m.kind}</small><b>${m.name}</b><span>${modAt(m.id) ? '幫過了' : `約 ${m.min} 分鐘`}${h && !h.gold ? '<br>金色重新數 7 天' : ''}</span></button>`; }).join('')}</div>${ms.length < all.length ? '<p class="small">有幾件先收著：那一段的證明可以拿了，先拿證明。</p>' : ''}${ms.length ? '' : '<p>現在沒有。</p>'}<button type="button" class="btn sec" data-g="st:${k}">回${STN[k].name}</button>`); $$('[data-g]').forEach(b => { b.onclick = () => done(b.dataset.g); }); });
  if (/^mod:/.test(c)) S.mb = 'mods:' + k; go(c); }
SK.forEach(k => { N['mods:' + k] = { w: STN[k].name + '　幫忙', f: () => modsHome(k) }; }); FAB_MODS.mods.forEach(m => { if (modLp(m)) N['mod:' + m.id] = { w: '幫忙：' + m.name, f: () => runMod(m.id) }; });
/* 內測面板：直接跳到任一件 */
function devMods() { return `<details><summary>跳到幫忙的事（${FAB_MODS.mods.length} 件）</summary><div class="dev">${FAB_MODS.mods.map(m => `<button type="button" data-j="mod:${m.id}">${m.kind}：${m.name}</button>`).join('')}</div></details>`; }
