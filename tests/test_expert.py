"""專家作答頁：判準卡與決策卡同一個作答頁；回覆寫回規則、判例、教學值、變更單與決策卡。"""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from foundry import changes, expert, yamlio
from foundry.checks import premise
from foundry.model import load_hall

ROOT = Path(__file__).resolve().parent.parent


def _doc():
    """一位專家答完第 1 批：門檻 3 倍、寫明理由可以；c4 要改（和 Agent 不同）、c5 不確定、c6 選改寫、c10 第 3 句要改。"""
    return {'batch': 'calib-001', 'done': True,
            'ans': {'c1': {'steps': [{'k': 1, 'yes': True}, {'k': 2, 'yes': False}], 'f': '可以'},
                    'c2': {'v': '對'}, 'c3': {'v': '可以'}, 'c4': {'v': '要改', 'r': '手機 LDO 的封裝熱阻沒那麼高'},
                    'c5': {'v': '不確定'}, 'c6': {'v': 'B'}, 'c7': {'v': '可以'}, 'c8': {'v': '可以'},
                    'c9': {'v': '要改'}, 'c10': {'v': {'0': '不用改', '1': '不用改', '2': '要改', '3': '不用改'}}},
            'sec': {f'c{i}': 20 + i for i in range(1, 11)}}


def test_two_kinds_of_cards_share_one_page_but_differ():
    b = expert.load_batch('calib-001')
    assert [c['type'] for c in b['cards']].count('tri') == 6
    assert {c['type'] for c in b['cards']} == set(expert.CALIB_TYPES)
    assert all(c['agent'].get('says') for c in b['cards'])           # 判準卡：每張都附 Agent 的判斷
    d = expert.load_batch('decide-quantum')
    assert {c['type'] for c in d['cards']} <= set(expert.DECIDE_TYPES)
    ids = [c['id'] for c in d['cards']]
    assert 'quantum-H1' not in ids        # H1 由判準卡 c1 一起結掉，不重複問
    assert 'quantum-H3' not in ids        # 已決定的不送


def test_page_has_purpose_steps_and_every_card():
    b = expert.load_batch('calib-001')
    html = expert.render(b)
    for must in ('目的', '請教授配合三件事', '能達到什麼', '10 張卡有五種', '約 15 分鐘', '開始作答', '複製全部回答',
                 '半導體館 8 張、量子館 1 張、兩館共用 1 張'):
        assert must in html, must
    data = json.loads(re.search(r'<script type="application/json" id="data">(.*?)</script>', html, re.S).group(1))
    assert [c['id'] for c in data['cards']] == [f'c{i}' for i in range(1, 11)]
    assert data['storage_key'] == 'calib1'
    # Agent 的預測答案、變更單、要結掉的決策卡只留在 Git，不放進頁面
    for c in data['cards']:
        assert not {'pred', 'change', 'resolves', 'covers'} & set(c)
    assert '</script' not in re.search(r'id="data">(.*?)</script>', html, re.S).group(1)


def test_decision_page_intro_and_options(sandbox):
    d = expert.load_batch('decide-quantum', sandbox)
    html = expert.render(d, sandbox)
    assert '請您裁決' in html and '請您配合三件事' in html
    data = json.loads(re.search(r'id="data">(.*?)</script>', html, re.S).group(1))
    h2 = next(c for c in data['cards'] if c['id'] == 'quantum-H2')
    assert [o['key'] for o in h2['options']] == ['1', '2', '3']
    h4 = next(c for c in data['cards'] if c['id'] == 'quantum-H4')
    assert [i['sg'] for i in h4['items']] == ['u2.research', 'u5.research', 'u6.research']


def test_decision_cards_read_like_calibration_cards(sandbox):
    """決策卡比照判準卡：看得到原文、重查意見、建議改成（標出改了哪裡），選項說明選了會怎樣，不露出內部代號。"""
    html = expert.render(expert.load_batch('decide-quantum', sandbox), sandbox)
    data = json.loads(re.search(r'id="data">(.*?)</script>', html, re.S).group(1))
    cards = {c['id']: c for c in data['cards']}
    r10 = cards['quantum-R10']
    assert all(k in r10['ctx'] for k in ('頁面上的原文', '重查的意見', '建議改成', '<ins>', '看來源原句'))
    assert r10['where'].startswith('量子館 u1｜') and r10['title'].startswith('研究者還在問：')
    assert [o['label'] for o in r10['options']] == ['照建議改', '維持原文', '請別人重讀來源'] and all(o['hint'] for o in r10['options'])
    r3 = cards['quantum-R3']        # 查不到：沒有建議改寫，不能選「照建議改」；整道題照頁面排出來
    assert [o['key'] for o in r3['options']] == ['2', '3'] and '頁面上的題目' in r3['ctx'] and '正解' not in r3['title']
    assert cards['quantum-H2']['recommend'] == '1'          # 兩個建議時只標第一個，另一個寫在理由裡
    blob = json.dumps(data['cards'], ensure_ascii=False)
    assert not re.search(r'\bA3\b|E-SEMI-|quantum_v3:', blob)


