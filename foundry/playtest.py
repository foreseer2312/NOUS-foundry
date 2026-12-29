"""試玩紀錄彙整。內測面板「複製試玩紀錄」存成的 .json 放進同一個資料夾，算出：
每章（半導體館連同每一站）開始幾人、走完幾人、沒走完的停在哪一幕；隔天和一週內回來幾人；證明過了幾人；玩幾分鐘；同事找你幫忙（學習模組）做了幾人。
兩館同一個格式。量子館的紀錄用節點 ch:<章> 分章；半導體館每筆紀錄自己帶 c（哪一章、哪一站），停在哪就看最後進的節點。
同一個人交好幾份，只算最新一份。用面板跳過日子的人，不算進回來和證明。"""
import json
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from statistics import median


def _load(folder):
    best, bad = {}, []
    for f in sorted(Path(folder).glob('*.json')):
        try:
            d = json.loads(f.read_text(encoding='utf-8'))
            if d['kind'] != 'nous.playlog':
                raise ValueError(d['kind'])
        except (ValueError, KeyError, TypeError):
            bad.append(f.name)
            continue
        if d['id'] not in best or d['at'] > best[d['id']]['at']:
            best[d['id']] = d
    return [best[k] for k in sorted(best)], bad


def summary(folder):
    people, bad = _load(folder)
    ch = defaultdict(lambda: {'start': 0, 'done': 0, 'stop': Counter()})
    proof = defaultdict(lambda: {'n': 0, 'ok': 0})
    back1 = back7 = 0
    mods = defaultdict(lambda: {'start': 0, 'done': 0, 'q': 0, 'right': 0})
    sim = [p['id'] for p in people if any(e.get('sim') for e in p['led'])]
    for p in people:
        scenes, seen, did = {}, set(p['fin']) | set(p['ch']), {}
        for e in p['ev']:
            c = e.get('c') or (e['node'][3:] if e['node'].startswith('ch:') else '')
            if c:
                seen.add(c)
                if e['ev'] == 'scene':
                    scenes[c] = e['id']
                elif 'c' in e and e['ev'] == 'enter':
                    scenes[c] = e['node']
            if e['ev'] in ('mod_start', 'mod_done'):      # 同一件做好幾次，只算第一次
                did.setdefault(e['id'], {}).setdefault(e['ev'], e)
        for mid, d in did.items():
            mods[mid]['start'] += 1
            if 'mod_done' in d:
                mods[mid]['done'] += 1
                mods[mid]['q'] += d['mod_done'].get('q', 0)
                mods[mid]['right'] += d['mod_done'].get('right', 0)
        for c in seen:
            ch[c]['start'] += 1
            if c in p['fin']:
                ch[c]['done'] += 1
            else:
                ch[c]['stop'][scenes.get(c, '還沒進第一幕')] += 1
        if p['id'] in sim:
            continue
        gaps = [(date.fromisoformat(d) - date.fromisoformat(p['days'][0])).days for d in p['days'][1:]]
        back1 += 1 in gaps
        back7 += any(1 <= g <= 7 for g in gaps)
        sets = defaultdict(list)
        for e in p['led']:
            if e['kind'] == 'proof' and not e.get('imp'):
                sets[e['pid'], e.get('ver')].append(bool(e['ok']))
        for (pid, ver), oks in sets.items():
            if len(oks) >= 2:      # 兩題都交了才算考過一次
                k = f'{pid.split("#")[0]} {ver}'
                proof[k]['n'] += 1
                proof[k]['ok'] += all(oks)
    return {'n': len(people), 'back1': back1, 'back7': back7, 'min': round(median(p['act'] for p in people) / 60) if people else 0,
            'ch': {c: {**v, 'stop': dict(v['stop'])} for c, v in sorted(ch.items())}, 'proof': dict(sorted(proof.items())), 'mods': dict(sorted(mods.items())), 'sim': sim, 'bad': bad}


def lines(r):
    m = r['n'] - len(r['sim'])
    out = [f'{r["n"]} 人；玩的時間中位數 {r["min"]} 分鐘', f'隔天回來 {r["back1"]}／{m} 人；一週內回來 {r["back7"]}／{m} 人', '', '章　開始　走完　沒走完的停在哪一幕']
    out += [f'{c}　{v["start"]}　{v["done"]}　' + ('、'.join(f'{s}（{n} 人）' for s, n in sorted(v['stop'].items(), key=lambda x: (-x[1], x[0]))) or '無') for c, v in r['ch'].items()]
    out += ['', '證明（兩題都對才算過）'] + ([f'{k}：{v["ok"]}／{v["n"]} 人' for k, v in r['proof'].items()] or ['還沒有人考'])
    if r['mods']:
        out += ['', '同事找你幫忙（只當練習）　開始　做完　第一次就對'] + [f'{k}　{v["start"]}　{v["done"]}　{v["right"]}／{v["q"]} 題' for k, v in r['mods'].items()]
    if r['sim']:
        out += ['', '用面板跳過日子，回來和證明不計：' + '、'.join(r['sim'])]
    if r['bad']:
        out += ['', '讀不出來的檔案：' + '、'.join(r['bad'])]
    return out
