/* ── 開機 ── */
/* 舊存檔只搬一次：教過的在護照補一筆，隔天就能考；舊的證明標「舊版紀錄」，不算隔天證明。故事走到哪照留 */
const without = (o, ks) => Object.fromEntries(Object.entries(o).filter(([k]) => !ks.includes(k)));
const migrate = () => { if (S.mig) return; if (S.shift > P.shift) P.skip(S.shift - P.shift);
  const got = (lp, best, was) => P.rec({ lp, kind: 'old', best, was, item: 'old:' + lp }), known = new Set(Object.keys(TAUGHT).filter(id => S.sc[id]).flatMap(id => TAUGHT[id]));
  for (const id in LPS) { const e = lpOf(id); if (e.done) known.add(id); if (e.cert) got(LPN(id), e.gold ? 4 : 3, e.gold || e.cert); if (e.cert || e.try || e.pn) S.st[LPS[id].k].lp[id] = { ...without(e, ['cert', 'gold', 'gd', 'pf', 'try', 'pn']), old: 1 }; }
  CS.filter(n => S.cert?.[n]).forEach(n => cset(n).slots.forEach(s => got(s.lp, 3, S.cert[n]))); known.forEach(c => teach(c, { item: 'old' }));
  S = { ...without(S, ['cert', 'try', 'pq', 'half', 'm', 'shift']), due: S.due?.at ? null : S.due, L: S.L && without(S.L, ['ev']), mig: 1 }; save(); };
migrate();
/* 從護照直接進來：網址帶 #chal-題號，或 #proof-案子、學習點代號 */
const h0 = location.hash.match(/^#(chal|proof)-([\w-]+)$/), deep = h0 && `${h0[1] === 'chal' ? 'chal' : 'prf'}:${h0[2]}`; if (h0) history.replaceState(null, '', location.pathname + location.search); else if (/^chal:/.test(S.node)) S.node = 'home';
addEventListener('pagehide', () => log({ ev: 'leave' }));
/* 過了一夜：故事有結果就直接看；停在工作站的，先問要去哪邊 */
const again = () => { if (S.node === 'film' || S.day >= now()) return false; log({ ev: 'return' }); if (!dueOut()) return false; if (/^(lp|st|rep|prf|rev|swall|mods?):/.test(S.node)) { S.mid = S.node; go('back'); } else if (S.node === 'back' || /^(home|off|map|at:|bye:|X-|2-2$|prf:case)/.test(S.node)) go(dueAt()); else return false; return true; };
document.addEventListener('visibilitychange', () => { if (!document.hidden) again(); });   // 分頁一直開著、隔天才切回來也算
(Snd.on === null ? Snd.ask() : Promise.resolve()).then(() => { if (N[deep]) return go(deep); if (!again()) { if (!N[S.node]) S.node = 'film'; if (S.node === 'back' && !dueOut()) S.node = 'home'; go(S.node); if (S.node !== 'film') toast('接著上次的地方'); } });
