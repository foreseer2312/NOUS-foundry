"""專家仲裁：把送專家的項目做成決策卡（30 秒看完、選一個），回覆寫回 Git，並觸發重驗。

- build：產生 decide/<館>.html。靜態頁，不需要伺服器；每張卡按「開始看」才計時（量真人審一張卡要多久）。
- import_reply：讀回覆 JSON，寫回 decisions.yaml、記下秒數到 data/metrics/human_time.jsonl，
  回傳要重驗的內容（決策卡蓋到的路徑＋相關事實卡的下游）。
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from . import yamlio
from .deps import impact
from .model import ROOT, Hall
from .triage import Unit, covers


def pending(h: Hall) -> list[dict]:
    return [d for d in h.decisions if d.get('status') == 'pending']


def _impact_line(h: Hall, d: dict, units: list[Unit] | None) -> str:
    if not units:
        return ''
    hit = [u for u in units if u.decision == d['id']]
    items = sum(1 for u in hit if u.kind == 'item')
    others = len(hit) - items
    parts = []
    if items:
        parts.append(f'{items} 題')
    if others:
        parts.append(f'{others} 個其他項目（卡片、教學值、段落）')
    return '這張卡決定前，' + '、'.join(parts) + '暫停放行。' if parts else ''


def cards_for_page(h: Hall, units: list[Unit] | None = None) -> list[dict]:
    out = []
    for d in pending(h):
        c = {k: d.get(k) for k in ('id', 'to', 'title', 'brief', 'options', 'recommend', 'kind')}
        c['impact'] = _impact_line(h, d, units)
        if d.get('kind') == 'sample':
            segs = []
            for path in d.get('sample', []):
                s = next((s for s in reversed(h.segments) if s.path == path), None)
                if s:
                    segs.append({'path': path, 'text': s.text})
            c['segments'] = segs
        out.append(c)
    return out


def build(h: Hall, out_dir: Path, units: list[Unit] | None = None, today: str = '') -> Path | None:
    cards = cards_for_page(h, units)
    if not cards:
        return None
    env = Environment(loader=FileSystemLoader(ROOT / 'templates'), autoescape=select_autoescape(['html', 'j2']))
    html = env.get_template('decide.html.j2').render(hall=h, pending=cards, today=today or dt.date.today().isoformat())
    out_dir.mkdir(parents=True, exist_ok=True)
    p = out_dir / f'{h.key}.html'
    p.write_text(html, encoding='utf-8')
    return p


def import_reply(h: Hall, reply: dict, root: Path = ROOT) -> dict:
    """把回覆寫回 decisions.yaml。回傳 {'decided': [...], 'reverify': [片段 uid...], 'skipped': [...]}。"""
    if reply.get('hall') != h.key:
        raise ValueError(f'回覆是給 {reply.get("hall")} 的，不是 {h.key}')
    path = h.root / 'decisions.yaml'
    decisions = yamlio.read(path, [])
    by_id = {d['id']: d for d in decisions}
    done, skipped, reverify = [], [], set()
    metrics = root / 'data' / 'metrics' / 'human_time.jsonl'
    metrics.parent.mkdir(parents=True, exist_ok=True)
    for r in reply.get('replies', []):
        d = by_id.get(r.get('id'))
        if not d or d.get('status') != 'pending':
            skipped.append(r.get('id'))
            continue
        keys = {o['key'] for o in d.get('options', [])}
        if d.get('kind') == 'sample':
            picks = r.get('picks') or {}
            if set(picks) != set(d.get('sample', [])) or not set(picks.values()) <= keys:
                skipped.append(d['id'])
                continue
            d['decided'] = {'picks': picks}
        else:
            if str(r.get('choice')) not in keys:
                skipped.append(d['id'])
                continue
            d['decided'] = {'choice': str(r['choice'])}
        d['status'] = 'decided'
        d['decided'].update({'by': r.get('by') or '（沒填）', 'at': r.get('at', '')[:10], 'seconds': r.get('seconds'),
                             'note': r.get('note', '')})
        with metrics.open('a', encoding='utf-8') as f:
            f.write(json.dumps({'hall': h.key, 'id': d['id'], 'kind': d.get('kind', 'choice'), 'seconds': r.get('seconds'),
                                'by': d['decided']['by'], 'at': d['decided']['at']}, ensure_ascii=False) + '\n')
        done.append(d['id'])
        # 重驗：蓋到的路徑＋相關卡的下游
        for s in h.segments:
            if any(covers(c, s.path) for c in d.get('covers', [])):
                reverify.add(s.uid)
        for cid in d.get('cards', []):
            if cid in h.cards:
                im = impact(h, cid)
                reverify.update(s.uid for s in im['explicit'])
    yamlio.write(path, decisions)
    return {'decided': done, 'skipped': skipped, 'reverify': sorted(reverify)}


def human_time(root: Path = ROOT) -> dict:
    p = root / 'data' / 'metrics' / 'human_time.jsonl'
    rows = [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()] if p.exists() else []
    secs = [r['seconds'] for r in rows if isinstance(r.get('seconds'), (int, float))]
    return {'n': len(secs), 'median': sorted(secs)[len(secs) // 2] if secs else None, 'total': sum(secs), 'rows': rows}
