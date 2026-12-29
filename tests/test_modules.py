"""學習模組：七型的形式規範檢查（rules/modules.yaml）與隔天驗收版的檢查。"""
import copy
import math
import shutil
from pathlib import Path

import pytest

from foundry import modules as M
from foundry import yamlio

ROOT = Path(__file__).resolve().parent.parent
LP = 'LP-SEMI-0301'


@pytest.fixture
def root(tmp_path):
    shutil.copytree(ROOT / 'rules', tmp_path / 'rules')
    (tmp_path / 'halls' / 'semi').mkdir(parents=True)
    shutil.copytree(ROOT / 'halls' / 'semi' / 'graph', tmp_path / 'halls' / 'semi' / 'graph')
    shutil.copytree(ROOT / 'halls' / 'semi' / 'cards', tmp_path / 'halls' / 'semi' / 'cards')
    return tmp_path


HINTS = [{'layer': 1, 'text': '電流進來和出去，中間有沒有地方可以把它變小？'},
         {'layer': 2, 'text': '想想串在中間的電晶體兩端各是多少電壓。'}]


def base(t: str, code: str, body: dict, **kw) -> dict:
    m = {'id': f'MOD-SEMI-0301-{code}', 'type': t, 'hall': 'semi', 'unit': 'u2', 'lp': [LP],
         'moment': '第一次碰到 LDO、以為它會把電流變小的學生', 'flows': ['講解驗收'], 'minutes': 6,
         'misconceptions': ['M1'], 'facts': ['F-SEMI-0030'], 'hints': copy.deepcopy(HINTS),
         'stuck': '預測錯，追問也答不出', 'resolve': '換一個例子後的預測題答對',
         'evidence': {'measure': '中'}, 'events': ['task_completed', 'stuck_marked'], 'body': body,
         'maturity': '假設', 'by': 'test'}
    m.update(kw)
    return m


MC = {'ask': '這顆 LDO 的輸入電流比輸出電流大、小還是一樣？', 'options': ['比較小', '一樣', '比較大'], 'answer': 1,
      'distractors': {0: 'M1', 2: '算錯'}}
MC2 = {'ask': '換成一顆把 12 V 降到 5 V 的穩壓器，送進去的電流和送出去的比起來呢？', 'options': ['變少一半多', '幾乎相同', '變多兩倍'],
       'answer': 1, 'distractors': {0: 'M1', 2: '算錯'}}

