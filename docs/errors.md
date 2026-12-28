# エラーの読み方

書き方を間違えると、サイトは崩れたまま表示されるのではなく、エラーを出して止まります。エラーには、何が起きたかと、どこで見つかったかが書いてあります。このページでは、エラーの読み方と、間違えた場所のさがし方を説明します。

Web の知識は要りません。C や C# でコンパイルエラーを読んだり、デバッガで呼び出しの順を追ったりしたことがあれば、同じ読み方ができます。

## エラーが出るしくみ

`src/pages/` の `.astro` ファイルは、ページの HTML を作るプログラムです。ブラウザに届くのは、このプログラムを動かした結果です。エラーは、ページを作っている途中で出ます。

エラーが出るのは、次の4か所です。

| 出る場所 | いつ出るか |
| --- | --- |
| ブラウザの画面 | `bun dev` の実行中に、間違いのあるページを開いたとき。「An error occurred.」という画面に変わる |
| `bun dev` のターミナル | 上と同時。`[ERROR]` の行が出る |
| `bun run build` のターミナル | ビルドが間違いのあるページまで進んだとき。そこで止まり、最後に `exited with code 1` と出る |
| GitHub の Actions のログ | push したあとのビルドが失敗したとき。出る内容は `bun run build` と同じ |

`bun dev` は、ブラウザで開いたページだけをその場で作ります。開いていないページの間違いは出ません。全部のページを確かめるのは `bun run build` です。

ビルドが止まると、公開の処理も止まります。間違いのあるページが公開されることはなく、公開サイトは前のままです。

## エラーの画面の読み方

シェリフのページ（`src/pages/roles/crewmate/sheriff.astro`）で、ヴァニティへのリンクの ID を `neutral/vanitiy` と打ち間違えたときの画面です。正しくは `neutral/vanity` です。

![エラーの画面。上から、エラーの種類、エラーの文、場所、コード、Stack Trace の順に並んでいる](images/error-screen-map.png)

| 図の番号 | 部分 | この画面では | 読み方 |
| --- | --- | --- | --- |
| 1 | エラーの種類 | `Error` | 小さい赤い字です。`CompilerError` なら、タグの書き方の間違いです |
| 2 | エラーの文 | `unknown role: neutral/vanitiy` | 何が起きたかです。最初にここを読みます |
| 3 | 場所 | `data/meta.ts:202:20` | エラーが見つかったファイル、行、行の中の位置です。`ファイル:行:位置` の並びは、C のコンパイラと同じです |
| 4 | コード | 202行目が赤い | 見つかった行と、その前後です |
| 5 | Stack Trace | `Error: unknown role: …` から下 | そこに来るまでの呼び出しの順です。デバッガのバックトレースと同じものです |

この画面は、手元のサーバー（`bun dev`）で見ているときだけ出ます。直して保存すると、数秒で元のページに戻ります。

## 直す場所のさがし方

3 の「場所」は、エラーが見つかった場所です。間違えた場所と同じとは限りません。場所に出たファイルによって、さがし方が変わります。

| 場所に出たファイル | 間違いのある所 | 例 |
| --- | --- | --- |
| いま編集しているページのファイル | その行か、少し上の行 | 閉じタグを忘れた |
| 触っていないファイル（`data/meta.ts` など） | 編集しているページのファイル。エラーの文に出ている値を書いた所 | 役職データに無い ID を書いた |
| 場所が出ない | エラーの文の中に、ファイルの名前が出ている | 無い画像を読み込もうとした |

次の2つの例で、順に説明します。

## 例1: unknown role（場所が触っていないファイル）

上の図の画面です。

### 何が起きているか

エラーの文 `unknown role: neutral/vanitiy` は、「`neutral/vanitiy` という役職は知らない」という意味です。コロンのあとが、ページに書かれていた ID です。

場所の `data/meta.ts:202:20` に出ているコードは、次の行です。

```ts
if (!role) throw new Error(`unknown role: ${id}`);
```

