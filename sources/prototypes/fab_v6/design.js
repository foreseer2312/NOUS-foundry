/* 換我設計：做過一顆以後，五樣自己調，送進廠看結果，可以一直改版。算式在 chip.model.js 的 design()。
   S.dz 是正在設計的這一顆：u 用途、v 送過的設定（最近 20 版）、n 送過幾版、d 正在調的設定、ed 正在改、bad 連續幾版撐不住、nm 打到一半的名字。離開、重新整理都接得回來。 */
const amt = n => n < 1 ? `${Math.round(n * 1e4).toLocaleString('en')} 萬顆` : `${+n.toFixed(2)} 億顆`;
const D5 = [['size', '電晶體數量', amt], ['f', '速度', x => `${x} GHz`], ['V', '電壓', x => `${x.toFixed(2)} V`], ['h', '曝光機', x => CHIP.MACH[x]], ['p', '外殼', x => CHIP.PKG[x]]];
const aims = u => { const t = CHIP.TOP[u]; return ['工作做完 100%', `${t.T} 度以下`, t.W && `用電 ${t.W} 瓦以下`, t.cost && `成本 ${t.cost} 以下`].filter(Boolean).join('、'); };
/* 兩顆照比例畫：越大顆越大塊，越熱越紅 */
const dieSvg = rs => { const m = Math.max(...rs.map(r => r.mm)); return `<svg viewBox="${rs.length > 1 ? 0 : -75} 0 300 150" role="img" aria-label="${rs.map(r => `第 ${r.n} 版邊長 ${r.mm.toFixed(1)} 毫米`).join('，')}">${rs.map((r, i) => { const a = Math.max(6, 112 * r.mm / m), x = i * 150 + 75, hot = Math.max(0, Math.min(1, (r.T - 30) / 95)); return `<rect x="${x - a / 2}" y="${120 - a}" width="${a}" height="${a}" rx="${Math.min(8, a / 8)}" fill="hsl(${Math.round(165 - 150 * hot)} 55% 52%)" stroke="#22303f" stroke-width="3"/><text x="${x}" y="143" text-anchor="middle" font-size="16" font-weight="700" fill="#22303f">第 ${r.n} 版</text>`; }).join('')}</svg>`; };
const vsTable = rs => { const t = CHIP.TOP[S.dz.u], row = (n, f) => `<tr><td>${n}</td>${rs.map(r => `<td>${f(r)}</td>`).join('')}</tr>`; return `<div class="tw"><table class="sp ft vs"><tr><th></th>${rs.map(r => `<th>第 ${r.n} 版</th>`).join('')}</tr>
  ${row('做完的工作', r => r.why === 'print' || r.why === 'speed' ? '做不出來' : r.done + '%')}${row('邊長', r => `${r.mm.toFixed(1)} 毫米`)}${row(`溫度<small>撐到 ${t.T} 度</small>`, r => r.why === 'print' ? '—' : r.run ? '一直往上升' : `${r.T} 度`)}${row(`用電${t.W ? `<small>最多 ${t.W} 瓦</small>` : ''}`, r => r.why === 'print' ? '—' : r.run ? '一直往上升' : `${r.W} 瓦`)}${row(`成本${t.cost ? `<small>最多 ${t.cost}</small>` : ''}`, r => r.why === 'print' ? '—' : r.cost)}
  ${D5.map(([k, n, f]) => row(n, r => f(r.d[k]))).join('')}</table></div>`; };

