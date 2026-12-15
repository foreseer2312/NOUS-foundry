"""知識圖譜產線：節點、程式檢查、缺口、跨館合併、比對分流、規則、回存。"""
import json
import re

from foundry import graph, yamlio


def test_nodes_load_and_ids(clean_root):
    spec = graph.spec(clean_root)
    nodes = graph.lps('quantum', clean_root)
    assert len(nodes) == 45                                   # 36 個目標，9 個拆成兩件事
    assert all(re.match(spec['ids']['lp'], k) for k in nodes)
    assert all(re.match(spec['ids']['tool'], k) for k in graph.tools(clean_root))
    assert len(graph.starts(clean_root)) == 9
    # 每題驗收題剛好對到一個學習點；學習點的驗收題都在頁面上
    f = graph.check('quantum', clean_root)
    assert not [x for x in f if x['code'] in ('G0', 'G1', 'G2', 'G8') and x['level'] == 'block']


def test_spec_check_blocks_until_measure_items_exist(clean_root):
    f = graph.check('quantum', clean_root)
    g3 = [x for x in f if x['code'] == 'G3' and x['level'] == 'block']
    assert len(g3) == 45 and all('量測題' in x['msg'] and '迷思' in x['msg'] for x in g3)


def test_gaps_reproduce_sim100(clean_root):
    """試點的通過標準：圖譜自己標出 dB 與 e 的次方是高一生的硬先備缺口。"""
    g = graph.gaps('quantum', clean_root)
    by = {}
    for x in g:
        by.setdefault(x['node'], set()).add(x['unit'])
    assert set(by) == {'TL-0007', 'TL-0005'}
    assert by['TL-0007'] == {'u4'}                 # 微波控制
    assert 'u7' in by['TL-0005']                   # 編譯
    # 單元 6 的 ln 題目把值給了：不算硬用到，所以不是缺口（sim100 也沒有說它最低）
    assert not [x for x in g if x['node'] == 'TL-0004']


def test_tools_merge_across_halls(clean_root):
    t = graph.tools(clean_root)
    alias = {(a['page'], a['code']): k for k, v in t.items() for a in v['aliases']}
    assert alias[('semi_v3', 'T1')] == alias[('quantum_v3', 'T1')] == 'TL-0001'
    assert alias[('semi_v3', 'T7')] == alias[('quantum_v3', 'T7')] == 'TL-0005'
    assert alias[('quantum_v3', 'T9')] == 'TL-0007'
    assert alias[('semi_v3', 'T2')] != alias[('quantum_v3', 'T2')]       # 同代號、不同工具：不能合併
    assert graph.formulas(t['TL-0002']['aliases'][0]['body']) & graph.formulas(t['TL-0010']['aliases'][0]['body']) == {'E=hf'}


def test_sync_tools_is_stable(sandbox):
    before = {k: v['aliases'] for k, v in graph.tools(sandbox).items()}
    r = graph.sync_tools(root=sandbox)
    assert not r['new'] and not r['merged']
    assert {k: [a['code'] for a in v['aliases']] for k, v in graph.tools(sandbox).items()} == \
        {k: [a['code'] for a in v] for k, v in before.items()}
    assert any(p['a'] == 'TL-0002' and p['b'] == 'TL-0010' for p in r['proposals'])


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
