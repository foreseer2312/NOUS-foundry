"""抽取：Git 裡的內容快照要和頁面原始檔重抽的結果一致（改了頁面卻忘了重抽，CI 會擋）。需要 Node 版 Playwright。"""
import hashlib
import json
import shutil

import pytest

from foundry.extract import MissingPrivate, extract_page, split_by_hall
from foundry.model import ROOT, load_config

pytestmark = pytest.mark.skipif(shutil.which('node') is None, reason='沒有 node')
CFG = load_config()


@pytest.mark.parametrize('page', list(CFG['pages']))
def test_snapshot_matches_source(page):
    spec = CFG['pages'][page]
    try:
        data = extract_page(ROOT / spec['file'], spec.get('proto_dir', ''))
    except MissingPrivate as e:
        # 公開 repo 沒有私有檔（學習引擎、驗收題），重抽不了：至少核對內容快照是從這一份頁面原始檔抽的
        sha = hashlib.sha256((ROOT / spec['file']).read_bytes()).hexdigest()
        halls = spec['split'].values() if 'split' in spec else [spec['hall']]
        for hall in halls:
            f = ROOT / 'halls' / hall / 'content' / f'{page}.json'
            if f.exists():
                assert json.loads(f.read_text(encoding='utf-8'))['sha256'] == sha, f'{hall}/{page} 的內容快照不是從這份頁面抽的：請在有原型的環境跑 python -m foundry extract'
        pytest.skip(str(e))
    assert not data.get('errors'), data['errors'][:3]
    parts = split_by_hall(data, page, spec['split']) if 'split' in spec else {spec['hall']: data}
    for hall, part in parts.items():
        saved = json.loads((ROOT / 'halls' / hall / 'content' / f'{page}.json').read_text(encoding='utf-8'))
        assert saved['segments'] == part['segments'], f'{hall}/{page} 的內容快照過期了：請跑 python -m foundry extract'
        assert saved['items'] == part['items']
