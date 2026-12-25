# 役職ページの能力の説明に付ける画像 (src/assets/buttons/) を NoS のソースから作る
#   python tools/button-images.py <NebulaPluginNova のパス> [--check]
# 1. 本体のヘルプ画面が能力の説明に付けている画像を、ソースの定義をたどって見つけ、Wiki に書き出す。
#    どの能力にどの画像が当たるかは src/data/help-images.json に書き残す
# 2. それ以外の Wiki の画像は、本体の同じ名前の画像と比べ、絵が変わっていたら上書きする
# 3. ソースからたどれなかった画像と、どのページにも出していない画像を一覧にする
# --check を付けると、ファイルを書き換えずに、本体と違うところや、ページに出していない画像があれば失敗で終わる（CI 用）
#
# 画像の場所や名前は、このファイルには書かない。本体のソースが変われば、出てくる画像も変わる。
import io
import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

NOVA = Path(sys.argv[1])
CHECK = '--check' in sys.argv[2:]
RESOURCES = NOVA / 'Resources'
ROOT = Path(__file__).resolve().parent.parent
BUTTONS = ROOT / 'src/assets/buttons'
PAGES = ROOT / 'src/pages'
MANIFEST = ROOT / 'src/data/help-images.json'

CLASS_RE = re.compile(r'\b(?:class|struct|record)\s+(\w+)')
FIELD_RE = re.compile(r'\b(\w+)\s*(?:\{[^{}]*\}\s*)?(?:=>|=(?![=>]))\s*')
METHOD_RE = re.compile(r'\b(\w+)\s*\(\s*(?:[\w<>\[\]?.]+\s+(\w+))?\s*\)\s*=>\s*')
HELP_RE = re.compile(r'yield return new\(')
RESOURCE_RE = re.compile(r'"Nebula\.Resources\.([\w.]+)\.png"')
KEY_RE = re.compile(r'"(role\.[\w.]+)"')
PAIRS = {'(': ')', '[': ']', '{': '}'}


# ---- C# の式を、かっこと文字列を見ながら区切る ----

def scan(text, pos, stops):
    """pos から読み進め、かっこの外で stops のどれかに当たった位置を返す。閉じかっこが余ったら、そこで止まる"""
    depth = []
    i, end = pos, min(len(text), pos + 8000)
    while i < end:
        c = text[i]
        if c == '"':
            i += 1
            while i < end and text[i] != '"':
                i += 2 if text[i] == '\\' else 1
        elif c == "'" and text[i + 2:i + 3] == "'":
            i += 2
        elif c == "'" and text[i + 1:i + 2] == '\\':
            i += 3
        elif c in PAIRS:
            depth.append(PAIRS[c])
        elif depth and c == depth[-1]:
            depth.pop()
        elif not depth and (c in stops or c in ')]}'):
            return i
        i += 1
    return end


def split_args(text):
    out, pos = [], 0
    while pos <= len(text):
        end = scan(text, pos, ',')
        out.append(text[pos:end].strip())
        pos = end + 1
    return [a for a in out if a]


# ---- ソースを読み、クラスごとに「名前 = 式」を集める ----

class Scope:
    def __init__(self, file, name, text):
        self.file, self.name = file, name
        self.fields, self.methods = {}, {}
        for m in METHOD_RE.finditer(text):
            self.methods.setdefault(m.group(1), []).append((m.group(2), text[m.end():scan(text, m.end(), ';')]))
        for m in FIELD_RE.finditer(text):
            self.fields.setdefault(m.group(1), []).append(text[m.end():scan(text, m.end(), ';')])


