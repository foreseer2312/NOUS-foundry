/* 七章的動手工具。每一個都是 B.名字(el, 設定) → 畫自己、收操作；設定.result(狀態, 結果) 在跑完一次時叫。
   狀態和結果裡的名字，就是 yaml 的 goal、tell 用的名字。算數都在 sim.js。st.fix 是一直沒過時，幫忙把鈕停在會動的地方 */
const B = {}, pct = (x, d = 0) => `${(x * 100).toFixed(d)}%`;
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
/* 序章：兩個盒子。A 還沒定、B 是貓寫好的，比例抄得一模一樣，怎麼量都分不出來 */
B.box = (el, o) => { const tags = o.tags || [o.tag], st = { box: 'A', tag: tags[0], rep: 0, fresh: 0, turned: 0, both: 0, tagrun: 0 }, C = {}, ran = {}; for (const b of o.boxes) C[b] = { ready: true, v: null, log: [], n: null, same: 0, was: null };
  const has = k => o.keys.includes(k), seg = (k, xs, now, f) => `<div class="seg" role="group">${xs.map(x => `<button type="button" data-${k}="${x}" aria-pressed="${x === now}" class="${x === now ? 'sel' : ''}">${f(x)}</button>`).join('')}</div>`;
  const draw = () => { const c = C[st.box]; el.innerHTML = `${o.boxes.length > 1 ? seg('box', o.boxes, st.box, x => x + ' 盒') : ''}${tags.length > 1 ? seg('tag', tags, st.tag, x => '標籤 ' + x) : ''}<div class="rig">${qubitArt(c.ready ? null : c.v, o.boxes.length > 1 ? st.box : '')}<div><p class="state">${c.ready ? '還沒問' : `它說：<b>${c.v}</b>`}</p>${has('many') ? `<p>1 的標籤：${st.tag}</p>` : ''}</div></div>
      ${c.log.length ? `<div class="strip" aria-label="量到的結果">${c.log.slice(-9).map(([x, f]) => `<b class="v${x} ${f ? 'new' : 'old'}">${x}</b>`).join('')}</div>` : ''}${c.n === null ? '' : bars([['0', 1 - c.n / 1000, `${1000 - c.n} 次`], ['1', c.n / 1000, `${c.n} 次`, 1]])}${Object.keys(ran).length ? `<p class="small">1 的次數：${Object.values(ran).join('、')}</p>` : ''}
      <div class="keys">${has('one') ? '<button type="button" class="key" data-k="one">量一次</button>' : ''}${has('prep') ? `<button type="button" class="key" data-k="prep" ${c.ready ? 'disabled' : ''}>重新準備</button>` : ''}<button type="button" class="key hot" data-k="many">重來 ×1000</button></div>`;
    $$('[data-box]', el).forEach(b => b.onclick = () => { st.box = b.dataset.box; draw(); }); $$('[data-tag]', el).forEach(b => b.onclick = () => { st.tag = +b.dataset.tag; for (const c of Object.values(C)) Object.assign(c, { ready: true, v: null, log: [], n: null }); draw(); });
    $$('[data-k]', el).forEach(b => b.onclick = () => { const w = b.dataset.k, p = QSIM.p1(st.tag), k = `c0|${st.box}|${st.tag}|${w}`; st.act = w;
      if (w === 'prep') { c.ready = true; c.v = null; return draw(); }
      if (w === 'one') { const f = c.ready; if (f) { c.v = +(QSIM.shots(p, `${k}|${times(k)}`, 1) > 0); c.ready = false; if (c.log.length) { st.fresh++; if (c.v !== c.was) st.turned = 1; } c.was = c.v; } c.same = f ? 1 : c.same + 1; st.rep = Math.max(st.rep, c.same); c.log.push([c.v, f]); draw(); return o.result(st, { v: c.v }); }
      const kk = `${k}|${times(k)}`; c.n = QSIM.shots(p, kk); c.ready = true; c.v = null; ran[st.box + st.tag] = `${tags.length > 1 ? `標籤 ${st.tag}，` : ''}${o.boxes.length > 1 ? st.box + ' 盒 ' : ''}${c.n} 次`; const ks = Object.keys(ran); st.both = new Set(ks.map(x => x[0])).size; st.tagrun = new Set(ks.map(x => x.slice(1))).size; draw(); roll(el, n => QSIM.shots(p, kk, n), () => o.result(st, { ones: c.n })); }); };
  draw(); return st; };