def test_artifact_url_from_slug():
    assert expert.artifact_url('eaef00df-502e-4661-90e4-0b8d4e119003') == 'https://claude.ai/artifact/W1cfr4KADv1ShA29cPzLS6'
    assert expert.artifact_url('9346e643-6fda-4438-8ac2-d7decf30b7ee') == 'https://claude.ai/artifact/KBp173f1XEWWSYDXaBJJ61'
    assert expert.artifact_url('062d0ae6-dfff-430e-b228-8ed3ed153bf7') == 'https://claude.ai/artifact/1mEVipD8Ck5qajKrfx62ML'   # 前面補 1


def test_parse_reply_accepts_db_doc_rows_and_copied_text():
    doc = _doc()
    assert expert.parse_reply(json.dumps(doc))[0]['ans']['c2'] == {'v': '對'}
    rows = '\n'.join(json.dumps({'id': f'answers/{u}', 'data': doc}) for u in ('u1', 'u2'))
    got = expert.parse_reply(rows)
    assert [g['uid'] for g in got] == ['u1', 'u2']
    text = '1. 線材帶進混合室的熱\n回答：……\n\n（下面這行給程式讀，請一起貼上）\nFOUNDRY-REPLY ' + json.dumps(doc, ensure_ascii=False)
    assert expert.parse_reply(text)[0]['sec']['c3'] == 23


def test_import_turns_answers_into_rules_precedents_changes_and_decisions(sandbox):
    b = expert.load_batch('calib-001', sandbox)
    r = expert.import_answers(b, _doc(), '林教授', '2026-12-14', sandbox)
    assert len(r['answered']) == 10 and r['unsure'] == ['c5']
    # 找門檻＋確認規則 → 一條規則
    rule = yamlio.read(sandbox / 'rules/calibrated.yaml')['R-teaching-ratio']
    assert rule['value'] == 3 and rule['with_reason'] == '可以' and rule['status'] == 'confirmed'
    assert '最多放大到 3 倍' in rule['rule']
    # 判準卡順便結掉決策卡 H1
    assert r['decided'] == ['quantum/H1']
    h1 = next(d for d in yamlio.read(sandbox / 'halls/quantum/decisions.yaml') if d['id'] == 'H1')
    assert h1['status'] == 'decided' and h1['decided']['choice'] == '2'
    # 教學值的審查紀錄
    t = {x['id']: x for x in yamlio.read(sandbox / 'halls/semi/teaching.yaml')}
    assert t['S6']['reviewed']['verdict'] == '合理' and t['S7']['reviewed']['verdict'] == '要改'
    assert t['S8']['reviewed']['verdict'].startswith('不確定')
    # 變更單：c6 選改寫、c9 要改、c10 第 3 句要改，兩版頁面各一張
    srcs = {c.data['source'] for c in changes.load_all('semi', sandbox) if str(c.data.get('source', '')).startswith('expert:')}
    want = {f'expert:calib-001/{c}@{pg}' for c in ('c9', 'c10#3') for pg in ('semi_v2', 'semi_v3')}
    assert want <= srcs
    # c6 選改寫：頁面已經照內部裁決改過（原文不在了）→ 不硬開，列在要處理；沒改過的副本就開單
    c6 = {f'expert:calib-001/c6@{pg}' for pg in ('semi_v2', 'semi_v3')}
    assert c6 <= srcs or any('c6' in p for p in r['problems'])
    # 判例庫：每張卡（看變動是每一句）一條
    pre = yamlio.read(sandbox / 'rules/precedents.yaml')
    assert len(pre) == 9 + 4
    # 一致率：c4（Agent 說可以、專家說要改）不一致；c5 不確定不算
    rows = [json.loads(l) for l in (sandbox / 'data/metrics/calibration.jsonl').read_text().splitlines()]
    c4 = next(x for x in rows if x['card'] == 'c4')
    assert c4['agree'] is False and next(x for x in rows if x['card'] == 'c5')['agree'] is None
    assert any(u.startswith('semi_v3:u6.frontier.steps[0].t') for u in r['reverify'])
    # 重匯入：不重開變更單、不重記
    n_rows = len(rows)
    n_ch = len(changes.load_all('semi', sandbox))
    expert.import_answers(expert.load_batch('calib-001', sandbox), _doc(), '林教授', '2026-12-14', sandbox)
    assert len(changes.load_all('semi', sandbox)) == n_ch
    assert len((sandbox / 'data/metrics/calibration.jsonl').read_text().splitlines()) == n_rows


