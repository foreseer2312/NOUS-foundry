/* ── 開機 ── */
addEventListener('pagehide', () => log({ ev: 'leave' }));
/* 過了一夜：在故事裡就直接看結果；在小站裡，先問要去哪邊；在大廳、展示廳、晶片桌就不打擾 */
const again = () => { if (S.node === 'film' || S.day >= now()) return false; log({ ev: 'return' }); if (!dueOut()) return false; if (/^(lp|st|rep|prf:\d|rev|swall|mods?|at|map)/.test(S.node)) { S.mid = S.node; go('back'); } else if (S.node === 'back' || /^(home|off|bye:|X-|2-2$|prf:case)/.test(S.node)) go(dueAt()); else return false; return true; };
document.addEventListener('visibilitychange', () => { if (!document.hidden) again(); });   // 分頁一直開著、隔天才切回來也算
(Snd.on === null ? Snd.ask() : Promise.resolve()).then(() => { if (again()) return; if (!N[S.node]) S.node = 'hub'; if (S.node === 'back' && !dueOut()) S.node = 'home'; go(S.node); if (!['film', 'hub'].includes(S.node)) toast('接著上次的地方'); });