GOOD = {
    '講解': base('講解', 'EX', {'predict': MC, 'transfer': MC2,
                              'script': [{'say': '串在中間的電晶體只吃掉電壓。', 'ref': LP}, {'say': '晶圓很薄。', 'ref': 'F-SEMI-0030'}],
                              'figure': {'what': '電路圖', 'shows': '壓差落在電晶體上'}}),
    '閱讀標記': base('閱讀標記', 'RM', {'text': '主管說：LDO 可以把電流變小，所以效率很高。工程師回：電流不變，壓差變成熱。',
                                  'source': '自撰', 'license': '自撰', 'keys': [{'span': 'LDO 可以把電流變小', 'why': '迷思'},
                                                                          {'span': '壓差變成熱', 'why': '正解'}],
                                  'followups': ['這句在說什麼？']}),
    '實驗操作': base('實驗操作', 'LB', {'model': {'vars': {'Vin': {'min': 3.5, 'max': 12, 'unit': 'V', 'default': 5},
                                                   'I': {'min': 0.01, 'max': 1, 'unit': 'A', 'default': 0.1}},
                                          'consts': {'Vo': {'value': 3.3, 'unit': 'V'}},
                                          'outputs': {'P': {'calc': '(Vin - Vo) * I', 'unit': 'W', 'positive': True}},
                                          'premise': '輸出固定 3.3 V'},
                                'tasks': [{'predict': {'ask': '輸入加大，發熱會？', 'options': ['變少', '不變', '變多'], 'answer': 2},
                                           'set': {'Vin': 12, 'I': 0.5}, 'read': 'P', 'answer': 4.35}],
                                'control_hint': '先固定電流，只動輸入電壓'}),
    '解題': base('解題', 'SV', {'problem': {'scene': 'LDO 把 5 V 降成 3.3 V，電流 0.2 A。', 'ask': '發熱多少 W？',
                                        'vars': {'Vin': {'value': 5, 'unit': 'V'}, 'Vo': {'value': 3.3, 'unit': 'V'}, 'I': {'value': 0.2, 'unit': 'A'}},
                                        'calc': '(Vin - Vo) * I', 'unit': 'W', 'answer': 0.34},
                              'steps': ['先算落在電晶體上的電壓', '再乘上流過的電流'],
                              'example': {'vars': {'Vin': {'value': 12, 'unit': 'V'}, 'Vo': {'value': 5, 'unit': 'V'}, 'I': {'value': 0.1, 'unit': 'A'}},
                                          'calc': '(Vin - Vo) * I'},
                              'errors': [{'text': '用 Vin × I', 'mis': '算錯'}]}),
    '情境決策': base('情境決策', 'DC', {'scene': '感測器板子上的 LDO 燙手，主管要你處理。',
                                  'options': [{'text': '換架構改用切換式降壓', 'best': True},
                                              {'text': '換一顆標榜高效率的 LDO', 'mis': 'M1'},
                                              {'text': '把負載電流降一半就沒事', 'consequence': '產品功能變差'}],
                                  'reason_prompt': '為什麼？',
                                  'transfer': {'scene': '另一塊伺服器電源板，從 12 伏降到 1 伏、電流十安培，散熱片已經最大。',
                                               'options': [{'text': '改用切換式降壓', 'best': True},
                                                           {'text': '換高效率 LDO', 'mis': 'M1'},
                                                           {'text': '加大散熱片', 'consequence': '已經最大'}]}}),
    '探索': base('探索', 'XP', {'places': [{'name': '電源輸入', 'clue': '量到 5 V'}, {'name': '輸出端', 'clue': '量到 3.3 V'},
                                       {'name': '電流表', 'clue': '進出都是 0.3 A'}],
                              'needs': ['電源輸入', '電流表'],
                              'question': {'ask': '熱從哪裡來？', 'options': ['電流變小時放出', '壓差乘上電流', '負載太輕'], 'answer': 1,
                                           'distractors': {0: 'M1', 2: '無關'}}}),
    '製作／表達': base('製作／表達', 'MK', {'prompt': '跟新來的同事解釋為什麼 LDO 會燙',
                                      'scaffold': ['先講電流', '再講電壓', '最後講熱'],
                                      'example': {'case': '水龍頭半開時水壓降在閥門上，閥門會被沖得震動'},
                                      'checklist': [{'item': '說到電流不變', 'look_for': '電流一樣'},
                                                    {'item': '說到壓差', 'look_for': '壓差'},
                                                    {'item': '說到變成熱', 'look_for': '熱'}],
                                      'signal': 'practice_only'}),
}


def write(root, *mods):
    d = root / 'halls' / 'semi' / 'modules'
    d.mkdir(parents=True, exist_ok=True)
    for m in mods:
        yamlio.write(d / f'{m["id"]}.yaml', m)


def codes(root):
    return [(f['code'], f['level']) for f in M.check('semi', root)]


@pytest.mark.parametrize('t', list(GOOD))
def test_good_module_of_each_type_passes(root, t):
    write(root, GOOD[t])
    f = [x for x in M.check('semi', root) if x['level'] == 'block']
    assert f == []


def test_missing_fields_and_bad_ids_block(root):
    m = copy.deepcopy(GOOD['講解'])
    del m['moment']
    m['id'] = 'MOD-SEMI-0301-SV'
    write(root, m)
    c = codes(root)
    assert ('M1', 'block') in c and ('M9', 'block') in c


def test_hint_leaking_answer_blocks(root):
    m = copy.deepcopy(GOOD['解題'])
    m['hints'][1]['text'] = '答案是 0.34 W'
    write(root, m)
    assert ('M4', 'block') in codes(root)


def test_steps_with_final_number_block(root):
    m = copy.deepcopy(GOOD['解題'])
    m['body']['steps'].append('算出 0.34')
    write(root, m)
    assert ('M7', 'block') in codes(root)


def test_example_must_change_numbers(root):
    m = copy.deepcopy(GOOD['解題'])
    m['body']['example']['vars']['I']['value'] = 0.2
    write(root, m)
    assert any(f['code'] == 'M7' and '換數字' in f['msg'] for f in M.check('semi', root))


def test_lab_sweep_catches_unphysical(root):
    m = copy.deepcopy(GOOD['實驗操作'])
    m['body']['model']['vars']['Vin']['min'] = 1.0       # 低於 3.3 V：發熱變負的
    write(root, m)
    assert any('不合物理' in f['msg'] for f in M.check('semi', root))


