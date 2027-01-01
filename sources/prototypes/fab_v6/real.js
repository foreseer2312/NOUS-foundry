/* 真實的晶圓廠：一條路走八站，每一站下面是這一站的設備卡。內容在 real.data.js，圖解在 guide.js。
   來這裡以前在哪一頁，記在 S.rb（case.js 的 go），按「回去」就回到那一頁。 */
const RKEY = Object.keys(REAL);
/* 每一格最後的「接著去」，最多兩個：第一個通到案子、怪事或操作台，第二個是下一站。story 是故事裡現在走到的地方 */
const TOREAL = k => ['real:' + k, `真的「${REAL[k].t}」`, REAL[k].hook];
const ONWARD = {
  'bye:D2': [['st:litho', '微影站', '這次換你算：該排哪一台？']],
  'st:mat': [TOREAL('sand')], 'st:digital': [TOREAL('design')], 'st:analog': [TOREAL('design')], 'st:device': [TOREAL('etch')], 'st:integ': [TOREAL('wire')], 'st:equip': [TOREAL('film')], 'st:pack': [TOREAL('test')], 'st:test': [TOREAL('test')],
  'st:litho': [TOREAL('litho'), ['chip', '做一顆自己的晶片', '第 3 道，換你選機台']],
  chip: [['dev:scan', '看真的曝光機', '你剛才用的，就是這一種']],
  'real:design': [['st:digital', '數位站的怪事', '遊戲一直卡，怎麼救？']],
  'real:sand': [['st:mat', '材料站的怪事', '這箱矽，能不能收？']],
  'real:clean': [['story', '故事模式', '3 號機印糊了三天']],
  'real:film': [['one:film', '自由操作台：鍍膜', '按住，鍍到你要的厚度']],
  'real:litho': [['chip', '做一顆自己的晶片', '第 3 道，換你選機台']],
  'real:etch': [['one:etch', '自由操作台：蝕刻', '挖太淺、挖太深都看看']],
  'real:wire': [['st:integ', '整合站的怪事', '好幾站都合格，結果壞了']],
  'real:test': [['st:test', '測試站的怪事', '真的壞，還是量錯了？']],
  'dev:writer': [['one:expo', '自由操作台：曝光', '拿光罩，印一次看看']],
  'dev:puller': [['st:mat', '材料站的怪事', '這箱矽，能不能收？']],
  'dev:oht': [['story', '故事模式', '3 號機印糊了三天']],
  'dev:depo': [['one:film', '自由操作台：鍍膜', '按住，鍍到你要的厚度']],
  'dev:track': [['one:coat', '自由操作台：塗光阻', '轉快一點，會變多薄？']],
  'dev:scan': [['st:litho', '微影站的怪事', '該排哪一台？換你算']],
  'dev:sem': [['one:dev', '自由操作台：顯影', '洗多久，線才剛好？']],
  'dev:etcher': [['one:etch', '自由操作台：蝕刻', '挖太淺、挖太深都看看']],
  'dev:implant': [['st:device', '元件站的怪事', '門關了，電怎麼還漏得出去？']],
  'dev:cmp': [['st:integ', '整合站的怪事', '好幾站都合格，結果壞了']],
  'dev:prober': [['one:test', '自由操作台：測試', '一顆一顆量量看']],
  'dev:dicer': [['one:pack', '自由操作台：封裝', '切好以後，換你包起來']],
};
const nextReal = k => { const n = RKEY[RKEY.indexOf(k) + 1]; return [n ? ['real:' + n, `下一站：${REAL[n].t}`, REAL[n].hook] : ['real', '回到這條路', '還有哪一站沒看過？']]; };
const onward = (from, more = []) => { const L = [...(ONWARD[from] || []), ...more].slice(0, 2); return L.length ? `<div class="onw"><h3>接著去</h3>${L.map(([g, t, d]) => `<button type="button" class="lnrow" data-g="${g === 'story' ? S.sc['1-1'] ? 'home' : 'film' : g}"><b>${t}</b><span>${d}</span></button>`).join('')}</div>` : ''; };
const rbSay = () => { const n = N[S.rb] && S.rb !== 'real' ? S.rb : 'real'; return `<button type="button" class="btn sec" data-g="${n}">回到「${N[n].w.split('　')[0]}」</button>`; };
/* 三種機台印出來的線，用同一個比例畫：一格就是一奈米 */
const lines3 = w => `<svg class="gline" viewBox="0 0 620 150" role="img" aria-label="線寬約 ${Math.round(w)} 奈米的密線"><rect width="620" height="150" fill="#fbefcf"/>${Array.from({ length: Math.ceil(620 / w / 2) + 1 }, (_, i) => `<rect x="${(i * w * 2).toFixed(1)}" width="${w}" height="150" fill="#33405e"/>`).join('')}</svg>`;
const visit = n => { S.vis = { ...S.vis, [n]: S.vis?.[n] || now() }; save(); };
const seenR = n => S.vis?.[n] ? '<i class="lit" role="img" aria-label="看過了">✓</i>' : '';
const devRow = L => `<div class="dvs">${L.map(k => `<button type="button" data-g="dev:${k}">${art(DEV[k].pic)}<span>${DEV[k].name}${seenR('dev:' + k)}</span></button>`).join('')}</div>`;

