"""維護流程：決策卡回覆寫回、變更單、發布與退版、重查判讀、到期。都在 repo 副本裡跑。"""
import datetime as dt
import hashlib
import json
import shutil

import pytest

from foundry import changes, decide, freshness, recheck, release, triage, yamlio
from foundry.gate import run_hall
from foundry.model import ROOT, load_hall


def test_decision_reply_writes_back_and_records_time(sandbox):
    h = load_hall('quantum', sandbox)
    reply = {'hall': 'quantum', 'replies': [
        {'id': 'H1', 'choice': '2', 'seconds': 41, 'by': '林教授', 'at': '2026-12-13T09:00:00Z', 'note': ''},
        {'id': 'H4', 'picks': {'u2.research': 'ok', 'u5.research': 'ok', 'u6.research': 'fix'}, 'seconds': 95, 'by': '林教授',
         'at': '2026-12-13T09:05:00Z'},
        {'id': 'H3', 'choice': '1', 'seconds': 3},          # 已經決定過，要略過
        {'id': 'H2', 'choice': '9', 'seconds': 3},          # 沒有這個選項，要略過
    ]}
    r = decide.import_reply(h, reply, sandbox)
    assert r['decided'] == ['H1', 'H4'] and set(r['skipped']) == {'H3', 'H2'}
    assert any('u3.' in u for u in r['reverify'])
    saved = {d['id']: d for d in yamlio.read(sandbox / 'halls/quantum/decisions.yaml')}
    assert saved['H1']['status'] == 'decided' and saved['H1']['decided']['seconds'] == 41
    rows = [json.loads(l) for l in (sandbox / 'data/metrics/human_time.jsonl').read_text().splitlines()]
    assert [x['seconds'] for x in rows] == [41, 95]
    # 決定之後，H1 蓋到的題目不再送專家
    h2 = load_hall('quantum', sandbox)
    units = {u.id: u for u in triage.run(h2, run_hall(h2))}
    assert units['quantum_v3:u3.proof[0].items.B'].decision == ''


def test_change_request_applies_exactly_once(sandbox):
    c = changes.propose('quantum', 'quantum_v3', [{'old': '混合室', 'new': '混合腔'}], '原文出現好幾次', root=sandbox)
    with pytest.raises(ValueError, match='出現'):   # 頁面裡有好幾處，不能含糊地只改一處
        changes.apply(c, sandbox, reextract=False)
    # 職缺句在頁面原始碼裡是共用的一句：改一處，8 個單元一起改好
    c = changes.propose('quantum', 'quantum_v3', [{'old': '台灣目前的量子職缺不多', 'new': '2026 年，台灣的量子職缺不多'}],
                        '決策卡 H2：職缺句加年份', ['F-QC-0002'], 'H2', root=sandbox)
    assert changes.apply(c, sandbox, reextract=False)['edits'] == 1
    c = changes.propose('quantum', 'quantum_v3', [{'old': '目前卻是 ${p.q} μW', 'new': '這批線沒做好熱錨定，每條是 ${p.q} μW'}],
                        '決策卡 H1 選 (2)', ['F-QC-0013'], 'H1', root=sandbox)
    out = changes.apply(c, sandbox, reextract=False)
    assert out['edits'] == 1
    assert '這批線沒做好熱錨定' in (sandbox / 'sources/prototypes/quantum_v3.html').read_text()
    assert changes.load_all('quantum', sandbox)[-1].status == 'applied'
    p = changes.edit_version_payload(c)
    assert p['slug'] and p['path'] == 'qc/index.html' and p['edits'][0]['old_text'] == '目前卻是 ${p.q} μW'


