"""風險分流：把每個檢查單位分成 A 自動放行／B 放行並排程重查／B-fix 程式可修／C 送審。

檢查單位和試跑一樣：事實卡、題目、沒建卡的項目（教學值、研究前沿段落、工作實況、沒有卡的細節）。
規則在 rules/triage.yaml。送審（C）再分兩路：recheck 先交給另一家模型重查；expert 直接做成決策卡。
"""
from __future__ import annotations

import fnmatch
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field

from .checks import Finding
from .gate import HallResult
from .model import Card, Hall, load_rules
from .sources import card_tiers, independent_count

WARN_UP = ('warn', 'block')


@dataclass
class Unit:
    kind: str                 # card / item / extra
    id: str                   # 卡號、頁:路徑、或 extra 的名字
    label: str
    route: str = ''
    needs: str = ''
    why: str = ''
    codes: list[str] = field(default_factory=list)
    cards: list[str] = field(default_factory=list)
    sub: str = ''             # extra 的種類：teaching / research / work / detail
    decision: str = ''        # 蓋到它的決策卡
    findings: list[Finding] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if k != 'findings'} | {
            'findings': [f.to_dict() for f in self.findings]}


def covers(pattern: str, path: str) -> bool:
    p = re.sub(r'@v\d+$', '', path)
    return any(fnmatch.fnmatchcase(p, x) for x in (pattern, pattern + '.*', pattern + '[*'))


def pending_decision(h: Hall, path: str = '', card: str = '', teaching: str = '') -> str:
    for d in h.decisions:
        if d.get('status') != 'pending':
            continue
        if path and any(covers(c, path) for c in d.get('covers', [])):
            return d['id']
        if card and card in d.get('cards', []):
            return d['id']
        if teaching and teaching in d.get('teaching', []):
            return d['id']
    return ''


def _match(when: dict, u: Unit, cards: list[Card]) -> bool:
    fs = [f for f in u.findings if f.level in WARN_UP]
    for k, v in when.items():
        if k == 'decision':
            if (v == 'pending') != bool(u.decision):
                return False
        elif k == 'block':
            if v != any(f.level == 'block' for f in u.findings):
                return False
        elif k == 'codes':
            if not any(f.code in v for f in fs):
                return False
        elif k == 'only_fixable':
            if v and not (fs and all(f.fixable for f in fs)):
                return False
        elif k in ('layer', 'type', 'verdict'):
            vals = [re.sub(r'（.*）$', '', getattr(c, k) or '') for c in cards]
            if not any(x in v for x in vals):
                return False
        elif k == 'single_source':
            if v != any(c.is_claim and independent_count(c) < 2 for c in cards):
                return False
        elif k == 'no_tier1':
            if v != any(1 not in card_tiers(c) for c in cards):
                return False
        elif k == 'unit':
            if u.sub not in v:
                return False
        else:
            raise ValueError(f'分流規則有不認得的條件：{k}')
    return True


def _route(u: Unit, rules: list[dict], cards: list[Card]) -> None:
    for r in rules:
        if _match(r.get('when') or {}, u, cards):
            u.route, u.needs, u.why = r['route'], r.get('needs', ''), r.get('why', '')
            break
    u.codes = sorted({f.code for f in u.findings if f.level in WARN_UP})


def primary_items(h: Hall):
    """每題只算一次：同一館有好幾版頁面（semi_v2、semi_v3）時取設定裡排最後的；極限挑戰的變體不另算。"""
    order = list(h.pages)
    best: dict[str, object] = {}
    for i in h.items:
        if '@v' in i.path:
            continue
        cur = best.get(i.path)
        if cur is None or order.index(i.page) > order.index(cur.page):
            best[i.path] = i
    return list(best.values())


