"""學習模組匯出給 Fab 半導體館：和正本同步、學生看得到的字乾淨、每一型都走得完、實驗的算式和正本同值。"""
import json
import re
import subprocess
from pathlib import Path

import pytest

from foundry import fab_mods as X
from foundry import modules as M

ROOT = Path(__file__).resolve().parents[1]
LV = ['易', '中', '難']
wide = lambda s: sum(.5 if ord(c) < 256 else 1 for c in re.sub(r'<[^>]+>', '', s))


@pytest.fixture(scope='module')
def mods():
    return X.export('semi')['mods']


def strings(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k not in ('k', 'id', 'lp', 'type', 'lv', 'read', 'vars', 'outs', 'code'):
                yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)
    elif isinstance(x, str):
        yield x


def test_file_in_the_page_is_the_export():
    for p, text in X.files('semi').items():
        assert p.read_text(encoding='utf-8') == text, f'{p.name} 過期了，跑 python -m foundry module fab semi'


def test_every_module_is_there_with_a_colleague(mods):
    assert len(mods) == len(M.load('semi')) == 59
    for m in mods:
        assert wide(m['ask']) <= 25 and wide(m['done']) <= 25, m['id']
        assert wide(m['name']) <= 14, m['id']
        assert m['who'] and m['steps'], m['id']


def test_student_never_sees_internal_words(mods):
    bad = re.compile(r'M\d(?!\d)|LP-|F-SEMI|Q[1-4]|學習點|迷思|勝負版|——|(?<!其)他|她|undefined|nan')
    for m in mods:
        for s in strings(m):
            assert not bad.search(s), (m['id'], s)
            assert not re.search(r'不是[^。；？！]{1,24}[，；]\s*(而?是)', s), (m['id'], s)


def test_each_level_has_something_to_do(mods):
    for m in mods:
        for lv in LV:
            st = [s for s in m['steps'] if lv in s.get('lv', LV)]
            assert any(s['k'] in ('q', 'bench', 'write') for s in st), (m['id'], lv)


def test_questions_can_be_answered(mods):
    for m in mods:
        for s in m['steps']:
            if s['k'] != 'q':
                continue
            it, w = s['it'], (m['id'], s['id'])
            assert it.get('why'), w
            if s['use'] == 'prac':
                assert len(it['hints']) >= 1, w
            if it['type'] == 'pick':
                assert 0 <= it['ans'] < len(it['opts']), w
            elif it['type'] == 'num':
                assert .01 <= abs(it['value']) < 1e5 and it['tol'] > 0 and it['unit'], w     # 手機上填得進去
            else:
                assert it['type'] == 'mark' and it['ans'] and len(it['lines']) > len(it['ans']), w


def test_marks_match_the_source_keys():
    src = M.load('semi')
    for m in X.export('semi')['mods']:
        for s in m['steps']:
            if s['k'] == 'q' and s['it']['type'] == 'mark':
                keys = src['MOD-SEMI-' + m['id']]['body']['long_keys' if s['id'] == 'long' else 'keys']
                for i, x in enumerate(s['it']['lines']):                        # 該點的句子都有錯，沒點的都沒藏錯
                    assert (i in s['it']['ans']) == any(k['span'] in x for k in keys), (m['id'], x)


def test_bench_formulas_match_the_source():
    """網頁上的算式（JS）和正本（帶單位的 Python）在每個操作點同值；目標拉得到，而且一開始沒過關。"""
    js = subprocess.run(['node', '-e', '''
      const X = require(process.argv[1]), r = [];
      for (const m of X.mods) for (const s of m.steps) { if (s.k !== 'bench') continue; const f = X.calc[m.id], ks = Object.keys(s.vars), all = o => Object.fromEntries(Object.keys(f).map(k => [k, f[k](o)]));
        const inR = (v, g) => (g.min === undefined || v >= g.min) && (g.max === undefined || v <= g.max), okG = d => { const o = all(d); return inR(o[s.read], s.goal) && Object.entries(s.goal.need || {}).every(([k, g]) => inR(k in d ? d[k] : o[k], g)); };
        const at = i => Object.fromEntries(ks.map(k => [k, s.vars[k].vals ? s.vars[k].vals[i[k] ?? s.vars[k].at] : s.vars[k].fix]));
        const e = { id: m.id, from: at({}), has: ks.every(k => !s.vars[k].vals || s.vars[k].vals.length <= 140) };
        if (s.to) { e.to = { ...at({}), ...s.to }; e.out = all(e.to); e.reach = Object.entries(s.to).every(([k, v]) => s.vars[k].vals ? s.vars[k].vals.includes(v) : s.vars[k].fix === v); }
        else { const mv = ks.filter(k => s.vars[k].vals); e.start = okG(at({})); let n = 0, tot = 0; const go = (i, a) => { if (i === mv.length) { tot++; n += okG(at(a)); return; } s.vars[mv[i]].vals.forEach((_, j) => go(i + 1, { ...a, [mv[i]]: j })); }; go(0, {}); e.n = n; e.tot = tot; }
        r.push(e); }
      console.log(JSON.stringify(r));''', str(ROOT / X.PAGE['semi'])], capture_output=True, text=True, check=True).stdout
    src, rows = M.load('semi'), json.loads(js)
    assert len({r['id'] for r in rows}) == 9
    for r in rows:
        md = src['MOD-SEMI-' + r['id']]['body']['model']
        assert r['has'], r['id']
        if 'to' in r:
            assert r['reach'] and r['from'] != r['to'], r
            env = {**{k: {'value': r['to'][k], 'unit': v.get('unit')} for k, v in md['vars'].items()}, **md['consts']}
            for o, d in md['outputs'].items():
                assert r['out'][o] == pytest.approx(M.value(env, d['calc'], d.get('unit')), rel=1e-6), (r['id'], o)
        else:
            assert not r['start'] and r['n'] > 0, r
