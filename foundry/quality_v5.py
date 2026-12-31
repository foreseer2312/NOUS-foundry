"""V5 兩館給 A3 的審查單元：工作站（station，半導體九站）和案子（case，半導體三案、量子館每一章）。

故事的內容快照只有字，沒有誰在說話、先猜的正解、動手要調什麼；這裡從正本補上，審查者看到的才接近學生看到的。
"""
from __future__ import annotations

import functools
import json
import re
import subprocess
from pathlib import Path

from . import cases, fab_src, yamlio
from .model import ROOT, Hall

PAGES = {'fab_v4': 'station', 'qc_box': 'case'}      # 頁面 → 該頁 uN 單元的版型；s1–s3、cN 一律是案子
WHO = {'*': '旁白', '你': '學生', 'guang': '阿光', 'shen': '沈課長', 'kui': '小葵', 'k': '老 K', 'yan': '炎叔', 'tel': '電話',
       'zha': '阿閘', 'feng': '阿封', 'ma': '阿碼', 'bo': '小波'}
_DUMP = "const Y=require(process.argv[1]);process.stdout.write(JSON.stringify({CHAP:Y.CHAP,EV:Y.EV,SCENES:Y.SCENES}))"


@functools.lru_cache(maxsize=4)
def _story(root: Path) -> dict:
    """半導體三案的劇本（留在遊戲那邊的 story.js）：場景、證據卡，和每一題在哪一案。"""
    js = root / fab_src.PAGE['semi'] / 'story.js'
    d = json.loads(subprocess.run(['node', '-e', _DUMP, str(js.resolve())], capture_output=True, text=True, check=True).stdout)
    case_of = lambda sc: 's' + ('1' if sc in ('X-1', 'X-2', 'X-3') else '3' if sc[0] == 'X'
                                else '1' if int(sc.split('-')[0]) <= 4 else '2' if int(sc.split('-')[0]) <= 6 else '3')
    d['unit'], d['bets'] = {}, {c['s'][-1]: c['bet'] for c in d['CHAP'].values() if c.get('bet')}
    for sc, x in d['SCENES'].items():
        for st in x['s']:
            if isinstance(st, dict):
                if 'q' in st:
                    d['unit'].setdefault(st['q'], case_of(sc))
                if 'ev' in st:
                    d['unit'].setdefault(f'ev[{st["ev"]}]', case_of(sc))
        if sc in d['bets']:
            d['unit'].setdefault(d['bets'][sc], case_of(sc))
    d['case_of'] = case_of
    return d


def unit_of(page: str, path: str, root: Path = ROOT) -> str:
    """V5 的路徑 → 審查單元。不是 V5 的頁面回空字串。"""
    if page not in PAGES:
        return ''
    if m := re.match(r'(u\d+)\.', path):
        return m.group(1)
    if m := re.match(r'qc\.(?:story|card|can)?\.?(c\d+)', path):
        return m.group(1)
    if m := re.match(r'qc\.(?:story\.|proof\.q)(\d+)', path):
        return 'c' + m.group(1)
    if path.startswith('qc.chal.'):
        return _chal(root).get(path.split('.')[2], '')
    if m := re.match(r'p4\.(?:proof\.s|chal\.x_se|can\.case)(\d)', path):
        return 's' + m.group(1)
    st = _story(root)
    if m := re.match(r'p4\.story\.([\dX]+-\d+)', path):
        return st['case_of'](m.group(1))
    key = re.split(r'\.', path[3:])[0]
    return st['unit'].get(key, 's1')             # 開場、案件本的圖解都在第一案打開


@functools.lru_cache(maxsize=4)
def _chal(root: Path) -> dict:
    """量子館的極限挑戰放在哪一章之後。"""
    return {c['id']: c['after'] for c in cases.load('quantum', root)['chal']}


