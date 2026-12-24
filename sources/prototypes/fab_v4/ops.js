/* 故事裡的動手操作。每個都是 t => Promise，t 是畫面上那句指示。滑鼠、手指、鍵盤都能做。 */
const act = (t, html, wire) => wait(done => { $('.scene')?.classList.add('low'); const p = panel(`<p class="op1">${t}</p><div class="hand">${html}</div><div id="tail" aria-live="polite"></div>`); let over = false;
  const end = (msg, label = '繼續') => { if (over) return; over = true; $('#tail').innerHTML = `${msg ? `<div class="fb ok">${msg}</div>` : ''}<button type="button" class="btn" id="next">${label}</button>`; $('#next').onclick = () => done(); $('#next').scrollIntoView({ block: 'nearest', behavior: 'smooth' }); };
  wire(p, end); });
const slider = (label, v = 50) => track(`id="sl" min="0" max="100" value="${v}" aria-label="${label}"`);
/* 圖上直接拖，等於拉滑桿 */
const dragOn = (el, sl) => { const mv = e => { if (e.type === 'pointermove' && e.pointerType !== 'mouse' && !e.buttons) return; const b = el.getBoundingClientRect(); sl.value = (e.clientX - b.left) / b.width * 100; sl.oninput(); }; el.onpointermove = mv; el.onpointerdown = e => { el.setPointerCapture(e.pointerId); mv(e); }; };

const compare = (t, a, b, qa, qb, msg) => act(t, `<div class="cmp" id="cm"><i style="background:${stripes(26, qa)}"></i><i id="cy" style="background:${stripes(26, qb)}"></i><b class="l">${a}</b><b class="r">${b}</b><u id="cbar"></u></div>${slider('左右拉，比較兩張')}<p class="read" id="cmh" aria-live="polite"></p>`, (p, end) => { const s = $('#sl'), seen = {};
  s.oninput = () => { const v = +s.value; $('#cy').style.clipPath = `inset(0 0 0 ${v}%)`; $('#cbar').style.left = v + '%'; if (v < 30) seen.a = 1; if (v > 70) seen.b = 1; $('#cmh').textContent = seen.a && !seen.b ? `再拉到右邊，看「${a}」` : seen.b && !seen.a ? `再拉到左邊，看「${b}」` : ''; if (seen.a && seen.b) end(msg); }; dragOn($('#cm'), s); $('#cy').style.clipPath = 'inset(0 0 0 50%)'; });

