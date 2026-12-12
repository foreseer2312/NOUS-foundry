"""定期更新：依保存期限排出該重查的卡，產生搜尋清單，監測 arXiv，每月開一張待辦。

- 長 36 個月／中 12 個月／短 3 個月（研究規範第 4 節）
- 短期卡重查只看最近一季，而且要連對手一起查（E-SEMI-10）
- 卡片到期、arXiv 有新論文對到卡的關鍵詞 → 列進每月待辦；要改內容就開變更單
"""
from __future__ import annotations

import datetime as dt
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

from .deps import impact
from .model import SHELVES, Card, Hall


def _ym(s) -> tuple[int, int] | None:
    m = re.match(r'(\d{4})-(\d{1,2})', str(s or ''))
    return (int(m.group(1)), int(m.group(2))) if m else None


def _add(ym: tuple[int, int], months: int) -> tuple[int, int]:
    t = ym[0] * 12 + ym[1] - 1 + months
    return t // 12, t % 12 + 1


def due_month(c: Card) -> tuple[int, int] | None:
    """下次查核月份：卡上寫的，或快照日加保存期限。"""
    return _ym(c.next_check) or (_add(_ym(c.snapshot_date), SHELVES.get(c.shelf, 12)) if _ym(c.snapshot_date) else None)


@dataclass
class Due:
    card: Card
    month: tuple[int, int] | None
    overdue: bool
    since: str                      # 搜尋從哪天之後
    queries: list[str] = field(default_factory=list)
    downstream: int = 0             # 下游要重驗的片段數

    @property
    def label(self) -> str:
        return f'{self.month[0]}-{self.month[1]:02d}' if self.month else '（沒有日期）'


def queries_for(c: Card, h: Hall, since: str) -> list[str]:
    """重查要搜的句子。短期卡連對手一起查（E-SEMI-10）。"""
    base = re.sub(r'[：:].*$', '', c.title)[:40]
    q = [f'{base} {"／".join(c.attribution) if c.attribution else ""} after:{since}'.replace('  ', ' ')]
    if c.url:
        q.append(f'重讀原始來源：{c.url}')
    if c.shelf == '短':
        for w in h.config.get('watch', []):
            if not c.attribution or w not in c.attribution:
                q.append(f'{w} {base} after:{since}')
    return q


def due(h: Hall, today: dt.date, horizon_months: int = 1) -> list[Due]:
    now = (today.year, today.month)
    limit = _add(now, horizon_months)
    out = []
    for c in h.cards.values():
        m = due_month(c)
        if m is not None and m > limit:
            continue
        if c.shelf == '短':
            q = _add(now, -3)
            since = f'{q[0]}-{q[1]:02d}-01'
        else:
            since = str(c.snapshot_date or '')[:10] or f'{now[0] - 1}-{now[1]:02d}-01'
        d = Due(c, m, m is None or m <= now, since, queries_for(c, h, since))
        d.downstream = len(impact(h, c.id)['explicit'])
        out.append(d)
    return sorted(out, key=lambda d: (d.month or (0, 0), d.card.id))


# ---------- arXiv 監測 ----------
ATOM = '{http://www.w3.org/2005/Atom}'


def parse_arxiv(xml_text: str) -> list[dict]:
    root = ET.fromstring(xml_text)
    out = []
    for e in root.findall(f'{ATOM}entry'):
        out.append({
            'id': (e.findtext(f'{ATOM}id') or '').strip(),
            'title': re.sub(r'\s+', ' ', e.findtext(f'{ATOM}title') or '').strip(),
            'published': (e.findtext(f'{ATOM}published') or '')[:10],
            'summary': re.sub(r'\s+', ' ', e.findtext(f'{ATOM}summary') or '').strip(),
        })
    return out


def fetch_arxiv(query: str, max_results: int = 25, timeout: int = 30) -> list[dict]:
    url = 'https://export.arxiv.org/api/query?' + urllib.parse.urlencode(
        {'search_query': query, 'sortBy': 'submittedDate', 'sortOrder': 'descending', 'max_results': max_results})
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'nous-foundry'}), timeout=timeout) as r:
        return parse_arxiv(r.read().decode('utf-8'))


def watch_arxiv(h: Hall, since: str, fetch=fetch_arxiv) -> list[dict]:
    """hall.yaml 的 arxiv 清單：每條查詢對到哪些卡。回傳 since 之後的新論文。"""
    hits = []
    for w in h.config.get('arxiv', []):
        try:
            papers = fetch(w['query'])
        except Exception as e:  # 網路不通時照樣產生待辦，註明沒查到
            hits.append({'query': w['query'], 'cards': w.get('cards', []), 'error': str(e)[:120]})
            continue
        for p in papers:
            if p['published'] >= since:
                hits.append({**p, 'query': w['query'], 'cards': w.get('cards', [])})
    return hits


def monthly_issue(h: Hall, today: dt.date, dues: list[Due], arxiv_hits: list[dict], open_changes: list,
                  pending_decisions: list[dict]) -> str:
    lines = [f'# {h.name}｜{today:%Y-%m} 定期更新待辦', '',
             f'產生於 {today.isoformat()}。到期的卡先重查（保存期限：長 36、中 12、短 3 個月）；'
             '要改內容請開變更單（`foundry change propose`），改完關卡會自動重跑。', '']
    lines += ['## 到期與即將到期的卡', '']
    if not dues:
        lines.append('這個月沒有到期的卡。')
    for d in dues:
        c = d.card
        flag = '沒有查核日，先補' if d.month is None else ('已到期' if d.overdue else '即將到期')
        when = flag if d.month is None else f'{d.label} {flag}'
        lines.append(f'- [ ] **{c.id}** {c.title}（{c.layer}／{c.type}／保存期限{c.shelf}，{when}；下游 {d.downstream} 段）')
        for q in d.queries:
            lines.append(f'  - 搜尋：`{q}`')
    lines += ['', '## arXiv 新論文（對到卡的關鍵詞）', '']
    if not h.config.get('arxiv'):
        lines.append('這一館還沒有設定 arXiv 監測（hall.yaml 的 arxiv）。')
    elif not arxiv_hits:
        lines.append('沒有新論文。')
    for a in arxiv_hits:
        if 'error' in a:
            lines.append(f'- 查詢 `{a["query"]}` 沒有查成：{a["error"]}')
        else:
            lines.append(f'- [ ] {a["published"]} [{a["title"]}]({a["id"]})：可能影響 {"、".join(a["cards"]) or "（未指定）"}')
    lines += ['', '## 還開著的變更單', '']
    lines += [f'- {c.id}：{c.data.get("reason", "")}（{c.status}）' for c in open_changes] or ['沒有。']
    lines += ['', '## 等專家決定的決策卡', '']
    lines += [f'- {d["id"]}（給 {d.get("to", "")}）：{d.get("title", "")}' for d in pending_decisions] or ['沒有。']
    return '\n'.join(lines) + '\n'
