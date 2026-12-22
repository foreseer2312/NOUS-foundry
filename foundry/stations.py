"""V4 工作站的獨立重查：盲答包（不給答案）、內容核對包，以及判讀。

和 recheck.py 的差別：V4 有五種題型，而且正解位置固定，所以盲答時選項要打亂；數值題請重查者自己列算式，
由程式算出結果再和頁面答案比（重查者看不到我們的算式，兩份算式各寫各的）。
產出放 recheck/<館>/<日期>-<頁>/：key.json（正解與選項順序，不給重查者看）、blind-N.md、text-N.md；
重查者把答案寫成 blind-N.jsonl、text-N.jsonl，再用 --judge 判讀。
"""
from __future__ import annotations

import json
import random
import re
from pathlib import Path

import sympy as sp

from .model import Hall, Item

ASK = {
    'G4': '選擇：a＝選項編號', 'G1': '選擇：a＝選項編號',
    'G2': '數值：expr＝只含數字的算式，v＝算出來的數（用題目要的單位）',
    'V4D': '數值＋判斷：expr、v，加上 a＝選項編號',
    'V4T': '選項＋理由：a＝選項編號，r＝理由編號',
    'V4M': '找錯：a＝站不住腳的句子編號，寫成陣列',
}

BLIND_HEAD = """# 盲答題本 {n}

你是獨立的重查者。題目來自一個給高中生的半導體學習遊戲，作答前沒有人告訴你答案。
只看這份題本作答，不要打開其他任何檔案，也不要猜出題者想要什麼：照物理和題目給的條件判斷。

每題回一行 JSON，寫進 `{out}`，欄位：
- `q` 題號；`a`、`r`、`expr`、`v` 依題型填（每題的題型後面寫了要填哪幾個）
- `why` 一句理由
- `flag` 有問題才寫，沒有就空字串：有兩個以上選項說得通、條件不夠、前提不合物理、數字不合理、單位不清楚、題幹看不懂

`expr` 只能有數字、+ - * / ** ( ) 和 sqrt、exp、log（自然對數）、pi，例如 `0.3*193/1.35`。不要寫單位、不要先四捨五入。

"""

TEXT_HEAD = """# 內容核對本 {n}

你是獨立的事實查核者。下面是給高中生讀的講解、示範、案例和題目說明，以及館裡的事實卡。逐句找錯，不要相信文字本身。查三件事：
1. 事實：數字、年份、人名、公司、動詞強度，和事實卡一致嗎？卡上沒有的說法，依你自己所知對不對？
2. 物理與算術：每個推論、每個算出來的數字，自己重算一次。
3. 題目：標了 ✔ 的正解站得住嗎？錯的選項真的錯嗎？說明有沒有講反、漏條件？

簡化是允許的，會讓學生學錯才算問題。文字風格不用管。教學值（題目設定的數字）只要數量級合理就可以。
只看這份檔。每個「## 」開頭的區塊回一行 JSON，寫進 `{out}`：
`{{"id": "區塊編號", "verdict": "正確|不精確|錯誤", "problems": [{{"path": "哪一段（方括號裡的代號）", "quote": "原文", "problem": "錯在哪", "fix": "建議改寫", "level": "錯|不精確|小事", "sure": 0 到 1}}]}}`
沒有問題就回空的 problems。

"""


def items_of(h: Hall, page: str) -> list[Item]:
    return [i for i in h.items if i.page == page]


def key_of(i: Item, code: str, rnd: random.Random) -> dict:
    """正解與打亂後的順序。opts[k]＝題本上第 k 個選項在原題的編號。"""
    k = {'q': code, 'id': i.uid, 'type': i.type, 'answer': i.answer, 'tol': i.tol, 'more': i.more, 'opts': list(range(len(i.options)))}
    if i.type in ('G4', 'G1', 'V4T', 'V4D'):
        rnd.shuffle(k['opts'])
    if i.type == 'V4T':
        k['reasons'] = list(range(len(i.more['reasons'])))
        rnd.shuffle(k['reasons'])
    return k


