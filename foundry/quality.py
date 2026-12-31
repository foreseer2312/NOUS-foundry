"""學習品質（rules/learning_quality.yaml）：程式先擋、A3 逐單元審查、疑問累積就開精進單給 A2、A6。

三層：
- check：程式判得出的（提點洩答、示範沒換數字、驗收沿用情境數字、題目沒說明、正解特別長、長句、負面詞、沒先猜、預估時間）
- review：A3 逐單元審查要判斷的（迷思、誘答、條件給足、互動是不是在想……），只回不合格與疑問
- refine：A3 的疑問（不確定、標準沒涵蓋、標準衝突、例外合理）累積到門檻，開精進單給該層的主責（A2、A6）

標準是「假設」成熟度時，結果只開建議、不擋發布。
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path

from . import quality_v5, yamlio
from .model import ROOT, Hall, load_rules
from .text import numbers

QDIR = 'quality'


@dataclass
class QFinding:
    criterion: str
    level: str          # 擋／改／建議
    hall: str
    where: str          # 頁面:路徑
    msg: str
    by: str = '程式'
    suggest: str = ''


def standard(root: Path = ROOT) -> dict:
    return load_rules('learning_quality', root)


def criteria(std: dict) -> dict[str, dict]:
    return {c['id']: c for c in std.get('criteria', [])}


# ---------- 單元結構 ----------
def ignored(std: dict) -> set[str]:
    """已決定不處理的標準（refine.ignore）：程式不報、不送 A3、疑問不開精進單。"""
    return set(std.get('refine', {}).get('ignore') or [])


def gap_mode(seg: dict, unit: str) -> str | None:
    """缺口型開場的預測怎麼作答：填數字、寫一句話、選擇。沒有缺口預測回 None。"""
    pre = f'{unit}.gap.try.'
    keys = [p[len(pre):] for p in seg if p.startswith(pre)]
    if not keys:
        return None
    if any(re.match(r'(opts|o)(\[|\.|$)', k) for k in keys):
        return '選擇'
    if 'unit' in keys:
        return f'填數字（單位 {seg[pre + "unit"]}）'
    if 'ph' in keys:
        return '寫一句話'
    return '看不出作答方式'


def profile(unit: str, page: str = '') -> str:
    """單元的型態：每日一猜（daily）是單題、先猜再看為什麼；V5 的案子（case）和工作站（station）；其餘是職業案例單元（unit）。"""
    if unit == 'daily':
        return 'daily'
    if re.match(r'[sc]\d', unit):
        return 'case'
    return quality_v5.PAGES.get(page, 'unit') if unit.startswith('u') else 'unit'


def applies(c: dict, prof: str) -> bool:
    """標準適用哪些型態（applies），沒寫就兩種都適用。"""
    return prof in c.get('applies', ['unit', 'daily'])


def block_of(path: str) -> str:
    """u3.see[0].gaps[0].hint.s → see；g3.title → g（每日一猜）。"""
    p = re.sub(r'@v\d+$', '', path)
    if re.match(r'g\d+', p):
        return 'g'
    head = p.split('.')[1] if '.' in p else p
    return re.sub(r'\[\d+\]$', '', head)


def _pages(h: Hall, std: dict) -> list[str]:
    have = {s.page for s in h.segments}
    return [p for p in std.get('pages', []) if p in have]


def units(h: Hall, std: dict) -> dict[tuple[str, str], list]:
    """(頁面, 單元) → 片段（依原始順序）。每日一猜整頁算一個單元 daily。"""
    out: dict[tuple[str, str], list] = defaultdict(list)
    pages = set(_pages(h, std))
    for s in h.segments:
        if s.page in pages and '@v' not in s.path:
            u = _unit_key(h, s.page, s.path, s.unit)
            if u:
                out[(s.page, u)].append(s)
    return dict(out)


def _unit_key(h: Hall, page: str, path: str, unit: str) -> str:
    if page in quality_v5.PAGES:
        return quality_v5.unit_of(page, path, h.root.parent.parent)
    return 'daily' if block_of(path) == 'g' else unit


def _items(h: Hall, page: str, unit: str) -> list:
    return [i for i in h.items if i.page == page and '@v' not in i.path and _unit_key(h, page, i.path, i.unit) == unit]


def _sig(text: str) -> set[float]:
    """拿來比對的數字：去掉年份與 12 以下的整數（太常見）。"""
    out = set()
    for n in numbers(text):
        v = n.value
        if float(v).is_integer() and (abs(v) <= 12 or 1600 <= v <= 2100):
            continue
        out.add(round(float(v), 12))
    return out


def _same(a: float, b: float, rel: float = 0.01) -> bool:
    return a != 0 and abs(a - b) <= rel * max(abs(a), abs(b))


MAIN_BLOCKS = ('start', 'gap', 'guess', 'see', 'num', 'dec', 'fix', 'close')


def _results(text: str) -> list[float]:
    """算式的結果：= ≈ → 後面（隔幾個字）的第一個數。"""
    out = []
    for m in re.finditer(r'[=≈→]', text):
        tail = re.split(r'[，。；;]|,(?!\d{3})', text[m.end():], maxsplit=1)[0]   # 1,024 的逗號是千分位，不是斷句
        ns = numbers(tail)
        if ns:
            out.append(float(ns[0].value))
    return out


def _ans_key(i):
    a = i.answer
    if i.options and isinstance(a, int) and not isinstance(a, bool) and 0 <= a < len(i.options):
        t = str(i.options[a]).strip('。 ')
        return ('text', t) if len(t) >= 6 else None
    if isinstance(a, (int, float)) and not isinstance(a, bool):
        v = float(a)
        return None if (v.is_integer() and abs(v) <= 12) else ('num', v)
    return None


def _ans_same(a, b) -> bool:
    return a[0] == b[0] and (a[1] == b[1] if a[0] == 'text' else _same(a[1], b[1]))


def _ans_show(k) -> str:
    return k[1][:20] if k[0] == 'text' else f'{k[1]:.4g}'


def _hint(seg: dict, path: str, k: str) -> str:
    return seg.get(f'{path}.hint.{k}', '')


# ---------- 程式檢查 ----------
def check(h: Hall, std: dict | None = None, root: Path = ROOT) -> tuple[list[QFinding], list[dict]]:
    """回傳（問題, 疑問）。疑問目前只有「標準沒涵蓋」：遇到標準沒列的區塊。"""
    std = std or standard(root)
    crit = criteria(std)
    known = set(std.get('blocks', {}))
    words = (crit.get('LQ-V1') or {}).get('words', {})
    timing = std.get('timing', {})
    long_chars = std.get('long_sentence_chars', 90)
    out: list[QFinding] = []
    doubts: list[dict] = []

    prof = 'unit'

    skip = ignored(std)

    def F(cid, where, msg, level=None):
        if cid in skip or (cid in crit and not applies(crit[cid], prof)):
            return
        out.append(QFinding(cid, level or crit.get(cid, {}).get('level', '建議'), h.key, where, msg))

    for (page, unit), segs in units(h, std).items():
        prof = profile(unit, page)
        v5 = page in quality_v5.PAGES
        seg = {s.path: s.text for s in segs}
        items = _items(h, page, unit)
        blocks = {block_of(s.path) for s in segs}
        for b in sorted(blocks - known if not v5 else ()):          # V5 的版型不分區塊
            doubts.append({'criterion': None, 'kind': '標準沒涵蓋', 'where': f'{page}:{unit}.{b}', 'by': '程式',
                           'note': f'區塊「{b}」不在標準的區塊清單裡：它的學習用途是什麼、要套哪些標準？'})
        if prof == 'unit':
            # LQ-I5 缺口預測用填充或簡答
            mode = gap_mode(seg, unit)
            if mode in ('選擇', '看不出作答方式'):
                F('LQ-I5', f'{page}:{unit}.gap.try', f'缺口預測的作答方式是「{mode}」；要讓學生自己填數字或寫一句話')
            # LQ-U6 驗收題的答案和主線題一樣：記住答案就能過
            main_ans = [(i, _ans_key(i)) for i in items if block_of(i.path) in MAIN_BLOCKS]
            for i in items:
                if block_of(i.path) != 'proof':
                    continue
                k = _ans_key(i)
                twin = next((m for m, mk in main_ans if k and mk and _ans_same(k, mk)), None)
                if twin:
                    F('LQ-U6', i.uid, f'驗收題的答案（{_ans_show(k)}）和主線的 {twin.path} 一樣，記住答案就能過')
            # LQ-U7 預估時間（主線）
            secs = timing.get('seconds', {})
            main = [t for p, t in seg.items() if block_of(p) in ('start', 'case', 'gap', 'targets', 'guess', 'see', 'num',
                                                                   'dec', 'fix', 'close', 'summary')]
            n_items = [i for i in items if block_of(i.path) in ('start', 'guess', 'gap', 'see', 'num', 'dec')]
            minutes = (sum(len(t) for t in main) / timing.get('reading_chars_per_min', 400)
                       + sum(secs.get(i.type or block_of(i.path), 30) for i in n_items) / 60)
            if minutes > timing.get('main_line_minutes', 10):
                F('LQ-U7', f'{page}:{unit}', f'主線預估約 {minutes:.0f} 分鐘（{len(n_items)} 題、{sum(len(t) for t in main):,} 字），超過 '
                  f'{timing.get("main_line_minutes", 10)} 分鐘')
        # LQ-T2 長句
        longs = [(p, x) for p, t in seg.items() if '.hint.' not in p and not p.endswith('.after')
                 and re.search(r'[，、。；：]', t)   # 沒有標點的多半是攤平的表格，不是句子
                 for x in re.split(r'(?<=[。！？；])', t) if len(x.strip()) > long_chars]
        if longs:
            F('LQ-T2', f'{page}:{longs[0][0]}', f'{len(longs)} 句超過 {long_chars} 字，例如：{longs[0][1].strip()[:50]}…')
        # LQ-V1 負面詞
        for lv, ws in words.items():
            for p, t in seg.items():
                hit = [w for w in ws if w in t]
                if hit:
                    F('LQ-V1', f'{page}:{p}', f'用了「{"、".join(hit)}」：{t[:50]}', level=lv)
        # 題目
        for i in items:
            where = i.uid
            is_choice = bool(i.options) and isinstance(i.answer, int) and not isinstance(i.answer, bool) \
                and 0 <= i.answer < len(i.options)
            # LQ-Q6 說明（v0.3：進階延伸的逐步題也要有）
            if i.type and not (i.why or '').strip():
                F('LQ-Q6', where, '這題沒有說明')
            if is_choice:
                right = str(i.options[i.answer])
                lens = sorted((len(str(o)) for o in i.options), reverse=True)
                # LQ-Q4 正解特別長；題幹洩題
                if len(right) == lens[0] and len(lens) > 1 and lens[1] and len(right) >= 1.5 * lens[1] and len(right) >= 8:
                    F('LQ-Q4', where, f'正解（{len(right)} 字）比其他選項長很多（次長 {lens[1]} 字）')
                core = right.strip('。 ')
                rest = [str(o).strip('。 ') for k, o in enumerate(i.options) if k != i.answer]
                # v0.5：別的選項也列在題幹裡（甲、乙、丙並列），就沒有指出哪個對
                if len(core) >= 4 and core in i.stem and not any(core in o or o in i.stem for o in rest):
                    F('LQ-Q4', where, f'題幹裡就有正解「{core[:20]}」')
            # LQ-H1 提點洩答；LQ-H2 示範沒換數字
            hints = {f'hints[{n}]': seg.get(f'{i.path}.hints[{n}]', '') for n in range(3)} if v5 else {k: _hint(seg, i.path, k) for k in 'sdw'}
            stem_nums = _sig(i.stem)
            if isinstance(i.answer, (int, float)) and not isinstance(i.answer, bool) and not is_choice:
                ans = float(i.answer)
                for k, t in hints.items():
                    if t and any(_same(ans, v) for v in _results(t)) and not any(_same(ans, n) for n in stem_nums):
                        F('LQ-H1', f'{where}.{k}' if v5 else f'{where}.hint.{k}', f'提點「{t[:40]}」算出來的就是這題的答案 {ans:.4g}')
            elif is_choice:
                core = str(i.options[i.answer]).strip('。 ')
                for k, t in hints.items():
                    if t and len(core) >= 4 and core in t and core not in i.stem:
                        F('LQ-H1', f'{where}.{k}' if v5 else f'{where}.hint.{k}', f'提點直接寫出正解「{core[:20]}」')
            d = hints.get('d', '')
            if d and stem_nums and stem_nums <= _sig(d) and not d.startswith('例'):
                F('LQ-H2', f'{where}.hint.d', f'「看示範」用的是題目同一組數字：{d[:40]}')
            elif d and not d.startswith('例'):
                # 示範直接接著這題的中間結果算（說明裡「= 16.8」，示範從 16.8 開始）：等於替他算完前半段
                mid = [v for v in _results(i.why or '') if not any(_same(v, n) for n in stem_nums)]
                hit = next((v for v in mid if any(_same(v, x) for x in _sig(d))), None)
                if hit is not None:
                    F('LQ-H2', f'{where}.hint.d', f'「看示範」用的是這題算到一半的結果 {hit:g}：{d[:40]}')
    # LQ-Q2 盲答（獨立重查的結果，有才看）
    out += _blind_findings(h, root)
    return out, doubts


def _blind_findings(h: Hall, root: Path) -> list[QFinding]:
    files = sorted((root / 'recheck' / h.key).glob('*-gemini.jsonl')) if (root / 'recheck' / h.key).exists() else []
    files = [f for f in files if re.fullmatch(r'\d{4}-\d{2}-\d{2}-gemini\.jsonl', f.name)]
    if not files:
        return []
    out = []
    for r in (json.loads(l) for l in files[-1].read_text(encoding='utf-8').splitlines() if l.strip()):
        resp = r.get('response') or {}
        if r.get('kind') == 'blind' and resp:
            if resp.get('answer') != r.get('answer_key') or resp.get('ambiguous'):
                out.append(QFinding('LQ-Q2', '擋', h.key, r['id'],
                                    f'盲答選 {resp.get("answer")}，答案是 {r.get("answer_key")}' + ('；重查者認為有兩個選項說得通' if resp.get('ambiguous') else '')
                                    + f'（{files[-1].name}）'))
    return out


# ---------- A3 審查 ----------
ORDER = ['title', 'cat', 'kind', 'why', 'start', 'bb', 'case', 'gap', 'targets', 'guess', 'tools', 'see', 'num', 'dec', 'fix',
         'close', 'summary', 'proof', 'frontier', 'role', 'field', 'research', 'cross', 'more', 'g']

PAGE_NOTE = """頁面上：選項順序每次打亂；每題可以看三層提點（拆步驟→看示範→回原理），看了提點答對記為「做過」，不算「真的會」；驗收（proof）在隔天，換情境、不給提示。
題型：G4、G5 三選一；G1 公式卡三選一；G2 數值填答（標「兩格輸入」的是「□ × 10^□」，學生填係數和次方）；G3 數量級按鈕（從一排 10ⁿ 按鈕選一個，比對數量級）；GJ 判斷表格（幾條路各判可不可行）；guess 講解前先猜（先押一個方向的選擇題，不是缺口預測，LQ-I5 不管它）。
數值填答預設容許 ±10% 相對誤差（少數題另設更嚴），所以正解寫到幾位小數不影響判分，別因此判不一致；畫面右下角一直有計算機（含 √、ln、e^），單純按計算機的計算量不算負擔，除非步驟多到蓋過要學的觀念。
講解裡的 ⬚ 是挖空：學生答完下面那一題才會填上，作答前看不到數字，所以不算把答案寫在前文；⬚ 以外的地方直接寫出答案，才算。"""      # 職業案例單元、每日一猜；V5 的版型在 quality_v5.NOTES

PROMPT_REVIEW = """你是 A3（NOUS 的知識內容專家）。你和 A2（學習設計師）、A6（學習體驗架構師）一起訂了下面這份學習品質標準（v{version}，成熟度：{maturity}）。
請用它審查一個學習單元，站在真實高中生的位置想：他在這裡經歷了什麼、會不會卡住、會不會帶走錯的觀念、做完覺得值不值得。

