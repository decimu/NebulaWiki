# 本体の更新をデータに取り込む

この章でできること: 本体（Nebula on the Ship のソース、Nebula-Public）が更新されたときに、Wiki が持っている役職データ、役職アイコン、背景のイラスト、設定項目を本体に合わせます。役職ページの本文を書く作業は [役職を足す](04-add-role.md) と [役職ページの文面を直す](02-edit-page.md) で扱います。

## どのデータがどこから来ているか

Wiki の役職まわりのデータは、次の9つにあります。`roles.json`、`game-source.json`、`roleicons.webp`、`illustrations/` の画像、`buttons/` の画像、`help-images.json`、`options.json` はツールが作るので、手では直しません。

| ファイル | 中身 | 作り方 |
| --- | --- | --- |
| `src/data/roles.json` | 役職データ。役職の ID、陣営、名前（日本語と英語）、キャッチコピー、概要、勝利条件、色、タグ、アイコンの位置、入った版と日付 | `tools/roles-from-source.py` が本体の C# と言語ファイルから作る |
| `src/data/game-source.json` | 役職データを作るのに読んだ本体の版。リポジトリ、コミットの番号、件名、日付、版の名前、取り込んだことのある最後の正式版。NEW と SNAPSHOT の目印は、ここと役職の入った日付から自動で決まる | `tools/roles-from-source.py` が、渡された本体のフォルダの git から読んで書く |
| `src/assets/roleicons.webp` | 全役職のアイコンを1枚に並べた画像 | `tools/role-icons.py` が本体のアセットから作る。同時に `roles.json` と `pageless.json` の `ix` / `iy`（画像の中の位置）を書き換える |
| `src/assets/illustrations/` | 役職ページの背景に透かすイラスト。本体の設定画面の右側に出る絵で、絵がある役職のぶんだけある | `tools/role-illustrations.py` が本体のアセットから作る |
| `src/assets/buttons/` | 役職ページの能力の説明に付けるボタンなどの画像 | `tools/button-images.py` が、本体のヘルプ画面の定義をたどって本体の画像から作る |
| `src/data/help-images.json` | 本体のヘルプのどの能力に、どの画像が当たるかの表 | 同上 |
| `src/data/options.json` | 役職ページの「設定項目」に出る項目 | `tools/options-from-legacy.py` が、下の `options-overrides.json` と旧サイトのファイル（`legacy/`）から作る |
| `tools/options-overrides.json` | 設定項目の元になる表 | 本体の言語ファイルを見て手で書く |
| `src/data/pageless.json` | 設定で配役されず、ページを持たない役職（エンバー、疾病感染者、スカーレット ラバー） | 手で書く |

役職ページの見出しまわり（名前、キャッチコピー、勝利条件、タグ、色）、役職一覧のタイル、検索は、`roles.json` をそのまま表示しています。ここを更新すれば、サイトの表示も一緒に変わります。

## 準備（最初の1回だけ）

