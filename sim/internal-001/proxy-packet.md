# 內部裁決代答包：內部裁決 第 1 批（18 張）

你代替內部裁決者（敬欽）回答這一批卡。這些卡是兩位模擬專家各自盲答、意見不一的；每張卡下面附了兩位的答案與理由。
敬欽的原則：**嚴格：選嚴謹、嚴格、周全的那個做法**。照這個原則裁決：

1. **正確性從嚴**：說法要有出處、數字要對得上才算「對」；拿不準的事實不硬答，判準卡答「不確定」、決策卡答 "?"（留給 MVP 的外部專家）。
2. **先備強度從嚴**：拿不準是硬還是軟時，選硬（寧可多標一個缺口，不漏標）；但「沒有」的邊不要硬塞。
3. **規則從嚴**：規則要寫到邊界清楚、例外明列；有漏洞、會誤判、或說不清楚哪些情況適用的，答「要改」，reason 寫你會怎麼改寫（完整的一句規則）。
4. **決策從周全**：在選項裡選最嚴謹、最周全的做法（例：不倚賴地板以外的工具；要補台階就補；兩種方法都教、驗收用比較嚴的那種）；不為了省事選比較鬆的。
5. 每張卡都要寫 reason（一兩句，說為什麼這樣判；兩位模擬專家誰對、哪裡不夠嚴）。不要只照抄其中一位。

全部存成 JSON：{"by": "Claude（代敬欽・嚴格）", "answers": {"<編號>": {"answer": …, "reason": "…", "confidence": "高|中|低"}}}

## c2

回答格式："對" 或 "要改"（要改時，reason 寫你會怎麼說這條規則）

```
編號：c2（判準卡）
位置：兩館共用｜教學數值
標題：教學數值的規則
內容：
Agent（科學領域專家）依上一張卡，把您的判斷寫成這條規則，會套用到兩館所有教學數值：
規則：情境數值可以為了讓效果看得見而放大，但要同時做到：① 在情境裡寫出放大的理由；② 不違反物理定律；③ 算式與單位都對。〔門檻：用你在 c1 卡答的結果〕
可選：對／要改
問題：這條規則對嗎？
```

兩位模擬專家的答案（各自盲答）：

A、B 一致，和產線建議不同
・模擬專家 A（Claude，科學領域專家）選「要改」：代入 c1 的 3 倍，我會把規則寫成：「教學值先對照公開量測或官方規格；差 3 倍以內可以直接用；超過 3 倍，要在情境寫出理由，而且這個理由在物理上要能造成那個倍數（不只是不違反定律），算式與單位都對，並讓學生看得出是題目給的數字。」原規則的②太寬：每條 0.5 μW 不寫理由也沒違反任何定律；真正要檢查的是理由的量級對不對（例如熱錨定只到 4 K 才到得了每條約 0.9 μW）。｜原句：「Note that these estimates assume thermalization of outer conductor, dielectric, and center conductor at every temperatur」
・模擬專家 B（Gemini）選「要改」：情境數值若經放大應一律標明理由或縮放比例，文獻（2024年）指出未說明的誇大表徵是造成學生迷思概念的主因，不應放寬為未寫理由即可放大至 3 倍。｜原句：「The main factors include persistent use of the didactic model of transmission–reception, the influences of students' dai」

## c6

回答格式："A" 或 "B" 或 "兩個都可以" 或 "兩個都不行"

```
編號：c6（判準卡）
位置：半導體館 u6｜人物介紹
標題：朗繆爾的事蹟，寫到多強
內容：
查證結果：1928 年取名「電漿」有原論文；鞘層的分區是隨後一年才明確提出，諾貝爾官網的傳記沒有提到鞘層。
A　原句（現在）：1928 年，朗繆爾把發光的游離氣體取名為「電漿」，也發現電漿和器壁之間有一層薄薄的鞘層。
B　Agent（科學領域專家）的改寫：1928 年，朗繆爾把發光的游離氣體取名為「電漿」；他和同事接著描述了電漿和器壁之間那層薄薄的鞘層。
可選：A／B／兩個都可以／兩個都不行
問題：哪一種寫法可以？
```

兩位模擬專家的答案（各自盲答）：

A、B 不一致
・模擬專家 A（Claude，科學領域專家）選「兩個都不行」：鞘層不是 1928 年才發現，也不是取名電漿之後才描述：Mott-Smith 與朗繆爾 1926 年的論文就已描述電極外圍的「sheath」，綜述也把朗繆爾 1923 年的文章列為鞘層的出處。1928 年是「電漿」的命名；1929 年（與 Tonks）才把放電明確分成電漿區與鞘層區。所以 A 的「1928 年也發現」錯，B 的「接著描述」把先後顛倒。我會寫：「1928 年，朗繆爾把發光的游離氣體取名為『電漿』；在這之前，他和同事已經研究過電極周圍那層薄薄的『鞘層』。」｜原句：「it becomes surrounded by a symmetrical space-charge region or "sheath" of positive or of negative ions (or electrons)」
・模擬專家 B（Gemini）選「B」：朗繆爾於1928年提出「電漿」一詞，而電漿與器壁鞘層的系統性理論分區是他與同事湯克斯（Lewi Tonks）於1929年才進一步發表的，A選項將兩者皆綁定於1928年朗繆爾一人並不符合史實。｜原句：「The introduction of the terms sheath in 1923 and plasma in 1928 by Langmuir is described, followed by their use in the T」

## c9

回答格式："可以" 或 "要改" 或 "不確定"

```
編號：c9（判準卡）
位置：半導體館 u1｜工作實況
標題：IC 設計職缺的學歷
內容：
IC 設計公司，例如聯發科、瑞昱、聯詠。多數職缺要求電機、電子相關碩士
可選：可以／要改／不確定
問題：這句工作實況，可以嗎？
```

兩位模擬專家的答案（各自盲答）：

