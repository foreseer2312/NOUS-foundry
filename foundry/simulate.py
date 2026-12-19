"""內測期的模擬專家：外部專家還沒參與時，由兩個不同家的模型盲答判準卡與決策卡，先把整條流程跑通。

為什麼要兩家：決策卡多半是「Claude 起草、Gemini 重查挑錯」的爭點，只讓其中一家判都會偏向自己。
兩家各自作答、再和產線的建議比，三方一致才算數；其他的交內部裁決，裁決不了的等 MVP 的外部專家。

流程（foundry expert sim）：
  export  批次 → sim/<批次>/packet.json＋packet.md：盲答包。拿掉頁面上的建議、Agent 的判斷與把握、預測答案、
          看變動卡每句底下 Agent 的意見；保留卡上的證據、重查的意見與建議改寫（那是要裁決的內容）、相關事實卡的原句。
  gemini  每張卡送 Gemini（上網查證）→ sim/<批次>/gemini.json
          Claude（科學領域專家）由另一個工作階段只讀 packet.md 作答 → sim/<批次>/claude.json（同一個格式）
  panel   A、B 的答案各記一次一致率（不套用）；A、B 和產線建議三方一致的卡，以 sim:panel 套用（暫定）；
          其他卡寫成 batches/internal-<編號>.yaml，給內部裁決，頁面上看得到兩位模擬專家各自的答案與理由。

模擬專家的回答一律是暫定：不算進放權，不記真人時間，判例、規則、決定、變更單都標層級（見 expert.py）。
"""
from __future__ import annotations

import datetime as dt
import html as htmllib
import json
import re
import time
from pathlib import Path

from . import expert, recheck, yamlio
from .model import ROOT, load_hall, load_rules

UNSURE = expert.UNSURE
CHOICES = {
    'tri': ['可以', '要改', UNSURE],
    'pair': ['A', 'B', '兩個都可以', '兩個都不行'],
    'rule': ['對', '要改'],
    'diff': ['不用改', '要改'],
    'follow': ['可以', '要改', UNSURE],
}
FORMAT = {
    'tri': '"可以" 或 "要改" 或 "不確定"',
    'pair': '"A" 或 "B" 或 "兩個都可以" 或 "兩個都不行"',
    'rule': '"對" 或 "要改"（要改時，reason 寫你會怎麼說這條規則）',
    'thr': '{"max": 階梯上你能接受的最大值（一個都不能接受填 0）, "follow": "可以" 或 "要改" 或 "不確定"}',
    'diff': '{"0": "不用改" 或 "要改", "1": …}（每一句都要答）',
    'choose': '選項的 key（例如 "1"），拿不準就答 "?"',
    'sample': '{"0": 選項的 key, "1": …}（每一段都要答）',
}

PROMPT = """你是 NOUS 的模擬專家（科學領域專家）。內測期外部專家還沒加入，你代替領域專家回答一張{kind}。
你看不到產線的建議，也看不到起草者的推理；請獨立判斷。

規則：
1. 只依證據判斷。卡上附了原句的，先讀原句；需要時上網查第一手來源（論文、官方規格、公司公告、標準文件）。
2. 每個判斷都要引一句支持它的原句（保留原文語言），附來源網址。引不出原句、或證據互相矛盾，就答「不確定」（決策卡答 "?"），不要用印象補。
3. 分清楚三件事：物理上對不對、教學上這樣寫可不可以、只是寫法偏好。偏好不構成「要改」的理由。
4. 現況數字要帶年份；公司宣稱要寫出是誰說的；前沿只能寫「研究者還在問」，不下結論。

只回一個 JSON 物件，不要其他文字：
{{"answer": {fmt}, "reason": "一句理由（繁體中文，台灣用語）", "quote": "支持判斷的原句", "url": "來源網址", "confidence": "高" 或 "中" 或 "低"}}

卡片：
{card}
"""


# ---------- 盲答包 ----------

