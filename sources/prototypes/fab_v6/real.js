/* 真實的晶圓廠：清單、「印上圖案」這一站、曝光機卡。內容在 real.data.js，圖解在 guide.js。
   來這裡以前在哪一頁，記在 S.rb（case.js 的 go），按「回去」就回到那一頁。 */
/* 每一格最後的「接著去」，最多兩個：把線印細，從故事一路走到展示櫃 */
const ONWARD = {
  'bye:D2': [['st:litho', '微影站', '這次換你算：該排哪一台？']],
  'st:litho': [['real:litho', '真的「印上圖案」', '線比光還細，怎麼印出來的？'], ['chip', '做一顆自己的晶片', '第 3 道，換你選機台']],
  chip: [['dev:scan', '看真的曝光機', '你剛才用的，就是這一種']],
  'real:litho': [['dev:scan', '看真的曝光機', '三代放在一起比'], ['chip', '做一顆自己的晶片', '第 3 道，換你選機台']],
  'dev:scan': [['st:litho', '微影站的怪事', '該排哪一台？換你算'], ['cab', '我的展示櫃', '看你做過的晶片、拿到的證明']],
};
const onward = from => { const L = ONWARD[from]; return L ? `<div class="onw"><h3>接著去</h3>${L.map(([g, t, d]) => `<button type="button" class="lnrow" data-g="${g}"><b>${t}</b><span>${d}</span></button>`).join('')}</div>` : ''; };
const rbSay = () => { const n = N[S.rb] && S.rb !== 'real' ? S.rb : 'real'; return `<button type="button" class="btn sec" data-g="${n}">回到「${N[n].w.split('　')[0]}」</button>`; };
/* 三種機台印出來的線，用同一個比例畫：一格就是一奈米 */
const lines3 = w => `<svg class="gline" viewBox="0 0 620 150" role="img" aria-label="線寬約 ${Math.round(w)} 奈米的密線"><rect width="620" height="150" fill="#fbefcf"/>${Array.from({ length: Math.ceil(620 / w / 2) + 1 }, (_, i) => `<rect x="${(i * w * 2).toFixed(1)}" width="${w}" height="150" fill="#33405e"/>`).join('')}</svg>`;

const realList = async () => go(await wait(done => { stage(''); const p = panel(`<h2>真實的晶圓廠</h2><div class="doors two2">
  ${door('real:litho', 'p_expo', '印上圖案', 'Lithography', REAL.litho.hook, S.vis?.['real:litho'] ? '看過了' : '約 2 分鐘')}
  ${door('dev:scan', 'in_real', '曝光機', 'Scanner', DEV.scan.job, S.vis?.['dev:scan'] ? '看過了' : '設備卡')}</div>
  <h3>圖解</h3>${GUIDE.map((g, i) => `<button type="button" class="lnrow" data-gd="${i}"><b>${g.t}</b><span>${g.k}</span></button>`).join('')}
  <button type="button" class="btn sec" data-g="hall">回晶圓展示廳</button>`, 1); $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); $$('[data-gd]', p).forEach(b => b.onclick = () => guide(+b.dataset.gd)); }));
const visit = n => { S.vis = { ...S.vis, [n]: S.vis?.[n] || now() }; save(); };

