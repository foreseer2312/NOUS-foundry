"""建 100 位虛擬學生（配額固定、其餘抽樣）。比例都是假設。用法：python personas.py 輸出資料夾 種子
種子每批要換新的；用過 20261225、31415926、27182818、57721566。"""
import json, random, sys
from pathlib import Path
D = Path(sys.argv[1]); D.mkdir(parents=True, exist_ok=True)
R = random.Random(int(sys.argv[2]))


def quota(d):
    xs = [k for k, n in d.items() for _ in range(n)]
    assert len(xs) == 100, len(xs)
    R.shuffle(xs)
    return xs


grade = quota({'國三': 10, '高一': 45, '高二': 30, '高三': 5, '大一': 10})
why = quota({'自己好奇點進來': 35, '朋友傳連結': 20, '老師或家長叫他試': 45})
game = quota({'幾乎不玩遊戲': 20, '手遊（抽卡、休閒）': 30, '競技遊戲（傳說、特戰）': 25, '劇情或 RPG': 25})
place = quota({'晚上在家，用手機': 45, '通勤或下課空檔，用手機': 25, '在家用電腦': 20, '學校電腦課或自習': 10})
clip = lambda v: max(1, min(5, round(v)))
P = []
for i in range(100):
    sci = clip(R.gauss({'自己好奇點進來': 3.7, '朋友傳連結': 2.9, '老師或家長叫他試': 2.6}[why[i]], 1))
    math = clip(R.gauss(2.9 + .35 * (sci - 3), .9))
    read = clip(R.gauss(3.4 if game[i] == '劇情或 RPG' else 2.6, 1))
    base = {'晚上在家，用手機': 18, '通勤或下課空檔，用手機': 9, '在家用電腦': 25, '學校電腦課或自習': 22}[place[i]]
    P.append(dict(id=f'S{i + 1:03d}', 年級=grade[i], 來的原因=why[i], 科學興趣=sci, 數理底子=math, 閱讀耐心=read, 平常玩什麼=game[i], 場合=place[i],
                  手上有空的分鐘=max(4, round(base * R.lognormvariate(0, .4)))))
(D / 'personas.json').write_text(json.dumps(P, ensure_ascii=False, indent=0))
for g in range(5):
    (D / f'p{g + 1}.json').write_text('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in P[g * 20:g * 20 + 20]) + '\n]')