A、B 一致，和產線建議不同
・模擬專家 A（Claude，科學領域專家）選「可以」：經濟部（工業局／產業發展署）IC 設計產業人才供需調查寫明：所需人才多要求碩士以上（只有 DRAM 設計工程師例外）。114–116 年的需求表也把數位 IC 工程師的學歷列為碩士、學類為電機與電子工程。另外，聯詠職缺寫「碩士以上，電子、電機、資工…」，聯發科徵才文寫「歡迎碩士畢業，電機、電子、資工、通信等相關科系」，兩方以上互相印證。瑞昱公司頁寫「大學以上理工相關科系」，但那是全公司的通則。可以考慮補上「資工」與「依經濟部調查」，但不是必要。｜原句：「需之人才多要求具備碩士以上學歷」
・模擬專家 B（Gemini）選「可以」：國家發展委員會產業人才調查指出，IC 設計產業多數職務以碩士以上為主要門檻，且普遍要求電機電子等理工背景，敘述符合產業現況。｜原句：「整體而言，IC設計產業專業人才在學歷需求方面，多數職務以碩士以上教育程度為主要門檻，僅佈局工程師部分職缺仍可接受大專以上學歷。在科系背景方面，各項人才普遍要求具備電機電子工程、資訊技術、軟體開發、電算機應用或系統設計等理工相關學類背景。」

## c10

回答格式：{"0": "不用改" 或 "要改", "1": …}（每一句都要答）

```
編號：c10（判準卡）
位置：半導體館｜人物介紹
標題：新規則找出的 4 句
內容：
規則：「證明、寫下、發明、率先、第一個」這類動詞，要對到來源原句。這條規則來自先前改過的「蘭道爾證明 → 提出」。重查後找出這 4 句：
逐句（逐段）回答：
0. 1822 年，傅立葉寫下熱傳導定律：熱流和溫差成正比，和距離成反比。
1. 1837 年，卜瓦松寫下一條分布：稀少、隨機的事件，在一塊範圍裡出現 0 次的機率是 e^(−平均次數)。
2. 2012 年，法國里昂的團隊用一顆困在雙井位能中的小膠體粒子當作一位元記憶，證明抹除越慢，平均放熱越接近蘭道爾極限。
3. 2012 年，實驗第一次量到它。
可選：不用改／要改
問題：逐句決定：要不要改？
```

兩位模擬專家的答案（各自盲答）：

A、B 不一致
・模擬專家 A（Claude，科學領域專家）第 1 句「要改」、第 2 句「不用改」、第 3 句「不用改」、第 4 句「不用改」：0：傅立葉的導熱定義在 1807 年未出版的手稿就已提出，約 1811 年寫成梯度形式，1822 年是出書發表。「1822 年寫下」的時間對不上，改成「1822 年，傅立葉在《熱的解析理論》中發表熱傳導定律」。1：卜瓦松 1837 年的書確實把這個分布寫成二項分布的極限；句子沒說「第一個」，P(0) = e^(−平均次數) 也對。2：Bérut 等原文是「we establish that … the mean dissipated heat saturates at the Landauer bound」，實驗確立了這件事，用「證明」可以接受（想更保守可寫「證實」）；膠體粒子、雙井、一位元、越慢越接近都對。3：同一篇 Nature 摘要寫明在此之前這個原理「has not been verified experimentally so far」，所以「第一次量到」有來源。｜原句：「Nevertheless, this development presented in the 1807 unpublished memoire did not satisfy Fourier.」
・模擬專家 B（Gemini）第 1 句「不用改」、第 2 句「不用改」、第 3 句「要改」、第 4 句「不用改」：實驗研究在科學規範上應使用「驗證」或「證實」而非「證明」，其餘各句的動詞與史實描述皆準確對應原著與論文原句。｜原句：「Despite its fundamental importance for information theory and computer science, the erasure principle has not been verif」

## quantum-H2

回答格式：選項的 key（例如 "1"），拿不準就答 "?"

```
編號：quantum-H2（決策卡）
位置：量子館｜請林教授或 1 到 2 位量子工程師看
標題：工作實況：職缺、誤差更正、製造商這幾句和八張工作卡，沒有第一手來源
內容：
職缺句（八個單元同一句）、誤差更正句、製造商句，以及八個單元的工作卡，都沒有第一手來源。Agent 查到 2026 年 7 月廣達、緯創開缺等報導，方向大致對，但只有新聞。Agent 的改寫：職缺句前面加上「截至 2026 年，」。
【頁面上的原文】
研究機構與大學的量子電腦團隊（例如中央研究院）、企業的研究單位；國外則有大廠與新創的硬體團隊。台灣目前的量子職缺不多，主要在研究機構、大學實驗室與企業的研究單位；多數要求碩士以上。
誤差更正目前以國際大廠與大學的研究為主；它需要的是數學、資訊與物理的底子，不一定要有實驗室。
超導量子電腦都要靠稀釋冷凍機；主要的製造商在歐美，安裝、配線與日常維護則要靠在地的團隊。
選項：
"1"：照 Agent 的改寫加年份後放行
"2"：等訪談後再放行
"3"：先拿掉沒來源的句子
"?"：不確定，請找別人看
問題：這一項怎麼處理？
```

兩位模擬專家的答案（各自盲答）：

有人不確定
・模擬專家 A（Claude，科學領域專家）選「等訪談後再放行」：這三句與八張工作卡屬工作實況；研究規範要求公開職缺說明、官方訪談或工程師自述兩篇以上互相印證，沒有來源一律送審。我只查到 104 職場力文章（第三級）提到廣達、緯創徵才，沒有學歷門檻的原句；製造商只有付費市調摘要點名 Bluefors、Oxford Instruments。加「截至 2026 年」不會補上來源，所以不選 1。句子方向大致對，也沒發現錯誤，直接拿掉（選 3）損失太大，等訪談驗證後再放行。｜原句：「緯創此次大舉開出量子電腦職缺（104 職場力文章，第三級來源；搜尋摘錄）」
・模擬專家 B（Gemini）選「不確定」：工作卡、職缺與在地維護實況缺乏論文或官方規格等第一手來源佐證，無法引出原句支持放行或修改，依規則答不確定並請外部專家判定。｜沒有引原句

