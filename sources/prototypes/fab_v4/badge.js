/* 帶走的證明：識別證背面的徽章、每枚徽章的依據、方向卡、給家人看的圖片。全部由程式畫，不用生圖。
   徽章只跟驗收事件走：外環一段＝一個學習點的證明（隔天、沒有提示、兩題都對）；隔 7 天以上再解一次還對，那一段變金色。沒做到不扣。 */
const BC = { mat: '#8a5a2b', digital: '#2f6fb3', analog: '#7a55c7', device: '#a33f63', litho: '#23819c', integ: '#14776b', equip: '#4b5a70', pack: '#b8432b', test: '#3f7d3a' };
const NM9 = { mat: '材料', digital: '數位', analog: '類比', device: '元件', litho: '微影', integ: '整合', equip: '設備', pack: '封裝', test: '測試' };
/* 圖案都畫在 200 × 200 的中間，白線 */
const ICON = {
  mat: '<path d="M100 58l36 21v42l-36 21-36-21V79Z"/><path d="M64 79l36 21 36-21M100 100v42"/>',
  digital: '<path d="M58 120V82h22v38h20V82h22v38h20V82"/>',
  analog: '<path d="M56 100c8-40 22-40 30 0s22 40 30 0 20-38 28-8"/>',
  device: '<path d="M58 128h26v-22h32v22h26M80 90h40M100 90V62"/>',
  litho: '<path d="M74 58h52M80 62l16 46M120 62l-16 46"/><path d="M66 132h14M93 132h14M120 132h14" stroke-width="13" stroke-linecap="butt"/>',
  integ: '<path d="M100 60l42 20-42 20-42-20ZM58 100l42 20 42-20M58 120l42 20 42-20"/>',
  equip: '<circle cx="100" cy="102" r="40"/><path d="M100 102l20-22M72 122h0M128 122h0"/><circle cx="100" cy="102" r="5" fill="#fff"/>',
  pack: '<rect x="66" y="74" width="68" height="34" rx="4"/><path d="M56 122h88"/><path d="M76 115h0M92 115h0M108 115h0M124 115h0" stroke-width="13"/>',
  test: '<path d="M64 134h72V100H64ZM100 58v30M90 80l10 14 10-14"/><path d="M84 117l10 9 20-18" stroke-width="7"/>'
};
const CASEB = {
  1: ['3 號機之謎', '#1b2342', '<path d="M62 70v60M78 70v60M94 70v60" stroke-width="9"/><path d="M112 70v60M126 70v60M140 70v60" stroke-width="5" opacity=".45"/><circle cx="127" cy="100" r="10" fill="#f0a83a" stroke="none"/>'],
  2: ['沙之謎', '#8a5a2b', '<path d="M56 134q22-46 44-46t44 46Z"/><path d="M100 88V60M88 70l12-12 12 12"/><path d="M84 120h0M100 108h0M116 122h0" stroke-width="10"/>'],
  3: ['下午三點之謎', '#a33a22', '<circle cx="100" cy="100" r="42"/><path d="M100 74v26h22"/><path d="M100 48v0" /><path d="M62 146q6-8 0-16M100 160q6-8 0-14M138 146q6-8 0-16" stroke-width="6" stroke="#f0a83a"/>']
};
const ring = (n, i, r) => { const g = n > 1 ? 7 : 0, a = (i * 360 / n + g / 2 - 90) * Math.PI / 180, b = ((i + 1) * 360 / n - g / 2 - 90) * Math.PI / 180; return `M${(100 + r * Math.cos(a)).toFixed(1)} ${(100 + r * Math.sin(a)).toFixed(1)}A${r} ${r} 0 0 1 ${(100 + r * Math.cos(b)).toFixed(1)} ${(100 + r * Math.sin(b)).toFixed(1)}`; };
/* seg：每一段 0 還沒、1 證明、2 金色 */
const badgeArt = (k, seg, neu = -1) => { const on = seg.filter(Boolean).length, full = on === seg.length, c = BC[k];
  return `<circle cx="100" cy="100" r="96" fill="${full ? '#fff6dc' : '#f3ede0'}" stroke="${full ? '#a87a1c' : '#cfc4ae'}" stroke-width="3"/>${seg.map((v, i) => `<path d="${ring(seg.length, i, 82)}" fill="none" stroke="${v === 2 ? '#d99a1c' : v ? c : '#ddd2bc'}" stroke-width="${v === 2 ? 17 : 14}"${i === neu ? ' class="neu"' : ''}/>${v === 2 ? `<path d="${ring(seg.length, i, 82)}" fill="none" stroke="#fff0b8" stroke-width="4"/>` : ''}`).join('')}<circle cx="100" cy="100" r="64" fill="${on ? c : '#e6dcc8'}"/><circle cx="100" cy="100" r="58" fill="none" stroke="#fff" stroke-width="1.5" opacity="${on ? .5 : .7}"/><g fill="none" stroke="${on ? '#fff' : '#b3a68c'}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" opacity="${full || !on ? 1 : .85}">${ICON[k]}</g>`; };
