"""Gemini 暫停時由 Claude 代答：要叫 Gemini 的指令改成匯出代答包；模擬專家 B 用 standin.json 補 Gemini 沒答到的卡。"""
import json

from foundry import expert, graph, recheck, simulate, yamlio


def _stand_in(root, active):
    p = root / 'rules' / 'recheck.yaml'
    data = yamlio.read(p)
    data['stand_in'] = {'active': active, 'by': 'claude', 'since': '2026-12-15', 'why': '測試'}
    yamlio.write(p, data)


def test_provider_switches_to_manual(sandbox):
    said = []
    _stand_in(sandbox, True)
    assert recheck.provider_for(None, 'gemini', sandbox, said.append) == 'manual' and said
    assert recheck.provider_for('manual', 'gemini', sandbox, said.append) == 'manual'
    _stand_in(sandbox, False)
    assert recheck.provider_for(None, 'gemini', sandbox, said.append) == 'gemini'


def test_load_b_fills_missing_with_stand_in(tmp_path):
    cards = [{'id': 'r1', 'type': 'rule', 'rule': 'x'}, {'id': 'r2', 'type': 'rule', 'rule': 'y'}]
    (tmp_path / 'gemini.json').write_text(json.dumps({'answers': {'r1': {'answer': '對', 'reason': 'g'}},
                                                      'errors': {'r2': 'HTTP Error 402'}}), encoding='utf-8')
    (tmp_path / 'standin.json').write_text(json.dumps({'model': 'claude（代 Gemini）', 'answers': {
        'r1': {'answer': '要改', 'reason': 's'}, 'r2': {'answer': '要改', 'reason': 's2'}}}), encoding='utf-8')
    B = simulate.load_b(tmp_path, cards)
    assert B['answers']['r1']['reason'] == 'g' and B['source']['r1'] == 'Gemini'      # Gemini 答過的不蓋掉
    assert B['answers']['r2']['reason'] == 's2' and B['source']['r2'] == 'claude（代 Gemini）'
    assert simulate.b_label(B, 'r2') == '模擬專家 B（claude（代 Gemini））'


def test_graph_panel_uses_stand_in(sandbox):
    b = expert.load_batch('graph-002', sandbox)
    rule_ids = [c['id'] for c in b['cards'] if c['type'] == 'rule']
    d = simulate.sim_dir('graph-002', sandbox)
    d.mkdir(parents=True, exist_ok=True)
    A = {'answers': {c['id']: {'answer': '對' if c['type'] == 'rule' else '?', 'reason': 'a'} for c in b['cards']}}
    G = {'answers': {}, 'errors': {i: 'HTTP Error 402' for i in rule_ids}}
    S = {'model': 'claude（代 Gemini）', 'answers': {rule_ids[0]: {'answer': '對', 'reason': 'b'},
                                                    rule_ids[1]: {'answer': '要改', 'reason': 'b'}}}
    for name, v in (('claude.json', A), ('gemini.json', G), ('standin.json', S)):
        (d / name).write_text(json.dumps(v, ensure_ascii=False), encoding='utf-8')
    r = graph.panel('quantum', ['graph-002'], sandbox)
    assert r['agree'] == 1                                   # 只有第一張規則卡兩邊都「對」
    rid = b['cards'][[c['id'] for c in b['cards']].index(rule_ids[0])]['graph_rule']
    assert next(x for x in graph.graph_rules(sandbox)['rules'] if x['id'] == rid)['status'] == '暫定'
    note = r['notes'][rule_ids[1]]
    assert '代 Gemini' in note and '要改' in note
