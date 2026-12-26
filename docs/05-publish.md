# 確かめて公開する

この章でできること: 直した内容を手元で確かめてから GitHub に送り、公開サイトに反映させます。`main` ブランチに入った変更は、1分ほどで自動的に公開されます。

## 公開のしくみ

- 公開の手順は `.github/workflows/deploy.yml` に書いてあります。`main` か `feature/rework` ブランチに push があるたびに、GitHub Actions がサイトをビルドして GitHub Pages に公開します。
- ビルドは GitHub の側でやり直します。手元の `dist/` フォルダは公開には使われず、Git にも入りません。
- プルリクエストを作っただけでは、サイトのビルドも公開も行われません。ビルドが通るかどうかは、マージする前に手元の `bun run build` で確かめます。
- プルリクエストで自動で動くのは、「Check button images」（`.github/workflows/check-images.yml`）という確認だけです。役職ページの能力の説明に付けている画像が、本体とそろっているかを見ます。30秒ほどで終わり、結果はプルリクエストのページに出ます。

## 公開前のチェックリスト

- [ ] `bun run build` が `Complete!` で終わる
- [ ] `bun run preview` で、直したページが思ったとおりに見える
- [ ] スマホの幅でも崩れていない
- [ ] `git status` に、変えたつもりのないファイルが出ていない

## 手順

### 1. ビルドが通ることを確かめる

`NebulaWiki` フォルダで、次を実行します。

```powershell
bun run build
```

ページごとに `├─ /roles/crewmate/agent/index.html` のような行が流れ、最後に次の2行が出れば成功です。

```text
12:01:05 [build] 140 page(s) built in 8.20s
12:01:05 [build] Complete!
```

ページの数は、役職の数で変わります。はじめてのビルドは画像の変換があるので時間がかかります（数十秒かかることがあります）。2回目からは、数秒から10秒ほどで終わります。

`[ERROR]` の行と `error: script "build" exited with code 1` が出たときは失敗です。この章の「うまくいかないとき」を見て直し、通るまでビルドをやり直します。ログのどの行を読めばよいかは、[エラーの読み方](errors.md) の「`bun run build` のログ」にあります。

### 2. ビルドした結果を開く

`bun dev` を動かしているときは、先に Ctrl + C で止めます。そのあと、次を実行します。

```powershell
bun run preview
```

次の2行が出れば成功です。

```text
 astro  v7.4.14 ready in 20 ms
┃ Local    http://127.0.0.1/NebulaWiki/
```

表示された URL をブラウザで開きます。ここで見えるのは、公開されるものと同じファイルです。

### 3. 直したページを見る

直したページを開いて、次の点を見ます。

- 文面が思ったとおりになっている
- 役職名のリンクにカーソルを乗せると説明カードが出て、押すとその役職のページへ移る
- 外部サイトへのリンクなど、自分で URL を書いたリンクは、実際に押して開ける

本文の役職へのリンクと「関連する役職」は、存在しない役職 ID を書くとビルドが止まるので、手順1が通っていれば切れていません。自分で書いた URL はビルドでは確かめられないので、ここで押して確かめます。

`bun run preview` は、ファイルを保存しても表示が変わりません。直したら、手順1からやり直します。

### 4. スマホの幅で見る

Chrome か Edge で、手順3のページを開いたまま F12 を押します。開発者ツールが開いたら Ctrl + Shift + M を押し、上に出る欄で幅を 390 前後にします。

横にスクロールせず、文字や画像がはみ出していなければ成功です。

![幅 390 で見たシェリフのページ](images/05-phone-width.png)

### 5. preview を止める

`bun run preview` を実行したターミナルで Ctrl + C を押します。入力待ちの表示に戻れば成功です。

### 6. 変えたファイルを確かめる

```powershell
git status
```

自分が変えたファイルだけが出ていれば成功です。中身は `git diff` で見られます。`dist/` と `node_modules/` は Git の対象外なので、ここには出ません。

### 7. ブランチを作ってコミットする

ブランチの名前とコミットのメッセージは、内容に合わせて変えます。

