"""學習品質：標準本身、程式檢查、A3 審查包、匯入合併、精進單。"""
import json
import re

from foundry import quality, yamlio
from foundry.cli import main
from foundry.model import ROOT, load_hall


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
    assert std['reviewer']['passes'] == 1      # 12-19 起只審一次（「嚴格」的新定義）


def _edit_content(root, hall, page, fn):
    p = root / f'halls/{hall}/content/{page}.json'
    d = json.loads(p.read_text(encoding='utf-8'))
    fn(d)
    p.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
    return load_hall(hall, root)


def test_program_catches_hint_leaks(sandbox):
    # 館內的洩答已經用變更單修掉（CR-QC-0001、0004、0006）：在副本裡放回原本的提點
    def leak(d):
        seg = {s['path']: s for s in d['segments']}
        seg['u5.num[0].gaps[0].hint.d']['text'] = '例：等 50 μs 剩 37% → ln(0.37) ≈ −1 → T1 ≈ 50 μs。'
        seg['u3.dec.gaps[1].hint.d']['text'] = '16.8 ÷ 19 ≈ 0.88，√0.88 ≈ 0.94。'
    h = _edit_content(sandbox, 'quantum', 'quantum_v3', leak)
    at = {(f.criterion, f.where) for f in quality.check(h, root=sandbox)[0]}
    assert ('LQ-H1', 'quantum_v3:u5.num[0].gaps[0].hint.d') in at
    # 看示範接著這題算到一半的結果（16.8）往下算：替他算完前半段
    assert ('LQ-H2', 'quantum_v3:u3.dec.gaps[1].hint.d') in at


def test_frontier_steps_need_why(sandbox):
    """v0.3：進階延伸的逐步題也要有說明，沒有就是 LQ-Q6。"""
    hit = {}

    def drop(d):
        i = next(i for i in d['items'] if '.frontier.steps[' in i['path'])
        i['why'] = ''
        hit['uid'] = f'quantum_v3:{i["path"]}'
    h = _edit_content(sandbox, 'quantum', 'quantum_v3', drop)
    fs, doubts = quality.check(h, root=sandbox)
    assert ('LQ-Q6', hit['uid']) in {(f.criterion, f.where) for f in fs}
    assert not any(d.get('criterion') == 'LQ-Q6' for d in doubts)


def test_gap_prediction_must_be_fill_in(halls, sandbox):
    """v0.3 LQ-I5：缺口預測讓學生填數字或寫一句話，不用選擇題。"""
    h = halls['semi']
    std = quality.standard()
    assert not any(f.criterion == 'LQ-I5' for f in quality.check(h, std)[0])
    t = quality.unit_text(h, 'semi_v3', 'u3', quality.units(h, std)[('semi_v3', 'u3')])
    assert '【缺口預測｜作答方式：填數字（單位 %）】' in t

    def to_choice(d):
        base = next(s for s in d['segments'] if s['path'] == 'u3.gap.try.unit')
        d['segments'] = [s for s in d['segments'] if s['path'] != 'u3.gap.try.unit']
        d['segments'] += [dict(base, path=f'u3.gap.try.opts[{k}]', text=o) for k, o in enumerate(['還剩很多', '剩一點', '歸零'])]
    h2 = _edit_content(sandbox, 'semi', 'semi_v3', to_choice)
    [f] = [f for f in quality.check(h2, root=sandbox)[0] if f.criterion == 'LQ-I5']
    assert f.where == 'semi_v3:u3.gap.try' and '選擇' in f.msg and f.level == '改'


def test_ignored_criterion_is_dropped_everywhere(halls, sandbox):
    """refine.ignore（LQ-U7 一次十分鐘：決定不處理）：程式不報、不送 A3、疑問不開單。"""
    std = quality.standard()
    assert 'LQ-U7' in quality.ignored(std)
    tight = dict(std, timing=dict(std.get('timing', {}), main_line_minutes=1))
    assert not any(f.criterion == 'LQ-U7' for f in quality.check(halls['quantum'], tight)[0])
    loose = dict(tight, refine=dict(std['refine'], ignore=[]))
    assert any(f.criterion == 'LQ-U7' for f in quality.check(halls['quantum'], loose)[0])
    [pk] = quality.packets(halls['quantum'], std, ['u3'])[:1]
    assert 'LQ-U7 ' not in pk['prompt'] and 'LQ-U3 ' in pk['prompt']
    q = sandbox / 'quality'
    q.mkdir()
    rows = [{'id': f'u7-{i}', 'run': 'quantum/x', 'hall': 'quantum', 'unit': f'u{i}', 'criterion': 'LQ-U7', 'kind': '例外合理',
             'where': f'quantum_v3:u{i}', 'note': '超過一點但合理', 'standard': std['version']} for i in range(5)]
    (q / 'doubts.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')
    assert quality.refine(sandbox, at='2026-12-13') == []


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
    assert '提點（看示範）：例：' in t
    assert 'u3.dec.gaps[1].hint.d：' not in t          # 提點已經掛在題目底下，不再重複列


