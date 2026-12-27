// 序章 V4 的場景與角色：用 SVG 畫，經水彩濾鏡輸出成 webp。每張圖都是可替換的插槽：換上同檔名的 Gemini 圖即可。
// 用法：node art.js [名稱…]
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const OUT = path.join(__dirname, '..', 'img'), TMP = path.join(__dirname, 'png'); fs.mkdirSync(TMP, { recursive: true });
const INK = '#2b2f3a';
const L = (d, w = 3, c = INK, o = 1) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" opacity="${o}"/>`;
const F = (d, f, o = 1) => `<path d="${d}" fill="${f}" opacity="${o}"/>`;
const S = (d, f, w = 3, c = INK) => `<path d="${d}" fill="${f}" stroke="${c}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"/>`;
const R = (x, y, w, h, f, r = 4, sw = 3, c = INK) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" stroke="${c}" stroke-width="${sw}"/>`;
const E = (cx, cy, rx, ry, f, sw = 3, c = INK) => `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="${f}" stroke="${c}" stroke-width="${sw}"/>`;
const G = (id, a, b, v = 1) => `<linearGradient id="${id}" x1="0" y1="0" x2="${v ? 0 : 1}" y2="${v ? 1 : 0}"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}"/></linearGradient>`;
const RG = (id, a, b, o = 0) => `<radialGradient id="${id}"><stop offset="0" stop-color="${a}"/><stop offset="1" stop-color="${b}" stop-opacity="${o}"/></radialGradient>`;
const many = (n, f) => Array.from({ length: n }, (_, i) => f(i)).join('');
let sd = 7; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647;

const DEFS = (W, H) => `
<filter id="wc" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".018" numOctaves="3" seed="4" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="9" xChannelSelector="R" yChannelSelector="G"/></filter>
<filter id="wash" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".006 .009" numOctaves="5" seed="11"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 .98  0 0 0 0 .93  1.5 0 0 0 -.52"/></filter>
<filter id="wash2" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".012 .008" numOctaves="4" seed="29"/><feColorMatrix values="0 0 0 0 .22  0 0 0 0 .2  0 0 0 0 .32  0 1.5 0 0 -.62"/></filter>
<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".75" numOctaves="2" seed="2"/><feColorMatrix values="0 0 0 0 .35  0 0 0 0 .3  0 0 0 0 .25  0 0 .5 0 -.16"/></filter>
<filter id="edge" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".011" numOctaves="4" seed="8" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="70" xChannelSelector="R" yChannelSelector="G"/></filter>
<filter id="soft"><feGaussianBlur stdDeviation="14"/></filter><filter id="soft2"><feGaussianBlur stdDeviation="5"/></filter>
<mask id="torn"><rect width="${W}" height="${H}" fill="#000"/><rect x="34" y="34" width="${W - 68}" height="${H - 68}" rx="26" fill="#fff" filter="url(#edge)"/></mask>`;

/* ───────── 場景（1200×900；中間 720 寬是影片裁切的安全區） ───────── */
const sky = (a, b) => `<rect width="1200" height="900" fill="url(#sk)"/>`;
const city = (x, y, s, fog = 1, c1 = '#7d86a8', c2 = '#5f6890') => `<g transform="translate(${x} ${y}) scale(${s})">
  ${[[-250, 90, 60], [-190, 150, 50], [-140, 110, 56], [-84, 200, 46], [52, 180, 50], [102, 120, 60], [162, 160, 48], [210, 80, 60]].map(([a, h, w], i) => S(`M${a} 0V${-h}l${w / 2} -14l${w / 2} 14V0z`, i % 2 ? c1 : c2, 2.4) + many(Math.floor(h / 26), k => `<rect x="${a + 10 + (k % 2) * 16}" y="${-h + 10 + k * 22}" width="8" height="11" fill="#ffd98a"/>`)).join('')}
  ${S('M-40 0L-24 -470L0 -520L24 -470L40 0z', '#8e96ba', 3)}${F('M4 0L4 -505L24 -470L40 0z', '#565f88', .6)}
  ${many(12, k => `<rect x="${-13 + (k % 3) * 9}" y="${-440 + k * 34}" width="6" height="13" fill="#ffe2a0"/>`)}
  ${fog ? `<g filter="url(#soft)"><ellipse cx="0" cy="-470" rx="230" ry="62" fill="#fbf4e6" opacity=".95"/><ellipse cx="-120" cy="-430" rx="170" ry="34" fill="#f3e9f2" opacity=".85"/><ellipse cx="130" cy="-500" rx="170" ry="42" fill="#fff" opacity=".85"/><ellipse cx="40" cy="-530" rx="130" ry="34" fill="#fff" opacity=".7"/><ellipse cx="90" cy="-415" rx="150" ry="22" fill="#f6eef4" opacity=".7"/></g>` : ''}</g>`;
const suit = (x, y, s, face = 1) => `<g transform="translate(${x} ${y}) scale(${s})">${S('M-62 330L-58 120Q-60 60 -22 46L22 46Q60 60 58 120L62 330z', '#f2f5f8')}${F('M10 48L22 46Q60 60 58 120L62 330H14z', '#b9c6d6', .55)}
  ${L('M0 60V330', 2.4)}${S('M-60 90Q-96 150 -84 236L-62 236L-52 150z', '#e9eef4')}${S('M60 90Q96 150 84 236L62 236L52 150z', '#c9d4e2')}${E(-73, 246, 13, 15, '#8fc0e6')}${E(73, 246, 13, 15, '#8fc0e6')}
  ${S('M-46 52Q-58 -34 0 -48Q58 -34 46 52Q0 74 -46 52z', '#f7f9fb')}${face ? S('M-31 -8Q0 -24 31 -8Q36 24 0 36Q-36 24 -31 -8z', '#f0c9a4', 2.6) + F('M-33 10Q0 2 33 10Q30 34 0 37Q-30 34 -33 10z', '#a9d2ea') + L('M-33 10Q0 2 33 10', 2) + E(-12, 0, 3.2, 4, INK, 0) + E(12, 0, 3.2, 4, INK, 0) : ''}</g>`;
