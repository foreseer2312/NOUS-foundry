"""抽取：Git 裡的內容快照要和頁面原始檔重抽的結果一致（改了頁面卻忘了重抽，CI 會擋）。需要 Node 版 Playwright。"""
import json
import shutil

import pytest

from foundry.extract import extract_page, split_by_hall
from foundry.model import ROOT, load_config

pytestmark = pytest.mark.skipif(shutil.which('node') is None, reason='沒有 node')
CFG = load_config()


@pytest.mark.parametrize('page', list(CFG['pages']))
def test_snapshot_matches_source(page):
    spec = CFG['pages'][page]
    data = extract_page(ROOT / spec['file'])
    assert not data.get('errors'), data['errors'][:3]
    parts = split_by_hall(data, page, spec['split']) if 'split' in spec else {spec['hall']: data}
    for hall, part in parts.items():
        saved = json.loads((ROOT / 'halls' / hall / 'content' / f'{page}.json').read_text(encoding='utf-8'))
        assert saved['segments'] == part['segments'], f'{hall}/{page} 的內容快照過期了：請跑 python -m foundry extract'
        assert saved['items'] == part['items']
