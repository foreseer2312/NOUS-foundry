/* 會動的東西：新圖的格子、上下輪轉的轉盤、送晶圓、機台的燈。設定「減少動態」的人，全部直接到位 */
const CALM = matchMedia('(prefers-reduced-motion:reduce)');
/* 一格的圖；影片有到就放影片，圖當封面。圖還沒到就是空的 */
const still = (s, alt = '') => ARTS[s]?.img ? `<img src="${ARTS[s].img}" alt="${alt}">` : '';
const moving = s => ARTS[s]?.clip && !CALM.matches ? `<video src="${ARTS[s].clip}" ${ARTS[s].img ? `poster="${ARTS[s].img}"` : ''} muted loop playsinline preload="metadata" aria-hidden="true"></video>` : still(s);

/* 轉盤：卡片貼在一個橫躺的圓筒上，手指上下滑就轉，放手停在最近的一張，頭尾相接 */
const wheel = (el, from, turned, pick) => {
  const C = $$('.wc', el), n = C.length, wrap = d => d - n * Math.round(d / n), idx = p => ((Math.round(p) % n) + n) % n;
  let at = CALM.matches || landing ? from : from - .8, to = from, raf = 0, last = 0, cur = -1, drag = null, rolled = 0;
  const draw = () => { const H = el.clientHeight, i = idx(at); C.forEach((c, k) => { const d = wrap(k - at), a = d * 58, r = a * Math.PI / 180, R = H * .6; c.style.transform = `translateY(${Math.sin(r) * R}px) translateZ(${(Math.cos(r) - 1) * R}px) rotateX(${-a}deg)`; c.style.zIndex = 20 - Math.round(Math.abs(d) * 10); c.style.opacity = Math.max(0, Math.min(1, (1.5 - Math.abs(d)) * 1.8)); c.style.setProperty('--d', d.toFixed(3)); });
    if (i !== cur) { if (cur >= 0) Snd.play('dial'); cur = i; C.forEach((c, k) => { c.classList.toggle('on', k === i); const v = $('video', c); if (v) k === i ? v.play().catch(() => {}) : v.pause(); }); turned(i); } };
  const tick = t => { if (!el.isConnected) return; const dt = Math.min(.05, (t - last) / 1000 || .016); last = t; if (!drag) at += (to - at) * (1 - Math.exp(-dt * 9)); const still = !drag && Math.abs(to - at) < .002; if (still) at = to; draw(); el.dataset.still = still ? '1' : ''; raf = still ? 0 : requestAnimationFrame(tick); };
  const roll = () => { if (CALM.matches && !drag) { at = to; draw(); el.dataset.still = '1'; return; } el.dataset.still = ''; if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); } };
  const turn = d => { to = Math.round(to) + d; roll(); };
  /* 手指或滑鼠可能在轉盤外面放開，所以在整個視窗聽 */
  const up = e => { removeEventListener('pointerup', up); removeEventListener('pointercancel', up); if (!drag) return; const d = drag, y = d.y - e.clientY, quick = e.timeStamp - d.t < 350 && Math.abs(y) > 24; drag = null; if (!d.far && Math.abs(y) < 9) return; rolled = Date.now(); const m = at - d.at; to = Math.round(d.at) + (quick || (Math.abs(m) > .16 && Math.abs(m) < 1) ? Math.sign(y) : Math.round(m)); roll(); };
  el.onpointerdown = e => { drag = { y: e.clientY, at, t: e.timeStamp, far: 0 }; addEventListener('pointerup', up); addEventListener('pointercancel', up); };
  el.onpointermove = e => { if (!drag || !e.buttons) return; const y = drag.y - e.clientY; if (!drag.far && Math.abs(y) < 9) return; if (!drag.far) { drag.far = 1; el.setPointerCapture(e.pointerId); } at = drag.at + y / (el.clientHeight * .55); roll(); };
  let wAt = 0; el.addEventListener('wheel', e => { e.preventDefault(); if (Math.abs(e.deltaY) < 8 || Date.now() - wAt < 320) return; wAt = Date.now(); turn(Math.sign(e.deltaY)); }, { passive: false });
  const keys = e => { if (!el.isConnected) return removeEventListener('keydown', keys); if ($('dialog[open]')) return; const d = { ArrowDown: 1, ArrowUp: -1 }[e.key]; if (d) { e.preventDefault(); turn(d); } }; addEventListener('keydown', keys);
  $('#wu').onclick = () => turn(-1); $('#wd').onclick = () => turn(1);
  /* 點旁邊的先轉過來，點正面的才進去。鍵盤走到哪一張，就轉到哪一張 */
  C.forEach((c, k) => { c.onfocus = () => { if (c.matches(':focus-visible') && !drag) { to += wrap(k - to); roll(); } };
    c.onclick = e => { if (Date.now() - rolled < 60) return; if (e.detail && idx(to) !== k) { to += wrap(k - to); return roll(); } Snd.play('card'); if (CALM.matches) return pick(c.dataset.g); at = to = to + wrap(k - to); draw(); c.classList.add('go'); setTimeout(() => pick(c.dataset.g), 420); }; });
  new ResizeObserver(() => el.isConnected && draw()).observe(el); draw(); roll();
};

/* 送晶圓：天車吊著晶圓盒，從這一站滑到下一站。約一秒，點一下就到。正在送的時候再按不算，換頁時由 go() 收掉 */
const FOUP = () => ARTS.foup.own ? `<img src="${ARTS.foup.img}" alt="">` : '<svg viewBox="0 0 90 90" aria-hidden="true"><path d="M33 8h24v9H33Z" fill="#5c6776"/><rect x="8" y="16" width="74" height="66" rx="8" fill="#e6c48acc" stroke="#22303f" stroke-width="3"/><g stroke="#5f7fb0" stroke-width="3">' + [30, 39, 48, 57, 66].map(y => `<path d="M18 ${y}h54"/>`).join('') + '</g><path d="M14 22v54" stroke="#fff" stroke-width="3" opacity=".7"/></svg>';
const ship = (name, done) => { if (CALM.matches) return done(); if ($('.ship:not(.out)')) return; const id = run, el = document.createElement('button'); el.type = 'button'; el.className = 'ship'; el.setAttribute('aria-label', `送往${name}，點一下跳過`);
  el.innerHTML = `${ARTS.ship.clip ? `<video src="${ARTS.ship.clip}" poster="${ARTS.in_real.img}" muted autoplay playsinline></video>` : ''}<span class="bays">${still('in_real')}</span><span class="rail"></span><span class="car"><span class="hoist"></span>${FOUP()}</span><span class="sgn">送往 <b>${name}</b></span>`;
  let over = 0; const end = () => { if (over) return; over = 1; el.classList.add('out'); setTimeout(() => el.remove(), 240); if (id === run) done(); }; el.onclick = end; document.body.append(el); Snd.play('blow', 0, 1150); setTimeout(end, 1250); };

/* 機台上的燈：待機黃、運轉綠、警報紅。觀景窗有影片就跟著運轉播放 */
const LAMP = { idle: '待機', run: '運轉中', bad: '停機，請調整', ok: '完成' };
const lamp = st => { const m = $('.mach'); if (!m) return; const was = m.dataset.st; m.dataset.st = st; $('.lmp', m).textContent = LAMP[st]; const v = $('video', m); if (v && st === 'run') { if (was !== 'run') v.currentTime = 0; v.play().catch(() => {}); } else v?.pause(); };
