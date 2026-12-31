"""統計試玩結果。用法：python report.py 資料夾（要有 personas.json、t1–5.jsonl、o1–5.jsonl）"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
D = Path(sys.argv[1]); load = lambda c: {r['id']: r for g in range(1, 6) for r in map(json.loads, filter(str.strip, (D / f'{c}{g}.jsonl').read_text().splitlines()))}
P = {p['id']: p for p in json.loads((D / 'personas.json').read_text())}; T, O = load('t'), load('o'); assert set(P) == set(T) == set(O), '人不齊'
S, E, H = '故事模式', '探索模式', '晶圓展示廳'
# 看結果前寫好的答案。T4 目前沒有這種地方；T7 證明在案件本和展示櫃都拿得到；T9 圖解在案件本和展示廳都有
KEY = dict(T1=[S], T2=[H], T3=[E], T4=[], T5=[H], T6=[E], T7=[S, H], T8=[H], T9=[S, H])
print('找得到嗎')
for k, a in KEY.items():
    print(' ', k, '沒有這種地方' if not a else f'第一下按對 {sum(r[k] in a for r in T.values())}', dict(Counter(r[k] for r in T.values()).most_common()), '把握', round(mean(r['sure'][k] for r in T.values()), 1))
print('  T10', Counter(r['T10'] for r in T.values()).most_common(), '擔心不見 4 分以上', sum(r['T11'] >= 4 for r in T.values()))
print('先進哪裡', Counter(r['first'] for r in O.values()).most_common(), '怎麼發現', Counter(r['turn'] for r in O.values()).most_common())
print('分得清楚', round(mean(r['map'] for r in O.values()), 2), Counter(r['map'] for r in O.values()))
print('在哪一段關掉', {k: round(mean(r['leave'][k] for r in O.values()), 3) for k in next(iter(O.values()))['leave']})
print('最後停在', Counter(r['quit']['at'] for r in O.values()).most_common(20))
print('再做一顆', round(mean(r['again'] for r in O.values()), 2)); by = defaultdict(set); kd = defaultdict(Counter)
for i, r in O.items():
    for s in r['stuck']: by[s['at'].split()[0]].add(i); kd[s['at'].split()[0]][s['kind']] += 1
print('寫了卡住的人', sum(bool(r['stuck']) for r in O.values()), '各區', {z: len({i for i, r in O.items() for s in r['stuck'] if s['at'][0] == z}) for z in 'HABCD'})
for a, v in sorted(by.items(), key=lambda x: -len(x[1]))[:40]: print('  ', len(v), a, dict(kd[a]))
print('卡住以後', Counter(s['do'] for r in O.values() for s in r['stuck']).most_common(8))
