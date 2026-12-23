import optionData from '@/data/options.json';
import { factionOf, groupsOf, hasPage, markOf, nameParts, pageless, roleById, roles, tagByKey, type Role } from '@/data/meta';

// 検索の対象になる文。kind は場所の種類、label は能力名やボタン名、text は本文
export type SearchField = [kind: string, label: string, text: string];

export interface SearchEntry {
  id: string;
  // 役職名を語に分けたもの（ナイス、トラッカー）。語の頭からの一致を、語の途中の一致より重く扱う
  name: string[];
  en: string[];
  // 名前と同じ扱いでさがす読み
  yomi: string[];
  fields: SearchField[];
}

// 漢字の入った役職名の読み。ひらがなで入力してもさがせるようにする
const yomi: Record<string, string[]> = {
  'impostors/rokurokubi': ['ろくろくび'],
  'neutral/spectre': ['ようこ'],
  'neutral/spectreFollower': ['こぎつね'],
  'neutral/immoralist': ['はいとくしゃ'],
  'modifiers/extraMission': ['ついかみっしょん'],
  'modifiers/twin': ['ふたご'],
  'modifiers/plagueInfected': ['しっぺいかんせんしゃ'],
};

// 役職ページのソース。本文はページに直接書いてあるので、ビルドのときにここから読み取る
const sources = import.meta.glob<string>('/src/pages/roles/*/*.astro', { query: '?raw', import: 'default', eager: true });

interface Node {
  tag: string;
  attrs: Record<string, string>;
  children: (Node | string)[];
}

const voidTags = new Set(['br', 'hr', 'img']);
// 段落の切れ目の目印。ソースの改行（整形のためのもの）と区別する
const BREAK = '\u0001';

// { から対応する } の次までを読み飛ばす。文字列の中の括弧は数えない
function skipBraces(src: string, start: number) {
  let depth = 0;
  for (let i = start; i < src.length; i++) {
    const ch = src[i];
    if (ch === '"' || ch === "'" || ch === '`') {
      for (i++; i < src.length && src[i] !== ch; i++) if (src[i] === '\\') i++;
    } else if (ch === '{') depth++;
    else if (ch === '}' && --depth === 0) return i + 1;
  }
  return src.length;
}

