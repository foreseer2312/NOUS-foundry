/* 案件本裡的圖解：真實的晶圓廠。四頁：機台、搭建、製程、故事和真的工廠。
   一步是 { t 名稱, l 說明, pic 圖 }。key 是要先解開哪件事：dust 解開 3 號機、sand 走到第二案；more 解開後才多出來，pre 是還沒解開時改放的話。
   依據在 realism/evidence_guide_a.md、evidence_guide_b.md，審計在 realism/audit_guide_a.md、audit_guide_b.md。每行 25 字內。 */
const GUIDE = [
  { k: '機台', t: '3 號機裡面，跟著光走一趟', fig: 'tool', f: '示意圖。真的機台外面是整片外殼，看不到裡面。', s: [
    { t: '雷射', l: ['光從這裡出發。波長 193 奈米，眼睛看不到。', '它放在機台外面，光走密封的管子進來。'] },
    { t: '照明', l: ['把光整理均勻，再照到光罩上。'] },
    { t: '光罩', l: ['線路的模板。光穿過它，就帶著圖案。', '示意圖。玻璃上的線路圖案沒有畫出來。'], pic: 'mask' },
    { t: '鏡頭', l: ['一整串鏡片，把圖案縮成四分之一。'] },
    { t: '水', l: ['鏡頭和晶圓中間，夾著一層很純的水。', '有這層水，線可以印得更細。'] },
    { t: '晶圓台', l: ['晶圓放在台子上，一格一格移動、曝光。', '新款同類機台一小時印近三百片，一次一層。'] },
    { t: '另一張台子', l: ['前一片在曝光，下一片先在這裡量好。', '量高低，也量記號，和上一層對得很準。'], key: 'dust', more: ['3 號機的灰塵，量表面高低就會露餡。', '只有放過髒台子的晶圓，才會糊在同一處。'] },
    { t: '塗佈顯影機', l: ['塗光阻、烘烤、顯影，在隔壁這台做。', '兩台連在一起。曝光完，再送回來顯影。'], pic: 'g_track' }] },
  { k: '搭建', t: '曝光機怎麼蓋起來', fig: 'build', f: '公開資料多半在講更新型的 EUV 機台。3 號機這一類，大步驟相近。', s: [
    { t: '準備廠房', l: ['機台下面要有很穩的底座，擋住振動。', '連有人走過高架地板，都會帶來振動。'], pic: 'g_base' },
    { t: '原廠先測', l: ['先在原廠的無塵室測過，合格才出貨。'] },
    { t: '分箱運來', l: ['拆成很多箱，運到晶圓廠。', '有一台更新的 EUV 機台，裝了 250 多箱。'], pic: 'g_crate' },
    { t: '組裝', l: ['在無塵室裡，一塊一塊裝回去。', '原廠工程師和廠裡的工程師一起做。'], pic: 'g_fit' },
    { t: '接管線', l: ['電、冷卻水、純水、氣體、排氣、網路。', '分階段接上，每一段都要簽核。'] },
    { t: '校正', l: ['鏡頭、感測器、台子，一樣一樣調準。'], pic: 'g_align' },
    { t: '試印、驗收', l: ['印幾片來量。數字合格，才開始印產品。', '新型 EUV 機台，光安裝就要好幾個月。'] }] },
  { k: '製程', t: '一片晶圓，怎麼變成晶片', fig: 'flow', f: '示意圖，省略了烘烤和磨平。每層步驟不全一樣。', s: [
    { t: '空白的晶圓', key: 'sand', l: ['一片又圓又亮的矽。', '石英煉成純矽，拉成矽棒，再切片、磨亮。'], pre: ['一片又圓又亮的矽。', '它是怎麼來的？後面的案子會查到。'], pic: 'W0' },
    { t: '鍍膜', l: ['先鋪上一層很薄的材料。'] },
    { t: '塗光阻', l: ['再塗一層照了光會改變的膠，叫光阻。'] },
    { t: '曝光', l: ['用光把圖案印在光阻上。', '3 號機做的就是這一步。'], pic: 'bay' },
    { t: '顯影', l: ['洗掉一部分光阻，圖案就露出來。'] },
    { t: '蝕刻', l: ['沒被光阻蓋住的地方，往下挖掉。', '有些層不挖，改成把離子打進去。'] },
    { t: '去光阻、清洗', l: ['去掉剩下的光阻，洗乾淨，再做下一層。', '先進的晶片，曝光可能要 80 次以上。'] },
    { t: '接線', l: ['電晶體做好後，再用金屬線接起來。', '接線也要疊很多層，做法和上面那圈很像。'] },
    { t: '測試', l: ['還在晶圓上，就一顆一顆量，記下好壞。'], pic: 'W8' },
    { t: '切割、封裝', l: ['切成一顆一顆，裝進外殼，再測一次。', '從空白晶圓算起，約兩到四個月，有的更久。'], pic: 'g_dice' }] },
  { k: '真相', t: '故事和真的工廠，差在哪？', pic: 'g_team', i: ['故事為了好玩，把大家寫得迷糊一點。', '真的工廠，靠資料、流程和一整個團隊。'], f: '科學是真的：光怎麼走、線為什麼糊，都照真的原理寫。', s: [
    { a: '你第一天就進去查案。', l: ['新人要先受訓、考試，才能操作機台。', '有一家廠，光是跟著前輩就要六週。'] },
    { a: '糊了三天，大家還在吵。', l: ['工廠會定期用監控片量機台。', '偏得太多，系統會警告，先把貨擋下來。', '小偏差不好抓，有時拖好幾週才發現。'] },
    { a: '沈課長一句話，就要拆機。', l: ['理想上先找根本原因，必要時請原廠幫忙。', '機台一停，常常先忙著救急。', '修完要寫報告，再確認機台合格。'] },
    { a: '一台停下來，大家急成這樣。', l: ['同一種機台通常有好幾台。', '別台能先接一些，可是停機很花錢。'] },
    { a: '老 K 花四個小時清台子。', key: 'dust', l: ['打開來用手清，真的大約要四小時。', '有些新機台會自己清，不用打開。'] },
    { a: '沈課長、老 K、阿光、小葵。', l: ['他們都是編的。真的工廠裡有：', '設備工程師，顧機台。', '製程工程師，顧製程和良率。', '整合工程師，把整條流程串起來。'] }] }];

