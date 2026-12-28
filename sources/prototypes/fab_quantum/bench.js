/* 七章的動手工具。每一個都是 bench(el, 設定) → 畫自己、收操作；
   設定.change(狀態) 在操作改變時叫，設定.result(狀態, 結果) 在跑完一次時叫。算數都在 sim.js。 */
const B = {}, pct = (x, d = 0) => `${(x * 100).toFixed(d)}%`, noop = () => {};
/* 同一個畫面、同一組設定，按了第幾次：存在 S.n，重新整理不歸零 */
const times = k => { const n = ((S.n ||= {})[k] || 0) + 1; S.n[k] = n; save(); return n; };
const stepper = (id, label, v, unit = '') => `<div class="stp"><span>${label}</span><button type="button" data-s="${id}" data-d="-1" aria-label="${label}調小">−</button><output id="v-${id}">${v}${unit}</output><button type="button" data-s="${id}" data-d="1" aria-label="${label}調大">＋</button></div>`;
/* 滑桿一列：名字、滑桿和微調鈕、現在的值 */
const knob = (id, label, min, max, step, v, text, off) => `<div class="knob"><span>${label}</span>${range(id, min, max, step, v, label, off)}<output>${text}</output></div>`;
const wireKnob = (el, id, f) => { const e = $('#' + id, el); wireRange(el); e.oninput = () => { e.closest('.knob').lastElementChild.textContent = f(+e.value); }; };
const bars = (rows, mark) => `<div class="bars">${rows.map(([n, p, t, on]) => `<div class="bar ${on ? 'hot' : ''}"><span>${n}</span><i><b style="width:${p * 100}%"></b>${mark !== undefined && on ? `<em style="left:${mark * 100}%"></em>` : ''}</i><output>${t}</output></div>`).join('')}</div>`;
/* 折線或散點圖。pts：[[x, y]…]，y 是 0 到 1 */
function plot(pts, o) { const W = 640, H = 260, L = 52, R = 14, T = 14, D = 40, X = x => L + (x - o.x0) / (o.x1 - o.x0) * (W - L - R), Y = y => H - D - y * (H - T - D);
  return `<svg class="plot" viewBox="0 0 ${W} ${H}" role="img" aria-label="${o.label}">${[0, .5, 1].map(y => `<line x1="${L}" x2="${W - R}" y1="${Y(y)}" y2="${Y(y)}" class="gl"/><text x="${L - 8}" y="${Y(y) + 5}" text-anchor="end">${pct(y)}</text>`).join('')}${o.ticks.map(t => `<text x="${X(t)}" y="${H - 14}" text-anchor="middle">${o.tx ? o.tx(t) : t}</text>`).join('')}
    ${o.hline ? `<line x1="${L}" x2="${W - R}" y1="${Y(o.hline[0])}" y2="${Y(o.hline[0])}" class="hl"/><text x="${W - R}" y="${Y(o.hline[0]) - 7}" text-anchor="end" class="hot">${o.hline[1]}</text>` : ''}${o.vline ? `<line x1="${X(o.vline[0])}" x2="${X(o.vline[0])}" y1="${T}" y2="${H - D}" class="hl"/><text x="${X(o.vline[0]) + 6}" y="${T + 14}" class="hot">${o.vline[1]}</text>` : ''}
    ${o.curve ? `<polyline class="cv" points="${o.curve.map(([x, y]) => `${X(x).toFixed(1)},${Y(y).toFixed(1)}`).join(' ')}"/>` : ''}${o.line ? `<polyline class="ln" points="${pts.map(([x, y]) => `${X(x).toFixed(1)},${Y(y).toFixed(1)}`).join(' ')}"/>` : ''}${pts.map(([x, y]) => `<circle cx="${X(x).toFixed(1)}" cy="${Y(y).toFixed(1)}" r="${o.line ? 4 : 7}"/>`).join('')}</svg>`; }
/* 溫度計：單位 mK，紅線是規格 */
const thermo = (T, max = 40, spec) => `<div class="thermo" role="img" aria-label="混合室 ${T.toFixed(2)} mK"><span>混合室</span><i><b style="width:${Math.min(100, T / max * 100)}%" class="${spec && T > spec ? 'over' : ''}"></b>${spec ? `<em style="left:${spec / max * 100}%"></em>` : ''}</i><output>${T.toFixed(2)} mK</output></div>`;
const wireSteps = (el, f) => $$('[data-s]', el).forEach(b => b.onclick = () => f(b.dataset.s, +b.dataset.d));