```powershell
git switch -c fix-sheriff-text
git add .
git commit -m "シェリフの説明を直す"
```

`1 file changed` のように、変えたファイルの数が出れば成功です。

### 8. push してプルリクエストを作る

```powershell
git push -u origin fix-sheriff-text
```

push が終わったら、GitHub のリポジトリのページを開きます。上に出る「Compare & pull request」を押し、マージ先が `main` になっていることを確かめて、プルリクエストを作ります。

作ってから30秒ほどで、プルリクエストのページの下のほうに「Check button images」の結果が出ます。緑のチェックが付けば成功です。赤い × が付いたときは、「うまくいかないとき」の「プルリクエストの Check button images に赤い × が付いた」を見ます。

### 9. マージする

プルリクエストの内容を確かめて、マージします。`main` に入った時点で、公開の処理が自動で始まります。

### 10. 公開の処理が終わったことを確かめる

リポジトリの「Actions」タブを開き、左の一覧から「Deploy to GitHub Pages」を選びます。一番上が最新の実行で、題名はコミットのメッセージです。同じ一覧にある「Check button images」は画像の確認で、公開はしません。

| 印 | 意味 |
| --- | --- |
| 黄色い丸 | 実行中です。1分ほど待ちます |
| 緑のチェック | 成功です。公開サイトに反映されています |
| 赤い × | 失敗です。公開サイトは前のままです |

実行を開くと、`build` と `deploy` の2つの箱が並びます。両方に緑のチェックが付けば成功です。`deploy` の箱には、公開先の URL が出ます。

### 11. 公開サイトで見る

公開先の URL で、直したページを開きます。直した内容が見えれば完了です。

前の内容のままのときは、Ctrl + F5 で読み込み直します。

### 12. 手元を `main` に戻す

```powershell
git switch main
git pull
```

マージした変更が手元の `main` に入れば成功です。次の作業は、ここから新しいブランチを作って始めます。

## 公開の設定（リポジトリごとに最初の1回）

ふだんの更新では触りません。リポジトリを新しく用意したときや、フォークで自分用のサイトを公開するときに確かめます。

### Pages の公開元を GitHub Actions にする

1. GitHub でリポジトリの「Settings」を開きます。
2. 左の一覧から「Pages」を選びます。
3. 「Build and deployment」の「Source」を「GitHub Actions」にします。

### 公開先の URL

公開先は `https://<所有者>.github.io/<リポジトリ名>/` です。この2つの部分は、別々の場所で決まります。

| 部分 | 決まる場所 | 変えるとき |
| --- | --- | --- |
| `https://<所有者>.github.io` | `deploy.yml` が、リポジトリの所有者の名前から作ってビルドに渡します（`SITE`） | 変える必要はありません。フォークでは、自動でフォークの所有者の名前になります |
| `/NebulaWiki/` | `astro.config.mjs` の `base` | リポジトリの名前を `NebulaWiki` から変えたときは、`base` も同じ名前に変えます |

`SITE` は、SNS などにリンクを貼ったときに出る、ページの URL と画像の URL に使われます。手元のビルドでは渡されないので、`astro.config.mjs` に書いてある既定の値（`https://dolly1016.github.io`）が使われます。ページどうしのリンクには影響しません。

### 公開するブランチ

公開の処理が動くブランチは、`deploy.yml` の次の行で決まります。

```yaml
on:
  push:
    branches: [main, feature/rework]
```

ほかのブランチに push したときにも公開したい場合は、ここにブランチの名前を足します。

### 旧サイトの URL

旧サイトの URL（`assignable.html?crewmates/sheriff` の形）は、新しい役職ページへ自動で送られます。送り先の一覧は、ビルドのたびに役職データ（roles.json）から作り直されます。役職を足したときも、`src/pages/assignable.html.ts` を触る必要はありません。

## うまくいかないとき

### ビルドが `unknown role:` で止まる

存在しない役職 ID が書かれています。

```text
11:57:57 [ERROR] [build] Caught error rendering /roles/crewmate/sheriff: Error: unknown role: crewmates/madmatee
unknown role: crewmates/madmatee
error: script "build" exited with code 1
```

