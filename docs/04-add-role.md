# 役職を足す

この章でできること: 本体に新しい役職が増えたときに、その役職のページを書き、ボタン画像を付けて、役職一覧、能力グループ、検索に出るところまで仕上げられます。

説明には、架空のクルーメイト「サンプル」（ID は `crewmates/sample`）を使います。実際に足すときは、名前と ID を読み替えてください。

## 始める前に

- [準備して手元で開く](01-setup.md) の手順で、手元のサイトを開いておきます。
- [本体の更新をデータに取り込む](03-sync-game.md) を済ませて、新しい役職が役職データ（`src/data/roles.json`）に入った状態にします。

データが入っているかは、手元のサイトの役職一覧で確かめられます。新しい役職のタイルが並んでいれば、入っています。この時点ではページがまだ無いので、タイルを押すとページが見つからない（404）という表示になります。

ツールを使わずに、役職データへ手で1件足すこともできます。やり方は、この章の「役職データに手で1件足す」にあります。

## 全体の流れ

| 手順 | 触るファイル（サンプルの場合） |
| --- | --- |
| 1. ID とフォルダを確かめる | なし |
| 2. ひな形を複製する | `src/pages/roles/crewmate/sample.astro`（新しく作る） |
| 3. 紹介文を書く | 同上 |
| 4. 能力の解説を書く | 同上 |
| 5. ボタン画像を取り出して、ボタンの説明を書く | 同上と `src/assets/buttons/sampleKillButton.png`（ツールが書き出す） |
| 6. Tips を書く | 同上 |
| 7. 関連する役職を書く | 同上と、同じ見出しを使っているページ |
| 8. 能力グループに入れる | `src/data/meta.ts` |
| 9. NEW の目印を確かめる | なし（自動で付く） |
| 10. 検索の読みを足す（名前に漢字があるときだけ） | `src/data/search.ts` |
| 11. 確かめる | なし |

部品ごとのくわしい書き方は [役職ページの部品](parts.md) に、本文の書き方は [役職ページの文面を直す](02-edit-page.md) にあります。

## 1. ID とフォルダを確かめる

1. `src/data/roles.json` を開き、新しい役職の日本語の名前で検索します。
2. 見つかった項目の `"id"` を控えます。サンプルなら `crewmates/sample` です。
3. ID の前半から、ページを置くフォルダを決めます。

| ID の前半 | ページを置くフォルダ |
| --- | --- |
| `crewmates` | `src/pages/roles/crewmate/` |
| `impostors` | `src/pages/roles/impostor/` |
| `neutral` | `src/pages/roles/neutral/` |
| `modifiers` | `src/pages/roles/modifier/` |
| `ghostRoles` | `src/pages/roles/ghost/` |

## 2. ひな形を複製する

役職ページのひな形が、陣営ごとに `templates/` フォルダにあります。どの役職ページにも共通の形が入っていて、書き換える場所には `TODO` という目印が付いています。

| 陣営 | ひな形 | 複製する先のフォルダ |
| --- | --- | --- |
| クルーメイト | `templates/crewmate.astro` | `src/pages/roles/crewmate/` |
| インポスター | `templates/impostor.astro` | `src/pages/roles/impostor/` |
| 第三陣営 | `templates/neutral.astro` | `src/pages/roles/neutral/` |
| モディファイア | `templates/modifier.astro` | `src/pages/roles/modifier/` |
| 幽霊役職 | `templates/ghost.astro` | `src/pages/roles/ghost/` |

1. 陣営のひな形を、手順1 で決めたフォルダに複製し、名前を「ID の後半 + `.astro`」にします。サンプルなら `src/pages/roles/crewmate/sample.astro` です。大文字と小文字も ID とそろえます（ID が `crewmates/niceGuesser` なら `niceGuesser.astro`）。

   PowerShell なら、次の1行で複製できます。

   ```powershell
   Copy-Item templates\crewmate.astro src\pages\roles\crewmate\sample.astro
   ```

   エクスプローラーで複製するときは、拡張子を表示する設定にしておきます。隠れたままだと、`sample.astro.astro` という名前になることがあります。