def ask(i: Item, k: dict) -> str:
    out = [f'### {k["q"]}（{ASK[i.type]}）', i.stem + (f'（單位：{i.unit_label}）' if i.unit_label else '')]
    out += [f'{n}. {i.options[o]}' for n, o in enumerate(k['opts'])]
    if i.type == 'V4T':
        out += ['理由：'] + [f'{n}. {i.more["reasons"][o]}' for n, o in enumerate(k['reasons'])]
    return '\n'.join(out)


def _shown(i: Item) -> str:
    if i.type == 'V4M':
        return '／'.join(f'{"✘" if n in i.answer else "○"}{o}' for n, o in enumerate(i.options)) + '（✘＝站不住腳的句子）'
    right = i.more.get('choice') if i.type == 'V4D' else i.answer
    s = '／'.join(f'{"✔" if n == right else ""}{o}' for n, o in enumerate(i.options))
    if i.type == 'V4T':
        s += '｜理由：' + '／'.join(f'{"✔" if n == i.more["reason"] else ""}{o}' for n, o in enumerate(i.more['reasons']))
    return s + (f'｜✔ 約 {i.answer:.4g} {i.unit_label}' if i.type in ('G2', 'V4D') else '')


def blocks(h: Hall, page: str) -> dict[str, str]:
    """內容核對：每個學習點一塊（序章一塊、每站的開場與牆一塊）。"""
    out: dict[str, list[str]] = {}
    its = {i.path: i for i in items_of(h, page)}
    done = set()

    def block(p: str) -> str:
        m = re.match(r'(u\d+)\.v4\.(\d{4})\.', p)
        return m.group(2) if m else p.split('.')[0]
    for s in (x for x in h.segments if x.page == page):
        b, rel = out.setdefault(block(s.path), []), re.sub(r'^u\d+\.v4\.', '', s.path)
        own = next((p for p in (re.sub(r'\.(stem|why(@v1)?|(opts|reasons|lines|steps|hints|against)\[\d+\])$', '', s.path),) if p in its), None)
        if own and own not in done:
            done.add(own)
            b.append(f'[{re.sub(r"^u[0-9]+[.]v4[.]", "", own)}] 題目：{its[own].stem}｜{_shown(its[own])}')
        if own and re.search(r'\.(stem|(opts|reasons|lines)\[\d+\])$', s.path):
            continue
        b.append(f'[{rel}] {s.text}')
    return {k: '\n'.join(v) for k, v in out.items()}


def _cards(h: Hall, text: str, unit: str, page: str) -> str:
    from .deps import explicit_links
    ln = explicit_links(h)
    ids = sorted({c for s in h.segments if s.page == page and s.unit == unit for c in ln.get(s.uid, []) if '*' not in h.cards[c].used_in})
    return '\n'.join(f'- {c.id}｜{c.title}｜{c.layer}／{c.type}｜數字：{"、".join(map(str, c.numbers))}｜原句：{c.quote or "（無）"}｜來源：{"；".join(c.sources)}｜備註：{c.notes}'
                     for c in (h.cards[i] for i in ids)) or '（沒有連到事實卡）'


