// 題庫檢查：答案重算、迷思對得到學習點、選項等長、提示不洩答、驗收防猜。node build/check.js
const fs = require('fs'), path = require('path'), { ITEMS } = require('../items.js'), Y = require('../story.js'); const G = path.join(__dirname, '../../../../halls/semi/graph'); let bad = 0; const no = m => { bad++; console.log('✗', m); };
const want = { a_example: 42.889, a_calc: 62.258, a_again: 80, w_wall: 35.741, w_wall2: 51.882 };
const wantJ = { a_calc: '不能搬', a_again: '可以' };
const lim = d => .3 * d.lam / d.NA;
const len = s => [...s].reduce((n, c) => n + (/[\x00-\xff]/.test(c) ? .5 : 1), 0), pos = [0, 0, 0, 0];
for (const [id, q] of Object.entries(ITEMS)) {
  for (const k of ['quad', 'use', 'est', 'type']) if (!q[k]) no(`${id} 缺 ${k}`);
  if (q.lp) { const f = path.join(G, q.lp + '.yaml'); if (!fs.existsSync(f)) no(`${id} 學習點不存在 ${q.lp}`); else { const y = fs.readFileSync(f, 'utf8'); for (const m of [...Object.values(q.mis || {}), ...Object.values(q.traps || {})]) if (/^M\d/.test(m) && !y.includes(`- id: ${m}\n`)) no(`${id} 迷思 ${m} 不在 ${q.lp}`); } }
  if (q.calc) { const v = q.calc(q.data); if (!(id in want)) no(`${id} 沒有獨立答案`); else if (Math.abs(v - want[id]) > Math.abs(want[id]) * .001) no(`${id} 算出 ${v}，應為 ${want[id]}`);
    for (const h of q.hints || []) if (h.includes(String(+v.toFixed(1))) && String(+v.toFixed(1)).length > 1) no(`${id} 提示洩答：${h}`);
    for (const t of Object.keys(q.traps || {})) if (Math.abs(t - v) <= q.tol * v) no(`${id} 常見錯答 ${t} 落在容許範圍內`); }
  if (q.judge) { const j = q.opts[q.judge(q.data)]; if (j !== wantJ[id]) no(`${id} 判斷 ${j} ≠ ${wantJ[id]}`); }
  if (q.type === 'pick') { pos[q.ans]++; const L = q.opts.map(len); if (Math.max(...L) - Math.min(...L) > 5) no(`${id} 選項長短差太多 ${L}`); if (L[q.ans] === Math.max(...L) && L.filter(x => x === L[q.ans]).length === 1 && L[q.ans] - [...L].sort((a, b) => b - a)[1] > 1.5) no(`${id} 正解特別長`); q.opts.forEach((o, i) => { if (i !== q.ans && q.lp && q.use !== 'bet' && !(q.mis || {})[i]) no(`${id} 選項 ${i} 沒標迷思`); }); }
  if (!q.lp && !q.gap && !['x_time', 'x_name'].includes(id)) no(`${id} 沒有學習點，也沒標缺口`);
  if (['proof', 'start', 'bet'].includes(q.use) && q.hints) no(`${id} 不能有提示`);
  if (q.type === 'rank') { const s = q.data.map((d, i) => [q.key(d), i]).sort((a, b) => a[0] - b[0]); if (s.map(x => x[1]).join() !== q.ans.join()) no(`${id} 排序應為 ${s.map(x => x[1])}`); if (s.some((x, i) => i && x[0] / s[i - 1][0] < 1.1)) no(`${id} 相鄰兩項太接近`); if (q.ans.join() === '0,1,2') no(`${id} 照原順序就對`); }
  if (q.type === 'each') q.sets.forEach((s, i) => { const d = { ...q.base, ...s }, r = lim(d) / lim(q.base), a = r < .99 ? 0 : r > 1.01 ? 1 : 2; if (a !== q.ans[i]) no(`${id} 第 ${i + 1} 項應為 ${q.opts[a]}`); });
  if (q.type === 'tier' && Math.max(...q.reasons.map(len)) - Math.min(...q.reasons.map(len)) > 3) no(`${id} 理由長短差太多`);
}
// 調機台：四個數值、每個旋鈕的方向、只有短波長配大鏡頭過關
const T = ITEMS.a_tune, [KL, KN] = ['lam', 'NA'].map(k => T.knobs.find(x => x.k === k)), grid = KL.vals.map(l => KN.vals.map(n => Math.round(lim({ lam: l, NA: n })))); if (JSON.stringify(grid) !== '[[93,55],[72,43]]') no('調機台數值 ' + JSON.stringify(grid)); if (grid.flat().filter(x => x <= T.goal).length !== 1) no('調機台過關的組合不只一種');
T.knobs.forEach(k => { const b = { lam: 248, NA: .8 }, r = lim({ ...b, [k.k]: k.vals[1] }) / lim(b), a = r < .99 ? 0 : r > 1.01 ? 1 : 2; if (a !== k.ans) no('旋鈕方向 ' + k.k); });
// 起點題：2 號機 193 nm、NA 0.93；收光少三成、印不出 45 nm，而且答案沒在調機台出現過
if (Math.abs(1 - .93 / 1.35 - .3) > .03) no('少三成不對'); if (lim({ lam: 193, NA: .93 }) <= 45) no('2 號機應該印不出來'); for (const v of [[193, .93], [248, .93]]) if (grid.flat().includes(Math.round(lim({ lam: v[0], NA: v[1] })))) no('驗收數值在調機台出現過');
// 過夜試片：示意模型每格錯開 0.25，細線 3 格、粗線 5 格清楚
const ok9 = w => [...Array(9)].filter((_, i) => Math.exp(-(((i - 4) * .25) ** 2) * (67.3 / w) ** 4) > .62).length; if (ok9(45) !== 3 || ok9(65) !== 5 || ITEMS.a_strip.opts[ITEMS.a_strip.ans] !== '3 格') no(`試片 ${ok9(45)}/${ok9(65)}`);
const F = ITEMS.b_forge, ok = []; for (const a of 'DZW') for (const b of 'DZW') for (const c of 'DZW') { const s = a + b + c; if (/Z.*D/.test(s)) continue; const n = F.base + [...s].reduce((n, k) => n + F.tools[k].plus, 0); if (n >= F.goal) ok.push(s + n); }
{ const Q = ITEMS.p_b2, hit = []; const rec = (s, a) => { if (s.length && Q.base + [...s].reduce((n, k) => n + F.tools[k].plus, 0) === Q.goal) hit.push([...s].sort().join('')); if (s.length < Q.max) 'DWZ'.slice(a).split('').forEach((k, i) => rec(s + k, a + i)); }; rec('', 0); const m = Math.min(...hit.map(s => s.length)), best = hit.filter(s => s.length === m); if (best.length !== 1 || best[0] !== Q.set) no('p_b2 最少工具 ' + best); }
// 示範的步驟要用題目的數字算，不能寫死
{ const e = fs.readFileSync(path.join(__dirname, '../app.js'), 'utf8').split('const example')[1].split('const tune')[0]; if (/\b(248|193|93|1\.35|0\.8)\b/.test(e)) no('示範把數字寫死了'); }
console.log('煉沙過法', ok.join(' ')); if (ok.length < 2) no('過法少於兩種');
console.log('正解位置', pos.join('/')); if (Math.max(...pos) > .5 * pos.reduce((a, b) => a + b)) no('正解擠在同一個位置');
// 第三案：教學模型另外算一次（不用 HEAT 的程式），台詞和題目裡的度數要對得上
{ const { HEAT: H } = require('../items.js'), e = (room, L, R) => { let T = room; for (let i = 0; i < 4000; i++) { T += .05 * (room + R * (50 + L * Math.pow(2, (T - 25) / 18)) - T); if (T >= 100) return 100; } return T; }, W = [[25, 0, 0, 59.5], [25, 1, 1, 72.3], [35, 0, 0, 72.5], [35, 1, 0, 79.9], [35, 0, 1, 81.8], [35, 1, 1, 100]];
  for (const [r, l, g, v] of W) { const a = e(r, l ? 3 : 2, g ? .69 : .6), b = H.end(r, +!!l, +!!g); if (Math.abs(a - v) > .1 || Math.abs(b - v) > .1) no(`第三案溫度 ${r}/${l}/${g}：${a.toFixed(1)}、${b.toFixed(1)}，應為 ${v}`); }
  if (e(35, 3.2, .6) >= 100) no('漏電到規格上限 3.2，單獨在 35 度也關機，和故事不合'); if (e(35, 2, .6 * 1.15 * 1.05) >= 100) no('缺口單獨就關機'); if (Math.abs(2 ** (60 / H.dbl) - 10) > .2) no('漏電不是約 10 倍'); if (H.run(35, 1, 1).length >= 60) no('35 度沒有在一小時內關機');
  if (ITEMS.b_leak.opts[ITEMS.b_leak.ans] !== '約 10 倍' || ITEMS.b_fix.opts[ITEMS.b_fix.ans] !== '約 80 度') no('第三案賭注的答案和模型不合'); }