2. 複製したファイルを開き、`<RoleLayout` のすぐ次の行にある `id` の `TODO` を、新しい役職の ID の後半に書き換えます。

   ```astro
   <RoleLayout
     id="crewmates/sample"
   ```

3. ブラウザで、手元のサイトの `/NebulaWiki/roles/crewmate/sample/` を開きます。新しい役職の名前、アイコン、キャッチコピー、勝利条件が出ていれば成功です。本文には、`TODO:` で始まる仮の文が出ています。次の手順から、これを上から順に書き換えます。

   `unknown role: crewmates/TODO` というエラーの画面が出たときは、`id` がまだ書き換わっていません。

名前から勝利条件までと、ページの下のほうの設定項目は、役職データから自動で出ています。ページのファイルには書きません。

ひな形は、陣営ごとに次の点が違います。

| ひな形 | ほかとの違い |
| --- | --- |
| `crewmate.astro`、`impostor.astro`、`neutral.astro` | ID の前半と、例に使っている役職だけが違います |
| `modifier.astro` | ボタンの説明（`<KeyList>`）がありません。能力の名前の左に出る種類（`label`）が「モディファイアの特徴」になっています |
| `ghost.astro` | `label` が「幽霊役職の特徴」になっています。能力の説明の最初に、どの陣営の役職で死亡したプレイヤーに割り当てられるかを書く段落があります |

ひな形の先頭にある `//` で始まる行は、使い方の説明です。ページには出ません。書き終わったら消します。

書き上がったページを手本にしたいときは、いまある役職のページを開いて見比べます。ボタンのある役職なら `crewmate/sheriff.astro`、ボタンの無い役職なら `crewmate/bait.astro`、モディファイアなら `modifier/bloody.astro`、幽霊役職なら `ghost/clog.astro` が短くて見やすい例です。

## 3. 紹介文を書く

1. `<Fragment slot="intro">` の中の文を書き換えます。

   ```astro
   <Fragment slot="intro">
     <p>手順の確認に使う、架空のクルーメイトです。<br />2行目からは、どんな役職かを自分の言葉で紹介します。</p>
   </Fragment>
   ```

2. 保存して、キャッチコピーの下に2行で出ていれば成功です。

1行目は、役職データの概要（`roles.json` の `doc`）をもとに、何ができる役職かを1文で書きます。`<br />` で改行して、2行目（多くても3行目まで）にどんな役職かの紹介を書きます。

## 4. 能力の解説を書く

能力の解説は、本体の言語ファイルを見ながら書きます。

言語ファイルは、ゲームの中に出る文を、本体がまとめて持っているファイルです。役職の名前、ヘルプ画面に出る能力の説明、設定項目の名前などが、`"キー" : "文"` の形で1行ずつ入っています。キーは、その文がどこで使われるかを表す名前です。

場所は、本体のソース（Nebula-Public）の `NebulaPluginNova\Resources\Addons\DefaultLanguage\Language\Japanese\Roles\` の下です。陣営ごとのフォルダ（`Crewmate`、`Impostor`、`Neutral`、`Modifier`、`Ghost`）に、役職ごとの `.dat` があります。メモ帳やエディタで開けます。ナイスとイビルで共通の役職は `Complex` フォルダにあります。

シェリフの言語ファイル（`Crewmate\Sheriff.dat`）を例に、どのキーの文をページのどこに使うかを示します。

| 言語ファイルのキー | 中身の例 | ページで使う場所 |
| --- | --- | --- |
| `role.sheriff.ability.title` | `固有能力 "正義の執行"` | `<Ability name="正義の執行">` |
| `role.sheriff.ability.kill` | `<title>キル</title>キルを試みます。…` | `<KeyItem name="キル">` と、その説明 |
| `role.sheriff.tips` | `・誤射によって死亡した場合の死因は…` | `<Tips>` の段落 |
| `options.role.sheriff.…` | 設定項目の名前と説明 | ページには書かない（03 で取り込み、自動で出る） |

1. `<Ability>` の `name` を、言語ファイルの能力の名前に書き換えます。
2. `<Ability>` の中に、能力の説明を `<p>` の段落で書きます。

   言語ファイルの文は、ゲームの中のヘルプに出す短い文です。そのまま写さずに、ゲームをまだ知らない人が読んでもわかる文に書き直します。

   - `<title>キル</title>` のようなタグや、行の頭の `・` は写しません。
   - 省かれている主語や条件を補います（「誰が」「どんなときに」）。
   - 設定で変わる数字は書かず、設定項目の名前で指します（下の「文章をそろえるための決まり」）。

   ```astro
   <Ability name="能力の名前">
     <p>能力の説明を書きます。大事な言葉は<b class="font-black">太字</b>にできます。</p>
     <p>ほかの役職は<RoleLink id="crewmates/sheriff" />のように書くと、リンクと説明カードが付きます。</p>
   </Ability>
   ```

3. 保存して、「能力の解説」の下に、能力の名前と説明が出ていれば成功です。

本体に能力の名前が無い役職では、`label` を付けて `<Ability name="キル" label="役職の特徴">` のように書きます。`label` の使い分けは [役職ページの部品](parts.md) の「Ability」にあります。

## 5. ボタン画像を取り出して、ボタンの説明を書く

ボタンの無い役職では、この手順の代わりに、`<KeyList>` から `</KeyList>` までを消します。ファイルの先頭にある `KeyItem` と `KeyList` の import の行と、`// import sampleButton …` の行も消します。