「役職データに見つからなければ、エラーを出して止める」という検査です。この行は正しく動いています。直す場所は `meta.ts` ではありません。

ページからここまでは、次の順で呼び出されています。

```text
sheriff.astro の39行目        <RoleLink id="neutral/vanitiy" /> と書いた    … 間違えた所
  components/role-link.astro    受け取った ID を roleById に渡す
    data/meta.ts の202行目      役職データに無いので、エラーを出して止める    … 見つかった所
```

`<RoleLink id="…" />` は、部品に ID を渡す書き方です。関数に引数を渡すのと同じです。C でいえば、ライブラリの関数に間違った引数を渡して、関数の中の `assert` で止まった状態です。止まった行はライブラリの中ですが、直すのは呼び出した側です。

### どのページかを知る

`meta.ts` の検査は、すべてのページから呼ばれます。どのページで間違えたかは、次のどれかでわかります。

- ブラウザのアドレス欄の URL。`…/roles/crewmate/sheriff/` なら `src/pages/roles/crewmate/sheriff.astro` です。
- ビルドのログの `Caught error rendering /roles/crewmate/sheriff` の行。
- 次のコマンド。エラーの文に出ている ID が書いてあるファイルと行が、全部出ます。

  ```powershell
  git grep -n "neutral/vanitiy" -- src
  ```

  ```text
  src/pages/roles/crewmate/sheriff.astro:39:      <p>自分をシェリフだと思い込んでいる第三陣営、<RoleLink id="neutral/vanitiy" />がいます。…
  ```

### 直す

1. ページのファイルを開き、エラーの文に出ている ID（`neutral/vanitiy`）を検索します。
2. 正しい ID を確かめます。役職の ID は `src/data/roles.json` の `"id"` です。日本語の名前（ヴァニティ）で検索すると、すぐ上の行に `"id": "neutral/vanity"` があります。
3. ID を書き直して保存します。

   ```astro
   <RoleLink id="neutral/vanity" />
   ```

4. ブラウザが数秒で元のページに戻れば成功です。

ID を書く場所は、ページの中に3つあります。Stack Trace の2行目を見ると、どれが原因かがわかります。

| Stack Trace の2行目に出るファイル | 原因のある所 |
| --- | --- |
| `components\role-link.astro` | 本文の `<RoleLink id="…" />` |
| `layouts\role.astro` | ページの上のほうの `id` か、`related` の `ids` |

ID の前半は、フォルダの名前（`crewmate`）ではなく、ID の形（`crewmates`）で書きます。対応は [役職ページの文面を直す](02-edit-page.md) の最初の表にあります。

## 例2: 閉じタグが無い（場所がページのファイル）

シェリフのページで、Tips の最後の段落の `</p>` を消したときの画面です。

![閉じタグを忘れたときのエラーの画面。1 が場所の crewmate/sheriff.astro:41:6、2 が赤くなった41行目の </Tips>、3 が閉じタグの足りない40行目の終わり](images/error-closing-tag.png)

図の 1 が場所、2 が場所の指している行、3 が実際に間違えた所です。

エラーの文は次のとおりです。

```text
Expected corresponding JSX closing tag for 'p'.
```

「`<p>` に対応する閉じタグがあるはずなのに、無い」という意味です。`'p'` の部分が、閉じ忘れたタグの名前です。JSX は、プログラムの中にタグを書く書き方の名前です。

文のあとに `(The stacktrace appears to be …)` というかっこ書きが続くことがあります。道具の中の注意書きなので、読み飛ばします。

場所（図の 1）は `crewmate/sheriff.astro:41:6`、つまり `sheriff.astro` の41行目です。41行目の `</Tips>`（図の 2）は正しい行です。`<p>` が閉じられないまま `</Tips>` が来たので、ここで初めておかしいとわかりました。足りない `</p>` は、1つ上の40行目の終わり（図の 3）です。

```astro
      <p>誤射によって死亡した場合の死因は「誤射」になります。
    </Tips>
```