const scenes = {
  locker: () => `<defs>${G('sk', '#f7eedb', '#efe0c4')}${G('fl', '#d9c9ab', '#bfa983')}${G('am', '#ffd873', '#f2a93a')}${RG('gl', '#ffdf8f', '#ffdf8f')}</defs>${sky()}
    <path d="M0 640H1200V900H0z" fill="url(#fl)"/>${L('M0 640H1200', 3)}${many(9, i => L(`M${-100 + i * 170} 900L${180 + i * 105} 640`, 1.6, '#8d7a58', .6))}
    ${R(60, 110, 330, 540, '#c4d2dc')}${many(3, i => R(76 + i * 104, 128, 92, 505, ['#dbe5ec', '#cfdce5', '#dbe5ec'][i], 4, 2.4) + many(3, k => L(`M${98 + i * 104} ${158 + k * 14}h48`, 2, '#6b7a8c')) + E(152 + i * 104, 390, 4, 9, '#6b7a8c', 1))}
    ${L('M440 170H800', 6, '#7b8697')}${[500, 610, 720].map((x, i) => L(`M${x} 170v26`, 3) + suit(x, 246, .9, 0)).join('')}
    ${R(860, 130, 270, 530, '#e9dfc8', 6, 4)}${R(884, 156, 222, 490, '#f8e6b8', 4)}<rect x="908" y="190" width="174" height="230" fill="url(#am)" stroke="${INK}" stroke-width="3" rx="6"/>${L('M920 400L1000 300M960 410L1068 270', 5, '#fff6d8', .8)}${S('M930 420V340h60v-34h40v34h34v80z', '#c98f35', 2) + R(944, 356, 34, 24, '#4c5872', 3, 2)}${R(1072, 470, 18, 60, '#8b97a8')}
    <ellipse cx="995" cy="700" rx="260" ry="110" fill="url(#gl)" opacity=".75"/>
    ${R(430, 690, 390, 26, '#b98a54')}${R(456, 716, 20, 84, '#946a3a')}${R(774, 716, 20, 84, '#946a3a')}${S('M500 690q8 -40 60 -38q46 2 50 38z', '#f4f7fa')}${L('M520 676q30 -16 66 0', 2)}${S('M660 690v-30h84v30z', '#9cc7e4')}${L('M672 660q8 -18 18 0q8 -20 18 0q10 -18 20 0', 2.4)}`,
  mask: () => `<defs>${G('sk', '#f3cf7c', '#d9a24a')}${G('tb', '#6a5a55', '#46404a')}${RG('gl', '#fffbe6', '#ffe9a8')}${G('gls', '#eaf6f4', '#b8d8dc')}</defs>${sky()}
    ${many(5, i => R(60 + i * 230, 60, 200, 250, i % 2 ? '#e5bb66' : '#ecc878', 4, 2.4, '#8a6a30'))}${many(3, i => R(130 + i * 340, 26, 240, 20, '#fff6d0', 8, 2.4))}
    ${S('M0 520L1200 470V900H0z', 'url(#tb)')}<ellipse cx="600" cy="640" rx="470" ry="190" fill="url(#gl)"/>
    ${S('M170 800L250 520L590 508L560 812z', 'url(#gls)', 4)}${S('M218 762L274 562L548 552L524 772z', '#f9f3dc', 2.4)}${many(6, i => S(`M${262 + i * 44} 570L${244 + i * 46} 756l22 1L${283 + i * 43} 569z`, '#4c4a5e', 1))}
    ${S('M650 508L976 498L1052 790L668 812z', 'url(#gls)', 4)}${S('M690 552L944 544L996 756L704 772z', '#f9f3dc', 2.4)}${many(15, i => S(`M${700 + i * 16} 556L${716 + i * 18.4} 764l8 0L${707 + i * 16} 556z`, '#4c4a5e', .6))}
    ${S('M880 470Q940 330 1060 350', 'none', 9, '#59606e')}${E(872, 478, 58, 22, '#707a8a', 4)}${E(872, 484, 42, 14, '#d5ecf2', 2)}`,
  drawer: () => `<defs>${G('sk', '#eec271', '#c98f3e')}${G('mc', '#e9e6dc', '#b9b7b0')}${G('dr', '#8f96a4', '#5f6676')}${RG('gl', '#fff2c0', '#ffdf8f')}${G('in', '#3a3442', '#5a4b48')}</defs>${sky()}
    ${many(4, i => R(80 + i * 290, 30, 230, 18, '#fff4c8', 8, 2.4))}${S('M0 90H1200V560H0z', 'url(#mc)', 4)}${R(80, 150, 430, 300, '#cfd3d6', 14)}${R(116, 186, 356, 190, '#32405a', 8)}${L('M140 330q50 -90 100 -20t100 -30t106 20', 4, '#8fe0c8')}${L('M140 250h300', 1.6, '#6b7fa3')}${many(5, i => E(140 + i * 44, 414, 11, 11, ['#e4685a', '#f0b647', '#5fb28d', '#d5dbe2', '#d5dbe2'][i], 2))}
    ${R(600, 150, 520, 330, '#dcdad0', 14)}${L('M860 150V480M600 316H1120', 2.4)}${many(6, i => L(`M640 ${190 + i * 16}h170`, 2.4, '#8d929c'))}${R(1010, 370, 60, 70, '#e8b23e', 6)}
    ${S('M170 560H1030L1110 860H90z', 'url(#dr)', 5)}${S('M226 588H974L1034 800H166z', 'url(#in)', 4)}<ellipse cx="600" cy="690" rx="330" ry="110" fill="url(#gl)" opacity=".7"/>
    ${S('M300 640l92 -26l20 60l-90 28z', '#8fa6bf')}${S('M846 620l66 12l-14 98l-62 -14z', '#c78a56')}${E(330, 745, 34, 14, '#aab3c0')}${E(330, 745, 14, 6, '#4b4450', 2)}${L('M770 760l110 20', 9, '#a7afbb')}
    <g transform="rotate(-6 590 690)">${S('M452 612L720 604L738 770L700 782L462 778z', '#fbf0d2', 3)}${S('M700 782L702 748L738 770z', '#e0cc9c', 2)}${[640, 668, 696, 724].map((y, i) => L(`M486 ${y}q30 -9 58 0t60 -2${i < 3 ? 't58 2' : ''}`, 3, '#6b5a4a')).join('')}${L('M652 744q10 -24 18 -2q-10 6 -14 0q8 12 26 14', 3.4, '#8c3b2a')}</g>`,
  dunes: () => `<defs>${G('sk', '#8d9bc7', '#f8d9b0')}${G('d1', '#f2e2c4', '#d9bd8c')}${G('d2', '#fbf1da', '#e3cb9d')}${G('d3', '#fffaf0', '#ecd9b2')}${RG('sun', '#fff4cf', '#ffe2a0')}</defs>${sky()}
    <circle cx="905" cy="330" r="190" fill="url(#sun)"/><circle cx="905" cy="330" r="46" fill="#fff6da"/>${many(26, i => `<circle cx="${rnd() * 1200}" cy="${rnd() * 200}" r="${1 + rnd() * 2}" fill="#fff" opacity=".8"/>`)}
    ${city(600, 560, .82)}${S('M0 560Q180 500 380 548T760 540T1200 510V900H0z', 'url(#d1)')}${F('M380 548Q560 590 640 640L300 700Q360 610 380 548z', '#b89a6c', .5)}
    ${S('M0 660Q250 560 480 650T900 640T1200 600V900H0z', 'url(#d2)')}${F('M480 650Q620 700 700 800L380 900Q470 760 480 650z', '#c4a678', .5)}
    ${S('M0 790Q300 680 620 770T1200 740V900H0z', 'url(#d3)')}${many(9, i => L(`M${90 + i * 120} ${836 + (i % 3) * 14}q34 -12 70 0`, 2, '#b99d70', .7))}${many(60, i => `<circle cx="${rnd() * 1200}" cy="${780 + rnd() * 110}" r="${1 + rnd() * 2.4}" fill="#a98d62" opacity=".6"/>`)}
    ${many(7, i => E(600 + (i % 2 ? 9 : -9) + i * 5, 850 - i * 26, 7 - i * .6, 4 - i * .3, '#c9ab7a', 1, '#a98d62'))}`,
  forge: () => `<defs>${G('sk', '#4b4663', '#a8624a')}${G('fr', '#ffe28c', '#ef6a2e')}${RG('gl', '#ffcf6e', '#ff8a3c')}${G('st', '#a7b3c2', '#5e6980')}${G('fl', '#7a5b4f', '#4a3b40')}</defs>${sky()}
    <path d="M0 700H1200V900H0z" fill="url(#fl)"/>${L('M0 700H1200')}<circle cx="300" cy="560" r="330" fill="url(#gl)" opacity=".8"/>
    ${S('M110 720Q110 380 300 370Q490 380 490 720z', '#8a5a48', 4)}${many(4, i => L(`M${130 + i * 6} ${460 + i * 62}H${470 - i * 2}`, 2, '#5d3b32'))}${S('M190 720Q190 500 300 496Q410 500 410 720z', 'url(#fr)', 4)}${S('M250 700Q236 620 290 560Q290 620 318 630Q330 600 324 574Q374 640 344 700z', '#fff2b8', 2, '#e8803a')}${R(270, 180, 60, 194, '#6d5049')}
    ${[620, 770, 920].map((x, i) => R(x, 210 - i * 26, 92, 500 + i * 26, 'url(#st)', 40, 4) + many(6, k => L(`M${x + 4} ${300 - i * 22 + k * 66}h84`, 2.4, '#40495c')) + F(`M${x + 12} ${250 - i * 26}v${430 + i * 26}h12v-${430 + i * 26}z`, '#e8eef5', .6)).join('')}
    ${L('M712 260Q742 240 770 270M862 236Q892 214 920 246M490 600Q560 600 620 640', 11, '#8a94a6')}${L('M712 260Q742 240 770 270M862 236Q892 214 920 246M490 600Q560 600 620 640', 5, '#c9d2de')}
    ${S('M1056 700V430Q1056 390 1086 366L1098 330L1110 366Q1140 390 1140 430V700z', '#8d97ad', 4)}${F('M1070 690V440Q1072 404 1090 384V690z', '#dfe6f1', .8)}
    ${S('M480 780Q560 700 660 780z', '#f4ead0')}${many(22, i => `<circle cx="${250 + rnd() * 240}" cy="${200 + rnd() * 330}" r="${1.5 + rnd() * 3}" fill="#ffd98a"/>`)}`,
  canyon: () => `<defs>${G('sk', '#5c6b9e', '#d9c6dc')}${G('c1', '#8c7fa6', '#5b5480')}${G('c2', '#c79a86', '#7f5f74')}${G('fg', '#f6eff6', '#d9d4ea')}</defs>${sky()}
    ${city(640, 430, .5, 1, '#8a8fb4', '#747aa3')}${S('M0 430L160 390L330 440L450 420L470 900H0z', 'url(#c1)')}${S('M1200 400L1010 380L880 430L770 420L742 900H1200z', 'url(#c1)')}
    <g filter="url(#soft)"><ellipse cx="610" cy="600" rx="260" ry="70" fill="#f4eef8" opacity=".95"/><ellipse cx="560" cy="760" rx="330" ry="90" fill="#e9e3f3" opacity=".95"/><ellipse cx="700" cy="510" rx="200" ry="38" fill="#fff" opacity=".8"/></g>
    ${S('M0 610L210 560L430 600L470 900H0z', 'url(#c2)', 4)}${F('M300 575L430 600L470 900H380z', '#5b4360', .5)}
    ${S('M300 596L640 560L646 586L306 630z', '#b98a5a', 4)}${many(9, i => L(`M${326 + i * 36} ${594 - i * 3.8}l4 30`, 2.4))}${L('M330 600V500M430 590V488M530 578V478M330 512Q380 540 430 500Q480 528 530 490Q580 510 634 540', 4.5, '#6b4a34')}${S('M646 586l40 24l-6 -40z', '#a37548', 2.4)}${L('M700 640l30 60M676 690l-16 50', 6, '#a37548')}
    ${R(238, 440, 18, 170, '#7d583c')}<g transform="rotate(-5 247 470)">${S('M170 420H330V528H170z', '#fbf0d2')}${L('M190 450h112M190 474h120M190 498h70', 3, '#6b5a4a')}${L('M286 510q8 -20 14 -2q-8 6 -10 0q8 10 20 10', 3, '#8c3b2a')}${E(250, 430, 6, 6, '#c0492f', 2)}</g>`,
  gate: () => `<defs>${G('sk', '#2f3a63', '#c98d62')}${G('w', '#7c85a4', '#4d5678')}${G('am', '#ffe08c', '#f0a236')}${RG('gl', '#ffd982', '#ffb347')}${G('rd', '#c5b59c', '#83766f')}</defs>${sky()}
    ${many(30, i => `<circle cx="${rnd() * 1200}" cy="${rnd() * 260}" r="${1 + rnd() * 2}" fill="#fff" opacity=".8"/>`)}${city(600, 480, .84)}
    ${S('M0 420H1200V760H0z', 'url(#w)', 4)}${many(14, i => R(i * 90 - 10, 392, 54, 32, '#8891b0', 3, 2.6))}${many(5, k => L(`M0 ${480 + k * 56}H1200`, 1.6, '#3d4566', .6))}
    ${S('M410 760V470Q410 330 600 326Q790 330 790 470V760z', '#8d95b1', 5)}${S('M450 760V486Q450 372 600 368Q750 372 750 486V760z', 'url(#am)', 4)}
    ${R(488, 560, 90, 200, '#e2a23e', 4)}${R(622, 560, 90, 200, '#e2a23e', 4)}${R(504, 582, 58, 74, '#fff0bd', 4, 2)}${R(638, 582, 58, 74, '#fff0bd', 4, 2)}${suit(600, 604, .5)}
    <ellipse cx="600" cy="790" rx="400" ry="90" fill="url(#gl)" opacity=".8"/>${S('M450 760H750L1010 900H190z', 'url(#rd)', 3)}`,
  doors: () => `<defs>${G('sk', '#20284a', '#4b4a72')}${G('a', '#ffe59a', '#f0a02e')}${G('b1', '#93a2cf', '#f8dcb4')}${RG('ga', '#ffd982', '#ffb347')}${RG('gb', '#cdd6ff', '#aebcf2')}${G('fl', '#4a4a6c', '#262b48')}</defs>${sky()}
    ${many(40, i => `<circle cx="${rnd() * 1200}" cy="${rnd() * 420}" r="${1 + rnd() * 2}" fill="#fff" opacity=".7"/>`)}<path d="M0 690H1200V900H0z" fill="url(#fl)"/>${L('M0 690H1200')}
    <circle cx="430" cy="500" r="300" fill="url(#ga)" opacity=".7"/><circle cx="772" cy="500" r="300" fill="url(#gb)" opacity=".7"/>
    ${R(296, 230, 264, 474, '#69708f', 10, 5)}<rect x="322" y="256" width="212" height="448" fill="url(#a)" stroke="${INK}" stroke-width="4"/>${S('M322 704L366 600H490L534 704z', '#c98a33', 3)}${R(340, 400, 46, 210, '#d9d4c4')}${R(470, 400, 46, 210, '#d9d4c4')}${many(3, i => R(384 + i * 6, 290 + i * 34, 90 - i * 12, 12, '#fff8dc', 5, 2))}${suit(428, 520, .5)}
    ${S('M640 704V400Q640 232 772 228Q904 232 904 400V704z', '#8a7a86', 5)}${S('M668 704V404Q668 262 772 258Q876 262 876 404V704z', 'url(#b1)', 4)}${city(772, 560, .34)}${S('M668 580Q730 540 790 574T876 560V704H668z', '#f0dcb4')}${S('M668 650Q750 600 876 650V704H668z', '#fff4dc')}
    ${F('M322 704H534L640 900H200z', '#ffcf6e', .4)}${F('M668 704H876L1010 900H590z', '#dfe5ff', .35)}`,
  corridor: () => `<defs>${G('sk', '#f8d678', '#d9932f')}${G('fl', '#e8b456', '#8d5a26')}${RG('gl', '#fff6cc', '#ffe08a')}</defs>${sky()}
    ${S('M0 0L430 300V560L0 900z', '#e4ad4e', 4)}${S('M1200 0L770 300V560L1200 900z', '#cf923a', 4)}${S('M0 900L430 560H770L1200 900z', 'url(#fl)', 4)}${S('M0 0L430 300H770L1200 0z', '#f7dc92', 4)}${R(430, 300, 340, 260, '#ffeeb2', 0, 4)}
    ${many(4, i => { const t = i / 4; return S(`M${500 - i * 62} ${286 - i * 66}h${200 + i * 124}l${18 + i * 10} -${20 + i * 12}h-${236 + i * 144}z`, '#fffbe2', 2.4); })}
    ${many(3, i => S(`M${370 - i * 124} ${330 - i * 60}v${250 + i * 130}l-${84 + i * 10} ${64 + i * 14}v-${356 + i * 180}z`, i % 2 ? '#d8d2c0' : '#ece6d4', 3.4) + S(`M${352 - i * 124} ${372 - i * 50}v${66 + i * 40}l-${48} ${22}v-${92 + i * 40}z`, '#4c5872', 2.4))}
    ${many(3, i => S(`M${830 + i * 124} ${330 - i * 60}v${250 + i * 130}l${84 + i * 10} ${64 + i * 14}v-${356 + i * 180}z`, i % 2 ? '#c3bba6' : '#d8d1bd', 3.4) + S(`M${848 + i * 124} ${372 - i * 50}v${66 + i * 40}l48 22v-${92 + i * 40}z`, '#4c5872', 2.4))}
    <ellipse cx="600" cy="640" rx="300" ry="90" fill="url(#gl)" opacity=".8"/>`,
};
const person = () => suit(600, 380, 1.35);