def test_calibrated_threshold_feeds_premise_check(sandbox):
    expert.import_answers(expert.load_batch('calib-001', sandbox), _doc(), '林教授', '2026-12-14', sandbox)
    h = load_hall('quantum', sandbox)
    p1 = [f for f in premise.run(h) if f.code == 'P1' and 'T2' in f.msg]
    assert p1[0].level == 'warn' and '門檻 3 倍' in p1[0].msg and '情境沒寫放大的理由' in p1[0].msg
    # 情境補上理由，專家說寫了理由就可以 → 放行
    p = sandbox / 'halls/quantum/teaching.yaml'
    p.write_text(p.read_text().replace('  # reason: 這批線沒做好熱錨定', '  reason: 這批線沒做好熱錨定'))
    p1 = [f for f in premise.run(load_hall('quantum', sandbox)) if f.code == 'P1' and 'T2' in f.msg]
    assert p1[0].level == 'info' and '放行' in p1[0].msg


def test_teaching_reason_needs_program_recompute(sandbox):
    """改寫後的教學值規則（calib-001/c2 代答，暫定）：超過門檻時，理由要附程式重算，扣掉理由的倍數後要回到門檻內。"""
    from foundry.cli import ROOT
    rule = yamlio.read(ROOT / 'rules/calibrated.yaml')['R-teaching-ratio']            # repo 裡現在的規則（代答改寫）
    assert rule.get('reason_needs_check') and rule['value'] == 3
    yamlio.write(sandbox / 'rules/calibrated.yaml', {'R-teaching-ratio': rule})
    p = sandbox / 'halls/quantum/teaching.yaml'
    base = p.read_text()

    line = next(x for x in base.splitlines() if x.startswith('  # reason:'))

    def t2(extra=''):
        p.write_text(base.replace(line, '  reason: 這批線沒做好熱錨定' + extra))
        return next(f for f in premise.run(load_hall('quantum', sandbox)) if f.code == 'P1' and 'T2' in f.msg)
    f = t2()
    assert f.level == 'warn' and 'reason_check' in f.msg                         # 只寫理由不夠
    f = t2('\n  reason_check: {calc: "2", note: 熱錨定差兩倍}')
    assert f.level == 'warn' and '還差' in f.msg                                 # 理由只解釋得了 2 倍
    f = t2('\n  reason_check: {calc: "10", note: 熱錨定差十倍}')
    assert f.level == 'info' and '放行' in f.msg


def test_rule_card_revise_is_not_recorded_as_confirmed(sandbox):
    """規則卡答「要改」時記成要改（revise_by），不留「確認」的欄位；答「對」時拿掉要改的紀錄與暫定改寫。"""
    import copy
    doc = copy.deepcopy(_doc())
    doc['ans']['c2'] = {'v': '要改', 'r': '要有對照範圍'}
    expert.import_answers(expert.load_batch('calib-001', sandbox), doc, '林教授', '2026-12-14', sandbox)
    r = yamlio.read(sandbox / 'rules/calibrated.yaml')['R-teaching-ratio']
    assert r['status'] == 'revise' and r['revise_by'] == '林教授' and 'confirmed_by' not in r
    expert.import_answers(expert.load_batch('calib-001', sandbox), _doc(), '林教授', '2026-12-14', sandbox)
    r = yamlio.read(sandbox / 'rules/calibrated.yaml')['R-teaching-ratio']
    assert r['status'] == 'confirmed' and r['confirmed_by'] == '林教授'
    assert not {'revise', 'revise_by', 'rule_before', 'reason_needs_check'} & set(r)


def test_stats_by_category(sandbox):
    expert.import_answers(expert.load_batch('calib-001', sandbox), _doc(), '林教授', '2026-12-14', sandbox)
    st = expert.stats(sandbox)['categories']
    assert st['前沿判斷']['state'].startswith('不放權')
    assert st['教學數值']['n'] == 4 and st['教學數值']['agree'] == 0.75     # c1 c2 c3 一致、c4 不一致（c5 不確定不算）
    assert st['教學數值']['state'].startswith('繼續送卡')                    # 才一批，要連續兩批


def test_publish_manifest_says_how_to_share_and_collect(sandbox):
    b = expert.load_batch('calib-001', sandbox)
    page = expert.build(b, sandbox / 'dist', sandbox)
    m = json.loads((page.parent / 'publish.json').read_text())
    assert m['url'] == 'https://claude.ai/artifact/KBp173f1XEWWSYDXaBJJ61' and m['expert'] == '林教授'
    rules = m['capabilities']['db']['rules']
    assert {'path': 'answers', 'read': 'owner', 'write': 'owner'} in rules       # 專家之間互相看不到
    assert {'path': 'answers/{self}', 'read': 'interact', 'write': 'interact'} in rules
    assert m['capabilities']['user'] == {}
    assert '可互動' in m['share'] and 'db_list' in m['collect']
    html = page.read_text()
    assert "can('data.write')" in html and '只能看、不能存回答' in html