## quantum-R2

回答格式：選項的 key（例如 "1"），拿不準就答 "?"

```
編號：quantum-R2（決策卡）
位置：量子館｜事實卡
標題：卡諾 1824 年《論火的動力》：熱機與冷凍的理論上限
內容：
【事實卡的說法】
卡諾 1824 年《論火的動力》：熱機與冷凍的理論上限
【重查的意見】
錯誤
・卡諾在 1824 年並未算出 (Th − Tc) ÷ Tc 這一公式
・當時絕對溫標尚未建立（克耳文於 1848 年提出），卡諾在書中亦坦承尚不知道動力與溫度的具體函數關係，該公式是克勞修斯等人於 1850 年代完善熱力學第二定律後才推導出的
【建議改成】
修正為：卡諾在 1824 年提出了理想可逆循環與冷凍逆循環的極限原理，後續熱力學家（克勞修斯等人於 1850 年代）據此確立了理論下限公式：每從低溫 Tc（絕對溫度）搬走 1 J 的熱到高溫 Th，至少要花 (Th − Tc) ÷ Tc 的功
【看來源原句】
「Dans la chute du calorique la puissance motrice augmente sans doute avec la différence de température entre le corps chaud et le corps froid ; mais nous ignorons si elle est proportionnelle à cette différence. [...] À cette époque il n'existait pas encore de relation mathématique entre la puissance mécanique maximale théorique et la différence de température.」https://journals.openedition.org/bibnum/858
相關事實卡（起草時找到的原句）：
・F-QC-0020：卡諾 1824 年《論火的動力》：熱機與冷凍的理論上限｜原句：「（引書名）Réflexions sur la puissance motrice du feu」｜https://journals.openedition.org/bibnum/858（2026-12-12 查）
選項：
"1"：照建議改（開變更單把這段改掉，用到的題目自動重驗）
"2"：維持原文（重查的意見不成立，這段不動）
"3"：請別人重讀來源（交給第二位讀者看原始來源，再決定）
"?"：不確定，請找別人看
問題：另一個模型重查後，認為這段寫錯了。您怎麼處理？
```

兩位模擬專家的答案（各自盲答）：

A、B 不一致
・模擬專家 A（Claude，科學領域專家）選「維持原文」：事實卡只說 1824 年的書提出熱機與冷凍的理論上限，沒有說卡諾算出 (Th−Tc)/Tc；卡的備註也已註明那是由卡諾定理推得的現代寫法。卡諾書中確實討論把循環倒過來做：消耗動力，把熱由冷物體送回熱物體；他也用可逆性定義出動力最大的理想循環，所以『冷凍的上限』站得住。建議改寫加進『克勞修斯等人於 1850 年代確立公式』，沒有附第一手出處，算轉述加料。如果頁面正文把公式寫成卡諾本人算出，那是另一個頁面問題，不是這張卡的問題。｜原句：「Les opérations inverses seraient ici toutes possibles（Carnot 1824 原文，搜尋摘錄）；nous ignorons si elle est proportionnelle à c」
・模擬專家 B（Gemini）選「照建議改」：卡諾在 1824 年雖提出可逆循環極限原理，但明確表示尚不知道動力與溫差的具體數學關係，將絕對溫度的效率公式直接歸於卡諾並不符合史實，應照建議修正。｜原句：「Dans la chute du calorique la puissance motrice augmente sans doute avec la différence de température entre le corps cha」

## quantum-R4

回答格式：選項的 key（例如 "1"），拿不準就答 "?"

```
編號：quantum-R4（決策卡）
位置：量子館 u5｜量測與校正工程師｜今天的工作
標題：今天的工作：現在是早上，使用者的實驗一小時後開始。第一步該怎…
內容：
【頁面上的題目】
現在是早上，使用者的實驗一小時後開始。第一步該怎麼做？
・（頁面標的正解）先標記並避開，持續追蹤它的 T1
・照常放行，反正明天可能就好了
・立刻回溫，把整顆晶片拆下重做
說明：缺陷常會自己飄走。先避開、持續量，不讓使用者拿到不知情的壞數據，也不必為一顆量子位元停整台機器。
【重查的意見】
不精確
・「缺陷常會自己飄走」描述不精確，微觀物理上並非缺陷在實體空間中移動，而是材料介電層中的兩能階系統（TLS）缺陷躍遷頻率隨時間隨機漂移（spectral diffusion）脫離與量子位元的共振，且未向高中生指明這是超導量子計算脈絡
【建議改成】
說明：超導量子位元材料中的兩能階缺陷，其共振頻率常會隨時間漂移而脫離共振（使 T1 恢復）。先在排程避開該位元、持續追蹤監測，既不讓使用者拿到不知情的壞數據，也不必為一顆位元波動耗時將整台稀釋冷凍機回溫
【看來源原句】
「These defects fluctuate stochastically in frequency over time, drifting in and out of resonance with the qubit.」Physical Review Letters 121, 090502 (2018) / arXiv:1809.01043 (Fluctuations of Energy-Relaxation Times in Superconducting Qubits)
選項：
"1"：照建議改（開變更單把這段改掉，用到的題目自動重驗）
"2"：維持原文（重查的意見不成立，這段不動）
"3"：請別人重讀來源（交給第二位讀者看原始來源，再決定）
"?"：不確定，請找別人看
問題：另一個模型重查後，認為這段寫得不夠精確。您怎麼處理？
```

兩位模擬專家的答案（各自盲答）：

