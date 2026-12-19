"""專家作答頁：判準卡（校準卡）與決策卡共用同一個作答頁，由程式產生，發布成 artifact 連結給專家。

兩種卡的差別（詳見 rules/calibration.yaml）：
- 判準卡：教 Agent（科學領域專家）判準。卡上附 Agent 的判斷與把握；一個回答變成一條規則、判例或數量級基準，
  套用到全館；量 Agent 和專家一致多少，達標的類別改成抽查。題型：tri／thr／pair／rule／diff。
- 決策卡：產線解不了的單一項目，專家裁決這一項怎麼處理；回覆寫回 decisions.yaml、觸發重編與重驗。題型：choose／sample。

流程：
  build   batches/<批次>.yaml（判準卡，可夾帶決策卡）或各館待決定的決策卡 → dist/expert/<批次>/index.html＋publish.json
  （發布）agent 用 publish_files 發布 index.html、用 declare_capabilities 宣告 publish.json 裡的能力，
          再用 link 把 slug 記回批次檔或 hall.yaml，之後重產會更新同一個連結
  import  讀回覆（資料庫 answers/<uid> 的文件、db_list 匯出的列，或頁面「複製全部回答」的文字）→
          判例庫、校準規則、教學值審查紀錄、變更單、決策卡、一致率與真人時間
  stats   依類別看 Agent 和專家的一致率，對照放權條件

回答的人分三層（rules/calibration.yaml 的 tiers）：模擬專家（sim:…）、內部、外部專家。只有外部專家算進放權；
其他兩層產生的判例、規則、決定、變更單都標「暫定」，不蓋掉外部專家的結論，MVP 時交外部專家盲答複核。
"""
from __future__ import annotations

import datetime as dt
import html
import json
import math
import re
import statistics
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from . import changes, decide, yamlio
from .model import ROOT, Hall, load_config, load_hall, load_rules
from .triage import Unit, covers

CALIB_TYPES = ('tri', 'thr', 'pair', 'rule', 'diff')
DECIDE_TYPES = ('choose', 'sample')
UNSURE = '不確定'
B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
MARK = 'FOUNDRY-REPLY '


def settings(root: Path = ROOT) -> dict:
    return load_rules('calibration', root) or {}


# ---------- 回答的人：模擬專家／內部／外部專家 ----------

TIER_WORD = {'sim': '模擬專家', 'internal': '內部', 'expert': '專家'}


def tier_of(by: str, root: Path = ROOT) -> str:
    """sim: 開頭＝模擬專家；設定裡列的名字＝內部；其他人＝外部專家。"""
    if str(by or '').startswith('sim:'):
        return 'sim'
    names = ((settings(root).get('tiers') or {}).get('internal') or {}).get('names') or []
    return 'internal' if by in names else 'expert'


def tier_spec(tier: str, root: Path = ROOT) -> dict:
    """release：算不算進放權；time：記不記真人時間。"""
    return (settings(root).get('tiers') or {}).get(tier) or {'release': tier == 'expert', 'time': tier != 'sim'}


def _tier(x: dict, root: Path = ROOT) -> str:
    """一筆紀錄（回答、判例、一致率的列）的層級：有寫就用，舊資料依 by 推。"""
    return x.get('tier') or tier_of(x.get('by', ''), root)


# ---------- 連結 ----------

def artifact_url(slug: str | None) -> str | None:
    """artifact 的網址是 slug（UUID）的 base58。分享用的 ?sk= 由擁有者在 claude.ai 分享時產生，程式算不出來。"""
    if not slug:
        return None
    n = int(slug.split('#')[0].replace('-', ''), 16)
    s = ''
    while n:
        n, r = divmod(n, 58)
        s = B58[r] + s
    return f'https://claude.ai/artifact/{s.rjust(22, B58[0])}'   # 128 位元固定 22 碼，前面補 1


# ---------- 批次 ----------

def batch_path(bid: str, root: Path = ROOT) -> Path:
    return root / 'batches' / f'{bid}.yaml'


def list_batches(root: Path = ROOT) -> list[str]:
    d = root / 'batches'
    return sorted(p.stem for p in d.glob('*.yaml') if not p.stem.endswith('.answers')) if d.exists() else []


def _answers_path(bid: str, root: Path) -> Path:
    return root / 'batches' / f'{bid}.answers.yaml'


def answered_by(bid: str, root: Path = ROOT, tiers: tuple = ('expert',)) -> list[str]:
    """答過這一批的人。預設只算外部專家：模擬和內部答過，這批還是要送外部專家。"""
    return [a.get('by', '') for a in yamlio.read(_answers_path(bid, root), []) or [] if _tier(a, root) in tiers]


def _resolved_refs(root: Path) -> set[str]:
    """還沒回覆的判準卡批次會順便結掉的決策卡：這些不再另外送決策卡，免得同一件事問兩次。"""
    out = set()
    for bid in list_batches(root):
        if answered_by(bid, root):
            continue
        b = yamlio.read(batch_path(bid, root), {})
        for c in b.get('cards', []):
            out.update(r['decision'] for r in c.get('resolves', []))
    return out


# ---------- 決策卡：給專家看的樣子 ----------
# 頁面上的區塊名稱（和原型上看到的一致）；決策卡的「在哪裡」用它，不露出內部路徑
BLOCK_NAMES = {'start': '先從你會的開始', 'gap': '先用你會的，試一次', 'guess': '先猜', 'case': '案件', 'see': '今天的工作',
               'num': '今天的工作', 'dec': '今天的工作', 'fix': '今天的工作', 'proof': '證據', 'close': '收尾', 'summary': '重點',
               'frontier': '進階延伸', 'role': '工作實況', 'field': '現場在哪裡', 'research': '研究者還在問', 'more': '想多知道一點',
               'tools': '工具', 'targets': '目標', 'bb': '主線', 'cross': '跨館', 'title': '單元名稱'}
# 獨立重查的結論 → 問專家的一句話
RECHECK_ASK = {'不精確': '另一個模型重查後，認為這段寫得不夠精確。您怎麼處理？',
               '錯誤': '另一個模型重查後，認為這段寫錯了。您怎麼處理？',
               '缺歸屬': '另一個模型重查後，認為這段沒寫出是誰說的、哪一年的事。您怎麼處理？',
               '過期': '另一個模型重查後，認為這段已經過時。您怎麼處理？',
               '查不到': '另一個模型找不到這段的出處。您怎麼處理？'}
