"""專家仲裁：把送專家的項目做成決策卡（30 秒看完、選一個），回覆寫回 Git，並觸發重驗。

- 作答頁：和判準卡共用，由 foundry/expert.py 產生（foundry expert build decide-<館>）。
- import_reply：讀回覆 JSON，寫回 decisions.yaml、記下秒數到 data/metrics/human_time.jsonl，
  回傳要重驗的內容（決策卡蓋到的路徑＋相關事實卡的下游）。
"""
from __future__ import annotations

import json
from pathlib import Path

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
        if r.get('tier') and r['tier'] != 'expert':     # 模擬專家、內部的決定是暫定的，MVP 時交外部專家複核
            d['decided']['tier'] = r['tier']
        if r.get('time', True):                          # 模擬專家的秒數不記
            with metrics.open('a', encoding='utf-8') as f:
                f.write(json.dumps({'hall': h.key, 'id': d['id'], 'kind': d.get('kind', 'choice'), 'seconds': r.get('seconds'),
                                    'by': d['decided']['by'], 'at': d['decided']['at'],
                                    **({'tier': r['tier']} if r.get('tier') else {})}, ensure_ascii=False) + '\n')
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
