# 役職データ (src/data/roles.json) を NoS のソースから作り直す
#   python tools/roles-from-source.py <NebulaPluginNova のパス>
# 陣営・名前・一言・説明・勝利条件・色・タグを、ゲームの C# と言語ファイルから取る。
# ix / iy (アイコンの位置) は触らないので、役職が増えたら role-icons.py も流すこと。
# 読んだソースの版（コミット）は src/data/game-source.json に書き残す。
# 新しく見つけた役職には、その版と日付（since / added）を書く。
import json
import os
import re
import subprocess
import sys
from pathlib import Path

NOVA = Path(sys.argv[1])
ROOT = Path(__file__).resolve().parent.parent
ROLES_JSON = ROOT / 'src/data/roles.json'
SOURCE_JSON = ROOT / 'src/data/game-source.json'

# Wiki の ID とゲーム内の名前が違うもの
ALIAS = {'immoralist': 'spectreImmoralist'}
# ヘルプには出るが Wiki のページにはしないもの。
# 疾病感染者とスカーレット ラバー、ヘルプに出ないエンバーは、ページの無い役職として src/data/pageless.json に手で書いてある
EXCLUDE = {
    ('crewmate', 'crew'), ('impostor', 'imp'),  # 素のクルーメイト・インポスター
    ('sidekick', 'mod'), ('plagueInfected', 'mod'), ('scarletLover', 'mod'),  # 他の役職の能力で付くもの
}
PREFIX = {'crew': 'crewmates', 'imp': 'impostors', 'neu': 'neutral', 'mod': 'modifiers', 'ghost': 'ghostRoles'}
CATEGORY = {'RoleCategory.CrewmateRole': 'crew', 'RoleCategory.ImpostorRole': 'imp', 'RoleCategory.NeutralRole': 'neu'}
# SNR コラボのタグは Wiki では使わない
TAGS = {'Beginner': 'beginner', 'Funny': 'funny', 'Difficult': 'difficult', 'Chaotic': 'chaotic'}
# Among Us 本体の色 (Palette.ImpostorRed / CrewmateBlue)
COLORS = {'VColor.ImpostorColor': (255, 25, 25), 'VColor.CrewmateColor': (140, 255, 255),
          'Virial.Color.White': (255, 255, 255), 'VColor.White': (255, 255, 255)}

TEMPLATE_RE = re.compile(r'class\s+(\w+)\s*(?:<[^>]*>)?\s*:\s*(Defined(?:Role|SingleAbilityRole|UsurpableAdvancedRole'
                         r'|Modifier|AllocatableModifier|GhostRole)Template)\b')


def load_lang(name):
    out = {}
    for dp, _, fs in os.walk(NOVA / 'Resources/Addons/DefaultLanguage/Language' / name):
        for f in fs:
            for line in open(os.path.join(dp, f), encoding='utf-8-sig'):
                m = re.match(r'\s*"([^"]+)"\s*:\s*"(.*)"\s*$', line)
                if m:
                    out[m.group(1)] = m.group(2)
    return out


JA, EN = load_lang('Japanese'), load_lang('English')


def strip_comments(s):
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    return re.sub(r'//[^\n]*', '', s)


def close_of(s, i):
    """s[i] の括弧に対応する閉じ括弧の次の位置"""
    depth, quote = 0, None
    for j in range(i, len(s)):
        c = s[j]
        if quote:
            if c == quote and s[j - 1] != '\\':
                quote = None
        elif c == '"':
            quote = c
        elif c in '([{':
            depth += 1
        elif c in ')]}':
            depth -= 1
            if depth == 0:
                return j + 1
    raise ValueError('括弧が閉じていない')


def split_top(s, sep=','):
    out, depth, cur, quote = [], 0, '', None
    for c in s:
        if quote:
            cur += c
            if c == quote:
                quote = None
            continue
        if c == '"':
            quote = c
        elif c in '([{':
            depth += 1
        elif c in ')]}':
            depth -= 1
        if c == sep and depth == 0:
            out.append(cur.strip())
            cur = ''
        else:
            cur += c
    if cur.strip():
        out.append(cur.strip())
    return out


SOURCES = {}
for dp, _, fs in os.walk(NOVA / 'Roles'):
    for f in fs:
        if f.endswith('.cs'):
            SOURCES[Path(dp, f)] = strip_comments(open(Path(dp, f), encoding='utf-8-sig').read())
ALL_SRC = '\n'.join(SOURCES.values())


