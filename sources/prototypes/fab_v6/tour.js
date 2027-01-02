/* 晶片背後的工程師：先看十二種工程師的定妝照，點進去看這一位穿什麼、做什麼，再看負責的每一段製程。
   內容全部在 tour.data.js。換一份同樣格式的資料，就是另一套導覽，這個檔不用改。 */
/* 一格影片或圖。art.yaml 有的格子照那邊；film_ 開頭是影片檔；其他是 img 底下的圖。還沒生好的先跳過 */
const shotOf = n => n in ARTS ? { film: ARTS[n].clip, img: ARTS[n].img } : /^film_/.test(n) ? { film: `film/${n}.mp4`, img: '' } : { film: '', img: `img/${n}.webp` };
const shotsOf = p => p.media.filter(([n]) => { const s = shotOf(n); return s.film || s.img; });
/* 減少動態的人：有圖就看圖；只有影片的不自己動，想看再按播放 */
const shotBig = ([n, cap]) => { const { film, img } = shotOf(n); return film && !(CALM.matches && img) ? `<video src="${film}" ${img ? `poster="${img}"` : ''} aria-label="影片：${cap}" muted loop playsinline ${CALM.matches ? 'controls' : 'autoplay'}></video>` : `<img src="${img}" alt="${cap}">`; };
const shotSmall = ([n]) => { const { film, img } = shotOf(n); return img ? `<img src="${img}" alt="">` : `<video src="${film}#t=1" muted playsinline preload="metadata" tabindex="-1" aria-hidden="true"></video>`; };
const isFilm = ([n]) => !!shotOf(n).film, PLAY = '<i aria-hidden="true">▶</i>';

const jobCard = k => { const j = TOUR.jobs[k]; return `<button type="button" class="jcard" data-g="job:${k}"><span class="jpic">${still(j.pic)}</span><span class="jnm"><b>${j.t}</b><em>${j.say}</em></span></button>`; };
const procRow = k => { const p = TOUR.procs[k], L = shotsOf(p); return `<button type="button" class="wst" data-g="proc:${k}"><span class="pth">${shotSmall(L[0])}${L.some(isFilm) ? PLAY : ''}</span><span><b>${p.t}</b><em>${p.l}</em></span>${seenR('proc:' + k)}</button>`; };
/* 前一個、下一個 */
const turnRow = (at, L, pre, name) => { const i = L.indexOf(at), a = L[i - 1], b = L[i + 1]; return `<div class="two">${a ? `<button type="button" class="btn sec" data-g="${pre + a}">◀ ${name(a)}</button>` : ''}${b ? `<button type="button" class="btn sec" data-g="${pre + b}">${name(b)} ▶</button>` : ''}</div>`; };
const tourPage = async (cls, html, wire) => go(await wait(done => { stage(''); const p = panel(`<div class="tour ${cls}">${html}</div>`, 1); $$('[data-g]', p).forEach(b => b.onclick = () => done(b.dataset.g)); if (wire) wire(p); }));
const JKEY = () => TOUR.groups.flatMap(g => g.jobs), PKEY = () => Object.keys(TOUR.procs), ALLJ = '<button type="button" class="btn sec" data-g="tour">看全部的工程師</button>';

const tour = () => tourPage('', `<h2>${TOUR.t}</h2>${TOUR.lead.map(t => `<p>${t}</p>`).join('')}
  <div class="jgs">${TOUR.groups.map(g => `<section class="${g.jobs.length > 2 ? 'all' : ''}"><h3>${g.t}</h3><p class="small">${g.l}</p><div class="jgrid">${g.jobs.map(jobCard).join('')}</div></section>`).join('')}</div>
  <h3>照順序看</h3><button type="button" class="btn sec" data-g="proc:${PKEY()[0]}">從第一段製程開始<small>一共 ${PKEY().length} 段，每段都有影片或圖。</small></button>
  <button type="button" class="btn sec" data-g="hall">回晶圓展示廳</button>`);

/* 一位工程師：定妝照、穿著、地點、一天，接著是負責的製程 */
const jobAt = k => () => { const j = TOUR.jobs[k]; return tourPage('jobp', `<div class="jhero">${moving(j.pic).replace(' loop', ' loop autoplay')}</div><div class="jtx">
  <h2>${j.t}</h2><p class="jsay">${j.say}</p>
  <h3>平常穿這樣</h3><dl class="jwear">${j.wear.map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join('')}</dl>
  <h3>在哪裡上班</h3><p>${j.at}</p>
  <h3>一天在做什麼</h3><ul class="jday">${j.day.map(t => `<li>${t}</li>`).join('')}</ul></div>
  <div class="jmore"><h3>這一位負責的製程</h3>${PKEY().filter(q => TOUR.procs[q].who.includes(k)).map(procRow).join('')}
  <h3>自己試試看</h3><button type="button" class="lnrow" data-g="${j.play[0]}"><b>${j.play[1]}</b><span>${j.play[2]}</span></button>${srcs(j)}
  <h3>看別的工程師</h3>${turnRow(k, JKEY(), 'job:', x => TOUR.jobs[x].t)}${ALLJ}</div>`); };

/* 一段製程：大的一格影片或圖，下面一排小的換著看；再來是流程、誰負責、用哪些機台 */
const procAt = k => () => { const p = TOUR.procs[k], L = shotsOf(p); visit('proc:' + k); return tourPage('procp', `<h2>${p.t}</h2><p>${p.l}</p>
  <figure class="pv" id="pv"></figure>${L.length > 1 ? `<div class="pvt" role="group" aria-label="這一段的影片和圖">${L.map((m, i) => `<button type="button" data-m="${i}" aria-label="${isFilm(m) ? '影片' : '圖'}：${m[1]}">${shotSmall(m)}${isFilm(m) ? PLAY : ''}</button>`).join('')}</div>` : ''}
  <h3>流程</h3><ol class="road">${p.steps.map(s => `<li><b>${s[0]}</b>${s[1]}</li>`).join('')}</ol>
  ${p.fact ? `<div class="gvs"><div class="b"><small>真的工廠</small>${p.fact.map(t => `<p>${t}</p>`).join('')}</div></div>` : ''}
  <h3>誰負責這一段</h3><div class="jgrid">${p.who.map(jobCard).join('')}</div>
  ${p.dev ? `<h3>這一段的機台</h3>${devRow(p.dev)}` : ''}${srcs(p)}
  <h3>接著看</h3>${turnRow(k, PKEY(), 'proc:', x => TOUR.procs[x].t)}${ALLJ}`,
  q => { const show = i => { $('#pv').innerHTML = `${shotBig(L[i])}<figcaption aria-live="polite">${L[i][1]}</figcaption>`; $$('[data-m]', q).forEach((b, n) => b.setAttribute('aria-pressed', n === i)); }; $$('[data-m]', q).forEach(b => b.onclick = () => show(+b.dataset.m)); show(0); }); };

/* 每一位、每一段都是一頁 */
const tourNodes = () => { N.tour = { w: TOUR.t, f: tour }; JKEY().forEach(k => { N['job:' + k] = { w: TOUR.jobs[k].t, f: jobAt(k) }; }); PKEY().forEach(k => { N['proc:' + k] = { w: TOUR.procs[k].t, f: procAt(k) }; }); };
tourNodes();
