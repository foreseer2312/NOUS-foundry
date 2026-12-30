import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from foundry.model import load_hall  # noqa: E402


def _copy(dst: Path) -> Path:
    for name in ('foundry.yaml', 'rules', 'templates', 'sources', 'halls', 'data', 'batches', 'changes', 'graph', 'country'):
        src = ROOT / name
        if not src.exists():
            continue
        if src.is_dir():
            shutil.copytree(src, dst / name)
        else:
            shutil.copy(src, dst / name)
    return dst


def pristine(root: Path) -> Path:
    """還原成「還沒有人作答」：內測期 repo 裡有模擬專家、內部的暫定答案，測試要從空白開始。
    外部專家的答案（沒有 tier）保留；暫定套用的內容修改（變更單）已經是內容的一部分，也保留。"""
    import re
    from foundry import decide, yamlio
    for p in (root / 'batches').glob('*.answers.yaml'):
        p.unlink()
    for p in (root / 'batches').glob('internal-*.yaml'):
        p.unlink()
    for name in ('rules/precedents.yaml', 'rules/calibrated.yaml', 'data/metrics/calibration.jsonl', 'data/metrics/human_time.jsonl'):
        (root / name).unlink(missing_ok=True)
    for path in (root / 'halls').glob('*/decisions.yaml'):
        ds = yamlio.read(path, []) or []
        hit = []
        for d in ds:
            if d.get('status') == 'decided' and (d.get('decided') or {}).get('tier'):
                d.pop('decided')
                d['status'] = 'pending'
                hit.append(d['id'])
        decide.save(path, ds, hit)
    for path in (root / 'halls').glob('*/teaching.yaml'):
        t = path.read_text(encoding='utf-8')
        t2 = re.sub(r'^  reviewed:.*tier: (sim|internal).*\n', '', t, flags=re.M)
        if t2 != t:
            path.write_text(t2, encoding='utf-8')
    for path in (root / 'changes').glob('*/*.yaml'):              # 暫定答案開的、還沒套用的變更單也是「作答」的一部分
        d = yamlio.read(path)
        if d.get('tier') in ('sim', 'internal') and d.get('status') == 'proposed':
            path.unlink()
    _pristine_graph(root)
    return root


def _pristine_graph(root: Path) -> None:
    """知識圖譜：規則回到候選、節點的邊回到起草快照、圖譜決定清掉（外部專家答過的保留）。"""
    import json
    from foundry import yamlio
    rp = root / 'rules' / 'graph_rules.yaml'
    if rp.exists():
        data = yamlio.read(rp)
        for r in data.get('rules') or []:
            if (r.get('decided') or {}).get('tier') in ('sim', 'internal'):
                r['status'] = '候選'
                r.pop('decided'), r.pop('revise', None)
        yamlio.write(rp, data)
    for snap in (root / 'graph' / 'runs').glob('*/draft-*.json'):
        hall = snap.parent.name
        draft = json.loads(snap.read_text(encoding='utf-8'))['nodes']
        for p in (root / 'halls' / hall / 'graph').glob('LP-*.yaml'):
            n = yamlio.read(p)
            edges = [e for k in ('prereqs', 'tools', 'starts') for e in n.get(k) or []] + (n.get('rejected') or [])
            if n['id'] not in draft or any((e.get('judged') or {}).get('tier') == 'expert' for e in edges):
                continue
            n.update(draft[n['id']])
            n.pop('rejected', None)
            n['status'] = '草稿'
            yamlio.write(p, n)
        dp = root / 'halls' / hall / 'graph' / 'decisions.yaml'
        if dp.exists():
            d = yamlio.read(dp, {}) or {}
            d['decisions'] = [x for x in d.get('decisions') or [] if x.get('tier') == 'expert']
            yamlio.write(dp, d)


def revive(root: Path) -> Path:
    """把退出把關的 V2、V3 頁面請回來。維護流程（變更單、發布、退版、重查、品質審查）的測試一直拿它們當真實內容，
    流程本身沒變，所以照舊；「現在的設定」另外在 test_v5.py 用沒改過的設定測。"""
    import re
    p = root / 'foundry.yaml'
    p.write_text(re.sub(r'^    retired: true\n', '', p.read_text(encoding='utf-8'), flags=re.M), encoding='utf-8')
    return root


@pytest.fixture(scope='session')
def clean_root(tmp_path_factory):
    """整個測試階段共用、唯讀的未作答副本（舊頁面請回來，見 revive）。"""
    return revive(pristine(_copy(tmp_path_factory.mktemp('repo'))))


@pytest.fixture(scope='session')
def halls(clean_root):
    return {k: load_hall(k, clean_root) for k in ('semi', 'quantum')}


@pytest.fixture(scope='session')
def gate_results(halls):
    from foundry.gate import run_hall
    return {k: run_hall(h) for k, h in halls.items()}


@pytest.fixture
def sandbox(tmp_path):
    """一份可以亂改、還沒有人作答的 repo 副本（不含 .git）：發布、退版、變更單、決策卡回覆都在這裡試。"""
    return revive(pristine(_copy(tmp_path)))


@pytest.fixture
def sandbox_v5(tmp_path):
    """和 sandbox 一樣，但設定照現在的：V2、V3 已退出把關。"""
    return pristine(_copy(tmp_path))