C で `;` や `}` を忘れると、次の行や、もっと先の行でエラーになるのと同じです。場所に出た行から上へさかのぼって、閉じていないタグをさがします。

## ターミナルのログの読み方

### `bun dev` のログ

エラーの画面が出たとき、`bun dev` を動かしているターミナルにも同じエラーが出ます。

```text
12:00:50 [200] /roles/crewmate/sheriff/ 156ms
12:00:50 [ERROR] unknown role: neutral/vanitiy
  Stack trace:
    at roleById (…\NebulaWiki\src\data\meta.ts:202:20)
    [...] See full stack trace in the browser, or rerun with --verbose.
```

| 行 | 読み方 |
| --- | --- |
| `[200] /roles/crewmate/sheriff/` | ブラウザがこのページを開いた、という記録です。エラーの直前に出ているこの行で、どのページかがわかります |
| `[ERROR] …` | エラーの文です。画面の赤い字と同じです |
| `at roleById (…:202:20)` | エラーが見つかった場所です。`at 関数の名前 (ファイル:行:位置)` の形です |
| `[...] See full stack trace in the browser` | 続きは省かれています。全部はブラウザのエラーの画面の Stack Trace にあります |

`…` は、clone したフォルダまでの道です。閉じタグの間違いのときは、`[ERROR]` のあとに `[CompilerError]` と付き、`at` の行にページのファイルと行（`…/sheriff.astro:41:6`）が出ます。

`[200]` などの数字は、サーバーがブラウザに返した結果の番号です。`200` は返せた、`404` はその URL のページが無い、`500` は作る途中で失敗した、という意味です。エラーの画面が出ていても `200` のことがあるので、数字ではなく `[ERROR]` の行を見ます。

### Stack Trace の読み方

ブラウザのエラーの画面の下にある Stack Trace は、次のようになっています。

```text
Error: unknown role: neutral/vanitiy
    at roleById (…\src\data\meta.ts:202:20)
    at …\src\components\role-link.astro:3:1
    at AstroComponentInstance.role-link (…\node_modules\@astrojs\runtime\…)
    （このあと node_modules の行が続く）
```