/* 現在調的，和上一版一不一樣 */
const sameD = z => { const l = z.v[z.v.length - 1]; return !!l && D5.every(([k]) => l[k] === z.d[k]); };
/* 調五樣 */
const dzEdit = () => wait(done => { const z = S.dz, d = z.d, K = CHIP.KNOB(z.u), n = z.n || 0, last = z.v[z.v.length - 1]; stage('');
  const p = panel(`<h2>${U5[z.u].name}　第 ${n + 1} 版</h2><p class="need">${U5[z.u].need.join('、')}<br>要做到：${aims(z.u)}</p>${last ? `<p class="read">上一版：${CHIP.design(z.u, last).say}</p>` : '<p>這是同事先排的，數量、速度、電壓都高一點。<br>送進廠看看，再照你的想法改。</p>'}
    <div class="lab dz5">${D5.slice(0, 3).map(([k, t]) => `<div class="rng fine"><span>${t}</span><b id="v_${k}"></b>${track(`data-k="${k}" min="0" max="${K[k].length - 1}" step="1" value="${K[k].indexOf(d[k])}" aria-label="${t}"`, k)}</div>`).join('')}
    ${D5.slice(3).map(([k, t]) => `<div class="tri3"><p>${t}</p><div>${(k === 'h' ? CHIP.MACH : CHIP.PKG).map((x, i) => `<button type="button" class="opt" data-${k}="${i}" aria-pressed="false">${x.replace('曝光機', '')}</button>`).join('')}</div></div>`).join('')}</div>
    <button type="button" class="btn gold" id="send">送進廠</button><p class="read" id="same8" aria-live="polite"></p><button type="button" class="lnk" id="sw">換一個用途</button><p class="small">教學值，用簡化的算式算出。${CHIP.TOP[z.u].cost ? '成本沒有單位，只用來互相比。' : ''}</p>`, 1);
  const draw = () => { D5.slice(0, 3).forEach(([k, , f]) => { $('#v_' + k).textContent = f(d[k]); $(`[data-k="${k}"]`, p).setAttribute('aria-valuetext', f(d[k])); }); ['h', 'p'].forEach(k => $$(`[data-${k}]`, p).forEach(b => { const on = +b.dataset[k] === d[k]; b.classList.toggle('sel', on); b.setAttribute('aria-pressed', on); })); $('#same8').textContent = ''; save(); };
  $$('[data-k]', p).forEach(x => x.oninput = () => { d[x.dataset.k] = K[x.dataset.k][+x.value]; draw(); }); ['h', 'p'].forEach(k => $$(`[data-${k}]`, p).forEach(b => b.onclick = () => { d[k] = +b.dataset[k]; Snd.play('dial'); draw(); }));
  const b0 = $('#send'), send = () => { if (b0.disabled) return; if (sameD(z)) { $('#same8').textContent = '和上一版一樣。先改一樣東西，再送。'; return; } b0.disabled = true; z.ed = 0; z.v = [...z.v, { ...d }].slice(-20); z.n = (z.n || 0) + 1; const r = CHIP.design(z.u, d); z.bad = r.ok ? 0 : (z.bad || 0) + 1; log({ ev: 'design_try', u: z.u, n: z.n, ...d, ok: r.ok, why: r.why }); save(); ship('晶圓廠', () => done('see')); };
  $('#send').onclick = send; $('#sw').onclick = () => { const out = () => { S.dz = null; save(); if (dlg.open) dlg.close(); done(); }; if (!z.v.length) return out(); open(`<h2>換一個用途？</h2><p>這顆改過的 ${z.n} 版會清掉，收進展示櫃的不會。</p><button type="button" class="btn sec" id="sw2">清掉，換用途</button>`); $('#sw2').onclick = out; }; draw();
  expose({ chip: { ok: () => { const g = CHIP.KNOB(z.u); for (const size of g.size) for (const f of g.f) for (const V of g.V) for (const h of [0, 1, 2]) for (const q of [0, 1, 2]) if (CHIP.design(z.u, { size, f, V, h, p: q }).ok) { Object.assign(d, { size, f, V, h, p: q }); return send(); } }, bad: () => { Object.assign(d, CHIP.START(z.u), { V: d.V === 1 ? .95 : 1 }); send(); } } }, 1); });