// 第三案的證明題：同一個模型另外算；「加的」要會答錯，每題都選最大的也不能過
{ const e = (room, L, R) => { let T = room; for (let i = 0; i < 6000; i++) T += .05 * (room + R * (50 + L * 2 ** ((T - 25) / 18)) - T); return T; }, near = (a, b, d) => Math.abs(a - b) <= d, leak = (v, a, b) => v * 2 ** ((b - a) / 18), I = ITEMS, is = (id, t) => { if (I[id].opts[I[id].ans] !== t) no(`${id} 答案應為 ${t}`); };
  if (!near(e(25, 3, .6), 63, .5) || !near(e(35, 3, .6), 80, .5)) no('p_roof1 溫度'); is('p_roof1', '比 73 度高');
  if (Math.round(e(35, 2, .6) - e(25, 2, .6)) !== 13) no('8-2 好的那台多熱幾度');
  if (leak(3, 25, 79) !== 24) no('c_cold 漏電'); is('c_cold', '約 24 格');
  if (leak(3, 44, 62) !== 6 || leak(3, 44, 80) !== 12) no('p_roof2 漏電'); is('p_roof2', '12 格');
  if (leak(4, 25, 43) !== 8 || leak(4, 25, 61) !== 16 || 4 + 4 + 4 >= 14) no('p_bus1 漏電'); is('p_bus1', '甲');
  const b = e(30, 2, .6), x = e(30, 3, .6) - b, y = e(30, 2, .69) - b, z = e(30, 3, .69) - b; if (!near(x, 5, .6) || !near(y, 8, .6) || z <= 20 || z >= 25) no(`p_bus2 ${x} ${y} ${z}`); is('p_bus2', '比 13 度多');
  if (I.p_roof2.ans === 2 || I.p_bus1.ans === 1) no('都選最大的也會過'); }