const OPS = {
  blow: t => act(t, `<div class="blow" id="bl"><svg viewBox="0 0 120 150" aria-hidden="true"><path d="M60 14c-15 0-23 11-23 25 0 9 4 15 8 18-15 5-23 16-25 34l-4 45h88l-4-45c-2-18-10-29-25-34 4-3 8-9 8-18 0-14-8-25-23-25Z" fill="#fff" stroke="#22303f" stroke-width="4" stroke-linejoin="round"/><path d="M42 36h36v13c0 5-4 8-8 8H50c-4 0-8-3-8-8Z" fill="#cfe3e8" stroke="#22303f" stroke-width="3"/></svg>${Array.from({ length: 16 }, (_, i) => `<i style="left:${32 + (i * 37) % 38}%;top:${14 + (i * 53) % 74}%;--d:${(i % 5) * .08}s"></i>`).join('')}</div><button type="button" class="btn gold" id="bb">吹風</button>`, (p, end) => { $('#bb').onclick = () => { Snd.play('blow'); $('#bb').hidden = true; $('#bl').classList.add('go'); $('#bl').classList.toggle('long', !!Snd.on); setTimeout(() => end('<b>乾淨了。</b>'), Snd.on ? 2900 : 900); }; }),

  zoom: t => act(t, '<button type="button" class="zm" id="zm"></button><p class="small" id="zt"></p>', (p, end) => { let n = -1, d0 = 0; const b = $('#zm'), pts = new Map();
    const next = () => { if (n > 1) return; n++; b.innerHTML = `<span class="zi">${ART.has('zoom') ? `<span class="zp" role="img" aria-label="${ZOOM[n][0]}" style="background-image:url(img/zoom.webp);background-position:${n * 50}% 50%"></span>` : ZOOM[n][1]}</span><b>${ZOOM[n][0]}</b>`; $('#zt').textContent = n < 2 ? '點圖就會放大。' : ''; if (n === 2) { b.disabled = true; end(); } };
    b.onclick = next; b.onwheel = e => { e.preventDefault(); if (e.deltaY < 0 && Date.now() - d0 > 500) { d0 = Date.now(); next(); } };
    const gap = () => { const [a, c] = [...pts.values()]; return Math.hypot(a.x - c.x, a.y - c.y); }; let g0 = 0; b.onpointerdown = e => { pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (pts.size === 2) g0 = gap(); }; b.onpointermove = e => { if (!pts.has(e.pointerId)) return; pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); if (pts.size === 2 && gap() > g0 * 1.35) { g0 = 1e9; next(); } }; b.onpointerup = b.onpointercancel = b.onpointerleave = e => pts.delete(e.pointerId);
    next(); }),

  print: t => act(t, '<div class="prs"><figure><div class="pr" id="p0"></div><figcaption>粗線晶片</figcaption></figure><figure><div class="pr" id="p1"></div><figcaption>細線晶片</figcaption></figure><div class="lp" id="lp" hidden><i></i><i></i></div></div><div id="ctl"><button type="button" class="btn gold" id="pb">印粗線晶片</button></div>', (p, end) => { let n = 0;
    $('#pb').onclick = () => { Snd.play('print'); const x = $('#p' + n); x.classList.add('on'); if (++n === 1) { $('#pb').textContent = '印細線晶片'; return; }
      $('.op1').textContent = '遠看都一樣。拖著放大鏡，看清楚'; $('#ctl').innerHTML = slider('移動放大鏡') + '<p class="read" id="cmh" aria-live="polite"></p>'; const s = $('#sl'), lp = $('#lp'), seen = {}; lp.hidden = false;
      s.oninput = () => { const v = +s.value; lp.style.left = v + '%'; lp.classList.toggle('b', v > 50); if (v > 12 && v < 42) seen.a = 1; if (v > 58) seen.b = 1; $('#cmh').textContent = seen.a && seen.b ? '' : seen.b ? '也看看左邊的粗線' : v > 30 ? '再往右，看細線' : ''; if (seen.a && seen.b) end(); }; dragOn($('.prs'), s); s.value = 8; s.oninput(); }; }),

  days: t => act(t, `<div class="flips">${['第一天', '第二天', '第三天'].map(d => `<button type="button" class="flip"><b>${d}</b><i></i><span>粗線：清楚</span></button>`).join('')}</div>`, (p, end) => { const f = $$('.flip', p); f.forEach(b => b.onclick = () => { b.classList.add('on'); b.disabled = true; if (f.every(x => x.disabled)) end(); }); }),

  circle: t => act(t, `<div class="tapw">${wafer(0, 3)}${['左上', '右上', '左下', '右下'].map((x, i) => `<button type="button" data-q="${i}" aria-label="${x}"></button>`).join('')}<svg class="ring" viewBox="0 0 200 200" hidden><path d="M108 58c2-22 24-32 44-24s24 38 8 52-46 8-51-10c-3-10 2-22 14-30" fill="none" stroke="#b8341f" stroke-width="5" stroke-linecap="round"/></svg></div><p class="read" id="hint" aria-live="polite"></p>`, (p, end) => { $$('[data-q]', p).forEach(b => b.onclick = () => { if (b.dataset.q !== '1') { $('#hint').textContent = '這裡比較少。哪裡最擠？'; return; } $('#hint').textContent = ''; $('.ring', p).removeAttribute('hidden'); $$('[data-q]', p).forEach(x => { x.disabled = true; }); end(); }); }),

  book: t => press('', t),

  cmpA: t => compare(t, '昨天', '燈亮一倍', .22, .22, ''),
  cmpB: t => compare(t, '清掉以前', '清掉以後', .22, .95, '<b>清楚了。</b>同一台機器，同一個位置。'),

  strip: t => act(t, `<div class="lab"><b>細線晶片</b><div class="cells">${OFF.map((_, i) => `<button type="button" data-c="${i}" aria-label="翻開第 ${i + 1} 格"></button>`).join('')}</div><b>粗線晶片</b><div class="cells">${OFF.map((_, i) => `<button type="button" data-c="${i}" aria-label="翻開第 ${i + 1} 格"></button>`).join('')}</div><div class="offs">${OFF.map(x => `<span>${x ? '偏 ' + x : '對準'}</span>`).join('')}</div></div><button type="button" class="btn sec" id="all">全部翻開</button>`, (p, end) => { const open = new Set();
    const flip = i => { if (open.has(i)) return; open.add(i); $$(`[data-c="${i}"]`, p).forEach((b, r) => { b.outerHTML = cell(r ? 65 : 45, i); }); if (open.size === 9) { $('#all').hidden = true; end('細線：<b class="il">3 格</b>清楚。粗線：<b class="il">5 格</b>清楚。'); } };
    $$('[data-c]', p).forEach(b => b.onclick = () => flip(+b.dataset.c)); $('#all').onclick = () => { $('#all').disabled = true; OFF.forEach((_, i) => setTimeout(() => flip(i), i * 90)); }; }),

  stack: t => act(t, `<div class="deck">${[1, 2, 3].map(i => `<button type="button" data-s="${i}" aria-label="把第 ${i} 片疊上去">${wafer(0, i + 2)}<span>第 ${i} 片</span></button>`).join('')}</div><div class="pile" id="pl"></div>`, (p, end) => { let n = 0; $$('[data-s]', p).forEach(b => b.onclick = () => { b.disabled = true; $('#pl').insertAdjacentHTML('beforeend', wafer(0, +b.dataset.s + 2)); if (++n === 3) end(); }); }),

  lamp: t => act(t, `<div class="tbl" id="tb"><i class="lt" id="lt"></i><i class="gr" id="gr"></i></div>${slider('移動光', 12)}<p class="small">示意圖。真的灰塵小很多，要放大才看得到。</p>`, (p, end) => { const s = $('#sl'); s.oninput = () => { const v = +s.value; $('#lt').style.left = v + '%'; if (Math.abs(v - 70) < 9) { if (!$('#gr').classList.contains('on')) Snd.music('mus_found'); $('#gr').classList.add('on'); end('<b>找到了。</b>就在右上角。'); } }; dragOn($('#tb'), s); s.oninput(); }),

  stone: t => act(t, `<div class="tbl on" id="tb"><i class="gr on" id="gr"></i><i class="sn" id="sn"></i></div>${slider('推清潔石', 20)}`, (p, end) => { const s = $('#sl'); let rub = 0; s.oninput = () => { const v = +s.value; if (v > 24 && !rub++) Snd.play('stone'); $('#sn').style.left = v + '%'; if (v > 82) { $('#gr').classList.remove('on'); end('<b>台子乾淨了。</b>重新校正以後，就能再印。'); } }; dragOn($('#tb'), s); s.oninput(); }),

  rod: t => act(t, `<div class="rod">${[1, 1, 2, 5, 24].map((v, i) => `<button type="button" data-r="${v}" ${i ? 'disabled' : ''} aria-label="量第 ${i + 1} 段"><u></u><b></b></button>`).join('')}</div><div class="ends"><span>開頭</span><span>尾端</span></div><p class="small">數字是相對的多寡，教學用。</p>`, (p, end) => { const R = $$('[data-r]', p); R.forEach((b, i) => b.onclick = () => { b.disabled = true; $('b', b).textContent = b.dataset.r; $('u', b).style.height = 6 + b.dataset.r * 3.2 + 'px'; if (R[i + 1]) R[i + 1].disabled = false; else end('大多數雜質，都擠在<b class="il">尾端</b>。'); }); })
};
