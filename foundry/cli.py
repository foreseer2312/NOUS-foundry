"""foundry 指令。每個子指令對應規劃案的一個環節，詳見 README。"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .model import ROOT, all_halls, load_config, load_hall


def _write_json(path: str, data) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)   # 新取下來的 repo 沒有 dist/
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')


def _halls(args):
    return [load_hall(args.hall)] if getattr(args, 'hall', None) else all_halls()


def _gate(h):
    from .gate import run_hall
    return run_hall(h)


def cmd_extract(args):
    from .extract import extract_all
    for page, hall, n in extract_all(ROOT, args.pages or None):
        print(f'{page} → {hall}：{n["segments"]} 段、{n["items"]} 題')


def cmd_cases(args):
    from . import cases, fab_v6
    if args.action == 'build':
        for p in cases.build(ROOT) + fab_v6.build(ROOT):
            print(p.relative_to(ROOT))
        return 0
    f = [x for h in ([args.hall] if args.hall else cases.PAGE) for x in cases.check(h, ROOT)]
    for x in f:
        print(f'  [{x["code"]} {x["level"]}] {x["where"]}：{x["msg"]}')
    print(f'{len(f)} 個問題')
    return 1 if any(x['level'] == 'block' for x in f) else 0


def cmd_playtest(args):
    from . import playtest
    r = playtest.summary(args.folder)
    print('\n'.join(playtest.lines(r)))
    return 0 if r['n'] else 1


def cmd_import_cards(args):
    from .importers.sheets import import_cards
    h = load_hall(args.hall)
    src = ROOT / h.config['cards_source']
    aliases = {}
    for s in h.segments:
        if s.path.endswith('.frontier.name'):
            aliases[s.text.strip()] = f'{s.unit}.frontier'
    ids = import_cards(src, h.root / 'cards', aliases)
    print(f'{h.name}：寫入 {len(ids)} 張卡')


def cmd_gate(args):
    """環節 5 程式檢查：必過關卡。有 block 就回傳 1（CI 失敗）。"""
    total_blocks = 0
    report = {}
    for h in _halls(args):
        r = _gate(h)
        total_blocks += len(r.blocks)
        report[h.key] = {'stats': r.stats, 'findings': [f.to_dict() for f in r.findings]}
        print(f'{h.name}：block {len(r.blocks)}、warn {sum(r.count("warn").values())}、info {sum(r.count("info").values())}'
              f'｜重算 {r.stats["inline"]["checked"]} 條算式、{r.stats["formulas"]["quantities"]} 個量')
        for f in r.blocks:
            print(f'  ✗ {f.code} {f.target}：{f.msg}')
        if args.verbose:
            for f in r.findings:
                if f.level == 'warn':
                    print(f'  ! {f.code} {f.target}：{f.msg}')
    if args.json:
        _write_json(args.json, report)
    return 1 if total_blocks else 0


def cmd_triage(args):
    """環節 7 風險分流。"""
    from . import triage
    out = {}
    for h in _halls(args):
        units = triage.run(h, _gate(h))
        s = triage.summary(units)
        out[h.key] = {'summary': s, 'units': [u.to_dict() for u in units]}
        print(f'{h.name}：{s["units"]} 個檢查單位，送審 {s["sent"]}（{s["sent_pct"]}%），'
              f'其中直接給專家 {s["expert"]}（{s["expert_pct"]}%）、先交獨立重查 {s["recheck"]}')
        for k, v in s['table'].items():
            print(f'  {k:12s} {v}')
    if args.json:
        _write_json(args.json, out)


def cmd_impact(args):
    """環節 10 依賴追蹤：改一張卡，下游有哪些要重驗。"""
    from .deps import impact
    hall = next(h for h in all_halls() if args.card in h.cards)
    im = impact(hall, args.card)
    print(f'{im["card"]} {im["title"]}')
    print(f'  明示連結 {len(im["explicit"])} 段、反查多找到 {len(im["discovered_only"])} 段、用到的題目 {len(im["items"])} 題')
    for k, v in im['by_unit'].items():
        print(f'  {k}: {v}')
    for x in im['discovered_only'][:10]:
        print(f'  ? {x.segment.uid}（{x.why}）：{x.segment.text[:50]}')


def cmd_due(args):
    """環節 11 定期更新：到期清單＋每月待辦。"""
    import datetime as dt
    from . import changes, freshness
    from .gate import today
    t = today()
    for h in _halls(args):
        ds = freshness.due(h, t, args.months)
        print(f'{h.name}：{len(ds)} 張到期或即將到期')
        for d in ds:
            print(f'  {d.card.id} {d.label} {"已到期" if d.overdue else ""} 下游 {d.downstream} 段')
        if args.issue:
            since = f'{t.year if t.month > 1 else t.year - 1}-{(t.month - 1) or 12:02d}-01'
            hits = freshness.watch_arxiv(h, since) if args.arxiv else []
            md = freshness.monthly_issue(h, t, ds, hits, [c for c in changes.load_all(h.key) if c.status != 'applied'],
                                         [d for d in h.decisions if d.get('status') == 'pending'])
            p = Path(args.issue.replace('{hall}', h.key))
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(md, encoding='utf-8')
            print(f'  待辦寫到 {p}')


def cmd_recheck(args):
    """環節 6 獨立重查。"""
    from . import recheck, triage
    from .gate import today
    h = load_hall(args.hall)
    if args.page:   # V4 工作站：盲答包＋內容核對包
        from collections import Counter
        from . import stations
        d = Path(args.dir) if args.dir else ROOT / 'recheck' / h.key / f'{today().isoformat()}-{args.page}'
        if not (d / 'key.json').exists():
            only = args.only.split(',') if args.only else None   # 修題之後只重問改過的
            n = stations.export(h, args.page, d, **({'n_blind': 2, 'n_text': 2, 'only': only} if only else {}))
            print(f'盲答 {n["blind"]} 題、內容核對 {n["text"]} 塊，存到 {d}；答完再跑一次同一個指令判讀')
            return
        r = stations.judge(d)
        print('盲答', dict(Counter(x['result'] for x in r['blind'])), '｜內容核對', dict(Counter(x['verdict'] for x in r['text'])))
        for x in r['blind']:
            if x['result'] in ('differ', 'flag'):
                print(f'  {x["result"]} {x["id"]}：{x["why"]}' + (f'｜{x["flag"]}' if x['flag'] else ''))
        _write_json(str(d / 'judged.json'), r)
        return
    if args.retry:
        n, left = recheck.retry(Path(args.retry))
        print(f'重送 {n} 包失敗的，還剩 {left} 包沒拿到回覆' + ('（再跑一次 --retry，或隔天額度重置後再補）' if left else ''))
        return
    if args.judge:
        rows = recheck.load_results(Path(args.judge))
        judged = [recheck.judge(r, h) for r in rows]
        from collections import Counter
        print(dict(Counter(j['result'] for j in judged)))
        drafts = recheck.draft_decisions(h, judged)
        if args.save and drafts:
            added = recheck.save_decisions(h, drafts)
            print(f'新增 {len(added)} 張決策卡到 {h.root / "decisions.yaml"}（{len(drafts) - len(added)} 張已經有了）')
        return
    units = triage.run(h, _gate(h))
    pk = recheck.packets(h, units, today().isoformat(), blind_all=args.blind_all)
    p = recheck.run(h, pk, recheck.provider_for(args.provider, recheck.load_rules('recheck').get('provider', 'manual')))
    rows = recheck.load_results(p)
    ok = sum(1 for r in rows if r.get('response'))
    quota = sum(1 for r in rows if r.get('error') == recheck.QUOTA_MSG)
    print(f'{len(rows)} 包，拿到回覆 {ok}，存到 {p}' +
          (f'｜每日額度用完，{quota} 包沒送：隔天跑 foundry recheck {h.key} --retry {p}' if quota else ''))


def cmd_decide(args):
    """環節 8 專家仲裁：build 產生各館的決策卡作答頁（和判準卡同一個作答頁，見 foundry expert）；import 匯入舊格式回覆。"""
    from . import decide
    if args.action == 'build':
        for h in _halls(args):
            _build_expert([f'decide-{h.key}'], {h.key: _units(h)})
    else:
        reply = json.loads(Path(args.file).read_text(encoding='utf-8'))
        if isinstance(reply, list):   # 從決策卡頁的資料庫匯出的一列一列回覆
            reply = {'hall': reply[0]['hall'], 'replies': reply}
        h = load_hall(reply['hall'])
        r = decide.import_reply(h, reply)
        print(f'寫回 {r["decided"]}；略過 {r["skipped"]}；要重驗 {len(r["reverify"])} 段')


def _units(h):
    from . import triage
    return triage.run(h, _gate(h))


def _build_expert(ids, units_by_hall=None):
    from . import expert
    for bid in ids:
        b = expert.load_batch(bid, units_by_hall=units_by_hall)
        p = expert.build(b)
        if not p:
            print(f'{bid}：沒有要問的卡')
            continue
        url = expert.artifact_url(b.get('artifact'))
        print(f'{bid}：{len(b["cards"])} 張卡 → {p.relative_to(ROOT)}｜' +
              (f'連結 {url}（重發布同一個 artifact）' if url else '還沒發布：見同資料夾的 publish.json'))
        if b.get('expert'):
            print(f'  給 {b["expert"]}：' + expert.settings().get('share', ''))


def cmd_expert(args):
    """專家作答頁：判準卡與決策卡共用。"""
    from . import expert
    if args.action == 'build':
        ids = args.ids
        if args.hall:
            ids = ids + [f'decide-{args.hall}']
        if not ids:   # 預設：外部專家還沒回覆的判準卡批次＋各館有待決定決策卡的作答頁（內部裁決頁答過就不再產）
            ids = [b for b in expert.list_batches() if not expert.answered_by(b)
                   and not (b.startswith('internal-') and expert.answered_by(b, tiers=('internal',)))]
            ids += [f'decide-{h.key}' for h in all_halls() if any(d.get('status') == 'pending' for d in h.decisions)]
        halls = {i[len('decide-'):] for i in ids if i.startswith('decide-')}
        _build_expert(ids, {k: _units(load_hall(k)) for k in halls})
    elif args.action == 'import':
        if len(args.ids) != 2:
            raise SystemExit('用法：foundry expert import <批次> <回覆檔>')
        bid, f = args.ids
        b = expert.load_batch(bid)
        docs = expert.parse_reply(Path(f).read_text(encoding='utf-8'))
        if not docs:
            raise SystemExit('回覆檔裡找不到作答（要有 ans 欄位，或「複製全部回答」最後那行 FOUNDRY-REPLY）')
        for doc in docs:
            # 一批通常只給一位專家：只有一份作答時，預設就是批次檔寫的那位
            by = args.by or doc.get('by') or (b.get('expert') if len(docs) == 1 else '') or doc.get('uid') or '（沒填）'
            r = expert.import_answers(b, doc, by, args.at or '', tier=args.tier)
            word = expert.TIER_WORD.get(r['tier'], '')
            print(f'{bid}｜{by}（{word}）：答了 {len(r["answered"])} 張、沒答完 {len(r["unanswered"])} 張、不確定 {len(r["unsure"])} 張'
                  + ('' if r['tier'] == 'expert' else '｜暫定：不算進放權，MVP 時交外部專家複核'))
            for k, label in (('rules', '規則'), ('teaching', '教學值'), ('changes', '變更單'), ('decided', '決策卡結案'),
                             ('kept', '外部專家已答、沒蓋過去'), ('problems', '要處理')):
                if r[k]:
                    print(f'  {label}：' + '；'.join(r[k]))
            agree = [x['agree'] for x in r['rows'] if x['agree'] is not None]
            if agree:
                print(f'  Agent 和專家一致 {sum(agree)}/{len(agree)}；要重驗 {len(r["reverify"])} 段')
    elif args.action == 'stats':
        st = expert.stats()
        if args.json:
            _write_json(args.json, st)
        for cat, c in st['categories'].items():
            rate = f'{c["agree"]:.0%}' if c['agree'] is not None else '—'
            print(f'{cat}：一致 {rate}（{c["n"]} 張）、不確定 {c["unsure"]}｜{c["state"]}')
        for t, v in st['seconds'].items():
            print(f'  {t}：中位數 {v["median"]:.0f} 秒（{v["n"]} 筆）')
        pct = lambda x: f'{x["agree"]:.0%}（{x["n"]}）' if x['agree'] is not None else '—'
        for by, o in st['others'].items():
            print(f'{by}（{expert.TIER_WORD.get(o["tier"], "")}，不算放權）：')
            for cat, c in o['categories'].items():
                print(f'  {cat}：答了 {c["answered"]}、不確定 {c["unsure"]}｜和 Agent 一致 {pct(c["vs_agent"])}｜和外部專家一致 {pct(c["vs_expert"])}')
    elif args.action == 'provisional':
        if args.reopen:
            ids = expert.reopen()
            print(f'放回待決定 {len(ids)} 張：' + '、'.join(ids) + '（原本的決定收在 provisional，外部專家作答頁看不到）')
        p = expert.provisional()
        for k, label in (('precedents', '判例'), ('rules', '規則'), ('decisions', '決策卡'), ('changes', '變更單')):
            print(f'暫定的{label} {len(p[k])}：' + '、'.join(p[k]))
    elif args.action == 'sim':
        from . import simulate
        if not args.ids or args.ids[0] not in ('export', 'gemini', 'panel', 'proxy'):
            raise SystemExit('用法：foundry expert sim export|gemini|panel|proxy <批次>…')
        step, bids = args.ids[0], args.ids[1:] or ['calib-001', 'decide-quantum', 'decide-semi']
        if step == 'proxy':                 # 內部裁決由 Claude 代答（rules/recheck.yaml 的 internal_proxy）
            cfg = simulate.proxy()
            if not cfg:
                raise SystemExit('internal_proxy 沒開：內部裁決請本人作答')
            skip = set(filter(None, (args.skip or '').split(',')))
            for bid in bids:
                b = expert.load_batch(bid)
                d = simulate.sim_dir(bid)
                d.mkdir(parents=True, exist_ok=True)
                if not args.file:
                    (d / 'proxy-packet.md').write_text(simulate.proxy_packet(b, skip=skip, cfg=cfg), encoding='utf-8')
                    print(f'{bid}：{len(b["cards"]) - len(skip & {c["id"] for c in b["cards"]})} 張 → '
                          f'{(d / "proxy-packet.md").relative_to(ROOT)}；代答寫到 {(d / "proxy.json").relative_to(ROOT)} 後加 --file 匯入')
                    continue
                res = json.loads(Path(args.file).read_text(encoding='utf-8'))
                doc = simulate.proxy_doc(b, res)
                for cid in skip:
                    doc['ans'].pop(cid, None)
                if doc['bad']:
                    print(f'  格式不對、沒匯入：{"、".join(doc["bad"])}')
                r = expert.import_answers(b, doc, cfg['by'], args.at or '', tier='internal', timed=False)
                print(f'{bid}｜{cfg["by"]}（內部・代答）：答了 {len(r["answered"])} 張、不確定 {len(r["unsure"])} 張')
                for k, label in (('rules', '規則'), ('teaching', '教學值'), ('changes', '變更單'), ('decided', '決策卡結案'),
                                 ('kept', '外部專家已答、沒蓋過去'), ('problems', '要處理')):
                    if r[k]:
                        print(f'  {label}：' + '；'.join(map(str, r[k])))
            return
        if step == 'panel':
            r = simulate.panel(bids, at=args.at or '')
            for bid, x in r['batches'].items():
                print(f'{bid}：{x["cards"]} 張｜' + '、'.join(f'{k} {v}' for k, v in x['status'].items()))
                for k, label in (('decided', '決策卡結案'), ('rules', '規則'), ('changes', '變更單'), ('problems', '要處理')):
                    if x['applied'][k]:
                        print(f'  {label}（暫定）：' + '；'.join(x['applied'][k]))
            if r['internal']:
                print(f'意見不一 {len(r["disputes"])} 張 → batches/{r["internal"]}.yaml；foundry expert build {r["internal"]} 產生內部裁決頁')
            return
        for bid in bids:
            b = expert.load_batch(bid, units_by_hall={bid[len('decide-'):]: _units(load_hall(bid[len('decide-'):]))}
                                  if bid.startswith('decide-') else None)
            if step == 'export':
                d = simulate.export(b)
                print(f'{bid}：{len(b["cards"])} 張 → {d.relative_to(ROOT)}/packet.md（給 Claude 的模擬專家）、packet.json')
            else:
                from . import recheck
                if recheck.provider_for('gemini') == 'manual':
                    d = simulate.export(b)
                    print(f'{bid}：模擬專家 B 改由另一個 Claude 工作階段盲答 {d.relative_to(ROOT)}/packet.md'
                          f'（不能看 claude.json），寫到 {d.relative_to(ROOT)}/standin.json；panel 會拿它補 Gemini 沒答到的卡')
                    continue
                p = simulate.ask_gemini(b)
                res = json.loads(p.read_text(encoding='utf-8'))
                print(f'{bid}：Gemini 答了 {len(res["answers"])} 張、失敗 {len(res["errors"])} 張 → {p.relative_to(ROOT)}')
    elif args.action == 'link':
        if len(args.ids) != 2:
            raise SystemExit('用法：foundry expert link <批次> <slug>')
        p = expert.link(*args.ids)
        print(f'記到 {p.relative_to(ROOT)}：{expert.artifact_url(args.ids[1])}')


def cmd_change(args):
    """變更單：開單、套用到頁面（重抽內容）、匯出成 artifact 的 edit_version。"""
    from . import changes
    if args.action == 'propose':
        spec = json.loads(Path(args.file).read_text(encoding='utf-8'))
        c = changes.propose(spec['hall'], spec['page'], spec['edits'], spec.get('reason', ''), spec.get('cards', []),
                            spec.get('source', ''))
        print(f'開了 {c.id}：{c.path}')
        return
    c = next(c for c in changes.load_all(args.hall) if c.id == args.id)
    if args.action == 'apply':
        print(changes.apply(c))
    else:
        print(json.dumps(changes.edit_version_payload(c), ensure_ascii=False, indent=1))


def cmd_release(args):
    """環節 13 發布。"""
    from . import release, triage
    h = load_hall(args.hall)
    g = _gate(h)
    m = release.build(h, g, triage.run(h, g), note=args.note or '', allow_pending=args.allow_pending)
    print(f'{h.name} 發布 {m["version"]}（凍結 {len(m["frozen"])} 題已計分題目）')


def cmd_rollback(args):
    """環節 13 一鍵退版。"""
    from . import release
    h = load_hall(args.hall)
    r = release.rollback(h, args.to)
    print(f'{h.name}：{r["from"]} → {r["to"]}，頁面 {"、".join(r["pages"])} 已換回，內容{"重抽" if "extracted" in r else "用快照還原"}')


def cmd_report(args):
    from .report import build
    p = build(Path(args.out))
    print(f'報告寫到 {p}')


def cmd_quality(args):
    """學習品質：check 程式檢查；review A3 逐單元審查；import 匯入 A3 的結果（並檢查要不要開精進單）；refine 精進單。"""
    from . import quality
    std = quality.standard()
    if args.action == 'check':
        allf = []
        for h in ([load_hall(args.hall)] if args.hall else all_halls()):
            fs, ds = quality.check(h, std)
            quality.record_program_doubts(ds, h.key)
            allf += fs
            sm = quality.summary(fs)
            print(f'{h.name}：{sm["total"]} 個（{"、".join(f"{k} {v}" for k, v in sm["by_level"].items())}）｜疑問 {len(ds)}')
            for f in sorted(fs, key=lambda f: ['擋', '改', '建議'].index(f.level) if f.level in ('擋', '改', '建議') else 9):
                if args.verbose or f.level != '建議':
                    print(f'  {f.level}｜{f.criterion}｜{f.where}｜{f.msg}')
        if args.json:
            Path(args.json).write_text(json.dumps(quality.as_dicts(allf), ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'標準 v{std.get("version")}（{std.get("maturity")}）：只開建議、不擋發布')
        return
    if args.action == 'review':
        h = load_hall(args.hall)
        from . import recheck
        prov = recheck.provider_for(args.provider, std.get('reviewer', {}).get('provider', 'gemini'))
        if args.retry:
            p = Path(args.retry)
            n, left = quality.retry(p)
            print(f'{h.name}：重送 {n} 份，還有 {left} 份失敗')
        else:
            p = quality.run(h, prov, args.units.split(',') if args.units else None, force=args.all)
        if p is None:
            print(f'{h.name}：內容和標準都沒變，沒有要重審的單元（要全部重審加 --all）')
            return
        rows = [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]
        ok = sum(1 for r in rows if r.get('response'))
        n = len({(r.get('page'), r.get('unit')) for r in rows})
        print(f'{h.name}：{n} 個單元、共 {len(rows)} 份送 A3 審查（每單元 {rows[0].get("passes", 1) if rows else 1} 次），拿到 {ok} 份，存到 {p}')
        if ok and not args.do_import:
            print(f'下一步：foundry quality import {h.key} {p}')
        if not (ok and args.do_import):
            return
    if args.action == 'close':
        t = quality.close(args.hall, (args.by or 'A6,A2').split(','), args.file or '', args.why or '')
        print(f'精進單 {t["id"]} 結案：{t["done"]["decision"]}')
        return
    if args.action == 'judge':
        verdict = {'accept': 'accepted', 'reject': 'rejected'}[args.file]
        n = quality.judge(args.hall, args.ids.split(','), verdict, args.by or '', args.why or '', level=args.level)
        print(f'{n} 個 A3 的判斷標成 {verdict}')
    if args.action in ('import', 'review'):
        h = load_hall(args.hall)
        r = quality.import_results(h, p if args.action == 'review' else Path(args.file))
        print(f'{h.name}：{r["units"]} 個單元｜問題：每次都提出 {r["open"]} 個（待改）、只出現部分次數 {r["unconfirmed"]} 個（待確認），'
              f'新記錄 {r["findings"]} 個｜疑問 {r["doubts"]} 則 → quality/{h.key}/findings.yaml、quality/doubts.jsonl')
        if args.action == 'review':
            return               # 排程一次審好幾館：最後再統一跑 refine
    new = quality.refine()   # import 之後也檢查：疑問累積到門檻就主動開精進單
    for t in new:
        print(f'精進單 {t["id"]}：{t["criterion"]} → 給 {"、".join(t["to"])}（{t["why"]}）')
    if not new:
        print('疑問還沒累積到門檻，沒有新的精進單')
    if args.issue:
        Path(args.issue).parent.mkdir(parents=True, exist_ok=True)
        Path(args.issue).write_text(quality.refine_issue(new), encoding='utf-8')


def cmd_graph(args):
    from . import graph
    h = args.hall or 'quantum'
    a = args.action
    if a == 'tools':
        r = graph.sync_tools(root=ROOT)
        print(f'工具：新 {len(r["new"])}、更新 {len(r["updated"])}、跨館合併 {len(r["merged"])}')
        for p in r['proposals']:
            print(f'  合併建議（{p["level"]}）：{p["a"]} {p["names"][0]} ↔ {p["b"]} {p["names"][1]}｜相似度 {p["similarity"]}'
                  + (f'｜共用公式 {"、".join(p["shared"])}' if p.get('shared') else ''))
    elif a == 'starts':
        r = graph.sync_starts(h, ROOT)
        print(f'起點：新 {len(r["new"])}、更新 {len(r["updated"])}')
        for p in r['proposals']:
            print(f'  合併建議：{p["start"]} {p["name"]} ↔ {p["other"]} {p["other_name"]}｜相似度 {p["similarity"]}')
    elif a == 'skeleton':
        print(graph.skeleton(h, ROOT))
    elif a == 'check':
        f = graph.check(h, ROOT)
        if args.json:
            _write_json(args.json, f)
        for code, lv in graph.summary(f).items():
            print(code, '、'.join(f'{k} {v}' for k, v in lv.items()))
        if args.verbose:
            for x in f:
                print(f'  [{x["code"]} {x["level"]}] {x["where"]}：{x["msg"]}')
        return 1 if any(x['level'] == 'block' for x in f) else 0
    elif a == 'rebuild':
        from . import recheck
        recheck.provider_for('gemini')          # 代答開著就先說一聲
        print(graph.rebuild(h, ROOT))
    elif a == 'snapshot':
        print(graph.snapshot(h, ROOT))
    elif a == 'naive':
        if not args.file:
            d = ROOT / 'graph' / 'runs' / h / 'naive'
            d.mkdir(parents=True, exist_ok=True)
            for pk, md in graph.naive_packs(h, ROOT).items():
                f = d / f'{pk.replace("#", "-")}.md'
                f.write_text(md, encoding='utf-8')
                print(f'{pk} → {f.relative_to(ROOT)}')
            print('每一份交給一位沒看過內容的代理扮演作答，答案存成 JSON（{"case3.p#1": [...]}），再用 --file 匯入（可給資料夾）')
            return 0
        src = Path(args.file)
        ans = {}
        for f in (sorted(src.glob('*.json')) if src.is_dir() else [src]):
            ans.update(json.loads(f.read_text(encoding='utf-8')))
        mx = graph.spec(ROOT)['naive']['max']
        for pk, r in graph.naive_import(h, ans, ROOT).items():
            print(f'{pk}：兩題都對 {r["both"]:.0%}（{r["n"]} 位）' + ('　超過門檻' if r['both'] > mx else ''))
    elif a == 'stdmap':
        if not args.file:
            print('stdmap 要用 --file 指定原型的標準版檔（例：fab/eu/standard.js）')
            return 1
        r = graph.build_std_map(h, Path(args.file), ROOT)
        print(f'標準版對應：{r["events"]} 件事、{r["slots"]} 格' + ('；已寫入 std.yaml' if not r['conflicts'] else '；有衝突，沒有寫檔'))
        for c in r['conflicts']:
            print('  ' + c)
        return 1 if r['conflicts'] else 0
    elif a == 'spec':
        d = ROOT / 'graph' / 'runs' / h / 'spec'
        d.mkdir(parents=True, exist_ok=True)
        for u in (args.batches or list(graph.units(h, ROOT))):
            (d / f'{u}.md').write_text(graph.spec_packet(h, u, ROOT), encoding='utf-8')
            print(f'{u} → {(d / f"{u}.md").relative_to(ROOT)}')
    elif a == 'solve':
        import datetime as _dt
        from . import recheck
        d = ROOT / 'graph' / 'runs' / h / 'solve'
        d.mkdir(parents=True, exist_ok=True)
        day = _dt.date.today().isoformat()
        if not args.file:
            recheck.provider_for('gemini')          # 代答開著：交給 Claude 盲解
            tag = day                               # 同一天第二輪起加 b、c…（重解改過的題）
            for suf in 'bcdefgh':
                if not (d / f'packet-{tag}.md').exists():
                    break
                tag = day + suf
            out = d / f'answers-{tag}.json'
            (d / f'packet-{tag}.md').write_text(graph.solve_packet(h, ROOT, args.batches or None, str(out.relative_to(ROOT))), encoding='utf-8')
            print(f'盲解包 → {(d / f"packet-{tag}.md").relative_to(ROOT)}；答案寫到 {out.relative_to(ROOT)} 後，'
                  f'跑 graph solve --file 該檔' + (f'（範圍照寫：{" ".join(args.batches)}）' if args.batches else ''))
            return 0
        ans = json.loads(Path(args.file).read_text(encoding='utf-8'))
        meta = ans.pop('_meta', {}) if isinstance(ans, dict) else {}
        r = graph.solve_compare(h, ans, ROOT, by=meta.get('by', ''), only=args.batches or None)
        stem = Path(args.file).stem
        tag = stem.split('answers-', 1)[1] if stem.startswith('answers-') else day
        _write_json(str(d / f'result-{tag}.json'), r)
        print(f'{r["total"]} 題：' + '、'.join(f'{k} {v}' for k, v in r['counts'].items()) + f'；題目有問題 {len(r["issues"])}')
        for x in r['mismatch']:
            print(f'  ✗ {x["id"]}（{x["level"]}）正解 {x.get("key")}，盲解 {x.get("got")}：{x["ask"][:40]}')
        for x in r['issues']:
            print(f'  ? {x["id"]}：{x["issue"]}')
        return 1 if r['mismatch'] else 0
    elif a in ('compare', 'settle', 'report'):
        runs = sorted((ROOT / 'graph' / 'runs' / h).glob('rebuild-*.json'))
        path = Path(args.file) if args.file else runs[-1]
        cmp = graph.triage(graph.compare(h, path, ROOT), h, ROOT)
        if a == 'settle':
            print(graph.settle(h, cmp, ROOT))
            return 0
        if a == 'report':
            dn = graph.draft_nodes(h, ROOT)
            first = graph.triage(graph.compare(h, path, ROOT, nodes=dn), h, ROOT, fresh=True) if dn else None
            m = graph.metrics(h, cmp, ROOT, batches=args.batches, draft_nodes=dn, first=first)
            if args.json:
                _write_json(args.json, m)
            print(json.dumps(m, ensure_ascii=False, indent=1))
            return 0
        if args.json:
            _write_json(args.json, cmp)
        print(f'邊 {cmp["edges"]} 條：一致 {cmp["agree"]}（{cmp["rate"]:.0%}）｜' + '、'.join(f'{k} {v}' for k, v in cmp['by_route'].items()))
    elif a == 'export':
        runs = sorted((ROOT / 'graph' / 'runs' / h).glob('rebuild-*.json'))
        cmp = graph.triage(graph.compare(h, runs[-1], ROOT), h, ROOT) if runs else None
        out = graph.export_engine(h, ROOT, cmp)
        import subprocess
        rev = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
        dirty = bool(subprocess.run(['git', '-C', str(ROOT), 'status', '--porcelain', '--', 'halls', 'graph', 'rules', 'country'], capture_output=True, text=True).stdout.strip())
        out = {'commit': rev + ('（有未提交的改動）' if dirty else ''), **out}
        if getattr(args, 'json', None):
            _write_json(args.json, out)
        c = out['counts']
        print(f'{h}：學習點 {c["lps"]}、工具 {c["tools"]}、起點 {c["starts"]}、量測題 {c["measure"]}｜commit {out["commit"]}')
        for k, v in c['edges'].items():
            print(f'  {k}：{v}')
    elif a == 'toolcheck':
        tc = graph.tool_check(h, ROOT)
        if getattr(args, 'json', None):
            Path(args.json).write_text(json.dumps(tc, ensure_ascii=False, indent=1), encoding='utf-8')
        for u, r in tc.items():
            print(f'{u}　進單元前檢查：' + ('、'.join(f"{x['code'] or x['tool']} {x['name']}" for x in r['check']) or '（無）')
                  + '｜順手複習：' + ('、'.join(f"{x['code'] or x['tool']} {x['name']}" for x in r['review']) or '（無）'))
    elif a == 'gaps':
        for g in graph.gaps(h, ROOT):
            print(f'{g["lp"]} {g["lp_name"]} ← {g["node"]} {g["name"]}（{g["kind"]}：{g["why"]}）'
                  + ('｜頁面有當場補' if g['taught_on_page'] else '｜頁面沒有補') + ('' if g['verified'] else '｜年級待核對'))
    elif a == 'propose':
        cards = graph.proposal_cards(h, ROOT)
        if not cards:
            print('proposals.yaml 沒有待判準的邊')
            return 0
        have = [p.stem for p in (ROOT / 'batches').glob('graph-*.yaml') if not p.stem.endswith('.answers')]
        bid = args.batches[0] if args.batches else f'graph-{len(have) + 1:03d}'
        p = graph.write_batch(bid, f'圖譜判準卡（起草量測題時提出的邊）', '領域專家', cards,
                              '起草量測題時，有幾條邊看起來畫得太鬆或漏畫了，請判硬、軟或沒有關係', ROOT,
                              intro={'purpose': '<b>這批卡是起草量測題時提出的邊。</b>每張卡附上這個學習點的驗收題；'
                                                '請照「不會它，這一題做不做得出來」判硬、軟或沒有關係。'})
        graph.mark_proposals(h, bid, cards, ROOT)
        print(f'{len(cards)} 張 → {p.relative_to(ROOT)}；接著 expert sim export {bid}、兩位模擬專家盲答、graph panel {bid} --internal')
    elif a == 'cards':
        runs = sorted((ROOT / 'graph' / 'runs' / h).glob('rebuild-*.json'))
        if not runs:
            print('還沒有獨立重建的結果：先跑 graph rebuild、填好答案')
            return 1
        cmp = graph.triage(graph.compare(h, runs[-1], ROOT), h, ROOT)
        have = [p.stem for p in (ROOT / 'batches').glob('graph-*.yaml') if not p.stem.endswith('.answers')]
        names = iter(args.batches or [f'graph-{len(have) + k:03d}' for k in (1, 2)])
        hall = {'quantum': '量子館', 'semi': '半導體館'}.get(h, h)
        made = []
        # 領域專家：兩家不一致的邊＋判準強度的候選規則；LXA：分流、顆粒度、起點的候選規則
        for judge, cards in (('領域專家', graph.rule_cards(h, cmp, '領域專家', ROOT) + graph.edge_cards(h, cmp, ROOT)),
                             ('LXA', graph.rule_cards(h, cmp, 'LXA', ROOT))):
            if not cards:
                continue
            bid = next(names)
            nr = sum(1 for c in cards if c.get('graph_rule'))
            p = graph.write_batch(bid, f'圖譜判準卡（{hall}：兩家不一致的邊與候選規則）' if judge == '領域專家' else f'圖譜判準卡（{hall}：候選規則）',
                                  judge, cards, f'{hall}起草和獨立重建畫得不一樣的邊，以及還沒確認的規則，請判', ROOT,
                                  intro={'purpose': f'<b>這批卡來自{hall}的兩份圖譜比對。</b>邊卡附上這個學習點的驗收題，請照「不會它，這一題做不做得出來」判硬、軟或沒有關係；'
                                                    '規則卡列出這條規則會決定的邊，請判規則對不對（兩館共用）。'})
            graph.mark_rules_carded(bid, cards, ROOT)
            made.append(bid)
            print(f'{bid}（{judge}）：規則卡 {nr} 張、邊卡 {len(cards) - nr} 張 → {p.relative_to(ROOT)}')
        if not made:
            print('沒有要送判準的邊，也沒有待出卡的候選規則')
            return 0
        print('接著 expert sim export ' + '、'.join(made) + '，兩位模擬專家盲答，再 graph panel ' + ' '.join(made) + ' --internal')
    elif a == 'panel':
        r = graph.panel(h, args.batches, ROOT)
        print(f'{r["cards"]} 張：兩位一致 {r["agree"]} 張已暫定套用；其他交內部裁決')
        for x in r['applied']:
            print('  套用', x)
        for bid, cid, why in r.get('ruled') or []:
            print(f'  {bid}:{cid} 兩位一致但和{why[:30]}…→ 內部裁決')
        if r['internal'] and args.internal:
            from .simulate import write_internal
            print('內部裁決批次：', write_internal(r['internal'], [], r['notes'], ROOT))
    return 0


def cmd_module(args):
    """學習模組：七型的形式規範檢查、覆蓋、盲解包與比對、帳本。"""
    from . import modules as M
    hall = args.hall
    if args.action == 'check':
        f = M.check(hall)
        s = M.summary(f)
        for x in f if args.verbose else [x for x in f if x['level'] == 'block']:
            print(f"{x['code']} {x['level']:5} {x['where']}：{x['msg']}")
        print(f"{hall} 學習模組：擋 {s['block']}、提醒 {s['warn']}；{s['by_code']}")
        if args.json:
            Path(args.json).write_text(M.dumps(f), encoding='utf-8')
        return 1 if s['block'] else 0
    if args.action == 'coverage':
        print(M.dumps(M.coverage(hall)))
    elif args.action == 'solve':
        only = [c.strip() for c in (args.only or '').split(',') if c.strip()] or None
        if args.file:
            r = M.solve_compare(hall, json.loads(Path(args.file).read_text(encoding='utf-8')), only=only)
            print(f"一致 {len(r['match'])}、不一致 {len(r['mismatch'])}、說題目有問題 {len(r['issue'])}、沒答 {len(r['missing'])}")
            for k in ('mismatch', 'issue', 'missing'):
                if r[k]:
                    print(k, M.dumps(r[k]))
        else:
            out = Path(args.out or ROOT / 'data' / 'solve' / hall / 'packet.md')
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(M.solve_packet(hall, only=only), encoding='utf-8')
            print(f'盲解包（拿掉正解，含計分題）：{out}')
    elif args.action == 'ledger':
        print(M.dumps(M.ledger(hall)))
    elif args.action == 'export':
        import subprocess
        commit = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()
        out = Path(args.out or ROOT / 'dist' / 'modules' / f'{hall}.js')
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(M.export_js(hall, commit=commit), encoding='utf-8')
        print(f'學習模組匯出：{out}（{out.stat().st_size} bytes，commit {commit}）')
    elif args.action == 'fab':
        from . import fab_mods, fab_v6
        for p in fab_mods.build(hall) + [p for p in fab_v6.build() if p.name == 'mods.data.js']:
            print(f'給 Fab 半導體館的學習模組：{p}（{p.stat().st_size} bytes）')
    elif args.action == 'balance':
        print(f'打散正解位置：{M.dumps(M.balance(hall))}')
        print(M.dumps(M.positions(hall)))


def cmd_fab(args):
    """Fab 半導體館讀的資料：九站、重考題、案子的題目（halls/<館>/fab/）和學習模組，一次匯出。"""
    from . import fab_mods, fab_src, fab_v6
    for p in fab_src.build(args.hall) + fab_mods.build(args.hall) + fab_v6.build():
        print(f'{p.relative_to(ROOT)}（{p.stat().st_size} bytes）')
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog='foundry', description='NOUS Foundry：自動化知識產製')
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('extract', help='從原型頁面抽出內容'); s.add_argument('pages', nargs='*'); s.set_defaults(fn=cmd_extract)
    s = sub.add_parser('fab', help='Fab 半導體館的網頁資料：從 halls/<館>/fab/ 和學習模組匯出（build）'); s.add_argument('action', choices=['build']); s.add_argument('hall', nargs='?', default='semi'); s.set_defaults(fn=cmd_fab)
    s = sub.add_parser('cases', help='案子檔：匯出網頁資料與 graph/cases.yaml（build）、只跑案子檔的檢查（check）'); s.add_argument('action', choices=['build', 'check']); s.add_argument('--hall'); s.set_defaults(fn=cmd_cases)
    s = sub.add_parser('import-cards', help='試算表事實卡 → YAML'); s.add_argument('hall'); s.set_defaults(fn=cmd_import_cards)
    s = sub.add_parser('gate', help='必過關卡'); s.add_argument('--hall'); s.add_argument('--json'); s.add_argument('-v', '--verbose', action='store_true'); s.set_defaults(fn=cmd_gate)
    s = sub.add_parser('triage', help='風險分流'); s.add_argument('--hall'); s.add_argument('--json'); s.set_defaults(fn=cmd_triage)
    s = sub.add_parser('impact', help='依賴追蹤'); s.add_argument('card'); s.set_defaults(fn=cmd_impact)
    s = sub.add_parser('due', help='到期清單與每月待辦'); s.add_argument('--hall'); s.add_argument('--months', type=int, default=1)
    s.add_argument('--issue', help='待辦寫到哪個檔（可用 {hall}）'); s.add_argument('--arxiv', action='store_true'); s.set_defaults(fn=cmd_due)
    s = sub.add_parser('recheck', help='獨立重查'); s.add_argument('hall'); s.add_argument('--provider', choices=['gemini', 'manual'])
    s.add_argument('--blind-all', action='store_true'); s.add_argument('--judge', help='判讀重查結果 JSONL'); s.add_argument('--save', action='store_true')
    s.add_argument('--retry', help='只重送這個結果檔裡失敗的包（例如免費額度回 429）')
    s.add_argument('--page', help='V4 工作站的頁（fab_v4）：第一次匯出盲答包與內容核對包，答完再跑就判讀'); s.add_argument('--dir'); s.add_argument('--only', help='配合 --page：只匯出這幾題（路徑，逗號分隔）'); s.set_defaults(fn=cmd_recheck)
    s = sub.add_parser('decide', help='決策卡'); s.add_argument('action', choices=['build', 'import']); s.add_argument('file', nargs='?'); s.add_argument('--hall'); s.set_defaults(fn=cmd_decide)
    s = sub.add_parser('quality', help='學習品質：程式檢查、A3 審查、精進單'); s.add_argument('action', choices=['check', 'review', 'import', 'refine', 'judge', 'close'])
    s.add_argument('hall', nargs='?'); s.add_argument('file', nargs='?'); s.add_argument('--provider', choices=['gemini', 'manual'])
    s.add_argument('--units', help='只審這些單元（逗號分隔，例如 u3,daily）'); s.add_argument('--issue', help='新開的精進單寫成 issue 內文')
    s.add_argument('--ids', help='judge：問題 id（逗號分隔）'); s.add_argument('--by'); s.add_argument('--why')
    s.add_argument('--level', choices=['擋', '改', '建議'], help='judge：成立但改等級')
    s.add_argument('--all', action='store_true', help='review：沒改過的單元也重審')
    s.add_argument('--retry', metavar='FILE', help='review：只重送這個結果檔裡失敗的那幾份')
    s.add_argument('--import', dest='do_import', action='store_true', help='review：審完直接匯入（排程用）')
    s.add_argument('--json'); s.add_argument('-v', '--verbose', action='store_true'); s.set_defaults(fn=cmd_quality)
    s = sub.add_parser('expert', help='專家作答頁（判準卡＋決策卡）')
    s.add_argument('action', choices=['build', 'import', 'stats', 'link', 'sim', 'provisional'])
    s.add_argument('ids', nargs='*', help='build：批次（batches/*.yaml 或 decide-<館>）；import：批次 回覆檔；link：批次 slug；sim：export｜gemini｜panel｜proxy 批次…')
    s.add_argument('--hall'); s.add_argument('--by', help='回覆的人'); s.add_argument('--at', help='回覆日期'); s.add_argument('--json')
    s.add_argument('--tier', choices=['sim', 'internal', 'expert'], help='import：回覆的人屬於哪一層（預設依名字判斷）')
    s.add_argument('--reopen', action='store_true', help='provisional：MVP 時把暫定的決策卡放回待決定，交外部專家盲答')
    s.add_argument('--file', help='sim proxy：代答結果（JSON），給了就匯入')
    s.add_argument('--skip', help='sim proxy：本人已經答過、不代答的卡（逗號分隔）')
    s.set_defaults(fn=cmd_expert)
    s = sub.add_parser('change', help='變更單'); s.add_argument('action', choices=['propose', 'apply', 'export'])
    s.add_argument('--hall'); s.add_argument('--id'); s.add_argument('--file'); s.set_defaults(fn=cmd_change)
    s = sub.add_parser('release', help='發布'); s.add_argument('hall'); s.add_argument('--note'); s.add_argument('--allow-pending', action='store_true'); s.set_defaults(fn=cmd_release)
    s = sub.add_parser('rollback', help='一鍵退版'); s.add_argument('hall'); s.add_argument('--to'); s.set_defaults(fn=cmd_rollback)
    s = sub.add_parser('report', help='儀表板'); s.add_argument('--out', default=str(ROOT / 'dist' / 'report.html')); s.set_defaults(fn=cmd_report)
    s = sub.add_parser('graph', help='知識圖譜：工具與起點、起草骨架、程式檢查、獨立重建、比對分流、缺口、模擬作答回存')
    s.add_argument('action', choices=['tools', 'starts', 'skeleton', 'check', 'rebuild', 'snapshot', 'spec', 'compare', 'gaps', 'cards', 'propose', 'panel', 'settle', 'report', 'solve', 'toolcheck', 'export', 'stdmap', 'naive'])
    s.add_argument('batches', nargs='*', help='panel／report：判準卡批次（例：graph-001 graph-002）；propose、cards：新批次代號（預設下一個 graph-00N）；spec：單元（例：u4 u7，預設全部）；solve：單元或題號（例：u4 LP-SEMI-0304.m2）')
    s.add_argument('--hall'); s.add_argument('--file', help='compare：重建結果檔（預設最新一份）；stdmap：原型的標準版檔；naive：沒學過的人作答 JSON（檔案或資料夾）'); s.add_argument('--json')
    s.add_argument('--internal', action='store_true', help='panel：意見不一的卡寫成內部裁決批次')
    s.add_argument('-v', '--verbose', action='store_true'); s.set_defaults(fn=cmd_graph)
    s = sub.add_parser('module', help='學習模組：七型的形式規範檢查、覆蓋、盲解包與比對、帳本')
    s.add_argument('action', choices=['check', 'coverage', 'solve', 'ledger', 'balance', 'export', 'fab']); s.add_argument('hall')
    s.add_argument('--file', help='solve：盲解答案 JSON'); s.add_argument('--out'); s.add_argument('--json')
    s.add_argument('--only', help='solve：只取這些學習點四碼，逗號分隔（例 0101,0102）')
    s.add_argument('-v', '--verbose', action='store_true'); s.set_defaults(fn=cmd_module)
    s = sub.add_parser('playtest', help='試玩紀錄彙整：把內測面板複製的紀錄放進一個資料夾')
    s.add_argument('folder'); s.set_defaults(fn=cmd_playtest)
    args = ap.parse_args(argv)
    return args.fn(args) or 0


if __name__ == '__main__':
    sys.exit(main())