- 1行目はエラーの文です。
- `at` の行は、上がエラーの見つかった所で、下へ行くほど呼び出した側です。C のデバッガのバックトレースと同じ並びです。
- `src\` の行は、この Wiki のコードです。上から順に読みます。
- `node_modules\` の行は、Astro などの道具の中です。読み飛ばします。

ページのファイル（`sheriff.astro`）は、Stack Trace に出ないことがあります。どのページかは、「どのページかを知る」の方法で調べます。

### `bun run build` のログ

ビルドは、間違いのあるページで止まります。

```text
19:12:13   ├─ /roles/crewmate/seer/index.html (+8ms)
19:12:13   ├─ /roles/crewmate/sheriff/index.html19:12:13 [ERROR] Error: unknown role: neutral/vanitiy
    at roleById (file:///…/NebulaWiki/dist/.prerender/chunks/meta_B0Mp8A0M.mjs:542:19)
    （at の行が続く）
19:12:13 [ERROR] [build] Caught error rendering /roles/crewmate/sheriff: Error: unknown role: neutral/vanitiy
unknown role: neutral/vanitiy
  Stack trace:
    （at の行が続く）
error: script "build" exited with code 1
```

読むのは、`[ERROR] [build] Caught error rendering` の行です。`rendering` のあとが止まったページ、最後がエラーの文です。この例では、`src/pages/roles/crewmate/sheriff.astro` の中の `neutral/vanitiy` を直します。

ビルドのログの `at` の行は、`dist/.prerender/chunks/…mjs` という、ビルドの途中で作られたファイルを指します。元のファイルの行番号ではないので、読み飛ばします。行まで知りたいときは、`bun dev` でそのページを開いて、エラーの画面を見ます。

ビルドは最初の間違いで止まります。直したら、`Complete!` が出るまでビルドをやり直します。

### GitHub の Actions のログ

push したあとのビルドが失敗すると、リポジトリの「Actions」タブで、その実行に赤い × が付きます。実行を開いて `build` の箱を押すと、ログが出ます。中身は `bun run build` と同じなので、同じように `Caught error rendering` の行をさがします。手元で `bun run build` を流しても、同じエラーを出せます。

## よくあるエラーの文

`…` の部分は、書いた内容で変わります。

| エラーの文 | 意味 | 見る所と直し方 |
| --- | --- | --- |
| `unknown role: …` | 書いた ID の役職が、役職データに無い | ページの `id`、`related`、`<RoleLink>` の ID のつづりを、`src/data/roles.json` と見比べる（例1） |
| `unknown related group: …` | `relatedGroups` に書いた能力グループのキーが無いか、そのグループに「関連する役職」の見出しが無い | ページの `relatedGroups` のキーを、`src/data/meta.ts` の `groupData` の行の1つ目と見比べる（[役職ページの部品](parts.md) の「RoleLayout」） |
| `Expected corresponding JSX closing tag for '…'.` | 閉じタグ（`</p>` など）が無い | 場所に出た行から上へさかのぼって、閉じていないタグをさがす（例2） |
| `… is not defined`（部品の名前のとき。`RoleLink is not defined` など） | その部品を読み込む import の行が無い | ファイルの先頭の `---` で挟まれた部分に、その部品の import の行を足す |
| `… is not defined`（本文の言葉のとき） | 本文に `{誤射}` のように波かっこを書いた。波かっこの中は、プログラムとして読まれる | 全角の `｛` `｝` にするか、`&#123;` と `&#125;` と書く |
| `Cannot find module '@/assets/buttons/….png' imported from '…'` | import した画像のファイルが無い。`imported from` のあとが、読み込もうとしたページ | 画像の名前のつづりと、大文字と小文字を、`src/assets/buttons/` のファイルの名前とそろえる |
| `Image's and getImage's src parameter must be an imported image or a URL, …` | `icon="….png"` のように、画像の名前を文字で渡した | `icon={sheriffKillButton}` のように、import で付けた名前を `{ }` で渡す |
| `Cannot read properties of undefined (reading '…')` | 値の入っていないものを使おうとした。C の NULL の参照に当たる | `roles.json` に手で足した役職に、書いていない項目がある（[役職を足す](04-add-role.md) の「役職データに手で1件足す」） |
| `Unexpected token …, … is not valid JSON` | `.json` のファイルの書式が崩れている | 最後の項目のあとに残った `,` や、閉じていない `"` をさがす |

`… is not defined` は、画面の「場所」に出る行番号が、実際の行とずれることがあります。行番号ではなく、エラーの文に出ている名前をファイルの中で検索します。

出てくる言葉の意味は次のとおりです。

| 言葉 | 意味 | C や C# で近いもの |
| --- | --- | --- |
| `import` | ほかのファイルの部品や画像を、このファイルで使えるようにする行 | `#include`、`using` |
| module | import で読み込むファイル | ヘッダファイル、ライブラリ |
| `is not defined` | その名前のものが、宣言されていない | 未定義の識別子のエラー |
| `undefined` | 値が入っていない | `NULL`、`null` |
| closing tag | `</p>` のような閉じタグ | 閉じかっこの `}` |
| `throw new Error(…)` | エラーを出して、そこで止める | C# の `throw`、C の `assert` |
| Stack trace | エラーの場所までの、呼び出しの順 | バックトレース |

## それでも分からないとき

- `git diff` を実行して、自分が変えた行だけを見ます。エラーの原因は、ほとんどその中にあります。
- `git stash` で変更をいったん退避して、エラーが消えるかを確かめます。消えれば、原因は自分の変更の中です。`git stash pop` で変更を戻し、変えた所を1つずつ確かめます。
- エラーの文を、ID やファイルの名前の部分を除いて、この `docs/` フォルダの中で検索します。各章の「うまくいかないとき」に、その章で起きやすいエラーがあります。