モディファイアのひな形には `<KeyList>` がありません。ボタンのあるモディファイアでは、この章の「完成したページの例」から、`<KeyList>` の部分と、`KeyItem`、`KeyList`、ボタン画像の import の行を写してから始めます。

1. 画像をツールに取り出させます。本体のヘルプ画面がその役職の能力に付けている画像が、`src/assets/buttons/` に書き出されます。

   ```powershell
   python tools/button-images.py ..\Nebula-Public\NebulaPluginNova
   ```

   ```text
   更新: sampleKillButton.png <- Resources/Buttons/SampleKillButton.png
   本体のヘルプにあって、どのページにも出していない画像:
     sampleKillButton.png                 role.sample.ability.kill
   ```

2. 書き出された画像の名前を控えます。上の一覧の左が画像のファイル名、右がどの能力の画像か（言語ファイルのキー）です。同じ対応は `src/data/help-images.json` にもあります。本体のヘルプに画像が無い能力は、画像なしで書きます（`icon` を付けません）。
3. ファイルの先頭にある `// import sampleButton from '@/assets/buttons/sampleButton.png';` の行から、先頭の `// ` を消します。`//` で始まる行はコメントで、消すとその行が働くようになります。続けて、`sampleButton`（2か所）を、書き出された画像の名前に書き換えます。ボタンが複数あるときは、行を増やします。

   ```astro
   import sampleKillButton from '@/assets/buttons/sampleKillButton.png';
   ```

4. `<KeyItem>` を書き換えます。`name` はゲーム内のボタンの名前（言語ファイルの `<title>` の部分）、`icon` は import で付けた名前です。ひな形の `<KeyItem>` には `icon` が無いので、`name` のあとに足します。

   ```astro
   <KeyList>
     <KeyItem name="ボタンの名前" icon={sampleKillButton}>ボタンを押すと何が起きるかを書きます。</KeyItem>
   </KeyList>
   ```

5. 保存して、ボタンの画像の右に、名前と説明が出ていれば成功です。

## 6. Tips を書く

1. `<Tips>` の中を書き換えます。1つの段落に1つのことを書きます。

   ```astro
   <Tips>
     <p>立ち回りのこつを、1段落に1つずつ書きます。</p>
   </Tips>
   ```

2. 保存して、「Tips」の枠の中に段落が出ていれば成功です。

言語ファイルの `tips` にある仕様の補足と、その役職の立ち回りのこつを書きます。

## 7. 関連する役職を書く

「関連する役職」のうち、能力グループと同じ顔ぶれの見出し（「死体を消す役職」など）は、次の「8. 能力グループに入れる」を済ませると自動で出ます。ここで書くのは、能力グループに無い関係だけです。書くものが無ければ、`related={[` から `]}` までを消します。

