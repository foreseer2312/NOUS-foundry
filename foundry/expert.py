"""專家作答頁：判準卡（校準卡）與決策卡共用同一個作答頁，由程式產生，發布成 artifact 連結給專家。

兩種卡的差別（詳見 rules/calibration.yaml）：
- 判準卡：教 Agent（知識內容專家）判準。卡上附 Agent 的判斷與把握；一個回答變成一條規則、判例或數量級基準，
  套用到全館；量 Agent 和專家一致多少，達標的類別改成抽查。題型：tri／thr／pair／rule／diff。
- 決策卡：產線解不了的單一項目，專家裁決這一項怎麼處理；回覆寫回 decisions.yaml、觸發重編與重驗。題型：choose／sample。

流程：
  build   batches/<批次>.yaml（判準卡，可夾帶決策卡）或各館待決定的決策卡 → dist/expert/<批次>/index.html＋publish.json
  （發布）agent 用 publish_files 發布 index.html、用 declare_capabilities 宣告 publish.json 裡的能力，
          再用 link 把 slug 記回批次檔或 hall.yaml，之後重產會更新同一個連結
  import  讀回覆（資料庫 answers/<uid> 的文件、db_list 匯出的列，或頁面「複製全部回答」的文字）→
          判例庫、校準規則、教學值審查紀錄、變更單、決策卡、一致率與真人時間
  stats   依類別看 Agent 和專家的一致率，對照放權條件
"""
from __future__ import annotations

import datetime as dt
import html
import json
import math
import re
import statistics
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from . import changes, decide, yamlio
from .model import ROOT, Hall, load_config, load_hall, load_rules
from .triage import Unit, covers

CALIB_TYPES = ('tri', 'thr', 'pair', 'rule', 'diff')
DECIDE_TYPES = ('choose', 'sample')
UNSURE = '不確定'
B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
MARK = 'FOUNDRY-REPLY '


def settings(root: Path = ROOT) -> dict:
    return load_rules('calibration', root) or {}


# ---------- 連結 ----------

def artifact_url(slug: str | None) -> str | None:
    """artifact 的網址是 slug（UUID）的 base58。分享用的 ?sk= 由擁有者在 claude.ai 分享時產生，程式算不出來。"""
    if not slug:
        return None
    n = int(slug.split('#')[0].replace('-', ''), 16)
    s = ''
    while n:
        n, r = divmod(n, 58)
        s = B58[r] + s
    return f'https://claude.ai/artifact/{s}'


# ---------- 批次 ----------

def batch_path(bid: str, root: Path = ROOT) -> Path:
    return root / 'batches' / f'{bid}.yaml'


def list_batches(root: Path = ROOT) -> list[str]:
    d = root / 'batches'
    return sorted(p.stem for p in d.glob('*.yaml') if not p.stem.endswith('.answers')) if d.exists() else []


def _answers_path(bid: str, root: Path) -> Path:
    return root / 'batches' / f'{bid}.answers.yaml'


def answered_by(bid: str, root: Path = ROOT) -> list[str]:
    return [a.get('by', '') for a in yamlio.read(_answers_path(bid, root), []) or []]


def _resolved_refs(root: Path) -> set[str]:
    """還沒回覆的判準卡批次會順便結掉的決策卡：這些不再另外送決策卡，免得同一件事問兩次。"""
    out = set()
    for bid in list_batches(root):
        if answered_by(bid, root):
            continue
        b = yamlio.read(batch_path(bid, root), {})
        for c in b.get('cards', []):
            out.update(r['decision'] for r in c.get('resolves', []))
    return out


