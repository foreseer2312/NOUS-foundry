/* 名詞的白話：故事裡第一次出現時，對話框下面多一顆按鈕，點開才看。題目和證明的畫面不標。每行 25 字內，最多兩行 */
const TERMS = {
  '晶圓': ['一片又圓又亮的矽。', '晶片是在它上面做好，再切下來的。'],
  '光罩': ['線路的模板，一片很平的玻璃。', '光穿過它，就帶著圖案。'],
  '焦距': ['在這裡，就是對焦。和相機一樣。', '對準了，線才會清楚。'],
  '波長': ['光波走一次起伏的長度。', '波長越短，能印的線越細。'],
  '奈米': ['一公尺的十億分之一。', '一根頭髮，大約幾萬奈米粗。'],
  '石英': ['沙子裡常見的礦物，成分是矽和氧。'],
  '矽棒': ['一根很純的矽，切成片就是晶圓。'],
  '電晶體': ['晶片裡的小開關，管電流通不通。'],
  '漏電': ['開關關上了，還是有一點電流流過去。'],
  '規格': ['先講好的範圍。落在裡面，就算合格。'],
  '溫控箱': ['可以設定溫度的箱子，用來做測試。'],
};
const TKEY = Object.keys(TERMS).sort((a, b) => b.length - a.length);
/* 這句話裡有哪些名詞，照出現的先後，最多三個 */
const termsIn = t => TKEY.filter(k => t.includes(k)).sort((a, b) => t.indexOf(a) - t.indexOf(b)).slice(0, 3);
/* S.tm 記得每個詞第一次出現在哪一幕：同一幕重看還會標，到了別幕就不再標；一幕裡只標一次 */
const shown = new Set();
const gloss = t => { S.tm = S.tm || {}; const ks = termsIn(t).filter(k => !shown.has(k) && (!S.tm[k] || S.tm[k] === S.node)); ks.forEach(k => { S.tm[k] = S.node; shown.add(k); });
  return ks.length ? `<div class="tms">${ks.map(k => `<button type="button" data-tm="${k}" aria-expanded="false">${k}是什麼？</button>`).join('')}<div class="tmx" aria-live="polite"></div></div>` : ''; };
const openTerm = b => { const box = b.parentElement, was = b.getAttribute('aria-expanded') === 'true'; box.querySelectorAll('[data-tm]').forEach(x => x.setAttribute('aria-expanded', x === b && !was)); box.querySelector('.tmx').innerHTML = was ? '' : TERMS[b.dataset.tm].map(x => `<p>${x}</p>`).join(''); if (!was) log({ ev: 'term', t: b.dataset.tm }); };
if (typeof document !== 'undefined') document.addEventListener('click', e => { const b = e.target.closest?.('[data-tm]'); if (b) openTerm(b); });
if (typeof module !== 'undefined') module.exports = { TERMS, termsIn };
