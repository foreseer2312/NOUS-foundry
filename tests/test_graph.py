"""知識圖譜產線：節點、程式檢查、缺口、跨館合併、比對分流、規則、回存。"""
import json
import re

from foundry import graph, yamlio


def test_nodes_load_and_ids(clean_root):
    spec = graph.spec(clean_root)
    nodes = graph.lps('quantum', clean_root)
    assert len(nodes) == 51                                   # 36 個目標，9 個拆成兩件事，另 6 個只由標準版驗收
    assert all(re.match(spec['ids']['lp'], k) for k in nodes)
    assert all(re.match(spec['ids']['tool'], k) for k in graph.tools(clean_root))
    st = graph.starts(clean_root)
    assert len(st) == 22                                      # 案子共用 1（ST-0022，頁面沒有起點題）＋量子館 10（g14：ST-0002 退役、留節點與理由，換上 ST-0010）＋半導體館 11（R-SG-1：ST-0015、0017 退役，換上 0020、0021）
    assert sum(bool(s.get('retired')) for s in st.values()) == 3
    assert sum(any(a['page'] == 'quantum_v3' for a in s.get('aliases', [])) for s in st.values()) == 9   # 退役的 ST-0002 沒有別名
    assert sorted(k for k, v in st.items() if any(a['page'] == 'quantum_v3' for a in v.get('aliases', []))) == [f'ST-{i:04d}' for i in (1, 3, 4, 5, 6, 7, 8, 9, 10)]
    assert sorted(k for k, v in st.items() if any(a['page'] == 'semi_v3' for a in v.get('aliases', []))) == [f'ST-{i:04d}' for i in (11, 12, 13, 14, 16, 18, 19, 20, 21)]
    assert st['ST-0002'].get('retired') and not st['ST-0002'].get('aliases')
    # 每題驗收題剛好對到一個學習點；學習點的驗收題都在頁面上
    f = graph.check('quantum', clean_root)
    assert not [x for x in f if x['code'] in ('G0', 'G1', 'G2', 'G8') and x['level'] == 'block']


SPEC_FIELDS = ('measure', 'misconceptions', 'measures_other')


def _strip_spec(root):
    for p in sorted((root / 'halls/quantum/graph').glob('LP-*.yaml')):
        n = yamlio.read(p)
        if any(k in n for k in SPEC_FIELDS):
            yamlio.write(p, {k: v for k, v in n.items() if k not in SPEC_FIELDS})


def test_spec_check_blocks_until_measure_items_exist(sandbox):
    _strip_spec(sandbox)
    f = graph.check('quantum', sandbox)
    g3 = [x for x in f if x['code'] == 'G3' and x['level'] == 'block']
    assert len(g3) == 51 and all('量測題' in x['msg'] and '迷思' in x['msg'] and '量到別的能力' in x['msg'] for x in g3)


def test_gaps_reproduce_sim100(clean_root):
    """試點的通過標準：圖譜自己標出 dB 與 e 的次方是高一生的硬先備缺口。"""
    g = graph.gaps('quantum', clean_root)
    by, kind = {}, {}
    for x in g:
        by.setdefault(x['node'], set()).add(x['unit'])
        kind[x['node']] = x['kind']
    assert {'TL-0007', 'TL-0005'} <= set(by)
    assert by['TL-0007'] == {'u4'}                 # 微波控制
    assert 'u7' in by['TL-0005']                   # 編譯
    # 2026-12-15 核對 108 課綱：e 在數B（高二）才教 → 超出；分貝課綱條文沒有、手冊建議在高一常用對數當例子 → 不保證
    assert kind['TL-0005'] == '超出' and kind['TL-0007'] == '不保證'
    # 核對時多抓到的：E = hf 的必修物理排在高一或高二，各校不同 → 不保證（頁面有工具卡）
    assert set(by) - {'TL-0007', 'TL-0005'} <= {'TL-0002', 'ST-0002'}
    assert all(x['taught_on_page'] for x in g)
    # 單元 6 的 ln 題目把值給了：不算硬用到，所以不是缺口（sim100 也沒有說它最低）
    assert not [x for x in g if x['node'] == 'TL-0004']


def test_tools_merge_across_halls(clean_root):
    t = graph.tools(clean_root)
    alias = {(a['page'], a['code']): k for k, v in t.items() for a in v['aliases']}
    assert alias[('semi_v3', 'T1')] == alias[('quantum_v3', 'T1')] == 'TL-0001'
    assert alias[('semi_v3', 'T7')] == alias[('quantum_v3', 'T7')] == 'TL-0005'
    assert alias[('quantum_v3', 'T9')] == 'TL-0007'
    assert alias[('semi_v3', 'T2')] != alias[('quantum_v3', 'T2')]       # 同代號、不同工具：不能合併
    # g8：半導體館的「波與光」拆開，光子能量（T8）併進 TL-0002；TL-0010 只剩 c = fλ
    assert alias[('semi_v3', 'T8')] == alias[('quantum_v3', 'T2')] == 'TL-0002'
    assert alias[('semi_v3', 'T4')] == 'TL-0010'
    assert 'E=hf' not in graph.formulas(t['TL-0010']['aliases'][0]['body'])


def test_sync_tools_is_stable(sandbox):
    before = {k: v['aliases'] for k, v in graph.tools(sandbox).items()}
    r = graph.sync_tools(root=sandbox)
    assert not r['new'] and not r['merged']
    assert {k: [a['code'] for a in v['aliases']] for k, v in graph.tools(sandbox).items()} == \
        {k: [a['code'] for a in v] for k, v in before.items()}
    assert not any({p['a'], p['b']} == {'TL-0002', 'TL-0010'} for p in r['proposals'])   # g8 拆開後，兩館都有 TL-0002，不再提合併


def test_cycle_and_orphan_detection():
    nodes = {'LP-QC-0101': {'prereqs': [{'to': 'LP-QC-0102', 'strength': '硬'}]},
             'LP-QC-0102': {'prereqs': [{'to': 'LP-QC-0101', 'strength': '硬'}]},
             'LP-QC-0103': {'prereqs': [{'to': 'LP-QC-0101', 'strength': '軟'}]}}
    cyc = graph._cycles(nodes)
    assert cyc and set(cyc[0]) == {'LP-QC-0101', 'LP-QC-0102'}
    assert graph.depth('LP-QC-0103', nodes) == 0           # 軟先備不算進深度


def _fake_rebuild(root, path, change):
    """從起草的圖造一份「重建」：change(lid, node) 改動後存成重建結果檔。"""
    nodes = graph.lps('quantum', root)
    data = {'hall': 'quantum', 'model': 'fake', 'units': {}}
    for lid, n in nodes.items():
        m = {k: [dict(e) for e in n.get(k) or []] for k in ('prereqs', 'tools', 'starts')}
        change(lid, m)
        data['units'].setdefault(n['unit'], {'lps': {}})['lps'][lid] = m
    path.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
    return path


