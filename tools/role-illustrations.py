# 役職ページの背景に透かすイラストを NoS のソースから取り出す
#   python tools/role-illustrations.py <NebulaPluginNova のパス> [nebula_asset のパス]
# 本体の設定画面の右側に出る絵（ConfigurationHolder.Illustration）がある役職だけ、
# src/assets/illustrations/<役職 ID の / より後ろ>.png を書き出す。絵が無くなった役職のファイルは消す
#   --list を付けると、絵を書き出さずに役職と絵の対応だけを表示する（UnityPy が無くても動く）
import json
import re
import sys
from pathlib import Path

ARGS = [a for a in sys.argv[1:] if not a.startswith('--')]
LIST_ONLY = '--list' in sys.argv
NOVA = Path(ARGS[0])
BUNDLE = Path(ARGS[1]) if len(ARGS) > 1 else NOVA / 'Resources/Assets/nebula_asset'
ROOT = Path(__file__).resolve().parent.parent
ROLES_JSON = ROOT / 'src/data/roles.json'
OUT = ROOT / 'src/assets/illustrations'

# Wiki の ID とゲーム内の名前が違うもの
ALIAS = {'immoralist': 'spectreImmoralist'}

CLASS_RE = re.compile(r'^(?:public |internal )?(?:static |sealed |abstract )*class (\w+)', re.M)
STR = r'"([\w.]+)"'
NAME_RE = re.compile(rf'\bbase\(\s*(?:\w+\s*\?\s*{STR}\s*:\s*{STR}|{STR})\s*,\s*("[A-Z0-9]{{2,4}}")?')
# 行の頭が // のもの（コメントにしてある絵）は読まない
ILLUST_RE = re.compile(r'^(?!\s*//).*\.Illustration\s*=\s*new NebulaSpriteLoader\("[^"]*/Configurations/([\w.]+)\.png"\)', re.M)


def parse_classes():
    classes = []
    for file in sorted((NOVA / 'Roles').rglob('*.cs')):
        text = file.read_text(encoding='utf-8-sig')
        heads = list(CLASS_RE.finditer(text))
        for i, head in enumerate(heads):
            body = text[head.start(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
            name, illust = NAME_RE.search(body), ILLUST_RE.search(body)
            if name and illust:
                *names, code = name.groups()
                classes.append({
                    'names': [n.lower() for n in names if n],
                    'modifier': code is not None,
                    'illust': illust.group(1).lower(),
                })
    return classes


def illust_of(classes, role_id):
    group, name = role_id.split('/')
    name = ALIAS.get(name, name).lower()
    hits = [c for c in classes if name in c['names']]
    if len(hits) > 1:
        hits = [c for c in hits if c['modifier'] == (group == 'modifiers')] or hits
    return hits[0]['illust'] if hits else None


def load_images():
    import UnityPy

    env = UnityPy.load(str(BUNDLE))
    images = {}
    for path, obj in env.container.items():
        # 同じ名前で Texture2D と Sprite が入っている。余白を切ってある Sprite のほうを使う
        if '/sprites/configurations/' in path.lower() and obj.type.name == 'Sprite':
            images[Path(path).stem.lower()] = obj.read().image.convert('RGBA')
    return images


def main():
    classes = parse_classes()
    roles = json.loads(ROLES_JSON.read_text(encoding='utf-8'))
    picked = {}
    for role in roles:
        illust = illust_of(classes, role['id'])
        if not illust:
            continue
        file = role['id'].split('/')[1]
        if picked.get(file, illust) != illust:
            sys.exit(f'{file}.png に入れる絵が2つあります: {picked[file]} と {illust}（{role["id"]}）')
        picked[file] = illust
        print(f'{role["id"]:32} {illust}')
    print(f'{len(picked)} 枚')
    if LIST_ONLY:
        return

    images = load_images()
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob('*.png'):
        if old.stem not in picked:
            old.unlink()
            print(f'消した: {old.name}')
    for file, illust in picked.items():
        if illust not in images:
            sys.exit(f'アセットに {illust}.png がありません（{file}）')
        images[illust].save(OUT / f'{file}.png')


main()