def run(h: Hall, result: HallResult, rules: dict | None = None) -> list[Unit]:
    rules = rules or load_rules('triage')
    by_target: dict[str, list[Finding]] = defaultdict(list)
    for f in result.findings:
        by_target[f.target].append(f)
    units: list[Unit] = []

    # 1. 事實卡
    for c in h.cards.values():
        u = Unit('card', c.id, c.title, cards=[c.id], findings=by_target.get(c.id, []))
        u.decision = pending_decision(h, card=c.id)
        _route(u, rules['card'], [c])
        units.append(u)

    # 2. 題目（題幹、選項、說明的片段檢查都算在題目上）
    seg_findings: dict[str, list[Finding]] = defaultdict(list)
    for f in result.findings:
        if ':' in f.target:
            seg_findings[f.target].append(f)
    from .deps import explicit_links
    links = explicit_links(h)
    for i in primary_items(h):
        fs = list(by_target.get(i.uid, []))
        pre = i.uid + '.'
        for t, lst in seg_findings.items():
            if t.startswith(pre):
                fs += lst
        cards = sorted({c for t, cs in links.items() if t.startswith(pre) for c in cs
                        if c in h.cards and '*' not in h.cards[c].used_in})
        u = Unit('item', i.uid, i.stem[:60], cards=cards, findings=fs)
        u.decision = pending_decision(h, path=i.path)
        _route(u, rules['item'], [h.cards[c] for c in cards])
        units.append(u)

    # 3. 沒建卡的項目
    item_paths = {i.path for i in h.items}
    page_order = list(h.pages)

    def latest(segs):
        """同一路徑在好幾版頁面都有時，只留排最後的那一版。"""
        best = {}
        for s in segs:
            if '@v' in s.path:
                continue
            if s.path not in best or page_order.index(s.page) > page_order.index(best[s.path].page):
                best[s.path] = s
        return list(best.values())

    for t in h.teaching:
        fs = [f for f in result.findings if f.code in ('P0', 'P1') and f.msg.startswith(t['id'] + ' ')]
        u = Unit('extra', f'{h.key}:teaching:{t["id"]}', f'教學值 {t["id"]}：{t.get("what", "")}', sub='teaching',
                 cards=[t['card']] if t.get('card') else [], findings=fs)
        u.decision = pending_decision(h, teaching=t['id'], path=t.get('unit', ''))
        _route(u, rules['extra'], [])
        units.append(u)
    unit_segs = [s for s in h.segments if s.page in page_order and re.match(r'u\d+\.', s.path)]
    for s in latest([s for s in unit_segs if re.fullmatch(r'u\d+\.research', s.path)]):
        u = Unit('extra', s.uid, f'{s.unit} 研究前沿段落', sub='research', findings=seg_findings.get(s.uid, []))
        u.decision = pending_decision(h, path=s.path)
        _route(u, rules['extra'], [])
        units.append(u)
    # 工作實況與沒有卡的細節：同一句話出現在好幾個單元只算一次
    seen: dict[str, Unit] = {}
    for s in latest([s for s in h.segments if s.kind in ('work', 'field', 'bio', 'challenge', 'case', 'daily')]):
        fs = [f for f in seg_findings.get(s.uid, []) if f.level in WARN_UP and f.code in ('C2', 'C5', 'C6', 'C8', 'C9')]
        if not fs or any(s.path.startswith(p + '.') for p in item_paths):
            continue
        key = '|'.join(sorted(f.msg for f in fs))   # 同一句有問題的話（例如職缺句出現 8 次）只算一個單位
        if key in seen:
            seen[key].findings += fs
            continue
        sub = 'work' if s.kind == 'work' else 'detail'
        u = Unit('extra', s.uid, s.text[:50], sub=sub, findings=fs)
        u.decision = pending_decision(h, path=s.path)
        _route(u, rules['extra'], [])
        seen[key] = u
        units.append(u)
    return units


def summary(units: list[Unit]) -> dict:
    c = Counter((u.kind, u.route) for u in units)
    n = len(units)
    sent = [u for u in units if u.route == 'C']
    return {
        'units': n,
        'by_kind': {k: sum(1 for u in units if u.kind == k) for k in ('card', 'item', 'extra')},
        'table': {f'{k}:{r}': v for (k, r), v in sorted(c.items())},
        'sent': len(sent), 'sent_pct': round(100 * len(sent) / n, 1) if n else 0,
        'expert': sum(1 for u in sent if u.needs == 'expert'),
        'recheck': sum(1 for u in sent if u.needs == 'recheck'),
        'expert_pct': round(100 * sum(1 for u in sent if u.needs == 'expert') / n, 1) if n else 0,
        'extra_by_sub': dict(Counter(u.sub for u in units if u.kind == 'extra')),
    }
