# 役職ページの部品

役職ページのファイル（`src/pages/roles/<陣営のフォルダ>/<名前>.astro`）で使う部品の早見表です。[役職ページの文面を直す](02-edit-page.md) と [役職を足す](04-add-role.md) から参照します。

部品の本体は `src/layouts/` と `src/components/` にあります。ページを書くだけなら、部品のファイルを開く必要はありません。

## ページ全体の形

役職ページは、どれも次の形をしています。

```astro
---
import RoleLayout from '@/layouts/role.astro';
import Ability from '@/components/ability.astro';
import KeyItem from '@/components/key-item.astro';
import KeyList from '@/components/key-list.astro';
import RoleLink from '@/components/role-link.astro';
import Section from '@/components/section.astro';
import Tips from '@/components/tips.astro';
import sheriffKillButton from '@/assets/buttons/sheriffKillButton.png';
---

<RoleLayout
  id="crewmates/sheriff"
  related={[
    { title: 'インポスター以外でキルできる役職', ids: ['neutral/vanity', 'neutral/jackal', 'neutral/tyrant'] },
  ]}
>
  <Fragment slot="intro">
    <p>紹介文</p>
  </Fragment>

  <Section id="ability" title="能力の解説">
    <Ability name="正義の執行">
      <p>能力の説明</p>
    </Ability>

    <KeyList>
      <KeyItem name="キル" icon={sheriffKillButton}>ボタンの説明</KeyItem>
    </KeyList>

    <Tips>
      <p>立ち回りのこつ</p>
    </Tips>
  </Section>
</RoleLayout>
```

- 新しいページは、この形が入ったひな形（`templates/` の陣営ごとのファイル）を複製して作ります。手順は [役職を足す](04-add-role.md) にあります。
- 先頭の `---` で挟まれた部分で、このページが使う部品とボタン画像を読み込みます（import）。使う部品の行が無いと、`RoleLink is not defined` のようなエラーになります。使わない部品の行が残っていても、エラーにはなりません。
- `<RoleLayout>` から `</RoleLayout>` までが、ページの中身です。
- 本文の中で使う `<p>`、`<br />`、太字、リンクの書き方は、[役職ページの文面を直す](02-edit-page.md) の「本文の書き方」にあります。

## RoleLayout（ページの枠）

ページ全体を包む枠です。アイコン、名前、陣営、英語の名前、キャッチコピー、タグ、能力グループ、勝利条件、設定項目は、`id` の役職のデータからこの枠が自動で出します。ページのファイルには書きません。

| 項目 | 必須 | 中身 |
| --- | --- | --- |
| `id` | 必須 | 役職の ID（`crewmates/sheriff`）。`<RoleLayout` のすぐ次に書く |
| `related` | | 「関連する役職」に、手で足す見出し。見出し（`title`）と ID の並び（`ids`）の組を、いくつでも書ける。能力グループから決まる見出しは自動で出るので、ここには書かない |
| `relatedGroups` | | その役職は入っていないが、「関連する役職」に出したい能力グループのキー（`['erase-body']`） |
| `videos` | | 「関連動画」に出す YouTube の動画。書かなければ「関連動画」は出ない |
| `shot` | | ページの冒頭に出すゲーム画面のスクリーンショット（import した画像） |
| `shotNote` | | スクリーンショットがまだ無いときのメモ。`bun dev` で見ているときだけ枠の中に出て、公開されるページには出ない |

背景に薄く出るイラストも、この枠が自動で出します。`src/assets/illustrations/` に、役職 ID の `/` より後ろと同じ名前の絵（`sheriff.png`）がある役職だけに出ます。絵は [本体の更新をデータに取り込む](03-sync-game.md) のツールが作るので、ページのファイルには書きません。

`id` は、必ず `<RoleLayout` のすぐ次に書きます。検索はこの並びを目印にしてページの本文を読み取ります。ほかの項目を先に書くと、ページは表示されますが、本文のことばで検索できなくなります。

