import roleData from '@/data/roles.json';
import embCrew from '@/assets/emblems/crew.png';
import embImp from '@/assets/emblems/imp.png';
import embNeu from '@/assets/emblems/neu.png';
import embMod from '@/assets/emblems/mod.png';
import embGhost from '@/assets/emblems/ghost.png';
import tagBeginner from '@/assets/tags/beginner.png';
import tagFunny from '@/assets/tags/funny.png';
import tagDifficult from '@/assets/tags/difficult.png';
import tagChaotic from '@/assets/tags/chaotic.png';

export type Role = (typeof roleData)[number];

const base = import.meta.env.BASE_URL;

export const roles: Role[] = [...roleData].sort((a, b) => a.jp.localeCompare(b.jp, 'ja'));

export const factions = [
  {
    key: 'crew',
    label: 'クルーメイト',
    en: 'Crewmate',
    color: '#8CFFFF',
    tint: 'tint-crewmate',
    text: 'text-crewmate',
    emblem: embCrew,
    win: 'インポスターを全員追放するか、タスクをすべて完了する（クルーメイト共通）',
  },
  { key: 'imp', label: 'インポスター', en: 'Impostor', color: '#FF5A5A', tint: 'tint-impostor', text: 'text-impostor', emblem: embImp, win: 'インポスター陣営と同じ' },
  { key: 'neu', label: '第三陣営', en: 'Neutral', color: '#FFC93C', tint: 'tint-neutral', text: 'text-neutral', emblem: embNeu, win: '' },
  { key: 'mod', label: 'モディファイア', en: 'Modifier', color: '#C9C3E6', tint: 'tint-modifier', text: 'text-modifier', emblem: embMod, win: '' },
  { key: 'ghost', label: '幽霊役職', en: 'Ghost', color: '#B79CFF', tint: 'tint-ghost', text: 'text-ghost', emblem: embGhost, win: '' },
] as const;

// 説明文は Role.dat の configuration.tag.* から
export const tags = [
  { key: 'beginner', label: '初心者向け', icon: tagBeginner, desc: 'この役職は操作が簡単で、初心者にもおすすめです。' },
  { key: 'funny', label: '面白い', icon: tagFunny, desc: 'この役職は独特で面白い能力を持っています。一味違うゲームを楽しみたい方にお勧めです。' },
  { key: 'difficult', label: '難しい', icon: tagDifficult, desc: 'この役職は特殊で難しい操作が求められます。フリープレイなどで一度確認してみることをお勧めします。' },
  { key: 'chaotic', label: '闇鍋向き', icon: tagChaotic, desc: 'この役職は闇鍋向きです。' },
] as const;

export type Tag = (typeof tags)[number];

export const tagByKey = (key: string) => tags.find((t) => t.key === key);

// TODO: 役職ページを作ったら URL を合わせる
export const roleHref = (role: Role) => `${base}roles/${role.id.split('/')[1]}/`;
export const factionHref = (key: string) => `${base}roles/#f-${key}`;
export const tagHref = (key: string) => `${base}roles/tags/${key}/`;