def read_sources():
    scopes, helps = [], []
    for file in sorted(NOVA.rglob('*.cs')):
        if {'bin', 'obj'} & set(file.relative_to(NOVA).parts):
            continue
        text = file.read_text(encoding='utf-8-sig', errors='replace')
        heads = list(CLASS_RE.finditer(text))
        for i, head in enumerate(heads):
            body = text[head.start(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
            scope = Scope(file, head.group(1), body)
            scopes.append(scope)
            for m in HELP_RE.finditer(body):
                args = split_args(body[m.end():scan(body, m.end(), ')')])
                keys = KEY_RE.findall(','.join(args[1:]))
                # 1つめが文字列のものは、説明文の差し替えで、画像ではない
                if len(args) >= 2 and keys and not args[0].startswith('"'):
                    helps.append((scope, args[0], keys))
    return scopes, helps


class Resolver:
    """式をたどって、(画像のリソース名, 分割, 何コマ目か) の組を返す"""

    def __init__(self, scopes):
        self.scopes = scopes
        self.by_file = {}
        for s in scopes:
            self.by_file.setdefault(s.file, []).append(s)

    def candidates(self, parts, scope):
        """名前が指していそうなクラスを、近い順に並べる"""
        same_file = self.by_file[scope.file]
        if len(parts) == 1:
            return [scope] + [s for s in same_file if s is not scope]
        owner, outer = parts[-2], set(parts[:-2])
        named = [s for s in self.scopes if s.name == owner]
        files = []
        for s in sorted(named, key=lambda s: (s.file != scope.file, not (outer & ({s.file.stem} | {x.name for x in self.by_file[s.file]})))):
            if s.file not in files:
                files.append(s.file)
        out = []
        for f in files:
            out += [s for s in self.by_file[f] if s.name == owner] + [s for s in self.by_file[f] if s.name != owner]
        return out

    def resolve(self, expr, scope, depth=0):
        expr = expr.strip()
        if depth > 16 or not expr:
            return []
        if expr.startswith('(') and scan(expr, 0, '') == len(expr) and scan(expr[1:], 0, ')') == len(expr) - 2:
            return self.resolve(expr[1:-1], scope, depth + 1)
        # 条件 ? A : B は両方をたどる
        q = scan(expr, 0, '?')
        if q < len(expr) and '"' not in expr[:q] and expr[q + 1:q + 2] not in ('.', '?', '['):
            colon = q + 1 + scan(expr[q + 1:], 0, ':')
            return self.resolve(expr[q + 1:colon], scope, depth + 1) + self.resolve(expr[colon + 1:], scope, depth + 1)
        m = re.fullmatch(r'\(\s*\)\s*=>\s*(.+)', expr, re.S)
        if m:
            return self.resolve(m.group(1), scope, depth + 1)
        # 後ろに付いた .AsLoader(n) や [n] は、何コマ目かの指定
        m = re.fullmatch(r'(.+)\.AsLoader\(\s*(\d+)\s*\)', expr, re.S)
        if m:
            return [(res, grid, int(m.group(2))) for res, grid, _ in self.resolve(m.group(1), scope, depth + 1)]
        m = re.fullmatch(r'([\w.]+)\[\s*(\d+)\s*\]', expr)
        if m:
            index = int(m.group(2))
            for other, init in self.lookup(m.group(1).split('.'), scope, 'fields'):
                init = init.strip()
                start = init.find('[') if init.startswith('[') else init.find('{') if init.startswith('new') else -1
                if start >= 0:
                    items = split_args(init[start + 1:scan(init, start + 1, ']}')])
                    found = self.resolve(items[index], other, depth + 1) if index < len(items) else []
                else:
                    found = [(res, grid, index) for res, grid, _ in self.resolve(init, other, depth + 1)]
                if found:
                    return found
            return []
        m = re.fullmatch(r'(.+)\.(?!AsLoader)\w+\([^()]*\)', expr, re.S)
        if m and scan(expr, 0, '') == len(expr) and RESOURCE_RE.search(m.group(1)):
            return self.resolve(m.group(1), scope, depth + 1)
        # 画像を直接読んでいるところ
        m = RESOURCE_RE.search(expr)
        if m:
            args = split_args(expr[m.end():m.end() + scan(expr[m.end():], 0, ')')])
            numbers = [int(a) for a in args[1:] if a.isdigit()]
            head = expr[:m.start()]
            grid = None
            if 'XOnlyDividedSpriteLoader' in head and numbers:
                grid = (numbers[0], 0, 'true' in args)
            elif 'DividedSpriteLoader' in head and len(numbers) >= 2:
                grid = (numbers[0], numbers[1], 'true' in args)
            return [(m.group(1), grid, None)]
        # 名前(引数) は、その関数の中身を引数を入れてたどる。関数でなければ引数のほうをたどる
        m = re.fullmatch(r'((?:new\s+)?[\w.<>]+)\s*\((.*)\)', expr, re.S)
        if m:
            args = split_args(m.group(2))
            if not m.group(1).startswith('new'):
                for other, (param, body) in self.lookup(m.group(1).split('.'), scope, 'methods'):
                    if param and args:
                        body = re.sub(rf'\b{param}\b', args[0], body)
                    found = self.resolve(body, other, depth + 1)
                    if found:
                        return found
            for a in args:
                found = self.resolve(a, scope, depth + 1)
                if found:
                    return found
            return []
        if re.fullmatch(r'[\w.]+', expr) and not expr[0].isdigit():
            for other, init in self.lookup(expr.split('.'), scope, 'fields'):
                found = self.resolve(init, other, depth + 1)
                if found:
                    return found
        return []

    def lookup(self, parts, scope, kind):
        for s in self.candidates(parts, scope):
            for value in getattr(s, kind).get(parts[-1], []):
                yield s, value


# ---- 画像を書き出す ----

def resource_file(resource):
    parts = resource.split('.')
    folder = RESOURCES.joinpath(*parts[:-1])
    hits = [p for p in folder.glob('*.png') if p.stem.lower() == parts[-1].lower()] if folder.is_dir() else []
    return hits[0] if hits else None


def wiki_name(resource, index=None):
    """Buttons.SnatchButton -> snatchButton.png、MeetingButtons の 6 コマ目 -> meetingButtons-6.png"""
    parts = resource.split('.')
    name = ''.join(parts[1:] if parts[0] == 'Buttons' and len(parts) > 1 else parts)
    name = re.sub(r'^[A-Z]+(?=[A-Z][a-z0-9]|$)|^[A-Z]', lambda m: m.group().lower(), name)
    return f'{name}.png' if index is None else f'{name}-{index}.png'


def render(file, grid, index):
    """Wiki に置く PNG の中身を返す。そのまま使える絵は、本体のファイルをそのまま返す"""
    image = Image.open(file).convert('RGBA')
    if grid is None and image.width == image.height and image.width >= 100:
        return file.read_bytes()
    if grid is not None:
        x, y, is_size = grid
        w = x if is_size else image.width // x
        h = image.height if not y else y if is_size else image.height // y
        cols = image.width // w
        left, top = ((index or 0) % cols) * w, ((index or 0) // cols) * h
        image = image.crop((left, top, left + w, top + h))
    # 絵のまわりの余白を落として正方形の中央に置く。小さい絵は2倍に引き伸ばす
    image = image.crop(image.getbbox())
    if max(image.size) < 100:
        image = image.resize((image.width * 2, image.height * 2), Image.LANCZOS)
    side = max(max(image.size) + 16, 120)
    canvas = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    canvas.alpha_composite(image, ((side - image.width) // 2, (side - image.height) // 2))
    out = io.BytesIO()
    canvas.save(out, 'PNG', optimize=True)
    return out.getvalue()


def same_picture(a, b):
    a, b = [Image.open(io.BytesIO(x) if isinstance(x, bytes) else x).convert('RGBA') for x in (a, b)]
    if a.size != b.size:
        return False
    pa, pb = [np.asarray(x).astype(int) for x in (a, b)]
    pa[pa[..., 3] == 0] = 0  # 透明なところの色は見た目に関わらない
    pb[pb[..., 3] == 0] = 0
    return np.abs(pa - pb).mean() < 1


def main():
    scopes, helps = read_sources()
    resolver = Resolver(scopes)
    changed, manifest, unknown, made = [], {}, [], {}
    for scope, expr, keys in helps:
        found = []
        for resource, grid, index in resolver.resolve(expr, scope):
            file = resource_file(resource)
            if file:
                name = wiki_name(resource, index if grid else None)
                made[name] = (file, grid, index)
                found.append(name)
        if not found:
            unknown.append(f'  {keys[0]:44} {scope.file.name}: {expr}')
        for key in keys:
            manifest[key] = sorted(set(manifest.get(key, []) + found))

    for name, (file, grid, index) in sorted(made.items()):
        data, target = render(file, grid, index), BUTTONS / name
        if not target.exists() or not same_picture(target, data):
            changed.append(f'{name} <- {file.relative_to(NOVA).as_posix()}' + (f' の {index} コマ目' if grid else ''))
            if not CHECK:
                target.write_bytes(data)

    # ヘルプに出ない画像は、本体の同じ名前の画像と比べる
    game = {wiki_name('.'.join(p.relative_to(RESOURCES).with_suffix('').parts)).lower(): p for p in RESOURCES.rglob('*.png')}
    for target in sorted(BUTTONS.glob('*.png')):
        if target.name in made:
            continue
        file = game.get(target.name.lower())
        if not file:
            print(f'本体に無い: {target.name}')
        elif not same_picture(target, file):
            changed.append(f'{target.name} <- {file.relative_to(NOVA).as_posix()}')
            if not CHECK:
                target.write_bytes(file.read_bytes())

    text = json.dumps(dict(sorted(manifest.items())), ensure_ascii=False, indent=1) + '\n'
    if not MANIFEST.exists() or MANIFEST.read_text(encoding='utf-8') != text:
        changed.append(f'{MANIFEST.relative_to(ROOT).as_posix()}')
        if not CHECK:
            MANIFEST.write_text(text, encoding='utf-8', newline='')

    for line in changed:
        print(f'{"古い" if CHECK else "更新"}: {line}')
    pages = ''.join(p.read_text(encoding='utf-8') for p in PAGES.rglob('*.astro'))
    unused = [f'  {name:36} {", ".join(k for k, v in sorted(manifest.items()) if name in v)}'
              for name in sorted(made) if f'/buttons/{name}' not in pages]
    if unused:
        print('本体のヘルプにあって、どのページにも出していない画像:')
        print('\n'.join(unused))
    if unknown:
        print('ソースから画像をたどれなかったもの（Among Us 本体の絵など）:')
        print('\n'.join(unknown))
    if CHECK and changed:
        sys.exit(f'本体と違うところが {len(changed)} 件あります。--check を外して流すと、本体に合わせて書き換えます')
    if CHECK and unused:
        sys.exit(f'本体のヘルプにあって、どのページにも出していない画像が {len(unused)} 枚あります')


main()