「関連する役職」に出る見出しは、2通りで決まります。

- 能力グループから自動で出る見出し。`src/data/meta.ts` の `groupData` の行の4つ目に見出しが書いてあるグループは、入っている役職のページに、その見出しと、同じグループのほかの役職が出ます。ページには何も書きません。
- ページに手で書く見出し。能力グループに無い関係（「ジャッカルの仲間」など）だけを、`related` に書きます。手で書いた見出しが先に、能力グループの見出しがそのあとに並びます。

`related` の書き方:

```astro
related={[
  { title: 'ジャッカルの仲間', ids: ['neutral/sidekick'] },
]}
```

`relatedGroups` は、その役職自身は当てはまらないが、近い役職として案内したいグループがあるときに使います。`groupData` の行の1つ目（キー）を書きます。4つ目に見出しの無いグループや、無いキーを書くと、`unknown related group` で止まります。

```astro
relatedGroups={['erase-body']}
```

`videos` の書き方です。`id` は動画の URL（`https://www.youtube.com/watch?v=XXXXXXXXXXX`）の `v=` のあとの11文字、`title` は動画の題です。載せるのは、Nebula on the Ship の公式チャンネルの動画だけにします。

```astro
videos={[
  { id: 'XXXXXXXXXXX', title: '1本目の動画の題' },
  { id: 'YYYYYYYYYYY', title: '2本目の動画の題' },
]}
```

1本だけ書くと、動画と題がそのまま出ます。2本以上書くと、大きな動画の下に、全部の動画の小さな画像と題が並びます。小さな画像を押すか、動画を横に払うと、その動画に切り替わります。小さな画像は YouTube から自動で読み込むので、用意しなくてかまいません。

`<RoleLayout>` の中には、2種類の中身を書きます。

| 書く場所 | 中身 |
| --- | --- |
| `<Fragment slot="intro">` の中 | 紹介文。キャッチコピーの下に出る。書かないと、役職データの概要（`doc`）が代わりに出る |
| そのほか | 本文。勝利条件の枠の下、設定項目の上に出る |

## Section（本文の見出し）

本文を見出しつきのまとまりにします。今の役職ページは、どれも次の1つだけを使っています。

```astro
<Section id="ability" title="能力の解説">
  …
</Section>
```

| 項目 | 必須 | 中身 |
| --- | --- | --- |
| `id` | 必須 | ページの中で重ならない英字の名前 |
| `title` | 必須 | 見出しの文字 |

「設定項目」「関連する役職」「関連動画」の見出しは `RoleLayout` が出します。ページには書きません。`id` に `options`、`related`、`videos`、`win`、`name`、`tips` は使いません（`RoleLayout` と `Tips` が使っています）。

## Ability（能力ひとつ分）

能力の名前と説明です。能力が複数ある役職は、`<Ability>` を並べます。

```astro
<Ability name="正義の執行">
  <p>シェリフはキルができるクルーメイトです。</p>
  <p>段落を分けるときは、p を並べます。</p>
</Ability>
```

| 項目 | 必須 | 中身 |
| --- | --- | --- |
| `name` | 必須 | 能力の名前 |
| `label` | | 名前の左に小さく出る種類。書かなければ「固有能力」 |

`name` には、本体の言語ファイルにある能力の名前を使います。言語ファイルの `role.<名前>.ability.title` が `固有能力 "正義の執行"` なら、`name="正義の執行"` です。

本体に能力の名前が無い役職や、固有能力ではない内容を書くときは、`label` を変えて、内容がわかる名前を付けます。今のページで使っている `label` は次のとおりです。

