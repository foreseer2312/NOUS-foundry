"""教學值的前提檢查（P0、P1）。

試跑裡程式抓不到、流程才抓到的錯：u3 每條線帶進混合室 0.5 μW，算式全對，但比公開量測高 20 到 40 倍。
做法：每個教學值都要登記參考範圍（出處＋數字），程式比數量級；沒有參考範圍的一律送審。
錯一次，多一條檢查——這一條就是從那次錯誤長出來的。
"""
from __future__ import annotations

import re

from . import Finding
from .. import calc
from ..model import Hall, load_rules

RULE = 'R-teaching-ratio'   # 專家用判準卡（找門檻＋確認規則）校準出的教學數值規則，見 rules/calibrated.yaml
DEFAULT_RATIO = 10           # 還沒校準前的預設門檻


def ratio_outside(v: float, lo: float, hi: float) -> float:
    if lo <= v <= hi:
        return 1.0
    return v / hi if v > hi else lo / v


def reason_factor(t: dict) -> float | None:
    """教學值的放大理由，用程式算出它造得出幾倍（reason_check.calc：只含數字的算式）。算不出來就是 None。"""
    import sympy as sp
    c = (t.get('reason_check') or {}).get('calc')
    if not c:
        return None
    try:
        v = float(sp.sympify(c))
    except Exception:  # noqa: BLE001
        return None
    return v if v > 0 else None


def teaching_rule(h: Hall) -> dict:
    return (load_rules('calibrated', h.root.parent.parent) or {}).get(RULE) or {}


def run(h: Hall) -> list[Finding]:
    out = []
    rule = teaching_rule(h)
    default = rule.get('value') or DEFAULT_RATIO
    word = '暫定校準，等外部專家複核' if rule.get('status') == 'provisional' else '校準'   # 模擬專家或內部答的
    src = f'（{RULE}：{rule.get("by", "")} {rule.get("at", "")} {word}）' if rule.get('value') else '（預設門檻，還沒經專家校準）'
    for t in h.teaching:
        where = [s for s in h.segments if t.get('find') and re.search(t['find'], s.text)
                 and (not t.get('unit') or s.unit == t['unit'])]
        target = where[0].uid if where else f'teaching:{t["id"]}'
        n_where = len({s.uid for s in where})
        ref = t.get('reference')
        label = f'{t["id"]} {t["name"]}（{t.get("value", "")}；出現 {n_where} 處）'
        if not ref or 'min' not in ref:
            note = (ref or {}).get('note', '')
            rv = t.get('reviewed')
            extra = f'；{rv["by"]} {rv["date"]} 再查：{rv["verdict"]}' if rv else ''
            out.append(Finding('P0', 'info' if rv else 'warn', h.key, target, f'{label} 沒有數字的參考範圍{("：" + note) if note else ""}{extra}',
                               '教學值要登記參考範圍', text=where[0].text[:160] if where else ''))
            continue
        v = calc.Q_(t['value'])
        lo, hi = calc.Q_(ref['min']).to(v.units).magnitude, calc.Q_(ref['max']).to(v.units).magnitude
        r = ratio_outside(v.magnitude, lo, hi)
        limit = t.get('max_ratio', default)
        if r > limit:
            lo_r, hi_r = v.magnitude / hi, v.magnitude / lo
            msg = f'{label} 比公開量測（{ref["min"]}–{ref["max"]}，{ref["source"]}）高 {lo_r:.0f} 到 {hi_r:.0f} 倍，超過門檻 {limit:g} 倍{src}'
            # 規則：情境寫明放大的理由，而且專家說寫了理由就可以 → 放行（留紀錄）。
            # 規則要求重算時（calib-001/c2 的改寫），理由還要附 reason_check：程式算出理由造得出的倍數，扣掉後要回到門檻內
            chk = reason_factor(t) if rule.get('reason_needs_check') else None
            ok_reason = t.get('reason') and rule.get('with_reason') == '可以' and (
                not rule.get('reason_needs_check') or (chk is not None and r / chk <= limit))
            if ok_reason:
                extra = f'；程式重算理由造得出約 {chk:.0f} 倍，扣掉後差 {r / chk:.1f} 倍' if chk else ''
                out.append(Finding('P1', 'info', h.key, target, f'{msg}；情境已寫明理由「{t["reason"]}」{extra}，依專家校準的規則放行',
                                   cards=[ref['card']] if ref.get('card') else [], text=where[0].text[:160] if where else ''))
            elif t.get('reason') and rule.get('reason_needs_check'):
                why = ('理由沒附程式重算（reason_check）' if chk is None
                       else f'程式重算理由只造得出約 {chk:.1f} 倍，扣掉後還差 {r / chk:.1f} 倍')
                out.append(Finding('P1', 'warn', h.key, target, f'{msg}；{why}，前提要專家判斷',
                                   '前提錯（量子館 u3）', cards=[ref['card']] if ref.get('card') else [], text=where[0].text[:160] if where else ''))
            else:
                out.append(Finding('P1', 'warn', h.key, target, f'{msg}；算式對，前提要專家判斷' + ('' if t.get('reason') else '（情境沒寫放大的理由）'),
                                   '前提錯（量子館 u3）', cards=[ref['card']] if ref.get('card') else [], text=where[0].text[:160] if where else ''))
        elif r > 3:
            out.append(Finding('P1', 'info', h.key, target, f'{label} 和參考範圍差 {r:.1f} 倍', text=where[0].text[:160] if where else ''))
    return out
