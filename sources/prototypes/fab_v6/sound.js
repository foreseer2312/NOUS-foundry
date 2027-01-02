/* 聲音：音樂、環境音、音效。關掉也能完整玩完，畫面上的資訊不會少。
   作答、實驗、結案單的畫面，音樂和環境音都淡到沒有聲音，只留短音效。 */
const Snd = (() => {
  const KEY = 'nous.fab.v6.sound', AC = window.AudioContext || window.webkitAudioContext, FAB = ['amb_fab', 1], HALF = ['amb_fab', .5], GROW = ['amb_grow', 1];
  /* 場景圖 → 環境音。沒列到的場景沒有環境音 */
  const AMB = { badge: HALF, locker: HALF, bay: FAB, film_a: FAB, film_b: FAB, mask: FAB, drawer: FAB, test: FAB, dust: FAB, m5: FAB, grow: GROW, rod: GROW, quarry: ['amb_wind', 1] };
  const tune = n => /^(intro|hub|free|hall|tour)$|^(job|proc):/.test(n) ? 'mus_hub' : n === 'film' ? 'mus_open' : /^(cab|chip|home|off|back|map|id|dir|give|quiz|about|10-5|bye:)/.test(n) ? 'mus_night' : n === '1-3' ? 'mus_alarm' : /^[56]-/.test(n) ? 'mus_sand' : /^([1-4789X]|10)-/.test(n) ? 'mus_case' : /^(st|rep|rev):/.test(n) ? 'mus_base' : null;
  const PAIR = ['mus_case', 'mus_case2']; let turn = 0;      // 查案有兩首，輪流播
  const PRE = n => n === '3-4' ? 'mus_found' : /^prf:/.test(n) ? 'mus_fan' : null;      // 要準時響的，進場就先載
  const VOL = { mus: .5, amb: 1, fx: 1 }, REST = 150;      // 一首播完，至少安靜 150 秒才再播
  let on = null, ctx, bg, fx, mus, amb, now = {}, want = {}, ended = {}, quiet = false, timer, buf = {}; try { on = JSON.parse(localStorage.getItem(KEY)); } catch (e) {}
  const get = n => buf[n] = buf[n] || fetch(`snd/${n}.mp3`).then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); }).then(b => new Promise((y, n) => ctx.decodeAudioData(b, y, n))).catch(() => null);      // 載不到就安靜，不影響玩
  const to = (g, v, s = .35, d = 0) => { g.gain.cancelScheduledValues(ctx.currentTime); g.gain.setTargetAtTime(v, ctx.currentTime + d, s); };
  const node = (v, out) => { const g = ctx.createGain(); g.gain.value = v; g.connect(out); return g; };
  const start = () => { if (ctx || !AC) return; ctx = new AC(); bg = node(quiet ? 0 : 1, ctx.destination); mus = node(VOL.mus, bg); amb = node(VOL.amb, bg); fx = node(VOL.fx, ctx.destination); ['ok', 'hint', 'card', 'stamp', 'dial', 'blow', 'print', 'stone', 'fire', 'm3', 'ring'].forEach(get); };
  const drop = k => { const o = now[k]; if (!o) return; now[k] = null; to(o.g, 0, k === 'mus' ? .5 : .3); if (o.s) o.s.onended = null; try { o.s.stop(ctx.currentTime + 3); } catch (e) {} if (k === 'mus') delete buf[o.n]; };
  const lay = async (k, n, v, out, key = n) => { const o = now[k] = { n, v, k: key, g: node(0, out) }, b = await get(n); if (!b || now[k] !== o) { if (now[k] === o) now[k] = null; return; }
    o.t = ctx.currentTime; const s = o.s = ctx.createBufferSource(); s.buffer = b; if (k === 'amb') { s.loop = true; s.loopStart = .25; s.loopEnd = .25 + Math.round(b.duration - .5); } else s.onended = () => { ended[o.k] = Date.now(); if (now[k] === o) now[k] = null; }; s.connect(o.g); s.start(0, k === 'amb' ? .25 : 0); to(o.g, v, k === 'amb' ? .6 : .2); };
  const same = (k, n, v) => now[k]?.n === n && now[k]?.v === v;
  /* 換幕時圖和節點會連續改幾次，等定下來再換聲音 */
  const settle = () => { clearTimeout(timer); timer = setTimeout(() => { if (!on || !ctx) return;
    const a = want.amb; if (!a) drop('amb'); else if (!same('amb', ...a)) { drop('amb'); lay('amb', a[0], a[1], amb); }
    const m = want.mus; if (!m) drop('mus'); else if (now.mus?.k !== m) { drop('mus'); if (!(Date.now() - ended[m] < REST * 1000)) lay('mus', m === PAIR[0] ? PAIR[turn++ % 2] : m, want.soft ? .8 : 1, mus, m); }
    else { const o = now.mus, v = want.soft ? .8 : 1; if (o.s && o.v !== v) to(o.g, o.v = v, 1); } }, 60); };      // 影片接到首頁是同一首，只慢慢變大聲
  const icon = () => { document.querySelectorAll('.b-snd').forEach(b => { b.setAttribute('aria-pressed', !!on); b.setAttribute('aria-label', on ? '聲音：開，點一下關掉' : '聲音：關，點一下打開'); b.innerHTML = `<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M4 9.5v5h3.5L12 19V5L7.5 9.5z" fill="currentColor"/><path d="${on ? 'M15 9a4 4 0 0 1 0 6M17.5 6.5a7.5 7.5 0 0 1 0 11' : 'M15.5 9.5l5 5M20.5 9.5l-5 5'}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>`; }); };
  const set = v => { on = v ? 1 : 0; try { localStorage.setItem(KEY, on); } catch (e) {} icon(); if (on) { start(); ctx?.resume(); settle(); } else if (ctx) { drop('amb'); drop('mus'); ctx.suspend(); } };
  /* 瀏覽器規定：點過畫面才能出聲。每次點都確認一下，切回分頁也接得回來 */
  ['click', 'keydown'].forEach(e => addEventListener(e, () => { if (!on) return; const first = !ctx; start(); if (ctx && ctx.state !== 'running') ctx.resume(); if (first) settle(); }, true));
  document.addEventListener('visibilitychange', () => { if (ctx && on) document.hidden ? ctx.suspend() : ctx.resume(); });
  const last = {}, call = {};      // 正在響的音效；同一個連放，先停掉前一聲
  const stop = n => { call[n] = 0; const o = last[n]; if (!o) return; delete last[n]; to(o.g, 0, .05); try { o.s.stop(ctx.currentTime + .3); } catch (e) {} };
  /* ms 是只響多久。機台運轉的聲音給 Infinity：一直響到 stop()，換頁也會停 */
  const play = async (n, back, ms) => { if (!on || !ctx) return; const t = Date.now(), k = call[n] = {}, b = await get(n); if (!b || !on || call[n] !== k || Date.now() - t > 700) return;      // 來得太晚就不放
    const s = ctx.createBufferSource(), g = node(1, back ? bg : fx); s.buffer = b; s.loop = ms === Infinity; s.connect(g); try { last[n]?.s.stop(); } catch (e) {} last[n] = { s, g, ms }; s.onended = () => { if (last[n]?.s === s) delete last[n]; }; s.start(); if (ms < 1e6) { to(g, 0, .05, ms / 1000); s.stop(ctx.currentTime + ms / 1000 + .3); }
    if (back) { to(mus, VOL.mus * .15, .2); to(amb, 0, .2); setTimeout(() => { to(mus, VOL.mus, .8); to(amb, VOL.amb, .8); }, b.duration * 1000 - 900); } };
  const api = { get on() { return on; }, get state() { return { on, ctx: ctx?.state, quiet, mus: now.mus?.n || null, vol: (now.mus?.v || 0) * VOL.mus, at: now.mus?.s ? ctx.currentTime - now.mus.t : 0, amb: now.amb?.n || null, fx: Object.keys(last) }; }, play, stop,
    hush: q => { if (q === quiet) return; quiet = q; if (ctx) to(bg, q ? 0 : 1, .3, q ? 0 : .6); },
    node: n => { Object.keys(last).forEach(k => last[k].ms && stop(k)); want = { mus: tune(n), amb: null, soft: n === 'intro' };      // 開場影片的音樂小聲一點，而且每次都從頭放
      if (want.soft) { delete ended[want.mus]; if (ctx) drop('mus'); }
      if (ctx && on && PRE(n)) get(PRE(n)); api.hush(false); settle(); },
    place: p => { const k = (p || '').split('|').find(x => x in AMB || /^(night|park|report|phone)$/.test(x)); if (!p) return; want.amb = AMB[k] || null; settle(); },
    music: n => { want.mus = n; delete ended[n]; quiet = false; if (ctx) to(bg, 1, .1); settle(); },
    ask: () => new Promise(done => { const el = document.createElement('div'); el.className = 'film ask'; el.innerHTML = '<div class="fr"><div class="gate in"><span></span><div><h2>要打開聲音嗎？</h2><p>有音樂、機台聲和音效。<br>不開也能玩，畫面上什麼都不會少。</p><div class="two"><button type="button" data-v="1">打開聲音</button><button type="button" data-v="0">先不要</button></div><p>之後隨時可以按喇叭切換。</p></div><span></span></div></div>';
      document.body.append(el); el.querySelectorAll('button').forEach(b => b.onclick = () => { set(+b.dataset.v); el.remove(); done(); }); }) };
  document.querySelectorAll('.b-snd').forEach(b => { b.onclick = () => set(!on); }); icon();
  return api;
})();
