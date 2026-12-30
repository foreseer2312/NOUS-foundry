"""注入錯誤：在真的內容裡故意改錯，關卡要擋下來。拿來改的是 V3 的內容（已退出把關，所以要 retired=True 才讀得到）；測的是檢查本身。"""
import copy

from foundry.checks import compute, content
from foundry.model import load_hall, load_rules


def _replace(h, uid, old, new):
    for s in h.segments:
        if s.uid == uid:
            assert old in s.text
            s.text = s.text.replace(old, new)
            return s
    raise AssertionError(uid)


def test_wrong_number_in_explanation_blocks():
    h = load_hall('quantum', retired=True)
    _replace(h, 'quantum_v3:u2.frontier.steps[2].t', '≈ 159 μs', '≈ 195 μs')
    f, stats = compute.inline_checks(h)
    assert any(x.code == 'R1' and x.level == 'block' for x in f)


def test_wrong_page_computation_blocks():
    h = load_hall('quantum', retired=True)
    p = next(p for p in h.params if p['unit'] == 'u3' and p['set'] == 'learn')
    k = next(k for k, v in p['values'].items() if isinstance(v, float) and v > 1)
    p['values'][k] *= 1.1
    f, stats = compute.formula_checks(h)
    assert stats['mismatch'] >= 1 and any(x.code == 'R2' and x.level == 'block' for x in f)


def test_spec_conflict_without_declaration_blocks():
    h = load_hall('semi', retired=True)
    _replace(h, 'semi_v3:u4.proof[0].items.D.opts[1]', 'k₁ 取 0.3、', '')
    f = compute.spec_checks(h)
    assert any(x.code == 'R3' and x.level == 'block' and 'semi_v3' in x.target for x in f)


def test_forbidden_phrase_blocks_anywhere():
    h = load_hall('quantum', retired=True)
    s = _replace(h, 'quantum_v3:u5.field', '中央研究院', '相干時間接近一毫秒。中央研究院')
    f = content.check_segment(s, content.Ctx(h, load_rules('research')))
    assert any(x.code == 'C7' and x.level == 'block' for x in f)
