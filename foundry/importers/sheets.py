"""把 Google 試算表「事實卡」分頁（Sheets API values.get 的 JSON）轉成一卡一檔的 YAML。

試算表是人工作業期的正本；搬進 Git 之後，YAML 才是正本，試算表只當匯入來源。
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

HEADER = {
    '卡號': 'id', '標題': 'title', '層': 'layer', '類型': 'type', '歸屬': 'attribution', '保存期限': 'shelf',
    '下次查核': 'next_check', '數字（機器比對用）': 'numbers', '用在（人工填）': 'used_in', '用在': 'used_in',
    '禁用寫法': 'forbidden', '原句': 'quote', '網址': 'url', '快照日': 'snapshot_date', '來源': 'sources',
    '備註與建議寫法': 'notes', '判斷': 'verdict',
}
SPLIT = re.compile(r'[；;、，,／/]\s*')

# 半導體館的「用在」是人寫的描述，轉成內容路徑
PLACE_WORDS = [
    ('極限挑戰', 'frontier'), ('研究現場', 'research'), ('做判斷表格', 'dec'), ('產業現場', 'field'),
    ('人物介紹', 'frontier.hero'), ('隔天驗收', 'proof'), ('案例', 'case'),
]


def _num(s: str):
    s = s.strip().replace(',', '')
    try:
        v = float(s)
        return int(v) if v.is_integer() else v
    except ValueError:
        return None


def parse_used_in(text: str, aliases: dict[str, str]) -> tuple[list[str], str]:
    """回傳（路徑前綴清單, 沒能轉換的原文）。"""
    if not text:
        return [], ''
    out, left = [], []
    for part in re.split(r'[；;]', text):
        part = part.strip()
        units = re.findall(r'\b(u\d)\b', part)
        paths = re.findall(r'\b((?:u\d|g\d+)(?:\.[\w\[\]]+)*)', part)
        if paths and all(re.fullmatch(r'(?:u\d|g\d+)(?:\.[\w\[\]]+)*', p) for p in SPLIT.split(part) if p):
            out += paths
            continue
        hit = False
        for word, key in PLACE_WORDS:
            if word in part and units:
                out += [f'{u}.{key}' for u in units]
                hit = True
        if '全單元' in part and units:
            out += units[:1]; hit = True
        rest_units = re.findall(r'\bu\d\b', part)
        if not hit and rest_units and re.search(r'熱膨脹|單元', part):
            out += rest_units[-1:]; hit = True
        if '各單元' in part:
            out.append('*'); hit = True
        for name, target in aliases.items():
            if name in part:
                out.append(target); hit = True
        gs = re.findall(r'\bg\d+\b', part)
        if gs:
            out += gs; hit = True
        if not hit:
            left.append(part)
    seen, uniq = set(), []
    for p in out:
        if p not in seen:
            seen.add(p); uniq.append(p)
    return uniq, '；'.join(left)


def row_to_card(row: dict, aliases: dict[str, str]) -> dict:
    layer_raw = row.get('layer', '')
    m = re.match(r'(原理|現況|前沿)(?:（(.+)）)?', layer_raw)
    layer = m.group(1) if m else layer_raw
    card = {
        'id': row['id'], 'title': row.get('title', ''), 'layer': layer,
        'history': bool(m and m.group(2) and '歷史' in m.group(2)),
        'type': row.get('type', ''),
        'attribution': [a for a in SPLIT.split(row.get('attribution', '')) if a],
        'shelf': row.get('shelf', ''), 'next_check': row.get('next_check', ''),
        'numbers': [n for n in (_num(x) for x in SPLIT.split(row.get('numbers', ''))) if n is not None],
        'forbidden': [f for f in re.split(r'[；;]', row.get('forbidden', '')) if f.strip()],
        'quote': row.get('quote', ''), 'url': row.get('url', ''), 'snapshot_date': row.get('snapshot_date', ''),
        'sources': [s.strip() for s in re.split(r'[；;]', row.get('sources', '')) if s.strip()],
        'notes': row.get('notes', ''), 'verdict': row.get('verdict', ''),
    }
    ref = re.search(r'同\s*(F-[A-Z]+-\d{4})', card['quote'])
    if ref:
        card['quote_ref'] = ref.group(1)
    used, left = parse_used_in(row.get('used_in', ''), aliases)
    card['used_in'] = used
    if left:
        card['used_in_note'] = left
    if layer_raw != layer and not card['history']:
        card['layer_note'] = layer_raw
    return {k: v for k, v in card.items() if v not in ('', [], None) or k in ('id', 'title', 'layer', 'type', 'shelf')}


def import_cards(src: Path, out_dir: Path, aliases: dict[str, str] | None = None) -> list[str]:
    d = json.loads(src.read_text(encoding='utf-8'))
    head, *rows = d['values']
    keys = [HEADER.get(h.strip(), h.strip()) for h in head]
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for r in rows:
        if not r or not r[0].startswith('F-'):
            continue
        row = {k: (r[i].strip() if i < len(r) else '') for i, k in enumerate(keys)}
        card = row_to_card(row, aliases or {})
        card['imported_from'] = f"{d.get('source', src.name)}（{d.get('fetched', '')}）"
        p = out_dir / f"{card['id']}.yaml"
        p.write_text(yaml.safe_dump(card, allow_unicode=True, sort_keys=False, width=1000), encoding='utf-8')
        written.append(card['id'])
    return written