1. `related` を書き換えます。見出し（`title`）と、役職の ID の並び（`ids`）の組を書きます。

   ```astro
   related={[
     { title: 'インポスター以外でキルできる役職', ids: ['crewmates/sheriff', 'neutral/vanity', 'neutral/jackal', 'neutral/tyrant'] },
   ]}
   ```

   いまあるページと同じ見出しを使うときは、並べる役職もそのページとそろえます。同じ見出しを使っているページは、次のコマンドでさがせます。

   ```powershell
   git grep -n "インポスター以外でキルできる役職" -- src/pages
   ```

   ```text
   src/pages/roles/crewmate/sheriff.astro:16:    { title: 'インポスター以外でキルできる役職', ids: ['neutral/vanity', 'neutral/jackal', 'neutral/tyrant'] },
   src/pages/roles/neutral/vanity.astro:15:    { title: 'インポスター以外でキルできる役職', ids: ['crewmates/sheriff', 'neutral/tyrant', 'neutral/jackal'] },
   ```

2. 保存して、ページの下の「関連する役職」に、見出しと役職のタイルが出ていれば成功です。
3. 同じ見出しを使っているページ（上の例なら `crewmate/sheriff.astro` と `neutral/vanity.astro`）を開き、その見出しの `ids` にも新しい役職の ID（`'crewmates/sample'`）を足します。足さなくてもエラーにはなりませんが、相手のページから新しい役職へたどれません。

## 8. 能力グループに入れる

能力グループは、「遠隔キル」「死体を運ぶ」のように、できることで役職をまとめた一覧です。`src/data/meta.ts` の `groupData` に、1グループが1行で書いてあります。

```ts
['non-impostor-kill', 'インポスター以外のキル', 'sheriff vanity tyrant jackal sidekick avenger jekyllandhyde havoc dancer niceguesser nemesis guesser damned'],
```

1. 新しい役職が当てはまるグループの行をさがします。グループの名前が言うことを、実際にできる役職を入れます。設定をオンにしたときだけ使える能力も含めます。
2. その行の3つ目（役職の並び）の最後に、半角の空白で区切って、ID の後半を全部小文字にしたものを足します。サンプルなら `sample`、`niceGuesser` なら `niceguesser` です。

   ```ts
   ['non-impostor-kill', 'インポスター以外のキル', 'sheriff vanity tyrant jackal sidekick avenger jekyllandhyde havoc dancer niceguesser nemesis guesser damned sample'],
   ```

3. 保存して、新しい役職のページを開きます。勝利条件の上の「能力グループ」に、グループの名前のボタンが出ていれば成功です。
4. そのボタンを押して、グループのページに新しい役職のタイルが出ていることを確かめます。
5. 行の4つ目に見出し（`'離れた相手をキルできる役職'` のような文）が書いてあるグループなら、新しい役職のページの下の「関連する役職」にその見出しが出て、同じグループのほかの役職のページにも新しい役職が出ます。相手のページを書き換える必要はありません。

   ![能力グループ「インポスター以外のキル」のページ](images/04-group.png)

つづりを間違えても、大文字が混じっていても、エラーにはなりません。グループに入らないだけなので、必ず画面で確かめます。

同じ名前の役職が2つの陣営にあって（ジェイラーなど）、片方だけを入れたいときは、`impostors/jailer` のように ID を全部小文字で書きます。

当てはまるグループが無い役職は、どこにも入れなくてかまいません。

## 9. NEW の目印を確かめる

NEW と SNAPSHOT の目印は、役職が入った日と、取り込んだ本体の版から自動で付きます。手で付ける場所はありません。

1. 役職一覧の新しい役職のタイルの左上と、役職ページのタグの並びに「NEW」が出ていれば成功です。

目印は、次の2つのデータから決まります。どちらも [本体の更新をデータに取り込む](03-sync-game.md) のツールが書きます。

| データ | 中身 |
| --- | --- |
| `src/data/roles.json` の `since` と `added` | その役職が入った版と、その版の日付。ツールが役職を新しく見つけたときに、読んでいる本体の版を書く |
| `src/data/game-source.json` の `date` と `release` | 取り込んだ本体の版の日付と、取り込んだことのある最後の正式版 |