今天是 {today}（題目裡的年份、「目前」以這天為準）。學習者：{scope}。
北極星：學會＝{north_star}。
{page_note}
你只看得到文字：圖、動畫、可拖拉的互動元件只看得到它的文字說明。事實與數字的對錯另有獨立重查，這裡不評。

標準（等級：擋＝會傷害學習；改＝明顯變差；建議＝更好）：
{criteria}

程式已經查到的（不用重複；同意就不必提；你判斷程式判錯了，才寫進 doubts）：
{program}

單元內容（路徑：文字；題目標出型別、正解、說明與提點）：
{unit}

請只回一個 JSON 物件：
{{"findings": [{{"criterion": "LQ-xx", "where": "路徑", "level": "擋|改|建議", "problem": "一句話：學生在這裡會遇到什麼", "suggest": "具體怎麼改（可以直接給改寫的句子）"}}],
  "doubts": [{{"criterion": "LQ-xx 或 null", "kind": "不確定|標準沒涵蓋|標準衝突|例外合理", "where": "路徑", "note": "一兩句：為什麼判不了、標準少了什麼、或為什麼這裡的例外比較好"}}],
  "applied": ["這次實際套用到的標準 id"],
  "student_view": "用一位高中生的口吻，一句話說他做完這個單元的感受"}}
