"""學習模組：七型模組的形式規範檢查、隔天驗收版的檢查、盲解包與帳本。

規範在 rules/modules.yaml。模組和隔天驗收版放在同一個地方：halls/<館>/modules/
（模組 MOD-*.yaml；隔天驗收版 STD-<學習點>.yaml，檔頭 label 標明「計分題」）。
內部研發與測試階段先不分開存放；要給使用者用之前再把計分題分出去（見 README）。
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import re
from pathlib import Path

from . import yamlio
from .graph import ROOT, lps, similarity, unit_of

ID_RX = re.compile(r'^MOD-([A-Z]+)-(\d{4})-([A-Z]{2})$')
STD_RX = re.compile(r'^STD-([A-Z]+)-(\d{4})-(\d+)$')


def spec(root: Path = ROOT) -> dict:
    return yamlio.read(root / 'rules' / 'modules.yaml', {}) or {}


def load(hall: str, root: Path = ROOT) -> dict[str, dict]:
    d = root / 'halls' / hall / 'modules'
    out = {}
    for p in sorted(d.glob('MOD-*.yaml')) if d.exists() else []:
        m = yamlio.read(p, {}) or {}
        m['_file'] = p.name
        out[m.get('id') or p.stem] = m
    return out


STD_LABEL = '計分題（隔天驗收版）：內部研發與測試階段和學習模組放在一起；上線給使用者前要分開存放'


def std_dir(hall: str, root: Path = ROOT) -> Path:
    return root / 'halls' / hall / 'modules'


def std_path(hall: str, lid: str, root: Path = ROOT) -> Path:
    return std_dir(hall, root) / f'STD-{lid}.yaml'


def load_std(hall: str, root: Path = ROOT) -> dict[str, dict]:
    d = std_dir(hall, root)
    out = {}
    for p in sorted(d.glob('STD-LP-*.yaml')) if d.exists() else []:
        out[p.stem[len('STD-'):]] = yamlio.read(p, {}) or {}
    return out


def load_units(hall: str, root: Path = ROOT) -> dict[str, dict]:
    """單元題卡 UNIT-<單元>.yaml：原型單元題的用途標記＋起點題。"""
    d = std_dir(hall, root)
    return {p.stem[len('UNIT-'):]: yamlio.read(p, {}) or {} for p in sorted(d.glob('UNIT-*.yaml'))} if d.exists() else {}


def facts(hall: str, root: Path = ROOT) -> set[str]:
    d = root / 'halls' / hall / 'cards'
    return {p.stem for p in d.glob('F-*.yaml')} if d.exists() else set()


def _f(code: str, level: str, where: str, msg: str, **kw) -> dict:
    return {'code': code, 'level': level, 'where': where, 'msg': msg, **kw}


def _num(x) -> float | None:
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def value(vars_: dict, expr: str, unit: str | None = None) -> float:
    """照 vars（{名: {value, unit}} 或 {名: 數字}）與算式算出數值，換成 unit。"""
    from . import calc
    env = {}
    for k, v in (vars_ or {}).items():
        env[k] = calc.q(v['value'], unit_of(v.get('unit'))) if isinstance(v, dict) else calc.q(v, None)
    r = calc.evaluate(expr, env)
    q = r if hasattr(r, 'to') else calc.Q_(r, 'dimensionless')
    want = unit_of(unit) or 'dimensionless'
    return float(q.to(want).magnitude)


def _close(a: float, b: float, tol: float) -> bool:
    return abs(a - b) <= abs(b) * tol + 1e-12


def _numbers(text: str) -> set[str]:
    return set(re.findall(r'\d+(?:\.\d+)?', text or ''))


def _fmt(x: float) -> set[str]:
    """一個數值常見的寫法（給「提點不洩答」比對）。"""
    out = set()
    for nd in range(0, 4):
        s = f'{x:.{nd}f}'
        out.add(s.rstrip('0').rstrip('.') if '.' in s else s)
    return {s for s in out if s not in ('0', '')}


NUM_RX = re.compile(r'\d+(?:\.\d+)?\s*(?:%|％|倍|°C|mV|V|W|nm|μm|mm|個|顆|片|分鐘|Ω/□)')


def numbers_in(text: str) -> set[str]:
    """帶單位的數字（例：81%、0.67 W），比對「練習洩了計分題的答案數字」用。"""
    return {re.sub(r'\s+', '', x).replace('％', '%') for x in NUM_RX.findall(text or '')}


def std_answer_numbers(v: dict) -> set[str]:
    if v.get('format') == 'two_tier':
        opts, a = v.get('options') or [], v.get('answer')
        return numbers_in(opts[a]) if isinstance(a, int) and 0 <= a < len(opts) else set()
    return set()


def texts_of(m: dict) -> list[str]:
    """模組裡學生看得到的文字（相似度比對用）。"""
    out = []

    def walk(x):
        if isinstance(x, str):
            out.append(x)
        elif isinstance(x, dict):
            for k, v in x.items():
                if k in ('why', 'by', 'ref', 'mis', 'source', 'license', 'look_for', 'premise', 'calc'):
                    continue
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(m.get('body') or {})
    return [t for t in out if len(t) >= 12]


def _mc_ok(q: dict, where: str, code: str, mis: set, out: list, need_mis: bool = True) -> None:
    opts = q.get('options') or []
    a = q.get('answer')
    if len(opts) < 3 or not isinstance(a, int) or not 0 <= a < len(opts):
        out.append(_f(code, 'block', where, '選擇題要有 ≥ 3 個選項、answer 是選項序號'))
        return
    if need_mis:
        dis = {int(k): v for k, v in (q.get('distractors') or {}).items()}
        for i in range(len(opts)):
            if i == a:
                continue
            if i not in dis:
                out.append(_f(code, 'block', where, f'選項 {i} 沒有對到迷思（distractors）'))
            elif dis[i] not in mis and dis[i] not in ('算錯', '無關'):
                out.append(_f(code, 'block', where, f'選項 {i} 對到的 {dis[i]} 不在學習點的迷思裡'))


def check_module(m: dict, nodes: dict, fact_ids: set, cfg: dict) -> list[dict]:
    out = []
    mid = m.get('id') or m.get('_file', '?')
    lim = cfg.get('limits', {})
    types = cfg.get('types', {})
    # M1 欄位
    miss = [k for k in cfg['common']['required'] if m.get(k) in (None, '', [])]
    if miss:
        out.append(_f('M1', 'block', mid, '缺欄位：' + '、'.join(miss)))
    t = m.get('type')
    if t not in types:
        out.append(_f('M1', 'block', mid, f'型別「{t}」不在七型裡'))
        return out
    body = m.get('body') or {}
    bmiss = [k for k in cfg['body'][t]['required'] if body.get(k) in (None, '', [])]
    if bmiss:
        out.append(_f('M1', 'block', mid, f'{t}缺欄位：' + '、'.join(bmiss)))
    # M9 代號
    mm = ID_RX.match(str(mid))
    lp_list = m.get('lp') or []
    lp = lp_list[0] if lp_list else None
    if not mm:
        out.append(_f('M9', 'block', mid, '代號要是 MOD-<館>-<學習點四碼>-<型代號>'))
    else:
        if mm.group(3) != types[t]['code']:
            out.append(_f('M9', 'block', mid, f'型代號應為 {types[t]["code"]}'))
        if lp and not str(lp).endswith(mm.group(2)):
            out.append(_f('M9', 'block', mid, '代號裡的學習點和 lp 不一致'))
    if len(lp_list) != 1:
        out.append(_f('M2', 'block', mid, '主學習點只能一個（其他放 also）'))
    # M2
    node = nodes.get(lp)
    if not node:
        out.append(_f('M2', 'block', mid, f'學習點 {lp} 不存在'))
        return out
    mis = {x['id'] for x in node.get('misconceptions') or []}
    for x in m.get('misconceptions') or []:
        if x not in mis:
            out.append(_f('M2', 'block', mid, f'迷思 {x} 不在 {lp} 上'))
    for fid in m.get('facts') or []:
        if fid not in fact_ids:
            out.append(_f('M2', 'block', mid, f'事實卡 {fid} 不存在'))
    for x in m.get('also') or []:
        if x not in nodes:
            out.append(_f('M2', 'block', mid, f'also 的學習點 {x} 不存在'))
    # M3
    cap = lim.get('minutes_frontier', 20) if m.get('frontier') else lim.get('minutes', 10)
    if not isinstance(m.get('minutes'), (int, float)) or m['minutes'] > cap:
        out.append(_f('M3', 'block', mid, f'時間要寫數字且 ≤ {cap} 分鐘'))
    for fl in m.get('flows') or []:
        if fl not in cfg.get('flows', []):
            out.append(_f('M1', 'block', mid, f'任務流程「{fl}」不在清單裡'))
    # M5 證據
    ev = (m.get('evidence') or {}).get('measure')
    levels = {x.get('level'): x for x in node.get('measure') or []}
    if ev not in levels:
        out.append(_f('M5', 'block', mid, f'evidence.measure 要指到 {lp} 的量測題（易／中／難），現在是 {ev}'))
    # M6 事件
    allowed = set(cfg.get('events', []))
    for e in m.get('events') or []:
        if e not in allowed:
            out.append(_f('M6', 'block', mid, f'事件 {e} 不是模組能送的中性事件'))
    win = m.get('win')
    if win:
        for e in win.get('events') or []:
            if not str(e).startswith(cfg.get('play_prefix', 'play_')):
                out.append(_f('M6', 'block', mid, f'有勝負版只能送 play_ 開頭的事件（{e}）'))
    # M4 提點
    hints = m.get('hints') or []
    if len(hints) != lim.get('hint_layers', 2) or [h.get('layer') for h in hints] != [1, 2]:
        out.append(_f('M4', 'block', mid, '提點要剛好兩層（layer 1 反問、layer 2 方向）'))
    leaks = answer_strings(m)
    for h in hints:
        txt = h.get('text', '')
        for s in leaks:
            if s and s in txt:
                out.append(_f('M4', 'block', mid, f'第 {h.get("layer")} 層提點出現答案「{s}」'))
                break
    # M7 各型
    out += check_body(t, mid, body, mis, cfg, lp)
    # T1–T5 學習工具箱（只查有 steps 的模組）
    if m.get('steps'):
        out += check_steps(m, cfg, mis, lp)
    # M8 不和量測題太像
    thr = lim.get('similarity', 0.75)
    meas = [x for x in node.get('measure') or []]
    for txt in texts_of(m):
        for it in meas:
            s = similarity(txt, (it.get('scene', '') + it.get('ask', '')))
            if s >= thr:
                out.append(_f('M8', 'block', mid, f'和 {lp} 的{it.get("level")}量測題太像（{s}）：「{txt[:30]}…」'))
    return out


def answer_strings(m: dict) -> set[str]:
    """這個模組的最終答案寫法（提點不能出現）。"""
    b = m.get('body') or {}
    out = set()
    t = m.get('type')
    try:
        if t == '解題':
            p = b.get('problem') or {}
            out |= _fmt(value(p.get('vars'), p['calc'], p.get('unit')))
        elif t == '實驗操作':
            for k in b.get('tasks') or []:
                if _num(k.get('answer')) is not None:
                    out |= _fmt(float(k['answer']))
    except Exception:
        pass
    for key in ('predict', 'question', 'transfer'):
        q = b.get(key) or {}
        if isinstance(q.get('answer'), int) and q.get('options'):
            out.add(q['options'][q['answer']])
    for o in b.get('options') or []:
        if isinstance(o, dict) and o.get('best'):
            out.add(o.get('text', ''))
    return {s for s in out if s and len(s) >= 2}


def check_body(t: str, mid: str, b: dict, mis: set, cfg: dict, lp: str) -> list[dict]:
    out = []
    lim = cfg.get('limits', {})
    thr = lim.get('similarity', 0.75)
    if t == '講解':
        if b.get('predict'):
            _mc_ok(b['predict'], mid + ' predict', 'M7', mis, out)
        if b.get('transfer'):
            _mc_ok(b['transfer'], mid + ' transfer', 'M7', mis, out)
            if b.get('predict') and similarity(b['predict'].get('ask', ''), b['transfer'].get('ask', '')) >= thr:
                out.append(_f('M7', 'block', mid, '換例子的預測題和原本的太像'))
        for i, s in enumerate(b.get('script') or []):
            if not re.match(r'^(F-|LP-)', str(s.get('ref', ''))):
                out.append(_f('M7', 'block', mid, f'講稿第 {i + 1} 句追不到事實卡或學習點（ref）'))
        f = b.get('figure') or {}
        if not (f.get('what') and f.get('shows')):
            out.append(_f('M7', 'block', mid, '圖要寫 what 與 shows'))
    elif t == '閱讀標記':
        if not str(b.get('license', '')).strip() or not str(b.get('source', '')).strip():
            out.append(_f('M7', 'block', mid, '要寫出處與授權'))
        text = b.get('text', '')
        keys = b.get('keys') or []
        if len(keys) < 2:
            out.append(_f('M7', 'warn', mid, '標準標註少於 2 處'))
        for k in keys:
            if k.get('span') and k['span'] not in text:
                out.append(_f('M7', 'block', mid, f'標註「{k["span"][:20]}」不是原文'))
    elif t == '實驗操作':
        out += check_lab(mid, b, lim)
    elif t == '解題':
        p = b.get('problem') or {}
        ex = b.get('example') or {}
        try:
            got = value(p.get('vars'), p['calc'], p.get('unit'))
            if _num(p.get('answer')) is not None and not _close(got, float(p['answer']), p.get('tol', 0.02)):
                out.append(_f('M7', 'block', mid, f'題目寫的答案 {p["answer"]} 和程式算的 {got:.4g} 對不上'))
            for s in b.get('steps') or []:
                if _fmt(got) & _numbers(s):
                    out.append(_f('M7', 'block', mid, f'分步提點出現最終答案的數字：「{s[:30]}」'))
        except Exception as e:  # noqa: BLE001
            out.append(_f('M7', 'block', mid, f'題目算不出來：{e}'))
        if ex.get('calc') and ex.get('calc') != p.get('calc'):
            out.append(_f('M7', 'warn', mid, '示範的算式和題目不同'))
        pv, ev = p.get('vars') or {}, ex.get('vars') or {}
        for k, v in pv.items():
            if isinstance(v, dict) and v.get('const'):      # 物理常數（例：電子電量 q）不必換
                continue
            a = v.get('value') if isinstance(v, dict) else v
            e = ev.get(k, {}).get('value') if isinstance(ev.get(k), dict) else ev.get(k)
            if e is None:
                out.append(_f('M7', 'block', mid, f'示範缺變數 {k}'))
            elif _num(a) is not None and _num(e) is not None and float(a) == float(e):
                out.append(_f('M7', 'block', mid, f'示範的 {k} 和題目一樣（要換數字）'))
        for er in b.get('errors') or []:
            if er.get('mis') and er['mis'] not in mis and er['mis'] != '算錯':
                out.append(_f('M7', 'warn', mid, f'常見錯解對到的 {er["mis"]} 不在學習點的迷思裡'))
    elif t == '情境決策':
        for key in ('options',):
            out += _decide_opts(mid, b.get(key) or [], mis)
        tr = b.get('transfer') or {}
        out += _decide_opts(mid + ' transfer', tr.get('options') or [], mis)
        if similarity(b.get('scene', ''), tr.get('scene', '')) >= thr:
            out.append(_f('M7', 'block', mid, '換情境的情境和原本的太像'))
    elif t == '探索':
        places = b.get('places') or []
        names = {p.get('name') for p in places}
        if len(places) < 3:
            out.append(_f('M7', 'block', mid, '探索至少 3 個地點'))
        needs = b.get('needs') or []
        if len(needs) < 2 or any(n not in names for n in needs):
            out.append(_f('M7', 'block', mid, 'needs 至少 2 個、都要是地點名稱'))
        q = b.get('question') or {}
        _mc_ok(q, mid + ' question', 'M7', mis, out)
        if isinstance(q.get('answer'), int) and q.get('options'):
            ans = q['options'][q['answer']]
            for p in places:
                c = p.get('clue', '')
                if ans in c or similarity(ans, c) >= thr:
                    out.append(_f('M7', 'block', mid, f'線索「{p.get("name")}」單獨就洩了結論'))
    elif t == '製作／表達':
        cl = b.get('checklist') or []
        if not 3 <= len(cl) <= 6:
            out.append(_f('M7', 'block', mid, '檢核表要 3–6 條'))
        for c in cl:
            if not (c.get('item') and c.get('look_for')):
                out.append(_f('M7', 'block', mid, '檢核表每條要有 item 與 look_for（判得出有沒有）'))
        if b.get('signal') != 'practice_only':
            out.append(_f('M7', 'block', mid, '作品只當練習訊號：signal 要是 practice_only'))
        if similarity(b.get('prompt', ''), (b.get('example') or {}).get('case', '') if isinstance(b.get('example'), dict) else str(b.get('example', ''))) >= thr:
            out.append(_f('M7', 'warn', mid, '範例和要做的題目太像（照範例改字就過）'))
    return out


# ---------- 學習工具箱（四象限）：steps 四欄位與各型要補的段落（rules/modules.yaml 的 toolbox） ----------
def part_of(b: dict, part) -> object:
    """'segments.0.check' → body['segments'][0]['check']；指不到回 None。"""
    x = b
    for k in str(part or '').split('.'):
        if isinstance(x, dict) and k in x:
            x = x[k]
        elif isinstance(x, list) and k.isdigit() and int(k) < len(x):
            x = x[int(k)]
        else:
            return None
    return x


def _as(code: str, fs: list[dict]) -> list[dict]:
    return [dict(f, code=code) for f in fs]


def _hinted_mc(q: dict, where: str, out: list) -> None:
    """有提示的確認題（Q3）：選擇題格式對、有提示、提示不直接說出正解選項。"""
    _mc_ok(q, where, 'T2', set(), out, need_mis=False)
    h = str(q.get('hint') or '').strip()
    if not h:
        out.append(_f('T3', 'block', where, '確認題要有提示（hint）'))
    elif isinstance(q.get('answer'), int) and q.get('options') and str(q['options'][q['answer']]) in h:
        out.append(_f('T3', 'block', where, '提示直接說出了正解'))


def check_steps(m: dict, cfg: dict, mis: set, lp: str) -> list[dict]:
    tb = cfg.get('toolbox') or {}
    mid, t, b = m.get('id'), m.get('type'), m.get('body') or {}
    bands = tb.get('bands', [])
    out = []
    for i, s in enumerate(m.get('steps') or []):
        w = f'{mid} steps[{i}]'
        if part_of(b, s.get('part')) is None:
            out.append(_f('T1', 'block', w, f'part「{s.get("part")}」指不到 body 的段落'))
        if s.get('quad') not in (tb.get('quads') or {}):
            out.append(_f('T1', 'block', w, f'quad 要是 Q1–Q4（現在是 {s.get("quad")}）'))
        if s.get('use') != tb.get('module_use', '練習'):
            out.append(_f('T1', 'block', w, '模組裡的步驟只當練習（use: 練習），不更新 m'))
        if not isinstance(s.get('est_sec'), int) or s['est_sec'] <= 0:
            out.append(_f('T1', 'block', w, 'est_sec 要是正整數（秒）'))
        if 'm' in s and (not s['m'] or not set(s['m']) <= set(bands)):
            out.append(_f('T1', 'block', w, f'm 段只能是 {"、".join(bands)}'))
        if s.get('lp') and s['lp'] not in {lp, *(m.get('also') or [])}:
            out.append(_f('T1', 'block', w, f'lp {s["lp"]} 不是這個模組的學習點'))
    for k in (tb.get('parts') or {}).get(t, []):
        if b.get(k) in (None, '', [], {}):
            out.append(_f('T2', 'block', mid, f'{t}有 steps 時要補 {k}'))
    thr = cfg.get('limits', {}).get('similarity', 0.75)
    if t == '講解':
        n = len(b.get('script') or [])
        seen = [i for sg in b.get('segments') or [] for i in sg.get('lines') or []]
        if b.get('segments') and sorted(seen) != list(range(n)):
            out.append(_f('T2', 'block', mid, '每句講稿要剛好在一段裡（segments.lines）'))
        cap = tb.get('segment_sec', 120)
        for i, sg in enumerate(b.get('segments') or []):
            _hinted_mc(sg.get('check') or {}, f'{mid} segments.{i}.check', out)
            for s in m.get('steps') or []:
                if s.get('part') == f'segments.{i}' and isinstance(s.get('est_sec'), int) and s['est_sec'] > cap:
                    out.append(_f('T3', 'block', mid, f'講解第 {i + 1} 段 {s["est_sec"]} 秒，超過 {cap} 秒'))
        for k in ('transfer_easy', 'transfer_hard'):
            if b.get(k):
                _mc_ok(b[k], f'{mid} {k}', 'T2', mis, out)
                if similarity((b.get('predict') or {}).get('ask', ''), b[k].get('ask', '')) >= thr:
                    out.append(_f('T2', 'block', mid, f'{k} 和先猜題太像'))
    elif t == '情境決策':
        d = b.get('demo') or {}
        if d and not (d.get('scene') and len(d.get('criteria') or []) >= 2 and d.get('choice') and d.get('why')):
            out.append(_f('T2', 'block', mid, '示範決策要有 scene、至少 2 條 criteria、choice、why'))
        sc = b.get('scaffold') or {}
        if sc:
            if len(sc.get('criteria') or []) < 2:
                out.append(_f('T2', 'block', mid, '附判準步驟的決策至少 2 步'))
            for i, q in enumerate(sc.get('criteria') or []):
                _hinted_mc(q, f'{mid} scaffold.criteria.{i}', out)
            out += _as('T2', _decide_opts(mid + ' scaffold', sc.get('options') or [], mis))
        for k, x in (('demo', d), ('scaffold', sc)):
            for other in (b.get('scene', ''), (b.get('transfer') or {}).get('scene', '')):
                if x.get('scene') and similarity(x['scene'], other) >= thr:
                    out.append(_f('T2', 'block', mid, f'{k} 的情境和原題或換情境太像'))
    elif t == '閱讀標記':
        d = b.get('demo') or {}
        if d and not (d.get('span') and d['span'] in d.get('text', '') and d.get('why')):
            out.append(_f('T2', 'block', mid, '示範標記要有 text、why，span 要是 text 的原文'))
        keys, text = b.get('keys') or [], b.get('text', '')
        rh = b.get('range_hints') or []
        if rh and sorted(h.get('key') for h in rh) != list(range(len(keys))):
            out.append(_f('T2', 'block', mid, 'range_hints 要每處 keys 剛好一條'))
        for h in rh:
            k = h.get('key')
            span = keys[k].get('span', '') if isinstance(k, int) and 0 <= k < len(keys) else None
            if not (h.get('within') and h['within'] in text and span and span in h['within']):
                out.append(_f('T2', 'block', mid, f'range_hints 第 {k} 條的 within 要是原文、而且包住那處錯'))
        lk = b.get('long_keys') or []
        if b.get('long_text') and (len(lk) < 2 or any(k.get('span', '') not in b['long_text'] for k in lk)):
            out.append(_f('T2', 'block', mid, '加長報告至少 2 處錯，span 都要是 long_text 的原文'))
    elif t == '解題':
        p = b.get('problem') or {}
        for k in ('problem_easy', 'problem_hard'):
            q = b.get(k)
            if not q:
                continue
            try:
                got = value(q.get('vars'), q['calc'], q.get('unit'))
                if _num(q.get('answer')) is None or not _close(got, float(q['answer']), q.get('tol', 0.02)):
                    out.append(_f('T2', 'block', mid, f'{k} 寫的答案 {q.get("answer")} 和程式算的 {got:.4g} 對不上'))
                if k == 'problem_easy':
                    for s in b.get('steps') or []:
                        if _fmt(got) & _numbers(s):
                            out.append(_f('T2', 'block', mid, f'分步提點出現易版答案的數字：「{s[:30]}」'))
            except Exception as e:  # noqa: BLE001
                out.append(_f('T2', 'block', mid, f'{k} 算不出來：{e}'))
            pv, qv = p.get('vars') or {}, q.get('vars') or {}
            same = [v for v in pv if isinstance(pv[v], dict) and not pv[v].get('const')
                    and _num((qv.get(v) or {}).get('value')) == _num(pv[v].get('value'))]
            if same:
                out.append(_f('T2', 'block', mid, f'{k} 的 {"、".join(same)} 和原題一樣（要換數字）'))
    elif t == '實驗操作':
        out += check_goals(mid, b, cfg.get('limits', {}))
    elif t == '探索':
        g = b.get('guide') or {}
        if g and (not g.get('text') or not g.get('places') or not set(g['places']) <= set(b.get('needs') or [])):
            out.append(_f('T2', 'block', mid, 'guide 要有 text，places 要在 needs 裡'))
        q = b.get('question') or {}
        if g.get('text') and isinstance(q.get('answer'), int) and q.get('options') and str(q['options'][q['answer']]) in g['text']:
            out.append(_f('T2', 'block', mid, 'guide 直接說出了結論'))
    elif t == '製作／表達':
        if any(not (c.get('pass') and c.get('fail')) for c in b.get('checklist') or []):
            out.append(_f('T2', 'block', mid, '檢核表每條要有 pass、fail 例子（給 AI 逐項判對錯）'))
    return out


def check_goals(mid: str, b: dict, lim: dict) -> list[dict]:
    """T5：有目標的任務在掃描刻度裡調得到，而且預設值時還沒達標。"""
    out = []
    try:
        lab = lab_table(b, lim)
    except Exception as e:  # noqa: BLE001
        return [_f('T5', 'block', mid, f'讀數表算不出來：{e}')]
    stops, table = lab['stops'], lab['table']
    md = b.get('model') or {}
    vars_ = md.get('vars') or {}
    dflt = {k: stops[k].index(float(f'{float(v["default"]):.6g}')) for k, v in vars_.items()}
    for i, g in enumerate(b.get('goals') or []):
        w = f'{mid} goals.{i}'
        if g.get('read') not in (md.get('outputs') or {}) or not set(g.get('lock') or []) <= set(vars_) or not g.get('ask'):
            out.append(_f('T2', 'block', w, '目標任務要有 ask，read 是輸出名，lock 是變數名'))
            continue
        lo, hi = float(g.get('min', -math.inf)), float(g.get('max', math.inf))
        ok = lambda key: lo <= table[key][g['read']] <= hi
        if ok(','.join(str(dflt[k]) for k in stops)):
            out.append(_f('T5', 'block', w, '預設值時就已經達標'))
        free = [key for key in table if all(key.split(',')[list(stops).index(k)] == str(dflt[k]) for k in g.get('lock') or [])]
        if not any(ok(key) for key in free):
            out.append(_f('T5', 'block', w, '掃描的刻度裡調不到這個目標'))
    return out


def unit_ratio(mods: dict, cfg: dict) -> dict:
    """各單元、各 m 段的 passive 時間占比（%，只算有 steps 的模組）。"""
    tb = cfg.get('toolbox') or {}
    quads, bands = tb.get('quads') or {}, tb.get('bands') or []
    acc: dict = {}
    for m in mods.values():
        for s in m.get('steps') or []:
            for band in s.get('m') or bands:
                a = acc.setdefault(m.get('unit'), {}).setdefault(band, [0, 0])
                sec = s.get('est_sec') if isinstance(s.get('est_sec'), int) else 0
                a[1] += sec
                a[0] += sec if quads.get(s.get('quad')) == 'passive' else 0
    return {u: {band: round(100 * p / t) for band, (p, t) in d.items() if t} for u, d in acc.items()}


def check_units(hall: str, nodes: dict, cfg: dict, root: Path = ROOT) -> list[dict]:
    """U1 用途標記、U2 快照的單元題都標到、U3 每個學習點一題起點題。"""
    tb = cfg.get('toolbox') or {}
    roles, optional = tb.get('unit_roles') or {}, set(tb.get('unit_lp_optional') or [])
    thr = cfg.get('limits', {}).get('similarity', 0.75)
    proof_lp = {p: lid for lid, n in nodes.items() for p in n.get('proof') or []}
    std = load_std(hall, root)
    out = []
    for unit, u in load_units(hall, root).items():
        where = f'halls/{hall}/modules/UNIT-{unit}'
        if '計分題' not in str(u.get('label') or ''):
            out.append(_f('U1', 'block', where, '起點題是計分題：檔頭 label 要標明「計分題」'))
        snap = json.loads((root / 'halls' / hall / 'content' / f'{u.get("content")}.json').read_text(encoding='utf-8'))
        paths = {it['path'] for it in snap.get('items') or [] if it['path'].startswith(unit + '.') and '@' not in it['path']}
        tagged = []
        for it in u.get('items') or []:
            src, lp, r = it.get('from'), it.get('lp'), roles.get(it.get('role'))
            w, bad = f'{where} {src}', []
            if src not in paths:
                bad.append('快照裡沒有這一題')
            if not r:
                bad.append(f'role 要是 {"、".join(roles)}')
            elif (it.get('quad'), it.get('use')) != (r['quad'], r['use']):
                bad.append(f'{it.get("role")} 要標 {r["quad"]}、{r["use"]}')
            if not isinstance(it.get('est_sec'), int) or it['est_sec'] <= 0:
                bad.append('est_sec 要是正整數')
            if lp is None and it.get('role') not in optional:
                bad.append('要標學習點')
            elif lp is not None and (nodes.get(lp) or {}).get('unit') != unit:
                bad.append(f'{lp} 不是 {unit} 的學習點')
            elif src in proof_lp and lp != proof_lp[src]:
                bad.append(f'學習點卡的 proof 寫的是 {proof_lp[src]}')
            out += [_f('U1', 'block', w, x) for x in bad]
            tagged.append(src)
        for src in sorted(paths - set(tagged)):
            out.append(_f('U2', 'block', f'{where} {src}', '快照裡這一題沒有標用途'))
        for src in sorted({s for s in tagged if tagged.count(s) > 1}):
            out.append(_f('U2', 'block', f'{where} {src}', '同一題標了不只一次'))
        mine = [lid for lid, n in nodes.items() if n.get('unit') == unit]
        count = {lid: 0 for lid in mine}
        for q in u.get('start') or []:
            w, lp = f'{where} {q.get("id")}', q.get('lp')
            if lp not in count:
                out.append(_f('U3', 'block', w, f'{lp} 不是 {unit} 的學習點'))
                continue
            count[lp] += 1
            _mc_ok(q, w, 'U3', {x['id'] for x in nodes[lp].get('misconceptions') or []}, out)
            if not isinstance(q.get('est_sec'), int) or q['est_sec'] <= 0:
                out.append(_f('U3', 'block', w, 'est_sec 要是正整數'))
            txt = (q.get('scene') or '') + (q.get('ask') or '')
            others = [(x.get('scene') or '') + (x.get('ask') or '') for x in nodes[lp].get('measure') or []]
            others += [(v.get('scene') or '') + (v.get('ask') or '') for v in (std.get(lp) or {}).get('versions') or []]
            if any(similarity(txt, o) >= thr for o in others):
                out.append(_f('U3', 'block', w, '和量測題或驗收版太像（起點題會洩題）'))
        for lid, n in count.items():
            if n != 1:
                out.append(_f('U3', 'block', f'{where} {lid}', f'每個學習點要剛好一題起點題（現在 {n} 題）'))
    return out


def _decide_opts(mid: str, opts: list, mis: set) -> list[dict]:
    out = []
    if len(opts) < 3:
        out.append(_f('M7', 'block', mid, '情境決策至少 3 個選項'))
    best = [o for o in opts if o.get('best')]
    if len(best) != 1:
        out.append(_f('M7', 'block', mid, f'要剛好一個 best（現在 {len(best)} 個）'))
    for i, o in enumerate(opts):
        if o.get('best'):
            continue
        if not (o.get('mis') or o.get('consequence')):
            out.append(_f('M7', 'block', mid, f'選項 {i} 沒有對到迷思或後果'))
        elif o.get('mis') and o['mis'] not in mis:
            out.append(_f('M7', 'block', mid, f'選項 {i} 對到的 {o["mis"]} 不在學習點的迷思裡'))
    return out


def check_lab(mid: str, b: dict, lim: dict) -> list[dict]:
    out = []
    md = b.get('model') or {}
    vars_ = md.get('vars') or {}
    outs = md.get('outputs') or {}
    consts = md.get('consts') or {}      # 固定的量（帶單位），例：輸出電壓 {value: 3.3, unit: V}
    if not vars_ or not outs:
        return [_f('M7', 'block', mid, '實驗操作要有 model.vars 與 model.outputs')]
    n = lim.get('sweep_points', 5)
    grids = {}
    for k, v in vars_.items():
        lo, hi = _num(v.get('min')), _num(v.get('max'))
        if lo is None or hi is None or hi <= lo:
            out.append(_f('M7', 'block', mid, f'變數 {k} 的範圍要寫 min < max'))
            return out
        if v.get('log'):
            grids[k] = [lo * (hi / lo) ** (i / (n - 1)) for i in range(n)]
        else:
            grids[k] = [lo + (hi - lo) * i / (n - 1) for i in range(n)]
    combos = list(itertools.product(*grids.values()))[: lim.get('sweep_max', 400)]
    bad = 0
    for c in combos:
        env = {k: {'value': x, 'unit': vars_[k].get('unit')} for k, x in zip(grids, c)}
        env.update(consts)
        for name, o in outs.items():
            try:
                y = value(env, o['calc'], o.get('unit'))
            except Exception as e:  # noqa: BLE001
                out.append(_f('M7', 'block', mid, f'輸出 {name} 算不出來：{e}'))
                return out
            if not math.isfinite(y) or (o.get('positive') and y <= 0):
                bad += 1
    if bad:
        out.append(_f('M7', 'block', mid, f'全範圍掃描有 {bad} 個不合物理的讀數'))
    for i, tk in enumerate(b.get('tasks') or []):
        if tk.get('predict'):                    # 先預測是設計選項（core.md），有寫才檢查格式
            q = tk['predict']
            if not (q.get('options') and isinstance(q.get('answer'), int)):
                out.append(_f('M7', 'block', mid, f'第 {i + 1} 個操作的預測要是選擇題'))
        rd = tk.get('read')
        if rd not in outs:
            out.append(_f('M7', 'block', mid, f'第 {i + 1} 個操作讀的 {rd} 不是輸出'))
            continue
        env = {k: {'value': (tk.get('set') or {}).get(k, v.get('default')), 'unit': v.get('unit')} for k, v in vars_.items()}
        env.update(consts)
        for k, v in (tk.get('set') or {}).items():
            if k not in vars_:
                out.append(_f('M7', 'block', mid, f'第 {i + 1} 個操作設了不存在的變數 {k}'))
            elif not (float(vars_[k]['min']) <= float(v) <= float(vars_[k]['max'])):
                out.append(_f('M7', 'block', mid, f'第 {i + 1} 個操作的 {k}={v} 超出範圍'))
        try:
            y = value(env, outs[rd]['calc'], outs[rd].get('unit'))
        except Exception as e:  # noqa: BLE001
            out.append(_f('M7', 'block', mid, f'第 {i + 1} 個操作算不出來：{e}'))
            continue
        if _num(tk.get('answer')) is None or not _close(y, float(tk['answer']), tk.get('tol', 0.02)):
            out.append(_f('M7', 'block', mid, f'第 {i + 1} 個操作的讀數寫 {tk.get("answer")}，程式算 {y:.4g}'))
    return out


# ---------- 隔天驗收版（私下保存）----------
def check_std(hall: str, nodes: dict, mods: dict, cfg: dict, root: Path = ROOT) -> list[dict]:
    out = []
    sc = cfg.get('std', {})
    thr = cfg.get('limits', {}).get('similarity', 0.75)
    code = None
    practice = []
    for lid, n in nodes.items():
        for it in n.get('measure') or []:
            practice.append((lid, f'{lid} {it.get("level")}量測題', it.get('scene', '') + it.get('ask', '')))
    for mid, m in mods.items():
        for txt in texts_of(m):
            practice.append(((m.get('lp') or [None])[0], mid, txt))
    from . import fab_src
    game, near = fab_src.shown(hall, root), cfg.get('limits', {}).get('near', 0.6)
    for lid, d in load_std(hall, root).items():
        where = f'halls/{hall}/modules/STD-{lid}'
        node = nodes.get(lid)
        if not node:
            out.append(_f('S1', 'block', where, f'學習點 {lid} 不存在'))
            continue
        if d.get('lp') != lid:
            out.append(_f('S1', 'block', where, 'lp 和檔名不一致（一個檔只驗一個學習點）'))
        if '計分' not in str(d.get('label') or ''):
            out.append(_f('S7', 'block', where, '檔頭 label 要標明「計分題（隔天驗收版）」，和學習模組放一起時才分得出來'))
        mis = {x['id'] for x in node.get('misconceptions') or []}
        vs = d.get('versions') or []
        mine = ' '.join(t for m in mods.values() if lid in (m.get('lp') or []) for t in texts_of(m))
        for v in vs:
            hit = std_answer_numbers(v) & numbers_in(mine)
            if hit:
                out.append(_f('S8', 'warn', where, f'{v.get("id")} 的正解數字 {"、".join(sorted(hit))} 也出現在同一學習點的學習模組裡（可能洩題）'))
        if len(vs) < sc.get('min_versions', 3):
            out.append(_f('S1', 'block', where, f'至少 {sc.get("min_versions", 3)} 版（現在 {len(vs)}）'))
        ids = set()
        for v in vs:
            vid = v.get('id', '?')
            miss = [k for k in sc.get('version_required', []) if not v.get(k)]
            if miss:
                out.append(_f('S1', 'block', where, f'{vid} 缺欄位：' + '、'.join(miss)))
            mm = STD_RX.match(str(vid))
            if not mm or not lid.endswith(mm.group(2)):
                out.append(_f('S1', 'block', where, f'{vid}：代號要是 STD-<館>-<學習點四碼>-<序>'))
            if vid in ids:
                out.append(_f('S1', 'block', where, f'{vid} 重複'))
            ids.add(vid)
            fmt = v.get('format')
            if fmt not in (sc.get('formats') or {}):
                out.append(_f('S1', 'block', where, f'{vid} 的格式 {fmt} 不在清單裡'))
            # S4、S5
            if fmt == 'two_tier':
                _mc_ok(v, f'{where} {vid}', 'S5', mis, out)
                rs, ra = v.get('reasons') or [], v.get('reason_answer')
                if len(rs) < 3 or not isinstance(ra, int) or not 0 <= ra < len(rs):
                    out.append(_f('S4', 'block', where, f'{vid}：理由要 ≥ 3 個、reason_answer 是序號'))
            elif fmt == 'numeric':
                try:
                    got = value(v.get('vars'), v['calc'], v.get('unit'))
                    if _num(v.get('answer')) is not None and not _close(got, float(v['answer']), v.get('tol', 0.02)):
                        out.append(_f('S4', 'block', where, f'{vid}：寫的答案 {v["answer"]} 和程式算的 {got:.4g} 對不上'))
                except Exception as e:  # noqa: BLE001
                    out.append(_f('S4', 'block', where, f'{vid}：算不出來 {e}'))
            # S3 不和練習太像
            txt = v.get('scene', '') + v.get('ask', '')
            for _, src, ptxt in practice:
                s = similarity(txt, ptxt)
                if s >= thr:
                    out.append(_f('S3', 'block', where, f'{vid} 和 {src} 太像（{s}）'))
            # S3 也不和遊戲裡看得到的題太像；同一個學習點、情境相近（多半只換了數字）的提醒
            s, glp, src = max(((similarity(txt, t), g, w) for g, w, t in game), default=(0, '', ''))
            if s >= thr:
                out.append(_f('S3', 'block', where, f'{vid} 和 {src} 太像（{s}）：遊戲裡考過，不能當沒看過的題'))
            elif s >= near and glp == lid:
                out.append(_f('S3', 'warn', where, f'{vid} 和 {src} 情境相近（{s}）：隔天驗收要換情境，不只換數字'))
        # S2 各版換情境
        for a, b in itertools.combinations(vs, 2):
            s = similarity(a.get('scene', ''), b.get('scene', ''))
            if s >= thr:
                out.append(_f('S2', 'block', where, f'{a.get("id")} 和 {b.get("id")} 情境太像（{s}）'))
        # S6 亂猜
        g = guess_rate(vs)
        if g is not None and g > sc.get('guess_max', 0.05):
            out.append(_f('S6', 'block', where, f'亂猜兩版都對的機率 {g:.3f} > {sc.get("guess_max", 0.05)}'))
    return out


def guess_rate(vs: list[dict]) -> float | None:
    """亂猜一版答對的機率，取最容易猜的兩版相乘（學會＝兩個不同情境都答對）。數字題當 0。"""
    ps = []
    for v in vs:
        if v.get('format') == 'two_tier':
            ps.append(1 / max(1, len(v.get('options') or [])) / max(1, len(v.get('reasons') or [])))
        elif v.get('format') in ('numeric', 'find_fix'):
            ps.append(0.0)
    if len(ps) < 2:
        return None
    ps.sort(reverse=True)
    return ps[0] * ps[1]


def check(hall: str, root: Path = ROOT) -> list[dict]:
    cfg = spec(root)
    nodes = lps(hall, root)
    mods = load(hall, root)
    fids = facts(hall, root)
    out = []
    for mid, m in mods.items():
        out += check_module(m, nodes, fids, cfg)
    out += check_std(hall, nodes, mods, cfg, root)
    out += check_units(hall, nodes, cfg, root)
    # T4：整個單元的 passive 占比（各模組按時間合計）落在 m 曲線附近
    tb = cfg.get('toolbox') or {}
    for unit, by_band in unit_ratio(mods, cfg).items():
        for band, target in (tb.get('unit_passive_pct') or {}).items():
            got = by_band.get(band)
            if got is not None and abs(got - target) > tb.get('ratio_tol', 15):
                out.append(_f('T4', 'warn', f'halls/{hall} {unit}', f'{band} m 的 passive 占比 {got}%，曲線要 {target}%'))
    # M10：正解位置不能擠在同一個（沒打散選項的畫面上，「一律選某一個」就猜得中）
    share = cfg.get('limits', {}).get('position_share', 0.5)
    for k, dist in positions(hall, root).items():
        n = sum(dist.values())
        if n >= 10 and max(dist.values()) / n > share:
            i = max(dist, key=dist.get)
            out.append(_f('M10', 'warn', f'halls/{hall}/modules', f'{k} 的正解有 {dist[i]}/{n} 在第 {i} 個選項；執行 foundry module balance {hall}'))
    return out


def coverage(hall: str, root: Path = ROOT) -> dict:
    """每一型用在幾個學習點、每個學習點有哪幾型、哪些學習點有隔天驗收版。"""
    cfg = spec(root)
    mods = load(hall, root)
    by_type = {t: sorted({(m.get('lp') or [None])[0] for m in mods.values() if m.get('type') == t}) for t in cfg.get('types', {})}
    by_lp: dict[str, list[str]] = {}
    for m in mods.values():
        by_lp.setdefault((m.get('lp') or [None])[0], []).append(m.get('type'))
    return {'types': by_type, 'lps': by_lp, 'std': sorted(load_std(hall, root))}


# ---------- 匯出給原型（Fab）：學習模組＋實驗操作的讀數表 ----------
def lab_table(b: dict, lim: dict, cap: int = 2000) -> dict:
    """實驗操作的每個變數給幾個刻度（掃描點＋預設值＋操作要設的值），把所有組合的讀數先算好，前端不用換單位。"""
    md = b.get('model') or {}
    vars_, outs, consts = md.get('vars') or {}, md.get('outputs') or {}, md.get('consts') or {}
    n = lim.get('sweep_points', 5)
    stops = {}
    for k, v in vars_.items():
        lo, hi = float(v['min']), float(v['max'])
        g = [lo * (hi / lo) ** (i / (n - 1)) for i in range(n)] if v.get('log') else [lo + (hi - lo) * i / (n - 1) for i in range(n)]
        extra = [v.get('default')] + [(t.get('set') or {}).get(k) for t in b.get('tasks') or []]
        g += [float(x) for x in extra if _num(x) is not None]
        stops[k] = sorted({float(f'{x:.6g}') for x in g})
    combos = list(itertools.product(*stops.values()))
    if len(combos) > cap:
        raise ValueError(f'實驗操作刻度組合太多（{len(combos)} > {cap}）')
    table = {}
    for c in combos:
        env = {k: {'value': x, 'unit': vars_[k].get('unit')} for k, x in zip(stops, c)}
        env.update(consts)
        key = ','.join(str(stops[k].index(x)) for k, x in zip(stops, c))
        table[key] = {o: float(f'{value(env, d["calc"], d.get("unit")):.6g}') for o, d in outs.items()}
    return {'stops': stops, 'table': table}


def export(hall: str, root: Path = ROOT, commit: str = '') -> dict:
    cfg = spec(root)
    lim = cfg.get('limits', {})
    nodes = lps(hall, root)
    mods, by_lp = {}, {}
    for mid, m in load(hall, root).items():
        m = {k: v for k, v in m.items() if not k.startswith('_')}
        for s in m.get('steps') or []:             # 工具箱：每一步都帶 lp（沒寫就是主學習點）
            s.setdefault('lp', m['lp'][0])
        b = m.get('body') or {}
        if m.get('type') == '實驗操作':
            b['_lab'] = lab_table(b, lim)
        if m.get('type') == '解題':
            for k in ('problem', 'example'):
                q = b.get(k) or {}
                if q.get('calc'):
                    q['_answer'] = float(f'{value(q.get("vars"), q["calc"], q.get("unit") or (b.get("problem") or {}).get("unit")):.6g}')
        mods[mid] = m
        by_lp.setdefault(m['lp'][0], []).append(mid)
    mis = {lid: {x['id']: x.get('text', '') for x in n.get('misconceptions') or []} for lid, n in nodes.items()}
    return {'hall': hall, 'commit': commit, 'types': {t: v.get('code') for t, v in (cfg.get('types') or {}).items()},
            'modules': mods, 'by_lp': by_lp, 'misconceptions': mis}


def export_js(hall: str, root: Path = ROOT, commit: str = '') -> str:
    d = export(hall, root, commit)
    return ('/* 學習模組（練習，不計分）。由 Foundry `foundry module export` 產生，不要手改；正本在 Foundry repo 的 halls/'
            + hall + '/modules/。 */\nwindow.NOUS_MODS = ' + json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ';\n')


# ---------- 正解位置：打散，免得「一律選第一個」就猜得中 ----------
def _target(key: str, n: int) -> int:
    return int(hashlib.sha1(key.encode('utf-8')).hexdigest(), 16) % n


def _rot(seq: list, k: int) -> list:
    n = len(seq)
    out = [None] * n
    for i, x in enumerate(seq):
        out[(i + k) % n] = x
    return out


def _balance_mc(d: dict, key: str) -> bool:
    """選擇題：options（字串）＋ answer（序號），連 distractors、reasons 一起轉；情境決策：options 裡標 best。"""
    changed = False
    opts = d.get('options')
    if isinstance(opts, list) and opts and all(isinstance(o, str) for o in opts) and isinstance(d.get('answer'), int) \
            and not isinstance(d.get('answer'), bool):
        n, a = len(opts), d['answer']
        k = (_target(key, n) - a) % n
        if k:
            d['options'] = _rot(opts, k)
            d['answer'] = (a + k) % n
            if isinstance(d.get('distractors'), dict):
                d['distractors'] = {(int(i) + k) % n: v for i, v in d['distractors'].items()}
            changed = True
        rs = d.get('reasons')
        if isinstance(rs, list) and rs and isinstance(d.get('reason_answer'), int):
            n, a = len(rs), d['reason_answer']
            k = (_target(key + '#reason', n) - a) % n
            if k:
                d['reasons'] = _rot(rs, k)
                d['reason_answer'] = (a + k) % n
                if isinstance(d.get('reason_distractors'), dict):
                    d['reason_distractors'] = {(int(i) + k) % n: v for i, v in d['reason_distractors'].items()}
                changed = True
    elif isinstance(opts, list) and opts and all(isinstance(o, dict) for o in opts):
        best = [i for i, o in enumerate(opts) if o.get('best')]
        if len(best) == 1:
            k = (_target(key, len(opts)) - best[0]) % len(opts)
            if k:
                d['options'] = _rot(opts, k)
                changed = True
    return changed


def _walk_balance(x, key: str) -> int:
    n = 0
    if isinstance(x, dict):
        n += _balance_mc(x, key)
        for k, v in x.items():
            n += _walk_balance(v, f'{key}.{k}')
    elif isinstance(x, list):
        for i, v in enumerate(x):
            n += _walk_balance(v, f'{key}[{i}]')
    return n


def balance(hall: str, root: Path = ROOT) -> dict:
    """把每題的正解放到由代號決定的位置（重跑不會再動）。回傳改了幾題。"""
    res = {'modules': 0, 'std': 0}
    d = root / 'halls' / hall / 'modules'
    for p in sorted(d.glob('MOD-*.yaml')) if d.exists() else []:
        m = yamlio.read(p, {}) or {}
        c = _walk_balance(m.get('body') or {}, m.get('id') or p.stem)
        if c:
            yamlio.write(p, m)
            res['modules'] += c
    for p in sorted(d.glob('STD-LP-*.yaml')) if d.exists() else []:
        s = yamlio.read(p, {}) or {}
        c = sum(_balance_mc(v, v.get('id', '')) for v in s.get('versions') or [])
        if c:
            yamlio.write(p, s)
            res['std'] += c
    return res


def positions(hall: str, root: Path = ROOT) -> dict:
    """正解在第幾個選項的分布：模組選擇題、隔天驗收版的答案與理由。"""
    out = {'modules': {}, 'std_answer': {}, 'std_reason': {}}

    def add(k, i):
        out[k][i] = out[k].get(i, 0) + 1

    def walk(x):
        if isinstance(x, dict):
            o = x.get('options')
            if isinstance(o, list) and o and all(isinstance(v, str) for v in o) and isinstance(x.get('answer'), int):
                add('modules', x['answer'])
            elif isinstance(o, list) and o and all(isinstance(v, dict) for v in o):
                for i, v in enumerate(o):
                    if v.get('best'):
                        add('modules', i)
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    for m in load(hall, root).values():
        walk(m.get('body') or {})
    for s in load_std(hall, root).values():
        for v in s.get('versions') or []:
            if isinstance(v.get('answer'), int):
                add('std_answer', v['answer'])
            if isinstance(v.get('reason_answer'), int):
                add('std_reason', v['reason_answer'])
    return out


# ---------- 盲解包：拿掉正解，給另一個模型解一次 ----------
def solve_items(hall: str, root: Path = ROOT, only: list[str] | None = None) -> list[dict]:
    """only：只取這些學習點四碼（例 ['0101', '0102']）的題，給分批盲解用。"""
    items = []
    for mid, m in load(hall, root).items():
        b = m.get('body') or {}
        t = m.get('type')
        if t == '情境決策':
            for key, q in (('main', b), ('transfer', b.get('transfer') or {})):
                items.append({'id': f'{mid}#{key}', 'scene': q.get('scene'), 'ask': '哪一個做法最好？',
                              'options': [o.get('text') for o in q.get('options') or []],
                              '_answer': next((i for i, o in enumerate(q.get('options') or []) if o.get('best')), None)})
        elif t == '探索':
            q = b.get('question') or {}
            items.append({'id': f'{mid}#question', 'scene': '；'.join(f'{p["name"]}：{p["clue"]}' for p in b.get('places') or []),
                          'ask': q.get('ask'), 'options': q.get('options'), '_answer': q.get('answer')})
        elif t == '解題':
            for key in ('problem', 'problem_easy', 'problem_hard'):
                p = b.get(key)
                if p:
                    items.append({'id': f'{mid}#{key}', 'scene': p.get('scene'), 'ask': p.get('ask'), 'unit': p.get('unit'),
                                  '_answer': value(p.get('vars'), p['calc'], p.get('unit')), '_tol': p.get('tol', 0.02)})
        elif t == '閱讀標記':
            items.append({'id': f'{mid}#keys', 'scene': b.get('text'), 'ask': '照抄原文，列出站不住腳的句子或片段（answer 寫成字串清單）',
                          '_answer': [k['span'] for k in b.get('keys') or []], '_kind': 'spans'})
        elif t == '實驗操作':
            md = b.get('model') or {}
            for i, tk in enumerate(b.get('tasks') or [], 1):
                q = tk.get('predict') or {}
                items.append({'id': f'{mid}#task{i}', 'scene': md.get('premise'), 'ask': q.get('ask'), 'options': q.get('options'),
                              '_answer': q.get('answer')})
        for key in ('predict', 'transfer', 'transfer_easy', 'transfer_hard') if t == '講解' else ():
            q = b.get(key)
            if q:
                items.append({'id': f'{mid}#{key}', 'ask': q.get('ask'), 'options': q.get('options'), '_answer': q.get('answer')})
        # 工具箱補的段落也要盲解：確認題、判準步驟、附判準步驟的決策、加長報告
        qs = [(f'segments.{i}.check', sg.get('check') or {}) for i, sg in enumerate(b.get('segments') or [])]
        sc = b.get('scaffold') if isinstance(b.get('scaffold'), dict) else {}
        qs += [(f'scaffold.criteria.{i}', q) for i, q in enumerate(sc.get('criteria') or [])]
        for key, q in qs:
            items.append({'id': f'{mid}#{key}', 'scene': sc.get('scene') if key.startswith('scaffold') else None,
                          'ask': q.get('ask'), 'options': q.get('options'), '_answer': q.get('answer')})
        if t == '情境決策' and sc.get('options'):
            items.append({'id': f'{mid}#scaffold', 'scene': sc.get('scene'), 'ask': '哪一個做法最好？',
                          'options': [o.get('text') for o in sc['options']],
                          '_answer': next((i for i, o in enumerate(sc['options']) if o.get('best')), None)})
        if t == '閱讀標記' and b.get('long_text'):
            items.append({'id': f'{mid}#long_keys', 'scene': b['long_text'], 'ask': '照抄原文，列出站不住腳的句子或片段（answer 寫成字串清單）',
                          '_answer': [k['span'] for k in b.get('long_keys') or []], '_kind': 'spans'})
    for lid, d in load_std(hall, root).items():
        for v in d.get('versions') or []:
            it = {'id': v['id'], 'scene': v.get('scene'), 'ask': v.get('ask')}
            if v.get('format') == 'two_tier':
                it.update(options=v.get('options'), reasons=v.get('reasons'), _answer=[v.get('answer'), v.get('reason_answer')])
            elif v.get('format') == 'numeric':
                it.update(unit=v.get('unit'), _answer=value(v.get('vars'), v['calc'], v.get('unit')), _tol=v.get('tol', 0.02))
            items.append(it)
    for u in load_units(hall, root).values():
        for q in u.get('start') or []:
            items.append({'id': q.get('id'), 'scene': q.get('scene'), 'ask': q.get('ask'), 'options': q.get('options'),
                          '_answer': q.get('answer')})
    if only:
        items = [it for it in items if any(f'-{c}-' in it['id'] for c in only)]
    return items


def solve_packet(hall: str, root: Path = ROOT, only: list[str] | None = None) -> str:
    items = solve_items(hall, root, only)
    lines = [f'# 盲解包：{hall}（{len(items)} 題）', '',
             '你沒看過這些題目的正解。每題自己解一次，選最好的選項（序號從 0 起算）；兩段式的題要同時選答案和理由；數字題寫數字。',
             '題目本身有問題（沒有唯一正解、題幹不夠、選項兩個都對）就在 issue 寫出來。',
             '全部存成 JSON：{"by": "…", "answers": {"<題號>": {"answer": 序號或數字或[答案序號, 理由序號], "issue": "…"}}}', '']
    for it in items:
        lines.append(f'## {it["id"]}')
        if it.get('scene'):
            lines.append(it['scene'])
        lines.append(f'問：{it.get("ask")}')
        for i, o in enumerate(it.get('options') or []):
            lines.append(f'- ({i}) {o}')
        for i, o in enumerate(it.get('reasons') or []):
            lines.append(f'- 理由 ({i}) {o}')
        if it.get('unit'):
            lines.append(f'（填數字，單位 {it["unit"]}）')
        lines.append('')
    return '\n'.join(lines)


def solve_compare(hall: str, answers: dict, root: Path = ROOT, only: list[str] | None = None) -> dict:
    items = {it['id']: it for it in solve_items(hall, root, only)}
    res = {'match': [], 'mismatch': [], 'issue': [], 'missing': []}
    for iid, it in items.items():
        a = (answers.get('answers') or {}).get(iid)
        if a is None:
            res['missing'].append(iid)
            continue
        want, got = it.get('_answer'), a.get('answer')
        if it.get('_kind') == 'spans':
            got = [str(x) for x in got or []]
            hit = lambda w: any(w in g or g in w or similarity(w, g) >= 0.6 for g in got)
            extra = [g for g in got if not any(w in g or g in w or similarity(w, g) >= 0.6 for w in want)]
            ok = all(hit(w) for w in want) and not extra
        elif isinstance(want, float):
            ok = _num(got) is not None and _close(float(got), want, it.get('_tol', 0.02))
        else:
            ok = got == want
        (res['match'] if ok else res['mismatch']).append(iid)
        if a.get('issue'):
            res['issue'].append({'id': iid, 'issue': a['issue']})
    return res


# ---------- 帳本：每個階段的模型字數與時間 ----------
def ledger_add(hall: str, row: dict, root: Path = ROOT) -> None:
    p = root / 'data' / 'ledger' / f'{hall}.yaml'
    d = yamlio.read(p, {}) or {}
    d.setdefault('rows', []).append(row)
    yamlio.write(p, d)


def ledger(hall: str, root: Path = ROOT) -> dict:
    p = root / 'data' / 'ledger' / f'{hall}.yaml'
    return yamlio.read(p, {}) or {}


def summary(findings: list[dict]) -> dict:
    s = {'block': 0, 'warn': 0, 'by_code': {}}
    for f in findings:
        s[f['level']] = s.get(f['level'], 0) + 1
        s['by_code'][f['code']] = s['by_code'].get(f['code'], 0) + 1
    return s


def dumps(x) -> str:
    return json.dumps(x, ensure_ascii=False, indent=2)