def export(h: Hall, page: str, out: Path, n_blind: int = 4, n_text: int = 5, seed: int = 20261222,
           only: list[str] | None = None) -> dict:
    """only：只重問這幾題（路徑，修題之後用），內容核對只帶這幾題所在的區塊。"""
    out.mkdir(parents=True, exist_ok=True)
    rnd = random.Random(seed)
    its = [i for i in items_of(h, page) if not only or i.path in only]
    first = [i for i in its if '@v' not in i.path]
    second = {i.path[:-3]: i for i in its if '@v' in i.path}
    size = -(-len(first) // n_blind)
    books: list[list[Item]] = [first[k * size:(k + 1) * size] for k in range(n_blind)]
    for k, b in enumerate([list(b) for b in books]):   # 第二組數字放到下一本，同一個人不會看到同一題兩次
        books[(k + 1) % n_blind] = books[(k + 1) % n_blind] + [second[i.path] for i in b if i.path in second]
    keys, code = [], 0
    for k, b in enumerate(books, 1):
        rows = []
        for i in b:
            code += 1
            keys.append(key_of(i, f'q{code:03d}', rnd) | {'book': k})
            rows.append(ask(i, keys[-1]))
        (out / f'blind-{k}.md').write_text(BLIND_HEAD.format(n=k, out=out / f'blind-{k}.jsonl') + '\n\n'.join(rows) + '\n', encoding='utf-8')
    (out / 'key.json').write_text(json.dumps(keys, ensure_ascii=False, indent=0), encoding='utf-8')
    bl = blocks(h, page)
    if only:
        bl = {b: x for b, x in bl.items() if any(f'.v4.{b}.' in p or p.startswith(b + '.') for p in only)}
    unit = {b: next(s.unit for s in h.segments if s.page == page and f'.v4.{b}.' in s.path) if b.isdigit() else b for b in bl}
    us = list(dict.fromkeys(unit.values()))
    for k in range(n_text):
        part = []
        for u in us[k * -(-len(us) // n_text):(k + 1) * -(-len(us) // n_text)]:
            part.append(f'# {u} 的事實卡\n' + _cards(h, '', u, page))
            part += [f'## {b}\n{t}' for b, t in bl.items() if unit[b] == u]
        (out / f'text-{k + 1}.md').write_text(TEXT_HEAD.format(n=k + 1, out=out / f'text-{k + 1}.jsonl') + '\n\n'.join(part) + '\n', encoding='utf-8')
    return {'blind': len(keys), 'text': len(bl)}


def value(expr: str) -> float:
    """重查者寫的算式：只收數字、四則與 sqrt、exp、log、pi。"""
    if re.sub(r'sqrt|exp|log|pi|[\d.eE+\-*/() ]', '', expr or 'x'):
        raise ValueError(f'算式有不收的字：{expr}')
    return float(sp.sympify(expr, locals={'sqrt': sp.sqrt, 'exp': sp.exp, 'log': sp.log, 'pi': sp.pi}))


def judge_blind(k: dict, r: dict | None) -> dict:
    """一題盲答 → ok／differ（和頁面不同）／flag（答對，但指出題目有問題）／pending。"""
    out = {'q': k['q'], 'id': k['id'], 'result': 'pending', 'why': '還沒有答案', 'flag': '', 'reason': ''}
    if not r:
        return out
    bad = []
    if k['type'] in ('G2', 'V4D'):
        try:
            v = value(str(r.get('expr')))
            if abs(v - k['answer']) > max(k['tol'] or 0, 0.006) * abs(k['answer']):
                bad.append(f'重查者的算式 {r["expr"]} ＝ {v:.5g}，頁面 {k["answer"]:.5g}')
        except Exception as e:  # noqa: BLE001
            bad.append(f'算式算不出來：{e}')
    if k['type'] == 'V4M':
        if sorted(r.get('a') or []) != sorted(k['answer']):
            bad.append(f'重查者點 {sorted(r.get("a") or [])}，頁面 {sorted(k["answer"])}')
    elif k['type'] != 'G2':
        want, a = k['more']['choice'] if k['type'] == 'V4D' else k['answer'], r.get('a')
        got = k['opts'][a] if isinstance(a, int) and 0 <= a < len(k['opts']) else None
        if got != want:
            bad.append(f'重查者選 {got}，頁面 {want}')
    if k['type'] == 'V4T':
        a = r.get('r')
        got = k['reasons'][a] if isinstance(a, int) and 0 <= a < len(k['reasons']) else None
        if got != k['more']['reason']:
            bad.append(f'理由選 {got}，頁面 {k["more"]["reason"]}')
    flag = (r.get('flag') or '').strip()
    return out | {'result': 'differ' if bad else 'flag' if flag else 'ok', 'why': '；'.join(bad) or '一致', 'flag': flag, 'reason': r.get('why', '')}


def load(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding='utf-8').splitlines() if x.strip()] if path.exists() else []


def judge(d: Path) -> dict:
    keys = json.loads((d / 'key.json').read_text(encoding='utf-8'))
    ans = {'q%03d' % int(re.sub(r'\D', '', str(r['q']))): r for f in sorted(d.glob('blind-*.jsonl')) for r in load(f)}   # 題號只寫數字也收
    return {'blind': [judge_blind(k, ans.get(k['q'])) for k in keys], 'text': [r for f in sorted(d.glob('text-*.jsonl')) for r in load(f)]}
