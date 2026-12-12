"""YAML 讀寫：照 YAML 1.2 的規則，只有 true/false 是布林。
YAML 1.1 會把 off、on、yes、no 讀成布林；參數名 off（關斷電壓）就是這樣出事的。"""
from __future__ import annotations

import re
from pathlib import Path

import yaml


class Loader(yaml.SafeLoader):
    pass


Loader.yaml_implicit_resolvers = {k: [(tag, rx) for tag, rx in v if tag != 'tag:yaml.org,2002:bool']
                                  for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()}
Loader.add_implicit_resolver('tag:yaml.org,2002:bool', re.compile(r'^(?:true|True|TRUE|false|False|FALSE)$'),
                             list('tTfF'))


def load(text: str):
    return yaml.load(text, Loader=Loader)


def read(path: Path, default=None):
    path = Path(path)
    return load(path.read_text(encoding='utf-8')) if path.exists() else default


def dump(data) -> str:
    return yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=1000)


def write(path: Path, data) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(dump(data), encoding='utf-8')