/* 重來一千次：1.2 秒內一次一次加上去，看比例從亂跳到穩。數的是同一串亂數的前 k 次，不是假的動畫。點一下就跳到最後；系統設定減少動態時不播 */
const roll = (el, at, done) => { const bs = $$('.bar', el).slice(0, 2), keys = $$('[data-k]', el), t0 = performance.now(); let over = false;
  const show = k => [k - at(k), at(k)].forEach((n, i) => { $('i b', bs[i]).style.cssText = `width:${n / k * 100}%;transition:none`; $('output', bs[i]).textContent = `${n} 次`; }), end = () => { if (over) return; over = true; show(1000); keys.forEach(b => b.disabled = false); el.onclick = null; done(); };
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) return end(); keys.forEach(b => b.disabled = true); show(1); setTimeout(() => { el.onclick = end; }, 0);
  const tick = t => { if (over || !el.isConnected) return; const f = (t - t0) / 1200; if (f >= 1) return end(); show(Math.max(1, Math.round(1000 * f * f))); requestAnimationFrame(tick); }; requestAnimationFrame(tick); };
/* 序章：量一次、重新準備、重來 ×1000。a1 是 1 的振幅；only 只留哪些鈕；script 寫死的單次結果 */
B.box = (el, o) => { const st = { box: o.box, ready: true, v: null, log: [], runs: [], ...(o.start ? JSON.parse(JSON.stringify(o.start)) : {}) }; let k = 0; const has = b => !o.only || o.only.includes(b);
  const draw = () => { const n = st.runs[st.runs.length - 1];
    el.innerHTML = `<div class="rig">${qubitArt(st.ready ? null : st.v)}<div><p class="state">${st.ready ? '準備好了' : `落定了：<b>${st.v}</b>`}</p>${o.amps ? `<p class="amps">0 的振幅 ${o.amps[0]}<br>1 的振幅 ${o.amps[1]}</p>` : ''}</div></div>${st.log.length ? `<div class="strip" aria-label="量到的結果">${st.log.slice(-10).map(x => `<b class="v${x}">${x}</b>`).join('')}</div>` : ''}
      ${n !== undefined ? bars([['0', 1 - n / 1000, `${1000 - n} 次`], ['1', n / 1000, `${n} 次`, 1]], o.guess === undefined ? undefined : o.guess / 1000) + (st.runs.length > 1 ? `<p class="small">1 的次數：${st.runs.slice(-5).join('、')}</p>` : '') : ''}
      <div class="keys">${has('again') ? '<button type="button" class="key hot" data-k="again">重新準備，再量一次</button>' : ''}${has('one') ? '<button type="button" class="key" data-k="one">量一次</button>' : ''}${has('prep') ? `<button type="button" class="key" data-k="prep" ${st.ready ? 'disabled' : ''}>重新準備</button>` : ''}${has('many') ? '<button type="button" class="key hot" data-k="many">重來 ×1000</button>' : ''}</div>`;
    $$('[data-k]', el).forEach(b => b.onclick = () => { let w = b.dataset.k; st.act = w; if (w === 'again') { st.ready = true; w = 'one'; }
      if (w === 'prep') { st.ready = true; st.v = null; } else if (w === 'one') { if (st.ready) { st.v = o.script && k < o.script.length ? o.script[k] : +(QSIM.shots(QSIM.p1(o.amps ? o.amps[1] : .8), `c0|${o.box}|one|${times('one' + o.box)}`, 1) > 0); k++; st.ready = false; } st.log.push(st.v); }
      else { const p = QSIM.p1(o.amps[1]), i = times('many' + o.box), key = i === 1 && o.first ? QSIM.seedFor(p, ...o.first, 'c0|' + o.box) : `c0|${o.box}|${i}`; st.runs.push(QSIM.shots(p, key)); st.ready = true; st.v = null; draw(); (o.change || noop)(st); return roll(el, k => QSIM.shots(p, key, k), () => (o.result || noop)(st, { ones: st.runs[st.runs.length - 1] })); }
      draw(); (o.change || noop)(st); (o.result || noop)(st, w === 'one' ? { v: st.v } : {}); }); };
  draw(); (o.change || noop)(st); return st; };

