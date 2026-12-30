"""發布與退版：

- 發布前必須關卡全過（沒有 block），也沒有還在等的決策卡蓋到要發布的內容（可用 --allow-pending 放行，會記在版本裡）。
- 每版存一份頁面原始檔快照和內容快照（gzip）、內容雜湊、事實卡雜湊與分流統計，放在 releases/<館>/<版本>/。
- 凍結已計分的題目：隔天驗收題（proof）一旦發布，題幹、選項、答案的雜湊就記下來；
  之後的版本如果改到它，要有決策卡或變更單寫明 unfreeze，否則不能發布（學生的分數會失去意義）。
- 一鍵退版：foundry rollback <館> 把頁面和內容換回上一版的快照、CURRENT 指回去；
  2026.12.12-1 沒有存內容快照，退回去時重抽。中途失敗就全部還原，不留換到一半的狀態。
"""
from __future__ import annotations

import datetime as dt
import gzip
import hashlib
import json
import shutil
from pathlib import Path

from .model import ROOT, Hall, load_config


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode('utf-8')).hexdigest()[:16]


def item_hash(i) -> str:
    return _sha(json.dumps([i.stem, i.options, i.answer], ensure_ascii=False, sort_keys=True, default=str))


def is_v4(path: str) -> bool:
    """V4 和量子館的箱子故事還在內測：題目還在改，先不凍結；定案後拿掉這個例外。"""
    return path.startswith(('p4.', 'qc.')) or '.v4.' in path


def frozen_items(h: Hall) -> dict[str, str]:
    return {i.uid: item_hash(i) for i in h.items if i.scored and '@v' not in i.path and not is_v4(i.path)}


def _dir(h: Hall, root: Path) -> Path:
    return root / 'releases' / h.key


def current(h: Hall, root: Path = ROOT) -> str | None:
    p = _dir(h, root) / 'CURRENT'
    return p.read_text().strip() if p.exists() else None


def history(h: Hall, root: Path = ROOT) -> list[dict]:
    p = _dir(h, root) / 'history.json'
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else []


def manifest(h: Hall, version: str, root: Path = ROOT) -> dict:
    return json.loads((_dir(h, root) / version / 'manifest.json').read_text(encoding='utf-8'))


def unfrozen(h: Hall, root: Path = ROOT) -> set[str]:
    """決策卡或變更單裡明寫可以改的已計分題目（unfreeze: [頁:路徑]）。"""
    from . import changes
    out = set()
    for d in h.decisions:
        if d.get('status') == 'decided':
            out.update(d.get('unfreeze', []))
    for c in changes.load_all(h.key, root):
        out.update(c.data.get('unfreeze', []))
    return out


def check(h: Hall, gate_result, units=None, root: Path = ROOT, allow_pending: bool = False) -> list[str]:
    """發布前檢查，回傳擋下來的理由（空的就可以發布）。"""
    problems = []
    if gate_result.blocks:
        problems.append(f'必過關卡有 {len(gate_result.blocks)} 個沒過')
    pend = [d['id'] for d in h.decisions if d.get('status') == 'pending']
    if pend and not allow_pending:
        problems.append(f'還有決策卡沒決定：{"、".join(pend)}（確定要先發其他內容，加 --allow-pending）')
    cur = current(h, root)
    if cur:
        gone_pages = {k for k, v in (load_config(root).get('pages') or {}).items() if v.get('retired')}
        old = {k: v for k, v in manifest(h, cur, root).get('frozen', {}).items() if k.split(':')[0] not in gone_pages}   # 退出把關的頁面：凍結題留在舊版裡，不再追
        now = frozen_items(h)
        ok = unfrozen(h, root)
        changed = [k for k, v in old.items() if k in now and now[k] != v and k not in ok]
        gone = [k for k in old if k not in now and k not in ok]
        if changed:
            problems.append(f'改到 {len(changed)} 題已計分的題目（例如 {changed[0]}）；要改請在決策卡或變更單寫 unfreeze')
        if gone:
            problems.append(f'{len(gone)} 題已計分的題目不見了（例如 {gone[0]}）')
    if (root / 'halls' / h.key / 'fab').exists():
        from . import fab_mods, fab_src
        stale = [p.name for p, t in {**fab_src.files(h.key, root), **fab_mods.files(h.key, root)}.items() if not p.exists() or p.read_text(encoding='utf-8') != t]
        if stale:
            problems.append(f'Fab 的匯出檔過期（{"、".join(stale[:3])}）：先跑 foundry fab build')
    return problems


