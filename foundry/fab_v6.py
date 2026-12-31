"""掌上晶圓廠（NOUS Fab V6）讀的資料。題目和 V5 半導體館同一份正本（halls/semi/），這裡匯出到 V6 自己的資料夾；目錄只留半導體。"""
from pathlib import Path

from . import cases, fab_mods, fab_src

ROOT = Path(__file__).resolve().parents[1]
PAGE = Path('sources/prototypes/fab_v6')
V5 = Path('sources/prototypes/fab_v4')


def catalog_js(root: Path = ROOT) -> str:
    d = cases.catalog(root)
    d = {k: [x for x in d[k] if x['hall'] == 'semi'] for k in ('units', 'sets', 'chal')}
    return cases._js('NOUS_CATALOG', d, '由 halls/semi/ 匯出（foundry cases build），不要手改')


def files(root: Path = ROOT) -> dict[Path, str]:
    """檔案 → 內容。題目檔和 V5 一字不差，只換資料夾。"""
    v5 = {p: t for p, t in cases.exports('semi', root).items() if p.suffix == '.js'} | fab_src.files('semi', root) | fab_mods.files('semi', root)
    return {root / PAGE / 'shared/rules.data.js': cases.rules_js(root), root / PAGE / 'shared/catalog.data.js': catalog_js(root)} | {root / PAGE / p.relative_to(root / V5): t for p, t in v5.items()}


def build(root: Path = ROOT) -> list[Path]:
    out = files(root)
    for p, t in out.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(t, encoding='utf-8')
    return list(out)
