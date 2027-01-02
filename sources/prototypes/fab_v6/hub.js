/* 大廳和三個入口：故事模式、探索模式、晶圓展示廳，再加上我的展示櫃。這裡只有清單，內容在各自的檔案 */
const door = (g, slot, name, en, line, tag) => `<button type="button" class="door" data-g="${g}"><span class="dp">${still(slot)}</span><span><i lang="en">${en}</i><b>${name}</b><em>${line}</em>${tag ? `<u>${tag}</u>` : ''}</span></button>`;
/* 上次停在哪裡：回到首頁時留一顆按鈕，選了別的就不再提。逛一逛的地方不算 */
const keepLast = n => { n = lookFrom(n); if (N[n] && !['hub', 'intro', 'film', 'free', 'hall', 'cab', 'map', 'home', 'about', 'id', 'dir', 'give', 'quiz', 'real', 'tour'].includes(n) && !/^(job|proc):/.test(n)) S.last = n === 'back' && !dueOut() ? 'home' : n; };
const lastSay = () => dueOut() && [dueAt(), 'back'].includes(S.last) ? `${alarm()[0]}，去看看` : `接著上次：${N[S.last].w.split('　')[0]}`;
$('#b-hub').onclick = () => { keepLast(S.node); go('hub'); };

const storyTag = () => !S.sc['1-1'] ? '從第一天開始' : dueOut() ? '結果出來了' : S.fin.T4 ? '三個案子都解開了' : '接著查';
/* 首頁：三個入口在同一個轉盤上，上下轉。記得上次停在哪一個 */
let hubAt = 0;
const hub = async () => { const L = [[S.sc['1-1'] ? 'home' : 'film', 'hub_story', '故事模式', 'Story Mode', '3 號機印糊了三天，明天要被拆。', storyTag()], ['free', 'hub_explore', '探索模式', 'Explorer Mode', '設計自己的晶片，開機台，查怪事。', S.chip ? '晶片做到一半' : '親手做做看'], ['hall', 'hub_hall', '晶圓展示廳', 'Fab Gallery', '認識十二種工程師，看晶片一段一段做出來。', '隨意逛逛']];
  if (!N[S.last]) S.last = '';
  const to = await wait(done => { stage(''); const p = panel(`<div class="hubg">${S.last ? `<button type="button" class="btn sec" id="last">${lastSay()}</button>` : ''}<div class="hubh"><h1><span lang="en">NOUS Fab</span>掌上晶圓廠</h1></div>
    <button type="button" class="wgo" id="wu"><span aria-hidden="true">▲</span><b></b></button>
    <div class="wbox"><div class="wheel${S.last ? ' sm' : ''}" id="wh" role="group" aria-label="三個入口，上下滑動切換">${L.map((c, i) => `<button type="button" class="wc" data-g="${c[0]}" data-i="${i}">${moving(c[1])}<span class="wt"><i lang="en">${c[3]}</i><b>${c[2]}</b><em>${c[4]}</em><u>${c[5]}</u></span></button>`).join('')}</div><p class="wdot" aria-hidden="true">${L.map(() => '<i></i>').join('')}</p></div>
    <button type="button" class="wgo" id="wd"><span aria-hidden="true">▼</span><b></b></button>
    <button type="button" class="lnk" id="mv">做到哪都會自動存。要換手機？</button></div>`, 1); $('#mv').onclick = moveOn; if (S.last) $('#last').onclick = () => done(S.last); wheel($('#wh', p), hubAt, i => { hubAt = i; $$('.wdot i', p).forEach((e, j) => e.classList.toggle('on', j === i)); [['#wu', i + 2], ['#wd', i + 1]].forEach(([q, j]) => { $(q + ' b', p).textContent = L[j % 3][2]; }); }, done); touchdown(); }); S.last = ''; go(to); };

const menu = html => wait(done => { stage(''); const p = panel(html, 1); $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); });
const free = async () => { const n = (S.chips || []).length, q = SK.filter(k => S.st?.[k]?.rep).length;
  go(await menu(`<h2>探索模式</h2><p>三個都開著，想先玩哪一個？</p><p class="small">圖上的手碰到了晶圓。真的晶圓，手不能碰正面。</p><div class="doors big1">
  ${door('chip', 'in_chip', '我的晶片', 'My Chip', n ? '做過一顆了，換你決定規格，一直改到滿意。' : '選一個十年後的用途，親手做出來。圖上的晶片還沒包外殼，第 8 道才會包上。', S.dz && S.chip ? '有兩顆做到一半' : S.dz ? `接著改：第 ${(S.dz.n || 0) + 1} 版` : S.chip ? `接著做：${CHIP.STEPS[Math.min(S.chip.i, 7)].name}` : n ? `做好 ${n} 顆，再做一顆` : '八道，約 5 分鐘')}
  ${door('bench', 'p_etch', '自由操作台', 'Free Lab', '機台和實驗全部打開，隨你調。', '沒有任務，不計分')}
  ${door('map', 'in_nine', '九件怪事', 'Nine Mysteries', '九個工作站，每一站都有人搞不懂。', q ? `解開 ${q} 件` : '每一段約 8 分鐘')}</div>`)); };