def decision_cards(h: Hall, units: list[Unit] | None = None, expert: str | None = None,
                   skip: set[str] = frozenset(), only: list[str] | None = None) -> list[dict]:
    """把一館待決定的決策卡轉成作答頁的卡。"""
    agent = settings().get('agent', 'Agent')
    out = []
    for d in decide.pending(h):
        ref = f'{h.key}/{d["id"]}'
        if ref in skip or (only is not None and d['id'] not in only):
            continue
        if expert and expert not in (d.get('to') or ''):
            continue
        rec = d.get('recommend') or {}
        opts = [{'key': str(o['key']), 'label': o['label']} for o in d.get('options', [])]
        label = {o['key']: o['label'] for o in opts}
        keys = [k for k in str(rec.get('key') or '').split('+') if k]
        if keys and all(k in label for k in keys):
            says = '建議' + '，再'.join(f'{"選" if i == 0 else "做"}「{label[k]}」' for i, k in enumerate(keys)) + f'。{rec.get("why", "")}'
        elif rec.get('key'):
            says = f'建議：{rec["key"]}。{rec.get("why", "")}'
        else:
            says = rec.get('why', '')
        impact = decide._impact_line(h, d, units)
        ctx = f'<p>{html.escape(d.get("brief", ""))}</p>' + (f'<p class="note">{html.escape(impact)}</p>' if impact else '')
        card = {'id': f'{h.key}-{d["id"]}', 'ref': ref, 'hall': h.key, 'to': d.get('to', ''), 'where': f'{h.name}｜決策卡 {d["id"]}｜給 {d.get("to", "")}',
                'title': d['title'], 'ctx': ctx, 'agent': {'says': f'{says}（{rec.get("by", agent)}）' if says else ''},
                'category': d.get('category', ''), 'covers': [f'{h.key}:{c}' for c in d.get('covers', [])]}
        if d.get('kind') == 'sample':
            segs = {s.path: s.text for s in h.segments}
            card.update(type='sample', ask='逐段回答：可以嗎？', opts=opts,
                        items=[{'s': segs.get(p, '（找不到這段內容）'), 'sg': p, 'key': p} for p in d.get('sample', [])])
        else:
            card.update(type='choose', ask='這一項怎麼處理？', options=opts, recommend=rec.get('key', ''))
        out.append(card)
    return out


def hall_batch(h: Hall, units: list[Unit] | None = None, root: Path = ROOT) -> dict:
    """一館的決策卡批次：不用寫檔，程式直接從 decisions.yaml 組出來。"""
    cards = decision_cards(h, units, skip=_resolved_refs(root))
    to = sorted({c['to'] for c in cards if c['to']})
    return {'id': f'decide-{h.key}', 'kind': 'decision', 'title': f'{h.name}決策卡', 'expert': '、'.join(to),
            'asker': h.config.get('asker', '何敬欽｜AI研發中心'), 'date': '', 'storage_key': f'decide-{h.key}',
            'artifact': h.config.get('decide_artifact'), 'cards': cards, 'call': '您'}


def load_batch(bid: str, root: Path = ROOT, units_by_hall: dict | None = None) -> dict:
    if bid.startswith('decide-') and not batch_path(bid, root).exists():
        h = load_hall(bid[len('decide-'):], root)
        return hall_batch(h, (units_by_hall or {}).get(h.key), root)
    b = yamlio.read(batch_path(bid, root), None)
    if b is None:
        raise FileNotFoundError(f'找不到批次 {bid}（batches/{bid}.yaml）')
    cards = list(b.get('cards', []))
    for spec in b.get('decisions', []) or []:   # 夾帶決策卡：quantum/H2，或 {hall: quantum, pending: true}
        if isinstance(spec, str):
            hk, did = spec.split('/')
            only = [did]
        else:
            hk, only = spec['hall'], None
        h = load_hall(hk, root)
        cards += decision_cards(h, (units_by_hall or {}).get(hk), expert=None if isinstance(spec, str) else b.get('expert'),
                                only=only)
    b['cards'] = cards
    return b


# ---------- 作答頁 ----------

def _measured_seconds(root: Path) -> dict:
    p = root / 'data' / 'metrics' / 'human_time.jsonl'
    per: dict[str, list] = {}
    if p.exists():
        for l in p.read_text(encoding='utf-8').splitlines():
            r = json.loads(l) if l.strip() else {}
            if isinstance(r.get('seconds'), (int, float)) and r.get('kind'):
                kind = {'choice': 'choose'}.get(r['kind'], r['kind'])   # 舊的決策卡頁記成 choice
                per.setdefault(kind, []).append(r['seconds'] / max(1, r.get('n_items') or 1))
    return per