# 獨立重查卡的三個選項：短標籤＋選了會怎樣
RECHECK_OPTS = {'1': ('照建議改', '開變更單把這段改掉，用到的題目自動重驗'),
                '2': ('維持原文', '重查的意見不成立，這段不動'),
                '3': ('請別人重讀來源', '交給第二位讀者看原始來源，再決定')}
_CODE = re.compile(r'（E-[A-Z]+-\d+）')


def _plain(t: str, agent: str = 'Agent') -> str:
    """給專家看的文字：內部代號換成 Agent、拿掉規範編號。"""
    return _CODE.sub('', re.sub(r'\bA3\b', agent, str(t or ''))).strip()


def _excerpt(t: str, n: int = 24) -> str:
    t = re.sub(r'\s+', ' ', t or '').strip()
    return t if len(t) <= n else t[:n].rstrip('，、；。 ') + '…'


def _recheck_parts(brief: str) -> dict:
    """獨立重查卡的 brief（recheck.draft_decisions 固定格式）拆回各段：原文、結論、問題、建議、來源原句。"""
    b = brief or ''
    keys = ['原文：', '卡片：', '獨立重查：', '重查者查不到', '重查者建議改成：', '來源原句：']
    pos = sorted((b.find(k), k) for k in keys if b.find(k) >= 0)
    part = {}
    for i, (at, k) in enumerate(pos):
        nxt = pos[i + 1][0] if i + 1 < len(pos) else len(b)
        part[k] = b[at + len(k) if k != '重查者查不到' else at:nxt].strip().rstrip('。').strip()
    out = {'orig': (part.get('原文：') or '').strip('「」'), 'card': part.get('卡片：', ''), 'fix': part.get('重查者建議改成：', ''),
           'verdict': '', 'problems': [], 'quote': '', 'cite': ''}
    if '重查者查不到' in part:
        out['verdict'] = '查不到'
    elif '獨立重查：' in part:
        v, _, rest = part['獨立重查：'].partition('。')
        out['verdict'] = v.strip()
        out['problems'] = [x.strip().rstrip('。') for x in re.split(r'[；]', rest) if x.strip()]
    q = part.get('來源原句：', '')
    if q:
        k = q.rfind('」（')
        if q.startswith('「') and k > 0:
            out['quote'], out['cite'] = q[1:k], q[k + 2:].rstrip('）')
        else:
            out['quote'] = q
    return out


def _diff_html(old: str, new: str) -> tuple[str, str]:
    """原文與建議改寫並排時，標出刪掉的字（<del>）和新加的字（<ins>）；差太多就不標。"""
    import difflib
    e = html.escape
    sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
    if sm.ratio() < 0.45:
        return e(old), e(new)
    a, b = [], []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal':
            a.append(e(old[i1:i2])); b.append(e(new[j1:j2]))
        else:
            if i2 > i1:
                a.append(f'<del>{e(old[i1:i2])}</del>')
            if j2 > j1:
                b.append(f'<ins>{e(new[j1:j2])}</ins>')
    return ''.join(a), ''.join(b)


def _place(h: Hall, uid: str) -> dict:
    """內部的位置（頁面:路徑、事實卡編號、館:teaching:編號）→ 給人看的位置、主題與頁面上的原文。"""
    seg = {s.uid: s for s in h.segments}
    if uid in h.cards:
        c = h.cards[uid]
        return {'where': f'{h.name}｜事實卡', 'topic': c.title, 'text': c.title}
    if ':teaching:' in uid:
        tid = uid.rsplit(':', 1)[1]
        t = next((x for x in h.teaching if x.get('id') == tid), {})
        unit = t.get('unit', '')
        return {'where': f'{h.name}{" " + unit if unit else ""}｜教學值', 'topic': f'教學值：{t.get("name", tid)}',
                'text': (f'{t.get("name", "")}：頁面取 {t.get("value", "")}'.replace('**2', '²').replace('**3', '³') if t else '')}
    page, _, path = uid.partition(':')
    s = seg.get(uid)
    it = next((i for i in h.items if i.page == page and i.path == path), None)
    text = s.text if s else (it.stem if it else ' ／ '.join(x.text for x in h.segments if x.uid.startswith(uid + '.'))[:400])
    qhtml = ''
    if it and not s:                      # 一道題：題目、選項（標出正解）、說明，照頁面上的樣子排
        e = html.escape
        ans = (f'<ol class="qo">' + ''.join(f'<li{" class=ok" if k == it.answer else ""}>{e(str(o))}</li>' for k, o in enumerate(it.options)) + '</ol>'
               if it.options else (f'<p class="note">正解：{e(str(it.answer))}{" " + e(it.unit_label) if it.unit_label else ""}</p>' if it.answer not in (None, '') else ''))
        qhtml = f'<div class="quote"><b>{e(it.stem)}</b>{ans}' + (f'<p class="note">說明：{e(it.why)}</p>' if it.why else '') + '</div>'
    m = re.match(r'(u\d+)\.([a-z]+)', path)
    if m:
        unit, block = m.groups()
        ut = next((x.text for x in h.segments if x.uid == f'{page}:{unit}.title'), '')
        label = BLOCK_NAMES.get(block, '')
        return {'where': '｜'.join(x for x in (f'{h.name} {unit}', ut, label) if x),
                'topic': f'{label}：{_excerpt(text)}' if label else _excerpt(text), 'text': text, 'html': qhtml}
    if re.match(r'g\d+', path):
        return {'where': f'{h.name}｜每日一猜 {path}', 'topic': f'每日一猜：{_excerpt(text)}', 'text': text, 'html': qhtml}
    return {'where': h.name, 'topic': _excerpt(text) or uid, 'text': text, 'html': qhtml}