/* 第一章：一台可以試的冷凍機。按過的溫度，方塊排在一起 */
B.cool = (el, o) => { const st = { T: null, tried: 0 }, got = new Set();
  const draw = () => { el.innerHTML = `${got.size ? squareRow([...got].sort((a, b) => b - a)) : '<p class="read">挑一個溫度，看它搬得動幾格。</p>'}<div class="keys">${o.T.map(T => `<button type="button" class="key ${got.has(T) ? '' : 'hot'}" data-t="${T}">${T} mK</button>`).join('')}</div>`; $$('[data-t]', el).forEach(b => b.onclick = () => { st.T = +b.dataset.t; got.add(st.T); st.tried = got.size; jot(`c1.c${st.T}`, `${st.T} mK，搬得動 ${QSIM.cells(st.T)} 格`); draw(); o.result(st, {}); }); };
  draw(); return st; };
/* 接線：一開始全接著。拆光才看得出原本就占了幾格 */
B.wires = (el, o) => { const spec = 20, base = QSIM.load(0, o.q), st = { n: o.n, bare: 0 }, look = () => { st.T = +QSIM.mxcT(st.n, o.q).toFixed(2); const k = QSIM.load(st.n, o.q); if (!st.n) st.bare = 1; if (!st.n || st.n === o.n) jot('c1.' + (st.n ? 'w' : 'n') + st.n, `接 ${st.n} 捆，${st.n ? '塞' : '占'}了 ${k} 格，${st.T.toFixed(1)} mK`); };
  const draw = () => { const k = QSIM.load(st.n, o.q); el.innerHTML = `<div class="rig">${squares(spec, st.bare ? base : 0, k - (st.bare ? base : 0))}<p class="state">${st.n ? `接了 ${st.n} 捆，塞了 ${k} 格，搬得動 ${QSIM.cells(spec)} 格。` : `一捆都沒接，占了 ${k} 格。`}</p></div>${st.bare && st.n ? '<p class="small">深色的，一捆都沒接就有了。</p>' : ''}${thermo(st.T, 40, spec)}<div class="keys"><button type="button" class="key hot" data-k="off" ${st.n ? '' : 'disabled'}>拆一捆</button><button type="button" class="key" data-k="on" ${st.n < o.n ? '' : 'disabled'}>接一捆</button></div>`;
    $$('[data-k]', el).forEach(x => x.onclick = () => { st.n += x.dataset.k === 'on' ? 1 : -1; look(); draw(); o.result(st, {}); }); };
  look(); draw(); return st; };

