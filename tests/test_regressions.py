"""錯一次，多一條檢查：rules/regressions.yaml 每一條都要抓得到錯的、放得過改好的。"""
import pytest

from foundry import calc, yamlio
from foundry.checks.content import Ctx, check_segment
from foundry.model import ROOT, Segment, load_hall, load_rules

CASES = yamlio.read(ROOT / 'rules' / 'regressions.yaml')
RULES = load_rules('research')


def codes_for(case, text):
    if case['code'] == 'R1':
        return {'R1'} if any(r.ok is False for r in calc.inline_checks(text)) else set()
    h = load_hall(case['hall'])
    seg = Segment(case['path'], text, 'regress', h.key)
    h.segments = h.segments + [seg]
    return {f.code for f in check_segment(seg, Ctx(h, RULES)) if f.level in ('warn', 'block')}


@pytest.mark.parametrize('case', CASES, ids=[c['id'] for c in CASES])
def test_bad_is_caught(case):
    assert case['code'] in codes_for(case, case['bad']), f'{case["id"]} 錯的寫法沒被抓到：{case["bad"]}'


@pytest.mark.parametrize('case', CASES, ids=[c['id'] for c in CASES])
def test_good_passes(case):
    assert case['code'] not in codes_for(case, case['good']), f'{case["id"]} 改好的寫法還被抓：{case["good"]}'