| `label` | 使う場面 | 例 |
| --- | --- | --- |
| （書かない。「固有能力」になる） | 本体に能力の名前がある | `<Ability name="正義の執行">` |
| `役職の特徴` | 本体に能力の名前が無いクルーメイト、インポスター、第三陣営 | `<Ability name="キル" label="役職の特徴">` |
| `モディファイアの特徴` | 能力の名前が無いモディファイア | |
| `幽霊役職の特徴` | 幽霊役職 | `<Ability name="幽霊召喚" label="幽霊役職の特徴">` |
| `設定で使える能力` | 設定をオンにした部屋でだけ使える能力 | `<Ability name="サイドキックの生成" label="設定で使える能力">` |
| `死亡時に発動` | 自分が死亡したときに働く能力 | `<Ability name="アラート" label="死亡時に発動">` |

## KeyList と KeyItem（ボタンの説明）

ゲーム内のボタンを1つずつ説明します。`<KeyList>` の中に `<KeyItem>` を並べます。ボタンの無い役職では、`<KeyList>` ごと書きません。

ボタンのほかに、本体のヘルプ画面に画像がある能力（トラップ、会議中のボタン、画面に出るアイコンなど）も、同じ形で並べています。

```astro
<KeyList>
  <KeyItem name="掴む/離す" icon={dragAndDropButton}>死体を掴んで運びます。もう一度押すと、死体を離します。</KeyItem>
  <KeyItem name="復活" icon={reviveButton}>復活部屋の中で死体を掴んでいるときに使えます。</KeyItem>
</KeyList>
```

| 項目 | 中身 |
| --- | --- |
| `name` | ゲーム内のボタンの名前。本体の言語ファイルの `<title>キル</title>` の部分。ボタンでないものは、何の画像かがわかる名前（`加速トラップ` など） |
| `action` | ボタンの名前を確かめられていないときに、`name` の代わりに「何をするボタンか」を書く。今のページでは使っていない |
| `icon` | ボタンなどの画像。import した画像を `{ }` で渡す。書かなければ画像なしで出る |

`icon` に渡す画像は、ファイルの先頭で import します。

```astro
import reviveButton from '@/assets/buttons/reviveButton.png';
```

- 画像は `src/assets/buttons/` の PNG です。本体のヘルプ画面にある画像は、`tools/button-images.py` が本体から取り出します。どの能力にどの画像が当たるかは、`src/data/help-images.json` で調べられます。取り出し方は [本体の更新をデータに取り込む](03-sync-game.md) の「能力の説明の画像を合わせる」にあります。
- 本体のヘルプ画面にある画像は、どれかのページに出しておきます。ページから外したままにすると、プルリクエストの確認（Check button images）に赤い × が付きます。
- 広い画面では 120px、狭い画面では 96px の大きさで出ます。
- `icon="reviveButton.png"` のようにファイル名を文字で渡すと、`LocalImageUsedWrongly` というエラーになります。import した名前を `{ }` で渡します。
- KeyItem の中身は、`<p>` で囲まずにそのまま書きます。

## Tips（立ち回りのこつ）

枠で囲んだ「Tips」です。中に `<p>` を並べます。

```astro
<Tips>
  <p>誤射によって死亡した場合の死因は「誤射」になります。</p>
</Tips>
```

| 項目 | 中身 |
| --- | --- |
| `title` | 枠の見出し。書かなければ「Tips」 |
| `id` | 書かなければ `tips`。1ページに枠を2つ置くときだけ、2つ目に別の名前を付ける |

今の役職ページは、どれも項目を書かずに `<Tips>` を1つだけ使っています。

## RoleLink（文中の役職へのリンク）

文の中に、ほかの役職の名前をリンクとして出します。カーソルを乗せると説明カードが出ます。

```astro
<p>キルできるかどうかは、<RoleLink id="crewmates/madmate" />の設定でも変わります。</p>
```

| 項目 | 必須 | 中身 |
| --- | --- | --- |
| `id` | 必須 | リンク先の役職の ID |

- 名前は `RoleLink` が出します。上の例では「マッドメイト」と表示されます。
- 役職データに無い ID を書くと、`unknown role: …` というエラーになります。
- ページを持たない役職（次の節）の ID を書くと、リンクにはならず、点線の下線と説明カードだけが付きます。

