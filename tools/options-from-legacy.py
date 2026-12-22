#!/usr/bin/env python3
"""旧サイトの本文（legacy/assignables/*/*.dat）から、役職ごとの設定項目を src/data/options.json に書き出す。

使い方: python3 tools/options-from-legacy.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'legacy' / 'assignables'
OUT = ROOT / 'src' / 'data' / 'options.json'


def clean(text: str) -> str:
    # 旧サイト独自の <w>（注意書き）だけ置き換える。<br> <b> <u> はそのまま使う
    text = re.sub(r'<(/?)w>', lambda m: '</strong>' if m.group(1) else '<strong>', text)
    return text.strip()


def options(path: Path):
    rows, inside = [], False
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line.startswith('*'):
            inside = line == '*configurations'
            continue
        if inside and '|' in line:
            name, desc = line.split('|', 1)
            rows.append({'name': name.strip(), 'desc': clean(desc)})
    return rows


result = {}
for path in sorted(SRC.glob('*/*.dat')):
    rows = options(path)
    if rows:
        result[f'{path.parent.name}/{path.stem}'] = rows

OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(f'{len(result)} 役職、{sum(len(v) for v in result.values())} 項目を {OUT.relative_to(ROOT)} に書き出しました')
