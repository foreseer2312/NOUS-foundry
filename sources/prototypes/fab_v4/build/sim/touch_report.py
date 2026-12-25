import glob, json, re, sys
from collections import Counter, defaultdict

pat = sys.argv[1] if len(sys.argv) > 1 else 'all_*.json'
R = sorted((r for f in glob.glob(pat) for r in json.load(open(f))), key=lambda r: r['i'])
print('人數', len(R), Counter(r['status'] for r in R))
for r in R:
    if r['status'] != '走完':
        print('  ', r['i'], r['dev'], r['drag'], r['status'], r['ev'][-1])
print('走完第三案', sum('T4' in (r['s'].get('fin') or '') for r in R), '寫方向卡', sum((r['s'].get('dir') or 0) > 0 for r in R),
      '家人圖片', Counter(e.get('note') for r in R for e in r['ev'] if e['k'] == '家人圖片'))
print('三張證明', Counter(len(r['s'].get('cert') or {}) for r in R), '選擇隔天／不等', Counter(r['rest'] for r in R))
who = defaultdict(set); cnt = Counter()
for r in R:
    for e in r['ev']:
        if e['k'] in ('tap', 'drag', '連點', 'storyDone', '實驗到位', '家人圖片'):
            continue
        k = (e['k'], e.get('node') if e['k'] not in ('畫面外',) else '', e.get('note', ''), e.get('a', '') or (re.sub(r':.*', '', str(e.get('hit', ''))) if e['k'] == '按偏' else ''))
        who[k].add(r['i']); cnt[k] += 1
for kind in dict.fromkeys(k[0] for k in who):
    z = sorted(((len(v), cnt[k], k[1:]) for k, v in who.items() if k[0] == kind), reverse=True)
    print(f'\n== {kind}：{len({i for k, v in who.items() if k[0] == kind for i in v})} 人')
    for x in z[:9]:
        print('  ', x[0], '人', x[1], '次', x[2])
T = Counter(); H = Counter()
for r in R:
    for e in r['ev']:
        if e['k'] == 'tap':
            T[e['note']] += 1; H[e['note']] += e['hit'] != 'ok' and e['hit'] != 'nav'
print('\n點按總數', sum(T.values()), '按偏率', f'{sum(H.values()) / sum(T.values()):.2%}', [(k, f'{H[k] / T[k]:.0%}', T[k]) for k in T if T[k] > 30 and H[k] / T[k] > .02])
D = defaultdict(Counter)
for r in R:
    c = Counter(e['note'] for e in r['ev'] if e['k'] == 'drag' and not e.get('id'))
    for k, v in c.items():
        D[k][v] += 1
print('拉滑桿試了幾次', {k: dict(sorted(v.items())) for k, v in D.items()})
print('實驗最多調幾次', max((e['tries'] for r in R for e in r['ev'] if e['k'] == '實驗到位'), default=0))
s = sorted(e['sec'] for r in R for e in r['ev'] if e['k'] == 'storyDone')
print('走完劇情', len(s), '人')