1. Python が入っているかを確かめます。バージョンが表示されれば成功です。3.10 以上が必要です。入っていないときは、<https://www.python.org/downloads/> から入れます。

   ```powershell
   python --version
   ```

   mac / Linux では `python` を `python3` に、フォルダの区切りの `\` を `/` に読み替えてください。以下のコマンドも同じです。

2. アイコンのツールが使うライブラリを入れます。最後に `Successfully installed` と出れば成功です。

   ```powershell
   python -m pip install UnityPy numpy Pillow
   ```

   このライブラリを使うのは `role-icons.py`、`role-illustrations.py`、`button-images.py` です。ほかの2つのツールは Python 本体だけで動きます。動作は Python 3.13、UnityPy 1.25.4、numpy 2.5.3、Pillow 13.0.0 の組み合わせで確かめています。

3. 本体のソースを、Wiki のリポジトリの隣に clone します。`NebulaWiki` フォルダで次を実行して、`NebulaWiki` の隣に `Nebula-Public` フォルダができれば成功です。

   ```powershell
   git clone https://github.com/Dolly1016/Nebula-Public.git ..\Nebula-Public
   ```

   以下の手順は、フォルダが次の並びになっている前提で書いています。ツールに渡すのは、本体の中の `NebulaPluginNova` フォルダです。

   ```text
   作業フォルダ/
   ├─ NebulaWiki/            このリポジトリ
   └─ Nebula-Public/         本体
      └─ NebulaPluginNova/   ツールに渡すフォルダ
   ```

## 手順

コマンドはすべて、Wiki のリポジトリ（`NebulaWiki`）の一番上のフォルダで実行します。

1. 本体を最新にして、取り込む版を控えます。2つめのコマンドで、コミットの番号と `Update to v3.8.6` のような件名が1行出れば成功です。この1行は、あとで設定項目の表とコミットメッセージに書きます。役職データのほうは、手順2 のツールが同じ版を `src/data/game-source.json` に書き残します。

   ```powershell
   git -C ..\Nebula-Public pull
   git -C ..\Nebula-Public log -1 --format="%h %s"
   ```

   ```text
   831aa81 Update to v3.8.6
   ```

2. 役職データを作り直します。

   ```powershell
   python tools/roles-from-source.py ..\Nebula-Public\NebulaPluginNova
   ```

   変わったところだけが1行ずつ表示されます。何も表示されずに終われば、役職データは本体と一致しています。表示された行の読み方は、下の「出力の読み方」にあります。

   前に取り込んだときから本体の版が進んでいれば、最後に次の1行が出て、`src/data/game-source.json` が新しい版に書き換わります。役職データに変更が無くても、この1行は出ます。

   ```text
   ソースの版: 61c860d -> 831aa81 Update to v3.8.6
   ```

3. アイコンと背景のイラストを作り直します。まずアイコンです。数十秒かかります。

   ```powershell
   python tools/role-icons.py ..\Nebula-Public\NebulaPluginNova
   ```

   役職ごとに1行ずつ表示され、最後に次のような行が出れば成功です。

   ```text
   impostors/viper                  Impostor/Viper:Viper         viper
   neutral/ember                    Neutral/Ember:Ember          ember
   modifiers/plagueInfected         Neutral/Plague:PlagueInfected plagueinfected
   modifiers/scarletLover           Neutral/Scarlet:ScarletLover scarletlover
   113 cells, (1440, 1200), 522518 bytes
   ```

   各行は左から、Wiki の役職 ID、見つかった本体のクラス（フォルダ/ファイル:クラス名）、使った絵の名前です。最後の行は、並べた絵の数、画像の大きさ、ファイルの大きさです。

   続けて、役職ページの背景に透かすイラストを作り直します。

   ```powershell
   python tools/role-illustrations.py ..\Nebula-Public\NebulaPluginNova
   ```

   イラストがある役職が1行ずつ表示され、最後に次のような行が出れば成功です。

   ```text
   ghostRoles/grudge                grudge
   35 枚
   ```

   各行は左から、Wiki の役職 ID、使った絵の名前です。絵は `src/assets/illustrations/` に、役職 ID の `/` より後ろの名前（`sheriff.png`）で書き出されます。このフォルダに絵がある役職のページだけ、背景にイラストが出ます。本体でイラストが足された役職は次にこのツールを流したときに絵が増え、外された役職は絵が消えます。ページのファイルは直しません。

   役職も色も絵も変わっていなければ、この2つのツールを流しても差分は出ません。手順2 で何も表示されなかったときも、本体の絵だけが変わっていることがあるので、毎回流してかまいません。

4. 設定項目を合わせます。手順2 で `追加:` が出た役職と、本体で設定が変わった役職について、下の「設定項目を足す・直す」のとおりに `tools/options-overrides.json` を直してから、次のコマンドを流します。

   ```powershell
   python tools/options-from-legacy.py
   ```

   次の1行が出れば成功です。

   ```text
   112 役職、543 項目を src/data/options.json に書き出しました
   ```

   Windows では、ファイルの場所の区切りが `\` で表示されます（`src\data\options.json`）。

5. 何が変わったかを確かめます。

   ```powershell
   git status
   git diff --stat
   git diff src/data/roles.json
   ```

   変わってよいファイルは、この章の最初の表にある9つだけです。役職が1つ増えたときの `git diff --stat` は、たとえば次のようになります。

   ```text
    src/assets/roleicons.webp | Bin 540332 -> 544496 bytes
    src/data/pageless.json    |   6 +++---
    src/data/roles.json       |  15 +++++++++++++++
   ```

   `git diff src/data/roles.json` で、手順2 で表示された行と同じ変更だけが入っていることを見ます。

6. [準備して手元で開く](01-setup.md) の手順で手元のサイトを開き、役職一覧に新しい名前やアイコンが出ていることを確かめます。

ここまでで、役職データ、アイコン、背景のイラスト、設定項目は本体と揃いました。続けて、次の節のコマンドで、能力の説明に付ける画像を合わせます。

そのあと、役職が増えたときは [役職を足す](04-add-role.md) へ、説明や仕様が変わったときは [役職ページの文面を直す](02-edit-page.md) へ進みます。公開の手順は [確かめて公開する](05-publish.md) にあります。

## 能力の説明の画像を合わせる

役職ページの能力の説明に付けている画像（`src/assets/buttons/`）は、ツールが本体から取り出します。本体を更新したら、次のコマンドを流します。

```powershell
python tools/button-images.py ..\Nebula-Public\NebulaPluginNova
```

このツールは、本体のヘルプ画面を基準にします。本体は役職ごとに「この能力の説明にはこの画像を付ける」とソースに書いていて（`yield return new(画像, "role.….ability.…")` の行）、ツールはその画像がどのファイルの何コマ目かを、ソースの定義をたどって調べます。画像の場所や名前は、ツールの中には書いてありません。本体でヘルプの画像が増えたり変わったりすれば、ツールの出力もそれに合わせて変わります。

ツールがすることは3つです。

1. ヘルプの画像を `src/assets/buttons/` に書き出します。絵が変わっていたり、まだ無かったりしたファイルだけを書き、`更新:` の行を出します。

   ```text
   更新: snatchButton.png <- Resources/Buttons/SnatchButton.png
   更新: meetingButtons-6.png <- Resources/MeetingButtons.png の 6 コマ目
   ```

   ファイル名は本体の画像の名前から決まります。先頭を小文字にし、`Buttons` 以外のフォルダの名前は前に付けます（`Balloon/Console.png` は `balloonConsole.png`）。1枚に何コマも並んだ絵は、切り出したコマの番号が後ろに付きます。小さい絵は2倍に引き伸ばし、余白をそろえます。

2. どの能力にどの画像が当たるかを `src/data/help-images.json` に書きます。左が本体の言語ファイルのキー、右が画像のファイル名です。役職ページに画像を付けるときは、ここで名前を調べます。

   ```json
   "role.snatcher.ability.snatch.meeting": [
    "meetingButtons-6.png"
   ],
   ```

3. 足りないところを一覧にします。

   ```text
   本体のヘルプにあって、どのページにも出していない画像:
     jesterPerkButton.png                 role.jester.ability.perk
   ソースから画像をたどれなかったもの（Among Us 本体の絵など）:
     role.doctor.ability.vital                    Doctor.cs: GetButtonImage()
   ```

   上の一覧に出た画像は、その役職のページに付けます。付け方は [役職を足す](04-add-role.md) の手順5 にあります。下の一覧は、NoS のソースに画像が入っていないものです。いまはドクターのバイタル（Among Us 本体の絵）だけで、これは載せていません。新しい行が増えたら、本体の書き方にツールが追いついていないので、「ツールが読めなくなるとき」と同じように式を見て直します。

ヘルプに出ない画像を手で `src/assets/buttons/` に置いたときも、ツールは本体の同じ名前の画像と比べて、絵が変わっていれば上書きします。

流し忘れは、GitHub Actions の「Check button images」（`.github/workflows/check-images.yml`）が見つけます。プルリクエストを出したときと、`main` か `feature/rework` に push したときに動き、`src/data/game-source.json` に書いてある版の本体で同じ確認をします。次のどちらかがあれば、赤い × が付きます。

- 本体と絵が違う画像や、まだ書き出していない画像がある（ログに `古い:` の行が出ます）
- 本体のヘルプにあるのに、どのページにも出していない画像がある

× が付いたら、手元で上のコマンドを流し、書き換わったファイルをコミットします。ページに出していない画像は、ページに付けます。手元で同じ確認だけをしたいときは、コマンドの最後に `--check` を付けます。ファイルは書き換わらず、問題があればエラーで終わります。

この確認が見るのは能力の説明の画像だけです。役職アイコン（`roleicons.webp`）は見ないので、`role-icons.py` はこれまでどおり手で流します。

## 出力の読み方

`roles-from-source.py` が表示する行は3種類です。

### 役職が増えたとき

```text
追加: impostors/viper ヴァイパー Roles/Impostor/Viper.cs
```

左から、Wiki での役職 ID、日本語の名前、見つかった本体のファイルです。このとき、次のことが起きています。

- `roles.json` の最後に、その役職が足されます。`ix` と `iy` は `-1` で、アイコンの位置がまだ決まっていない状態です。
- 足された役職には、読んでいる本体の版と日付（`since` と `added`）が書かれます。NEW と SNAPSHOT の目印は、この日付から自動で付きます（[役職を足す](04-add-role.md) の「NEW の目印を確かめる」）。本体を何版かまとめて取り込んだときは、実際に入った版ではなく、取り込んだ版が書かれます。
- 続けて `role-icons.py` を流すと、`ix` と `iy` が埋まり、`roleicons.webp` にその役職の絵が入ります。配役されない役職の絵はいつも最後に並べるので、`pageless.json` の `ix` / `iy` も一緒に変わります。
- 本体のアセットにその役職の絵が無いときは、ゲームと同じく陣営共通の絵になります。`role-icons.py` の出力で、その役職の行の右端が `crewmate`、`impostor`、`neutral`、`modifier`、`ghostrole` のどれかになっていれば、共通の絵です。
- この時点でサイトのビルドは通り、役職一覧と検索にその役職が出ます。役職ページはまだ無いので、[役職を足す](04-add-role.md) で作ります。

増えた役職が、設定で配役するものではなく、ほかの役職の能力で付くものだったときは、下の「配役されない役職」を見てください。

### 役職が消えたとき

```text
ゲームにない: crewmates/agent
```

Wiki の役職データにあるのに、本体で見つからなかった役職です。ツールは表示するだけで、データは消しません。

まず、本当に本体から消えたのかを確かめます。本体の書き方が変わってツールが読めなくなっただけのときも、同じ行が出ます（下の「ツールが読めなくなるとき」）。内部の名前が変わっただけのときは、`ゲームにない:` と `追加:` が組で出ます（下の「ツールの中の表」の `ALIAS`）。

本当に消えていたら、手で片づけます。

1. `src/data/roles.json` から、その役職の `{ … }` を消します。
2. 役職ページのファイルを消します。`crewmates/agent` なら `src/pages/roles/crewmate/agent.astro` です。
3. `tools/options-overrides.json` からその役職の項目を消して、`python tools/options-from-legacy.py` を流します。旧サイトにあった役職は、`options.json` に項目が残ることがあります。役職データに無い役職の項目はどのページにも出ないので、そのままでかまいません。
4. `python tools/role-icons.py ..\Nebula-Public\NebulaPluginNova` を流して、アイコンを詰め直します。
5. `bun run build` を流します。ほかのページがその役職にリンクしていると、次のように止まります。

   ```text
   [ERROR] [build] Caught error rendering /roles/crewmate/climber: Error: unknown role: crewmates/agent
   ```

   `rendering` のあとがリンクを書いているページです。この例では `src/pages/roles/crewmate/climber.astro` を開き、`crewmates/agent` を外します。1回に1ページずつ表示されるので、止まらなくなるまで繰り返します。

6. `src/data/meta.ts` の能力グループに、その役職の名前が残っていれば消します。残っていてもビルドは通りますが、次に見た人が迷います。

### 名前や説明が変わったとき

```text
crewmates/sheriff bl: 'インポスターを撃ち抜け' -> '正義は一発で決めろ'
crewmates/sheriff c: '#F0BF00' -> '#FAC80A'
```

左から、役職 ID、変わった項目、前の値、新しい値です（上の例の新しい値は、説明のために作ったものです）。`roles.json` はもう書き換わっています。項目の意味は次のとおりです。

| 項目 | 意味 | 本体での元 |
| --- | --- | --- |
| `jp` / `en` | 日本語と英語の名前 | 言語ファイルの `role.<内部名>.name` |
| `bl` | キャッチコピー | `role.<内部名>.blurb`（モディファイアは `generalBlurb` があればそちら） |
| `doc` | 概要 | `role.<内部名>.doc` |
| `win` | 勝利条件 | `role.<内部名>.winCond` |
| `c` | 役職の色 | C# のコンストラクタに渡している色 |
| `tags` | ゲーム内タグ | C# の `ConfigurationTags.Tag…` |
| `f` | 陣営 | C# の `RoleCategory` と基底クラス |

変わったあとにすることは、項目によって違います。

- `c`（色）が変わったら、`role-icons.py` を流します。アイコンは役職の色で塗り直しているためです。
- `jp`、`bl`、`win`、`tags` は、サイトの表示に自動で反映されます。
- `doc` が変わったときは、能力の仕様も変わっていることが多いです。役職ページの紹介文と「能力の解説」は手で書いた文なので、自動では変わりません。[役職ページの文面を直す](02-edit-page.md) で見直します。
- `tags` が減ったときは、本体に新しい種類のタグが増えていないかを確かめます。ツールが知らないタグは、黙って捨てられます（下の「ツールの中の表」の `TAGS`）。

### 何も表示されないとき

役職データは本体と一致していて、読んだ本体の版も前回と同じです。`git status` にも `roles.json` と `game-source.json` は出ません。

## 設定項目を足す・直す

役職ページの「設定項目」は、`tools/options-overrides.json` に手で書いた表から作っています。`src/data/options.json` はツールの出力なので、直接は直しません。

1. 本体の言語ファイルを開きます。役職ごとに1ファイルあります。

   ```text
   Nebula-Public\NebulaPluginNova\Resources\Addons\DefaultLanguage\Language\Japanese\Roles\<Crewmate など>\<役職>.dat
   ```

   ナイスとイビルがある役職（ゲッサー、スワッパー、トラッパー）は、共通の設定が `Roles\Complex\` のファイルにもあります。

2. `options.role.<内部名>.` で始まる行を探します。エージェントなら次のようになっています。

   ```text
   "options.role.agent.numOfExemptedTasks" : "タスクの免除数"
   "options.role.agent.numOfExemptedTasks.detail" : "指定した数だけ、エージェントの総タスク数が少なくなります。<br>総タスクが少なくなれば、追加タスクを手に入れるのにかかる時間は短縮します。"
   ```

   `.detail` が付かない行が項目の名前、同じキーに `.detail` が付いた行がその説明です。`options.role.<内部名>.detail` は役職そのものの説明なので、写しません。

3. `tools/options-overrides.json` に、役職 ID をキーにして書きます。`name` に項目の名前、`desc` に説明を入れます。`.detail` の行が無い項目は、`desc` を空文字 `""` にします。

   ```json
   "impostors/viper": [
     { "name": "キルクールダウン", "desc": "" },
     { "name": "死体溶解の所要時間", "desc": "" },
     { "name": "痕跡の残存", "desc": "" },
     { "name": "痕跡を通報可能", "desc": "" }
   ],
   ```

   - 役職 ID は `roles.json` の `id` と同じ綴りにします。綴りが違ってもツールは何も言わず、ページに設定項目が出ないだけになります。
   - 並べた順に、そのままページに出ます。
   - 説明の中の `<br>`、`<b>`、`<u>` は、本体の文のまま書けます。
   - 「ベントオプション」のように複数の役職で共通の項目は、役職の言語ファイルにはありません。役職の C#（`Roles\Crewmate\Agent.cs` など）のコンストラクタで、`base(…)` に渡している設定の並びを見て足します。エージェントの `VentConfiguration` が「ベントオプション」に当たります。名前は `Language\Japanese\Options\Common.dat` の `role.general.…` にあります。

4. ファイルの先頭にある `_source` を、取り込んだ本体の版（手順1 で控えた1行）に書き換えます。次に更新する人が、どの版まで写してあるかを知るための覚え書きです。

5. `python tools/options-from-legacy.py` を流します。`… 役職、… 項目を src/data/options.json に書き出しました` と出れば成功です。

### `desc` が `null` の項目

いまの表には、`"desc": null` と書かれた項目があります。本体に説明の文が無い項目について、旧サイト（`legacy/assignables/` の `.dat`）にあった同じ名前の項目の説明を使う、という印です。名前が旧サイトと違うときは、`"legacy": "旧サイトでの名前"` を添えてあります。

```json
{ "name": "透明化クールダウン", "legacy": "ブーストクールダウン", "desc": null }
```

そのため、`legacy` フォルダは消さないでください。新しく足す項目は旧サイトに無いので、`null` は使わず、説明の文か空文字 `""` を書きます。

## 配役されない役職（`pageless.json`）

エンバー、疾病感染者、スカーレット ラバーのように、設定では配役できず、ほかの役職の能力で付く役職があります。Wiki ではページを作らず、役職一覧に押せないタイルとして載せています。データは `src/data/pageless.json` に手で書いてあり、`roles-from-source.py` は触りません。

![役職一覧の押せないタイル（エンバー）と、カーソルを乗せると出る説明カード](images/03-pageless-tile.png)

本体にこの種類の役職が増えたときは、次のようにします。

1. `roles-from-source.py` が `追加:` と表示して `roles.json` に足していたら、足された `{ … }` を消します。
2. `tools/roles-from-source.py` の `EXCLUDE` に、その役職を足します。次に流したとき、また足されないようにするためです。書き方は下の「ツールの中の表」にあります。本体でヘルプ画面に出ない設定（`ShowOnHelpScreen => false`）になっている役職は、最初から足されないので、この手順と手順1 は要りません。
3. `src/data/pageless.json` に、ほかの役職にならって1件書きます。項目は `roles.json` と同じで、`ix` と `iy` は `-1` にしておきます。加えて `parents` に、その役職の説明を載せる役職ページの ID を書きます。

   ```json
   {
    "id": "modifiers/plagueInfected",
    "f": "mod",
    "jp": "疾病感染者",
    "en": "Plague Infected",
    "bl": "身体は病の乗り物",
    "doc": "プレイグの疾病に感染したプレイヤーです。感染は緊急会議の開始時に発覚します。\nプレイグに毒素の瓶を打ち込まれて直接感染していれば、プレイグ勝利でともに勝利できます。",
    "win": "",
    "c": "#97C216",
    "ix": 360,
    "iy": 1080,
    "tags": [],
    "parents": [
     "neutral/plague"
    ]
   }
   ```

   ほかの役職の `{ … }` をそのまま写して、値だけを書き換えてください。`"id": "…"` や `"ix": -1` のように、コロンのあとに空白を1つ入れた書き方でないと、次の手順のツールが位置を書き込めません。

4. `python tools/role-icons.py ..\Nebula-Public\NebulaPluginNova` を流します。`pageless.json` の `ix` と `iy` が埋まり、出力の最後のほうにその役職の行が出れば成功です。

`pageless.json` の名前や説明は、本体が変わっても自動では変わりません。本体の更新を取り込むたびに、`parents` に書いた役職の言語ファイルを見て、文が変わっていないかを確かめます。

## ツールの中の表

2つのツールは、本体から機械的に決められないことを、ファイルの先頭の表として持っています。次の場面で直します。

| 表 | あるファイル | 中身 | 直す場面 |
| --- | --- | --- | --- |
| `EXCLUDE` | `roles-from-source.py` | 本体のヘルプには出るが、Wiki の役職データに入れない役職。`('内部名', '区分')` の組で書く。区分は `crew` `imp` `neu` `mod` `ghost` | 配役されない役職が本体に増えたとき |
| `ALIAS` | 両方 | Wiki の ID と本体の内部名が違う役職。`{'Wiki の ID の後半': '本体の内部名'}` | 本体で内部名が変わったが、Wiki の ID と URL は変えたくないとき |
| `TAGS` | `roles-from-source.py` | 本体のタグ（`ConfigurationTags.Tag…` の `…` の部分）と Wiki のタグの対応 | 本体に新しい種類のタグが増えたとき。`src/data/meta.ts` の `tags` にも足す |
| `COLORS` | `roles-from-source.py` | 数字ではなく名前で書かれた色（`VColor.ImpostorColor` など）の値 | `色がわからない` で止まったとき |
| `CATEGORY` / `PREFIX` | `roles-from-source.py` | 本体の区分と、Wiki の陣営、ID の前半の対応 | 本体に新しい区分が増えたとき |
| `OUTLINE` | `role-icons.py` | アイコンの輪郭線の太さ。本体の `RoleIcon.GetRoleIconMaterial` に渡す `outline` と同じ数字で、大きいほど太い。いまは `0.45` | 輪郭線を太く、または細くしたいとき |
| `ICON_OVERRIDE` | `role-icons.py` | ゲームとは別の絵を使う役職。`{'役職 ID': '絵の名前'}` | ゲームではほかの役職と同じ絵だが、Wiki では見分けたいとき |
| `FALLBACK` | `role-icons.py` | 専用の絵が無いときに使う、陣営共通の絵の名前 | 本体で共通の絵の名前が変わったとき |

`ALIAS` は2つのツールに同じ内容を書きます。いまは、Wiki の `neutral/immoralist` が本体の `spectreImmoralist` に当たる、という1件だけです。

本体で内部名が変わると、`roles-from-source.py` は次のように、同じ役職を「消えた」と「増えた」の両方として表示します。

```text
ゲームにない: crewmates/sheriff
追加: crewmates/marshal シェリフ Roles/Crewmate/Sheriff.cs
```

Wiki の ID を変えないなら、`git checkout -- src/data/roles.json` で書き換えを取り消し、両方のツールの `ALIAS` に `'sheriff': 'marshal'` を足して、もう一度流します。何も表示されなくなれば成功です。

絵の名前は、本体のアセットに入っているアイコンのファイル名を、拡張子なしの小文字にしたものです。`role-icons.py` の出力の右端に出ている名前が、そのまま使えます。

## ツールが読めなくなるとき

`roles-from-source.py` と `role-icons.py` は、本体をビルドも実行もせず、C# のソースを文字として読んで、決まった書き方を正規表現で探しています。そのため、本体の書き方が変わると読めなくなることがあります。見分け方は2つあります。

**英語のエラーで止まったとき。** 最後の行に理由が出ます。このとき `roles.json` は書き換わっていません（ツールは最後にまとめて書き出します）。

| 最後の行 | 起きていること | 直すところ |
| --- | --- | --- |
| `ValueError: 色がわからない: Palette.SheriffYellow` | 役職の色が、ツールの知らない書き方で書かれている | `COLORS` に色を足すか、`color_of` に読み方を足す |
| `ValueError: 置き換え残り: …最大%SHOTS%回まで…` | 説明文の中の `%…%` を埋められなかった。本体はこの部分を、役職のクラスの `GetDocumentReplacements` で設定の初期値から作っている | そのクラスの `GetDocumentReplacements` を見て、`replacements` と `evaluate` が読める形かを確かめる |
| `KeyError: 'role.sheriff.name'` | 言語ファイルに名前の行が無い。日本語にあって英語に無いときも出る | 本体の `Language\Japanese` と `Language\English` の両方に、その行があるかを見る |
| `KeyError: 'RoleCategory.SpecialRole'` | 本体に新しい区分が増えた | `CATEGORY` と `PREFIX` に足す |

**止まらないのに、結果がおかしいとき。** こちらのほうが気づきにくいので、本体の更新内容（リリースノートやコミット）と出力を照らして確かめます。

- 本体に残っている役職が `ゲームにない:` と表示される。
- 本体で増えたはずの役職に `追加:` が出ない。

どちらも、役職のクラスの宣言が、ツールの探している形に合わなくなったときに起きます。ツールは `class 名前 : Defined…Template` という宣言（`DefinedRoleTemplate`、`DefinedSingleAbilityRoleTemplate`、`DefinedUsurpableAdvancedRoleTemplate`、`DefinedModifierTemplate`、`DefinedAllocatableModifierTemplate`、`DefinedGhostRoleTemplate`）と、そのクラスの `static` なインスタンスを探しています。本体で基底クラスの名前が変わったら、`roles-from-source.py` の `TEMPLATE_RE` を合わせます。

`role-icons.py` は、役職のクラスや絵が見つからなくても止まらず、陣営共通の絵を使います。出力の中央が `-` の行はクラスが見つからなかった役職、右端が `crewmate` などの行は共通の絵になった役職です。本体でその役職に専用の絵があるはずなら、読み取りに失敗しています。

## うまくいかないとき

**`IndexError: list index out of range` で止まる**

```text
    NOVA = Path(sys.argv[1])
                ~~~~~~~~^^^
