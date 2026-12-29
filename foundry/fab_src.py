"""Fab 半導體館（V4）的題庫正本：九站、重考題、案子的題目。正本在 halls/<館>/fab/*.yaml，這裡匯出成網頁讀的 JS。
一個檔是幾段：js 是原樣照抄的程式（註解、輔助常數、匯出那一行），value 是資料。資料裡的函式寫成 {$js: 箭頭函式}。
故事（story.js）和動手操作留在遊戲那邊。"""
import json
import re
import subprocess
from pathlib import Path

from . import yamlio

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).parent
PAGE = {'semi': 'sources/prototypes/fab_v4'}
OUT = {**{f'u{i}': f'st/u{i}.js' for i in range(9)}, 'proof2': 'st/proof2.js', 'items': 'items.js'}
NAMES = {'u0': ['mat'], 'u1': ['digital'], 'u2': ['analog'], 'u3': ['device'], 'u4': ['litho'], 'u5': ['integ'], 'u6': ['equip'], 'u7': ['pack'], 'u8': ['test'],
         'proof2': ['PROOF2'], 'items': ['ITEMS', 'FACTS']}
WIDE = 170


def _str(s: str) -> str:
    s = s.replace('\\', '\\\\').replace("'", "\\'").replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')
    return "'" + re.sub(r'[\x00-\x1f\u2028\u2029]', lambda m: f'\\u{ord(m[0]):04x}', s) + "'"


def _key(k: str) -> str:
    return k if re.fullmatch(r'[A-Za-z_$][\w$]*|0|[1-9]\d{0,14}', k) else _str(k)


def emit(v, pad: str = '') -> str:
    """資料 → JS。一行放得下就一行；放不下的物件和陣列，每個成員一行。"""
    if isinstance(v, dict) and set(v) == {'$js'}:
        return v['$js']
    if isinstance(v, str):
        return _str(v)
    if v is None or isinstance(v, bool):
        return json.dumps(v)
    if isinstance(v, (int, float)):
        return repr(v)
    a, b = '{}' if isinstance(v, dict) else '[]'
    kv = [(_key(str(k)) + ': ', x) for k, x in v.items()] if isinstance(v, dict) else [('', x) for x in v]
    one = a + (' ' if a == '{' and kv else '') + ', '.join(k + emit(x) for k, x in kv) + (' ' if a == '{' and kv else '') + b
    if len(pad) + len(one) <= WIDE or not any(isinstance(x, (dict, list)) for _, x in kv):
        return one
    return a + '\n' + ',\n'.join(f'{pad}  {k}{emit(x, pad + "  ")}' for k, x in kv) + f'\n{pad}{b}'


def text(hall: str, name: str, parts: list) -> str:
    note = f'/* 由 halls/{hall}/fab/{name}.yaml 匯出（foundry fab build），不要手改 */\n'
    return note + ''.join(p['js'] if 'js' in p else emit(p['value']) for p in parts)


def load(hall: str, root: Path = ROOT) -> dict[str, list]:
    return {n: yamlio.read(root / 'halls' / hall / 'fab' / f'{n}.yaml') for n in OUT}


def files(hall: str, root: Path = ROOT) -> dict[Path, str]:
    return {root / PAGE[hall] / OUT[n]: text(hall, n, parts) for n, parts in load(hall, root).items()}


def build(hall: str, root: Path = ROOT) -> list[Path]:
    out = files(hall, root)
    for p, t in out.items():
        p.write_text(t, encoding='utf-8')
    return list(out)


def parse(js: Path, names: list[str]) -> list:
    """把一個題庫檔拆回幾段（搬家、測試用）。"""
    r = subprocess.run(['node', str(HERE / 'fab_src.js'), str(js), *names], capture_output=True, text=True)
    if r.returncode:
        raise ValueError(next((x.split('Error: ', 1)[1] for x in r.stderr.splitlines() if 'Error: ' in x), '讀不了 ' + js.name))
    return json.loads(r.stdout)


def adopt(hall: str, root: Path = ROOT) -> list[Path]:
    """第一次搬家：從現有的 JS 產生 halls/<館>/fab/*.yaml。之後只改 yaml。"""
    out = []
    for n, f in OUT.items():
        parts = parse(root / PAGE[hall] / f, NAMES[n])
        parts[0]['js'] = re.sub(r'^/\* 由 halls/[^\n]*不要手改 \*/\n', '', parts[0]['js'])
        p = root / 'halls' / hall / 'fab' / f'{n}.yaml'
        yamlio.write(p, parts)
        out.append(p)
    return out


LP = {'semi': 'LP-SEMI-'}


def shown(hall: str, root: Path = ROOT) -> list[tuple[str, str, str]]:
    """遊戲裡學生讀得到的每一題：[(學習點, 在哪, 情境＋問題)]。隔天驗收版不能和這些太像。"""
    if hall not in PAGE or not (root / 'halls' / hall / 'fab').exists():
        return []
    src, out = load(hall, root), []
    one = lambda lp, where, x: out.append((LP[hall] + lp, where, f'{x.get("ctx") or ""}{x.get("q") or ""}'))
    for name in (n for n in OUT if n.startswith('u')):
        for lp in next(p['value'] for p in src[name] if 'value' in p)['lps']:
            for k in ('start', 'prac', 'meas', 'proof'):
                for i, x in enumerate(lp[k] if isinstance(lp[k], list) else [lp[k]]):
                    one(lp['id'], f'Fab {lp["id"]} {k}[{i}]', x)
    for lp, d in next(p['value'] for p in src['proof2'] if 'value' in p).items():
        for i, x in d.items():
            one(lp, f'Fab {lp} proof2[{i}]', x)
    return out