def option_default(name):
    """設定項目の初期値"""
    m = re.search(rf'\b{name}\s*=\s*NebulaAPI\.Configurations\.Configuration\(', ALL_SRC)
    if not m:
        raise KeyError(f'設定 {name} が見つからない')
    args = split_top(ALL_SRC[m.end():close_of(ALL_SRC, m.end() - 1) - 1])
    v = args[1] if args[1] in ('true', 'false') else args[2]
    if v in ('true', 'false'):
        return v == 'true'
    return float(v.rstrip('f')) if '.' in v or v.endswith('f') else int(v)


def decimal_to_string(num, digit):
    text = f'{num:.{digit}f}'.rstrip('0')
    return text[:-1] if text.endswith('.') else text


def evaluate(expr, local):
    """GetDocumentReplacements に出てくる程度の C# の式を、設定の初期値で計算する"""
    e = expr.strip()
    while e.startswith('(') and close_of(e, 0) == len(e):
        e = e[1:-1].strip()
    parts = split_top(e, '?')
    if len(parts) > 1:
        cond, rest = parts[0], '?'.join(parts[1:])
        depth, quote, nest = 0, None, 0
        for j, c in enumerate(rest):
            if quote:
                if c == quote:
                    quote = None
            elif c == '"':
                quote = c
            elif c in '([{':
                depth += 1
            elif c in ')]}':
                depth -= 1
            elif depth == 0 and c == '?':
                nest += 1
            elif depth == 0 and c == ':':
                if nest == 0:
                    return evaluate(rest[:j] if evaluate(cond, local) else rest[j + 1:], local)
                nest -= 1
        raise ValueError(expr)
    m = re.fullmatch(r'(.+?)\s*(==|!=|>=|<=|>|<)\s*(.+)', e)
    if m:
        a, op, b = evaluate(m.group(1), local), m.group(2), evaluate(m.group(3), local)
        return {'==': a == b, '!=': a != b, '>=': a >= b, '<=': a <= b, '>': a > b, '<': a < b}[op]
    if e.startswith('!'):
        return not evaluate(e[1:], local)
    if re.fullmatch(r'"[^"]*"', e):
        return e[1:-1]
    if re.fullmatch(r'-?\d+(\.\d+)?f?', e):
        return float(e.rstrip('f')) if '.' in e or e.endswith('f') else int(e)
    m = re.fullmatch(r'Language\.Translate\((.+)\)', e, re.S)
    if m:
        return JA[evaluate(m.group(1), local)]
    m = re.fullmatch(r'(\w+)(?:\.GetValue\(\))?\.DecimalToString\("(\d)"\)', e)
    if m:
        return decimal_to_string(option_default(m.group(1)), int(m.group(2)))
    m = re.fullmatch(r'(\w+)(?:\.GetValue\(\))?\.ToString\(\)', e)
    if m:
        return str(option_default(m.group(1)))
    m = re.fullmatch(r'(\w+)(?:\.GetValue\(\))?', e)
    if m:
        return local[m.group(1)] if m.group(1) in local else option_default(m.group(1))
    raise ValueError(f'計算できない式: {expr}')


def replacements(region):
    """クラスの GetDocumentReplacements から、置き換えの組を順に取り出す"""
    m = re.search(r'GetDocumentReplacements\(\)\s*(=>|\{)', region)
    if not m:
        return []
    if m.group(1) == '=>':
        body = region[m.end():region.index(';', m.end())]
    else:
        body = region[m.end() - 1:close_of(region, m.end() - 1)]
    local = {}
    for lm in re.finditer(r'var\s+(\w+)\s*=\s*([^;]+);', body):
        local[lm.group(1)] = lm.group(2)
    out = []
    for nm in re.finditer(r'new\s*\(\s*"(%\w+%)"\s*,', body):
        end = close_of(body, body.index('(', nm.start()))
        expr = body[nm.end():end - 1]
        out.append((nm.group(1), expr, local))
    return out


def plain(text):
    text = re.sub(r'<[^>]+>', '', text.replace('<br>', '\n'))
    return re.sub(r'\n{2,}', '\n', text).strip()


def fill(text, reps):
    for key, expr, local in reps:
        if key in text:
            loc = {k: evaluate(v, {}) for k, v in local.items()}
            text = text.replace(key, str(evaluate(expr, loc)))
    if re.search(r'%[A-Z]+%', text):
        raise ValueError(f'置き換え残り: {text}')
    return text


