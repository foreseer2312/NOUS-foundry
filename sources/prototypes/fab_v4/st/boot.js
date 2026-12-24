/* ── 開機 ── */
addEventListener('pagehide', () => log({ ev: 'leave' }));
/* 過了一夜：故事有結果就直接看；停在工作站的，先問要去哪邊 */
const again = () => { if (S.node === 'film' || S.day >= now()) return false; log({ ev: 'return' }); if (!dueOut()) return false; if (/^(lp|st|rep|prf|rev|swall):/.test(S.node)) { S.mid = S.node; go('back'); } else if (S.node === 'back' || /^(home|off|map|at:|bye:|X-|2-2$)/.test(S.node)) go(dueAt()); else return false; return true; };
document.addEventListener('visibilitychange', () => { if (!document.hidden) again(); });   // 分頁一直開著、隔天才切回來也算
(Snd.on === null ? Snd.ask() : Promise.resolve()).then(() => { if (!again()) { if (!N[S.node]) S.node = 'film'; if (S.node === 'back' && !dueOut()) S.node = 'home'; go(S.node); if (S.node !== 'film') toast('接著上次的地方'); } });
