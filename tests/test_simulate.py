"""內測期的模擬專家：回答分三層（模擬／內部／外部專家），只有外部專家算放權；盲答包、Gemini 作答、三方比對、內部裁決。"""
import json
import re

from foundry import changes, expert, simulate, yamlio
from foundry.model import load_hall

from test_expert import _doc


def _rows(root):
    p = root / 'data/metrics/calibration.jsonl'
    return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []


def _times(root):
    p = root / 'data/metrics/human_time.jsonl'
    return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []


def test_tier_of():
    assert expert.tier_of('sim:claude') == 'sim' and expert.tier_of('sim:panel') == 'sim'
    assert expert.tier_of('敬欽') == 'internal'
    assert expert.tier_of('林教授') == 'expert'


def test_sim_answers_are_provisional_and_never_override_experts(sandbox):
    b = expert.load_batch('calib-001', sandbox)
    before = {c.id for c in changes.load_all('semi', sandbox)}
    r = expert.import_answers(b, _doc(), 'sim:claude', '2026-12-14', sandbox)
    assert r['tier'] == 'sim'
    rule = yamlio.read(sandbox / 'rules/calibrated.yaml')['R-teaching-ratio']
    assert rule['status'] == 'provisional' and rule['tier'] == 'sim'
    pre = {p['id']: p for p in yamlio.read(sandbox / 'rules/precedents.yaml')}
    assert pre['P-calib-001-c4']['status'] == '暫定' and pre['P-calib-001-c4']['tier'] == 'sim'
    h1 = next(d for d in yamlio.read(sandbox / 'halls/quantum/decisions.yaml') if d['id'] == 'H1')
    assert h1['status'] == 'decided' and h1['decided']['tier'] == 'sim'
    t = (sandbox / 'halls/semi/teaching.yaml').read_text(encoding='utf-8')
    assert 'tier: sim' in t
    chs = [c for c in changes.load_all('semi', sandbox) if str(c.data.get('source', '')).startswith('expert:') and c.id not in before]
    assert chs and all(c.data['tier'] == 'sim' and c.data['reason'].startswith('模擬專家（sim:claude）') for c in chs)
    assert not [x for x in _times(sandbox) if x.get('by') == 'sim:claude']        # 模擬不記真人時間
    # 放權只看外部專家：模擬答了也還是 0 張
    st = expert.stats(sandbox)
    assert st['categories']['教學數值']['n'] == 0
    o = st['others']['sim:claude']
    assert o['tier'] == 'sim' and o['categories']['教學數值']['vs_agent']['n'] == 4
    assert expert.answered_by('calib-001', sandbox) == [] and expert.answered_by('calib-001', sandbox, ('sim',)) == ['sim:claude']
    # 外部專家答了：蓋過暫定的
    expert.import_answers(expert.load_batch('calib-001', sandbox), _doc(), '林教授', '2026-12-14', sandbox)
    rule = yamlio.read(sandbox / 'rules/calibrated.yaml')['R-teaching-ratio']
    assert rule['status'] == 'confirmed' and rule['tier'] == 'expert'
    st = expert.stats(sandbox)
    assert st['categories']['教學數值']['n'] == 4
    assert st['others']['sim:claude']['categories']['教學數值']['vs_expert'] == {'n': 4, 'agree': 1.0}
    # 之後模擬再答：外部專家的結論不動
    r = expert.import_answers(expert.load_batch('calib-001', sandbox), _doc(), 'sim:gemini', '2026-12-14', sandbox)
    assert 'R-teaching-ratio' in r['kept'] and 'P-calib-001-c4' in r['kept']
    pre = {p['id']: p for p in yamlio.read(sandbox / 'rules/precedents.yaml')}
    assert pre['P-calib-001-c4']['by'] == '林教授' and pre['P-calib-001-c4']['status'] == '確認'
    assert yamlio.read(sandbox / 'rules/calibrated.yaml')['R-teaching-ratio']['status'] == 'confirmed'


