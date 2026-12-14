"""變更單：所有對內容的修改都走變更單，改完自動重抽、重跑關卡。

格式和 artifact 的 edit_version 一樣（old 必須在頁面裡剛好出現一次），所以同一張變更單可以：
1. foundry change apply：改 Git 裡的原型頁面，重抽內容
2. 匯出成 edit_version 的 edits，由 agent 發布到線上的 artifact
"""
from __future__ import annotations

import datetime as dt
import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

from . import yamlio
from .model import ROOT, load_config


@dataclass
class Change:
    path: Path
    data: dict

    @property
    def id(self) -> str:
        return self.data['id']

    @property
    def status(self) -> str:
        return self.data.get('status', 'proposed')


def load_all(hall: str, root: Path = ROOT) -> list[Change]:
    d = root / 'changes' / hall
    return [Change(p, yamlio.read(p)) for p in sorted(d.glob('CR-*.yaml'))] if d.exists() else []


def next_id(hall: str, root: Path = ROOT) -> str:
    ids = [int(m.group(1)) for c in load_all(hall, root) if (m := re.match(r'CR-\w+-(\d+)', c.id))]
    code = {'semi': 'SEMI', 'quantum': 'QC'}.get(hall, hall.upper())
    return f'CR-{code}-{(max(ids) + 1) if ids else 1:04d}'


def propose(hall: str, page: str, edits: list[dict], reason: str, cards: list[str] = (), source: str = '',
            root: Path = ROOT, tier: str = '') -> Change:
    """開一張變更單（更新維護、錯誤回流、決策卡都從這裡進來）。
    tier：依模擬專家（sim）或內部（internal）的暫定結論開的單要記下來，MVP 時交外部專家複核。"""
    cid = next_id(hall, root)
    data = {'id': cid, 'hall': hall, 'page': page, 'status': 'proposed', 'opened': dt.date.today().isoformat(),
            'reason': reason, 'source': source, 'cards': list(cards), 'edits': edits}
    if tier:
        data['tier'] = tier
    p = root / 'changes' / hall / f'{cid}.yaml'
    yamlio.write(p, data)
    return Change(p, data)


def apply_edits(html: str, edits: list[dict]) -> str:
    for i, e in enumerate(edits):
        n = html.count(e['old'])
        if n != 1:
            raise ValueError(f'第 {i + 1} 處修改：原文在頁面裡出現 {n} 次（要剛好 1 次）：{e["old"][:40]}')
        html = html.replace(e['old'], e['new'])
    return html


def apply(c: Change, root: Path = ROOT, reextract: bool = True) -> dict:
    """套用到 Git 裡的原型頁面。任一處對不上就整張不套（和 edit_version 一樣）。"""
    if c.status not in ('proposed', 'approved'):
        raise ValueError(f'{c.id} 的狀態是 {c.status}，不能套用')
    cfg = load_config(root)
    spec = cfg['pages'][c.data['page']]
    src = root / spec['file']
    before = src.read_text(encoding='utf-8')
    after = apply_edits(before, c.data['edits'])
    src.write_text(after, encoding='utf-8')
    c.data.update({'status': 'applied', 'applied': dt.date.today().isoformat(),
                   'sha_before': hashlib.sha256(before.encode()).hexdigest()[:12],
                   'sha_after': hashlib.sha256(after.encode()).hexdigest()[:12]})
    yamlio.write(c.path, c.data)
    out = {'id': c.id, 'page': c.data['page'], 'edits': len(c.data['edits'])}
    if reextract:
        from .extract import extract_all
        out['extracted'] = extract_all(root, [c.data['page']])
    return out


def edit_version_payload(c: Change) -> dict:
    """給 agent 發布到 artifact 用：mcp edit_version 的 edits 參數。"""
    cfg = load_config()
    spec = cfg['pages'][c.data['page']]
    art = spec.get('artifact', '')
    slug, _, path = art.partition('#')
    payload = {'slug': slug, 'edits': [{'old_text': e['old'], 'new_text': e['new']} for e in c.data['edits']],
               'label': f'{c.id} {c.data.get("reason", "")[:30]}'}
    if path and path != 'index.html':
        payload['path'] = path
    return payload