def estimate_seconds(cards: list[dict], root: Path = ROOT) -> int:
    """預估作答時間：量到真人時間後改用實測中位數，量到之前用 rules/calibration.yaml 的預設秒數。"""
    cfg = settings(root)
    measured = _measured_seconds(root)
    total = 0
    for c in cards:
        t = c['type']
        m = measured.get(t, [])
        per = statistics.median(m) if len(m) >= cfg.get('min_measured', 5) else cfg['types'][t]['seconds']
        total += per * (len(c.get('items', [])) if t in ('diff', 'sample') else 1)
    return int(total)


def _hall_note(cards: list[dict], root: Path) -> str:
    names = {k: load_hall(k, root).name for k in {c.get('hall') for c in cards} if k and k != 'both'}
    order = []
    for c in cards:
        k = c.get('hall') or ''
        if k not in order:
            order.append(k)
    parts = [f'{names.get(k, "兩館共用" if k == "both" else k)} {sum(1 for c in cards if (c.get("hall") or "") == k)} 張'
             for k in sorted(order, key=lambda k: -sum(1 for c in cards if (c.get('hall') or '') == k)) if k]
    return '、'.join(parts)


PAGE_KEYS = ('id', 'type', 'where', 'title', 'ctx', 'ask', 'ladder', 'unit', 'step', 'result', 'follow', 'follow_label',
             'A', 'B', 'Alab', 'Blab', 'rule', 'options', 'recommend', 'opts')


def page_data(b: dict, root: Path = ROOT) -> dict:
    cfg = settings(root)
    cards = b['cards']
    kind = 'calibration' if any(c['type'] in CALIB_TYPES for c in cards) else 'decision'
    intro = json.loads(json.dumps(cfg['intro'][kind]))
    intro.update(b.get('intro', {}))
    n = len(cards)
    secs = estimate_seconds(cards, root)
    minutes = max(5, math.ceil(secs / 300) * 5)
    for s in intro['steps']:
        s['s'] = s['s'].replace('{n}', str(n))
    types = []
    for t, spec in cfg['types'].items():
        k = sum(1 for c in cards if c['type'] == t)
        if k:
            types.append({'type': t, 'label': spec['label'], 'tag': spec['tag'],
                          'desc': (b.get('type_notes') or {}).get(t, spec['desc']), 'n': k})
    page_cards = []
    for c in cards:
        pc = {k: c[k] for k in PAGE_KEYS if k in c}
        a = c.get('agent') or {}
        pc['says'], pc['conf'] = a.get('says', ''), a.get('conf', '')
        if c.get('items'):
            pc['items'] = [{'s': it['s'], 'sg': it.get('sg', '')} for it in c['items']]
        page_cards.append(pc)
    call = b.get('call', '您')
    headline = b.get('headline') or ('請您校準 Agent（知識內容專家）的判準' if kind == 'calibration' else '請您裁決產線解不了的項目')
    return {
        'batch': b['id'], 'kind': kind, 'title': b.get('title', b['id']), 'headline': f'{headline}：{n} 張卡，約 {minutes} 分鐘',
        'kicker': 'NOUS FOUNDRY · 專家校準' if kind == 'calibration' else 'NOUS FOUNDRY · 專家決策',
        'byline': '｜'.join(x for x in (b.get('asker', ''), b.get('label', ''), str(b.get('date') or '')) if x),
        'call': call, 'intro': intro, 'privacy': cfg['intro']['privacy'], 'types': types, 'n': n, 'minutes': minutes,
        'hall_note': _hall_note(cards, root), 'storage_key': b.get('storage_key') or b['id'], 'agent': cfg.get('agent', 'Agent'),
        'cards': page_cards,
    }


