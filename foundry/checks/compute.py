"""數理與單位重算（R1–R4）：程式判定，不靠模型。"""
from __future__ import annotations

import re

from . import Finding
from .. import calc
from ..model import Hall


def _env_for(p: dict, units: dict, consts: dict) -> dict:
    env = dict(calc.CONSTANTS)  # 先放常數，頁面參數同名時以參數為準（例如 NA 是數值孔徑）
    vals = dict(p['values'])
    for k, v in p.get('input', {}).items():
        if isinstance(v, list):
            for j, x in enumerate(v):
                if isinstance(x, (int, float)):
                    vals[f'{k}_{j}'] = x
    for k, u in units.items():
        if k in vals:
            env[k] = calc.q(vals[k], u or None)
    for k, v in consts.items():
        env[k] = calc.Q_(v) if isinstance(v, str) else calc.q(v, None)
    return env


def formula_checks(h: Hall) -> tuple[list[Finding], dict]:
    out: list[Finding] = []
    stats = {'sets': 0, 'quantities': 0, 'mismatch': 0}
    for fm in h.formulas:
        if 'unit' not in fm:
            continue
        units, tol = fm.get('units', {}), fm.get('tol', 0.005)
        for p in h.params_for(fm['unit']):
            if fm.get('sets') and not any(p['set'].startswith(s) for s in fm['sets']):
                continue
            env = _env_for(p, units, fm.get('consts', {}))
            missing = [k for k in units if k not in env and k not in fm.get('check', {})]
            if missing:
                continue
            stats['sets'] += 1
            for name, expr in fm.get('check', {}).items():
                try:
                    got = calc.evaluate(expr, env)
                except Exception as e:  # 公式本身寫錯也要看得到
                    out.append(Finding('R2', 'warn', h.key, f'{p["page"]}:{fm["unit"]}.params[{p["set"]}]',
                                       f'{name} 的重算公式算不出來：{e}', fm.get('title', '')))
                    continue
                env[name] = got if hasattr(got, 'units') else calc.q(got, units.get(name) or None)
                if name not in p['values']:
                    continue
                cmp = calc.compare(name, env[name], p['values'][name], units.get(name, ''), tol)
                stats['quantities'] += 1
                if not cmp.ok:
                    stats['mismatch'] += 1
                    out.append(Finding('R2', 'block', h.key, f'{p["page"]}:{fm["unit"]}.params[{p["set"]}]',
                                       f'{name}：重算 {cmp.expected:.5g} {cmp.unit}，頁面 {cmp.page:.5g}（差 {cmp.rel:.1%}）',
                                       fm.get('title', '')))
            for name, eq in fm.get('solve', {}).items():
                try:
                    sols = calc.solve(eq, name, {k: v for k, v in env.items() if k != name})
                except Exception as e:
                    out.append(Finding('R2', 'warn', h.key, f'{p["page"]}:{fm["unit"]}', f'解不出 {eq}：{e}'))
                    continue
                if name in p['values'] and sols:
                    best = min(sols, key=lambda v: abs(calc.compare(name, v, p['values'][name], units.get(name, ''), 1).rel))
                    cmp = calc.compare(name, best, p['values'][name], units.get(name, ''), tol)
                    stats['quantities'] += 1
                    if not cmp.ok:
                        stats['mismatch'] += 1
                        out.append(Finding('R2', 'block', h.key, f'{p["page"]}:{fm["unit"]}.params[{p["set"]}]',
                                           f'解 {eq}：{name} = {cmp.expected:.5g}，頁面 {cmp.page:.5g}', fm.get('title', '')))
    return out, stats


def spec_checks(h: Hall) -> list[Finding]:
    """自取的係數算出來，和官方規格對不上（E-SEMI-06）。"""
    out = []
    for fm in h.formulas:
        if 'spec' not in fm:
            continue
        env = {k: calc.Q_(v) if isinstance(v, str) else calc.q(v, None) for k, v in fm['given'].items()}
        got = calc.evaluate(fm['expr'], env).to(fm['unit'])
        spec = calc.Q_(fm['spec']['value']).to(fm['unit'])
        stated = calc.Q_(fm['stated']).to(fm['unit']) if fm.get('stated') else None
        pat = re.compile(fm['text'])
        segs = [s for s in h.segments if pat.search(s.text)]
        for s in segs:
            if stated is not None and abs(got.magnitude - stated.magnitude) > max(0.5, 0.03 * abs(stated.magnitude)):
                out.append(Finding('R1', 'block', h.key, s.uid, f'{fm["expr"]} = {got:.3g~P}，文字寫 {stated:~P}', fm.get('rule', ''), text=s.text[:160]))
            off = abs(got.magnitude - spec.magnitude) / spec.magnitude
            if off > fm['spec'].get('tol', 0.05):
                declared = fm.get('declared') and fm['declared'] in s.text
                out.append(Finding('R3', 'info' if declared else 'block', h.key, s.uid,
                                   f'算出 {got:.3g~P}，{fm["spec"]["card"]} 的官方規格是 {spec:~P}（差 {off:.0%}）'
                                   + ('；句子寫明了教學值，放行' if declared else f'；要嘛改值，要嘛寫明「{fm.get("declared", "教學值")}」'),
                                   fm.get('rule', 'E-SEMI-06'), cards=[fm['spec']['card']], text=s.text[:160]))
    return out


def inline_checks(h: Hall) -> tuple[list[Finding], dict]:
    """說明文字裡寫出來的算式，程式自己算一次。被單位截斷的算式（partial）只計數，不判對錯。"""
    out: list[Finding] = []
    stats = {'checked': 0, 'partial': 0, 'unparsed': 0, 'wrong': 0}
    seen = set()
    for s in h.segments:
        for r in calc.inline_checks(s.text) + calc.inline_with_units(s.text):
            key = (s.uid, r.text)
            if key in seen:
                continue
            seen.add(key)
            if r.status == 'partial':
                stats['partial'] += 1
            elif r.ok is None:
                stats['unparsed'] += 1
                out.append(Finding('R4', 'info', h.key, s.uid, f'讀不懂的算式：{r.text}', text=s.text[:160]))
            else:
                stats['checked'] += 1
                if not r.ok:
                    stats['wrong'] += 1
                    out.append(Finding('R1', 'block', h.key, s.uid,
                                       f'{r.lhs.strip()} 算出來是 {r.computed:.4g}，文字寫 {r.op} {r.stated:g}', '程式重算',
                                       text=s.text[:160]))
    return out, stats