A、B 不一致
・模擬專家 A（Claude，科學領域專家）選「維持原文」：物理核心沒錯：TLS 缺陷的頻率會隨時間漂移，移進移出量子位元的共振，T1 會跟著起伏又恢復。『缺陷會自己飄走』正是業界的說法，Google 研究者自己也用加了引號的 'move' 描述。重查附的英文原句在論文摘要裡對不上。建議改寫加長了說明，又加進原文沒有的『排程』『稀釋冷凍機回溫耗時』等細節。真要更精確，只需最小改動成『缺陷的頻率常會自己飄走』，不必整段換掉。｜原句：「the energy-relaxation hot spots are not static, but “move” on timescales ranging from minutes to hours（Google AI Blog 20」
・模擬專家 B（Gemini）選「照建議改」：原文字面稱「缺陷常會自己飄走」容易誤導為空間位移，依文獻實為兩能階系統缺陷之躍遷頻率隨時間隨機漂移脫離共振，應採納建議以釐清物理機制。｜原句：「These defects fluctuate stochastically in frequency over time, drifting in and out of resonance with the qubit.」

## quantum-R5

回答格式：選項的 key（例如 "1"），拿不準就答 "?"

```
編號：quantum-R5（決策卡）
位置：量子館 u8｜量子演算法工程師｜今天的工作
標題：今天的工作：今天該怎麼回覆這家物流公司？
內容：
【頁面上的題目】
今天該怎麼回覆這家物流公司？
・（頁面標的正解）這個規模不划算，並說明多大才值得
・量子電腦一定比較快，建議馬上導入
・量子電腦永遠沒有用，不必再評估了
說明：誠實的答案有兩半：現在這個規模不划算；規模再大一萬倍、而且機器夠穩時，才開始有優勢。
【重查的意見】
查不到出處 要另一位讀者重讀原始來源，才能下結論。
選項：
"2"：維持原文（您確認原文沒問題，這段不動）
"3"：請別人重讀來源（交給第二位讀者看原始來源，再決定）
"?"：不確定，請找別人看
問題：另一個模型找不到這段的出處。您怎麼處理？
```

兩位模擬專家的答案（各自盲答）：

有人不確定
・模擬專家 A（Claude，科學領域專家）選「不確定」：原理有第一手支持：平方加速要等問題規模很大、而且有成熟的誤差更正，才有優勢（Babbush 2021）。但『規模再大一萬倍才開始有優勢』這個數字要用案件本身的數字才能驗證，盲答包裡看不到。拿 R6、R7 反推（每步 1 ms、傳統每步約 0.5 ns）：若案件基準是 N = 10¹²，交叉點約在 2.5 × 10¹²；規模大 100 倍（10¹⁴）時量子已經快 6 倍，和『一萬倍才開始』對不上。若基準是 10¹⁰ 才說得通。證據可能互相矛盾，請起草者或 A3 用案件數字跑 recalc 重驗。｜原句：「We conclude that quadratic speedups will not enable quantum advantage on early generations of such fault-tolerant device」
・模擬專家 B（Gemini）選「請別人重讀來源」：量子計算在小規模問題效能不如古典計算、需達特定問題交叉點規模且硬體穩定容錯才具優勢符合學理，但「規模再大一萬倍」查無通用文獻依據，應由第二位讀者核對原始出處。｜原句：「classical computers will thus always be faster for small problems and quantum advantage is realized beyond a problem-dep」

## quantum-R9

回答格式：選項的 key（例如 "1"），拿不準就答 "?"

```
編號：quantum-R9（決策卡）
位置：量子館 u4｜教學值
標題：教學值：到晶片的熱光子數（沒算衰減器自己的熱雜訊）
內容：
【頁面上的原文】
到晶片的熱光子數（沒算衰減器自己的熱雜訊）：頁面取 0.00125
【重查的意見】
不精確
・原文未交代訊號頻率（約 5 GHz）與初始室溫（約 300 K 下約有 1250 個熱光子）的前提，高中生無法得知 0.00125 的計算基準
・此數值僅計算室溫熱光子經衰減後的殘留量，未說明尚未計入各溫區衰減器自身的熱雜訊，亦未標明出處依據
【建議改成】
在典型 5 GHz 超導線路中，室溫（約 300 K）黑體輻射約有 1250 個熱光子；經過 60 dB 的衰減後，室溫傳入的熱光子剩下約 0.00125 個（若再計入各溫區衰減器自發的熱雜訊，總熱光子數仍維持在約 10⁻³ 量級）
【看來源原句】
「This is because a total attenuation of at least ∼60 dB is required to reduce blackbody radiation present in cables at room temperature to a level corresponding to a thermal photon occupation number of a few 10⁻³.」Sebastian Krinner et al., (2019), EPJ Quantum Technology, Section 2.2.1
選項：
"1"：照建議改（開變更單把這段改掉，用到的題目自動重驗）
"2"：維持原文（重查的意見不成立，這段不動）
"3"：請別人重讀來源（交給第二位讀者看原始來源，再決定）
"?"：不確定，請找別人看
問題：另一個模型重查後，認為這段寫得不夠精確。您怎麼處理？
```

兩位模擬專家的答案（各自盲答）：

A、B 不一致
・模擬專家 A（Claude，科學領域專家）選「維持原文」：重算：300 K、5 GHz 的熱光子數 n = 1/(e^{hf/kT}−1) ≈ 1250，乘上 60 dB（10⁻⁶）得 0.00125，正確。原文已經寫明『沒算衰減器自己的熱雜訊』，重查說『未說明』不成立；這也正是 Krinner 2019 的作法，他們同樣說明這樣算是忽略衰減器輻射的下限。這行是教學值設定，5 GHz、300 K 的前提在頁面參數裡（F-QC-0028）。建議改寫加進原文沒有的括號結論，屬轉述加料。｜原句：「A total attenuation of at least ∼60 dB is required to reduce room temperature blackbody radiation, present in cables the」
・模擬專家 B（Gemini）選「照建議改」：建議改法補足了 5 GHz 訊號頻率、300 K 室溫黑體輻射（約 1250 個熱光子）與 60 dB 衰減等計算前提，讓數值 0.00125 的物理推導依據清晰且完全契合文獻計算。｜原句：「This is because a total attenuation of at least ∼60 dB is required to reduce blackbody radiation present in cables at ro」

