"""Fab 半導體館的題庫正本在 halls/semi/fab/：網頁上的 JS 是匯出的，內容和正本一樣。"""
from pathlib import Path

import pytest

from foundry import fab_src as F

ROOT = Path(__file__).resolve().parents[1]


def test_page_files_are_the_export():
    for p, text in F.files('semi').items():
        assert p.read_text(encoding='utf-8') == text, f'{p.name} 過期了，跑 python -m foundry fab build'


@pytest.mark.parametrize('name', list(F.OUT))
def test_page_runs_the_same_data_and_functions(name):
    """把匯出的 JS 真的跑起來再拆回去：資料、函式、原樣保留的程式，都和正本一樣。"""
    back = F.parse(ROOT / F.PAGE['semi'] / F.OUT[name], F.NAMES[name])
    back[0]['js'] = back[0]['js'].split('不要手改 */\n', 1)[1]
    assert back == F.load('semi')[name]


def test_emit_keeps_odd_keys_strings_and_numbers(tmp_path):
    v = {'0101': {0: 1}, 'a-b': "it's\n「好」\\", 'n': [1e-15, 6.02e23, -0.5, 3, True, None], 'f': {'$js': 'd => d.x * 2'}, 'e': {}, 'l': []}
    js = tmp_path / 'x.js'
    js.write_text('const X = ' + F.emit(v) + ';\nmodule.exports = { X };\n', encoding='utf-8')
    assert F.parse(js, ['X'])[1]['value'] == {'0101': {'0': 1}, 'a-b': v['a-b'], 'n': v['n'], 'f': v['f'], 'e': {}, 'l': []}


def test_function_must_be_an_arrow(tmp_path):
    js = tmp_path / 'x.js'
    js.write_text('const X = { f(d) { return 1; } };\nmodule.exports = { X };\n', encoding='utf-8')
    with pytest.raises(ValueError, match='箭頭函式'):
        F.parse(js, ['X'])
