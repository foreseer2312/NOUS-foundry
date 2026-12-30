"""資料模型：館、事實卡、內容片段、題目、參數組，以及從 repo 讀進來的方法。"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from foundry import yamlio

ROOT = Path(__file__).resolve().parent.parent
LAYERS = ('原理', '現況', '前沿')
TYPES = ('事實', '推估', '宣稱')
SHELVES = {'長': 36, '中': 12, '短': 3}  # 月數，見研究規範第 4 節


@dataclass
class Card:
    id: str
    title: str
    layer: str
    type: str
    shelf: str
    history: bool = False
    attribution: list[str] = field(default_factory=list)
    next_check: str = ''
    numbers: list[float] = field(default_factory=list)
    forbidden: list[str] = field(default_factory=list)
    quote: str = ''
    quote_ref: str = ''
    url: str = ''
    snapshot_date: str = ''
    sources: list[str] = field(default_factory=list)
    notes: str = ''
    verdict: str = ''
    used_in: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    watch: list[str] = field(default_factory=list)
    path: Path | None = None

    @property
    def is_claim(self) -> bool:
        return self.type in ('宣稱', '推估')

    @property
    def has_quote(self) -> bool:
        q = self.quote.strip()
        return bool(q) and not q.startswith('（')

    @classmethod
    def load(cls, p: Path) -> 'Card':
        d = yamlio.load(p.read_text(encoding='utf-8'))
        d = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        for k in ('next_check', 'snapshot_date'):
            if k in d and d[k] is not None:
                d[k] = str(d[k])
        c = cls(**d)
        c.path = p
        return c


def kind_of(path: str) -> str:
    """由內容路徑判斷片段的種類（兩館同一套骨架）。"""
    p = re.sub(r'@v\d+$', '', path)
    rest = p.split('.', 1)[1] if '.' in p else ''
    if re.match(r'g\d+', p):
        return 'daily'
    if rest.startswith('v4.') or p.startswith(('p4.', 'qc.')):   # V4 的工作站與序章、量子館的箱子故事
        k = re.sub(r'\[\d+\]$', '', rest.split('.')[2]) if re.match(r'v4\.\d{4}\.', rest) else rest.replace('v4.', '', 1)
        if k.startswith('wall.') and not k.startswith('wall.item'):
            return 'challenge'
        return {'proof': 'proof', 'case': 'case', 'chal': 'challenge'}.get(k.split('.')[0], 'lesson')
    table = [
        (r'^role\.', 'work'), (r'^field$', 'field'), (r'^research$', 'research'),
        (r'^frontier\.hero', 'bio'), (r'^frontier\.(hook|name|intro|why)', 'challenge'),
        (r'^frontier\.', 'drill'),   # 極限挑戰的演算步驟、提示、挖空：是計算，不是事實陳述
        (r'^proof\[\d+\]', 'proof'), (r'^case\.', 'case'),
        (r'^(see|num|dec|fix|summary|close)', 'lesson'), (r'^(guess|start)', 'warmup'),
    ]
    for pat, k in table:
        if re.match(pat, rest):
            return k
    return 'meta'


def unit_of(path: str) -> str:
    m = re.match(r'(u\d+|g\d+)', path)
    return m.group(1) if m else ''


@dataclass
class Segment:
    path: str
    text: str
    page: str
    hall: str
    seen: str = ''      # 作答前學生看到的字（挖空處是 ⬚）；沒有挖空就是空字串

    @property
    def unit(self) -> str:
        return unit_of(self.path)

    @property
    def kind(self) -> str:
        return kind_of(self.path)

    @property
    def scored(self) -> bool:
        return self.kind == 'proof'

    @property
    def uid(self) -> str:
        return f'{self.page}:{self.path}'


@dataclass
class Item:
    path: str
    type: str
    stem: str
    options: list[str]
    answer: object
    page: str
    hall: str
    unit_label: str = ''
    why: str = ''
    sci: bool = False          # 數值題用「□ × 10^□」兩格輸入
    tol: float | None = None   # 另設的容許誤差（None＝頁面預設）
    more: dict = field(default_factory=dict)   # V4：數值＋判斷的 choice、選項＋理由的 reasons 與 reason

    @property
    def unit(self) -> str:
        return unit_of(self.path)

    @property
    def kind(self) -> str:
        return kind_of(self.path)

    @property
    def scored(self) -> bool:
        return self.kind == 'proof'

    @property
    def uid(self) -> str:
        return f'{self.page}:{self.path}'


@dataclass
class Hall:
    key: str
    code: str
    name: str
    root: Path
    config: dict
    cards: dict[str, Card] = field(default_factory=dict)
    segments: list[Segment] = field(default_factory=list)
    items: list[Item] = field(default_factory=list)
    params: list[dict] = field(default_factory=list)
    teaching: list[dict] = field(default_factory=list)
    formulas: list[dict] = field(default_factory=list)
    decisions: list[dict] = field(default_factory=list)
    pages: dict[str, dict] = field(default_factory=dict)

    def params_for(self, unit: str) -> list[dict]:
        return [p for p in self.params if p['unit'] == unit]


def _yaml(p: Path, default):
    return yamlio.load(p.read_text(encoding='utf-8')) if p.exists() else default


def load_hall(key: str, root: Path = ROOT, retired: bool = False) -> Hall:
    """retired=True：連退出把關的頁面（foundry.yaml 的 retired）一起讀，查舊內容時用。"""
    hroot = root / 'halls' / key
    out = set() if retired else {k for k, v in (load_config(root).get('pages') or {}).items() if v.get('retired')}
    cfg = _yaml(hroot / 'hall.yaml', {})
    h = Hall(key=key, code=cfg.get('code', key.upper()), name=cfg.get('name', key), root=hroot, config=cfg)
    for p in sorted((hroot / 'cards').glob('*.yaml')):
        c = Card.load(p)
        h.cards[c.id] = c
    for p in sorted((hroot / 'content').glob('*.json')):
        d = json.loads(p.read_text(encoding='utf-8'))
        page = d['page']
        if page in out:
            continue
        h.pages[page] = {k: v for k, v in d.items() if k not in ('segments', 'items', 'params')}
        h.segments += [Segment(s['path'], s['text'], page, key, s.get('seen', '')) for s in d['segments']]
        h.items += [Item(i['path'], i.get('type', ''), i.get('stem', ''), i.get('options', []), i.get('answer'),
                         page, key, i.get('unit', ''), i.get('why', ''), bool(i.get('sci')), i.get('tol'), i.get('more') or {}) for i in d['items']]
        h.params += [dict(p, page=page) for p in d.get('params', [])]
    h.teaching = _yaml(hroot / 'teaching.yaml', []) or []
    h.formulas = _yaml(hroot / 'formulas.yaml', []) or []
    h.decisions = _yaml(hroot / 'decisions.yaml', []) or []
    return h


def load_config(root: Path = ROOT) -> dict:
    return _yaml(root / 'foundry.yaml', {})


def load_rules(name: str, root: Path = ROOT):
    return _yaml(root / 'rules' / f'{name}.yaml', {})


def all_halls(root: Path = ROOT) -> list[Hall]:
    return [load_hall(k, root) for k in load_config(root).get('halls', [])]
