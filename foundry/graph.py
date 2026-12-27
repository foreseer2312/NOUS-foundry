"""知識圖譜產線：學習點、工具、起點、骨幹與先備關係。

事實卡管「內容對不對」，圖譜管「先學什麼、學會了什麼」。三階段沿用正確性產線：
  產製  skeleton：從內容快照攤平每個單元的目標、驗收題、工具、起點與骨幹，交給 Agent 起草（halls/<館>/graph/）
        tools／starts：工具與起點節點由程式從頁面原始碼產生，跨館同名的工具自動合併，其餘列合併建議
  審核  check：七項程式檢查（繞圈、孤立、規格、地板、深度、工具覆蓋、代號唯一）＋驗收對應
        rebuild：另一家模型只拿單元原文與節點清單，不看草稿的邊，自己畫一次先備
        compare：兩張圖逐條比對 → 自動通過／送判準（強度、有沒有）；規則庫有判例的照判例
        cards：送判準的邊與顆粒度、地板問題做成判準卡批次（batches/graph-<編號>.yaml）
  維護  gaps：沿硬先備找出超過程度地板的工具與起點（給學習引擎補先備、給 Fab 看缺口）
規格與門檻在 rules/graph.yaml；課綱與年級在國家設定檔 country/<國>.yaml；判準回存的規則在 rules/graph_rules.yaml。
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import random
import re
import subprocess
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path

from . import yamlio
from .extract import _literal
from .model import ROOT, load_config, load_hall, load_rules

UNIT_NO = lambda uid: int(uid[1:]) + 1          # u4 → 單元 5（頁面上的編號）


# ---------- 讀取 ----------
def spec(root: Path = ROOT) -> dict:
    return load_rules('graph', root)


def country(code: str = 'tw', root: Path = ROOT) -> dict:
    return yamlio.read(root / 'country' / f'{code}.yaml', {}) or {}


def backbone(root: Path = ROOT) -> dict:
    return yamlio.read(root / 'graph' / 'backbone.yaml', {}) or {}


def _dir(p: Path) -> dict[str, dict]:
    out = {}
    for f in sorted(p.glob('*.yaml')):
        d = yamlio.read(f)
        if isinstance(d, dict) and d.get('id'):
            out[d['id']] = d
    return out


def tools(root: Path = ROOT) -> dict[str, dict]:
    return _dir(root / 'graph' / 'tools')


def starts(root: Path = ROOT) -> dict[str, dict]:
    return _dir(root / 'graph' / 'starts')


def lps(hall: str, root: Path = ROOT) -> dict[str, dict]:
    return _dir(root / 'halls' / hall / 'graph')


def graph_rules(root: Path = ROOT) -> dict:
    return yamlio.read(root / 'rules' / 'graph_rules.yaml', {}) or {}


def hall_code(hall: str, root: Path = ROOT) -> str:
    return (yamlio.read(root / 'halls' / hall / 'hall.yaml', {}) or {}).get('code', hall.upper())


def _content(hall: str, page: str, root: Path) -> dict:
    return json.loads((root / 'halls' / hall / 'content' / f'{page}.json').read_text(encoding='utf-8'))


def _page_of(hall: str, root: Path) -> str:
    """一館的 V3 頁面（圖譜以 V3 為準）。"""
    for k, v in load_config(root)['pages'].items():
        if v.get('hall') == hall and k.endswith('_v3'):
            return k
    raise KeyError(f'{hall} 沒有 V3 頁面')


def _js(lit: str) -> object:
    """頁面原始碼裡的 JS 字面值 → Python（交給 node 求值，字串裡的引號、跳脫都照 JS 規則）。"""
    r = subprocess.run(['node', '-e', "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>"
                        "process.stdout.write(JSON.stringify((0,eval)('('+s+')'))))"],
                       input=lit, capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def page_tools(page: str, root: Path = ROOT) -> dict[str, dict]:
    """頁面的工具卡：代號 → {name, body, help, check}。help 是補給卡上的練習題，check 是單元開頭的工具檢查題。"""
    src = (root / load_config(root)['pages'][page]['file']).read_text(encoding='utf-8')
    lits = {k: _literal(src, k) for k in ('TOOLNAME', 'TOOLHELP', 'TOOLITEMS')}
    if not lits['TOOLNAME']:
        return {}
    names, helps = _js(lits['TOOLNAME']), _js(lits['TOOLHELP'] or '{}')
    checks = {x['tool']: x for x in _js(lits['TOOLITEMS'] or '[]')}
    out = {}
    for code, full in names.items():
        h = helps.get(code, {})
        c = checks.get(code, {})
        out[code] = {'name': re.sub(r'^T\d+\s*', '', full), 'body': h.get('body', ''),
                     'help': {k: h[k] for k in ('q', 'ans', 'unit') if k in h},
                     'check': {k: c[k] for k in ('q', 'ans', 'unit') if k in c}}
    return out


# ---------- 相似度（跨館合併、代號唯一） ----------
def _norm(s: str) -> str:
    return re.sub(r'[\s，。、：；（）()「」『』,.:;!?！？\-−–—=×÷+]+', '', s or '')


def similarity(a: str, b: str) -> float:
    """字元二元組的 Jaccard 與 SequenceMatcher 取大者：短名稱看字面、長敘述看共用片語。"""
    a, b = _norm(a), _norm(b)
    if not a or not b:
        return 0.0
    bg = lambda s: {s[i:i + 2] for i in range(len(s) - 1)} or {s}
    A, B = bg(a), bg(b)
    return round(max(len(A & B) / len(A | B), SequenceMatcher(None, a, b).ratio()), 3)


def formulas(text: str) -> set[str]:
    """文字裡的公式（E = h × f、c = fλ…）正規化後的集合：去空白、乘號，只留等號兩邊的第一段。"""
    out = set()
    for m in re.finditer(r'([A-Za-zλ]{1,3})\s*=\s*([A-Za-zλ0-9 ×·／/²½]+)', text or ''):
        rhs = re.split(r'\s{2,}|＝|=', m.group(2))[0]
        rhs = re.sub(r'[\s×·]', '', rhs)
        if re.search(r'[A-Za-zλ]', rhs):
            out.add(f'{m.group(1)}={rhs}')
    return out


# ---------- 產製：工具與起點節點 ----------
def _next_id(prefix: str, have: dict) -> str:
    n = max([int(k.split('-')[1]) for k in have] or [0]) + 1
    return f'{prefix}-{n:04d}'


def sync_tools(pages: list[str] | None = None, root: Path = ROOT) -> dict:
    """依頁面的工具卡更新 graph/tools/：已知的代號照舊；同名的工具跨館合併成一個；新的給新代號。
    名稱不同但敘述相近的，列進合併建議（不自動合併，送 LXA）。"""
    cfg = spec(root)
    pages = pages or cfg.get('tool_pages') or ['quantum_v3', 'semi_v3']
    have = tools(root)
    alias = {(a['page'], a['code']): tid for tid, t in have.items() for a in t.get('aliases', [])}
    by_name = {t['name']: tid for tid, t in have.items()}
    report = {'new': [], 'merged': [], 'updated': [], 'proposals': []}
    for page in pages:
        hall = load_config(root)['pages'][page]['hall']
        for code, t in page_tools(page, root).items():
            entry = {'page': page, 'hall': hall, 'code': code, 'body': t['body'], 'help': t['help'], 'check': t['check']}
            tid = alias.get((page, code))
            if tid:
                node = have[tid]
                node['aliases'] = [{**entry, **{k: a[k] for k in ('needs', 'needs_why') if k in a}}
                                   if (a['page'], a['code']) == (page, code) else a for a in node['aliases']]
                report['updated'].append(tid)
            elif t['name'] in by_name:
                tid = by_name[t['name']]
                have[tid]['aliases'].append(entry)
                have[tid].setdefault('merged', []).append({'page': page, 'code': code, 'why': '名稱相同，自動合併'})
                report['merged'].append(f'{page}:{code} → {tid}')
            else:
                tid = _next_id('TL', have)
                have[tid] = {'id': tid, 'name': t['name'], 'aliases': [entry], 'needs': []}
                by_name[t['name']] = tid
                report['new'].append(tid)
            alias[(page, code)] = tid
    lo, hi = cfg['checks']['similarity_merge'], cfg['checks']['similarity_dup']
    ids = sorted(have)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            ha = {x['hall'] for x in have[a]['aliases']}
            hb = {x['hall'] for x in have[b]['aliases']}
            if ha & hb:          # 同一館裡本來就分開的兩件工具，不提合併
                continue
            ta = have[a]['name'] + have[a]['aliases'][0]['body']
            tb = have[b]['name'] + have[b]['aliases'][0]['body']
            s = similarity(ta, tb)
            shared = sorted(formulas(ta) & formulas(tb))
            if s >= lo or shared:
                report['proposals'].append({'a': a, 'b': b, 'names': [have[a]['name'], have[b]['name']], 'similarity': s,
                                            'shared': shared, 'level': '高度相似' if s >= hi else '送審'})
    out = root / 'graph' / 'tools'
    out.mkdir(parents=True, exist_ok=True)
    for tid, node in have.items():
        yamlio.write(out / f'{tid}.yaml', node)
    return report


def sync_starts(hall: str, root: Path = ROOT) -> dict:
    """一館每個單元的起點概念與起點題 → graph/starts/（起點不分館；和其他館相近的列合併建議）。"""
    page = _page_of(hall, root)
    d = _content(hall, page, root)
    seg = {s['path']: s['text'] for s in d['segments'] if '@v' not in s['path']}
    items = {i['path']: i for i in d['items'] if '@v' not in i['path']}
    have = starts(root)
    alias = {(a['page'], a['unit']): sid for sid, s in have.items() for a in s.get('aliases', [])}
    report = {'new': [], 'updated': [], 'proposals': []}
    units = sorted({p.split('.')[0] for p in seg if re.match(r'u\d+\.start\.know$', p)}, key=lambda u: int(u[1:]))
    for u in units:
        it = items.get(f'{u}.start', {})
        entry = {'page': page, 'hall': hall, 'unit': u, 'q': it.get('stem', seg.get(f'{u}.start.q', '')),
                 'options': it.get('options', []), 'answer': it.get('answer')}
        know = seg[f'{u}.start.know']
        sid = alias.get((page, u))
        if sid:
            have[sid]['name'] = know
            have[sid]['aliases'] = [entry if (a['page'], a['unit']) == (page, u) else a for a in have[sid]['aliases']]
            report['updated'].append(sid)
        else:
            sid = _next_id('ST', have)
            have[sid] = {'id': sid, 'name': know, 'aliases': [entry]}
            report['new'].append(sid)
        alias[(page, u)] = sid
    # 其他館的起點（還沒建節點）：相近的列合併建議
    lo = spec(root)['checks']['similarity_merge']
    for k, v in load_config(root)['pages'].items():
        if not k.endswith('_v3') or v.get('hall') in (hall, None):
            continue
        try:
            od = _content(v['hall'], k, root)
        except FileNotFoundError:
            continue
        oseg = {s['path']: s['text'] for s in od['segments'] if '@v' not in s['path']}
        for p, t in oseg.items():
            if not p.endswith('.start.know'):
                continue
            for sid, s in have.items():
                sc = similarity(s['name'], t)
                if sc >= lo:
                    report['proposals'].append({'start': sid, 'name': s['name'], 'other': f'{k}:{p.split(".")[0]}',
                                                'other_name': t, 'similarity': sc})
    out = root / 'graph' / 'starts'
    out.mkdir(parents=True, exist_ok=True)
    for sid, node in have.items():
        yamlio.write(out / f'{sid}.yaml', node)
    return report


# ---------- 產製：攤平單元，交給 Agent 起草 ----------
def tool_ids(hall: str, root: Path = ROOT) -> dict[str, str]:
    """頁面的工具代號 → TL 代號。"""
    page = _page_of(hall, root)
    return {a['code']: tid for tid, t in tools(root).items() for a in t.get('aliases', []) if a['page'] == page}


def start_ids(hall: str, root: Path = ROOT) -> dict[str, str]:
    page = _page_of(hall, root)
    return {a['unit']: sid for sid, s in starts(root).items() for a in s.get('aliases', []) if a['page'] == page}


def backbone_ids(root: Path = ROOT) -> dict[str, str]:
    bb = backbone(root)
    return {v['name']: k for part in ('principles', 'ways') for k, v in bb.get(part, {}).items()}


def units(hall: str, root: Path = ROOT) -> dict[str, dict]:
    """每個單元：標題、終點、工具、起點、骨幹、目標與兩版驗收題（文字、選項、答案、為什麼）。"""
    page = _page_of(hall, root)
    d = _content(hall, page, root)
    seg = {s['path']: s['text'] for s in d['segments'] if '@v' not in s['path']}
    items = {i['path']: i for i in d['items'] if '@v' not in i['path']}
    tid, sid, bid = tool_ids(hall, root), start_ids(hall, root), backbone_ids(root)
    mark = spec(root)['granularity']['compound_mark']
    out = {}
    for p, title in seg.items():
        m = re.match(r'(u\d+)\.title$', p)
        if not m:
            continue
        u = m.group(1)
        codes = [seg[k].split(' ')[0] for k in sorted(x for x in seg if x.startswith(f'{u}.tools['))]
        rcodes = [seg[k].split(' ')[0] for k in sorted(x for x in seg if x.startswith(f'{u}.review['))]
        targets = {}
        for k in 'ABCDEFG':
            t = seg.get(f'{u}.targets.{k}')
            if t is None:
                continue
            proofs = []
            for v in range(4):
                base = f'{u}.proof[{v}].items.{k}'
                if f'{base}.ask' not in seg:
                    continue
                it = items.get(base, {})
                proofs.append({'path': base, 'scene': seg.get(f'{u}.proof[{v}].scene', ''), 'ask': seg[f'{base}.ask'],
                               'options': it.get('options') or [], 'answer': it.get('answer'),
                               'unit': it.get('unit', ''), 'why': seg.get(f'{base}.why', '')})
            targets[k] = {'text': t, 'compound': mark in t, 'proofs': proofs}
        out[u] = {'unit': u, 'no': UNIT_NO(u), 'title': title, 'end': seg.get(f'{u}.start.end', ''),
                  'tools': [tid.get(c, c) for c in codes], 'review': [tid.get(c, c) for c in rcodes], 'start': sid.get(u), 'start_name': seg.get(f'{u}.start.know', ''),
                  'backbone': [bid[x] for x in (seg.get(f'{u}.bb.pr'), seg.get(f'{u}.bb.wt')) if x in bid],
                  'targets': targets}
    return dict(sorted(out.items(), key=lambda kv: int(kv[0][1:])))


def lesson_text(hall: str, u: str, root: Path = ROOT, limit: int = 9000) -> str:
    """一個單元的講解原文（情境、講解、計算、決定、收尾、重點），給獨立重建用。"""
    page = _page_of(hall, root)
    d = _content(hall, page, root)
    keep = ('case', 'targets', 'see', 'num', 'dec', 'fix', 'close', 'summary', 'start')
    lines = []
    for s in d['segments']:
        p = s['path']
        if '@v' in p or not p.startswith(f'{u}.'):
            continue
        head = re.sub(r'\[\d+\]$', '', p.split('.')[1])
        if head in keep and not re.search(r'\.(hint|h\d|s)$', p):
            lines.append(f'[{p}] {s["text"]}')
    text = '\n'.join(lines)
    return text[:limit]


def skeleton(hall: str, root: Path = ROOT) -> Path:
    """攤平給 Agent 起草：graph/runs/<館>/skeleton.json。"""
    out = root / 'graph' / 'runs' / hall / 'skeleton.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(units(hall, root), ensure_ascii=False, indent=1), encoding='utf-8')
    return out


# ---------- 邊 ----------
def edges(nodes: dict[str, dict]) -> list[dict]:
    """節點檔裡的邊攤平成一張表：{from, to, kind, strength, source, conf, why}。"""
    rows = []
    for lid, n in nodes.items():
        for kind, key in (('先備', 'prereqs'), ('工具', 'tools'), ('起點', 'starts')):
            for e in n.get(key) or []:
                rows.append({'from': lid, 'to': e['to'], 'kind': kind, 'strength': e.get('strength', '硬' if kind == '起點' else ''),
                             'source': e.get('source', '起草'), 'conf': e.get('conf', '低'), 'why': e.get('why', '')})
    return rows


def tool_needs(t: dict, hall: str | None = None) -> list[str]:
    """工具的先備工具。同一件工具在不同館寫法不同時（例：光子能量，量子館寫 E = hf、半導體館寫 E = hc／λ），
    別名可以寫自己的 needs，蓋過節點的 needs；只對那一館有效。"""
    for a in t.get('aliases') or []:
        if hall and a.get('hall') == hall and 'needs' in a:
            return list(a.get('needs') or [])
    return list(t.get('needs') or [])


def tool_check(hall: str, root: Path = ROOT) -> dict[str, dict]:
    """每個單元開頭的工具檢查，從圖譜算（12-16 交接 W2，兩層）：
    check：這個單元的學習點硬用到的工具，加上這些工具自己要的工具（依館，見 tool_needs）。進單元前檢查；沒過先補工具卡，不擋進單元。
    review：只有軟用到的工具，放「順手複習」，不檢查。規則退回的邊不用。"""
    nodes, tl = lps(hall, root), tools(root)
    page = _page_of(hall, root)
    code = {tid: a['code'] for tid, t in tl.items() for a in t.get('aliases', []) if a['page'] == page}
    out = {}
    for u in sorted({n['unit'] for n in nodes.values()}, key=lambda x: int(x[1:])):
        hard, soft = {}, {}
        for lid, n in sorted(nodes.items()):
            if n.get('unit') != u:
                continue
            for e in n.get('tools') or []:
                if e.get('conf') == '規則退回':
                    continue
                if e.get('strength') != '硬':
                    soft.setdefault(e['to'], []).append(lid)
                    continue
                hard.setdefault(e['to'], []).append(lid)
                seen, stack = {e['to']}, [(x, e['to']) for x in tool_needs(tl.get(e['to'], {}), hall)]
                while stack:
                    x, via = stack.pop()
                    if x in seen:
                        continue
                    seen.add(x)
                    hard.setdefault(x, []).append(f'{lid}（經 {via}）')
                    stack.extend((y, x) for y in tool_needs(tl.get(x, {}), hall))
        row = lambda t, who: {'tool': t, 'code': code.get(t), 'name': tl.get(t, {}).get('name', ''), 'by': who}
        out[u] = {'check': [row(t, w) for t, w in sorted(hard.items())],
                  'review': [row(t, w) for t, w in sorted(soft.items()) if t not in hard]}
    return out


ENGINE_USE = {'中': '擋', '暫定': '建議', '低': '建議', '規則退回': '不用'}


def export_engine(hall: str, root: Path = ROOT, cmp: dict | None = None) -> dict:
    """學習引擎讀的圖譜（12-16 交接 §4 的資料契約）：學習點、工具、起點、邊（附引擎怎麼用）、量測題。
    嚴格：只有 conf 中的硬邊能擋人；送判準中的邊（cmp 的「送判準」）與規則被挑戰的可疑邊（suspect）一律降為建議。
    rejected 與退休的起點不輸出；規則退回的邊照樣輸出、標「不用」，讓邊數和 graph check 對得上。
    量測題拿掉 vars、calc（Foundry 內部檢查用）。"""
    nodes, tl, st = lps(hall, root), tools(root), starts(root)
    page = _page_of(hall, root)
    judge = {(r['from'], r['kind'], r['to']) for r in (cmp or {}).get('rows', []) if r.get('route') == '送判準'}
    suspect = {}
    for r in graph_rules(root).get('rules', []):
        for lid in ((r.get('challenged') or {}).get('suspect') or []):
            suspect[lid] = r['id']
    KIND = {'prereqs': '先備', 'tools': '工具', 'starts': '起點'}

    def edge(lid, key, e):
        out = {'to': e['to'], 'conf': e.get('conf')}
        if key != 'starts':
            out['strength'] = e.get('strength')
        use = ENGINE_USE.get(e.get('conf'), '建議')
        if key == 'starts':
            use = '不用' if use == '不用' else '確認'          # 起點只確認、不擋
        elif e.get('strength') != '硬':
            use = '不用' if use == '不用' else '排序'          # 軟邊只排順序
        flags = []
        if (lid, KIND[key], e['to']) in judge:
            flags.append('送判準')
        if key == 'tools' and e['to'] == 'TL-0001' and lid in suspect:
            flags.append(f'可疑：{suspect[lid]} 待重判')
        if flags and use == '擋':
            use = '建議'
        out['use'] = use
        if flags:
            out['flags'] = flags
        return out

    L = {}
    for lid, n in sorted(nodes.items()):
        L[lid] = {'name': n.get('name'), 'type': n.get('type'), 'unit': n.get('unit'), 'target': n.get('target'),
                  'proof': n.get('proof') or [],
                  **{key: [edge(lid, key, e) for e in n.get(key) or []] for key in ('prereqs', 'tools', 'starts')},
                  'misconceptions': [{'id': m['id'], 'text': m['text']} for m in n.get('misconceptions') or []],
                  'measure': [{k: v for k, v in m.items() if k not in ('vars', 'calc', 'accept', 'tol_why')} for m in n.get('measure') or []]}
    used_tools = {e['to'] for n in L.values() for e in n['tools']}
    T = {}
    for tid, t in sorted(tl.items()):
        a = next((x for x in t.get('aliases', []) if x['page'] == page), None)
        T[tid] = {'name': t.get('name'), 'code': a['code'] if a else None, 'needs': tool_needs(t, hall), 'used': tid in used_tools}
    used_starts = {e['to'] for n in L.values() for e in n['starts']}
    mine = lambda s: any(a.get('page') == page for a in s.get('aliases', []))   # 起點是各館頁面的開場題：只輸出這一館的（加上這一館的邊連到的）
    S = {sid: {'name': s.get('name'), 'tool': s.get('tool')} for sid, s in sorted(st.items())
         if not s.get('retired') and (mine(s) or sid in used_starts)}
    cnt = defaultdict(int)
    for n in L.values():
        for key in ('prereqs', 'tools', 'starts'):
            for e in n[key]:
                cnt[f"{KIND[key]}｜{e.get('strength') or '-'}｜{e['conf']}"] += 1
    return {'hall': hall, 'page': page,
            'rules': {'擋': '只有 conf 中的硬邊：可以擋人、決定先後', '建議': '暫定、低的硬邊，或送判準、可疑的邊：只建議先補，不擋',
                      '排序': '軟邊：只排順序', '確認': '起點邊：只確認、不擋', '不用': '規則退回：不用'},
            'counts': {'lps': len(L), 'tools': len(T), 'starts': len(S), 'edges': dict(sorted(cnt.items())),
                       'measure': sum(len(n['measure']) for n in L.values())},
            'lps': L, 'tools': T, 'starts': S}


def hard_closure(lid: str, nodes: dict, tl: dict | None = None) -> dict[str, list[str]]:
    """沿硬先備往回找：這個學習點（含它硬依賴的學習點）硬用到的工具與起點，附路徑。"""
    tl = tl or {}
    seen, out = set(), {}
    stack = [(lid, [lid])]
    while stack:
        cur, path = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        n = nodes.get(cur, {})
        for e in n.get('tools') or []:
            if e.get('strength') == '硬':
                out.setdefault(e['to'], path + [e['to']])
                for x in tool_needs(tl.get(e['to'], {}), n.get('hall')):        # 工具的先備工具（依館）
                    out.setdefault(x, path + [e['to'], x])
        for e in n.get('starts') or []:
            out.setdefault(e['to'], path + [e['to']])
        for e in n.get('prereqs') or []:
            if e.get('strength') == '硬':
                stack.append((e['to'], path + [e['to']]))
    return out


def _level(nid: str, ctry: dict) -> dict:
    part = 'tools' if nid.startswith('TL-') else 'starts'
    return (ctry.get(part) or {}).get(nid) or {}


def floor_check(nid: str, ctry: dict, floor: int | None = None) -> tuple[str, str] | None:
    """和程度地板比：（'超出', 原因）＝地板的學生沒學過；（'不保證', 原因）＝看學校排法或教科書，
    地板的學生不一定學過；在地板內、或國家設定檔沒寫年級的回 None。"""
    floor = floor or (ctry.get('floor') or {}).get('grade', 10)
    lv = _level(nid, ctry)
    if not lv:
        return None
    G = ctry.get('grades', {})
    if lv.get('in_curriculum') is False:
        return '超出', '課綱沒有'
    g = lv.get('grade')
    if g and g > floor:
        return '超出', f'{G.get(g, g)}才教'
    if lv.get('in_curriculum') == 'partial':
        return '不保證', lv.get('why_partial') or '課綱條文沒有，看教科書'
    gm = lv.get('grade_max')
    if gm and gm > floor:
        return '不保證', f'{G.get(g, g)}或{G.get(gm, gm)}，各校排法不同'
    return None


def above_floor(nid: str, ctry: dict, floor: int | None = None) -> str | None:
    """確定超過程度地板就回原因（「不保證」的不算）。"""
    r = floor_check(nid, ctry, floor)
    return r[1] if r and r[0] == '超出' else None


def gaps(hall: str, root: Path = ROOT, code: str = 'tw', nodes: dict | None = None) -> list[dict]:
    """沿硬先備，列出超過程度地板的工具與起點：哪個學習點、經過哪條路、頁面有沒有當場補。nodes 可換成重建的圖。"""
    base = lps(hall, root)
    if nodes is not None:          # 重建的圖只有邊：補上單元與名稱
        nodes = {k: {**base.get(k, {}), **v} for k, v in nodes.items()}
    nodes = nodes if nodes is not None else base
    tl, st = tools(root), starts(root)
    ctry = country(code, root)
    page = _page_of(hall, root)
    helped = {tid for tid, t in tl.items() for a in t.get('aliases', []) if a['page'] == page and a.get('body')}
    # 起點和頁面教的工具對到同一條課綱（例：ST-0002 與 TL-0002 都是 PKd-Ⅴc-1）：算頁面有當場補
    codes = {tid: set(_level(tid, ctry).get('codes') or []) for tid in helped}
    helped |= {sid for sid in st if set(_level(sid, ctry).get('codes') or []) & set().union(*codes.values(), set())}
    rows = []
    for lid, n in sorted(nodes.items()):
        for nid, path in hard_closure(lid, nodes, tl).items():
            fc = floor_check(nid, ctry)
            if not fc:
                continue
            name = (tl.get(nid) or st.get(nid) or {}).get('name', nid)
            rows.append({'lp': lid, 'lp_name': n.get('name', ''), 'unit': n.get('unit'), 'node': nid, 'name': name,
                         'kind': fc[0], 'why': fc[1], 'path': path, 'taught_on_page': nid in helped,
                         'verified': bool(_level(nid, ctry).get('verified'))})
    return rows


# ---------- 標準版（隔天驗收）對應 ----------
STD_SLOTS = {'numeric': 'cells', 'find_fix': 'find／fix', 'classify': 'cards', 'multi_select': 'statements'}


def std_map(hall: str, root: Path = ROOT) -> dict:
    """halls/<館>/graph/std.yaml：標準版每一件事、每一格驗哪些學習點（只有結構，沒有題目與答案）。
    案子的證明題（隔天、不提示）寫在 cases.yaml，一起併進來；分開放，stdmap 重寫 std.yaml 時才不會蓋掉。"""
    m, c = (yamlio.read(root / 'halls' / hall / 'graph' / f, {}) or {} for f in ('std.yaml', 'cases.yaml'))
    return {**m, 'events': {**(m.get('events') or {}), **c['events']}} if c.get('events') else m


def check_cases(hall: str, root: Path = ROOT) -> list[dict]:
    """案子的證明題（core.md 規則 3、5）。
    G16 每一題剛好對到一個學習點；G17 每一格寫哪幾幕教的（taught），幕要在內容裡；
    G17、G20–G25 見 foundry/cases.py 的 check；
    G18 證明上的句子（can）每句指到一個學習點，那個學習點要有證明題驗。"""
    from . import cases
    c = yamlio.read(root / 'halls' / hall / 'graph' / 'cases.yaml', {}) or {}
    if not c.get('events'):
        return []
    content = _content(hall, c['page'], root)
    have = {i['path'] for i in content['items'] if re.match(r'\w+\.proof\.', i['path'])}
    scenes = {m.group(1) for s in content['segments'] for m in [re.search(r'\.story\.([^.\[]+)', s['path'])] if m}
    owner, out = defaultdict(list), []
    for ev, e in c['events'].items():
        for sid, s in e['slots'].items():
            for p in s['items']:
                owner[p] += s['lp']
            if not s.get('taught'):
                out += [_f('G17', 'block', p, f'證明題 {p} 沒寫哪一幕教的') for p in s['items']]
            out += [_f('G17', 'block', f'{ev}#{sid}', f'{ev}#{sid} 寫的第 {x} 幕不在內容裡')
                    for x in s.get('taught') or [] if str(x) not in scenes]
        tested = {x for s in e['slots'].values() for x in s['lp']}
        if not e.get('can'):
            out.append(_f('G18', 'block', ev, f'{ev} 沒有寫證明上的句子（can）'))
        out += [_f('G18', 'block', ev, f'{ev} 的證明句「{x["text"]}」指到 {x.get("lp")}，這個案子沒有證明題驗它')
                for x in e.get('can') or [] if x.get('lp') not in tested]
    return ([_f('G16', 'block', p, f'證明題 {p} 不在內容裡') for p in sorted(set(owner) - have)]
            + [_f('G16', 'block', p, f'證明題 {p} 對到 {len(owner[p])} 個學習點（要剛好 1 個）') for p in sorted(have) if len(owner[p]) != 1]
            + out + cases.check(hall, root) + check_naive(hall, c, content, root))


# ---------- 靠常識答對（G19）----------
NAIVE_BRIEF = '''# 沒學過的人做題

你要扮演下面 {n} 位台灣學生，一位一位做這兩題。他們**沒玩過這個遊戲，也沒學過題目背後的知識**，只能靠自己會的東西、常識和猜。

- 照每個人的條件答：國三到大一的課本學過的可以用；科學興趣低、數理底子弱、閱讀耐心低的人，會看錯、會猜、會選看起來順的。
- 不要用你自己的專業知識替他們答。題目看起來能靠常識推出來，就照常識推；推不出來，就照這個人的習慣猜。
- 兩題是同一個人連著做，沒有提示，也不會知道對錯。
- 兩段式的題要選答案和理由。選項從 0 開始數。填數字的題，直接寫你會填的數字；完全不會就猜一個。

## 學生
{students}

## 題目
{items}

## 寫成 JSON
一個陣列，每位一個物件：`{{"id": "S001", "a": {{"題號": [答案] 或 [答案, 理由]}}}}`。直接逐位想過再寫，不要用程式從條件算答案。寫完只用程式檢查：{n} 位、id 齊全、每題都有答。
'''


def case_versions(c: dict) -> dict[str, list[str]]:
    """案子的每一組證明題：case3.p#1 → 各格的第 1 題（第一次做的那一組）。"""
    return {f'{ev}#{k + 1}': [s['items'][k] for s in e['slots'].values()]
            for ev, e in (c.get('events') or {}).items() for k in range(e.get('versions') or 0)}


