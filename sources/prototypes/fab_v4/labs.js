/* 操作元件：對焦、繞射、分層數據、兩堆沙、調機台、餘裕圖、過夜試片、過夜矽棒。每個元件都是 (el, done) => …，條件達成時呼叫 done() */
const INK = '#22303f';
/* 示意模型：焦距偏 d 時，線寬 w 還剩多少清楚程度 */
const sharp = (w, d) => Math.exp(-d * d * Math.pow(67.3 / w, 4)), clear = c => c > .62 ? '看得清楚' : c > .32 ? '開始糊了' : '連成一片';
const stripes = (w, c) => { const g = v => { const k = Math.round(150 + v * 95); return `rgb(${k},${k - 6},${k - 22})`; }, a = g(-1.15 * c), b = g(c), u = w * .42; return `repeating-linear-gradient(90deg,${a} 0,${a} ${u * (.5 + .3 * c)}px,${b} ${u}px,${b} ${u * (1.5 + .3 * c)}px,${a} ${u * 2}px)`; };
const LABS = {
  /* 繞射：線距越小，兩旁的光越斜；斜過鏡頭邊緣就收不到。86 nm ＝ 2 × 43 nm（k₁ 0.3 時的極限） */
  diffraction(el, done) {
    el.innerHTML = `<div class="lab"><svg viewBox="0 0 400 300" role="img" aria-label="光穿過光罩、進入鏡頭的示意圖"></svg><div class="rng"><span>疏</span><input type="range" id="lab-pitch" min="70" max="130" step="2" value="130" aria-label="線距" style="direction:rtl"><span>密</span></div><div class="ticks"><span>上一代</span><span>這一次</span></div><p class="read" aria-live="polite"></p><p class="small">示意圖。實際機台會讓光斜著打，多收一點光。</p></div>`;
    const svg = el.querySelector('svg'), r = el.querySelector('input'), t = el.querySelector('.read'); let ok = false;
    const draw = () => { const p = +r.value, off = 92 * 86 / p, inn = p >= 86, near = inn && p <= 92, n = Math.round(22 * 86 / p), w = 200 / n, c = inn ? '#7a55c7' : '#b8432b';
      svg.innerHTML = `<rect x="100" y="42" width="200" height="16" fill="#cfe3e8" stroke="${INK}" stroke-width="2"/>${Array.from({ length: n }, (_, i) => `<rect x="${100 + i * w + w * .2}" y="44" width="${w * .5}" height="12" fill="${INK}"/>`).join('')}<path d="M170 6v30M200 6v30M230 6v30" stroke="#7a55c7" stroke-width="7" opacity=".5"/>
        <path d="M200 62V166" stroke="#7a55c7" stroke-width="9" opacity=".45"/><path d="M200 62L${200 - off} 166M200 62L${200 + off} 166" stroke="${c}" stroke-width="7" ${inn ? '' : 'stroke-dasharray="9 7"'}/>${inn ? `<path d="M${200 - off} 184L200 254M${200 + off} 184L200 254M200 184V254" stroke="#7a55c7" stroke-width="6" opacity=".55"/>` : `<path d="M${200 - off} 166l-14 16M${200 + off} 166l14 16" stroke="${c}" stroke-width="7" stroke-dasharray="9 7"/><path d="M200 184V254" stroke="#7a55c7" stroke-width="6" opacity=".4"/>`}
        <ellipse cx="200" cy="175" rx="96" ry="12" fill="#bfe3e6" fill-opacity=".85" stroke="${INK}" stroke-width="3"/><path d="M90 262h220v14H90z" fill="#cbbfe6" stroke="${INK}" stroke-width="2"/>${inn ? Array.from({ length: n }, (_, i) => `<rect x="${100 + i * w + w * .2}" y="256" width="${w * .5}" height="8" fill="${INK}"/>`).join('') : ''}
        <g font-size="14" font-weight="700" fill="${INK}"><text x="312" y="56">光罩</text><text x="312" y="180">鏡頭</text><text x="322" y="275">晶圓</text></g>`;
      t.textContent = !inn ? '光跑出鏡頭，圖案不見了。' : near ? '光擠在鏡頭邊緣，差一點就出去了。' : '兩旁的光都收得進來。拉到這一次看看。';
      if (p <= 92 && !ok) { ok = true; done(); } };
    r.oninput = draw; draw();
  },
  /* 對焦：同樣的偏移，細線先糊。模糊程度是示意，不是量測。兩張圖就是選項（data-i），猜完呼叫 unlock() 才能拉 */
  focus(el, done) {
    el.innerHTML = `<div class="lab"><div class="pats">${[['上一代', 0], ['這次的設計', 1]].map(([n, i]) => `<button type="button" class="opt pk" data-i="${i}"><b>${n}</b><span class="pat"></span><span class="small">看得清楚</span></button>`).join('')}</div><button type="button" class="opt" data-i="2">一起糊掉</button><div class="rng" hidden><span>偏上</span><input type="range" id="lab-focus" min="-100" max="100" step="2" value="0" aria-label="焦距偏移"><span>偏下</span></div><p class="read" aria-live="polite">點一張圖來猜。</p><p class="small">示意圖，模糊的程度簡化過。</p></div>`;
    const r = el.querySelector('input'), ps = el.querySelectorAll('.pat'), ss = el.querySelectorAll('.pk .small'), t = el.querySelector('.read'); let ok = false;
    const draw = () => { const d = +r.value / 100, st = [65, 45].map((w, i) => { const c = sharp(w, d); ps[i].style.background = stripes(w, c); return ss[i].textContent = clear(c); });
      if (d) t.textContent = st[0] === st[1] ? '兩邊差不多。再調看看。' : '同樣的偏移，右邊先撐不住。'; if (st[0] !== st[1] && !ok) { ok = true; done(); } };
    r.oninput = draw; draw();
    return { unlock() { el.querySelector('.rng').hidden = false; t.textContent = '拉拉看，你猜的對不對？'; } };
  },
  /* 兩堆沙：湊成一樣多再比 */
  piles(el, done) {
    const pile = (n, bad) => { const c = n > 100 ? 40 : 10, g = 200 / c, rows = n / c, s = g * .36; return `<svg viewBox="0 0 200 ${n > 100 ? 125 : 200}" role="img" aria-label="${n} 粒，髒的 ${bad} 粒">${Array.from({ length: rows }, (_, y) => `<path d="M${g / 2} ${y * g + g / 2}h${200 - g + .1}" stroke="#d8c08a" stroke-width="${s * 2}" stroke-linecap="round" stroke-dasharray="0 ${g}"/>`).join('')}${Array.from({ length: bad }, (_, k) => { const q = (137 + k * 383) % n; return `<circle cx="${(q % c + .5) * g}" cy="${(Math.floor(q / c) + .5) * g}" r="${Math.max(s * 1.5, 4)}" fill="#7a2f1d"/>`; }).join('')}</svg>`; };
    const draw = same => { el.innerHTML = `<div class="lab"><div class="pats"><div><b>左邊　${same ? '1,000' : '100'} 粒</b>${same ? pile(1000, 10) : pile(100, 1)}<span class="read">髒的 ${same ? 10 : 1} 粒</span></div><div><b>右邊　1,000 粒</b>${pile(1000, 2)}<span class="read">髒的 2 粒</span></div></div>${same ? '' : '<button type="button" class="btn sec" id="same" hidden>湊成一樣多</button>'}</div>`; const b = el.querySelector('#same'); if (b) b.onclick = () => { draw(1); done(); }; };
    draw(0); return { unlock() { el.querySelector('#same').hidden = false; } };
  },
  /* 調機台：旋鈕一次出現一個，先猜再轉；三個都轉過、極限到目標以下才算完成 */
  tune(el, done, log) {
    const it = ITEMS.a_tune, v = { lam: 0, lum: 0, NA: 0 }, g = {}, tried = {}; let fin = false, last = '';
    const kn = k => it.knobs.find(x => x.k === k), lim = () => it.k1 * kn('lam').vals[v.lam] / kn('NA').vals[v.NA];
    el.innerHTML = `<div class="lab"><div class="wafer" role="img" aria-label="照這個設定印出來的線條"></div><p class="lim">極限 <b></b> nm</p><div class="gauge"><i></i><span>設計 45</span></div></div><div id="knobs"></div>`;
    const draw = () => { const L = lim(), c = L <= it.goal ? .95 : L < 60 ? .45 : L < 80 ? .14 : .04, w = el.querySelector('.wafer'); w.style.background = stripes(45, c); w.style.filter = v.lum ? 'brightness(1.12)' : ''; el.querySelector('.lim b').textContent = Math.round(L); el.querySelector('.lim').classList.toggle('hit', L <= it.goal); el.querySelector('.gauge i').style.left = (L - 40) / 60 * 100 + '%';
      const n = it.knobs.filter(k => tried[k.k]).length, cur = it.knobs[n], seg = (k, i) => `<div class="knob"><b>${k.name}</b><div class="seg ${tried[k.k] ? '' : 'go'}" role="group" aria-label="${k.name}">${k.show.map((x, m) => `<button type="button" data-t="${i}-${m}" aria-pressed="${v[k.k] === m}">${x}</button>`).join('')}</div></div>`;
      el.querySelector('#knobs').innerHTML = it.knobs.slice(0, n).map(seg).join('') + `<p class="read" id="tm" aria-live="polite">${last}</p>` + (!cur ? '' : g[cur.k] === undefined ? `<p class="q">${cur.ask}</p><div class="tri">${DIR.map((x, i) => `<button type="button" class="opt" data-g="${i}">${x}</button>`).join('')}</div>` : seg(cur, n));
      el.querySelectorAll('[data-g]').forEach(b => b.onclick = () => { const i = +b.dataset.g; g[cur.k] = i; log({ ev: 'answer', id: 'a_tune.' + cur.k, lp: null, quad: 'Q3', use: 'predict', try: 1, ok: i === cur.ans, ans: DIR[i], mis: null }); last = `你猜${DIR[i]}。轉過去看看。`; draw(); });
      el.querySelectorAll('[data-t]').forEach(b => b.onclick = () => { const [m, i] = b.dataset.t.split('-').map(Number), k = it.knobs[m]; if (v[k.k] === i) return; v[k.k] = i; if (!tried[k.k]) { tried[k.k] = 1; last = (g[k.k] === k.ans ? '猜對了。' : '和你猜的不一樣。') + k.why; } else last = ''; const all = it.knobs.every(k => tried[k.k]), hit = lim() <= it.goal;
        if (all && !hit) last = '再調調看，把極限拉到 45 以下。'; draw(); if (hit && all && !fin) { fin = true; done(); } }); };
    draw();
  },
  /* 過夜試片：每格錯開 0.25，用同一個示意模型 */
  strip(el, done) { el.innerHTML = `<div class="lab">${[['這次的設計', 45], ['上一代', 65]].map(([n, w]) => `<b>${n}</b><div class="cells">${Array.from({ length: 9 }, (_, i) => { const c = sharp(w, (i - 4) * .25); return `<i class="${clear(c) === '看得清楚' ? 'on' : ''}" style="background:${stripes(w * .55, c)}"></i>`; }).join('')}</div>`).join('')}<div class="ends"><span>焦距偏上</span><span>對準</span><span>焦距偏下</span></div><p class="small">示意圖，模糊的程度簡化過。框起來的是清楚的。</p></div>`; done(); },
  rod(el, done) { el.innerHTML = `<div class="lab"><svg viewBox="0 0 400 110" role="img" aria-label="切開的矽棒，越往尾端雜質越多"><defs><linearGradient id="rg"><stop offset="0" stop-color="#e9edf2"/><stop offset=".6" stop-color="#cdd3dc"/><stop offset=".86" stop-color="#a08a78"/><stop offset="1" stop-color="#5e2f1f"/></linearGradient></defs><rect x="12" y="24" width="376" height="52" rx="26" fill="url(#rg)" stroke="${INK}" stroke-width="3"/><g font-size="16" font-weight="700" fill="${INK}"><text x="16" y="102">開頭</text><text x="184" y="102">中間</text><text x="350" y="102">尾端</text></g></svg><p class="small">示意圖。顏色越深，雜質越多。</p></div>`; done(); },
  layers(el, done) { el.innerHTML = `<div class="lab"><b>壞掉的 200 顆，壞在哪一層（依線寬）</b>${LAYERS.map(([n, v], i) => `<div class="row ${i ? '' : 'hot'}"><span>${n}</span><i style="width:${v / 1.8}%"></i><span>${v} 顆</span></div>`).join('')}</div>`; done(); },
  margin(el, done) { el.innerHTML = `<div class="lab"><div class="margin"><i style="left:0;width:43%;background:#c9c0ad"></i><i style="left:43%;width:7%;background:var(--red)"></i><i style="left:50%;width:50%;background:#bfe0d8"></i><span style="left:0;top:6px">印不出來</span><span style="right:0;top:6px">印得出來</span><span style="left:43%;bottom:0;transform:translateX(-100%)">極限 43 nm</span><span style="left:50%;bottom:0">設計 45 nm</span></div><p class="read">印得出來，可是只剩 2 nm 的餘裕。焦距、光量只要偏一點，線就斷了。</p></div>`; done(); }
};