def color_of(expr, src):
    e = expr.strip()
    m = re.fullmatch(r'(?:new\s*(?:Virial\.Color|VColor)?)?\(\s*([\d.f]+)\s*,\s*([\d.f]+)\s*,\s*([\d.f]+)\s*\)', e)
    if m:
        vals = [v.rstrip('f') for v in m.groups()]
        if any('.' in v or g.endswith('f') for v, g in zip(vals, m.groups())):
            return tuple(round(float(v) * 255) for v in vals)
        return tuple(int(v) for v in vals)
    m = re.fullmatch(r'(.+)\.RGBMultiplied\(([\d.]+)f?\)', e)
    if m:
        return tuple(round(c * float(m.group(2))) for c in color_of(m.group(1), src))
    if e in COLORS:
        return COLORS[e]
    # MyTeam.Color / Jackal.MyTeam.Color などはチームの色
    m = re.fullmatch(r'(?:(\w+)\.)?MyTeam\.Color', e)
    if m:
        cls_src = src if not m.group(1) else next(s for s in SOURCES.values() if re.search(rf'class\s+{m.group(1)}\b', s))
        t = re.search(r'MyTeam\s*=\s*(?:NebulaAPI\.Preprocessor!\.CreateTeam|new Team)\(', cls_src)
        return color_of(split_top(cls_src[t.end():close_of(cls_src, t.end() - 1) - 1])[1], cls_src)
    m = re.fullmatch(r'(\w+)\.Color', e)
    if m:
        c = re.search(rf'class\s+{m.group(1)}\b[\s\S]*?static public Virial\.Color Color\s*=\s*([^;]+);', ALL_SRC)
        return color_of(c.group(1), src)
    m = re.fullmatch(r'(\w+)\.(\w+)', e)
    if m:
        c = re.search(rf'\b{m.group(2)}\s*=\s*(new\s*\([^)]*\))\s*;', ALL_SRC)
        if c:
            return color_of(c.group(1), src)
    raise ValueError(f'色がわからない: {expr}')


def scan():
    """ゲームに登録される役職を、ヘルプ画面と同じ並びの区分で返す"""
    found = []
    for path, src in SOURCES.items():
        for m in TEMPLATE_RE.finditer(src):
            cls, base = m.group(1), m.group(2)
            nxt = TEMPLATE_RE.search(src, m.end())
            region = src[m.start():nxt.start() if nxt else len(src)]
            # static なインスタンスがあって初めて登録される (null にしてあるものは未実装)
            insts = re.findall(rf'static[^;=]*\b{cls}\s+\w+\s*(?:\{{[^}}]*\}})?\s*=\s*new(?:\s+{cls})?\s*\(([^)]*)\)', region)
            if not insts:
                continue
            cm = re.search(rf'\b{cls}\s*\(([^)]*)\)\s*:\s*base\(', region)
            start = cm.end() - 1
            args = split_top(region[start + 1:close_of(region, start) - 1])
            body_at = region.find('{', close_of(region, start))
            body = region[body_at:close_of(region, body_at)] if region[close_of(region, start):].lstrip().startswith('{') else ''
            evil_param = cm.group(1).strip().startswith('bool isEvil')
            # ヘルプの文書を引くときの名前。役職と同じ名前のモディファイア (ジェイラー) などが、別の名前を付けている
            internal = re.search(r'InternalName\s*=>\s*"([^"]+)"', region)
            for inst in insts:
                is_evil = inst.strip() == 'true' if evil_param else None

                def pick(a):
                    t = re.fullmatch(r'isEvil\s*\?\s*(.+?)\s*:\s*(.+)', a.strip(), re.S)
                    return (t.group(1) if is_evil else t.group(2)).strip() if t else a.strip()

                a = [pick(x) for x in args]
                if 'Ghost' in base:
                    kind = 'ghost'
                elif 'Modifier' in base:
                    kind = 'mod'
                else:
                    kind = CATEGORY[a[2]]
                found.append({
                    'name': a[0].strip('"'), 'f': kind, 'file': path.relative_to(NOVA).as_posix(),
                    'color': a[2] if 'Allocatable' in base else a[1], 'src': src,
                    'hidden': bool(re.search(r'ShowOnHelpScreen\s*=>\s*false', region)),
                    'hasWin': bool(re.search(r'HasWinCondition\s*=>\s*true', region)),
                    'tags': re.findall(r'ConfigurationTags\.Tag(\w+)', body),
                    'internal': internal.group(1) if internal else None,
                    'reps': replacements(region),
                })
    return found


