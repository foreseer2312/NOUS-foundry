"""案子檔（halls/<館>/cases/*.yaml）與各館共用的證明規則（rules/proof.yaml）。

案子檔是內容的唯一正本，`foundry cases build` 匯出三份：網頁資料、graph/cases.yaml（哪一題驗哪個學習點、
在哪幾幕教過）、內容快照（給關卡查）。網頁只放播放器，不放內容。

  c0.yaml…       一章一檔（目前只有量子館用）：cards 工具卡、intro 亮出那年的圖時學姊講的背景、scenes 每一幕的步驟、door 樓梯口、redo 每一格補救時回到哪一幕
  proof.yaml、proof-*.yaml  隔天證明題（一多就照單元分檔，讀的時候接在一起）：slots 每一格驗哪個學習點、證明上的句子；items 每一題（ver：A 第一次、B 重考、W 隔週）
  challenge.yaml 極限挑戰

一幕的步驟：
  [貓, 話]、[貓:哼, 話]、[學姊, 話]（解說的人，用對講機講）、['*', 字幕]
  art     換圖
  card    出工具卡（記成教過卡上的 lp）
  note    一張紙條：by 誰寫的、t 內容、paw 有爪印、keep 收進案件簿的代號
  keep    把一件事記進案件簿
  show    看一張卡片
  me      學生選一句回：直接列選項，或 key＋opts（記住選了什麼）、item＋ans（算一題）；do 是選了以後的事
  menu    挑著來：items 每一項 do（或 seq，每按一次換一段）；must 一定會看到、min 至少幾件、until 做到什麼才能走、count 按一次貓就偷偷多數一次
  pick／slide／phrase／seal  先猜，再照學生說的真的跑一次（use）：item、kind（guess 教之前、pred 教過之後）、lp、
          答案和分類（opts＋ans＋cls、zones、slots＋cls、貼住哪幾顆）、re 每一類的回話、tries 幾次、demo 都沒通時的示範
  catch   抓包：claim 貓說的話、hit 哪幾張紀錄對不起來、add 沒收到時補哪一張、only 只給挑哪幾張（樣式）、re 回話
  bench   動手：use 是哪一種工作台，goal 做到什麼程度，tell 做到什麼時誰說什麼，hint 一直沒過時的提示，
          skip＋fix 試幾次後自己擺好，grade 這次動手也算一題，save 記住結果
  re      依前面選了什麼回話
  write   寫一句話；do 是寫了以後的事，{note} 是學生寫的那句（沒寫就跳過）
  rest    一章中間存一次，只放在一幕的最後：說一聲「存好了」，不打斷
  bet     跟貓打賭，只放在樓梯口的最後：key 記住押了哪個，ans 是答案，每個選項的 cat 是貓押第幾個（不能一樣）、do 是貓的回話，
          out 是結果，回來的第一個畫面會說；late 是當下還不說誰贏
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

from . import yamlio
from .model import ROOT

SHARED = Path('sources/prototypes/shared')
PAGE = {'quantum': ('qc_box', 'qc.', 'sources/prototypes/fab_quantum/cases.js'),
        'semi': ('fab_v4', 'p4.', 'sources/prototypes/fab_v4/proof.data.js')}
VERS = ('A', 'B', 'W')
NOTE = '由 halls/{}/cases/ 匯出（foundry cases build），不要手改'
BANNED = [('——', '破折號'), ('認證', '認證'), ('檢定', '檢定'), ('他', '他'), ('她', '她')]
TEXT_SKIP = {'item', 'kind', 'lp', 'cls', 'use', 'goal', 'fig', 'art', 'card', 'said', 'zones', 'heat', 'tags', 'grade', 'save', 'fix', 'over', 'until',
             'key', 'c', 'hit', 'add', 'id', 'segs', 'qs', 'stops', 'keys', 'boxes', 'only', 'ans', 'count'}


def _js(name: str, value, note: str) -> str:
    return (f'/* {note} */\nvar {name} = {json.dumps(value, ensure_ascii=False, separators=(",", ":"))};\n'
            f"if (typeof module !== 'undefined') module.exports = {name};\n")


def rules_js(root: Path = ROOT) -> str:
    y = yamlio.read(root / 'rules' / 'proof.yaml')
    return _js('NOUS_RULES', {k: y[k] for k in ('version', 'proof', 'model', 'kinds')},
               '由 rules/proof.yaml 匯出（foundry cases build），不要手改')


# ---------- 讀 ----------
def load(hall: str, root: Path = ROOT) -> dict:
    d = root / 'halls' / hall / 'cases'
    ch = [yamlio.read(p) for p in d.glob('c[0-9]*.yaml')]
    prs = [yamlio.read(p, {}) or {} for p in [d / 'proof.yaml', *sorted(d.glob('proof-*.yaml'))] if p.exists()]   # 證明題照單元分檔
    ch = sorted(ch, key=lambda c: c['order'])
    at = {c['id']: k for k, c in enumerate(ch)}                      # 格子照章的順序排，不照檔名（同一章裡照寫的順序）
    return {'ch': ch, 'slots': sorted((s for pr in prs for s in pr.get('slots') or []), key=lambda s: at.get(s['case'], len(at))), 'items': [i for pr in prs for i in pr.get('items') or []],
            'chal': (yamlio.read(d / 'challenge.yaml', {}) or {}).get('items') or []}


def steps(ch: dict):
    """每一步：(幕, 步驟)；選單、回話、分支裡面的也算。"""
    def walk(x):
        if isinstance(x, dict):
            yield x
        for y in x.values() if isinstance(x, dict) else x if isinstance(x, list) else ():
            yield from walk(y)
    for sc in [{'id': 'intro', 'steps': ch.get('intro') or []}] + ch['scenes'] + [{'id': 'door', 'steps': ch['door'].get('steps') or []}]:
        for x in walk(sc['steps']):
            yield sc, x


def taught(ch: dict, lp: str) -> list[str]:
    """哪幾幕出過教這個學習點的工具卡（先猜和動手不算教）。"""
    return sorted({sc['id'] for sc, x in steps(ch) if lp in (ch['cards'].get(x.get('card'), {}).get('lp') or [])})


def _of(d: dict, case: str, slot: str, ver: str) -> dict | None:
    return next((i for i in d['items'] if (i['case'], i['slot'], i['ver']) == (case, slot, ver)), None)


# ---------- 匯出 ----------
def graph_cases(hall: str, root: Path = ROOT) -> dict:
    """graph/cases.yaml：只有結構，沒有題目和答案。"""
    d, (page, pre, _), ev = load(hall, root), PAGE[hall], {}
    chs = {c['id']: c for c in d['ch']}
    for case in dict.fromkeys(s['case'] for s in d['slots']):
        ss = [s for s in d['slots'] if s['case'] == case]
        ev[f'{case}.p'] = {
            'format': 'proof', 'target': '案', 'versions': sum(all(_of(d, case, s['slot'], v) for s in ss) for v in VERS),
            'lp': list(dict.fromkeys(s['lp'] for s in ss)), 'can': [{'text': s['can'], 'lp': s['lp']} for s in ss],
            'slots': {s['slot']: {'lp': [s['lp']], 'taught': s.get('taught') or (taught(chs[case], s['lp']) if case in chs else []),
                                  'items': [f'{pre}proof.{i["id"]}' for v in VERS if (i := _of(d, case, s['slot'], v))]} for s in ss}}
    return {'hall': hall, 'page': page, 'note': f'由 halls/{hall}/cases/ 匯出（foundry cases build），不要手改。items 依序是第一次、重考、隔週。', 'events': ev}


def _naive(hall: str, root: Path) -> dict:
    """每一版沒學過的人的作答：both 兩題都對、each 單題答對的比例；題目改過（簽章不同）就不算數。"""
    from . import graph
    runs = (yamlio.read(root / 'halls' / hall / 'graph' / 'naive.yaml', {}) or {}).get('runs') or {}
    items = {i['path']: i for i in _items(hall, root)}
    return {k: r for k, ids in graph.case_versions(graph_cases(hall, root)).items()
            if (r := runs.get(k)) and r.get('sig') == graph._naive_sig(items, ids)}


def sets(hall: str, root: Path = ROOT) -> list[dict]:
    d, nv, out = load(hall, root), _naive(hall, root), []
    chs = {c['id']: c for c in d['ch']}
    names = (yamlio.read(root / 'halls' / hall / 'cases' / 'proof.yaml', {}) or {}).get('names') or {}
    keep = ('type', 'ctx', 'q', 'opts', 'ans', 'reasons', 'rans', 'unit', 'tol', 'why', 'src')
    for case in dict.fromkeys(s['case'] for s in d['slots']):
        ss, vers = [s for s in d['slots'] if s['case'] == case], {}
        for k, v in enumerate(VERS):
            its = [_of(d, case, s['slot'], v) for s in ss]
            if all(its):
                vers[v] = {'sit': its[0]['sit'], 'naive': (r := nv.get(f'{case}.p#{k + 1}') or {}).get('both'),
                           'items': [{**{f: i[f] for f in keep if f in i}, **({'value': i['ans_value']} if i['type'] == 'num' else {}),
                                      **({'lv': i['src'].split('#')[1]} if i.get('src') else {}),
                                      **({'naive_item': n} if (n := (r.get('each') or {}).get(f'{PAGE[hall][1]}proof.{i["id"]}')) is not None else {})} for i in its]}
        redo = chs.get(case, {}).get('redo') or {}
        out.append({'id': f'{"qc" if hall == "quantum" else hall}.{case}', 'case': case, 'hall': hall, 'kind': 'case',
                    'name': names.get(case) or chs[case]['name'],
                    'slots': [{'id': s['slot'], 'lp': s['lp'], 'can': s['can'], **({'redo': redo[s['slot']]} if s['slot'] in redo else {})} for s in ss], 'vers': vers})
    return out


def challenges(hall: str, root: Path = ROOT) -> list[dict]:
    keep = ('id', 'title', 'after', 'lp', 'ctx', 'q', 'opts', 'ans', 'reasons', 'rans', 'why', 'stuck', 'can', 'hints')
    return [{'hall': hall, 'type': 'tier', **{k: c[k] for k in keep if k in c}} for c in load(hall, root)['chal']]


def _light(st: dict) -> dict:
    """護照頁用的：只有題號，沒有題目和答案（原題從學生自己的紀錄讀）。"""
    return {**{k: st[k] for k in ('id', 'case', 'hall', 'kind', 'name')}, 'slots': [{k: s[k] for k in ('id', 'lp', 'can')} for s in st['slots']],
            'vers': {v: {'naive': x['naive'], 'items': [{'src': i['src']} if i.get('src') else {} for i in x['items']]} for v, x in st['vers'].items()}}


def _code(lp: str) -> str:
    return lp.split('-')[-1]


def catalog(root: Path = ROOT) -> dict:
    """兩館的目錄：單元（圓章）、每組證明題、極限挑戰、跨館能力。護照頁和兩館共用。"""
    units, st, chal = [], [], []
    for hall, pre in (('semi', 'semi'), ('quantum', 'qc')):
        d = load(hall, root)
        u = (yamlio.read(root / 'halls' / hall / 'cases' / 'stations.yaml', {}) or {}).get('units') or []
        can = {lp: t for x in u for lp, t in (x.get('can') or {}).items()} | ({s['lp']: s['can'] for s in d['slots']} if hall == 'quantum' else {})
        for x in u:
            lps = [lp for lp in can if _code(lp)[:2] == x['id']]
            if lps:                                   # 還沒有證明題的單元不畫
                units.append({'id': f'{pre}.u{int(x["id"])}', 'hall': hall, 'name': x['name'], 'lps': [{'lp': lp, 'can': can[lp]} for lp in lps]})
        for lp, t in ((lp, t) for x in u for lp, t in (x.get('can') or {}).items()):      # 工作站：一個學習點兩題，兩版；重考沒用掉的那版留給隔週
            st.append({'id': f'semi.s{_code(lp)}', 'case': _code(lp), 'hall': 'semi', 'kind': 'station', 'name': t,
                       'slots': [{'id': str(k), 'lp': lp, 'can': t} for k in (1, 2)], 'vers': {v: {'naive': None, 'items': [{}, {}]} for v in 'AB'}})
        mine = [_light(x) for x in sets(hall, root)]
        st += mine
        by = {lp: x['id'] for x in mine for s in x['slots'] for lp in [s['lp']]}
        chal += [{**{k: c[k] for k in ('id', 'title', 'hall', 'lp', 'can', 'after') if k in c}, 'star': next(iter([f'{pre}.{c["after"]}'] if c.get('after') else [by.get(lp) for lp in c['lp'] if lp in by]), None)}
                 for c in challenges(hall, root)]
    for x in [x for u in units for x in u['lps']] + [x for s in st for x in s['slots']]:      # 半導體館的句子在遊戲裡另加「我」，護照直接印
        x['can'] = x['can'] if x['can'].startswith('我') else '我' + x['can']
    sk = yamlio.read(root / 'rules' / 'skills.yaml', {}) or {}
    return {'units': units, 'sets': st, 'chal': chal, 'skills': [x for x in sk.get('skills') or [] if x.get('agree', 0) >= sk['min_agree']]}


def exports(hall: str, root: Path = ROOT) -> dict[Path, str]:
    """這一館要匯出的檔：網頁資料、graph/cases.yaml。"""
    d, note = load(hall, root), NOTE.format(hall)
    data = {'sets': sets(hall, root), 'chal': challenges(hall, root)}
    if d['ch']:
        pages = [{k: c[k] for k in ('id', 'tag', 'name', 'year', 'part', 'odd', 'intro', 'scenes', 'door') if k in c} for c in d['ch']]
        data = {'cards': {k: v for c in d['ch'] for k, v in c['cards'].items()}, 'ch': pages, **data}
    return {root / PAGE[hall][2]: _js('CASES' if d['ch'] else 'FAB_PROOF', data, note),
            root / 'halls' / hall / 'graph' / 'cases.yaml': yamlio.dump(graph_cases(hall, root))}


def build(root: Path = ROOT) -> list[Path]:
    out = {root / SHARED / 'rules.data.js': rules_js(root), root / SHARED / 'catalog.data.js': catalog_js(root)}
    for hall in PAGE:
        out.update(exports(hall, root))
    for p, t in out.items():
        p.write_text(t, encoding='utf-8')
    return list(out)


def catalog_js(root: Path = ROOT) -> str:
    return _js('NOUS_CATALOG', catalog(root), '由兩館的 cases/ 和 rules/skills.yaml 匯出（foundry cases build），不要手改')


# ---------- 內容快照 ----------
def _items(hall: str, root: Path) -> list[dict]:
    pre, one, out = PAGE[hall][1], lambda t: re.sub(r'\s*\n\s*', '', t or '').strip(), []
    d = load(hall, root)
    for i in d['items'] + [{**c, 'type': 'tier', 'chal': 1} for c in d['chal']]:
        stem = one(i.get('ctx')) + i['q']
        r = {'path': f'{pre}{"chal" if i.get("chal") else "proof"}.{i["id"]}', 'type': {'tier': 'V4T', 'num': 'G2', 'pick': 'G4'}[i['type']], 'stem': stem,
             'options': i.get('opts') or [], 'answer': i['ans_value'] if i['type'] == 'num' else i['ans'], 'unit': i.get('unit') or '', 'why': one(i['why'])}
        if i['type'] == 'num':
            r['tol'] = i['tol']
        if i['type'] == 'tier':
            r['more'] = {'reasons': i['reasons'], 'reason': i['rans']}
        out.append(r)
    return out


def _texts(x, path: str):
    """步驟裡學生看得到的字：(路徑, 字)。"""
    if isinstance(x, str):
        yield path, x
    elif isinstance(x, list):
        if len(x) == 2 and isinstance(x[0], str) and (x[0] in ('*', '學姊') or x[0].startswith('貓')) and isinstance(x[1], str):
            yield path, x[1]
        else:
            for i, y in enumerate(x):
                yield from _texts(y, f'{path}[{i}]')
    elif isinstance(x, dict):
        for k, y in x.items():
            if k == 'tell':                      # [條件, 誰, 話…]
                for i, c in enumerate(y):
                    yield from ((f'{path}.tell[{i}][{n}]', t) for n, t in enumerate(c[2:]))
            elif k in ('keep', 're', 'read') and isinstance(y, str):      # 案件簿的代號、依哪一題回話、工作台的設定
                continue
            elif k not in TEXT_SKIP:
                yield from _texts(y, f'{path}.{k}')


def segments(hall: str, root: Path = ROOT) -> list[dict]:
    pre, out = PAGE[hall][1], []
    d = load(hall, root)
    for c in d['ch']:
        out += [(f'{pre}{c["id"]}.{k}', str(c[k])) for k in ('name', 'odd') if k in c]
        for k, v in c['cards'].items():
            out += [(f'{pre}card.{k}.name', v['name'])] + [(f'{pre}card.{k}[{i}]', t) for i, t in enumerate(v['lines'])]
        for sc in [{'id': f'{c["id"]}-intro', 'steps': c.get('intro') or []}] + c['scenes']:
            out += [t for i, x in enumerate(sc['steps']) for t in _texts(x, f'{pre}story.{sc["id"]}[{i}]')]
        out += [t for k in ('q', 'steps', 'bye') for t in _texts(c['door'].get(k) or [], f'{pre}story.{c["id"]}-door.{k}')]
    for s in d['slots']:
        out.append((f'{pre}can.{s["case"]}.{s["slot"]}', s['can']))
    for i in d['items'] + [{**c, 'chal': 1} for c in d['chal']]:
        p = f'{pre}{"chal" if i.get("chal") else "proof"}.{i["id"]}'
        for k in ('title', 'ctx', 'q', 'why', 'can'):
            out += [(f'{p}.{k}[{n}]', t) for n, t in enumerate(str(i.get(k) or '').split('\n')) if t]
        for k in ('opts', 'reasons', 'hints'):
            out += [(f'{p}.{k}[{n}]', t) for n, t in enumerate(i.get(k) or [])]
    return [{'path': p, 'text': t} for p, t in out]


def snapshot(hall: str, root: Path = ROOT) -> dict:
    return {'segments': segments(hall, root), 'items': _items(hall, root), 'params': []}


# ---------- 檢查 ----------
def _f(code, where, msg, level='block') -> dict:
    return {'code': code, 'level': level, 'where': where, 'msg': msg}


def _guesses(x: dict):
    """一步裡面的每一題先猜。"""
    for k in ('pick', 'slide', 'phrase', 'seal', 'me'):
        if isinstance(x.get(k), dict) and 'item' in x[k]:
            yield x[k]


def _classes(g: dict) -> set[str]:
    cl = g.get('cls') or []
    return set(cl.values() if isinstance(cl, dict) else cl) | {z[2] for z in g.get('zones') or []} | {'ok', 'other'}


def _settle(amb: float, r: float, act: float, leak: float) -> float:
    """晶片停在幾度：切換的熱固定，漏電每熱 18 度變兩倍（教學模型，和第三案的溫控箱同一條式子）。"""
    t = amb
    for _ in range(900):
        t += .12 * (amb + r * (act + leak * 2 ** ((t - 25) / 18)) - t)
    return t


def _split(x, key: str = '') -> str:
    """一句話被 yaml 的半形逗號切成好幾段（清單裡中文句子和數字混在一起）：回傳那一段，沒有就是空字串。art 的 [fridge, 4] 本來就是這樣寫。"""
    if isinstance(x, dict):
        return next((r for k, y in x.items() if k != 'art' and (r := _split(y, k))), '')
    if not isinstance(x, list):
        return ''
    if any(isinstance(y, str) and re.search(r'[\u4e00-\u9fff]', y) for y in x) and any(isinstance(y, (int, float)) and not isinstance(y, bool) for y in x):
        return '、'.join(str(y) for y in x)
    return next((r for y in x if (r := _split(y, key))), '')


def _calc_ok(i: dict) -> str:
    env = {'__builtins__': {}} | {k: getattr(math, k) for k in ('exp', 'sqrt', 'sin', 'asin', 'log10', 'log')} | {'ceiling': math.ceil, 'floor': math.floor, 'min': min, 'max': max, 'abs': abs, 'round': round, 'all': all, 'range': range, 'sum': sum, 'zip': zip, 'sorted': sorted, 'len': len, 'settle': _settle}
    env.update(i.get('calc_vars') or {})
    if i.get('check') and eval(i['check'], env) is not True:   # 算式只來自 repo 裡的案子檔
        return f'check 不成立：{i["check"]}'
    if i.get('calc') and i['type'] == 'num':
        v = eval(i['calc'], env)
        v = v * 100 if i.get('unit') == '%' and abs(v) < 1 and i['ans_value'] > 1 else v
        if abs(v - i['ans_value']) > max(abs(i['ans_value']) * .02, 1e-9):
            return f'算出來是 {v:.4g}，答案寫 {i["ans_value"]}'
    return ''


def check(hall: str, root: Path = ROOT) -> list[dict]:
    """案子檔自己的檢查：
    G17 證明題的學習點在本章有工具卡教過；G20 每一版有情境、同一格各版情境不同、隔週題有原題號；
    G21 卡、分類、答案、補救指得到東西；G22 每句 25 字內（英數算半個）、不用禁用的字；G23 算式重算；
    G24 極限挑戰每個錯答案剛好標一次、學習點都有證明題。"""
    d, out = load(hall, root), []
    chs = {c['id']: c for c in d['ch']}
    cards = {k: v for c in d['ch'] for k, v in c['cards'].items()}
    facts = {p.stem for p in (root / 'halls' / hall / 'cards').glob('*.yaml')} if d['ch'] else set()
    cls_of, asked = {'bet': {'more', 'less', 'even', 'other'}, 'note': {'has', 'other'}}, set()   # bet：到目前為止，打賭誰贏得多；note：第一季結尾寫過那句話沒有
    for c in d['ch']:
        ids = {s['id'] for s in c['scenes']}
        out += [_f('G21', c['id'], f'{c["id"]} 的事實卡 {x} 不存在') for x in c.get('facts') or [] if x not in facts]
        out += [_f('G21', f'{c["id"]}#{k}', f'補救指到不存在的幕 {x}') for k, v in (c.get('redo') or {}).items() for x in v if x not in ids]
        for sc in [{'id': 'intro', 'steps': c.get('intro') or []}] + c['scenes'] + [{'id': 'door', 'steps': c['door'].get('steps') or []}]:
            if bad := _split(sc['steps']):
                out.append(_f('G21', f'{c["id"]}.{sc["id"]}', f'{c["id"]}.{sc["id"]} 有一句被半形逗號切開了（含 1,024 這種數字的句子要加引號）：{bad}'))
        for sc, x in steps(c):
            w = f'{c["id"]}.{sc["id"]}'
            if 'card' in x and x['card'] not in cards:
                out.append(_f('G21', w, f'{w} 用到不存在的工具卡 {x["card"]}'))
            if 'bet' in x:
                b = x['bet']
                out += [_f('G21', w, f'{w} 的押注少了 {k}') for k in ('key', 'q', 'opts', 'out', 'ans') if k not in b]
                out += [_f('G21', w, f'{w} 的打賭，貓押的要是別的選項') for i, o in enumerate(b.get('opts') or []) if o.get('cat') not in set(range(len(b['opts']))) - {i}]
                if 'ans' in b and b['ans'] not in {o['c'] for o in b.get('opts') or []}:
                    out.append(_f('G21', w, f'{w} 的打賭，答案不在選項裡'))
                cls_of[b.get('key')] = {o['c'] for o in b.get('opts') or []} | {'other'}
            for k, ok in (('rest', sc['steps'][-1] is x and sc['id'] not in ('door', 'intro')), ('bet', sc['steps'][-1] is x and sc['id'] == 'door')):
                if k in x and not ok:
                    out.append(_f('G21', w, f'{w} 的 {k} 要放在{"樓梯口" if k == "bet" else "一幕"}的最後'))
            for g in _guesses(x):
                n, cl = len(g.get('opts') or []), g.get('cls') if isinstance(g.get('cls'), list) else []
                if 'opts' in g and g.get('ans') is not None and not 0 <= g['ans'] < n:
                    out.append(_f('G21', w, f'{g["item"]} 的答案超出選項'))
                if cl and len(cl) != n:
                    out.append(_f('G21', w, f'{g["item"]} 的分類和選項數不一樣'))
                cls_of[g['item']] = _classes(g) | ({'read', 'blind'} if 'seal' in x else set())
                out += [_f('G21', w, f'{g["item"]} 的回話 {k} 對不上分類') for k in g.get('re') or {} if k not in cls_of[g['item']]]
                if 're' in g and 'ok' not in g['re']:
                    out.append(_f('G21', w, f'{g["item"]} 沒有講通時的回話'))
            if isinstance(x.get('me'), dict) and 'key' in x['me']:
                cls_of[x['me']['key']] = {o['c'] for o in x['me']['opts']} | {'other'}
            if isinstance(x.get('bench'), dict):
                asked |= {x['bench'].get('save'), (x['bench'].get('grade') or {}).get('item')}
            if isinstance(x.get('re'), str):
                out += [_f('G21', w, f'{w} 回話的分類 {k} 對不上 {x["re"]}') for k in x if k != 're' and k not in cls_of.get(x['re'], set())]
            if 'said' in x and x['said'] not in asked | set(cls_of):
                out.append(_f('G21', w, f'{w} 的工具卡引用 {x["said"]}，前面沒有這一題'))
    for s in d['slots']:
        w, vs = f'{s["case"]}#{s["slot"]}', [i for v in VERS if (i := _of(d, s['case'], s['slot'], v))]
        if s['case'] in chs and not taught(chs[s['case']], s['lp']):
            out.append(_f('G17', w, f'{w} 考 {s["lp"]}，這一章沒有工具卡教它'))
        if (back := (chs.get(s['case'], {}).get('redo') or {}).get(s['slot'])) and not set(back) & set(taught(chs[s['case']], s['lp'])):
            out.append(_f('G21', w, f'{w} 的補救沒有回到教 {s["lp"]} 的那一幕'))
        if len({i.get('sit') for i in vs}) < len(vs) or not all(i.get('sit') for i in vs):
            out.append(_f('G20', w, f'{w} 各版的情境要寫、而且不能重複'))
        out += [_f('G20', i['id'], f'隔週題 {i["id"]} 沒寫原題號（src）') for i in vs if i['ver'] == 'W' and not i.get('src')]
    out += [_f('G23', i['id'], f'{i["id"]} {m}') for i in d['items'] + [{**c, 'type': 'tier'} for c in d['chal']] if (m := _calc_ok(i))]
    tested = {s['lp'] for s in d['slots']} | _station_lps(hall, root)
    for c in d['chal']:
        want = {f'opt{i}' for i in range(len(c['opts'])) if i != c['ans']} | {f'rsn{i}' for i in range(len(c['reasons'])) if i != c['rans']}
        got = [x for v in c['stuck'].values() for x in v]
        if sorted(got) != sorted(want) or set(c['stuck']) != set(c['lp']):
            out.append(_f('G24', c['id'], f'{c["id"]} 每個錯答案要剛好標一次卡在哪個學習點'))
        out += [_f('G24', c['id'], f'{c["id"]} 用到 {lp}，沒有證明題驗它') for lp in c['lp'] if lp not in tested]
    return out + _lines(hall, root)


def _station_lps(hall: str, root: Path) -> set[str]:
    """半導體館九個工作站各學習點都有隔天證明題（st/u*.js）。"""
    return {p.stem for p in (root / 'halls' / hall / 'graph').glob('LP-SEMI-0[1-9]*.yaml')} if hall == 'semi' else set()


def width(t: str) -> float:
    """一行多寬：中文算 1 個字，英數和半形空格算半個。"""
    return sum(.5 if ord(c) < 128 else 1 for c in t)


def _lines(hall: str, root: Path) -> list[dict]:
    """學生畫面的字。隔週題沿用量測題原文，長度不查。"""
    out, pre = [], PAGE[hall][1]
    old = {f'{pre}proof.{i["id"]}.' for i in load(hall, root)['items'] if i.get('src')}
    for s in segments(hall, root):
        t = s['text']
        out += [_f('G22', s['path'], f'「{t}」用了{n}') for b, n in BANNED if b in t.replace('其他', '')]
        if re.search(r'不是[^，。？]{1,12}，?而是', t):
            out.append(_f('G22', s['path'], f'「{t}」用了「不是…而是…」'))
        if (w := max(width(x) for x in re.split(r'(?<=。)', t))) > 25 and not any(s['path'].startswith(o) for o in old):
            out.append(_f('G22', s['path'], f'「{t}」有一句 {w:g} 個字，超過 25'))
    return out
