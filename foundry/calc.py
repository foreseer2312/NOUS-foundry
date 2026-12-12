"""重算引擎：SymPy 解析與解方程式，Pint 管單位。

兩種重算：
1. 公式重算（formulas.yaml）：用另寫的公式與 CODATA 常數，從頁面參數組的輸入算出每個量，和頁面算出的值比對。
2. 文字算式重算：說明文字裡寫出來的「A × B ≈ C」，抽出來自己算一次。
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass

import pint
import sympy as sp

ureg = pint.UnitRegistry()
Q_ = ureg.Quantity
ureg.define('dBm = [] = dBm_dummy')  # 只拿來當標記，不參與換算

# CODATA 2018 定義值（頁面用的是四位數的近似值，差在 0.01% 以內）
CONSTANTS = {
    'kB': Q_(1.380649e-23, 'J/K'), 'h': Q_(6.62607015e-34, 'J*s'), 'e': Q_(1.602176634e-19, 'C'),
    'N_A': Q_(6.02214076e23, '1/mol'), 'c': Q_(299792458, 'm/s'),
}


def _mag(x):
    return x.to('dimensionless').magnitude if isinstance(x, pint.Quantity) else x


FUNCS = {
    'sqrt': lambda x: x ** 0.5,
    'log': lambda x, b=None: math.log(_mag(x)) if b is None else math.log(_mag(x), _mag(b)),
    'ln': lambda x: math.log(_mag(x)),
    'log10': lambda x: math.log10(_mag(x)),
    'exp': lambda x: math.exp(_mag(x)),
    'ceiling': lambda x: math.ceil(_mag(x) - 1e-9),
    'floor': lambda x: math.floor(_mag(x) + 1e-9),
    'Abs': abs, 'pi': math.pi, 'E': math.e,
}


def q(v, unit: str | None):
    """把頁面上的數字配上單位。unit 空白代表無因次。"""
    if isinstance(v, pint.Quantity):
        return v
    if isinstance(v, str):
        return Q_(v)
    return Q_(v, unit) if unit else Q_(v, 'dimensionless')


def evaluate(expr: str, env: dict):
    """用 SymPy 解析算式（拒絕任意程式碼），再代入帶單位的值計算。"""
    syms = {k: sp.Symbol(k) for k in env}
    local = dict(syms)
    local.update({'ceiling': sp.ceiling, 'floor': sp.floor, 'sqrt': sp.sqrt, 'log': sp.log, 'ln': sp.log,
                  'exp': sp.exp, 'pi': sp.pi, 'log10': sp.Function('log10')})
    tree = sp.sympify(expr, locals=local)
    used = sorted(tree.free_symbols, key=lambda s: s.name)
    fn = sp.lambdify(used, tree, modules=[FUNCS])
    return fn(*[env[s.name] for s in used])


def solve(equation: str, unknown: str, env: dict):
    """解 lhs = rhs，回傳代入後為正值的解。"""
    lhs, rhs = equation.split('=')
    syms = {k: sp.Symbol(k, positive=True) for k in list(env) + [unknown]}
    sol = sp.solve(sp.Eq(sp.sympify(lhs, locals=syms), sp.sympify(rhs, locals=syms)), syms[unknown])
    vals = []
    for s in sol:
        used = sorted(s.free_symbols, key=lambda x: x.name)
        v = sp.lambdify(used, s, modules=[FUNCS])(*[env[u.name] for u in used])
        vals.append(v)
    return vals


@dataclass
class Compare:
    name: str
    expected: float
    page: float
    unit: str
    ok: bool
    rel: float


def compare(name: str, got, page_value: float, unit: str, tol: float) -> Compare:
    g = got.to(unit).magnitude if isinstance(got, pint.Quantity) and unit else _mag(got)
    if isinstance(got, pint.Quantity) and not unit:
        g = got.to('dimensionless').magnitude
    rel = abs(g - page_value) / max(abs(page_value), 1e-300)
    return Compare(name, float(g), float(page_value), unit, rel <= tol or abs(g - page_value) < 1e-12, rel)


# ---------- 文字算式 ----------
SUP = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻', '0123456789-')
SUPS = '⁰¹²³⁴⁵⁶⁷⁸⁹⁻'
_TOKEN = re.compile(
    r'(?P<sp>\s+)'
    r'|(?P<num>\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d,])|\d+(?:\.\d+)?)(?P<pow>[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)?(?P<pct>\s?%)?'
    r'|(?P<exp>e\^|e(?=[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]))'
    r'|(?P<ln>ln(?=\s?[\d(]))'
    r'|(?P<ident>[A-Za-zα-ωΑ-Ω_]+\d+[A-Za-z_\d]*)'   # T1、T77、H2：黏在名字上的數字不是數字
    r'|(?P<pi>π)'
    r'|(?P<op>[×x*÷/／+−\-()（）√^])(?P<opow>[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)?'
    r'|(?P<rel>[=＝≈≒])'
    r'|(?P<word>.)', re.S)


@dataclass
class Tok:
    kind: str      # num / op / exp / ln / pi / rel / word
    text: str
    py: str = ''
    pct: bool = False
    pow10: bool = False   # 純粹 10 的次方（例如 10⁹），用來判斷「數量級近似」
    end: int = 0          # 在原文的結束位置


def tokenize(text: str) -> list[Tok]:
    out: list[Tok] = []
    for m in _TOKEN.finditer(text):
        if m.group('sp'):
            continue
        if m.group('ident'):
            out.append(Tok('word', m.group(0), end=m.end()))
            continue
        n0 = len(out)
        if m.group('num') is not None:
            n = m.group('num').replace(',', '')
            pw = m.group('pow')
            py = f'{n}**({pw.translate(SUP)})' if pw else n
            pct = bool(m.group('pct'))
            if pct:
                py = f'({py}/100)'
            out.append(Tok('num', m.group(0), py, pct, pow10=bool(pw) and n == '10'))
        elif m.group('exp'):
            out.append(Tok('exp', m.group(0), 'E**'))
        elif m.group('ln'):
            out.append(Tok('ln', m.group(0), 'log'))
        elif m.group('pi'):
            out.append(Tok('pi', 'π', 'pi'))
        elif m.group('op'):
            o = m.group('op')
            py = {'×': '*', 'x': '*', '÷': '/', '／': '/', '−': '-', '（': '(', '）': ')', '^': '**', '√': 'sqrt'}.get(o, o)
            if o == 'x' and not (out and out[-1].kind == 'num'):
                out.append(Tok('word', o))
                continue
            pw = m.group('opow')
            out.append(Tok('op', o, py + (f'**({pw.translate(SUP)})' if pw else '')))
        elif m.group('rel'):
            out.append(Tok('rel', m.group(0)))
        else:
            out.append(Tok('word', m.group(0)))
        for t in out[n0:]:
            t.end = m.end()
    return out


def _to_py(toks: list[Tok]) -> str:
    """把一段算式轉成 SymPy 字串。「a × 10ⁿ」綁成一個數（科學記號），e^ 與 √ 補上括號。"""
    parts: list[str] = []
    i = 0
    while i < len(toks):
        t = toks[i]
        # 科學記號：num × 10ⁿ
        if (t.kind == 'num' and not t.pow10 and i + 2 < len(toks) and toks[i + 1].text in ('×', 'x')
                and toks[i + 2].kind == 'num' and toks[i + 2].pow10):
            atom = f'({t.py}*{toks[i + 2].py})'
            i += 3
        elif t.kind in ('exp', 'ln') or (t.kind == 'op' and t.text == '√'):
            # 函數吃下一個原子：數字或括號
            fn = {'exp': 'exp', 'ln': 'log'}.get(t.kind, 'sqrt')
            j = i + 1
            if j < len(toks) and toks[j].text in ('(', '（'):
                depth, k = 0, j
                while k < len(toks):
                    if toks[k].text in ('(', '（'):
                        depth += 1
                    elif toks[k].text in (')', '）'):
                        depth -= 1
                        if depth == 0:
                            break
                    k += 1
                inner = _to_py(toks[j + 1:k])
                atom = f'{fn}({inner})'
                i = k + 1
            elif j < len(toks) and toks[j].kind == 'num':
                if t.kind == 'exp' and toks[j].text.startswith(('⁻',)):
                    atom = f'exp({toks[j].py})'
                else:
                    atom = f'{fn}({toks[j].py})'
                i = j + 1
            else:
                raise ValueError('函數後面沒有數字')
        elif t.kind == 'exp':
            atom = 'E'
            i += 1
        else:
            atom = t.py
            i += 1
        # 隱含乘法：2π、2(…)、)(、π2
        if parts and (atom[0].isdigit() or atom.startswith(('(', 'pi', 'exp', 'log', 'sqrt'))) and \
                (parts[-1][-1].isdigit() or parts[-1][-1] == ')' or parts[-1].endswith('pi')) and not \
                (atom.startswith('(') and parts[-1] in ('sqrt', 'log', 'exp')):
            parts.append('*')
        parts.append(atom)
    return ''.join(parts)


def _eval(toks: list[Tok]) -> float:
    if not toks:
        raise ValueError('空的')
    expr = _to_py(toks)
    v = sp.sympify(expr, locals={'sqrt': sp.sqrt, 'exp': sp.exp, 'log': sp.log, 'pi': sp.pi, 'E': sp.E})
    return float(v.evalf())


@dataclass
class Inline:
    text: str
    lhs: str
    op: str
    stated: float
    computed: float | None
    ok: bool | None
    status: str = 'checked'   # checked / partial（算式被單位或文字截斷）/ unparsed


def _runs(toks: list[Tok]):
    """把記號流切成「算式、關係、算式、關係……」的鏈；遇到文字就斷開。"""
    chain: list = []
    cur: list[Tok] = []
    prev_word = None
    for t in toks:
        if t.kind == 'word':
            if cur or chain:
                chain.append(('expr', cur, prev_word, t))
                yield chain
            chain, cur, prev_word = [], [], t
        elif t.kind == 'rel':
            chain.append(('expr', cur, prev_word, None))
            chain.append(('rel', t))
            cur, prev_word = [], None
        else:
            cur.append(t)
    if cur or chain:
        chain.append(('expr', cur, prev_word, None))
        yield chain


def _is_literal(toks) -> bool:
    """單一個數：12.3、36%、10⁹、2.7 × 10²⁴。"""
    if len(toks) == 1:
        return toks[0].kind == 'num' and ('**' not in toks[0].py or toks[0].pow10)
    return (len(toks) == 3 and toks[0].kind == 'num' and '**' not in toks[0].py and toks[1].text in ('×', 'x')
            and toks[2].pow10)


def _has_op(toks) -> bool:
    return bool(toks) and not _is_literal(toks)


PREFIX = {'p': 1e-12, 'n': 1e-9, 'u': 1e-6, 'μ': 1e-6, 'µ': 1e-6, 'm': 1e-3, 'k': 1e3, 'M': 1e6, 'G': 1e9}
_PREFIXED = re.compile(r'\s*([pnuμµmkMG])(s|W|Hz|V|A|J|K|F|eV|m|Ω)(?![A-Za-z])')


def _decimals(t: Tok) -> int:
    m = re.match(r'[\d,]*\.(\d+)', t.text)
    return len(m.group(1)) if m else 0


def _tolerance(side: list[Tok], value: float, op: str) -> float:
    """依寫出來的位數決定容許誤差：四捨五入的半格，加上 = 0.5%、≈ 3%；只寫數量級（10ⁿ）時放寬到 15%。"""
    if all(t.kind == 'num' and t.pow10 or t.text in ('×', 'x') for t in side):
        return abs(value) * 0.15
    rel = 0.03 if op in ('≈', '≒') else 0.005
    if len(side) == 1 or (len(side) == 3 and side[2].pow10):
        t = side[0]
        unit = 10 ** (-_decimals(t))
        if t.pct:
            unit /= 100
        if len(side) == 3:
            unit *= _eval(side[2:3])
        return max(0.5 * unit, abs(value) * rel)
    return abs(value) * rel


def inline_checks(text: str) -> list[Inline]:
    """抽出文字裡「A op B = C」的算式自己算一次。
    算式左邊緊接著運算子（例如「莫耳數 × 6.02 × 10²³」）、或右邊後面還接著運算（例如「= 2.4 V × 0.15 A」）
    都代表算式被單位或文字截斷，記為 partial，不判對錯。"""
    out: list[Inline] = []
    for chain in _runs(tokenize(text)):
        if len(chain) < 3:
            continue
        exprs = [c for c in chain if c[0] == 'expr']
        rels = [c[1] for c in chain if c[0] == 'rel']
        for i, rel in enumerate(rels):
            _, L, _, _ = exprs[i]
            _, R, _, after = exprs[i + 1]
            if not L or not R or not (_has_op(L) or _has_op(R)):
                continue
            src = ' '.join(t.text for t in L) + f' {rel.text} ' + ' '.join(t.text for t in R)
            stated_side, calc_side = (R, L) if not _has_op(R) or _has_op(L) else (L, R)
            prev = exprs[i][2] if i == 0 else None
            partial = (L[0].kind == 'op' and L[0].text not in ('(', '（', '√', '−', '-')) or \
                      (L[0].text in (')', '）')) or (R[-1].kind == 'op' and R[-1].text not in (')', '）')) or \
                      (L[0].text in ('−', '-') and prev is not None and re.match(r'[A-Za-zα-ωΑ-Ω⁰¹²³⁴⁵⁶⁷⁸⁹)）]', prev.text)) or \
                      (prev is not None and re.fullmatch(r'[A-Za-zα-ωΑ-Ω_]\w*', prev.text) is not None)   # kT ln10：前面接著變數，是省略乘號
            if partial:
                out.append(Inline(src, src.split(rel.text)[0], rel.text, float('nan'), None, None, 'partial'))
                continue
            try:
                a, b = _eval(calc_side), _eval(stated_side)
            except Exception:
                out.append(Inline(src, src.split(rel.text)[0], rel.text, float('nan'), None, None, 'unparsed'))
                continue
            tol = _tolerance(stated_side, b, rel.text)
            if _has_op(stated_side):
                tol = max(tol, _tolerance(calc_side, a, rel.text))
            ok = abs(a - b) <= tol + 1e-15
            if not ok and stated_side is R:
                # 結果後面帶了有字首的單位（159 μs），算式算的是基本單位（秒）
                mu = _PREFIXED.match(text, R[-1].end)
                if mu:
                    f = PREFIX[mu.group(1)]
                    ok = abs(a - b * f) <= tol * f + 1e-30
            out.append(Inline(src, src.split(rel.text)[0], rel.text, b, a, ok))
    return out


def inline_with_units(text: str) -> list[Inline]:
    """帶單位的換算，例如「0.25 nW × 10⁶ = 250 μW」。"""
    out = []
    pat = re.compile(r'(\d[\d.,]*)\s*([pnuμµmkMG]?W|[pnuμµm]?s|[mkMG]?Hz)\s*×\s*10([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)\s*=\s*(\d[\d.,]*)\s*([pnuμµmkMG]?W|[pnuμµm]?s|[mkMG]?Hz)')
    for m in pat.finditer(text):
        a = Q_(float(m.group(1).replace(',', '')), m.group(2).replace('μ', 'u').replace('µ', 'u'))
        a = a * 10 ** int(m.group(3).translate(SUP))
        b = Q_(float(m.group(4).replace(',', '')), m.group(5).replace('μ', 'u').replace('µ', 'u'))
        v = a.to(b.units).magnitude
        out.append(Inline(m.group(0), m.group(0).split('=')[0], '=', b.magnitude, v, abs(v - b.magnitude) <= abs(b.magnitude) * 0.005))
    return out
