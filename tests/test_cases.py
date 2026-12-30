"""各館共用的證明規則、案子檔與刷不過的檢查（foundry/cases.py、sources/prototypes/shared/）。"""
import json
import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

from foundry import cases

ROOT = Path(__file__).resolve().parents[1]
SHARED = ROOT / 'sources' / 'prototypes' / 'shared'


def node(*args):
    return subprocess.run(['node', *map(str, args)], capture_output=True, text=True, cwd=ROOT, env={**os.environ, 'TZ': 'UTC'})


def test_shared_js():
    """兩館共用核心的單元測試（A1 規格的 22 條，加證明、徽章、極限挑戰、護照）。"""
    r = node('--test', *sorted((ROOT / 'tests' / 'shared').glob('*.test.js')))
    assert r.returncode == 0, r.stdout[-4000:]


def test_rules_data_is_exported_from_proof_yaml():
    """規則只有一份正本：匯出檔和 rules/proof.yaml 對得上。"""
    assert (SHARED / 'rules.data.js').read_text(encoding='utf-8') == cases.rules_js(ROOT)
    y = yaml.safe_load((ROOT / 'rules' / 'proof.yaml').read_text(encoding='utf-8'))
    data = json.loads(re.search(r'NOUS_RULES = (\{.*\});', cases.rules_js(ROOT)).group(1))
    assert data['proof'] == y['proof'] and data['model'] == y['model']


# ---------- 案子檔 → 網頁資料、cases.yaml、內容快照 ----------
def test_quantum_js():
    r = node('--test', *sorted((ROOT / 'tests' / 'quantum').glob('*.test.js')))
    assert r.returncode == 0, r.stdout[-4000:]


@pytest.mark.parametrize('hall', ['quantum', 'semi'])
def test_exports_match_the_case_files(hall):
    """網頁資料和 graph/cases.yaml 都由案子檔匯出，手改會被這裡擋下。"""
    for path, text in cases.exports(hall, ROOT).items():
        assert path.read_text(encoding='utf-8') == text, f'{path.name} 和案子檔對不上，跑 foundry cases build'


def test_repo_cases_have_no_blocks():
    for hall in ('quantum', 'semi'):
        assert [f for f in cases.check(hall, ROOT) if f['level'] == 'block'] == []


@pytest.fixture
def hall(tmp_path):
    """把量子館的案子檔複製一份來弄壞。"""
    import shutil
    for d in ('halls/quantum/cases', 'halls/quantum/cards', 'halls/quantum/graph', 'halls/semi/cases', 'rules'):
        shutil.copytree(ROOT / d, tmp_path / d)
    return tmp_path


def codes(root, h='quantum'):
    return {f['code'] for f in cases.check(h, root) if f['level'] == 'block'}


def edit(root, name, f, h='quantum'):
    p = root / 'halls' / h / 'cases' / f'{name}.yaml'
    d = yaml.safe_load(p.read_text(encoding='utf-8'))
    f(d)
    p.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False), encoding='utf-8')


def _step(d, k):
    return next(x[k] for sc in d['scenes'] for x in sc['steps'] if isinstance(x, dict) and k in x)


def _door(d, k):
    return next(x[k] for x in d['door']['steps'] if isinstance(x, dict) and k in x)


