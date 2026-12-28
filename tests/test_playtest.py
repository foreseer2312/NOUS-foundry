"""試玩紀錄彙整：十個人的紀錄，算得出開始幾人、走完幾人、停在哪一幕、隔天有沒有回來、證明過了幾人。"""
import json

import pytest

from foundry import playtest


def rec(i, days, fin, at_scene=None, led=(), act=600):
    ev = [{'t': f'{days[0]}T01:00:00Z', 'node': f'ch:{c}', 'ev': 'enter'} for c in fin]
    if at_scene:
        ch, sc = at_scene
        ev += [{'t': f'{days[0]}T02:00:00Z', 'node': f'ch:{ch}', 'ev': 'enter'}, {'t': f'{days[0]}T02:00:00Z', 'node': f'ch:{ch}', 'ev': 'scene', 'id': sc, 'act': act}]
    return {'kind': 'nous.playlog', 'v': 1, 'hall': 'quantum', 'id': f'p{i}', 'at': f'{days[-1]}T03:00:00Z', 'days': days, 'act': act,
            'fin': {c: days[0] for c in fin}, 'ch': {at_scene[0]: 1} if at_scene else {}, 'ev': ev, 'led': list(led)}


def proof(ok, ver='A', day='2026-12-29'):
    return [{'lp': lp, 'kind': 'proof', 'item': lp, 'ok': o, 'day': day, 'at': f'{day}T01:00:00Z', 'pid': 'c0.p', 'ver': ver} for lp, o in zip(('LP-QC-0101', 'LP-QC-0105'), ok)]


@pytest.fixture
def folder(tmp_path):
    rs = ([rec(i, ['2026-12-28', '2026-12-29'], ['c0'], led=proof((True, True))) for i in range(3)]
          + [rec(3, ['2026-12-28', '2026-12-30'], ['c0'], led=proof((True, False)))]
          + [rec(i, ['2026-12-28'], ['c0'], ('c1', '1-3'), act=1200) for i in range(4, 8)]
          + [rec(8, ['2026-12-28'], [], ('c0', '0-6')), rec(9, ['2026-12-28', '2027-01-20'], ['c0'])])
    for r in rs:
        (tmp_path / f'{r["id"]}.json').write_text(json.dumps(r), encoding='utf-8')
    return tmp_path


def test_chapters_count_starters_finishers_and_where_people_stopped(folder):
    r = playtest.summary(folder)
    assert r['n'] == 10
    assert (r['ch']['c0']['start'], r['ch']['c0']['done'], r['ch']['c0']['stop']) == (10, 9, {'0-6': 1})
    assert (r['ch']['c1']['start'], r['ch']['c1']['done'], r['ch']['c1']['stop']) == (4, 0, {'1-3': 4})


def test_return_counts_only_the_next_seven_days(folder):
    r = playtest.summary(folder)
    assert (r['back1'], r['back7']) == (3, 4)     # 隔天 3 人；一週內 4 人；隔 23 天那位不算


def test_proof_needs_both_items(folder):
    assert playtest.summary(folder)['proof'] == {'c0.p A': {'n': 4, 'ok': 3}}


def test_median_minutes(folder):
    assert playtest.summary(folder)['min'] == 10


def test_same_person_keeps_only_the_latest_record(folder):
    (folder / 'later.json').write_text(json.dumps(rec(8, ['2026-12-28', '2026-12-29'], ['c0'])), encoding='utf-8')
    r = playtest.summary(folder)
    assert (r['n'], r['ch']['c0']['done']) == (10, 10)


def test_panel_and_imported_records_are_not_counted_as_proof(folder):
    d = json.loads((folder / 'p0.json').read_text(encoding='utf-8'))
    d['led'][0]['sim'] = True
    (folder / 'p0.json').write_text(json.dumps(d), encoding='utf-8')
    r = playtest.summary(folder)
    assert r['proof']['c0.p A']['n'] == 3 and r['sim'] == ['p0']


def test_other_files_are_named_not_swallowed(folder):
    (folder / 'x.json').write_text('{"a": 1}', encoding='utf-8')
    (folder / 'y.json').write_text('貼到一半', encoding='utf-8')
    assert playtest.summary(folder)['bad'] == ['x.json', 'y.json']