/* 第一章：接線。place 可以選要不要放在混合室（說給貓聽用） */
B.wires = (el, o) => { const KIND = [[.5, '粗線'], [.4, '中線'], [.35, '細線']], st = { q: o.q || .5, n: o.n ?? 24, on: false }, spec = o.spec || 20, cap = QSIM.coolPower(spec), full = spec > 20 ? 50 : 30;
  const draw = () => { const L = QSIM.L0 + (st.on ? st.n * st.q : 0), T = QSIM.mxcT(st.on ? st.n : 0, st.q);
    el.innerHTML = `${thermo(T, 40, spec)}<div class="heat" role="img" aria-label="熱負載 ${L.toFixed(1)} μW"><i style="width:${QSIM.L0 / full * 100}%">原本 9.5</i><i class="add" style="width:${(L - QSIM.L0) / full * 100}%">${st.on ? '＋' + (st.n * st.q).toFixed(1) : ''}</i><em style="left:${cap / full * 100}%"></em></div><p class="small">單位 μW。直線是 ${spec} mK 時帶得走的 ${Math.round(cap)} μW。</p>
      <div class="seg" role="group" aria-label="線型">${KIND.map(([q, n]) => `<button type="button" data-q="${q}" aria-pressed="${q === st.q}" class="${q === st.q ? 'sel' : ''}">${n}<small>一條 ${q} μW</small></button>`).join('')}</div>${o.pickN ? stepper('n', '接幾條', st.n) : `<p class="small">要接 ${st.n} 條。</p>`}<div class="keys"><button type="button" class="key hot" data-k="on">${st.on ? '拆掉' : '接上'}</button></div>`;
    $$('[data-q]', el).forEach(b => b.onclick = () => { st.q = +b.dataset.q; st.on = false; draw(); (o.change || noop)(st); }); wireSteps(el, (_, d) => { st.n = Math.max(0, Math.min(40, st.n + d * 2)); st.on = false; draw(); (o.change || noop)(st); });
    $('[data-k]', el).onclick = () => { st.on = !st.on; draw(); (o.change || noop)(st); if (st.on) (o.result || noop)(st, { T: QSIM.mxcT(st.n, st.q) }); }; };
  draw(); (o.change || noop)(st); return st; };

/* 第二章：三層衰減器 */
const nW = h => h >= 1000 ? `${+(h / 1000).toPrecision(3)} μW` : `${+h.toPrecision(3)} nW`, ph = n => n < .001 ? '不到 0.001' : `${+n.toPrecision(3)}`;
B.atten = (el, o) => { const st = { dB: [...(o.dB || [0, 0, 0])], sent: false, get up() { return this.dB[0] + this.dB[1]; } }, NAME = ['4 K 層', '冷板 0.1 K', '混合室 0.01 K'];
  const draw = () => { const w = QSIM.wiring(...st.dB); el.innerHTML = `<div class="atts"><div class="att top"><b>室溫</b><span>雜訊 1,250 個光子</span></div>${NAME.map((n, i) => `<div class="att ${st.sent && (w.heat[i] > QSIM.BUDGET[i]) ? 'over' : ''}">${stepper(i, n, st.dB[i], ' dB')}<p>${st.sent ? `往下的雜訊 ${ph(w.after[i])} 個<br>多出來的熱 ${nW(w.heat[i])}` : '&nbsp;<br>&nbsp;'}</p><small>熱最多 ${nW(QSIM.BUDGET[i])}</small></div>`).join('')}<div class="att chip ${st.sent ? (w.noise <= QSIM.NOISE ? 'good' : 'over') : ''}"><b>晶片</b><span>${st.sent ? `雜訊 ${ph(w.noise)} 個` : '還沒送'}</span><small>要在 0.01 個以下</small></div></div><div class="keys"><button type="button" class="key hot" data-k="go">送一個脈衝</button></div><p class="small">每層熱的上限、雜訊的目標，都是教學值。</p>${st.sent && w.source > 1e6 ? '<p class="fb">總共削太多，室溫的訊號源推不動。</p>' : ''}`;
    wireSteps(el, (i, d) => { st.dB[i] = Math.max(0, Math.min(60, st.dB[i] + d * 10)); st.sent = false; draw(); (o.change || noop)(st); });
    $('[data-k]', el).onclick = () => { st.sent = true; draw(); (o.change || noop)(st); (o.result || noop)(st, w); }; };
  draw(); (o.change || noop)(st); return st; };