BREAK = {
    '證明題兩版同一個情境': ('G20', 'proof', lambda d: d['items'][2].update(sit=d['items'][0]['sit'])),
    '證明題沒寫情境': ('G20', 'proof', lambda d: d['items'][0].pop('sit')),
    '隔週題沒有原題號': ('G20', 'proof', lambda d: next(i for i in d['items'] if i['ver'] == 'W').pop('src')),
    '這一格沒有任何一幕教過': ('G17', 'c3', lambda d: [c.pop('lp', None) for c in d['cards'].values()]),
    '用到不存在的工具卡': ('G21', 'c0', lambda d: d['scenes'][4]['steps'].append({'card': 'c0.nope'})),
    '貓回話的分類對不上先猜': ('G21', 'c0', lambda d: d['scenes'][4]['steps'].append({'re': 'c0.again', 'typo': []})),
    '選單裡面用到不存在的工具卡': ('G21', 'c3', lambda d: _step(d, 'menu')['items'][0]['do'].append({'card': 'c3.nope'})),
    '拼句子的回話分類對不上': ('G21', 'c0', lambda d: _step(d, 'phrase')['re'].update(typo=[])),
    '貼封條沒有講通時的回話': ('G21', 'c5', lambda d: _step(d, 'seal')['re'].pop('ok')),
    '學生選的句子答案超出範圍': ('G21', 'c0', lambda d: next(x['me'] for sc in d['scenes'] for x in sc['steps'] if isinstance(x, dict) and isinstance(x.get('me'), dict) and 'item' in x['me']).update(ans=9)),
    '工具卡引用沒有問過的題': ('G21', 'c1', lambda d: next(x for sc in d['scenes'] for x in sc['steps'] if isinstance(x, dict) and 'said' in x).update(said='c1.nope')),
    '補救指到不存在的幕': ('G21', 'c3', lambda d: d['redo'].update(pitch=['3-99'])),
    '一行超過二十五個字': ('G22', 'c0', lambda d: d['scenes'][0]['steps'].append(['貓', '字' * 26])),
    '用了破折號': ('G22', 'c0', lambda d: d['scenes'][0]['steps'].append(['貓', '好——吧'])),
    '學姊的話超過二十五個字': ('G22', 'c0', lambda d: d['scenes'][0]['steps'].append(['學姊', '字' * 26])),
    '每章開場的話超過二十五個字': ('G22', 'c1', lambda d: d['intro'].append(['學姊', '字' * 26])),
    '開場用到不存在的工具卡': ('G21', 'c1', lambda d: d['intro'].append({'card': 'c1.nope'})),
    '說成認證': ('G22', 'c0', lambda d: d['door']['steps'].append(['貓', '這是認證。'])),
    '選項的答案超出範圍': ('G21', 'c0', lambda d: d['scenes'][4]['steps'].append({'pick': {'item': 'x', 'kind': 'guess', 'q': '？', 'opts': ['a', 'b'], 'ans': 5}})),
    '算式和答案對不上': ('G23', 'proof', lambda d: next(i for i in d['items'] if i.get('calc')).update(ans_value=12345)),
    '挑戰的錯答案沒標卡在哪': ('G24', 'challenge', lambda d: d['items'][0]['stuck'].popitem()),
    '挑戰用到沒有證明題的學習點': ('G24', 'challenge', lambda d: d['items'][0]['lp'].append('LP-QC-0103')),
    '押注沒有寫結果': ('G21', 'c0', lambda d: _door(d, 'bet').pop('out')),
    '押注沒有記住的代號': ('G21', 'c0', lambda d: _door(d, 'bet').pop('key')),
    '貓押的跟學生一樣': ('G21', 'c0', lambda d: _door(d, 'bet')['opts'][0].update(cat=0)),
    '打賭的結果不在選項裡': ('G21', 'c0', lambda d: _door(d, 'bet').update(ans='nope')),
    '押注不在樓梯口的最後': ('G21', 'c0', lambda d: d['door']['steps'].append(['貓', '等我。'])),
    '回話對不上押的那一個': ('G21', 'c0', lambda d: d['scenes'][0]['steps'].append({'re': 'c0.bet', 'typo': []})),
    '自動存檔點不在一幕的最後': ('G21', 'c1', lambda d: d['scenes'][1]['steps'].append(['貓', '等我。'])),
    '補救沒回到教它的那一幕': ('G21', 'c0', lambda d: d['redo'].update(square=['0-7'])),
    '一句話被半形逗號切開': ('G21', 'c0', lambda d: d['scenes'][0]['steps'].append(['貓', 2, '048 只加倍了一次。'])),
    '紙條的句子被半形逗號切開': ('G21', 'c0', lambda d: d['scenes'][0]['steps'].append({'note': {'by': '箱縫', 't': ['要', 1, '024 個數字。']}})),
}


@pytest.mark.parametrize('name', BREAK)
def test_check_catches(hall, name):
    code, f, how = BREAK[name]
    assert code not in codes(hall)
    edit(hall, f, how)
    assert code in codes(hall)


def test_segments_are_only_what_students_see():
    """抽出來查用字的，只有畫面上的字；條件、分類、代號不算。"""
    import re
    got = [x['text'] for x in cases.segments('quantum', ROOT) if x['path'].startswith('qc.story.')]
    assert not [t for t in got if re.fullmatch(r'[a-z][\w.]*|.*[<>=&].*', t)]
    for t in ('沒人在。', '你根本沒讓它等。急什麼。', '它改口，是因為我[a]。', '重新準備過', '我只看了第 {k} 顆。就一眼。', '貓的箱子，摸起來是溫的。', '關著的時候，我又醒又睡。', '指針頂到底了。', '輸的洗碗。'):
        assert t in got, t
    assert '學姊' not in got and any(x['path'].startswith('qc.story.c1-intro') for x in cases.segments('quantum', ROOT))


def test_story_explains_before_it_asks():
    """先聽懂再動手：每一章第一次動手或作答之前，學姊都先講過話；序章在敲箱子以前只用看的。"""
    for c in cases.load('quantum', ROOT)['ch']:
        flat = (c.get('intro') or []) + [x for sc in c['scenes'] for x in sc['steps']]
        first = next(i for i, x in enumerate(flat) if isinstance(x, dict) and set(x) & {'bench', 'pick', 'phrase', 'slide', 'menu'})
        assert any(isinstance(x, list) and x[0] == '學姊' for x in flat[:first]), c['id']
    c0 = cases.load('quantum', ROOT)['ch'][0]['scenes'][0]
    assert not [x for x in c0['steps'] if isinstance(x, dict) and set(x) & {'me', 'menu', 'bench', 'pick', 'phrase', 'slide', 'bet'}]


