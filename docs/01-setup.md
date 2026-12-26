# 準備して手元で開く

この章でできること: 自分の PC に Wiki のソースを取ってきて、ブラウザで手元のサイトを開けるようになります。一度済ませれば、次からは「2回目からの始め方」だけで作業を始められます。

## 必要なもの

| 道具 | 使いみち |
| --- | --- |
| Git | ソースの取得と、変更の送信に使います |
| [Bun](https://bun.com/) | サイトを組み立てます。パッケージの取得も、手元のサーバーの起動も Bun が行います |
| エディタ | ファイルを編集します。Visual Studio Code など、フォルダごと開けるものが便利です |

Bun は JavaScript の実行環境です。C# の `dotnet` コマンドのように、パッケージの取得（`bun install`）と実行（`bun dev`）を1つのコマンドで行います。パッケージは、このサイトを組み立てるのに使う外部のライブラリです（Astro など）。使うものの一覧は `package.json` にあります。

Node.js は入れなくても動きます。Bun が代わりに実行します。

このマニュアルの手順は Bun 1.4.5 で確かめています。Bun は Windows 10 のバージョン 1809 以降で動きます。

## 手順

### 1. Bun を入れる

PowerShell を開いて、次を実行します。

```powershell
powershell -c "irm bun.sh/install.ps1|iex"
```

mac と Linux では、ターミナルで `curl -fsSL https://bun.com/install | bash` を実行します。

入ったかどうかは、次の手順で確かめます。

### 2. Bun が入ったことを確かめる

PowerShell を開き直して、次を実行します。

```powershell
bun --version
```

`1.4.5` のように版の番号が出れば成功です。

### 3. ソースを取ってくる

作業用のフォルダで、次を実行します。

```powershell
git clone https://github.com/Dolly1016/NebulaWiki.git
```

`NebulaWiki` というフォルダができれば成功です。フォークで作業するときは、URL を自分のフォークのものに読み替えます。

### 4. フォルダに入る

```powershell
cd NebulaWiki
```

`dir` を実行して、`package.json` と `astro.config.mjs` が見えれば成功です。これ以降のコマンドは、すべてこのフォルダで実行します。

### 5. パッケージを入れる

```powershell
bun install
```

次のように `packages installed` の行が出て、`node_modules` フォルダができれば成功です。パッケージの数は変わることがあります。

```text
bun install v1.4.5 (a7733435c)

+ @lucide/astro@1.91.0
+ @tailwindcss/vite@4.3.5
+ astro@7.4.14
+ tailwindcss@4.3.5

200 packages installed [546.00ms]
```

### 6. 手元のサーバーを起動する

```powershell
bun dev
```

数秒待って、次の2行が出れば成功です。

```text
 astro  v7.4.14 ready in 3421 ms
┃ Local    http://127.0.0.1/NebulaWiki/
```

このターミナルは開いたままにします。サーバーは、止めるまで動き続けます。

このサイトのページは、プログラムがファイルから組み立てて作ります。そのため、ファイルをブラウザで直接開いても表示できません。`bun dev` は、ページを組み立ててブラウザに渡す小さなサーバーを、自分の PC の中で動かします。`127.0.0.1` は、自分の PC 自身を指すアドレスです。ほかの PC からは見えません。

`New version of Astro available` という案内が出ることがあります。そのままで動くので、何もしなくてかまいません。

### 7. ブラウザで開く

ブラウザのアドレス欄に、表示された URL を入れます。

```text
http://127.0.0.1/NebulaWiki/
```

「Nebula on the Ship 公式Wiki」のトップページが出れば成功です。最初に開くページだけ、表示まで時間がかかります。数十秒かかることもあります。

![手元で開いたトップページ](images/01-top.png)

手元のサーバーで開いているあいだは、画面の下の中央に Astro の小さなツールバーが出ます。公開サイトには出ません。

ページを開くたびに、ターミナルに次のような記録が1行ずつ出ます。`[200]` は表示できたという意味です。

```text
11:54:29 [200] / 246ms
```

### 8. サーバーを止める

サーバーを起動したターミナルで Ctrl + C を押します。

入力待ちの表示に戻れば成功です。ブラウザのページは、再読み込みすると開けなくなります。

## 2回目からの始め方

`NebulaWiki` フォルダで、次の3つを順に実行します。

```powershell
git pull
bun install
bun dev
```

`bun install` は、入れるものが無ければ `(no changes)` と表示してすぐに終わります。

## 手元のサーバーでできること

サーバーが動いているあいだは、次のように使えます。

- ファイルを保存すると、開いているページが自動で新しい内容になります。再読み込みは要りません。
- 書き間違いでページを作れなくなると、ブラウザにエラーの画面が重なって出ます。ターミナルにも `[ERROR]` の行が出ます。直して保存すると、エラーの画面は消えます。読み方は [エラーの読み方](errors.md) にあります。
- URL は、公開サイトの `https://<所有者>.github.io` の部分を `http://127.0.0.1` に読み替えたものです。たとえばシェリフのページは `http://127.0.0.1/NebulaWiki/roles/crewmate/sheriff/` です。

## うまくいかないとき

### `bun` が見つからないと言われる

Bun を入れた直後は、開いていた PowerShell からは `bun` が見えません。PowerShell を開き直します。

開き直しても見つからないときは、次を実行します。

```powershell
& "$env:USERPROFILE\.bun\bin\bun" --version
```

これで版の番号が出るなら、Bun は入っていて、場所が PATH に登録されていないだけです。次を実行して PATH に足し、PowerShell を開き直します。

```powershell
[System.Environment]::SetEnvironmentVariable(
  "Path",
  [System.Environment]::GetEnvironmentVariable("Path", "User") + ";$env:USERPROFILE\.bun\bin",
  [System.EnvironmentVariableTarget]::User
)
```

### `Another astro dev server is already running.` と出て止まる

同じフォルダで、手元のサーバーがすでに動いています。

```text
Another astro dev server is already running.
  URL:  http://127.0.0.1
  PID:  31532
Run `astro dev stop` to stop it, or use `astro dev --force` to replace it.
error: script "dev" exited with code 1
```

先に起動したターミナルをさがして、そのまま使います。見つからないときは、次を実行して止めてから、`bun dev` を起動し直します。

```powershell
bun astro dev stop
```

`Stopped dev server` と出れば、止まっています。

### `Port 80 is in use, trying another one...` と出る

手元のサーバーは 80 番のポートを使います。ほかのプログラムが 80 番を使っていると、この行が出て、次の番号で起動します。

```text
12:05:52 [vite] Port 80 is in use, trying another one...
 astro  v7.4.14 ready in 3273 ms
┃ Local    http://127.0.0.1:81/NebulaWiki/
```

エラーではありません。`Local` の行に出た、番号つきの URL を開きます。

番号を自分で決めたいときは、次のように指定します。

```powershell
bun dev --port 4321
```

このときの URL は `http://127.0.0.1:4321/NebulaWiki/` です。

### `listen EACCES: permission denied 127.0.0.1:80` と出て止まる

mac や Linux では、管理者でないユーザーが 80 番のポートを開けないことがあります。ポートを指定して起動します。

```bash
bun dev --port 4321
```

### ブラウザに `404: Not Found` と出る

URL を確かめます。次の2つのどちらかであることが多いです。

- `http://127.0.0.1/` だけを開いている。このサイトは `/NebulaWiki/` の下にあるので、`http://127.0.0.1/NebulaWiki/` を開きます。
- URL の最後の `/` が抜けている。`…/roles/crewmate/sheriff` ではなく `…/roles/crewmate/sheriff/` を開きます。

### 「ページが見つかりません」というページが出る

この Wiki の 404 ページです。サーバーは動いていて、開いた URL のページが無いときに出ます。URL のつづりを確かめます。役職ページの URL は `…/roles/crewmate/sheriff/` のように、陣営のフォルダの名前と役職の名前でできています。つづりの近い役職があるときは、「もしかして、この役職ですか？」の下に候補が出ます。

公開サイトでも、無い URL を開くと同じページが出ます。

### `Node.js v18.20.8 is not supported by Astro!` と出て止まる

PC に古い Node.js が入っていると、Bun はその Node.js を使おうとして、次のように止まります。

```text
Node.js v18.20.8 is not supported by Astro!
Please upgrade Node.js to a supported version: ">=22.23.4"
error: script "dev" exited with code 1
```

直し方は2つあります。どちらかで動きます。

- `--bun` を付けて、Node.js を使わずに Bun に実行させます。`bun --bun dev`、`bun --bun run build`、`bun --bun run preview` のように、`bun` のすぐ後ろに付けます。
- Node.js を 22.23.4 以降に更新します。

### `Could not fetch from https://fonts.google.com/metadata/fonts` と出る

サイトの文字に使うフォントは、起動やビルドのときに Google Fonts から取ってきます。オフラインのときや、通信が制限されているネットワークでは取れず、この行と次の警告が出ます。

```text
[WARN] [assets] No data found for font family Noto Sans JP. Review your configuration
```

サーバーは起動し、ページも開けます。ただし文字は PC に入っているフォントで表示されるので、公開サイトとは見た目が少し変わります。文面の確認には、そのまま使えます。