/* 第三章：頻率鈕、功率鈕。q 是哪一顆的電阻；f、n 起始值；lockF、lockN 先鎖住 */
B.freq = (el, o) => { const st = { q: o.q, name: o.name, f: o.f ?? 5, n: o.n ?? 2, last: null, hist: [] }, fq = QSIM.freq(o.q);
  const draw = hot => { el.innerHTML = `<div class="rig">${qubitArt(null, o.name)}${thermo(QSIM.mxcHot(hot ? st.n : 0), 16)}</div>${st.last === null ? '' : bars([['0', 1 - st.last / 1000, `${1000 - st.last} 次`], ['1', st.last / 1000, `${st.last} 次`, 1]])}${o.curve && st.hist.length ? plot(st.hist, { x0: 0, x1: 10, ticks: [0, 2, 4, 6, 8, 10], label: '功率對 1 的比例', tx: t => t + ' 格' }) : ''}
      ${knob('kf', '頻率', 4.5, 5.5, .01, st.f, st.f.toFixed(2) + ' GHz', o.lockF)}${knob('kn', '功率', 0, 10, 1, st.n, st.n + ' 格', o.lockN)}<div class="keys"><button type="button" class="key hot" data-k="many">推一下，重來 ×1000</button></div><p class="small">功率一格推多快，是教學值。溫度的變化放大了，方便看。</p>`;
    wireKnob(el, 'kf', v => { st.f = v; (o.change || noop)(st); return v.toFixed(2) + ' GHz'; }); wireKnob(el, 'kn', v => { st.n = v; (o.change || noop)(st); return v + ' 格'; });
    $('[data-k]', el).onclick = () => { const k = `${o.name}|${st.f.toFixed(3)}|${st.n}`; st.last = QSIM.shots(QSIM.flip(fq, st.f, st.n), `c3|${k}|${times(k)}`); st.hist = [...st.hist.filter(h => h[0] !== st.n), [st.n, st.last / 1000]].sort((a, b) => a[0] - b[0]); draw(1); setTimeout(() => { const t = $('.thermo', el); if (t) t.outerHTML = thermo(QSIM.mxcHot(0), 16); }, 2000); (o.change || noop)(st); (o.result || noop)(st, { ones: st.last }); }; };
  draw(); (o.change || noop)(st); return st; };
const sweepPlot = (pts, peak) => plot(pts, { line: 1, x0: pts[0][0], x1: pts[pts.length - 1][0], ticks: [0, .25, .5, .75, 1].map(t => +(pts[0][0] + t * (pts[pts.length - 1][0] - pts[0][0])).toFixed(3)), tx: t => t.toFixed(2), label: '頻率對 1 的比例', ...(peak ? { vline: [peak, `${peak.toFixed(2)} GHz`] } : {}) });

/* 自動掃：從玩家預測的地方開始；沒看到峰，第二次放寬。from 是玩家預測的頻率 */
B.sweep = (el, o) => { const fq = QSIM.freq(o.q), st = { wide: false, pts: null }, top = p => p.reduce((a, b) => b[1] > a[1] ? b : a)[0];
  const draw = () => { const ok = st.pts && QSIM.found(st.pts); el.innerHTML = `${st.pts ? sweepPlot(st.pts, ok ? top(st.pts) : 0) : ''}${st.pts && !ok ? '<p class="fb">這一段沒有峰。</p>' : ''}${ok ? '' : `<div class="keys"><button type="button" class="key hot" data-k="go">${st.pts ? '放寬再掃' : `從 ${(o.from - .04).toFixed(2)} GHz 開始掃`}</button></div>`}<p class="small">每一點都用 1 格功率推一下，重來 ×1000。</p>`;
    if ($('[data-k]', el)) $('[data-k]', el).onclick = () => { if (st.pts) st.wide = true; st.pts = st.wide ? QSIM.sweep(fq, 4.5, .02, 51, 'c3w') : QSIM.sweep(fq, +(o.from - .04).toFixed(2), .01, 31, 'c3s'); draw(); (o.result || noop)(st, { found: QSIM.found(st.pts), wide: st.wide }); }; };
  draw(); return st; };