def test_release_freezes_scored_items_and_rolls_back(sandbox):
    h = load_hall('quantum', sandbox)
    g = run_hall(h)
    with pytest.raises(RuntimeError, match='決策卡'):
        release.build(h, g, root=sandbox)
    m1 = release.build(h, g, root=sandbox, allow_pending=True, today=dt.date(2026, 12, 12))
    assert m1['version'] == '2026.12.12-1' and len(m1['frozen']) > 50
    # 改到已計分的題目：不能發布
    item = next(i for i in h.items if i.scored and i.uid in m1['frozen'])   # 內測頁（p4.、qc.）還沒收進正式版
    item.stem += '（改）'
    with pytest.raises(RuntimeError, match='已計分'):
        release.build(h, g, root=sandbox, allow_pending=True)
    # 沒改到計分題的新版本可以發
    h = load_hall('quantum', sandbox)
    src = sandbox / 'sources/prototypes/quantum_v3.html'
    original = src.read_bytes()
    src.write_bytes(original.replace('目前卻是 ${p.q} μW'.encode(), '這批線沒做好熱錨定，每條是 ${p.q} μW'.encode()))
    assert src.read_bytes() != original
    m2 = release.build(h, g, root=sandbox, allow_pending=True, today=dt.date(2026, 12, 12))
    assert m2['version'] == '2026.12.12-2' and m2['previous'] == '2026.12.12-1'
    # 一鍵退版：頁面換回第一版
    r = release.rollback(h, root=sandbox, reextract=False)
    assert r == {'from': '2026.12.12-2', 'to': '2026.12.12-1', 'pages': ['quantum_v3', 'v3_opening']}
    assert src.read_bytes() == original
    assert release.current(h, sandbox) == '2026.12.12-1'


def _tree(root):
    """退版會動到的檔案：頁面、各館內容快照、發布紀錄。"""
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for pat in ('sources/prototypes/*.html', 'halls/*/content/*.json', 'releases/**/*') for p in root.glob(pat) if p.is_file()}


def _two_versions(sandbox):
    """量子館連發兩版，第二版的頁面和內容（包括五館共用的開場頁）都改過。回傳 (館, 第一版的檔案, 第二版的檔案)。"""
    h = load_hall('quantum', sandbox)
    g = run_hall(h)
    release.build(h, g, root=sandbox, allow_pending=True, today=dt.date(2026, 12, 12))
    v1 = _tree(sandbox)
    for f in [sandbox / f'sources/prototypes/{p}.html' for p in ('quantum_v3', 'v3_opening')] + [
            sandbox / 'halls/quantum/content/quantum_v3.json', *sandbox.glob('halls/*/content/v3_opening.json')]:
        f.write_bytes(f.read_bytes() + b'\n')
    release.build(h, g, root=sandbox, allow_pending=True, today=dt.date(2026, 12, 12))
    return h, v1, _tree(sandbox)


def _no_extract(*a):
    raise RuntimeError('這個環境不能重抽')


def test_release_keeps_cases_fab_and_modules_and_rollback_brings_them_back(sandbox):
    """案子檔、Fab 題庫正本、學習模組和匯出檔跟著版本走：退版後和那一版一模一樣，之後才加的檔也拿掉。"""
    h = load_hall('semi', sandbox)
    m1 = release.build(h, run_hall(h), root=sandbox, allow_pending=True, today=dt.date(2027, 1, 1))
    for f in ('halls/semi/fab/u3.yaml', 'sources/prototypes/fab_v4/st/u3.js', 'halls/semi/modules/FAB.yaml', 'sources/prototypes/fab_v4/mods.data.js',
              'halls/semi/cases/proof.yaml', 'sources/prototypes/fab_v4/proof.data.js', 'halls/semi/graph/cases.yaml'):
        assert f in m1['library'], f
    mod, js, extra = sandbox / 'halls/semi/modules/FAB.yaml', sandbox / 'sources/prototypes/fab_v4/st/u3.js', sandbox / 'halls/semi/modules/STD-SEMI-9999.yaml'
    before = mod.read_bytes(), js.read_bytes()
    # 匯出檔和正本對不上：不能發
    js.write_bytes(before[1] + b'// x\n')
    with pytest.raises(RuntimeError, match='foundry fab build'):
        release.build(h, run_hall(h), root=sandbox, allow_pending=True, today=dt.date(2027, 1, 2))
    js.write_bytes(before[1])
    mod.write_bytes(before[0] + b'# x\n')
    extra.write_text('{}\n', encoding='utf-8')
    m2 = release.build(h, run_hall(h), root=sandbox, allow_pending=True, today=dt.date(2027, 1, 2))
    assert m2['library']['halls/semi/modules/FAB.yaml'] != m1['library']['halls/semi/modules/FAB.yaml'] and 'halls/semi/modules/STD-SEMI-9999.yaml' in m2['library']
    release.rollback(h, root=sandbox)
    assert (mod.read_bytes(), js.read_bytes()) == before and not extra.exists()
    # 更早的版本沒有存這一塊：退回去時庫不動
    mf = sandbox / 'releases/semi' / m2['version'] / 'manifest.json'
    mf.write_text(json.dumps({k: v for k, v in json.loads(mf.read_text(encoding='utf-8')).items() if k != 'library'}), encoding='utf-8')
    mod.write_bytes(before[0] + b'# y\n')
    release.rollback(h, m2['version'], root=sandbox)
    assert mod.read_bytes() == before[0] + b'# y\n'


