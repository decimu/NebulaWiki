# 役職ページのボタン画像 (src/assets/buttons/) を NoS のソースと突き合わせる
#   python tools/button-images.py <NebulaPluginNova のパス> [--check]
# 1. Wiki にある画像を本体の同じ名前の画像と比べ、絵が変わっていたら本体のもので上書きする
# 2. 本体の絵を切り出したり色付けしたりして作る画像 (DERIVED) を作り直す
# 3. 本体のヘルプ画面が能力の説明に付けている画像のうち、Wiki に無いものを一覧にする
# --check を付けると、1 と 2 でファイルを書き換えずに、古い画像があれば失敗で終わる（CI 用）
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

# Wiki のファイル名と本体のファイル名が違うもの
ALIAS = {'buskerPseudocideButton.png': 'Buttons/BuskPseudocideButton.png',
         'buskerReviveButton.png': 'Buttons/BuskReviveButton.png'}
# 本体の絵をそのままでは使えないもの。{Wiki のファイル名: (本体のファイル, コマ, 色付け)}
#   コマ: 1枚に並んだ絵から切り出すときの (横の数, 縦の数, 何コマ目か)。本体の DividedSpriteLoader と同じ数え方で、左上が 0
#   色付け: 'player' は赤をプレイヤーの色、青をその影の色に置き換える。'tint' は白い絵をプレイヤーの色で塗る
# どれも余白を落として正方形の中央に置き、小さい絵は2倍に引き伸ばす
DERIVED = {
    'devouredCorpse.png': ('DevouredCorpse.png', None, 'player'),
    'bloodPuddle.png': ('BloodPuddle.png', None, 'tint'),
    'balloonConsole.png': ('Balloon/Console.png', None, None),
    'killTrapBroken.png': ('KillTrapBroken.png', None, None),
    'meetingNoSignalPlayer.png': ('MeetingNoSignalPlayer.png', None, None),
    'minimapCrewmate.png': ('Documents/MinimapCrewmate.png', None, None),
    'spectreDish.png': ('SpectreDish.png', (2, 1, 1), None),
    'hadarEvidence.png': ('HadarEvidence.png', (3, 1, 0), None),
    'depoisonBox.png': ('DepoisonConsole.png', (2, 1, 0), None),
    'plaguePod.png': ('PlaguePod.png', (5, 2, 1), None),
    'meetingJusticeIcon.png': ('MeetingButtons.png', (5, 2, 2), None),
    'meetingSnatchIcon.png': ('MeetingButtons.png', (5, 2, 6), None),
    'meetingJammingIcon.png': ('MeetingButtons.png', (5, 2, 7), None),
    'meetingSwapIcon.png': ('MeetingButtons.png', (5, 2, 8), None),
}
# Among Us の赤 (Palette.PlayerColors[0] / ShadowColors[0])
PLAYER_BODY, PLAYER_SHADOW = '#C51111', '#7A0838'
# 本体のヘルプの画像のうち、ソースの書き方が込み入っていて、このツールではファイルまでたどれないもの。
# {言語ファイルのキー: Wiki のファイル名}。None は Wiki に載せないもの
TRACED = {
    'role.swapper.ability.swap': 'meetingSwapIcon.png',
    'role.snatcher.ability.snatch.meeting': 'meetingSnatchIcon.png',
    'role.fixer.ability.jamming': 'meetingJammingIcon.png',
    'role.justice.ability.meeting': 'meetingJusticeIcon.png',
    # トラップは、設置物の絵の代わりに設置ボタンの絵を載せている
    'role.trapper.ability.accelTrap': 'accelTrapButton.png',
    'role.trapper.ability.decelTrap': 'decelTrapButton.png',
    'role.niceTrapper.ability.commTrap': 'commTrapButton.png',
    'role.evilTrapper.ability.killTrap': 'killTrapButton.png',
    'role.evilTrapper.ability.killTrapBroken': 'killTrapBroken.png',
    'role.necromancer.ability.drag': 'dragAndDropButton.png',
    'role.jester.ability.drag': 'dragAndDropButton.png',
    'role.sheriff.ability.seal': 'lockedButton.png',
    'role.vanity.ability.kill': 'sheriffKillButton.png',
    'role.raider.ability.kill': 'vanillaKillButton.png',
    'role.sniper.ability.kill': 'vanillaKillButton.png',
    'role.zeal.ability.kill': 'vanillaKillButton.png',
    'role.creeping.ability.depoison': 'depoisonBox.png',
    'role.evilTracker.ability.track.minimap': 'minimapCrewmate.png',
    'role.hadar.ability.evidence': 'hadarEvidence.png',
    'role.havoc.ability.devouredCorpse': 'devouredCorpse.png',
    'role.plague.ability.plant': 'plaguePod.png',
    # Among Us 本体の絵（バイタルのボタン）で、NoS のソースには入っていない
    'role.doctor.ability.vital': None,
}