/* 第四章：計時鈕。T1 固定，或由 days 選哪一天；upto 是到第幾天為止，seed 是哪幾天已經量過 */
B.timer = (el, o) => { const st = { t: o.t ?? 0, day: o.day ?? 0, pts: [], by: {} }, t1 = d => o.days ? QSIM.t1Day(o.days[d]) : o.T1, T1 = () => t1(st.day), max = o.max || 500, key = (d, t) => `c4|${o.name}|${d}|${t}`; for (const d of o.seed || []) st.by[d] = QSIM.shots(QSIM.stay(100, t1(d)), `${key(d, 100)}|1`);   // 和 4-5 第一次量到的一樣
  const draw = () => { const n = st.pts.length, l = st.pts[n - 1]; el.innerHTML = `${o.days ? `<div class="seg" role="group" aria-label="哪一天">${o.days.map((_, i) => `<button type="button" data-d2="${i}" aria-pressed="${i === st.day}" class="${i === st.day ? 'sel' : ''}" ${i < (o.upto || 9) ? '' : 'disabled'}>第 ${i + 1} 天${i < (o.upto || 9) ? '' : '<small>還沒到</small>'}</button>`).join('')}</div>${bars(o.days.map((_, i) => [`第 ${i + 1} 天`, (st.by[i] || 0) / 1000, i in st.by ? st.by[i] + ' 次' : '', i === st.day]))}<p class="small">等 100 μs，還在 1 的次數。</p>` : ''}${plot(st.pts.map(p => [p[0], p[1] / 1000]), { x0: 0, x1: max, ticks: [0, .2, .4, .6, .8, 1].map(x => Math.round(x * max)), label: '等待時間對留在 1 的比例，單位微秒', ...(o.line37 ? { hline: [.368, '37%'] } : {}), ...(o.curve && n >= 4 ? { curve: Array.from({ length: 51 }, (_, i) => [i * max / 50, QSIM.stay(i * max / 50, T1())]) } : {}) })}
      <p class="read" aria-live="polite">${l ? `等 ${l[0]} μs：1000 次裡還有 <b>${l[1]}</b> 次是 1` : '先推到 1，等一段時間，再量。'}</p>${knob('kt', '等多久', 0, max, 10, st.t, st.t + ' μs', o.lockT)}<div class="keys"><button type="button" class="key hot" data-k="many">推到 1，等，重來 ×1000</button></div><p class="small">這顆的 T1 是教學值。</p>`;
    $$('[data-d2]', el).forEach(b => b.onclick = () => { st.day = +b.dataset.d2; st.pts = []; draw(); (o.change || noop)(st); }); wireKnob(el, 'kt', v => { st.t = v; (o.change || noop)(st); return v + ' μs'; });
    $('[data-k]', el).onclick = () => { const p = QSIM.stay(st.t, T1()), k = key(st.day, st.t), i = times(k), v = QSIM.shots(p, i === 1 && st.t === 100 && o.T1 === 100 ? QSIM.seedFor(p, 360, 376, k) : `${k}|${i}`); st.pts = [...st.pts.filter(x => x[0] !== st.t), [st.t, v]]; if (st.t === 100) st.by[st.day] = v; draw(); (o.change || noop)(st); (o.result || noop)(st, { left: v, t: st.t }); }; };
  draw(); (o.change || noop)(st); return st; };

/* 只留下撐過第一段的，再等第二段：機會照舊 */
B.mid = (el, o) => { const st = { t: 100, out: null };
  const draw = () => { el.innerHTML = `${st.out ? bars([['撐過的', 1, `${st.out[0]} 次`], ['還在 1', st.out[1] / st.out[0], pct(st.out[1] / st.out[0]), 1]]) + `<p class="read">撐過 100 μs 的 ${st.out[0]} 次裡，再等 ${st.t} μs，還有 <b>${st.out[1]}</b> 次是 1</p>` : ''}${knob('km', '再等多久', 0, 300, 10, st.t, st.t + ' μs')}<div class="keys"><button type="button" class="key hot" data-k="go">中途量一次，只留下是 1 的</button></div>`;
    wireKnob(el, 'km', v => { st.t = v; return v + ' μs'; });
    $('[data-k]', el).onclick = () => { const k = `c4m|${st.t}`, i = times(k), a = QSIM.shots(QSIM.stay(100, o.T1), `${k}|a${i}`); st.out = [a, QSIM.shots(QSIM.stay(st.t, o.T1), `${k}|b${i}`, a)]; draw(); (o.result || noop)(st, { left: st.out[1] }); }; };
  draw(); return st; };