/* 第二章：六塊 10 dB 放進三層。哪一層受不了，那一層就寫信；同一種信只寫一次，之後只標紅 */
const LETTER = { chip: ['最底下', '還是吵。{n} 個。'], top: ['最底下', '樓上那塊，自己就在吵。'], mxc: ['混合室', '誰在我家生火？'], cp: ['冷板', '我這層不是廚房。'] };
const nW = h => h >= 1e6 ? `${+(h / 1e6).toPrecision(3)} mW` : h >= 1000 ? `${+(h / 1000).toPrecision(3)} μW` : `${+h.toPrecision(3)} nW`, ph = n => n < .001 ? '不到 0.001' : `${+n.toPrecision(2)}`;
B.atten = (el, o) => { const st = { c: [...(o.c || [0, 0, 0])], letters: 0, ok: 0 }, got = new Set(), NAME = ['4 K', '冷板', '混合室']; let w = null, mail = [];
  const left = () => o.blocks - st.c.reduce((a, b) => a + b), draw = () => { el.innerHTML = `<p class="read">還剩 <b>${left()}</b> 塊</p><div class="atts">${NAME.map((n, i) => `<div class="att ${w && w.heat[i] > QSIM.BUDGET[i] ? 'over' : ''}">${stepper(i, n, st.c[i], ' 塊')}<p>${w ? `多出 <b>${nW(w.heat[i])}</b>，` : ''}受得了 ${nW(QSIM.BUDGET[i])}</p></div>`).join('')}<div class="att chip ${w ? (w.noise <= QSIM.NOISE ? 'good' : 'over') : ''}"><b>最底下那顆</b><span>${w ? `雜訊 <b>${ph(w.noise)}</b> 個，` : ''}受得了 0.01 個</span></div></div>${mail.map(k => noteHTML({ by: LETTER[k][0], t: [LETTER[k][1].replace('{n}', ph(w.noise))], paw: k === 'chip' })).join('')}<div class="keys"><button type="button" class="key hot" data-k="go" ${left() ? 'disabled' : ''}>送一個脈衝</button></div>`;
    wireSteps(el, (i, d) => { i = +i; if (d > 0 && !left() || d < 0 && !st.c[i]) return; st.c[i] += d; w = null; mail = []; draw(); });
    $('[data-k]', el).onclick = () => { w = QSIM.wiring(...st.c.map(x => x * 10)); const bad = [w.noise > QSIM.NOISE && (st.c[0] >= 4 ? 'top' : 'chip'), w.heat[2] > QSIM.BUDGET[2] && 'mxc', w.heat[1] > QSIM.BUDGET[1] && 'cp'].filter(Boolean); mail = bad.filter(k => !got.has(k)); bad.forEach(k => got.add(k)); st.letters = got.size; st.ok = +w.ok; draw(); o.result(st, {}); }; };
  st.fix = c => { st.c = [...c]; w = null; mail = []; draw(); }; draw(); return st; };

/* 第三章：頻率鈕、功率鈕。sheet：寫成設定單，貼在箱子上 */
B.freq = (el, o) => { const st = { f: o.f ?? 5, n: o.n ?? 2 }, fq = QSIM.freq(o.q); let last = null;
  const draw = () => { el.innerHTML = `<div class="rig">${qubitArt(null, o.name)}<p class="state">${last === null ? '沒有動靜' : `1，<b>${last}</b> 次`}</p></div>${last === null ? '' : bars([['0', 1 - last / 1000, `${1000 - last} 次`], ['1', last / 1000, `${last} 次`, 1]])}
      ${knob('kf', '頻率', 4.5, 5.5, .01, st.f, st.f.toFixed(2) + ' GHz')}${knob('kn', '功率', 0, 10, 1, st.n, st.n + ' 格')}<div class="keys"><button type="button" class="key hot" data-k="many">${o.sheet || '推一下，重來 ×1000'}</button></div>`;
    wireKnob(el, 'kf', v => { st.f = v; return v.toFixed(2) + ' GHz'; }); wireKnob(el, 'kn', v => { st.n = v; return v + ' 格'; });
    $('[data-k]', el).onclick = () => { const k = `${o.name}|${st.f.toFixed(3)}|${st.n}`; last = QSIM.shots(QSIM.flip(fq, st.f, st.n), `c3|${k}|${times(k)}`); draw(); o.result(st, { ones: last }); }; };
  st.mine = () => `${st.f.toFixed(2)} GHz，${st.n} 格，動了 ${last} 次`; st.fix = x => { Object.assign(st, x); last = null; draw(); }; draw(); return st; };
/* 一次掃一段。每一點用 1 格功率，重來一千次 */
B.sweep = (el, o) => { const fq = QSIM.freq(o.q), st = { runs: 0 }; let pts = null;
  const draw = () => { el.innerHTML = `${pts ? plot(pts, { line: 1, x0: pts[0][0], x1: pts[pts.length - 1][0], ticks: [0, .25, .5, .75, 1].map(t => +(pts[0][0] + t * .2).toFixed(3)), tx: t => t.toFixed(2), label: '頻率對 1 的比例' }) + (QSIM.found(pts) ? '' : '<p class="fb">這一段沒有峰。</p>') : ''}<p class="read">掃哪一段？單位 GHz。</p><div class="keys">${o.segs.map(f => `<button type="button" class="key" data-f="${f}">${f.toFixed(2)} 起</button>`).join('')}</div>`; $$('[data-f]', el).forEach(b => b.onclick = () => { pts = QSIM.sweep(fq, +b.dataset.f, .01, 21, 'c3'); st.runs++; draw(); o.result(st, {}); }); };
  draw(); return st; };