def test_rollback_restores_content_snapshot_without_reextract(sandbox, monkeypatch):
    h, v1, v2 = _two_versions(sandbox)
    monkeypatch.setattr('foundry.extract.extract_all', _no_extract)
    content = lambda t: {k: v for k, v in t.items() if not k.startswith('releases/')}
    release.rollback(h, root=sandbox)
    assert content(_tree(sandbox)) == content(v1)                 # 開場頁五館共用：別館的內容也要一起換回
    release.rollback(h, '2026.12.12-2', root=sandbox)
    assert content(_tree(sandbox)) == content(v2)
    assert release.current(h, sandbox) == '2026.12.12-2'


def test_failed_reextract_leaves_nothing_changed(sandbox, monkeypatch):
    h, _, _ = _two_versions(sandbox)
    old = sandbox / 'releases/quantum/2026.12.12-1'               # 舊版本沒有存內容快照，只能重抽
    m = json.loads((old / 'manifest.json').read_text(encoding='utf-8'))
    m.pop('content', None)
    (old / 'manifest.json').write_text(json.dumps(m, ensure_ascii=False), encoding='utf-8')
    shutil.rmtree(old / 'content', ignore_errors=True)
    (sandbox / 'halls/robot/content/v3_opening.json').unlink()
    before = _tree(sandbox)

    def half(root, only):                                         # 抽到一半才失敗：改了一個檔、多了一個檔
        (root / 'halls/quantum/content/quantum_v3.json').write_text('{}')
        (root / 'halls/robot/content/v3_opening.json').write_text('{}')
        _no_extract()
    monkeypatch.setattr('foundry.extract.extract_all', half)
    with pytest.raises(RuntimeError, match='不能重抽'):
        release.rollback(h, root=sandbox)
    assert _tree(sandbox) == before


@pytest.mark.parametrize('bad', ['pages/v3_opening.html.gz', 'content/quantum/v3_opening.json.gz'])
def test_broken_snapshot_leaves_nothing_changed(sandbox, bad):
    import gzip
    h, _, _ = _two_versions(sandbox)
    f = sandbox / 'releases/quantum/2026.12.12-1' / bad
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(gzip.compress(b'broken'))
    before = _tree(sandbox)
    with pytest.raises(RuntimeError, match='快照壞了'):
        release.rollback(h, root=sandbox)
    assert _tree(sandbox) == before


