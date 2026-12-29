// 說明書輪播用的遊戲截圖：node build/manual_shots.js 暫存資料夾（輸出 png，再轉成 manual/*.webp）
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const G = path.join(__dirname, '../..'), out = process.argv[2], T = { js: 'text/javascript', css: 'text/css', html: 'text/html', webp: 'image/webp' };
const srv = http.createServer((q, r) => { const f = path.join(G, q.url.replace(/\?.*/, '').replace(/\/$/, '/index.html')); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[f.split('.').pop()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
/* 從某一幕的某一步開始演：at('c1','1-3',f)，f 找第幾步 */
const HELP = `window.nap=t=>new Promise(r=>setTimeout(r,t));
window.at=(c,id,f)=>{const ch=CH[c],sc=ch.scenes.find(x=>x.id===id);S.node='ch:'+c;$('#bar').hidden=false;$('#where').textContent=ch.year?ch.year+'　'+ch.name:ch.name;view=paint(sc.art);stage(view);play(sc.steps.slice(f?sc.steps.findIndex(f):0));return nap(120);};
window.nx=async(n=1)=>{for(;n--;){$('#next').click();await nap(80);}};window.key=async k=>{$('#bench [data-k="'+k+'"]').click();await nap(80);};
window.put=(id,v)=>{const e=$('#'+id);e.value=v;e.oninput();};window.opt=async i=>{$('.opt[data-i="'+i+'"]').click();await nap(60);};window.ok=async()=>{$('#ok').click();await nap(120);};
window.slots=(...v)=>v.forEach((i,k)=>$$('[data-slot="'+'abc'[k]+'"]')[i].click());window.old=()=>['first','warm','ask','count'].forEach(id=>book(id,KEPT[id]));
window.tch=c=>NOUS_PROOF.lpsOf(setOf(c)).forEach(lp=>P.rec({lp,kind:'teach'}));window.pass=c=>setOf(c).slots.forEach(()=>NOUS_PROOF.answer(P,setOf(c),{ok:true,sec:40,said:''}));`;
/* 每張：名字、第一天做什麼、[日期, 做什麼]… 最後一段做完就拍 */
const D1 = '2026-12-20T10:00:00', D2 = '2026-12-21T19:00:00', D9 = '2026-12-29T19:00:00', ALL = `CASES.ch.slice(0,5).forEach(c=>{tch(c.id);S.fin[c.id]=P.today();});save();`;
const SHOTS = [
  ['night', [[D1, `go('ch:c0')`]]],
  ['coin', [[D1, `await at('c0','0-0',x=>x.show)`]]],
  ['schro', [[D1, `await at('c0','0-0');const s=CH.c0.scenes[0].steps;view=paint(['timewin','1935']);stage(view);play(s.slice(s.findIndex(x=>x.art&&x.art[0]==='timewin')+1))`]]],
  ['open', [[D1, `await at('c0','0-1',x=>x.menu);$('[data-m]').click();await nap(100)`]]],
  ['teach', [[D1, `await at('c0','0-3',x=>x.phrase);slots(2);await ok();await nx()`]]],
  ['tag', [[D1, `await at('c0','0-4',x=>x.pick);await opt(0);await ok()`]]],
  ['two', [[D1, `await at('c0','0-5',x=>x.bench);await key('many');$('[data-box=B]').click();await key('many')`]]],
  ['cover', [[D1, `S.fin.c0=P.today();go('ch:c1')`]]],
  ['catch', [[D1, `await at('c1','1-3',x=>x.bench);for(let i=0;i<3;i++)await key('off');await nx(3);[...$$('.opt')].find(e=>/0 捆/.test(e.textContent)).click()`]]],
  ['fit', [[D1, `await at('c1','1-3',x=>x.pick);await opt(0);await ok()`]]],
  ['atten', [[D1, `await at('c2','2-3',x=>x.bench);await key('go')`]]],
  ['ask', [[D1, `await at('c2','2-5');await nx()`]]],
  ['desk', [[D1, `await at('c3','3-2')`]]],
  ['sheet', [[D1, `await at('c3','3-4',x=>x.bench);put('kf',5.0);await key('many')`]]],
  ['lie', [[D1, `await at('c4','4-2',x=>x.bench);$('[data-q1="2"]').click();await key('many')`]]],
  ['bowl', [[D1, `await at('c4','4-3',x=>x.pick);await opt(1);await ok()`]]],
  ['repair', [[D1, `await at('c4','4-4',x=>x.phrase);$$('[data-slot="a"]')[2].click();$$('[data-slot="b"]')[1].click()`]]],
  ['fool', [[D1, `await at('c5','5-2',x=>x.bench);$('[data-w="0"]').click();$('[data-w="1"]').click();await key('go')`]]],
  ['seal', [[D1, `await at('c5','5-3',x=>x.seal);$('[data-seal="r0"]').click();$('[data-seal="r2"]').click();await ok();await nx()`]]],
  ['dist', [[D1, `await at('c5','5-4',x=>x.bench);put('kp',5);await key('go')`]]],
  ['combo', [[D1, `await at('c6','6-2',x=>x.bench);await key('M');await key('O');await key('go')`]]],
  ['who', [[D1, `old();await at('c6','6-5',x=>x.catch)`]]],
  ['book', [[D1, `old();S.cards=['c0.settle','c0.square'];await at('c2','2-5');$('#b-card').click()`]]],
  ['proof', [[D1, ALL], [D2, `go('proof:c0')`]]],
  ['back', [[D1, `CASES.ch.slice(0,2).forEach(c=>{tch(c.id);S.fin[c.id]=P.today();});save();`], [D2, `go('back')`]]],
  ['cert', [[D1, ALL], [D2, `pass('c0');go('out:c0:A')`]]],
  ['home', [[D1, `CASES.ch.slice(0,3).forEach(c=>{tch(c.id);S.fin[c.id]=P.today();});save();`], [D2, `pass('c0');go('home')`]]],
  ['pass', [[D1, ALL], [D2, `['c0','c1','c2','c3','c4'].forEach(pass)`], [D9, `['c0','c1'].forEach(pass);location.href='../index.html#passport'`]], `[...document.querySelectorAll('h3')].find(e=>e.textContent==='解開的謎').scrollIntoView();scrollBy(0,-8)`],
  ['chal', [[D1, ALL], [D2, `['c0','c1','c2','c3','c4'].forEach(pass);go('chal:x_qc1')`]]]];
(async () => { const b = await chromium.launch(); await Promise.all(SHOTS.map(async ([n, acts, end]) => { const x = await b.newContext({ viewport: { width: 390, height: 690 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true, reducedMotion: 'reduce' }), p = await x.newPage(); p.on('pageerror', e => console.log(n, e.message)); p.on('response', r => r.status() > 399 && console.log(n, r.status(), r.url()));
  await p.clock.setFixedTime(new Date(acts[0][0])); await p.goto(`http://localhost:${srv.address().port}/fab_quantum/index.html`); await p.addStyleTag({ content: '#b-dev,#toast{display:none!important}' }); await p.waitForTimeout(300); await p.evaluate(HELP);
  for (const [d, a] of acts) { await p.clock.setFixedTime(new Date(d)); await p.evaluate(`(async()=>{${a}})()`).catch(e => /context|navigat/i.test(e.message) || console.log(n, e.message.split('\n')[0])); await p.waitForTimeout(500); }
  await p.waitForTimeout(700); await p.evaluate(end || 'scrollTo(0,0)'); await p.waitForTimeout(300); await p.screenshot({ path: path.join(out, n + '.png') }); await x.close(); })); await b.close(); srv.close(); })();