決まり方は次のとおりです。

| 目印 | 付く役職 |
| --- | --- |
| SNAPSHOT | 最後の正式版より後に入った役職。スナップショット版を取り込んでいる間だけ付き、次の正式版を取り込むと NEW に変わる |
| NEW | 取り込んだ版の日付から4か月前の日以降に入った役職。本体を取り込んで版の日付が進むと、古いものから自動で外れる |

`added` は、本体のソース（Nebula-Public）にその役職が入った日です。配布された日ではありません。Wiki がその役職を取り込めるようになった日、と考えてください。配布からソースの公開まで間が空いても、NEW は Wiki に載った時点から4か月付きます。

ソースが公開される前に役職を載せたいときは、この章の「役職データに手で1件足す」で足し、`since` と `added` に配布の版と日付を書きます。あとでソースが公開されてツールを流しても、すでにある役職の `since` と `added` は書き換わりません。

- 期間を変えるときは、`src/data/meta.ts` の `newMonths` の数字を変えます。
- 特定の役職の目印を外すときは、`roles.json` のその役職の `added` を、期間より前の日付に書き換えます。付けたいときは、取り込んだ版の日付に近い日付にします。
- `since` と `added` の無い役職（古くからある役職）には、目印が付きません。

## 10. 検索の読みを足す（名前に漢字があるときだけ）

カタカナの名前は、ひらがなで入力しても検索に出ます。この手順は要りません。

名前に漢字がある役職（ろくろ首、妖狐など）は、読みを足しておくと、ひらがなで検索できます。

1. `src/data/search.ts` の `yomi` に、ID と読みを1行足します。

   ```ts
   const yomi: Record<string, string[]> = {
     'impostors/rokurokubi': ['ろくろくび'],
     …
   };
   ```

2. 保存して、手元のサイトの検索ボックスに読みを入れます。その役職が出れば成功です。

## 11. 確かめる

1. 新しい役職のページを上から下まで読み、`TODO` で始まる仮の文が残っていないことを確かめます。次のコマンドで何も表示されなければ、残っていません。ひな形の先頭にあった `//` の説明の行も、ここで消しておきます。

   ```powershell
   git grep -n --untracked "TODO" -- src/pages
   ```
2. ブラウザの幅を狭めて、スマホの幅でも読めることを確かめます。
3. 役職一覧を開き、新しい役職のタイルを押します。役職ページが開けば成功です。ページが見つからない（404）ときは、ファイルを置いたフォルダと名前が ID と合っていません。
4. 検索ボックスに、役職の名前と、本文に書いたことばを入れます。どちらでも新しい役職が出れば成功です。
5. PowerShell をもう1つ開き、`NebulaWiki` フォルダで、公開するときと同じ形にサイトを組み立てます。`bun dev` は動かしたままでかまいません。

   ```powershell
   bun run build
   ```

   最後に次の2行が出れば成功です。数字は例です。`page(s) built` の数は、足す前より、足した役職の数だけ増えます。

   ```text
   [build] 146 page(s) built in 10.16s
   [build] Complete!
   ```

6. 途中に次の行が出ていないことを確かめます。出ているときは、その役職のページが無いか、ページの `id` が `<RoleLayout` のすぐ次に書かれていません。

   ```text
   [search] 役職ページが見つからないため、本文をさがせません: crewmates/sample
   ```

7. `git status` を実行して、触ったファイルを確かめます。サンプルの例では、次の6つが出ます（出力の一部です）。

   ```text
   modified:   src/data/meta.ts
   modified:   src/data/roles.json
   modified:   src/pages/roles/crewmate/sheriff.astro
   modified:   src/pages/roles/neutral/vanity.astro

   Untracked files:
           src/assets/buttons/sampleKillButton.png
           src/pages/roles/crewmate/sample.astro
   ```

   03 のツールでデータを取り込んだときは、これに `src/data/` と `src/assets/` のデータのファイルが加わります。

公開するまでの手順は、[確かめて公開する](05-publish.md) にあります。

## 完成したページの例

サンプルのページ（`src/pages/roles/crewmate/sample.astro`）の全文です。

