/* ── 開機 ── */
addEventListener('pagehide', () => log({ ev: 'leave' }));
const again = () => { if (S.node === 'film' || S.day >= now()) return false; if (S.node !== 'back') S.mid = S.node; log({ ev: 'return' }); go('back'); return true; };
document.addEventListener('visibilitychange', () => { if (!document.hidden) again(); });   // 分頁一直開著、隔天才切回來也算
if (!again()) { if (!N[S.node]) S.node = 'film'; go(S.node); if (S.node !== 'film') toast('接著上次的地方'); }