def build(s):
    n = s['name']
    if f'role.{n}.name' in JA:
        jp, en = JA[f'role.{n}.name'], EN[f'role.{n}.name']
    else:  # ジキルとハイドだけ名前が組み立て式
        jp = JA[f'role.{n}.name.combination'].replace('%J%', JA[f'role.{n}.name.jekyll']).replace('%H%', JA[f'role.{n}.name.hyde'])
        en = EN[f'role.{n}.name.combination'].replace('%J%', EN[f'role.{n}.name.jekyll']).replace('%H%', EN[f'role.{n}.name.hyde'])
    # モディファイアはヘルプで generalBlurb を出す (blurb はゲーム中の、相方の名前入りの文)
    bl = JA.get(f'role.{n}.generalBlurb') if s['f'] == 'mod' else None
    bl = bl or JA.get(f'role.{n}.blurb', '')
    # 役職と同じ名前のモディファイア (ジェイラー) は、言語ファイルにモディファイア用の説明が内部名で入っている。
    # ゲームのヘルプは役職の説明をそのまま出すが、Wiki では2つを見分けられるように内部名の説明を使う
    doc = JA.get(f'role.{s["internal"]}.doc') if s['internal'] else None
    doc = doc or JA.get(f'role.{n}.doc', '')
    r = {
        'f': s['f'], 'jp': jp, 'en': en,
        'bl': plain(fill(bl, s['reps'])),
        'doc': plain(fill(doc, s['reps'])),
        'c': '#%02X%02X%02X' % color_of(s['color'], s['src']),
        'tags': [TAGS[t] for t in s['tags'] if t in TAGS],
    }
    if f'role.{n}.winCond' in JA:
        r['win'] = plain(fill(JA[f'role.{n}.winCond'], s['reps']))
    return r


def git(*args):
    return subprocess.run(['git', '-C', str(NOVA), *args], capture_output=True, text=True, encoding='utf-8').stdout.strip()


def read_source():
    # 読んでいるソースの版。zip で落としたソースなど、git で版がわからないときは None
    commit = git('log', '-1', '--format=%H')
    if not commit:
        return None
    version = re.search(r'^\s*public const string VisualVersion\s*=\s*"([^"]+)"', (NOVA / 'Nebula.cs').read_text(encoding='utf-8-sig'), re.M)
    return {
        'repo': re.sub(r'^https://github\.com/|\.git$', '', git('remote', 'get-url', 'origin')),
        'commit': commit,
        'subject': git('log', '-1', '--format=%s'),
        'date': git('log', '-1', '--format=%cs'),
        'version': version.group(1) if version else '',
    }


def record_source(source):
    # 役職データをどの版のソースから作ったかを書き残す。
    # release は、取り込んだことのある最後の正式版。スナップショット版を取り込んでも進めない（SNAPSHOT の目印の判定に使う）
    old = json.loads(SOURCE_JSON.read_text(encoding='utf-8')) if SOURCE_JSON.exists() else {}
    if source['version'].startswith('Snapshot') and 'release' in old:
        source['release'] = old['release']
    else:
        source['release'] = {'version': source['version'], 'date': source['date']}
    if old != source:
        print(f'ソースの版: {old.get("commit", "なし")[:7]} -> {source["commit"][:7]} {source["subject"]}')
        SOURCE_JSON.write_text(json.dumps(source, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')


def main():
    roles = json.loads(ROLES_JSON.read_text(encoding='utf-8'))
    source = read_source()
    found = {(s['name'], s['f']): s for s in scan() if not s['hidden'] and (s['name'], s['f']) not in EXCLUDE}
    used = set()
    for role in roles:
        prefix, seg = role['id'].split('/')
        key = (ALIAS.get(seg, seg), {v: k for k, v in PREFIX.items()}[prefix])
        if key not in found:
            print('ゲームにない:', role['id'])
            continue
        used.add(key)
        new = build(found[key])
        for k, v in new.items():
            if k == 'tags' and sorted(role.get(k, [])) == sorted(v):
                continue
            if role.get(k) != v:
                print(f'{role["id"]} {k}: {role.get(k)!r} -> {v!r}')
                role[k] = v
    for key, s in found.items():
        if key in used:
            continue
        new = build(s)
        role = {'id': f'{PREFIX[s["f"]]}/{s["name"]}', 'f': new['f'], 'jp': new['jp'], 'en': new['en'], 'bl': new['bl'],
                'doc': new['doc'], 'win': new.get('win', ''), 'c': new['c'], 'ix': -1, 'iy': -1, 'tags': new['tags']}
        if source:  # 入った版と日付。NEW と SNAPSHOT の目印はここから決まる（src/data/meta.ts の markOf）
            role['since'], role['added'] = source['version'], source['date']
        print('追加:', role['id'], role['jp'], s['file'])
        roles.append(role)
    ROLES_JSON.write_text(json.dumps(roles, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    if source:
        record_source(source)
    else:
        print('ソースの版がわからないので、game-source.json は書き換えません')


main()
