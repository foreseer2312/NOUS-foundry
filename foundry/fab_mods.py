"""學習模組 → Fab 半導體館（V4）。正本在 halls/<館>/modules/，台詞與說明在同一個資料夾的 FAB.yaml。
這裡把七型轉成 V4 本來就有的元件，只留學生看得到的欄位：
  q 題目（pick、num、mark，交給 quiz）  read 逐句看  look 逐站看線索  bench 先猜再拉滑桿  write 自己寫、自己對
模組的作答記成練習，不進程度、不發證明。"""
import json
import math
import re
from pathlib import Path

from . import modules as M
from . import yamlio
from .calc import q as qty

ROOT = Path(__file__).resolve().parents[1]
PAGE = {'semi': 'sources/prototypes/fab_v4/mods.data.js'}
LV = {'低': '易', '中': '中', '高': '難'}
KIND = {'講解': '同事來問', '探索': '走一圈', '實驗操作': '動手試', '解題': '算一題', '情境決策': '做決定', '閱讀標記': '核對報告', '製作／表達': '講給別人聽'}
UNIT = {'um': 'μm', '1/cm**3': '/cm³', '1/cm**2': '/cm²', 'cm**2': 'cm²', 'percent': '%', 'delta_degC': '°C', 'K': 'K', 'mtorr': 'mTorr', 'mtorr/min': 'mTorr/分鐘',
        'mtorr/分鐘': 'mTorr/分鐘', 'min': '分鐘', 'ohm': 'Ω', '1/K': '/°C'}
SHOWN = {'mV/dec', '°C', 'μm', '%', 'Ω/□', '個／cm²'}          # 名稱後面括號裡寫的就是單位


def clean(t: str) -> str:
    return re.sub(r'（M\d[^）]*）', '', t or '').strip()


def lvs(m: dict, part: str) -> dict:
    """steps 有標程度就照標的給；沒標的不寫，三種程度都給。"""
    for s in m.get('steps') or []:
        if s.get('part') == part and s.get('m'):
            got = [LV[x] for x in s['m']]
            return {} if len(got) == 3 else {'lv': got}
    return {}


def _pick(x: dict, why: str, hints: list, ctx: str = '') -> dict:
    """選擇題。options 是字串配 answer，或是 {text, best, consequence}。"""
    ops = x['options']
    if isinstance(ops[0], dict):
        ans, against = next(i for i, o in enumerate(ops) if o.get('best')), {i: clean(o['consequence']) + '。' for i, o in enumerate(ops) if o.get('consequence')}
        ops = [o['text'] for o in ops]
    else:
        ans, against = x['answer'], {}
    return {'type': 'pick', 'ctx': clean(ctx), 'q': clean(x.get('ask') or '你會怎麼選？'), 'opts': [clean(o) for o in ops], 'ans': ans, 'why': why, 'hints': hints,
            **({'against': against} if against else {})}


def _explain(m, b, w, hints):
    say, seg = [clean(s['say']) for s in b['script']], b.get('segments')
    out = []
    if b.get('predict'):
        out.append({'k': 'q', 'id': 'predict', 'use': 'guess', 'it': _pick(b['predict'], '往下看，就知道為什麼。', [])})
    for i, s in enumerate(seg or [{'lines': range(len(say))}]):
        part = f'segments.{i}'
        out.append({'k': 'read', 'steps': [say[j] for j in s['lines']], **lvs(m, part)})
        if s.get('check'):
            c = s['check']
            out.append({'k': 'q', 'id': f'check{i}', 'use': 'prac', 'it': _pick(c, '抓到重點了，往下走。', [clean(c['hint'])]), **lvs(m, part + '.check')})
    for k in ('transfer_easy', 'transfer', 'transfer_hard'):
        if b.get(k):
            t = b[k]
            out.append({'k': 'q', 'id': k, 'use': 'prac', 'it': _pick(t, w[k], hints, t.get('scene')), **lvs(m, k)})
    return out


