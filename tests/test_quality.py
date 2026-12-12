"""學習品質：標準本身、程式檢查、A3 審查包、匯入合併、精進單。"""
import json

from foundry import quality, yamlio
from foundry.cli import main
from foundry.model import load_hall


def test_standard_is_complete():
    std = quality.standard()
    crit = std['criteria']
    ids = [c['id'] for c in crit]
    assert len(ids) == len(set(ids)) >= 20
    layers = set(std['refine']['owners'])
    for c in crit:
        for k in ('layer', 'name', 'ask', 'pass', 'level', 'owner', 'check'):
            assert c.get(k), f'{c["id"]} 少了 {k}'
        assert c['level'] in std['levels'], c['id']
        assert c['layer'] in layers, f'{c["id"]} 的層「{c["layer"]}」沒有指定誰精進'
    assert {t['id'] for t in std['refine']['triggers']} >= {'R1', 'R2', 'R3', 'R4'}
    assert std['reviewer']['passes'] >= 2


def test_program_catches_hint_leaks(halls):
    fs, _ = quality.check(halls['quantum'])
    at = {(f.criterion, f.where) for f in fs}
    # 看示範算出來的就是這題的答案
    assert ('LQ-H1', 'quantum_v3:u5.num[0].gaps[0].hint.d') in at
    assert any(c == 'LQ-H1' and 'u5.frontier.steps[1]' in w for c, w in at)
    # 看示範接著這題算到一半的結果（16.8）往下算：替他算完前半段
    assert ('LQ-H2', 'quantum_v3:u3.dec.gaps[1].hint.d') in at
    # 進階延伸的逐步題沒有說明欄：判不了，記成一則疑問，不灌成 40 個問題
    assert not any(c == 'LQ-Q6' and '.frontier.steps[' in w for c, w in at)


def test_unknown_block_becomes_doubt(halls):
    std = quality.standard()
    std = dict(std, blocks={k: v for k, v in std['blocks'].items() if k != 'field'})
    _, doubts = quality.check(halls['quantum'], std)
    gaps = [d for d in doubts if d['kind'] == '標準沒涵蓋']
    assert gaps and all(d['where'].endswith('.field') for d in gaps) and len(gaps) == 9


def test_unit_text_marks_answer_and_hints(halls):
    h = halls['quantum']
    std = quality.standard()
    segs = quality.units(h, std)[('quantum_v3', 'u3')]
    t = quality.unit_text(h, 'quantum_v3', 'u3', segs)
    assert '【題 u3.dec.gaps[1]｜G4】' in t and '✓ 約 18.8 mK' in t
    assert '提點（看示範）：16.8 ÷ 19' in t
    assert 'u3.dec.gaps[1].hint.d：' not in t          # 提點已經掛在題目底下，不再重複列


def _a3(findings=(), doubts=(), applied=('LQ-U3', 'LQ-I2')):
    return json.dumps({'findings': list(findings), 'doubts': list(doubts), 'applied': list(applied),
                       'student_view': '有點難，但算出來很有成就感'}, ensure_ascii=False)