/* 第四章：推到 1，等一段時間再量。1 號今天被缺陷對上；shift 是那顆沒說明的「音高」鈕，單位 MHz */
B.timer = (el, o) => { const st = { q: o.qs[0], t: o.t ?? 100, d: 0, runs: 0, other: 0, long: 0, moved: 0, pts: 0 }, D = {}, ds = new Set(), T1 = () => st.q === 1 ? QSIM.t1Day(st.d) : 100; let last = null;
  const draw = () => { const ps = D[st.q + '|' + st.d] || []; el.innerHTML = `${o.qs.length > 1 ? `<div class="seg" role="group" aria-label="哪一顆">${o.qs.map(q => `<button type="button" data-q1="${q}" aria-pressed="${q === st.q}" class="${q === st.q ? 'sel' : ''}">${q} 號</button>`).join('')}</div>` : ''}${o.shift ? '' : plot(ps.map(p => [p[0], p[1] / 1000]), { x0: 0, x1: 500, ticks: [0, 100, 200, 300, 400, 500], label: '等待時間對留在 1 的比例，單位微秒', ...(o.curve && ps.length >= 3 ? { curve: Array.from({ length: 51 }, (_, i) => [i * 10, QSIM.stay(i * 10, T1())]) } : {}) })}
      <p class="read" aria-live="polite">${last ? `${st.q} 號，等 ${last[0]} μs：1000 次裡還有 <b>${last[1]}</b> 次是 1` : '先推到 1，等一段時間，再量。'}</p>${o.shift && last ? bars([['還是 1', last[1] / 1000, `${last[1]} 次`, 1]]) : ''}${o.lockT ? '' : knob('kt', '等多久', 0, 500, o.step || 50, st.t, st.t + ' μs')}${o.shift ? knob('kd', '音高', -o.shift, o.shift, 1, st.d, `${st.d > 0 ? '＋' : ''}${st.d} 格`) : ''}<div class="keys"><button type="button" class="key hot" data-k="many">推到 1，等，重來 ×1000</button></div>`;
    $$('[data-q1]', el).forEach(b => b.onclick = () => { st.q = +b.dataset.q1; last = null; draw(); }); if (!o.lockT) wireKnob(el, 'kt', v => { st.t = v; return v + ' μs'; }); if (o.shift) wireKnob(el, 'kd', v => { st.d = v; return `${v > 0 ? '＋' : ''}${v} 格`; });
    $('[data-k]', el).onclick = () => { const k = `c4|${st.q}|${st.d}|${st.t}`, left = QSIM.shots(QSIM.stay(st.t, T1()), `${k}|${times(k)}`), kk = st.q + '|' + st.d; last = [st.t, left]; D[kk] = [...(D[kk] || []).filter(p => p[0] !== st.t), last]; st.runs++; st.pts = D[kk].length; if (st.q !== 1 && st.t === 100) st.other = 1; if (st.q !== 1 && st.t === 200) st.long = 1; if (st.d) { ds.add(st.d); st.moved = ds.size; } jot(`c4.${st.q}.${st.t}${st.d ? '.' + st.d : ''}`, `${st.q} 號${st.d ? `，音高挪 ${st.d} 格` : ''}，等 ${st.t} μs，剩 ${left} 次`); draw(); o.result(st, { left }); }; };
  draw(); return st; };