`rendering` の後ろが止まったページで、`unknown role:` の後ろが見つからなかった役職 ID です。この例では、`src/pages/roles/crewmate/sheriff.astro` の中の `crewmates/madmatee` を直します。

正しい役職 ID は、`src/data/roles.json` の `id` です。大文字と小文字も区別されます。

`bun dev` を動かしているときは、同じ間違いをブラウザのエラーの画面で確かめられます。ターミナルには次の行が出ます。

```text
11:58:17 [ERROR] unknown role: crewmates/madmatee
```

ID がどのファイルの何行目に書いてあるかは、次のコマンドでわかります。

```powershell
git grep -n "crewmates/madmatee" -- src
```

ほかのエラーの文と、画面やログの読み方は [エラーの読み方](errors.md) にあります。

### `bun run preview` で開くと 404 になる

404 の画面は2種類あります。

- 大きく「ページが見つかりません」と出て、サイトのヘッダーが付いている画面は、この Wiki の 404 ページです。その URL のページが `dist/` にありません。URL のつづりを確かめます。合っているのに出るときは、直前のビルドが失敗して `dist/` が作りかけのまま残っています。`bun run build` が `Complete!` で終わることを確かめてから、もう一度 `bun run preview` を実行します。
- 英語で `404: Not Found` とだけ出る画面は、Astro が出しています。URL が `/NebulaWiki/` で始まっていないか、最後の `/` が抜けています。`…/roles/crewmate/sheriff/` のように、`/` で終わる URL を開きます。

### `error: Missing entrypoints. What would you like to bundle?` と出る

`bun build` と入力しています。これは Bun 自身の別のコマンドです。`bun run build` と入力します。

### Actions の実行に赤い × が付いた

実行を開き、× が付いた箱（`build` か `deploy`）を押してログを読みます。

`build` は、手元の `bun run build` と同じビルドを GitHub の上で行います。ログの `[ERROR]` の行を読み、手元でビルドして同じエラーを直してから、もう一度 push します。

手元の Windows ではビルドが通るのに、`build` だけが `Cannot find module` や `failed to resolve import` で失敗するときは、ファイルの名前の大文字と小文字が、import の行と違っています。Windows は大文字と小文字を区別せず、GitHub の側（Linux）は区別します。

`deploy` のログに次の行があるときは、そのブランチからの公開が GitHub の設定で止められています。

```text
Branch "feature/rework" is not allowed to deploy to github-pages due to environment protection rules.
```

リポジトリの「Settings」から「Environments」の「github-pages」を開き、「Deployment branches and tags」に、公開したいブランチを足します。

### プルリクエストの Check button images に赤い × が付いた

能力の説明の画像（`src/assets/buttons/`）が本体とそろっていません。結果の行を押すとログが開きます。ログには、絵が本体と違う画像（`古い:` の行）か、本体のヘルプにあるのにどのページにも出していない画像の一覧が出ています。

直し方は [本体の更新をデータに取り込む](03-sync-game.md) の「能力の説明の画像を合わせる」にあります。手元でツールを流し、書き換わったファイルをコミットして push すると、確認がもう一度動きます。

役職ページの文面を直しただけなら、この確認は通ります。ページから能力の画像を外したときと、`src/data/game-source.json` や `src/assets/buttons/` を変えたときに、× が付くことがあります。

### Actions の実行が cancelled になった

短いあいだに続けて push やマージをすると、順番を待っていた途中の実行が取り消されることがあります。一番新しい実行に緑のチェックが付いていれば、最新の内容が公開されています。

### 公開サイトが前の内容のまま

次の順に確かめます。

1. 「Actions」タブで、最新の実行に緑のチェックが付いているか。
2. 変更が `main`（または `feature/rework`）に入っているか。それ以外のブランチに push しただけでは公開されません。
3. ブラウザが前の内容を覚えていないか。Ctrl + F5 で読み込み直します。

### 公開の処理だけをやり直したい

「Actions」タブで「Deploy to GitHub Pages」を選び、右にある「Run workflow」を押します。ブランチを選んで、もう一度「Run workflow」を押します。
