/* 第一次打開的開場影片。看完或跳過，最後一格「手捧晶圓」縮成首頁轉盤上的那張卡，再轉到第一張。展示廳可以重看。
   影片沒有字也沒有聲音：字幕在這裡，音樂由 sound.js 放。鏡頭順序在 build/intro.py，改了要對一下 TALK 的秒數 */
const INTRO_KEY = 'nous.fab.v6.intro', introSeen = () => { try { return !!localStorage.getItem(INTRO_KEY); } catch (e) { return true; } };
const TALK = [[0, '會飛的計程車。'], [1.25, '會扶人的機器人。'], [2.5, '月球上的車。'], [3.5, '它們有什麼一樣？'], [4.75, '裡面都有晶片。'], [6.5, '晶片裡最細的線，<br>比頭髮細上千倍。'], [8.8, '它來自一座<br>平常進不去的工廠。'], [13.3, '今天，出了怪事。'], [15, '你是新來的。'], [16.8, '跟著故事，找出真相。'], [18.5, '親手做一顆<br>自己的晶片。'], [21.6, '帶走你學會的證明。'], [23.6, '從哪裡開始，你選。']];
let landing = null;      // 影片的最後一格，等首頁畫好再降落
const introPage = async () => { app.innerHTML = ''; app.className = ''; new Image().src = ARTS.hub_explore.img;
  const end = await wait(done => { const el = document.createElement('div'); el.className = 'film intro'; el.innerHTML = '<div class="fr"><video src="film/intro.mp4" poster="img/intro.webp" muted playsinline preload="auto"></video><div class="cap" aria-live="polite"></div><button type="button" class="fbtn" id="skip">跳過</button><button type="button" class="fbtn" id="play" hidden>▶ 開始，26 秒</button></div>'; app.append(el);
    const v = $('video', el), cap = $('.cap', el), play = $('#play', el); let k = -1, over = 0;
    const fin = (ev, shot) => { if (over) return; over = 1; v.pause(); log({ ev, at: Math.round(v.currentTime) }); done({ shot, box: $('.fr', el).getBoundingClientRect() }); };
    v.ontimeupdate = () => { const n = TALK.filter(c => c[0] <= v.currentTime).length - 1; if (n !== k) cap.innerHTML = TALK[k = n][1]; };
    v.onended = () => { const c = document.createElement('canvas'); c.width = v.videoWidth; c.height = v.videoHeight; c.getContext('2d').drawImage(v, 0, 0); fin('intro_end', c); };
    v.onerror = () => fin('intro_fail'); $('#skip', el).onclick = () => fin('intro_skip');
    const run = () => { play.hidden = true; v.play().catch(() => { if (!over) play.hidden = false; }); }; play.onclick = run;
    /* 聲音開著，但還沒點過畫面：瀏覽器不給出聲，先請他按開始 */
    if (Snd.on && navigator.userActivation?.hasBeenActive === false) play.hidden = false; else run(); });
  try { localStorage.setItem(INTRO_KEY, '1'); } catch (e) {}
  if (!CALM.matches) { const el = document.createElement('div'), b = end.box; el.className = 'land'; el.append(end.shot || Object.assign(new Image(), { src: ARTS.hub_explore.img, alt: '' })); Object.assign(el.style, { left: b.left + 'px', top: b.top + 'px', width: b.width + 'px', height: b.height + 'px' }); document.body.append(el); landing = el; }
  hubAt = landing ? 1 : 0; go('hub'); };
/* 首頁畫好了：縮到卡片的位置，淡掉，再轉一格，讓人看到它會轉 */
const touchdown = () => { const el = landing; if (!el) return; landing = null; for (let e = $('#wh'); e; e = e.parentElement) e.getAnimations().forEach(a => a.finish());      // 首頁進場會滑一下，先讓它到位
  const c = $('.wc.on'), to = c.getBoundingClientRect(), px = n => n + 'px', o = { duration: 850, easing: 'cubic-bezier(.6,0,.2,1)', fill: 'forwards' }; const v = $('video', c); if (v) v.currentTime = 0;
  el.firstChild.animate([{ top: 0, height: '100%' }, { top: '-9%', height: '118%' }], o);
  el.animate([{ borderWidth: 0, borderRadius: 0, boxShadow: '0 0 0 200vmax #07080f' }, { left: px(to.left), top: px(to.top), width: px(to.width), height: px(to.height), borderWidth: '3px', borderRadius: '24px', boxShadow: '0 0 0 200vmax #07080f00' }], o).onfinish = () => { el.dataset.in = 1;
    el.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 320, delay: 120, fill: 'forwards' }).onfinish = () => { el.remove(); setTimeout(() => { const w = $('#wh'); if (w?.dataset.still === '1' && hubAt === 1) $('#wu').click(); }, 350); }; }; };
Object.assign(N, { intro: { w: '開場', f: introPage } });
