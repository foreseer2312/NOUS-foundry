// 在原型頁面裡執行（Playwright page.evaluate）：把內容攤平成紀錄。
// 支援兩種頁面：
//   1. 館的原型：全域 UNITS（u0…u8），路徑寫法與試跑的依賴表相同，例如 u3.num[1].t、u6.case.data[1][1]；
//      牆的現況 WALLNOW[uid] 存成 uid.wallnow
//   2. 開場頁：全域 G（每日一猜），每題 { id, hall, title, o, a, why, more }
//      開場頁的「阿光的牆」：MW（數字組）與 mwSteps(v)（三格），歸在半導體館；第 2 組起路徑加 @v1
// 函式型的文字（p => `...`）用該單元的參數組算出來；極限挑戰的每個變體各算一次，路徑加 @v1、@v2。
// 牆（frontier）的第二輪 r2 用它自己的參數函式 r2.P(案件)，每個案件各算一次（frontier.r2@v1…）；
// 隱藏關 r3 依學生可選的假設值 k1 各算一次（frontier.r3@v1…），立場用佔位字。
(() => {
  const strip = s => String(s).replace(/<[^>]+>/g, '').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ').trim();
  const out = { kind: '', segments: [], items: [], params: [], errors: [] };
  const OPTKEYS = ['opts', 'o', 'cards', 'options'];
  const call = (f, P, path) => { try { return f(P); } catch (e) { out.errors.push({ path, error: String(e).slice(0, 160) }); return undefined; } };
  function asText(v, P, path) {
    if (typeof v === 'function') return asText(call(v, P, path), P, path);
    if (typeof v === 'string') return strip(v);
    if (typeof v === 'number') return String(v);
    return null;
  }
  function asNum(v, P, path) {
    if (typeof v === 'function') v = call(v, P, path);
    return typeof v === 'number' ? v : (Array.isArray(v) ? v : null);
  }
  function item(v, path, P) {
    const ok = OPTKEYS.find(k => Array.isArray(v[k]) || (k !== 'cards' && typeof v[k] === 'function'));
    const isQ = (typeof v.type === 'string' && /^G/.test(v.type)) || (ok && ('a' in v));
    if (!isQ) return;
    let opts = ok ? v[ok] : [];
    if (typeof opts === 'function') opts = call(opts, P, path) || [];
    const rec = { path, type: v.type || '', stem: asText(v.ask ?? v.q ?? v.title ?? '', P, path),
      options: (opts || []).map(o => Array.isArray(o) ? o.map(x => asText(x, P, path)).join('｜') : asText(o, P, path)),
      answer: null, unit: v.unit ? asText(v.unit, P, path) : '', why: asText(v.why ?? '', P, path) || '' };
    if ('ans' in v) rec.answer = asNum(v.ans, P, path);
    else if ('a' in v) rec.answer = asNum(v.a, P, path);
    if (v.type === 'GJ') rec.answer = { bad: v.bad ?? null };
    if (v.sci) rec.sci = true;                       // 數值題用「□ × 10^□」兩格輸入
    if (typeof v.tol === 'number') rec.tol = v.tol;  // 這題另設的容許誤差（沒寫就是頁面預設 ±10%）
    out.items.push(rec);
  }
  function walk(v, path, P, depth) {
    if (depth > 40 || v === null || v === undefined) return;
    if (typeof v === 'function') { const r = call(v, P, path); return walk(r, path, P, depth + 1); }
    if (typeof v === 'string') { const t = strip(v); if (t) out.segments.push({ path, text: t }); return; }
    if (typeof v === 'number' || typeof v === 'boolean') return;
    if (Array.isArray(v)) { v.forEach((x, i) => walk(x, `${path}[${i}]`, P, depth + 1)); return; }
    if (typeof v === 'object') {
      item(v, path, P);
      // 講解裡 k(鍵, 字) 對到同一段題目的鍵：作答前畫面是空格。seen 記學生作答前看到的字，審查照這個看
      const holes = Array.isArray(v.gaps) ? v.gaps.map(g => g && g.key).filter(Boolean) : [], raw = holes.length ? (typeof v.t === 'function' ? call(v.t, P, `${path}.t`) : v.t) : null;
      const seen = typeof raw === 'string' ? strip(raw.replace(/<span class="k" data-k="([^"]+)">([\s\S]*?)<\/span>/g, (m, key) => holes.includes(key) ? '⬚' : m)) : null;
      for (const k of Object.keys(v)) {
        if (['params', 'img', 'caseImg', 'lg', 'vis', 'preview', 'key', 'tg', 'type', 'lv', 'a', 'ans', 'bad', 'sets', 'vars', 'n', 'id', 'face', 'P'].includes(k)) continue;
        walk(v[k], path ? `${path}.${k}` : k, P, depth + 1);
        const last = out.segments[out.segments.length - 1];
        if (k === 't' && seen && last && last.path === `${path}.t` && seen !== last.text) last.seen = seen;
      }
    }
  }
  if (typeof UNITS !== 'undefined') {
    out.kind = 'units';
    for (const uid of Object.keys(UNITS)) {
      const U = UNITS[uid];
      const learn = U.sets ? (U.sets.learn || Object.values(U.sets)[0]) : {};
      let P = learn || {};
      try { if (typeof U.params === 'function') P = U.params(learn); } catch (e) { out.errors.push({ path: `${uid}.params`, error: String(e).slice(0, 160) }); }
      const nums = o => Object.fromEntries(Object.entries(o || {}).filter(([, x]) => typeof x === 'number'));
      // 牆的第二輪、隱藏關：參數常是 { R: { imm, euv } } 這種按路線分的物件，攤平一層存成 R.imm、R.euv（案件 cv 不重複存）
      const numsWall = o => Object.fromEntries(Object.entries(o || {}).filter(([k]) => k !== 'cv').flatMap(([k, x]) => typeof x === 'number' ? [[k, x]]
        : (x && typeof x === 'object' && !Array.isArray(x) ? Object.entries(x).filter(([, y]) => typeof y === 'number').map(([j, y]) => [`${k}.${j}`, y]) : [])));
      out.params.push({ unit: uid, set: 'learn', input: learn || {}, values: nums(P) });
      const { frontier, proof, ...rest } = U;
      // 隔天驗收的題目用各自的參數組（頁面是 U.params(P.set)），挖空版的 proofC 跟著同一組
      if (rest.gap && rest.gap.proofC) { const { proofC, ...g } = rest.gap; rest.gap = g; }
      walk(rest, uid, P, 0);
      (proof || []).forEach((PV, i) => {
        let PP = P;
        try { if (typeof U.params === 'function') PP = U.params(PV.set); } catch (e) { out.errors.push({ path: `${uid}.proof[${i}]`, error: String(e).slice(0, 160) }); }
        out.params.push({ unit: uid, set: `proof[${i}]`, input: PV.set || {}, values: nums(PP) });
        walk(PV, `${uid}.proof[${i}]`, PP, 0);
        if (U.gap && U.gap.proofC && U.gap.proofC[i]) walk(U.gap.proofC[i], `${uid}.gap.proofC[${i}]`, PP, 0);
      });
      // 同一份內容依變體各走一次；第 2 個起，路徑加 @v1、@v2
      const walkVar = (v, path, PP, i) => {
        const before = out.segments.length, beforeI = out.items.length;
        walk(v, path, PP, 0);
        if (i > 0) {
          for (const s of out.segments.slice(before)) s.path += `@v${i}`;
          for (const q of out.items.slice(beforeI)) q.path += `@v${i}`;
        }
      };
      if (frontier) {
        const { r2, r3, ...first } = frontier;
        const vs = frontier.vars && frontier.vars.length ? frontier.vars : [{}];
        vs.forEach((cv, i) => {
          let FP = { ...P, cv };
          try {
            if (typeof U.params === 'function') FP = { ...U.params({ ...((U.sets && (U.sets.frontier || U.sets.learn)) || {}), ...(cv.set || {}) }), cv };
          } catch (e) { out.errors.push({ path: `${uid}.frontier@v${i}`, error: String(e).slice(0, 160) }); }
          out.params.push({ unit: uid, set: `frontier@v${i}`, input: cv, values: nums(FP) });
          walkVar(first, `${uid}.frontier`, FP, i);
        });
        if (r2) {
          const rv = r2.vars && r2.vars.length ? r2.vars : [{}];
          rv.forEach((cv, i) => {
            let RP = { ...P, cv };
            try { if (typeof r2.P === 'function') RP = r2.P(cv); } catch (e) { out.errors.push({ path: `${uid}.frontier.r2@v${i}`, error: String(e).slice(0, 160) }); }
            out.params.push({ unit: uid, set: `frontier.r2@v${i}`, input: cv, values: numsWall(RP) });
            walkVar(r2, `${uid}.frontier.r2`, RP, i);
          });
        }
        if (r3) {
          const picks = Array.isArray(r3.k1) && r3.k1.length ? r3.k1 : [[undefined]];
          picks.forEach(([k1], i) => {
            let RP = { k1, stance: '（學生選的立場）' };
            try { if (typeof r3.fin === 'function') RP = { ...RP, ...r3.fin(RP) }; } catch (e) { out.errors.push({ path: `${uid}.frontier.r3@v${i}`, error: String(e).slice(0, 160) }); }
            out.params.push({ unit: uid, set: `frontier.r3@v${i}`, input: { k1 }, values: numsWall(RP) });
            walkVar(r3, `${uid}.frontier.r3`, RP, i);
          });
        }
      }
    }
  }
  // 牆的現況（WALLNOW[uid]：一句現況＋新聞），知識庫每月更新、最會過期，路徑寫成 u4.wallnow.line、u4.wallnow.news[0][1]
  if (typeof WALLNOW !== 'undefined' && WALLNOW && typeof WALLNOW === 'object') {
    for (const uid of Object.keys(WALLNOW)) walk(WALLNOW[uid], `${uid}.wallnow`, {}, 0);
  }
  if (typeof G !== 'undefined' && Array.isArray(G)) {
    out.kind = out.kind || 'daily';
    for (const g of G) {
      out.items.push({ path: g.id, hall: g.hall, type: 'daily', stem: strip(g.title), options: (g.o || []).map(strip), answer: g.a, why: strip(g.why || ''), more: strip(g.more || '') });
      for (const k of ['title', 'why', 'more']) if (g[k]) out.segments.push({ path: `${g.id}.${k}`, hall: g.hall, text: strip(g[k]) });
      (g.o || []).forEach((o, i) => out.segments.push({ path: `${g.id}.o[${i}]`, hall: g.hall, text: strip(o) }));
    }
  }
  if (typeof MW !== 'undefined' && Array.isArray(MW) && typeof mwSteps === 'function') {
    out.kind = out.kind || 'mwall';
    MW.forEach((v, i) => {
      const sfx = i ? `@v${i}` : '';
      out.params.push({ unit: 'mwall', set: `mwall@v${i}`, hall: 'semi', input: v, values: Object.fromEntries(Object.entries(v).filter(([, x]) => typeof x === 'number')) });
      let st = [];
      try { st = mwSteps(v); } catch (e) { out.errors.push({ path: `mwall${sfx}`, error: String(e).slice(0, 160) }); }
      st.forEach((g, j) => {
        const path = `mwall.steps[${j}]`;
        out.items.push({ path: path + sfx, hall: 'semi', type: g.type === 'choice' ? 'G4' : 'G2', stem: strip(g.q || ''),
          options: (g.opts || []).map(strip), answer: g.ans, unit: g.unit || '', why: strip(g.why || ''), ...(g.type === 'num' ? { tol: 0.05 } : {}) });
        for (const k of ['q', 'tool', 'why']) if (g[k]) out.segments.push({ path: `${path}.${k}${sfx}`, hall: 'semi', text: strip(g[k]) });
        (g.opts || []).forEach((o, k) => out.segments.push({ path: `${path}.opts[${k}]${sfx}`, hall: 'semi', text: strip(o) }));
      });
    });
  }
  if (!out.kind) out.errors.push({ path: '', error: '頁面沒有 UNITS 也沒有 G' });
  return out;
})()