```astro
---
import RoleLayout from '@/layouts/role.astro';
import Ability from '@/components/ability.astro';
import KeyItem from '@/components/key-item.astro';
import KeyList from '@/components/key-list.astro';
import RoleLink from '@/components/role-link.astro';
import Section from '@/components/section.astro';
import Tips from '@/components/tips.astro';
import sampleKillButton from '@/assets/buttons/sampleKillButton.png';
---

<RoleLayout
  id="crewmates/sample"
  related={[
    { title: 'インポスター以外でキルできる役職', ids: ['crewmates/sheriff', 'neutral/vanity', 'neutral/jackal', 'neutral/tyrant'] },
  ]}
>
  <Fragment slot="intro">
    <p>手順の確認に使う、架空のクルーメイトです。<br />2行目からは、どんな役職かを自分の言葉で紹介します。</p>
  </Fragment>

  <Section id="ability" title="能力の解説">
    <Ability name="能力の名前">
      <p>能力の説明を書きます。大事な言葉は<b class="font-black">太字</b>にできます。</p>
      <p>ほかの役職は<RoleLink id="crewmates/sheriff" />のように書くと、リンクと説明カードが付きます。</p>
    </Ability>

    <KeyList>
      <KeyItem name="ボタンの名前" icon={sampleKillButton}>ボタンを押すと何が起きるかを書きます。</KeyItem>
    </KeyList>

    <Tips>
      <p>立ち回りのこつを、1段落に1つずつ書きます。</p>
    </Tips>
  </Section>
</RoleLayout>
```

## 文章をそろえるための決まり

いまある役職ページは、次の形でそろえてあります。新しいページも同じ形で書くと、サイト全体が読みやすくなります。

- 文体はです・ますにします。文は最後まで書き、「早めに。」のような言いさしで終えません。
- 紹介文は2行か3行にします。1行目は、何ができる役職かを1文で書きます。
- 能力の名前とボタンの名前は、ゲーム内の表記のまま使います。
- 設定で変わる内容は、設定項目の名前を「」で囲んで、「『隠れているプレイヤーをキル可能』がオンの部屋では」のように書きます。秒数や回数は数字で書かず、「『幽霊の出現時間』が過ぎると」のように設定項目の名前で指します。
- 設定項目の一覧はページの下に自動で出るので、本文には書き写しません。
- ほかの役職の名前は `<RoleLink>` で書きます。
- 太字（`<b class="font-black">`）は、その能力でいちばん大事な言葉だけに使います。
- 1つの段落はソースの1行で書きます。

## 役職データに手で1件足す

本体のソースが手元に無いときなどは、`src/data/roles.json` に手で1件足しても、ページを作れます。

1. `src/data/roles.json` を開き、いちばん最後の役職の項目（`{` から `}` まで）をコピーします。
2. 最後の `}` のあとに `,` を付け、コピーした項目を貼り付けて、中身を書き換えます。

   ```json
    {
     "id": "crewmates/sample",
     "f": "crew",
     "jp": "サンプル",
     "en": "Sample",
     "bl": "手順を確かめるための役職",
     "doc": "手順の確認に使う、架空のクルーメイトです。",
     "win": "",
     "c": "#7FD1AE",
     "ix": 0,
     "iy": 0,
     "tags": [
      "beginner"
     ],
     "since": "v3.8.6",
     "added": "2026-12-22"
    }
   ```

3. 保存して、手元のサイトの役職一覧を開きます。新しい役職のタイルが、その陣営の枠の中にあいうえお順で並んでいれば成功です。

`id` から `tags` までの11個は、全部書きます。空にしたいものは、`""` や `[]` と書きます。`since` と `added` は、NEW の目印を付けたいときだけ書きます。

