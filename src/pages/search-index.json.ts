import type { APIRoute } from 'astro';
import { searchEntries } from '@/data/search';

// 検索ページが読み込む、全役職の検索用データ
export const GET: APIRoute = () => new Response(JSON.stringify(searchEntries), { headers: { 'Content-Type': 'application/json; charset=utf-8' } });