def _explore(m, b, w, hints):
    g = b.get('guide')
    return [{'k': 'look', 'places': [[p['name'], clean(p['clue'])] for p in b['places']], 'need': b['needs'], **({'guide': clean(g['text'])} if g else {})},
            {'k': 'q', 'id': 'question', 'use': 'prac', 'it': _pick(b['question'], w['question'], hints)}]


def _solve(m, b, w, hints, fab):
    out = []
    for k in ('problem_easy', 'problem', 'problem_hard'):
        p = b.get(k)
        if not p:
            continue
        unit, by = (fab.get('unit') or {}).get(k, [UNIT.get(p['unit'], p['unit']), 1])
        v = M.value(p['vars'], p['calc'], p['unit']) / float(by)
        out.append({'k': 'q', 'id': k, 'use': 'prac', **lvs(m, k),
                    'it': {'type': 'num', 'ctx': clean(p['scene']), 'q': clean(p['ask']), 'value': float(f'{v:.6g}'), 'unit': unit, 'tol': max(p['tol'], .02), 'why': w[k], 'hints': hints,
                           'steps': [clean(s) for s in b['steps']]}})
    return out


def _decide(m, b, w, hints):
    out, d, s = [], b.get('demo'), b.get('scaffold')
    if d:
        out.append({'k': 'read', 'ctx': clean(d['scene']), 'steps': [clean(c) for c in d['criteria']], 'end': f"{clean(d['choice'])}。{clean(d['why'])}。", **lvs(m, 'demo')})
    if s:
        at = lvs(m, 'scaffold')
        for i, c in enumerate(s['criteria']):
            out.append({'k': 'q', 'id': f'crit{i}', 'use': 'prac', 'it': _pick(c, '有了這一點，往下想。', [clean(c['hint'])], s['scene']), **at})
        out.append({'k': 'q', 'id': 'scaffold', 'use': 'prac', 'it': _pick(s, w['scaffold'], hints, s['scene']), **at})
    at = lvs(m, 'scene')
    out.append({'k': 'q', 'id': 'main', 'use': 'prac', 'it': _pick(b, '接著，說說你的理由。', hints, b['scene']), **at})
    out.append({'k': 'write', 'id': 'reason', 'ask': clean(b['reason_prompt']), 'ref': w['main'], **at})
    out.append({'k': 'q', 'id': 'transfer', 'use': 'prac', 'it': _pick(b['transfer'], w['transfer'], hints, b['transfer']['scene']), **lvs(m, 'transfer')})
    return out


def lines(text: str) -> list[str]:
    """把報告切成一句一句，引號不拆開。"""
    out, cur, deep = [], '', 0
    for i, c in enumerate(text):
        cur += c
        deep += (c == '「') - (c == '」')
        if not deep and (c in '。？！；' or c == '」' and text[i - 1] in '。？！' or c == '，' and text[i - 1] == '」'):
            out.append(cur.strip())
            cur = ''
    return out + ([cur.strip()] if cur.strip() else [])


def _mark(text, keys, hints):
    ls = lines(clean(text))
    ans = sorted({next(i for i, x in enumerate(ls) if k['span'] in x) for k in keys})
    why = '<ul>' + ''.join(f"<li>「{k['span']}」：{clean(k['why'])}。</li>" for k in keys) + '</ul>'
    return {'type': 'mark', 'q': '哪幾句站不住腳？全部點出來。', 'lines': ls, 'ans': ans, 'why': why, 'hints': hints}


def _read(m, b, w, hints):
    out, d = [], b.get('demo')
    if d:
        out.append({'k': 'read', 'ctx': clean(d['text']), 'steps': [f"先圈出下結論的那一句：「{d['span']}」。", '再問：這個方向，和學過的關係一樣嗎？'], 'end': clean(d['why']) + '。', **lvs(m, 'demo')})
    out.append({'k': 'q', 'id': 'text', 'use': 'prac', 'it': _mark(b['text'], b['keys'], hints), **lvs(m, 'text')})
    if b.get('long_text'):
        out.append({'k': 'q', 'id': 'long', 'use': 'prac', 'it': _mark(b['long_text'], b['long_keys'], hints), **lvs(m, 'long_text')})
    return out


