"""產線報告：把關卡、分流、決策卡、到期與版本放在一頁（CI 每次都產生，存成 dist/report.html 與 summary.json）。"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from . import decide, freshness, release, triage
from .checks import CODES
from .gate import run_hall, today
from .model import ROOT, all_halls, load_config


def collect() -> dict:
    t = today()
    halls = []
    for h in all_halls():
        r = run_hall(h)
        units = triage.run(h, r)
        halls.append({
            'key': h.key, 'name': h.name, 'stats': r.stats,
            'n_items': len(triage.primary_items(h)),
            'gate': {lvl: sum(r.count(lvl).values()) for lvl in ('block', 'warn', 'info')},
            'by_code': dict(Counter(f.code for f in r.findings if f.level in ('block', 'warn'))),
            'triage': triage.summary(units),
            'pending': [d for d in h.decisions if d.get('status') == 'pending'],
            'due': freshness.due(h, t, 3),
            'warns': [f for f in r.findings if f.level in ('block', 'warn') and '@v' not in f.target],
            'release': release.current(h), 'frozen': len(release.frozen_items(h)),
        })
    trial = ''
    p = ROOT / 'data' / 'sheets' / 'quantum_triage_stats.json'
    if p.exists():
        rows = {r[0]: r[1:] for r in json.loads(p.read_text(encoding='utf-8'))['values'] if r}
        trial = (f'{rows.get("檢查單位", [""])[0]} 個單位，送審 {rows.get("第 2 步送審合計", ["", ""])[0]}'
                 f'（{rows.get("第 2 步送審合計", ["", ""])[1]}），A3 再查後仍要真人的 {rows.get("第 3 步 A3 再查後，仍要真人的", [""])[0]}。')
    return {'today': t.isoformat(), 'halls': halls, 'trial': trial, 'human': decide.human_time(),
            'pages': list(load_config()['pages'])}


def build(out: Path) -> Path:
    data = collect()
    used = {c for h in data['halls'] for c in h['by_code']}
    env = Environment(loader=FileSystemLoader(ROOT / 'templates'), autoescape=select_autoescape(['html', 'j2']))
    html = env.get_template('report.html.j2').render(
        **data, codes=CODES, used_codes=used, any_pending=any(h['pending'] for h in data['halls']))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding='utf-8')
    summary = {'today': data['today'], 'halls': {h['key']: {'gate': h['gate'], 'triage': h['triage'], 'stats': h['stats'],
                                                             'pending': [d['id'] for d in h['pending']],
                                                             'due': [d.card.id for d in h['due']]} for h in data['halls']}}
    (out.parent / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding='utf-8')
    return out
