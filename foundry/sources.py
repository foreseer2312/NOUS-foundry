"""來源分級（研究規範第 2 節）：第一級原始、第二級可信轉述、第三級只能當線索。

卡片可以在 tiers 欄位直接寫每個來源的級數；沒寫時用這裡的規則猜，猜不到算第二級。
"""
from __future__ import annotations

import re

TIER1 = [
    r'新聞稿', r'官網', r'官方', r'論文', r'預印本', r'arXiv', r'doi\.org', r'Nature\b', r'Science\b', r'Physical Review',
    r'PRX', r'IEEE (?:Trans|J\.|Journal|IEDM|ISSCC|VLSI)', r'EPJ', r'規格書', r'規格表', r'財報', r'年報', r'法說會', r'標準',
    r'SI 定義', r'CODATA', r'NIST', r'諾貝爾獎官網', r'發表會', r'白皮書', r'技術文件', r'datasheet', r'公司部落格',
    r'(?:Google|IBM|Intel|TSMC|ASML|Samsung|Micron|Quantinuum|Microsoft|Apple)[^，、；]*(?:部落格|blog)',
    r'^[A-Z][A-Za-z\- ]+(?:等|et al\.?)[，,]', r'(?:Gidney|Ekerå)',
    # 期刊引用格式「卷, 頁 (年)」、會議論文、原著
    r'\b\d+(?:\(\d+\))?,\s*\d+[^，；]*\(\d{4}\)', r'Phys\. ?Rev', r'Proc\.', r'\bJ\. ', r'STOC', r'SPIE', r'Théorie|Recherches sur',
]
TIER3 = [r'維基', r'wikipedia', r'市場研究', r'市場報告', r'第三級', r'論壇', r'reddit', r'知乎', r'個人部落格', r'懶人包']
TIER2 = [r'報導', r'中央社', r'IEEE Spectrum', r'Spectrum', r"Tom's Hardware", r'AnandTech', r'科技新報', r'自由時報', r'聯合報',
         r'TechOrange', r'EE Times', r'Optica', r'OPN', r'Physics World', r'Quanta']


def tier(source: str) -> int:
    s = source or ''
    m = re.search(r'（第([一二三123])級）', s)
    if m:
        return {'一': 1, '二': 2, '三': 3}.get(m.group(1), int(m.group(1)) if m.group(1).isdigit() else 2)
    if any(re.search(p, s, re.I) for p in TIER3):
        return 3
    if any(re.search(p, s, re.I) for p in TIER1):
        return 1
    if any(re.search(p, s, re.I) for p in TIER2):
        return 2
    return 2


def card_tiers(card) -> list[int]:
    explicit = getattr(card, 'tiers', None) or []
    srcs = [s for s in card.sources if s and not s.startswith('本次未重查')]
    if explicit:
        return list(explicit)
    if not srcs and card.sources and card.sources[0].startswith('本次未重查') and 'SI' in card.sources[0]:
        return [1]   # SI 定義值
    return [tier(s) for s in srcs]


def independent_count(card) -> int:
    """獨立來源數：同一份新聞稿被各家轉述只算一個（來源字串裡寫了「轉述」「同日報導」的不另計）。"""
    srcs = [s for s in card.sources if s and not s.startswith('本次未重查')]
    if not srcs and card_tiers(card) == [1]:
        return 2   # 定義值不需要第二個來源
    n = 0
    for s in srcs:
        if re.search(r'轉述|同日報導|都轉述|引用同一', s):
            continue
        n += 1
    return max(n, 1 if srcs else 0)