規則：只列不合格的，合格的不用寫；最多 12 個，先列影響學習最大的；判不出來就寫進 doubts，不要硬判；標準沒寫到、但你認為會影響學習的，也寫進 doubts（kind＝標準沒涵蓋）。
doubts 只寫「標準本身」的問題（判不了、沒涵蓋、互相衝突、這裡的例外比較好）；內容有問題就寫進 findings，不要寫成 doubts。"""


SUP = str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹')


def _answer_shown(i) -> str:
    """正解照學生作答的方式寫：數量級按鈕寫 10ⁿ；兩格輸入寫 a × 10ⁿ；另設容許誤差的標出來。"""
    import math
    a = i.answer
    if not isinstance(a, (int, float)) or isinstance(a, bool):
        return str(a)
    if i.type == 'G3' and a > 0:
        lo, hi = math.floor(math.log10(a)), round(math.log10(a))   # 頁面：取整或四捨五入都算對
        both = '' if lo == hi else f' 或 10{str(lo).translate(SUP)}'
        return f'10{str(hi).translate(SUP)}{both}（數量級按鈕，從一排 10ⁿ 選；原值 {a:.3g}）'
    if i.sci and a:
        e = math.floor(math.log10(abs(a)))
        s = f'{a / 10 ** e:.2f} × 10{str(e).translate(SUP)}（「□ × 10^□」兩格輸入）'
    else:
        s = f'{a:.3g}' if isinstance(a, float) else str(a)
    return s + (f'｜容許 ±{i.tol:.0%}' if i.tol is not None else '')


def _item_lines(i, segs: list) -> list[str]:
    lines = [f'【題 {i.path}｜{i.type or block_of(i.path)}】{i.stem}']
    if i.options:
        for k, o in enumerate(i.options):
            lines.append(f'   {"✓" if k == i.answer else "・"} {o}')
    elif i.answer not in (None, ''):
        lines.append(f'   正解：{_answer_shown(i)}')
    more = i.more if isinstance(i.more, dict) else {}      # 每日一猜的 more 是一段文字
    if more.get('reasons'):
        lines.append('   再選理由：' + '／'.join(('✓' if k == more.get('reason') else '・') + r for k, r in enumerate(more['reasons'])))
    if more.get('choice') is not None:
        lines.append(f'   填完數字再判斷，正解：{more["choice"]}')
    if i.why:
        lines.append(f'   說明：{i.why}')
    for k, name in (('hint.s', '拆步驟'), ('hint.d', '看示範'), ('hint.w', '回原理'), ('steps', '步驟'), ('hints', '提點'), ('against', '選錯時的反問')):
        ts = [x.text for x in segs if x.path == f'{i.path}.{k}' or x.path.startswith(f'{i.path}.{k}[')]
        if ts:
            lines.append(f'   提點（{name}）：{"／".join(ts)}' if k.startswith('hint.') else f'   {name}：{"／".join(ts)}')
    return lines


def unit_text(h: Hall, page: str, unit: str, segs: list) -> str:
    if page in quality_v5.PAGES:
        mine = _items(h, page, unit)
        return quality_v5.text(h, page, unit, lambda ok: [x for i in mine if ok(i.path) for x in _item_lines(i, segs)])
    items = {i.path: i for i in _items(h, page, unit)}
    item_paths = sorted(items, key=len, reverse=True)
    shown, lines = set(), []
    mode = gap_mode({s.path: s.text for s in segs}, unit)
    for s in sorted(segs, key=lambda s: (ORDER.index(block_of(s.path)) if block_of(s.path) in ORDER else 99)):
        owner = next((p for p in item_paths if s.path == p or s.path.startswith(p + '.')), None)
        if owner:
            i = items[owner]
            if owner not in shown:
                shown.add(owner)
                lines += _item_lines(i, segs)
            if s.text in (i.stem, i.why) or s.text in map(str, i.options) or '.hint.' in s.path:
                continue
        if mode and s.path.startswith(f'{unit}.gap.try.') and 'gap.try' not in shown:
            shown.add('gap.try')
            lines.append(f'【缺口預測｜作答方式：{mode}】')
        lines.append(f'{s.path}：{s.seen or s.text}')
    return '\n'.join(lines)


def packets(h: Hall, std: dict | None = None, only: list[str] | None = None, root: Path = ROOT) -> list[dict]:
    std = std or standard(root)
    prog, _ = check(h, std, root)
    def crit_text(prof):
        return '\n'.join(f'{c["id"]} {c["name"]}｜{c["layer"]}｜{c["level"]}｜合格：{c["pass"]}｜設計時問：{c.get("ask", "")}'
                         for c in std.get('criteria', []) if 'A3' in c.get('check', []) and applies(c, prof)
                         and c['id'] not in ignored(std))
    passes = max(1, int(std.get('reviewer', {}).get('passes', 1)))
    out = []
    for (page, unit), segs in sorted(units(h, std).items()):
        if only and unit not in only:
            continue
        mine = [f for f in prog if f.where.startswith(f'{page}:') and (_unit_key(h, page, p := f.where.split(':', 1)[1], p.split('.')[0]) == unit)]
        body = unit_text(h, page, unit, segs)
        prompt = PROMPT_REVIEW.format(
            version=std.get('version', ''), maturity=std.get('maturity', ''), scope=std.get('scope', ''),
            today=dt.date.today().isoformat(),
            north_star=std.get('north_star', ''), criteria=crit_text(profile(unit, page)),
            page_note=quality_v5.NOTES.get(profile(unit, page), PAGE_NOTE),
            program='\n'.join(f'- {f.criterion}｜{f.where}｜{f.msg}' for f in mine) or '（沒有）',
            unit=body)
        # 內容和適用的標準條文都沒變，就不必再審（改版只動到每日一猜，案例單元就不重審）
        digest = _id(crit_text(profile(unit, page)), body)
        for n in range(1, passes + 1):
            out.append({'id': f'{page}:{unit}#{n}', 'kind': 'quality', 'hall': h.key, 'page': page, 'unit': unit,
                        'pass': n, 'passes': passes, 'standard': std.get('version', ''), 'digest': digest, 'prompt': prompt})
    return out


def _cfg(std: dict, root: Path = ROOT) -> dict:
    """沿用重查的 Gemini 設定，但換成審查者的模型、不上網（審的是教學，不是事實）。"""
    cfg = load_rules('recheck', root)
    g = cfg.get('gemini', {})
    return dict(cfg, gemini=dict(g, tools=[], model=std.get('reviewer', {}).get('model') or g.get('model')))


def retry(path: Path, transport=None, root: Path = ROOT) -> tuple[int, int]:
    """只重送失敗的那幾份（額度用完、逾時）。"""
    from . import recheck
    return recheck.retry(path, transport, _cfg(standard(root), root))


def reviewed(hall: str, root: Path = ROOT) -> set[str]:
    """審過、也匯入過的單元內容雜湊（quality/runs.jsonl）。"""
    return {d for r in _jsonl(root / QDIR / 'runs.jsonl') if r.get('hall') == hall for d in r.get('digests', {}).values()}


def run(h: Hall, provider: str = 'gemini', only: list[str] | None = None, out_dir: Path | None = None,
        transport=None, root: Path = ROOT, force: bool = False) -> Path | None:
    """送 A3 審查。gemini：用 rules/learning_quality.yaml 的 reviewer 設定；manual：只匯出，等 A3（Claude 工作階段）填 response。
    內容和標準都沒變、已經審過的單元略過（force 或指定 only 時照審）；沒有要審的就回傳 None。"""
    from . import recheck
    std = standard(root)
    cfg = _cfg(std, root)
    out_dir = out_dir or root / QDIR / h.key
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f'{dt.date.today().isoformat()}-{provider}.jsonl'
    old = {recheck._key(r): r for r in recheck.load_results(path) if r.get('response')} if path.exists() else {}
    pk = packets(h, std, only, root)
    if not (force or only):
        done = reviewed(h.key, root)
        pk = [p for p in pk if p['digest'] not in done]
    if not pk:
        return None
    rows, quota = [], False
    for p in pk:
        row = dict(p, provider=provider, model=cfg['gemini']['model'] if provider == 'gemini' else '')
        if provider == 'manual' and recheck.stand_in(root):
            row['stand_in'] = recheck.stand_in(root)['by']
        if recheck._key(row) in old:
            row = old.pop(recheck._key(row))
        elif provider == 'gemini':
            quota = recheck._ask_into(row, cfg, transport, quota)
        rows.append(row)
        recheck._write(path, rows + list(old.values()))
    # 同一天只重審幾個單元時，其他單元先前的結果留著（匯入時才不會少掉）
    ids = {r['id'] for r in rows}
    recheck._write(path, rows + [r for r in old.values() if r['id'] not in ids])
    return path


# ---------- 匯入：問題、疑問、套用次數 ----------
def _id(*parts) -> str:
    return hashlib.sha1('|'.join(map(str, parts)).encode()).hexdigest()[:10]


def _jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()] if p.exists() else []


def _write_jsonl(p: Path, rows: list[dict]) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')


_RANGE = re.compile(r'\[\d+\.\.\d+\].*$')


def _paths(where: str) -> set[str]:
    """「u3.frontier.steps[0..4].gaps[0], u3.num[1]」→ {u3.frontier.steps, u3.num[1]}（範圍以前的部分）。"""
    w = (where or '').split(':', 1)[-1]
    ps = re.findall(r'(?:u\d+|g\d+|daily|p4|qc|[sc]\d+)(?:\.[\w-]+|\[[\d.]+\])*', w)
    return {_RANGE.sub('', p) for p in ps} or {w.strip()}


def _near(a: str, b: str) -> bool:
    return a == b or b.startswith((a + '.', a + '[')) or a.startswith((b + '.', b + '['))


LEVEL_RANK = {'擋': 0, '改': 1, '建議': 2}


def _cluster(entries: list[tuple[int, dict]]) -> list[list[tuple[int, dict]]]:
    """同一單元幾次審查的結果合併：同一條標準、指到同一處（路徑有前後包含）算同一件事。"""
    groups: list[list[tuple[int, dict]]] = []
    for n, x in entries:
        px = _paths(x.get('where', ''))
        for g in groups:
            if any(m == n for m, _ in g):
                continue
            if any(y.get('criterion') == x.get('criterion') and any(_near(a, b) for a in px for b in _paths(y.get('where', '')))
                   for _, y in g):
                g.append((n, x))
                break
        else:
            groups.append([(n, x)])
    return groups


def import_results(h: Hall, path: Path, root: Path = ROOT, at: str = '') -> dict:
    """A3 的審查結果 → quality/<館>/findings.yaml（問題）、quality/doubts.jsonl（疑問）、quality/runs.jsonl（套用次數）。
    同一單元審了幾次（reviewer.passes）就合併幾次：每次都提出的 status＝open（待改），沒有每次都提出的＝unconfirmed（待確認）。
    同一份結果匯入兩次不會重複；之後的審查再提出同一件事，unconfirmed 會升成 open。"""
    at = at or dt.date.today().isoformat()
    run_id = f'{h.key}/{path.name}'
    by_unit = defaultdict(list)
    for r in _jsonl(path):
        if r.get('response'):
            by_unit[(r.get('page', ''), r.get('unit', ''))].append(r)
    fpath = root / QDIR / h.key / 'findings.yaml'
    findings = {f['id']: f for f in yamlio.read(fpath, []) or []}
    new_doubts, applied, n_new, n_open, n_unconf = [], Counter(), 0, 0, 0
    for (page, unit), rs in sorted(by_unit.items()):
        k = len(rs)
        std_v = rs[0].get('standard', '')

        def full(where):
            return where if ':' in where else f'{page}:{where}'

        for g in _cluster([(r.get('pass', i), f) for i, r in enumerate(rs) for f in r['response'].get('findings') or []]):
            rep = min((f for _, f in g), key=lambda f: LEVEL_RANK.get(f.get('level'), 3))
            agree = f'{len(g)}/{k}'
            status = 'open' if len(g) >= k else 'unconfirmed'
            where = full(rep.get('where', ''))
            fid = _id(rep.get('criterion'), page, *sorted(_paths(where)))
            old = findings.get(fid)
            if old is None:
                findings[fid] = {'id': fid, 'criterion': rep.get('criterion'), 'where': where,
                                 'level': rep.get('level', '建議'), 'problem': rep.get('problem', ''),
                                 'suggest': rep.get('suggest', ''), 'by': 'A3', 'agree': agree,
                                 'standard': std_v, 'at': at, 'status': status}
                n_new += 1
            elif old.get('status') == 'unconfirmed' and status == 'open':
                old.update(status='open', agree=agree, at=at)
            n_open += status == 'open'
            n_unconf += status != 'open'
        for g in _cluster([(r.get('pass', i), d) for i, r in enumerate(rs) for d in r['response'].get('doubts') or []]):
            d = g[0][1]
            where = full(d.get('where') or unit)
            new_doubts.append({'id': _id(run_id, d.get('criterion'), where, d.get('note', '')[:40]), 'run': run_id, 'at': at,
                               'hall': h.key, 'unit': unit, 'criterion': d.get('criterion') or None,
                               'kind': d.get('kind', '不確定'), 'where': where, 'note': d.get('note', ''), 'by': 'A3',
                               'agree': f'{len(g)}/{k}', 'standard': std_v})
        applied.update({x for r in rs for x in r['response'].get('applied') or [] if isinstance(x, str)})
    yamlio.write(fpath, sorted(findings.values(), key=lambda f: (f['where'], f['criterion'] or '')))
    dpath = root / QDIR / 'doubts.jsonl'
    units_in = {u for _, u in by_unit}
    _write_jsonl(dpath, [d for d in _jsonl(dpath) if not (d.get('run') == run_id and d.get('unit') in units_in)] + new_doubts)
    rpath = root / QDIR / 'runs.jsonl'
    _write_jsonl(rpath, [x for x in _jsonl(rpath) if x.get('run') != f'{run_id}#{",".join(sorted(units_in))}']
                 + [{'run': f'{run_id}#{",".join(sorted(units_in))}', 'at': at, 'hall': h.key, 'units': len(by_unit), 'standard': standard(root).get('version', ''),
                     'applied': dict(applied),
                     'digests': {f'{pg}:{u}': rs[0]['digest'] for (pg, u), rs in by_unit.items() if rs[0].get('digest')}}])
    return {'units': len(by_unit), 'findings': n_new, 'open': n_open, 'unconfirmed': n_unconf, 'doubts': len(new_doubts)}


def judge(hall: str, ids: list[str], verdict: str, by: str, why: str, root: Path = ROOT, at: str = '',
          level: str | None = None) -> int:
    """A2／A6／真人抽查 A3 的判斷：accepted（成立）或 rejected（推翻）。推翻的比例累積到門檻（R4），就開精進單。"""
    assert verdict in ('accepted', 'rejected'), verdict
    at = at or dt.date.today().isoformat()
    fpath = root / QDIR / hall / 'findings.yaml'
    fs = yamlio.read(fpath, []) or []
    n = 0
    for f in fs:
        if f['id'] in ids:
            f['status'] = verdict
            f['judged'] = {'by': by, 'at': at, 'why': why}
            if level:
                f['level'] = level
            n += 1
    yamlio.write(fpath, fs)
    return n


def record_program_doubts(doubts: list[dict], hall: str, root: Path = ROOT, at: str = '') -> None:
    """程式檢查發現的「標準沒涵蓋」也記進疑問（每次覆蓋同一館的程式紀錄）。"""
    run_id = f'{hall}/check'
    at = at or dt.date.today().isoformat()
    rows = [dict(d, id=_id(run_id, d['where']), run=run_id, at=at, hall=hall, unit=d['where'].split(':')[-1].split('.')[0],
                 standard=standard(root).get('version', '')) for d in doubts]
    dpath = root / QDIR / 'doubts.jsonl'
    keep = [d for d in _jsonl(dpath) if d.get('run') != run_id]
    _write_jsonl(dpath, keep + rows)


# ---------- 精進：疑問累積到門檻，開精進單給 A2、A6 ----------
def _ver(v) -> tuple:
    return tuple(int(x) for x in re.findall(r'\d+', str(v or '0')))


def _stale(d: dict, std: dict) -> bool:
    """疑問針對的是舊版標準，而之後的改版動到了它（同一型態的單元，或同一條標準）：不再累積，等重審。"""
    for c in std.get('changes', []) or []:
        if _ver(c.get('version')) <= _ver(d.get('standard')):
            continue
        a = c.get('affects', {})
        if profile(d.get('unit', ''), (d.get('where') or '').split(':')[0]) in a.get('profiles', []) or (d.get('criterion') and d['criterion'] in a.get('criteria', [])):
            return True
    return False



def refine(root: Path = ROOT, at: str = '') -> list[dict]:
    """依 refine.triggers 檢查；已經寫進精進單的疑問不再重算。回傳這次新開的精進單。"""
    at = at or dt.date.today().isoformat()
    std = standard(root)
    crit = criteria(std)
    rf = std.get('refine', {})
    owners = rf.get('owners', {})
    trig = {t['id']: t for t in rf.get('triggers', [])}
    tdir = root / rf.get('ticket_dir', f'{QDIR}/refine')
    tickets = [yamlio.read(p, {}) for p in sorted(tdir.glob('*.yaml'))] if tdir.exists() else []
    covered = {d for t in tickets for d in t.get('doubts_ids', [])}
    skip = ignored(std)
    seen, doubts = {}, []
    for d in _jsonl(root / QDIR / 'doubts.jsonl'):
        if d['id'] in covered or _stale(d, std) or d.get('criterion') in skip:
            continue
        # 同一館、同一條標準、同一處（不同次審查、不同天）只算一則；其餘的 id 跟著一起結案
        k = (d.get('hall'), d.get('criterion'), d.get('kind'), tuple(sorted(_paths(d.get('where', '')))))
        if k in seen:
            seen[k].setdefault('_same', []).append(d['id'])
        else:
            seen[k] = d
            doubts.append(d)
    applied = Counter()
    for r in _jsonl(root / QDIR / 'runs.jsonl'):
        applied.update(r.get('applied', {}))
    by_crit = defaultdict(list)
    for d in doubts:
        by_crit[d.get('criterion')].append(d)
    new = []
    open_t = {t['criterion'].split()[0]: t for t in tickets if t.get('status') == 'open'}

    def ticket(key, trigger, ds, why, criterion=None):
        label = f'{criterion} {crit.get(criterion or "", {}).get("name", "")}'.strip() if criterion else '（新標準？）'
        t = open_t.get(label.split()[0])
        if t and t.get('trigger') == trigger:
            # 同一條標準已經有還沒處理的精進單：新疑問併進去，不另開一張
            t['doubts'] += [{'where': d['where'], 'kind': d['kind'], 'note': d['note'], 'by': d.get('by', 'A3')} for d in ds]
            t['doubts_ids'] += [x for d in ds for x in [d['id'], *d.get('_same', [])]]
            t['why'] = f'{t["why"]}；{at} 再加 {len(ds)} 則'
            t['updated'] = at
            if t not in new:
                new.append(t)
            return
        c = crit.get(criterion or '', {})
        to = owners.get(c.get('layer', '未分類'), owners.get('未分類', ['A6', 'A2']))
        if trigger == 'R3':
            to = owners.get('未分類', ['A6', 'A2'])
        tid, n = f'RF-{at}-{key}', 1
        while (tdir / f'{tid}.yaml').exists() or any(x['id'] == tid for x in new):
            n += 1
            tid = f'RF-{at}-{key}-{n}'
        t = {'id': tid, 'to': to, 'trigger': trigger, 'why': why,
             'criterion': label,
             'standard': std.get('version', ''), 'status': 'open', 'at': at,
             'ask': '請決定：改寫判準／拆成兩條／新增標準／維持並寫明例外。改完更新 rules/learning_quality.yaml（判準改變換小版號），'
                    '把這張單的 status 改成 done，並寫下改了什麼。',
             'doubts': [{'where': d['where'], 'kind': d['kind'], 'note': d['note'], 'by': d.get('by', 'A3')} for d in ds],
             'doubts_ids': [x for d in ds for x in [d['id'], *d.get('_same', [])]]}
        new.append(t)
        open_t[label.split()[0]] = t

    for cid, ds in by_crit.items():
        if cid is None:
            continue
        if cid in open_t:                      # 這條標準已經有單：新疑問直接併進去，不必再等門檻
            ticket(cid, open_t[cid]['trigger'], ds, '', cid)
            continue
        r1, r2 = trig.get('R1', {}), trig.get('R2', {})
        if r1 and len(ds) >= r1.get('at_least', 3):
            ticket(cid, 'R1', ds, f'{len(ds)} 則疑問：{r1.get("why", "")}', cid)
        elif r2 and applied.get(cid, 0) >= r2.get('min_applied', 5) and len(ds) / applied[cid] >= r2.get('ratio', 0.2):
            ticket(cid, 'R2', ds, f'疑問 {len(ds)}／套用 {applied[cid]} 次：{r2.get("why", "")}', cid)
    r3 = trig.get('R3', {})
    gaps = [d for d in doubts if d.get('kind') == '標準沒涵蓋' and not any(d['id'] in t['doubts_ids'] for t in new)]
    if r3 and len(gaps) >= r3.get('at_least', 3):
        ticket('new', 'R3', gaps, f'{len(gaps)} 則「標準沒涵蓋」：{r3.get("why", "")}')
    # R4：A3 判不合格、被推翻的比例（findings.yaml 的 status：accepted／rejected）
    r4 = trig.get('R4', {})
    if r4:
        judged = defaultdict(lambda: [0, 0])
        for fp in (root / QDIR).glob('*/findings.yaml'):
            for f in yamlio.read(fp, []) or []:
                if f.get('by') == 'A3' and f.get('status') in ('accepted', 'rejected') and not f.get('refined') \
                        and f['criterion'] not in skip:
                    judged[f['criterion']][f['status'] == 'rejected'] += 1
        done = {t['criterion'].split()[0] for t in tickets if t.get('trigger') == 'R4' and t.get('status') == 'open'}
        for cid, (acc, rej) in judged.items():
            if acc + rej >= r4.get('min_judged', 5) and rej / (acc + rej) >= r4.get('ratio', 0.3) and cid not in done:
                ticket(f'{cid}-overturn', 'R4', [], f'A3 判不合格 {acc + rej} 件，被推翻 {rej} 件：{r4.get("why", "")}', cid)
    for t in new:
        yamlio.write(tdir / f'{t["id"]}.yaml', t)
    return new


def close(ticket_id: str, by: list[str], decision: str, what: str, root: Path = ROOT, at: str = '') -> dict:
    """A2、A6 處理完精進單：寫下決定與改了什麼。R4（A3 被推翻）結案時，那些已判過的問題標 refined，不再重複觸發。"""
    at = at or dt.date.today().isoformat()
    std = standard(root)
    tdir = root / std.get('refine', {}).get('ticket_dir', f'{QDIR}/refine')
    p = tdir / f'{ticket_id}.yaml'
    t = yamlio.read(p, {})
    if not t:
        raise FileNotFoundError(p)
    t['status'] = 'done'
    t['done'] = {'at': at, 'by': by, 'standard': std.get('version', ''), 'decision': decision, 'what': what}
    yamlio.write(p, t)
    if t.get('trigger') == 'R4':
        cid = t['criterion'].split()[0]
        for fp in (root / QDIR).glob('*/findings.yaml'):
            fs = yamlio.read(fp, []) or []
            for f in fs:
                if f.get('criterion') == cid and f.get('status') in ('accepted', 'rejected'):
                    f['refined'] = ticket_id
            yamlio.write(fp, fs)
    return t


def refine_issue(tickets: list[dict]) -> str:
    if not tickets:
        return ''
    lines = ['學習品質標準有疑問累積到門檻，請 A2、A6 看過並精進標準（rules/learning_quality.yaml）。', '']
    for t in tickets:
        lines.append(f'## {t["criterion"]}（給 {"、".join(t["to"])}）{"｜更新：新增疑問" if t.get("updated") else ""}')
        lines.append(f'- 觸發：{t["trigger"]}｜{t["why"]}')
        for d in t['doubts'][:8]:
            lines.append(f'- {d["kind"]}｜`{d["where"]}`｜{d["note"]}')
        if len(t['doubts']) > 8:
            lines.append(f'- 另有 {len(t["doubts"]) - 8} 則，見 `quality/refine/{t["id"]}.yaml`')
        lines.append('')
    return '\n'.join(lines)


def summary(fs: list[QFinding]) -> dict:
    return {'total': len(fs), 'by_criterion': dict(Counter(f.criterion for f in fs).most_common()),
            'by_level': dict(Counter(f.level for f in fs))}


def as_dicts(fs: list[QFinding]) -> list[dict]:
    return [asdict(f) for f in fs]