def _recheck_card(h: Hall, d: dict) -> dict:
    """獨立重查卡：原文、重查意見、建議改成（標出改了哪裡）、來源原句，各放一塊。"""
    p = _recheck_parts(d.get('brief', ''))
    pl = _place(h, d.get('source', ''))
    orig = p['orig'] or pl['text'] or p['card']
    e = html.escape
    blocks = []
    if p['fix'] and orig:
        old_h, new_h = _diff_html(orig, p['fix'])
    else:
        old_h, new_h = e(orig), e(p['fix'])
    if pl.get('html'):                    # 重查的是一道題：整題照頁面排（題目、選項、說明），建議不做逐字比對
        blocks.append(f'<div class="lbl">頁面上的題目</div>{pl["html"]}')
        new_h = e(p['fix'])
    elif orig:
        lab = '事實卡的說法' if d.get('source') in h.cards else '頁面上的原文'
        blocks.append(f'<div class="lbl">{lab}</div><div class="quote">{old_h}</div>')
    v = p['verdict'] or '有意見'
    if v == '查不到':
        blocks.append('<div class="lbl">重查的意見</div><p><span class="vd">查不到出處</span> 要另一位讀者重讀原始來源，才能下結論。</p>')
    else:
        probs = ''.join(f'<li>{e(_plain(x))}</li>' for x in p['problems'])
        blocks.append(f'<div class="lbl">重查的意見</div><p><span class="vd">{e(v)}</span></p>' + (f'<ul>{probs}</ul>' if probs else ''))
    if p['fix']:
        blocks.append(f'<div class="lbl">建議改成</div><div class="quote new">{new_h}</div>')
    if p['quote']:
        blocks.append(f'<details><summary>看來源原句</summary><div class="src">「{e(p["quote"])}」'
                      + (f'<span class="note">{e(p["cite"])}</span>' if p['cite'] else '') + '</div></details>')
    opts = []
    for o in d.get('options', []):
        k = str(o['key'])
        if k == '1' and not p['fix']:
            continue                      # 沒有建議改寫，「照建議改」不能選
        lab, hint = RECHECK_OPTS.get(k, (o['label'], ''))
        if k == '2' and p['verdict'] == '查不到':
            hint = '您確認原文沒問題，這段不動'
        opts.append({'key': k, 'label': lab, 'hint': hint})
    return {'where': pl['where'], 'title': pl['topic'], 'ctx': ''.join(blocks), 'options': opts,
            'ask': RECHECK_ASK.get(p['verdict'], '這一項怎麼處理？')}


def decision_cards(h: Hall, units: list[Unit] | None = None, expert: str | None = None,
                   skip: set[str] = frozenset(), only: list[str] | None = None) -> list[dict]:
    """把一館待決定的決策卡轉成作答頁的卡：版面比照判準卡，看得到原文、意見與建議，選項說明選了會怎樣。"""
    agent = settings().get('agent', 'Agent')
    short = agent.split('（')[0]
    seg = {s.path: s.text for s in h.segments}
    out = []
    for d in decide.pending(h):
        ref = f'{h.key}/{d["id"]}'
        if ref in skip or (only is not None and d['id'] not in only):
            continue
        if expert and expert not in (d.get('to') or ''):
            continue
        rec = d.get('recommend') or {}
        opts = [{'key': str(o['key']), 'label': _plain(o['label'], short)} for o in d.get('options', [])]
        label = {o['key']: o['label'] for o in opts}
        keys = [k for k in str(rec.get('key') or '').split('+') if k]
        why = _plain(rec.get('why', ''), short)
        if keys and all(k in label for k in keys):
            says = f'建議選「{label[keys[0]]}」。{why}'
        elif rec.get('key'):
            says = f'建議：{_plain(rec["key"], short)}。{why}'
        else:
            says = why
        impact = decide._impact_line(h, d, units)
        to = d.get('to', '')
        card = {'id': f'{h.key}-{d["id"]}', 'ref': ref, 'hall': h.key, 'to': to, 'origin': f'decide-{h.key}',
                'agent': {'says': says}, 'category': d.get('category', ''),
                'covers': [f'{h.key}:{c}' for c in d.get('covers', [])]}
        if d.get('origin') == 'recheck':
            rc = _recheck_card(h, d)
            card.update(type='choose', title=rc['title'], ask=rc['ask'], options=rc['options'], recommend='',
                        ctx=rc['ctx'] + (f'<p class="note">{html.escape(impact)}</p>' if impact else ''),
                        where=rc['where'] + (f'｜請{to}看' if to and to != '專家' and not to.startswith('第二位讀者') else ''))
        else:
            shown = ''.join(f'<div class="quote">{html.escape(seg[p])}</div>' for p in d.get('show', []) if p in seg)
            ctx = (f'<p>{html.escape(_plain(d.get("brief", ""), short))}</p>'
                   + (f'<div class="lbl">頁面上的原文</div>{shown}' if shown else '')
                   + (f'<p class="note">{html.escape(impact)}</p>' if impact else ''))
            card.update(title=_plain(d['title'], short), ctx=ctx,
                        where='｜'.join(x for x in (h.name, d.get('category', ''), f'請{to}看' if to and to != '專家' else '') if x))
            if d.get('kind') == 'sample':
                card.update(type='sample', ask='逐段回答：可以嗎？', opts=opts,
                            items=[{'s': seg.get(p, '（找不到這段內容）'), 'sg': p, 'key': p,
                                    'lab': _place(h, next((x.uid for x in h.segments if x.path == p), p))['where'].replace(h.name + ' ', '')}
                                   for p in d.get('sample', [])])
            else:
                card.update(type='choose', ask='這一項怎麼處理？', options=opts, recommend=keys[0] if keys else '')
        out.append(card)
    return out


def hall_batch(h: Hall, units: list[Unit] | None = None, root: Path = ROOT) -> dict:
    """一館的決策卡批次：不用寫檔，程式直接從 decisions.yaml 組出來。"""
    cards = decision_cards(h, units, skip=_resolved_refs(root))
    to = sorted({c['to'] for c in cards if c['to']})
    return {'id': f'decide-{h.key}', 'kind': 'decision', 'title': f'{h.name}決策卡', 'expert': '、'.join(to),
            'asker': h.config.get('asker', '何敬欽｜AI研發中心'), 'date': '', 'storage_key': f'decide-{h.key}',
            'artifact': h.config.get('decide_artifact'), 'cards': cards, 'call': '您'}


def page_id(ob: str, cid: str, include: dict) -> str:
    """借來的卡在作答頁上的代號：兩批借來的卡代號一樣（例：兩批都有 r1）時改成「批次:代號」，原代號記在 src_id。"""
    return f'{ob}:{cid}' if sum(cid in (ids or []) for ids in include.values()) > 1 else cid