/* 一條路：從設計圖走到手裡的晶片 */
const realList = async () => { const n = RKEY.filter(k => S.vis?.['real:' + k]).length; go(await wait(done => { stage(''); const p = panel(`<h2>真實的晶圓廠</h2><p>跟著一顆晶片，走過真的八站。<br>每一站下面，是那裡的機台。${n ? `<br><b>走過 ${n} 站了。</b>` : ''}</p>
  <ol class="way">${RKEY.map((k, i) => `<li><button type="button" class="wst" data-g="real:${k}">${art(REAL[k].s[0].pic)}<span><small>第 ${i + 1} 站</small><b>${REAL[k].t}</b><em>${REAL[k].hook}</em></span>${seenR('real:' + k)}</button>${devRow(REAL[k].dev)}</li>`).join('')}</ol>
  <h3>圖解</h3>${GUIDE.map((g, i) => `<button type="button" class="lnrow" data-gd="${i}"><b>${g.t}</b><span>${g.k}</span></button>`).join('')}
  <button type="button" class="btn sec" data-g="hall">回晶圓展示廳</button>`, 1); $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); $$('[data-gd]', p).forEach(b => b.onclick = () => guide(+b.dataset.gd)); })); };

/* 一站：先猜，走一圈，比一比（按一個看一個），最後看誰在這裡上班 */
let rat = null;   // 從一站去看機台，回來接著那一頁
const realAt = k => async () => { const R = REAL[k], old = S.vis?.['real:' + k]; let i = 0, h = 0, got = null; if (rat?.k === k) ({ i, got } = rat); rat = null;
  go(await wait(done => { const draw = () => { stage(''); const x = R.s[i], last = i === R.s.length - 1;
    const body = x.guess ? `<div class="reply">${x.guess.map((g, j) => `<button type="button" class="opt ${got === null ? '' : j === x.ans ? 'ok' : j === got ? 'no' : ''}" data-j="${j}" ${got === null ? '' : 'disabled'}>${g[0]}</button>`).join('')}</div>${got === null ? '' : `<div class="fb ${got === x.ans ? 'ok' : 'hint'}" tabindex="-1">${x.guess[got][1]}</div>`}`
      : x.gens ? `<div class="gens">${CHIP.MACH.map((m, j) => `<button type="button" class="opt pic8 ${j === h ? 'sel' : ''}" data-h="${j}" aria-pressed="${j === h}">${still(['m_dry', 'm_wet', 'm_euv'][j])}<b>${m}</b></button>`).join('')}</div>${lines3(CHIP.HP[h])}<p class="read" aria-live="polite">約 ${Math.round(CHIP.HP[h])} 奈米。${x.gens[h]}</p>`
      : x.cmp ? `<div class="cmpb">${x.cmp.map((c, j) => `<button type="button" class="opt ${j === h ? 'sel' : ''}" data-h="${j}" aria-pressed="${j === h}">${c.t}</button>`).join('')}</div><div class="read" aria-live="polite">${x.cmp[h].l.map(t => `<p>${t}</p>`).join('')}</div>${x.cmp[h].pic ? `<div class="gpic">${art(x.cmp[h].pic)}</div>` : ''}`
      : x.steps ? `<ol class="road">${x.steps.map(s => `<li><b>${s[0]}</b>${s[1]}</li>`).join('')}</ol>` : x.jobs.map(j => `<div class="gvs"><div class="b"><small>${j[0]}</small>${j.slice(1).map(t => `<p>${t}</p>`).join('')}</div></div>`).join('');
    const p = panel(`<h2>${R.t}</h2>${x.pic ? `<div class="gpic">${art(x.pic)}</div>` : ''}<div class="rnav"><button type="button" class="btn sec" id="rp1" aria-label="上一頁" ${i ? '' : 'disabled'}>◀</button><b id="rno" tabindex="-1">${i + 1}／${R.s.length}　${x.t}</b><button type="button" class="btn sec" id="rn1" aria-label="下一頁" ${last || (x.guess && got === null && !old) ? 'disabled' : ''}>▶</button></div>${(x.l || []).map(t => `<p>${t}</p>`).join('')}${body}${x.f ? `<p class="small">${x.f}</p>` : ''}${last ? `<h3>這一站的機台</h3>${devRow(R.dev)}${srcs(R)}${onward('real:' + k, nextReal(k))}` : ''}${rbSay()}`, 1);
    if (last) visit('real:' + k); const turn = d => { i += d; h = 0; draw(); $('#rno').focus({ preventScroll: true }); }; $('#rp1').onclick = () => turn(-1); $('#rn1').onclick = () => turn(1);
    $$('[data-j]', p).forEach(b => b.onclick = () => { got = +b.dataset.j; log({ ev: 'real_guess', k, pick: x.guess[got][0], ok: got === x.ans }); draw(); $('.fb').focus({ preventScroll: true }); bring($('.fb')); }); $$('[data-h]', p).forEach(b => b.onclick = () => { h = +b.dataset.h; draw(); $(`[data-h="${h}"]`).focus(); }); $$('[data-g]', p).forEach(b => b.onclick = () => { if (/^dev:/.test(b.dataset.g)) rat = { k, i, got }; done(b.dataset.g); }); }; draw(); })); };

