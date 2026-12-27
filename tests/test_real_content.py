"""用真的內容跑：兩館的抽取數量、關卡結果、試跑已知的問題要抓得到。"""
from foundry import triage


def test_extracted_counts_match_trial(halls):
    # 試跑：半導體 199 題、量子 194 題（不含極限挑戰變體，也不含 12-15 才加的牆第二輪、隱藏關，和 12-17 才加的台階）
    for key, page, n in (('semi', 'semi_v3', 199), ('quantum', 'quantum_v3', 194)):
        items = [i for i in halls[key].items if i.page == page and '@v' not in i.path and '.frontier.r' not in i.path and '.step.' not in i.path]
        assert len(items) == n


def test_wall_rounds_are_extracted(halls):
    # 12-15 版的牆：第二輪三組案件 × 7 格、隱藏關三種假設 × 2 格；答案照案件算，不是單元的參數
    for key, uid in (('semi', 'u4'), ('quantum', 'u6')):
        r2 = [i for i in halls[key].items if i.path.startswith(f'{uid}.frontier.r2.')]
        r3 = [i for i in halls[key].items if i.path.startswith(f'{uid}.frontier.r3.')]
        assert (len(r2), len(r3)) == (21, 6)
    best = {i.path: i.answer for i in halls['semi'].items if i.path.startswith('u4.frontier.r2.steps[3].gaps[1]')}
    assert best == {'u4.frontier.r2.steps[3].gaps[1]': 2, 'u4.frontier.r2.steps[3].gaps[1]@v1': 0, 'u4.frontier.r2.steps[3].gaps[1]@v2': 1}
    best = {i.path: i.answer for i in halls['quantum'].items if i.path.startswith('u6.frontier.r2.steps[2].gaps[1]')}
    assert best == {'u6.frontier.r2.steps[2].gaps[1]': 1, 'u6.frontier.r2.steps[2].gaps[1]@v1': 2, 'u6.frontier.r2.steps[2].gaps[1]@v2': 0}
    # 開場頁的阿光的牆歸半導體館：兩組數字 × 三格
    mw = [i for i in halls['semi'].items if i.page == 'v3_opening' and i.path.startswith('mwall.')]
    assert len(mw) == 6 and not [i for i in halls['quantum'].items if i.path.startswith('mwall.')]


def test_no_blocks_on_current_content(gate_results):
    for key, r in gate_results.items():
        assert not r.blocks, [(f.code, f.target, f.msg) for f in r.blocks]


def test_recompute_covers_everything(gate_results):
    s, q = gate_results['semi'].stats, gate_results['quantum'].stats
    assert s['formulas']['mismatch'] == 0 and q['formulas']['mismatch'] == 0
    assert s['formulas']['quantities'] >= 100 and q['formulas']['quantities'] >= 80
    assert s['inline']['checked'] >= 150 and q['inline']['checked'] >= 150


def _has(r, code, target_part='', msg_part='', level=None):
    return any(f.code == code and target_part in f.target and msg_part in f.msg and (level is None or f.level == level)
               for f in r.findings)


def test_known_issues_are_flagged(gate_results):
    q, s = gate_results['quantum'], gate_results['semi']
    assert _has(q, 'P1', msg_part='T2', level='warn')                       # 0.5 μW 的前提（H1）
    assert _has(q, 'C2', 'u1.role.uCo', '目前')                             # 職缺句（H2）
    assert _has(s, 'R3', 'u4.proof[0].items.D', level='info')               # k₁ 0.3 vs 8 nm：寫明了，放行
    assert _has(q, 'I2', 'F-QC-0014')                                      # 市場報告沒有原句


def test_triage_matches_trial_shape(halls, gate_results):
    units = triage.run(halls['quantum'], gate_results['quantum'])
    s = triage.summary(units)
    old = [u for u in units if not u.id.startswith(('qc_box:', 'F-QC-')) or u.id <= 'F-QC-0033']   # 2026-12-27 起另有新故事 qc_box 和它的 13 張卡
    assert 240 <= len(old) <= 290          # 試跑 254
    assert sum(u.id.startswith('F-QC-') for u in old) == 33        # 試跑 29；2026-12-15 加牆用的 4 張（F-QC-0030～0033）
    # 決策卡 H1 蓋到的 u3 題目、H2 的工作實況、H4 的研究段落都要送專家
    by_id = {u.id: u for u in units}
    assert by_id['quantum_v3:u3.proof[0].items.B'].needs == 'expert'
    assert by_id['quantum_v3:u2.research'].decision == 'H4'
    assert by_id['F-QC-0013'].route == 'C'
    # 已經決定的 H3 不再擋 u8（u8 若還有別張待決定的卡，例如獨立重查建的 R 卡，照擋）
    assert by_id['quantum_v3:u8.research'].decision != 'H3'


def test_time_word_today_only_in_research_and_as_of_stamp(gate_results):
    """「今天」只在研究者還在問、挑戰開場算時效詞（案件的「今天的工作」是敘事框架）；
    「截至 2026 年」連到的卡 2026 年查過，就不算沒有事實卡的年份。"""
    q, s = gate_results['quantum'], gate_results['semi']
    c2 = [f for f in s.findings if f.code == 'C2' and '今天' in f.msg]
    assert c2 and all('frontier.hook' in f.target for f in c2)
    assert not [f for r in (q, s) for f in r.findings if f.code == 'C2' and '今天' in f.msg and ('.case.' in f.target or '.close' in f.target)]
    assert not [f for f in q.findings if f.code == 'C9' and f.target.endswith('u1.research')]
