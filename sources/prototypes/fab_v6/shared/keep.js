/* 把進度帶走、接回來。一段文字，複製貼上；網頁作品裡不能下載檔案。
   show(html) 開視窗；toast(字) 說一聲；done() 接回之後做什麼 */
(function (root) {
const esc = t => String(t).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c])), $ = s => document.querySelector(s);
function text(show, toast, title, lines, t) {
  show(`<h2>${title}</h2>${lines.map(l => `<p>${l}</p>`).join('')}<textarea id="tx" readonly aria-label="${title}">${esc(t)}</textarea><button type="button" class="btn" id="cp">複製</button>`);
  $('#cp').onclick = async () => { const x = $('#tx'); x.select(); try { await navigator.clipboard.writeText(x.value); toast('複製好了'); } catch (e) { toast('請長按文字，自己複製'); } };
}
const out = (P, show, toast) => text(show, toast, '存一份', ['複製這段文字，貼到自己的筆記裡。', '換手機、清掉瀏覽器，用「接回進度」貼回來。', '你在終章寫的那句話，只留在這台裝置。'], P.dump());
function back(P, show, done) {
  show('<h2>接回進度</h2><p>貼上之前存的那段文字。兩邊的紀錄會合在一起。</p><textarea id="tx" aria-label="貼上存的文字"></textarea><p id="msg" role="status"></p><button type="button" class="btn" id="go">接回來</button>');
  $('#go').onclick = () => { const n = P.load($('#tx').value.trim()); if (n === null) return $('#msg').textContent = '這段文字讀不出來，原本的沒有動。'; if (n === 'slot') return $('#msg').textContent = root.NOUS_SLOT ? '這是自己的進度，不能接進測試模式。' : '這是測試模式的存檔，不能接進自己的進度。'; done(n); };
}
root.NOUS_KEEP = { text, out, back };
})(this);