def load_batch(bid: str, root: Path = ROOT, units_by_hall: dict | None = None) -> dict:
    if bid.startswith('decide-') and not batch_path(bid, root).exists():
        h = load_hall(bid[len('decide-'):], root)
        return hall_batch(h, (units_by_hall or {}).get(h.key), root)
    b = yamlio.read(batch_path(bid, root), None)
    if b is None:
        raise FileNotFoundError(f'找不到批次 {bid}（batches/{bid}.yaml）')
    cards = list(b.get('cards', []))
    inc = b.get('include') or {}
    for ob, ids in inc.items():   # 從別批借卡（例：給內部裁決的頁面），判例與一致率記回原批
        src = {c['id']: c for c in yamlio.read(batch_path(ob, root), {}).get('cards', [])}
        cards += [dict(src[i], origin=ob, **({'id': page_id(ob, i, inc), 'src_id': i} if page_id(ob, i, inc) != i else {}))
                  for i in ids if i in src]
    for spec in b.get('decisions', []) or []:   # 夾帶決策卡：quantum/H2，或 {hall: quantum, pending: true}
        if isinstance(spec, str):
            hk, did = spec.split('/')
            only = [did]
        else:
            hk, only = spec['hall'], None
        h = load_hall(hk, root)
        cards += decision_cards(h, (units_by_hall or {}).get(hk), expert=None if isinstance(spec, str) else b.get('expert'),
                                only=only)
    notes = b.get('notes') or {}            # 加在卡上的補充（例：兩位模擬專家各自的答案），在 Agent 的建議底下另起一塊
    for i, c in enumerate(cards):
        if c['id'] in notes:
            cards[i] = dict(c, note=notes[c['id']], note_label=b.get('note_label', '補充'))
    b['cards'] = cards
    return b


# ---------- 作答頁 ----------

def _measured_seconds(root: Path) -> dict:
    p = root / 'data' / 'metrics' / 'human_time.jsonl'
    per: dict[str, list] = {}
    if p.exists():
        for l in p.read_text(encoding='utf-8').splitlines():
            r = json.loads(l) if l.strip() else {}
            if isinstance(r.get('seconds'), (int, float)) and r.get('kind') and tier_spec(_tier(r, root), root).get('time', True):
                kind = {'choice': 'choose'}.get(r['kind'], r['kind'])   # 舊的決策卡頁記成 choice
                per.setdefault(kind, []).append(r['seconds'] / max(1, r.get('n_items') or 1))
    return per


def estimate_seconds(cards: list[dict], root: Path = ROOT) -> int:
    """預估作答時間：量到真人時間後改用實測中位數，量到之前用 rules/calibration.yaml 的預設秒數。"""
    cfg = settings(root)
    measured = _measured_seconds(root)
    total = 0
    for c in cards:
        t = c['type']
        m = measured.get(t, [])
        per = statistics.median(m) if len(m) >= cfg.get('min_measured', 5) else cfg['types'][t]['seconds']
        total += per * (len(c.get('items', [])) if t in ('diff', 'sample') else 1)
    return int(total)


def _hall_note(cards: list[dict], root: Path) -> str:
    names = {k: load_hall(k, root).name for k in {c.get('hall') for c in cards} if k and k != 'both'}
    order = []
    for c in cards:
        k = c.get('hall') or ''
        if k not in order:
            order.append(k)
    parts = [f'{names.get(k, "兩館共用" if k == "both" else k)} {sum(1 for c in cards if (c.get("hall") or "") == k)} 張'
             for k in sorted(order, key=lambda k: -sum(1 for c in cards if (c.get('hall') or '') == k)) if k]
    return '、'.join(parts)


PAGE_KEYS = ('id', 'type', 'where', 'title', 'ctx', 'ask', 'ladder', 'unit', 'step', 'result', 'follow', 'follow_label',
             'A', 'B', 'Alab', 'Blab', 'rule', 'options', 'recommend', 'opts', 'note', 'note_label')


def page_data(b: dict, root: Path = ROOT) -> dict:
    cfg = settings(root)
    cards = b['cards']
    kind = 'calibration' if any(c['type'] in CALIB_TYPES for c in cards) else 'decision'
    intro = json.loads(json.dumps(cfg['intro'][kind]))
    intro.update(b.get('intro', {}))
    n = len(cards)
    secs = estimate_seconds(cards, root)
    minutes = max(5, math.ceil(secs / 300) * 5)
    for s in intro['steps']:
        s['s'] = s['s'].replace('{n}', str(n))
    types = []
    for t, spec in cfg['types'].items():
        k = sum(1 for c in cards if c['type'] == t)
        if k:
            types.append({'type': t, 'label': spec['label'], 'tag': spec['tag'],
                          'desc': (b.get('type_notes') or {}).get(t, spec['desc']), 'n': k})
    page_cards = []
    for c in cards:
        pc = {k: c[k] for k in PAGE_KEYS if k in c}
        a = c.get('agent') or {}
        pc['says'], pc['conf'] = a.get('says', ''), a.get('conf', '')
        if c.get('items'):
            pc['items'] = [{'s': it['s'], 'sg': it.get('sg', ''), **({'lab': it['lab']} if it.get('lab') else {})} for it in c['items']]
        page_cards.append(pc)
    call = b.get('call', '您')
    headline = b.get('headline') or (f'請您校準 {cfg.get("agent", "Agent")}的判準' if kind == 'calibration' else '請您裁決產線解不了的項目')
    return {
        'batch': b['id'], 'kind': kind, 'title': b.get('title', b['id']), 'headline': f'{headline}：{n} 張卡，約 {minutes} 分鐘',
        'kicker': 'NOUS FOUNDRY · 專家校準' if kind == 'calibration' else 'NOUS FOUNDRY · 專家決策',
        'byline': '｜'.join(x for x in (b.get('asker', ''), b.get('label', ''), str(b.get('date') or '')) if x),
        'call': call, 'intro': intro, 'privacy': cfg['intro']['privacy'], 'types': types, 'n': n, 'minutes': minutes,
        'hall_note': _hall_note(cards, root), 'storage_key': b.get('storage_key') or b['id'], 'agent': cfg.get('agent', 'Agent'),
        'cards': page_cards,
    }


def _search_meta(d: dict) -> str:
    kinds = '、'.join(t['label'] for t in d['types'])
    what = '專家校準卡' if d['kind'] == 'calibration' else '專家決策卡'
    return (f'NOUS Foundry 的{what}作答頁：先說明目的、請專家配合什麼、能達到什麼，再一張一張作答 {d["n"]} 張卡，'
            f'題型有{kinds}。每張卡附上 AI 的判斷，專家選答並可補一句理由，最後彙整全部回答。像手機上的測驗作答介面。')


def render(b: dict, root: Path = ROOT) -> str:
    d = page_data(b, root)
    env = Environment(loader=FileSystemLoader(root / 'templates'), autoescape=select_autoescape(['html', 'j2']))
    data = json.dumps(d, ensure_ascii=False).replace('<', '\\u003c')
    return env.get_template('expert.html.j2').render(d=d, data=data, search=_search_meta(d))