## quantum-R10

回答格式：選項的 key（例如 "1"），拿不準就答 "?"

```
編號：quantum-R10（決策卡）
位置：量子館 u1｜量子位元設計工程師｜研究者還在問
標題：研究者還在問：2025 年的諾貝爾物理獎，頒給四十年前在這種電…
內容：
【頁面上的原文】
2025 年的諾貝爾物理獎，頒給四十年前在這種電路上量到量子行為的三位物理學家。今天的問題是：同樣的電路，換成鉭、高品質矽基板這些新材料，相干時間還能再拉長多少？
【重查的意見】
不精確
・「今天」屬於隨時間改變的相對時間詞，未明確標註具體年份
・「這種電路」代名詞指代不明，未具體寫出是指超導電路（含約瑟夫森接面）
【建議改成】
2025 年的諾貝爾物理獎，頒給約四十年前在超導電路上量到量子行為的三位物理學家。截至 2026 年，物理學界關注的問題是：同樣的電路，換成鉭、高品質矽基板這些新材料，相干時間還能再拉長多少？
【看來源原句】
「The Nobel Prize in Physics 2025 was awarded jointly to John Clarke, Michel H. Devoret and John M. Martinis 'for the discovery of macroscopic quantum mechanical tunnelling and energy quantisation in an electric circuit'.」NobelPrize.org (The Nobel Prize in Physics 2025)
選項：
"1"：照建議改（開變更單把這段改掉，用到的題目自動重驗）
"2"：維持原文（重查的意見不成立，這段不動）
"3"：請別人重讀來源（交給第二位讀者看原始來源，再決定）
"?"：不確定，請找別人看
問題：另一個模型重查後，認為這段寫得不夠精確。您怎麼處理？
```

兩位模擬專家的答案（各自盲答）：

A、B 不一致
・模擬專家 A（Claude，科學領域專家）選「照建議改」：『今天的問題是』屬研究規範第 6 節的沒附年份時間詞（同『現在』），應該補年份。建議改寫只做三處小改：補『約』（1984–85 到 2025 約 40 年）、把『這種電路』具體化為『超導電路』（得獎實驗用的就是含約瑟夫森接面的超導電路），以及改成『截至 2026 年』。沒有新增錯誤事實，鉭加高阻矽基板也對得上 Bland 2025。｜原句：「for the discovery of macroscopic quantum mechanical tunnelling and energy quantisation in an electric circuit（Nobel Priz」
・模擬專家 B（Gemini）選「維持原文」：原文物理事實正確且教學語意清晰，重查意見所提之代名詞指代與時間詞純屬寫法偏好，不構成修改理由。｜原句：「In 1984 and 1985, John Clarke, Michel H. Devoret and John M. Martinis conducted a series of experiments with an electron」

## quantum-R12

回答格式：選項的 key（例如 "1"），拿不準就答 "?"

```
編號：quantum-R12（決策卡）
位置：量子館 u4｜微波控制工程師｜研究者還在問
標題：研究者還在問：每個量子位元都要好幾條線。有沒有辦法讓很多個量子…
內容：
【頁面上的原文】
每個量子位元都要好幾條線。有沒有辦法讓很多個量子位元共用一條線、或把控制電路直接搬進冰箱裡？
【重查的意見】
不精確
・「每個量子位元都要好幾條線」說法過於絕對，此配線瓶頸主要存在於超導或半導體自旋等固態量子硬體，離子阱或光學量子位元等系統並非如此
【建議改成】
以超導等固態系統來說，每個量子位元通常都要好幾條線。有沒有辦法讓很多個量子位元共用一條線、或把控制電路直接搬進冰箱裡？
【看來源原句】
「In superconducting and spin-qubit systems, each qubit typically requires multiple coaxial cables for control and readout, creating a severe wiring bottleneck inside the dilution refrigerator.」IEEE Spectrum / Nature Electronics（關於低溫量子計算布線瓶頸與 cryo-CMOS 控制晶片綜述
選項：
"1"：照建議改（開變更單把這段改掉，用到的題目自動重驗）
"2"：維持原文（重查的意見不成立，這段不動）
"3"：請別人重讀來源（交給第二位讀者看原始來源，再決定）
"?"：不確定，請找別人看
問題：另一個模型重查後，認為這段寫得不夠精確。您怎麼處理？
```

兩位模擬專家的答案（各自盲答）：

A、B 不一致
・模擬專家 A（Claude，科學領域專家）選「維持原文」：這段在 u4 微波控制工程師、整館以超導量子位元和稀釋冷凍機（『冰箱』）為情境，脈絡已經限定在超導系統，不會誤指離子阱。Krinner 2019 的配置是每顆量子位元各有驅動線與磁通線，讀取線由 6–7 顆共用，『好幾條線』在這個脈絡成立。重查附的原句只標『IEEE Spectrum / Nature Electronics 綜述』，沒有具體文章，我查不到這句原文，不能當依據。｜原句：「Drive lines are used for driving qubits with a microwave tone realizing single-qubit gates, and for driving readout reso」
・模擬專家 B（Gemini）選「照建議改」：原文將超導與自旋等低溫固態系統特有的配線瓶頸泛化至所有量子位元，在物理事實上過於絕對，照建議明確限定系統範疇更為精確。｜原句：「In superconducting and spin-qubit systems, each qubit typically requires multiple coaxial cables for control and readout」

## quantum-R14

回答格式：選項的 key（例如 "1"），拿不準就答 "?"

