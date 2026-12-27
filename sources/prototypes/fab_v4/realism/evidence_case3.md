# 證據包：第三案「下午三點之謎」（S1，2026-12-24）

只記找到什麼、沒找到什麼，不下判定。引句來自搜尋摘要，標「摘要層級」；沒有逐篇讀全文。

| # | 劇情或畫面要用的說法 | 找到的依據 | 層級 |
|---|---|---|---|
| E1 | 晶片越熱，漏電越多；漏電又變成熱 | Purdue，ICCAD 2006 論文集網址 cecs.uci.edu/~papers/iccad06/papers/7D_3.pdf："If heat cannot be dissipated effectively, a positive feedback between leakage power and temperature can result in thermal runaway."；arXiv 1806.06180："Higher temperature, in turn, leads to an exponential increase in leakage power." | 摘要 |
| E2 | 有沒有停得住的溫度，要看散熱和漏電 | arXiv 1806.06180：要有穩定的固定點才不會失控；同篇 Purdue：封裝熱阻與可容忍的最大漏電互相取捨 | 摘要 |
| E3 | 每顆晶片漏電不同，都在製程變異裡 | US11164806／US10061331：漏電隨製程變異，失控的起點每顆不同 | 摘要 |
| E4 | 送修時在室溫測都正常，回去又壞 | "no trouble found/could not reproduce" 是常見代碼（Qi、Ganesan、Pecht 2008，Microelectronics Reliability 48(5) 663–674；另一篇 FPGA 焊點研究）；間歇故障可由溫度變化引發 | 摘要 |
| E5 | 在溫控箱裡加熱、通電、接線量測 | Thermotron：側邊的接線孔讓纜線與熱電偶穿出箱外，用矽膠塞封住；TestEquity 155、107 桌上型有左右接線孔 | 摘要 |
| E6 | 用超音波掃描找封裝裡的空隙，不用拆 | JPL／Sonoscan：C-SAM 是找 "air gaps"（脫層、裂、空洞）的首選；探頭來回掃描，樣品浸在水裡；空氣和固體的交界反射很強 | 摘要 |
| E7 | 空洞在畫面上是亮的 | 有來源把強反射歸為空洞；另一張 C-mode 圖白色代表黏好。顏色依閘門與調色盤而定 | 摘要，來源不一 |
| E8 | 晶片和金屬蓋之間有導熱材料；有空洞，熱比較難出去 | US10529645："TIM delamination can create voids with air … which reduce the thermal conductivity between the IC die(s) and the lid." | 摘要 |
| E9 | 遊戲機在太熱時會自己關機；建議室溫 5 到 35 度 | iFixit Xbox Series X："+5ºC to +35ºC"；Switch 官方日本支援頁轉述：超過 35°C 會警告；多台主機過熱會自動關機 | 摘要 |
| E10 | 熱的測試花時間、花錢，有些產品少做 | 專利與產業文章：升溫的等待時間佔測試機時間，另加高溫箱會提高測試成本 | 摘要 |

## 教學值（沒有量測對應，由程式重算）
- 晶片溫度 T ＝ 室溫 ＋ R ×（50 ＋ L × 2^((T − 25) ÷ 18)）。溫度到 100 度就關機。
- L：25 度時的漏電。正常 2 W，這一顆 3 W，規格上限 3.2 W（審計後從 3.5 改低：3.5 W 單獨在 35 度也會關機，和故事不合）。每 18 度變兩倍（和元件站 300 → 340 K 約 4.6 倍接近）。
- R：正常 0.60，散熱層缺一塊時 0.69（多 15%）。缺口 4%，規格上限 5%，正好在最熱的地方上面。
- 室溫 25：正常 59.5、這一台 72.3。室溫 35：正常 72.5、只有漏電多 79.9、只有缺口 81.8、兩個都有沒有穩定點，會超過 100。

## 缺口
- 沒找到「4% 缺口讓熱阻多 15%」的量測。
- 沒找到「某一款遊戲機晶片只在 25 度測」的公開資料，是故事設定。
- 85 度漏電約 10 倍（從 25 度算）是由上面的教學式算的，不是引用。
- 八種職務的日常只用現有九站的內容；各職務對應科系查到的資料不完整，不寫進遊戲。
