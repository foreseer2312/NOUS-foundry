"""統計觸控走查。用法：python touch_report.py 檔1.json 檔2.json …（touch_walk.js 的輸出）"""
import json, sys
from collections import Counter, defaultdict
R = {r['i']: r for f in sys.argv[1:] for r in json.load(open(f))}.values()
STEP = ['鍍膜', '塗光阻', '曝光', '顯影', '蝕刻', '清洗', '測試', '封裝']; n = len(R)
print(n, '位', Counter(r['status'] for r in R), Counter(r['dev'] for r in R))
for r in R:
    if r['status'] != '走完': print('  沒走完', r['i'], r['dev'], next((e for e in r['ev'][::-1] if e['k'] == 'stuck'), None))
print('做出晶片', sum(r['s'].get('chips', 0) > 0 for r in R), '程式錯誤', sum(bool(r.get('errs')) for r in R))
# 每一道錯幾次；試 4 次以上才過＝錯 3 次以上
t = defaultdict(list)
for r in R:
    c = Counter(m[0] for m in r['s'].get('miss', []))
    for k in c: t[k].append(c[k])
print('做晶片每一道：', {k: f'錯過 {len(v)} 位，錯 3 次以上 {sum(x >= 3 for x in v)} 位' for k, v in t.items()})
who = lambda f: len({r['i'] for r in R for e in r['ev'] if f(e)})
phone = [r for r in R if r['H'] < 1000 and '平板' not in r['dev'] and '電腦' not in r['dev'] and '筆電' not in r['dev']]
print('手機', len(phone))
for k in ('一進來看不到', '滑不動', '沒反應', '按偏', '拖的時候頁面跑掉', '重開跑掉', '滑轉盤卻點進去'):
    c = defaultdict(set)
    for r in R:
        for e in r['ev']:
            if e['k'] == k: c[(e.get('node') if e.get('node') != 'chip' else '', e.get('note'))].add(r['i'])
    print(k, who(lambda e: e['k'] == k), '位', [(*a, len(v)) for a, v in sorted(c.items(), key=lambda x: -len(x[1]))[:16]])
off = defaultdict(list)
for r in phone:
    for e in r['ev']:
        if e['k'] == '一進來看不到' and (e.get('cid') if e.get('cid') is not None else 9) < 8: off[STEP[e['cid']]].append(e['off'])
print('手機上，每一道的按鈕離第一個畫面底邊多遠（中位數，點）', {k: (len(v), sorted(v)[len(v) // 2]) for k, v in off.items()})
print('按住噴時看得到（數字，剖面圖）', Counter(tuple(e['see']) for r in phone for e in r['ev'] if e['k'] == '按住噴'))
print('重開後首頁那行字', Counter((e.get('last') or '沒有')[:14] for r in R for e in r['ev'] if e['k'] == '重開').most_common(12), '進度一樣', Counter(e.get('same') for r in R for e in r['ev'] if e['k'] == '重開'))
print('每一段花的秒數（程式按很快，只看比例）', {p: round(sum(v) / len(v)) for p in ('story', 'chip', 'nine', 'hall') if (v := [e['sec'] for r in R for e in r['ev'] if e['k'] == '段落走完' and e['ph'] == p])})