/* 第五章：換學生偷翻，貓只看兩盞燈 */
const lamps = (seen, tag = 'span') => i => `<${tag} class="cmp ${seen[i] === null ? '' : seen[i] ? 'bad' : 'same'}">${seen[i] === null ? '？' : seen[i] ? '不一致' : '一致'}</${tag}>`;
B.fool = (el, o) => { const st = { k: 0, g: 0, fooled: 0, one: 0 }; let e = [0, 0, 0], seen = [null, null], out = null;
  const draw = () => { const L = lamps(seen); el.innerHTML = `<div class="code">${[0, 1, 2].map(i => `<button type="button" class="dq ${e[i] ? 'flip' : ''}" data-w="${i}" aria-pressed="${!!e[i]}" ${out ? 'disabled' : ''}><i>${e[i] ? '翻' : ''}</i><small>第 ${i + 1} 顆</small></button>${i < 2 ? L(i) : ''}`).join('')}</div>${out ? `<p class="read">${out}</p>` : ''}<div class="keys"><button type="button" class="key hot" data-k="go">${out ? '再來一次' : '叫貓來看'}</button></div>`;
    $$('[data-w]', el).forEach(b => b.onclick = () => { e[+b.dataset.w] ^= 1; draw(); });
    $('[data-k]', el).onclick = () => { if (out) { e = [0, 0, 0]; seen = [null, null]; out = null; return draw(); } const g = QSIM.look(e); seen = QSIM.checks(e); st.k = e.reduce((a, b) => a + b); st.g = g === null ? 0 : g + 1; if (g !== null) e[g] ^= 1; const bad = e.some(Boolean); st.one += +(st.k === 1); st.fooled = Math.max(st.fooled, +bad); out = `${g === null ? '貓沒有動手。' : `貓把第 ${st.g} 顆翻回去。`}${bad ? '三顆全反了，貓不知道。' : '三顆都對了。'}`; draw(); o.result(st, {}); }; };
  draw(); return st; };
/* 換學生值班：讀，還是比 */
B.check = (el, o) => { const st = { win: 0, reads: 0, ruined: false }; let e, seen, val, round = 0;
  const deal = () => { const i = times('c5'), k = i <= 3 ? [1, 2, 0][i - 1] : Math.floor(QSIM.rng('c5|' + i)() * 3); e = [0, 1, 2].map(j => +(j === k)); seen = [null, null]; st.ruined = false; val = null; round++; };
  const draw = msg => { el.innerHTML = `<div class="code">${[0, 1, 2].map(i => `<div class="dq ${val ? 'dead' : ''}">${val ? `<b>${val[i]}</b>` : '<i></i>'}<small>第 ${i + 1} 顆</small><button type="button" class="cmp" data-r="${i}" ${val ? 'disabled' : ''}>讀</button></div>${i < 2 ? `<button type="button" class="cmp ${seen[i] === null ? '' : seen[i] ? 'bad' : 'same'}" data-c="${i}" ${val ? 'disabled' : ''}>${seen[i] === null ? '比一比' : seen[i] ? '不一致' : '一致'}</button>` : ''}`).join('')}</div>${msg ? `<p class="read">${msg}</p>` : ''}<p class="small">哪一顆翻掉了？</p><div class="seg">${[0, 1, 2].map(i => `<button type="button" data-w="${i}" ${val || seen.includes(null) ? 'disabled' : ''}>第 ${i + 1} 顆</button>`).join('')}</div>${val ? '<div class="keys"><button type="button" class="key hot" data-k="new">重新來一份</button></div>' : ''}`;
    $$('[data-c]', el).forEach(b => b.onclick = () => { const i = +b.dataset.c; seen[i] = QSIM.checks(e)[i]; draw(); });
    $$('[data-w]', el).forEach(b => b.onclick = () => { if (e[+b.dataset.w]) { st.win++; deal(); draw('翻回來了，那份還在。'); o.result(st, {}); } else { draw('翻了它，兩盞燈還是不對。'); o.result(st, { win: 0 }); } });
    $$('[data-r]', el).forEach(b => b.onclick = () => { const v = +(QSIM.rng('c5r|' + round)() < .5); st.ruined = true; st.reads++; val = e.map(x => x ? 1 - v : v); draw('三顆都落定，這份沒了。'); o.result(st, {}); }); if (val) $('[data-k]', el).onclick = () => { deal(); draw(); }; };
  deal(); draw(); return st; };
