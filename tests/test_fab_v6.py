"""掌上晶圓廠（V6）：獨立成一頁，題目和 V5 同一份正本。"""
import re
import shutil
import subprocess

import pytest

from foundry import changes, fab_v6
from foundry.model import ROOT

V6 = ROOT / 'sources/prototypes/fab_v6'
CODE = [p for p in V6.rglob('*') if p.suffix in ('.js', '.html', '.css')]
node = pytest.mark.skipif(shutil.which('node') is None, reason='沒有 node')


def test_data_files_match_what_foundry_exports():
    out = fab_v6.files(ROOT)
    assert len(out) == 15
    assert [p.name for p, t in out.items() if p.read_text(encoding='utf-8') != t] == []


def test_nothing_from_the_other_hall_and_nothing_outside_the_folder():
    assert CODE
    for p in CODE:
        t = p.read_text(encoding='utf-8').replace("require('../shared/", '')   # 只有 node 測試會走到，還在同一個資料夾裡
        hit = re.findall(r'量子館|兩館|護照|fab_quantum|LP-QC|"quantum"|qc\.[a-z]\d|\.\./|nous\.fab\.v4|nous\.passport|NOUS Fab V[45]', t)
        assert not hit, (p.name, hit[:5])


def test_every_file_the_page_loads_is_in_the_folder():
    html = (V6 / 'index.html').read_text(encoding='utf-8')
    refs = [r for r in re.findall(r'(?:src|href)="([^"]+)"', html) if not r.startswith('http')]
    assert len(refs) > 25 and [r for r in refs if not (V6 / r).exists()] == []
    js = ''.join(p.read_text(encoding='utf-8') for p in CODE if p.suffix == '.js')
    assert [m for m in set(re.findall(r'(?:img|film|snd)/[\w-]+\.\w+', js)) if not (V6 / m).exists()] == []


def test_test_mode_is_one_removable_file():
    html = (V6 / 'index.html').read_text(encoding='utf-8')
    assert html.count('tester') == 1
    for p in CODE:
        if p.name not in ('tester.js', 'index.html'):
            assert 'NOUS_TESTER' not in p.read_text(encoding='utf-8'), p.name


@node
def test_changing_the_question_bank_updates_both_versions(sandbox_v5):
    from foundry import yamlio
    d = yamlio.read(sandbox_v5 / 'halls/semi/fab/u1.yaml')
    name = next(p['value'] for p in d if 'value' in p)['lps'][0]['name']
    c = changes.propose('semi', 'fab_v4', [{'old': name, 'new': name + '呢'}], '試', root=sandbox_v5)
    out = changes.apply(c, sandbox_v5)
    assert {'sources/prototypes/fab_v4/st/u1.js', 'sources/prototypes/fab_v6/st/u1.js'} <= set(out['files'])


@node
def test_chip_rules():
    r = subprocess.run(['node', '--test', *map(str, sorted((ROOT / 'tests/v6').glob('*.test.js')))], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-3000:]
