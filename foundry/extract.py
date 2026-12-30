"""從原型頁面擷取內容（Playwright）：每一段文字、每一題、每組參數，存成 halls/<館>/content/<頁>.json。

頁面裡的 UNITS、G、MW 由 extract.js 攤平；包在區塊裡讀不到時，改讀原始碼裡的字面值（G、MW、mwSteps）。
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _literal(src: str, name: str) -> str | None:
    """找出 `const NAME = [ ... ];` 的字面值（會跳過字串內的括號）。"""
    m = re.search(r'\bconst\s+' + re.escape(name) + r'\s*=\s*', src)
    if not m or src[m.end()] not in '[{':
        return None
    return _balanced(src, m.end())


def _arrow(src: str, name: str) -> str | None:
    """找出 `const NAME = v => [ ... ];` 這種回傳字面值的箭頭函式，回傳 `v => [ ... ]`。"""
    m = re.search(r'\bconst\s+' + re.escape(name) + r'\s*=\s*(\w+|\([^)]*\))\s*=>\s*', src)
    if not m or src[m.end()] not in '[{(':
        return None
    body = _balanced(src, m.end())
    return f'{m.group(1)} => {body}' if body else None


def _balanced(src: str, i: int) -> str | None:
    """從 src[i] 的左括號開始，取到對應的右括號為止。"""
    depth, q, esc = 0, None, False
    for j in range(i, len(src)):
        c = src[j]
        if q:
            if esc:
                esc = False
            elif c == '\\':
                esc = True
            elif c == q:
                q = None
            continue
        if c in '\'"`':
            q = c
        elif c in '[{(':
            depth += 1
        elif c in ']})':
            depth -= 1
            if depth == 0:
                return src[i:j + 1]
    return None


class MissingPrivate(RuntimeError):
    """頁面引用的私有檔（學習引擎、驗收題）不在公開 repo：要設 FOUNDRY_PROTO_ROOT 指到原型工作目錄才能重抽。"""
    def __init__(self, html: Path, missing: list[str]):
        self.missing = missing
        super().__init__(f'{html.name} 引用的私有檔不在 repo：{"、".join(missing)}；設 FOUNDRY_PROTO_ROOT 指到原型工作目錄再抽')


def extract_page(html: Path, proto_dir: str = '') -> dict:
    """用 Node 版 Playwright 載入頁面並擷取（環境裡的 Chromium 由 Node 版管理）。
    proto_dir：這一頁在原型工作目錄裡的資料夾（foundry.yaml 的 pages.<頁>.proto_dir），私有檔從 FOUNDRY_PROTO_ROOT/<proto_dir> 相對讀。"""
    import os
    import subprocess
    import tempfile
    src = html.read_text(encoding='utf-8')
    args = ['node', str(HERE / 'extract_runner.js'), str(html)]
    env = dict(os.environ, FOUNDRY_PROTO_DIR=proto_dir)
    # 開場頁的程式整段包在區塊裡，頁面外讀不到：每日一猜 G、阿光的牆 MW 與 mwSteps 改從原始碼取出
    lits = {k: v for k, v in (('G', _literal(src, 'G')), ('MW', _literal(src, 'MW')), ('mwSteps', _arrow(src, 'mwSteps'))) if v}
    tmp = None
    if lits:
        tmp = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8')
        json.dump(lits, tmp, ensure_ascii=False); tmp.close()
        args.append(tmp.name)
    try:
        res = subprocess.run(args, capture_output=True, text=True, check=True, env=env)
    finally:
        if tmp:
            Path(tmp.name).unlink(missing_ok=True)
    out = json.loads(res.stdout)
    if out.get('missing'):
        raise MissingPrivate(html, out['missing'])
    out['sha256'] = hashlib.sha256(html.read_bytes()).hexdigest()
    return out


def station_files(html: Path) -> list[Path]:
    """V4 的題庫檔：內容由這幾個檔決定，指紋也只看這幾個檔。"""
    d = html.parent
    return [d / 'items.js', d / 'story.js', *[p for p in [d / 'proof.data.js'] if p.exists()], *sorted((d / 'st').glob('u*.js'), key=lambda p: int(re.sub(r'\D', '', p.stem)))]


def source_sha(src: Path, spec: dict) -> str:
    files = (station_files(src) if spec.get('kind') == 'stations' else sorted(src.glob('*.yaml')) if spec.get('kind') == 'cases' else [src])
    return hashlib.sha256(b''.join(f.read_bytes() for f in files)).hexdigest()


def extract_stations(html: Path) -> dict:
    """V4：不開瀏覽器，直接用 node 讀題庫檔攤平。"""
    import subprocess
    res = subprocess.run(['node', str(HERE / 'extract_stations.js'), str(html.parent)], capture_output=True, text=True, check=True)
    return dict(json.loads(res.stdout), sha256=source_sha(html, {'kind': 'stations'}))


def extract_spec(root: Path, spec: dict) -> dict:
    from . import cases
    src = root / spec['file']
    if spec.get('kind') == 'cases':          # 內容正本就是案子檔，不必開網頁
        return dict(cases.snapshot(spec['hall'], root), sha256=source_sha(src, spec))
    if spec.get('kind') == 'stations':       # 案子的證明題與極限挑戰在 halls/<館>/cases/
        a, b = extract_stations(src), cases.snapshot(spec['hall'], root)
        return {**a, 'segments': a['segments'] + b['segments'], 'items': a['items'] + b['items']}
    return extract_page(src, spec.get('proto_dir', ''))


def split_by_hall(out: dict, page: str, halls: dict[str, str]) -> dict[str, dict]:
    """開場頁的每日一猜一題一館、阿光的牆歸半導體館；hall 代號（semi、qc…）對應到 repo 的館名。"""
    res: dict[str, dict] = {}
    for kind in ('segments', 'items', 'params'):
        for r in out.get(kind, []):
            h = halls.get(r.get('hall', ''), '')
            if not h:
                continue
            res.setdefault(h, {'segments': [], 'items': [], 'params': []})[kind].append(r)
    return res


def save(hall_dir: Path, page: str, src: Path, data: dict, artifact: str = '') -> Path:
    p = hall_dir / 'content' / f'{page}.json'
    p.parent.mkdir(parents=True, exist_ok=True)
    doc = {'page': page, 'source': str(src), 'artifact': artifact, 'sha256': data.get('sha256', ''),
           'counts': {'segments': len(data['segments']), 'items': len(data['items'])},
           'segments': data['segments'], 'items': data['items'], 'params': data.get('params', [])}
    p.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding='utf-8')
    return p


def extract_all(root: Path, only: list[str] | None = None) -> list[tuple[str, str, dict]]:
    """依 foundry.yaml 的 pages 重新抽取所有頁面，寫進各館 content/。回傳 (頁面, 館, 計數)。"""
    from foundry import yamlio
    cfg = yamlio.load((root / 'foundry.yaml').read_text(encoding='utf-8'))
    done = []
    for page, spec in cfg['pages'].items():
        if (only and page not in only) or (not only and spec.get('retired')):   # 退出把關的頁面要指名才重抽
            continue
        src = root / spec['file']
        data = extract_spec(root, spec)
        if data.get('errors'):
            raise RuntimeError(f'{page} 抽取有錯：{data["errors"][:3]}')
        if 'split' in spec:
            for hall, part in split_by_hall(data, page, spec['split']).items():
                save(root / 'halls' / hall, page, src.relative_to(root), dict(part, sha256=data['sha256']), spec.get('artifact', ''))
                done.append((page, hall, {'segments': len(part['segments']), 'items': len(part['items'])}))
        else:
            save(root / 'halls' / spec['hall'], page, src.relative_to(root), data, spec.get('artifact', ''))
            done.append((page, spec['hall'], {'segments': len(data['segments']), 'items': len(data['items'])}))
    return done
