import type { SearchEntry } from '@/data/search';

// 検索の中身。画面には触らない

// さがしやすい形にそろえた文。start と end は、そろえた後の各文字が元の文のどこからどこまでに当たるか
interface Hay {
  raw: string;
  text: string;
  hira: string;
  start: number[];
  end: number[];
}

const toHira = (text: string) => text.replace(/[\u30a1-\u30f6]/g, (ch) => String.fromCharCode(ch.charCodeAt(0) - 0x60));

// 表記のゆれをそろえる。全角と半角、大文字と小文字、長音に見える記号、ヴ（ヴァ→バ）をそろえ、空白は取り除く。
// ひらがなとカタカナの区別はここでは残す
function fold(raw: string): Hay {
  const chars: string[] = [];
  const start: number[] = [];
  const end: number[] = [];

  for (let i = 0; i < raw.length; ) {
    const source = String.fromCodePoint(raw.codePointAt(i)!);
    const next = i + source.length;
    for (const ch of source.normalize('NFKC').toLowerCase()) {
      if (/\s/.test(ch)) continue;
      // 半角カナの濁点と半濁点は、前の文字と合わせて1文字にする
      if ((ch === '\u3099' || ch === '\u309a') && chars.length > 0) {
        chars[chars.length - 1] = (chars[chars.length - 1] + ch).normalize('NFC');
        end[end.length - 1] = next;
        continue;
      }
      for (const unit of (/[\u2010-\u2015\u2212-]/.test(ch) ? 'ー' : ch).split('')) {
        chars.push(unit);
        start.push(i);
        end.push(next);
      }
    }
    i = next;
  }

  // ヴァ・ヴィ・ヴ・ヴェ・ヴォをバ行にする（アヴェンジャーとアベンジャー、ラヴァーとラバー）
  const hay: Hay = { raw, text: '', hira: '', start: [], end: [] };
  for (let i = 0; i < chars.length; i++) {
    let ch = chars[i];
    let last = i;
    if (ch === 'ヴ' || ch === 'ゔ') {
      const kana = ch === 'ヴ' ? ['ァィェォ', 'バビベボ', 'ブ'] : ['ぁぃぇぉ', 'ばびべぼ', 'ぶ'];
      const vowel = kana[0].indexOf(chars[i + 1] ?? ' ');
      ch = vowel < 0 ? kana[2] : kana[1][vowel];
      if (vowel >= 0) last = i + 1;
    }
    hay.text += ch;
    hay.start.push(start[i]);
    hay.end.push(end[last]);
    i = last;
  }
  hay.hira = toHira(hay.text);
  return hay;
}

// 役職名。heads は語の頭の位置（ナイストラッカーなら 0 と 3）
interface Name extends Hay {
  heads: number[];
}

function foldName(words: string[]): Name {
  const heads: number[] = [];
  let length = 0;
  for (const word of words) {
    heads.push(length);
    length += fold(word).text.length;
  }
  return { ...fold(words.join(' ')), heads };
}

interface Field {
  kind: string;
  label: Hay;
  text: Hay;
}

export interface Doc {
  id: string;
  order: number;
  name: Name;
  yomi: Name[];
  en: Name;
  fields: Field[];
}

export const prepare = (entries: SearchEntry[]): Doc[] =>
  entries.map((entry, order) => ({
    id: entry.id,
    order,
    name: foldName(entry.name),
    yomi: entry.yomi.map((y) => foldName([y])),
    en: foldName(entry.en),
    fields: entry.fields.map(([kind, label, text]) => ({ kind, label: fold(label), text: fold(text) })),
  }));

// 入力を空白で区切った語。すべての語が見つかった役職だけを結果にする
interface Term {
  text: string;
  hira: string;
  // カタカナを含まない語は、ひらがなとカタカナを区別せずにさがす（変換前の「しぇりふ」でシェリフが出る）。
  // カタカナを含む語は、本文ではそのままの表記でさがす（「キル」で「できる」が出ないように）
  loose: boolean;
}