def _search_meta(d: dict) -> str:
    kinds = '、'.join(t['label'] for t in d['types'])
    what = '專家校準卡' if d['kind'] == 'calibration' else '專家決策卡'
    return (f'NOUS Foundry 的{what}作答頁：先說明目的、請專家配合什麼、能達到什麼，再一張一張作答 {d["n"]} 張卡，'
            f'題型有{kinds}。每張卡附上 AI 的判斷，專家選答並可補一句理由，最後彙整全部回答。像手機上的測驗作答介面。')


def render(b: dict, root: Path = ROOT) -> str:
    d = page_data(b, root)
    env = Environment(loader=FileSystemLoader(root / 'templates'), autoescape=select_autoescape(['html', 'j2']))
    data = json.dumps(d, ensure_ascii=False).replace('<', '\\u003c')
    return env.get_template('expert.html.j2').render(d=d, data=data, search=_search_meta(d))


def build(b: dict, out_root: Path | None = None, root: Path = ROOT) -> Path | None:
    """產生作答頁與發布說明。沒有卡就不產生。"""
    if not b['cards']:
        return None
    out = (out_root or root / 'dist' / 'expert') / b['id']
    out.mkdir(parents=True, exist_ok=True)
    (out / 'index.html').write_text(render(b, root), encoding='utf-8')
    slug = b.get('artifact')
    cfg = settings(root)
    manifest = {'batch': b['id'], 'title': b.get('title', b['id']), 'icon': 'checklist', 'files': ['index.html'],
                'expert': b.get('expert', ''), 'slug': slug, 'url': artifact_url(slug), 'capabilities': cfg['capabilities'],
                'share': cfg.get('share', ''), 'collect': cfg.get('collect', ''),
                'next': ('republish：publish_files（slug 與 base_version 從 get_artifact 取）' if slug else
                         f'第一次發布：publish_files 建立 artifact → declare_capabilities 宣告 capabilities → foundry expert link {b["id"]} <slug>')}
    (out / 'publish.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')
    return out / 'index.html'


def link(bid: str, slug: str, root: Path = ROOT) -> Path:
    """把發布後的 slug 記回批次檔（或 hall.yaml 的 decide_artifact），之後重產更新同一個連結。只改那一行，保留註解。"""
    if bid.startswith('decide-') and not batch_path(bid, root).exists():
        p, key = root / 'halls' / bid[len('decide-'):] / 'hall.yaml', 'decide_artifact'
    else:
        p, key = batch_path(bid, root), 'artifact'
    text = p.read_text(encoding='utf-8')
    line = f'{key}: {slug}'
    if re.search(rf'^{key}:.*$', text, flags=re.M):
        text = re.sub(rf'^{key}:.*$', line, text, count=1, flags=re.M)
    else:
        m = re.search(r'^storage_key:.*$', text, flags=re.M) or re.search(r'^id:.*$', text, flags=re.M)
        text = (text[:m.end()] + '\n' + line + text[m.end():]) if m else text.rstrip('\n') + '\n' + line + '\n'
    p.write_text(text, encoding='utf-8')
    return p


# ---------- 回覆 ----------

def parse_reply(text: str) -> list[dict]:
    """接受：資料庫文件 {ans, sec, ...}、db_get／db_list 的列 {id, data}、一行一筆的 JSONL、或「複製全部回答」的文字。"""
    if MARK in text:
        return [json.loads(text.split(MARK, 1)[1].strip().splitlines()[0])]

    def norm(o):
        if isinstance(o, dict) and 'data' in o and isinstance(o['data'], dict):
            return dict(o['data'], uid=str(o.get('id', '')).split('/')[-1])
        return o
    try:
        o = json.loads(text)
        rows = o if isinstance(o, list) else [o]
    except json.JSONDecodeError:
        rows = [json.loads(l) for l in text.splitlines() if l.strip().startswith('{')]
    return [r for r in map(norm, rows) if isinstance(r, dict) and 'ans' in r]