def build(b: dict, out_root: Path | None = None, root: Path = ROOT) -> Path | None:
    """產生作答頁與發布說明。沒有卡就不產生。"""
    if not b['cards']:
        return None
    out = (out_root or root / 'dist' / 'expert') / b['id']
    out.mkdir(parents=True, exist_ok=True)
    (out / 'index.html').write_text(render(b, root), encoding='utf-8')
    slug = b.get('artifact')
    cfg = settings(root)
    manifest = {'batch': b['id'], 'title': b.get('title', b['id']), 'icon': 'checklist', 'files': ['index.html'],
                'expert': b.get('expert', ''), 'slug': slug, 'url': artifact_url(slug), 'capabilities': cfg['capabilities'],
                'share': cfg.get('share', ''), 'collect': cfg.get('collect', ''),
                'next': ('republish：publish_files（slug 與 base_version 從 get_artifact 取）' if slug else
                         f'第一次發布：publish_files 建立 artifact → declare_capabilities 宣告 capabilities → foundry expert link {b["id"]} <slug>')}
    (out / 'publish.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding='utf-8')
    return out / 'index.html'


def link(bid: str, slug: str, root: Path = ROOT) -> Path:
    """把發布後的 slug 記回批次檔（或 hall.yaml 的 decide_artifact），之後重產更新同一個連結。只改那一行，保留註解。"""
    if bid.startswith('decide-') and not batch_path(bid, root).exists():
        p, key = root / 'halls' / bid[len('decide-'):] / 'hall.yaml', 'decide_artifact'
    else:
        p, key = batch_path(bid, root), 'artifact'
    text = p.read_text(encoding='utf-8')
    line = f'{key}: {slug}'
    if re.search(rf'^{key}:.*$', text, flags=re.M):
        text = re.sub(rf'^{key}:.*$', line, text, count=1, flags=re.M)
    else:
        m = re.search(r'^storage_key:.*$', text, flags=re.M) or re.search(r'^id:.*$', text, flags=re.M)
        text = (text[:m.end()] + '\n' + line + text[m.end():]) if m else text.rstrip('\n') + '\n' + line + '\n'
    p.write_text(text, encoding='utf-8')
    return p


# ---------- 回覆 ----------

def parse_reply(text: str) -> list[dict]:
    """接受：資料庫文件 {ans, sec, ...}、db_get／db_list 的列 {id, data}、一行一筆的 JSONL、或「複製全部回答」的文字。"""
    if MARK in text:
        return [json.loads(text.split(MARK, 1)[1].strip().splitlines()[0])]

    def norm(o):
        if isinstance(o, dict) and 'data' in o and isinstance(o['data'], dict):
            return dict(o['data'], uid=str(o.get('id', '')).split('/')[-1])
        return o
    try:
        o = json.loads(text)
        rows = o if isinstance(o, list) else [o]
    except json.JSONDecodeError:
        rows = [json.loads(l) for l in text.splitlines() if l.strip().startswith('{')]
    return [r for r in map(norm, rows) if isinstance(r, dict) and 'ans' in r]


def thr_result(c: dict, a: dict) -> dict | None:
    steps = (a or {}).get('steps') or []
    if not steps:
        return None
    L = c['ladder']
    lo, hi = -1, len(L)
    for st in steps:
        if st.get('yes'):
            lo = max(lo, st['k'])
        else:
            hi = min(hi, st['k'])
    done = hi - lo == 1
    if not done:
        value = None
    elif hi >= len(L):
        value = L[-1]
    elif lo < 0:
        value = 1          # 不放大：超出參考範圍就送專家
    else:
        value = L[lo]
    return {'lo': lo, 'hi': hi, 'done': done, 'value': value}


def thr_text(c: dict, a: dict) -> str:
    r = thr_result(c, a)
    res = c.get('result') or {}
    if not r or not r['done']:
        return res.get('unfinished', '還沒找到門檻。')
    L = c['ladder']
    if r['hi'] >= len(L):
        return res.get('all', '{max} 以內都可以。').replace('{max}', f'{L[-1]:g}')
    if r['lo'] < 0:
        return res.get('none', '都不行。')
    return res.get('some', '最多 {x}。').replace('{x}', f'{L[r["lo"]]:g}')


def answer_of(c: dict, a: dict, cards: dict) -> dict:
    """把頁面存的原始作答轉成可比對的答案。"""
    t = c['type']
    a = a or {}
    if t == 'thr':
        r = thr_result(c, a)
        return {'value': r['value'] if r else None, 'text': thr_text(c, a), 'follow': a.get('f'), 'done': bool(r and r['done'])}
    if t == 'rule':
        txt = c['rule']
        for m in re.finditer(r'\{thr:(\w+)\}', txt):
            src = cards.get(m.group(1))
            txt = txt.replace(m.group(0), thr_text(src, None if src is None else (cards['_ans'].get(src['id']) or {})) if src else '')
        return {'value': a.get('v'), 'rule': txt}
    if t in ('diff', 'sample'):
        v = a.get('v') or {}
        keys = [it.get('key', str(k)) for k, it in enumerate(c['items'])]
        return {'value': {keys[k]: v.get(str(k)) for k in range(len(keys))}}
    return {'value': a.get('v')}


def _done(c: dict, ans: dict) -> bool:
    if c['type'] == 'thr':
        return ans['done'] and (not c.get('follow') or bool(ans['follow']))
    if c['type'] in ('diff', 'sample'):
        return all(ans['value'].values())
    return bool(ans['value'])


def _page_file(page: str, root: Path) -> Path | None:
    p = (load_config(root).get('pages') or {}).get(page)
    return root / p['file'] if p else None


def _propose(c: dict, edits: list[dict], why: str, source: str, root: Path, report: dict, tier: str = 'expert') -> None:
    hall = c.get('hall')
    have = {(ch.data.get('source'), e['old'], e['new']) for ch in changes.load_all(hall, root) for e in ch.data.get('edits') or []}
    for e in edits:
        src = f'{source}@{e["page"]}'
        if (src, e['old'], e['new']) in have:              # 同一張卡、同一個改法才算重複；改法不同（例：外部專家選了別的）要另外處理
            report['changes'].append(f'{src}（已有變更單）')
            continue
        pf = _page_file(e['page'], root)
        n = pf.read_text(encoding='utf-8').count(e['old']) if pf and pf.exists() else -1
        if n != 1:
            report['problems'].append(f'{src}：原文在頁面原始碼出現 {n} 次（要剛好 1 次），沒開變更單')
            continue
        ch = changes.propose(hall, e['page'], [{'old': e['old'], 'new': e['new']}], why, source=src, root=root,
                             tier='' if tier == 'expert' else tier)
        report['changes'].append(ch.id)


REVIEWED_TIER = re.compile(r'^  reviewed:.*tier: (sim|internal)', re.M)


def _reverify(c: dict, root: Path, report: dict) -> None:
    for spec in c.get('covers', []):
        hk, path = spec.split(':', 1)
        if hk not in report['_halls']:
            report['_halls'][hk] = load_hall(hk, root)
        h = report['_halls'][hk]
        # 路徑裡的 [0] 是字面上的方括號，不能交給 fnmatch；有 * 才用萬用字元比對
        report['reverify'].update(s.uid for s in h.segments if s.path == path or s.path[len(path):len(path) + 1] in ('.', '[', '@')
                                  and s.path.startswith(path) or ('*' in path and covers(path, s.path)))


def import_answers(b: dict, doc: dict, by: str, at: str = '', root: Path = ROOT, tier: str | None = None,
                   apply: bool = True, record: bool = True, timed: bool = True) -> dict:
    """把一個人的回覆寫回 Git。重複匯入同一個人的同一批不會重複開變更單、不會重複記時間。

    tier：sim 模擬專家／internal 內部／expert 外部專家（預設依 by 判斷）。不是外部專家的回答都是「暫定」：
    判例標暫定、規則標 provisional、決定與變更單記下層級，而且不蓋掉外部專家已經給的結論。
    apply=False：只記一致率與回覆原文，不寫判例、規則、決定、變更單（模擬專家 A、B 各自的答案）。
    record=False：不記一致率（A、B 已經各記一次，三方一致的套用不重複算）。
    timed=False：不記作答時間（代答的不是真人，例如 Claude 代內部裁決）。
    借來的卡（origin）把判例與一致率記回原批。
    """
    at = (at or dt.date.today().isoformat())[:10]
    tier = tier or tier_of(by, root)
    spec = tier_spec(tier, root)
    if not timed:
        spec = dict(spec, time=False)
    official = tier == 'expert'
    who = f'{TIER_WORD.get(tier, "專家")}（{by}）'
    raw = doc.get('ans') or {}
    secs = (doc.get('sec') or {}) if spec.get('time', True) else {}
    cards = {c['id']: c for c in b['cards']}
    cards['_ans'] = raw
    report = {'batch': b['id'], 'by': by, 'tier': tier, 'answered': [], 'unanswered': [], 'unsure': [], 'precedents': [],
              'rules': [], 'teaching': [], 'changes': [], 'decided': [], 'kept': [], 'problems': [], 'reverify': set(), 'rows': [],
              '_halls': {}}
    precedents = {p['id']: p for p in yamlio.read(root / 'rules' / 'precedents.yaml', []) or []}
    calibrated = yamlio.read(root / 'rules' / 'calibrated.yaml', {}) or {}
    decision_replies: dict[str, list] = {}

    def origin(c):
        return c.get('origin') or b['id']

    def row(c, expert, pred=None, item=None):
        if not record:
            return
        agree = None if pred is None or expert in (None, UNSURE) else (expert == pred)
        report['rows'].append({'batch': origin(c), 'card': c.get('src_id', c['id']), 'item': item, 'type': c['type'], 'hall': c.get('hall', ''),
                               'category': c.get('category', ''), 'rule_kind': c.get('rule_kind', ''), 'agent': pred,
                               'expert': expert, 'agree': agree, 'unsure': expert == UNSURE, 'by': by, 'tier': tier, 'at': at})

    def precedent(c, answer, item=None, text=''):
        if not apply:
            return
        pid = f'P-{origin(c)}-{c.get("src_id", c["id"])}' + (f'-{item}' if item is not None else '')
        old = precedents.get(pid)
        if old and not official and _tier(old, root) == 'expert':
            report['kept'].append(pid)            # 外部專家答過的，暫定的不蓋過去
            return
        precedents[pid] = {'id': pid, 'batch': origin(c), 'card': c.get('src_id', c['id']), 'hall': c.get('hall', ''), 'category': c.get('category', ''),
                           'rule_kind': c.get('rule_kind', ''), 'question': text or c.get('title', ''), 'answer': answer,
                           'reason': (raw.get(c['id']) or {}).get('r', ''), 'by': by, 'tier': tier,
                           'status': '確認' if official else '暫定', 'at': at, 'covers': c.get('covers', [])}
        report['precedents'].append(pid)

    def rule_open(name):
        """這條規則能不能由這次的回答寫：外部專家寫過的，暫定的回答不動它。"""
        r = calibrated.get(name) or {}
        if r and not official and _tier(r, root) == 'expert' and r.get('by'):
            report['kept'].append(name)
            return False
        return True

    def propose(c, edits, why, source):
        if apply:
            _propose(c, edits, why, source, root, report, tier)
            _reverify(c, root, report)

    for cid, c in list(cards.items()):
        if cid == '_ans':
            continue
        ans = answer_of(c, raw.get(cid), cards)
        if not raw.get(cid) or not _done(c, ans):
            report['unanswered'].append(cid)
            continue
        report['answered'].append(cid)
        t, v = c['type'], ans['value']
        pred = (c.get('agent') or {}).get('pred')
        reason = (raw.get(cid) or {}).get('r', '')
        ob = origin(c)
        if c.get('graph') or c.get('graph_rule') or 'graph_nodes' in c:      # 知識圖譜的卡：寫回節點、規則庫或圖譜決定
            unsure = v in ('?', UNSURE)
            row(c, UNSURE if unsure else v, pred if t == 'rule' else (c.get('recommend') or None))
            if unsure:
                report['unsure'].append(cid)
            elif apply:
                from . import graph
                report['decided'].append(graph.decide(c['hall'], ob, dict(c, id=c.get('src_id', cid)), v, reason, by, tier, root, at))
            continue
        if t == 'tri':
            row(c, v, pred)
            precedent(c, v)
            if v == UNSURE:
                report['unsure'].append(cid)
            if apply and c.get('teaching'):
                hk, tid = c['teaching'].split('/')
                p = root / 'halls' / hk / 'teaching.yaml'
                text = p.read_text(encoding='utf-8')
                verdict = {'可以': '合理', '要改': '要改', UNSURE: '不確定，要另外找人'}[v]
                stamp = f'  reviewed: {{by: {by}, date: {at}, verdict: {verdict}, from: {ob}/{cid}' + \
                    ('' if official else f', tier: {tier}') + '}'
                block = re.search(rf'^- id: {tid}\n(?:  .*\n?)*', text, flags=re.M)
                if block and not official and re.search(r'^  reviewed:', block.group(0), re.M) \
                        and not REVIEWED_TIER.search(block.group(0)):
                    report['kept'].append(f'{hk}/{tid}')
                elif block:
                    body = re.sub(r'^  reviewed:.*\n?', '', block.group(0), flags=re.M).rstrip('\n') + '\n' + stamp + '\n'
                    p.write_text(text[:block.start()] + body + text[block.end():], encoding='utf-8')
                    report['teaching'].append(f'{hk}/{tid}：{verdict}')
            if v == '要改':
                propose(c, (c.get('change') or {}).get('要改', []), f'{who}判準卡 {ob}/{cid}：{reason or "要改"}', f'expert:{ob}/{cid}')
        elif t == 'pair':
            row(c, v, pred)
            precedent(c, v)
            if (c.get('change') or {}).get(v):
                propose(c, c['change'][v], f'{who}判準卡 {ob}/{cid}：選「{c.get(v + "lab", v)}」', f'expert:{ob}/{cid}')
        elif t == 'thr':
            row(c, ans['follow'], pred)
            precedent(c, f'{ans["text"]}｜{c.get("follow_label", "追問")}：{ans["follow"]}')
            if ans['follow'] == UNSURE:
                report['unsure'].append(cid)
            if apply and c.get('yields') and rule_open(c['yields']):
                r = calibrated.setdefault(c['yields'], {})
                r.update({'value': ans['value'], 'text': ans['text'], 'with_reason': ans['follow'], 'from': f'{ob}/{cid}',
                          'by': by, 'tier': tier, 'at': at, 'rule_kind': c.get('rule_kind', ''),
                          'status': r.get('status', 'proposed') if official else 'provisional'})
                report['rules'].append(f'{c["yields"]}：門檻 {ans["value"]}，寫明理由時 {ans["follow"]}' + ('' if official else '（暫定）'))
        elif t == 'rule':
            row(c, v, pred)
            precedent(c, v, text=ans['rule'])
            if apply and c.get('yields') and rule_open(c['yields']):
                r = calibrated.setdefault(c['yields'], {})
                r.update({'rule': ans['rule'], 'status': ('confirmed' if v == '對' else 'revise') if official else 'provisional', 'tier': tier})
                r.setdefault('by', by)
                if v == '對':                                  # 確認的是卡上的條文：先前要改的紀錄與暫定改寫一起拿掉
                    r.update({'confirmed_by': by, 'confirmed_at': at, 'confirm_from': f'{ob}/{cid}'})
                    for k in ('revise', 'revise_by', 'revise_at', 'revise_from', 'rule_before', 'reason_needs_check'):
                        r.pop(k, None)
                else:                                         # 要改不是確認：記成要改，不留「確認」的欄位
                    r.update({'revise': reason, 'revise_by': by, 'revise_at': at, 'revise_from': f'{ob}/{cid}'})
                    for k in ('confirmed_by', 'confirmed_at', 'confirm_from'):
                        r.pop(k, None)
                report['rules'].append(f'{c["yields"]}：{"確認" if v == "對" else "要改：" + reason}' + ('' if official else '（暫定）'))
        elif t == 'diff':
            for k, it in enumerate(c['items']):
                ev = v.get(str(k)) if str(k) in v else v.get(k)
                row(c, ev, it.get('pred'), item=k)
                precedent(c, ev, item=k, text=it['s'])
                if ev in ('要改', 'no'):
                    sub = dict(c, covers=it.get('covers', c.get('covers', [])))
                    propose(sub, it.get('change', []), f'{who}判準卡 {ob}/{cid} 第 {k + 1} 句：{reason or "要改"}', f'expert:{ob}/{cid}#{k + 1}')
        elif t in DECIDE_TYPES:
            hk, did = c['ref'].split('/')
            if t == 'choose':
                if v == '?':
                    report['unsure'].append(cid)
                    row(c, UNSURE, c.get('recommend') or None)
                    continue
                row(c, v, c.get('recommend') or None)
                r = {'id': did, 'choice': v}
            else:
                picks = {k: x for k, x in v.items()}
                row(c, json.dumps(picks, ensure_ascii=False))
                r = {'id': did, 'picks': picks}
            r.update({'by': by, 'at': at, 'seconds': secs.get(cid), 'note': reason, 'tier': tier, 'time': spec.get('time', True)})
            if apply:
                decision_replies.setdefault(hk, []).append(r)
        # 判準卡答到某個答案時，順便結掉決策卡
        for res in c.get('resolves', []) if apply else []:
            field, want = next(iter(res['when'].items()))
            got = ans.get(field) if field in ans else ans.get('value')
            if got == want:
                hk, did = res['decision'].split('/')
                decision_replies.setdefault(hk, []).append({'id': did, 'choice': str(res['choice']), 'by': by, 'at': at,
                                                            'seconds': None, 'note': res.get('note', f'{ob}/{cid}'),
                                                            'tier': tier, 'time': False})

    for hk, replies in decision_replies.items():
        h = report['_halls'].get(hk) or load_hall(hk, root)
        r = decide.import_reply(h, {'hall': hk, 'replies': replies}, root)
        report['decided'] += [f'{hk}/{x}' for x in r['decided']]
        report['reverify'].update(r['reverify'])
        # 決策卡寫了「選這個就改這段」（例如獨立重查的建議改寫）：開變更單
        by_id = {d['id']: d for d in yamlio.read(h.root / 'decisions.yaml', []) or []}
        for did in r['decided']:
            d = by_id.get(did, {})
            edits = (d.get('change') or {}).get(str((d.get('decided') or {}).get('choice', '')))
            if edits:
                _propose({'hall': hk}, edits, f'{who}決策卡 {hk}/{did}：{d.get("title", "")}', f'decision:{hk}/{did}',
                         root, report, tier)

    # 寫檔：判例庫、校準規則、一致率、真人時間、回覆原文
    if apply:
        yamlio.write(root / 'rules' / 'precedents.yaml', sorted(precedents.values(), key=lambda p: p['id']))
        if calibrated:
            yamlio.write(root / 'rules' / 'calibrated.yaml', calibrated)
    mdir = root / 'data' / 'metrics'
    mdir.mkdir(parents=True, exist_ok=True)
    if record:
        _replace_rows(mdir / 'calibration.jsonl', report['rows'], by, ('batch', 'card', 'item'))
    # 決策卡的秒數由 decide.import_reply 記，這裡只記判準卡；模擬專家不記
    if spec.get('time', True):
        times = [{'hall': c.get('hall', ''), 'id': f'{origin(c)}/{cid}', 'batch': origin(c), 'kind': c['type'],
                  'n_items': len(c.get('items', [])) or 1, 'seconds': secs.get(cid), 'by': by, 'tier': tier, 'at': at}
                 for cid, c in cards.items() if cid != '_ans' and cid in report['answered'] and c['type'] not in DECIDE_TYPES
                 and isinstance(secs.get(cid), (int, float))]                                # 沒量到秒數的不記
        _replace_rows(mdir / 'human_time.jsonl', times, by, ('id',))
    ap = _answers_path(b['id'], root)
    log = [x for x in (yamlio.read(ap, []) or []) if x.get('by') != by]
    log.append({'by': by, 'tier': tier, 'at': at, 'uid': doc.get('uid', ''), 'ans': raw, 'sec': secs,
                'summary': {k: report[k] for k in ('answered', 'unanswered', 'unsure', 'rules', 'teaching', 'changes', 'decided')}})
    yamlio.write(ap, log)
    report['reverify'] = sorted(report['reverify'])
    report.pop('_halls')
    return report


def _replace_rows(p: Path, rows: list[dict], by: str, keys: tuple) -> None:
    """同一個人重匯入時，先拿掉同一張卡（同一句）的舊列再寫新的；別人的列、舊格式的列原樣保留。"""
    old = [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()] if p.exists() else []
    new = {tuple(r.get(k) for k in keys) for r in rows}
    keep = [r for r in old if not (r.get('by') == by and tuple(r.get(k) for k in keys) in new)]
    p.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in keep + rows), encoding='utf-8')


