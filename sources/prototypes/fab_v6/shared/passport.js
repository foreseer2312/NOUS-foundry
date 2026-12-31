/* 學習紀錄：一份存檔，只存紀錄。徽章、證明、程度都從紀錄重算，不另外存狀態。 */
(function (root) {
const LM = typeof module !== 'undefined' ? require('./learner.js') : root.NOUS_LEARNER;
const SLOT = root.NOUS_SLOT || '', KEY = 'nous.fab.v6.record' + SLOT, DAY = 864e5;
/* 故事和晶片的進度。匯出時一起帶走；玩的過程（ev）和學生寫的那句話（note）留在這台 */
const STORY = ['nous.fab.v6.play' + SLOT], isMap = x => x && typeof x === 'object' && !Array.isArray(x);
const uniq = a => [...new Map(a.map(x => [JSON.stringify(x), x])).values()];
/* 接回故事：這台沒玩過就整份接；玩過就合在一起，同一格以這台為準。做到一半的晶片是一整顆，不能逐格合 */
function joinStory(mine, theirs) {
  if (!mine || !['sc', 'fin', 'st', 'chips', 'chip', 'dz'].some(k => Object.keys(mine[k] || {}).length)) return { ...theirs, ev: [], ...(mine?.note ? { note: mine.note } : {}) };
  const out = { ...mine }; for (const [k, v] of Object.entries(theirs)) out[k] = k === 'chip' || k === 'dz' ? mine[k] || v : isMap(v) ? { ...v, ...mine[k] } : Array.isArray(v) ? uniq([...v, ...(mine[k] || [])]) : mine[k] ?? v;
  return out;
}
const valid = d => d && d.v === 1 && Array.isArray(d.led) && d.led.every(e => e && typeof e.lp === 'string' && typeof e.kind === 'string' && !isNaN(new Date(e.at)));
function open(store, clock = () => new Date()) {
  const get = k => { try { return JSON.parse(store.getItem(k)); } catch (e) { return null; } }, set = (k, v) => { try { store.setItem(k, JSON.stringify(v)); } catch (e) {} };
  const read = () => { try { const d = JSON.parse(store.getItem(KEY)); if (valid(d)) return d; } catch (e) {} return null; };
  let S = read() || { v: 1, led: [], shift: 0 };
  const sync = () => { S = read() || S; }, save = () => { try { store.setItem(KEY, JSON.stringify(S)); } catch (e) {} };   // 寫之前先讀：另一個分頁可能剛寫過
  const api = {
    get led() { return S.led; }, get shift() { return S.shift || 0; }, sync,
    now: () => new Date(+clock() + (S.shift || 0) * DAY),
    today: () => LM.dayOf(api.now()),
    rec(e) { sync(); S.led = LM.add(S.led, { ...e, at: api.now().toISOString(), ...(S.shift ? { sim: 1 } : {}) }); save(); return S.led[S.led.length - 1]; },
    skip(n) { sync(); S.shift = (S.shift || 0) + n; save(); },
    dump: () => { sync(); const story = {}; for (const k of STORY) { const { ev, note, ...o } = get(k) || {}; if (o.v) story[k] = o; } return JSON.stringify({ ...S, ...(SLOT ? { slot: SLOT } : {}), led: S.led.map(LM.raw), story }); },
    /* 匯入：回傳多了幾筆；檔案不對回傳 null，測試存檔和自己的進度混在一起回傳 'slot'，原本的都不動。新進來的紀錄標 imp，自己這台記的不變 */
    load(text) { let d; try { d = JSON.parse(text); } catch (e) { return null; } if (!valid(d)) return null; if ((d.slot || '') !== SLOT) return 'slot'; sync(); const n = S.led.length; S.led = LM.merge(d.led.map(e => ({ ...e, imp: 1 })), S.led); save(); for (const k of STORY) if (d.story?.[k]?.v) set(k, joinStory(get(k), d.story[k])); return S.led.length - n; },
    clear() { S = { v: 1, led: [], shift: 0 }; save(); },
  };
  return api;
}
if (typeof module !== 'undefined') module.exports = { open, KEY }; else root.NOUS_PASSPORT = { open, KEY };
})(this);