def _a3(findings=(), doubts=(), applied=('LQ-U3', 'LQ-I2')):
    return json.dumps({'findings': list(findings), 'doubts': list(doubts), 'applied': list(applied),
                       'student_view': '有點難，但算出來很有成就感'}, ensure_ascii=False)


def test_unit_text_hides_blanks_the_student_has_not_filled(halls):
    """講解裡挖空的字，學生答完才看得到。審查包照學生看到的寫，才不會把空格當成「答案寫在上一行」。"""
    h = halls['semi']
    seg = next(s for s in h.segments if s.page == 'semi_v3' and s.path == 'u0.num[0].t')
    assert '⬚' in seg.seen and '⬚' not in seg.text
    t = quality.unit_text(h, 'semi_v3', 'u0', [s for s in h.segments if s.page == 'semi_v3' and s.unit == 'u0'])
    assert f'u0.num[0].t：{seg.seen}' in t and f'u0.num[0].t：{seg.text}' not in t
    assert '⬚' in quality.PROMPT_REVIEW


def test_review_sends_each_unit_once_and_resumes(sandbox, monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY', 'dummy')
    h = load_hall('quantum', sandbox)
    sent = []

    def fake(req):
        body = json.loads(req.data)
        sent.append(body['contents'][0]['parts'][0]['text'])
        assert 'tools' not in body or not body['tools']          # 審查教學品質，不上網
        return json.dumps({'candidates': [{'content': {'parts': [{'text': _a3()}]}}]})
    p = quality.run(h, 'gemini', ['u3'], transport=fake, root=sandbox)
    assert len(sent) == 1                                        # 12-19 起每個單元只審一次
    assert '±10%' in sent[0] and '計算機' in sent[0]              # 頁面的判分與計算機規則要讓 A3 知道
    quality.run(h, 'gemini', ['u3'], transport=fake, root=sandbox)
    assert len(sent) == 1                                        # 同一天再跑：已有回覆的不重送
    rows = [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines()]
    assert [r['id'] for r in rows] == ['quantum_v3:u3#1']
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
    assert main(['quality', 'check', 'semi', '-v']) in (0, None)
    out = capsys.readouterr().out
    assert '半導體' in out and '不擋發布' in out
    n = int(re.search(r'館：(\d+) 個', out).group(1))
    assert n == 0 or '｜LQ-' in out   # 有發現時，-v 逐條列出（不靠內容一定有毛病）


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
    rows = doubts('quantum', 'LQ-U3', '不確定', 3) + doubts('quantum', None, '標準沒涵蓋', 3)
    (q / 'doubts.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')
    t1 = quality.refine(sandbox, at='2026-12-12')
    assert sorted(t['id'] for t in t1) == ['RF-2026-12-12-LQ-U3', 'RF-2026-12-12-new-2']   # 已結案的單不被蓋掉
    assert yamlio.read(q / 'refine/RF-2026-12-12-new.yaml')['status'] == 'done'
    # 另一館再來 1 則同一條標準的疑問：沒到門檻，也併進還沒處理的那張單
    rows += doubts('semi', 'LQ-U3', '不確定', 1)
    (q / 'doubts.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')
    [t2] = quality.refine(sandbox, at='2026-12-12')
    assert t2['id'] == 'RF-2026-12-12-LQ-U3' and len(t2['doubts']) == 4 and t2['updated'] == '2026-12-12'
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


def test_try_first_is_a_design_option_not_required(sandbox):
    """core.md：先猜再動手是設計選項。單元沒有 guess、gap，程式不報 LQ-U3；LQ-U3 只給 A3 參考，層級是建議。"""
    c = next(c for c in quality.standard()['criteria'] if c['id'] == 'LQ-U3')
    assert c['level'] == '建議' and '程式' not in c['check']

    def drop(d):
        d['segments'] = [s for s in d['segments'] if not s['path'].startswith(('u3.guess', 'u3.gap'))]
    h = _edit_content(sandbox, 'semi', 'semi_v3', drop)
    assert not any(f.criterion == 'LQ-U3' for f in quality.check(h, root=sandbox)[0])


def test_pages_left_out_say_who_checks_them_and_which_criteria_carry_over():
    """沒納入審查的頁面要寫明：現在誰在顧、以後哪些條文可以直接沿用（條文代號要存在）。"""
    std = yamlio.read(ROOT / 'rules' / 'learning_quality.yaml')
    ids = {c['id'] for c in std['criteria']}
    cfg = yamlio.read(ROOT / 'foundry.yaml')['pages']
    left = {p for p, s in cfg.items() if s.get('kind') in ('stations', 'cases')} - set(std['pages'])
    assert left == set(std['not_yet'])
    for page, d in std['not_yet'].items():
        assert d['by'] and set(d['carry']) <= ids, page
