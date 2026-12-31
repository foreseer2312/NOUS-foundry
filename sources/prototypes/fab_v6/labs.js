/* 操作元件：繞射、兩堆沙、調機台。每個元件都是 (el, done) => …，條件達成時呼叫 done() */
const INK = '#22303f';
/* 示意模型：焦距偏 d 時，線寬 w 還剩多少清楚程度 */
const sharp = (w, d) => Math.exp(-d * d * Math.pow(67.3 / w, 4)), clear = c => c > .62 ? '看得清楚' : c > .32 ? '開始糊了' : '連成一片';
const stripes = (w, c) => { const g = v => { const k = Math.round(150 + v * 95); return `rgb(${k},${k - 6},${k - 22})`; }, a = g(-1.15 * c), b = g(c), u = w * .42; return `repeating-linear-gradient(90deg,${a} 0,${a} ${u * (.5 + .3 * c)}px,${b} ${u}px,${b} ${u * (1.5 + .3 * c)}px,${a} ${u * 2}px)`; };
/* 滑桿：按在軌道哪裡都拖得動（手機內建的要剛好抓到小圓點）。k 有給，就加左右微調鈕，一次一小格 */
const track = (at, k) => { const pm = (d, t, a) => k ? `<button type="button" class="pm" data-m="${k}|${d}" aria-label="${a}">${t}</button>` : ''; return `<span class="sld">${pm(-1, '−', '少一格')}<span class="tk"><input type="range" ${at}></span>${pm(1, '＋', '多一格')}</span>`; };
const THUMB_R = 15;
const slide = (i, v) => { const b = i.value; i.value = v; if (i.value !== b) i.dispatchEvent(new Event('input', { bubbles: true })); };
addEventListener('pointerdown', e => {
  const t = e.target.closest?.('.tk'), m = e.target.closest?.('.pm');
  if (t) { const i = t.firstElementChild; if (i.disabled) return; e.preventDefault(); i.focus({ preventScroll: true }); t.setPointerCapture(e.pointerId); const rtl = getComputedStyle(i).direction === 'rtl';
    const mv = ev => { const b = t.getBoundingClientRect(), f = Math.min(1, Math.max(0, (ev.clientX - b.left - THUMB_R) / (b.width - 2 * THUMB_R))); slide(i, +i.min + (rtl ? 1 - f : f) * (i.max - i.min)); };
    mv(e); t.onpointermove = mv; t.onpointerup = t.onpointercancel = () => { t.onpointermove = null; }; }
  /* 微調鈕：點一下一格，按住會連續走 */
  if (m) { clearTimeout(slide.h); const go = () => { slide.held = 1; step(m); slide.h = setTimeout(go, 90); }; slide.held = 0; slide.h = setTimeout(go, 450); const stop = () => { clearTimeout(slide.h); ['pointerup', 'pointercancel'].forEach(n => removeEventListener(n, stop)); }; ['pointerup', 'pointercancel'].forEach(n => addEventListener(n, stop)); } });
const step = m => { const i = m.closest('.sld').querySelector('input'); if (!i.disabled) slide(i, +i.value + m.dataset.m.split('|')[1] * i.step); };
addEventListener('click', e => { const m = e.target.closest?.('.pm'); if (!m) return; e.preventDefault(); if (slide.held) slide.held = 0; else step(m); });
/* 旋鈕：轉過去、點一下，或點兩旁的數字都可以 */
const TURN = 48;
const dial = (now, was) => `<span class="dial" style="--a:${now ? TURN : -TURN}deg;--f:${was ? TURN : -TURN}deg"><i></i></span>`;
const wireDial = (el, now, set) => { let x0, y0, mv = 0, v = now; const face = el.firstElementChild;
  el.onpointerdown = e => { e.preventDefault(); el.setPointerCapture(e.pointerId); x0 = e.clientX; y0 = e.clientY; mv = 0; };
  el.onpointermove = e => { if (x0 === undefined || !e.buttons) return; if (!mv && Math.hypot(e.clientX - x0, e.clientY - y0) < 8) return; mv = 1; const b = el.getBoundingClientRect(), cx = b.left + b.width / 2, cy = b.top + b.height / 2, deg = (x, y) => Math.atan2(y - cy, x - cx) * 180 / Math.PI,   // 手指繞中心轉了幾度；從正中間開始拖就看左右
      d = Math.hypot(x0 - cx, y0 - cy) < 16 ? e.clientX - x0 : (deg(e.clientX, e.clientY) - deg(x0, y0) + 540) % 360 - 180, a = Math.max(-TURN, Math.min(TURN, (now ? TURN : -TURN) + d * 1.4)); face.style.animation = 'none'; face.style.transform = `rotate(${a}deg)`; v = a > 0 ? 1 : 0; };
  el.onpointerup = () => { if (x0 === undefined) return; x0 = undefined; if (!mv) v = 1 - now; if (v !== now) set(v); else { face.style.transform = ''; } }; el.onpointercancel = () => { x0 = undefined; face.style.transform = ''; v = now; }; };