def test_compare_and_triage(sandbox, tmp_path):
    def change(lid, m):
        if lid == 'LP-QC-0803':
            m['prereqs'] = [{'to': 'LP-QC-0801', 'strength': '軟'}]          # 一硬一軟
        if lid == 'LP-QC-0502':
            m['tools'] = [e for e in m['tools'] if e['to'] != 'TL-0001']     # 只有起草：GR-03 候選規則蓋得到
        if lid == 'LP-QC-0901':
            m['prereqs'] = [{'to': 'LP-QC-0703', 'strength': '軟'}]          # 只有重建、軟：GR-01
    p = _fake_rebuild(sandbox, tmp_path / 'rb.json', change)
    c = graph.triage(graph.compare('quantum', p, sandbox), 'quantum', sandbox)
    row = lambda f, t: next(r for r in c['rows'] if r['from'] == f and r['to'] == t)
    assert row('LP-QC-0803', 'LP-QC-0801')['status'] == '強度不同' and row('LP-QC-0803', 'LP-QC-0801')['route'] == '送判準'
    r = row('LP-QC-0502', 'TL-0001')
    assert r['status'] == '只有起草' and r['route'] == '規則待確認' and r['rule'] == 'GR-03' and r['ruled'] == '硬'
    r = row('LP-QC-0901', 'LP-QC-0703')
    assert r['rule'] == 'GR-01' and r['ruled'] == '軟'
    assert c['agree'] == c['edges'] - 3


def test_confirmed_rule_settles_edges(sandbox, tmp_path):
    def change(lid, m):
        if lid == 'LP-QC-0502':
            m['tools'] = [e for e in m['tools'] if e['to'] != 'TL-0001']
    p = _fake_rebuild(sandbox, tmp_path / 'rb.json', change)
    rp = sandbox / 'rules' / 'graph_rules.yaml'
    data = yamlio.read(rp)
    for r in data['rules']:
        if r['id'] == 'GR-03':
            r['status'] = '暫定'
    yamlio.write(rp, data)
    c = graph.triage(graph.compare('quantum', p, sandbox), 'quantum', sandbox)
    assert c['by_route'].get('照規則') == 1
    c['rebuild'] = str(p)
    graph.settle('quantum', c, sandbox)
    e = next(e for e in graph.lps('quantum', sandbox)['LP-QC-0502']['tools'] if e['to'] == 'TL-0001')
    assert e['source'] == '規則 GR-03' and e['strength'] == '硬'


def test_decide_writes_back(sandbox):
    card = {'id': 'e1', 'type': 'choose', 'title': 't', 'graph': {'from': 'LP-QC-0803', 'to': 'LP-QC-0801', 'kind': '先備'}}
    graph.decide('quantum', 'graph-001', card, '軟', '理由', 'sim:panel', 'sim', sandbox)
    e = next(e for e in graph.lps('quantum', sandbox)['LP-QC-0803']['prereqs'] if e['to'] == 'LP-QC-0801')
    assert e['strength'] == '軟' and e['source'] == '判準' and e['conf'] == '暫定'
    graph.decide('quantum', 'graph-001', card, '無', '理由', 'sim:panel', 'sim', sandbox)
    assert not any(e['to'] == 'LP-QC-0801' for e in graph.lps('quantum', sandbox)['LP-QC-0803']['prereqs'])
    rc = {'id': 'r1', 'type': 'rule', 'title': 't', 'graph_rule': 'GR-03'}
    graph.decide('quantum', 'graph-001', rc, '對', '', 'sim:panel', 'sim', sandbox)
    assert next(r for r in graph.graph_rules(sandbox)['rules'] if r['id'] == 'GR-03')['status'] == '暫定'
    lc = {'id': 'g1', 'type': 'choose', 'title': 'D 怎麼算', 'options': [{'key': '維持', 'label': '維持'}], 'graph_nodes': ['LP-QC-0104']}
    graph.decide('quantum', 'graph-002', lc, '維持', '', 'sim:panel', 'sim', sandbox)
    d = yamlio.read(sandbox / 'halls' / 'quantum' / 'graph' / 'decisions.yaml')['decisions']
    assert d[-1]['choice'] == '維持' and d[-1]['status'] == '待執行'


def test_rebuild_with_fake_transport(sandbox, tmp_path):
    def transport(req):
        body = json.loads(req.data)
        prompt = body['contents'][0]['parts'][0]['text']
        assert '看不到它畫的邊' in prompt and '硬先備' not in prompt.split('【全館學習點清單')[0].split('【這個單元的學習點與驗收題】')[1][:0]
        ids = re.findall(r'^(LP-QC-\d{4})｜', prompt.split('【單元原文')[0], flags=re.M)
        lps = {i: {'prereqs': [], 'tools': [], 'starts': []} for i in ids}
        return json.dumps({'candidates': [{'content': {'parts': [{'text': json.dumps({'lps': lps})}]}}]})
    import os
    os.environ.setdefault('GEMINI_API_KEY', 'test')
    out = graph.rebuild('quantum', sandbox, transport=transport, out=tmp_path / 'rb.json')
    data = json.loads(out.read_text(encoding='utf-8'))
    assert len(data['units']) == 9 and all(not v['missing'] for v in data['units'].values())
    # 草稿的邊不能出現在送出去的內容裡
    assert '起草' not in graph.rebuild_prompt('quantum', 'u4', sandbox)
    # 只由標準版驗收的點（沒有頁面驗收題）：重建包用量測題代表，不放標準版的題
    p0 = graph.rebuild_prompt('quantum', 'u0', sandbox)
    assert 'LP-QC-0105' in p0 and '代表題（易）' in p0 and 'u0.B#c2' in p0 and '起草' not in p0


def test_judged_edges_are_not_sent_again(sandbox, tmp_path):
    """判準卡答過的邊（含判「沒有」的）下次比對不再送審；起草快照留著，試點報告用它重現判準前的分流。"""
    def change(lid, m):
        if lid == 'LP-QC-0803':
            m['prereqs'] = [{'to': 'LP-QC-0801', 'strength': '軟'}]
        if lid == 'LP-QC-0902':
            m['tools'] = [e for e in m['tools'] if e['to'] != 'TL-0003']
    p = _fake_rebuild(sandbox, tmp_path / 'rb.json', change)
    graph.snapshot('quantum', sandbox, at='2026-01-01')
    before = graph.triage(graph.compare('quantum', p, sandbox), 'quantum', sandbox)
    sent = {(r['from'], r['to']) for r in before['rows'] if r['route'] == '送判準'}
    assert ('LP-QC-0803', 'LP-QC-0801') in sent
    card = {'id': 'e1', 'type': 'choose', 'title': 't', 'graph': {'from': 'LP-QC-0803', 'to': 'LP-QC-0801', 'kind': '先備'}}
    graph.decide('quantum', 'graph-001', card, '無', '理由', 'sim:panel', 'sim', sandbox)
    node = graph.lps('quantum', sandbox)['LP-QC-0803']
    assert node['rejected'][0]['to'] == 'LP-QC-0801' and node['rejected'][0]['source'] == '判準'
    after = graph.triage(graph.compare('quantum', p, sandbox), 'quantum', sandbox)
    r = next(r for r in after['rows'] if r['from'] == 'LP-QC-0803' and r['to'] == 'LP-QC-0801')
    assert r['route'] == '已判準'
    # 起草快照重現判準前的比對與分流
    dn = graph.draft_nodes('quantum', sandbox)
    first = graph.triage(graph.compare('quantum', p, sandbox, nodes=dn), 'quantum', sandbox, fresh=True)
    assert first['by_route'] == before['by_route']
    m = graph.metrics('quantum', after, sandbox, draft_nodes=dn, first=first)
    assert m['first']['judge_edges'] == before['by_route'].get('送判準', 0)
    assert m['gaps']['起草']['caught']