def test_naive_is_kept_per_version(hall):
    """沒學過的人答對幾成跟著版本走；題目一改，舊的比例作廢（變回空的，不當成合格）。"""
    from foundry import graph, yamlio
    items = {i['path']: i for i in cases.snapshot('quantum', hall)['items']}
    ids = graph.case_versions(cases.graph_cases('quantum', hall))['c3.p#1']
    yamlio.write(hall / 'halls/quantum/graph/naive.yaml', {'runs': {'c3.p#1': {'sig': graph._naive_sig(items, ids), 'both': .12, 'n': 25, 'items': ids}}})
    pick = lambda: next(s for s in cases.sets('quantum', hall) if s['case'] == 'c3')['vers']
    assert (pick()['A']['naive'], pick()['B']['naive']) == (.12, None)
    edit(hall, 'proof', lambda d: next(i for i in d['items'] if i['case'] == 'c3' and i['ver'] == 'A').update(q='改過的題目？'))
    assert pick()['A']['naive'] is None


def test_naive_pack_supports_number_items():
    from foundry import graph
    pk = graph.naive_packs('quantum', ROOT, n=3)
    chs = [c['id'] for c in cases.load('quantum', ROOT)['ch']]          # 七章，加上加班篇有幾章算幾章
    assert len(chs) >= 7 and set(pk) == {f'{c}.p#{k}' for c in chs for k in (1, 2, 3)}
    assert '填一個數字' in pk['c0.p#1'] and '解說' not in pk['c0.p#1']


def test_catalog_has_no_answers_and_matches_export():
    """護照頁的目錄兩館都有，不帶題目和答案；沒有獨立重標過的跨館能力不畫。"""
    c = cases.catalog(ROOT)
    assert (SHARED / 'catalog.data.js').read_text(encoding='utf-8') == cases.catalog_js(ROOT)
    assert len([u for u in c['units'] if u['hall'] == 'semi']) == 9 and len([u for u in c['units'] if u['hall'] == 'quantum']) >= 8
    assert all(u['lps'] for u in c['units']), '還沒有證明題的單元不畫圓章'
    qc = {s['lp'] for s in cases.load('quantum', ROOT)['slots']}         # 量子館：有證明題的學習點，而且單元有圓章
    names = {x['id'] for x in yaml.safe_load((ROOT / 'halls/quantum/cases/stations.yaml').read_text(encoding='utf-8'))['units']}
    assert sum(len(u['lps']) for u in c['units']) == 41 + len([lp for lp in qc if lp[6:8] in names]) >= 41 + 13
    txt = json.dumps(c, ensure_ascii=False)
    assert '"ans"' not in txt and '"why"' not in txt and '"q"' not in txt
    said = [x['can'] for u in c['units'] for x in u['lps']] + [x['can'] for s in c['sets'] for x in s['slots']]
    assert [t for t in said if not t.startswith('我')] == []      # 護照上兩館都寫成「我……」
    ids = {s['id'] for s in c['sets']}
    assert all(x['star'] in ids for x in c['chal'] if x['star'])


def test_item_naive_rate_reaches_the_page():
    """單題猜中率跟著題目匯出：學習者模型算猜中率要用（shared/learner.js 的 gRate），題目改過就不帶。"""
    runs = yaml.safe_load((ROOT / 'halls/quantum/graph/naive.yaml').read_text(encoding='utf-8'))['runs']
    c0 = next(s for s in cases.sets('quantum', ROOT) if s['case'] == 'c0')
    assert [i['naive_item'] for i in c0['vers']['A']['items']] == list(runs['c0.p#1']['each'].values())


def test_proof_items_can_live_in_several_files(tmp_path):
    """證明題一多，照單元分檔：proof.yaml 以外，proof-*.yaml 的 slots、items 接在後面。"""
    import shutil
    shutil.copytree(ROOT / 'halls' / 'quantum' / 'cases', tmp_path / 'halls' / 'quantum' / 'cases')
    d = tmp_path / 'halls' / 'quantum' / 'cases'
    base = cases.load('quantum', tmp_path)
    (d / 'proof-zz.yaml').write_text('hall: quantum\nslots:\n- {case: c99, slot: s, lp: LP-QC-0402, can: 測試}\n'
                                     'items:\n- {id: zz1, case: c99, slot: s, ver: A, sit: 測試, type: pick, q: 問, opts: [甲, 乙], ans: 0, why: 因為}\n', encoding='utf-8')
    more = cases.load('quantum', tmp_path)
    assert more['slots'][:len(base['slots'])] == base['slots'] and more['slots'][-1]['case'] == 'c99'
    assert more['items'][:len(base['items'])] == base['items'] and more['items'][-1]['id'] == 'zz1'


def test_sets_follow_chapter_order():
    """證明題照單元分檔以後，護照上的順序還是照章的順序，不照檔名。"""
    ids, chs = [s['case'] for s in cases.sets('quantum', ROOT)], [c['id'] for c in cases.load('quantum', ROOT)['ch']]
    assert ids == [c for c in chs if c in ids]