## ページを持たない役職の説明

エンバー、疾病感染者、スカーレット ラバーは、設定では配役されず、ほかの役職の能力で変化したり付いたりする役職です。個別のページは無く、データは `src/data/pageless.json` に、説明は元になる役職のページの中にあります。

| 役職 | ID | 説明があるページ |
| --- | --- | --- |
| エンバー | `neutral/ember` | ダムド、アヴェンジャー |
| 疾病感染者 | `modifiers/plagueInfected` | プレイグ |
| スカーレット ラバー | `modifiers/scarletLover` | スカーレット |

説明の段落には、役職の ID の後半を `id` として付けてあります。

```astro
<p id="ember" class="scroll-mt-24"><RoleLink id="neutral/avenger" />が復讐対象のダムドをキルするときは、…</p>
```

役職一覧の点線のタイルにカーソルを乗せると出る説明カードの「特定の条件」というリンクは、この `id` の段落へ飛びます。この段落を書き直すときは、`id` と `class="scroll-mt-24"` を残します。

## Media（スクリーンショットと動画の枠）

本文の途中に、画像や動画の枠を置きます。今は、ネクロマンサーのページに、素材待ちのメモとして1か所だけあります。

```astro
<Media note="[動画] 死体を運んで復活させるまで（字幕つき）" class="mt-6" />
```

| 項目 | 中身 |
| --- | --- |
| `image` | 出す画像（import した画像） |
| `video` | 出す動画のファイルの URL |
| `alt` | 画像や動画の内容を説明する文 |
| `note` | 素材がまだ無いときのメモ。`bun dev` で見ているときだけ枠の中に出て、公開されるページには何も出ない |
| `class` | 上の間隔など。本文の途中に置くときは `mt-6` |

ページの冒頭のスクリーンショットは、`Media` を直接書かずに、`RoleLayout` の `shot` と `shotNote` で指定します。

## Hint と HintItem（リンク先のない補足）

文中の語に下線を付け、カーソルを乗せる（スマホではタップする）と補足が開きます。部品は用意してありますが、今の役職ページでは使っていません。

```astro
<p>補足つきの語は<Hint id="hint-sample" title="補足の題"><Fragment slot="term">下線の付く語</Fragment><HintItem term="項目1">項目1の説明です。</HintItem><HintItem term="項目2">項目2の説明です。</HintItem></Hint>と書きます。</p>
```

| 部品 | 項目 | 中身 |
| --- | --- | --- |
| `Hint` | `id` | ページの中で重ならない英字の名前 |
| `Hint` | `title` | 補足の見出し |
| `Hint` | `<Fragment slot="term">` の中 | 下線を付ける語 |
| `HintItem` | `term` | 補足の中の小見出し |

使うときは、ファイルの先頭に次の2行を足します。

```astro
import Hint from '@/components/hint.astro';
import HintItem from '@/components/hint-item.astro';
```

## ページに直接は書かない部品

次の部品は `RoleLayout` やほかの部品の中で使われています。役職ページのファイルには書きません。

| 部品 | 役割 |
| --- | --- |
| `videos.astro`、`youtube.astro` | 関連動画の並びと、YouTube の埋め込み。`RoleLayout` の `videos` から使われる。2本以上のときの切り替えは `src/scripts/videos.ts`（Embla Carousel） |
| `options.astro` | 設定項目の一覧。`src/data/options.json` から出る |
| `role-tile.astro`、`role-card.astro`、`role-icon.astro` | 役職タイル、説明カード、アイコン。役職データから出る |
| `mark-label.astro` | NEW と SNAPSHOT の目印。役職タイルの左上と、役職ページのタグの並びに自動で出る（[役職を足す](04-add-role.md) の「NEW の目印を確かめる」） |
| `pageless-note.astro` | ページを持たない役職の説明カードに出る注意書き |
| `button.astro` | 能力グループなどのボタン |