const caseArt = (n, on) => { const [, c, g] = CASEB[n]; return `<path d="M100 6l82 47v94l-82 47-82-47V53Z" fill="${on ? '#fff6dc' : '#f3ede0'}" stroke="${on ? '#a87a1c' : '#cfc4ae'}" stroke-width="4" stroke-linejoin="round" ${on ? '' : 'stroke-dasharray="9 7"'}/><path d="M100 20l70 40v80l-70 40-70-40V60Z" fill="${on ? c : '#e6dcc8'}"/><path d="M100 27l64 37v72l-64 37-64-37V64Z" fill="none" stroke="#fff" stroke-width="1.5" opacity=".55"/><g fill="none" stroke="${on ? '#fff' : '#b3a68c'}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">${on ? g : g.replace(/#f0a83a/g, '#b3a68c')}</g>`; };
const TENTH = '<circle cx="100" cy="100" r="92" fill="none" stroke="#a3967c" stroke-width="4" stroke-dasharray="4 11" stroke-linecap="round"/>';
const svgB = (x, t) => `<svg viewBox="0 0 200 200" role="img" aria-label="${t}">${x}</svg>`;

/* ── 狀態 ── */
const days = (a, b) => Math.round((new Date(b) - new Date(a)) / 864e5);
const lpOf = id => S.st?.[LPS[id].k]?.lp[id] || {}, seg = k => STN[k].lps.map(p => { const e = lpOf(p.id); return e.gold ? 2 : e.cert ? 1 : 0; });
const canGold = id => { const e = lpOf(id); return !!e.cert && !e.gold && days(e.cert, now()) >= 7 && (e.try || e.cert) < now(); };
const lit = k => seg(k).filter(Boolean).length, litAll = () => SK.reduce((a, k) => a + lit(k), 0), hasProof = () => [1, 2, 3].some(n => S.cert[n]) || litAll() > 0;
/* 解開任何一站，或拿到第一段證明，就能寫方向卡，不必等第三案 */
const canDir = () => !!(S.dir || S.sc['10-4'] || litAll() || SK.some(k => S.like?.[k] !== undefined)), dirName = () => S.dir ? '我的方向卡' : '寫一張方向卡';
/* 每個學習點一句「能……」，只寫驗收題真的考過的事 */
const CAN = {
  '0101': '能比較雜質和摻雜的量，判斷要多純', '0102': '能說明原子排整齊，對電子有什麼差別', '0103': '能估出一片晶圓裡有多少矽原子', '0104': '能看純度報告，判斷這批矽能不能用', '0105': '能重算原子數和體積，判斷說法對不對',
  '0201': '能說明晶片的電花在切換，白工也花電', '0202': '能算出電壓變一點，能量會變多少', '0203': '能算出整顆晶片光是切換花多少電', '0204': '能判斷要省電，先動哪一個', '0205': '能重算功耗，判斷說法對不對',
  '0301': '能說明多出來的電壓，變成了什麼', '0302': '能算出晶片裡面熱到幾度', '0303': '能替不同的用電，挑合適的降壓方法', '0304': '能重算發熱和溫度，判斷說法對不對',
  '0401': '能說明關小電流要的電壓，由溫度決定', '0402': '能算出關緊一顆電晶體，要多少電壓', '0403': '能判斷電壓往下降，划不划算', '0404': '能重算關緊要的電壓，判斷說法對不對',
  '0501': '能說明線太密，為什麼印不出來', '0502': '能算出一台機器最細印到幾奈米', '0503': '能判斷哪個辦法真的能印得更細', '0504': '能重算最細的線寬，判斷說法對不對',
  '0601': '能說明打進去的磷，濃度怎麼算', '0602': '能從片電阻偏高，推出磷是多還是少', '0603': '能算出這一層該有的片電阻', '0606': '能從片電阻，算出磷少了幾成', '0604': '能看機台紀錄，判斷先查哪一站', '0605': '能重算磷和電阻，判斷說法對不對',
  '0701': '能說明腔體為什麼要抽掉空氣', '0702': '能說明閥都關了，壓力為什麼還會爬', '0703': '能算出壓力爬多快，少做幾片', '0704': '能分辨漏氣和釋氣，決定先查哪裡', '0705': '能看爬升的快慢，判斷說法對不對',
  '0801': '能說明一熱一冷，誰在拉扯凸塊', '0802': '能算出角落的凸塊被扯開多少', '0803': '能替這顆晶片，挑合適的對策', '0804': '能算錯開多少，判斷說法對不對',
  '0901': '能說明晶粒越大，為什麼越容易壞', '0902': '能算出一顆晶片該有的良率', '0903': '能判斷先查測試端，還是製程端', '0904': '能重算成本和預期數，判斷說法對不對' };