def test_review_sends_each_unit_twice_and_resumes(sandbox, monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY', 'dummy')
    h = load_hall('quantum', sandbox)
    sent = []

    def fake(req):
        body = json.loads(req.data)
        sent.append(body['contents'][0]['parts'][0]['text'])
        assert 'tools' not in body or not body['tools']          # 審查教學品質，不上網
        return json.dumps({'candidates': [{'content': {'parts': [{'text': _a3()}]}}]})
    p = quality.run(h, 'gemini', ['u3'], transport=fake, root=sandbox)
    assert len(sent) == 2 and sent[0] == sent[1]                 # 同一份審查包，獨立審兩次
    assert '±10%' in sent[0] and '計算機' in sent[0]              # 頁面的判分與計算機規則要讓 A3 知道
    quality.run(h, 'gemini', ['u3'], transport=fake, root=sandbox)
    assert len(sent) == 2                                        # 同一天再跑：已有回覆的不重送
    rows = [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines()]
    assert [r['id'] for r in rows] == ['quantum_v3:u3#1', 'quantum_v3:u3#2']
    # 匯入之後，內容和標準都沒變的單元，下次整館審查就略過（改版後只重審受影響的）
    quality.import_results(h, p, sandbox)
    p.unlink()
    sent.clear()
    quality.run(h, 'gemini', transport=fake, root=sandbox)
    assert sent and not any('【題 u3.' in x for x in sent)
    assert any('【題 u4.' in x for x in sent)


def _rows(units):
    """units：{unit: [pass1 回覆, pass2 回覆]} → 結果檔的列。"""
    out = []
    for u, resps in units.items():
        for n, r in enumerate(resps, 1):
            out.append({'id': f'quantum_v3:{u}#{n}', 'kind': 'quality', 'hall': 'quantum', 'page': 'quantum_v3', 'unit': u,
                        'pass': n, 'passes': len(resps), 'standard': '0.1', 'response': json.loads(r)})
    return out


def test_import_merges_passes_then_refine_opens_ticket_once(sandbox):
    h = load_hall('quantum', sandbox)
    leak = {'criterion': 'LQ-H1', 'level': '擋', 'where': 'u3.dec.gaps[1]', 'problem': '示範替他算完', 'suggest': '換數字'}
    leak2 = dict(leak, where='u3.dec.gaps[1].提點（看示範）', problem='示範用了 16.8，只剩一步')   # 第二次說法不同、位置寫法不同
    once = {'criterion': 'LQ-Q3', 'level': '改', 'where': 'u3.proof[1].items.A', 'problem': '湊數選項', 'suggest': '換迷思'}
    doubt = {'criterion': 'LQ-I2', 'kind': '不確定', 'where': '', 'note': '三個做法的代價不對等，算不算真的取捨？'}
    rows = _rows({
        'u3': [_a3([leak, once], [dict(doubt, where='u3.dec')]), _a3([leak2], [dict(doubt, where='u3.dec.gaps[0]')])],
        'u4': [_a3([], [dict(doubt, where='u4.dec')]), _a3()],
        'u6': [_a3([], [dict(doubt, where='u6.dec')]), _a3([], [dict(doubt, where='u6.dec')])],
    })
    f = sandbox / 'quality/quantum/2026-12-12-gemini.jsonl'
    f.parent.mkdir(parents=True)
    f.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')

    r = quality.import_results(h, f, sandbox, at='2026-12-12')
    assert r == {'units': 3, 'findings': 2, 'open': 1, 'unconfirmed': 1, 'doubts': 3}   # 同一單元兩次的同一則疑問只算一次
    fs = {x['criterion']: x for x in yamlio.read(sandbox / 'quality/quantum/findings.yaml')}
    assert fs['LQ-H1']['status'] == 'open' and fs['LQ-H1']['agree'] == '2/2' and fs['LQ-H1']['level'] == '擋'
    assert fs['LQ-Q3']['status'] == 'unconfirmed' and fs['LQ-Q3']['agree'] == '1/2'
    assert quality.import_results(h, f, sandbox, at='2026-12-12')['findings'] == 0       # 匯入兩次不重複

    t = quality.refine(sandbox, at='2026-12-12')
    assert [x['trigger'] for x in t] == ['R1'] and t[0]['criterion'].startswith('LQ-I2')
    assert t[0]['to'] == ['A2', 'A6'] and len(t[0]['doubts']) == 3
    assert (sandbox / f'quality/refine/{t[0]["id"]}.yaml').exists()
    assert quality.refine(sandbox, at='2026-12-13') == []                               # 已開過單的疑問不再算
    issue = quality.refine_issue(t)
    assert 'LQ-I2' in issue and 'A2、A6' in issue


def test_unconfirmed_becomes_open_when_seen_again(sandbox):
    h = load_hall('quantum', sandbox)
    once = {'criterion': 'LQ-Q3', 'level': '改', 'where': 'u3.proof[1].items.A', 'problem': '湊數選項', 'suggest': '換迷思'}
    d = sandbox / 'quality/quantum'
    d.mkdir(parents=True)
    for day, resps in (('2026-12-12', [_a3([once]), _a3()]), ('2026-12-19', [_a3([once]), _a3([dict(once, problem='不是真迷思')])])):
        f = d / f'{day}-gemini.jsonl'
        f.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in _rows({'u3': resps})), encoding='utf-8')
        quality.import_results(h, f, sandbox, at=day)
    [x] = yamlio.read(d / 'findings.yaml')
    assert x['status'] == 'open' and x['agree'] == '2/2' and x['at'] == '2026-12-19'


def test_cli_quality_check(capsys, monkeypatch):
    monkeypatch.setattr(quality, 'record_program_doubts', lambda *a, **k: None)   # 不寫進 repo 的疑問紀錄
    assert main(['quality', 'check', 'quantum']) in (0, None)
    out = capsys.readouterr().out
    assert '量子' in out and 'LQ-H1' in out and '不擋發布' in out