def test_internal_batch_routes_graph_cards(sandbox):
    """內部裁決批次從兩批借卡、代號撞名（兩批都有 r2）時改成「批次:代號」；匯入時圖譜的卡寫回節點與規則庫。"""
    from foundry import expert, simulate
    inc = {'graph-001': ['r2', 'e13'], 'graph-002': ['r2', 'g12']}
    bid = simulate.write_internal(inc, [], {'graph-001:r2': 'A', 'graph-002:r2': 'B'}, sandbox)
    b = expert.load_batch(bid, sandbox)
    ids = [c['id'] for c in b['cards']]
    assert ids == ['graph-001:r2', 'e13', 'graph-002:r2', 'g12'] and len(set(ids)) == 4
    assert next(c for c in b['cards'] if c['id'] == 'graph-001:r2')['note'] == 'A'
    doc = {'ans': {'graph-001:r2': {'v': '要改', 'r': '只算不重算就分不出的'}, 'e13': {'v': '軟', 'r': '題目給了公式'},
                   'graph-002:r2': {'v': '對'}, 'g12': {'v': '?'}}}
    r = expert.import_answers(b, doc, '敬欽', '2026-12-16', sandbox, tier='internal')
    assert set(r['answered']) == set(ids) and r['unsure'] == ['g12']
    rules = {x['id']: x for x in graph.graph_rules(sandbox)['rules']}
    g001 = {c['id']: c for c in expert.load_batch('graph-001', sandbox)['cards']}
    g002 = {c['id']: c for c in expert.load_batch('graph-002', sandbox)['cards']}
    assert rules[g001['r2']['graph_rule']]['status'] == '退回' and rules[g002['r2']['graph_rule']]['status'] == '暫定'
    e = g001['e13']['graph']
    node = graph.lps('quantum', sandbox)[e['from']]
    edge = next(x for x in node[{'先備': 'prereqs', '工具': 'tools', '起點': 'starts'}[e['kind']]] if x['to'] == e['to'])
    assert edge['strength'] == '軟' and edge['judged']['tier'] == 'internal' and edge['judged']['card'] == 'e13'
    assert all(row['card'] in ('r2', 'e13', 'g12') for row in r['rows'])


GOOD_MEASURE = [
    {'level': '易', 'ask': '某個量子位元每做一個閘有 4% 會出錯。連做 25 個閘，全部沒出錯的機率大約是多少？', 'unit': '%', 'answer': 36.8,
     'vars': {'n': {'value': 25, 'from': '情境'}, 'p': {'value': 4, 'unit': '%', 'from': '情境'}},
     'calc': 'exp(-n*p)', 'why': 'n×p = 1，e^(−1) ≈ 37%'},
    {'level': '中', 'scene': '一支程式 200 個閘，每個出錯 0.5%。', 'ask': '全對的機率最接近哪一個？',
     'options': ['約 37%', '約 0%（一定會錯）', '約 99.5%'], 'answer': 0,
     'vars': {'n': {'value': 200, 'from': '情境'}, 'p': {'value': 0.5, 'unit': '%', 'from': '情境'},
              'a': {'value': 37, 'unit': '%', 'from': '情境'}, 'b': {'value': 99.5, 'unit': '%', 'from': '情境'}},
     'calc': 'exp(-n*p)', 'distractors': {1: 'M1', 2: 'M2'}, 'why': '200 × 0.005 = 1，e^(−1) ≈ 37%'},
    {'level': '難', 'ask': '兩支程式：A 有 100 個閘、每個錯 1%；B 有 300 個閘、每個錯 0.2%。哪一支全對的機率比較高？',
     'options': ['B 比較高', 'A 比較高', '一樣高'], 'answer': 0,
     'vars': {'na': {'value': 100, 'from': '情境'}, 'pa': {'value': 1, 'unit': '%', 'from': '情境'},
              'nb': {'value': 300, 'from': '情境'}, 'pb': {'value': 0.2, 'unit': '%', 'from': '情境'}},
     'distractors': {1: 'M2', 2: '算錯'}, 'why': '比 n×p：A 是 1，B 是 0.6，B 的 e^(−0.6) 比較大'},
]


def _measure_findings(root, items, lid='LP-QC-0803'):
    p = root / f'halls/quantum/graph/{lid}.yaml'
    n = yamlio.read(p)
    n['measure'] = items
    n['misconceptions'] = [{'id': 'M1', 'text': '閘夠多就一定會錯，機率是 0'},
                           {'id': 'M2', 'text': '全對機率等於 1 減掉單一個閘的錯誤率'}]
    n['measures_other'] = {'reading': '題目一句', 'calc': '一步，用 e^( 鍵', 'background': '不需要'}
    yamlio.write(p, n)
    return [x for x in graph.check('quantum', root) if x['where'].startswith(lid) and x['code'] in ('G3', 'G11', 'G12', 'G13')]


def test_measure_items_pass_and_fail(sandbox):
    """量測題的程式檢查：好題沒有 block；算錯、兩個都對、迷思沒標、數字沒來源、提示，各自被擋或提醒。"""
    import copy
    assert not [x for x in _measure_findings(sandbox, GOOD_MEASURE) if x['level'] in ('block', 'warn')]
    bad = copy.deepcopy(GOOD_MEASURE)
    bad[0]['answer'] = 50
    bad[1]['options'][2] = '約 40%'
    bad[1]['vars']['b'] = {'value': 40, 'unit': '%', 'from': '情境'}
    bad[1]['distractors'] = {1: 'M9'}
    bad[2]['ask'] += '提示：比 n×p。'
    bad[2]['vars'].pop('nb')
    f = _measure_findings(sandbox, bad)
    msg = [(x['code'], x['level'], x['msg']) for x in f]
    assert any(c == 'G11' and lv == 'block' and '正解寫 50' in m for c, lv, m in msg)
    assert any(c == 'G11' and lv == 'block' and '兩個都算對' in m for c, lv, m in msg)
    assert any(c == 'G12' and lv == 'block' and 'M9' in m for c, lv, m in msg)
    assert any(c == 'G12' and lv == 'block' and '沒有標' in m for c, lv, m in msg)
    assert any(c == 'G11' and lv == 'block' and '300' in m for c, lv, m in msg)
    assert any(c == 'G11' and lv == 'warn' and '提示' in m for c, lv, m in msg)