const CASECAN = { 1: ['能從壞掉的位置，推出是哪裡的問題', '能比較波長和鏡頭，排出誰印得更細'], 2: ['能換成同一種單位，再比誰比較純', '能算出要幾道純化，才夠純'], 3: ['能看出報告少量了哪一種條件', '能分辨是一個原因，還是兩個湊在一起'] };

/* ── 識別證背面 ── */
const backHTML = () => `<div class="idc"><i class="slit"></i><p class="idn">R-27<small>識別證背面</small></p><div class="b3">${[1, 2, 3].map(n => `<button type="button" class="bdg" data-b="c${n}">${svgB(caseArt(n, !!S.cert[n]), `${CASEB[n][0]}，${S.cert[n] ? '拿到了' : '還沒'}`)}<span>${CASEB[n][0]}</span></button>`).join('')}</div><div class="b9">${SK.map(k => `<button type="button" class="bdg" data-b="${k}">${svgB(badgeArt(k, seg(k)), `${NM9[k]}，${lit(k)}／${seg(k).length} 段`)}<span>${NM9[k]}</span></button>`).join('')}<button type="button" class="bdg ten" data-b="ten">${svgB(TENTH, '第十格，空的')}<span>　</span></button></div></div>`;
const goldNote = id => { const e = lpOf(id); return e.gold ? `隔了 ${e.gd} 天，還做得出來` : canGold(id) ? '可以挑戰金色了' : `${days(now(), e.cert) + 7} 天後，可以挑戰金色`; };
const badgeInfo = b => { if (b === 'ten') return `<div class="big">${svgB(TENTH, '第十格')}</div><h2>第十格</h2><p>上面沒有寫站名。</p><p>老 K 說，二十年來沒看過它亮。</p>`;
  if (b[0] === 'c') { const n = +b[1], on = S.cert[n]; return `<div class="big">${svgB(caseArt(n, !!on), CASEB[n][0])}</div><h2>${CASEB[n][0]}</h2>${on ? `<ul class="can">${CASECAN[n].map(x => `<li>${x}</li>`).join('')}</ul><p class="small">${on}　換一個沒看過的案子，沒有提示，兩題都對。</p>${certHTML(n)}` : '<p>親手解開這個案子，再換一個新案子也解得開，它就會亮。</p>'}`; }
  const ls = STN[b].lps, g = seg(b); return `<div class="big">${svgB(badgeArt(b, g), STN[b].name)}</div><h2>${STN[b].name}</h2><p>${g.every(Boolean) ? '整圈都亮了，這枚徽章是你的。' : `亮了 ${lit(b)} 段，一圈有 ${g.length} 段。`}</p><ul class="segs">${ls.map((p, i) => { const e = lpOf(p.id); return `<li class="${g[i] ? 'on' : ''} ${g[i] > 1 ? 'au' : ''}"><b>${CAN[p.id]}</b>${e.cert ? `<small>${e.cert}　隔 ${Math.max(1, days(e.done, e.cert))} 天，沒有提示，兩題都對<br>${goldNote(p.id)}</small><button type="button" class="lnk" data-p="${p.id}">看解過的題目</button>${canGold(p.id) ? `<button type="button" class="lnk" data-go="prf:${p.id}">再解一次，換金色</button>` : ''}` : `<small>${e.done ? '做過了，隔一天再解一次就會亮' : '還沒做過'}</small>`}</li>`; }).join('')}</ul>`; };
