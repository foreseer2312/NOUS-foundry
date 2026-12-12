"""入庫檢查：事實卡進 Git 之前必過。對應研究規範第 2 到 5 節與 E-SEMI-08。"""
from __future__ import annotations

import datetime as dt
import re

from . import Finding
from ..model import LAYERS, SHELVES, TYPES, Card, Hall
from ..sources import card_tiers

TERTIARY = ('維基', 'wikipedia', '市場研究', '市場報告', '第三級', '部落格', 'marketresearch.com', '新聞報導')


def _ym(s: str) -> tuple[int, int] | None:
    m = re.match(r'(\d{4})-(\d{1,2})', s or '')
    return (int(m.group(1)), int(m.group(2))) if m else None


def _add_months(ym: tuple[int, int], n: int) -> tuple[int, int]:
    y, m = ym
    t = y * 12 + (m - 1) + n
    return t // 12, t % 12 + 1


def check_card(c: Card, h: Hall, today: dt.date) -> list[Finding]:
    f: list[Finding] = []
    F = lambda code, level, msg, rule='', fixable=False: f.append(Finding(code, level, h.key, c.id, msg, rule, fixable, [c.id]))
    if not re.fullmatch(rf'F-{h.code}-\d{{4}}', c.id):
        F('I1', 'block', f'卡號要寫成 F-{h.code}-四位數', '研究規範 5')
    for k, allowed in (('layer', LAYERS), ('type', TYPES), ('shelf', tuple(SHELVES))):
        v = getattr(c, k)
        if v not in allowed:
            F('I1', 'block', f'{k}「{v}」不在 {"／".join(allowed)} 裡', '研究規範 1、3、4')
    if not c.title.strip():
        F('I1', 'block', '缺標題', '研究規範 5')
    if c.is_claim and not c.has_quote:
        ref = h.cards.get(c.quote_ref) if c.quote_ref else None
        if not (ref and ref.has_quote):
            F('I2', 'warn', f'{c.type}類的卡要有讀到的原句（現在：{c.quote or "空白"}）', 'E-SEMI-08')
    if c.is_claim and not c.attribution:
        F('I1', 'block', f'{c.type}類的卡要寫歸屬（誰說的、誰估的）', '研究規範 3')
    is_constant = any('定義值' in s or 'SI' in s for s in c.sources) or '定義值' in c.quote
    if not c.url and not is_constant:
        F('I3', 'warn' if c.layer != '原理' else 'info', '沒有來源網址，無法存快照、無法重查', '研究規範 2')
    if c.url and not c.snapshot_date:
        F('I3', 'info', '有網址但沒有快照日', '研究規範 3')
    nxt = _ym(c.next_check)
    base = _ym(c.snapshot_date) or (2026, 12)
    if not nxt:
        F('I4', 'warn', '沒有下次查核日', '研究規範 4', fixable=True)
    elif c.shelf in SHELVES:
        limit = _add_months(base, SHELVES[c.shelf] + (SHELVES[c.shelf] if '年' in c.title and c.shelf != '長' else 0))
        if nxt > limit:
            F('I4', 'warn', f'保存期限「{c.shelf}」最晚 {limit[0]}-{limit[1]:02d} 要重查，卡上寫 {c.next_check}', '研究規範 4')
    if len(c.sources) < 2 and not is_constant and c.layer != '原理':
        F('I5', 'info', '只有單一來源（研究規範要兩個獨立來源互相印證）', '研究規範 3.3')
    tiers = card_tiers(c)
    if tiers and min(tiers) == 3:
        F('I6', 'info', '來源都是第三級，只能當線索', '研究規範 2')
    return f


def run(h: Hall, today: dt.date) -> list[Finding]:
    out: list[Finding] = []
    for c in h.cards.values():
        out += check_card(c, h, today)
    return out