def test_apply_false_only_records_agreement(sandbox):
    b = expert.load_batch('calib-001', sandbox)
    r = expert.import_answers(b, _doc(), 'sim:claude', '2026-12-14', sandbox, apply=False)
    assert len(r['answered']) == 10 and not r['decided'] and not r['changes'] and not r['precedents']
    assert not (sandbox / 'rules/precedents.yaml').exists() or not yamlio.read(sandbox / 'rules/precedents.yaml')
    assert len([x for x in _rows(sandbox) if x['by'] == 'sim:claude']) == 9 + 4
    assert all(d['status'] == 'pending' for d in yamlio.read(sandbox / 'halls/quantum/decisions.yaml') if d['id'] == 'H1')


def test_blind_packet_hides_pipeline_views(sandbox):
    pk = simulate.packet(expert.load_batch('calib-001', sandbox), sandbox)
    assert len(pk) == 10
    for p in pk:
        assert not {'agent', 'recommend', 'pred', 'conf', 'says'} & set(p)
    c10 = next(p for p in pk if p['id'] == 'c10')
    assert all(set(it) == {'k', 's'} for it in c10['items'])                  # 每句底下 Agent 的意見拿掉
    text = simulate.card_text(c10)
    assert '不用改，1822 年' not in text and '1822 年，傅立葉' in text
    c2 = next(p for p in pk if p['id'] == 'c2')
    assert '〔門檻：用你在 c1 卡答的結果〕' in c2['rule']
    assert '最多放大到 10 倍' in simulate.card_text(c2, {'c1': '沒寫理由時，最多放大到 10 倍；超過就送您看。'})
    dq = simulate.packet(expert.load_batch('decide-quantum', sandbox), sandbox)
    h2 = next(p for p in dq if p['id'] == 'quantum-H2')
    assert h2['options'][-1]['key'] == '?' and '建議選' not in json.dumps(h2, ensure_ascii=False)
    r1 = next(p for p in dq if p['id'] == 'quantum-R1')
    assert r1['evidence'] and r1['evidence'][0]['card'] == 'F-QC-0004'       # 相關事實卡的原句
    assert '【頁面上的' in r1['context'] or '【事實卡的說法】' in r1['context']


def test_threshold_answer_becomes_page_steps():
    c = {'type': 'thr', 'ladder': [1.5, 3, 10, 40], 'follow': '追問'}
    val = lambda m: expert.thr_result(c, simulate.to_page(c, {'answer': {'max': m, 'follow': '可以'}}))['value']
    assert val(3) == 3 and val(10) == 10 and val(40) == 40 and val(0) == 1 and val(5) == 3
    assert simulate.to_page(c, {'answer': {'max': 3}}) is None                 # 追問沒答：當沒答
    assert simulate.to_page({'type': 'tri'}, {'answer': '大概可以'}) is None    # 格式不對：當沒答


def _answers(pick):
    """第 1 批十張卡的模擬回答：pick(card) 決定答案。"""
    return {'by': 'x', 'answers': {cid: {'answer': pick(cid), 'reason': f'{cid} 的理由', 'quote': '原句', 'url': 'https://example.org'}
                                   for cid in [f'c{i}' for i in range(1, 11)]}}


BASE = {'c1': {'max': 10, 'follow': '可以'}, 'c2': '對', 'c3': '可以', 'c4': '可以', 'c5': '可以', 'c6': 'B', 'c7': '可以',
        'c8': '可以', 'c9': '要改', 'c10': {'0': '不用改', '1': '不用改', '2': '要改', '3': '不用改'}}