/* 他解過的題目：可以拿給家人試 */
const solvedHTML = id => { const { p } = LPS[id], e = lpOf(id), it = p.proof[0], d = e.pf?.alt && it.alt ? it.alt : it.data || {}, A = it.calc ? it.calc(d) : null, T = v => RU.tx(v, d, A), ans = it.type === 'mark' ? it.ans.map(i => it.lines[i]).join('、') : it.calc ? `約 ${+A.toPrecision(3)} ${it.unit || ''}${it.judge ? '，' + it.opts[it.judge(d)] : ''}` : `${T(it.opts[it.ans])}${it.reasons ? '。' + T(it.reasons[it.rans]) : ''}`;
  return `<h2>解過的一題</h2><p class="small">拿給家人試試看。</p>${it.ctx ? `<p class="ctx">${T(it.ctx)}</p>` : ''}<p class="q">${T(it.q)}</p>${it.lines || it.opts ? `<ul>${(it.lines || it.opts).map(x => `<li>${T(x)}</li>`).join('')}</ul>` : ''}${it.reasons ? `<p>為什麼？</p><ul>${it.reasons.map(x => `<li>${T(x)}</li>`).join('')}</ul>` : ''}<details class="aid"><summary>看答案</summary><p><b>${ans}</b></p><p>${T(it.why)}</p></details>`; };
const wireBack = r => { $$('[data-b]', r).forEach(b => b.onclick = () => showB(b.dataset.b)); };
const showB = b => { log({ ev: 'badge_open', b }); open(badgeInfo(b) + '<button type="button" class="btn sec" id="bk0">看整張識別證</button>'); $('#bk0').onclick = showBack; $$('[data-p]', din).forEach(x => x.onclick = () => { open(solvedHTML(x.dataset.p) + '<button type="button" class="btn sec" id="bk1">回這枚徽章</button>'); $('#bk1').onclick = () => showB(b); }); $$('[data-go]', din).forEach(x => x.onclick = () => go(x.dataset.go)); };
const showBack = () => { open(`${backHTML()}<p class="small">點一枚，看它代表做得到什麼。${litAll() ? '' : '外面那一圈，每段是一項做得到的事。'}</p>${canDir() ? `<button type="button" class="btn" id="dc">${dirName()}</button>` : ''}${hasProof() ? '<button type="button" class="btn gold" id="fm">做一張給家人看</button>' : ''}`); wireBack(din); if ($('#dc')) $('#dc').onclick = () => go('dir'); if ($('#fm')) $('#fm').onclick = () => go('give'); };

