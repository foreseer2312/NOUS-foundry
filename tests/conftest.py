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
    for name in ('rules/precedents.yaml', 'rules/calibrated.yaml', 'data/metrics/calibration.jsonl'):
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
    return root


@pytest.fixture(scope='session')
def clean_root(tmp_path_factory):
    """整個測試階段共用、唯讀的未作答副本。"""
    return pristine(_copy(tmp_path_factory.mktemp('repo')))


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
    return pristine(_copy(tmp_path))