def test_measure_tools_and_sources(sandbox):
    """沒連、又超過地板的工具會擋；事實卡沒有那個數字會擋；和驗收題太像會擋。"""
    import copy
    nodes = graph.lps('quantum', sandbox)
    lid = next(k for k, n in sorted(nodes.items())
               if not any(e['to'] == 'TL-0005' for e in n.get('tools') or []) and n['unit'] != 'u7')
    it = copy.deepcopy(GOOD_MEASURE[0])
    f = _measure_findings(sandbox, [it], lid)
    assert any(x['code'] == 'G13' and x['level'] == 'block' and 'TL-0005' in x['msg'] for x in f)
    it = {'level': '易', 'ask': '一個閘要 40 ns，做 3 個閘要多久？', 'unit': 'ns', 'answer': 120,
          'vars': {'t': {'value': 40, 'unit': 'ns', 'from': 'F-QC-0001'}}, 'calc': '3*t', 'why': '三個加起來'}
    f = _measure_findings(sandbox, [it], lid)
    assert any(x['code'] == 'G11' and 'F-QC-0001' in x['msg'] and x['level'] == 'block' for x in f)
    # 頁面原文當來源：數字要在那一段裡（u0 情境資料：每個數字佔 16 bytes）
    for val, ok in ((16, True), (17, False)):
        it = {'level': '易', 'ask': f'每個數字佔 {val} bytes，1,000 個數字佔幾 bytes？', 'unit': 'bytes', 'answer': val * 1000,
              'vars': {'b': {'value': val, 'unit': 'bytes', 'from': 'u0.case.data[2][1]'}, 'n': {'value': 1000, 'from': '情境'}},
              'calc': 'n*b', 'why': '相乘'}
        f = _measure_findings(sandbox, [it], lid)
        assert ok == (not any('u0.case.data[2][1]' in x['msg'] for x in f))
    U = graph.units('quantum', sandbox)
    n = graph.lps('quantum', sandbox)['LP-QC-0803']
    p = next(p for t in U[n['unit']]['targets'].values() for p in t['proofs'] if p['path'] in n['proof'])
    it = dict(GOOD_MEASURE[1], ask=p['ask'], scene=p['scene'])
    f = _measure_findings(sandbox, [it])
    assert any(x['code'] == 'G11' and '驗收題' in x['msg'] and x['level'] == 'block' for x in f)


def test_spec_packet_lists_each_lp(clean_root):
    nodes = {k: n for k, n in graph.lps('quantum', clean_root).items() if n['unit'] == 'u7'}
    s = graph.spec_packet('quantum', 'u7', clean_root)
    assert all(k in s for k in nodes)
    assert '不要重複' in s and 'calc' in s and 'distractors' in s
    assert 'F-QC-' in s                           # 單元用到的事實卡與數字


def test_blind_solve_packet_and_compare(sandbox):
    """盲解包不帶正解；對答案時，選錯、差超過 10%、或說題目有問題的，都列出來。"""
    _measure_findings(sandbox, GOOD_MEASURE)
    s = graph.solve_packet('quantum', sandbox, ['u7'])
    assert 'LP-QC-0803.m1' in s and '約 37%' in s
    assert 'exp(-n*p)' not in s and 'M1' not in s and '200 × 0.005' not in s     # 沒有算式、迷思、說明
    ans = {'LP-QC-0803.m0': {'answer': 36.0, 'unit': '%'},                       # 差 2%：一致
           'LP-QC-0803.m1': {'answer': 2, 'issue': '「最接近」：0% 也說得通'},
           'LP-QC-0803.m2': {'answer': 0}}
    r = graph.solve_compare('quantum', ans, sandbox)
    by = {x['id']: x for x in r['rows'] if x['id'].startswith('LP-QC-0803')}
    assert by['LP-QC-0803.m0']['result'] == '一致' and by['LP-QC-0803.m2']['result'] == '一致'
    assert [x['id'] for x in r['mismatch']] == ['LP-QC-0803.m1']
    assert [x['id'] for x in r['issues']] == ['LP-QC-0803.m1']
    r = graph.solve_compare('quantum', {'LP-QC-0803.m0': {'answer': 0.25}}, sandbox)  # 寫成小數、單位沒寫：差太多
    assert any(x['id'] == 'LP-QC-0803.m0' for x in r['mismatch'])


def test_item_tolerance_and_traps(sandbox):
    """常見錯解（traps）落在頁面的 ±10% 內會擋；tol 只能收緊、要寫理由；盲解對答案時照單題的 tol。"""
    import copy
    items = copy.deepcopy(GOOD_MEASURE)
    items[0]['traps'] = [38.5]                                    # 和 36.8 差 4.6%：頁面的 ±10% 兩個都收
    f = _measure_findings(sandbox, items)
    assert any(x['code'] == 'G11' and x['level'] == 'block' and '常見錯解' in x['msg'] for x in f)
    items[0]['tol'] = 0.03                                        # 收緊但沒寫理由
    f = _measure_findings(sandbox, items)
    assert any(x['code'] == 'G11' and x['level'] == 'block' and 'tol_why' in x['msg'] for x in f)
    items[0]['tol_why'] = '常見錯解只差 4.6%'
    assert not [x for x in _measure_findings(sandbox, items) if x['level'] == 'block']
    items[0]['tol'] = 0.2                                         # 放寬：擋
    f = _measure_findings(sandbox, items)
    assert any(x['code'] == 'G11' and x['level'] == 'block' and '只能收緊' in x['msg'] for x in f)
    items[0]['tol'] = 0.03
    _measure_findings(sandbox, items)
    r = graph.solve_compare('quantum', {'LP-QC-0803.m0': {'answer': 38.5, 'unit': '%'}}, sandbox)
    assert any(x['id'] == 'LP-QC-0803.m0' for x in r['mismatch'])      # 頁面 ±10% 會收，單題 ±3% 不收
    r = graph.solve_compare('quantum', {'LP-QC-0803.m0': {'answer': 37.2, 'unit': '%'}}, sandbox)
    assert not any(x['id'] == 'LP-QC-0803.m0' for x in r['mismatch'])


def test_reviewed_warning_is_kept_as_info(sandbox):
    """看過、接受的提醒（accept）降為 info，理由留在訊息裡。"""
    import copy
    it = copy.deepcopy(GOOD_MEASURE[0])
    it['scene'] = '實驗室裡，學長正在檢查一支程式的閘數，順手在白板上寫下每一個閘出錯的機率，想估一估整支程式全部都對的機率會是多少。'  # 超過易的字數上限
    f = _measure_findings(sandbox, [it, *copy.deepcopy(GOOD_MEASURE[1:])])
    assert any(x['code'] == 'G13' and x['level'] == 'warn' for x in f)
    it['accept'] = {'G13': '情境要兩句才完整'}
    f = _measure_findings(sandbox, [it, *copy.deepcopy(GOOD_MEASURE[1:])])
    assert not any(x['code'] == 'G13' and x['level'] == 'warn' for x in f)
    assert any(x['code'] == 'G13' and '已確認：情境要兩句才完整' in x['msg'] for x in f)


def test_proposals_become_blind_edge_cards_and_close_on_decide(sandbox):
    """起草量測題時提出的邊 → 判準卡：卡上不標哪個是現狀；出卡標「已出卡」，判完標「已判」並改節點。"""
    pp = sandbox / 'halls' / 'quantum' / 'graph' / 'proposals.yaml'
    data = yamlio.read(pp)
    for it in data['items']:
        it['status'] = '待判準'
        it.pop('card', None), it.pop('decided', None)
    yamlio.write(pp, data)
    cards = graph.proposal_cards('quantum', sandbox)
    assert len(cards) == len(data['items'])
    by = {c['graph']['proposal']: c for c in cards}
    p1 = by['p1']
    assert p1['graph']['from'] == 'LP-QC-0301' and p1['graph']['to'] == 'LP-QC-0203' and p1['options'] == graph.STRENGTH_OPTS
    for c in cards:
        v = c['ctx'].split('要判的邊')[1]                                            # 兩個看法的部分
        assert '現在' not in v and 'GR-0' not in v and '提議' not in v and '目前' not in v
    assert by['p5']['ctx'].count('看法') == 3                                    # 「硬或軟」：兩個提議的看法加上現狀
    graph.write_batch('graph-009', 't', '領域專家', cards, 'h', sandbox)
    graph.mark_proposals('quantum', 'graph-009', cards, sandbox)
    assert not graph.proposal_cards('quantum', sandbox)                         # 出過卡的不重出
    graph.decide('quantum', 'graph-009', p1, '硬', '理由', 'Claude（代敬欽・嚴格）', 'internal', sandbox, '2026-12-15')
    e = next(e for e in graph.lps('quantum', sandbox)['LP-QC-0301']['prereqs'] if e['to'] == 'LP-QC-0203')
    assert e['strength'] == '硬' and e['source'] == '判準' and e['judged']['tier'] == 'internal'
    st = {it['id']: it for it in yamlio.read(pp)['items']}
    assert st['p1']['status'] == '已判' and st['p1']['decided']['value'] == '硬' and st['p2']['status'] == '已出卡'