HELP_RE = re.compile(r'yield return new\(\s*([^,]+?)\s*,\s*"(role\.[\w.]+)"')
FIELD_RE = re.compile(r'(\w+)\s*=\s*(?:new\s+)?[\w.]*\(\s*"Nebula\.Resources\.([\w.]+?)\.png"')


def game_file(name):
    if name in ALIAS:
        return RESOURCES / ALIAS[name]
    # ボタンは Resources/Buttons/ に、それ以外の絵は Resources/ の直下にある
    for folder in (RESOURCES / 'Buttons', RESOURCES):
        hits = [p for p in folder.glob('*.png') if p.name.lower() == name.lower()]
        if hits:
            return hits[0]
    return None


def pixels(image):
    a = np.asarray(image.convert('RGBA')).astype(int)
    a[a[..., 3] == 0] = 0  # 透明なところの色は見た目に関わらない
    return a


def same_picture(a, b):
    return a.size == b.size and np.abs(pixels(a) - pixels(b)).mean() < 1


def derived(source, cell, color):
    image = Image.open(RESOURCES / source).convert('RGBA')
    if cell:
        cols, rows, index = cell
        w, h = image.width // cols, image.height // rows
        x, y = (index % cols) * w, (index // cols) * h
        image = image.crop((x, y, x + w, y + h))
    a = np.asarray(image).astype(float) / 255
    rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
    r, g, b = a[..., 0:1], a[..., 1:2], a[..., 2:3]
    col = a[..., :3]
    if color == 'player':
        # 3色に共通する明るさは灰色として残し、赤と青の余りをプレイヤーの色と影の色に置き換える
        gray = np.minimum(np.minimum(r, g), b)
        col = np.clip(gray + (r - gray) * rgb(PLAYER_BODY) + (b - gray) * rgb(PLAYER_SHADOW) + (g - gray), 0, 1)
    elif color == 'tint':
        col = col * rgb(PLAYER_BODY)
    out = Image.fromarray((np.dstack([col, a[..., 3:4]]) * 255).astype('uint8'), 'RGBA')
    # 絵のまわりの余白を落とし、正方形の中央に置く
    out = out.crop(out.getbbox())
    if max(out.size) < 100:
        out = out.resize((out.width * 2, out.height * 2), Image.LANCZOS)
    side = max(max(out.size) + 16, 120)
    canvas = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    canvas.alpha_composite(out, ((side - out.width) // 2, (side - out.height) // 2))
    return canvas


def update_images():
    stale = 0
    for file in sorted(BUTTONS.glob('*.png')):
        if file.name in DERIVED:
            continue
        source = game_file(file.name)
        if not source:
            print(f'本体に無い: {file.name}')
        elif not same_picture(Image.open(file), Image.open(source)):
            stale += 1
            if not CHECK:
                file.write_bytes(source.read_bytes())
            print(f'{"古い" if CHECK else "更新"}: {file.name} <- {source.relative_to(NOVA).as_posix()}')
    for name, (source, cell, color) in DERIVED.items():
        image = derived(source, cell, color)
        file = BUTTONS / name
        if not file.exists() or not same_picture(Image.open(file), image):
            stale += 1
            if not CHECK:
                image.save(file, optimize=True)
            print(f'{"古い" if CHECK else "更新"}: {name} <- Resources/{source}（加工）')
    return stale


def report_help_images():
    wiki = {p.name.lower() for p in BUTTONS.glob('*.png')}
    wiki |= {Path(v).name.lower() for k, v in ALIAS.items() if k.lower() in wiki}
    wiki |= {Path(source).name.lower() for name, (source, _, _) in DERIVED.items() if name.lower() in wiki}
    texts = {f: f.read_text(encoding='utf-8-sig') for f in sorted((NOVA / 'Roles').rglob('*.cs'))}
    fields = {}
    for text in texts.values():
        for name, resource in FIELD_RE.findall(text):
            fields.setdefault(name, set()).add(resource.split('.')[-1] + '.png')
    missing, unknown = [], []
    for file, text in texts.items():
        for expr, key in HELP_RE.findall(text):
            names = set().union(*[fields[w] for w in re.findall(r'\w+', expr) if w in fields])
            if key in TRACED:
                if TRACED[key] and TRACED[key].lower() not in wiki:
                    missing.append(f'  {key:44} {TRACED[key]}')
            elif not names:
                unknown.append(f'  {key:44} {file.name}: {expr}')
            elif not any(n.lower() in wiki for n in names):
                missing.append(f'  {key:44} {", ".join(sorted(names))}')
    if missing:
        print('本体のヘルプにあって Wiki に無い画像:')
        print('\n'.join(missing))
    if unknown:
        print('本体のどの画像か、このツールではたどれなかったもの（ソースを見て確かめ、TRACED に足す）:')
        print('\n'.join(unknown))


stale = update_images()
report_help_images()
if CHECK and stale:
    sys.exit(f'本体と絵が違う画像が {stale} 枚あります。--check を外して流すと、本体の画像で上書きします')