/* 一站：先猜，再自己換機台看，再走一圈，最後看誰在做 */
const realLitho = async () => { const R = REAL.litho; let i = 0, h = 0, got = null;
  go(await wait(done => { const draw = () => { stage(''); const x = R.s[i], last = i === R.s.length - 1;
    const body = x.guess ? `<div class="reply">${x.guess.map((g, j) => `<button type="button" class="opt ${got === null ? '' : j === x.ans ? 'ok' : j === got ? 'no' : ''}" data-j="${j}" ${got === null ? '' : 'disabled'}>${g[0]}</button>`).join('')}</div>${got === null ? '' : `<div class="fb ${got === x.ans ? 'ok' : 'hint'}">${x.guess[got][1]}</div>`}`
      : x.gens ? `<div class="gens">${CHIP.MACH.map((m, j) => `<button type="button" class="opt pic8 ${j === h ? 'sel' : ''}" data-h="${j}" aria-pressed="${j === h}">${still(['m_dry', 'm_wet', 'm_euv'][j])}<b>${m}</b></button>`).join('')}</div>${lines3(CHIP.HP[h])}<p class="read" aria-live="polite">約 ${Math.round(CHIP.HP[h])} 奈米。${x.gens[h]}</p>`
      : x.steps ? `<ol class="road">${x.steps.map(s => `<li><b>${s[0]}</b>${s[1]}</li>`).join('')}</ol>` : x.jobs.map(j => `<div class="gvs"><div class="b"><small>${j[0]}</small>${j.slice(1).map(t => `<p>${t}</p>`).join('')}</div></div>`).join('');
    const p = panel(`<h2>${R.t}</h2>${x.pic ? `<div class="gpic">${still(x.pic)}</div>` : ''}<div class="rnav"><button type="button" class="btn sec" id="rp1" aria-label="上一頁" ${i ? '' : 'disabled'}>◀</button><b aria-live="polite">${i + 1}／${R.s.length}　${x.t}</b><button type="button" class="btn sec" id="rn1" aria-label="下一頁" ${last || (x.guess && got === null) ? 'disabled' : ''}>▶</button></div>${(x.l || []).map(t => `<p>${t}</p>`).join('')}${body}${x.f ? `<p class="small">${x.f}</p>` : ''}${last ? `${srcs(R)}${onward('real:litho')}` : ''}${rbSay()}`, 1);
    if (last) visit('real:litho'); $('#rp1').onclick = () => { i--; draw(); }; $('#rn1').onclick = () => { i++; draw(); };
    $$('[data-j]', p).forEach(b => b.onclick = () => { got = +b.dataset.j; log({ ev: 'real_guess', pick: x.guess[got][0], ok: got === x.ans }); draw(); bring($('.fb')); }); $$('[data-h]', p).forEach(b => b.onclick = () => { h = +b.dataset.h; draw(); $(`[data-h="${h}"]`).focus(); }); $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); }; draw(); })); };

const srcs = x => `<details class="aid"><summary>資料來源（${x.seen} 查看）</summary><ul class="src">${x.src.map(s => `<li><a href="${s.u}" target="_blank" rel="noopener">${s.t}</a></li>`).join('')}</ul></details>`;
/* 設備卡：做什麼、怎麼做到、三代比一比、誰在顧、來源 */
const devCard = k => async () => { const D = DEV[k]; visit('dev:' + k); go(await wait(done => { stage(''); const p = panel(`<h2>${D.name}</h2><p class="small" lang="en">${D.en}</p><div class="gpic">${art(D.pic)}</div><p><b>${D.job}</b></p>
  <h3>怎麼做到的</h3>${D.how.map(t => `<p>${t}</p>`).join('')}<button type="button" class="btn sec" id="gd3">跟著光走一趟<small>看機台裡面</small></button>
  <h3>三代比一比</h3><table class="devt"><tr>${D.th.map(t => `<th scope="col">${t}</th>`).join('')}</tr>${D.rows.map(r => `<tr>${r.map((c, i) => i ? `<td>${c}</td>` : `<th scope="row">${c}</th>`).join('')}</tr>`).join('')}</table><p class="small">${D.note}</p>
  <h3>有多大</h3>${D.big.map(t => `<p>${t}</p>`).join('')}<h3>誰在顧它</h3>${D.who.map(t => `<p>${t}</p>`).join('')}<h3>誰做得出來</h3>${D.maker.map(t => `<p>${t}</p>`).join('')}${srcs(D)}${onward('dev:' + k)}${rbSay()}`, 1);
  $('#gd3').onclick = () => guide(0); $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); })); };
Object.assign(N, { real: { w: '真實的晶圓廠', f: realList }, 'real:litho': { w: '印上圖案', f: realLitho }, 'dev:scan': { w: '曝光機', f: devCard('scan') } });