| 項目 | 中身 | 書かなかったとき |
| --- | --- | --- |
| `id` | `ID の前半/名前`。名前は本体の内部名（言語ファイルの `role.<名前>.name` の `<名前>`） | |
| `f` | 陣営。`crew`、`imp`、`neu`、`mod`、`ghost` のどれか。`id` の前半と同じ陣営にする | 役職一覧から消え、役職ページがエラーになる |
| `jp` | 日本語の名前 | すべてのページがエラーになる |
| `en` | 英語の名前 | 検索がエラーになる |
| `bl` | キャッチコピー | エラーにはならないが、キャッチコピーが出ない |
| `doc` | 概要。説明カードと検索結果に出る | 一覧と役職ページがエラーになる |
| `win` | 勝利条件。陣営共通のときは `""` | 検索がエラーになる |
| `c` | 役職の色（`#RRGGBB`） | 一覧と役職ページがエラーになる |
| `ix`、`iy` | アイコンの位置 | エラーにはならないが、アイコンが正しく出ない |
| `tags` | ゲーム内のタグ。`beginner`、`funny`、`difficult`、`chaotic` から当てはまるものを並べる。無ければ `[]` | 一覧と役職ページがエラーになる |
| `since`、`added` | その役職が入った本体の版（`v3.8.6` など）と、その版の日付（`2026-12-22` の形） | エラーにはならないが、NEW の目印が付かない |

`win` が `""` のとき、クルーメイトとインポスターのページには陣営共通の勝利条件が出ます。第三陣営、モディファイア、幽霊役職のページには、勝利条件の枠が出ません。

第三陣営のページでは、勝利条件の枠の背景が、陣営の色ではなく役職の色（`c`）になります。

勝利条件の見出しの左のアイコンは、ふつうは陣営の紋章です。第三陣営のページと、`win` を書いたクルーメイト（いまはマッドメイトと、ジキルとハイド）のページでは、その役職のアイコンになります。

ジキルとハイド（`crewmates/jekyllAndHyde`）のページだけは、勝利条件の枠を2つに分け（幅の広い画面では左右、スマホの幅では上下）、ジキルを青、ハイドを赤で出します。`win` の1行目をジキル、2行目をハイドとして読み、行の中の `: ` より前を名前、後ろを文にします。本体の更新でこの文の形が変わったときは、`src/layouts/role.astro` の `splitWin` を合わせて直します。

アイコンの絵は、03 のツールが本体から取り出して、位置（`ix`、`iy`）を書き込みます。手で足しただけの役職には、その役職の絵がありません。`ix` と `iy` を `0` にしておくと、仮にエージェントの絵が出ます。

## 能力グループを新しく作る

当てはまるグループが無く、同じことができる役職がいくつかあるときは、グループを足せます。

1. `src/data/meta.ts` の `groupData` で、近い分類（`label: 'キル'` などのまとまり）の `groups` に、1行足します。1つ目は URL に使う英小文字とハイフンの名前、2つ目は画面に出る名前、3つ目は役職の並びです。4つ目は、役職ページの「関連する役職」に出す見出しです。4つ目を書かなければ、「関連する役職」には出ません。

   ```ts
   ['delayed-kill', '遅延キル', 'creeping thurifer whammy stirrer', '時間差でキルする役職'],
   ['sample-group', '手順の確認', 'sample sheriff', '手順の確認に使う役職'],
   ```

2. 保存して、手元のサイトの `/NebulaWiki/roles/groups/sample-group/` を開きます。足した役職のタイルが並んでいれば成功です。

グループのページ、トップページのグループの一覧、各役職ページの「能力グループ」のボタンと「関連する役職」の見出しは、この1行から自動でできます。

## 役職を消す

本体から役職が無くなったときの片づけ方は、[本体の更新をデータに取り込む](03-sync-game.md) の「役職が消えたとき」にあります。

ほかのページがその役職を指している場所は、消す前に次のコマンドでまとめてさがせます。ベイト（`crewmates/bait`）の例です。

```powershell
git grep -n "crewmates/bait" -- src tools
```

見つかった行のうち、ほかの役職ページの `related` と `<RoleLink>` にある ID を消しておくと、`bun run build` が `unknown role` で止まりません。

## うまくいかないとき

ブラウザが「An error occurred.」という画面になったときと、`bun run build` が `[ERROR]` で止まったときは、エラーの文を次の表でさがします。ブラウザのエラー画面は、直して保存すると、数秒で元のページに戻ります。

エラーの画面とログのどこを読めばよいか、直す場所をどうさがすかは、[エラーの読み方](errors.md) にあります。