# ---------- 給審查者看的文字 ----------
NOTES = {
    'station': """這是「工作站」：同事帶問題來 → 先猜 → 四、五個學習點（起點題、講解、多聽一次、看示範、動手實驗、練習、量測）→ 回報主管 → 今晚的賭注。
練習有步驟、提點和選錯時的反問；量測（meas）和隔天的驗收（proof）沒有提示。系統會依程度只播一部分練習和講解，所以不必嫌題數多。
今晚的賭注押完只說「記下來了」，結果和說明隔天回來才播。
題型：G4、G1 選擇；G2 填數字；V4D 填數字再判斷；V4T 選答案再選理由；V4M 點出站不住腳的句子。填數字有容許誤差，畫面上有計算機。""",
    'case': """這是「案子」：學生和角色一起解一件怪事，一章一個謎，解完過一夜才開下一章；隔天換一個新案子、沒有提示、兩題都對才發證明。
量子館的主角是貓：牠很有自信、常常說錯，靠學生的押注和實際量測改過來，學姊只問問題。半導體館是阿光、老 K、小葵和沈課長。
故事裡的先猜和押注都不計分。學生選不同的答案，會聽到不同的回話（re、o、ok、no），只會播其中一段。
證明題題型：V4T 選答案再選理由（兩個都要對）；V4D 填數字再判斷；G2 填數字；G4 選擇。填數字有容許誤差，畫面上有計算機（含次方）。
「先猜再動手」和「過夜的賭注」是設計選項，沒用不算不合格。每句 25 字內是規定，句子短不是缺點。
這一份只有一章：前面的章教過的可以直接用，今晚賭注的結果（bet.out）在隔天回來的第一個畫面播，同時講誰洗碗；互動元件的畫面和還沒列出的卡片，這裡只看得到名字；這裡看不到的，別當成沒有，要懷疑就寫進 doubts。""",
}


def _root(h: Hall) -> Path:
    return h.root.parent.parent           # h.root 是 halls/<館>


def _who(tag: str) -> str:
    base = re.split(r'[.:]', tag)[0]
    return WHO.get(base, base)


def _pairs(x, out: dict) -> dict:
    """正本裡 [誰, 話] 或「誰 話」的寫法 → {話: 誰}。"""
    if isinstance(x, str):
        if m := re.match(r'([a-z]+(?:\.[a-z]+)?|[*你]) (.+)', x, re.S):
            if _who(m[1]) != m[1].split('.')[0]:
                out.setdefault(m[2], _who(m[1]))
    elif isinstance(x, list):
        if len(x) == 2 and all(isinstance(y, str) for y in x) and re.fullmatch(r'[a-z*]+(\.[a-z]+)?|貓(:.+)?|學姊(:.+)?|你', x[0]):
            out.setdefault(x[1], _who(x[0]))
        for y in x:
            _pairs(y, out)
    elif isinstance(x, dict):
        for y in x.values():
            _pairs(y, out)
    return out


def _line(path: str, text: str, who: dict) -> str:
    return f'{path} {who[text] + "：" if text in who else ""}{text}'


def _quantum(h: Hall, unit: str, item) -> list[str]:
    d = getattr(h, '_cases', None) or cases.load('quantum', _root(h))       # 整館的案子檔只讀一次
    h._cases = d
    c = next(x for x in d['ch'] if x['id'] == unit)
    who, out = _pairs(c, {}), [f'【案子】{c["name"]}', f'怪事：{c.get("odd", "")}', f'大家都信的錯答案（設計筆記，學生看不到）：{c.get("wrong", "")}',
                               f'謎底（設計筆記，學生看不到）：{c.get("truth", "")}']

    def steps(xs, path, idx=True):
        for i, x in enumerate(xs):
            p = f'{path}[{i}]' if idx else path
            out.extend(_line(q, t, who) for q, t in cases._texts(x, p))
            for g in ([v for v in x.values() if isinstance(v, dict)] if isinstance(x, dict) else []):
                if isinstance(g.get('ans'), int) and g.get('opts'):
                    out.append(f'   （正解：{g["opts"][g["ans"]]}）')
                elif 'ans' in g:
                    out.append(f'   （正解：{g["ans"]}；{"押注，不計分" if "bet" in x else "先猜，不計分"}）')
            if isinstance(x, dict) and x.get('card') in c['cards']:
                k = c['cards'][x['card']]
                out.append(f'   【收進工具卡 qc.card.{x["card"]}】{k["name"]}：' + '／'.join(k['lines']))
    if c.get('intro'):
        steps(c['intro'], f'qc.story.{unit}-intro')
    for sc in c['scenes']:
        out.append(f'── 第 {sc["id"]} 幕 ──')
        steps(sc['steps'], f'qc.story.{sc["id"]}')
    out.append('── 樓梯口（今天結束；下一章要過一夜才開）──')
    for k in ('steps', 'q', 'bye'):
        xs = c['door'].get(k) or []
        steps(xs if isinstance(xs, list) else [xs], f'qc.story.{unit}-door.{k}')
    lines = {s['slot']: s for s in d['slots'] if s['case'] == unit}
    out.append('── 隔天的證明題（A 第一次、B 重考、W 隔一週；都沒有提示）──')
    out += [f'證明上寫：{s["can"]}（{s["lp"]}）' for s in lines.values()]
    out.append(f'沒過時回去重看：{json.dumps(c.get("redo") or {}, ensure_ascii=False)}')
    return out + item(lambda p: p.startswith('qc.proof.')) + item(lambda p: p.startswith('qc.chal.'))