/* ───────── 角色立繪（400×400） ───────── */
const eye = (x, y, w, h, iris, sleepy = 0) => S(`M${x - w} ${y}Q${x} ${y - h} ${x + w} ${y}Q${x} ${y + h * .8} ${x - w} ${y}z`, '#fff', 2.6) + E(x, y - 1, h * .62, h * .68, iris, 2) + E(x, y - 1, h * .3, h * .34, '#1d2029', 0) + E(x + 3, y - 4, 2.4, 2.8, '#fff', 0) + L(`M${x - w - 2} ${y - 1}Q${x} ${y - h - 2 + sleepy} ${x + w + 2} ${y - 1}`, 5);
const P = (o) => `<defs>${G('bgp', o.bg[0], o.bg[1])}${G('hd', '#ffffff', '#d4dee9')}${G('mk', o.mask[0], o.mask[1])}</defs>
  <circle cx="200" cy="200" r="182" fill="url(#bgp)" filter="url(#edge2)"/>
  ${S('M46 400Q50 306 130 288L270 288Q350 306 354 400z', '#eef3f8', 4)}${F('M214 290L270 288Q350 306 354 400H226z', '#aebfd2', .5)}${L('M200 300V400', 3)}${S('M128 292Q200 336 272 292L266 322Q200 356 134 322z', o.band, 3)}
  ${S('M92 210Q84 62 200 52Q316 62 308 210Q306 292 200 306Q94 292 92 210z', 'url(#hd)', 4)}${F('M236 60Q316 82 308 210Q306 284 232 303Q290 230 236 60z', '#a9bbcf', .5)}
  ${S('M124 176Q132 112 200 108Q268 112 276 176Q282 262 200 276Q118 262 124 176z', o.skin, 3.6)}${F('M232 114Q272 128 276 176Q280 250 224 272Q256 200 232 114z', o.shade, .4)}
  ${o.pre || ''}${eye(163, 178, 24, o.eh || 15, o.iris, o.sleepy)}${eye(237, 178, 24, o.eh || 15, o.iris, o.sleepy)}${o.brow}${o.face || ''}
  ${S('M122 212Q200 190 278 212Q282 264 200 278Q118 264 122 212z', 'url(#mk)', 3.6)}${L('M140 228Q200 212 260 228M142 246Q200 234 258 246', 2, '#5f7c94', .7)}${o.post || ''}`;