function termsOf(query: string): Term[] {
  const seen = new Set<string>();
  return query
    .split(/\s+/)
    .map((word) => {
      const { text } = fold(word);
      // 語の最後の「ヴ」は、続く字でバ行のどれにもなるので、まだ数えない（入力の途中の「インヴ」でインヴェスティゲーターが消えないように）
      return text.length > 1 && /[ヴゔ]$/.test(word.normalize('NFKC')) ? text.slice(0, -1) : text;
    })
    .map((text) => ({ text, hira: toHira(text), loose: text === toHira(text) }))
    .filter((term) => term.text !== '' && !seen.has(term.hira) && seen.add(term.hira));
}

const indexIn = (hay: Hay, term: Term, loose: boolean, from = 0) => (loose ? hay.hira.indexOf(term.hira, from) : hay.text.indexOf(term.text, from));

// 一致の重み。名前がいちばん重く、次に陣営やタグ、概要、能力の本文、設定項目の順。[名前の欄, 本文]
const weights: Record<string, [label: number, text: number]> = {
  faction: [0, 60],
  tag: [0, 60],
  group: [0, 55],
  mark: [0, 50],
  blurb: [0, 45],
  doc: [0, 42],
  intro: [0, 40],
  win: [0, 35],
  ability: [44, 30],
  key: [40, 28],
  body: [0, 26],
  tips: [0, 22],
  hint: [20, 20],
  option: [18, 12],
};

// 陣営とタグは、先頭からの一致だけを数える（「スター」でインポスターの全役職が出ないように）
const fromHead = new Set(['faction', 'tag', 'mark']);

// ひとつの語が見つかった場所。field が無いものは、役職名で見つかったもの
export interface Found {
  score: number;
  field?: Field;
  inLabel: boolean;
}

// 語の途中で役職名に一致したときの重み（「キル」でジキルとハイド）。能力グループの一致より下、概要の一致より上
const MIDWORD = 50;

// 役職名は、ひらがなとカタカナを区別しない。全体が一致、先頭が一致、語の頭から一致、語の途中で一致の順に重くする
function nameScore(name: Name, term: Term, base: number) {
  let score = 0;
  for (let at = name.hira.indexOf(term.hira); at >= 0 && score < base; at = name.hira.indexOf(term.hira, at + 1)) {
    score = at > 0 ? (name.heads.includes(at) ? base : MIDWORD) : base + (name.hira.length === term.hira.length ? 20 : 10);
  }
  return score;
}

function find(doc: Doc, term: Term): Found | undefined {
  const byName = Math.max(nameScore(doc.name, term, 100), ...doc.yomi.map((y) => nameScore(y, term, 98)), nameScore(doc.en, term, 95));
  if (byName > MIDWORD) return { score: byName, inLabel: false };

  let best: Found | undefined = byName > 0 ? { score: byName, inLabel: false } : undefined;
  for (const field of doc.fields) {
    const [label, text] = weights[field.kind] ?? [0, 10];
    const inLabel = label > 0 && indexIn(field.label, term, term.loose) >= 0;
    const at = inLabel ? -1 : indexIn(field.text, term, term.loose);
    const score = inLabel ? label : at === 0 || (at > 0 && !fromHead.has(field.kind)) ? text : 0;
    if (score > (best?.score ?? 0)) best = { score, field, inLabel };
  }
  return best;
}

export interface Hit {
  doc: Doc;
  score: number;
  // すべての語が、役職名の語の頭から一致した
  byName: boolean;
  // 役職名のほかで見つかった場所のうち、いちばん重いもの
  where?: Found;
}