def _semi_case(h: Hall, unit: str, item) -> list[str]:
    st, out = _story(_root(h)), []
    seg = [s for s in h.segments if s.page == 'fab_v4' and unit_of('fab_v4', s.path, _root(h)) == unit]
    who = _pairs({'s': st['SCENES']}, {})
    if unit == 's1':
        out += [_line(s.path, s.text, who) for s in seg if s.path.startswith(('p4.intro', 'p4.open'))]
    for sc, x in st['SCENES'].items():
        if st['case_of'](sc) != unit:
            continue
        out.append(f'── {"加看的 " if sc[0] == "X" else "第 "}{sc} 幕：{x["w"]} ──')
        for i, s in enumerate(x['s']):
            p = f'p4.story.{sc}[{i}]'
            if isinstance(s, dict):
                if 'do' in s:
                    out.append(f'{p} （動手）{s.get("t", "")}')
                if 'ev' in s:
                    out.append(f'{p} （收進證據）{st["EV"][str(s["ev"])]}')
                if 'by' in s:
                    out.append(f'{p} （依學生先前在 {s["by"][0]} 的選擇，只播其中一段）')
                if 'q' in s:
                    out += item(lambda q, k=f'p4.{s["q"]}': q == k or q.startswith(k + '.'))
            out += [_line(t.path, t.text, who) for t in seg if t.path == p or t.path.startswith((p + '.', p + '['))]
        if sc in st['bets']:
            out.append('（今晚的賭注，不計分，明天看結果）')
            out += item(lambda q, k=f'p4.{st["bets"][sc]}': q == k)
    out += ['── 隔天的證明題（a 第一次、b 重考、w 隔一週；都沒有提示）──']
    out += ['證明上寫：' + s.text for s in seg if s.path.startswith('p4.can.')]
    return out + item(lambda p: p.startswith('p4.proof.')) + item(lambda p: p.startswith('p4.chal.'))


def _station(h: Hall, unit: str, item) -> list[str]:
    src = yamlio.read(h.root / 'fab' / f'{unit}.yaml')
    s = next(x['value'] for x in src if isinstance(x.get('value'), dict) and x['value'].get('lps'))
    labs = {p['id']: p['lab'] for p in s['lps'] if p.get('lab')}
    who, out, done = _pairs(s, {}), [f'【工作站】{s["name"]}｜任務：{s["quest"]}'], set()
    paths = sorted((i.path for i in h.items if i.page == 'fab_v4' and i.unit == unit and '@v' not in i.path), key=len, reverse=True)
    for g in h.segments:
        if g.page != 'fab_v4' or g.unit != unit or '@v' in g.path:
            continue
        own = next((p for p in paths if g.path == p or g.path.startswith((p + '.', p + '['))), None)
        if own:
            if own not in done:
                done.add(own)
                out += item(lambda p, k=own: p == k)
            continue
        out.append(_line(g.path, g.text, who))
        if g.path.endswith('.lab.goal'):
            lab = labs.get(g.path.split('.')[2], {})
            var = '、'.join(f'{v["label"]}（{v.get("min")}–{v.get("max")} {v.get("unit", "")}，一開始 {v.get("val")}）' for v in (lab.get('vars') or {}).values()
                           if isinstance(v, dict) and 'label' in v)
            outs = '、'.join(o['label'] for o in lab.get('outs') or [] if isinstance(o, dict) and 'label' in o)
            out.append(f'   （動手實驗：學生調 {var or "見目標"}；看得到 {outs or "圖"}）')
    out.append(f'   （回報主管的正解：{s["report"]["opts"][s["report"]["ans"]]}）')
    return out


def text(h: Hall, page: str, unit: str, item) -> str:
    """item(篩選) → 符合的題目（題幹、選項、正解、說明、提點）的文字行。"""
    f = _station if unit[0] == 'u' else _semi_case if unit[0] == 's' else _quantum
    return '\n'.join(f(h, unit, item))
