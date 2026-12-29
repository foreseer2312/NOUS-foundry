// node foundry/fab_src.js <檔.js> <名字…>：把題庫檔拆成「原樣保留的程式」和「資料」，JSON 印到 stdout。
// 資料是檔裡 const 名字 = {…} 或 STN.名字 = {…} 的值；函式存成 {$js: 原始碼}。其他的字（註解、輔助常數、匯出那一行）原樣留著。
const fs = require('fs'), path = require('path'), [file, ...names] = process.argv.slice(2), src = fs.readFileSync(file, 'utf8'), mod = require(path.resolve(file));
const ser = (v, at) => {
  if (typeof v === 'function') { const s = v.toString(); try { new Function(`return (${s})`); } catch (e) { throw Error(`${at} 的函式要寫成箭頭函式`); } return { $js: s }; }
  if (v === null || typeof v === 'string' || typeof v === 'boolean') return v;
  if (typeof v === 'number') { if (!Number.isFinite(v)) throw Error(`${at} 不是有限的數字`); return v; }
  if (Array.isArray(v)) return v.map((x, i) => ser(x, `${at}[${i}]`));
  if (Object.getPrototypeOf(v) !== Object.prototype) throw Error(`${at} 不是單純的資料`);
  return Object.fromEntries(Object.entries(v).map(([k, x]) => { if (x === undefined) throw Error(`${at}.${k} 是 undefined`); if (k === '$js') throw Error(`${at} 不能用 $js 當欄位名`); return [k, ser(x, `${at}.${k}`)]; }));
};
const parts = []; let at = 0;
for (const n of names) {
  const m = new RegExp(`(?:const ${n}|STN\\.${n}) = (?=[\\[{])`).exec(src.slice(at)); if (!m) throw Error(`${file} 找不到 ${n}`);
  const value = ser(mod[n] ?? mod, n), a = at + m.index + m[0].length, e = /\n[}\]];|[}\]];\n/.exec(src.slice(a)); if (!e) throw Error(`${file} 的 ${n} 要用頂格的 }; 或 ]; 收尾`);
  const b = a + e.index + e[0].length - (e[0].endsWith('\n') ? 2 : 1);   // 值寫到下一個頂格的 } 或 ]（寫成一行的，到行尾那個）
  parts.push({ js: src.slice(at, a) }, { name: n, value }); at = b;
}
parts.push({ js: src.slice(at) });
console.log(JSON.stringify(parts));
