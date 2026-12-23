import type { APIRoute } from 'astro';
import { roleHref, roles } from '@/data/meta';

// 旧サイトの役職ページ（assignable.html?crewmates/agent）を、新しい役職ページへ送る。
// 旧サイトの名前は役職の id と同じ。一覧に無い名前や、名前の無い URL は役職一覧へ送る
const base = import.meta.env.BASE_URL;
const rolesHref = `${base}roles/`;
const pages = Object.fromEntries(roles.map((role) => [role.id.toLowerCase(), roleHref(role)]));

// SNS などが後ろに足すパラメータ（&fbclid=… や末尾の =）は読み飛ばす
const html = `<!doctype html>
<html lang="ja">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width" />
    <meta name="robots" content="noindex" />
    <meta name="color-scheme" content="dark" />
    <title>Nebula on the Ship 公式Wiki</title>
    <script>
      (function () {
        var pages = ${JSON.stringify(pages).replaceAll('<', '\\u003c')};
        var name = location.search.slice(1).split('&')[0].replace(/=$/, '');
        try {
          name = decodeURIComponent(name);
        } catch (e) {}
        name = name.toLowerCase();
        location.replace(Object.prototype.hasOwnProperty.call(pages, name) ? pages[name] : ${JSON.stringify(rolesHref)});
      })();
    </script>
    <noscript><meta http-equiv="refresh" content="0; url=${rolesHref}" /></noscript>
  </head>
  <body>
    <p><a href="${rolesHref}">役職一覧</a>へ移動します。</p>
  </body>
</html>
`;

export const GET: APIRoute = () => new Response(html, { headers: { 'Content-Type': 'text/html; charset=utf-8' } });
