"""變更單：所有對內容的修改都走變更單，改完自動重抽、重跑關卡。

格式和 artifact 的 edit_version 一樣（old 必須剛好出現一次），所以同一張變更單可以：
1. foundry change apply：改 Git 裡的內容，重抽
2. 匯出成更新線上要用的資料，由 agent 送到線上的 artifact

V5（半導體館 fab_v4、量子館 qc_box）的內容正本是 halls/<館>/{cases,fab,modules}/*.yaml，網頁讀的是匯出檔：
變更單改正本（old 要是正本檔裡的原文，yaml 折行的地方不能跨行），套用時自動重新匯出，並記下哪些匯出檔變了。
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


def source_files(hall: str, root: Path = ROOT) -> list[Path]:
    """V5 的內容正本：案子檔、半導體館的題庫、學習模組。網頁讀的是從這些檔匯出的資料檔。"""
    return [p for sub in ('cases', 'fab', 'modules') for p in sorted((root / 'halls' / hall / sub).glob('*.yaml'))]


def _edit_sources(hall: str, edits: list[dict], root: Path) -> None:
    """每一處修改的原文，要在所有正本檔加起來剛好出現一次；任一處對不上就整張不套。"""
    text = {p: p.read_text(encoding='utf-8') for p in source_files(hall, root)}
    for i, e in enumerate(edits):
        hit = [p for p, t in text.items() for _ in range(t.count(e['old']))]
        if len(hit) != 1:
            raise ValueError(f'第 {i + 1} 處修改：原文在正本檔裡出現 {len(hit)} 次（要剛好 1 次）：{e["old"][:40]}')
        text[hit[0]] = text[hit[0]].replace(e['old'], e['new'])
    for p, t in text.items():
        if t != p.read_text(encoding='utf-8'):
            p.write_text(t, encoding='utf-8')


def _exports(hall: str, root: Path) -> dict[Path, str]:
    from . import cases, fab_mods, fab_src, fab_v6
    out = {p: t for h in cases.PAGE for p, t in cases.exports(h, root).items()}
    if (root / 'halls' / hall / 'fab').exists():
        out.update({**fab_src.files(hall, root), **fab_mods.files(hall, root), **fab_v6.files(root)})
    return out


def _rebuild(hall: str, root: Path) -> list[str]:
    """重新匯出網頁讀的資料檔，回傳有變的檔（相對 repo 根目錄）。"""
    from . import cases, fab_mods, fab_src, fab_v6
    before = {p: p.read_text(encoding='utf-8') if p.exists() else None for p in _exports(hall, root)}
    cases.build(root)
    if (root / 'halls' / hall / 'fab').exists():
        fab_src.build(hall, root), fab_mods.build(hall, root), fab_v6.build(root)
    return sorted(str(p.relative_to(root)) for p, t in before.items() if p.read_text(encoding='utf-8') != t)


def _sha(texts) -> str:
    return hashlib.sha256(''.join(texts).encode()).hexdigest()[:12]


def apply(c: Change, root: Path = ROOT, reextract: bool = True) -> dict:
    """套用。舊式頁面（單一個 html）改頁面檔；V5（kind 是 stations 或 cases）改正本檔，再重新匯出網頁讀的資料檔。
    任一處對不上就整張不套（和 edit_version 一樣）。"""
    if c.status not in ('proposed', 'approved'):
        raise ValueError(f'{c.id} 的狀態是 {c.status}，不能套用')
    cfg = load_config(root)
    spec = cfg['pages'][c.data['page']]
    if spec.get('retired'):
        raise ValueError(f'{c.data["page"]} 已經退出把關，不再改它；要改請對 V5 的頁面開單')
    v5 = spec.get('kind') in ('stations', 'cases')
    hall = c.data['hall']
    if v5:
        before = [p.read_text(encoding='utf-8') for p in source_files(hall, root)]
        _edit_sources(hall, c.data['edits'], root)
        after = [p.read_text(encoding='utf-8') for p in source_files(hall, root)]
        c.data['files'] = _rebuild(hall, root)
    else:
        src = root / spec['file']
        before = [src.read_text(encoding='utf-8')]
        after = [apply_edits(before[0], c.data['edits'])]
        src.write_text(after[0], encoding='utf-8')
    c.data.update({'status': 'applied', 'applied': dt.date.today().isoformat(), 'sha_before': _sha(before), 'sha_after': _sha(after)})
    yamlio.write(c.path, c.data)
    out = {'id': c.id, 'page': c.data['page'], 'edits': len(c.data['edits'])}
    if v5:
        out['files'] = c.data['files']
    if reextract:
        from .extract import extract_all
        out['extracted'] = extract_all(root, [c.data['page']])
    return out


def edit_version_payload(c: Change, root: Path = ROOT) -> dict:
    """給 agent 更新線上用。舊式頁面：mcp edit_version 的 edits。V5：要送上去的檔（publish_files，路徑相對線上作品的根）。"""
    cfg = load_config(root)
    spec = cfg['pages'][c.data['page']]
    label = f'{c.id} {c.data.get("reason", "")[:30]}'
    if spec.get('kind') in ('stations', 'cases'):
        fab = cfg['fab']
        return {'slug': fab['artifact'], 'label': label,
                'files': [f[len(fab['root']) + 1:] for f in c.data.get('files') or [] if f.startswith(fab['root'] + '/')]}
    art = spec.get('artifact', '')
    slug, _, path = art.partition('#')
    payload = {'slug': slug, 'edits': [{'old_text': e['old'], 'new_text': e['new']} for e in c.data['edits']], 'label': label}
    if path and path != 'index.html':
        payload['path'] = path
    return payload