```
編號：quantum-R14（決策卡）
位置：量子館 u8｜量子演算法工程師｜研究者還在問
標題：研究者還在問：2019 年 Google 研究者的估計是：破解…
內容：
【頁面上的原文】
2019 年 Google 研究者的估計是：破解 2048 位元的 RSA 加密，要 2,000 萬個有雜訊的量子位元；2025 年同一位研究者的新估計降到不到 100 萬個。2026 年又有預印本宣稱，換一種編碼可以不到 10 萬個。演算法和誤差更正的進步，讓這條線一直在移動。
【重查的意見】
缺歸屬
・未指明 2019 年與 2025 年估計的具體研究者姓名（Google 研究員 Craig Gidney，2019 年係與 Martin Ekerå 合著）
・2026 年指出更換編碼可降至 10 萬個量子位元以下的預印本未具名發表團隊（Iceberg Quantum 團隊）
【建議改成】
2019 年 Google 研究員 Craig Gidney 等人的估計是：破解 2048 位元的 RSA 加密，要 2,000 萬個有雜訊的量子位元；2025 年 Gidney 的新估計降到不到 100 萬個。2026 年 Iceberg Quantum 團隊又有預印本宣稱，換用量子 LDPC 編碼可以不到 10 萬個。演算法和誤差更正的進步，讓這條線一直在移動
【看來源原句】
「In Gidney+Ekerå 2019, I co-published an estimate stating that 2048 bit RSA integers could be factored in eight hours by a quantum computer with 20 million noisy qubits. In this paper, I substantially reduce the number of qubits required. I estimate that a 2048 bit RSA integer could be factored in less than a week by a quantum computer with less than a million noisy qubits.」Craig Gidney, "How to factor 2048 bit RSA integers with less than a million noisy qubits", arXiv:2505.15917 (2025)
選項：
"1"：照建議改（開變更單把這段改掉，用到的題目自動重驗）
"2"：維持原文（重查的意見不成立，這段不動）
"3"：請別人重讀來源（交給第二位讀者看原始來源，再決定）
"?"：不確定，請找別人看
問題：另一個模型重查後，認為這段沒寫出是誰說的、哪一年的事。您怎麼處理？
```

兩位模擬專家的答案（各自盲答）：

A、B 不一致
・模擬專家 A（Claude，科學領域專家）選「維持原文」：原文已經寫出是誰估的、哪一年（『2019 年 Google 研究者』『2025 年同一位研究者』『2026 年預印本』），符合 E-QC-06 的要求；補人名、公司名是寫法偏好，學生不需要。數字都對：Gidney & Ekerå 2019 為 2,000 萬，Gidney 2025 不到 100 萬，Iceberg Pinnacle 2026 不到 10 萬。另外提醒（不屬本卡）：Gidney 2025 目前仍只有 arXiv 版、沒有期刊資訊，依 E-QC-06 建議另開變更補上『預印本』。｜原句：「I estimate that a 2048 bit RSA integer could be factored in less than a week by a quantum computer with less than a mill」
・模擬專家 B（Gemini）選「照建議改」：依規範公司與研究宣稱應明確指明發表者，建議修改精準補齊 Craig Gidney 等人、Iceberg Quantum 團隊及其採用的量子 LDPC 編碼，符合第一手論文文獻。｜原句：「In Gidney+Ekerå 2019, I co-published an estimate stating that 2048 bit RSA integers could be factored in eight hours by 」

## quantum-R17

回答格式：選項的 key（例如 "1"），拿不準就答 "?"

```
編號：quantum-R17（決策卡）
位置：量子館 u6｜量子誤差更正工程師｜現場在哪裡
標題：現場在哪裡：誤差更正目前以國際大廠與大學的研究為主；它需要的…
內容：
【頁面上的原文】
誤差更正目前以國際大廠與大學的研究為主；它需要的是數學、資訊與物理的底子，不一定要有實驗室。
【重查的意見】
缺歸屬
・「目前」為隨時間變動的說法，未標註具體年份
・宣稱「以國際大廠與大學的研究為主」及「不一定要有實驗室」為現況陳述與專家觀點，卻未說明是由誰或哪份調查提出，且缺乏事實卡來源
・未指明此處為「量子誤差更正」，若對象是高中生容易與古典通訊的錯誤更正碼混淆
【建議改成】
截至 2026 年，量子誤差更正的研究以國際大廠與大學為主；學者指出，投入這項研究需要扎實的數學、資訊與物理基礎，若從事理論或演算法研究，不一定需要自建實驗室
選項：
"1"：照建議改（開變更單把這段改掉，用到的題目自動重驗）
"2"：維持原文（重查的意見不成立，這段不動）
"3"：請別人重讀來源（交給第二位讀者看原始來源，再決定）
"?"：不確定，請找別人看
問題：另一個模型重查後，認為這段沒寫出是誰說的、哪一年的事。您怎麼處理？
```

兩位模擬專家的答案（各自盲答）：

有人不確定
・模擬專家 A（Claude，科學領域專家）選「不確定」：這句就是 H2 的『誤差更正句』，屬工作實況，查不到第一級來源，要等訪談。重查指出『目前』沒附年份是成立的，所以不能選 2 維持原文；但建議改寫憑空加了『學者指出』，沒有任何出處，屬捏造歸屬，不能選 1。也沒有原始來源可以重讀，選 3 沒有意義。跟 H2 一起交給真人或訪談決定。｜原句：「（查不到第一級來源；搜尋只找到 104 職場力等第三級文章，沒有談誤差更正人才的背景要求）」
・模擬專家 B（Gemini）選「維持原文」：單元已在量子館脈絡下，敘述符合產學現況且對學科背景要求陳述無誤；重查意見要求加上空泛的「學者指出」與偽精確年份純屬寫法偏好，不構成修改理由。｜原句：「PhD degree in Quantum Computing domain, such as Math, Physics, Computer Science, Electrical Engineering, or equivalent p」