def test_rule_matcher_conditions_and_clash(sandbox):
    """新規則的條件：不管起點、超出或不保證地板的工具不歸它、同單元的起點不判；兩位一致但和規則不同 → 交內部。"""
    nodes, U, cfg = graph.lps('quantum', sandbox), graph.units('quantum', sandbox), graph.spec(sandbox)
    R = lambda match, then: {'rules': [{'id': 'X', 'kind': '先備規則', 'status': '暫定', 'text': 't', 'match': match, 'then': then}]}
    row = lambda to, kind='工具', d='軟', b='沒有', f='LP-QC-0704': {'from': f, 'to': to, 'kind': kind, 'draft': d, 'rebuild': b}
    soft = {'pair': ['軟', '沒有'], 'not_kind': ['起點'], 'floor_ok': True}
    assert graph.apply_rules(row('TL-0001'), R(soft, '軟'), nodes, U, cfg)[1] == '軟'
    assert graph.apply_rules(row('TL-0004'), R(soft, '軟'), nodes, U, cfg) is None          # 對數在高二：超出地板，不歸它
    assert graph.apply_rules(row('ST-0001', '起點', '有'), R(soft, '軟'), nodes, U, cfg) is None
    same = {'same_unit': None, 'other_unit': '沒有'}
    assert graph.apply_rules(row('ST-0001', '起點', '有', '沒有', 'LP-QC-0104'), R({'kind': '起點'}, same), nodes, U, cfg) is None
    assert graph.apply_rules(row('ST-0001', '起點', '有', '沒有', 'LP-QC-0602'), R({'kind': '起點'}, same), nodes, U, cfg)[1] == '沒有'
    card = {'graph': {'from': 'LP-QC-0704', 'to': 'TL-0001', 'kind': '工具', 'draft': '無', 'rebuild': '軟'}}
    assert graph.rule_clash(card, '無', R({'kind': '工具'}, '軟'), nodes, U, cfg).startswith('規則 X')
    assert graph.rule_clash(card, '軟', R({'kind': '工具'}, '軟'), nodes, U, cfg) is None
    st = {'graph': {'from': 'LP-QC-0104', 'to': 'ST-0001', 'kind': '起點', 'draft': '有', 'rebuild': '沒有'}}
    assert graph.rule_clash(st, '軟', R({'kind': '起點'}, '有'), nodes, U, cfg) is None      # 起點的「有」對上硬或軟都算一致


def test_returned_rule_marks_its_edges(sandbox, tmp_path):
    """規則退回了：照它寫的邊留著，標成「規則退回」並指到改寫後的新規則。"""
    rp = sandbox / 'rules' / 'graph_rules.yaml'
    runs = sorted((sandbox / 'graph' / 'runs' / 'quantum').glob('rebuild-*.json'))

    def set_gr03(**kw):
        data = yamlio.read(rp)
        for r in data['rules']:
            if r['id'] == 'GR-03':
                r.update(kw)
        yamlio.write(rp, data)
        return graph.triage(graph.compare('quantum', runs[-1], sandbox), 'quantum', sandbox)
    graph.settle('quantum', set_gr03(status='暫定'), sandbox)                    # 先照 GR-03 寫邊
    done = graph.settle('quantum', set_gr03(status='退回', superseded_by='GR-99'), sandbox)
    es = [e for n in graph.lps('quantum', sandbox).values() for e in n.get('tools') or [] if e.get('source') == '規則 GR-03']
    assert es and done['returned'] >= len(es)
    assert all(e['conf'] == '規則退回' and e['returned'] == {'rule': 'GR-03', 'next': 'GR-99'} for e in es)


def test_tool_needs_by_hall(clean_root):
    """g8：光子能量兩館共用一個代號；半導體館寫 E = hc／λ，要先會 c = fλ，量子館不用。"""
    tl = graph.tools(clean_root)
    assert graph.tool_needs(tl['TL-0002'], 'quantum') == []
    assert graph.tool_needs(tl['TL-0002'], 'semi') == ['TL-0010']
    assert graph.tool_needs(tl['TL-0007'], 'quantum') == ['TL-0001']      # 沒有別名覆寫時用節點的 needs
    assert tl['TL-0010']['name'] == '波速 c = fλ'


def test_unit8_continued_product(clean_root):
    """g13：量測題改用連乘 (1 − p)^n，不用 exp；邊降為非硬（內部代答的決定，測試副本會清掉，所以看 repo 本身）。"""
    nodes = graph.lps('quantum', clean_root)
    live = graph.lps('quantum')
    for lid in ('LP-QC-0803', 'LP-QC-0805', 'LP-QC-0806'):
        assert not any('exp(' in (m.get('calc') or '') for m in nodes[lid]['measure'])
        e = [x for x in live[lid]['tools'] if x['to'] == 'TL-0005']
        assert e and all(x['strength'] != '硬' and (x.get('judged') or {}).get('card') == 'g13' for x in e)


def test_tool_check_two_tiers():
    """W2 工具檢查兩層：check＝硬用到的工具＋它們要的工具；review＝只軟用到的工具（看 repo 本身，含內部代答的邊）。"""
    tc = graph.tool_check('quantum')
    codes = lambda u, k: sorted(r['code'] for r in tc[u][k])
    assert codes('u4', 'check') == ['T1', 'T2', 'T9']                    # dB 要先會 10 的次方
    assert any('經 TL-0007' in w for r in tc['u4']['check'] if r['code'] == 'T1' for w in r['by'])
    # 第五輪：LP-QC-0602 硬用到機率；0601／0606 只軟用到 e^(−x)；0704 軟用到指數與對數（標準版 u6.B 第 2 格）
    assert codes('u5', 'check') == ['T1', 'T8'] and codes('u5', 'review') == ['T5', 'T7']
    assert codes('u6', 'check') == [] and codes('u6', 'review') == ['T5']
    assert codes('u7', 'check') == ['T8'] and codes('u7', 'review') == ['T7']   # g13：e^(−x) 只當估算
    for u in tc:
        assert not set(codes(u, 'check')) & set(codes(u, 'review'))