export function search(docs: Doc[], query: string): Hit[] {
  const terms = termsOf(query);
  if (terms.length === 0) return [];

  const hits: Hit[] = [];
  for (const doc of docs) {
    const found = terms.map((term) => find(doc, term));
    if (found.some((f) => f === undefined)) continue;
    const all = found as Found[];
    const where = all.filter((f) => f.field).sort((a, b) => b.score - a.score)[0];
    hits.push({ doc, score: all.reduce((sum, f) => sum + f.score, 0), byName: all.every((f) => f.score > MIDWORD && !f.field), where });
  }
  return hits.sort((a, b) => b.score - a.score || a.doc.order - b.doc.order);
}

// 文の中で語が見つかった範囲（元の文での位置）。重なりはまとめる
function ranges(hay: Hay, terms: Term[], loose: (term: Term) => boolean) {
  const found: [number, number][] = [];
  for (const term of terms) {
    for (let at = indexIn(hay, term, loose(term)); at >= 0; at = indexIn(hay, term, loose(term), at + term.text.length)) {
      found.push([hay.start[at], hay.end[at + term.text.length - 1]]);
    }
  }
  found.sort((a, b) => a[0] - b[0]);
  const merged: [number, number][] = [];
  for (const range of found) {
    const last = merged[merged.length - 1];
    if (last && range[0] <= last[1]) last[1] = Math.max(last[1], range[1]);
    else merged.push(range);
  }
  return merged;
}

// 表示用に、文を「そのままの部分」と「語が見つかった部分」に分ける
export type Piece = [text: string, marked: boolean];

function pieces(hay: Hay, found: [number, number][], from = 0, to = hay.raw.length): Piece[] {
  const out: Piece[] = [];
  let at = from;
  for (const [start, end] of found) {
    if (end <= from || start >= to) continue;
    if (start > at) out.push([hay.raw.slice(at, start), false]);
    out.push([hay.raw.slice(Math.max(start, from), Math.min(end, to)), true]);
    at = Math.min(end, to);
  }
  if (at < to) out.push([hay.raw.slice(at, to), false]);
  return out;
}

// 文の全体を、そのままの部分と語が見つかった部分に分ける（概要やキャッチコピーに、そのまま目印を付けるとき）
export function highlight(text: string, query: string): Piece[] {
  const hay = fold(text);
  return pieces(hay, ranges(hay, termsOf(query), (term) => term.loose));
}

export interface Excerpt {
  kind: string;
  label: Piece[];
  text: Piece[];
}

// 見つかった場所の前後を、width 文字ほど抜き出す。段落はまたがず、できるだけ文の頭から始める
export function excerpt(hit: Hit, query: string, width = 76): Excerpt | undefined {
  const field = hit.where?.field;
  if (!field) return undefined;
  const terms = termsOf(query);
  const loose = (term: Term) => term.loose;
  const { raw } = field.text;
  const found = ranges(field.text, terms, loose);

  let from = 0;
  let paragraph = 0;
  if (found.length > 0) {
    const [start] = found[0];
    const lead = Math.floor(width / 3);
    const after = (marks: string) => Math.max(...[...marks].map((mark) => raw.lastIndexOf(mark, start - 1))) + 1;
    paragraph = after('\n');
    const sentence = after('。！？');
    const clause = after('、）」');
    if (start - paragraph <= lead) from = paragraph;
    else if (start - sentence <= lead) from = sentence;
    else if (start - clause <= lead) from = clause;
    else {
      // 区切りが近くに無いときは少し手前から。カタカナの語の途中からにはしない
      const kana = /[ァ-ヶー]/;
      for (from = start - 10; start - from < lead && kana.test(raw[from]) && kana.test(raw[from - 1]); from--);
    }
  }
  const stop = raw.indexOf('\n', from);
  const paragraphEnd = stop < 0 ? raw.length : stop;
  const to = Math.min(paragraphEnd, from + width);

  const text = pieces(field.text, found, from, to);
  if (from > paragraph && !'。！？'.includes(raw[from - 1])) text.unshift(['…', false]);
  if (to < paragraphEnd) text.push(['…', false]);
  return { kind: field.kind, label: pieces(field.label, weights[field.kind]?.[0] ? ranges(field.label, terms, loose) : []), text };
}