# ---------- 實驗：滑桿每一格是哪個值、算式轉成 JS ----------
def grid(v: dict, extra: list) -> list[float]:
    lo, hi = float(v['min']), float(v['max'])
    if v.get('log'):
        g = [float(f'{lo * (hi / lo) ** (i / 70):.2g}') for i in range(71)]
    else:
        raw = (hi - lo) / 100
        e = 10 ** math.floor(math.log10(raw))
        step = next(s * e for s in (1, 2, 5, 10) if s * e >= raw * .999)
        g = [i * step for i in range(math.ceil(lo / step - 1e-9), math.floor(hi / step + 1e-9) + 1)]
    return sorted({float(f'{x:.6g}') for x in [lo, hi, *g, *map(float, extra)] if lo <= x <= hi})


def _label(label: str, unit: str | None) -> tuple[str, str, float]:
    """名稱、單位、顯示時要乘的數。單位寫在名稱括號裡的，搬到數字後面。"""
    if '×10⁻⁶/°C' in label:
        return label.split('（')[0], 'ppm/°C', 1e6
    x = re.search(r'（([^（）]+)）$', label)
    if x and x[1] in SHOWN:
        return label[:x.start()], x[1], 1
    return label, UNIT.get(unit, unit or ''), 1


def _si(v: dict) -> float:
    x = qty(v['value'], M.unit_of(v.get('unit')))
    return float(x.to_base_units().magnitude if hasattr(x, 'to_base_units') else x)


def js_calc(md: dict) -> dict[str, str]:
    fn = {'ln': 'Math.log', 'log': 'Math.log', 'log10': 'Math.log10', 'exp': 'Math.exp', 'sqrt': 'Math.sqrt', 'pi': 'Math.PI'}
    sc = {k: _si({'value': 1, 'unit': v.get('unit')}) for k, v in md['vars'].items()}
    con = {k: _si(v) for k, v in (md.get('consts') or {}).items()}

    def name(x):
        n = x[0]
        return f'(d.{n}*{sc[n]!r})' if n in sc else f'({con[n]!r})' if n in con else fn[n]
    return {k: f"({re.sub(r'(?<![0-9.])[A-Za-z_]\w*', name, o['calc'])})/{_si({'value': 1, 'unit': o.get('unit')})!r}" for k, o in md['outputs'].items()}


def _bench(m, b, fab):
    md, tasks, goals = b['model'], b['tasks'], b.get('goals') or fab.get('goals') or []
    default = {k: v['default'] for k, v in md['vars'].items()}
    froms = [{**default, **f} for f in fab['from']]
    starts = [{**default, **(g.get('start') or {})} for g in goals]
    extra = {k: [default[k], *(x[k] for x in froms + starts), *(t['set'][k] for t in tasks if k in t['set'])] for k in md['vars']}

    def side(at, move):
        out = {}
        for k, v in md['vars'].items():
            la, u, by = _label(v['label'], v.get('unit'))
            g = grid(v, extra[k])
            out[k] = {'label': la, 'unit': u, 'by': by, **({'vals': g, 'at': g.index(float(f'{at[k]:.6g}'))} if k in move else {'fix': at[k]})}
        return out

    def outs(hide=()):
        return {k: dict(zip(('label', 'unit', 'by'), _label(o['label'], o.get('unit')))) for k, o in md['outputs'].items() if k not in hide}

    out, notes = [], {'tip': clean(b['control_hint']), 'premise': clean(md['premise'])}
    for i, (t, f) in enumerate(zip(tasks, froms, strict=True)):
        to = {**f, **t['set']}
        p = t['predict']
        out.append({'k': 'bench', 'id': f'task{i}', 'ask': clean(p['ask']), 'opts': [clean(o) for o in p['options']], 'ans': p['answer'], 'read': t['read'],
                    'vars': side(f, [k for k in to if to[k] != f[k]]), 'outs': outs(), 'to': {k: to[k] for k in to if to[k] != f[k]}, **(notes if not i else {}), **lvs(m, 'tasks')})
    for i, (g, s) in enumerate(zip(goals, starts)):
        out.append({'k': 'bench', 'id': f'goal{i}', 'ask': clean(g['ask']) + ('' if g['ask'].endswith('。') else '。'), 'read': g['read'], 'vars': side(s, [k for k in md['vars'] if k not in g['lock']]),
                    'outs': outs(g.get('hide', ())), 'goal': {k: g[k] for k in ('min', 'max', 'need') if k in g}, **lvs(m, 'goals')})
    return out