/* 辦公室與實驗室的人：不戴無塵帽 */
const Q = (o) => `<defs>${G('bgp', o.bg[0], o.bg[1])}</defs><circle cx="200" cy="200" r="182" fill="url(#bgp)" filter="url(#edge2)"/>
  ${S('M50 400Q54 318 136 300H264Q346 318 350 400z', o.coat, 4)}${S('M156 296L200 352L244 296z', o.shirt, 3.6)}${S('M172 256V304Q200 328 228 304V256z', o.shade, 3)}${F('M214 304L264 300Q346 318 350 400H226z', '#22303f', .14)}
  ${E(118, 196, 13, 20, o.skin, 3.4)}${E(282, 196, 13, 20, o.skin, 3.4)}${S('M118 170Q120 98 200 94Q280 98 282 170Q286 250 200 286Q114 250 118 170z', o.skin, 4)}${F('M232 98Q280 116 282 170Q284 240 224 278Q260 200 232 98z', o.shade, .35)}
  ${eye(163, 180, 23, o.eh, o.iris, o.sleepy || 0)}${eye(237, 180, 23, o.eh, o.iris, o.sleepy || 0)}${S(o.top, o.hair, 4)}${o.brow || L('M140 150Q162 140 186 149M214 149Q238 140 260 150', 7, o.hair)}${L('M200 196q-7 18 2 22', 3, o.shade)}${L(o.mouth, 4.5, '#8a4a38')}${o.face || ''}${o.post || ''}`;
