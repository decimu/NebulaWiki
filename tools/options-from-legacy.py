#!/usr/bin/env python3
"""旧サイトの本文（legacy/assignables/*/*.dat）から、役職ごとの設定項目を src/data/options.json に書き出す。

tools/options-overrides.json に載っている役職は、そちら（ゲーム本体の言語ファイルから写した項目）を優先する。

使い方: python3 tools/options-from-legacy.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'legacy' / 'assignables'
OUT = ROOT / 'src' / 'data' / 'options.json'
OVERRIDES = ROOT / 'tools' / 'options-overrides.json'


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

overrides = json.loads(OVERRIDES.read_text(encoding='utf-8'))
for role, rows in overrides.items():
    if role.startswith('_'):
        continue
    legacy = {row['name']: row['desc'] for row in result.get(role, [])}
    merged = []
    for row in rows:
        desc = row['desc']
        if desc is None:
            desc = legacy.get(row.get('legacy', row['name']))
            if desc is None:
                raise SystemExit(f"{role}: 旧サイトに「{row.get('legacy', row['name'])}」がありません")
        merged.append({'name': row['name'], 'desc': desc})
    result[role] = merged

# ほかのツールと同じく、Windows でも LF で書き出す（.gitattributes と合わせる）
OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
print(f'{len(result)} 役職、{sum(len(v) for v in result.values())} 項目を {OUT.relative_to(ROOT)} に書き出しました')