def test_daily_gets_only_daily_criteria(halls):
    std = quality.standard()
    std = dict(std, criteria=[dict(c, applies=['unit']) if c['id'] == 'LQ-U1' else c for c in std['criteria']])
    pk = {p['unit']: p['prompt'] for p in quality.packets(halls['quantum'], std, ['u3', 'daily'])}
    assert 'LQ-U1 ' in pk['u3'] and 'LQ-U1 ' not in pk['daily']
    assert 'LQ-Q3 ' in pk['daily']


def test_version_bump_retires_affected_doubts_only():
    std = {'version': '0.2', 'changes': [{'version': '0.2', 'affects': {'profiles': ['daily'], 'criteria': ['LQ-Q1']}}]}
    d = {'standard': '0.1', 'unit': 'daily', 'criterion': None}
    assert quality._stale(d, std)                                   # 每日一猜改過了：舊疑問等重審
    assert quality._stale(dict(d, unit='u3', criterion='LQ-Q1'), std)
    assert not quality._stale(dict(d, unit='u3', criterion='LQ-I2'), std)   # 沒動到的照樣累積
    assert not quality._stale(dict(d, standard='0.2'), std)                 # 新版提出的疑問照算


def test_refine_merges_into_open_ticket_and_never_overwrites(sandbox):
    q = sandbox / 'quality'
    q.mkdir()
    done = {'id': 'RF-2026-12-12-new', 'to': ['A6', 'A2'], 'trigger': 'R3', 'criterion': '（新標準？）', 'status': 'done',
            'doubts': [], 'doubts_ids': []}
    (q / 'refine').mkdir()
    yamlio.write(q / 'refine/RF-2026-12-12-new.yaml', done)

    def doubts(hall, crit, kind, n, start=0):
        return [{'id': f'{hall}{crit}{i}', 'run': f'{hall}/x', 'hall': hall, 'unit': f'u{i}', 'criterion': crit, 'kind': kind,
                 'where': f'{hall}_v3:u{i}.case', 'note': '判不了', 'standard': quality.standard(sandbox)['version']}
                for i in range(start, start + n)]
    rows = doubts('quantum', 'LQ-U7', '不確定', 3) + doubts('quantum', None, '標準沒涵蓋', 3)
    (q / 'doubts.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')
    t1 = quality.refine(sandbox, at='2026-12-12')
    assert sorted(t['id'] for t in t1) == ['RF-2026-12-12-LQ-U7', 'RF-2026-12-12-new-2']   # 已結案的單不被蓋掉
    assert yamlio.read(q / 'refine/RF-2026-12-12-new.yaml')['status'] == 'done'
    # 另一館再來 1 則同一條標準的疑問：沒到門檻，也併進還沒處理的那張單
    rows += doubts('semi', 'LQ-U7', '不確定', 1)
    (q / 'doubts.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')
    [t2] = quality.refine(sandbox, at='2026-12-12')
    assert t2['id'] == 'RF-2026-12-12-LQ-U7' and len(t2['doubts']) == 4 and t2['updated'] == '2026-12-12'
    assert '更新' in quality.refine_issue([t2])
    assert len(list((q / 'refine').glob('*.yaml'))) == 3


def test_overturned_judgments_open_ticket_then_close_retires_them(sandbox):
    q = sandbox / 'quality/quantum'
    q.mkdir(parents=True)
    fs = [{'id': f'f{i}', 'criterion': 'LQ-Q5', 'where': f'quantum_v3:u{i}.num[0]', 'level': '擋', 'by': 'A3', 'status': 'open'}
          for i in range(6)]
    yamlio.write(q / 'findings.yaml', fs)
    assert quality.judge('quantum', [f'f{i}' for i in range(4)], 'rejected', 'A6', '數量級按鈕', sandbox) == 4
    assert quality.judge('quantum', ['f4'], 'accepted', 'A6', '真的不一致', sandbox, level='改') == 1
    [t] = quality.refine(sandbox, at='2026-12-12')                     # 判過 5 件、推翻 4 件 ≥ 30%
    assert t['trigger'] == 'R4' and t['id'] == 'RF-2026-12-12-LQ-Q5-overturn' and t['to'] == ['A3', 'A2']
    assert {f['id']: f['level'] for f in yamlio.read(q / 'findings.yaml')}['f4'] == '改'
    done = quality.close(t['id'], ['A3', 'A2'], '審查包修正，標準不改', '補題型說明', sandbox, at='2026-12-12')
    assert done['status'] == 'done' and done['done']['decision'] == '審查包修正，標準不改'
    assert all(f.get('refined') == t['id'] for f in yamlio.read(q / 'findings.yaml') if f['status'] != 'open')
    assert quality.refine(sandbox, at='2026-12-13') == []               # 結案後不再重複觸發