def html_text(s: str) -> str:
    """作答頁的 HTML → 純文字：保留區塊標題、清單、題目的正解標記；刪改標記只留文字（原文與改寫兩段都完整列出）。"""
    s = str(s or '')
    s = re.sub(r'<div class="lbl">(.*?)</div>', r'\n【\1】\n', s)
    s = re.sub(r'<summary>(.*?)</summary>', r'\n【\1】\n', s)
    s = re.sub(r'<li class=["\']?ok["\']?>', '\n・（頁面標的正解）', s)
    s = re.sub(r'<li[^>]*>', '\n・', s)
    s = re.sub(r'<br\s*/?>|</p>|</div>|</ul>|</ol>|</details>', '\n', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = htmllib.unescape(s)
    return re.sub(r'\n\s*\n+', '\n', s).strip()


def _evidence(c: dict, root: Path) -> list[dict]:
    """決策卡相關事實卡的原句與網址：模擬專家要拿它對照，或從網址讀原始頁面。"""
    if not c.get('ref'):
        return []
    hk, did = c['ref'].split('/')
    h = load_hall(hk, root)
    d = next((x for x in h.decisions if x['id'] == did), {})
    out = []
    for cid in d.get('cards') or []:
        k = h.cards.get(cid)
        if k:
            out.append({'card': cid, 'claim': k.title, 'quote': k.quote, 'quote_ref': k.quote_ref, 'url': k.url,
                        'checked': k.snapshot_date})
    return out


def card_packet(c: dict, root: Path = ROOT) -> dict:
    t = c['type']
    p = {'id': c['id'], 'type': t, 'kind': '決策卡' if t in expert.DECIDE_TYPES else '判準卡',
         'where': html_text(c.get('where', '')), 'title': html_text(c.get('title', '')),
         'context': html_text(c.get('ctx', '')), 'ask': html_text(c.get('ask', '')), 'format': FORMAT[t]}
    if t in CHOICES:
        p['choices'] = CHOICES[t]
    if t == 'pair':
        p['A'] = f'{c.get("Alab", "寫法 A")}：{c.get("A", "")}'
        p['B'] = f'{c.get("Blab", "寫法 B")}：{c.get("B", "")}'
    if t == 'rule':
        p['rule'] = re.sub(r'\{thr:(\w+)\}', r'〔門檻：用你在 \1 卡答的結果〕', c.get('rule', ''))
    if t == 'thr':
        p.update(ladder=c['ladder'], unit=c.get('unit', ''), step=html_text(c.get('step', '')),
                 follow=html_text(c.get('follow', '')), follow_choices=CHOICES['follow'])
    if t == 'diff':                     # 不給每句底下 Agent 的意見（sg）與預測
        p['items'] = [{'k': str(k), 's': it['s']} for k, it in enumerate(c['items'])]
    if t == 'choose':
        p['options'] = [{'key': o['key'], 'label': o['label'], **({'hint': o['hint']} if o.get('hint') else {})}
                        for o in c.get('options', [])] + [{'key': '?', 'label': '不確定，請找別人看'}]
    if t == 'sample':
        p['options'] = [{'key': o['key'], 'label': o['label']} for o in c.get('opts', [])]
        p['items'] = [{'k': str(k), 'where': it.get('lab', ''), 's': it['s']} for k, it in enumerate(c['items'])]
    ev = _evidence(c, root)
    if ev:
        p['evidence'] = ev
    return p


def packet(b: dict, root: Path = ROOT) -> list[dict]:
    return [card_packet(c, root) for c in b['cards']]


def card_text(p: dict, own: dict | None = None) -> str:
    """一張卡給模擬專家看的文字。own：這位模擬專家前面答過的卡（確認規則卡要代入他自己答的門檻）。"""
    L = [f'編號：{p["id"]}（{p["kind"]}）', f'位置：{p["where"]}', f'標題：{p["title"]}']
    if p['context']:
        L += ['內容：', p['context']]
    if p.get('evidence'):
        L.append('相關事實卡（起草時找到的原句）：')
        L += [f'・{e["card"]}：{e["claim"]}｜原句：「{e["quote"]}」{e["quote_ref"]}｜{e["url"]}（{e["checked"]} 查）' for e in p['evidence']]
    if p['type'] == 'pair':
        L += [f'A　{p["A"]}', f'B　{p["B"]}']
    if p['type'] == 'rule':
        rule = p['rule']
        for cid, txt in (own or {}).items():
            rule = rule.replace(f'〔門檻：用你在 {cid} 卡答的結果〕', txt)
        L.append(f'規則：{rule}')
    if p['type'] == 'thr':
        L += [f'階梯（{p["unit"]}）：{p["ladder"]}', f'每一階的問法：{p["step"]}', f'追問：{p["follow"]}（答 可以／要改／不確定）']
    if p.get('items'):
        L.append('逐句（逐段）回答：')
        L += [f'{it["k"]}. ' + (f'〔{it["where"]}〕' if it.get('where') else '') + it['s'] for it in p['items']]
    if p.get('options'):
        L.append('選項：')
        L += [f'"{o["key"]}"：{o["label"]}' + (f'（{o["hint"]}）' if o.get('hint') else '') for o in p['options']]
    elif p.get('choices'):
        L.append('可選：' + '／'.join(p['choices']))
    L.append(f'問題：{p["ask"]}')
    return '\n'.join(L)


def packet_md(b: dict, pk: list[dict]) -> str:
    role = {'LXA': '學習體驗架構師（LXA）'}.get(b.get('expert', ''), '科學領域專家')   # 批次是誰判的，模擬專家就扮誰
    head = (f'# 盲答包：{b.get("title", b["id"])}（{len(pk)} 張）\n\n'
            f'你是模擬專家（{role}）。每張卡獨立判斷；看不到產線建議與起草推理。'
            '確認規則卡的〔門檻〕，代入你自己在找門檻卡答的結果。\n\n'
            '每張卡回一個物件，全部存成 JSON：{"by": "sim:claude", "answers": {"<編號>": {"answer": …, "reason": "…", '
            '"quote": "…", "url": "…", "confidence": "高|中|低"}}}\n'
            '引不出原句就答不確定（決策卡答 "?"）。\n\n')
    return head + '\n\n'.join(f'## {p["id"]}\n\n回答格式：{p["format"]}\n\n```\n{card_text(p)}\n```' for p in pk) + '\n'


def sim_dir(bid: str, root: Path = ROOT) -> Path:
    return root / 'sim' / bid


def export(b: dict, root: Path = ROOT) -> Path:
    d = sim_dir(b['id'], root)
    d.mkdir(parents=True, exist_ok=True)
    pk = packet(b, root)
    (d / 'packet.json').write_text(json.dumps(pk, ensure_ascii=False, indent=1), encoding='utf-8')
    (d / 'packet.md').write_text(packet_md(b, pk), encoding='utf-8')
    return d


# ---------- 作答：Gemini ----------

def thr_from(c: dict, m) -> list[dict]:
    """「能接受的最大值」→ 作答頁找門檻的步驟（作答頁存的是一步一步的可以／不行）。"""
    L = c['ladder']
    try:
        m = float(m or 0)
    except (TypeError, ValueError):
        return []
    idx = max((i for i, x in enumerate(L) if x <= m), default=-1)
    if idx < 0:
        return [{'k': 0, 'yes': False}]
    return [{'k': idx, 'yes': True}] + ([{'k': idx + 1, 'yes': False}] if idx + 1 < len(L) else [])


def to_page(c: dict, a: dict | None) -> dict | None:
    """模擬專家的回答 → 作答頁存的格式（之後走和真人一樣的匯入）。格式不對就當沒答。"""
    if not a or 'answer' not in a:
        return None
    t, v, r = c['type'], a['answer'], a.get('reason', '')
    if t in ('tri', 'pair', 'rule'):
        return {'v': v, 'r': r} if v in CHOICES[t] else None
    if t == 'thr':
        v = v if isinstance(v, dict) else {}
        steps = thr_from(c, v.get('max'))
        f = v.get('follow') if v.get('follow') in CHOICES['follow'] else None
        return {'steps': steps, 'f': f, 'r': r} if steps and (f or not c.get('follow')) else None
    if t == 'choose':
        keys = {str(o['key']) for o in c.get('options', [])} | {'?'}
        return {'v': str(v), 'r': r} if str(v) in keys else None
    if t in ('diff', 'sample'):
        ok = set(CHOICES['diff']) if t == 'diff' else {str(o['key']) for o in c.get('opts', [])}
        v = v if isinstance(v, dict) else {}
        out = {str(k): v.get(str(k)) for k in range(len(c['items']))}
        return {'v': out, 'r': r} if all(x in ok for x in out.values()) else None
    return None


def ask_gemini(b: dict, root: Path = ROOT, transport=None, out: Path | None = None) -> Path:
    """每張卡送 Gemini（照獨立重查的設定：上網查證）。找門檻卡先答，確認規則卡代入它自己答的門檻。"""
    cfg = load_rules('recheck', root)
    path = out or sim_dir(b['id'], root) / 'gemini.json'
    path.parent.mkdir(parents=True, exist_ok=True)
    old = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    res = {'by': (expert.settings(root).get('sim') or {}).get('B', {}).get('by', 'sim:gemini'),
           'model': cfg['gemini']['model'], 'at': dt.date.today().isoformat(), 'answers': dict(old.get('answers') or {}),
           'errors': {}}
    cards = {c['id']: c for c in b['cards']}
    cards['_ans'] = {}
    own: dict[str, str] = {}
    for c in sorted(b['cards'], key=lambda c: c['type'] == 'rule'):
        p = card_packet(c, root)
        a = res['answers'].get(c['id'])
        if not (a and to_page(c, a)):
            prompt = PROMPT.format(kind=p['kind'], fmt=p['format'], card=card_text(p, own))
            try:
                a = recheck.ask_gemini(prompt, cfg, transport)
                res['answers'][c['id']] = a
            except Exception as e:  # noqa: BLE001 —— 記下來，下次再跑只補沒答到的
                res['errors'][c['id']] = str(e)[:300]
                continue
            if transport is None and cfg['gemini'].get('pause_seconds'):
                time.sleep(cfg['gemini']['pause_seconds'])
        if c['type'] == 'thr':
            pa = to_page(c, a)
            if pa:
                own[c['id']] = expert.thr_text(c, pa)
        path.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    path.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    return path


# ---------- 三方比對 ----------

def _value(c: dict, pa: dict | None, cards: dict):
    if pa is None:
        return None
    ans = expert.answer_of(c, pa, cards)
    if c['type'] == 'thr':
        return (ans['value'], ans['follow'])
    return ans['value']


def _unsure(v) -> bool:
    if isinstance(v, tuple):
        return any(_unsure(x) for x in v)
    if isinstance(v, dict):
        return any(_unsure(x) for x in v.values())
    return v in (None, UNSURE, '?')


def _pipeline(c: dict):
    """產線的建議：判準卡是 Agent 的預測，決策卡是頁面上標的建議；獨立重查卡與抽查卡沒有建議。"""
    t = c['type']
    if t == 'diff':
        preds = {str(k): it.get('pred') for k, it in enumerate(c['items'])}
        return preds if all(preds.values()) else None
    if t == 'choose':
        return c.get('recommend') or None
    if t == 'sample':
        return None
    return (c.get('agent') or {}).get('pred')


def _agrees_pipeline(c: dict, v, pipe) -> bool:
    if pipe is None:
        return True
    if c['type'] == 'thr':
        return v[1] == pipe
    return v == pipe


def load_b(d: Path, cards: list[dict] | None = None) -> dict:
    """模擬專家 B 的答案：gemini.json；Gemini 沒答到（或答案讀不進來）的卡，用代答 standin.json 補。
    回傳同一個格式，另加 source：每張卡是誰答的（Gemini 或代答的模型）。"""
    g = json.loads((d / 'gemini.json').read_text(encoding='utf-8')) if (d / 'gemini.json').exists() else {'answers': {}}
    s = json.loads((d / 'standin.json').read_text(encoding='utf-8')) if (d / 'standin.json').exists() else {'answers': {}}
    by_id = {c['id']: c for c in cards or []}
    ok = lambda cid, a: a and (cid not in by_id or to_page(by_id[cid], a))
    out = dict(g, answers={}, source={})
    for cid in set(g.get('answers') or {}) | set(s.get('answers') or {}):
        ga, sa = (g.get('answers') or {}).get(cid), (s.get('answers') or {}).get(cid)
        if ok(cid, ga):
            out['answers'][cid], out['source'][cid] = ga, 'Gemini'
        elif ok(cid, sa):
            out['answers'][cid], out['source'][cid] = sa, s.get('model', 'Claude（代 Gemini）')
    return out


def b_label(B: dict, cid: str, default: str = '模擬專家 B（Gemini）') -> str:
    src = (B.get('source') or {}).get(cid)
    return default if src in (None, 'Gemini') else f'模擬專家 B（{src}）'


def compare(b: dict, A: dict, B: dict) -> list[dict]:
    """每張卡：A、B 的答案、產線的建議、是不是三方一致。"""
    cards = {c['id']: c for c in b['cards']}
    out = []
    for c in b['cards']:
        pa, pb = to_page(c, (A.get('answers') or {}).get(c['id'])), to_page(c, (B.get('answers') or {}).get(c['id']))
        cards['_ans'] = {k: to_page(cards[k], (A.get('answers') or {}).get(k)) or {} for k in cards if k != '_ans'}
        va = _value(c, pa, cards)
        cards['_ans'] = {k: to_page(cards[k], (B.get('answers') or {}).get(k)) or {} for k in cards if k != '_ans'}
        vb = _value(c, pb, cards)
        pipe = _pipeline(c)
        if va is None or vb is None:
            status = '沒答到'
        elif _unsure(va) or _unsure(vb):
            status = '有人不確定'
        elif va != vb:
            status = 'A、B 不一致'
        elif not _agrees_pipeline(c, va, pipe):
            status = 'A、B 一致，和產線建議不同'
        else:
            status = '三方一致' if pipe is not None else 'A、B 一致（產線沒有建議）'
        out.append({'id': c['id'], 'type': c['type'], 'category': c.get('category', ''), 'A': va, 'B': vb, 'pipeline': pipe,
                    'status': status, 'consensus': status in ('三方一致', 'A、B 一致（產線沒有建議）')})
    return out


def _say(c: dict, a: dict | None, v) -> str:
    """給內部裁決看的一句：選了什麼、理由、引的原句。"""
    if not a:
        return '沒答到'
    t = c['type']
    if t == 'choose':
        lab = next((o['label'] for o in c.get('options', []) if str(o['key']) == str(a.get('answer'))), '不確定')
        pick = f'選「{lab}」'
    elif t == 'thr':
        pick = f'門檻 {v[0]:g}{c.get("unit", "")}、寫明理由時「{v[1]}」' if isinstance(v, tuple) and v[0] is not None else '沒答完'
    elif isinstance(v, dict):
        word = '句' if t == 'diff' else '段'      # 抽查卡的答案以段落路徑為鍵，照順序編號
        pick = '、'.join(f'第 {n} {word}「{x}」' for n, x in enumerate(v.values(), 1))
    else:
        pick = f'選「{v}」'
    q = f'｜原句：「{a["quote"][:120]}」' if a.get('quote') else '｜沒有引原句'
    return f'{pick}：{a.get("reason", "")}{q}'


def panel(bids: list[str], root: Path = ROOT, at: str = '') -> dict:
    """A、B 各記一次（不套用）→ 三方一致的以 sim:panel 套用（暫定）→ 其他卡組成給內部裁決的批次。"""
    cfg = expert.settings(root).get('sim') or {}
    by_a, by_b = cfg.get('A', {}).get('by', 'sim:claude'), cfg.get('B', {}).get('by', 'sim:gemini')
    out = {'batches': {}, 'disputes': [], 'internal': None}
    include: dict[str, list] = {}
    decisions: list[str] = []
    notes: dict[str, str] = {}
    # 第一輪只讀不寫：三批都比對完、每張卡的說明都組得出來，才開始寫回（中途出錯不會留下一半的結果）
    plan = []
    for bid in bids:
        b = expert.load_batch(bid, root)
        d = sim_dir(bid, root)
        A = json.loads((d / 'claude.json').read_text(encoding='utf-8'))
        B = load_b(d, b['cards'])
        rows = compare(b, A, B)
        cards = {c['id']: c for c in b['cards']}
        for r in rows:
            c = cards[r['id']]
            r['A_says'] = _say(c, (A.get('answers') or {}).get(r['id']), r['A'])
            r['B_says'] = _say(c, (B.get('answers') or {}).get(r['id']), r['B'])
        plan.append((bid, b, d, A, B, rows, cards))
    for bid, b, d, A, B, rows, cards in plan:
        page = lambda R: {'ans': {c['id']: to_page(c, (R.get('answers') or {}).get(c['id'])) for c in b['cards']
                                  if to_page(c, (R.get('answers') or {}).get(c['id']))}}
        ra = expert.import_answers(b, page(A), by_a, at, root, tier='sim', apply=False)
        src = B.get('source') or {}
        part = lambda gem: {'answers': {k: v for k, v in B['answers'].items() if (src.get(k, 'Gemini') == 'Gemini') == gem}}
        rb = expert.import_answers(b, page(part(True)), by_b, at, root, tier='sim', apply=False)
        if part(False)['answers']:                  # 代 Gemini 答的另記一個名字，一致率不混在 Gemini 裡
            rs = expert.import_answers(b, page(part(False)), cfg.get('B_stand_in', 'sim:claude-b'), at, root, tier='sim', apply=False)
            rb = dict(rb, answered=rb['answered'] + rs['answered'])
        agreed = {r['id'] for r in rows if r['consensus']}
        doc = page(A)
        doc['ans'] = {k: dict(v, r=f'A：{(A["answers"][k]).get("reason", "")}｜B：{(B["answers"][k]).get("reason", "")}')
                      for k, v in doc['ans'].items() if k in agreed}
        rp = expert.import_answers(b, doc, cfg.get('panel', 'sim:panel'), at, root, tier='sim', apply=True, record=False)
        for r in rows:
            if r['consensus']:
                continue
            c = cards[r['id']]
            out['disputes'].append(dict(r, batch=bid))
            if c.get('ref'):
                decisions.append(c['ref'])
            else:
                include.setdefault(c.get('origin') or bid, []).append(c['id'])
            notes[c['id']] = (f'{r["status"]}\n'
                              f'・{cfg.get("A", {}).get("label", "A")}{r["A_says"]}\n・{b_label(B, c["id"], cfg.get("B", {}).get("label", "B"))}{r["B_says"]}')
        (d / 'panel.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1, default=list), encoding='utf-8')
        out['batches'][bid] = {'cards': len(rows), 'consensus': len(agreed), 'A_answered': len(ra['answered']),
                               'B_answered': len(rb['answered']), 'applied': {k: rp[k] for k in ('precedents', 'rules', 'decided', 'changes', 'problems')},
                               'status': _count(rows)}
    if include or decisions:
        out['internal'] = write_internal(include, decisions, notes, root)
    return out


def _count(rows: list[dict]) -> dict:
    n: dict[str, int] = {}
    for r in rows:
        n[r['status']] = n.get(r['status'], 0) + 1
    return n


def write_internal(include: dict, decisions: list[str], notes: dict, root: Path = ROOT) -> str:
    """意見不一的卡 → batches/internal-<編號>.yaml（內部裁決用的作答頁；判例與一致率記回原批）。"""
    name = (expert.settings(root).get('sim') or {}).get('internal_batch', 'internal')
    have = [p.stem for p in (root / 'batches').glob(f'{name}-*.yaml') if not p.stem.endswith('.answers')]
    bid = f'{name}-{len(have) + 1:03d}'
    n = sum(len(v) for v in include.values()) + len(decisions)
    data = {'id': bid, 'kind': 'internal', 'title': f'內部裁決 第 {len(have) + 1} 批', 'expert': '敬欽',
            'asker': '產線（模擬專家）', 'date': dt.date.today().isoformat(), 'storage_key': bid, 'label': '內測',
            'call': '你', 'headline': '兩位模擬專家意見不一的卡，請你裁決',
            'intro': {'purpose': '<b>內測期還沒有外部專家。</b>這些卡由兩個不同家的模型各自盲答，意見不一，請你裁決；'
                                 '你也拿不準的就選「不確定」，留給 MVP 的外部專家。你的裁決也是暫定的，MVP 時會交外部專家盲答複核。'},
            'include': include, 'decisions': decisions, 'note_label': '兩位模擬專家的答案（各自盲答）', 'notes': notes}
    yamlio.write(root / 'batches' / f'{bid}.yaml', data)
    return bid

# ---------- 內部裁決代答（rules/recheck.yaml 的 internal_proxy）----------
PROXY_GUIDE = """# 內部裁決代答包：{title}（{n} 張）

你代替內部裁決者（{who}）回答這一批卡。這些卡是兩位模擬專家各自盲答、意見不一的；每張卡下面附了兩位的答案與理由。
{who}的原則：**{principle}**。照這個原則裁決：

1. **正確性從嚴**：說法要有出處、數字要對得上才算「對」；拿不準的事實不硬答，判準卡答「不確定」、決策卡答 "?"（留給 MVP 的外部專家）。
2. **先備強度從嚴**：拿不準是硬還是軟時，選硬（寧可多標一個缺口，不漏標）；但「沒有」的邊不要硬塞。
3. **規則從嚴**：規則要寫到邊界清楚、例外明列；有漏洞、會誤判、或說不清楚哪些情況適用的，答「要改」，reason 寫你會怎麼改寫（完整的一句規則）。
4. **決策守三件事，不加碼**：選項先過三關——符合形式規範、不違反專家已定的規則、守住學習體驗鐵律（例：不倚賴地板以外的工具；要補台階就補；驗收用不提示、隔一段時間的那種）。三關都過的選項裡，選能做到 95–99%、成本合理的那個；不為了追 99.9% 選要多找人、多跑幾輪檢查的做法，也不為了省事選違反規範的。
5. 每張卡都要寫 reason（一兩句，說為什麼這樣判；兩位模擬專家誰對、哪裡不夠嚴）。不要只照抄其中一位。

全部存成 JSON：{{"by": "{by}", "answers": {{"<編號>": {{"answer": …, "reason": "…", "confidence": "高|中|低"}}}}}}

"""


def proxy() -> dict | None:
    from . import recheck
    s = recheck.load_rules('recheck', ROOT).get('internal_proxy') or {}
    return s if s.get('active') else None


def proxy_packet(b: dict, root: Path = ROOT, skip: set | None = None, cfg: dict | None = None) -> str:
    """內部裁決代答包：盲答包的內容，再加上每張卡兩位模擬專家的答案（內部裁決者本來就看得到）與原則。"""
    cfg = cfg or proxy() or {}
    cards = [c for c in b['cards'] if c['id'] not in (skip or set())]
    head = PROXY_GUIDE.format(title=b.get('title', b['id']), n=len(cards), who=cfg.get('for', '內部裁決者'),
                              principle=cfg.get('principle', ''), by=cfg.get('by', 'proxy'))
    parts = []
    for c in cards:
        p = card_packet(c, root)
        note = html_text(c.get('note', ''))
        parts.append(f'## {p["id"]}\n\n回答格式：{p["format"]}\n\n```\n{card_text(p)}\n```'
                     + (f'\n\n{c.get("note_label", "兩位模擬專家的答案")}：\n\n{note}' if note else ''))
    return head + '\n\n'.join(parts) + '\n'


def proxy_doc(b: dict, res: dict) -> dict:
    """代答的 JSON → 作答頁的格式（走和真人一樣的匯入）。格式不對的卡列在 bad。"""
    cards = {c['id']: c for c in b['cards']}
    ans, bad = {}, []
    for cid, a in (res.get('answers') or {}).items():
        if cid not in cards:
            bad.append(cid)
            continue
        v = to_page(cards[cid], a)
        if v is None:
            bad.append(cid)
        else:
            ans[cid] = v
    return {'ans': ans, 'by': res.get('by', ''), 'bad': bad}
