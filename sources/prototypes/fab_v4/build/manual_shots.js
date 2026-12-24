// 說明書輪播用的遊戲截圖：node build/manual_shots.js 暫存資料夾（輸出 png，再轉成 manual/*.webp）
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const G = path.join(__dirname, '..'), out = process.argv[2], T = { js: 'text/javascript', css: 'text/css', html: 'text/html', webp: 'image/webp', mp4: 'video/mp4' };
const srv = http.createServer((q, r) => { const f = path.join(G, q.url.replace(/\?.*/, '').replace(/\/$/, '/index.html')); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[f.split('.').pop()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const SOL = "S.sc['1-6']=now();S.card=[1,2,3,8];S.sol={1:'3 號機沒有明顯壞掉',2:'細線離極限只差 2 奈米',3:'台子上的一粒灰塵，把晶圓墊高了'};", TX = { print: '按「印」，兩張都印出來', cmpA: '左右拉，比比看昨天和燈亮一倍', stack: '把三片疊起來', lamp: '照著紅點的位置，用強光和放大鏡頭找' };
const SHOTS = [
  ['film', `go('film')`, null, 2200],
  ['print', `stage('bay');OPS.print('${TX.print}')`, `$('#pb').click();setTimeout(()=>$('#pb')&&$('#pb').click(),300);setTimeout(()=>{const e=$('#sl');e.value=80;e.dispatchEvent(new Event('input'))},1600)`, 2600],
  ['case', `S.card=[1,2,8];play('c_case1')`, `$('[data-i="'+ITEMS.c_case1.ans+'"]').click();ITEMS.c_case1.good.slice(0,ITEMS.c_case1.need).forEach(e=>$('[data-e="'+e+'"]').click())`, 600],
  ['bye', `S.bet={b_bulb:0};go('bye:D1')`, null, 900],
  ['cmp', `stage('bay');OPS.cmpA('${TX.cmpA}')`, `{const s=$('#sl');s.value=50;s.dispatchEvent(new Event('input'))}`, 900],
  ['tune', `S.card=[1,2,3,4,8];play('a_tune')`, null, 900],
  ['stack', `stage('test');OPS.stack('${TX.stack}')`, `document.querySelectorAll('#app button:not([hidden]):not(#next)').forEach(b=>b.click())`, 1500],
  ['lamp', `stage('');OPS.lamp('${TX.lamp}')`, `{const e=$('#sl');for(const v of [40,66,70]){e.value=v;e.dispatchEvent(new Event('input'))}}`, 1500],
  ['proof', `stage('');sheet('p_five1')`, null, 900],
  ['cert', `${SOL}S.try={'4-2':1};S.cert={1:now()};cert(1)`, null, 900],
  ['forge', `play('b_forge')`, null, 900],
  ['map', `${SOL}go('map')`, null, 1200]];
(async () => { const b = await chromium.launch(); await Promise.all(SHOTS.map(async ([n, a, c, w]) => { const x = await b.newContext({ viewport: { width: 390, height: 690 }, deviceScaleFactor: 2, hasTouch: true, isMobile: true }), p = await x.newPage(); p.on('pageerror', e => console.log(n, e.message));
  await p.addInitScript(() => localStorage.setItem('nous.fab.v4.sound', '0')); await p.goto(`http://localhost:${srv.address().port}/`); await p.addStyleTag({ content: '#b-dev,#toast{display:none!important}' }); await p.waitForTimeout(400);
  await p.evaluate(([a, n]) => { if (n !== 'film') { document.querySelectorAll('.film').forEach(e => e.remove()); document.querySelector('#bar').hidden = false; } (0, eval)(a); }, [a, n]); await p.waitForTimeout(700); if (c) await p.evaluate(c => { (0, eval)(c); }, c).catch(e => console.log(n, e.message.split('\n')[0])); await p.waitForTimeout(w); await p.evaluate(() => scrollTo(0, 0)); await p.waitForTimeout(200); await p.screenshot({ path: path.join(out, n + '.png') }); await x.close(); })); await b.close(); srv.close(); })();
