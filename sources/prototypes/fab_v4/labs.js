/* 操作元件：穿無塵衣、繞射、對焦、分層數據、餘裕圖。每個元件都是 (el, done) => void，條件達成時呼叫 done() */
const INK = '#22303f';
const LABS = {
  /* 穿無塵衣：拖到人身上，或直接點；由上往下 */
  dress(el, done, log) {
    const P = [['mask', '口罩'], ['hood', '頭罩'], ['suit', '連身衣'], ['boot', '靴套'], ['glove', '乾淨手套']], shuffled = [2, 4, 0, 3, 1]; let n = 0, miss = 0;
    el.innerHTML = `<div class="dress"><div class="fig"><svg viewBox="0 0 150 300" role="img" aria-label="你，正在穿無塵衣"><g stroke="${INK}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round">
      <path d="M52 118h46l8 82H44z" fill="#6f9cc4"/><path d="M50 198h23v76H52zM77 198h23l-2 76H77z" fill="#55606f"/><path d="M52 120q-20 30-22 72l12 2 14-46zM98 120q20 30 22 72l-12 2-14-46z" fill="#6f9cc4"/><circle cx="36" cy="198" r="9" fill="#f0c9a4"/><circle cx="114" cy="198" r="9" fill="#f0c9a4"/><path d="M48 272h25v14H42zM77 272h25l6 14H77z" fill="#c0492f"/>
      <path d="M66 92h18v26H66z" fill="#e3b48c"/><ellipse cx="75" cy="66" rx="29" ry="33" fill="#f0c9a4"/><path d="M45 64q-4-40 31-40t30 40q-12-14-20-22-16 14-41 22z" fill="#4a3a30"/><circle cx="65" cy="68" r="2.4" fill="${INK}"/><circle cx="86" cy="68" r="2.4" fill="${INK}"/><path d="M69 83q6 5 13 0" fill="none"/>
      <g data-p="mask" hidden><path d="M49 74q26-8 52 0 0 24-26 27-26-3-26-27z" fill="#a9d2ea"/></g><g data-p="hood" hidden><path fill-rule="evenodd" d="M38 112Q30 22 75 20t37 92q-37 14-74 0zM52 60q-2 16 0 18 23-8 46 0 2-2 0-18-23-12-46 0z" fill="#f5f8fb"/></g>
      <g data-p="suit" hidden><path d="M46 110h58l8 100-8 66H79l-4-56-4 56H46l-8-66z" fill="#f5f8fb"/><path d="M48 112q-24 34-26 82l18 4 14-46zM102 112q24 34 26 82l-18 4-14-46z" fill="#dfe7ef"/><path d="M75 114v106" fill="none"/></g><g data-p="boot" hidden><path d="M44 242h28v46H36zM78 242h28l8 46H78z" fill="#cfd9e4"/></g><g data-p="glove" hidden><path d="M20 190l20 4-2 24q-8 6-18 0zM130 190l-20 4 2 24q8 6 18 0z" fill="#7db7e2"/></g></g></svg></div>
      <div class="parts">${shuffled.map(i => `<button type="button" class="part" id="part-${P[i][0]}" data-k="${P[i][0]}">${P[i][1]}</button>`).join('')}</div></div><p class="read" aria-live="polite">拖到身上，或直接點。先從最上面開始。</p>`;
    const fig = el.querySelector('.fig'), msg = el.querySelector('.read');
    const put = k => { const b = el.querySelector(`#part-${k}`); if (b.classList.contains('on')) return; if (P[n][0] !== k) { miss++; msg.textContent = k === 'glove' ? '手套最後才換，才不會沾髒。' : '再往上看，還有更上面的沒穿。'; return; }
      b.classList.add('on'); fig.querySelector(`[data-p=${k}]`).removeAttribute('hidden'); n++; msg.textContent = n < 5 ? `好，還有 ${5 - n} 件。` : '穿好了。'; if (n === 5) { log({ ev: 'dress_done', miss }); done(); } };
    el.querySelectorAll('.part').forEach(b => { b.onclick = () => { if (!b.dragged) put(b.dataset.k); b.dragged = false; };
      b.onpointerdown = e => { const x0 = e.clientX, y0 = e.clientY; let g = null; const over = v => { const r = fig.getBoundingClientRect(); return v.clientX > r.left && v.clientX < r.right && v.clientY > r.top && v.clientY < r.bottom; };
        const mv = v => { if (!g && Math.hypot(v.clientX - x0, v.clientY - y0) > 8) { g = document.createElement('div'); g.className = 'drag'; g.textContent = b.textContent; document.body.append(g); b.dragged = true; } if (g) { g.style.left = v.clientX + 'px'; g.style.top = v.clientY + 'px'; fig.classList.toggle('over', over(v)); } };
        const up = v => { removeEventListener('pointermove', mv); removeEventListener('pointerup', up); removeEventListener('pointercancel', up); fig.classList.remove('over'); if (g) { g.remove(); if (over(v)) put(b.dataset.k); setTimeout(() => { b.dragged = false; }, 0); } };
        addEventListener('pointermove', mv); addEventListener('pointerup', up); addEventListener('pointercancel', up); }; });
  },
  /* 繞射：線距越小，兩旁的光越斜；斜過鏡頭邊緣就收不到。86 nm ＝ 2 × 43 nm（k₁ 0.3 時的極限） */
  diffraction(el, done) {
    el.innerHTML = `<div class="lab"><svg viewBox="0 0 400 300" role="img" aria-label="光穿過光罩、進入鏡頭的示意圖"></svg><div class="rng"><span>疏</span><input type="range" id="lab-pitch" min="70" max="130" step="2" value="130" aria-label="線距" style="direction:rtl"><span>密</span></div><p class="read" aria-live="polite"></p><p class="small">示意圖。實際機台會讓光斜著打，多收一點光。</p></div>`;
    const svg = el.querySelector('svg'), r = el.querySelector('input'), t = el.querySelector('.read'); let ok = false;
    const draw = () => { const p = +r.value, off = 92 * 86 / p, inn = p >= 86, near = inn && p <= 92, n = Math.round(22 * 86 / p), w = 200 / n, c = inn ? '#7a55c7' : '#b8432b';
      svg.innerHTML = `<rect x="100" y="42" width="200" height="16" fill="#cfe3e8" stroke="${INK}" stroke-width="2"/>${Array.from({ length: n }, (_, i) => `<rect x="${100 + i * w + w * .2}" y="44" width="${w * .5}" height="12" fill="${INK}"/>`).join('')}<path d="M170 6v30M200 6v30M230 6v30" stroke="#7a55c7" stroke-width="7" opacity=".5"/>
        <path d="M200 62V166" stroke="#7a55c7" stroke-width="9" opacity=".45"/><path d="M200 62L${200 - off} 166M200 62L${200 + off} 166" stroke="${c}" stroke-width="7" ${inn ? '' : 'stroke-dasharray="9 7"'}/>${inn ? `<path d="M${200 - off} 184L200 254M${200 + off} 184L200 254M200 184V254" stroke="#7a55c7" stroke-width="6" opacity=".55"/>` : `<path d="M${200 - off} 166l-14 16M${200 + off} 166l14 16" stroke="${c}" stroke-width="7" stroke-dasharray="9 7"/><path d="M200 184V254" stroke="#7a55c7" stroke-width="6" opacity=".4"/>`}
        <ellipse cx="200" cy="175" rx="96" ry="12" fill="#bfe3e6" fill-opacity=".85" stroke="${INK}" stroke-width="3"/><path d="M90 262h220v14H90z" fill="#cbbfe6" stroke="${INK}" stroke-width="2"/>${inn ? Array.from({ length: n }, (_, i) => `<rect x="${100 + i * w + w * .2}" y="256" width="${w * .5}" height="8" fill="${INK}"/>`).join('') : ''}
        <g font-size="14" font-weight="700" fill="${INK}"><text x="312" y="56">光罩</text><text x="312" y="180">鏡頭</text><text x="322" y="275">晶圓</text></g>`;
      t.textContent = `每 ${p} nm 一條線：` + (!inn ? '兩旁的光跑出鏡頭，圖案不見了。' : near ? '光擠在鏡頭的邊緣，差一點就出去了。' : '兩旁的光都收得進來。') + (p > 92 && !ok ? ' 拉到這次的 90 nm 看看。' : '');
      if (p <= 92 && !ok) { ok = true; done(); } };
    r.oninput = draw; draw();
  },
  /* 對焦：同樣的偏移，細線先糊。模糊程度是示意，不是量測 */
  focus(el, done) {
    el.innerHTML = `<div class="lab"><div class="pats"><div><b>上一代　65 nm</b><div class="pat"></div><span class="small"></span></div><div><b>這一次　45 nm</b><div class="pat"></div><span class="small"></span></div></div><div class="rng"><span>偏上</span><input type="range" id="lab-focus" min="-100" max="100" step="2" value="0" aria-label="焦距偏移"><span>偏下</span></div><p class="read" aria-live="polite">中間是對準。往旁邊拉一點點。</p><p class="small">示意圖，模糊的程度簡化過。</p></div>`;
    const r = el.querySelector('input'), ps = el.querySelectorAll('.pat'), ss = el.querySelectorAll('.pats .small'), t = el.querySelector('.read'); let ok = false;
    const draw = () => { const d = +r.value / 100, st = [65, 45].map((w, i) => { const c = Math.exp(-d * d * Math.pow(67.3 / w, 4)), g = v => { const k = Math.round(150 + v * 95); return `rgb(${k},${k - 6},${k - 22})`; }, a = g(-1.15 * c), b = g(c), u = w * .42; ps[i].style.background = `repeating-linear-gradient(90deg,${a} 0,${a} ${u * (.5 + .3 * c)}px,${b} ${u}px,${b} ${u * (1.5 + .3 * c)}px,${a} ${u * 2}px)`; const s = c > .62 ? '看得清楚' : c > .32 ? '開始糊了' : '連成一片'; ss[i].textContent = s; return s; });
      if (d) t.textContent = st[0] === st[1] ? '兩邊差不多。再調看看。' : '同樣的偏移，細線先撐不住。'; if (st[0] !== st[1] && !ok) { ok = true; done(); } };
    r.oninput = draw; draw();
  },
  layers(el, done) { el.innerHTML = `<div class="lab"><b>壞掉的 200 顆，壞在哪一層（依線寬）</b>${LAYERS.map(([n, v], i) => `<div class="row ${i ? '' : 'hot'}"><span>${n}</span><i style="width:${v / 1.8}%"></i><span>${v} 顆</span></div>`).join('')}</div>`; done(); },
  margin(el, done) { el.innerHTML = `<div class="lab"><div class="margin"><i style="left:0;width:43%;background:#c9c0ad"></i><i style="left:43%;width:7%;background:var(--red)"></i><i style="left:50%;width:50%;background:#bfe0d8"></i><span style="left:0;top:6px">印不出來</span><span style="right:0;top:6px">印得出來</span><span style="left:43%;bottom:0;transform:translateX(-100%)">極限 43 nm</span><span style="left:50%;bottom:0">設計 45 nm</span></div><p class="read">印得出來，可是只剩 2 nm 的餘裕。焦距、光量只要偏一點，線就斷了。</p></div>`; done(); }
};
