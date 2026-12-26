import roleData from '@/data/roles.json';
import pagelessData from '@/data/pageless.json';
import source from '@/data/game-source.json';
import embCrew from '@/assets/emblems/crew.png';
import embImp from '@/assets/emblems/imp.png';
import embNeu from '@/assets/emblems/neu.png';
import embMod from '@/assets/emblems/mod.png';
import embGhost from '@/assets/emblems/ghost.png';
import tagBeginner from '@/assets/tags/beginner.png';
import tagFunny from '@/assets/tags/funny.png';
import tagDifficult from '@/assets/tags/difficult.png';
import tagChaotic from '@/assets/tags/chaotic.png';

// parents があるのは、設定で配役されずページを持たない役職（pageless.json）。説明は parents のページにある
export type Role = (typeof roleData)[number] & { parents?: string[] };

const base = import.meta.env.BASE_URL;

export const roles: Role[] = [...roleData].sort((a, b) => a.jp.localeCompare(b.jp, 'ja'));

// ページを持たない役職。一覧では陣営ごとの並びの最後に、押せないタイルで出す
export const pageless: Role[] = [...pagelessData].sort((a, b) => a.jp.localeCompare(b.jp, 'ja'));
export const hasPage = (role: Role) => !role.parents;

// 概要は1段落で出す。データの中の改行をそのまま出すと、文のあいだに空白が入る
export const docOf = (role: Role) => role.doc.replaceAll('\n', '');

export const factions = [
  {
    key: 'crew',
    label: 'クルーメイト',
    en: 'Crewmate',
    tint: 'tint-crewmate',
    text: 'text-crewmate',
    emblem: embCrew,
    win: 'インポスターを全員追放するか、タスクをすべて完了する（クルーメイト共通）',
  },
  { key: 'imp', label: 'インポスター', en: 'Impostor', tint: 'tint-impostor', text: 'text-impostor', emblem: embImp, win: 'インポスター陣営と同じ' },
  { key: 'neu', label: '第三陣営', en: 'Neutral', tint: 'tint-neutral', text: 'text-neutral', emblem: embNeu, win: '' },
  { key: 'mod', label: 'モディファイア', en: 'Modifier', tint: 'tint-modifier', text: 'text-modifier', emblem: embMod, win: '' },
  { key: 'ghost', label: '幽霊役職', en: 'Ghost', tint: 'tint-ghost', text: 'text-ghost', emblem: embGhost, win: '' },
] as const;

// 説明文は Role.dat の configuration.tag.* から
export const tags = [
  { key: 'beginner', label: '初心者向け', icon: tagBeginner, desc: 'この役職は操作が簡単で、初心者にもおすすめです。' },
  { key: 'funny', label: '面白い', icon: tagFunny, desc: 'この役職は独特で面白い能力を持っています。一味違うゲームを楽しみたい方にお勧めです。' },
  { key: 'difficult', label: '難しい', icon: tagDifficult, desc: 'この役職は特殊で難しい操作が求められます。フリープレイなどで一度確認してみることをお勧めします。' },
  { key: 'chaotic', label: '闇鍋向け', icon: tagChaotic, desc: 'この役職は闇鍋向きです。' },
] as const;

export type Tag = (typeof tags)[number];

export const tagByKey = (key: string) => tags.find((t) => t.key === key);

// 役職名の先頭に来る言葉。タイルで名前が1行に収まらないとき、この直後で折り返す
const nameLeads = ['ナイス', 'イビル', 'バウンティ', 'チェイン', 'ダイイング', 'タイ', 'ノイズ', 'スーパー', 'サイド', 'ジキルと', '追加'];

// 役職名を語に分ける。空白のある名前は空白で分け、先頭の言葉が無い名前と、1行に収まる6文字以下の名前は1語のまま返す
export const nameParts = (jp: string) => {
  if (jp.includes(' ')) return jp.split(' ');
  const lead = jp.length > 6 ? nameLeads.find((w) => jp.startsWith(w)) : undefined;
  return lead ? [lead, jp.slice(lead.length)] : [jp];
};