def thr_result(c: dict, a: dict) -> dict | None:
    steps = (a or {}).get('steps') or []
    if not steps:
        return None
    L = c['ladder']
    lo, hi = -1, len(L)
    for st in steps:
        if st.get('yes'):
            lo = max(lo, st['k'])
        else:
            hi = min(hi, st['k'])
    done = hi - lo == 1
    if not done:
        value = None
    elif hi >= len(L):
        value = L[-1]
    elif lo < 0:
        value = 1          # 不放大：超出參考範圍就送專家
    else:
        value = L[lo]
    return {'lo': lo, 'hi': hi, 'done': done, 'value': value}


def thr_text(c: dict, a: dict) -> str:
    r = thr_result(c, a)
    res = c.get('result') or {}
    if not r or not r['done']:
        return res.get('unfinished', '還沒找到門檻。')
    L = c['ladder']
    if r['hi'] >= len(L):
        return res.get('all', '{max} 以內都可以。').replace('{max}', f'{L[-1]:g}')
    if r['lo'] < 0:
        return res.get('none', '都不行。')
    return res.get('some', '最多 {x}。').replace('{x}', f'{L[r["lo"]]:g}')


def answer_of(c: dict, a: dict, cards: dict) -> dict:
    """把頁面存的原始作答轉成可比對的答案。"""
    t = c['type']
    a = a or {}
    if t == 'thr':
        r = thr_result(c, a)
        return {'value': r['value'] if r else None, 'text': thr_text(c, a), 'follow': a.get('f'), 'done': bool(r and r['done'])}
    if t == 'rule':
        txt = c['rule']
        for m in re.finditer(r'\{thr:(\w+)\}', txt):
            src = cards.get(m.group(1))
            txt = txt.replace(m.group(0), thr_text(src, None if src is None else (cards['_ans'].get(src['id']) or {})) if src else '')
        return {'value': a.get('v'), 'rule': txt}
    if t in ('diff', 'sample'):
        v = a.get('v') or {}
        keys = [it.get('key', str(k)) for k, it in enumerate(c['items'])]
        return {'value': {keys[k]: v.get(str(k)) for k in range(len(keys))}}
    return {'value': a.get('v')}


def _done(c: dict, ans: dict) -> bool:
    if c['type'] == 'thr':
        return ans['done'] and (not c.get('follow') or bool(ans['follow']))
    if c['type'] in ('diff', 'sample'):
        return all(ans['value'].values())
    return bool(ans['value'])


def _page_file(page: str, root: Path) -> Path | None:
    p = (load_config(root).get('pages') or {}).get(page)
    return root / p['file'] if p else None


def _propose(c: dict, edits: list[dict], why: str, source: str, root: Path, report: dict) -> None:
    hall = c.get('hall')
    have = {ch.data.get('source') for ch in changes.load_all(hall, root)}
    for e in edits:
        src = f'{source}@{e["page"]}'
        if src in have:
            report['changes'].append(f'{src}（已有變更單）')
            continue
        pf = _page_file(e['page'], root)
        n = pf.read_text(encoding='utf-8').count(e['old']) if pf and pf.exists() else -1
        if n != 1:
            report['problems'].append(f'{src}：原文在頁面原始碼出現 {n} 次（要剛好 1 次），沒開變更單')
            continue
        ch = changes.propose(hall, e['page'], [{'old': e['old'], 'new': e['new']}], why, source=src, root=root)
        report['changes'].append(ch.id)


def _reverify(c: dict, root: Path, report: dict) -> None:
    for spec in c.get('covers', []):
        hk, path = spec.split(':', 1)
        if hk not in report['_halls']:
            report['_halls'][hk] = load_hall(hk, root)
        h = report['_halls'][hk]
        # 路徑裡的 [0] 是字面上的方括號，不能交給 fnmatch；有 * 才用萬用字元比對
        report['reverify'].update(s.uid for s in h.segments if s.path == path or s.path[len(path):len(path) + 1] in ('.', '[', '@')
                                  and s.path.startswith(path) or ('*' in path and covers(path, s.path)))