@pytest.mark.skipif(shutil.which('node') is None, reason='沒有 node')
@pytest.mark.parametrize('hall', ['semi', 'quantum'])
def test_real_releases_roll_back_and_forward_without_private_files(sandbox, monkeypatch, hall):
    """2026.12.12-1 沒有內容快照（重抽），2026.12.29-1 的頁面引用私有檔（只能用快照）：沒設 FOUNDRY_PROTO_ROOT 也要能來回。"""
    monkeypatch.delenv('FOUNDRY_PROTO_ROOT', raising=False)
    shutil.copytree(ROOT / 'releases', sandbox / 'releases')
    h = load_hall(hall, sandbox)
    for v in ('2026.12.12-1', '2026.12.29-1'):
        release.rollback(h, v, root=sandbox)
        assert release.current(h, sandbox) == v
        for page, info in release.manifest(h, v, sandbox)['pages'].items():
            files = list(sandbox.glob(f'halls/*/content/{page}.json'))
            assert files and {json.loads(f.read_text(encoding='utf-8'))['sha256'] for f in files} == {info['sha256']}
    # 回到最新的一版：案子檔、Fab 題庫、學習模組和匯出檔，每個都和那一版存的一樣
    last = release.current(load_hall(hall), ROOT)
    release.rollback(h, last, root=sandbox)
    lib = release.manifest(h, last, sandbox)['library']
    assert lib and all(hashlib.sha256((sandbox / f).read_bytes()).hexdigest() == sha for f, sha in lib.items())
    assert {p.relative_to(sandbox).as_posix() for p in release.library_files(h, sandbox)} == set(lib)


def test_recheck_packets_and_judgement(halls, gate_results):
    h = halls['quantum']
    units = triage.run(h, gate_results['quantum'])
    pk = recheck.packets(h, units, '2026-12-12')
    kinds = {p['kind'] for p in pk}
    assert {'card', 'text'} <= kinds
    card = next(p for p in pk if p['id'] == 'F-QC-0029')
    assert 'Iceberg' in card['prompt'] and '查不到' in card['prompt']
    t4 = next(p for p in pk if p['id'].endswith(':T4'))            # 教學值：送頁面原文和可讀的參考，不送 YAML 原樣
    assert '頁面上的原文' in t4['prompt'] and '一個閘 20 ns' in t4['prompt'] and "{'" not in t4['prompt']
    # 不給答案的盲答包
    blind = recheck.packets(h, units, '2026-12-12', blind_all=True)
    b = next(p for p in blind if p['kind'] == 'blind')
    assert str(b['answer_key']) not in b['prompt'].split('選項：')[0][-3:]
    cfg = {'close_when': {'verdicts': ['正確'], 'claims_need_quote': True}, 'not_found_needs_second_reader': True}
    j = lambda row: recheck.judge(row, h, cfg)['result']
    assert j({'id': 'F-QC-0010', 'kind': 'card', 'response': {'verdict': '正確', 'quote': 'x'}}) == 'close'
    assert j({'id': 'F-QC-0029', 'kind': 'card', 'response': {'verdict': '正確', 'quote': ''}}) == 'expert'   # 推估沒原句
    assert j({'id': 'F-QC-0029', 'kind': 'card', 'response': {'verdict': '查不到'}}) == 'second_reader'
    assert j({'id': 'x', 'kind': 'blind', 'answer_key': 2, 'response': {'answer': 1}}) == 'expert'
    assert j({'id': 'x', 'kind': 'card'}) == 'pending'
    drafts = recheck.draft_decisions(h, [{'id': 'quantum_v3:u8.field', 'result': 'expert', 'why': '過期', 'fix': '改成 2026 年'}])
    assert drafts[0]['covers'] == ['u8.field'] and drafts[0]['status'] == 'pending'


