"""從原型頁面擷取內容（Playwright）：每一段文字、每一題、每組參數，存成 halls/<館>/content/<頁>.json。

頁面裡的 UNITS 或 G 由 extract.js 攤平；G 包在區塊裡讀不到時，改讀原始碼裡的陣列字面值。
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
    if not m:
        return None
    i = m.end()
    if src[i] not in '[{':
        return None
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


def extract_page(html: Path) -> dict:
    """用 Node 版 Playwright 載入頁面並擷取（環境裡的 Chromium 由 Node 版管理）。"""
    import subprocess
    import tempfile
    src = html.read_text(encoding='utf-8')
    args = ['node', str(HERE / 'extract_runner.js'), str(html)]
    lit = _literal(src, 'G')
    tmp = None
    if lit:
        tmp = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8')
        tmp.write(lit); tmp.close()
        args.append(tmp.name)
    try:
        res = subprocess.run(args, capture_output=True, text=True, check=True)
    finally:
        if tmp:
            Path(tmp.name).unlink(missing_ok=True)
    out = json.loads(res.stdout)
    out['sha256'] = hashlib.sha256(html.read_bytes()).hexdigest()
    return out


def split_by_hall(out: dict, page: str, halls: dict[str, str]) -> dict[str, dict]:
    """開場頁的每日一猜一題一館；hall 代號（semi、qc…）對應到 repo 的館名。"""
    res: dict[str, dict] = {}
    for kind in ('segments', 'items'):
        for r in out[kind]:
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
        if only and page not in only:
            continue
        src = root / spec['file']
        data = extract_page(src)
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