/* ── 圖 ── 每個 <g data-n> 是一步，正在看的那一步會亮起來 */
const GFIG = (() => {
  const r = (x, y, w, h, f, o = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" ${o}/>`, ink = 'stroke="#22303f" stroke-width="2"', p = (d, c, w = 4, o = '') => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" ${o}/>`;
  const dot = (n, x, y) => `<g class="n"><circle cx="${x}" cy="${y}" r="13"/><text x="${x}" y="${y + 5}">${n}</text></g>`;
  const g = (n, x, y, body) => `<g data-n="${n}" tabindex="-1"><rect class="hit" x="${x - 24}" y="${y - 24}" width="48" height="48"/>${body}${dot(n, x, y)}</g>`;
  const tx = (x, y, t, s = 13, o = '') => `<text x="${x}" y="${y}" text-anchor="middle" font-size="${s}" font-weight="700" fill="#22303f" ${o}>${t}</text>`;
  const V6 = '#7a55c7', wf = (x, y, w) => r(x, y, w, 5, '#5f7fb0', 'rx="2"');
  const tool = `<svg viewBox="0 0 400 290" role="img" aria-label="曝光機的剖面示意圖">${r(0, 268, 400, 22, '#d8cfbd')}${r(88, 12, 228, 256, '#fffdf8', ink + ' rx="8"')}
    ${g(1, 24, 176, r(6, 200, 70, 56, '#cdd6e2', ink + ' rx="5"') + p('M41 200V36H140', '#b9c2d0', 14) + p('M41 200V36H140', V6, 4))}
    ${g(2, 118, 60, r(138, 22, 84, 30, '#e3d9f5', ink + ' rx="4"') + p('M180 52V74', V6, 16, 'opacity=".55"'))}
    ${g(3, 118, 92, r(140, 76, 80, 8, '#a9c3d8', ink) + [0, 1, 2, 3, 4].map(i => r(152 + i * 13, 77, 6, 6, '#22303f')).join(''))}
    ${g(4, 118, 134, `<path d="M158 86H202L190 172H170Z" fill="${V6}" opacity=".28"/>` + r(148, 96, 64, 72, 'none', ink + ' rx="6"') + [106, 124, 142, 158].map((y, i) => `<ellipse cx="180" cy="${y}" rx="${26 - i * 3}" ry="6" fill="#c9e6ea" ${ink}/>`).join(''))}
    ${g(5, 118, 178, r(166, 169, 28, 12, '#5bb4e0', 'rx="3"'))}
    ${g(6, 118, 222, wf(140, 182, 82) + r(136, 188, 90, 20, '#b9c2d0', ink + ' rx="3"') + r(128, 226, 178, 10, '#8f9bb2') + p('M150 208V226M212 208V226', '#8f9bb2', 6))}
    ${g(7, 292, 154, wf(238, 182, 66) + r(236, 188, 70, 20, '#b9c2d0', ink + ' rx="3"') + r(248, 118, 18, 22, '#f0a83a', ink + ' rx="3"') + p('M257 142V180', '#c8402a', 2.5, 'stroke-dasharray="5 4"') + p('M250 208V226M294 208V226', '#8f9bb2', 6))}
    ${g(8, 358, 100, r(326, 122, 66, 146, '#dfe9df', ink + ' rx="5"') + [138, 170, 202].map(y => r(336, y, 46, 22, '#fffdf8', ink) + wf(344, y + 11, 30)).join('') + p('M326 196H308', '#22303f', 3) + p('M314 190L308 196L314 202M320 190L326 196L320 202', '#22303f', 3))}</svg>`;
  const pipe = (x, c) => p(`M${x} 246V210H${x < 300 ? 236 : 330}V190`, c, 5);
  const build = `<svg viewBox="0 0 400 290" role="img" aria-label="曝光機從準備廠房到驗收的示意圖">${r(150, 14, 244, 262, '#fffdf8', ink + ' rx="4"')}${r(150, 258, 244, 18, '#b8ad97')}${p('M150 192H226M340 192H394', '#22303f', 5, 'stroke-dasharray="10 5"')}
    ${g(1, 186, 234, r(226, 192, 114, 66, '#c9bfa9', ink) + p('M240 206H326M240 222H326M240 238H326', '#a89c82', 2))}
    ${g(2, 28, 34, `<path d="M8 100V62L36 44V62L64 44V62L92 44V100Z" fill="#cdd6e2" ${ink}/>` + r(30, 72, 40, 28, '#fffdf8', ink + ' rx="2"') + p('M40 86l7 7 13-14', '#14776b', 4))}
    ${g(3, 28, 160, r(10, 186, 62, 38, '#d9b071', ink) + p('M31 186V224M51 186V224', '#8a6742', 2) + `<path d="M74 196H96L108 210V224H74Z" fill="#8f9bb2" ${ink}/>` + `<circle cx="28" cy="228" r="8" fill="#22303f"/><circle cx="92" cy="228" r="8" fill="#22303f"/>` + p('M116 210H142M134 202L142 210L134 218', '#22303f', 3) + p('M50 106V150M42 142L50 150L58 142', '#22303f', 3))}
    ${g(4, 186, 116, r(214, 92, 44, 98, '#e8edf4', ink + ' rx="3"') + r(261, 78, 44, 112, '#e8edf4', ink + ' rx="3"') + r(308, 92, 44, 98, '#e8edf4', ink + ' rx="3"') + p('M283 30V62M274 54L283 64L292 54', '#22303f', 3))}
    ${g(5, 372, 224, p('M352 258V176', '#2f6fb3', 5) + p('M360 258V166H352', '#f0a83a', 5) + p('M344 258V200', '#14776b', 5))}
    ${g(6, 244, 60, p('M283 108V180M247 144H319', '#c8402a', 2.5) + `<circle cx="283" cy="144" r="22" fill="none" stroke="#c8402a" stroke-width="2.5"/>`)}
    ${g(7, 372, 60, `<circle cx="372" cy="112" r="20" fill="#5f7fb0" ${ink}/>` + p('M362 112l8 8 13-15', '#fffdf8', 4))}</svg>`;
  /* 製程：六個站繞一圈，每站畫晶圓的側面 */
  const sub = (x, y) => r(x, y, 54, 9, '#8f9bb2'), film = (x, y) => r(x, y, 54, 6, '#e0a13c'), cut = (x, y, c, h) => [0, 21, 42].map(i => r(x + i, y, 12, h, c)).join(''), R = '#c8546a';
  const side = { 2: (x, y) => sub(x, y) + film(x, y - 6), 3: (x, y) => sub(x, y) + film(x, y - 6) + r(x, y - 14, 54, 8, R), 4: (x, y) => sub(x, y) + film(x, y - 6) + r(x, y - 14, 54, 8, R) + [12, 33].map(i => r(x + i, y - 14, 9, 8, '#f2b6c1') + p(`M${x + i + 4.5} ${y - 30}V${y - 15}`, V6, 4)).join(''), 5: (x, y) => sub(x, y) + film(x, y - 6) + cut(x, y - 14, R, 8), 6: (x, y) => sub(x, y) + cut(x, y - 6, '#e0a13c', 6) + cut(x, y - 14, R, 8), 7: (x, y) => sub(x, y) + cut(x, y - 6, '#e0a13c', 6) };
  const box = (n, x, y, t) => g(n, x + 8, y + 2, r(x, y, 92, 72, '#fffdf8', ink + ' rx="8"') + side[n](x + 21, y + 44) + tx(x + 46, y + 67, t, 12.5)), end = (n, x, t, b) => g(n, x + 8, 236, r(x, 234, 108, 52, '#fffdf8', ink + ' rx="8"') + b + tx(x + 54, 280, t, 12.5)), ar = d => p(d, '#22303f', 3);
  const flow = `<svg viewBox="0 0 400 300" role="img" aria-label="晶片製程的示意圖：六個步驟繞圈，再接線、測試、封裝"><ellipse cx="238" cy="114" rx="92" ry="22" fill="#e8f0fa"/>${tx(238, 119, '一層繞一圈，做很多層', 13)}
    ${g(1, 16, 26, `<ellipse cx="38" cy="54" rx="30" ry="12" fill="#a9c3d8" ${ink}/>` + tx(38, 88, '晶圓', 12.5) + ar('M72 54H88M81 47L88 54L81 61'))}
    ${box(2, 92, 16, '鍍膜')}${box(3, 196, 16, '塗光阻')}${box(4, 300, 16, '曝光')}${box(5, 300, 140, '顯影')}${box(6, 196, 140, '蝕刻')}${box(7, 92, 140, '去光阻、清洗')}
    ${ar('M185 58H195M190 53L195 58L190 63M289 58H299M294 53L299 58L294 63')}${ar('M346 90V138M339 130L346 138L353 130')}${ar('M299 182H289M294 177L289 182L294 187M195 182H185M190 177L185 182L190 187')}${ar('M138 138V92M131 100L138 92L145 100')}${ar('M91 182H58V232M51 224L58 232L65 224')}
    ${end(8, 4, '接線，也繞圈', p('M22 262V248H48V262M60 262V248H88V262', '#b8432b', 4))}${end(9, 146, '測試', wf(172, 262, 56) + p('M190 242L196 260M212 242L206 260', '#22303f', 3))}${end(10, 288, '切割、封裝', r(322, 246, 40, 18, '#2d3350', 'rx="2"') + [328, 337, 346, 355].map(x => `<circle cx="${x}" cy="266" r="2.6" fill="#8a93a6"/>`).join(''))}
    ${ar('M113 260H144M137 253L144 260L137 267')}${ar('M255 260H286M279 253L286 260L279 267')}</svg>`;
  return { tool, build, flow }; })();

/* ── 畫面 ── 在案件本小視窗裡打開，不離開正在查的案子 */
const guide = (pg = 0, st = 0) => { const has = k => k === 'dust' ? S.sol[3] : S.fin.D4, P = GUIDE[pg], L = P.s.filter(x => P.fig || !x.key || has(x.key)), x = L[st];
  const text = x => (x.key && x.pre && !has(x.key) ? x.pre : x.l).concat(x.more && has(x.key) ? x.more : []).map(t => `<p>${t}</p>`).join(''), pic = n => n && (!/^g_/.test(n) || ART.has(n)) ? `<div class="gpic">${art(n)}</div>` : '';
  log({ ev: 'guide', page: P.k, step: P.fig ? st + 1 : 0 });
  const tabs = `<div class="gtab" role="tablist">${GUIDE.map((g, i) => `<button type="button" role="tab" aria-selected="${i === pg}" data-pg="${i}">${g.k}</button>`).join('')}</div>`;
  const body = P.fig ? `<div class="gbd"><div class="gfig">${GFIG[P.fig]}</div><div><div class="gnav"><button type="button" id="gp" aria-label="上一步" ${st ? '' : 'disabled'}>◀</button><b aria-live="polite">${st + 1}　${x.t}</b><button type="button" id="gn" aria-label="${st < L.length - 1 ? '下一步' : '下一頁'}">▶</button></div><div class="gtx">${text(x)}</div>${pic(x.pic)}</div></div>`
    : `<div class="gtx">${P.i.map(t => `<p>${t}</p>`).join('')}</div>${pic(P.pic)}${L.map(x => `<div class="gvs"><p class="a"><small>故事裡</small>${x.a}</p><div class="b"><small>真的工廠</small>${text(x)}</div></div>`).join('')}${P.s.length > L.length ? '<p class="gmore">還有一條，解開 3 號機之謎才會出現。</p>' : ''}`;
  const keep = dlg.open && $('.gtab', din) && !(P.fig && st === 0) ? dlg.scrollTop : 0;
  open(`<div class="ghd"><h2>真實的晶圓廠</h2></div>${tabs}<h3>${P.t}</h3>${body}<p class="small">${P.f}</p>`); $('.ghd', din).append($('#cl')); dlg.scrollTop = keep;
  $$('[data-pg]', din).forEach(b => b.onclick = () => guide(+b.dataset.pg));
  if (P.fig) { $$('.gfig [data-n]', din).forEach(e => { const n = +e.dataset.n - 1; e.classList.toggle('on', n === st); e.classList.toggle('yet', n > st); e.onclick = () => guide(pg, n); }); $('#gp').onclick = () => guide(pg, st - 1); $('#gn').onclick = () => st < L.length - 1 ? guide(pg, st + 1) : guide(pg + 1); } };
if (typeof module !== 'undefined') module.exports = { GUIDE };