def test_export_engine_strict_use():
    """W4 學習引擎讀的圖譜：只有 conf 中、沒有旗標的硬邊能擋；送判準與規則被挑戰的邊降為建議；量測題不帶內部欄位。"""
    from foundry.graph import ROOT
    runs = sorted((ROOT / 'graph' / 'runs' / 'quantum').glob('rebuild-*.json'))
    cmp = graph.triage(graph.compare('quantum', runs[-1], ROOT), 'quantum', ROOT)
    out = graph.export_engine('quantum', ROOT, cmp)
    c = out['counts']
    assert (c['lps'], c['tools'], c['starts'], c['measure']) == (51, 11, 9, 153)
    edges = [(lid, key, e) for lid, n in out['lps'].items() for key in ('prereqs', 'tools', 'starts') for e in n[key]]
    assert sum(c['edges'].values()) == len(edges)
    for lid, key, e in edges:
        assert e['conf'] != 'rejected'
        if e['use'] == '擋':
            assert key != 'starts' and e['strength'] == '硬' and e['conf'] == '中' and not e.get('flags')
        if e['conf'] == '規則退回':
            assert e['use'] == '不用'
        if key == 'starts':
            assert e['use'] in ('確認', '不用')
        elif e['strength'] != '硬':
            assert e['use'] in ('排序', '不用')
    sus = {lid for lid, key, e in edges if key == 'tools' and e['to'] == 'TL-0001' and any(f.startswith('可疑') for f in e.get('flags', []))}
    assert sus == {'LP-QC-0302', 'LP-QC-0403', 'LP-QC-0404'}
    # 送判準（還沒判）的邊不能擋；判完的軟邊只拿來排序（0704 ← TL-0004：第五輪判軟）
    assert all(e['use'] != '擋' for lid, key, e in edges if e.get('flags'))
    t4 = [e for lid, key, e in edges if lid == 'LP-QC-0704' and key == 'tools' and e['to'] == 'TL-0004']
    assert t4 and t4[0]['strength'] == '軟' and t4[0]['use'] == '排序' and '送判準' not in t4[0].get('flags', [])
    assert all(not ({'vars', 'calc', 'accept', 'tol_why'} & set(m)) for n in out['lps'].values() for m in n['measure'])
    assert all(out['tools'][e['to']]['used'] for lid, key, e in edges if key == 'tools')
    assert out['tools']['TL-0001']['code'] == 'T1'


def test_start_leak_g14():
    """W6：起點題只確認；正解照抄題幹數字就答得對的，擋。量子館現行的起點題沒有這個問題。"""
    from foundry.graph import ROOT
    bad = {'ST-X': {'aliases': [{'page': 'quantum_v3', 'q': '一根音叉每秒來回振動 440 次。頻率是多少？', 'options': ['220 Hz', '440 Hz', '880 Hz'], 'answer': 1}]}}
    ok = {'ST-Y': {'aliases': [{'page': 'quantum_v3', 'q': '一根音叉 2 秒內來回振動 880 次。頻率是多少？', 'options': ['220 Hz', '440 Hz', '880 Hz'], 'answer': 1}]}}
    assert [f['code'] for f in graph.start_leak('quantum', ROOT, bad)] == ['G14']
    assert graph.start_leak('quantum', ROOT, ok) == []
    assert graph.start_leak('quantum', ROOT) == []


def test_candidate_rules_card_once_across_halls(sandbox):
    """候選規則出過卡就記下批次（兩館共用），另一館再出卡時不重出；判完照判的結果改狀態。"""
    runs = sorted((sandbox / 'graph' / 'runs' / 'quantum').glob('rebuild-*.json'))
    cmp = graph.triage(graph.compare('quantum', runs[-1], sandbox), 'quantum', sandbox)
    data = yamlio.read(sandbox / 'rules' / 'graph_rules.yaml')
    for r in data['rules']:                                    # 正本可能已出過卡：清掉記號，從頭試
        r.pop('carded', None)
    yamlio.write(sandbox / 'rules' / 'graph_rules.yaml', data)
    cand = [r['id'] for r in data['rules'] if r.get('status') == '候選']
    cards = graph.rule_cards('quantum', cmp, '領域專家', sandbox) + graph.rule_cards('quantum', cmp, 'LXA', sandbox)
    assert sorted(c['graph_rule'] for c in cards) == sorted(cand)
    graph.mark_rules_carded('graph-009', cards, sandbox)
    assert not graph.rule_cards('quantum', cmp, '領域專家', sandbox) and not graph.rule_cards('semi', cmp, 'LXA', sandbox)
    rr = {r['id']: r for r in graph.graph_rules(sandbox)['rules']}
    assert all(rr[c['graph_rule']]['carded'] == {'batch': 'graph-009', 'card': c['id']} for c in cards)
    c = cards[0]
    graph.decide('quantum', 'graph-009', c, '對', '', 'Claude（代敬欽・嚴格）', 'internal', sandbox, '2026-12-18')
    assert {r['id']: r for r in graph.graph_rules(sandbox)['rules']}[c['graph_rule']]['status'] == '暫定'


def test_answer_spread_blocks_position_bias(sandbox):
    """G15：全館選擇題的正解都排在第一個 → 擋；原本的排法不擋。"""
    assert not [x for x in graph.check('quantum', sandbox) if x['code'] == 'G15']
    for p in sorted((sandbox / 'halls/quantum/graph').glob('LP-QC-*.yaml')):
        n = yamlio.read(p)
        for it in n.get('measure') or []:
            opts = it.get('options') or []
            if not opts or opts[:3] == ['甲', '乙', '丙']:
                continue
            a = it['answer']
            order = [a] + [j for j in range(len(opts)) if j != a]
            it['options'] = [opts[j] for j in order]
            it['distractors'] = {order.index(int(k)): v for k, v in (it.get('distractors') or {}).items()}
            it['answer'] = 0
        yamlio.write(p, n)
    f = [x for x in graph.check('quantum', sandbox) if x['code'] == 'G15']
    assert f and f[0]['level'] == 'block' and '第 1 個' in f[0]['msg']


def test_start_same_unit_needs_same_hall_and_not_target():
    """起點的「同單元」要同一館（量子館 u2 ≠ 半導體館 u2）；not_target 排除進判斷題、找錯題的所有邊。"""
    nodes = graph.lps('semi')
    fake = {'rules': [{'id': 'X', 'status': '確認', 'match': {'kind': '起點'}, 'then': {'same_unit': '有', 'other_unit': '沒有'}}]}
    other_hall = {'from': 'LP-SEMI-0302', 'to': 'ST-0003', 'kind': '起點', 'draft': '有', 'rebuild': '沒有'}
    own = {'from': 'LP-SEMI-0302', 'to': 'ST-0013', 'kind': '起點', 'draft': '有', 'rebuild': '沒有'}
    assert graph.apply_rules(other_hall, fake, nodes)[1] == '沒有'
    assert graph.apply_rules(own, fake, nodes)[1] == '有'
    soft = {'rules': [{'id': 'Y', 'status': '確認', 'match': {'pair': ['軟', '沒有'], 'not_target': ['C', 'D']}, 'then': '軟'}]}
    into_d = {'from': 'LP-SEMI-0605', 'to': 'LP-SEMI-0601', 'kind': '先備', 'draft': '軟', 'rebuild': '沒有'}
    into_b = {'from': 'LP-SEMI-0603', 'to': 'LP-SEMI-0601', 'kind': '先備', 'draft': '軟', 'rebuild': '沒有'}
    assert graph.apply_rules(into_d, soft, nodes) is None
    assert graph.apply_rules(into_b, soft, nodes)[1] == '軟'