IndexError: list index out of range
```

本体のフォルダを渡していません。コマンドの最後に `..\Nebula-Public\NebulaPluginNova` を付けます。

**`ゲームにない:` が全部の役職について表示される**

```text
ゲームにない: crewmates/agent
ゲームにない: crewmates/bait
ゲームにない: crewmates/busker
（全部で112行）
```

渡したフォルダが違います。`Nebula-Public` ではなく、その中の `NebulaPluginNova` を渡します。このときデータは変わっていないので、正しいフォルダで流し直すだけで済みます。

**`role-icons.py` が `KeyError: 'crewmate'` で止まる**

```text
    im = recolor(icons[icon], main_color, sub_color)
                 ~~~~~^^^^^^
KeyError: 'crewmate'
```

アイコンを1枚も読めていません。上と同じく、渡したフォルダが `NebulaPluginNova` かを確かめます。アセットは `NebulaPluginNova\Resources\Assets\nebula_asset` から読みます。別の場所にあるときは、2つめの引数でそのファイルを渡せます。

```powershell
python tools/role-icons.py ..\Nebula-Public\NebulaPluginNova D:\path\to\nebula_asset
```

**`role-icons.py` が `ValueError: substring not found` で止まる**

```text
    start = text.index(f'"id": "{role["id"]}"')