const srcs = x => `<details class="aid"><summary>資料來源（${x.seen} 查看）</summary><ul class="src">${x.src.map(s => `<li><a href="${s.u}" target="_blank" rel="noopener">${s.t}</a></li>`).join('')}</ul></details>`;
/* 設備卡：做什麼、怎麼做到、比一比（有表的才放）、有多大、誰在顧、誰做得出來、來源 */
const devCard = k => async () => { const D = DEV[k], at = RKEY.find(r => REAL[r].dev.includes(k)); visit('dev:' + k); go(await wait(done => { stage(''); const p = panel(`<h2>${D.name}</h2><p class="small" lang="en">${D.en}</p><div class="gpic">${art(D.pic)}</div><p><b>${D.job}</b></p>
  <h3>怎麼做到的</h3>${D.how.map(t => `<p>${t}</p>`).join('')}${k === 'scan' ? '<button type="button" class="btn sec" id="gd3">跟著光走一趟<small>看機台裡面</small></button>' : ''}
  ${D.rows ? `<h3>${D.cmp}</h3><table class="devt"><tr>${D.th.map(t => `<th scope="col">${t}</th>`).join('')}</tr>${D.rows.map(r => `<tr>${r.map((c, i) => i ? `<td>${c}</td>` : `<th scope="row">${c}</th>`).join('')}</tr>`).join('')}</table>` : ''}${D.note ? `<p class="small">${D.note}</p>` : ''}
  <h3>${D.bigt || '有多大'}</h3>${D.big.map(t => `<p>${t}</p>`).join('')}<h3>誰在顧它</h3>${D.who.map(t => `<p>${t}</p>`).join('')}<h3>誰做得出來</h3>${D.maker.map(t => `<p>${t}</p>`).join('')}${srcs(D)}${onward('dev:' + k, [['real:' + at, `真的「${REAL[at].t}」`, REAL[at].hook]])}${rbSay()}`, 1);
  if (k === 'scan') $('#gd3').onclick = () => guide(0); $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); })); };
Object.assign(N, { real: { w: '真實的晶圓廠', f: realList }, ...Object.fromEntries(RKEY.map(k => ['real:' + k, { w: REAL[k].t, f: realAt(k) }])), ...Object.fromEntries(Object.keys(DEV).map(k => ['dev:' + k, { w: DEV[k].name, f: devCard(k) }])) });