def test_std_map_structure_only_and_both_ways(sandbox, tmp_path):
    """G16：std.yaml 只有結構（不帶題目、答案）；學習點的 std 和標準版的格兩邊要對得上；各版同一格驗的學習點要一樣。"""
    g = sandbox / 'halls/semi/graph'
    (g / 'std.yaml').unlink(missing_ok=True)
    (g / 'cases.yaml').unlink(missing_ok=True)      # 案子的證明題另外測
    for p in g.glob('LP-SEMI-*.yaml'):
        n = yamlio.read(p)
        if n.pop('std', None) is not None:
            yamlio.write(p, n)
    miss = yamlio.read(g / 'missing.yaml')
    for it in miss['items']:
        it.pop('covered_by', None)
    yamlio.write(g / 'missing.yaml', miss)

    def ver(i, c1_lp):
        return {'version_id': f'u5B-v{i}', 'stem': '祕密題幹 4,321', 'cells': [
            {'id': 'c1', 'prompt': '祕密小題', 'answer': 98765.4, 'tol': 0.05, 'lp': c1_lp, 'traps': [{'label': 'x', 'value': 11111}]},
            {'id': 'c2', 'prompt': '祕密小題二', 'answer': 0.83, 'tol': 0.05, 'lp': ['LP-SEMI-0603'], 'traps': []}]}
    std = {'u5.B': {'eu_format': 'numeric', 'unit': 'u5', 'target': 'B', 'lp': ['LP-SEMI-0603'],
                    'versions': [ver(1, ['LP-SEMI-0603']), ver(2, ['LP-SEMI-0603'])]},
           'u5.D': {'eu_format': 'find_fix', 'unit': 'u5', 'target': 'D', 'lp': ['LP-SEMI-0603', 'LP-SEMI-0605'],
                    'versions': [{'version_id': 'u5D-v1', 'find_lp': ['LP-SEMI-0605'], 'sentences': [{'id': 's1', 'text': '祕密句子', 'truth': False}],
                                  'fix': {'prompt': '祕密修正', 'value': 777.7, 'lp': ['LP-SEMI-0603'], 'traps': []}}]}}
    src = tmp_path / 'standard.js'
    src.write_text('/* x */\nwindow.EU_FAB_STD = ' + json.dumps(std, ensure_ascii=False) + ';\n', encoding='utf-8')
    r = graph.build_std_map('semi', src, sandbox, at='2026-12-18')
    assert r == {'events': 2, 'slots': 4, 'conflicts': []}
    text = (g / 'std.yaml').read_text(encoding='utf-8')
    for secret in ('祕密', '98765', '11111', '777.7', '0.83', 'tol', 'traps'):
        assert secret not in text
    assert graph.std_slots(graph.std_map('semi', sandbox))['u5.D#find'] == ['LP-SEMI-0605']
    # 學習點沒寫 std → 擋
    f = [x for x in graph.check('semi', sandbox) if x['code'] == 'G16' and x['level'] == 'block']
    assert {x['where'] for x in f} == {'LP-SEMI-0603', 'LP-SEMI-0605'}
    for lid, refs in {'LP-SEMI-0603': ['u5.B#c1', 'u5.B#c2', 'u5.D#fix'], 'LP-SEMI-0605': ['u5.D#find']}.items():
        n = yamlio.read(g / f'{lid}.yaml'); n['std'] = refs; yamlio.write(g / f'{lid}.yaml', n)
    assert not [x for x in graph.check('semi', sandbox) if x['code'] == 'G16' and x['level'] != 'info']
    # 寫錯格、指到別的學習點的格 → 擋
    n = yamlio.read(g / 'LP-SEMI-0605.yaml'); n['std'] = ['u5.D#find', 'u5.B#c9', 'u5.B#c1']; yamlio.write(g / 'LP-SEMI-0605.yaml', n)
    msgs = [x['msg'] for x in graph.check('semi', sandbox) if x['code'] == 'G16' and x['level'] == 'block']
    assert any('沒有 u5.B#c9' in m for m in msgs) and any('u5.B#c1 在標準版裡驗的是 LP-SEMI-0603' in m for m in msgs)
    # 缺驗收清單 covered_by 指到不存在的格 → 擋
    miss['items'][0]['covered_by'] = ['u0.B#c1']
    yamlio.write(g / 'missing.yaml', miss)
    assert any(x['where'] == 'missing[0]' for x in graph.check('semi', sandbox) if x['code'] == 'G16')
    # 各版同一格驗的學習點不一樣 → 不寫檔
    std['u5.B']['versions'][1] = ver(2, ['LP-SEMI-0602'])
    src.write_text('window.EU_FAB_STD = ' + json.dumps(std, ensure_ascii=False) + ';', encoding='utf-8')
    before = (g / 'std.yaml').read_text(encoding='utf-8')
    r = graph.build_std_map('semi', src, sandbox)
    assert r['conflicts'] and 'u5.B#c1' in r['conflicts'][0]
    assert (g / 'std.yaml').read_text(encoding='utf-8') == before


def test_case_proofs_map_to_exactly_one_learning_point(sandbox):
    """G16：案子的證明題寫在 cases.yaml，和標準版的格一起對；每一題剛好對到一個學習點，漏掉、重複、指到不存在的題都擋。"""
    g = sandbox / 'halls/semi/graph'
    blocks = lambda: [x['msg'] for x in graph.check('semi', sandbox) if x['code'] == 'G16' and x['level'] == 'block']
    assert not blocks()
    slots = graph.std_slots(graph.std_map('semi', sandbox))
    assert slots['case1.p#limit'] == ['LP-SEMI-1001'] and 'u5.B#c1' in slots      # 兩份合在一起
    c = yamlio.read(g / 'cases.yaml')
    items = c['events']['case1.p']['slots']['limit']['items']
    items[0] = 'p4.proof.no_such'
    yamlio.write(g / 'cases.yaml', c)
    msgs = blocks()
    assert any('p4.proof.no_such 不在內容裡' in m for m in msgs) and any('p4.proof.s1a_1001 對到 0 個學習點' in m for m in msgs)
    items[0] = 'p4.proof.s1b_1001'
    yamlio.write(g / 'cases.yaml', c)
    assert any('p4.proof.s1b_1001 對到 2 個學習點' in m for m in blocks())


def test_case_proofs_say_which_scene_taught_them(sandbox):
    """G17 教過才能考（core.md 規則 3）：每一格證明題寫 taught（哪幾幕教的）；空白擋，寫的幕不在內容裡也擋。"""
    g = sandbox / 'halls/semi/graph'
    blocks = lambda: [x['msg'] for x in graph.check('semi', sandbox) if x['code'] == 'G17' and x['level'] == 'block']
    assert not blocks()
    c = yamlio.read(g / 'cases.yaml')
    slot = c['events']['case3.p']['slots']['cold']
    assert slot['taught'] == ['7-1', '8-1', '9-2']
    slot['taught'] = []
    yamlio.write(g / 'cases.yaml', c)
    msgs = blocks()
    assert len(msgs) == 3 and all('沒寫哪一幕教的' in m for m in msgs) and any('p4.proof.s3b_1201' in m for m in msgs)   # 每格三版
    slot['taught'] = ['8-1', '99-9']
    yamlio.write(g / 'cases.yaml', c)
    assert blocks() == ['case3.p#cold 寫的第 99-9 幕不在內容裡']