// 本家 Wiki の NEW / Snapshot のバッジ。ゲーム内タグとは別の目印で、文字のラベル（mark-label.astro）で出す
export const marks = [
  { key: 'new', label: 'NEW', desc: '最近追加された役職です。' },
  { key: 'snapshot', label: 'SNAPSHOT', desc: 'スナップショット版だけで使える役職です。' },
] as const;

export type Mark = (typeof marks)[number];

// NEW を付ける期間。最新版（game-source.json の date）から、この月数だけさかのぼった日以降に入った役職に付く
const newMonths = 4;

const newFrom = (() => {
  const d = new Date(source.date);
  d.setUTCMonth(d.getUTCMonth() - newMonths);
  return d.toISOString().slice(0, 10);
})();

// 目印は、役職が入った日（roles.json の added）と、取り込んだ本体の版（game-source.json）から決まる。手では付けない。
// 取り込んだことのある最後の正式版より後に入った役職は SNAPSHOT、それ以外で期間内のものは NEW。
// added の無い役職（古くからある役職）には付かない
export const markOf = (role: { added?: string }) => {
  if (!role.added) return undefined;
  const key = role.added > source.release.date ? 'snapshot' : role.added >= newFrom ? 'new' : undefined;
  return marks.find((m) => m.key === key);
};

// 能力グループ。役職は ID の後半（小文字）で指定する。
// 同じ名前が2つの陣営にあって片方だけ入れるときは、陣営つきの ID（impostors/jailer）で書く
const groupData = [
  {
    label: 'キル',
    groups: [
      ['remote-kill', '遠隔キル', 'sniper raider rokurokubi cupid bubblegun eviltrapper'],
      ['mass-kill', '大量キル', 'bountyhunter gimlet berserker zeal cupid raider havoc bubblegun'],
      ['non-impostor-kill', 'インポスター以外のキル', 'sheriff vanity tyrant jackal sidekick avenger jekyllandhyde havoc dancer niceguesser nemesis guesser damned'],
      ['delayed-kill', '遅延キル', 'creeping thurifer whammy stirrer'],
    ],
  },
  {
    label: '死体',
    groups: [
      ['carry-body', '死体を運ぶ', 'reaper necromancer jester poltergeist'],
      ['erase-body', '死体を消す', 'cleaner viper destroyer vulture'],
      ['special-body', '特殊な死体', 'destroyer bubblegun whammy'],
    ],
  },
  {
    label: '死亡',
    groups: [
      ['on-death', '死亡時に発動する', 'bait noisemaker dyingmessage damned bloody avenger impostors/jailer'],
      ['take-along', '道連れ', 'provocateur madmate lover twin obsessional scarlet sidekick spectrefollower immoralist dancer'],
      ['revive', '死亡後の蘇生', 'necromancer busker'],
    ],
  },
  {
    label: '情報',
    groups: [
      ['track', '位置を追跡する', 'nicetracker eviltracker bountyhunter avenger spectre scarlet'],
      ['remote-watch', '遠隔で状況を把握する', 'jailer marionette echo ubiquitous doctor quack doppelganger nicetrapper'],
      ['investigate', '情報を集める', 'investigator collator oracle doctor psychic gambler eviltracker scarlet nicetrapper'],
      ['guess', '役職を推察する', 'guesser niceguesser evilguesser nemesis snatcher'],
      ['find-body', '死体の位置がわかる', 'dancer vulture noisemaker psychic seer havoc jailer necromancer'],
      ['widen-vision', '視界を広げる', 'phosphorus lumine comet spectre investigator superstar'],
    ],
  },
  {
    label: '妨害',
    groups: [
      ['block-move', '移動を妨害する', 'cannon disturber clog navvy eviltrapper nicetrapper'],
      ['block-vision', '視界を妨害する', 'nighty nightmare superstar'],
      ['device', '端末・設備を妨害する', 'alien navvy havoc'],
      ['task', 'タスク・サボを妨害する', 'whammy stirrer'],
      ['fake-info', '情報の撹乱', 'alien graffiti stirrer noiseghost spy busker hallucination poltergeist'],
    ],
  },
  {
    label: 'だます',
    groups: [
      ['disguise', '見た目を変える', 'camouflager morphing painter illusioner confused superstar'],
      ['invisible', '透明になる', 'effacer comet spectre'],
      ['fake-player', '偽のプレイヤー', 'doppelganger sculptor marionette hallucination grudge'],
    ],
  },
  {
    label: '操作',
    groups: [
      ['vote', '投票を操作する', 'niceswapper evilswapper mayor tiebreaker fixer justice scarlet'],
      ['swap-role', '役職を操作する', 'snatcher chainshifter amalgam damned jackal cupid'],
    ],
  },
  {
    label: '移動',
    groups: [
      ['long-move', '長距離移動ができる', 'hadar marionette doppelganger climber'],
      ['approach', 'プレイヤーにすり寄る', 'arsonist oracle zeal grudge'],
    ],
  },
  {
    // ほかのどのグループにも入らない、その役職だけの能力を持つ役職
    label: 'その他',
    groups: [
      ['unique', 'ユニーク', 'agent niceslip evilslip opportunist paparazzo plague disclosure extramission secret trilemma'],
    ],
  },
];

