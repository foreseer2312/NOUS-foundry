// 說明書輪播用的遊戲截圖：node build/manual_shots.js 暫存資料夾（輸出 png，再轉成 manual/*.webp）
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const G = path.join(__dirname, '../..'), out = process.argv[2], T = { js: 'text/javascript', css: 'text/css', html: 'text/html', webp: 'image/webp' };
const srv = http.createServer((q, r) => { const f = path.join(G, q.url.replace(/\?.*/, '').replace(/\/$/, '/index.html')); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[f.split('.').pop()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
/* 演到某一幕的第幾步：at('c1','1-3',4)；找第幾步用 is 那個欄位 */
const HELP = `window.at=(c,id,f)=>{const ch=CH[c],sc=ch.scenes.find(x=>x.id===id);$('#bar').hidden=false;$('#where').textContent=ch.year?ch.year+'　'+ch.name:ch.name;stage(paint(sc.art));step(sc.steps.find(f));};
window.nx=()=>$('#next').click();window.key=k=>$('[data-k="'+k+'"]').click();window.put=(id,v)=>{const e=$('#'+id);e.value=v;e.oninput();};window.nap=t=>new Promise(r=>setTimeout(r,t));
window.tch=c=>NOUS_PROOF.lpsOf(setOf(c)).forEach(lp=>P.rec({lp,kind:'teach'}));window.pass=c=>setOf(c).slots.forEach(()=>NOUS_PROOF.answer(P,setOf(c),{ok:true,sec:40,said:''}));`;
/* 每張：名字、第一天做什麼、[日期, 做什麼]… 最後一段做完就拍 */
const D1 = '2026-12-20T10:00:00', D2 = '2026-12-21T19:00:00', D9 = '2026-12-29T19:00:00', ALL = `CASES.ch.slice(0,5).forEach(c=>{tch(c.id);S.fin[c.id]=P.today();});save();`;
const SHOTS = [
  ['open', [[D1, `at('c0','0-1',x=>x[0]==='貓')`]]],
  ['many', [[D1, `G['c0.main']={v:800,cls:'amp'};at('c0','0-6',x=>x.bench&&x.bench.only[0]==='many');key('many');await nap(200);key('many')`]]],
  ['cat', [[D1, `tch('c0');at('c0','0-7',x=>x.cat);await nap(100);nx();await nap(100);nx();await nap(100);put('sl',360);$('#ok').click();await nap(100);key('many')`]]],
  ['box', [[D1, `at('c0','0-8',x=>x.pick);$('[data-i="0"]').click()`]]],
  ['t1908', [[D1, `at('c1','1-1',x=>x[0]==='*')`]]],
  ['wires', [[D1, `at('c1','1-3',x=>x.bench);key('on')`]]],
  ['atten', [[D1, `at('c2','2-4',x=>x.bench);for(const i of [0,0,1,1,2,2]){$('[data-s="'+i+'"][data-d="1"]').click()}document.querySelector('#bench .key.hot').click()`]]],
  ['loud', [[D1, `at('c3','3-2',x=>x.bench&&/10 格/.test(x.bench.text));put('kn',10);document.querySelector('#bench .key.hot').click()`]]],
  ['sweep', [[D1, `G['c3.f']={v:4.9,cls:'ok'};at('c3','3-3',x=>x.bench);key('go')`]]],
  ['decay', [[D1, `at('c4','4-2',x=>x.bench);for(const t of [50,100,200,300,400]){put('kt',t);key('many');await nap(80)}`]]],
  ['days', [[D1, `at('c4','4-5',x=>x.pick);$('[data-i="1"]').click()`]]],
  ['trust', [[D1, `at('c4','4-6',x=>x.cat);await nap(100);nx();await nap(100);$('[data-i="0"]').click();$('#ok').click();await nap(100);$('[data-d2="2"]').click();put('kt',100);key('many')`]]],
  ['lamp', [[D1, `at('c5','5-2',x=>x.bench&&x.bench.point);$('[data-c="0"]').click();$('[data-c="1"]').click()`]]],
  ['dist', [[D1, `at('c5','5-4',x=>x.bench);key('go')`]]],
  ['turn', [[D1, `at('c6','6-3',x=>x.bench&&x.bench.keys[0]==='over');key('over');key('many')`]]],
  ['fixed', [[D1, `at('c6','6-5',x=>x.bench);key('step');key('many')`]]],
  ['end', [[D1, `at('c6','6-6',x=>x[0]==='貓:睡');stage(ART.end());say('貓:睡','拿去。你做得到的，都寫在護照裡。')`]]],
  ['proof', [[D1, ALL], [D2, `go('proof:c0')`]]],
  ['back', [[D1, `CASES.ch.slice(0,2).forEach(c=>{tch(c.id);S.fin[c.id]=P.today();});S.mem['c0.capsule']={v:'剩一半'};save();`], [D2, `go('back')`]]],
  ['cert', [[D1, ALL], [D2, `pass('c0');go('out:c0:A')`]]],
  ['home', [[D1, `CASES.ch.slice(0,3).forEach(c=>{tch(c.id);S.fin[c.id]=P.today();});save();`], [D2, `pass('c0');go('home')`]]],
  ['pass', [[D1, ALL], [D2, `['c0','c1','c2','c3','c4'].forEach(pass)`], [D9, `['c0','c1'].forEach(pass);location.href='../index.html#passport'`]], `[...document.querySelectorAll('h3')].find(e=>e.textContent==='解開的謎').scrollIntoView();scrollBy(0,-8)`],
  ['chal', [[D1, ALL], [D2, `['c0','c1','c2','c3','c4'].forEach(pass);go('chal:x_qc1')`]]]];
(async () => { const b = await chromium.launch(); await Promise.all(SHOTS.map(async ([n, acts, end]) => { const x = await b.newContext({ viewport: { width: 390, height: 690 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true, reducedMotion: 'reduce' }), p = await x.newPage(); p.on('pageerror', e => console.log(n, e.message)); p.on('response', r => r.status() > 399 && console.log(n, r.status(), r.url()));
  await p.clock.setFixedTime(new Date(acts[0][0])); await p.goto(`http://localhost:${srv.address().port}/fab_quantum/index.html`); await p.addStyleTag({ content: '#b-dev,#toast{display:none!important}' }); await p.waitForTimeout(300); await p.evaluate(HELP);
  for (const [d, a] of acts) { await p.clock.setFixedTime(new Date(d)); await p.evaluate(`(async()=>{${a}})()`).catch(e => /context|navigat/i.test(e.message) || console.log(n, e.message.split('\n')[0])); await p.waitForTimeout(500); }
  await p.waitForTimeout(700); await p.evaluate(end || 'scrollTo(0,0)'); await p.waitForTimeout(300); await p.screenshot({ path: path.join(out, n + '.png') }); await x.close(); })); await b.close(); srv.close(); })();
