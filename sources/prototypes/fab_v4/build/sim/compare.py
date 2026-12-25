"""兩版比較（同一批人）。用法：python compare.py 線上版資料夾 新版資料夾；每個資料夾要有 o1.jsonl 到 o5.jsonl"""
import os, sys, re, random
from statistics import mean as _m
from collections import Counter
def mean(x):
    x = [v for v in x if v is not None]; return _m(x) if x else None
import ana
hit = lambda t, s: bool(re.search(r'(?<!\d)' + s + r'(?!\d)', t or ''))
D = [d for d in sys.argv[1:3] if os.path.exists(d + '/o5.jsonl')]; A = {d: ana.load(d) for d in D}
for d, R in A.items():
    V = list(R.values()); K = ['C1', 'C2', 'C3', 'C4', 'C5', 'C6']
    for s in ('1-3', '1-4'): print(d, len(V), s, '卡', sum(hit(r['stuck'], s) for r in V), '最想離開', sum(hit(r['worst'], s) for r in V), '最好', sum(hit(r['best'], s) for r in V))
    print('  關掉', {k: round(mean(r['leave'][k] for r in V), 4) for k in K}, '投入', {k: round(mean(r['eng'][k] for r in V), 2) for k in K})
    print('  一次放對', round(mean(r['solve1'] for r in V), 3), '自己解開', round(mean(r['mine'] for r in V), 2), '好懂', round(mean(r['easy'] for r in V), 2), '到停點', round(mean(ana.one(r)['reach'] for r in V), 3), Counter(r['pace'] for r in V))
    print('  卡', Counter(x for r in V for x in set(re.findall(r'(?<!\d)(1-\d)(?!\d)', r['stuck'] or ''))).most_common(6), '離開', Counter(x for r in V for x in set(re.findall(r'(?<!\d)(1-\d)(?!\d)', r['worst'] or ''))).most_common(6))
if len(D) > 1:
    a, b = A[D[0]], A[D[-1]]; ids = sorted(set(a) & set(b))
    for n, f in (('C3 關掉', lambda r: r['leave']['C3']), ('卡 1-3', lambda r: hit(r['stuck'], '1-3')), ('最想離開 1-3', lambda r: hit(r['worst'], '1-3')), ('最好 1-3', lambda r: hit(r['best'], '1-3')), ('一次放對', lambda r: r['solve1']), ('自己解開', lambda r: r['mine']), ('到停點', lambda r: ana.one(r)['reach'])):
        z = [f(b[i]) - f(a[i]) for i in ids if f(a[i]) is not None and f(b[i]) is not None]; random.seed(1)
        q = sorted(_m(random.choices(z, k=len(z))) for _ in range(2000)); print(n, '新減舊', round(_m(z), 4), '95%', round(q[50], 4), round(q[1949], 4))
    for k in ('stuck', 'worst', 'best'):
        print('\n#', k); [print(' ', b[i][k]) for i in ids if hit(b[i][k], '1-3')]