def _naive_sig(items: dict, ids: list[str]) -> str:
    """題目、選項、答案任一個改了，簽章就變，舊的比例不算數。"""
    keep = [{k: items[p].get(k) for k in ('path', 'stem', 'options', 'answer', 'more')} for p in ids if p in items]
    return hashlib.sha1(json.dumps(keep, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]


def _naive_students(n: int, seed: str) -> list[str]:
    """虛擬學生：年級照 V4 模擬的配額抽，其他條件 1–5（比例都是假設）。"""
    R, clip = random.Random(seed), (lambda v: max(1, min(5, round(v))))
    out = []
    for k in range(n):
        sci = clip(R.gauss(3, 1))
        out.append(f'｜S{k + 1:03d}｜{R.choices(["國三", "高一", "高二", "高三", "大一"], [10, 45, 30, 5, 10])[0]}'
                   f'｜科學興趣 {sci}｜數理底子 {clip(R.gauss(2.9 + .35 * (sci - 3), .9))}｜閱讀耐心 {clip(R.gauss(2.8, 1))}｜')
    return out


def naive_packs(hall: str, root: Path = ROOT, n: int | None = None) -> dict[str, str]:
    """每一組證明題一份作答包：只有題目和選項，沒有解說、答案和劇情。"""
    c = yamlio.read(root / 'halls' / hall / 'graph' / 'cases.yaml', {}) or {}
    items = {i['path']: i for i in _content(hall, c['page'], root)['items']}
    n = n or spec(root)['naive']['students']
    out = {}
    for pk, ids in case_versions(c).items():
        qs = []
        for p in ids:
            it = items[p]
            q = f'### {p}\n{it["stem"]}\n' + '\n'.join(f'- 答案 {i}：{o}' for i, o in enumerate(it['options']))
            rs = (it.get('more') or {}).get('reasons')
            if it['type'] == 'G2':
                q += f'- 填一個數字（單位：{it["unit"] or "無"}）'
            qs.append(q + ('\n' + '\n'.join(f'- 理由 {i}：{o}' for i, o in enumerate(rs)) if rs else ''))
        out[pk] = NAIVE_BRIEF.format(n=n, students='\n'.join(_naive_students(n, f'{hall}:{pk}')), items='\n\n'.join(qs))
    return out


def naive_import(hall: str, answers: dict, root: Path = ROOT, at: str | None = None, by: str = 'Claude 扮演') -> dict:
    """對答案（內容快照裡的正解；兩段式要答案和理由都對），把兩題都對的比例寫進 graph/naive.yaml。"""
    g = root / 'halls' / hall / 'graph'
    c = yamlio.read(g / 'cases.yaml', {}) or {}
    items = {i['path']: i for i in _content(hall, c['page'], root)['items']}
    vers, rec = case_versions(c), yamlio.read(g / 'naive.yaml', {}) or {}
    runs, res = rec.get('runs') or {}, {}

    def right(p, a):
        it, r = items[p], (items[p].get('more') or {}).get('reason')
        if it['type'] == 'G2':
            return bool(a) and isinstance(a[0], (int, float)) and abs(a[0] - it['answer']) <= max(abs(it['answer']) * it['tol'], 1e-9)
        return bool(a) and a[0] == it['answer'] and (r is None or (len(a) > 1 and a[1] == r))
    for pk, studs in answers.items():
        ids = vers[pk]
        ok = [[right(p, s['a'].get(p)) for p in ids] for s in studs]
        res[pk] = runs[pk] = {'items': ids, 'sig': _naive_sig(items, ids), 'n': len(ok),
                              'both': round(sum(all(x) for x in ok) / len(ok), 3),
                              'each': {p: round(sum(x[i] for x in ok) / len(ok), 3) for i, p in enumerate(ids)},
                              'by': by, 'at': at or dt.date.today().isoformat()}
    yamlio.write(g / 'naive.yaml', {'hall': hall, 'note': '沒學過的人（模擬）做案子的證明題：兩題都對的比例（G19，core.md 規則 1、2）。只有比例，沒有作答。',
                                    'runs': dict(sorted(runs.items()))})
    return res


def check_naive(hall: str, c: dict, content: dict, root: Path = ROOT) -> list[dict]:
    """G19：每一組證明題都要有「沒學過的人」的比例；超過門檻、還沒做、題目改過都提醒。"""
    mx = spec(root)['naive']['max']
    runs = (yamlio.read(root / 'halls' / hall / 'graph' / 'naive.yaml', {}) or {}).get('runs') or {}
    items = {i['path']: i for i in content['items']}
    out = []
    for pk, ids in case_versions(c).items():
        r = runs.get(pk)
        if not r or r.get('sig') != _naive_sig(items, ids):
            out.append(_f('G19', 'warn', pk, f'{pk} 還沒做「沒學過的人」的模擬（或題目改過）：foundry graph naive --hall {hall}'))
        elif r['both'] > mx:
            out.append(_f('G19', 'warn', pk, f'{pk} 沒學過的人兩題都對 {r["both"]:.0%}（{r["n"]} 位），超過 {mx:.0%}：可能靠常識就答得對'))
    return out


def std_slots(m: dict) -> dict[str, list[str]]:
    """格的代號 → 學習點。數字題 u5.B#c1；找錯 u5.D#find、u5.D#fix；分類 u5.C#cards；多選 u3.A#statements。"""
    return {f'{ev}#{sid}': list(x.get('lp') or []) for ev, e in (m.get('events') or {}).items()
            for sid, x in (e.get('slots') or {}).items()}


def _std_load(src: Path) -> dict:
    """讀 window.EU_<館>_STD = {…}; 這一個物件（檔案後面可能還有 _META 等其他物件）。"""
    t = src.read_text(encoding='utf-8')
    m = re.search(r'window\.EU_[A-Z]+_STD\s*=\s*', t)
    if not m:
        raise ValueError(f'{src}：找不到 window.EU_…_STD')
    return json.JSONDecoder().raw_decode(t, m.end())[0]


def build_std_map(hall: str, src: Path, root: Path = ROOT, at: str | None = None) -> dict:
    """從原型的標準版檔（window.EU_…_STD = {…};）抽出結構，寫成 std.yaml：每件事的格式、幾版、每一格驗哪些學習點。
    不寫題目、答案、誘答、容許誤差與錯誤類型（標準版是計分題，不進公開庫）。
    同一格在各版驗的學習點要一樣；不一樣就列在 conflicts，不寫檔。"""
    D = _std_load(Path(src))
    events, conflicts = {}, []
    for ev in sorted(D):
        e = D[ev]
        fmt = e.get('eu_format')
        if fmt not in STD_SLOTS:
            conflicts.append(f'{ev}：不認得的格式 {fmt}')
            continue
        seen: dict[str, list] = {}
        for v in e.get('versions') or []:
            if fmt == 'numeric':
                got = {c['id']: c.get('lp') or [] for c in v.get('cells') or []}
            elif fmt == 'find_fix':
                got = {'find': v.get('find_lp') or [], 'fix': (v.get('fix') or {}).get('lp') or []}
            elif fmt == 'classify':
                got = {'cards': sorted({x for c in v.get('cards') or [] for x in c.get('lp') or []})}
            else:
                got = {'statements': sorted({x for c in v.get('statements') or [] for x in c.get('lp') or []})}
            for sid, lp in got.items():
                lp = sorted(set(lp))
                if sid in seen and seen[sid] != lp:
                    conflicts.append(f'{ev}#{sid}：{v.get("version_id")} 驗 {"、".join(lp) or "（沒有）"}，前面的版驗 {"、".join(seen[sid])}')
                seen.setdefault(sid, lp)
        events[ev] = {'format': fmt, 'unit': e.get('unit'), 'target': e.get('target'),
                      'versions': len(e.get('versions') or []), 'lp': sorted(set(e.get('lp') or [])),
                      'slots': {sid: {'lp': lp} for sid, lp in seen.items()}}
    out = {'hall': hall, 'note': '標準版（隔天驗收）的結構：每件事有幾版、每一格驗哪些學習點。題目與答案只在原型，不進公開庫。',
           'built_at': at or dt.date.today().isoformat(), 'events': events}
    if not conflicts:
        yamlio.write(root / 'halls' / hall / 'graph' / 'std.yaml', out)
    return {'events': len(events), 'slots': sum(len(e['slots']) for e in events.values()), 'conflicts': conflicts}


def check_std(hall: str, nodes: dict, root: Path = ROOT) -> list[dict]:
    """G16 標準版對應：學習點的 std 和 std.yaml 兩邊要對得上；缺驗收清單裡標了 covered_by 的格要存在。"""
    m = std_map(hall, root)
    out: list[dict] = []
    if not m:
        for lid, n in nodes.items():
            if n.get('std'):
                out.append(_f('G16', 'block', lid, '寫了標準版的格，但這一館還沒有 std.yaml'))
        return out
    slots = std_slots(m)
    for lid, n in nodes.items():
        for ref in n.get('std') or []:
            if ref not in slots:
                out.append(_f('G16', 'block', lid, f'標準版沒有 {ref} 這一格'))
            elif lid not in slots[ref]:
                out.append(_f('G16', 'block', lid, f'{ref} 在標準版裡驗的是 {"、".join(slots[ref]) or "（沒有）"}，不是這個學習點'))
        if not n.get('proof') and n.get('std'):
            out.append(_f('G16', 'info', lid, '只有標準版驗收（頁面上的練習版沒有對到這個學習點）'))
    for ref, lp in slots.items():
        if not lp:
            out.append(_f('G16', 'block', ref, '這一格沒有標學習點'))
        for x in lp:
            if x not in nodes:
                out.append(_f('G16', 'block', ref, f'標的學習點 {x} 不存在'))
            elif ref not in (nodes[x].get('std') or []):
                out.append(_f('G16', 'block', x, f'標準版 {ref} 驗這個學習點，但學習點的 std 沒有寫'))
    for ev, e in (m.get('events') or {}).items():
        union = sorted({x for s in (e.get('slots') or {}).values() for x in s.get('lp') or []})
        if union != sorted(e.get('lp') or []):
            out.append(_f('G16', 'warn', ev, f'整件事標的學習點（{"、".join(e.get("lp") or [])}）和各格合起來（{"、".join(union)}）不一樣'))
    miss = (yamlio.read(root / 'halls' / hall / 'graph' / 'missing.yaml', {}) or {}).get('items', [])
    for i, it in enumerate(miss):
        for ref in it.get('covered_by') or []:
            if ref not in slots:
                out.append(_f('G16', 'block', f'missing[{i}]', f'covered_by 寫的 {ref} 不在標準版'))
    return out


# ---------- 審核：程式檢查 ----------
def _f(code: str, level: str, where: str, msg: str, **kw) -> dict:
    return {'code': code, 'level': level, 'where': where, 'msg': msg, **kw}


def _cycles(nodes: dict) -> list[list[str]]:
    """硬先備（學習點 → 學習點）的循環。"""
    g = {k: [e['to'] for e in (n.get('prereqs') or []) if e.get('strength') == '硬'] for k, n in nodes.items()}
    color, out, stack = {}, [], []

    def dfs(v):
        color[v] = 1
        stack.append(v)
        for w in g.get(v, []):
            if color.get(w) == 1:
                out.append(stack[stack.index(w):] + [w])
            elif not color.get(w):
                dfs(w)
        stack.pop()
        color[v] = 2
    for v in g:
        if not color.get(v):
            dfs(v)
    return out


def depth(lid: str, nodes: dict, seen: frozenset = frozenset()) -> int:
    """最長的硬先備鏈（只算學習點）有幾步。"""
    if lid in seen:
        return 0
    hard = [e['to'] for e in (nodes.get(lid, {}).get('prereqs') or []) if e.get('strength') == '硬' and e['to'] in nodes]
    return max([1 + depth(x, nodes, seen | {lid}) for x in hard] or [0])


def detect_tools(text: str, cfg: dict) -> set[str]:
    out = set()
    for tid, pats in (cfg['checks'].get('tool_detect') or {}).items():
        if any(re.search(p, text or '') for p in pats):
            out.add(tid)
    return out


def _proof_text(u: dict, path: str) -> str:
    for t in u['targets'].values():
        for p in t['proofs']:
            if p['path'] == path:
                return ' '.join([p['ask'], *map(str, p['options']), p['why']])
    return ''


def check(hall: str, root: Path = ROOT, code: str = 'tw') -> list[dict]:
    """七項程式檢查＋驗收對應、懸空的邊、學習順序、兩版驗收的工具是否一致。level：block／warn／info。"""
    cfg = spec(root)
    nodes, tl, st = lps(hall, root), tools(root), starts(root)
    U = units(hall, root)
    ctry = country(code, root)
    bb = backbone(root)
    known_bb = set(bb.get('principles', {})) | set(bb.get('ways', {}))
    out: list[dict] = []
    ids = cfg['ids']
    hc = hall_code(hall, root)
    lp_re = re.compile(ids['lp'])
    # 代號格式、指向不存在的節點
    for lid, n in nodes.items():
        if not lp_re.match(lid) or not lid.startswith(f'LP-{hc}-'):
            out.append(_f('G0', 'block', lid, f'代號格式不對（LP-{hc}-單元序-流水號）'))
        for e in n.get('prereqs') or []:
            if e['to'] not in nodes:
                out.append(_f('G0', 'block', lid, f'先備指向不存在的學習點 {e["to"]}'))
        for e in n.get('tools') or []:
            if e['to'] not in tl:
                out.append(_f('G0', 'block', lid, f'工具 {e["to"]} 不存在'))
        for e in n.get('starts') or []:
            if e['to'] not in st:
                out.append(_f('G0', 'block', lid, f'起點 {e["to"]} 不存在'))
        for b in n.get('backbone') or []:
            if b not in known_bb:
                out.append(_f('G0', 'block', lid, f'骨幹 {b} 不在固定清單'))
    # G1 不能繞圈
    for cyc in _cycles(nodes):
        out.append(_f('G1', 'block', cyc[0], '硬先備繞圈：' + ' → '.join(cyc)))
    # G2 不能孤立
    used = {e['to'] for n in nodes.values() for e in n.get('prereqs') or []}
    for lid, n in nodes.items():
        if not (n.get('prereqs') or n.get('tools') or n.get('starts')) and lid not in used:
            out.append(_f('G2', 'block', lid, '孤立：沒有先備、工具、起點，也沒有學習點依賴它'))
    # G3 出貨規格齊全
    verbs = tuple(cfg['spec'].get('name_verbs') or ())
    for lid, n in nodes.items():
        miss = []
        if n.get('type') not in cfg['spec']['types']:
            miss.append('類型')
        if not n.get('proof') and not n.get('std'):
            miss.append('驗收題')
        levels = {m.get('level') for m in n.get('measure') or []}
        if not set(cfg['spec']['measure_levels']) <= levels:
            miss.append('量測題（' + '、'.join(x for x in cfg['spec']['measure_levels'] if x not in levels) + '）')
        if not n.get('misconceptions'):
            miss.append('迷思')
        if not n.get('measures_other'):
            miss.append('量到別的能力檢查')
        if not n.get('floor'):
            miss.append('程度地板')
        if not (n.get('origin') or {}).get('target'):
            miss.append('出處')
        if verbs and not n.get('name', '').startswith(verbs):
            miss.append('名稱要寫成做得到的事（' + '、'.join(verbs[:3]) + '…）')
        if miss:
            out.append(_f('G3', 'block', lid, '出貨規格缺：' + '、'.join(miss), missing=miss))
        if len(n.get('proof') or []) == 1:
            out.append(_f('G3', 'info', lid, '只有一版驗收題：第二輪沒有題'))
    # G4 地板一致：硬先備超過地板，又沒有在頁面當場補
    page = _page_of(hall, root)
    helped = {tid for tid, t in tl.items() for a in t.get('aliases', []) if a['page'] == page and a.get('body')}
    for g in gaps(hall, root, code):
        if g['taught_on_page']:
            continue
        if g['kind'] == '超出':
            out.append(_f('G4', 'block', g['lp'], f'硬先備 {g["node"]} {g["name"]} 超過程度地板（{g["why"]}），頁面沒有當場補'))
        else:
            out.append(_f('G4', 'warn', g['lp'], f'硬先備 {g["node"]} {g["name"]} 地板的學生不一定學過（{g["why"]}），頁面沒有當場補'))
    # G5 深度上限
    dmax = cfg['checks'].get('depth_max')
    for lid in nodes:
        d = depth(lid, nodes)
        if dmax and d > dmax:
            out.append(_f('G5', 'warn', lid, f'硬先備鏈 {d} 步，超過上限 {dmax}（門檻暫定）'))
    # G6 工具有覆蓋：學習點硬用到的工具、驗收題文字用到的工具，單元開頭的工具檢查都要有
    two_tier = any(du.get('review') for du in U.values())    # 頁面已經分成「進單元前檢查」與「順手複習」兩層
    for u, du in U.items():
        listed = set(du['tools'])
        mine = {lid: n for lid, n in nodes.items() if n.get('unit') == u}
        hard_used = defaultdict(list)
        for lid, n in mine.items():
            for e in n.get('tools') or []:
                if e.get('strength') == '硬':
                    hard_used[e['to']].append(lid)
                    for x in tool_needs(tl.get(e['to'], {}), hall):
                        hard_used[x].append(f'{lid}（經 {e["to"]}）')
        for tid, who in sorted(hard_used.items()):
            if tid not in listed:
                out.append(_f('G6', 'block', f'{u}.tools', f'{tid} {tl.get(tid, {}).get("name", "")} 被 {"、".join(who)} 硬用到，單元開頭的工具檢查沒有它'))
        review = set(du.get('review') or [])
        soft_used = {e['to'] for n in mine.values() for e in n.get('tools') or [] if e.get('strength') != '硬' and e.get('conf') != '規則退回'}
        for tid in sorted(listed - set(hard_used)):
            soft = [lid for lid, n in mine.items() if any(e['to'] == tid for e in n.get('tools') or [])]
            # 有「順手複習」這一層的頁面，進單元前的檢查只能放硬用到的工具
            out.append(_f('G6', 'warn' if two_tier else 'info', f'{u}.tools',
                          f'工具檢查有 {tid} {tl.get(tid, {}).get("name", "")}，但沒有學習點硬用到它'
                          + (f'（{"、".join(soft)} 軟用到，放順手複習）' if soft else '')))
        for tid in sorted(review - soft_used):
            out.append(_f('G6', 'warn', f'{u}.review', f'順手複習有 {tid} {tl.get(tid, {}).get("name", "")}，但沒有學習點軟用到它'
                          + ('（它是硬用到的，放進單元前的檢查）' if tid in hard_used else '')))
        for tid in sorted(soft_used - review - listed - set(hard_used)):
            out.append(_f('G6', 'info', f'{u}.review', f'{tid} {tl.get(tid, {}).get("name", "")} 只有軟用到，可以放進順手複習'))
        for t in du['targets'].values():
            for p in t['proofs']:
                for tid in detect_tools(_proof_text(du, p['path']), cfg) - listed:
                    nm = f'{tid} {tl.get(tid, {}).get("name", "")}'
                    if tid in review:    # 只軟用到、放在順手複習：題目要把這一步的值給出來，不能要學生自己算
                        out.append(_f('G6', 'info', p['path'], f'驗收題的文字用到 {nm}（順手複習有它）：確認題目把這一步的值給了；要學生自己算，就改放進單元前的檢查'))
                    else:
                        out.append(_f('G6', 'warn', p['path'], f'驗收題的文字用到 {nm}，工具檢查沒有它（程式比對字面，請確認）'))
    # G7 代號唯一：同館的學習點名稱與驗收題太像
    dup = cfg['checks']['similarity_dup']
    items = sorted(nodes.items())
    for i, (a, na) in enumerate(items):
        for b, nb in items[i + 1:]:
            s = similarity(na.get('name', ''), nb.get('name', ''))
            if s >= dup:
                out.append(_f('G7', 'warn', a, f'和 {b} 名稱太像（{s}）：是同一件事就合併成一個代號', other=b, similarity=s))
    # G8 驗收對應：每一題驗收題對到剛好一個學習點
    owner = defaultdict(list)
    for lid, n in nodes.items():
        for p in n.get('proof') or []:
            owner[p].append(lid)
    for u, du in U.items():
        for t in du['targets'].values():
            for p in t['proofs']:
                if len(owner.get(p['path'], [])) != 1:
                    out.append(_f('G8', 'block', p['path'], f'驗收題對到 {len(owner.get(p["path"], []))} 個學習點（要剛好 1 個）'))
    all_proofs = {p['path'] for du in U.values() for t in du['targets'].values() for p in t['proofs']}
    for p, who in owner.items():
        if p not in all_proofs:
            out.append(_f('G8', 'block', who[0], f'驗收題 {p} 不在頁面上'))
    # G9 學習順序：硬先備指向後面的單元
    for lid, n in nodes.items():
        for e in n.get('prereqs') or []:
            o = nodes.get(e['to'])
            if o and int(o['unit'][1:]) > int(n['unit'][1:]):
                out.append(_f('G9', 'warn' if e.get('strength') == '硬' else 'info', lid,
                              f'{e["strength"]}先備 {e["to"]} 在後面的單元（單元 {UNIT_NO(o["unit"])}）'))
    # G10 兩版驗收用到的工具不一樣（同一個學習點的兩輪難度不同）
    for lid, n in nodes.items():
        ps = n.get('proof') or []
        if len(ps) == 2:
            du = U.get(n['unit'])
            a, b = (detect_tools(_proof_text(du, p), cfg) for p in ps)
            if a != b:
                out.append(_f('G10', 'info', lid, '兩版驗收用到的工具不一樣：第一版 ' + ('、'.join(sorted(a)) or '無')
                              + '；第二版 ' + ('、'.join(sorted(b)) or '無')))
    out += start_leak(hall, root, st)
    out += check_std(hall, nodes, root)
    out += check_cases(hall, root)
    out += check_measures(hall, root, nodes, U, cfg)
    return out


_NUM = re.compile(r'\d[\d,]*(?:\.\d+)?')


def start_leak(hall: str, root: Path = ROOT, st: dict | None = None) -> list[dict]:
    """G14 起點題只確認：正解的數字如果題幹裡就有，不懂的人照抄也會答對，確認不了。擋。"""
    st = st if st is not None else starts(root)
    page = _page_of(hall, root)
    nums = lambda t: {x.replace(',', '') for x in _NUM.findall(str(t or ''))}
    out = []
    for sid, s in sorted(st.items()):
        if s.get('retired'):
            continue
        for a in s.get('aliases') or []:
            if a.get('page') != page or a.get('answer') is None or not a.get('options'):
                continue
            ans = nums(a['options'][a['answer']])
            if ans and ans <= nums(a.get('q')):
                out.append(_f('G14', 'block', sid, f'起點題的正解「{a["options"][a["answer"]]}」照抄題幹的數字就答得對：不懂的人也會選它，確認不了'))
    return out


SPEC_GUIDE = """\
# 起草包：補出貨規格（{hall}／{u}）

你是 A3（知識內容專家），替下面每個學習點補齊出貨規格的三個欄位，直接寫進 `halls/{hall}/graph/<學習點代號>.yaml`：
`measure`（量測題：易、中、難各一題）、`misconceptions`（迷思）、`measures_other`（量到別的能力檢查）。其他欄位不要動。
寫完跑 `python3 -m foundry graph check --hall {hall} -v | grep -E "LP-{code}-{useq}"`，把 G3、G11、G12、G13 的 block 修到 0，warn 能修就修。

## 格式（照頁面的驗收題：情境＋題目，三個選項或填數字）

```yaml
measure:
- level: 易                       # 易／中／難，三題各一，題目不同（不是同一題換數字）
  scene: 一句情境（可省略）
  ask: 題目
  options: [正解或誘答, …]          # 選擇題 3 個選項（頁面用 3 個）；填數字的題不寫 options
  answer: 0                        # 選擇題：正解序號（0 起算）；填數字：數值
  unit: μs                         # 填數字的題要寫；選項有數字的選擇題寫選項數字的單位（% 可省略）；個、顆、次這類量詞照寫
  vars:                            # 題目（情境＋題目＋選項）裡寫出來的每一個數字都要列在這裡（0–3 的整數除外）
    T1: {{value: 80, unit: μs, from: 情境}}
    t:  {{value: 40, unit: μs, from: T6}}
  calc: 'exp(-t/T1)'               # 程式算正解（SymPy 語法；ln、exp、sqrt、log10）。填數字的題必填；選項有數字的選擇題也必填，算出來要對到正解選項
  distractors: {{1: M1, 2: 算錯}}     # 每個錯的選項 → 迷思代號，或「算錯」（常見算錯、漏一步）
  why: 一兩句：正解怎麼來；錯的選項錯在哪
misconceptions:
- id: M1
  text: 常見的錯誤想法（寫成學生心裡的那句話）
  seen_in: 頁面上哪裡出現過這個錯（路徑），沒有就省略
measures_other:
  reading: 題目多長、要不要讀圖表（一句）
  calc: 計算幾步、用到計算機哪個鍵（一句）
  background: 需不需要題目以外的背景知識（一句）
```

## 規則（程式會檢查）

- **數字只能從事實卡帶入**：vars 的 from 寫事實卡代號（例：F-QC-0007，數字要在卡的 numbers 裡）、教學值（T1…，下方表格）、
  頁面參數（例：u5.params）、頁面原文的路徑（例：u0.case.data[2][1]，數字要在那一段裡），或「情境」（假設的情境數字，不是關於真實世界的說法）。
  真實世界的數據一律引卡，不要自己寫。公式裡的常數（例：√(8·EJ·EC) 的 8）直接寫在 calc，不用列 vars；題目文字裡寫出來的數字才要列。
- vars 的 value 照題目寫出來的樣子：題目寫「1%」就是 {{value: 1, unit: '%'}}；寫「80 μs」就是 {{value: 80, unit: μs}}。
- **答案用程式算**：calc 用 vars 的名字；程式會換成題目的 unit 比對（相對差 2% 以內）。錯的選項的數字要和正解差 15% 以上。
- **不提示**：題目裡不寫「提示」「公式是」「先算出」「記得用」；但條件要給足（只看這一題就算得出來）。
- **不要和驗收題重複**：驗收題留給隔天，量測題換情境、換數字、換問法（相似度 0.75 以上會擋）。
- **難度**：易＝一步、直接用觀念；中＝兩三步或要選對方法；難＝多步、要判斷或找錯。三題都量同一個學習點，不量到別的。
- **字數上限**（情境＋題目）：易 90、中 120、難 150。算式步數上限：易 2、中 4、難 6。
- **工具**：題目只能用到這個學習點已經連的工具（下面每個學習點列了）；用到沒連、又超過高一地板的工具（例如沒連 e^(−x) 卻出 exp）會擋，
  在地板內但沒連的會提醒。
  程度地板高一；計算機有 e^(、ln(、√(、×10^、x^y 五個鍵（x^y 是 g13 加的一般次方鍵，高一 N-10-3）；填數字用兩格輸入（有效數字 × 10 的次方），容許 ±10%。
- **誘答是真的迷思**：每個錯的選項對應一個學生真的可能有的想法（迷思清單）或常見算錯；選項長短相近，正解不要特別長或特別精確。
- 概念點多出選擇題；能力指標（算得出、估得出）至少一題填數字。
- 用繁體中文（台灣用語），句子短；說明講「為什麼」。

"""


def spec_packet(hall: str, u: str, root: Path = ROOT) -> str:
    """補出貨規格的起草包：一個單元一份，給起草的 agent（A3）讀。"""
    from .model import load_hall
    h = load_hall(hall, root)
    U = units(hall, root)
    du = U[u]
    tl = tools(root)
    nodes = {k: n for k, n in lps(hall, root).items() if n['unit'] == u}
    code = hall_code(hall, root)
    useq = f'{int(u[1:]) + 1:02d}'
    out = [SPEC_GUIDE.format(hall=hall, u=u, code=code, useq=useq)]
    out.append('## 這個單元的學習點\n')
    for lid, n in sorted(nodes.items()):
        out.append(f'### {lid} {n["name"]}（{n["type"]}）\n目標 {n["target"]}：{(n.get("origin") or {}).get("text", "")}')
        es = [f'{e["to"]} {tl.get(e["to"], {}).get("name", "")}（{e.get("strength", "")}）' for e in n.get('tools') or []]
        out.append('連的工具：' + ('、'.join(es) or '無'))
        pre = [f'{e["to"]}（{e.get("strength", "")}）' for e in n.get('prereqs') or []]
        out.append('先備：' + ('、'.join(pre) or '無'))
        for t in (du.get('targets') or {}).values():
            for pr in t['proofs']:
                if pr['path'] in (n.get('proof') or []):
                    opts = '｜'.join(f'{"✓" if j == pr["answer"] else " "}{o}' for j, o in enumerate(pr['options'])) if pr['options'] \
                        else f'填數字，正解 {pr["answer"]:.4g} {pr.get("unit", "")}'
                    out.append(f'驗收題（不要重複）{pr["path"]}：{pr.get("scene", "")} {pr["ask"]}｜{opts}｜說明：{pr.get("why", "")}')
        out.append('')
    tids = sorted({e['to'] for n in nodes.values() for e in n.get('tools') or []})
    if tids:
        out.append('## 工具（頁面怎麼教）\n')
        page = _page_of(hall, root)
        for tid in tids:
            al = next((a for a in tl.get(tid, {}).get('aliases', []) if a.get('page') == page), {})
            out.append(f'- {tid} {tl[tid]["name"]}：{al.get("body", "")}')
        out.append('')
    cards = [c for c in h.cards.values() if any(p.startswith(u + '.') for p in c.used_in)]
    out.append('## 事實卡（真實數據只能從這裡帶）\n')
    for c in cards:
        out.append(f'- {c.id}｜{c.title}｜numbers: {c.numbers}｜判定：{c.verdict}')
    tv = [t for t in h.teaching if t.get('unit') == u]
    if tv:
        out.append('\n## 教學值\n')
        for t in tv:
            out.append(f'- {t["id"]}｜{t["name"]}｜numbers: {t.get("numbers")}')
    ps = h.params_for(u)
    if ps:
        out.append(f'\n## 頁面參數（from 寫 {u}.params）\n')
        for p_ in ps:
            out.append(f'- {p_.get("set")}：' + '、'.join(f'{k}={v:.4g}' if isinstance(v, float) else f'{k}={v}' for k, v in p_['values'].items()))
    out.append('\n## 單元原文\n')
    out.append(lesson_text(hall, u, root, limit=12000))
    return '\n'.join(out)


# ---------- 量測題（出貨規格）：G11 題目本身、G12 迷思與誘答、G13 量到別的能力 ----------
def unit_of(u: str | None) -> str | None:
    """題目寫的單位 → Pint 的單位；個、顆、次這類量詞與空白都是無因次。"""
    u = (u or '').strip()
    if not u or re.fullmatch(r'[個顆次步道條層倍輪人台片]+|無|none|-', u):
        return None
    u = re.sub(r'^[個顆次步道條層倍輪人台片]+/', '1/', u)     # 片/小時 這類「量詞每單位」→ 1/hour
    for zh, en in (('毫秒', 'ms'), ('微秒', 'us'), ('奈秒', 'ns'), ('秒', 's'), ('分鐘', 'min'), ('小時', 'hour'),
                   ('天', 'day'), ('年', 'year')):
        u = u.replace(zh, en)
    u = u.replace('/□', '')     # 片電阻 Ω/□（歐姆每方塊）：因次就是歐姆
    return u.replace('μ', 'u').replace('µ', 'u').replace('Ω', 'ohm').replace('%', 'percent')


def measure_value(item: dict):
    """照 vars 與 calc 算出正解（換成題目寫的單位）；沒有 calc 回 None。"""
    from . import calc
    if not item.get('calc'):
        return None
    env = {k: calc.q(v['value'], unit_of(v.get('unit'))) for k, v in (item.get('vars') or {}).items()}
    r = calc.evaluate(item['calc'], env)
    q = r if hasattr(r, 'to') else calc.Q_(r, 'dimensionless')
    want = unit_of(item.get('unit')) or 'dimensionless'
    return float(q.to(want).magnitude)


def calc_tools(expr: str, cfg: dict) -> set[str]:
    m = (cfg.get('measure') or {}).get('calc_tools') or {}
    out = {tid for fn, tid in m.items() if re.search(rf'\b{fn}\s*\(', expr or '')}
    if re.search(r'10\s*\*\*', expr or ''):
        out.add('TL-0001')
    return out


def _source_ok(v: dict, h, unit_cards: list, segs: dict | None = None) -> tuple[str, str] | None:
    """變數的來源對不對：回傳（等級, 訊息）或 None。segs：頁面原文（路徑 → 文字）。"""
    from .text import close, numbers
    src = str(v.get('from') or '')
    val = abs(float(v['value']))
    if segs is not None and re.fullmatch(r'u\d+\.(?!params$)[\w.\[\]]+', src):
        if src not in segs:
            return 'block', f'頁面原文沒有 {src} 這一段'
        if not any(close(val, x) for x in numbers(segs[src])):
            return 'block', f'頁面原文 {src} 沒有 {v["value"]} 這個數字（原文：{_short(segs[src], 40)}）'
        return None
    if re.fullmatch(r'F-[A-Z]+-\d{4}', src):
        c = h.cards.get(src)
        if not c:
            return 'block', f'事實卡 {src} 不存在'
        if not any(close(val, float(n), rel=0.005) for n in c.numbers):
            return 'block', f'事實卡 {src} 沒有 {v["value"]} 這個數字'
        return None
    if re.fullmatch(r'T\d+', src):
        t = next((t for t in h.teaching if t['id'] == src), None)
        if not t:
            return 'block', f'教學值 {src} 不存在'
        if not any(close(val, float(n), rel=0.005) for n in t.get('numbers') or []):
            return 'warn', f'教學值 {src}（{t.get("name", "")}）的數字是 {t.get("numbers")}，這裡寫 {v["value"]}'
        return None
    if re.fullmatch(r'u\d+\.params', src) or src == '情境':
        if src == '情境' and not (val.is_integer() and val <= 12):
            hit = [c.id for c in unit_cards if any(close(val, float(n), rel=0) for n in c.numbers)]
            if hit:
                return 'warn', f'情境數字 {v["value"]} 和事實卡 {hit[0]} 的數字一樣：是真實數據就改成引用那張卡'
        return None
    return 'block', '來源要寫事實卡代號、教學值、頁面參數、頁面原文的路徑或「情境」'


SOLVE_GUIDE = """\
# 盲解包：量測題（{hall}，{n} 題）

你是解題的人，看不到正解、也看不到出題的人怎麼想。請像一個認真、學過這一館的高一生那樣，**只看題目**把每一題做出來，
同時當審題的人：題目本身有問題就寫在 issue。

- 選擇題：answer 寫你選的選項序號（0 起算）。填數字的題：answer 寫數值，unit 寫單位（題目指定的單位）。
- sure：你對自己答案的把握（高／中／低）。
- issue：題目有問題才寫，一句話；沒有就空字串。要看的問題：
  看不懂或有兩種讀法；兩個選項都對、或沒有一個對；條件不夠、要用題目以外的知識；
  超出高一（要用到沒教的數學）；其實主要在考閱讀、計算量或背景知識，不是在考題目想考的那件事；
  題目自己透露答案（提示、選項長短明顯不同）。
- 學生手上的計算機只有 e^(、ln(、√(、×10^、x^y 五個鍵（x^y 是一般的次方，例：0.99 x^y 110）。頁面教過的工具列在最後。

只回 JSON（寫進 {out}），不要其他文字：
{{"<題號>": {{"answer": 0, "unit": "", "sure": "高", "issue": ""}}, …}}

"""


def solve_items(hall: str, root: Path = ROOT, only: list[str] | None = None) -> list[dict]:
    """量測題拿掉正解、說明、算式、誘答標註：盲解用。題號＝學習點.m序號。"""
    out = []
    ids = {o for o in only or [] if '.m' in o}            # 題號（LP-SEMI-0304.m2）：只重解改過的題
    units = {o for o in only or [] if '.m' not in o}
    for lid, n in sorted(lps(hall, root).items()):
        for k, it in enumerate(n.get('measure') or []):
            if only and n['unit'] not in units and f'{lid}.m{k}' not in ids:
                continue
            out.append({'id': f'{lid}.m{k}', 'lp': lid, 'level': it.get('level'), 'scene': it.get('scene', ''),
                        'ask': it.get('ask', ''), 'options': it.get('options') or [],
                        'unit': '' if it.get('options') else it.get('unit', '')})
    return out


def solve_packet(hall: str, root: Path = ROOT, only: list[str] | None = None, out: str = 'answers.json') -> str:
    items = solve_items(hall, root, only)
    lines = [SOLVE_GUIDE.format(hall=hall, n=len(items), out=out), '## 題目\n']
    for x in items:
        lines.append(f'### {x["id"]}（{x["level"]}）')
        if x['scene']:
            lines.append(x['scene'])
        lines.append(x['ask'])
        if x['options']:
            lines += [f'  ({j}) {o}' for j, o in enumerate(x['options'])]
        else:
            lines.append(f'  填數字（單位：{x["unit"] or "無"}）')
        lines.append('')
    page = _page_of(hall, root)
    lines.append('## 頁面教過的工具\n')
    for tid, t in sorted(tools(root).items()):
        al = next((a for a in t['aliases'] if a.get('page') == page), None)
        if al:
            lines.append(f'- {t["name"]}：{al.get("body", "")}')
    return '\n'.join(lines) + '\n'


def solve_compare(hall: str, answers: dict, root: Path = ROOT, by: str = '', only: list[str] | None = None) -> dict:
    """盲解的答案對正解：對不上、或解題的人說題目有問題的，列出來回頭改題（或送判準）。"""
    from . import calc
    mc = (spec(root).get('measure') or {})
    tol = mc.get('solve_rel', 0.10)                       # 頁面的填數字容許 ±10%
    nodes = lps(hall, root)
    rows = []
    for x in solve_items(hall, root, only):
        it = nodes[x['lp']]['measure'][int(x['id'].rsplit('.m', 1)[1])]
        a = answers.get(x['id'])
        r = {'id': x['id'], 'level': x['level'], 'ask': x['ask']}
        if a is None:
            r['result'] = '沒答'
        elif x['options']:
            r['key'], r['got'] = it['answer'], a.get('answer')
            r['result'] = '一致' if a.get('answer') == it['answer'] else '不一致'
        else:
            try:
                got = float(a.get('answer'))
                gu = unit_of(a.get('unit')) or unit_of(it.get('unit')) or 'dimensionless'
                got = float(calc.Q_(got, gu).to(unit_of(it.get('unit')) or 'dimensionless').magnitude)
            except Exception:  # noqa: BLE001
                got = None
            r['key'], r['got'] = it['answer'], got
            if got is None:
                r['result'] = '不一致'
            else:
                d = abs(got - it['answer']) / max(abs(it['answer']), 1e-12)
                r['result'] = '一致' if d <= it.get('tol', tol) else '不一致'   # 單題容許量：常見錯解離正解太近時收緊
                if r['result'] == '一致' and d > mc.get('answer_rel', 0.02):
                    r['note'] = f'差 {d:.0%}：頁面容許內，但估法不同'
        if a:
            r['sure'] = a.get('sure', '')
            if (a.get('issue') or '').strip():
                r['issue'] = a['issue'].strip()
        rows.append(r)
    c = Counter(r['result'] for r in rows)
    return {'hall': hall, 'by': by, 'only': list(only or []), 'total': len(rows), 'counts': dict(c),
            'mismatch': [r for r in rows if r['result'] == '不一致'],
            'issues': [r for r in rows if r.get('issue')],
            'missing': [r['id'] for r in rows if r['result'] == '沒答'], 'rows': rows}


def check_measures(hall: str, root: Path, nodes: dict, U: dict, cfg: dict) -> list[dict]:
    from .model import load_hall
    from .text import close, numbers
    import sympy as sp
    mc = cfg.get('measure') or {}
    h = load_hall(hall, root)
    ctry = country('tw', root)
    segs = {x['path']: x['text'] for x in _content(hall, _page_of(hall, root), root)['segments']}
    out = []
    for lid, n in nodes.items():
        items = n.get('measure') or []
        if not items:
            continue
        unit_cards = [c for c in h.cards.values() if any(p.startswith(n['unit'] + '.') for p in c.used_in)]
        mids = {m['id'] for m in n.get('misconceptions') or []}
        used_m = set()
        linked = {e['to'] for e in n.get('tools') or []}
        du = U.get(n['unit']) or {}
        proofs = [p for t in (du.get('targets') or {}).values() for p in t['proofs'] if p['path'] in (n.get('proof') or [])]
        asks = []
        for k, it in enumerate(items):
            w = f'{lid}.measure[{k}]（{it.get("level", "?")}）'
            acc = it.get('accept') or {}       # 看過、接受的提醒：{代碼: 理由}，降為 info

            def F(code, level, msg, w=w, acc=acc):
                if level == 'warn' and acc.get(code):
                    level, msg = 'info', f'{msg}（已確認：{acc[code]}）'
                out.append(_f(code, level, w, msg))
            opts = it.get('options') or []
            text = f'{it.get("scene", "")} {it.get("ask", "")}'.strip()
            if not it.get('ask'):
                F('G11', 'block', '沒有題目（ask）')
                continue
            if it.get('level') not in cfg['spec']['measure_levels']:
                F('G11', 'block', f'難度要寫 {"／".join(cfg["spec"]["measure_levels"])}')
            if not it.get('why'):
                F('G11', 'block', '沒有說明（why）：答錯的學生要知道錯在哪')
            # 題目本身
            if opts:
                if len(opts) not in mc.get('options', [3, 4]):
                    F('G11', 'block', f'選項 {len(opts)} 個（要 {"或".join(map(str, mc.get("options", [3, 4])))} 個）')
                if not isinstance(it.get('answer'), int) or not 0 <= it['answer'] < len(opts):
                    F('G11', 'block', '正解要寫選項的序號（0 起算）')
                    continue
            elif not isinstance(it.get('answer'), (int, float)):
                F('G11', 'block', '填數字的題要有數值正解')
                continue
            # 填數字的題：常見錯解（traps）不能落在判分容許量內；頁面的 ±10% 收不住時，用 tol 收緊（只能收緊，要寫理由）
            base = mc.get('solve_rel', 0.10)
            t_ = it.get('tol', base)
            if 'tol' in it and (opts or not isinstance(t_, (int, float)) or not 0 < t_ < base):
                F('G11', 'block', f'tol 只用在填數字的題，要介於 0 和頁面容許量 {base:.0%} 之間（只能收緊）')
            elif 'tol' in it and not it.get('tol_why'):
                F('G11', 'block', 'tol 要寫 tol_why：為什麼這題要收緊容許量')
            elif not opts:
                near = [w for w in it.get('traps') or [] if abs(w - it['answer']) <= abs(it['answer']) * t_]
                if near:
                    F('G11', 'block', f'常見錯解 {near} 在判分容許量 ±{t_:.0%} 內：兩個都算對（加 tol 收緊，或換數字）')
            # 數字只能從事實卡、教學值、頁面參數或情境帶入
            vars_ = it.get('vars') or {}
            for name, v in vars_.items():
                if not isinstance(v, dict) or 'value' not in v:
                    F('G11', 'block', f'變數 {name} 要寫 value 與 from')
                    continue
                bad = _source_ok(v, h, unit_cards, segs)
                if bad:
                    F('G11', bad[0], f'變數 {name}：{bad[1]}')
            vals = [abs(float(v['value'])) for v in vars_.values() if isinstance(v, dict) and 'value' in v]
            nums = numbers(text)
            ok = [x for x in nums if any(close(val, x) for val in vals)]
            for x in nums:
                if x in ok or (x.value.is_integer() and x.value <= mc.get('free_ints', 3)) \
                        or any(x.text in y.text and y.text != x.text for y in ok):
                    continue
                F('G11', 'block', f'題目的數字 {x.text} 沒有列在 vars（數字只能從事實卡、教學值、頁面參數或情境帶入）')
            # 答案用程式算
            numeric_opts = [numbers(o) for o in opts]
            if (not opts or any(numeric_opts)) and not it.get('calc'):
                F('G11', 'block', '要有 calc：答案用程式算')
            elif it.get('calc'):
                try:
                    got = measure_value(it)
                except Exception as e:  # noqa: BLE001
                    F('G11', 'block', f'calc 算不出來：{str(e)[:80]}')
                    got = None
                if got is not None:
                    if not opts:
                        if not abs(got - it['answer']) <= abs(it['answer']) * mc.get('answer_rel', 0.02) + 1e-12:
                            F('G11', 'block', f'程式算出 {got:.4g}，正解寫 {it["answer"]}')
                    else:
                        key = numeric_opts[it['answer']]
                        ou = it.get('unit') or ('%' if '%' in opts[it['answer']] else None)
                        if ou:
                            got = measure_value(dict(it, unit=ou))
                        if not key or not any(close(got, x, rel=mc.get('answer_rel', 0.02)) for x in key):
                            F('G11', 'block', f'程式算出 {got:.4g}，正解選項是「{opts[it["answer"]]}」')
                        for j, ns in enumerate(numeric_opts):
                            if j != it['answer'] and ns and any(abs(x.value - got) <= abs(got) * mc.get('distinct_rel', 0.15) for x in ns):
                                F('G11', 'block', f'選項「{opts[j]}」和正解只差 {mc.get("distinct_rel", 0.15):.0%} 以內：兩個都算對')
                    try:
                        v_ = sp.count_ops(sp.sympify(it['calc'].replace('ln(', 'log(')), visual=True)
                        ops = int(v_.subs({x: (0 if x.name == 'NEG' else 1) for x in v_.free_symbols})) if v_ != 0 else 0  # 負號不算一步
                        lim = (mc.get('max_ops') or {}).get(it.get('level'))
                        if lim and ops > lim:
                            F('G13', 'warn', f'算式 {ops} 步，超過{it.get("level")}的上限 {lim}：可能主要在考計算量')
                    except Exception:  # noqa: BLE001
                        pass
            if any(wd in text for wd in mc.get('hint_words') or []):
                F('G11', 'warn', '題目裡有提示（量測題不提示）')
            for p in proofs:
                s_ = similarity(it['ask'], p['ask'])
                if s_ >= mc.get('similar_to_proof', 0.75):
                    F('G11', 'block', f'和驗收題 {p["path"]} 太像（{s_:.2f}）：驗收題留給隔天，量測題要換題')
            for j, a in enumerate(asks):
                if similarity(it['ask'], a) >= 0.85:
                    F('G11', 'warn', f'和第 {j + 1} 題幾乎一樣：三個難度要是三題')
            asks.append(it['ask'])
            # 迷思與誘答
            if opts:
                dist = {int(k): v for k, v in (it.get('distractors') or {}).items()}
                for j in range(len(opts)):
                    if j == it['answer']:
                        continue
                    m = dist.get(j)
                    if not m:
                        F('G12', 'block', f'錯的選項「{opts[j]}」沒有標是哪一種錯（迷思代號或「算錯」）')
                    elif m != '算錯' and m not in mids:
                        F('G12', 'block', f'錯的選項「{opts[j]}」標的迷思 {m} 不在這個學習點的迷思清單')
                    else:
                        used_m.add(m)
            # 量到別的能力：字數、工具
            lim = (mc.get('max_text') or {}).get(it.get('level'))
            if lim and len(text) > lim:
                F('G13', 'warn', f'情境＋題目 {len(text)} 字，超過{it.get("level")}的上限 {lim}：可能主要在考閱讀')
            by_calc = calc_tools(it.get('calc', ''), cfg)
            if 'TL-0007' in linked and not re.search(r'\b(u|n|m|k|M|G)\w*\s*\*\s*10\s*\*\*\s*-?\d', it.get('calc', '')):
                by_calc.discard('TL-0001')          # dB 換成倍數就是 10 的次方：頁面教 dB 時一起教
            by_text = detect_tools(text + ' ' + ' '.join(opts), cfg)
            for tid in sorted((by_calc | by_text) - linked):
                high = above_floor(tid, ctry)
                if high:
                    F('G13', 'block', f'用到 {tid}（{high}），這個學習點沒有連這個工具：換題，或補工具邊（送判準）')
                elif tid in by_calc:
                    F('G13', 'warn', f'算式用到 {tid}，這個學習點沒有連這個工具（在地板內）：確認是不是該連')
                else:
                    F('G13', 'info', f'題目字面像是用到 {tid}（程式比對字面）')
        for m in sorted(mids - used_m):
            out.append(_f('G12', 'info', lid, f'迷思 {m} 沒有對到任何誘答（填數字的題也會遇到，留著）'))
    out += answer_spread(hall, nodes, mc)
    return out


def answer_spread(hall: str, nodes: dict, mc: dict) -> list[dict]:
    """G15 答案位置：全館的選擇題，正解不能集中在同一個位置（只看位置就猜得中）。
    甲乙丙找錯題另成一組（看的是錯句排在第幾句）；選項數不同的分開算。"""
    sp_ = mc.get('answer_spread') or {}
    groups = defaultdict(list)
    for n in nodes.values():
        for it in n.get('measure') or []:
            opts = it.get('options') or []
            if len(opts) < 2 or not isinstance(it.get('answer'), int):
                continue
            g = '甲乙丙找錯' if opts[:3] == ['甲', '乙', '丙'] else f'{len(opts)} 選 1'
            groups[g].append(it['answer'])
    out = []
    for g, ans in sorted(groups.items()):
        if len(ans) < sp_.get('min_items', 12):
            continue
        k = 3 if g == '甲乙丙找錯' else int(g.split()[0])
        pos, c = Counter(ans).most_common(1)[0]
        share = c / len(ans)
        level = 'block' if share > sp_.get('block', 0.5) else 'warn' if share > 1 / k + sp_.get('warn_over', 0.09) else None
        if level:
            dist = '、'.join(f'第 {i + 1} 個 {Counter(ans)[i]}' for i in range(k))
            out.append(_f('G15', level, hall, f'{g}共 {len(ans)} 題，正解在第 {pos + 1} 個的有 {c} 題（{share:.0%}；{dist}）：只看位置就猜得中，重排選項'))
    return out


def summary(findings: list[dict]) -> dict:
    s = defaultdict(lambda: defaultdict(int))
    for f in findings:
        s[f['code']][f['level']] += 1
    return {k: dict(v) for k, v in sorted(s.items())}


# ---------- 審核：另一家模型獨立重建 ----------
REBUILD_PROMPT = """你是知識圖譜的審核者。另一個模型已經替這個單元的學習點畫了先備關係，但你看不到它畫的邊；請你只根據下面的單元原文與節點清單，自己獨立畫一次。

【定義】
- 學習點：隔天驗收一題能驗的一件事。下面的清單是固定的，不要新增、合併或改名。
- 先備（學習點 → 學習點）只分兩級：
  硬＝沒會就學不了：不會它，這個學習點的驗收題做不出來。
  軟＝會了比較順：不會它還做得出來，但會卡、會慢。
  沒有關係的就不要列。先備可以指向任何單元的學習點（包括前面單元的），但不能指向自己。
- 用到工具（學習點 → 工具）：驗收題要用到的跨館技能，同樣分硬／軟。題目裡已經把值給了（例如寫明 ln(0.61) ≈ −0.49），就不算硬用到那個工具。
- 從起點出發（學習點 → 起點）：這個學習點建立在哪個學生本來就會的概念上；沒有就不列。
- 學生的程度地板是台灣高一。

【這個單元的學習點與驗收題】
{targets}

【單元原文（講解、計算、情境）】
{lesson}

【全館學習點清單（先備只能指向這些）】
{lp_list}

【工具清單】
{tool_list}

【起點清單】
{start_list}

只回 JSON，不要其他文字：
{{"lps": {{"<這個單元的學習點代號>": {{"prereqs": [{{"to": "LP-…", "strength": "硬或軟", "why": "一句話"}}], "tools": [{{"to": "TL-…", "strength": "硬或軟", "why": "一句話"}}], "starts": [{{"to": "ST-…", "why": "一句話"}}]}}}}}}
這個單元的每個學習點都要出現在 lps 裡（沒有邊就給空陣列）。"""


def _short(s: str, n: int = 60) -> str:
    s = re.sub(r'\s+', ' ', s or '')
    return s if len(s) <= n else s[:n] + '…'


def rebuild_prompt(hall: str, u: str, root: Path = ROOT) -> str:
    nodes, tl, st = lps(hall, root), tools(root), starts(root)
    U = units(hall, root)
    du = U[u]
    page = _page_of(hall, root)
    mine = {k: n for k, n in sorted(nodes.items()) if n['unit'] == u}
    tg = []
    for lid, n in mine.items():
        tg.append(f'{lid}｜{n["name"]}（{n["type"]}）')
        for p in n.get('proof') or []:
            for t in du['targets'].values():
                for x in t['proofs']:
                    if x['path'] == p:
                        opts = '；'.join(f'({chr(65 + i)}) {o}' for i, o in enumerate(x['options']))
                        ans = (f'答案：({chr(65 + x["answer"])})' if isinstance(x['answer'], int) and x['options'] else '')
                        tg.append(f'  驗收題：{x["scene"]} {x["ask"]} {opts} {ans} 說明：{x["why"]}'.replace('  ', ' ', 1))
        if not (n.get('proof') or []) and n.get('std'):
            # 只由標準版驗收的點：標準版的題是計分題，不進公開庫，也不寫進重建包；用同一件事的量測題代表
            tg.append(f' （頁面沒有這個點的驗收題；隔天驗收的標準版在 {"、".join(n["std"])} 驗。下面是量同一件事的題，當作驗收題看）')
            for it in n.get('measure') or []:
                opts = '；'.join(f'({chr(65 + i)}) {o}' for i, o in enumerate(it.get('options') or []))
                ans = (f'答案：({chr(65 + it["answer"])})' if it.get('options') else f'答案：{it.get("answer")} {it.get("unit", "")}'.rstrip())
                tg.append(f' 代表題（{it.get("level")}）：{it.get("scene", "")} {it.get("ask", "")} {opts} {ans} 說明：{it.get("why", "")}')
    lp_list = '\n'.join(f'{k}｜單元 {UNIT_NO(n["unit"])}｜{n["name"]}' for k, n in sorted(nodes.items()))
    tool_list = '\n'.join(f'{k}｜{t["name"]}｜' + _short(next((a['body'] for a in t['aliases'] if a['page'] == page), t['aliases'][0]['body']), 90)
                          for k, t in sorted(tl.items()) if any(a['page'] == page for a in t['aliases']))
    start_list = '\n'.join(f'{k}｜{s["name"]}' for k, s in sorted(st.items()) if not s.get('retired'))   # 退役的起點不給
    head = f'單元 {du["no"]}：{du["title"]}\n單元終點：{du["end"]}\n'
    return REBUILD_PROMPT.format(targets=head + '\n'.join(tg), lesson=lesson_text(hall, u, root), lp_list=lp_list,
                                 tool_list=tool_list, start_list=start_list)


def _gemini_cfg(root: Path) -> dict:
    rc = load_rules('recheck', root)
    g = dict(rc['gemini'])
    rb = spec(root).get('rebuild') or {}
    if rb.get('model'):
        g['model'] = rb['model']
    return {'gemini': g, 'tools': [] if not rb.get('web') else rc.get('tools', [])}


def rebuild(hall: str, root: Path = ROOT, transport=None, only: list[str] | None = None, out: Path | None = None) -> Path:
    """每個單元送一次另一家模型 → graph/runs/<館>/rebuild-<日期>.json（逐單元存，失敗的下次補跑）。"""
    from . import recheck
    import time
    cfg = _gemini_cfg(root)
    cfg['tools'] = []          # 獨立重建一律不上網
    today = dt.date.today().isoformat()
    out = out or root / 'graph' / 'runs' / hall / f'rebuild-{today}.json'
    data = json.loads(out.read_text(encoding='utf-8')) if out.exists() else {'hall': hall, 'model': cfg['gemini']['model'], 'units': {}}
    nodes = lps(hall, root)
    manual = transport is None and recheck.provider_for('gemini', root=root, say=lambda m: None) == 'manual'
    if manual:                 # Gemini 暫停：匯出代答包（每單元一份 prompt），由另一個 Claude 工作階段填 lps
        data.update(model=f'{recheck.stand_in(root)["by"]}（代 Gemini）', stand_in=recheck.stand_in(root)['by'])
    for u in units(hall, root):
        if only and u not in only:
            continue
        if data['units'].get(u, {}).get('lps'):
            continue
        prompt = rebuild_prompt(hall, u, root)
        if manual:
            data['units'][u] = {'prompt': prompt, 'lps': {}, 'todo': '照 prompt 回 JSON，寫進 lps（{學習點代號: {prereqs, tools, starts}}）'}
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
            continue
        try:
            r = recheck.ask_gemini(prompt, cfg, transport)
            want = {k for k, n in nodes.items() if n['unit'] == u}
            got = r.get('lps') or {}
            data['units'][u] = {'lps': {k: v for k, v in got.items() if k in want},
                                'missing': sorted(want - set(got)), 'extra': sorted(set(got) - want)}
        except Exception as ex:  # noqa: BLE001 — 記下來，下次補跑
            data['units'][u] = {'error': str(ex)[:300]}
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
        if transport is None and (spec(root).get('rebuild') or {}).get('pause_seconds'):
            time.sleep(spec(root)['rebuild']['pause_seconds'])
    return out


def rebuilt_nodes(path: Path) -> dict[str, dict]:
    data = json.loads(path.read_text(encoding='utf-8'))
    out = {}
    for u, v in data['units'].items():
        for lid, n in (v.get('lps') or {}).items():
            out[lid] = {'prereqs': n.get('prereqs') or [], 'tools': n.get('tools') or [], 'starts': n.get('starts') or []}
    return out


# ---------- 審核：逐條比對與分流 ----------
def snapshot(hall: str, root: Path = ROOT, at: str = '') -> Path:
    """判準前先存一份起草的邊（graph/runs/<館>/draft-<日期>.json）：回存會改節點，試點報告要拿起草版算一致率與缺口。"""
    at = at or dt.date.today().isoformat()
    out = root / 'graph' / 'runs' / hall / f'draft-{at}.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    data = {lid: {k: n.get(k) or [] for k in ('prereqs', 'tools', 'starts')} for lid, n in lps(hall, root).items()}
    out.write_text(json.dumps({'hall': hall, 'at': at, 'nodes': data}, ensure_ascii=False, indent=1), encoding='utf-8')
    return out


def draft_nodes(hall: str, root: Path = ROOT) -> dict[str, dict] | None:
    """最早一份起草快照（沒有就回 None）。"""
    runs = sorted((root / 'graph' / 'runs' / hall).glob('draft-*.json'))
    if not runs:
        return None
    return json.loads(runs[0].read_text(encoding='utf-8'))['nodes']


def compare(hall: str, rebuild_path: Path, root: Path = ROOT, nodes: dict | None = None) -> dict:
    """兩張圖逐條比對：兩邊都有、強度相同 → 自動通過；一硬一軟 → 送判準（問強度）；只有一邊有 → 送判準（問有沒有）。
    規則庫（rules/graph_rules.yaml）有同類判例的照判例；起點邊只比有沒有。nodes 給起草快照時，比的是起草版。"""
    A = nodes if nodes is not None else lps(hall, root)
    B = rebuilt_nodes(rebuild_path)
    rows = []
    for lid in sorted(A):
        if lid not in B:
            continue
        for kind, key in (('先備', 'prereqs'), ('工具', 'tools'), ('起點', 'starts')):
            a = {e['to']: e for e in A[lid].get(key) or []}
            b = {e['to']: e for e in B[lid].get(key) or [] if e.get('to') and e['to'] != lid}
            for to in sorted(set(a) | set(b)):
                ea, eb = a.get(to), b.get(to)
                sa = (ea or {}).get('strength', '有' if kind == '起點' else '') if ea else '沒有'
                sb = (eb or {}).get('strength', '有' if kind == '起點' else '') if eb else '沒有'
                if kind == '起點':
                    sa, sb = ('有' if ea else '沒有'), ('有' if eb else '沒有')
                if sa == sb:
                    status = '一致'
                elif ea and eb:
                    status = '強度不同'
                else:
                    status = '只有起草' if ea else '只有重建'
                row = {'from': lid, 'to': to, 'kind': kind, 'draft': sa, 'rebuild': sb, 'status': status,
                       'draft_why': (ea or {}).get('why', ''), 'rebuild_why': (eb or {}).get('why', '')}
                row['route'] = '自動通過' if status == '一致' else '送判準'      # 規則庫的分流在 triage()
                rows.append(row)
    n = len(rows)
    agree = sum(r['status'] == '一致' for r in rows)
    by = defaultdict(int)
    for r in rows:
        by[r['status']] += 1
    return {'hall': hall, 'rebuild': str(rebuild_path.relative_to(root)) if rebuild_path.is_relative_to(root) else str(rebuild_path),
            'edges': n, 'agree': agree, 'rate': round(agree / n, 3) if n else None, 'by_status': dict(by),
            'to_judge': sum(r['route'] == '送判準' for r in rows), 'rows': rows,
            'missing_lps': sorted(set(A) - set(B))}


RULE_LIVE = ('暫定', '確認')


def _recompute(du: dict, paths: list[str]) -> bool:
    """驗收題的說明裡有算式（數字＋運算），就當成要重算才分得出對錯。"""
    for p in paths:
        for t in du['targets'].values():
            for x in t['proofs']:
                if x['path'] == p and re.search(r'\d[\d.,]*\s*[×÷+−\-^]\s*[\d(e√]|e\^\(|√|≈|\d\s*%', x['why']):
                    return True
    return False


def _ctry(cfg: dict | None, root: Path = ROOT) -> dict:
    """規則判地板用的國家設定（試點只有台灣）。"""
    return country('tw', root)


def apply_rules(row: dict, rules: dict, nodes: dict | None = None, U: dict | None = None, cfg: dict | None = None,
                statuses: tuple = RULE_LIVE) -> tuple[dict, str] | None:
    """規則庫裡符合這條邊的規則 → (規則, 規則給的結果)。只用狀態在 statuses 裡的規則。"""
    nodes, U = nodes or {}, U or {}
    n = nodes.get(row['from'], {})
    du = U.get(n.get('unit'), {})
    for r in rules.get('rules') or []:
        if r.get('status') not in statuses:
            continue
        m, then = r.get('match') or {}, r.get('then')
        if m.get('kind') and m['kind'] != row['kind']:
            continue
        if m.get('to') and row['to'] not in ([m['to']] if isinstance(m['to'], str) else m['to']):
            continue
        if m.get('not_to') and row['to'] in m['not_to']:
            continue
        if m.get('target') and n.get('target') not in m['target']:
            continue
        if m.get('pair') and sorted([row['draft'], row['rebuild']]) != sorted(m['pair']):
            continue
        if m.get('not_kind') and row['kind'] in m['not_kind']:
            continue
        if m.get('not_tool_target') and row['kind'] == '工具' and n.get('target') in m['not_tool_target']:
            continue
        if m.get('not_target') and n.get('target') in m['not_target']:
            continue                                       # 進這些驗收題型（判斷題、找錯題）的邊，工具與學習點都不歸這條規則
        if m.get('floor_ok') and not row['to'].startswith('LP-') and floor_check(row['to'], _ctry(cfg)):
            continue                                       # 超出或不保證地板的工具、起點不歸這條規則
        if m.get('min_versions'):                          # 兩端的學習點都要有這麼多版驗收（標準版算足）；拆點後只剩一版的不歸這條規則
            ends = [nodes.get(x) for x in (row['from'], row['to']) if x.startswith('LP-')]
            if any(e is None or (not e.get('std') and len(e.get('proof') or []) < m['min_versions']) for e in ends):
                continue
        if isinstance(then, str):
            return r, then
        if 'same_unit' in then:
            other = nodes.get(row['to']) or {}
            # 同一館、同一單元：起點別名記了館（量子館的 u2 和半導體館的 u2 不是同一個單元）
            hall_of = row['from'].split('-')[1] if row['from'].startswith('LP-') else None
            same = any(a.get('unit') == n.get('unit') and (hall_of is None or hall_code(a.get('hall', ''), ROOT) == hall_of)
                       for a in (starts_by_id(row['to']) or [])) if row['to'].startswith('ST-') \
                else other.get('unit') == n.get('unit') and row['to'].split('-')[1] == row['from'].split('-')[1]
            v = then['same_unit'] if same else then['other_unit']
            if v is None:                                  # 這種情況規則不判（送判準）
                continue
            return r, v
        if 'detected' in then:
            hit = any(row['to'] in detect_tools(_proof_text(du, p), cfg or {'checks': {}}) for p in n.get('proof') or [])
            return r, then['detected'] if hit else then['else']
        if 'recompute' in then:
            return r, then['recompute'] if _recompute(du, n.get('proof') or []) else then['else']
    return None


_STARTS: dict = {}


def starts_by_id(sid: str, root: Path = ROOT) -> list[dict]:
    if not _STARTS:
        _STARTS.update({k: v.get('aliases', []) for k, v in starts(root).items()})
    return _STARTS.get(sid, [])


def _judged(node: dict, kind: str, to: str) -> bool:
    key = {'先備': 'prereqs', '工具': 'tools', '起點': 'starts'}[kind]
    cur = next((e for e in node.get(key) or [] if e['to'] == to), None)
    if cur and cur.get('source') == '判準':
        return True
    return any(e['to'] == to and e['kind'] == kind and e.get('source') == '判準' for e in node.get('rejected') or [])


def triage(cmp: dict, hall: str, root: Path = ROOT, fresh: bool = False) -> dict:
    """比對結果分三堆：自動通過（兩家一致）、照規則（規則庫已確認或暫定的規則）、送判準。
    候選規則蓋得到的邊歸到那張規則卡（規則待確認），不另外出卡；判準卡答過的邊是「已判準」。
    fresh=True 重現判準前的分流（所有規則當候選、不看已判準），試點報告用。"""
    rules, nodes, U, cfg = graph_rules(root), lps(hall, root), units(hall, root), spec(root)
    for r in cmp['rows']:
        r.pop('rule', None), r.pop('ruled', None)
        if r['status'] == '一致':
            r['route'] = '自動通過'
            continue
        if not fresh and _judged(nodes.get(r['from']) or {}, r['kind'], r['to']):
            r['route'] = '已判準'
            continue
        live = None if fresh else apply_rules(r, rules, nodes, U, cfg, RULE_LIVE)
        cand = None if live else apply_rules(r, rules, nodes, U, cfg, ('候選', '暫定', '確認', '退回') if fresh else ('候選',))
        hit = live or cand
        if hit:
            r['rule'], r['ruled'] = hit[0]['id'], hit[1]
        r['route'] = '照規則' if live else '規則待確認' if cand else '送判準'
    by = defaultdict(int)
    for r in cmp['rows']:
        by[r['route']] += 1
    cmp['by_route'] = dict(by)
    cmp['to_judge'] = by.get('送判準', 0)
    cmp['by_rule'] = by.get('照規則', 0)
    return cmp


# ---------- 判準卡 ----------
STRENGTH_OPTS = [{'key': '硬', 'label': '硬先備：不會它，這一題做不出來'},
                 {'key': '軟', 'label': '軟先備：不會也做得出來，但會卡、會慢'},
                 {'key': '無', 'label': '沒有關係'}]


def _name(nid: str, nodes: dict, root: Path = ROOT) -> str:
    if nid.startswith('LP-'):
        n = nodes.get(nid, {})
        return f'{nid}（單元 {UNIT_NO(n["unit"])}）{n.get("name", "")}' if n else nid
    src = tools(root) if nid.startswith('TL-') else starts(root)
    return f'{nid} {src.get(nid, {}).get("name", "")}'


def _proof_html(du: dict, paths: list[str]) -> str:
    import html as H
    out = []
    for p in paths:
        for t in du['targets'].values():
            for x in t['proofs']:
                if x['path'] != p:
                    continue
                v = int(re.search(r'proof\[(\d)\]', p).group(1)) + 1
                opts = ''.join(f'<li>{"<b>" if i == x["answer"] else ""}{H.escape(o)}{"（答案）</b>" if i == x["answer"] else ""}</li>'
                               for i, o in enumerate(x['options']))
                out.append(f'<div class="quote"><b>驗收題第 {v} 版</b>：{H.escape(x["ask"])}'
                           + (f'<ul>{opts}</ul>' if opts else '') + f'<br>說明：{H.escape(x["why"])}</div>')
    return ''.join(out)


def _rep_html(n: dict) -> str:
    """只由標準版驗收的點：卡上用量測題當代表題（標準版的題是計分題，不進公開庫、不印在卡上）。"""
    import html as H
    if (n.get('proof') or []) or not n.get('std'):
        return ''
    out = [f'<p>（頁面沒有這個點的驗收題；隔天驗收的標準版在 {H.escape("、".join(n["std"]))} 驗。下面是量同一件事的題，當作驗收題看。）</p>']
    for it in n.get('measure') or []:
        opts = ''.join(f'<li>{"<b>" if i == it.get("answer") else ""}{H.escape(str(o))}{"（答案）</b>" if i == it.get("answer") else ""}</li>'
                       for i, o in enumerate(it.get('options') or []))
        ans = '' if opts else f'<br>答案：{H.escape(str(it.get("answer")))} {H.escape(it.get("unit", ""))}'
        out.append(f'<div class="quote"><b>代表題（{H.escape(str(it.get("level")))}）</b>：{H.escape((it.get("scene", "") + " " + it.get("ask", "")).strip())}'
                   + (f'<ul>{opts}</ul>' if opts else '') + ans + f'<br>說明：{H.escape(it.get("why", ""))}</div>')
    return ''.join(out)


def edge_cards(hall: str, cmp: dict, root: Path = ROOT) -> list[dict]:
    """送判準的邊 → 判準卡（領域專家，三選一：硬／軟／沒有關係）。兩方看法不標誰畫的，模擬專家盲答時才不會偏向哪一家。"""
    import html as H
    nodes, U = lps(hall, root), units(hall, root)
    cards = []
    for i, r in enumerate([r for r in cmp['rows'] if r['route'] == '送判準'], 1):
        n = nodes[r['from']]
        du = U[n['unit']]
        views = sorted([(r['draft'], r['draft_why']), (r['rebuild'], r['rebuild_why'])], key=lambda v: '硬軟有沒有'.find(v[0][0]))
        say = lambda v: {'硬': '硬先備', '軟': '軟先備', '沒有': '沒有關係'}.get(v[0], v[0]) + (f'：{v[1]}' if v[1] else '')
        ctx = (f'<p>學習點：<b>{H.escape(n["name"])}</b>（{n["type"]}）</p>' + _proof_html(du, n.get('proof') or []) + _rep_html(n)
               + f'<p>要判的邊：{H.escape(_name(r["to"], nodes, root))} → {H.escape(r["from"])}</p>'
               + f'<ul><li>看法 1　{H.escape(say(views[0]))}</li><li>看法 2　{H.escape(say(views[1]))}</li></ul>')
        what = _name(r['to'], nodes, root).split(' ', 1)[-1] if not r['to'].startswith('LP-') else nodes[r['to']]['name']
        cards.append({'id': f'e{i}', 'type': 'choose', 'hall': hall, 'category': '依賴', 'to': '領域專家',
                      'where': f'{du["title"]}（單元 {du["no"]}）｜{r["from"]}',
                      'title': f'「{what}」是這個學習點的先備嗎？', 'ctx': ctx,
                      'ask': f'不會「{what}」，這一題真的做不出來嗎？', 'options': STRENGTH_OPTS, 'recommend': '',
                      'agent': {'says': ''}, 'graph': {'from': r['from'], 'to': r['to'], 'kind': r['kind'],
                                                       'draft': r['draft'], 'rebuild': r['rebuild']}})
    return cards


def proposal_cards(hall: str, root: Path = ROOT) -> list[dict]:
    """halls/<館>/graph/proposals.yaml 裡「待判準」的邊 → 判準卡（和 edge_cards 同一種卡）。
    兩個看法是「現在節點上的」與「提議的」，卡上不標哪個是現在的，模擬專家盲答時才不會偏向現狀。"""
    import html as H
    nodes, U = lps(hall, root), units(hall, root)
    data = yamlio.read(root / 'halls' / hall / 'graph' / 'proposals.yaml', {}) or {}
    key = {'先備': 'prereqs', '工具': 'tools', '起點': 'starts'}
    cards = []
    for i, p in enumerate([p for p in data.get('items') or [] if p.get('status') == '待判準'], 1):
        n = nodes[p['from']]
        du = U[n['unit']]
        cur = next((e for e in n.get(key[p['kind']]) or [] if e['to'] == p['to']), None)
        now = (cur or {}).get('strength', '無') if cur else '無'
        now_why = (cur or {}).get('why', '') if cur else ''
        want = [w for w in ('硬', '軟', '無') if w in p['want']] or ['軟']
        views = [(now, now_why)] + [(w, (p.get('views') or {}).get(w, p['why'])) for w in want if w != now]   # views：卡上每個看法的理由（不寫就用 why）
        views.sort(key=lambda v: '硬軟無'.find(v[0]))
        say = lambda v: {'硬': '硬先備', '軟': '軟先備', '無': '沒有關係'}[v[0]] + (f'：{v[1]}' if v[1] else '')
        ctx = (f'<p>學習點：<b>{H.escape(n["name"])}</b>（{n["type"]}）</p>' + _proof_html(du, n.get('proof') or []) + _rep_html(n)
               + f'<p>要判的邊：{H.escape(_name(p["to"], nodes, root))} → {H.escape(p["from"])}</p>'
               + '<ul>' + ''.join(f'<li>看法 {k}　{H.escape(say(v))}</li>' for k, v in enumerate(views, 1)) + '</ul>')
        what = _name(p['to'], nodes, root).split(' ', 1)[-1] if not p['to'].startswith('LP-') else nodes[p['to']]['name']
        cards.append({'id': f'e{i}', 'type': 'choose', 'hall': hall, 'category': '依賴', 'to': '領域專家',
                      'where': f'{du["title"]}（單元 {du["no"]}）｜{p["from"]}',
                      'title': f'「{what}」是這個學習點的先備嗎？', 'ctx': ctx,
                      'ask': f'不會「{what}」，這一題真的做不出來嗎？', 'options': STRENGTH_OPTS, 'recommend': '',
                      'agent': {'says': ''}, 'graph': {'from': p['from'], 'to': p['to'], 'kind': p['kind'],
                                                       'draft': now, 'rebuild': '/'.join(want), 'proposal': p['id']}})
    return cards


def mark_proposals(hall: str, bid: str, cards: list[dict], root: Path = ROOT) -> None:
    """出了卡的提議標成「已出卡」，記下批次與卡號；判完由 decide 改成「已判」。"""
    p = root / 'halls' / hall / 'graph' / 'proposals.yaml'
    data = yamlio.read(p)
    by = {c['graph']['proposal']: c['id'] for c in cards}
    for it in data['items']:
        if it['id'] in by:
            it['status'] = '已出卡'
            it['card'] = {'batch': bid, 'id': by[it['id']]}
    yamlio.write(p, data)


def rule_cards(hall: str, cmp: dict, judge: str, root: Path = ROOT, start: int = 1) -> list[dict]:
    """候選規則 → 確認規則卡；卡上列出這條規則會決定的邊（最多 8 條）。"""
    import html as H
    nodes = lps(hall, root)
    cards = []
    for r in graph_rules(root).get('rules') or []:
        if r.get('status') != '候選' or r.get('judge') != judge or r.get('carded'):
            continue
        cov = [x for x in cmp['rows'] if x.get('rule') == r['id'] and x['route'] == '規則待確認']
        lis = ''.join(f'<li>{H.escape(_name(x["to"], nodes, root))} → {H.escape(x["from"])}：起草「{x["draft"]}」、重建「{x["rebuild"]}」→ 照規則「{x["ruled"]}」</li>'
                      for x in cov[:8])
        more = f'<p class="note">（還有 {len(cov) - 8} 條）</p>' if len(cov) > 8 else ''
        ctx = (f'<p>{H.escape(r.get("why", ""))}</p>' + (f'<div class="lbl">這條規則會決定的邊（{len(cov)} 條）</div><ul>{lis}</ul>{more}' if cov else ''))
        cards.append({'id': f'r{start + len(cards)}', 'type': 'rule', 'hall': hall, 'category': r['kind'], 'to': judge,
                      'where': f'規則庫 {r["id"]}｜{r["kind"]}', 'title': r['text'][:40] + ('…' if len(r['text']) > 40 else ''),
                      'rule': r['text'], 'ctx': ctx, 'ask': '這條規則對嗎？',
                      'agent': {'says': '', 'conf': '', 'pred': ''}, 'graph_rule': r['id'], 'covers_edges': len(cov)})
    return cards


def mark_rules_carded(bid: str, cards: list[dict], root: Path = ROOT) -> None:
    """出了卡的候選規則記下批次與卡號，別館再出卡時不重出；判完由 decide 寫 decided。"""
    by = {c['graph_rule']: c['id'] for c in cards if c.get('graph_rule')}
    if not by:
        return
    p = root / 'rules' / 'graph_rules.yaml'
    data = yamlio.read(p)
    for r in data['rules']:
        if r['id'] in by:
            r['carded'] = {'batch': bid, 'card': by[r['id']]}
    yamlio.write(p, data)


def write_batch(bid: str, title: str, expert_name: str, cards: list[dict], headline: str, root: Path = ROOT,
                intro: dict | None = None) -> Path:
    b = {'id': bid, 'kind': 'graph', 'title': title, 'expert': expert_name, 'asker': '何敬欽｜AI研發中心',
         'date': dt.date.today().isoformat(), 'storage_key': bid, 'label': title, 'call': '您', 'headline': headline,
         **({'intro': intro} if intro else {}), 'cards': cards}
    p = root / 'batches' / f'{bid}.yaml'
    yamlio.write(p, b)
    return p


# ---------- 判準回存 ----------
CONF_OF = {'sim': '暫定', 'internal': '暫定', 'expert': '高'}


def _set_edge(node: dict, kind: str, to: str, value: str, why: str, mark: dict) -> None:
    key = {'先備': 'prereqs', '工具': 'tools', '起點': 'starts'}[kind]
    lst = [e for e in node.get(key) or [] if e['to'] != to]
    rej = [e for e in node.get('rejected') or [] if not (e['to'] == to and e['kind'] == kind)]
    if value not in ('無', '沒有'):
        e = {'to': to, **({'strength': value} if kind != '起點' else {}), 'why': why, **mark}
        lst.append(e)
    elif mark.get('source'):
        rej.append({'to': to, 'kind': kind, 'why': why, **mark})      # 判定「沒有」的邊留紀錄，下次比對不再送審
    node[key] = lst
    if rej:
        node['rejected'] = rej
    else:
        node.pop('rejected', None)


def _save_node(hall: str, node: dict, root: Path) -> None:
    yamlio.write(root / 'halls' / hall / 'graph' / f'{node["id"]}.yaml', node)


def decide(hall: str, bid: str, card: dict, value: str, reason: str, by: str, tier: str, root: Path = ROOT,
           at: str = '') -> str:
    """一張卡的答案寫回：邊卡改節點的邊；規則卡改規則的狀態；其他（顆粒度、合併、地板）記進 halls/<館>/graph/decisions.yaml。"""
    at = at or dt.date.today().isoformat()
    mark = {'source': '判準', 'conf': CONF_OF.get(tier, '暫定'), 'judged': {'batch': bid, 'card': card['id'], 'by': by, 'tier': tier, 'at': at}}
    if card.get('graph'):
        g = card['graph']
        nodes = lps(hall, root)
        node = nodes[g['from']]
        _set_edge(node, g['kind'], g['to'], {'硬': '硬', '軟': '軟', '無': '無'}[value], reason, mark)
        _save_node(hall, node, root)
        if g.get('proposal'):
            pp = root / 'halls' / hall / 'graph' / 'proposals.yaml'
            data = yamlio.read(pp)
            for it in data['items']:
                if it['id'] == g['proposal']:
                    it['status'] = '已判'
                    it['decided'] = {'value': value, 'by': by, 'tier': tier, 'at': at}
            yamlio.write(pp, data)
        return f'{g["from"]} ← {g["to"]}：{value}'
    if card.get('graph_rule'):
        p = root / 'rules' / 'graph_rules.yaml'
        data = yamlio.read(p)
        for r in data['rules']:
            if r['id'] == card['graph_rule']:
                if r.get('decided') and r['decided'].get('by') != by:      # 換人裁決：前一次的結論留在 history
                    r.setdefault('history', []).append({k: r[k] for k in ('status', 'revise', 'decided') if r.get(k)})
                if value == '對':
                    r['status'] = '確認' if tier == 'expert' else '暫定'
                else:
                    r['status'] = '退回'
                    r['revise'] = reason
                    r.pop('revise_proposed', None) if reason else None
                r['decided'] = {'batch': bid, 'card': card['id'], 'by': by, 'tier': tier, 'at': at}
        yamlio.write(p, data)
        return f'{card["graph_rule"]}：{value}'
    p = root / 'halls' / hall / 'graph' / 'decisions.yaml'
    data = yamlio.read(p, {}) or {}
    rows = [d for d in data.get('decisions') or [] if not (d['batch'] == bid and d['card'] == card['id'])]
    label = next((o['label'] for o in card.get('options', []) if o['key'] == value), value)
    rows.append({'batch': bid, 'card': card['id'], 'title': card['title'], 'category': card.get('category', ''),
                 'nodes': card.get('graph_nodes', []), 'choice': value, 'label': label, 'why': reason,
                 'by': by, 'tier': tier, 'at': at, 'status': '待執行'})
    yamlio.write(p, {'hall': hall, 'note': '顆粒度、跨館合併、起點與地板的決定；「待執行」的要改節點或請 Fab 改頁面', 'decisions': rows})
    return f'{card["id"]}：{label}'


def rule_clash(card: dict, value: str, rules: dict, nodes: dict, U: dict, cfg: dict) -> str | None:
    """兩位模擬專家一致的邊卡，和暫定或確認的規則給的結果不同 → 回傳說明（交內部裁決）；沒有衝突回 None。
    規則照起點、強度兩種比：起點的「有」對上硬或軟都算一致。"""
    g = card.get('graph')
    if not g or value in ('?', '不確定'):
        return None
    row = {'from': g['from'], 'to': g['to'], 'kind': g['kind'], 'draft': g.get('draft', ''), 'rebuild': g.get('rebuild', '')}
    hit = apply_rules(row, rules, nodes, U, cfg)
    if not hit:
        return None
    r, ruled = hit
    norm = lambda v: {'有': '有', '沒有': '無', '無': '無', '硬': '硬', '軟': '軟'}.get(v, v)
    want, got = norm(ruled), norm(value)
    same = (want == got) or (want == '有' and got in ('硬', '軟'))
    return None if same else f'規則 {r["id"]}（{r["status"]}）給的「{ruled}」不同：{r["text"]}'


def panel(hall: str, bids: list[str], root: Path = ROOT, at: str = '') -> dict:
    """兩位模擬專家（sim/<批次>/claude.json、gemini.json）都答了、答案相同、又不是不確定的卡 → 暫定套用；其他交內部裁決。"""
    from . import expert, simulate
    out = {'applied': [], 'internal': {}, 'notes': {}, 'agree': 0, 'cards': 0, 'ruled': []}
    nodes, U, cfg = lps(hall, root), units(hall, root), spec(root)
    live = {'rules': [r for r in graph_rules(root).get('rules') or [] if r.get('kind') != '分流規則']}   # 分流規則只管沒判過的邊
    for bid in bids:
        b = expert.load_batch(bid, root)
        d = simulate.sim_dir(bid, root)
        A = json.loads((d / 'claude.json').read_text(encoding='utf-8'))
        B = simulate.load_b(d, b['cards'])         # Gemini 沒答到的用代答補
        for c in b['cards']:
            out['cards'] += 1
            a = simulate.to_page(c, (A.get('answers') or {}).get(c['id']))
            g = simulate.to_page(c, (B.get('answers') or {}).get(c['id']))
            va, vb = (a or {}).get('v'), (g or {}).get('v')
            clash = rule_clash(c, va, live, nodes, U, cfg) if va and va == vb else None
            if clash:
                out['ruled'].append((bid, c['id'], clash))
            if va and va == vb and va not in ('?', '不確定') and not clash:
                out['agree'] += 1
                why = f'A：{a.get("r", "")}｜B：{g.get("r", "")}'
                out['applied'].append(decide(hall, bid, c, va, why, 'sim:panel', 'sim', root, at))
            else:
                out['internal'].setdefault(bid, []).append(c['id'])
                lab = lambda v: next((o['label'] for o in c.get('options', []) if o['key'] == v), v or '沒答')
                out['notes'][(bid, c['id'])] = (
                    (f'・兩位一致，但和{clash}，不自動套用\n' if clash else '') +
                    f'・模擬專家 A（Claude）選「{lab(va)}」：{(a or {}).get("r", "")}\n'
                    f'・{simulate.b_label(B, c["id"])}選「{lab(vb)}」：{(g or {}).get("r", "") or ("沒答到" if not vb else "")}')
    out['notes'] = {expert.page_id(b, i, out['internal']): v for (b, i), v in out['notes'].items()}   # 和作答頁的卡代號一致
    return out


def settle(hall: str, cmp: dict, root: Path = ROOT, at: str = '') -> dict:
    """比對結果落到節點：兩家一致的邊標成可信度中；照規則（暫定或確認）的邊照規則寫入。判準卡已答的邊不動。"""
    at = at or dt.date.today().isoformat()
    nodes = lps(hall, root)
    B = rebuilt_nodes(root / cmp['rebuild']) if not Path(cmp['rebuild']).is_absolute() else rebuilt_nodes(Path(cmp['rebuild']))
    done = {'agree': 0, 'rule': 0}
    for r in cmp['rows']:
        node = nodes[r['from']]
        key = {'先備': 'prereqs', '工具': 'tools', '起點': 'starts'}[r['kind']]
        cur = next((e for e in node.get(key) or [] if e['to'] == r['to']), None)
        if cur and cur.get('source') == '判準':
            continue
        if r['route'] == '自動通過' and cur:
            cur.update(source='兩家一致', conf='中')
            cur.pop('returned', None), cur.pop('ruled_at', None)     # 原本照規則寫的邊，兩家各自畫得一樣了：不再掛在規則上
            done['agree'] += 1
        elif r['route'] == '照規則':
            why = r['draft_why'] or r['rebuild_why']
            if not cur and r['ruled'] not in ('沒有', '無'):
                why = r['rebuild_why'] or why
            _set_edge(node, r['kind'], r['to'], {'有': '硬', '沒有': '無'}.get(r['ruled'], r['ruled']), why,
                      {'source': f'規則 {r["rule"]}', 'conf': '暫定', 'ruled_at': at})
            done['rule'] += 1
    st = {r['id']: r for r in graph_rules(root).get('rules') or []}
    done['returned'] = 0
    for n in nodes.values():                       # 規則退回了：照它寫的邊留著，但標成不可信，等新規則或判準
        for key in ('prereqs', 'tools', 'starts', 'rejected'):
            for e in n.get(key) or []:
                rid = str(e.get('source', '')).replace('規則 ', '')
                if rid in st and st[rid].get('status') == '退回':
                    e['conf'] = '規則退回'
                    e['returned'] = {'rule': rid, **({'next': st[rid]['superseded_by']} if st[rid].get('superseded_by') else {})}
                    done['returned'] += 1
        n['status'] = '審核中'
        _save_node(hall, n, root)
    return done


# ---------- 試點報告 ----------
WANT_GAPS = ('TL-0007', 'TL-0005')      # sim100 找到的兩個缺口：dB、e 的次方


def _route_block(cmp: dict) -> dict:
    rules = defaultdict(int)
    for r in cmp['rows']:
        if r.get('rule'):
            rules[r['rule']] += 1
    by = cmp.get('by_route', {})
    return {'edges': cmp['edges'], 'agree': cmp['agree'], 'agree_rate': cmp['rate'], 'by_status': cmp['by_status'],
            'by_route': by, 'judge_edges': by.get('送判準', 0),
            'judge_ratio': round(by.get('送判準', 0) / cmp['edges'], 3) if cmp['edges'] else None, 'rule_edges': dict(rules)}


def metrics(hall: str, cmp: dict, root: Path = ROOT, batches: list[str] | None = None, draft_nodes: dict | None = None,
            first: dict | None = None) -> dict:
    """試點要看的指標：缺口重現、邊一致率、送判準比例、判準卡張數與秒數、規則套用數。
    first 是起草快照對重建的比對（判準前），cmp 是現在的節點對重建的比對（判準、規則落地後還剩什麼）。"""
    from . import expert
    nodes = lps(hall, root)
    B = rebuilt_nodes(root / cmp['rebuild'])
    gp = {}
    for k, ns in (('起草', draft_nodes), ('重建', B), ('現在', None)):
        if k == '起草' and ns is None:
            continue
        g = gaps(hall, root, nodes=ns)
        gp[k] = {'nodes': sorted({x['node'] for x in g}), 'lps': sorted({x['lp'] for x in g}),
                 'caught': all(w in {x['node'] for x in g} for w in WANT_GAPS)}
    cards = []
    for bid in batches or []:
        try:
            cards += expert.load_batch(bid, root)['cards']
        except FileNotFoundError:
            pass
    miss = (yamlio.read(root / 'halls' / hall / 'graph' / 'missing.yaml', {}) or {}).get('items', [])
    rl = graph_rules(root)
    return {'hall': hall, 'lps': len(nodes),
            'by_type': {t: sum(1 for n in nodes.values() if n.get('type') == t) for t in ('概念點', '能力指標')},
            'node_status': dict(Counter(n.get('status') for n in nodes.values())),
            'missing_proofs': sum(1 for x in miss if not x.get('covered_by')),
            'missing_covered': sum(1 for x in miss if x.get('covered_by')),
            'first': _route_block(first) if first else None, 'now': _route_block(cmp),
            'rules': {r['id']: r.get('status') for r in rl.get('rules') or []},
            'cards': len(cards), 'seconds': expert.estimate_seconds(cards, root) if cards else 0, 'gaps': gp,
            'want_gaps': list(WANT_GAPS)}