def library_files(h: Hall, root: Path = ROOT) -> list[Path]:
    """頁面以外、要跟著版本走的檔：案子檔、Fab 的題庫正本、學習模組，和從它們匯出給網頁的檔。"""
    from . import cases, fab_mods, fab_src
    d = root / 'halls' / h.key
    out = [p for sub in ('cases', 'fab', 'modules') for p in sorted((d / sub).glob('*.yaml'))]
    if h.key in cases.PAGE:
        out += [root / cases.PAGE[h.key][2], d / 'graph' / 'cases.yaml']
    if h.key in fab_src.PAGE:
        out += [root / fab_src.PAGE[h.key] / f for f in fab_src.OUT.values()] + [root / fab_mods.PAGE[h.key]]
    return [p for p in out if p.exists()]


def save_library(d: Path, h: Hall, root: Path) -> dict[str, str]:
    """把 library_files 存進版本資料夾 d，回傳 {檔案: sha256}（寫進 manifest 的 library）。"""
    out = {}
    for p in library_files(h, root):
        data, rel = p.read_bytes(), p.relative_to(root).as_posix()
        dst = d / 'library' / f'{rel}.gz'
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(gzip.compress(data))
        out[rel] = hashlib.sha256(data).hexdigest()
    return out


def content_files(root: Path, pages) -> list[Path]:
    """這幾頁在各館的內容快照。開場頁五館共用，所以不能只看自己這一館。"""
    return sorted(p for page in pages for p in (root / 'halls').glob(f'*/content/{page}.json'))


def save_content(d: Path, pages, root: Path) -> dict[str, str]:
    """把內容快照存進版本資料夾 d，回傳 {檔案: sha256}（寫進 manifest 的 content）。"""
    out = {}
    for p in content_files(root, pages):
        data, name = p.read_bytes(), f'{p.parent.parent.name}/{p.name}'
        dst = d / 'content' / f'{name}.gz'
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(gzip.compress(data))
        out[name] = hashlib.sha256(data).hexdigest()
    return out


def build(h: Hall, gate_result, units=None, root: Path = ROOT, note: str = '', allow_pending: bool = False,
          today: dt.date | None = None) -> dict:
    problems = check(h, gate_result, units, root, allow_pending)
    if problems:
        raise RuntimeError('不能發布：' + '；'.join(problems))
    today = today or dt.date.today()
    hist = history(h, root)
    seq = sum(1 for x in hist if x['version'].startswith(today.strftime('%Y.%m.%d'))) + 1
    version = f'{today:%Y.%m.%d}-{seq}'
    d = _dir(h, root) / version
    (d / 'pages').mkdir(parents=True, exist_ok=True)
    cfg = load_config(root)
    pages = {}
    for page in h.pages:
        spec = cfg['pages'][page]
        if spec.get('kind') in ('stations', 'cases'):   # 不是單一個頁面檔：內容跟著 library 走（save_library），題目還在內測、不凍結
            continue
        src = (root / spec['file']).read_bytes()
        (d / 'pages' / f'{page}.html.gz').write_bytes(gzip.compress(src))
        pages[page] = {'file': spec['file'], 'sha256': hashlib.sha256(src).hexdigest(), 'artifact': spec.get('artifact', '')}
    from .triage import summary
    m = {
        'hall': h.key, 'version': version, 'date': today.isoformat(), 'note': note, 'previous': current(h, root),
        'pages': pages,
        'content': save_content(d, pages, root),
        'library': save_library(d, h, root),
        'cards': {c.id: _sha(c.path.read_text(encoding='utf-8')) for c in h.cards.values() if c.path},
        'counts': {'cards': len(h.cards), 'segments': len(h.segments), 'items': len(h.items)},
        'gate': {lvl: dict(gate_result.count(lvl)) for lvl in ('block', 'warn', 'info')},
        'triage': summary(units) if units else {},
        'pending_decisions': [x['id'] for x in h.decisions if x.get('status') == 'pending'],
        'frozen': frozen_items(h),
    }
    (d / 'manifest.json').write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding='utf-8')
    hist.append({'version': version, 'date': m['date'], 'note': note, 'action': 'release'})
    (_dir(h, root) / 'history.json').write_text(json.dumps(hist, ensure_ascii=False, indent=1), encoding='utf-8')
    (_dir(h, root) / 'CURRENT').write_text(version + '\n')
    return m