def import_answers(b: dict, doc: dict, by: str, at: str = '', root: Path = ROOT) -> dict:
    """把一位專家的回覆寫回 Git。重複匯入同一個人的同一批不會重複開變更單、不會重複記時間。"""
    at = (at or dt.date.today().isoformat())[:10]
    raw = doc.get('ans') or {}
    secs = doc.get('sec') or {}
    cards = {c['id']: c for c in b['cards']}
    cards['_ans'] = raw
    report = {'batch': b['id'], 'by': by, 'answered': [], 'unanswered': [], 'unsure': [], 'precedents': [], 'rules': [],
              'teaching': [], 'changes': [], 'decided': [], 'problems': [], 'reverify': set(), 'rows': [], '_halls': {}}
    precedents = {p['id']: p for p in yamlio.read(root / 'rules' / 'precedents.yaml', []) or []}
    calibrated = yamlio.read(root / 'rules' / 'calibrated.yaml', {}) or {}
    decision_replies: dict[str, list] = {}

    def row(c, expert, pred=None, item=None):
        agree = None if pred is None or expert in (None, UNSURE) else (expert == pred)
        report['rows'].append({'batch': b['id'], 'card': c['id'], 'item': item, 'type': c['type'], 'hall': c.get('hall', ''),
                               'category': c.get('category', ''), 'rule_kind': c.get('rule_kind', ''), 'agent': pred,
                               'expert': expert, 'agree': agree, 'unsure': expert == UNSURE, 'by': by, 'at': at})

    def precedent(c, answer, item=None, text=''):
        pid = f'P-{b["id"]}-{c["id"]}' + (f'-{item}' if item is not None else '')
        precedents[pid] = {'id': pid, 'batch': b['id'], 'card': c['id'], 'hall': c.get('hall', ''), 'category': c.get('category', ''),
                           'rule_kind': c.get('rule_kind', ''), 'question': text or c.get('title', ''), 'answer': answer,
                           'reason': (raw.get(c['id']) or {}).get('r', ''), 'by': by, 'at': at, 'covers': c.get('covers', [])}
        report['precedents'].append(pid)

    for cid, c in list(cards.items()):
        if cid == '_ans':
            continue
        ans = answer_of(c, raw.get(cid), cards)
        if not raw.get(cid) or not _done(c, ans):
            report['unanswered'].append(cid)
            continue
        report['answered'].append(cid)
        t, v = c['type'], ans['value']
        pred = (c.get('agent') or {}).get('pred')
        reason = (raw.get(cid) or {}).get('r', '')
        if t == 'tri':
            row(c, v, pred)
            precedent(c, v)
            if v == UNSURE:
                report['unsure'].append(cid)
            if c.get('teaching'):
                hk, tid = c['teaching'].split('/')
                p = root / 'halls' / hk / 'teaching.yaml'
                text = p.read_text(encoding='utf-8')
                verdict = {'可以': '合理', '要改': '要改', UNSURE: '不確定，要另外找人'}[v]
                stamp = f'  reviewed: {{by: {by}, date: {at}, verdict: {verdict}, from: {b["id"]}/{cid}}}'
                block = re.search(rf'^- id: {tid}\n(?:  .*\n?)*', text, flags=re.M)
                if block:
                    body = re.sub(r'^  reviewed:.*\n?', '', block.group(0), flags=re.M).rstrip('\n') + '\n' + stamp + '\n'
                    p.write_text(text[:block.start()] + body + text[block.end():], encoding='utf-8')
                    report['teaching'].append(f'{hk}/{tid}：{verdict}')
            if v == '要改':
                _propose(c, (c.get('change') or {}).get('要改', []), f'專家（{by}）判準卡 {b["id"]}/{cid}：{reason or "要改"}',
                         f'expert:{b["id"]}/{cid}', root, report)
                _reverify(c, root, report)
        elif t == 'pair':
            row(c, v, pred)
            precedent(c, v)
            if (c.get('change') or {}).get(v):
                _propose(c, c['change'][v], f'專家（{by}）判準卡 {b["id"]}/{cid}：選「{c.get(v + "lab", v)}」', f'expert:{b["id"]}/{cid}',
                         root, report)
                _reverify(c, root, report)
        elif t == 'thr':
            row(c, ans['follow'], pred)
            precedent(c, f'{ans["text"]}｜{c.get("follow_label", "追問")}：{ans["follow"]}')
            if ans['follow'] == UNSURE:
                report['unsure'].append(cid)
            if c.get('yields'):
                r = calibrated.setdefault(c['yields'], {})
                r.update({'value': ans['value'], 'text': ans['text'], 'with_reason': ans['follow'], 'from': f'{b["id"]}/{cid}',
                          'by': by, 'at': at, 'rule_kind': c.get('rule_kind', ''), 'status': r.get('status', 'proposed')})
                report['rules'].append(f'{c["yields"]}：門檻 {ans["value"]}，寫明理由時 {ans["follow"]}')
        elif t == 'rule':
            row(c, v, pred)
            precedent(c, v, text=ans['rule'])
            if c.get('yields'):
                r = calibrated.setdefault(c['yields'], {})
                r.update({'rule': ans['rule'], 'status': 'confirmed' if v == '對' else 'revise', 'confirmed_by': by, 'confirmed_at': at,
                          'confirm_from': f'{b["id"]}/{cid}'})
                if v != '對':
                    r['revise'] = reason
                report['rules'].append(f'{c["yields"]}：{"確認" if v == "對" else "要改：" + reason}')
        elif t == 'diff':
            for k, it in enumerate(c['items']):
                ev = v.get(str(k)) if str(k) in v else v.get(k)
                row(c, ev, it.get('pred'), item=k)
                precedent(c, ev, item=k, text=it['s'])
                if ev in ('要改', 'no'):
                    sub = dict(c, covers=it.get('covers', c.get('covers', [])))
                    _propose(sub, it.get('change', []), f'專家（{by}）判準卡 {b["id"]}/{cid} 第 {k + 1} 句：{reason or "要改"}',
                             f'expert:{b["id"]}/{cid}#{k + 1}', root, report)
                    _reverify(sub, root, report)
        elif t in DECIDE_TYPES:
            hk, did = c['ref'].split('/')
            if t == 'choose':
                if v == '?':
                    report['unsure'].append(cid)
                    row(c, UNSURE, c.get('recommend') or None)
                    continue
                row(c, v, c.get('recommend') or None)
                r = {'id': did, 'choice': v}
            else:
                picks = {k: x for k, x in v.items()}
                row(c, json.dumps(picks, ensure_ascii=False))
                r = {'id': did, 'picks': picks}
            r.update({'by': by, 'at': at, 'seconds': secs.get(cid), 'note': reason})
            decision_replies.setdefault(hk, []).append(r)
        # 判準卡答到某個答案時，順便結掉決策卡
        for res in c.get('resolves', []):
            field, want = next(iter(res['when'].items()))
            got = ans.get(field) if field in ans else ans.get('value')
            if got == want:
                hk, did = res['decision'].split('/')
                decision_replies.setdefault(hk, []).append({'id': did, 'choice': str(res['choice']), 'by': by, 'at': at,
                                                            'seconds': None, 'note': res.get('note', f'{b["id"]}/{cid}')})

    for hk, replies in decision_replies.items():
        h = report['_halls'].get(hk) or load_hall(hk, root)
        r = decide.import_reply(h, {'hall': hk, 'replies': replies}, root)
        report['decided'] += [f'{hk}/{x}' for x in r['decided']]
        report['reverify'].update(r['reverify'])
        # 決策卡寫了「選這個就改這段」（例如獨立重查的建議改寫）：開變更單
        by_id = {d['id']: d for d in yamlio.read(h.root / 'decisions.yaml', []) or []}
        for did in r['decided']:
            d = by_id.get(did, {})
            edits = (d.get('change') or {}).get(str((d.get('decided') or {}).get('choice', '')))
            if edits:
                _propose({'hall': hk}, edits, f'專家（{by}）決策卡 {hk}/{did}：{d.get("title", "")}', f'decision:{hk}/{did}',
                         root, report)

    # 寫檔：判例庫、校準規則、一致率、真人時間、回覆原文
    yamlio.write(root / 'rules' / 'precedents.yaml', sorted(precedents.values(), key=lambda p: p['id']))
    if calibrated:
        yamlio.write(root / 'rules' / 'calibrated.yaml', calibrated)
    mdir = root / 'data' / 'metrics'
    mdir.mkdir(parents=True, exist_ok=True)
    _replace_rows(mdir / 'calibration.jsonl', report['rows'], b['id'], by)
    # 決策卡的秒數由 decide.import_reply 記，這裡只記判準卡
    times = [{'hall': c.get('hall', ''), 'id': f'{b["id"]}/{cid}', 'batch': b['id'], 'kind': c['type'],
              'n_items': len(c.get('items', [])) or 1, 'seconds': secs.get(cid), 'by': by, 'at': at}
             for cid, c in cards.items() if cid != '_ans' and cid in report['answered'] and c['type'] not in DECIDE_TYPES]
    _replace_rows(mdir / 'human_time.jsonl', times, b['id'], by)
    ap = _answers_path(b['id'], root)
    log = [x for x in (yamlio.read(ap, []) or []) if x.get('by') != by]
    log.append({'by': by, 'at': at, 'uid': doc.get('uid', ''), 'ans': raw, 'sec': secs,
                'summary': {k: report[k] for k in ('answered', 'unanswered', 'unsure', 'rules', 'teaching', 'changes', 'decided')}})
    yamlio.write(ap, log)
    report['reverify'] = sorted(report['reverify'])
    report.pop('_halls')
    return report