/* ── 方向卡：上半是程式填的證據，下半由學生自己寫，可以一直改 ── */
const BEAT = ['看懂', '關鍵數字', '做判斷', '回報主管'], BT = { 看懂: '看懂為什麼', 關鍵數字: '算出關鍵數字', 做判斷: '做判斷', 回報主管: '判斷說法站不站得住' };
const beatN = b => Object.keys(LPS).filter(id => LPS[id].p.beat === b && lpOf(id).cert).length;
const FUN = ['翻報告找線索', '動手做實驗', '算出數字', '判斷是誰的問題', '去問別人', '寫給別人看懂'], WHY = ['做的時候會忘記時間', '想知道更多', '我好像做得不錯', '跟想像的不一樣', '有朋友或家人在做'];
const NEXT = ['去那一站，再查一件怪事', '找做這份工作的人，問一個問題', '把一個案子講給別人聽', '先不急，過一陣子再看'];
const LIKE = ['想，再給我一件', '還可以', '這次就好'];
const evid = () => { const c = [1, 2, 3].filter(n => S.cert[n]), st = SK.filter(k => lit(k)), n = ['D4', 'S2', 'T4'].filter(k => S.fin[k]).length + (S.sc['10-4'] && !S.fin.T4 ? 1 : 0), lk = SK.filter(k => S.like?.[k] !== undefined);
  return `<h3>做到什麼</h3><ul>${c.length ? `<li>親手解開 ${c.length} 個大案子</li>` : n ? `<li>跟著查完 ${n} 個大案子</li>` : ''}${st.map(k => `<li>${NM9[k]}：${lit(k)} 項，隔天還做得到</li>`).join('')}${litAll() ? `<li>${BEAT.filter(beatN).map(b => `${BT[b]} ${beatN(b)} 項`).join('、')}</li>` : ''}</ul>${lk.length ? `<p class="small">做完以後說的：${lk.map(k => `${NM9[k]}「${LIKE[S.like[k]]}」`).join('、')}</p>` : ''}${st.length < 3 ? `<p class="small">${st.length ? `目前只有 ${st.length} 站的證據，還看不出偏好。` : '九個工作站的證據還沒有。'}多走幾站，再回來改。</p>` : ''}`; };
const dirHTML = v => `<div class="dirc"><p class="idn">方向卡<small>R-27　${v.d}</small></p>${evid()}<div class="pen"><h3>接下來，想多看看</h3><p class="hw">${v.go.length ? v.go.map(k => ST.find(x => x[0] === k)[1]).join('、') : '還不確定，先多試幾種'}</p>${v.fun.length ? `<p>查案的時候，最投入的是<b>${v.fun.join('、')}</b></p>` : ''}${v.why ? `<p>因為${v.why}</p>` : ''}${v.say ? `<p class="hw">「${esc(v.say)}」</p>` : ''}<p>下一步：<b>${v.next}</b></p></div><p class="small">這是到 ${v.d} 為止的紀錄，由本人填寫。想法會變，隨時可以改。</p></div>`;
const chipsQ = (h, sub, xs, max, extra = '', init = []) => wait(done => { stage(''); let sel = [...init]; const p = panel(`<span class="kind">方向卡</span><h2>${h}</h2><p>${sub}</p><div class="chips big">${xs.map((x, i) => `<button type="button" data-i="${i}" aria-pressed="false">${x}</button>`).join('')}</div>${extra}<button type="button" class="btn" id="ok">寫好了</button>`, 1), B = $$('[data-i]', p), draw = () => { B.forEach((b, i) => { b.classList.toggle('sel', sel.includes(i)); b.setAttribute('aria-pressed', sel.includes(i)); }); $('#ok').disabled = !sel.length; };
  B.forEach((b, i) => b.onclick = () => { sel = sel.includes(i) ? sel.filter(x => x !== i) : [...sel, i].slice(-max); draw(); }); draw(); $('#ok').onclick = () => done([sel, $('#tx')?.value.trim() || '']); });