/* 碼距 3、5、7。up、down、flat：找過越加越好、越加越糟、加多少都一樣 */
B.dist = (el, o) => { const S7 = o.stops, st = { p: o.p, up: 0, down: 0, flat: 0 }; let out = null;
  const draw = () => { el.innerHTML = `${out ? `<div class="bars">${[3, 5, 7].map((d, i) => `<div class="bar hot"><span>${2 * d * d - 1} 顆守<small>碼距 ${d}</small></span><i><b style="width:${Math.min(100, out[i] / 20 * 100)}%"></b></i><output>${+out[i].toPrecision(3)}%</output></div>`).join('')}</div><p class="small">長條是守完一輪，還是出錯的機會。</p>` : ''}${knob('kp', '每顆的錯誤率', 0, S7.length - 1, 1, S7.indexOf(st.p), st.p.toFixed(1) + '%')}<div class="keys"><button type="button" class="key hot" data-k="go">跑 10 萬輪</button></div>`; wireKnob(el, 'kp', v => { st.p = S7[v]; return st.p.toFixed(1) + '%'; });
    $('[data-k]', el).onclick = () => { out = [3, 5, 7].map(d => { const k = `c5|${st.p}|${d}`; return QSIM.shots(QSIM.logical(st.p, d) / 100, `${k}|${times(k)}`, 1e5) / 1000; }); if (st.p === 1) st.flat = 1; else if (out[2] < out[0] * .9) st.up = 1; else if (out[2] > out[0] * 1.1) st.down = 1; draw(); o.result(st, {}); }; };
  draw(); return st; };

/* 終章：排一招。上面四條是真的那盒會怎麼動；兩盒只給 3 號的次數 */
B.amp = (el, o) => { const st = { seq: '', len: 0, diff: 0 }, WORD = { M: '標記', O: '翻' }; let out = null;
  const draw = () => { const a = [...st.seq].reduce((x, k) => k === 'M' ? QSIM.mark(x, 2) : QSIM.over(x), QSIM.start4()), avg = a.reduce((x, y) => x + y) / 4, was = st.seq.endsWith('O') && [...st.seq.slice(0, -1)].reduce((x, k) => k === 'M' ? QSIM.mark(x, 2) : QSIM.over(x), QSIM.start4()), z = v => +v.toFixed(2) || 0,
    flips = was ? `剛剛的虛線在 ${z(was.reduce((x, y) => x + y) / 4)}。${[...new Set(was.map(v => `${z(v)} 翻過去，變 ${z(QSIM.over(was)[was.indexOf(v)])}。`))].join('<br>')}` : st.seq ? '3 號那條，正負反過來了。' : ''; el.innerHTML = `<p class="small">還沒定的那盒，四條會這樣動。虛線是平均。</p><div class="amp4" role="img" aria-label="四個號碼的振幅：${a.map(v => +v.toFixed(2)).join('、')}">${a.map((v, i) => `<div class="${i === 2 ? 'tgt' : ''}"><i><b style="height:${Math.abs(v) * 50}%;${v < 0 ? 'top:50%' : 'bottom:50%'}" class="${v < 0 ? 'neg' : ''}"></b><em style="bottom:${50 + avg * 50}%"></em></i><span>${+v.toFixed(2)}</span><small>${i + 1} 號</small></div>`).join('')}</div>
      <p class="small flip">${flips}</p><div class="combo" aria-label="你排的招">${Array.from({ length: o.row }, (_, i) => `<b class="${st.seq[i] || ''}">${WORD[st.seq[i]] || ''}</b>`).join('')}</div>${out ? bars([['A 盒', out[0] / 1000, `${out[0]} 次`, 1], ['B 盒', out[1] / 1000, `${out[1]} 次`]]) + '<p class="small">一千次裡，中 3 號的次數。</p>' : ''}<div class="keys"><button type="button" class="key" data-k="M" ${st.len >= o.row ? 'disabled' : ''}>標記</button><button type="button" class="key" data-k="O" ${st.len >= o.row ? 'disabled' : ''}>翻</button><button type="button" class="key" data-k="x" ${st.len ? '' : 'disabled'}>清掉</button><button type="button" class="key hot" data-k="go">出招</button></div>`;
    $$('[data-k]', el).forEach(b => b.onclick = () => { const k = b.dataset.k; if (k !== 'go') { st.seq = k === 'x' ? '' : st.seq + k; st.len = st.seq.length; out = null; return draw(); } const kk = 'c6|' + st.seq, n = times(kk); out = [QSIM.shots(QSIM.combo(st.seq) ** 2, `${kk}|a${n}`), QSIM.shots(.25, `${kk}|b${n}`)]; st.diff = out[0] - out[1]; st.name = [...st.seq].map(c => WORD[c]).join('、'); draw(); if (st.diff >= 500) jot('c6.row', `${st.name}：A 中 ${out[0]} 次，B 中 ${out[1]} 次`); o.result(st, {}); }); };
  st.mine = () => st.name; draw(); return st; };
