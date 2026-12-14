"""專家仲裁：把送專家的項目做成決策卡（30 秒看完、選一個），回覆寫回 Git，並觸發重驗。

- 作答頁：和判準卡共用，由 foundry/expert.py 產生（foundry expert build decide-<館>）。
- import_reply：讀回覆 JSON，寫回 decisions.yaml、記下秒數到 data/metrics/human_time.jsonl，
  回傳要重驗的內容（決策卡蓋到的路徑＋相關事實卡的下游）。
"""
from __future__ import annotations

import json
import re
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
    save(path, decisions, done)
    return {'decided': done, 'skipped': skipped, 'reverify': sorted(reverify)}


STATE_KEYS = ('decided', 'provisional')


def save(path: Path, decisions: list[dict], ids) -> None:
    """只改動到的卡：換掉它的 status 那一行，決定接在下面；其他卡、人寫的註解與格式都不動。
    改完讀回來和要寫的內容對不上（例如格式太特別），才整份重寫。"""
    ids = list(ids)
    if not ids:
        return
    text = path.read_text(encoding='utf-8') if path.exists() else ''
    if text and not text.endswith('\n'):
        text += '\n'
    by_id = {d['id']: d for d in decisions}
    ok = True
    for i in ids:
        d = by_id[i]
        m = re.search(rf'^- id: {re.escape(str(i))}[ \t]*\n(?:(?!- )[^\n]*\n)*', text, re.M)
        if not m:
            ok = False
            break
        body = re.sub(r'^  (?:decided|provisional):.*\n(?:    [^\n]*\n)*', '', m.group(0), flags=re.M)
        state = {k: d[k] for k in STATE_KEYS if k in d}
        extra = ''.join(f'  {line}\n' for line in yamlio.dump(state).splitlines()) if state else ''
        body, n = re.subn(r'^  status: .*\n', lambda _: f'  status: {d.get("status")}\n' + extra, body, count=1, flags=re.M)
        if not n:
            ok = False
            break
        text = text[:m.start()] + body + text[m.end():]
    if ok and yamlio.load(text) == decisions:
        path.write_text(text, encoding='utf-8')
    else:
        yamlio.write(path, decisions)


def human_time(root: Path = ROOT) -> dict:
    p = root / 'data' / 'metrics' / 'human_time.jsonl'
    rows = [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()] if p.exists() else []
    secs = [r['seconds'] for r in rows if isinstance(r.get('seconds'), (int, float))]
    return {'n': len(secs), 'median': sorted(secs)[len(secs) // 2] if secs else None, 'total': sum(secs), 'rows': rows}