const hall = async () => { const r = await wait(done => { stage(''); const p = panel(`<h2>晶圓展示廳</h2><div class="doors big1">
  ${door('tour', 'in_tour', '製程介紹', 'Meet the Engineers', '十二種工程師穿什麼、做什麼？點一位，看他們手上的每一段製程。', '不用先玩，直接看')}
  ${door('cab', 'in_cab', '我的展示櫃', 'My Cabinet', '你做的晶片、解開的證明、走過的路。', '')}
  ${door('real', 'in_real', '真實的晶圓廠', 'Real Fab', '機台長什麼樣、怎麼搭、晶片怎麼做。', '')}</div>
  <button type="button" class="btn sec" data-g="about">影片：晶片是什麼<small>二十秒，看它怎麼印出來。</small></button><button type="button" class="btn sec" data-g="intro">重看開場影片<small>二十六秒，看完回首頁。</small></button>`, 1); $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); }); go(r); };

/* 換手機：首頁和展示櫃都按得到 */
const wireKeep = () => { $('#ko').onclick = () => NOUS_KEEP.out(P, open, toast); $('#ki').onclick = takeBack; };
const moveOn = () => { open('<h2>進度會自動存</h2><p>存在這台的瀏覽器裡，隨時可以離開。</p><p>要換手機：在舊的這台存一份，<br>再到新的那台接回進度。</p><div class="two"><button type="button" class="btn sec" id="ko">存一份</button><button type="button" class="btn sec" id="ki">接回進度</button></div>'); wireKeep(); };

/* ── 我的展示櫃 ── 全部從學習紀錄重算 */
const chalV = c => NOUS_PROOF.chal(P.led, c, P.now(), !c.after || !!S.fin[CEND[c.after]]);
const chalLine = c => { const v = chalV(c), t = { locked: '先拿到兩件事的證明', open: '去試試', wait: '明天可以再想', shown: '看過解答', done: v.n > 1 ? `想了 ${v.n} 次，解開了` : '解開了' }[v.st]; return v.st === 'open' ? `<button type="button" class="lnrow" data-g="chal:${c.id}"><b>${c.title}</b><span>${t}</span></button>` : `<div class="lnrow off"><b>${c.title}</b><span>${t}</span></div>`; };
const stRows = () => Object.keys(LPS).filter(id => lpOf(id).done && (canProof(id) || canGold(id))).slice(0, 4).map(id => `<button type="button" class="lnrow" data-g="prf:${id}"><b>${LPS[id].p.name}</b><span>${pSay(id)}</span></button>`).join('');
const canList = () => { const ls = [...CS.filter(n => okS(cheld(n))).flatMap(n => cset(n).slots.map(s => [s.can, cheld(n)])), ...Object.keys(LPS).filter(id => okS(heldS(stSet(id)))).map(id => [CAN(id), heldS(stSet(id))])];
  open(`<h2>我做得到的事</h2>${ls.length ? `<ul>${ls.map(([t, h]) => `<li><b>${t}</b><br><small>${h.day}${h.gold ? `　${goldSay(h)}` : ''}</small></li>`).join('')}</ul><p>每一句都是隔一天、換情境、沒提示，兩題都對。</p>` : '<p>拿到第一張證明，就會出現在這裡。</p>'}<p class="small">${TESTING ? '測試用，不是證明。' : ''}自主練習紀錄，未經監考。</p>`); };
/* 接回進度：紀錄在 P，故事和晶片在 S，兩份都要換成接回來的，不然下一次存檔會把它蓋掉 */
const takeBack = () => NOUS_KEEP.back(P, open, n => { try { S = JSON.parse(localStorage.getItem(KEY)) || S; } catch (e) {} S.node = 'cab'; save(); go('cab'); toast(`接回來了，多了 ${n} 筆紀錄`); });
const cab = async () => { const cs = S.chips || [], rows = caseRows() + stRows(); const r = await wait(done => { stage(''); const p = panel(`<h2>我的展示櫃</h2>
  ${rows ? `<h3>現在可以拿的</h3>${rows}` : ''}
  <h3>我做的晶片</h3>${cs.length ? mineRow() : '<button type="button" class="btn sec" data-g="chip">還沒有，去做第一顆</button>'}
  <h3>解開的案子</h3><div class="b3">${CS.map(n => `<button type="button" class="bdg" data-b="c${n}">${hexB(n)}<span>${cset(n).name}</span></button>`).join('')}</div>
  <h3>九個工作站</h3><div class="b9">${SK.map(k => `<button type="button" class="bdg" data-b="${k}">${roundB(k)}<span>${NM9[k]}</span></button>`).join('')}</div><p class="small">一段，就是一件隔天還做得到的事。變成金色，是隔了一週還會。</p>
  <h3>方向卡</h3>${canDir() ? `<button type="button" class="btn sec" data-g="dir">${dirName()}</button>` : '<p>做完一顆晶片，或解開一站，就會有一張。</p>'}
  <h3>極限挑戰</h3><p class="small">把兩件學過的事，用在沒見過的地方。不計分。</p>${FAB_PROOF.chal.map(chalLine).join('')}
  <h3>帶著走</h3>${giveOf().length ? '<button type="button" class="btn gold" data-g="give">做一張給家人看</button>' : ''}<div class="two"><button type="button" class="btn sec" id="cn">給別人看的一頁</button>${quizOf().length ? '<button type="button" class="btn sec" data-g="quiz">考考朋友</button>' : ''}<button type="button" class="btn sec" id="ko">存一份</button><button type="button" class="btn sec" id="ki">接回進度</button></div>`, 1);
  wireBack(p); $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); wireMine(p); $('#cn').onclick = canList; wireKeep(); }); go(r); };

Object.assign(N, { hub: { w: 'NOUS Fab掌上晶圓廠', f: hub }, free: { w: '探索模式', f: free }, hall: { w: '晶圓展示廳', f: hall }, cab: { w: '我的展示櫃', f: cab } });