/* 第五章：三顆資料位元，相鄰兩顆比一致。直接讀會毀掉保護的狀態 */
B.check = (el, o) => { const st = { round: 0, e: null, seen: [null, null], ruined: false, act: null, win: 0 };
  const deal = () => { const i = times('c5'), k = i <= 3 ? [1, 2, 0][i - 1] : Math.floor(QSIM.rng('c5|' + i)() * 3); st.e = [0, 1, 2].map(j => +(j === k)); st.seen = [null, null]; st.ruined = false; st.act = null; st.round++; };
  const draw = msg => { el.innerHTML = `<div class="code">${[0, 1, 2].map(i => `<div class="dq ${st.ruined ? 'dead' : ''}">${st.ruined && st.val[i] !== null ? `<b>${st.val[i]}</b>` : '<i></i>'}<small>第 ${i + 1} 顆</small></div>${i < 2 ? `<button type="button" class="cmp ${st.seen[i] === null ? '' : st.seen[i] ? 'bad' : 'same'}" data-c="${i}" ${st.ruined ? 'disabled' : ''}>${st.seen[i] === null ? '比一比' : st.seen[i] ? '不一致' : '一致'}</button>` : ''}`).join('')}</div>${msg ? `<p class="fb">${msg}</p>` : ''}
      ${o.point ? `<p class="small">哪一顆翻掉了？</p><div class="seg">${[0, 1, 2].map(i => `<button type="button" data-w="${i}" ${st.ruined || st.seen.includes(null) ? 'disabled' : ''}>第 ${i + 1} 顆</button>`).join('')}</div>` : ''}<div class="keys">${o.read ? `<button type="button" class="key" data-k="read" ${st.ruined ? 'disabled' : ''}>${o.read}</button>` : ''}${st.ruined && !o.noReset ? '<button type="button" class="key hot" data-k="new">重新來一回</button>' : ''}</div>`;
    $$('[data-c]', el).forEach(b => b.onclick = () => { const i = +b.dataset.c; st.seen[i] = QSIM.checks(st.e)[i]; st.act = 'cmp'; draw(); (o.change || noop)(st); (o.result || noop)(st, {}); });
    $$('[data-w]', el).forEach(b => b.onclick = () => { const ok = !!st.e[+b.dataset.w]; if (ok) { st.win++; deal(); draw(`找到了，翻回來。疊加還在。`); (o.result || noop)(st, { win: st.win }); } else draw('對不上。看看哪一盞燈不一致。'); });
    $$('[data-k]', el).forEach(b => b.onclick = () => { if (b.dataset.k === 'new') { deal(); return draw(); } st.ruined = true; st.act = 'read'; const v = +(QSIM.rng('c5r|' + st.round)() < .5); st.val = st.e.map((x, i) => o.one && i ? null : x ? 1 - v : v); draw('一讀，保護的狀態就毀了。'); (o.change || noop)(st); (o.result || noop)(st, { ruined: true }); }); };
  deal(); draw(); (o.change || noop)(st); return st; };
/* 第五章第二段：碼距 3、5、7，錯誤率在門檻哪一邊 */
B.dist = (el, o) => { const st = { p: o.p ?? 1.5, out: null };
  const draw = () => { el.innerHTML = `${st.out ? `<div class="bars">${[3, 5, 7].map((d, i) => `<div class="bar hot"><span>碼距 ${d}</span><i><b style="width:${Math.min(100, st.out[i] / 20 * 100)}%"></b></i><output>${+st.out[i].toPrecision(3)}%</output></div>`).join('')}</div><p class="small">長條是保護後每一輪出錯的機會。</p>` : ''}${knob('kp', '每顆的錯誤率', .2, 2, .1, st.p, st.p.toFixed(1) + '%', o.lock)}<p class="small">門檻約 1%，錯多錯少的幅度也是教學值。</p><div class="keys"><button type="button" class="key hot" data-k="go">跑 10 萬輪</button></div>`;
    wireKnob(el, 'kp', v => { st.p = v; (o.change || noop)(st); return v.toFixed(1) + '%'; });
    $('[data-k]', el).onclick = () => { st.out = [3, 5, 7].map(d => { const k = `c5|${st.p}|${d}`; return QSIM.shots(QSIM.logical(st.p, d) / 100, `${k}|${times(k)}`, 1e5) / 1000; }); draw(); (o.result || noop)(st, { out: st.out }); }; };
  draw(); (o.change || noop)(st); return st; };