const LABS = {
  /* 繞射：線距越小，兩旁的光越斜；斜過鏡頭邊緣就收不到。86 nm ＝ 2 × 43 nm（k₁ 0.3 時的極限） */
  diffraction(el, done) {
    el.innerHTML = `<div class="lab"><svg viewBox="0 0 400 300" role="img" aria-label="光穿過光罩、進入鏡頭的示意圖"></svg><div class="rng"><span>疏</span>${track('id="lab-pitch" min="70" max="130" step="2" value="130" aria-label="線距" style="direction:rtl"')}<span>密</span></div><div class="ticks"><span>粗線晶片</span><span>細線晶片</span></div><p class="read" aria-live="polite"></p><p class="small">示意圖。實際機台會讓光斜著打，多收一點光。</p></div>`;
    const svg = el.querySelector('svg'), r = el.querySelector('input'), t = el.querySelector('.read'); let ok = false;
    const draw = () => { const p = +r.value, off = 92 * 86 / p, inn = p >= 86, near = inn && p <= 92, n = Math.round(22 * 86 / p), w = 200 / n, c = inn ? '#7a55c7' : '#b8432b';
      svg.innerHTML = `<rect x="100" y="42" width="200" height="16" fill="#cfe3e8" stroke="${INK}" stroke-width="2"/>${Array.from({ length: n }, (_, i) => `<rect x="${100 + i * w + w * .2}" y="44" width="${w * .5}" height="12" fill="${INK}"/>`).join('')}<path d="M170 6v30M200 6v30M230 6v30" stroke="#7a55c7" stroke-width="7" opacity=".5"/>
        <path d="M200 62V166" stroke="#7a55c7" stroke-width="9" opacity=".45"/><path d="M200 62L${200 - off} 166M200 62L${200 + off} 166" stroke="${c}" stroke-width="7" ${inn ? '' : 'stroke-dasharray="9 7"'}/>${inn ? `<path d="M${200 - off} 184L200 254M${200 + off} 184L200 254M200 184V254" stroke="#7a55c7" stroke-width="6" opacity=".55"/>` : `<path d="M${200 - off} 166l-14 16M${200 + off} 166l14 16" stroke="${c}" stroke-width="7" stroke-dasharray="9 7"/><path d="M200 184V254" stroke="#7a55c7" stroke-width="6" opacity=".4"/>`}
        <ellipse cx="200" cy="175" rx="96" ry="12" fill="#bfe3e6" fill-opacity=".85" stroke="${INK}" stroke-width="3"/><path d="M90 262h220v14H90z" fill="#cbbfe6" stroke="${INK}" stroke-width="2"/>${inn ? Array.from({ length: n }, (_, i) => `<rect x="${100 + i * w + w * .2}" y="256" width="${w * .5}" height="8" fill="${INK}"/>`).join('') : ''}
        <g font-size="14" font-weight="700" fill="${INK}"><text x="312" y="56">光罩</text><text x="312" y="180">鏡頭</text><text x="322" y="275">晶圓</text></g>`;
      t.textContent = !inn ? '光跑出鏡頭，圖案不見了。' : near ? '光擠在鏡頭邊緣，差一點就出去了。' : '兩旁的光都收得進來。拉到細線晶片看看。';
      if (p <= 92 && !ok) { ok = true; done(); } };
    r.oninput = draw; draw();
  },
  /* 光有多斜：193 nm 的光、NA 0.93 的鏡頭。sinθ ＝ λ ÷ p，超過 NA 就收不到；圖上的斜度是示意 */
  slant(el, done) {
    el.innerHTML = `<div class="lab"><svg viewBox="0 0 400 250" role="img" aria-label="光穿過光罩，往兩旁斜，再進鏡頭"></svg><div class="rng"><span>疏</span>${track('min="200" max="600" step="10" value="600" aria-label="線排得多密" style="direction:rtl"')}<span>密</span></div><p class="read" aria-live="polite"></p><p class="small">示意圖。照出來的線，間隔也跟著變密。</p></div>`;
    const svg = el.querySelector('svg'), r = el.querySelector('input'), t = el.querySelector('.read'); let ok = false;
    const draw = () => { const p = +r.value, sn = 193 / p, inn = sn <= .93, off = 105 * sn / .93, w = p / 15, n = Math.floor(200 / w), x0 = 200 - n * w / 2, c = inn ? '#7a55c7' : '#b8432b', bars = (y, h) => Array.from({ length: n }, (_, i) => `<rect x="${(x0 + i * w + w * .25).toFixed(1)}" y="${y}" width="${(w * .5).toFixed(1)}" height="${h}" fill="${INK}"/>`).join('');
      svg.innerHTML = `<path d="M170 2v26M200 2v26M230 2v26" stroke="#7a55c7" stroke-width="7" opacity=".5"/><rect x="96" y="32" width="208" height="16" fill="#cfe3e8" stroke="${INK}" stroke-width="2"/>${bars(34, 12)}
        <path d="M200 50V140" stroke="#7a55c7" stroke-width="9" opacity=".4"/><path d="M200 50L${200 - off} 140M200 50L${200 + off} 140" stroke="${c}" stroke-width="7" ${inn ? '' : 'stroke-dasharray="9 7"'}/>${inn ? `<path d="M${200 - off} 158L200 206M${200 + off} 158L200 206" stroke="#7a55c7" stroke-width="6" opacity=".55"/>` : ''}<path d="M200 158V206" stroke="#7a55c7" stroke-width="6" opacity=".4"/>
        <ellipse cx="200" cy="149" rx="108" ry="12" fill="#bfe3e6" fill-opacity=".85" stroke="${INK}" stroke-width="3"/><path d="M90 214h220v14H90z" fill="#cbbfe6" stroke="${INK}" stroke-width="2"/>${inn ? bars(207, 8) : ''}<g font-size="15" font-weight="700" fill="${INK}"><text x="316" y="46">光罩</text><text x="316" y="154">鏡頭</text><text x="318" y="227">晶圓</text></g>`;
      t.textContent = !inn ? '太斜了，鏡頭收不到。圖案不見了。' : p > 500 ? '線很疏，光只偏一點點。' : p > 300 ? '開始往兩旁斜了。再拉密一點。' : '很斜了，快要跑出鏡頭。';
      if (!inn && !ok) { ok = true; done(); } };
    r.oninput = draw; draw();
  },
  /* 兩堆沙：湊成一樣多再比 */
  piles(el, done) {
    const pile = (n, bad) => { const c = n > 100 ? 40 : 10, g = 200 / c, rows = n / c, s = g * .36; return `<svg viewBox="0 0 200 ${n > 100 ? 125 : 200}" role="img" aria-label="${n} 粒，髒的 ${bad} 粒">${Array.from({ length: rows }, (_, y) => `<path d="M${g / 2} ${y * g + g / 2}h${200 - g + .1}" stroke="#d8c08a" stroke-width="${s * 2}" stroke-linecap="round" stroke-dasharray="0 ${g}"/>`).join('')}${Array.from({ length: bad }, (_, k) => { const q = (137 + k * 383) % n; return `<circle cx="${(q % c + .5) * g}" cy="${(Math.floor(q / c) + .5) * g}" r="${Math.max(s * 1.5, 4)}" fill="#7a2f1d"/>`; }).join('')}</svg>`; };
    const draw = same => { el.innerHTML = `<div class="lab"><div class="pats"><div><b>左邊　${same ? '1,000' : '100'} 粒</b>${same ? pile(1000, 10) : pile(100, 1)}<span class="read">髒的 ${same ? 10 : 1} 粒</span></div><div><b>右邊　1,000 粒</b>${pile(1000, 2)}<span class="read">髒的 2 粒</span></div></div>${same ? '' : '<button type="button" class="btn sec" id="same" hidden>湊成一樣多</button>'}</div>`; const b = el.querySelector('#same'); if (b) b.onclick = () => { draw(1); done(); }; };
    draw(0); return { unlock() { el.querySelector('#same').hidden = false; } };
  },
  /* 調機台：旋鈕一次出現一個，先猜再轉；兩個都轉過、極限到目標以下才算完成 */
  tune(el, done, log) {
    const it = ITEMS.a_tune, v = { lam: 0, NA: 0 }, g = {}, tried = {}; let fin = false, last = '', turned = null;
    const kn = k => it.knobs.find(x => x.k === k), lim = () => it.k1 * kn('lam').vals[v.lam] / kn('NA').vals[v.NA];
    el.innerHTML = `<div class="lab"><div class="wafer" role="img" aria-label="照這個設定印出來的線條"></div><p class="lim">最細能印 <b></b> 奈米</p><div class="gauge"><i></i><span>要印 45</span></div></div><div id="knobs"></div>`;
    const draw = () => { const L = lim(), c = L <= it.goal ? .95 : L < 60 ? .45 : L < 80 ? .14 : .04, w = el.querySelector('.wafer'); w.style.background = stripes(45, c); el.querySelector('.lim b').textContent = Math.round(L); el.querySelector('.lim').classList.toggle('hit', L <= it.goal); el.querySelector('.gauge i').style.left = (L - 40) / 60 * 100 + '%';
      const n = it.knobs.filter(k => tried[k.k]).length, cur = it.knobs[n], seg = (k, i) => `<div class="knob"><b>${k.name}</b><div class="turn ${tried[k.k] ? '' : 'go'}" role="group" aria-label="${k.name}">${k.show.map((x, m) => `<button type="button" data-t="${i}-${m}" aria-pressed="${v[k.k] === m}">${x}</button>`).join(`<span class="dw" data-d="${i}">${dial(v[k.k], turned === k.k ? 1 - v[k.k] : v[k.k])}</span>`)}</div></div>`;
      el.querySelector('#knobs').innerHTML = it.knobs.slice(0, n).map(seg).join('') + `<p class="read" id="tm" aria-live="polite">${last}</p>` + (!cur ? '' : g[cur.k] === undefined ? `<p class="q">${cur.ask}</p><div class="tri">${DIR.map((x, i) => `<button type="button" class="opt" data-g="${i}">${x}</button>`).join('')}</div>` : seg(cur, n));
      el.querySelectorAll('[data-g]').forEach(b => b.onclick = () => { const i = +b.dataset.g; g[cur.k] = i; log({ ev: 'answer', id: 'a_tune.' + cur.k, lp: null, quad: 'Q3', use: 'predict', try: 1, ok: i === cur.ans, ans: DIR[i], mis: null }); last = `你猜${DIR[i]}。轉過去看看。`; draw(); });
      turned = null; el.querySelectorAll('[data-d]').forEach(d => { const m = +d.dataset.d; wireDial(d.firstElementChild, v[it.knobs[m].k], i => el.querySelector(`[data-t="${m}-${i}"]`).click()); });
      if (last) el.querySelector('.tri,.turn.go')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' });   // 下一步要按的東西自己捲出來，手指落在旋鈕上時頁面滑不動
      el.querySelectorAll('[data-t]').forEach(b => b.onclick = () => { const [m, i] = b.dataset.t.split('-').map(Number), k = it.knobs[m]; if (v[k.k] === i) return; Snd.play('dial'); v[k.k] = i; turned = k.k; if (!tried[k.k]) { tried[k.k] = 1; last = (g[k.k] === k.ans ? '猜對了。' : '和你猜的不一樣。') + k.why; } else last = ''; const all = it.knobs.every(k => tried[k.k]), hit = lim() <= it.goal;
        if (all && !hit) last = '再調調看，讓它印得到 45。'; draw(); if (hit && all && !fin) { fin = true; done(); } }); };
    draw();
  },
};