def _make(m, b, w, hints):
    return [{'k': 'write', 'id': 'prompt', 'ask': clean(b['prompt']), 'frame': [clean(s) for s in b['scaffold']], 'eg': clean(b['example']['case']),
             'check': [[clean(c['item']), clean(c['look_for'])] for c in b['checklist']], 'long': 1}]


def export(hall: str, root: Path = ROOT) -> dict:
    fab = yamlio.read(root / 'halls' / hall / 'modules' / 'FAB.yaml')
    mods, calc = [], {}
    src = M.load(hall, root)
    if miss := {k.split('SEMI-')[-1] for k in src} ^ set(fab):
        raise ValueError(f'FAB.yaml 和模組對不上：{sorted(miss)}')
    for mid, m in src.items():
        k, b, t = mid.split('SEMI-')[-1], m['body'], m['type']
        f, hints = fab[k], [clean(h['text']) for h in m['hints']][:2]
        w = {x: clean(y) for x, y in (f.get('why') or {}).items()}
        steps = (_explain(m, b, w, hints) if t == '講解' else _explore(m, b, w, hints) if t == '探索' else _solve(m, b, w, hints, f) if t == '解題' else
                 _decide(m, b, w, hints) if t == '情境決策' else _read(m, b, w, hints) if t == '閱讀標記' else _bench(m, b, f) if t == '實驗操作' else _make(m, b, w, hints))
        if t == '實驗操作':
            calc[k] = js_calc(b['model'])
        mods.append({'id': k, 'lp': k[:4], 'kind': KIND[t], 'name': f['name'], 'who': f.get('who') or station_who(hall, k, root), 'ask': f['ask'], 'done': f['done'], 'min': m['minutes'], 'steps': steps})
    return {'mods': mods, 'calc': calc}


WHO = {'u0': 'yan', 'u1': 'ma', 'u2': 'bo', 'u3': 'zha', 'u4': 'guang', 'u5': 'shen', 'u6': 'k', 'u7': 'feng', 'u8': 'kui'}     # 每一站的同事，和 st/u*.js 的 who 一樣


def station_who(hall: str, k: str, root: Path) -> str:
    return WHO[f'u{int(k[:2]) - 1}']


def files(hall: str, root: Path = ROOT) -> dict[Path, str]:
    d = export(hall, root)
    fns = ','.join(f'"{k}":{{{",".join(f"{o}:d=>{e}" for o, e in v.items())}}}' for k, v in d['calc'].items())
    body = json.dumps(d['mods'], ensure_ascii=False, separators=(',', ':'))
    return {root / PAGE[hall]: f'/* 由 halls/{hall}/modules/ 匯出（foundry module fab {hall}），不要手改 */\nvar FAB_MODS = {{"mods":{body},\n"calc":{{{fns}}}}};\n'
                               "if (typeof module !== 'undefined') module.exports = FAB_MODS;\n"}


def build(hall: str, root: Path = ROOT) -> list[Path]:
    out = files(hall, root)
    for p, t in out.items():
        p.write_text(t, encoding='utf-8')
    return list(out)