const chars = {
  guang: () => P({ bg: ['#bcd3e6', '#7f9fc4'], mask: ['#e6f0f6', '#b4cbdd'], band: '#2f6fb3', skin: '#edc39c', shade: '#c48d66', iris: '#4b3a2c', eh: 11, sleepy: 6, brow: L('M136 148Q160 138 188 148M212 148Q240 138 264 148', 9, '#8d8f96'), face: L('M128 192q-2 8 4 12M272 192q2 8 -4 12M144 200q18 8 34 1M222 201q18 7 34 -1', 2.2, '#a8754f') }),
  shen: () => P({ bg: ['#f3d9a0', '#d79b45'], mask: ['#f7f3ea', '#d5c9b4'], band: '#c0492f', skin: '#f0cbaa', shade: '#c99470', iris: '#2f3340', eh: 12, brow: L('M132 142L186 154M268 142L214 154', 9, '#2b2d36'), post: `<rect x="130" y="158" width="62" height="42" rx="9" fill="#dcecf5" fill-opacity=".28" stroke="${INK}" stroke-width="5"/><rect x="208" y="158" width="62" height="42" rx="9" fill="#dcecf5" fill-opacity=".28" stroke="${INK}" stroke-width="5"/>` + L('M192 176h16M130 174l-10 -4M270 174l10 -4', 4.5) + L('M140 190l20 -26M218 190l20 -26', 3, '#fff', .8) }),
  kui: () => P({ bg: ['#fbe08e', '#f0b04a'], mask: ['#dff3ec', '#a5d8c8'], band: '#1d8a7c', skin: '#f6d3b2', shade: '#dba27e', iris: '#7a4a24', eh: 20, brow: L('M138 138Q160 126 186 138M214 134Q242 118 264 134', 6.5, '#5a3a26'), face: E(146, 206, 13, 6, '#f29c86', 0) + E(254, 206, 13, 6, '#f29c86', 0), pre: S('M150 116Q168 146 204 128Q190 114 200 108Q168 108 150 116z', '#6b432b', 2.4) }),
  k: () => P({ bg: ['#9aa6cf', '#4d5a8c'], mask: ['#dfe6f0', '#a9b6c9'], band: '#b5770c', skin: '#dba980', shade: '#a8714c', iris: '#39424f', eh: 13, brow: L('M130 146Q156 126 188 144M212 144Q244 126 270 146', 13, '#4a4038'), face: L('M130 186l-8 -5M129 193l-9 1M270 186l8 -5M271 193l9 1M184 160q-4 -8 -2 -14M216 160q4 -8 2 -14', 2.6, '#8a5a3c'), post: S('M108 92Q200 54 292 92L288 112Q200 76 112 112z', '#5b6374', 3) + R(172, 54, 56, 42, '#f0b647', 10, 4) + E(200, 75, 15, 13, '#fff7cf', 3) }),
  yan: () => `<defs>${G('bgp', '#f6c98a', '#c9653a')}${G('hd', '#a8714a', '#6e4630')}${G('sc', '#e0c79a', '#b08e58')}</defs><circle cx="200" cy="200" r="182" fill="url(#bgp)" filter="url(#edge2)"/>
    ${S('M34 400Q46 296 130 280H270Q354 296 366 400z', '#8f5a3c', 4)}${S('M110 268Q200 330 290 268L306 330Q200 384 94 330z', 'url(#sc)', 4)}${L('M118 300Q200 350 284 300M120 326Q200 366 280 326', 2.4, '#8a6a3c')}
    ${S('M96 190Q90 54 200 48Q310 54 304 190L292 236H108z', 'url(#hd)', 4)}${S('M120 170Q126 110 200 106Q274 110 280 170Q284 250 200 290Q116 250 120 170z', '#c98a5e', 4)}${F('M232 112Q276 128 280 170Q282 240 222 280Q258 200 232 112z', '#8d5233', .4)}
    ${eye(162, 180, 22, 11, '#5a3418', 2)}${eye(238, 180, 22, 11, '#5a3418', 2)}${L('M130 158Q160 144 190 164M210 164Q240 144 270 158', 14, '#d8cdbb')}${S('M190 190Q184 216 176 222Q200 236 224 222Q216 216 210 190', '#c07f54', 3)}
    ${S('M124 210Q150 236 176 228Q200 216 224 228Q250 236 276 210Q290 292 200 330Q110 292 124 210z', '#e6dccb', 4)}${L('M168 250Q200 238 232 250', 4, '#7a4a34')}${L('M150 256q8 34 26 52M250 256q-8 34 -26 52M200 266v48', 2.4, '#a99a82')}
    ${S('M100 118Q200 62 300 118L294 146Q200 96 106 146z', '#5a4038', 3)}${E(158, 112, 32, 25, '#ffb75a', 5)}${E(242, 112, 32, 25, '#ffb75a', 5)}${L('M142 120l22 -20M226 120l22 -20', 4, '#fff3cf', .9)}`,
  ma: () => Q({ bg: ['#bfe3dc', '#5ba79c'], skin: '#f1cba7', shade: '#cf9a74', hair: '#2f3442', coat: '#3f5f8f', shirt: '#eef3f8', iris: '#3a2c24', eh: 14, top: 'M112 176Q96 66 206 58Q300 58 290 176Q276 128 236 118Q190 134 150 122Q122 136 112 176z', post: L('M104 170Q100 60 200 52Q300 60 296 170', 9, '#22303f') + R(90, 158, 26, 52, '#f0a83a', 11, 4) + R(284, 158, 26, 52, '#f0a83a', 11, 4), mouth: 'M176 246Q204 262 230 240' }),
  bo: () => Q({ bg: ['#f3d3c3', '#c98468'], skin: '#e6b88f', shade: '#bd8860', hair: '#7a4a2e', coat: '#5d7a5a', shirt: '#f4ead6', iris: '#4a3324', eh: 10, sleepy: 5, top: 'M106 214Q84 60 204 52Q316 62 296 214Q300 150 270 128Q214 142 176 112Q132 130 122 168Q112 190 106 214z', post: `<circle cx="163" cy="180" r="31" fill="#fff" fill-opacity=".22" stroke="${INK}" stroke-width="4.5"/><circle cx="237" cy="180" r="31" fill="#fff" fill-opacity=".22" stroke="${INK}" stroke-width="4.5"/>` + L('M194 178h12', 4.5), mouth: 'M180 248Q200 256 222 248' }),
  zha: () => Q({ bg: ['#cfc6ea', '#7e6fb5'], skin: '#d9a47c', shade: '#a87350', hair: '#1f2530', coat: '#eef3f8', shirt: '#7e6fb5', iris: '#2b2d36', eh: 12, top: 'M110 170Q100 62 200 56Q302 62 290 170L276 132L246 124L222 108L190 126L160 114L134 138z', brow: L('M136 150L186 152M264 150L214 152', 9, '#1f2530'), mouth: 'M180 248H220' }),
  feng: () => Q({ bg: ['#f7dfa0', '#d8a03e'], skin: '#f4cfae', shade: '#d09c78', hair: '#8c8f98', coat: '#eef3f8', shirt: '#c98a5a', iris: '#5a3a26', eh: 13, sleepy: 2, top: 'M108 200Q92 58 202 54Q308 58 294 200Q292 140 262 122Q226 104 196 122Q150 112 128 140Q114 164 108 200z', mouth: 'M172 242Q200 266 230 242', face: E(146, 214, 13, 6, '#f29c86', 0) + E(254, 214, 13, 6, '#f29c86', 0) }),
  r: () => `<defs>${G('bgp', '#e9dcc0', '#b9a274')}</defs><circle cx="200" cy="200" r="182" fill="url(#bgp)" filter="url(#edge2)"/><g transform="rotate(-7 200 200)">${S('M92 90L306 82L318 292L286 316L100 312z', '#fdf4da', 4)}${S('M286 316L288 284L318 292z', '#dcc793', 3)}<text x="128" y="246" font-family="Georgia,serif" font-style="italic" font-size="168" fill="#8c3b2a">R.</text></g>`,
};
/* ───────── 影片專用 ───────── */
const film = {
  f_phone: () => `<defs>${G('sk', '#0e1226', '#26233f')}${G('ph', '#2f3448', '#12141f')}${G('scr', '#8fd0f0', '#3b57b0')}${RG('gl', '#9fd6ff', '#7fb6ff')}</defs>${sky()}<circle cx="600" cy="450" r="430" fill="url(#gl)" opacity=".6"/>${R(430, 140, 340, 640, 'url(#ph)', 52, 6)}<rect x="450" y="164" width="300" height="592" rx="34" fill="url(#scr)"/>${R(555, 180, 90, 20, '#10131d', 10, 0)}${F('M450 600Q560 500 750 610V722Q750 756 716 756H484Q450 756 450 722z', '#2c3f8c')}${F('M450 660Q600 580 750 690V722Q750 756 716 756H484Q450 756 450 722z', '#f0b872')}<circle cx="672" cy="330" r="40" fill="#fff3cc"/>
    ${S('M250 900Q300 700 430 660L446 720Q400 780 420 900z', '#dba57c', 4)}${S('M770 520Q820 520 806 566L770 580zM770 600Q826 602 808 648L770 660zM770 680Q820 684 800 726L764 736z', '#dba57c', 4)}`,
  f_chip: () => `<defs>${G('sk', '#1a2450', '#46306e')}${G('dy', '#7fd0cf', '#6a62c4')}${RG('gl', '#a8e6ff', '#8fa8ff')}</defs>${sky()}<circle cx="600" cy="450" r="480" fill="url(#gl)" opacity=".5"/>
    ${many(12, i => L(`M${110 + i * 90} 0V${120 + (i % 3) * 30}h${(i < 6 ? 1 : -1) * 40}V220M${110 + i * 90} 900V${780 - (i % 3) * 30}h${(i < 6 ? 1 : -1) * 40}V690`, 5, '#e6b85c'))}${R(210, 200, 780, 500, '#2b2f4c', 20, 6)}${R(270, 250, 660, 400, 'url(#dy)', 6, 4)}
    ${[[290, 270, 190, 150], [500, 270, 130, 90], [650, 270, 260, 120], [290, 440, 120, 190], [430, 440, 220, 100], [430, 560, 220, 70], [670, 410, 110, 220], [800, 410, 110, 100], [800, 530, 110, 100]].map(([x, y, w, h], i) => R(x, y, w, h, ['#8fe0d0', '#f3c871', '#7fa8ee', '#c99be8', '#f39a7f', '#8fe0d0', '#f3c871', '#7fa8ee', '#e8d79b'][i], 3, 2.4) + many(Math.floor(h / 12), k => `<path d="M${x + 6} ${y + 9 + k * 12}h${w - 12}" stroke="#2b2f4c" stroke-width="1.6" opacity=".45"/>`)).join('')}`,
  f_virus: () => `<defs>${G('sk', '#231b4a', '#5a2f63')}${RG('vb', '#ffb59a', '#d2574a', 1)}${G('g1', '#8fe6da', '#3a8fa6')}${G('g2', '#c7d3ea', '#7584b0')}${RG('gl', '#ffd9a8', '#ff9a7a')}</defs>${sky()}
    ${many(7, i => S(`M${-40 + i * 190} 900V700h70V640h50v60h70V900z`, 'url(#g2)', 3) + S(`M${26 + i * 190} 646h58v-26h-58z`, 'url(#g1)', 3))}
    ${S('M300 760V560h54V470h60v90h54v200z', 'url(#g2)', 5)}${S('M344 480h80v-40h-80z', 'url(#g1)', 5)}${L('M322 560h32M414 560h32', 6, '#ffd98a')}
    <circle cx="740" cy="400" r="330" fill="url(#gl)" opacity=".45"/>${many(26, i => { const a = i / 26 * Math.PI * 2, c = Math.cos(a), s = Math.sin(a); return L(`M${740 + c * 170} ${400 + s * 170}L${740 + c * 212} ${400 + s * 212}`, 9, '#7d2f3f') + E(740 + c * 222, 400 + s * 222, 15, 15, i % 3 ? '#f28a6e' : '#f3c871', 3.4); })}
    <circle cx="740" cy="400" r="178" fill="url(#vb)" stroke="${INK}" stroke-width="5"/>${many(16, i => { const a = i * 2.4, r = 24 + i * 8.4; return E(740 + Math.cos(a) * r, 400 + Math.sin(a) * r, 11, 10, '#c9493f', 2, '#8a2f33'); })}`,
  f_ingot: () => `<defs>${G('sk', '#3a3558', '#a85a42')}${G('ig', '#dfe6f1', '#7d88a6', 0)}${G('ml', '#ffe9a0', '#f0702c')}${RG('gl', '#ffd98a', '#ff9a4a')}</defs>${sky()}<circle cx="600" cy="640" r="420" fill="url(#gl)" opacity=".85"/>
    ${L('M600 0V130', 10, '#c9d2de')}${S('M600 130L572 176Q500 210 500 280V650H700V280Q700 210 628 176z', 'url(#ig)', 5)}${F('M522 280V640H546V262Q530 266 522 280z', '#fff', .8)}${F('M650 230Q688 250 688 290V640H656z', '#5a6488', .5)}
    ${S('M280 620H920L880 860Q600 920 320 860z', '#6a5262', 5)}${E(600, 640, 312, 60, 'url(#ml)', 5)}${E(600, 648, 112, 20, '#fff4c4', 3, '#f0a040')}`,
  f_wafer: () => { const c = [600, 450]; let d = ''; for (let i = -7; i < 8; i++) for (let j = -7; j < 8; j++) if (Math.hypot(i + .5, j + .5) < 7) d += `<rect x="${600 + i * 44}" y="${450 + j * 44}" width="40" height="40" fill="${['#8fe0d0', '#7fb8ee', '#b89be8', '#f3a9c0', '#f8d48a'][Math.abs(i * 2 + j * 3 + 30) % 5]}" opacity=".62"/>`; return `<defs>${G('sk', '#27305c', '#8a5a78')}${G('wf', '#cfeaf0', '#a79be0')}${RG('gl', '#fff', '#cfe8ff')}</defs>${sky()}<circle cx="600" cy="450" r="430" fill="url(#gl)" opacity=".6"/><circle cx="600" cy="450" r="330" fill="url(#wf)" stroke="${INK}" stroke-width="6"/><clipPath id="wc1"><circle cx="600" cy="450" r="318"/></clipPath><g clip-path="url(#wc1)">${d}</g>${S('M586 780h28l-14 -16z', '#8a5a78', 3)}`; },
  f_city: () => `<defs>${G('sk', '#26305a', '#d99a78')}${G('gd', '#6a6488', '#35365a')}</defs>${sky()}${many(50, i => `<circle cx="${rnd() * 1200}" cy="${rnd() * 420}" r="${1 + rnd() * 2.2}" fill="#fff" opacity=".8"/>`)}${city(600, 760, 1.18)}${S('M0 760Q300 720 600 752T1200 740V900H0z', 'url(#gd)', 4)}`,
};
const wrap = (inner, W, H, mode) => `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><defs>${DEFS(W, H)}<filter id="edge2" x="-20%" y="-20%" width="140%" height="140%"><feTurbulence type="fractalNoise" baseFrequency=".02" numOctaves="3" seed="5" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="26"/></filter></defs>
  ${mode === 'scene' ? `<rect width="${W}" height="${H}" fill="#f6f2ea"/>` : ''}<g ${mode === 'scene' ? 'mask="url(#torn)"' : ''}><g filter="url(#wc)">${inner}</g>${mode === 'char' ? '' : `<rect width="${W}" height="${H}" filter="url(#wash)" opacity=".28"/><rect width="${W}" height="${H}" filter="url(#wash2)" opacity=".24"/>`}</g>${mode === 'char' ? '' : `<rect width="${W}" height="${H}" filter="url(#grain)" opacity=".5"/>`}</svg>`;
