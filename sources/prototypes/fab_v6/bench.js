/* 自由操作台：八道製程各自單獨玩，九站的實驗全部打開。沒有任務、不計分，不寫進學習紀錄（P.led），也不碰正在做的晶片（S.chip）。
   S.try：每個實驗記下來的幾組設定，最多三組。文字在 bench.data.js，實驗的算式在 st/u*.js。 */
const benchOf = k => STN[k].lps.filter(p => p.lab), menuGo = html => wait(done => { stage(''); const p = panel(html, 1); $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); }).then(go);
const tryBtn = p => `<button type="button" class="opt" data-g="try:${p.id}"><b>${BENCH[p.id].n}</b><br><small>${BENCH[p.id].t}</small></button>`;
N.bench = { w: '自由操作台', f: () => menuGo(`<h2>自由操作台</h2><p>全部打開，沒有任務，也不計分。<br>想怎麼調，就怎麼調。</p><h3>八道製程</h3><div class="ones">${CSTEP.map(s => `<button type="button" data-g="one:${s.id}">${still('p_' + s.id)}<b>${s.name}</b></button>`).join('')}</div>
  <h3>工程師的實驗</h3><div class="ones">${SK.map(k => `<button type="button" data-g="bench:${k}">${art(STN[k].pic)}<b>${NM9[k]}</b><small>${benchOf(k).length} 個</small></button>`).join('')}</div>`) };
SK.forEach(k => { N['bench:' + k] = { w: '自由操作台', f: () => menuGo(`<h2>${STN[k].name}</h2><p>這一站的實驗，隨你調。</p><div class="reply">${benchOf(k).map(tryBtn).join('')}</div><button type="button" class="btn sec" data-g="st:${k}">去查這一站的怪事</button><button type="button" class="btn sec" data-g="bench">看全部的操作台</button>`) }; });

/* 一個實驗，自由調；記下幾組，並排比 */
const tryLab = id => wait(done => { stage(''); const b = BENCH[id], { k, p: { lab: L } } = LPS[id], ks = Object.keys(L.vars), d0 = Object.fromEntries(ks.map(v => [v, L.vars[v].val])), d = { ...L.consts, ...d0 }, i = benchOf(k).findIndex(p => p.id === id), nxt = benchOf(k)[i + 1];
  const p = panel(`<h2>${b.n}</h2>${b.at ? `<p class="small">固定不動：${b.at}</p>` : ''}<p class="need">試試看：${b.t}</p>${labBox(L, 0)}<div class="two"><button type="button" class="btn sec" id="rst">回到一開始</button><button type="button" class="btn gold" id="rec">記下這一組</button></div><div id="cmp" aria-live="polite"></div>
    ${nxt ? `<button type="button" class="btn sec" data-g="try:${nxt.id}">下一個：${BENCH[nxt.id].n}</button>` : ''}<button type="button" class="btn sec" data-g="bench:${k}">換一個實驗</button><p class="small">教學值，用簡化的算式算出。</p>`, 1);
  const draw = labRun(L, p, d, { free: 1, line: b.line }), got = () => S.try?.[id] || [], set = x => { S.try = { ...S.try, [id]: x }; save(); show(); };
  const show = () => { const r = got().map(x => ({ ...L.consts, ...x })), row = (n, f) => `<tr><td>${n}</td>${r.map(x => `<td>${f(x)}</td>`).join('')}</tr>`; $('#cmp').innerHTML = r.length ? `<div class="tw"><table class="sp ft vs"><tr><th></th>${r.map((_, j) => `<th>第 ${j + 1} 組</th>`).join('')}</tr>${ks.map(v => row(L.vars[v].label, x => varSay(L.vars[v], x[v]))).join('')}${L.outs.map(o => row(o.label, x => outSay(o, x))).join('')}</table></div><button type="button" class="lnk" id="clr">清掉，重新記</button>` : ''; if (r.length) $('#clr').onclick = () => set([]); };
  $('#rec').onclick = () => { const x = Object.fromEntries(ks.map(v => [v, d[v]])); if (got().some(y => ks.every(v => y[v] === x[v]))) return toast('這一組記過了'); log({ ev: 'try_keep', id, set: x }); Snd.play('card'); set([...got(), x].slice(-3)); };
  $('#rst').onclick = () => { Object.assign(d, d0); ks.forEach(v => { $(`[data-k="${v}"]`, p).value = d0[v]; }); draw(); }; $$('[data-g]', p).forEach(x => x.onclick = () => done(x.dataset.g)); show(); }).then(go);
Object.keys(BENCH).forEach(id => { N['try:' + id] = { w: '自由操作台', f: () => tryLab(id) }; });

/* 八道裡的一道，單獨玩。c 是臨時的，不存進 S.chip */
let oneU = 'fly'; const oneChip = i => { const h = [0, 1, 2].find(x => CHIP.machine(oneU, x).ok); return { solo: 1, u: oneU, i, did: i > 6 ? ['room', 'cold', 'hot'] : [], miss: {}, ...(i > 2 ? { h } : {}) }; };
const oneNext = () => { const U = Object.keys(U5); oneU = U[(U.indexOf(oneU) + 1) % U.length]; go(S.node); };
CSTEP.forEach((s, i) => { N['one:' + s.id] = { w: '自由操作台', f: () => DO[s.id](oneChip(i)) }; });
