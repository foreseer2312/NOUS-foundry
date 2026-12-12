import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from foundry.model import load_hall  # noqa: E402


@pytest.fixture(scope='session')
def halls():
    return {k: load_hall(k) for k in ('semi', 'quantum')}


@pytest.fixture(scope='session')
def gate_results(halls):
    from foundry.gate import run_hall
    return {k: run_hall(h) for k, h in halls.items()}


@pytest.fixture
def sandbox(tmp_path):
    """一份可以亂改的 repo 副本（不含 .git）：發布、退版、變更單、決策卡回覆都在這裡試。"""
    for name in ('foundry.yaml', 'rules', 'templates', 'sources', 'halls', 'data', 'batches', 'changes'):
        src = ROOT / name
        if not src.exists():
            continue
        if src.is_dir():
            shutil.copytree(src, tmp_path / name)
        else:
            shutil.copy(src, tmp_path / name)
    return tmp_path