def _replace_rows(p: Path, rows: list[dict], batch: str, by: str) -> None:
    """同一批、同一個人重匯入時，先拿掉舊的列再寫新的。舊格式（決策卡頁）的列沒有 batch，原樣保留。"""
    old = [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()] if p.exists() else []
    keep = [r for r in old if not (r.get('batch') == batch and r.get('by') == by)]
    p.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in keep + rows), encoding='utf-8')


# ---------- 一致率與放權 ----------

def stats(root: Path = ROOT) -> dict:
    cfg = settings(root)
    p = root / 'data' / 'metrics' / 'calibration.jsonl'
    rows = [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()] if p.exists() else []
    times = _measured_seconds(root)
    out = {'categories': {}, 'seconds': {t: {'n': len(v), 'median': statistics.median(v)} for t, v in times.items() if v}}
    for cat, pol in (cfg.get('categories') or {}).items():
        rs = [r for r in rows if r.get('category') == cat]
        batches = []
        for bid in dict.fromkeys(r['batch'] for r in rs):
            br = [r for r in rs if r['batch'] == bid and r['agree'] is not None]
            batches.append({'batch': bid, 'n': len(br), 'agree': (sum(r['agree'] for r in br) / len(br)) if br else None,
                            'unsure': sum(1 for r in rs if r['batch'] == bid and r['unsure'])})
        judged = [r for r in rs if r['agree'] is not None]
        if pol.get('auto_release') is False:
            state = f'不放權：{pol["release"]}'
        else:
            need = pol.get('rounds', 2)
            last = batches[-need:]
            ok = len(last) == need and all(x['n'] >= pol.get('min_n', 3) and (x['agree'] or 0) >= pol.get('agree', 0.9) for x in last)
            state = ('可改抽查' + ('（還要故意放錯測試）' if pol.get('needs_seeded_errors') else '')) if ok else \
                f'繼續送卡：要連續 {need} 批一致率 ≥ {pol.get("agree", 0.9):.0%}'
        out['categories'][cat] = {'n': len(judged), 'agree': (sum(r['agree'] for r in judged) / len(judged)) if judged else None,
                                  'unsure': sum(1 for r in rs if r['unsure']), 'batches': batches, 'release': pol.get('release', ''),
                                  'state': state}
    return out