# ---------- 一致率與放權 ----------

def _rows(root: Path) -> list[dict]:
    p = root / 'data' / 'metrics' / 'calibration.jsonl'
    rows = [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()] if p.exists() else []
    for r in rows:
        r['tier'] = _tier(r, root)
    return rows


def _rate(pairs: list[bool]) -> dict:
    return {'n': len(pairs), 'agree': (sum(pairs) / len(pairs)) if pairs else None}


def stats(root: Path = ROOT) -> dict:
    """放權只看外部專家；模擬專家與內部另列：和 Agent 一致多少、和外部專家一致多少（MVP 後才有）。"""
    cfg = settings(root)
    rows = _rows(root)
    official = [r for r in rows if tier_spec(r['tier'], root).get('release', r['tier'] == 'expert')]
    others = [r for r in rows if r not in official]
    times = _measured_seconds(root)
    out = {'categories': {}, 'seconds': {t: {'n': len(v), 'median': statistics.median(v)} for t, v in times.items() if v},
           'others': {}}
    key = lambda r: (r['batch'], r['card'], r.get('item'))
    for cat, pol in (cfg.get('categories') or {}).items():
        rs = [r for r in official if r.get('category') == cat]
        batches = []
        for bid in dict.fromkeys(r['batch'] for r in rs):
            br = [r for r in rs if r['batch'] == bid and r['agree'] is not None]
            batches.append({'batch': bid, 'n': len(br), 'agree': (sum(r['agree'] for r in br) / len(br)) if br else None,
                            'unsure': sum(1 for r in rs if r['batch'] == bid and r['unsure'])})
        judged = [r for r in rs if r['agree'] is not None]
        if pol.get('auto_release') is False:
            state = f'不放權：{pol["release"]}'
        else:
            need = pol.get('rounds', 2)
            last = batches[-need:]
            ok = len(last) == need and all(x['n'] >= pol.get('min_n', 3) and (x['agree'] or 0) >= pol.get('agree', 0.9) for x in last)
            state = ('可改抽查' + ('（還要故意放錯測試）' if pol.get('needs_seeded_errors') else '')) if ok else \
                f'繼續送卡：要連續 {need} 批一致率 ≥ {pol.get("agree", 0.9):.0%}'
        out['categories'][cat] = {'n': len(judged), 'agree': (sum(r['agree'] for r in judged) / len(judged)) if judged else None,
                                  'unsure': sum(1 for r in rs if r['unsure']), 'batches': batches, 'release': pol.get('release', ''),
                                  'state': state}
        # 模擬專家與內部：不算放權，只看準不準
        exp = {key(r): r['expert'] for r in rs if r['expert'] not in (None, UNSURE)}
        for by in dict.fromkeys(r['by'] for r in others if r.get('category') == cat):
            mine = [r for r in others if r.get('category') == cat and r['by'] == by]
            o = out['others'].setdefault(by, {'tier': mine[0]['tier'], 'categories': {}})
            o['categories'][cat] = {'answered': len(mine), 'unsure': sum(1 for r in mine if r['unsure']),
                                    'vs_agent': _rate([r['agree'] for r in mine if r['agree'] is not None]),
                                    'vs_expert': _rate([r['expert'] == exp[key(r)] for r in mine
                                                        if key(r) in exp and r['expert'] not in (None, UNSURE)])}
    return out


