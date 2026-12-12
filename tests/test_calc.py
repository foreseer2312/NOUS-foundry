"""重算引擎：文字算式解析與公式重算。"""
import pytest

from foundry import calc

OK = [
    '所以每立方公分有 8 ÷ 1.60 × 10⁻²² ≈ 5.0 × 10²² 個。', '10¹⁵ ÷ 5 × 10¹³ = 20。',
    '＝ 1 × 10¹⁰ × 1% × 3.0 × 10⁹ ≈ 3.0 × 10¹⁷ 次', '例：10⁻¹⁶ ÷ 10⁻²¹ = 10⁵。', '效率 ≈ 1.8 ÷ 4.2 ≈ 43%。',
    '也可以用 e^7 ≈ 1,097、e^0.2 ≈ 1.22、ln10 ≈ 2.303 來算', 'e^(−0.24) ≈ 0.787', '量到 0 的機率是 a² = 0.6² = 36%',
    '2¹⁰ ≈ 10³，所以 2³⁰ ≈ 10⁹。', '2⁴⁰ = 2²⁰ × 2²⁰ ≈ 10⁶ × 10⁶。', '2π × 5 × 10⁹ ≈ 3.14 × 10¹⁰',
    '1 ÷ (1.6 × 10⁻¹⁹ × 5 × 10¹⁵ × 1,200) ≈ 1.04 Ω·cm。', '20 × √(24 ÷ 19) ≈ 22.5', '1,250 ÷ 10⁶ ≈ 0.00125',
    '300 ÷ 0.02 = 15,000', 'T1 = −20 ÷ ln(0.67) ≈ 50 μs。', 'T1 ≈ 5.0 × 10⁶ ÷ (2π × 5 × 10⁹) ≈ 159 μs。',
    '一共 2d² − 1 = 2 × 7² − 1 = 97 顆。',
]
PARTIAL = ['原子數 = 莫耳數 × 6.02 × 10²³ ≈ 2.7 × 10²⁴ 個。', '0.0259 eV × 2.303 ≈ 59.5 meV。', '12.4 × 10⁻⁶ × 7.5 mm × 165 ≈ 24.8 μm。',
           'kT × ln10 ≈ 59.5 mV', '例：10 μW × 10,000 = 0.1 W。']
WRONG = ['3 × 4 = 13', '8 ÷ 1.6 × 10⁻²² = 5 × 10²¹', '1.8 ÷ 4.2 ≈ 34%', 'e^(−0.12) ≈ 78.7%', '248 ÷ 0.80 = 208 nm。']


@pytest.mark.parametrize('text', OK)
def test_right_arithmetic_passes(text):
    rs = [r for r in calc.inline_checks(text) if r.status == 'checked']
    assert rs and all(r.ok for r in rs), [(r.text, r.computed, r.stated) for r in rs]


@pytest.mark.parametrize('text', PARTIAL)
def test_truncated_expressions_are_not_judged(text):
    assert all(r.status == 'partial' or r.ok for r in calc.inline_checks(text))
    assert not any(r.ok is False for r in calc.inline_checks(text))


@pytest.mark.parametrize('text', WRONG)
def test_wrong_arithmetic_is_caught(text):
    assert any(r.ok is False for r in calc.inline_checks(text))


def test_units_conversion():
    [r] = calc.inline_with_units('0.25 nW × 10⁶ = 250 μW')
    assert r.ok
    [r] = calc.inline_with_units('0.25 nW × 10⁶ = 25 μW')
    assert not r.ok


def test_formula_with_constants():
    env = {'T': calc.Q_(300, 'K')} | calc.CONSTANTS
    v = calc.evaluate('kB*T*log(10)/e', env)
    assert abs(v.to('mV').magnitude - 59.53) < 0.01


def test_page_parameter_named_like_a_constant_wins():
    """NA 是數值孔徑，不是亞佛加厥數（曾經撞名）。"""
    from foundry.checks.compute import _env_for
    env = _env_for({'values': {'NA': 0.55, 'lam': 13.5}}, {'NA': '', 'lam': 'nm'}, {})
    assert env['NA'].magnitude == 0.55