def test_panel_applies_only_consensus_and_routes_disputes_to_internal(sandbox):
    d = simulate.sim_dir('calib-001', sandbox)
    d.mkdir(parents=True)
    A = _answers(lambda c: BASE[c])
    B = _answers(lambda c: {'c3': '要改', 'c5': '不確定'}.get(c, BASE[c]))          # c3 意見不一、c5 B 不確定
    (d / 'claude.json').write_text(json.dumps(A, ensure_ascii=False))
    (d / 'gemini.json').write_text(json.dumps(B, ensure_ascii=False))
    rows = {r['id']: r for r in simulate.compare(expert.load_batch('calib-001', sandbox), A, B)}
    assert rows['c1']['status'] == '三方一致' and rows['c3']['status'] == 'A、B 不一致'
    assert rows['c5']['status'] == '有人不確定'
    pred = {c['id']: (c.get('agent') or {}).get('pred') for c in expert.load_batch('calib-001', sandbox)['cards']}
    r = simulate.panel(['calib-001'], sandbox, at='2026-12-14')
    x = r['batches']['calib-001']
    agreed = {k for k, v in rows.items() if v['consensus']}
    assert x['consensus'] == len(agreed) and 'c3' not in agreed and 'c5' not in agreed
    # 三方一致的才套用：判例由 sim:panel 寫、標暫定；意見不一的沒有判例
    pre = {p['id']: p for p in yamlio.read(sandbox / 'rules/precedents.yaml')}
    assert pre['P-calib-001-c1']['by'] == 'sim:panel' and pre['P-calib-001-c1']['status'] == '暫定'
    assert 'P-calib-001-c3' not in pre and 'P-calib-001-c5' not in pre
    assert x['applied']['decided'] == ['quantum/H1']                          # c1 寫明理由可以 → 結掉 H1（暫定）
    # 一致率：A、B 各記一次，三方一致的套用不重複記
    bys = {row['by'] for row in _rows(sandbox)}
    assert bys == {'sim:claude', 'sim:gemini'}
    # 意見不一的 → 內部裁決頁，看得到兩位模擬專家的答案
    assert r['internal'] == 'internal-001'
    ib = yamlio.read(sandbox / 'batches/internal-001.yaml')
    assert set(ib['include']['calib-001']) == set(BASE) - agreed
    b = expert.load_batch('internal-001', sandbox)
    c3 = next(c for c in b['cards'] if c['id'] == 'c3')
    assert c3['origin'] == 'calib-001' and '模擬專家 B（Gemini）選「要改」' in c3['note']
    assert c3['note'].startswith('A、B 不一致') and c3['agent'].get('pred') == '可以'      # Agent 的判斷照舊，另起一塊
    assert expert.build(b, sandbox / 'dist', sandbox).exists()
    # 內部裁決：暫定（內部），判例與一致率記回原批
    doc = {'ans': {'c3': {'v': '可以'}, 'c5': {'v': '不確定'}}, 'sec': {'c3': 30, 'c5': 12}}
    ri = expert.import_answers(b, doc, '敬欽', '2026-12-14', sandbox)
    assert ri['tier'] == 'internal'
    pre = {p['id']: p for p in yamlio.read(sandbox / 'rules/precedents.yaml')}
    assert pre['P-calib-001-c3']['tier'] == 'internal' and pre['P-calib-001-c3']['status'] == '暫定'
    assert any(row['by'] == '敬欽' and row['batch'] == 'calib-001' and row['card'] == 'c3' for row in _rows(sandbox))
    assert any(t['by'] == '敬欽' and t['seconds'] == 30 for t in _times(sandbox))  # 內部是真人：記時間
    assert expert.answered_by('internal-001', sandbox, ('internal',)) == ['敬欽']
    assert pred['c3'] == '可以'