ValueError: substring not found
```

`pageless.json` に手で足した役職の書き方が、ほかの役職と違っています。`"id":"…"` のようにコロンのあとの空白が無いと、ツールはその役職を見つけられません。ほかの役職と同じ書き方に直して、もう一度流します。このエラーで止まったときは、画像だけが先に書き換わっています。流し直せば、画像と位置は揃います。

**`ModuleNotFoundError: No module named 'numpy'`（または `'UnityPy'`、`'PIL'`）**

ライブラリが入っていません。「準備」の手順2 の `python -m pip install UnityPy numpy Pillow` を流します。

**`options-from-legacy.py` が「旧サイトに「…」がありません」で止まる**

```text
crewmates/deputy: 旧サイトに「キル可能回数」がありません
```

表示された役職のその項目が `"desc": null` になっていて、旧サイトに同じ名前の項目がありません。`options-overrides.json` のその項目の `desc` を、説明の文か空文字 `""` に直します。

**`options-from-legacy.py` が `json.decoder.JSONDecodeError` で止まる**

```text
json.decoder.JSONDecodeError: Expecting ',' delimiter: line 24 column 3 (char 727)
```

`options-overrides.json` の書き方が JSON として間違っています。表示された行（この例では24行目）の近くで、役職と役職のあいだのカンマ、閉じ括弧を確かめます。

**設定項目を足したのに、役職ページに出ない**

`options-overrides.json` のキーが、`roles.json` の `id` と同じ綴りかを確かめます。大文字と小文字も区別されます（`crewmates/niceGuesser`）。

**ビルドが `unknown role` で止まる**

```text
[ERROR] [build] Caught error rendering /roles/crewmate/agent: Error: unknown role: crewmates/agent
```

`roles.json` に無い役職を、ページが参照しています。役職を消したあとなら「役職が消えたとき」の手順2 と 5 を、消したつもりが無いなら `git diff src/data/roles.json` で、消えた役職が無いかを確かめます。ログの読み方は [エラーの読み方](errors.md) にあります。
