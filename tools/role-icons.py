# 役職アイコンのスプライトを NoS のソースから作り直す
#   python tools/role-icons.py <NebulaPluginNova のパス> [nebula_asset のパス]
# src/assets/roleicons.webp を書き出し、src/data/roles.json と pageless.json の ix / iy を更新する
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import UnityPy
from PIL import Image

NOVA = Path(sys.argv[1])
BUNDLE = Path(sys.argv[2]) if len(sys.argv) > 2 else NOVA / 'Resources/Assets/nebula_asset'
ROOT = Path(__file__).resolve().parent.parent
ROLES_JSON = ROOT / 'src/data/roles.json'
# 設定で配役されず、Wiki にページの無い役職（手で書いたデータ）。アイコンは roles.json のあとに並べる
PAGELESS_JSON = ROOT / 'src/data/pageless.json'
SPRITE = ROOT / 'src/assets/roleicons.webp'

CELL, COLS = 120, 12
IMP, CREW, WHITE = '#FF1919', '#8CFFFF', '#FFFFFF'
# 輪郭線の太さ。本体の RoleIcon.GetRoleIconMaterial に渡す outline と同じ数字で、大きいほど太い。
# 本体は設定画面で 0.8、ヘルプの役職詳細で 0.6、文中のアイコンで 0.45 を使っている
OUTLINE = 0.45
FALLBACK = {'crew': 'crewmate', 'imp': 'impostor', 'neu': 'neutral', 'mod': 'modifier', 'ghost': 'ghostrole'}
# Wiki の ID とゲーム内の名前が違うもの
ALIAS = {'immoralist': 'spectreImmoralist'}
# ゲームとは別の絵を使うもの。スカーレット ラバーはゲームではスカーレットの絵だが、Wiki では見分けられるよう専用の絵にする
ICON_OVERRIDE = {'modifiers/scarletLover': 'scarletlover'}


def load_icons():
    env = UnityPy.load(str(BUNDLE))
    icons = {}
    for path, obj in env.container.items():
        if '/sprites/icons/' in path.lower() and path.lower().endswith('.png'):
            data = obj.read()
            if hasattr(data, 'image'):
                icons[Path(path).stem.lower()] = data.image.convert('RGBA')
    return icons


CLASS_RE = re.compile(r'^(?:public |internal )?(?:static |sealed |abstract )*class (\w+)', re.M)
STR = r'"([\w.]+)"'
NAME_RE = re.compile(rf'\bbase\(\s*(?:\w+\s*\?\s*{STR}\s*:\s*{STR}|{STR})\s*,\s*("[A-Z0-9]{{2,4}}")?')
INTERNAL_RE = re.compile(rf'InternalName\s*=>\s*(?:\w+\s*\?\s*{STR}\s*:\s*{STR}|{STR})')
FIELD_RE = re.compile(r'(\w+)\s*=\s*new NebulaSpriteLoader\("[^"]*/Icons/([\w.]+)\.png"\)')
ICON_RE = re.compile(r'DefinedAssignable\.IconImage\s*=>\s*([^;]+);')
COLOR_RE = re.compile(r'DefinedAssignable\.IconColor\s*=>\s*\(\s*([\w.]+(?:\([^)]*\))?)\s*,\s*([\w.]+(?:\([^)]*\))?)\s*\)')


