/* ── 開機 ── */
addEventListener('pagehide', () => log({ ev: 'leave' }));
/* 過了一夜：在故事裡就直接看結果；在小站裡，先問要去哪邊；在大廳、展示廳、晶片桌就不打擾 */
const night = () => { if (S.node === 'film' || S.day >= now()) return ''; log({ ev: 'return' }); if (!dueOut()) return ''; if (/^(lp|st|rep|prf:\d|rev|swall|mods?|at|map)/.test(S.node)) { S.mid = S.node; return 'back'; }
  return S.node === 'back' || /^(home|off|bye:|X-|2-2$|prf:case)/.test(S.node) ? dueAt() : ''; };
const again = () => { const n = night(); if (n) go(n); return !!n; };
document.addEventListener('visibilitychange', () => { if (!document.hidden) again(); });   // 分頁一直開著、隔天才切回來也算
(Snd.on === null ? Snd.ask() : Promise.resolve()).then(() => { keepLast(night() || S.node); go('hub'); });   // 打開一律先到首頁，三個入口任選；上次的地方是一顆按鈕