def test_lab_reading_must_match_program(root):
    m = copy.deepcopy(GOOD['實驗操作'])
    m['body']['tasks'][0]['answer'] = 5.0
    write(root, m)
    assert any('程式算' in f['msg'] for f in M.check('semi', root))


def test_decision_needs_exactly_one_best_and_mapped_options(root):
    m = copy.deepcopy(GOOD['情境決策'])
    m['body']['options'][1]['best'] = True
    del m['body']['options'][2]['consequence']
    write(root, m)
    msgs = [f['msg'] for f in M.check('semi', root)]
    assert any('剛好一個 best' in s for s in msgs) and any('沒有對到迷思或後果' in s for s in msgs)


def test_explore_single_clue_cannot_leak(root):
    m = copy.deepcopy(GOOD['探索'])
    m['body']['places'][2]['clue'] = '答案就是壓差乘上電流'
    write(root, m)
    assert any('洩了結論' in f['msg'] for f in M.check('semi', root))


def test_make_must_be_practice_only(root):
    m = copy.deepcopy(GOOD['製作／表達'])
    m['body']['signal'] = 'scored'
    m['body']['checklist'] = m['body']['checklist'][:2]
    write(root, m)
    msgs = [f['msg'] for f in M.check('semi', root)]
    assert any('practice_only' in s for s in msgs) and any('3–6' in s for s in msgs)


def test_read_mark_spans_must_be_in_text(root):
    m = copy.deepcopy(GOOD['閱讀標記'])
    m['body']['keys'][0]['span'] = '原文裡沒有的句子'
    m['body']['license'] = ''
    write(root, m)
    msgs = [f['msg'] for f in M.check('semi', root)]
    assert any('不是原文' in s for s in msgs) and any('授權' in s for s in msgs)


def test_evidence_must_point_to_a_measure_and_events_neutral(root):
    m = copy.deepcopy(GOOD['講解'])
    m['evidence'] = {'measure': '超難'}
    m['events'] = ['task_completed', 'acceptance_passed']
    m['win'] = {'rule': '…', 'events': ['stuck_resolved']}
    write(root, m)
    c = codes(root)
    assert ('M5', 'block') in c and c.count(('M6', 'block')) == 2


def test_module_text_too_close_to_measure_blocks(root):
    node = yamlio.read(root / 'halls' / 'semi' / 'graph' / f'{LP}.yaml')
    mid = next(x for x in node['measure'] if x['level'] == '中')
    m = copy.deepcopy(GOOD['講解'])
    m['body']['predict']['ask'] = mid['scene'] + mid['ask']
    write(root, m)
    assert ('M8', 'block') in codes(root)


def std_file(root, versions):
    p = M.std_path('semi', LP, root)
    p.parent.mkdir(parents=True, exist_ok=True)
    yamlio.write(p, {'lp': LP, 'label': M.STD_LABEL, 'versions': versions})


def tt(i, scene):
    return {'id': f'STD-SEMI-0301-{i}', 'format': 'two_tier', 'scene': scene, 'ask': '發熱會怎樣？',
            'options': ['變少', '差不多', '變多'], 'answer': 1, 'distractors': {0: 'M1', 2: '算錯'},
            'reasons': ['電流變小', '壓差和電流都沒變', '新零件更熱'], 'reason_answer': 1}


def test_std_three_parallel_versions_pass(root):
    std_file(root, [tt(1, '無人機飛控板上，穩壓晶片把電池的 7.4 伏降成 3.3 伏。'),
                    tt(2, '醫療感測貼片的電源從 4.2 伏的鋰電池取電，經過一顆線性穩壓器。'),
                    tt(3, '路由器主板用一顆線性穩壓器替記憶體供電，主電源是 12 伏。')])
    assert [f for f in M.check('semi', root) if f['level'] == 'block'] == []


def test_std_sits_with_modules_and_must_be_labelled(root):
    vs = [tt(1, '無人機飛控板上，穩壓晶片把電池的 7.4 伏降成 3.3 伏。'),
          tt(2, '醫療感測貼片的電源從 4.2 伏的鋰電池取電，經過一顆線性穩壓器。'),
          tt(3, '路由器主板用一顆線性穩壓器替記憶體供電，主電源是 12 伏。')]
    std_file(root, vs)
    assert M.std_path('semi', LP, root).parent == root / 'halls' / 'semi' / 'modules'
    assert LP in M.load_std('semi', root) and all(k.startswith('MOD-') for k in M.load('semi', root))
    yamlio.write(M.std_path('semi', LP, root), {'lp': LP, 'versions': vs})
    assert ('S7', 'block') in {(f['code'], f['level']) for f in M.check('semi', root)}


