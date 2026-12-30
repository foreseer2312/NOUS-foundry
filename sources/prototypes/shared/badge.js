/* 兩館共用的徽章：圓＝能力（外環一段是一件證明過的事）、六角＝謎、菱形＝兩館都證明過、金＝隔週還會、星芒＝極限挑戰、虛線＝還沒。
   全部從護照紀錄算（NOUS_PROOF）；這裡只管畫。各館只換顏色和中間的圖。名稱與句子在 catalog.data.js。 */
(function (root) {
const PR = root.NOUS_PROOF, LM = root.NOUS_LEARNER;
/* 圖案畫在 200 × 200 的中間，白線。鍵：u＋館的單元代號、案子代號 */
const ART = {
  'semi.u1': ['#8a5a2b', '<path d="M100 58l36 21v42l-36 21-36-21V79Z"/><path d="M64 79l36 21 36-21M100 100v42"/>'],
  'semi.u2': ['#2f6fb3', '<path d="M58 120V82h22v38h20V82h22v38h20V82"/>'],
  'semi.u3': ['#7a55c7', '<path d="M56 100c8-40 22-40 30 0s22 40 30 0 20-38 28-8"/>'],
  'semi.u4': ['#a33f63', '<path d="M58 128h26v-22h32v22h26M80 90h40M100 90V62"/>'],
  'semi.u5': ['#23819c', '<path d="M74 58h52M80 62l16 46M120 62l-16 46"/><path d="M66 132h14M93 132h14M120 132h14" stroke-width="13" stroke-linecap="butt"/>'],
  'semi.u6': ['#14776b', '<path d="M100 60l42 20-42 20-42-20ZM58 100l42 20 42-20M58 120l42 20 42-20"/>'],
  'semi.u7': ['#4b5a70', '<circle cx="100" cy="102" r="40"/><path d="M100 102l20-22M72 122h0M128 122h0"/><circle cx="100" cy="102" r="5" fill="#fff"/>'],
  'semi.u8': ['#b8432b', '<rect x="66" y="74" width="68" height="34" rx="4"/><path d="M56 122h88"/><path d="M76 115h0M92 115h0M108 115h0M124 115h0" stroke-width="13"/>'],
  'semi.u9': ['#3f7d3a', '<path d="M64 134h72V100H64ZM100 58v30M90 80l10 14 10-14"/><path d="M84 117l10 9 20-18" stroke-width="7"/>'],
  'semi.case1': ['#1b2342', '<path d="M62 70v60M78 70v60M94 70v60" stroke-width="9"/><path d="M112 70v60M126 70v60M140 70v60" stroke-width="5" opacity=".45"/><circle cx="127" cy="100" r="10" fill="#f0a83a" stroke="none"/>'],
  'semi.case2': ['#8a5a2b', '<path d="M56 134q22-46 44-46t44 46Z"/><path d="M100 88V60M88 70l12-12 12 12"/><path d="M84 120h0M100 108h0M116 122h0" stroke-width="10"/>'],
  'semi.case3': ['#a33a22', '<circle cx="100" cy="100" r="42"/><path d="M100 74v26h22"/><path d="M62 146q6-8 0-16M100 160q6-8 0-14M138 146q6-8 0-16" stroke-width="6" stroke="#f0a83a"/>'],
  /* 量子館：用真零件，不用貓 */
  'qc.u1': ['#7a4b9a', '<circle cx="100" cy="100" r="42"/><path d="M100 58v84M58 100h84" stroke-width="4" opacity=".6"/><path d="M100 100l24-30"/><circle cx="124" cy="70" r="6" fill="#fff"/>'],
  'qc.u2': ['#2c7f8c', '<path d="M56 100q11-40 22 0t22 0 22 0 22 0"/>'],
  'qc.u3': ['#8c4a2c', '<rect x="54" y="78" width="36" height="44" rx="4"/><rect x="110" y="78" width="36" height="44" rx="4"/><path d="M90 92l20 16M90 108l20-16"/>'],
  'qc.u4': ['#2f5f9a', '<path d="M62 66h76M70 90h60M78 114h44M88 138h24"/><path d="M100 58v84" stroke-width="4"/>'],
  'qc.u5': ['#a9602a', '<path d="M100 52v20M100 128v20"/><rect x="80" y="72" width="40" height="56" rx="6"/><path d="M92 86v28M108 92v16"/>'],
  'qc.u6': ['#6a6f2a', '<path d="M60 60v80h84"/><path d="M66 66q14 58 74 66"/>'],
  'qc.u7': ['#14776b', '<circle cx="68" cy="124" r="11"/><circle cx="100" cy="76" r="11"/><circle cx="132" cy="124" r="11"/><path d="M75 114l18-28M125 114l-18-28M80 124h40"/>'],
  'qc.u8': ['#5b6b2f', '<path d="M56 80h88M56 124h88M100 80v44"/><circle cx="100" cy="80" r="8" fill="#fff"/><circle cx="100" cy="124" r="14"/>'],
  'qc.u9': ['#a33f63', '<path d="M66 134v-22M88 134v-22M110 134V62M132 134v-22" stroke-width="12" stroke-linecap="butt"/>'],
  'qc.c0': ['#5a3b1e', '<path d="M62 82h76v54H62Z"/><path d="M62 82l-12-16M138 82l12-16M62 82l14-20h48l14 20"/>'],
  'qc.c1': ['#2f5f9a', '<path d="M60 64h22v20h22v20h22v20h20"/><path d="M136 140l12-14"/>'],
  'qc.c2': ['#a9602a', '<path d="M100 50v14M100 92v10M100 130v14"/><rect x="82" y="64" width="36" height="28" rx="5"/><rect x="82" y="102" width="36" height="28" rx="5"/>'],
  'qc.c3': ['#2c7f8c', '<circle cx="100" cy="100" r="38"/><path d="M100 100V72"/><path d="M100 50v8M150 100h-8M50 100h8"/>'],
  'qc.c4': ['#6a6f2a', '<circle cx="100" cy="106" r="36"/><path d="M100 106V84M90 58h20M100 58v12"/>'],
  'qc.c5': ['#14776b', '<circle cx="64" cy="100" r="12"/><circle cx="100" cy="100" r="12"/><circle cx="136" cy="100" r="12"/><path d="M82 72v-8M118 72v-8" stroke-width="12"/>'],
  'qc.c6': ['#a33f63', '<path d="M60 62h34v34H60ZM106 62h34v34h-34ZM60 108h34v34H60ZM106 108h34v34h-34Z"/><circle cx="77" cy="125" r="6" fill="#fff"/>'],
};
const g = (x, a = '') => `<g fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" ${a}>${x}</g>`;
const svg = (x, t) => `<svg viewBox="-14 -14 228 228" role="img" aria-label="${t}">${x}</svg>`;
const arc = (n, i, r) => { const gap = n > 1 ? 7 : 0, at = d => [100 + r * Math.cos((d - 90) * Math.PI / 180), 100 + r * Math.sin((d - 90) * Math.PI / 180)].map(v => v.toFixed(1)).join(' '), a = i * 360 / n + gap / 2, b = (i + 1) * 360 / n - gap / 2; return n === 1 ? `M100 ${100 - r}A${r} ${r} 0 1 1 99.9 ${100 - r}` : `M${at(a)}A${r} ${r} 0 ${b - a > 180 ? 1 : 0} 1 ${at(b)}`; };
const PLAIN = ['#5a6472', '<circle cx="100" cy="100" r="24"/>'];   // 還沒畫圖案的
/* 圓章。segs：每一段 none、on、gold */
const round = (key, segs, name, neu = -1) => { const [c, i] = ART[key] || PLAIN, n = segs.filter(x => x !== 'none').length, full = n === segs.length;
  return svg(`<circle cx="100" cy="100" r="96" fill="${full ? '#fff6dc' : '#f3ede0'}" stroke="${full ? '#a87a1c' : '#cfc4ae'}" stroke-width="3"/>${segs.map((v, k) => `<path d="${arc(segs.length, k, 82)}" fill="none" stroke="${v === 'gold' ? '#d99a1c' : v === 'on' ? c : '#ddd2bc'}" stroke-width="${v === 'gold' ? 17 : 14}"${v === 'none' ? ' stroke-dasharray="3 8"' : ''}${k === neu ? ' class="neu"' : ''}/>`).join('')}<circle cx="100" cy="100" r="64" fill="${n ? c : '#d8cdb6'}"/>${g(i, 'transform="translate(100 100) scale(.92) translate(-100 -100)"')}`, `${name}，${segs.length} 段亮了 ${n} 段`); };
const HEX = 'M100 6l82 47v94l-82 47-82-47V53Z', IN = 'M100 20l70 40v80l-70 40-70-40V60Z';
const STAR = Array.from({ length: 12 }, (_, i) => { const a = i * 30 * Math.PI / 180; return `M${(100 + 98 * Math.cos(a)).toFixed(1)} ${(100 + 98 * Math.sin(a)).toFixed(1)}L${(100 + 112 * Math.cos(a)).toFixed(1)} ${(100 + 112 * Math.sin(a)).toFixed(1)}`; }).join('');
/* 六角章。st：none、on、gold；star：這一章的極限挑戰過了 */
const hex = (key, st, name, star) => { const [c, i] = ART[key] || PLAIN, on = st !== 'none', rim = st === 'gold' ? '#d99a1c' : on ? '#a87a1c' : '#cfc4ae';
  return svg(`${star ? `<path d="${STAR}" stroke="#d99a1c" stroke-width="6" stroke-linecap="round"/>` : ''}<path d="${HEX}" fill="${on ? '#fff6dc' : '#f3ede0'}" stroke="${rim}" stroke-width="${st === 'gold' ? 10 : 4}" stroke-linejoin="round" ${on ? '' : 'stroke-dasharray="9 7"'}/><path d="${IN}" fill="${on ? c : '#d8cdb6'}"/>${g(i)}`, `${name}，${on ? '拿到了' : '還沒'}${star ? '，極限挑戰過關' : ''}`); };
const diamond = name => svg(`<path d="M100 8l88 92-88 92L12 100Z" fill="#fff6dc" stroke="#a87a1c" stroke-width="4"/><path d="M100 26l72 74-72 74-72-74Z" fill="#33445c"/>${g('<path d="M72 100a18 18 0 1 0 36 0 18 18 0 1 0-36 0M92 100a18 18 0 1 0 36 0 18 18 0 1 0-36 0"/>')}`, name);

/* ── 從紀錄算 ── */
const setSt = (set, led) => { const h = PR.held(led, set); return !h ? 'none' : h.gold ? 'gold' : 'on'; };
const starred = (set, chals, led) => chals.some(c => c.star === set.id && PR.chal(led, c, new Date(), false).st === 'done');
const unitKey = set => `${set.id.split('.')[0]}.u${+set.slots[0].lp.split('-').pop().slice(0, 2)}`;   // 沒有自己圖案的那一組（加班篇的委託）：用它單元的
const setHex = (set, led, chals = []) => hex(ART[set.id] ? set.id : unitKey(set), setSt(set, led), set.name, starred(set, chals, led));
const unitRound = (u, led) => round(u.id, u.lps.map(x => PR.seg(led, x.lp)), u.name);
/* 兩館都證明過：兩館各有一組有證明，而且那兩組都守得住（沒學過的人兩題都對 ≤35%） */
const both = (sk, sets, led) => { const hit = h => sets.find(s => s.hall === h && s.slots.some(x => sk.lp.includes(x.lp)) && PR.held(led, s)?.share), a = hit('semi'), b = hit('quantum'); return a && b ? [a, b].map(s => s.slots.find(x => sk.lp.includes(x.lp)).can) : null; };
root.NOUS_BADGE = { both, round, hex, diamond, setHex, unitRound, setSt };
})(this);