// .astro のテンプレート部分を、タグと文字の木にする。属性は文字列で書かれたものだけを残す
function parse(src: string): Node {
  const root: Node = { tag: '', attrs: {}, children: [] };
  const stack = [root];
  let i = src.startsWith('---') ? src.indexOf('\n---', 3) + 4 : 0;

  while (i < src.length) {
    const top = stack[stack.length - 1];

    if (src[i] === '{') {
      const end = skipBraces(src, i);
      // {' '} のような文字列だけの式は、その文字として扱う
      const literal = src.slice(i + 1, end - 1).trim().match(/^(['"])(.*)\1$/);
      if (literal) top.children.push(literal[2]);
      i = end;
    } else if (src.startsWith('<!--', i)) {
      const end = src.indexOf('-->', i);
      i = end < 0 ? src.length : end + 3;
    } else if (src.startsWith('</', i)) {
      const end = src.indexOf('>', i);
      const tag = src.slice(i + 2, end).trim();
      const open = stack.findLastIndex((n) => n.tag === tag);
      if (open > 0) stack.length = open;
      i = end + 1;
    } else if (src[i] === '<' && /[A-Za-z]/.test(src[i + 1] ?? '')) {
      let j = i + 1;
      while (/[\w.:-]/.test(src[j] ?? '')) j++;
      const node: Node = { tag: src.slice(i + 1, j), attrs: {}, children: [] };
      let closed = voidTags.has(node.tag);

      while (j < src.length) {
        while (/\s/.test(src[j] ?? '')) j++;
        if (src[j] === '>') {
          j++;
          break;
        }
        if (src.startsWith('/>', j)) {
          j += 2;
          closed = true;
          break;
        }
        if (src[j] === '{') {
          j = skipBraces(src, j);
          continue;
        }
        let k = j;
        while (k < src.length && !/[\s=>/]/.test(src[k])) k++;
        const name = src.slice(j, k);
        j = Math.max(k, j + 1);
        if (src[j] !== '=') {
          if (name) node.attrs[name] = '';
        } else if (src[j + 1] === '"' || src[j + 1] === "'") {
          const end = src.indexOf(src[j + 1], j + 2);
          node.attrs[name] = src.slice(j + 2, end);
          j = end + 1;
        } else if (src[j + 1] === '{') {
          j = skipBraces(src, j + 1);
        } else {
          j++;
        }
      }

      top.children.push(node);
      if (!closed) stack.push(node);
      i = j;
    } else {
      let end = i + 1;
      while (end < src.length && src[end] !== '<' && src[end] !== '{') end++;
      top.children.push(src.slice(i, end));
      i = end;
    }
  }
  return root;
}

const entities: Record<string, string> = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ' };

// 整形のための空白と改行を取り、段落の切れ目だけを改行として残す
function tidy(text: string) {
  return text
    .replace(/&(\w+);/g, (m, name) => entities[name] ?? m)
    .replace(/\s*\n\s*/g, (_, at, all) => {
      // 和文の途中で折り返してあるだけの改行は、空白にしない
      const before = all[at - 1] ?? '';
      const after = all.slice(at).trimStart()[0] ?? '';
      return /[\u0020-\u007e]/.test(before) && /[\u0020-\u007e]/.test(after) ? ' ' : '';
    })
    .replace(/[ \t]+/g, ' ')
    .replace(new RegExp(` ?${BREAK}[ ${BREAK}]*`, 'g'), '\n')
    .trim();
}

interface Draft {
  kind: string;
  label: string;
  parts: string[];
}

// 本文を、能力、ボタン、Tips などのまとまりごとに集める
function collect(node: Node, drafts: Draft[], current: Draft) {
  const open = (kind: string, label = '') => {
    const draft: Draft = { kind, label, parts: [] };
    drafts.push(draft);
    return draft;
  };

  for (const child of node.children) {
    if (typeof child === 'string') {
      current.parts.push(child);
      continue;
    }
    const { tag, attrs } = child;
    if (tag === 'RoleLink') current.parts.push(roleById(attrs.id).jp);
    else if (tag === 'Media') continue;
    else if (tag === 'br') current.parts.push(BREAK);
    else if (tag === 'Fragment' && attrs.slot === 'intro') collect(child, drafts, open('intro'));
    else if (tag === 'Section') collect(child, drafts, open('body', attrs.title));
    else if (tag === 'Ability') collect(child, drafts, open('ability', attrs.name));
    else if (tag === 'KeyItem') collect(child, drafts, open('key', attrs.name ?? attrs.action));
    else if (tag === 'Tips') collect(child, drafts, open('tips'));
    else if (tag === 'Hint') {
      // 下線の付く語は本文の続きとして読み、補足の中身は別のまとまりにする
      const hint = open('hint', attrs.title);
      for (const part of child.children) {
        if (typeof part === 'string') continue;
        if (part.tag === 'HintItem') {
          hint.parts.push(`${part.attrs.term}：`);
          collect(part, drafts, hint);
          hint.parts.push(BREAK);
        } else collect(part, drafts, current);
      }
    } else {
      collect(child, drafts, current);
      if (tag === 'p') current.parts.push(BREAK);
    }
  }
}

function pageFields(src: string): SearchField[] {
  const drafts: Draft[] = [];
  collect(parse(src), drafts, { kind: '', label: '', parts: [] });
  return drafts.map((d): SearchField => [d.kind, d.label ?? '', tidy(d.parts.join(''))]);
}

// データの中の改行は、段落の切れ目として残す
const lines = (text: string) => tidy(text.replaceAll('\n', BREAK));

// 設定項目の説明は HTML で書いてある
const plain = (html: string) => tidy(html.replace(/<br\s*\/?>/g, BREAK).replace(/<[^>]+>/g, ''));

const pages = new Map<string, string>();
for (const src of Object.values(sources)) {
  const id = src.match(/<RoleLayout\s+id="([^"]+)"/)?.[1];
  if (id) pages.set(id, src);
}

function entryOf(role: Role): SearchEntry {
  const faction = factionOf(role);
  const mark = markOf(role);
  const options = (optionData as Record<string, { name: string; desc: string }[]>)[role.id] ?? [];

  const fields: SearchField[] = [
    ['faction', '', faction.label],
    ['faction', '', faction.en],
    ...role.tags.map((key): SearchField => ['tag', '', tagByKey(key)?.label ?? '']),
    ...(mark ? [['mark', '', mark.label] as SearchField] : []),
    ...groupsOf(role).map((g): SearchField => ['group', '', g.label]),
    ['blurb', '', role.bl],
    ['doc', '', lines(role.doc)],
    ['win', '', lines(role.win)],
    ...pageFields(pages.get(role.id) ?? ''),
    ...options.map((o): SearchField => ['option', o.name, plain(o.desc)]),
  ];

  // 本文が空のものは、名前（能力名、ボタン名、設定項目の名前）があるものだけ載せる
  const kept = fields.filter(([kind, label, text]) => text !== '' || (label !== '' && kind !== 'body'));
  return { id: role.id, name: nameParts(role.jp), en: role.en.split(' '), yomi: yomi[role.id] ?? [], fields: kept };
}

// ページのソースが見つからない役職は、本文なしで載る。気づけるように知らせる
const missing = roles.filter((r) => hasPage(r) && !pages.has(r.id));
if (missing.length > 0) console.warn(`[search] 役職ページが見つからないため、本文をさがせません: ${missing.map((r) => r.id).join(', ')}`);

export const searchEntries: SearchEntry[] = [...roles, ...pageless].map(entryOf);
