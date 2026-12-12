"""指令：CI 在新取下來的 repo 跑，輸出資料夾還不存在。"""
from foundry.cli import main


def test_gate_and_triage_write_json_into_missing_folder(tmp_path):
    out = tmp_path / 'not' / 'yet' / 'gate.json'
    assert main(['gate', '--hall', 'quantum', '--json', str(out)]) == 0
    assert out.exists()
    out2 = tmp_path / 'other' / 'triage.json'
    main(['triage', '--hall', 'quantum', '--json', str(out2)])
    assert out2.exists()