async function dirForm() { const o = S.dir?.[S.dir.length - 1], ix = (xs, v) => (v || []).map(x => xs.indexOf(x)).filter(i => i >= 0);
  const [a] = await chipsQ('查案的時候，你最投入哪一段？', '最多選兩個。', FUN, 2, '', ix(FUN, o?.fun));
  let [b] = await chipsQ('接下來，想多看看哪一種工作？', '最多選兩個。還不確定也是答案。', [...ST.map(x => x[1].replace('入門：從沙子到晶圓', '材料與晶圓')), '還不確定'], 2, '', ix([...ST.map(x => x[0]), '?'], o ? (o.go.length ? o.go : ['?']) : [])); if (b.includes(9)) b = [];
  const [c, say1] = await chipsQ('為什麼？', '選一個最像的。', WHY, 1, `<label for="tx"><b>想補一句，就寫在這裡</b>（可以不寫）</label><textarea id="tx" maxlength="40" placeholder="寫給以後的自己">${esc(o?.say || '')}</textarea><p class="small">只存在這台裝置。</p>`, ix(WHY, o ? [o.why] : []));
  const [e] = await chipsQ('下一步，先做哪一件小事？', '選一個就好。', NEXT, 1, '', ix(NEXT, o ? [o.next] : []));
  const v = { d: now(), fun: a.map(i => FUN[i]), go: b.map(i => ST[i][0]), why: WHY[c[0]], say: say1, next: NEXT[e[0]] }; S.dir = [...(S.dir || []).filter(x => x.d !== v.d), v].slice(-12); gain('寫好了', '方向卡'); log({ ev: 'dir', go: v.go, fun: v.fun, why: v.why, next: v.next, n: S.dir.length }); save(); return v; }
const dirPage = async () => { stage(''); const h = S.dir || [], v = h[h.length - 1]; if (!v) { await dirForm(); return go('dir'); } const old = h.slice(0, -1).reverse(), t = v.go[0];
  const r = await wait(done => { const p = panel(`${dirHTML(v)}${t && lit(t) < seg(t).length ? `<button type="button" class="btn" data-g="st:${t}">去${NM9[t]}站看看</button>` : ''}<button type="button" class="btn sec" data-g="edit">拿橡皮擦，改一改</button><button type="button" class="btn sec" data-g="give">做一張給家人看</button>${old.length ? `<details class="aid"><summary>以前寫過的 ${old.length} 張</summary>${old.map(x => `<p><b>${x.d}</b>　${x.go.length ? x.go.map(k => NM9[k]).join('、') : '還不確定'}${x.say ? `　「${esc(x.say)}」` : ''}</p>`).join('')}</details>` : ''}<button type="button" class="lnk" data-g="home">回案件本</button>`, 1); $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); });
  if (r === 'edit') { await dirForm(); return go('dir'); } go(r); };