| エラーの文 | 原因 | 直し方 |
| --- | --- | --- |
| `unknown role: crewmates/sample` | ページの `id`、`related`、`<RoleLink>` に書いた ID が役職データに無い | ID のつづりを `roles.json` と見比べる。前半は `crewmates` のように ID の形（フォルダの名前 `crewmate` ではない）。データがまだ無いなら 03 に戻る |
| `unknown role: crewmates/TODO` | ひな形の `id` を書き換えていない | `<RoleLayout` のすぐ次の行の `id` を、新しい役職の ID にする |
| `Cannot find module '@/assets/buttons/sampleKillButton.png' imported from '…/sample.astro'`（ビルドでは `Rolldown failed to resolve import "@/assets/buttons/…"`） | import に書いた画像が `src/assets/buttons/` に無い | 画像を置く。名前のつづりと大文字小文字を import の行とそろえる |
| `RoleLink is not defined`（`KeyItem` など、ほかの部品の名前でも同じ） | 使っている部品の import の行が、ファイルの先頭に無い | ひな形か、ほかの役職のページから、その部品の import の行を写す |
| `sampleKillButton is not defined`（画像の名前のとき） | `icon={…}` に書いた名前の import の行が無いか、行の先頭に `//` が残っている。名前のつづりが import の行と違う | import の行の先頭の `//` を消し、`icon` と import の名前をそろえる |
| `Image's and getImage's src parameter must be an imported image or a URL, it cannot be a string filepath.` | `icon="sampleKillButton.png"` のように、画像の名前を文字で渡した | `icon={sampleKillButton}` のように、import で付けた名前を `{ }` で渡す |
| `Expected corresponding JSX closing tag for 'Ability'.`（`'p'` など、ほかのタグでも同じ） | 閉じタグ（`</Ability>`）が無い | エラーに出る行番号の少し上で、閉じ忘れをさがす |
| `Cannot read properties of undefined (reading 'map')`（`'replaceAll'`、`'slice'`、`'key'`、`'split'`、`'localeCompare'` でも同じ） | `roles.json` に手で足した項目に、書いていないものがある | 「役職データに手で1件足す」の表を見て、11個とも書く |
| `Unexpected token ']', … is not valid JSON` | `roles.json` の書式が崩れている。最後の項目のあとに `,` が残っていることが多い | 項目と項目のあいだにだけ `,` を置く |

エラーは出ないのに、表示がおかしいときは次を確かめます。

| 起きていること | 原因 | 直し方 |
| --- | --- | --- |
| 役職一覧のタイルを押すと、ページが見つからない（404） | ページのファイルのフォルダか名前が、ID と合っていない（`crewmates/` に置いた、`Sample.astro` と大文字にした、など） | 手順1の表のフォルダに、ID の後半と同じ名前（大文字と小文字も同じ）で置く |
| 本文に書いたことばで検索しても出ない | ページの `id` が `<RoleLayout` のすぐ次に書かれていない | `id` を `<RoleLayout` のすぐ次の行に移す |
| 手元の Windows ではビルドが通るのに、公開のときだけ `Cannot find module` や `failed to resolve import` で失敗する | ファイルの名前の大文字と小文字が、import の行と違う。Windows は大文字と小文字を区別しないが、公開のビルド（Linux）は区別する | ファイルの名前と import の行の大文字と小文字をそろえる。コミットしたあとで名前の大文字と小文字だけを直すときは、`git mv` で名前を変える |
| 能力グループに出ない | `meta.ts` に書いた名前のつづりが違う、大文字が混じっている | ID の後半を全部小文字にして書く |
| NEW の目印が出ない | `roles.json` のその役職に `added` が無い、日付の形が `2026-12-22` と違う、または期間（4か月）より前の日付になっている | 手順9の表を見て、`since` と `added` を確かめる |
| アイコンがエージェントの絵になっている | アイコンの位置（`ix`、`iy`）がまだ入っていない（`-1` のまま） | 03 の手順で `tools/role-icons.py` を流す |
| 「設定項目」が出ない | その役職の設定項目のデータが無い | 03 の「設定項目を足す・直す」の手順で足す |
