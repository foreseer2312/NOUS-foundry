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
    p = recheck.run(h, pk, args.provider)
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
        if not ids:   # 預設：還沒回覆的判準卡批次＋各館有待決定決策卡的作答頁
            ids = [b for b in expert.list_batches() if not expert.answered_by(b)]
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
            r = expert.import_answers(b, doc, by, args.at or '')
            print(f'{bid}｜{by}：答了 {len(r["answered"])} 張、沒答完 {len(r["unanswered"])} 張、不確定 {len(r["unsure"])} 張')
            for k, label in (('rules', '規則'), ('teaching', '教學值'), ('changes', '變更單'), ('decided', '決策卡結案'), ('problems', '要處理')):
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
    print(f'{h.name}：{r["from"]} → {r["to"]}，頁面 {"、".join(r["pages"])} 已換回並重抽')


def cmd_report(args):
    from .report import build
    p = build(Path(args.out))
    print(f'報告寫到 {p}')


def main(argv=None):
    ap = argparse.ArgumentParser(prog='foundry', description='NOUS Foundry：自動化知識產製')
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('extract', help='從原型頁面抽出內容'); s.add_argument('pages', nargs='*'); s.set_defaults(fn=cmd_extract)
    s = sub.add_parser('import-cards', help='試算表事實卡 → YAML'); s.add_argument('hall'); s.set_defaults(fn=cmd_import_cards)
    s = sub.add_parser('gate', help='必過關卡'); s.add_argument('--hall'); s.add_argument('--json'); s.add_argument('-v', '--verbose', action='store_true'); s.set_defaults(fn=cmd_gate)
    s = sub.add_parser('triage', help='風險分流'); s.add_argument('--hall'); s.add_argument('--json'); s.set_defaults(fn=cmd_triage)
    s = sub.add_parser('impact', help='依賴追蹤'); s.add_argument('card'); s.set_defaults(fn=cmd_impact)
    s = sub.add_parser('due', help='到期清單與每月待辦'); s.add_argument('--hall'); s.add_argument('--months', type=int, default=1)
    s.add_argument('--issue', help='待辦寫到哪個檔（可用 {hall}）'); s.add_argument('--arxiv', action='store_true'); s.set_defaults(fn=cmd_due)
    s = sub.add_parser('recheck', help='獨立重查'); s.add_argument('hall'); s.add_argument('--provider', choices=['gemini', 'manual'])
    s.add_argument('--blind-all', action='store_true'); s.add_argument('--judge', help='判讀重查結果 JSONL'); s.add_argument('--save', action='store_true')
    s.add_argument('--retry', help='只重送這個結果檔裡失敗的包（例如免費額度回 429）'); s.set_defaults(fn=cmd_recheck)
    s = sub.add_parser('decide', help='決策卡'); s.add_argument('action', choices=['build', 'import']); s.add_argument('file', nargs='?'); s.add_argument('--hall'); s.set_defaults(fn=cmd_decide)
    s = sub.add_parser('expert', help='專家作答頁（判準卡＋決策卡）'); s.add_argument('action', choices=['build', 'import', 'stats', 'link'])
    s.add_argument('ids', nargs='*', help='build：批次（batches/*.yaml 或 decide-<館>）；import：批次 回覆檔；link：批次 slug')
    s.add_argument('--hall'); s.add_argument('--by', help='回覆的人'); s.add_argument('--at', help='回覆日期'); s.add_argument('--json')
    s.set_defaults(fn=cmd_expert)
    s = sub.add_parser('change', help='變更單'); s.add_argument('action', choices=['propose', 'apply', 'export'])
    s.add_argument('--hall'); s.add_argument('--id'); s.add_argument('--file'); s.set_defaults(fn=cmd_change)
    s = sub.add_parser('release', help='發布'); s.add_argument('hall'); s.add_argument('--note'); s.add_argument('--allow-pending', action='store_true'); s.set_defaults(fn=cmd_release)
    s = sub.add_parser('rollback', help='一鍵退版'); s.add_argument('hall'); s.add_argument('--to'); s.set_defaults(fn=cmd_rollback)
    s = sub.add_parser('report', help='儀表板'); s.add_argument('--out', default=str(ROOT / 'dist' / 'report.html')); s.set_defaults(fn=cmd_report)
    args = ap.parse_args(argv)
    return args.fn(args) or 0


if __name__ == '__main__':
    sys.exit(main())
