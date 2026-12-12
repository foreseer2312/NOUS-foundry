"""必過關卡：每次改動都跑。有 block 就不能合併、不能發布。"""
from __future__ import annotations

import datetime as dt
from collections import Counter
from dataclasses import dataclass, field

from .checks import Finding, content, compute, intake, premise
from .model import Hall, load_config, load_rules


def today() -> dt.date:
    t = load_config().get('today')
    return dt.date.fromisoformat(str(t)) if t else dt.date.today()


@dataclass
class HallResult:
    hall: Hall
    findings: list[Finding] = field(default_factory=list)
    stats: dict = field(default_factory=dict)

    @property
    def blocks(self) -> list[Finding]:
        return [f for f in self.findings if f.level == 'block']

    def count(self, level: str | None = None) -> Counter:
        return Counter(f.code for f in self.findings if level is None or f.level == level)


def run_hall(h: Hall, rules: dict | None = None) -> HallResult:
    rules = rules or load_rules('research')
    r = HallResult(h)
    r.findings += intake.run(h, today())
    r.findings += content.run(h, rules)
    inl, s1 = compute.inline_checks(h)
    frm, s2 = compute.formula_checks(h)
    r.findings += inl + frm + compute.spec_checks(h) + premise.run(h)
    r.stats = {'cards': len(h.cards), 'segments': len(h.segments), 'items': len(h.items),
               'items_by_page': dict(Counter(i.page for i in h.items)),
               'inline': s1, 'formulas': s2, 'teaching': len(h.teaching)}
    return r
