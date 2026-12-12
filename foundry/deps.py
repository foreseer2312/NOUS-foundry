"""依賴追蹤：哪段內容用到哪張卡；卡一改，找出下游全部重驗。

兩種連結：
- 明示：卡片的 used_in 寫了路徑前綴（u3.case、u1.frontier、g24…），由人或 agent 填
- 反查：卡片的數字或關鍵詞出現在內容裡（試跑的「自動反查」），用來補漏，也用來檢查明示的連結有沒有過時
"""
from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass

from .model import Card, Hall, Segment
from .text import numbers, close


def _matches(path: str, prefix: str) -> bool:
    if prefix == '*':
        return True
    p = re.sub(r'@v\d+$', '', path)
    return p == prefix or p.startswith(prefix + '.') or p.startswith(prefix + '[')


def explicit_links(h: Hall) -> dict[str, list[str]]:
    """片段 uid → 卡號（依 used_in）。"""
    links: dict[str, list[str]] = defaultdict(list)
    for c in h.cards.values():
        for pre in c.used_in:
            for s in h.segments:
                if _matches(s.path, pre):
                    links[s.uid].append(c.id)
    return links


def signature_numbers(c: Card) -> list[float]:
    """拿來反查的數字：去掉年份與 12 以下的整數（太常見）。"""
    out = []
    for n in c.numbers:
        if isinstance(n, (int, float)) and not (float(n).is_integer() and (abs(n) <= 12 or 1600 <= n <= 2100)):
            out.append(float(n))
    return out


@dataclass
class Hit:
    card: str
    segment: Segment
    why: str


def discover(h: Hall, card: Card) -> list[Hit]:
    """反查：卡片的特徵數字（帶單位或至少三位有效數字）或關鍵詞出現在哪些片段。"""
    sig = signature_numbers(card)
    hits = []
    for s in h.segments:
        reason = ''
        for kw in card.keywords:
            if kw and kw in s.text:
                reason = f'關鍵詞「{kw}」'
                break
        if not reason and sig:
            for n in numbers(s.text):
                if n.decimals >= 99:
                    continue
                if any(close(v, n, rel=0.0) and (n.decimals > 0 or v >= 100) for v in sig):
                    reason = f'數字 {n.text}'
                    break
        if reason:
            hits.append(Hit(card.id, s, reason))
    return hits


def impact(h: Hall, card_id: str) -> dict:
    """改一張卡時，下游要重驗的內容：明示連結＋參數組＋反查結果，依頁面與單元分組。"""
    card = h.cards[card_id]
    ex = explicit_links(h)
    explicit = [s for s in h.segments if card_id in ex.get(s.uid, [])]
    # 卡片餵給參數組（u3.sets）：這個單元所有由參數算出來的段落與題目都要重驗
    param_units = {p.split('.')[0] for p in card.used_in if re.fullmatch(r'u\d+\.sets', p)}
    seen = {s.uid for s in explicit}
    explicit += [s for s in h.segments if s.unit in param_units and s.uid not in seen
                 and s.kind in ('lesson', 'proof', 'case', 'drill')]
    ex_uids = {s.uid for s in explicit}
    extra = [x for x in discover(h, card) if x.segment.uid not in ex_uids]
    items = [i for i in h.items if any(_matches(i.path, p) for p in card.used_in) or i.unit in param_units]
    groups: dict[str, int] = defaultdict(int)
    for s in explicit + [x.segment for x in extra]:
        groups[f'{s.page} {s.unit or "-"}'] += 1
    return {'card': card_id, 'title': card.title, 'explicit': explicit, 'discovered_only': extra,
            'items': items, 'by_unit': dict(sorted(groups.items()))}