def parse_classes():
    classes = {}
    for file in (NOVA / 'Roles').rglob('*.cs'):
        text = file.read_text(encoding='utf-8-sig')
        heads = list(CLASS_RE.finditer(text))
        for i, head in enumerate(heads):
            body = text[head.start(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
            m = NAME_RE.search(body)
            if not m:
                continue
            evil, nice, single, code = m.groups()
            names = [n for n in (evil, nice, single) if n]
            internal = INTERNAL_RE.search(body)
            icon = ICON_RE.search(body)
            color = COLOR_RE.search(body)
            classes[f'{file.parent.name}/{file.stem}:{head.group(1)}'] = {
                'cls': head.group(1),
                'names': names,
                'evil': evil,
                'modifier': code is not None,
                'internal': [n for n in internal.groups() if n] if internal else None,
                'fields': dict(FIELD_RE.findall(body)),
                'icon': icon.group(1).strip() if icon else None,
                'color': color.groups() if color else None,
            }
    return classes


def color_of(expr):
    if 'ImpostorColor' in expr:
        return IMP
    if 'CrewmateColor' in expr:
        return CREW
    m = re.search(r'new\((\d+),\s*(\d+),\s*(\d+)', expr)
    return '#%02X%02X%02X' % tuple(map(int, m.groups())) if m else None


def by_name(classes, name):
    hits = [k for k, c in classes.items() if c['cls'] == name]
    return ([k for k in hits if not classes[k]['modifier']] or hits or [None])[0]


def resolve_icon(classes, cls, name, icons, seen=()):
    c = classes[cls]
    expr = c['icon']
    if expr and cls not in seen:
        seen = (*seen, cls)
        m = re.fullmatch(r'(?:(\w+)\.)?(IconImage|iconImage)', expr)
        if m:
            owner = by_name(classes, m.group(1)) if m.group(1) else cls
            if owner and m.group(2) in classes[owner]['fields']:
                return classes[owner]['fields'][m.group(2)].lower()
        m = re.search(r'(\w+)\.MyRole\.GetRoleIcon\(\)', expr)
        other = by_name(classes, m.group(1)) if m else None
        if other:
            return resolve_icon(classes, other, classes[other]['names'][0], icons, seen)
    internal = c['internal']
    if internal:
        name = internal[0] if len(internal) == 1 or name == c['evil'] else internal[1]
    return name.lower() if name.lower() in icons else None


def find_class(classes, role_id):
    group, name = role_id.split('/')
    name = ALIAS.get(name, name).lower()
    hits = [k for k, c in classes.items() if name in (n.lower() for n in c['names'])]
    if len(hits) > 1:
        hits = [k for k in hits if classes[k]['modifier'] == (group == 'modifiers')] or hits
    return hits[0] if hits else None


def recolor(icon, main, sub):
    a = np.asarray(icon).astype(float) / 255
    r, g, b, alpha = a[..., 0:1], a[..., 1:2], a[..., 2:3], a[..., 3]
    rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
    # ゲームのシェーダーと同じく、赤をメインの色、緑をサブの色に置き換えて 2 割白に寄せる
    col = np.clip(r * (rgb(main) * 0.8 + 0.2) + g * (rgb(sub) * 0.8 + 0.2) + b, 0, 1)
    edge = (r + g + b)[..., 0] < 0.15
    # 元の絵の輪郭は外へ向かって薄くなっている。本体と同じく 1.07 - outline より薄いところを切り落とす
    alpha = np.where(edge, np.clip((alpha - (1.07 - OUTLINE)) / 0.15, 0, 1), alpha)
    return Image.fromarray((np.dstack([col, alpha[..., None]]) * 255).astype('uint8'), 'RGBA')


def main():
    icons = load_icons()
    classes = parse_classes()
    files = [ROLES_JSON, PAGELESS_JSON]
    loaded = [json.loads(f.read_text(encoding='utf-8')) for f in files]
    roles = [role for part in loaded for role in part]

    cells, pos, report = [], {}, []
    for role in roles:
        cls = find_class(classes, role['id'])
        name = role['id'].split('/')[1]
        icon = resolve_icon(classes, cls, ALIAS.get(name, name), icons) if cls else None
        icon = ICON_OVERRIDE.get(role['id']) or icon or FALLBACK[role['f']]
        main_color, sub_color = role['c'], WHITE
        if cls and classes[cls]['color']:
            main_color = color_of(classes[cls]['color'][0]) or main_color
            sub_color = color_of(classes[cls]['color'][1]) or sub_color
        key = (icon, main_color.upper(), sub_color.upper())
        if key not in pos:
            pos[key] = len(cells)
            cells.append(key)
        role['_cell'] = pos[key]
        report.append(f'{role["id"]:32} {cls or "-":28} {icon}')

    rows = (len(cells) + COLS - 1) // COLS
    sheet = Image.new('RGBA', (CELL * COLS, CELL * rows), (0, 0, 0, 0))
    for i, (icon, main_color, sub_color) in enumerate(cells):
        im = recolor(icons[icon], main_color, sub_color)
        im.thumbnail((CELL, CELL), Image.LANCZOS)
        x, y = (i % COLS) * CELL, (i // COLS) * CELL
        sheet.alpha_composite(im, (x + (CELL - im.width) // 2, y + (CELL - im.height) // 2))
    sheet.save(SPRITE, quality=90, method=6)

    # ix / iy の値だけ書き換えて、ほかの差分を出さない
    for file, part in zip(files, loaded):
        text = file.read_text(encoding='utf-8')
        for role in part:
            x, y = (role['_cell'] % COLS) * CELL, (role['_cell'] // COLS) * CELL
            start = text.index(f'"id": "{role["id"]}"')
            end = text.index('}', start)
            block = re.sub(r'"ix": -?\d+', f'"ix": {x}', text[start:end])
            block = re.sub(r'"iy": -?\d+', f'"iy": {y}', block)
            text = text[:start] + block + text[end:]
        file.write_text(text, encoding='utf-8', newline='')

    print('\n'.join(report))
    print(f'{len(cells)} cells, {sheet.size}, {os.path.getsize(SPRITE)} bytes')


main()