(async () => {
  const want = process.argv.slice(2), jobs = [];
  for (const [k, f] of Object.entries(scenes)) { if (k !== 'corridor') jobs.push([k, f(), 1200, 900, 'scene']); if (['dunes', 'doors', 'corridor'].includes(k)) jobs.push(['f_' + k, f(), 1200, 900, 'film']); }
  jobs.push(['f_person', person(), 1200, 900, 'layer'], ['f_back', suit(600, 380, 1.35, 0) + `<g transform="translate(600 380) scale(1.35)">${L('M-34 -6Q0 10 34 -6', 2.4)}</g>`, 1200, 900, 'layer']);
  for (const [k, f] of Object.entries(film)) jobs.push([k, f(), 1200, 900, 'film']);
  for (const [k, f] of Object.entries(chars)) jobs.push(['c_' + k, f(), 400, 400, 'char']);
  const b = await chromium.launch(), todo = jobs.filter(j => !want.length || want.includes(j[0]));
  await Promise.all([0, 1, 2, 3].map(async w => { for (let i = w; i < todo.length; i += 4) { const [n, s, W, H, m] = todo[i]; const p = await b.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: m === 'char' ? 1 : m === 'scene' ? 1 : 1.5 }); await p.setContent(`<body style="margin:0;background:transparent">${m === 'layer' ? wrap(s, W, H, 'char') : wrap(s, W, H, m)}</body>`); await p.screenshot({ path: `${TMP}/${n}.png`, omitBackground: true }); await p.close(); } }));
  await b.close();
  execFileSync('python3', ['-c', `import sys,os\nfrom PIL import Image\nfor n in sys.argv[3:]:\n im=Image.open(f'{sys.argv[1]}/{n}.png'); im.save(f'{sys.argv[2]}/{n}.webp',quality=84,method=6)`, TMP, OUT, ...todo.filter(j => !j[0].startsWith('f_')).map(j => j[0])]);
  console.log(todo.map(j => j[0]).join(' '));
})();
