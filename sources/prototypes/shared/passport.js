/* 兩館共用的護照：一份存檔，只存紀錄。徽章、證明、程度都從紀錄重算，不另外存狀態。
   兩館要放在同一個網頁作品底下（同一個來源），瀏覽器才會給同一份存檔。 */
(function (root) {
const LM = typeof module !== 'undefined' ? require('./learner.js') : root.NOUS_LEARNER;
const KEY = 'nous.passport.v1', DAY = 864e5;
const valid = d => d && d.v === 1 && Array.isArray(d.led) && d.led.every(e => e && typeof e.lp === 'string' && typeof e.kind === 'string' && !isNaN(new Date(e.at)));
function open(store, clock = () => new Date()) {
  const read = () => { try { const d = JSON.parse(store.getItem(KEY)); if (valid(d)) return d; } catch (e) {} return null; };
  let S = read() || { v: 1, led: [], shift: 0 };
  const sync = () => { S = read() || S; }, save = () => { try { store.setItem(KEY, JSON.stringify(S)); } catch (e) {} };   // 寫之前先讀：另一個分頁可能剛寫過
  const api = {
    get led() { return S.led; }, get shift() { return S.shift || 0; }, sync,
    now: () => new Date(+clock() + (S.shift || 0) * DAY),
    today: () => LM.dayOf(api.now()),
    rec(e) { sync(); S.led = LM.add(S.led, { ...e, at: api.now().toISOString(), ...(S.shift ? { sim: 1 } : {}) }); save(); return S.led[S.led.length - 1]; },
    skip(n) { sync(); S.shift = (S.shift || 0) + n; save(); },
    dump: () => { sync(); return JSON.stringify(S); },
    /* 匯入：回傳多了幾筆；檔案不對回傳 null，原本的不動 */
    load(text) { let d; try { d = JSON.parse(text); } catch (e) { return null; } if (!valid(d)) return null; sync(); const n = S.led.length; S.led = LM.merge(S.led, d.led); save(); return S.led.length - n; },
    clear() { S = { v: 1, led: [], shift: 0 }; save(); },
  };
  return api;
}
if (typeof module !== 'undefined') module.exports = { open, KEY }; else root.NOUS_PASSPORT = { open, KEY };
})(this);