## quantum-R19

回答格式：選項的 key（例如 "1"），拿不準就答 "?"

```
編號：quantum-R19（決策卡）
位置：量子館 u7｜量子編譯工程師｜案件
標題：案件：編譯器目前的排法
內容：
【頁面上的原文】
編譯器目前的排法
【重查的意見】
查不到出處 要另一位讀者重讀原始來源，才能下結論。
選項：
"2"：維持原文（您確認原文沒問題，這段不動）
"3"：請別人重讀來源（交給第二位讀者看原始來源，再決定）
"?"：不確定，請找別人看
問題：另一個模型找不到這段的出處。您怎麼處理？
```

兩位模擬專家的答案（各自盲答）：

A、B 不一致
・模擬專家 A（Claude，科學領域專家）選「維持原文」：『編譯器目前的排法』是案件裡的資料標籤，指這個情境中編譯器當下產生的位元配置與 SWAP 排法，不是對現實世界的現況宣稱，所以沒有要查的出處。概念本身正確：路由器會插入 SWAP，讓兩位元閘符合晶片的連接限制。標籤裡的『目前』指情境當下，不是要附年份的時間詞。｜原句：「It chooses SWAP gates one by one, according to a heuristic loss function designed to minimize the number of SWAP gates r」
・模擬專家 B（Gemini）選「請別人重讀來源」：原文缺乏出處與完整上下文而無法核實，同意依重查意見交由第二位讀者檢閱原始來源後再作決定。｜原句：「查不到出處 要另一位讀者重讀原始來源，才能下結論。」

## semi-R1

回答格式：選項的 key（例如 "1"），拿不準就答 "?"

```
編號：semi-R1（決策卡）
位置：半導體館｜事實卡
標題：室溫下的熱力學底線
內容：
【事實卡的說法】
室溫下的熱力學底線
【重查的意見】
不精確
・內文混入了與蘭道爾熱力學極限無關的量子穿隧機率題目（厚度從 2 nm 變 1 nm，穿隧機率變成幾倍），且該題目缺少位能障高度等參數
・說法標註之數字清單包含 59.5（通常指室溫 300 K 下次臨界擺幅的熱力學極限 59.5 mV/dec），但正文完全未出現該數字與相關說明
【建議改成】
蘭道爾原理本身的敘述與計算皆正確（300 K 下 kT ln2 約為 2.87 × 10⁻²¹ J）。建議刪除混入的穿隧機率題目；若欲保留數字 59.5，應在正文補充室溫 300 K 下電晶體次臨界擺幅的玻茲曼極限約為 59.5 mV/dec，否則應自數字清單移除 59.5
【看來源原句】
「This logical irreversibility is associated with physical irreversibility and requires a minimal heat generation, per machine cycle, typically of the order of kT for each irreversible function.」Rolf Landauer, 'Irreversibility and Heat Generation in the Computing Process', IBM Journal of Research and Development, 5(3), pp. 183-191 (1961)
相關事實卡（起草時找到的原句）：
・F-SEMI-0015：室溫下的熱力學底線｜原句：「」｜（ 查）
選項：
"1"：照建議改（開變更單把這段改掉，用到的題目自動重驗）
"2"：維持原文（重查的意見不成立，這段不動）
"3"：請別人重讀來源（交給第二位讀者看原始來源，再決定）
"?"：不確定，請找別人看
問題：另一個模型重查後，認為這段寫得不夠精確。您怎麼處理？
```

兩位模擬專家的答案（各自盲答）：

A、B 不一致
・模擬專家 A（Claude，科學領域專家）選「維持原文」：事實卡本身的兩個數字都對：程式重算 kT ln2（300 K）= 2.871×10⁻²¹ J、(kT/q)·ln10 = 59.53 mV/dec；領域包副本 F-SEMI-0015 的備註已寫出 59.5 的由來，所以「正文沒有 59.5」不成立。重查說的「混入的穿隧機率題」不在這張事實卡上，是用到這張卡的題目；那題若沒給位能障高度，就算不出倍數，應另外對那一題開單，不在這張卡的決策裡刪題。重查看到的「內文」我看不到，所以把握只到中。｜原句：「This logical irreversibility is associated with physical irreversibility and requires a minimal heat generation, per mac」
・模擬專家 B（Gemini）選「照建議改」：蘭道爾原理規範的是邏輯不可逆操作引發的熱力學耗散極限（約 kT），與量子穿隧機率無關，且卡片正文缺漏次臨界擺幅說明卻殘留數值 59.5，確實存在物理概念混淆與缺漏，應採納建議修正。｜原句：「This logical irreversibility is associated with physical irreversibility and requires a minimal heat generation, per mac」

## semi-R4

回答格式：選項的 key（例如 "1"），拿不準就答 "?"

```
編號：semi-R4（決策卡）
位置：半導體館 u5｜教學值
標題：教學值：電子遷移率
內容：
【頁面上的原文】
電子遷移率：頁面取 1200 cm²/V/s
【重查的意見】
查不到出處 要另一位讀者重讀原始來源，才能下結論。
選項：
"2"：維持原文（您確認原文沒問題，這段不動）
"3"：請別人重讀來源（交給第二位讀者看原始來源，再決定）
"?"：不確定，請找別人看
問題：另一個模型找不到這段的出處。您怎麼處理？
```

兩位模擬專家的答案（各自盲答）：