def test_gemini_runner_answers_rule_card_with_its_own_threshold(sandbox, monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY', 'test')
    seen = {}

    def fake(req):
        prompt = json.loads(req.data)['contents'][0]['parts'][0]['text']
        cid = re.search(r'編號：([A-Za-z0-9-]+)', prompt).group(1)
        seen[cid] = prompt
        ans = BASE.get(cid)
        return json.dumps({'candidates': [{'content': {'parts': [{'text': json.dumps(
            {'answer': ans, 'reason': '理由', 'quote': '原句', 'url': 'https://example.org', 'confidence': '中'}, ensure_ascii=False)}]}}]})
    b = expert.load_batch('calib-001', sandbox)
    p = simulate.ask_gemini(b, sandbox, transport=fake)
    res = json.loads(p.read_text())
    assert len(res['answers']) == 10 and not res['errors'] and res['by'] == 'sim:gemini'
    assert '最多放大到 10 倍' in seen['c2']                                   # 確認規則卡代入它自己在 c1 答的門檻
    assert '看不到產線的建議' in seen['c4'] and '情境要寫明理由' not in seen['c1']
    # 再跑一次：答過的不重送
    seen.clear()
    simulate.ask_gemini(b, sandbox, transport=fake)
    assert not seen


def test_reopen_puts_provisional_decisions_back_for_experts(sandbox):
    expert.import_answers(expert.load_batch('calib-001', sandbox), _doc(), 'sim:claude', '2026-12-14', sandbox)
    p = expert.provisional(sandbox)
    assert 'quantum/H1' in p['decisions'] and 'R-teaching-ratio' in p['rules'] and p['changes'] and p['precedents']
    ids = expert.reopen(sandbox)
    assert 'quantum/H1' in ids
    h1 = next(d for d in load_hall('quantum', sandbox).decisions if d['id'] == 'H1')
    assert h1['status'] == 'pending' and h1['provisional']['by'] == 'sim:claude'
    assert 'quantum/H1' not in expert.provisional(sandbox)['decisions']


def test_panel_handles_sample_cards_keyed_by_segment(sandbox):
    """抽查卡的答案以段落路徑為鍵：比對與給內部看的說明都要接得住（第一次實跑在這裡出錯）。"""
    b = expert.load_batch('decide-quantum', sandbox)
    h4 = next(c for c in b['cards'] if c['type'] == 'sample')
    keys = [str(k) for k in range(len(h4['items']))]
    A = {'answers': {h4['id']: {'answer': {k: 'ok' for k in keys}, 'reason': 'A', 'quote': '原句'}}}
    B = {'answers': {h4['id']: {'answer': {k: ('fix' if k == '0' else 'ok') for k in keys}, 'reason': 'B'}}}
    r = next(x for x in simulate.compare(b, A, B) if x['id'] == h4['id'])
    assert r['status'] == 'A、B 不一致'
    assert simulate._say(h4, B['answers'][h4['id']], r['B']).startswith('第 1 段「fix」、第 2 段「ok」')


def test_proxy_answers_internal_cards_under_owner_principle(sandbox):
    """內部裁決代答：代答包附原則與兩位模擬專家的答案，本人答過的卡不代答；匯入走內部層，名字標明是代答。"""
    d = simulate.sim_dir('calib-001', sandbox)
    d.mkdir(parents=True)
    (d / 'claude.json').write_text(json.dumps(_answers(lambda c: BASE[c]), ensure_ascii=False))
    (d / 'gemini.json').write_text(json.dumps(_answers(lambda c: {'c3': '要改', 'c5': '要改'}.get(c, BASE[c])), ensure_ascii=False))
    r = simulate.panel(['calib-001'], sandbox, at='2026-12-15')
    b = expert.load_batch(r['internal'], sandbox)
    ids = {c['id'] for c in b['cards']}
    assert {'c3', 'c5'} <= ids
    cfg = {'active': True, 'by': 'Claude（代敬欽・嚴格）', 'for': '敬欽', 'principle': '嚴格：嚴在形式規範、專家規則與鐵律'}
    pk = simulate.proxy_packet(b, sandbox, skip={'c5'}, cfg=cfg)
    assert '嚴格：嚴在形式規範、專家規則與鐵律' in pk and '拿不準是硬還是軟時，選硬' in pk and '不加碼' in pk
    assert '## c3' in pk and '## c5' not in pk and '模擬專家 B（Gemini）選「要改」' in pk
    res = {'by': cfg['by'], 'answers': {'c3': {'answer': '要改', 'reason': '從嚴'}, 'zz': {'answer': '對'},
                                         'c5': {'answer': '不存在的選項', 'reason': ''}}}
    doc = simulate.proxy_doc(b, res)
    assert set(doc['ans']) == {'c3'} and set(doc['bad']) == {'zz', 'c5'}
    ri = expert.import_answers(b, doc, cfg['by'], '2026-12-15', sandbox, tier='internal', timed=False)
    assert ri['tier'] == 'internal'
    pre = {p['id']: p for p in yamlio.read(sandbox / 'rules/precedents.yaml')}
    assert pre['P-calib-001-c3']['by'] == cfg['by'] and pre['P-calib-001-c3']['status'] == '暫定'
    assert not any(t['by'] == cfg['by'] for t in _times(sandbox))           # 代答不是真人：不記作答時間


def test_packet_role_follows_batch_expert():
    """盲答包開頭的角色跟著批次的判定人走：LXA 的卡不能叫模擬專家扮科學領域專家。"""
    assert '學習體驗架構師（LXA）' in simulate.packet_md({'id': 'x', 'expert': 'LXA'}, [])
    assert '科學領域專家' in simulate.packet_md({'id': 'x', 'expert': '領域專家'}, [])
    assert '學習體驗架構師' not in simulate.packet_md({'id': 'x', 'expert': '領域專家'}, [])