def rollback(h: Hall, to: str | None = None, root: Path = ROOT, reextract: bool = True) -> dict:
    """一鍵退版：頁面和內容換回指定版本（預設上一版）的快照，CURRENT 指回去。沒存內容快照的舊版本改用重抽。
    整個成功，或什麼都不動：快照先全部讀出來核對，才開始寫；寫到一半或重抽失敗，就還原成原來的樣子。"""
    cur = current(h, root)
    if not cur:
        raise RuntimeError(f'{h.name} 還沒有發布過')
    target = to or manifest(h, cur, root).get('previous')
    if not target:
        raise RuntimeError(f'{cur} 是第一版，沒有上一版可以退')
    m = manifest(h, target, root)

    def snapshot(name: str, sha: str) -> bytes:
        data = gzip.decompress((_dir(h, root) / target / f'{name}.gz').read_bytes())
        if hashlib.sha256(data).hexdigest() != sha:
            raise RuntimeError(f'{target} 的 {name} 快照壞了（雜湊對不上）')
        return data
    new = {root / info['file']: snapshot(f'pages/{page}.html', info['sha256']) for page, info in m['pages'].items()}
    for name, sha in m.get('content', {}).items():
        hall, file = name.split('/')
        new[root / 'halls' / hall / 'content' / file] = snapshot(f'content/{name}', sha)

    gone = []
    if 'library' in m:      # 那一版以後才加的檔要拿掉，庫才會和那一版一樣；更早的版本沒存這一塊，就不動
        new.update({root / rel: snapshot(f'library/{rel}', sha) for rel, sha in m['library'].items()})
        gone = [p for p in library_files(h, root) if p.relative_to(root).as_posix() not in m['library']]

    out = {'from': cur, 'to': target, 'pages': list(m['pages'])}
    hist_file, cur_file = _dir(h, root) / 'history.json', _dir(h, root) / 'CURRENT'
    touched = {*new, *gone, *content_files(root, m['pages']), hist_file, cur_file}
    old = {p: p.read_bytes() for p in touched if p.exists()}
    try:
        for p, data in new.items():
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
        for p in gone:
            p.unlink()
        if 'content' not in m and reextract:
            from .extract import extract_all
            out['extracted'] = extract_all(root, list(m['pages']))
        hist = history(h, root)
        hist.append({'version': target, 'date': dt.date.today().isoformat(), 'note': f'從 {cur} 退回', 'action': 'rollback'})
        hist_file.write_text(json.dumps(hist, ensure_ascii=False, indent=1), encoding='utf-8')
        cur_file.write_text(target + '\n')
    except BaseException:   # 按 Ctrl-C 中斷也要還原
        for p in {*touched, *content_files(root, m['pages'])} - set(old):
            p.unlink(missing_ok=True)
        for p, data in old.items():
            p.write_bytes(data)
        raise
    return out