A、B 不一致
・模擬專家 A（Claude，科學領域專家）選「維持原文」：這是教學值，不需要事實卡，要看的是物理上合不合理。矽在室溫、輕摻雜時，電子遷移率上限約 1400 cm²/V·s；用 Masetti 模型程式重算，摻雜 5×10¹⁵～10¹⁶ cm⁻³ 時約 1260～1180，所以 1200 合理，前提是頁面講的是塊材矽。如果頁面把它當成 MOSFET 通道（反轉層）的遷移率，通常只有幾百，1200 就偏高，要改。我看不到 u5 的上下文，所以把握只到中。｜原句：「Mobility electrons ≤1400 cm2 V-1s-1」
・模擬專家 B（Gemini）選「請別人重讀來源」：室溫下本徵矽的電子遷移率標準值約為 1400 cm²/V·s，查無將 1200 cm²/V/s 作為通用教學值的第一手標準出處，應交由第二位讀者重讀原始來源確認。｜原句：「Mobility electrons, ≤1400 cm2 V-1s-1.」

## semi-R7

回答格式：選項的 key（例如 "1"），拿不準就答 "?"

```
編號：semi-R7（決策卡）
位置：半導體館 u6｜教學值
標題：教學值：蝕刻機保養後的壓升規格
內容：
【頁面上的原文】
蝕刻機保養後的壓升規格：頁面取 0.5 millitorr/minute
【重查的意見】
查不到出處 要另一位讀者重讀原始來源，才能下結論。
選項：
"2"：維持原文（您確認原文沒問題，這段不動）
"3"：請別人重讀來源（交給第二位讀者看原始來源，再決定）
"?"：不確定，請找別人看
問題：另一個模型找不到這段的出處。您怎麼處理？
```

兩位模擬專家的答案（各自盲答）：

有人不確定
・模擬專家 A（Claude，科學領域專家）選「維持原文」：0.5 mTorr/min 的數量級合理。Applied Materials 的腔體漏氣檢查專利把可接受上限寫成約 0.1～1 mTorr/min；另一件真空診斷專利寫 ≤2000 nTorr/min（2 mTorr/min）可接受。各機台、各廠的規格不同，題目要寫明這是情境給的規格。這句我只從搜尋摘錄讀到，沒能開啟專利全文逐字核對（patents.google.com、USPTO 全文不在網路白名單），所以把握低。｜原句：「The maximum acceptable leak value may be user input and in some embodiments is about 0.1 mTorr/minute to about 1 mTorr/m」
・模擬專家 B（Gemini）選「不確定」：半導體蝕刻機腔體測漏之壓升規格因機型容積與製程要求而異，查無權威公開標準或文獻將其固定規範為 0.5 millitorr/minute，因引不出第一手支持原句，依規則判定不確定。｜沒有引原句

## semi-R9

回答格式：選項的 key（例如 "1"），拿不準就答 "?"

```
編號：semi-R9（決策卡）
位置：半導體館 u3｜元件工程師｜研究者還在問
標題：研究者還在問：負電容的構想在 2008 年提出，2017 年已…
內容：
【頁面上的原文】
負電容的構想在 2008 年提出，2017 年已有二維材料元件量到遠低於 60 mV/dec 的擺幅。下一關：怎麼讓穿隧電晶體的電流夠大、讓負電容又穩又能量產？
【重查的意見】
缺歸屬
・「負電容的構想在 2008 年提出」未指明提出者為學者沙拉胡丁（Sayeef Salahuddin）與達塔（Supriyo Datta）
・「2017 年已有二維材料元件量到……擺幅」未指明是負電容元件且缺少實驗團隊歸屬（如杜克大學或普渡大學研究團隊）
・前文完全未提及「穿隧電晶體」，末句突然出現該技術挑戰，語意跳躍且缺乏背景交代
【建議改成】
學者沙拉胡丁（Sayeef Salahuddin）與達塔（Supriyo Datta）於 2008 年提出利用負電容突破電晶體物理極限的構想，2017 年杜克大學等團隊已成功在二維材料負電容元件量得低於 60 mV/dec 的擺幅。然而新技術仍面臨挑戰：如何讓穿隧電晶體的電流夠大，以及如何讓負電容電晶體既穩定又能量產？
【看來源原句】
「Sayeef Salahuddin and Supriyo Datta proposed the idea of including ferroelectric in MOSFET gate stack... (2008); In 2017, 2D MoS2 steep-slope and hysteresis-free NC-FETs were demonstrated by careful capacitance matching design.」Nano Letters (2008, 8(2), 405–410) & arXiv:1903.03062 / Nano Letters (2017, 17(8), 4801–4806)
選項：
"1"：照建議改（開變更單把這段改掉，用到的題目自動重驗）
"2"：維持原文（重查的意見不成立，這段不動）
"3"：請別人重讀來源（交給第二位讀者看原始來源，再決定）
"?"：不確定，請找別人看
問題：另一個模型重查後，認為這段沒寫出是誰說的、哪一年的事。您怎麼處理？
```

兩位模擬專家的答案（各自盲答）：

A、B 不一致
・模擬專家 A（Claude，科學領域專家）選「照建議改」：原句「構想在 2008 年提出」「2017 年已有元件量到」沒寫是誰、哪項研究，屬研究規範 §6 要改的寫法。建議補的歸屬都查得到：Purdue 新聞稿說構想是 Datta 與當時的博士生 Salahuddin 2008 年提出（Nano Lett. 8, 405）；2017 年 Duke（McGuire 等，Nano Lett. 17, 4801，最低 6.07 mV/dec）和 Purdue（Si 等）都做出 MoS₂ 負電容元件。「遠低於」改成「低於」是刪，可以接受。小瑕疵：「突破電晶體物理極限」宜寫成「讓擺幅低於傳統電晶體的 60 mV/dec 下限」，比較精確，可在變更單一併修。｜原句：「validating a theory proposed in 2008 by a team at Purdue」
・模擬專家 B（Gemini）選「維持原文」：原文已明確標註年份且物理陳述正確，重查意見要求補齊學者譯名與研究團隊機構僅屬寫作偏好，教學呈現上無需變更。｜原句：「Sayeef Salahuddin and Supriyo Datta proposed the idea of including ferroelectric in MOSFET gate stack... (2008); In 2017」