/* ── 給家人看的圖片：自己選要放什麼，SVG 畫好再轉成 PNG。只在這台裝置上做，不上傳 ── */
const wrapT = (t, n) => { const o = []; let l = '', w = 0; for (const c of t) { const z = /[\x00-\xff]/.test(c) ? .55 : 1; if (w + z > n && !/[，。、」）：]/.test(c)) { o.push(l); l = ''; w = 0; } l += c; w += z; } if (l) o.push(l); return o; };
const giveSVG = (nm, sel, dir) => { let y = 0, o = ''; const F = 'font-family="Noto Sans TC,PingFang TC,Microsoft JhengHei,sans-serif"', tx = (t, x, z, c = '#22303f', w = 400, n = 28, an = 'start') => { for (const l of wrapT(t, n)) { y += z * 1.45; o += `<text x="${x}" y="${y.toFixed(0)}" font-size="${z}" font-weight="${w}" fill="${c}" text-anchor="${an}">${esc(l)}</text>`; } };
  y = 70; tx('親手解開的證明', 90, 34, '#8a5806', 700); y += 10; tx(nm, 90, 76, '#22303f', 900, 12); y += 34;
  for (const b of sel) { const cs = b[0] === 'c', n = +b[1], top = y, art = cs ? caseArt(n, true) : badgeArt(b, seg(b)); o += `<svg x="84" y="${top + 8}" width="200" height="200" viewBox="0 0 200 200">${art}</svg>`; y += 4; tx(cs ? CASEB[n][0] : `${STN[b].name}　${lit(b)}／${seg(b).length} 段`, 320, 42, '#22303f', 900, 16);
    for (const x of cs ? CASECAN[n] : STN[b].lps.filter(p => lpOf(p.id).cert).map(p => CAN[p.id] + (lpOf(p.id).gold ? `（隔 ${lpOf(p.id).gd} 天還會）` : ''))) { y += 4; tx('・' + x, 320, 31, '#22303f', 400, 21); }
    y += 4; tx(cs ? `${S.cert[n]}　換一個沒看過的案子，沒有提示` : '每一項都隔了一天以上，沒有提示，兩題都對', 320, 25, '#5c6776', 400, 26); y = Math.max(y + 34, top + 238); }
  if (dir) { const v = S.dir[S.dir.length - 1], top = y; y += 26; const s0 = o; o = ''; tx('方向卡（本人填寫）', 124, 30, '#8a5806', 700); y += 6; tx('想多看看：' + (v.go.length ? v.go.map(k => ST.find(x => x[0] === k)[1]).join('、') : '還不確定，先多試幾種'), 124, 38, '#22303f', 900, 22); y += 4; if (v.fun.length) tx('最投入：' + v.fun.join('、'), 124, 31, '#22303f', 400, 26); if (v.say) tx('「' + v.say + '」', 124, 31, '#22303f', 400, 26); tx('下一步：' + v.next, 124, 31, '#22303f', 400, 26); y += 34; o = s0 + `<rect x="90" y="${top}" width="900" height="${y - top}" rx="22" fill="#fbf0d2" stroke="#c9ad72" stroke-width="3" stroke-dasharray="10 8"/>` + o; y += 30; }
  y += 10; tx(`${now()}　NOUS Fab 原型內測版，還不能查驗真偽。記錄的是做得到的事，沒有打分數。`, 90, 25, '#5c6776', 400, 35); const H = Math.round(y + 80);
  return [`<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="${H}" viewBox="0 0 1080 ${H}" ${F}><rect width="1080" height="${H}" fill="#fffdf8"/><rect x="28" y="28" width="1024" height="${H - 56}" rx="26" fill="none" stroke="#a87a1c" stroke-width="5"/><rect x="40" y="40" width="1000" height="${H - 80}" rx="18" fill="none" stroke="#a87a1c" stroke-width="1.5"/>${o}</svg>`, H]; };