/* 終章：四個盒子的振幅。貓在第 3 個。keys：可以按哪些；once：動一次就好，免得按過頭回不來；fixed：早就定好的模式 */
B.amp = (el, o) => { const K = 2, st = { a: o.a || (o.fixed ? null : QSIM.start4()), did: [], fixed: !!o.fixed, last: null, act: null };
  const draw = () => { el.innerHTML = `<div class="amp4" role="img" aria-label="四個編號的振幅">${[0, 1, 2, 3].map(i => { const v = st.a ? st.a[i] : null; return `<div class="${i === K ? 'tgt' : ''}"><i>${v === null ? '<u>?</u>' : `<b style="height:${Math.abs(v) * 50}%;${v < 0 ? 'top:50%' : 'bottom:50%'}" class="${v < 0 ? 'neg' : ''}"></b>`}</i><span>${v === null ? '早就定好' : +v.toFixed(2)}</span><small>${i + 1} 號</small></div>`; }).join('')}</div>${st.last ? bars(st.last.map((n, i) => [`${i + 1} 號`, n / 1000, `${n} 次`, i === K])) : ''}<div class="keys">${(o.keys || ['mark', 'over', 'many']).map(k => `<button type="button" class="key ${k === 'many' ? 'hot' : ''}" data-k="${k}" ${o.once && k !== 'many' && st.did.length ? 'disabled' : ''}>${{ mark: '標記貓那格', over: '翻到平均另一邊', step: '轉一步', many: '量，重來 ×1000', reset: '重新放進疊加' }[k]}</button>`).join('')}</div>`;
    $$('[data-k]', el).forEach(b => b.onclick = () => { const k = b.dataset.k; st.last = null; st.act = k; const step = a => k === 'mark' ? QSIM.mark(a, K) : k === 'over' ? QSIM.over(a) : QSIM.over(QSIM.mark(a, K));
      if (k === 'reset') { st.a = st.fixed ? null : QSIM.start4(); st.did = []; } else if (k !== 'many') { if (st.a) st.a = step(st.a); st.did.push(k); }
      else { const key = `c6|${st.fixed}|${st.did.join('')}`, r = QSIM.rng(`${key}|${times(key)}`), n = [0, 0, 0, 0]; for (let i = 0; i < 1000; i++) { let a = st.a; if (st.fixed) { a = QSIM.fixed4(Math.floor(r() * 4)); for (const d of st.did) a = d === 'mark' ? QSIM.mark(a, K) : d === 'over' ? QSIM.over(a) : QSIM.over(QSIM.mark(a, K)); } let u = r(), j = 0; while (j < 3 && (u -= a[j] ** 2) > 0) j++; n[j]++; } st.last = n; }
      draw(); (o.change || noop)(st); (o.result || noop)(st, k === 'many' ? { cat: st.last[K] } : { did: k }); }); };
  draw(); (o.change || noop)(st); return st; };

/* 動手一段：說明＋工作台，達到 goal 才出現「繼續」。goal(狀態, 結果) 回傳 true，或一句要說的話；hint 是試兩次、四次沒過時的提示 */
const bench = (name, o) => wait(done => { panel(`${o.text ? `<p class="lead">${o.text}</p>` : ''}<div id="bench"></div><div id="fb" aria-live="polite"></div>`, 'wide'); let end = false, miss = 0;
  B[name]($('#bench'), { ...o, result: (st, r) => { log({ ev: 'run', bench: name, r }); const g = o.goal ? o.goal(st, r) : true; if (end) return; if (!g) { const h = o.hint?.[Math.min(o.hint.length, ++miss >> 1) - 1]; if (h) $('#fb').innerHTML = `<p class="fb">${h}</p>`; return; } end = true; $('#fb').innerHTML = `${typeof g === 'string' ? boxHTML('貓', g) : ''}<button type="button" class="btn" id="next">繼續</button>`; $('#next').onclick = () => done(st); bring($('#next')); } }); });