/* 看結果：只說發生什麼。可以挑任一版來比；撐得住的，哪一版都收得進展示櫃 */
const dzAt = (z, i) => ({ i, d: z.v[i], n: z.n - z.v.length + 1 + i, ...CHIP.design(z.u, z.v[i]) });
const dzSee = () => wait(done => { const z = S.dz, all = z.v.map((_, i) => dzAt(z, i)), r = all[all.length - 1], old = all.slice(0, -1), okOld = old.filter(x => x.ok).pop(), was = old[old.length - 1]; stage('');
  const p = panel(`<h2>第 ${r.n} 版，結果出來了</h2><div class="fb ${r.ok ? 'ok' : 'hint'}"><b>${r.say}</b></div><div class="cv" id="pic8"></div>${old.length > 1 ? `<p class="small">和哪一版比？打勾的撐得住。</p><div class="chips">${old.map(x => `<button type="button" data-v="${x.i}">第 ${x.n} 版${x.ok ? ' ✓' : ''}</button>`).join('')}</div>` : ''}<div id="cmp8"></div>
    ${r.ok || okOld ? `<label for="nm8"><b>滿意了，就幫它取個名字</b></label><input id="nm8" class="nm1" maxlength="10" autocomplete="off" placeholder="我設計的晶片" value="${esc(z.nm || '')}"><button type="button" class="btn" id="keep"></button>` : ''}
    <button type="button" class="btn ${r.ok ? 'sec' : 'gold'}" id="again">${r.ok ? '還想更好，再改一版' : '再改一版'}</button>${z.bad > 2 ? '<button type="button" class="lnk" id="tip">給我一個方向</button><p class="read" id="tipx" aria-live="polite"></p>' : ''}<p class="small">每一版都存著，隨時可以離開。</p>`, 1);
  let take; const show = o => { const rs = o ? [o, r] : [r]; $('#pic8').innerHTML = dieSvg(rs); $('#cmp8').innerHTML = vsTable(rs); $$('[data-v]', p).forEach(b => { const on = !!o && +b.dataset.v === o.i; b.classList.toggle('sel', on); b.setAttribute('aria-pressed', on); }); take = r.ok ? r : o?.ok ? o : okOld; if ($('#keep')) $('#keep').textContent = `把第 ${take.n} 版收進展示櫃`; };
  show(!r.ok && okOld || was); Snd.play(r.ok ? 'ok' : 'hint'); $$('[data-v]', p).forEach(b => b.onclick = () => show(all[+b.dataset.v])); $('#again').onclick = () => done(); if ($('#tip')) $('#tip').onclick = () => { $('#tipx').innerHTML = r.tip; log({ ev: 'design_tip', why: r.why }); };
  if ($('#nm8')) { $('#nm8').oninput = e => { z.nm = e.target.value; save(); }; $('#keep').onclick = () => done({ ...take, name: $('#nm8').value.trim() || '我設計的晶片' }); } expose({ chip: { ok: () => ($('#keep') || $('#again')).click(), bad: null } }, 1); });

/* 送過、還沒再動的，回來直接看結果；動過的回到調的那一頁 */
const designPage = async () => { if (S.sent || !S.chips?.length) return go('chip');
  if (!S.dz) { const u = await pickUse(1); S.dz = { u, v: [], n: 0, bad: 0, d: CHIP.START(u) }; save(); }
  for (let see = sameD(S.dz) && !S.dz.ed;; see = 1) { if (!see && !await dzEdit()) return go('design'); const r = await dzSee(); if (!r) { S.dz.ed = 1; save(); if (!await dzEdit()) return go('design'); continue; }
    const z = S.dz, { h, p, ...own } = r.d, x = { u: z.u, h, p, d: now(), name: r.name, own, ver: r.n }; S.chips = [...S.chips, x].slice(-12); S.dz = null; log({ ev: 'design_done', u: x.u, ver: x.ver }); gain('我的晶片', x.name); save(); stage(''); Snd.play('stamp');
    return go(await wait(done => { const q = panel(`<h2>${esc(x.name)}，收進展示櫃了</h2>${still('use_' + x.u) ? `<div class="end8">${still('use_' + x.u)}</div>` : ''}${mail(x)}<p class="small">人物是編的。</p><button type="button" class="btn gold" data-g="design">換個用途，再設計一顆</button><button type="button" class="btn sec" data-g="cab">看我的展示櫃</button>`, 1); $$('[data-g]', q).forEach(b => b.onclick = () => done(b.dataset.g)); })); } };
N.design = { w: '換我設計', f: designPage };

/* 做過一顆以後，「我的晶片」先問要哪一種 */
const chipMenu = () => wait(done => { stage(''); const p = panel(`<h2>我的晶片</h2><button type="button" class="btn gold" data-g="design">${S.dz ? `接著改：${U5[S.dz.u].name}，第 ${(S.dz.n || 0) + 1} 版` : '換我設計'}<small>大小、速度、電壓、機台、外殼，都你決定。</small></button><button type="button" class="btn sec" data-g="make">${S.chip ? `接著做：${U5[S.chip.u].name}，${CSTEP[Math.min(S.chip.i, 7)].name}` : '照八道，再做一顆'}<small>${S.chip ? '接著親手跑完八道。' : '換一個用途，親手跑完八道。'}</small></button><h3>你做過的</h3>${mineRow()}`, 1); wireMine(p); $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); });
