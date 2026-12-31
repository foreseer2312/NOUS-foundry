/* 真實的晶圓廠：內容。每一句的出處在 realism/evidence_litho.md（L-）和 evidence_chip.md（K-）。每行 25 字內。換內容改這裡，畫面在 real.js */
const REAL = {
  litho: { t: '印上圖案', hook: '線比光的波長還細，怎麼印出來的？', s: [
    { t: '先猜', pic: 'p_expo', l: ['這種機台的光，波長是 193 奈米。', '印出來的線，可以細到 43 奈米左右。', '想印得更細，可以改哪裡？'], ans: 1, guess: [
      ['照久一點', '照久只會更亮，線不會更細。<br>要換光，或換鏡頭。'],
      ['用更短的光，鏡頭收更多光', '對。波長越短、鏡頭收光越多，<br>能印的線越細。'],
      ['把光罩上的線畫細一點', '畫得再細，鏡頭跟不上，還是糊。<br>要換光，或換鏡頭。']] },
    { t: '換機台看看', l: ['按三台機台，看線變多細。'], f: '三張圖用同一個比例畫。數字是教學值。', gens: ['波長 193 奈米，鏡頭下面是空氣。', '一樣 193 奈米，鏡頭下多一層水。', '換成極紫外光，波長 13.5 奈米。'] },
    { t: '走一圈', l: ['一片晶圓在這一站，照這個順序走。'], steps: [['塗光阻', '高速旋轉，甩成薄薄一層，再烤一下。'], ['對準', '和下面那一層對準。'], ['曝光', '光帶著光罩的圖案，照在光阻上。'], ['顯影', '藥水洗掉一部分光阻，圖案就出來。'], ['檢查', '量線寬，也量有沒有對準。<br>不合格，洗掉光阻重印。']], f: '真的步驟更多。晶片有幾十層，會一直重來。' },
    { t: '誰在這裡上班', jobs: [['製程工程師', '找出印得好的條件，把良率拉高。'], ['設備工程師', '修故障、定期保養，讓機台穩定。'], ['原廠工程師', '把機台裝起來，之後升級和維護。']], f: '裝機工程師的徵才寫：機械、電子、物理、數學都行。' }],
    seen: '2026-12-31', src: [
      { t: '中山大學電機系：微影講義', u: 'https://ee.nsysu.edu.tw/service/doc/95DD11Y/Chapter%203c-photolithography.pdf' },
      { t: 'ASML：波長、鏡頭和線寬（英文）', u: 'https://www.asml.com/en/technology/lithography-principles/rayleigh-criterion' },
      { t: 'ASML 台灣：微影怎麼運作', u: 'https://www.asml.com/zh-tw/technology' },
      { t: '中山大學轉貼：曝光機裝機工程師徵才', u: 'https://ccd-osa.nsysu.edu.tw/p/404-1091-250610.php?Lang=zh-tw' },
      { t: '美光台中：製程工程師徵才，已下架（英文）', u: 'https://builtin.com/job/photo-duv-pe-engineer/8805350' },
      { t: '比薪水：設備工程師在做什麼', u: 'https://salary.tw/insights/article/TSMC_engineer' }] }
};
const DEV = {
  scan: { name: '曝光機', en: 'Lithography scanner', pic: 'm_wet', job: '用光把線路圖案，縮小印到晶圓上。',
    how: ['光罩是模板，圖案是晶片上的 4 倍大。', '鏡頭把圖縮小，印在光阻上。', '一次只印一小格，印完換下一格。', 'EUV 光連空氣都會吸收，<br>所以要抽真空，用鏡子代替鏡頭。'],
    th: ['', '用的光', '遊戲', '原廠'], rows: [['乾式', '193 奈米，經過空氣', '62', '65'], ['浸潤式', '193 奈米，多一層水', '43', '38'], ['EUV', '13.5 奈米，在真空裡', '12', '13']],
    note: '後兩欄是線寬，單位奈米。<br>遊戲用同一條公式算，是教學值。<br>原廠數字看機型和線的樣子，會有出入。',
    big: ['EUV 機台像一輛校車那麼大。', '報導寫的重量，從 150 到 180 噸都有。', '拆開來，要裝大約 40 個貨櫃。'],
    who: ['設備工程師修故障、做保養。', '製程工程師調條件，讓線印得準。', '原廠在台灣，有 1,600 多位客戶支援工程師。'],
    maker: ['EUV：全世界只有荷蘭的 ASML 做。', '浸潤式：ASML 和 Nikon。', '乾式：ASML、Nikon、Canon。'],
    seen: '2026-12-31', src: [
      { t: 'ASML：乾式機台 XT:1460K（英文）', u: 'https://www.asml.com/en/products/duv-lithography-systems/twinscan-xt1460k' },
      { t: 'ASML：浸潤式機台 NXT:1980Fi（英文）', u: 'https://www.asml.com/en/products/duv-lithography-systems/twinscan-nxt1980fi' },
      { t: 'ASML：EUV 機台（英文）', u: 'https://www.asml.com/en/products/euv-lithography-systems' },
      { t: 'ASML 台灣：在台灣工作', u: 'https://www.asml.com/zh-tw/workintechtaiwan' },
      { t: 'Nikon：曝光機產品線（英文）', u: 'https://www.nikon.com/business/semi/lineup/' },
      { t: 'Canon：曝光機產品線（英文）', u: 'https://global.canon/en/product/indtech/semicon/index.html' },
      { t: '路透：EUV 機台有多大（英文）', u: 'https://finance.yahoo.com/news/explainer-250-million-asml-printer-050227041.html' },
      { t: 'Laser Focus World：EUV 的重量（英文）', u: 'https://www.laserfocusworld.com/blogs/article/14039015/how-does-the-laser-technology-in-euv-lithography-work' },
      { t: '科技新報：林本堅談把晶片變小', u: 'https://technews.tw/2022/08/29/optical-lithography-burn-jeng-lin/' }] }
};
if (typeof module !== 'undefined') module.exports = { REAL, DEV };