# ---------- 暫定的結論：MVP 時交外部專家複核 ----------

def provisional(root: Path = ROOT) -> dict:
    """模擬與內部留下的暫定結論：判例、規則、決策卡、變更單。"""
    from .model import all_halls
    pre = [p for p in yamlio.read(root / 'rules' / 'precedents.yaml', []) or [] if p.get('status') == '暫定']
    rules = {k: r for k, r in (yamlio.read(root / 'rules' / 'calibrated.yaml', {}) or {}).items() if r.get('status') == 'provisional'}
    dec, chg = [], []
    for h in all_halls(root):
        dec += [f'{h.key}/{d["id"]}' for d in h.decisions
                if d.get('status') == 'decided' and _tier(d.get('decided') or {}, root) != 'expert']
        chg += [c.id for c in changes.load_all(h.key, root) if c.data.get('tier')]
    return {'precedents': [p['id'] for p in pre], 'rules': sorted(rules), 'decisions': dec, 'changes': chg}


def reopen(root: Path = ROOT) -> list[str]:
    """MVP：把模擬與內部決定的決策卡放回待決定，原本的決定收在 provisional，外部專家看不到、盲答後再比對。"""
    from .model import all_halls
    out = []
    for h in all_halls(root):
        path = h.root / 'decisions.yaml'
        ds = yamlio.read(path, []) or []
        hit = []
        for d in ds:
            if d.get('status') == 'decided' and _tier(d.get('decided') or {}, root) != 'expert':
                d['provisional'] = d.pop('decided')
                d['status'] = 'pending'
                out.append(f'{h.key}/{d["id"]}')
                hit.append(d['id'])
        decide.save(path, ds, hit)
    return out
