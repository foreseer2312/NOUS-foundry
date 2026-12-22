/* ── 開機 ── */
addEventListener('pagehide', () => log({ ev: 'leave' }));
if (S.node !== 'film' && S.day < now()) { if (S.node !== 'back') S.mid = S.node; log({ ev: 'return' }); go('back'); } else { if (!N[S.node]) S.node = 'film'; go(S.node); if (S.node !== 'film') toast('接著上次的地方'); }
