"""把關對著 V5：V2、V3 的頁面退出把關但留檔；變更單改得到 V5 的正本；設定不再指向還在內測的 V4 頁。"""
import shutil

import pytest

from foundry import changes, release, yamlio
from foundry.gate import run_hall
from foundry.model import ROOT, load_config, load_hall

OLD = {'semi': {'semi_v2', 'semi_v3'}, 'quantum': {'quantum_v3'}}
V4_IN_TEST = '3c87e36d-79e6-4c34-97fb-897009a5ae46'     # 線上還在內測的 V4 頁，不能動
node = pytest.mark.skipif(shutil.which('node') is None, reason='沒有 node')


@pytest.mark.parametrize('hall', ['semi', 'quantum'])
def test_old_pages_leave_the_gate_but_stay_on_file(hall):
    h = load_hall(hall)
    assert not OLD[hall] & set(h.pages) and not {i.page for i in h.items} & OLD[hall]
    assert OLD[hall] <= set(load_hall(hall, retired=True).pages)          # 要查舊內容還查得到
    for p in OLD[hall]:
        assert (ROOT / 'halls' / hall / 'content' / f'{p}.json').exists() and (ROOT / load_config()['pages'][p]['file']).exists()
    assert 'v3_opening' in h.pages                                         # 每日一猜帶進 V5，原樣留著


def test_ai_space_robot_halls_keep_their_daily_guess():
    assert all(load_hall(k).items for k in ('ai', 'space', 'robot'))


@pytest.mark.parametrize('hall', ['semi', 'quantum'])
def test_release_does_not_look_for_frozen_items_of_retired_pages(hall):
    h = load_hall(hall)
    old = release.manifest(h, release.current(h))['frozen']
    assert any(k.split(':')[0] in OLD[hall] for k in old)                  # 上一版凍結的是舊頁面的題
    assert not [p for p in release.check(h, run_hall(h), allow_pending=True) if '不見了' in p or '已計分' in p]


def test_change_request_on_a_retired_page_is_refused(sandbox_v5):
    c = changes.propose('quantum', 'quantum_v3', [{'old': '台灣目前的量子職缺不多', 'new': 'x'}], '試', root=sandbox_v5)
    with pytest.raises(ValueError, match='退出把關'):
        changes.apply(c, sandbox_v5, reextract=False)


def test_settings_point_at_v5_not_at_the_v4_page_in_closed_test():
    cfg = load_config()
    live = {k: s.get('artifact', '') for k, s in cfg['pages'].items() if not s.get('retired')}
    assert not [k for k, a in live.items() if V4_IN_TEST in a]
    assert live['fab_v4'] == cfg['fab']['artifact'] + '#fab_v4/index.html'
    assert live['qc_box'] == cfg['fab']['artifact'] + '#fab_quantum/index.html'


@node
def test_change_request_edits_the_quantum_case_files_and_rebuilds_the_page_data(sandbox_v5):
    src = sandbox_v5 / 'halls/quantum/cases/c0.yaml'
    line = next(l.strip() for l in src.read_text(encoding='utf-8').splitlines() if '第一次值夜班' in l)
    old = line.split('第一次值夜班')[0][-6:] + '第一次值夜班'
    c = changes.propose('quantum', 'qc_box', [{'old': old, 'new': old.replace('第一次值夜班', '頭一回值夜班')}], '試', root=sandbox_v5)
    out = changes.apply(c, sandbox_v5)
    assert '頭一回值夜班' in src.read_text(encoding='utf-8')
    data = sandbox_v5 / 'sources/prototypes/fab_quantum/cases.js'
    assert '頭一回值夜班' in data.read_text(encoding='utf-8') and '第一次值夜班' not in data.read_text(encoding='utf-8')
    assert 'sources/prototypes/fab_quantum/cases.js' in out['files']
    assert any('頭一回值夜班' in s.text for s in load_hall('quantum', sandbox_v5).segments)
    p = changes.edit_version_payload(c, sandbox_v5)
    assert p['slug'] == load_config()['fab']['artifact'] and 'fab_quantum/cases.js' in p['files'] and 'edits' not in p


@node
def test_change_request_edits_the_semi_question_bank_and_rebuilds_the_station_file(sandbox_v5):
    d = yamlio.read(sandbox_v5 / 'halls/semi/fab/u1.yaml')
    name = next(p['value'] for p in d if 'value' in p)['lps'][0]['name'] if isinstance(d, list) else None
    assert name
    c = changes.propose('semi', 'fab_v4', [{'old': name, 'new': name + '呢'}], '試', root=sandbox_v5)
    out = changes.apply(c, sandbox_v5)
    assert name + '呢' in (sandbox_v5 / 'sources/prototypes/fab_v4/st/u1.js').read_text(encoding='utf-8')
    assert 'sources/prototypes/fab_v4/st/u1.js' in out['files']


def test_change_request_refuses_text_found_in_two_source_files(sandbox_v5):
    c = changes.propose('quantum', 'qc_box', [{'old': 'LP-QC-0101', 'new': 'LP-QC-9999'}], '試', root=sandbox_v5)
    with pytest.raises(ValueError, match='出現'):
        changes.apply(c, sandbox_v5, reextract=False)