// 徽章：41 個學習點都有一句「能……」，和工作站的學習點對得起來
{ const b = fs.readFileSync(path.join(__dirname, '../badge.js'), 'utf8'), can = Object.fromEntries([...b.matchAll(/'(\d{4})': '([^']+)'/g)].map(m => [m[1], m[2]])), ids = fs.readdirSync(path.join(__dirname, '../st')).filter(f => /^u\d/.test(f)).flatMap(f => [...fs.readFileSync(path.join(__dirname, '../st', f), 'utf8').matchAll(/\bid: ?'(\d{4})'/g)].map(m => m[1]));
  if (ids.length !== 41) no(`學習點 ${ids.length} 個`); for (const i of ids) if (!can[i]) no(`徽章少一句 ${i}`); for (const [i, t] of Object.entries(can)) if (!ids.includes(i) || !/^能/.test(t) || len(t) > 25 || /—|他|她/.test(t)) no(`徽章這句不行 ${i} ${t}`); }
// 劇本：對白長度與標點、題目都接得上、圖找得到、結案單放得出證據、每一章走得完
{ const { ART, SOON, EV, CHAP, MORE, INTRO, ABOUT, OPEN, SCENES } = Y, IMG = path.join(__dirname, '../img'), plain = t => t.replace(/<[^>]+>/g, ''), WHO = /^(guang|shen|kui|k|yan|zha|feng|tel|你|\*)(\.[a-z]+)?$/, used = new Set(), src = f => fs.readFileSync(path.join(__dirname, '..', f), 'utf8'), ops = src('ops.js'), app = src('app.js'), views = src('views.js');
  const art = (w, p) => { for (const n of p.split('|').filter(Boolean)) if (!SOON.has(n) && !ART.has(n) && !new RegExp(`^  ${n}: \``, 'm').test(views) && !fs.existsSync(`${IMG}/${n}.webp`)) no(`${w} 找不到圖 ${n}`); if (p && p.split('|').every(n => SOON.has(n) && !ART.has(n))) no(`${w} 沒有代替圖 ${p}`); };
  for (const n of ART) if (!fs.existsSync(/mp4$/.test(n) ? path.join(__dirname, '../film', n) : `${IMG}/${n}.webp`)) no(`ART 有 ${n}，但檔案不在`);
  const line = (w, l) => { if (typeof l !== 'string') return no(`${w} 台詞不是字串 ${JSON.stringify(l)}`); const i = l.indexOf(' '), who = l.slice(0, i), t = plain(l.slice(i + 1)); if (!WHO.test(who)) no(`${w} 不知道誰在說話：${l}`); if (len(t) > 25) no(`${w} 台詞 ${len(t)} 字：${t}`); if (/—|–/.test(t)) no(`${w} 用了破折號：${t}`); if (/他|她/.test(t.replace(/其他|他們/g, ''))) no(`${w} 用了性別代名詞：${t}`); };
  const all = (w, ls) => (ls || []).forEach(l => line(w, l)), cards = new Set(), order = [...Object.values(CHAP).flatMap(c => c.s), ...Object.keys(MORE).filter(k => /^X/.test(k))];
  Object.entries(MORE).forEach(([k, m]) => { if (!SCENES[k]) no(`加碼沒有這一幕 ${k}`); art('加碼 ' + k, m.pic); });
  [...INTRO, ...ABOUT].forEach((x, n) => { if (x.clip) { if (!ART.has(x.clip + '.mp4')) no(`序幕影片 ${x.clip} 沒有登記`); if (x.cap?.[0]?.[0] !== 0) no(`序幕#${n} 字幕要從 0 秒開始`); } else art('序幕', x[0]); if (/—|–|他|她/.test((x.clip ? x.cap.map(c => c[1]).join('') : x[1]).replace(/其他|他們/g, ''))) no(`序幕#${n} 用了破折號或性別代名詞`); });
  OPEN.forEach(([p, l]) => { art('開場', p); if (/—/.test(l)) no('開場用了破折號'); });
  for (const id of order) { if (id === '1-1') continue; const c = SCENES[id]; if (!c) { no(`沒有這一幕 ${id}`); continue; } if (!c.w) no(`${id} 沒有名稱`); art(id, c.img || '');
    c.s.forEach((x, n) => { const w = `${id}#${n}`; if (typeof x === 'string') return line(w, x);
      if (x.film) { if (!ART.has(x.film + '.mp4')) no(`${w} 影片 ${x.film} 沒有登記`); if (!x.cap?.length || x.cap[0][0] !== 0) no(`${w} 影片字幕要從 0 秒開始`); all(w, (x.cap || []).map(c => '* ' + c[1])); }
      if (x.snd && !fs.existsSync(path.join(__dirname, `../snd/${x.snd}.mp3`))) no(`${w} 沒有這個音效 ${x.snd}`);
      if (x.write) all(w, ['* ' + x.pre]);
      if (x.real) all(w + '.real', x.real.map(t => '* ' + t));
      if (x.by === 'ask' && x.say?.length !== 2) no(`${w} ask 的回話對不上選項`); if (Array.isArray(x.by) && ['side', 'ask'].includes(x.by[0])) { const c = Object.values(SCENES).flatMap(s => s.s).find(y => y.save === x.by[0]); if (!c || c.o.length !== x.by[1].length) no(`${w} ${x.by[0]} 的回應對不上選項`); }
      if (x.who) line(w, `${x.who} ${x.c}`); if (x.say) [].concat(x.say).forEach(l => l.split('<br>').forEach((t, i) => line(w, i ? '* ' + t : t))); if (x.card) { if (!EV[x.card]) no(`${w} 沒有證據卡 ${x.card}`); cards.add(x.card); }
      if (x.pic) art(w, x.pic); if (x.reel && x.reel !== 'OPEN') no(`${w} 沒有這段過場 ${x.reel}`);
      if (x.do && !new RegExp(`^  ${x.do}: (t|\\(t, card\\)) =>`, 'm').test(ops)) no(`${w} 沒有動手操作 ${x.do}`); if (x.view && !views.includes(`  ${x.view}: `)) no(`${w} 沒有這張圖 ${x.view}`); if (x.ev) { if (!EV[x.ev]) no(`${w} 沒有證據卡 ${x.ev}`); cards.add(x.ev); }
      for (const q of [x.q, ...(x.proof || []).flat()].filter(Boolean)) { used.add(q); const it = ITEMS[q]; if (!it) { no(`${w} 沒有題目 ${q}`); continue; } if (!it.why && !['tune', 'forge', 'example'].includes(it.type)) no(`${q} 沒有說明`); if (it.fig && !views.includes(`  ${it.fig}: `)) no(`${q} 沒有這張圖 ${it.fig}`);
        if (it.type === 'close') { const have = it.good.filter(g => cards.has(g)); if (have.length < it.need) no(`${q} 走到這裡還拿不到足夠的證據卡`); it.opts.forEach((_, i) => { if (i !== it.ans) line(`${q}.bad${i}`, it.bad[i] || ''); }); line(q + '.badEv', it.badEv); if (it.good.length === it.ev.length) no(`${q} 每張證據卡都對，等於沒問`); } }
      if (x.by && x.o && !['wash', 'side', 'ask'].includes(x.by[0])) { const it = ITEMS[x.by[0]]; if (!it) no(`${w} 沒有賭注 ${x.by[0]}`); else if (it.opts.length !== x.by[1].length || x.by[1].some(i => !x.o[i])) no(`${w} 賭注的回應對不上選項`); }
      if (x.by && x.o) x.o.forEach(o => all(w, o)); if (x.c) x.o.forEach(o => { if (len(o[0]) > 25) no(`${w} 選項太長`); all(w, o[1]); }); for (const k of ['each', 'ok', 'no', 'first', 'again', 'sign']) all(`${w}.${k}`, x[k]); if (x.proof && (x.proof.length !== 2 || x.proof.some(p => p.length !== 2))) no(`${w} 證明題要兩組，每組兩題`); }); }
  for (const [k, c] of Object.entries(CHAP)) { if (c.next && !CHAP[c.next]) no(`${k} 下一章不存在`); if (c.bet && (!ITEMS[c.bet] || !c.s.some(i => SCENES[i]?.s.some(x => x.q === c.bet)))) no(`${k} 的賭注沒有出現在這一章`); }
  for (const id of Object.keys(SCENES)) if (!order.includes(id)) no(`${id} 沒有章節用到`); for (const q of Object.keys(ITEMS)) if (!used.has(q)) no(`${q} 沒有被劇本用到`); for (const n of Object.keys(EV)) if (!cards.has(+n)) no(`證據卡 ${n} 拿不到`); }
// 案件本的圖解：一行 25 字內、圖上的編號和步驟一樣多、圖找得到或還在提示詞清單裡
{ const { GUIDE } = require('../guide.js'), g = fs.readFileSync(path.join(__dirname, '../guide.js'), 'utf8'), md = fs.readFileSync(path.join(__dirname, '../assets-gemini-guide.md'), 'utf8'), figs = { tool: 8, build: 7, flow: 10 };
  for (const P of GUIDE) { if (P.fig && P.s.length !== figs[P.fig]) no(`圖解「${P.k}」步驟 ${P.s.length} 個，圖上 ${figs[P.fig]} 個`);
    for (const x of P.s) for (const t of [x.a, ...x.l, ...(x.pre || []), ...(x.more || []), ...(P.i || [])].filter(Boolean)) if (len(t) > 25 || /—|–|他(?!們)|她/.test(t)) no(`圖解「${P.k}」文字太長或用字不對：${t}`);
    for (const n of [P.pic, ...P.s.map(x => x.pic)].filter(Boolean)) if (!fs.existsSync(path.join(__dirname, `../img/${n}.webp`)) && !md.includes('`' + n + '`')) no(`圖解「${P.k}」找不到圖 ${n}`); } }
console.log(bad ? `${bad} 項要改` : `✓ ${Object.keys(ITEMS).length} 題全部通過`); process.exit(bad ? 1 : 0);