const shortId = (role: Role) => role.id.split('/')[1].toLowerCase();

export const groupCategories = groupData.map((c) => ({
  label: c.label,
  groups: c.groups.map(([key, label, ids]) => {
    const names = ids.split(' ');
    const listed = (r: Role) => names.includes(shortId(r)) || names.includes(r.id.toLowerCase());
    return { key, label, category: c.label, roles: roles.filter(listed) };
  }),
}));

export const groups = groupCategories.flatMap((c) => c.groups);

export type Group = (typeof groups)[number];

export const groupsOf = (role: Role) => groups.filter((g) => g.roles.includes(role));

export const roleById = (id: string) => {
  const role = roles.find((r) => r.id === id) ?? pageless.find((r) => r.id === id);
  if (!role) throw new Error(`unknown role: ${id}`);
  return role;
};

// ページを持たない役職を説明しているページの役職名（「ダムドとアヴェンジャー」）

export const factionOf = (role: Role) => factions.find((f) => f.key === role.f)!;

// モディファイアと幽霊役職は陣営ではなく、第三陣営は名前に「陣営」が入っているので、「陣営」を付けない
export const factionName = (role: Role) => {
  const faction = factionOf(role);
  return faction.key === 'crew' || faction.key === 'imp' ? `${faction.label}陣営` : faction.label;
};

// 役職色は暗いものが多いので、文字に使うときは白に寄せる
export const lighten = (hex: string, t = 0.45) => {
  const n = parseInt(hex.slice(1), 16);
  const m = (v: number) => Math.round(v + (255 - v) * t);
  return `rgb(${m((n >> 16) & 255)} ${m((n >> 8) & 255)} ${m(n & 255)})`;
};

// 役職ページの URL は /roles/<陣営>/<名前>/。同じ名前の役職が2つの陣営にあっても重ならない（ジェイラー）
const factionDirs: Record<string, string> = { crewmates: 'crewmate', impostors: 'impostor', neutral: 'neutral', modifiers: 'modifier', ghostRoles: 'ghost' };
export const roleSlug = (role: Role) => {
  const [faction, name] = role.id.split('/');
  return `${factionDirs[faction]}/${name}`;
};
export const roleHref = (role: Role) => `${base}roles/${roleSlug(role)}/`;
export const factionHref = (key: string) => `${base}roles/#f-${key}`;
export const groupHref = (key: string) => `${base}roles/groups/${key}/`;

// 同じ名前の役職がほかの陣営にもあるか（ジェイラー）。ページの題と説明に陣営を添えて、検索結果や共有したときに見分けられるようにする
export const sharesName = (role: Role) => roles.some((r) => r.id !== role.id && r.jp === role.jp);

// ページを持たない役職の説明がある場所。親の役職ページの該当する段落に、役職の名前の id を付けておく。
// 親の役職ページの中では同じページ内のアンカーだけにし、ほかのページからは最初の親のページへ飛ばす
export const pagelessAnchor = (role: Role) => role.id.split('/')[1];
export const pagelessHref = (role: Role, pathname: string) => {
  const anchor = `#${pagelessAnchor(role)}`;
  const parents = (role.parents ?? []).map(roleById);
  const trim = (path: string) => path.replace(/\/$/, '');
  return parents.some((p) => trim(roleHref(p)) === trim(pathname)) ? anchor : `${roleHref(parents[0])}${anchor}`;
};
