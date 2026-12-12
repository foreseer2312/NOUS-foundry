"""中文內容的文字工具：寬度、斷句、年份、數字。"""
from __future__ import annotations

import re
from dataclasses import dataclass

SUPERSCRIPT = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺', '0123456789-+')
SUP_CHARS = '⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺'

YEAR = re.compile(r'(?<!\d)(1[6-9]\d\d|20\d\d)\s*(?:年|年代)')
YEAR_LOOSE = re.compile(r'(?<![\d.])(1[6-9]\d\d|20\d\d)(?![\d.])')
# 數字：不吃英文字母黏著的型號（HBM3E、A17、N7），千分位逗號視為同一個數
NUMBER = re.compile(r'(?<![A-Za-z0-9.])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(?![A-Za-z\d])')
POWER10 = re.compile(r'10([' + SUP_CHARS + r']+)')


def width(s: str) -> float:
    """全形算 1、英數算 0.5、空白不算（與試跑的 C1 相同）。"""
    return sum(0 if c.isspace() else (0.5 if ord(c) < 128 else 1) for c in s)


def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r'[。？！；?!;\n]', text) if s.strip()]


def has_year(s: str) -> bool:
    return bool(YEAR.search(s) or re.search(r'(?:今年|去年|明年)', s))


@dataclass(frozen=True)
class Num:
    value: float
    text: str
    decimals: int  # 寫出來的小數位數，用來判斷四捨五入的容許差

    @property
    def half_unit(self) -> float:
        return 0.5 * 10 ** (-self.decimals)


def numbers(text: str) -> list[Num]:
    """抽出文字裡寫出來的數字。10⁻⁶ 這種冪次算成一個數；1.43 × 10⁻³ 同時給出 1.43 和 0.00143。"""
    out: list[Num] = []
    spans = []
    for m in re.finditer(r'(\d+(?:\.\d+)?)\s*[×x]\s*10([' + SUP_CHARS + r']+)', text):
        mant = float(m.group(1)); exp = int(m.group(2).translate(SUPERSCRIPT))
        out.append(Num(mant * 10 ** exp, m.group(0), 99))
    for m in POWER10.finditer(text):
        exp = m.group(1).translate(SUPERSCRIPT)
        try:
            out.append(Num(10.0 ** int(exp), m.group(0), 99))
        except ValueError:
            continue
        spans.append((m.start(), m.end()))
    for m in NUMBER.finditer(text):
        if any(a <= m.start() < b for a, b in spans):
            continue
        whole = m.group(1).replace(',', '')
        dec = m.group(2) or ''
        v = float(whole + ('.' + dec if dec else ''))
        out.append(Num(v, m.group(0), len(dec)))
    return out


def close(a: float, b: Num | float, rel: float = 0.005) -> bool:
    """a 是否等於寫出來的 b（容許四捨五入到 b 的位數，或相對差 rel）。"""
    bv = b.value if isinstance(b, Num) else b
    tol = max(abs(bv) * rel, b.half_unit if isinstance(b, Num) and b.decimals < 99 else 0)
    return abs(a - bv) <= tol + 1e-12


def years(text: str) -> list[int]:
    return [int(y) for y in YEAR.findall(text)]


def normalize_quote(s: str) -> str:
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    s = s.replace('–', '-').replace('—', '-')
    return re.sub(r'\s+', ' ', s).strip().lower()
