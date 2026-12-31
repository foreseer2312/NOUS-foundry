/* 我的晶片：規則與文字。只有計算，不碰畫面；瀏覽器和測試共用同一份。
   每個判斷回傳 { ok, say, hints, redo }：say 是看到什麼、會怎樣；hints 三層，越後面越明白；redo 表示這一道要從頭來。
   算式沿用九站現有的實驗，常數是教學值，不是真實機台的規格。 */
(function (root) {
const HP = [62.3, 42.9, 12.3], MACH = ['乾式曝光機', '浸潤式曝光機', 'EUV 曝光機'], PKG = ['塑膠封裝', '底部填膠', '加風扇散熱'];
/* 大小、速度、溫度、用電、成本：和九站同一套算式 */
const sim = (x, Ta) => {
  const vt = .3, n = x.size * 1e8, A = Math.max(1, x.size * (x.hp / 12.3) ** 2), L = Math.sqrt(A), th = [40, 9, x.vac ? 9 : .8][x.pkg];
  const fmax = 7.5 * (x.V - vt) * (12.3 / x.hp) ** .25, Pd = n * .004 * x.f * 1e9 * .5e-15 * (x.hp / 42.9) * x.V ** 2, leak = T => n * x.V * 1e-7 * 10 ** (-vt / (59.5e-3 * (T + 273) / 300 / .95));
  let T = Ta, run = false, P = 0; for (let i = 0; i < 300; i++) { P = Pd + leak(T); const t = Ta + th * P; if (t > 200) { run = true; T = t; break; } if (Math.abs(t - T) < 1e-4) break; T = t; }
  const Y = Math.exp(-.15 * A / 100), wc = x.hp > 60 ? 1 : x.hp > 40 ? 2 : 8, mask = x.hp > 60 ? .005 : x.hp > 40 ? .01 : .05;
  return { A, L, fmax, P, T, run, Y, cost: 100 * wc * 1.3 / (63000 / A * Y) + [.02, .3, 3][x.pkg] + [0, .02, .06][x.test] + mask * (x.few || 1) };
};
const cool = (r, t) => !r.run && r.T <= t;
/* 五種用途。x 是設計圖上已經定好的；ok 是裝上去以後過不過得了 */
const USES = {
  fly: { name: '飛天電動車', year: '2036 年，樓頂停機坪', job: '一瞬間穩住機身', need: ['晶片的位置很小', '曬一整天也不能壞', '冷熱都要撐得住'], wait: { who: '救難隊的阿凱', say: '山上風很大，有人受傷在等。', mail: ['起飛的時候，風很大。', '機身晃一下就穩了，傷患平安下山。'] }, who: ['pack', 'test'], x: { size: 40, f: 1.5, V: .6 }, Ta: 60, tc: 1, ok: (x, r) => x.pkg < 2 && cool(r, 125) && x.test === 2,
    done: '機身晃了一下，馬上穩住。', scene: { any: '停機坪上，機身只留了一小格給晶片。', pack: '夏天的停機坪，地面曬得很燙。', test: '早上在地面曬，下午飛到冷空氣裡。' } },
  robot: { name: 'AI 機器人', year: '2036 年，養護中心', job: '看見就馬上反應', need: ['要想得很快', '陪一整天不能發燙', '電池要撐到下班'], wait: { who: '養護中心的陳奶奶', say: '我起床的時候，常常站不穩。', mail: ['今天早上，我又晃了一下。', '它馬上扶住我，摸起來也不燙。'] }, who: ['digital', 'pack'], x: { size: 160, f: 3, V: .8 }, Ta: 35, tc: 0, ok: (x, r) => cool(r, 95) && r.P <= 24,
    done: '長輩晃了一下，它穩穩扶住。', scene: { any: '長輩快跌倒了，機器人要馬上扶住。<br>這顆的電晶體，是五種裡最多的。', pack: '養護中心的機器人，走了一下午。<br>它胸口摸起來很燙。', test: '機器人每天都要陪在長輩身邊。' } },
  moon: { name: '月球探測車', year: '2036 年，月球', job: '自己看路、避開大石頭', need: ['沒有空氣也要散熱', '只做兩百顆', '白天很熱，晚上很冷'], wait: { who: '探測車隊的小宇', say: '車子在月球，我在地球踩煞車。<br>訊號一來一回，要兩秒多。', mail: ['前面突然有一塊大石頭。', '我還沒看到畫面，它就自己繞開了。'] }, who: ['device', 'test'], x: { size: 20, f: 1.5, V: .6, vac: 1, few: 200 }, Ta: 60, tc: 1, ok: (x, r) => cool(r, 105) && r.cost <= 6 && x.test === 2,
    done: '車子自己繞過了一塊大石頭。', scene: { any: '前面有大石頭，車子得自己繞過去。', cost: '探測車很少，晶片只要兩百顆。', pack: '月球上很安靜，連一點風都沒有。', test: '月球白天超過一百度，晚上零下一百多度。' } },
  brain: { name: '腦機介面', year: '2036 年，復健病房', job: '用念頭打出第一句話', need: ['只能用一點點電', '要放進頭骨下面', '一點都不能燙'], wait: { who: '復健病房的林老師', say: '用眼睛選字，一個一個慢慢選：<br>「我想跟女兒說話。」', mail: ['今天，我用想的，打出一句話。', '女兒看著螢幕，看了很久。'] }, who: ['analog', 'pack'], x: { size: 2, f: 1.5, V: .6 }, Ta: 37, tc: 0, ok: (x, r) => x.pkg < 2 && r.T - 37 <= 2 && r.P <= .07,
    done: '螢幕上，病人打出了第一句話。', scene: { any: '晶片貼著大腦，只能熱一點點。', pack: '頭骨下面，只有薄薄一層空間。', test: '開刀不容易，壞的不能放進去。' } },
  plant: { name: '盆栽感測器', year: '2036 年，山坡上的茶園', job: '讓茶樹說「我渴了」', need: ['一點點電就能動', '要很便宜', '每一株都要放一顆'], wait: { who: '山坡上的茶農阿坤', say: '茶園太大了，我走不完。<br>到底是哪一株渴了？', mail: ['今天早上，手機跳出一句話。', '第三排那一株說，它渴了。'] }, who: ['device', 'litho'], x: { size: .2, f: .5, V: .6 }, Ta: 40, tc: 0, cheap: 1, ok: (x, r) => r.P <= .035 && r.cost <= .065,
    done: '一株茶樹傳來訊息：我渴了。', scene: { any: '整座茶園，每一株都要放一顆。', test: '茶農一次要買一萬顆。' } },
};
const SN = { mat: '材料', digital: '數位設計', analog: '類比設計', device: '元件', litho: '微影', integ: '製程整合', equip: '設備', pack: '封裝', test: '測試' };
/* 八道。st 是哪一站的工作；real 是真的工廠怎麼做 */
const STEPS = [
  { id: 'film', name: '鍍膜', st: 'equip', what: '在晶圓上鋪一層薄膜，等一下要刻成線路。', real: ['真的機台把氣體送進密閉的爐子。', '氣體在晶圓表面反應，長出一層膜。', '這是常見的一種做法。按住噴，只是比喻。', '太薄，有的會再鍍一次；太厚，有的會磨薄。'] },
  { id: 'coat', name: '塗光阻', st: 'litho', what: '光阻碰到光會變。圖案就印在它上面。', real: ['光阻滴在正中間，晶圓高速旋轉。', '轉得越快，甩得越薄。', '塗好還要烘烤，這裡省略了。', 'EUV 用的光阻特別薄，只有 20 到 50 奈米。'] },
  { id: 'expo', name: '曝光', st: 'litho', what: '用光把光罩上的圖案，印到光阻上。', real: ['每一層都要和下面那層對準。', '這裡差 5 奈米算過，先進的要更準。', '真的是機台自己量記號、自己對準。', '5 奈米製程，EUV 用在十層以上，其他用別台。', '線變細會變快，只是近年快得不多。'] },
  { id: 'dev', name: '顯影', st: 'litho', what: '倒上顯影液。這種光阻，照到光就會洗掉。', real: ['這一道做壞了，還可以洗掉重來。', '所以工廠會在這裡先檢查。', '也有相反的光阻，沒照到光的才會洗掉。'] },
  { id: 'etch', name: '蝕刻', st: 'integ', what: '沒有光阻蓋住的地方，往下挖。', real: ['電漿裡的氣體會吃膜。離子往下撞，才挖得直。', '挖錯就回不來了，這一片只能報廢。'] },
  { id: 'clean', name: '清洗', st: 'mat', what: '光阻用完了，要去掉，再把晶圓洗乾淨。', real: ['工廠裡，一片晶圓要洗很多次。', '洗的水比喝的水乾淨很多。'] },
  { id: 'test', name: '測試', st: 'test', what: '探針碰到接點，亮綠燈就是好的。', real: ['還沒切開，就先一顆一顆量。', '壞的不必包，省下封裝的錢。', '以前在壞的上面點墨水，現在記在電腦裡。', '有的便宜晶片只量一個溫度，冷測熱測都更貴。', '上太空的晶片，還要能抗輻射。'] },
  { id: 'pack', name: '封裝', st: 'pack', what: '切開，挑一顆好的，包起來裝上去。', real: ['晶片太脆，要有外殼保護。', '外殼還要把電接出來、把熱送出去。', '包好以後，還要再測一次。'] },
];
const yes = (say, x) => ({ ok: true, say, hints: [], ...x }), no = (say, hints, x) => ({ ok: false, say, hints, ...x });

/* ── 1 到 6：跑完一層 ── */
const film = t => t < 90 ? no('膜太薄。等一下一挖就破。', ['像油漆只刷了半層，底色還看得到。', '不用重來，再噴一點就好。', '噴到 90 到 110 之間，再放開。']) : t > 110 ? no('膜太厚。等一下挖不到底。', ['像蛋糕奶油塗太厚，刀子切不到盤子。', '早一點放開。', '數字到 90 到 110 之間，就放開。'], { redo: 1 }) : yes('厚度剛好，整片都鋪滿了。');
const thick = rpm => 100 * Math.sqrt(3000 / rpm);
const RPM = [2400, 3800];   // 滑桿上綠色的範圍，厚度約 88 到 112
const coat = rpm => { const t = thick(rpm); return t > 112 ? no('光阻太厚，光照不到底。', ['像轉盤上的水，轉太慢就甩不開。', '轉快一點，會變薄。', '轉速調到綠色那一段，3000 左右。'], { redo: 1 }) : t < 88 ? no('光阻太薄，蝕刻時撐不住。', ['像轉盤上的水，轉太快就甩光了。', '轉慢一點，會變厚。', '轉速調到綠色那一段，3000 左右。'], { redo: 1 }) : yes('薄薄一層，整片一樣厚。'); };
const all = (u, h, p, t) => { const U = USES[u], x = { ...U.x, hp: HP[h], pkg: p, test: t }, r = sim(x, U.Ta); return { x, r, make: r.A <= 858 && r.fmax >= x.f && (p > 0 || r.L <= 11.7), fit: U.ok(x, r) }; };
const works = (u, h, p, t) => { const a = all(u, h, p, t); return a.make && a.fit; };
const can = (u, h) => [0, 1, 2].some(p => [1, 2].some(t => works(u, h, p, t)));
const machine = (u, h) => { if (can(u, h)) return yes(`${MACH[h]}，印得出來，也用得起。`, { A: all(u, h, 1, 1).r.A });
  const U = USES[u], { r, x } = all(u, h, 1, U.tc ? 2 : 1), S = U.scene, good = MACH[[0, 1, 2].find(i => can(u, i))], last = `改用${good}。`;
  if (r.A > 858) return no('印不下。晶片比機台一次能印的還大。', [S.any, '線印得越細，晶片就越小。', last]);
  if (r.fmax < x.f && u !== 'brain') return no('線太粗，電晶體跟不上這個速度。', [S.any, '線越細，電晶體開關越快。', last]);
  if (r.P > .07 && u === 'brain') return no('線太粗，用電太多，晶片會變熱。', [S.any, '線越細，每次開關越省電。', last]);
  return no('印得出來，可是分到的錢太貴了。', [S.cost || S.any, '最先進的機台，光罩也最貴。', last]); };
/* 這顆最細的線要到幾奈米：能用的機台裡，線最粗的那一台 */
const fine = u => Math.round(HP[[0, 1, 2].find(h => can(u, h))]);
/* 差幾奈米。畫面和判斷用同一個整數 */
const gap = (dx, dy) => Math.round(Math.hypot(dx, dy));
const align = (dx, dy) => gap(dx, dy) <= 5 ? yes('對準了，圖案印上去了。') : no('沒對準。線會接到旁邊那一條。<br>光阻幫你洗掉重塗了，再推一次。', ['像拼圖差了一格，看起來有放，其實沒接上。', '看十字，讓兩個疊在一起。', '用方向鍵慢慢推，推到差 5 以內。']);
const dev = s => s < 45 ? no('太早停。底下還有光阻沒洗掉。', ['像洗碗洗到一半，碗底還黏黏的。', '不用重來，接著洗就好。', '洗到 45 到 75 秒之間，再喊停。']) : s > 75 ? no('洗太久。線變得很細，一乾就容易倒。', ['像沙堡被海浪沖太久。', '早一點喊停。這一道還能重來。', '45 到 75 秒之間，就喊停。'], { redo: 1 }) : yes('圖案出來了，邊緣很清楚。');
const etch = (way, d) => way === 'wet' ? no('藥水往旁邊也吃，線斷了。', ['像水滲進沙子，會往四面八方跑。', '要一個只往下挖的方法。', '改用電漿。'], { redo: 1 }) : d < 100 ? no('沒挖到底，線和線還黏在一起。', ['像餅乾模沒壓到底，拿起來還連著。', '膜的厚度是 100，再挖深一點。', '深度調到 100 到 120。'], { redo: 1 }) : d > 120 ? no('挖過頭，傷到下面的矽了。', ['像餅乾模壓太用力，桌子也刮到了。', '膜的厚度是 100，挖淺一點。', '深度調到 100 到 120。'], { redo: 1 }) : yes('挖得很直，剛好到底。');
/* 清洗的順序；bad 是搶先做這一步會看到什麼 */
const CLEAN = [
  { id: 'ash', name: '用電漿燒掉光阻' },
  { id: 'wash', name: '用藥水洗掉碎屑', bad: '光阻還在，藥水碰不到下面。' },
  { id: 'rinse', name: '用純水沖乾淨', bad: '髒東西還黏著，水沖不掉。' },
  { id: 'dry', name: '高速甩乾', bad: '還沒洗好就甩乾，髒東西留在上面。' },
];
const clean = (did, id) => { const w = CLEAN[did.length], c = CLEAN.find(x => x.id === id); return w.id === id ? yes(did.length === 3 ? '乾乾淨淨，線路留下來了。' : '') : no(c.bad, ['像洗頭，還沒沖就吹乾。', `最上面蓋著的，是${['光阻', '碎屑', '藥水', '水'][did.length]}。`, `現在該${w.name}。`]); };

/* ── 7 測試：九顆，常溫、低溫、高溫量到的不一樣 ── */
const dies = Array.from({ length: 9 }, (_, i) => ({ room: ![1, 6].includes(i), cold: ![1, 6, 5].includes(i), hot: ![1, 6, 3].includes(i) }));
const sort = (u, did, n) => { const U = USES[u], S = U.scene, both = did.includes('cold') && did.includes('hot');
  if (n < 9) return no(`還有 ${9 - n} 顆沒量到。`, ['探針碰過，才知道是好是壞。', '灰色的，就是還沒量到的。', '用手指按住，拖過每一顆。']);
  if (U.tc && !both) return no('常溫是好的，換個溫度就壞了。', [S.test, '用的地方有冷有熱，就要先量過。', '冷的、熱的，都各量一輪。']);
  if (U.cheap && (did.includes('cold') || did.includes('hot'))) return no('多測了溫度，一顆就變太貴。', [S.test, '茶園沒有很冷，也沒有很燙。', '常溫量一輪就夠了。'], { redo: 1 });
  return yes('好的留下，壞的記下來了。'); };

/* ── 8 封裝 ── */
const pack = (u, h, did, p) => { const t = USES[u].tc || (did.includes('cold') && did.includes('hot')) ? 2 : 1; if (works(u, h, p, t)) return yes(USES[u].done);
  const U = USES[u], S = U.scene, { r } = all(u, h, p, t), last = `改用${PKG[[0, 1, 2].find(i => works(u, h, i, t))]}。`, sc = S.pack || S.any;
  if (p === 2 && u === 'moon') return no('風扇在轉，卻吹不出風，帶不走熱。', [sc, '沒有空氣，熱多半得從底下傳走。', last]);
  if (p === 2 && u === 'fly') return no('加了風扇太高，機身那一格塞不下。', [sc, '不靠風扇，熱也能往板子走。', last]);
  if (p === 2 && u === 'brain') return no('風扇太高，放不進頭骨下面。', [sc, '這顆用電很少，不必靠風扇。', last]);
  if (p === 0 && u === 'brain') return no('熱散得太慢，會燙到旁邊的大腦。', [S.any, '多熱超過兩度，腦就可能受傷。', last]);
  if (p === 0 && r.L > 11.7) return no('一冷一熱，角落的接點裂了。', [sc, '大晶片和板子，脹得不一樣多。', last]);
  if (r.run || r.T > 95) return no('裝上去越來越燙，自己關掉了。', [sc, '熱要有地方走，而且要走得夠快。', last]);
  return no('包得太講究，一顆就變太貴。', [sc, '這顆不燙也不大，不必包得很講究。', last]); };

/* ── 換我設計 ── 五樣自己調，和八道同一套算式。工作量 ＝ 電晶體數量 × 速度，要到這個用途原本的量。
   top 是撐得住的上限：T 溫度、W 用電、cost 成本；flat 表示放不下風扇。say 只說發生什麼，tip 只講原理 */
const TOP = { fly: { T: 125, flat: '加了風扇太高，機身那一格塞不下。' }, robot: { T: 95, W: 24, watt: '電池撐不到下班。' }, moon: { T: 105, cost: 6, flat: '風扇在轉，卻吹不出風，帶不走熱。', dear: '超過預算，做不出兩百顆。' }, brain: { T: 39, W: .07, flat: '風扇太高，放不進頭骨下面。', hot: '太熱了，會傷到旁邊的大腦。', watt: '太耗電，電池很快就空了。' }, plant: { T: 125, W: .035, cost: .065, watt: '太耗電，一下就沒電了。', dear: '一顆太貴，茶農買不起一萬顆。' } };
const TIP = { print: '線越細，同樣多的電晶體，佔的地方越小。', speed: '電壓高，電晶體開關就快。線細也會快一些。', work: '電晶體多，或是跑得快，做完的事就多。', edge: '晶片越大，和板子脹得差越多。<br>接點要有東西托著。', tall: '不靠風扇，熱也能往板子走。', hot: '電壓低，熱會少很多。<br>熱也要有路可以走。', watt: '電壓低一點，每次開關省很多電。<br>用不到的電晶體，也會偷偷漏電。', cost: '晶片越小，一片切得越多顆。<br>機台和外殼越高級，也越貴。' };
const r4 = x => +x.toFixed(4), steps = (a, b, d) => Array.from({ length: Math.round((b - a) / d) + 1 }, (_, i) => r4(a + i * d));
const KNOB = u => ({ size: [.25, .5, .75, 1, 1.25, 1.5, 2, 2.5, 3, 4].map(k => r4(USES[u].x.size * k)), f: steps(.25, 4, .25), V: steps(.4, 1, .05) });
/* 第一版：什麼都多一點，所以撐不住 */
const START = u => ({ size: r4(USES[u].x.size * 2), f: USES[u].x.f * 2 > 4 ? 4 : USES[u].x.f * 2, V: .9, h: 1, p: 0 });
const design = (u, d) => { const U = USES[u], t = TOP[u], b = U.x, r = sim({ ...b, size: d.size, f: d.f, V: d.V, hp: HP[d.h], pkg: d.p, test: U.tc ? 2 : 1 }, U.Ta), done = Math.round(d.size * d.f / (b.size * b.f) * 100), T = +r.T.toFixed(1), [W, cost] = [r.P, r.cost].map(x => +x.toPrecision(2));   // 判斷用畫面上看得到的數字
  const why = r.A > 858 ? 'print' : r.fmax < d.f ? 'speed' : done < 100 ? 'work' : d.p === 0 && r.L > 11.7 ? 'edge' : d.p === 2 && t.flat ? 'tall' : r.run || T > t.T ? 'hot' : t.W && W > t.W ? 'watt' : t.cost && cost > t.cost ? 'cost' : '';
  const say = { print: '印不下，比機台一次能印的還大。', speed: '跑不到這個速度，算到一半就出錯。', work: '工作只做完一部分，來不及。', edge: '一冷一熱，角落的接點裂了。', tall: t.flat, hot: r.run ? '越來越燙，自己關掉了。' : t.hot || '太熱了，撐不住。', watt: t.watt, cost: t.dear, '': U.done }[why];
  return { ok: !why, why, say, tip: TIP[why] || '', done, mm: Math.sqrt(r.A), T, W, cost, run: r.run }; };

/* 做完以後 */
const result = (u, h, did, p) => { const { r } = all(u, h, p, did.includes('cold') && did.includes('hot') ? 2 : 1); return { mm: Math.sqrt(r.A), T: Math.round(r.T), W: r.P, n: Math.floor(63000 / r.A) }; };
/* 推薦先走的兩站：自己還想再做的那一道，加上這顆晶片最需要的人 */
const road = (u, id) => { const s = STEPS.find(x => x.id === id), b = USES[u].who.find(k => k !== s.st); return [{ k: s.st, why: `你說「${s.name}」還想再做，這站最接近。` }, { k: b, why: `${USES[u].name}很需要做${SN[b]}的人。` }]; };
/* 十年後的信：等晶片的人寫來的，人物是編的。m 是重做最多的那一道；舊晶片沒有記，就不提 */
const most = miss => Object.keys(miss || {}).filter(k => miss[k] > 0).sort((a, b) => miss[b] - miss[a])[0] || '';
const letter = x => { const [a, b] = USES[x.u].wait.mail; return [a, b, ...(x.m === undefined ? [] : [x.m ? `聽說「${STEPS.find(s => s.id === x.m).name}」那一道，你重做過。` : '聽說八道製程，你都一次做好。']), `謝謝你做了「${x.name}」。`]; };
const API = { most, letter, HP, MACH, PKG, USES, STEPS, SN, CLEAN, dies, film, thick, RPM, coat, machine, fine, gap, align, dev, etch, clean, sort, pack, TOP, KNOB, START, design, result, road };
if (typeof module !== 'undefined') module.exports = API; else root.CHIP = API;
})(this);