def test_gemini_call_shape(monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY', 'dummy')
    seen = {}

    def fake(req):
        seen['url'] = req.full_url
        seen['key'] = req.headers.get('X-goog-api-key')
        seen['body'] = json.loads(req.data)
        return json.dumps({'candidates': [{'content': {'parts': [{'text': '{"verdict": "正確", "quote": "q"}'}]}}]})
    cfg = {'gemini': {'model': 'm', 'key_env': 'GEMINI_API_KEY', 'endpoint': 'https://x/{model}:generateContent'}}
    r = recheck.ask_gemini('問題', cfg, fake)
    assert r['verdict'] == '正確' and seen['url'] == 'https://x/m:generateContent' and seen['key'] == 'dummy'
    assert seen['body']['generationConfig']['responseMimeType'] == 'application/json'


def test_packets_carry_page_context(halls):
    h = halls['semi']
    uses = recheck._page_uses(h, h.cards['F-SEMI-0005'])          # 卡片標題只有「曝光光源波長」：要附頁面上的寫法
    assert '〔題目〕最先進的曝光機' in uses and uses.count('最先進的曝光機') == 1
    seg = next(x for x in h.segments if x.uid == 'semi_v3:u4.frontier.hero.deeds[1]')
    assert '瑞利男爵' in recheck._with_context(h, seg)               # 人物事蹟補上是誰
    assert 'problems' in recheck._card_prompt(h.cards['F-SEMI-0005'], '2026-12-12', h)
    assert '（答案：約 13.5 奈米）' in uses                          # 附答案，重查者才不會把卡上別的數字當成答案
    nand = recheck._page_uses(h, h.cards['F-SEMI-0014'])            # used_in 含整個 u6：只送用到卡上數字的那題
    assert '321 層' in nand and '腔體' not in nand
    assert '只查說法本身' in recheck._page_uses(h, h.cards['F-SEMI-0017'])   # 沒標用處：不靠數字巧合亂找


def test_retry_resends_only_failed_packets(monkeypatch, tmp_path):
    monkeypatch.setenv('GEMINI_API_KEY', 'dummy')
    f = tmp_path / 'r.jsonl'
    rows = [{'id': 'a', 'kind': 'card', 'provider': 'gemini', 'prompt': 'p1', 'response': {'verdict': '正確'}},
            {'id': 'b', 'kind': 'card', 'provider': 'gemini', 'prompt': 'p2', 'error': 'HTTP Error 429'},
            {'id': 'c', 'kind': 'card', 'provider': 'gemini', 'prompt': 'p3', 'error': 'HTTP Error 429'}]
    f.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')
    sent = []

    def fake(req):
        p = json.loads(req.data)['contents'][0]['parts'][0]['text']
        sent.append(p)
        if p == 'p3':
            raise OSError('HTTP Error 429')
        return json.dumps({'candidates': [{'content': {'parts': [{'text': '{"verdict": "錯誤"}'}]}}]})
    assert recheck.retry(f, fake) == (2, 1)
    assert sent == ['p2', 'p3']                                   # 已有回覆的那包不重送
    got = {r['id']: r for r in recheck.load_results(f)}
    assert got['a']['response']['verdict'] == '正確'
    assert got['b']['response']['verdict'] == '錯誤' and 'error' not in got['b']
    assert 'error' in got['c']


def test_daily_quota_stops_sending(monkeypatch, tmp_path):
    import io
    import urllib.error
    body = b'{"error": {"code": 429, "details": [{"violations": [{"quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier"}]}]}}'
    calls = []

    def urlopen(req, timeout=0):
        calls.append(1)
        raise urllib.error.HTTPError(req.full_url, 429, 'Too Many Requests', {}, io.BytesIO(body))
    monkeypatch.setattr(recheck.urllib.request, 'urlopen', urlopen)
    monkeypatch.setattr(recheck.time, 'sleep', lambda s: None)
    req = recheck.urllib.request.Request('https://x')
    try:
        recheck._send_with_retry(req)
        raise AssertionError('應該丟 DailyQuota')
    except recheck.DailyQuota:
        pass
    assert len(calls) == 1                                        # 每日額度用完：不退避重試

    monkeypatch.setenv('GEMINI_API_KEY', 'dummy')
    f = tmp_path / 'r.jsonl'
    rows = [{'id': x, 'kind': 'card', 'provider': 'gemini', 'prompt': x, 'error': 'HTTP Error 429'} for x in 'abc']
    f.write_text(''.join(json.dumps(r) + '\n' for r in rows), encoding='utf-8')
    sent = []

    def fake(req):
        p = json.loads(req.data)['contents'][0]['parts'][0]['text']
        sent.append(p)
        if p == 'b':
            raise recheck.DailyQuota(recheck.QUOTA_MSG)
        return json.dumps({'candidates': [{'content': {'parts': [{'text': '{"verdict": "正確"}'}]}}]})
    assert recheck.retry(f, fake) == (2, 2)
    assert sent == ['a', 'b']                                     # 額度用完後 c 不送
    got = {r['id']: r for r in recheck.load_results(f)}
    assert got['c']['error'] == recheck.QUOTA_MSG and got['a']['response']['verdict'] == '正確'


def test_run_resumes_same_day(monkeypatch, tmp_path, halls):
    monkeypatch.setenv('GEMINI_API_KEY', 'dummy')
    pk = [{'id': x, 'kind': 'card', 'prompt': x} for x in 'ab']
    sent = []

    def fake(req):
        sent.append(json.loads(req.data)['contents'][0]['parts'][0]['text'])
        return json.dumps({'candidates': [{'content': {'parts': [{'text': '{"verdict": "正確"}'}]}}]})
    p = recheck.run(halls['quantum'], pk[:1], 'gemini', tmp_path, fake)
    p = recheck.run(halls['quantum'], pk, 'gemini', tmp_path, fake)
    assert sent == ['a', 'b']                                     # a 已有回覆，第二次不重送
    assert [r['id'] for r in recheck.load_results(p)] == ['a', 'b']


def test_due_by_shelf_life(halls):
    ds = freshness.due(halls['quantum'], dt.date(2027, 3, 5), 0)
    ids = {d.card.id for d in ds}
    assert {'F-QC-0012', 'F-QC-0029'} <= ids                 # 短期卡 2027-03 到期
    d = next(d for d in ds if d.card.id == 'F-QC-0012')
    assert d.since == '2026-12-01'                              # 只看最近一季（E-SEMI-10）
    assert any('IBM' in q for q in d.queries)                   # 連對手一起查
    assert not freshness.due(halls['quantum'], dt.date(2026, 12, 12), 0) or all(
        x.card.shelf != '長' for x in freshness.due(halls['quantum'], dt.date(2026, 12, 12), 0))


def test_arxiv_feed_parsing():
    xml = '''<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>http://arxiv.org/abs/2601.00001v1</id>
    <title>A  transmon with
    2 ms coherence</title><published>2026-11-20T00:00:00Z</published><summary>We report...</summary></entry></feed>'''
    [p] = freshness.parse_arxiv(xml)
    assert p['title'] == 'A transmon with 2 ms coherence' and p['published'] == '2026-11-20'


def test_decision_write_back_keeps_comments_and_other_cards(sandbox):
    """寫回決定只動那一張卡：檔頭註解、其他卡的單行格式都留著；再放回待決定也一樣。"""
    from foundry import decide, expert, yamlio
    from foundry.model import load_hall
    path = sandbox / 'halls/quantum/decisions.yaml'
    before = path.read_text(encoding='utf-8')
    h = load_hall('quantum', sandbox)
    r = decide.import_reply(h, {'hall': 'quantum', 'replies': [{'id': 'H1', 'choice': '2', 'by': 'sim:claude', 'tier': 'sim', 'time': False}]}, sandbox)
    assert r['decided'] == ['H1']
    after = path.read_text(encoding='utf-8')
    head = ''.join(l for l in before.splitlines(keepends=True)[:5] if l.startswith('#'))
    assert head and after.startswith(head)
    assert "- {key: '1', label: 維持，保留「教學值」字樣}" in after
    h1 = next(d for d in yamlio.load(after) if d['id'] == 'H1')
    assert h1['status'] == 'decided' and h1['decided']['tier'] == 'sim'
    # 只有 H1 那一段變了
    tail = before[before.index('- id: H2'):]
    assert after.endswith(tail)
    assert expert.reopen(sandbox) == ['quantum/H1', 'quantum/H3']     # 敬欽是內部，H3 也是暫定
    again = path.read_text(encoding='utf-8')
    h2 = before[before.index('- id: H2'):before.index('- id: H3')]
    assert again.startswith(head) and h2 in again
    h1 = next(d for d in yamlio.load(again) if d['id'] == 'H1')
    assert h1['status'] == 'pending' and h1['provisional']['by'] == 'sim:claude'
