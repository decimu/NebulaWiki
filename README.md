# Nebula on the Ship 公式Wiki

Among Us に役職や新機能を追加する Mod「Nebula on the Ship」（NoS）の公式 Wiki のソースです。[Astro](https://astro.build/) で組み立てた静的サイト（あらかじめ作っておいた HTML のファイルを、そのまま配るサイト）で、GitHub Pages で公開しています。

公開先: <https://dolly1016.github.io/NebulaWiki/>

役職の名前、説明、設定項目は本体（Nebula on the Ship のソース）から取り込んだデータで、能力の解説は役職ページに直接書いた文章です。

## 手元で開く

Git と [Bun](https://bun.com/) が入っていれば、次のコマンドで手元のサイトが開きます。Node.js は入れなくても動きます。

```powershell
git clone https://github.com/Dolly1016/NebulaWiki.git
cd NebulaWiki
bun install
bun dev
```

`Local    http://127.0.0.1/NebulaWiki/` と表示されたら、その URL をブラウザで開きます。止めるときは Ctrl + C です。

くわしい手順と、うまくいかないときの直し方は [準備して手元で開く](docs/01-setup.md) にあります。

## よく使うコマンド

どれもリポジトリの一番上のフォルダで実行します。

| コマンド | すること |
| --- | --- |
| `bun install` | 必要なパッケージを入れます。最初の1回と、`git pull` のあとに実行します |
| `bun dev` | 手元のサーバーを起動します。ファイルを保存すると、開いているページにすぐ反映されます |
| `bun run build` | 公開用のファイルを `dist/` に作ります。公開前の確認に使います |
| `bun run preview` | `dist/` の中身を手元で開きます |

ビルドは `bun build` ではなく `bun run build` です。`bun build` は Bun 自身の別のコマンドです。

## 更新のしかた

| やりたいこと | 読む章 |
| --- | --- |
| はじめて触るので、手元でサイトを開きたい | [準備して手元で開く](docs/01-setup.md) |
| 役職ページの文章を直したい | [役職ページの文面を直す](docs/02-edit-page.md) |
| 本体が更新されたので、役職の名前や設定項目を合わせたい | [本体の更新をデータに取り込む](docs/03-sync-game.md) |
| 新しい役職のページを作りたい | [役職を足す](docs/04-add-role.md) |
| 直した内容を公開したい | [確かめて公開する](docs/05-publish.md) |
| 役職ページで使える部品を調べたい | [役職ページの部品](docs/parts.md) |
| エラーが出たので、読み方と直し方を知りたい | [エラーの読み方](docs/errors.md) |

## フォルダの地図

```text
NebulaWiki/
├── src/
│   ├── pages/              ページ。ファイルの場所がそのまま URL になります
│   │   ├── index.astro         トップページ
│   │   ├── roles/index.astro   役職一覧
│   │   ├── roles/crewmate/     役職ページ(クルーメイト)。1役職が1ファイルです
│   │   ├── roles/impostor/     役職ページ(インポスター)
│   │   ├── roles/neutral/      役職ページ(第三陣営)
│   │   ├── roles/modifier/     役職ページ(モディファイア)
│   │   ├── roles/ghost/        役職ページ(幽霊役職)
│   │   ├── roles/groups/       能力グループのページ(1つのファイルから全グループを作ります)
│   │   ├── search/             検索ページ
│   │   ├── 404.astro           無い URL を開いたときに出るページ
│   │   └── assignable.html.ts  旧サイトの URL を新しいページへ送る転送
│   ├── layouts/            ページの共通の枠(ヘッダーとフッター、役職ページの骨組み)
│   ├── components/         ページの部品
│   ├── data/               役職データ(roles.json)、取り込んだ本体の版(game-source.json)、設定項目(options.json)、陣営と能力グループ(meta.ts)
│   ├── assets/             画像(役職アイコン、背景のイラスト、能力の説明の画像、陣営の紋章、タグ)
│   ├── scripts/            ブラウザで動くスクリプト(検索、説明カードなど)
│   └── styles/             色と共通のスタイル(global.css)
├── public/                 そのまま公開されるファイル(favicon、SNS 用の画像)
├── templates/              役職ページのひな形(陣営ごとに1つ)。新しい役職のページは、これを複製して作ります
├── tools/                  本体のソースから役職データ、アイコン、背景のイラスト、能力の説明の画像を作り直す Python スクリプト
├── legacy/                 旧サイトのファイル。設定項目の説明の元として tools が読みます
├── docs/                   このマニュアル
├── .github/workflows/      公開の自動化(deploy.yml)と、能力の説明の画像の確認(check-images.yml)
├── astro.config.mjs        サイトの設定(公開先の URL、フォント、手元のサーバーのポート)
└── package.json、bun.lock  使うパッケージとその版
```

`node_modules/`、`dist/`、`.astro/` はコマンドが作るフォルダです。Git には入らず、消しても `bun install` と `bun run build` で作り直せます。

## 公開のしくみ

`main` ブランチに入った変更は、GitHub Actions が自動でビルドして GitHub Pages に公開します。push から公開までは1分ほどです。手順と設定は [確かめて公開する](docs/05-publish.md) にあります。

プルリクエストを出すと、能力の説明の画像が本体とそろっているかの確認も自動で動きます。中身は [本体の更新をデータに取り込む](docs/03-sync-game.md) の「能力の説明の画像を合わせる」にあります。