def test_proof_sentences_point_to_tested_learning_points(sandbox):
    """G18 證明的句子對得到題（core.md 規則 5）：每個案子的 can 列出證明上的句子，每句指到一個學習點，那個學習點要有證明題驗。"""
    g = sandbox / 'halls/semi/graph'
    blocks = lambda: [x['msg'] for x in graph.check('semi', sandbox) if x['code'] == 'G18' and x['level'] == 'block']
    assert not blocks()
    c = yamlio.read(g / 'cases.yaml')
    can = c['events']['case3.p']['can']
    assert [s['lp'] for s in can] == ['LP-SEMI-1201', 'LP-SEMI-1202']
    can.append({'text': '能看懂晶圓上的紅點圖', 'lp': 'LP-SEMI-1002'})
    yamlio.write(g / 'cases.yaml', c)
    assert blocks() == ['case3.p 的證明句「能看懂晶圓上的紅點圖」指到 LP-SEMI-1002，這個案子沒有證明題驗它']
    del c['events']['case3.p']['can']
    yamlio.write(g / 'cases.yaml', c)
    assert blocks() == ['case3.p 沒有寫證明上的句子（can）']


def _naive_answers(n, right, pack, sandbox, wrong_reason=0):
    """n 位沒學過的學生做 pack 這一組：前 right 位兩題都對；接著 wrong_reason 位選項對、理由錯。"""
    import json as _j
    items = {i['path']: i for i in _j.loads((sandbox / 'halls/semi/content/fab_v4.json').read_text(encoding='utf-8'))['items']}
    ids = graph.case_versions(yamlio.read(sandbox / 'halls/semi/graph/cases.yaml'))[pack]

    def pick(p, ok, reason_ok=True):
        it = items[p]
        a = it['answer'] if ok else (it['answer'] + 1) % len(it['options'])
        r = (it.get('more') or {}).get('reason')
        return [a] if r is None else [a, r if reason_ok else (r + 1) % len(it['more']['reasons'])]
    out = []
    for k in range(n):
        ok, rok = k < right + wrong_reason, k < right
        out.append({'id': f'S{k + 1:03d}', 'a': {p: pick(p, ok, rok) for p in ids}})
    return out


def test_naive_solver_rate_is_recorded_and_warned(sandbox):
    """G19 靠常識答對（core.md 規則 1、2）：沒學過的模擬學生做證明題，兩題都對的比例超過門檻就提醒；沒做過、題目改過也提醒。"""
    g = sandbox / 'halls/semi/graph'
    (g / 'naive.yaml').unlink(missing_ok=True)
    warns = lambda: {x['where']: x['msg'] for x in graph.check('semi', sandbox) if x['code'] == 'G19'}
    assert graph.spec(sandbox)['naive']['max'] == 0.35
    assert sorted(warns()) == [f'case{c}.p#{v}' for c in (1, 2, 3) for v in (1, 2, 3)]
    assert all('還沒做' in m for m in warns().values())

    packs = graph.naive_packs('semi', sandbox, n=25)
    pk = packs['case3.p#1']
    assert '頂樓的攝影機' in pk and '中午量到晶片 80 度' in pk and pk.count('｜S0') == 25
    assert '教學模型' not in pk and '"answer"' not in pk          # 不給解說和答案

    r = graph.naive_import('semi', {'case3.p#1': _naive_answers(25, 10, 'case3.p#1', sandbox),
                                    'case3.p#2': _naive_answers(25, 5, 'case3.p#2', sandbox, wrong_reason=6)}, sandbox, at='2026-12-27')
    assert r['case3.p#1']['both'] == 0.4 and r['case3.p#2']['both'] == 0.2       # 理由錯的不算對
    w = warns()
    assert '40%' in w['case3.p#1'] and '35%' in w['case3.p#1'] and 'case3.p#2' not in w
    assert '還沒做' in w['case1.p#1']

    import json as _j
    cp = sandbox / 'halls/semi/content/fab_v4.json'
    d = _j.loads(cp.read_text(encoding='utf-8'))
    next(i for i in d['items'] if i['path'] == 'p4.proof.s3b_1201')['stem'] += '（改過）'
    cp.write_text(_j.dumps(d, ensure_ascii=False), encoding='utf-8')
    assert '還沒做' in warns()['case3.p#2']                     # 題目改過，舊的比例不算數


def test_unit_of_count_words():
    """量詞是無因次；「片/小時」這類量詞每單位換成 1/hour；Ω/□ 的因次是歐姆。"""
    from foundry.graph import unit_of, measure_value
    assert unit_of('顆') is None and unit_of('片') is None
    assert unit_of('片/小時') == '1/hour'
    assert unit_of('Ω/□') == 'ohm'
    item = {'vars': {'W': {'value': 32, 'unit': '片/小時'}, 'H': {'value': 7.5, 'unit': '小時'}}, 'calc': 'W*H', 'unit': '片'}
    assert abs(measure_value(item) - 240) < 1e-9


def test_rule_min_versions_skips_single_version_nodes():
    """分流規則帶 min_versions 時，任一端只剩一版驗收（也沒有標準版）的邊不歸它管，要送判準。"""
    from foundry.graph import apply_rules
    rules = {'rules': [{'id': 'GR-X', 'status': '暫定', 'match': {'pair': ['軟', '沒有'], 'min_versions': 2}, 'then': '軟'}]}
    row = {'from': 'LP-A-0002', 'to': 'LP-A-0001', 'kind': '先備', 'draft': '沒有', 'rebuild': '軟'}
    two = {'LP-A-0001': {'proof': ['a', 'b']}, 'LP-A-0002': {'proof': ['a', 'b']}}
    assert apply_rules(row, rules, two)[1] == '軟'
    one = {'LP-A-0001': {'proof': ['a']}, 'LP-A-0002': {'proof': ['a', 'b']}}
    assert apply_rules(row, rules, one) is None
    std = {'LP-A-0001': {'proof': [], 'std': ['u0.B#c1']}, 'LP-A-0002': {'proof': ['a', 'b']}}
    assert apply_rules(row, rules, std)[1] == '軟'


def test_cards_show_representative_items_for_std_only_points(sandbox):
    """只由標準版驗收的點：卡上用量測題當代表題；有頁面驗收題的點不加。"""
    nodes = graph.lps('quantum', sandbox)
    h = graph._rep_html(nodes['LP-QC-0105'])
    assert '代表題（易）' in h and 'u0.B#c2' in h and '（答案）' in h and '答案：9 倍' in h
    assert graph._rep_html(nodes['LP-QC-0102']) == ''


def test_settle_agreed_edge_drops_rule_marks():
    """照（後來退回的）規則寫的邊，兩家各自畫得一樣時改成兩家一致，不再帶規則的 returned、ruled_at。"""
    nodes = graph.lps('quantum')
    for n in nodes.values():
        for key in ('prereqs', 'tools', 'starts'):
            for e in n.get(key) or []:
                if e.get('source') == '兩家一致':
                    assert 'returned' not in e and 'ruled_at' not in e, (n['id'], e['to'])


def test_every_hall_code_is_accepted_by_the_learning_point_id_rule():
    """館的設定寫什麼代號，學習點的代號規則就要收：不然那一館建的學習點全部被擋。"""
    rx = re.compile(yamlio.read(graph.ROOT / 'rules' / 'graph.yaml')['ids']['lp'])
    for p in sorted((graph.ROOT / 'halls').glob('*/hall.yaml')):
        code = yamlio.read(p)['code']
        assert rx.match(f'LP-{code}-0101'), f'{p.parent.name} 的代號 {code} 不在 rules/graph.yaml 的 ids.lp 裡'