/* 很多號碼：一步是標記加翻 */
B.many = (el, o) => { const st = { k: o.k }; let n = null;
  const draw = () => { el.innerHTML = `<p class="read">${o.N} 個號碼，要找的只有一個。</p>${n === null ? '' : bars([['中了', n / 1000, `${n} 次`, 1]])}${knob('kk', '轉幾步', 0, o.max, 1, st.k, st.k + ' 步')}<div class="keys"><button type="button" class="key hot" data-k="go">重來 ×1000</button></div>`; wireKnob(el, 'kk', v => { st.k = v; return v + ' 步'; }); $('[data-k]', el).onclick = () => { const k = `c6|${o.N}|${st.k}`; n = QSIM.shots(QSIM.grover(o.N, st.k), `${k}|${times(k)}`); draw(); o.result(st, { ones: n }); }; };
  st.mine = () => `${o.N} 個號碼，轉 ${st.k} 步`; draw(); return st; };

/* 動手一段。每跑一次：tell 裡第一條對得上、還沒說過的，說一次；goal 到了才出現「繼續」；沒過的第 2、4、6 次換下一句 hint；
   skip 次還沒過，用 fix 把鈕停好，讓學生自己按。grade 只記第一次；做到了記在 save，寫上工具卡 */
let MISS = {};
const bench = (name, o) => wait(done => { stage(null); panel(`${o.text ? `<p class="lead">${o.text}</p>` : ''}<div id="bench" data-b="${name}"></div>${o.calc ? CALC : ''}${[].concat(o.small || []).map(t => `<p class="small">${t}</p>`).join('')}<div id="fb" aria-live="polite"></div>${o.out ? `<button type="button" class="btn sec" id="out">${o.out}</button>` : ''}`, 'wide'); wireCalc();
  if (o.out) $('#out').onclick = () => done(); let end = false, fixed = false, graded = false; const told = new Set(), key = `${name}|${o.name || ''}|${o.text || ''}`, goal = o.goal === 'ran' ? () => true : all(o.goal);
  const st = B[name]($('#bench'), { ...o, result: (s, r) => { V = { ...s, ...r }; log({ ev: 'run', bench: name, r });
    if (o.grade && !graded) { graded = true; record(o.grade, all(o.grade.ok)(V), V.f ?? V.k ?? null); }
    const t = (o.tell || []).findIndex((x, i) => !told.has(i) && all(x[0])(V)); let h = ''; if (t >= 0) { told.add(t); h = line(o.tell[t].slice(1)); }
    if (!end && goal(V)) { end = true; if (o.save) { (redo ? G : S.mem)[o.save] = { v: 1, cls: 'ok' }; save(); } const k = o.save || o.grade?.item; if (k && !fixed && s.mine) said1(k, '你做到的：' + s.mine()); if (o.say) h += boxHTML('貓', o.say); }
    if (end) h += '<button type="button" class="btn" id="next">繼續</button>'; else { const m = MISS[key] = (MISS[key] || 0) + 1, i = Math.min(o.hint?.length || 0, m >> 1) - 1; if (i >= 0 && o.hint[i]) h += hintHTML(o.hint[i]); if (o.fix && m >= o.skip && !fixed) { fixed = true; st.fix(o.fix); h += '<p class="fb">鈕停好了，按下去看看。</p>'; } }
    $('#fb').innerHTML = h; if (end) $('#next').onclick = () => done(st); bring($('#fb').lastElementChild); } }); });