def test_link_records_slug_without_losing_comments(sandbox):
    p = expert.link('calib-001', '9346e643-6fda-4438-8ac2-d7decf30b7ee', sandbox)
    text = p.read_text()
    assert 'artifact: 9346e643-6fda-4438-8ac2-d7decf30b7ee' in text and text.startswith('# 專家校準卡')
    expert.link('calib-001', 'eaef00df-502e-4661-90e4-0b8d4e119003', sandbox)
    assert p.read_text().count('artifact:') == 1
    expert.link('decide-quantum', '85d530b0-ffba-41da-b17b-4d00f18ca172', sandbox)
    assert 'decide_artifact: 85d530b0' in (sandbox / 'halls/quantum/hall.yaml').read_text()


@pytest.mark.skipif(shutil.which('node') is None, reason='沒有 node')
@pytest.mark.parametrize('bid,key', [('calib-001', 'calib1'), ('decide-quantum', 'decide-quantum'), ('decide-semi', 'decide-semi')])
def test_answer_page_end_to_end(sandbox, bid, key):
    """用瀏覽器像專家一樣答完，再把頁面存的作答匯入。"""
    b = expert.load_batch(bid, sandbox)
    page = expert.build(b, sandbox / 'dist', sandbox)
    out = subprocess.run(['node', str(ROOT / 'tests' / 'e2e_expert.js'), str(page), key], capture_output=True, text=True,
                         check=True, timeout=120)
    res = json.loads(out.stdout)
    assert res['errors'] == [] and res['done'] and res['rows'] == len(b['cards']) + 1
    assert '目的' in res['intro']
    doc = res['state']
    assert set(doc['ans']) == {c['id'] for c in b['cards']} and all(isinstance(s, int) for s in doc['sec'].values())
    r = expert.import_answers(b, doc, '測試', '2026-12-14', sandbox)
    assert r['unanswered'] == [] and len(r['answered']) == len(b['cards'])
    if bid == 'calib-001':
        assert yamlio.read(sandbox / 'rules/calibrated.yaml')['R-teaching-ratio']['value'] == 3
        assert 'quantum/H1' in r['decided']
    elif bid == 'decide-semi':
        assert len(r['decided']) == len(b['cards']) and all(x.startswith('semi/R') for x in r['decided'])
    else:
        assert {'quantum/H2', 'quantum/H4'} <= set(r['decided'])
        assert all(x in ('quantum/H2', 'quantum/H4') or x.startswith('quantum/R') for x in r['decided'])   # R：獨立重查建的


def test_recheck_decision_opens_change_when_expert_agrees(sandbox):
    from foundry import recheck
    from foundry.model import load_hall
    h = load_hall('quantum', sandbox)
    taken = {d.get('source') for d in yamlio.read(h.root / 'decisions.yaml')}
    s = next(x for x in h.segments if '@v' not in x.uid and '.hero.deeds[' in x.uid and x.page == 'quantum_v3' and x.uid not in taken)
    judged = [{'id': s.uid, 'result': 'expert', 'why': '獨立重查：缺歸屬', 'fix': s.text.rstrip('。') + '（2024 年）。'}]
    recheck.save_decisions(h, recheck.draft_decisions(h, judged))
    recheck.save_decisions(h, recheck.draft_decisions(h, judged))   # 同一份結果判讀兩次：不重複建卡
    text = (h.root / 'decisions.yaml').read_text(encoding='utf-8')
    assert text.startswith('# 給真人的決策卡（量子館試跑') and "- {key: '1', label: 維持" in text   # 原有註解與格式不動
    ds = [d for d in yamlio.read(h.root / 'decisions.yaml') if d.get('source') == s.uid]
    assert '。。' not in ds[0]['brief'] and ds[0]['brief'].startswith('原文：「')
    assert len(ds) == 1 and ds[0]['source'] == s.uid and ds[0]['change']['1'][0]['old'] == s.text
    b = expert.load_batch('decide-quantum', sandbox)
    cid = f'quantum-{ds[0]["id"]}'
    assert cid in {c['id'] for c in b['cards']} and 'change' not in next(c for c in b['cards'] if c['id'] == cid)
    r = expert.import_answers(b, {'ans': {cid: {'v': '1'}}, 'sec': {cid: 12}}, '林教授', '2026-12-14', sandbox)
    assert f'quantum/{ds[0]["id"]}' in r['decided']
    assert r['changes'] and not r['problems'], r['problems']          # 選「照重查的建議改」：開了這段的變更單
    assert any(c.data['source'] == f'decision:quantum/{ds[0]["id"]}@quantum_v3' for c in changes.load_all('quantum', sandbox))