def test_std_checks_versions_similarity_and_guessing(root):
    s = '無人機飛控板上，穩壓晶片把電池的 7.4 伏降成 3.3 伏。'
    v = [tt(1, s), tt(2, s)]
    v[1]['reasons'] = v[1]['reasons'][:2]
    std_file(root, v)
    c = {f['code'] for f in M.check('semi', root) if f['level'] == 'block'}
    assert {'S1', 'S2', 'S4'} <= c


def test_std_must_not_reuse_a_question_the_fab_game_shows(root):
    """隔天驗收版要是沒看過的情境：和 Fab 遊戲裡任何一題太像就擋；同一個學習點、情境相近的提醒。"""
    shutil.copytree(ROOT / 'halls' / 'semi' / 'fab', root / 'halls' / 'semi' / 'fab')
    from foundry import fab_src
    shown = fab_src.shown('semi', root)
    assert len(shown) > 500 and all(lp and where and text for lp, where, text in shown)
    same = next(t for lp, w, t in shown if lp == LP and 'proof' in w)
    near = next(t for lp, w, t in shown if lp == LP and 'meas' in w)
    std_file(root, [tt(1, same.replace('發熱', '溫度')), tt(2, near[:len(near) * 2 // 3] + '換一顆新的穩壓晶片。'), tt(3, '路由器主板用一顆線性穩壓器替記憶體供電，主電源是 12 伏。')])
    got = {(f['level'], f['msg'].split(' ')[0]) for f in M.check('semi', root) if f['code'] == 'S3'}
    assert ('block', 'STD-SEMI-0301-1') in got and ('warn', 'STD-SEMI-0301-2') in got and not any(v == 'STD-SEMI-0301-3' for _, v in got)

def test_std_guess_rate_two_choice_fails(root):
    v = [tt(i, sc) for i, sc in enumerate(['甲廠的感測板電源設計說明', '乙廠的伺服器記憶體供電', '丙廠穿戴裝置的電池管理'], 1)]
    for x in v:                     # 二選一＋二選一：亂猜一版 1/4，兩版都對 1/16 > 5%
        x['options'] = x['options'][:2]
        x['answer'] = 1
        x['distractors'] = {0: 'M1'}
        x['reasons'] = x['reasons'][:2]
        x['reason_answer'] = 1
    std_file(root, v)
    c = {f['code'] for f in M.check('semi', root) if f['level'] == 'block'}
    assert 'S6' in c


def test_solve_packet_hides_answers_and_compare(root):
    write(root, GOOD['情境決策'], GOOD['解題'])
    pk = M.solve_packet('semi', root)
    assert 'best' not in pk and '0.34' not in pk
    ans = {'answers': {'MOD-SEMI-0301-DC#main': {'answer': 0}, 'MOD-SEMI-0301-DC#transfer': {'answer': 1},
                       'MOD-SEMI-0301-SV#problem': {'answer': 0.34}}}
    r = M.solve_compare('semi', ans, root)
    assert sorted(r['match']) == ['MOD-SEMI-0301-DC#main', 'MOD-SEMI-0301-SV#problem']
    assert r['mismatch'] == ['MOD-SEMI-0301-DC#transfer']


def test_solve_only_takes_the_named_learning_points(root):
    write(root, GOOD['情境決策'], GOOD['解題'])
    assert len(M.solve_items('semi', root, only=['0301'])) == 3
    assert M.solve_items('semi', root, only=['0999']) == []


def test_std_answer_number_inside_module_text_is_warned(root):
    m = copy.deepcopy(GOOD['講解'])
    m['body']['script'][0]['say'] = m['body']['script'][0]['say'] + '例如發熱少了 30%。'
    write(root, m)
    vs = [tt(i, s) for i, s in enumerate(['無人機飛控板上，穩壓晶片把電池的 7.4 伏降成 3.3 伏。',
                                         '醫療感測貼片的電源從 4.2 伏的鋰電池取電，經過一顆線性穩壓器。',
                                         '路由器主板用一顆線性穩壓器替記憶體供電，主電源是 12 伏。'], 1)]
    vs[0]['options'] = ['少了 30%', '差不多', '變多']
    vs[0]['answer'] = 0
    vs[0]['distractors'] = {1: 'M1', 2: '算錯'}
    std_file(root, vs)
    assert ('S8', 'warn') in {(f['code'], f['level']) for f in M.check('semi', root)}


def test_balance_moves_answers_and_keeps_links(root):
    write(root, GOOD['講解'], GOOD['情境決策'])
    vs = [tt(i, s) for i, s in enumerate(['無人機飛控板上，穩壓晶片把電池的 7.4 伏降成 3.3 伏。',
                                         '醫療感測貼片的電源從 4.2 伏的鋰電池取電，經過一顆線性穩壓器。',
                                         '路由器主板用一顆線性穩壓器替記憶體供電，主電源是 12 伏。'], 1)]
    std_file(root, vs)
    before = {v['id']: (v['options'][v['answer']], v['reasons'][v['reason_answer']],
                        {v['options'][int(i)]: x for i, x in v['distractors'].items()}) for v in vs}
    M.balance('semi', root)
    after = M.load_std('semi', root)[LP]['versions']
    for v in after:
        assert before[v['id']] == (v['options'][v['answer']], v['reasons'][v['reason_answer']],
                                   {v['options'][int(i)]: x for i, x in v['distractors'].items()})
    assert M.balance('semi', root) == {'modules': 0, 'std': 0}          # 重跑不再動
    dc = M.load('semi', root)['MOD-SEMI-0301-DC']['body']
    assert sum(1 for o in dc['options'] if o.get('best')) == 1
    assert not [f for f in M.check('semi', root) if f['level'] == 'block']


def test_export_has_lab_table_and_solved_answers(root):
    lab = copy.deepcopy(GOOD['實驗操作'])
    write(root, lab, GOOD['解題'])
    d = M.export('semi', root)
    b = d['modules'][lab['id']]['body']['_lab']
    assert b['stops'] and len(b['table']) == math.prod(len(v) for v in b['stops'].values())
    assert all(isinstance(x, float) for row in b['table'].values() for x in row.values())
    assert d['modules']['MOD-SEMI-0301-SV']['body']['problem']['_answer'] > 0
    assert d['by_lp'][LP] and 'window.NOUS_MODS' in M.export_js('semi', root)


# ---------- 學習工具箱（四象限）：steps 四欄位與各型要補的段落 ----------
def tb_steps(*rows):
    return [{'part': p, 'quad': q, 'use': '練習', 'est_sec': s, 'm': list(b)} for p, q, s, b in rows]


def tb(t: str) -> dict:
    """GOOD 的模組補上工具箱的段落與 steps（各型一個好例子）。"""
    m = copy.deepcopy(GOOD[t])
    b = m['body']
    if t == '情境決策':
        b['demo'] = {'scene': '手機充電板上的 LDO 把 5 V 降到 1.2 V、0.5 A，摸起來很燙。',
                     'criteria': ['先算壓差乘電流是多少瓦', '再看封裝散得掉幾瓦'], 'choice': '改用切換式降壓',
                     'why': '壓差 3.8 V 乘 0.5 A 約 1.9 W，小封裝散不掉'}
        b['scaffold'] = {'scene': '藍牙耳機的 LDO 從 3.7 V 降到 1.8 V、電流 0.2 A，外殼發燙。',
                         'criteria': [{'ask': '落在 LDO 上的電壓是多少？', 'options': ['1.8 V', '1.9 V', '3.7 V'], 'answer': 1, 'hint': '輸入減輸出'},
                                      {'ask': '變成熱的功率大約？', 'options': ['0.04 W', '0.38 W', '0.74 W'], 'answer': 1, 'hint': '壓差乘電流'}],
                         'options': [{'text': '改用切換式降壓', 'best': True}, {'text': '換高效率 LDO', 'mis': 'M1'},
                                     {'text': '電流減半', 'consequence': '功能變差'}]}
        m['steps'] = tb_steps(('demo', 'Q1', 90, '低'), ('scaffold', 'Q3', 120, '低'),
                              ('scene', 'Q4', 120, '中高'), ('transfer', 'Q4', 90, '高'))
    elif t == '講解':
        chk = {'ask': '電晶體吃掉的是什麼？', 'options': ['電流', '電壓', '電阻'], 'answer': 1, 'hint': '進出的電流一樣嗎？'}
        b['segments'] = [{'lines': [0], 'key': True, 'check': chk},
                         {'lines': [1], 'check': {'ask': '晶圓厚還是薄？', 'options': ['很厚', '很薄', '看廠牌'], 'answer': 1, 'hint': '回頭看第二句'}}]
        b['transfer_easy'] = {'ask': '手電筒的燈泡和電阻串在一起，流過兩者的電流哪個大？', 'options': ['燈泡', '一樣', '電阻'],
                              'answer': 1, 'distractors': {0: 'M1', 2: '算錯'}}
        b['transfer_hard'] = {'ask': '兩顆串聯的穩壓器從 12 V 一路降到 1 V，最後一顆送出 2 A，第一顆吃進多少電流？',
                              'options': ['大約 2 A', '超過 20 A', '不到 0.2 A'], 'answer': 0, 'distractors': {1: '算錯', 2: 'M1'}}
        m['steps'] = tb_steps(('predict', 'Q4', 30, '低中高'), ('segments.0', 'Q1', 100, '低中'), ('segments.0.check', 'Q3', 30, '低'),
                              ('segments.1', 'Q1', 100, '低'), ('segments.1.check', 'Q3', 30, '低'),
                              ('transfer_easy', 'Q4', 40, '低'), ('transfer', 'Q4', 40, '中'), ('transfer_hard', 'Q4', 40, '高'))
    elif t == '閱讀標記':
        b['demo'] = {'text': '報告：穩壓器把 9 V 降到 5 V，所以電流也少了四成。', 'span': '電流也少了四成', 'why': '串聯的電流不變'}
        b['range_hints'] = [{'key': 0, 'within': '主管說：LDO 可以把電流變小'}, {'key': 1, 'within': '工程師回：電流不變，壓差變成熱'}]
        b['long_text'] = '週報：LDO 可以把電流變小，所以效率很高。換成 buck 之後電流也變小。測得外殼 70 度，壓差變成熱。'
        b['long_keys'] = [{'span': 'LDO 可以把電流變小', 'why': '迷思'}, {'span': '換成 buck 之後電流也變小', 'why': '輸入電流其實變小但原因不同'}]
        m['steps'] = tb_steps(('demo', 'Q1', 60, '低'), ('range_hints', 'Q3', 120, '低'), ('text', 'Q4', 120, '中'), ('long_text', 'Q4', 180, '高'))
    elif t == '解題':
        v = lambda vin, vo, i: {'Vin': {'value': vin, 'unit': 'V'}, 'Vo': {'value': vo, 'unit': 'V'}, 'I': {'value': i, 'unit': 'A'}}
        b['problem_easy'] = {'scene': 'LDO 把 4 V 降成 3 V，電流 1 A。', 'ask': '發熱多少 W？', 'vars': v(4, 3, 1),
                             'calc': '(Vin - Vo) * I', 'unit': 'W', 'answer': 1}
        b['problem_hard'] = {'scene': 'LDO 把 9 V 降成 1.8 V，電流 0.35 A。', 'ask': '發熱多少 W？', 'vars': v(9, 1.8, 0.35),
                             'calc': '(Vin - Vo) * I', 'unit': 'W', 'answer': 2.52}
        m['steps'] = tb_steps(('example', 'Q1', 90, '低'), ('problem_easy', 'Q3', 120, '低'), ('problem', 'Q4', 120, '中'), ('problem_hard', 'Q4', 150, '高'))
    elif t == '實驗操作':
        b['goals'] = [{'ask': '只動電流，把發熱調到 1 W 以上', 'lock': ['Vin'], 'read': 'P', 'min': 1, 'max': 5}]
        m['steps'] = tb_steps(('model', 'Q2', 90, '低'), ('tasks', 'Q3', 120, '低中'), ('goals', 'Q4', 120, '中高'))
    elif t == '探索':
        b['guide'] = {'text': '先看電源輸入和電流表兩站', 'places': ['電源輸入', '電流表']}
        m['steps'] = tb_steps(('guide', 'Q3', 30, '低'), ('places', 'Q2', 240, '低中高'), ('question', 'Q4', 60, '低中高'))
    elif t == '製作／表達':
        for c in b['checklist']:
            c.update({'pass': f'有寫到{c["item"][2:]}', 'fail': '只寫了它很燙'})
        m['steps'] = tb_steps(('example', 'Q1', 60, '低'), ('scaffold', 'Q3', 240, '低中'), ('prompt', 'Q4', 240, '高'))
    return m


def blocks(root, code):
    return [f for f in M.check('semi', root) if f['code'] == code and f['level'] == 'block']


@pytest.mark.parametrize('t', list(GOOD))
def test_toolbox_module_of_each_type_passes(root, t):
    write(root, tb(t))
    assert [x for x in M.check('semi', root) if x['level'] == 'block'] == []


@pytest.mark.parametrize('field,bad', [('quad', 'Q5'), ('use', '量測'), ('part', 'nope'), ('est_sec', 0), ('m', ['超高']),
                                       ('lp', 'LP-SEMI-0101')])
def test_step_fields_block(root, field, bad):
    m = tb('情境決策')
    m['steps'][0][field] = bad
    write(root, m)
    assert blocks(root, 'T1')


@pytest.mark.parametrize('t,key', [('情境決策', 'scaffold'), ('講解', 'segments'), ('閱讀標記', 'long_text'),
                                   ('解題', 'problem_hard'), ('實驗操作', 'goals'), ('探索', 'guide')])
def test_toolbox_parts_required_when_steps(root, t, key):
    m = tb(t)
    del m['body'][key]
    m['steps'] = [s for s in m['steps'] if not s['part'].startswith(key)]
    write(root, m)
    assert blocks(root, 'T2')


def test_explain_segment_too_long_or_check_without_hint_blocks(root):
    m = tb('講解')
    m['steps'][1]['est_sec'] = 150
    write(root, m)
    assert blocks(root, 'T3')
    m = tb('講解')
    del m['body']['segments'][1]['check']['hint']
    write(root, m)
    assert blocks(root, 'T3')
    m = tb('講解')
    m['body']['segments'][1]['lines'] = []          # 第二句講稿不在任何一段
    write(root, m)
    assert blocks(root, 'T2')


def test_scaffold_and_versions_are_checked(root):
    m = tb('情境決策')
    m['body']['scaffold']['options'][1]['best'] = True
    write(root, m)
    assert blocks(root, 'T2')
    m = tb('閱讀標記')
    m['body']['range_hints'][0]['within'] = '工程師回：電流不變'     # 沒包住第 0 處錯
    write(root, m)
    assert blocks(root, 'T2')
    m = tb('解題')
    m['body']['problem_easy']['answer'] = 3
    write(root, m)
    assert blocks(root, 'T2')
    m = tb('探索')
    m['body']['guide']['places'] = ['輸出端']                     # 不在 needs
    write(root, m)
    assert blocks(root, 'T2')
    m = tb('製作／表達')
    del m['body']['checklist'][0]['fail']
    write(root, m)
    assert blocks(root, 'T2')


def test_lab_goal_must_be_reachable_and_not_met_at_default(root):
    m = tb('實驗操作')
    m['body']['goals'][0].update(min=50, max=60)                 # 刻度裡調不到
    write(root, m)
    assert blocks(root, 'T5')
    m = tb('實驗操作')
    m['body']['goals'][0].update(min=0, max=1)                   # 預設值（0.17 W）就已達標
    write(root, m)
    assert blocks(root, 'T5')


def test_unit_passive_share_far_from_curve_warns(root):
    write(root, tb('情境決策'))                                  # 低 m 只有 43% passive，曲線要 70%
    assert any(f['code'] == 'T4' and f['level'] == 'warn' for f in M.check('semi', root))


def test_new_parts_go_into_blind_solve_and_export_fills_lp(root):
    write(root, tb('解題'))
    ids = {it['id'] for it in M.solve_items('semi', root)}
    assert {'MOD-SEMI-0301-SV#problem_easy', 'MOD-SEMI-0301-SV#problem_hard'} <= ids
    st = M.export('semi', root)['modules']['MOD-SEMI-0301-SV']['steps']
    assert all(s['lp'] == LP for s in st)


# ---------- 單元題卡（UNIT-<單元>）：原型單元題的用途標記＋每個學習點一題起點題 ----------
U5 = ['LP-SEMI-0601', 'LP-SEMI-0602', 'LP-SEMI-0603', 'LP-SEMI-0604', 'LP-SEMI-0605', 'LP-SEMI-0606']


def unit_root(root):
    """快照放兩題 u5 的原型題（一題驗收、一題練習），單元題卡標好、每個學習點一題起點題。"""
    import json
    c = root / 'halls' / 'semi' / 'content'
    c.mkdir(parents=True, exist_ok=True)
    items = [{'path': 'u5.proof[1].items.A', 'stem': '同樣的劑量，分布得深，濃度？'},
             {'path': 'u5.see[1].gaps[0]', 'stem': '片電阻偏高，摻雜怎麼了？'},
             {'path': 'u5.frontier.steps[0].gaps[0]@v1', 'stem': '變體不另標'}]
    (c / 'semi_v3.json').write_text(json.dumps({'items': items}, ensure_ascii=False), encoding='utf-8')
    start = [{'id': f'START-SEMI-{lid[-4:]}-1', 'lp': lid, 'ask': f'起點題 {i}：第 {i} 種完全不一樣的問法，和量測題不像',
              'options': ['對', '錯', '看情況'], 'answer': 0, 'distractors': {1: 'M1', 2: 'M2'}, 'est_sec': 30}
             for i, lid in enumerate(U5)]
    u = {'unit': 'u5', 'label': '計分題（起點題）', 'content': 'semi_v3', 'start': start,
         'items': [{'from': 'u5.proof[1].items.A', 'role': '驗收', 'lp': 'LP-SEMI-0601', 'quad': 'Q4', 'use': '量測', 'est_sec': 40},
                   {'from': 'u5.see[1].gaps[0]', 'role': '練習', 'lp': 'LP-SEMI-0602', 'quad': 'Q4', 'use': '練習', 'est_sec': 40}]}
    d = root / 'halls' / 'semi' / 'modules'
    d.mkdir(parents=True, exist_ok=True)
    yamlio.write(d / 'UNIT-u5.yaml', u)
    return u


def write_unit(root, u):
    yamlio.write(root / 'halls' / 'semi' / 'modules' / 'UNIT-u5.yaml', u)


def test_unit_card_good_passes_and_start_items_go_into_blind_solve(root):
    unit_root(root)
    assert [f for f in M.check('semi', root) if f['code'].startswith('U')] == []
    ids = {it['id'] for it in M.solve_items('semi', root, only=['0601'])}
    assert 'START-SEMI-0601-1' in ids


@pytest.mark.parametrize('field,bad', [('from', 'u5.nope'), ('role', '暖身'), ('use', '練習'), ('quad', 'Q3'),
                                       ('est_sec', 0), ('lp', 'LP-SEMI-0101'), ('lp', 'LP-SEMI-0603')])
def test_unit_item_tags_block(root, field, bad):
    u = unit_root(root)
    u['items'][0][field] = bad                                   # 0601 的驗收題：lp 要和學習點卡的 proof 一致
    write_unit(root, u)
    assert blocks(root, 'U1')


def test_unit_item_without_lp_blocks_unless_role_allows(root):
    u = unit_root(root)
    del u['items'][1]['lp']
    write_unit(root, u)
    assert blocks(root, 'U1')
    u['items'][1].update(role='先猜', use='先猜')
    write_unit(root, u)
    assert not blocks(root, 'U1')


def test_every_prototype_item_of_the_unit_is_tagged_once(root):
    u = unit_root(root)
    u['items'].pop()
    write_unit(root, u)
    assert blocks(root, 'U2')
    u = unit_root(root)
    u['items'].append(dict(u['items'][0]))
    write_unit(root, u)
    assert blocks(root, 'U2')


def test_start_items_one_per_lp_with_mapped_distractors(root):
    u = unit_root(root)
    u['start'].pop()                                             # 0606 沒有起點題
    write_unit(root, u)
    assert blocks(root, 'U3')
    u = unit_root(root)
    u['start'][0]['distractors'] = {1: 'M9', 2: 'M2'}            # M9 不在學習點的迷思裡
    write_unit(root, u)
    assert blocks(root, 'U3')
    u = unit_root(root)
    lp = __import__('foundry.graph', fromlist=['lps']).lps('semi', root)['LP-SEMI-0601']
    u['start'][0]['ask'] = lp['measure'][0]['ask']               # 和量測題一樣：起點題會洩題
    write_unit(root, u)
    assert blocks(root, 'U3')


def test_unit_card_without_scoring_label_blocks(root):
    u = unit_root(root)
    del u['label']
    write_unit(root, u)
    assert blocks(root, 'U1')


def test_predict_is_optional_for_explain_and_lab(root):
    """core.md：先猜再動手是設計選項。講解、實驗操作不先預測也不擋；有寫預測就照格式檢查。"""
    ex, lb = copy.deepcopy(GOOD['講解']), copy.deepcopy(GOOD['實驗操作'])
    del ex['body']['predict']
    del lb['body']['tasks'][0]['predict']
    write(root, ex, lb)
    assert [f for f in M.check('semi', root) if f['level'] == 'block'] == []
    lb['body']['tasks'][0]['predict'] = {'ask': '會變大嗎？'}      # 有寫就要是選擇題
    write(root, lb)
    assert blocks(root, 'M7')