const toPNG = ([s, H]) => new Promise((y, n) => { const i = new Image(); i.onload = () => { const c = document.createElement('canvas'); c.width = 1080; c.height = H; c.getContext('2d').drawImage(i, 0, 0); y(c.toDataURL('image/png')); }; i.onerror = n; i.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(s); });
const give = async () => { stage(''); const all = [...[1, 2, 3].filter(n => S.cert[n]).map(n => ['c' + n, CASEB[n][0]]), ...SK.filter(lit).map(k => [k, NM9[k]]), ...(S.dir ? [['dir', '方向卡']] : [])];
  if (!all.length) { await press('<h2>還沒有可以放的</h2><p>解開一個案子，或在工作站拿到一段證明，這裡就能做圖片。</p>', '回案件本', 1); return go('home'); }
  const [sel, nm] = await wait(done => { const p = panel(`<h2>做一張給家人看</h2><p>要不要給、放哪些，都由你決定。</p><h3>要放什麼</h3><div class="chips big">${all.map(([k, t]) => `<button type="button" data-i="${k}" class="${k === 'dir' ? '' : 'sel'}" aria-pressed="${k !== 'dir'}">${t}</button>`).join('')}</div><label for="nm"><b>圖上要寫的名字</b></label><input id="nm" class="nm1" maxlength="10" placeholder="R-27" autocomplete="off"><p class="small">不寫就用 R-27。只在這台裝置上做，不會上傳。</p><button type="button" class="btn gold" id="ok">做成圖片</button><button type="button" class="lnk" id="rt">回案件本</button>`, 1), B = $$('[data-i]', p);
    B.forEach(b => b.onclick = () => { b.classList.toggle('sel'); b.setAttribute('aria-pressed', b.classList.contains('sel')); $('#ok').disabled = !$('.chips .sel', p); }); $('#ok').onclick = () => done([B.filter(b => b.classList.contains('sel')).map(b => b.dataset.i), $('#nm').value.trim() || 'R-27']); $('#rt').onclick = () => go('home'); });
  let u = null; const sv = giveSVG(nm, sel.filter(x => x !== 'dir'), sel.includes('dir')); try { u = await toPNG(sv); } catch (e) {} log({ ev: 'give', sel, ok: !!u });
  const r = await wait(done => { const p = panel(`${u ? `<img class="gv" src="${u}" alt="給家人看的證明圖片">` : `<div class="gv">${sv[0]}</div>`}<p>${u ? '長按圖片就能存下來。電腦上按右鍵。想放進學習歷程，可以自己整理當佐證。' : '圖片沒做出來，可以直接截圖。'}</p>${u ? `<button type="button" class="btn gold" id="sh" hidden>傳給家人</button><a class="btn sec" id="dl" download="R-27.png" href="${u}">下載圖片</a>` : ''}<button type="button" class="btn sec" id="ag">重新選</button><button type="button" class="lnk" id="rt">回案件本</button>`, 1); $('#ag').onclick = () => done('give'); $('#rt').onclick = () => done('home');
    if (u) { const bin = atob(u.split(',')[1]), f = new File([Uint8Array.from(bin, c => c.charCodeAt(0))], 'R-27.png', { type: 'image/png' }); if (navigator.canShare?.({ files: [f] })) { $('#sh').hidden = false; $('#sh').onclick = () => navigator.share({ files: [f] }).catch(() => {}); } } }); go(r); };
const idPage = async () => { stage(''); const r = await wait(done => { const p = panel(`${backHTML()}<p class="small">點一枚，看它代表做得到什麼。</p>${canDir() ? `<button type="button" class="btn sec" data-g="dir">${dirName()}</button>` : ''}${hasProof() ? '<button type="button" class="btn gold" data-g="give">做一張給家人看</button>' : ''}<button type="button" class="lnk" data-g="home">回案件本</button>`, 1); wireBack(p); $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); }); go(r); };
/* 徽章剛亮的那一刻 */
const lightUp = (b, t, s) => press(`<div class="big new">${svgB(b[0] === 'c' ? caseArt(+b[1], true) : badgeArt(b, seg(b), s), t)}</div><h2 class="ctr">${t}</h2>`, '別回識別證背面', 1);
/* 寫一句話給別人看 */
const writeOne = x => wait(done => { stage(''); const p = panel(`<p class="q">${x.ask}</p><div class="note let">${x.pre}<br><span id="pv"></span></div><textarea id="tx" maxlength="40" aria-label="${x.ask}" placeholder="${x.ph}">${esc(S.say?.[x.write] || '')}</textarea><p class="small">最多 40 個字，只存在這台裝置。</p><button type="button" class="btn" id="ok">放進信封</button><button type="button" class="lnk" id="hp">寫不出來，借我一句</button>`, 1), i = $('#tx'), d = () => { $('#pv').textContent = i.value; $('#ok').disabled = i.value.trim().length < 4; };
  i.oninput = d; d(); $('#hp').onclick = () => { i.value = '因為房間一熱，它就越來越熱，最後自己關機。'; log({ ev: 'write_help' }); d(); }; $('#ok').onclick = () => { S.say = { ...S.say, [x.write]: i.value.trim() }; log({ ev: 'write', id: x.write, len: i.value.trim().length }); save(); done(); }; });
Object.assign(N, { id: { w: '識別證背面', f: idPage }, dir: { w: '方向卡', f: dirPage }, give: { w: '給家人看', f: give } });
