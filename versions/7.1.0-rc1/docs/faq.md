# TrueSharp FAQ／トラブルシューティング

TrueSharp 7.1.0（正式版、2026-12-30宣言）。対応範囲内で既知 FAIL はなく、範囲外は診断で安全に止まります。主張は証拠の範囲内です。利用者が詰まりやすい点と、
よくあるエラーへの対処をまとめたものです。対応範囲は現行の単一 `glyf`／CLI／Standalone UPEM 2048 に限定し、新機能は追加しません。
完成後の保守はベストエフォートであり、不具合修正中心です。次期版の約束はありません。
手順の入門は [`tutorial.md`](tutorial.md)、全オプションは
[`cli-reference.md`](cli-reference.md)、制限の網羅一覧は
[`../LIMITATIONS.md`](../LIMITATIONS.md)、現状と残 FAIL の台帳は
[`../STATUS.md`](../STATUS.md) が正です。本書はそれらと矛盾する
新しい保証を主張しません。

## まず切り分ける

### 終了コードで大分類する

| コード | 意味 | まず疑うこと |
|---|---|---|
| 0 | 成功（警告が出ている場合を含む） | 出力は生成されています。警告文は読んでください |
| 1 | コンパイル診断（致命的 `THxxx`）／Modify プロファイルエラー | 診断コードと具体策（後述） |
| 2 | 使用法・I/O・設定ファイルのエラー | パス、オプションの組み合わせ、設定ファイル |
| 3 | 内部エラー | 想定外の経路です。`--verbose` で再実行して記録してください |

終了コード 2 はソース言語のエラーではありません。ファイルが無い、
未知のオプション、プロファイルとオプションの矛盾、設定ファイルの
未知キー・型不正、出力先が入力と同じパス、といった CLI 側の問題です。
典型例は [`cli-reference.md`](cli-reference.md) の
「使用法エラー（終了コード 2）の典型例」にあります。

### 意図しない設定ファイルが効いていないか確認する

`truesharp.toml` はカレントディレクトリとソースのディレクトリから
上方探索されます。親ディレクトリの設定が知らないうちに効き、
「Standalone のはずが Modify になる」「出力先が思った場所と違う」
という形で現れます。使われた設定ファイルは `--format json` の
`config` フィールド（無ければ `null`）と、`profile`／`output`
フィールドで確認できます。

```sh
python3 truesharp.py --format json prog.tsharp -o prog.ttf
```

切り分けでは `--no-config` を付けて再実行してください。それで
直れば、原因は設定ファイル側です。設定内の相対パスは
カレントディレクトリではなく**設定ファイルのディレクトリ基準**で
解決される点も、出力先がずれる原因になります。

逆に、明示した Standalone（`--profile standalone` または設定の
`profile = "standalone"`）の下では `[modify]` の設定は効かず、
入力フォントも読まれません。その場合は効いていないキーを名指し
する警告が出ます（終了コードは変わらず、JSON では `warnings`
配列）。`auto` のまま `[modify]` だけがある共有設定では警告は
出ません（Modify 実行と共用する設定を邪魔しないためです）。
一方、Modify 専用オプション（`--mode`／`--selector-band`／
`--stab-host-time`／`--allow-checksum-mismatch`／
`--auto-remove-referencing-glyphs`、`--no-...` 形と
`--selector-band none` を含む）を CLI で指定して
Standalone になった場合は、明示・`auto` を問わず、効いて
いないオプションを名指しする警告が出ます（CLI 指定はその
実行限りの意図のためです。終了コード・生成バイトは不変）。
Modify でも、`--auto-remove-referencing-glyphs` を
glyph 命令が replace でない実行（既定の keep-append 等）や
`--list-references` と併せて指定すると、除去は行われず
その旨の警告が出ます。

空ソース・コメントのみ・`prep` のみのソースも成功しますが、
`glyph(...)` 宣言が1つも無い旨の警告が出ます（ファイルの
取り違え・切り捨てに気づくためです。`prep`／`fpgm`／`tape` は
そのまま適用され、終了コードは 0 です）。対象を
`[[modify.glyphs]]` のみで指定する Modify 実行では出ません。

### 致命的エラーは1件で止まる

致命的エラーは最初に確定した1件で止まり、出力は生成されません。
1件直して再実行すると次のエラーが出ることがありますが、それは
直したことで新たに壊れたのではなく、後ろに控えていたものです。
逆に警告のみの場合は出力が生成され、終了コードは 0 です。
スクリプトでは終了コードだけで「警告なし」と判断しないでください
（`--format json` の `diagnostics` で `severity` を見られます）。

## インストールと実行

### `pip install truesharp` で入らない／コマンドが見つからない

PyPI 等の公開インデックスへは出していません。インストールせず
作業場から直接実行するか、ローカル／private に入れてください。

```sh
python3 truesharp.py --help     # 直接実行
python3 -m venv .venv && . .venv/bin/activate && pip install .
truesharp --help                # venv を有効化したシェルでのみ使えます
```

要件は Python 3.10〜3.13 と `fonttools>=4.46,<4.70` です
（Python 3.10 では設定ファイル用に `tomli` も必要で、
パッケージ依存として宣言済み）。6組合せでクリーン環境実測済み
で、3.14 以降と fontTools 4.46 未満・4.70 以降は主張外です。
詳細は [`compatibility.md`](compatibility.md) を参照して
ください。
`ModuleNotFoundError: fontTools` が出たら、実行している Python と
fontTools を入れた Python が同じか確認してください
（`python3 -m pip show fonttools`）。

## 入出力

### 出力はどこに書かれるか。上書きされるか

- `-o` を省略すると、**ソースと同じディレクトリ**に
  ソース名の拡張子を `.ttf` に変えた名前で書かれます
  （カレントディレクトリではありません）。標準入力（`-`）の場合は
  `-o` が必須です（`--check`／`--list-references` を除く）。
- 既存の出力ファイルは確認なしに上書きされます。
- 入力フォント、ソース、輪郭入力は上書きされません。出力先に
  それらと同じパスを指定すると終了コード 2 です。
- 出力の拡張子は検査されません。`.ttf` 以外の名前でも中身は
  TrueType フォントです。特に `.otf` という名前でも
  CFF 輪郭の OpenType にはならず、`.woff`／`.woff2` でも
  WOFF コンテナにはならず、`.ttc`／`.otc` でもコレクション
  にはならず、TrueType（`glyf`）バイトが書かれます。
  その場合は警告が出ます（終了コードは 0 のまま、JSON では
  `output_warning` と `warnings`）。意図した名前でなければ
  `.ttf` に直してください。
- 単一ダッシュの `-output` は `--output` の省略形ではなく、
  `-o` に値 `utput` が付いた形として解釈され、`utput` と
  いう名前のファイルに書いて警告が出ます（終了コードは
  0 のまま、JSON では `output_warning` と `warnings`）。
  明示した `-o utput` と、書かない `--check` では警告は
  出ません。出力先は `--output <パス>`（または
  `-o <パス>`）と書いてください。

### `--check` は速い検査か

違います。Standalone は合成まで、Modify は一時ファイルへの
実生成まで行って捨てるので、通常実行とほぼ同じ時間がかかります。
「出力ファイルを書かない」ためのもので、性能の近道ではありません。

### `--quiet` で診断も消えるか。JSON はどこに出るか

`--quiet` が抑止するのは成功サマリ1行だけで、診断は表示されます。
`--format json` では診断も含めて標準出力へ1オブジェクトが出ます
（使用法エラーでも同じで、理由は `error` フィールドに入ります）。
テキスト形式の診断は標準エラーへ出ます。JSON スキーマの
項目細部は診断契約面の凍結外であり、互換版で変わり得ます
（終了コードと診断コードIDの意味は凍結範囲です）。

### ソースの文字コードと拡張子

ソースは UTF-8 です（単一の UTF-8 BOM は許容され、無視されます。
設定ファイル `truesharp.toml` と輪郭 JSON も同様で、二重 BOM は
エラーです）。UTF-8 でない場合は終了コード 2 です。
拡張子 `.tsharp`（長形）と `.trs`（短形）は
同一言語・同一形式で、診断も変わりません。

## Standalone

### 生成したフォントの字形が変／文字に見えない

輪郭入力なしの Standalone では、グリフ輪郭は参照モデルの
**プレースホルダ**であり、描画された字形ではありません。実輪郭には
`--outline-json`（`unitsPerEm` 2048 固定の正規 JSON）か
`--outline-font`（UPEM 2048 の既存フォントから宣言グリフの輪郭だけ
借用）を使ってください。後者はメトリクス・カーニングを借りません。
そのフォント自体をヒントしたい場合は Modify を使ってください。

### `--outline-font` が `TH070` で拒否される

UPEM が 2048 でないフォントは、黙って換算せず `TH070` で拒否します。
輪郭 JSON 側では、未知フィールドが `TH070`、宣言グリフの輪郭項目の
欠落が `TH071`、重複・不一致が `TH072` です。空白グリフは
`"contours": []` と明示してください。宣言に無い余分な項目は
無視されますが、名前がテキストの `note:` 行と JSON サマリの
`outline.ignored_glyphs` に出るので、`spcae` のような
タイプミスに気づけます。欠落した宣言グリフは
`outline.missing_glyphs` とテキストのエラー注記に全件出ます。
余分な項目と欠落項目の名前に大文字小文字・区切りだけの
違いや綴りの近さがある場合は、読み替え提案が
`note: possible rename(s):` 行と JSON の
`outline.glyph_name_suggestions` に出ます（提案のみで、
自動では読み替えません）。

### `TH002`（未拘束の自由度）が出る

幾何軸の位置が一意に決まらない状態です。反対側セレクタへの
`AlignToGrid`／`ConstrainTo` 等で拘束アンカーを追加してください。
`具体策:` 行には未拘束のグリフ名が出ます。複数輪郭の
グリフでは輪郭ごとに両軸のアンカーが要るので、名前の
グリフの各輪郭を見直してください。
意図的に未拘束でよい場合は、診断の具体策が示す
`unsafe(IgnoreDof)` で明示します（黙って素通りはしません）。
アンカー軸と `Shift` 軸の対応は次のとおりです
（compiler178 で規範化。軸違い `Shift` は `TH014` へ
移りません）。

- 水平線アンカー＋ `ShiftX` は受理、`ShiftY` のみは
  未拘束軸が残り `TH002`。
- 垂直線アンカー＋ `ShiftY` は受理、`ShiftX` のみは
  `TH002`。
- アンカーなしの単独 `Shift` は `TH002`。
  `ShiftX` と `ShiftY` の両方を書けば受理します。
- 対照として軸不整合メンバー
  （`VerticalPair.Leftmost.Height` 等）は `TH014` です。

紛らわしい2形には診断へ `注記:` 行（JSON では
`diagnostics[].cli_note`）が付きます。

- `Baseline.ShiftX(...)`／`CapHeight.ShiftX(...)`:
  `Baseline`／`CapHeight` は水平辺（Y軸）のセレクタで、
  `ShiftX` は対象点をX方向へ変位させる操作です。Y軸
  アンカーにはならないため、軸不整合の `TH014` ではなく
  未拘束の `TH002` になります（Y拘束が別にあれば `ShiftX`
  自体は有効でコンパイルが通ります）。ベースライン自体を
  動かす意図なら `ShiftY`、点を横へずらす意図なら `ShiftX`
  のまま `Baseline.AlignToGrid()` 等のY拘束も追加して
  ください。
- 輪郭入力なしの Standalone で
  `glyph("space") { compute { ... } }`（本体が空の場合も
  同様）: プレースホルダ輪郭があるため輪郭数0グリフでは
  なく、`TH069` ではなく `TH002` になります。空白グリフ
  として扱うなら輪郭入力で `"contours": []` を与えて
  `compute` を外す（輪郭数0では `compute` は `TH069` です）
  か、`compute` を輪郭のあるグリフ／`prep` へ移して
  ください。Modify や輪郭入力ありでは同じ書き方は
  `TH069` です。

### 送り幅・カーニング・gasp はどこで決まるか

Standalone では `metrics("名前") { advance / lsb / rsb }`、
`kerning { pair("A", "B") => 値; }`、`[Render(...)]` で
明示します。実例は
[`../examples/font-metrics.tsharp`](../examples/font-metrics.tsharp)、
解説は [`tutorial.md`](tutorial.md) 第2.4節です。詰まり
やすい点は次のとおりです。

- `metrics` を省略したグリフの送り幅は仕様 5.2.2 の補完
  規則で決まります。空白グリフも例外ではないので、意図した
  字幅があるなら明示してください。
- 宣言 `rsb` が輪郭からの計算値と食い違うと警告 `TH202`、
  送り幅が字形に食い込む（`advance < lsb + 幅 + rsb` 等）と
  警告 `TH201` です。どちらも出力は生成され終了コードは
  0 です。ゼロ幅の結合記号として `advance = 0` を明示した
  場合は `TH201` の例外があります（仕様 5.2.2）。
- `metrics`／`kerning` のグリフ名が宣言（Modify では入力
  フォント内）に無いと、それぞれ `TH042`／`TH033` です。
- カーニングは旧来の `kern` テーブルではなく GPOS の
  `kern` フィーチャとして出力されます。「`kern` テーブルが
  無い」こと自体は異常ではありません。適用範囲の制限は
  仕様 7.2 節11項を参照してください。
- `[Render(...)]` で書かなかったフラグはすべて `false`
  です。属性自体を省略した場合の既定（4フラグすべて
  true）とは違います。例えば `[Render(GridFit = true)]`
  だけ書くと `gasp` は `0x0001` になります（実測）。

### セレクタが `TH004`／`TH067` で止まる。代替指定の注意

まず意味的セレクタの綴りと、その要素が字形にあるかを
確認してください。`Baseline`／`CapHeight` が帯域外で
`TH004` になる場合は、診断の `実測:` 行（JSON では
`diagnostics[].selector_band`）に帯域（中心±半幅と中心の
由来）と最も近い水平候補辺の平均Y・グリフのY範囲が出る
ので、どれだけ外れているか数値で確かめられます。例えば
Standalone で `H` を宣言せず `E` だけに `CapHeight` を
付けると、中心は自動 `.notdef` の ymax 1400 になります。
位置を持たない Modify の `TH004`（生成段の
「セレクタ未定義: Baseline」等）でも、帯域外の候補が
1件に定まる場合は同じ実測が付きます。候補が複数ある
場合は、どれが原因かの断定はせず、候補ごとの実測を
一覧で付けます（テキストは先頭10件まで、JSON では
`diagnostics[].selector_band.candidates` に全件と
`ambiguous: true`・`candidate_count`）。
それでも合わない要素は
`Contour[i].Extremes.*`（輪郭 `i` の極値にある単一頂点。
輪郭番号の範囲外は `TH108`）か、`unsafe(RawPoints)` の
`raw_pt(n)`（物理頂点番号）で明示できます。実例は
[`../examples/explicit-points.tsharp`](../examples/explicit-points.tsharp)
です。

名前のある水平線は `Baseline` と `CapHeight` だけです。
`xHeight`・`ascender`・`descender`・`typoAscender`・
`winDescent` 等の高さセレクタや別名は追加しません
（compiler178 で確定）。その高さは
`Contour[i].Extremes.Top` / `.Bottom` で拘束してください。
小文字名は未宣言変数として `TH010`、大文字・既知
セレクタ形は `TH004` になり、具体策でこの代替を案内します。

文字列型もありません。文字列リテラルは
`glyph("...")` / `metrics("...")` / `pair("...", "...")` /
`compose(...)` の成分名等の名前指定専用です。列データは
`tape` の要素へ数値コードで1つずつ代入してください。
エスケープは `\n`・`\t`・`\"`・`\\`・`\u{...}` のみで、
`\r`・`\x` 等は追加しません。

`tokens` の使い分けも固定です。`val` は CVT 登録値で
`funits` 定数式のみ（`px` は `TH104`）。`px`・`frames`・
`int`・`bool` の定数は `const` に置けます
（例: `tokens { const 名前 = 8.px; }`）。

- `Extremes` は単一頂点の指定であり、ステム対の意味論
  （幅拘束等）の代替ではありません。
- **`raw_pt` の番号は範囲検査されません。** 頂点数以上の
  番号でも警告なしでコンパイルが通り（実測:
  12頂点の `H` へ `raw_pt(99)` が成功）、描画時の挙動は
  未定義です（仕様 7.2 節4項）。「通った」ことは番号が
  正しい証拠になりません。番号は輪郭入力の頂点順に依存
  するので、輪郭を差し替えたら数え直してください。
- `InterpolateBetween` の基準点が対象軸で未拘束なら
  `TH055`、補間が循環すれば `TH064` です。

### 丸字形（`O`・`0` 等）で `Baseline`／`CapHeight` が `TH004` になる

丸字形はベースラインと大文字高を少しはみ出す
（オーバーシュート）ため、水平候補辺が帯域の外に出て
`Baseline`／`CapHeight` が `TH004` になることがあります。
実例は
[`../examples/round-O.tsharp`](../examples/round-O.tsharp)
（外形 y = −25〜1425、カウンター付き2輪郭の `O`）で、
次を実測しています。

- `Baseline` の帯域は 0±20 で、最も近い水平候補辺の
  平均Yは −25（帯域下限より5下）のため `TH004`。
- `CapHeight` は、ymax 1400 の `H` を宣言した状態では
  帯域 1400±20 に対して上端1425が5上に出て `TH004`。
  逆に `H` を宣言していない状態では同じ書き方でも
  `TH004` にはならず、他の未拘束軸の `TH002` で止まり
  ました。帯域の中心は宣言グリフの構成で変わるので、
  診断の `実測:` 行（帯域・中心の由来・最近辺）で
  確認してください。
- 対処は、各輪郭の極値頂点を
  `Contour[i].Extremes.*` で直接拘束することです。
  外形だけ拘束してカウンターを放置すると `TH002` に
  なります（輪郭ごとに両軸のアンカーが必要）。各輪郭へ
  `Left` と `Bottom` を付けるだけでもコンパイルは
  通ります。
- Standalone の帯域半幅は20 funits 固定で、
  `--selector-band` は Modify 専用です。帯域を広げて
  通すのではなく、極値指定へ切り替えるのが確実です。

### 小文字（`i` の点・`p` のディセンダー）で詰まる

実例は
[`../examples/lowercase-i-p.tsharp`](../examples/lowercase-i-p.tsharp)
（`i` のステム＋分離した点、`p` のディセンダー＋カウンター。
輪郭は
[`../examples/outline-lowercase.json`](../examples/outline-lowercase.json)）
で、次を実測しています。

- **`XHeight`／`Descender` セレクタはありません。** 書くと
  未知のセレクタとして `TH004` です。x-height の上端は
  `Contour[i].Extremes.Top`、ディセンダーの下端は
  `Contour[i].Extremes.Bottom` で直接拘束してください。
- `CapHeight` は x-height の代用になりません。`H` の宣言が
  無いと帯域中心はフォント全体の `head.yMax`（この例では
  `i` の点の上端1550）で、`p`（上端1000）への `CapHeight`
  は帯域1530〜1570の外で `TH004`、`i` への `CapHeight` は
  ステムではなく点の輪郭を拘束します。中心の由来は診断の
  `実測:` 行に出ます。
- `i` のようにステムと点の x 範囲が同じ字形では、
  `VerticalPair.Leftmost`／`Rightmost` とも候補が一意に
  決まらず `TH067` です。分離輪郭は輪郭ごとに
  `Contour[i].Extremes.*` で両軸を拘束してください。
  点やカウンターを放置すると `TH002` です。
- `p` では `VerticalPair.Leftmost`（ディセンダー付きステム）と
  `Baseline`（y = 0 のボウル下辺）が使えます。ディセンダー
  下端そのものを合わせたい場合は `Extremes.Bottom` を
  追加してください。
- 生成フォントの垂直メトリクスは外接矩形から導出されます
  （この例では `hhea` ascent／descent = 1550／−500）。
  ただし `OS/2` の `sxHeight`／`sCapHeight` は、宣言した
  `x`／`H` の輪郭からのみ決まるため、この例ではどちらも
  0です。`i`／`p` を宣言しても埋まりません。

### 約物（`period`／`comma`／`hyphen`）で詰まる

実例は
[`../examples/punctuation.tsharp`](../examples/punctuation.tsharp)
（`period` は y = 0〜300、`comma` は尾が y = −300 まで、
`hyphen` は y = 600〜800。輪郭は
[`../examples/outline-punctuation.json`](../examples/outline-punctuation.json)）
で、次を実測しています。

- 約物専用のセレクタはありません。`period` のように下辺が
  ベースライン上にあるグリフは `Baseline` が使えますが、
  `comma` はベースラインを跨いでいても y = 0 に水平辺が
  無いため `Baseline` は `TH004` です（帯域 0±20、最近辺は
  −300 と300で両側とも280 funits 外）。`hyphen` も
  `Baseline` は `TH004` です（最近辺600）。診断の
  `実測:` 行で最近辺を確認し、尾の下端・頭の上端は
  `Contour[i].Extremes.Bottom`／`.Top`、横棒は
  `HorizontalBar.Middle` で拘束してください。
- `HorizontalBar` のメンバーは `Middle` だけです。
  `HorizontalBar.Top`／`.Bottom` は `TH014` で、具体策が
  `Extremes.Top`／`.Bottom` を案内します（実測）。
- `CapHeight` は約物の高さ合わせには使えません。`H` の
  宣言が無いと帯域中心は自動 `.notdef` の ymax 1400 で、
  `period`／`comma`（上端300）も `hyphen`（上端800）も
  `TH004` です（実測）。
- 名前は AGL 名（`period`／`comma`／`hyphen`）でも字面
  （`"."`／`","`／`"-"`）でも同じコードポイント
  （U+002E／U+002C／U+002D）へバインドされますが、両方を
  宣言すると重複バインドで `TH040` です（実測）。
- 送り幅を省略すると `rsb` は `lsb` と同値に補完されます
  （この例では `period` 600、`comma` 550、`hyphen` 800。
  実測）。`period` と `comma` の送り幅を揃えるような
  意図がある場合は `metrics` で明示してください。
- 約物だけのフォントでは `hhea` の ascent や `head` の
  xMax が自動 `.notdef`（ymax 1400、xMax 924）由来に
  なります（実測）。約物の最高点（`hyphen` 上端800）より
  大きい値が出ても、それ自体は異常ではありません。

### 数字（等幅・ライニング）で詰まる

実例は
[`../examples/tabular-digits.tsharp`](../examples/tabular-digits.tsharp)
（`one` x = 100〜900、`seven` x = 100〜1100、どちらも
y = 0〜1400。輪郭は
[`../examples/outline-digits.json`](../examples/outline-digits.json)）
で、次を実測しています。

- **等幅（tabular）は自動では揃いません。** `metrics` を
  省略すると補完規則（`lsb` を `rsb` に鏡写し）で
  `one` 1000／`seven` 1200 になり、1200／1300 と食い違う
  値を明示しても警告なしで通ります。桁を揃えたい場合は
  全数字へ同じ `advance` を明示し、差はサイドベアリングで
  吸収してください（例では両方1200、`one` 100／300、
  `seven` 100／100）。
- **斜め画専用のセレクタはありません。** `Diagonal` と
  書くと `TH004` です。`seven` のように垂直ステム対が
  無い字形では `VerticalPair.Leftmost` も `TH004` で、
  上辺の横棒も下辺が斜め画に切られていると
  `HorizontalBar.Middle` では抽出されず `TH004` です
  （`one` の足も同様）。見た目の横棒とセレクタ抽出は
  別物なので、`Contour[i].Extremes.Left` 等で直接
  拘束してください。
- 高さ合わせに `Baseline`＋`CapHeight` は使えますが、
  それは上端が帯域に入る場合だけです（例では上端1400、
  `H` 未宣言のため帯域中心は `head.yMax`／自動 `.notdef`
  の ymax 1400）。`OS/2` の `sCapHeight` は数字や
  `CapHeight` の使用では埋まらず0のままです（宣言した
  `H` の輪郭からのみ導出）。
- 名前は AGL 名（`one`／`seven`）でも字面（`"1"`／`"7"`）
  でも同じコードポイント（U+0031／U+0037）へバインド
  されますが、両方を宣言すると重複バインドで `TH040`
  です。

### 全角かな（`あ`／`ー`）で詰まる

実例は
[`../examples/fullwidth-kana.tsharp`](../examples/fullwidth-kana.tsharp)
（`あ` x = 200〜1850、y = 0〜1800、`ー` x = 200〜1850、
y = 950〜1150。輪郭は
[`../examples/outline-kana.json`](../examples/outline-kana.json)）
で、次を実測しています。

- **全角（送り幅＝UPEM）は自動では揃いません。**
  `metrics` を省略すると補完規則（`lsb` を `rsb` に
  鏡写し）で送り幅は両方とも2050になり、UPEM 2048 を
  はみ出します。送り幅1024を明示すると生成はされますが
  警告 `TH201`（MetricOverlap）が出ます。全角にしたい
  場合は全グリフへ `advance` として UPEM を明示し、
  インクはサイドベアリングで内側に置いてください
  （例では2048、lsb／rsb 200／198）。
- **名前は字面で書いてください。** ソースと輪郭 JSON の
  両方を字面（`あ`／`ー`）にすると cmap は U+3042／
  U+30FC へバインドされ、出力 post 名は `uni3042`／
  `uni30FC` になります。宣言名を `uni3042`／`uni30FC` に
  すると post 名は同じでも cmap には入りません。
  エスケープ書き `"\u{3042}"` もバインドされますが、
  輪郭 JSON の項目とは同じエスケープキーでしか一致せず
  （字面キーは `TH071`）、その場合も出力 post 名は
  `uni3042` ではなく文字列 `"\u{3042}"` のまま残ります。
  字面とエスケープ書きの両宣言は `TH050`（重複宣言）
  です。
- 上端合わせに `CapHeight` は使わないでください。この
  輪郭では書いても通りますが、アンカーはラテンの
  キャップハイト帯域を指し、em ボックスの上端
  （y = 1800）を拘束しません。`Contour[i].Extremes.Top`
  で実際の上端を拘束してください。分離した輪郭が複数
  あるグリフでは輪郭ごとに X／Y アンカーが要り、省くと
  `TH002` です。浮いた横棒（`ー`）は `Baseline` が
  `TH004` で、`HorizontalBar.Middle` が合います。

### 結合記号（`acutecomb`／`gravecomb`）で詰まる

実例は
[`../examples/combining-marks.tsharp`](../examples/combining-marks.tsharp)
（両方とも x = −700〜−100、y = 1250〜1550。輪郭は
[`../examples/outline-marks.json`](../examples/outline-marks.json)）で、
次を実測しています。

- **結合（送り幅0）は自動では付きません。** `metrics` を
  省略すると警告なしで送り幅600（インク幅）になり、
  spacing として振る舞います。インクを原点の右（正の x）に
  描いて送り幅0にしても警告なしで通り、後続文字に
  重なります。結合にしたい場合は `advance = 0` を明示し、
  インクを原点左（負の x）へ描いてください。
- **負の lsb の警告には例外があります。** 明示した
  `advance = 0` で `rsb` が省略または幾何 rsb（−xMax、
  例では100）と一致する場合だけ、ゼロ幅結合記号として
  `TH201` が出ません（`advance = 0` だけでも `hmtx` は
  (0, −700)）。`rsb` を誤る（300）、または送り幅を正に
  する（512）と `TH201`＋`TH202` が出ますが、生成は
  されます。
- **名前がコードポイントを決めます。** `acutecomb` は
  U+0301、`acute` は送り幅0でも spacing の U+00B4 です。
  字面の結合文字（U+0301 そのもの）もバインドされますが
  （post 名 `uni0301`）、`acutecomb` と両方宣言すると
  重複で `TH040` です。
- 浮いた斜めの記号には `Baseline`／`VerticalPair.Leftmost`／
  `HorizontalBar.Middle` がいずれも `TH004` です。
  `Contour[i].Extremes` で極値を拘束してください。
- 出力に GPOS／GDEF テーブルは無く、マーク付着
  （mark attachment）の位置決めは生成されません。配置は
  送り幅0と原点左のインクだけに依り、基底文字＋結合記号の
  シェーピングとラスタライザでの描画は未検証です。

### 空白類（NBSP／en・em space 等）で詰まる

実例は
[`../examples/whitespace.tsharp`](../examples/whitespace.tsharp)
（`space`／U+00A0／U+2002／U+2003／U+2007／U+2008／
U+2009／U+200B、全件 `"contours": []` の輪郭は
[`../examples/outline-whitespace.json`](../examples/outline-whitespace.json)）で、
次を実測しています。

- **`nbspace`／`emspace` と名付けても cmap に入りません。**
  これらは TrueSharp が使う AGL 表に無い名前で、警告
  なしで生成されてもバインドされません。`uni00A0` も
  同様です。エスケープ書き `"\u{00A0}"` をソースと輪郭
  JSON のキーの両方に書くか、字面の文字を使って
  ください。エスケープ書きの post 名は `uni00A0` に
  ならず文字列のまま残ります。字面とエスケープの両宣言
  は重複で `TH050`、`nbspace` とエスケープの併存は
  警告なしで通り、バインドされるのはエスケープ側だけ
  です（死にグリフが残ります）。
- **送り幅は明示してください。** `metrics` を省略する
  と `space`／NBSP は512、ZWSP は0になりますが、
  en／figure／punctuation／thin space は全て汎用既定
  2048になります。慣用値（en 半角、em 全角等）は
  強制されず、em space を512や4096にしても警告なしで
  生成されます。
- 空白グリフには輪郭入力で `"contours": []` が要ります。
  輪郭入力なしの空のグリフ本体は空白扱いにならず
  `TH002`、輪郭項目の欠落は `TH071` です。拘束は
  `TH004`、`compute` は `TH069` で止まります。
  `lsb`／`rsb` は意味を持たず、em space に
  `lsb = 100`／`rsb = 100` と書くと `TH202` が出ますが
  生成はされます。
- 改行可否（NBSP で改行しない等）・両端揃え・
  シェーピングはフォントの宣言ではなくシェーパ側の
  振る舞いで、未検証です。

### 追加面（U+FFFF 超）のグリフで詰まる

実例は
[`../examples/astral-plane.tsharp`](../examples/astral-plane.tsharp)
（`𠀀` U+20000、`𝄞` U+1D11E。輪郭は
[`../examples/outline-astral.json`](../examples/outline-astral.json)）で、
次を実測しています。

- **追加面は cmap Format 12 にしか入りません。**
  Format 4 のバインドは U+0020 → `space` のみで、
  U+1D11E／U+20000 は Format 12（platform 3、
  encoding 10）だけが持ちます。Format 4 しか読まない
  環境でグリフが見えないのは、欠落ではなく
  サブテーブルの分担です。`OS/2` の
  `ulUnicodeRange` は 0x00000001／0x02000000／0／0で、
  汎用の Non-Plane 0 ビット（57）だけが立ち、
  CJK 拡張B（59）や Musical Symbols（88）の
  個別ブロックビットは立ちません。収録ブロックの
  申告には使えません。
- **`u20000` と名付けても cmap に入りません。**
  `u20000`／`u1D11E` でも `uni20000`／`uni1D11E`
  でも、警告なしで生成され post 名もそれらしく
  なりますが、バインドはされず
  `ulUnicodeRange2` も0になります。字面の文字を
  ソースと輪郭 JSON の両方に書いてください
  （出力 post 名は `u20000`／`u1D11E` になります）。
  エスケープ書き `"\u{20000}"` もバインドされますが、
  輪郭キーは同じエスケープ書きでないと `TH071` で、
  post 名は文字列のまま残ります。字面とエスケープの
  両宣言は重複で `TH050` です。
- エスケープは UTF-16 ではなくスカラ値です。
  サロゲートペアの片割れ `"\u{D83D}"` と範囲外
  `"\u{110000}"` は `TH001` で止まり、上限
  `"\u{10FFFF}"` は Format 12 へバインドされます。
- 送り幅は明示してください。省略すると警告なしで
  `𠀀` 2050／`𝄞` 1350になります。ベースラインを
  横切っても帯域（y = 0±20）内に水平辺が無い字形
  （例の `𝄞`、最寄り候補 −250 と1850）では
  `Baseline` は `TH004` です。
  `Contour[0].Extremes.Bottom`／`.Top` を使って
  ください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  無く、追加面の記号も単色輪郭です。実シェーパでの
  フォールバック（Format 12 非対応環境の挙動等）と
  ラスタライザでの描画は未検証です。

### 矢印（←→↑↓）で詰まる

実例は [`../examples/arrows.tsharp`](../examples/arrows.tsharp)
（`arrowleft` U+2190、`arrowright` U+2192、`arrowup`
U+2191、`arrowdown` U+2193。輪郭は
[`../examples/outline-arrows.json`](../examples/outline-arrows.json)）で、
次を実測しています。

- **`arrowleft` 等の AGL 名がそのまま入ります。**
  cmap Format 4／12 の両方へバインドされます。字面の
  文字でも入ります（post 名は `uni2190` 等）が、字面と
  AGL 名を同じ矢印で両宣言すると重複マッピングで
  `TH040` です。宣言の綴り違いの重複である `TH050`
  とは別コードです。
- **似た名前は死にグリフです。** `uni2190`、TeX 風の
  `leftarrow`／`rightarrow`、`arrow-left` は警告なしで
  生成されても cmap に入りません。`uni2190` を
  `arrowleft` の隣に置いても警告なしで共存するので、
  入っていないことに気づきにくい形です。斜めの
  `arrowne`／`arrowse`／`arrowsw`／`arrownw` と
  `dblarrowleft` も入りません。`arrowboth`（U+2194）／
  `arrowupdn`（U+2195）／`arrowdblleft`（U+21D0）は
  名前で入り、斜め・二重矢印は字面（U+2196〜U+2199、
  U+21D0〜U+21D3、U+27F5／U+27F6）なら `uniXXXX` の
  post 名で入ります。
- `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0で、
  `space` 由来の Basic Latin ビットだけです。矢印
  ブロックのビットは立たないため、収録範囲の申告には
  使えません。
- **向きと送り幅は校正されません。** 左右の輪郭を
  入れ替えても警告なしで通ります。送り幅4096は
  `TH202`、1200は `TH201`＋`TH202` でどちらも生成
  されます。`metrics` 省略で1800になるのは対称
  ベアリングの偶然で、インクを100 funits ずらすと
  既定は2000になります。字幅は明示してください。
- アンカーは軸で選びます。水平対（y = 350〜1250）
  では `Baseline`／`CapHeight`／`VerticalPair` が
  `TH004` で `HorizontalBar.Middle` が軸、垂直対では
  `HorizontalBar`／`Baseline`／`CapHeight` が `TH004`
  で `VerticalPair.Leftmost` が軸です。残りは
  `Contour[0].Extremes.*` で拘束してください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでのフォールバック（本文
  フォントに無い矢印の補完、RTL 文脈での鏡像化等）と
  ラスタライザでの描画は未検証です。

### ギリシャ文字（Δ／Ω／μ）で詰まる

実例は [`../examples/greek-letters.tsharp`](../examples/greek-letters.tsharp)
（`Alpha`／`Delta`／`Omega`／`alpha`／`omega`／`mu`／
`sigma`／`sigma1`。輪郭は
[`../examples/outline-greek.json`](../examples/outline-greek.json)）で、
次を実測しています。

- **`Delta`／`Omega`／`mu` はギリシャブロックへ
  入りません。** `Delta` は U+2206（INCREMENT）、
  `Omega` は U+2126（OHM SIGN）、`mu` は U+00B5
  （MICRO SIGN）へバインドされ、cmap（Format 4／12
  とも）に U+0394／U+03A9／U+03BC はありません。
  `Alpha`（U+0391）／`alpha`（U+03B1）／`omega`
  （U+03C9）／`sigma`（U+03C3）／`sigma1`（U+03C2、
  語末形）はギリシャブロックへ入ります。ギリシャ
  本文を出すなら字面の Δ／Ω／μ で宣言してください
  （post 名は `uni0394`／`uni03A9`／`uni03BC`）。
  字面と名前はコードポイントが違うため共存でき
  （警告なしで6グリフ）、名前と字面が一致する
  Α＋`Alpha` や ς＋`sigma1` の両宣言は `TH040` です。
- **似た名前は死にグリフです。** `ohm`／`micro`／
  `finalsigma`／`uni0394`／`uni03A9`／`uni03BC`／
  `Delta1`／`alphaacute` は警告なしで生成されても
  cmap に入らず、`uni03A9` は `Omega` の隣で共存
  します。他のギリシャ名で実測したもの（`Beta`／
  `Gamma`／`Sigma`／`Phi`／`Psi`、`beta`／`gamma`／
  `delta`／`pi`／`phi`／`psi` 等）はギリシャ
  ブロックへ入り、トノス名 `alphatonos`（U+03AC）／
  `Alphatonos`（U+0386）／`omegatonos`（U+03CE）と
  `theta1`（U+03D1）／`phi1`（U+03D5）／
  `partialdiff`（U+2202）も入ります。
- `OS/2` の `ulUnicodeRange` 0x00000003／0／0／0 と
  `ulCodePageRange` 1／0 はギリシャ文字由来では
  ありません。`alpha`／`omega`／`sigma` だけでは
  どちらも0で、0x1 ビットは `space` 由来、0x2
  ビットとコードページ1は `mu`（U+00B5）単独で
  立ちます。収録範囲の申告には使えません。
- **`metrics` 省略は非対称な字幅だけずれます。**
  全省略でも生成され、対称なグリフの送り幅は再現
  されますが、`Alpha`（lsb／rsb 200／300）は1700から
  1600へ落ちます。送り幅4096は `TH202`、1200は
  `TH201`＋`TH202` でどちらも生成されます。字幅は
  明示してください。
- アンカーは形で選びます。平らな上端 y = 1400 の
  `Alpha`／`Omega` は `CapHeight`、点の頂点の
  `Delta` と上端 y = 1000 の `alpha` では `TH004` で
  `Contour[0].Extremes.Top` を使います。`XHeight`／
  `Descender` セレクタはありません（`TH004`）。
  `mu` は右ステム下端 y = 0 が `Baseline` 辺になり
  ディセンダーは `Extremes.Bottom`、y = 0 に水平辺の
  無い `sigma1` では `Baseline` が `TH004` です。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでのギリシャ本文の整形・
  語末シグマの扱い・U+2126／U+00B5 の正規化・
  フォールバックとラスタライザでの描画は未検証です。

### 数学演算子（−／×／÷）で詰まる

実例は [`../examples/math-operators.tsharp`](../examples/math-operators.tsharp)
（`plus`／`minus`／`multiply`／`divide`／`equal`／
`less`／`greater`／`plusminus`。輪郭は
[`../examples/outline-math.json`](../examples/outline-math.json)）で、
次を実測しています。

- **`minus` は U+002D へ入りません。** `minus` は
  U+2212（MINUS SIGN）へバインドされ、cmap
  （Format 4／12 とも）に U+002D はありません。
  `plus`（U+002B）／`equal`（U+003D）／`less`
  （U+003C）／`greater`（U+003E）は ASCII、
  `multiply`（U+00D7）／`divide`（U+00F7）／
  `plusminus`（U+00B1）は Latin-1 です。ASCII
  ハイフンマイナスの本文を出すなら字面の `-` で
  宣言してください（post 名は `-`）。字面と名前は
  コードポイントが違うため共存でき（警告なし）、
  名前と字面が一致する `+`＋`plus`、−＋`minus`、
  ×＋`multiply`、±＋`plusminus`、`=`＋`equal` の
  両宣言は `TH040` です。
- **似た名前は死にグリフです。** `minusplus`／
  `hyphenminus`／`times`／`division`／`notsign`／
  `not`／`uni2212`／`uni00D7` は警告なしで生成
  されても cmap に入らず、`uni2212` は `minus` の
  隣で共存します。他の演算子名で実測したもの
  （`notequal` U+2260、`lessequal` U+2264、
  `greaterequal` U+2265、`approxequal` U+2248、
  `infinity` U+221E、`radical` U+221A、`summation`
  U+2211、`product` U+220F、`integral` U+222B、
  `element` U+2208、`emptyset` U+2205、
  `asteriskmath` U+2217、`proportional` U+221D、
  `logicalnot` U+00AC）は入りますが、`exists`／
  `forall` は入りません。
- `OS/2` の `ulUnicodeRange` 0x00000003／0／0／0 と
  `ulCodePageRange` 0x20000001／0 に `minus` は
  寄与しません。`minus` 単独ではどちらも0で、0x1
  ビットとコードページ全体は `plus` 単独、0x2
  ビットとコードページ1は `multiply` 単独で立ち、
  `space`＋`minus` では 0x1 ビットだけでコード
  ページ0です。収録範囲の申告には使えません。
- **`metrics` 省略は非対称な字幅だけずれます。**
  全省略でも生成され、対称なグリフの送り幅は再現
  されますが、`plusminus`（lsb／rsb 200／300）は
  1500から1400へ落ちます。送り幅4096は `TH202`、
  1100は `TH201`＋`TH202` でどちらも生成されます。
  字幅は明示してください。
- アンカーは形で選びます。インクが数学軸の周りに
  浮き y = 0 に水平辺が無いため、`Baseline` は
  `plus` でも `minus` でも `TH004`、`plus` では
  `CapHeight` も `TH004` です。水平バーが1本だけの
  `plus`／`minus`／`divide` は `HorizontalBar.Middle`
  が使えますが、バーが2本の `equal` では曖昧で
  `TH067`、バーが無い `multiply`／`less` では
  `TH004` です。多輪郭グリフ（`divide` 3輪郭、
  `equal`／`plusminus` 2輪郭）は輪郭ごとに
  アンカーしてください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでのハイフンマイナスの
  置換・演算子の間隔・フォールバックとラスタライザでの
  描画は未検証です。

### 括弧類（`parenleft`／`bracketleft`／`braceleft`）で詰まる

実例は [`../examples/brackets.tsharp`](../examples/brackets.tsharp)
（丸・角・波括弧の対。輪郭は
[`../examples/outline-brackets.json`](../examples/outline-brackets.json)）で、
次を実測しています。

- **名前は ASCII へ入ります。** 6名は U+0028／U+0029／
  U+005B／U+005D／U+007B／U+007D へバインドされ（cmap は
  Format 4／12 とも）、字面の `(`／`[`／`{` との両宣言は
  `TH040` です。`parenLeft`／`leftparen`／
  `parenthesisleft`／`bracketLeft`／`squarebracketleft`／
  `braceLeft`／`curlybracketleft`／`uni0028`／`uni005B`／
  `uni007B` は警告なしで生成されても cmap に入らず、
  `uni0028` は `parenleft` の隣で死にグリフとして共存
  します。大型括弧の部品名 `parenlefttp`／`parenleftex`／
  `parenleftbt`／`bracketlefttp`／`bracketleftex`／
  `bracketleftbt`／`bracelefttp`／`braceleftmid`／
  `braceleftbt`／`braceex` も入りません。
- **他の括弧系は行き先がずれます。** `angleleft`／
  `angleright` は数学用の U+27E8／U+27E9 ではなく
  U+2329／U+232A へ入り、字面の ⟨ は U+27E8 へ post 名
  `uni27E8` で入って共存できます。`guilsinglleft`／
  `guilsinglright` は U+2039／U+203A、`guillemotleft`／
  `guillemotright` は U+00AB／U+00BB です。CJK の
  `cornerbracketleft`／`cornerbracketright`／
  `whitecornerbracketleft`／`whitecornerbracketright`／
  `blacklenticularbracketleft`／
  `blacklenticularbracketright`／
  `tortoiseshellbracketleft`／
  `tortoiseshellbracketright` は入らず、字面の 「 は
  U+300C（post 名 `uni300C`）で死にグリフの
  `cornerbracketleft` と共存できます。字面の全角 （ は
  U+FF08（post 名 `uniFF08`）で `parenleft` と共存でき、
  `parenleft.full`／`bracketleft.full`／`braceleft.full`
  は入りません。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0x20000001／0 は `parenleft` 単独でも
  同じ組で、`space` 単独では 0x1 ビットだけでコードページ
  0です。
- **`metrics` 省略は非対称な字幅だけずれます。** 全省略でも
  生成され、対称な括弧の送り幅は再現されますが、
  `braceright`（lsb／rsb 200／300）は1000から900へ落ち
  ます。省略で波括弧の対が揃って見えるのは宣言を捨てた
  結果です。送り幅4096は `TH202`、650は `TH201`＋`TH202`
  でどちらも生成されます。
- **背の高いインクでも `Baseline` は使えません。**
  インクは y = −300〜1700 でベースラインを跨ぎますが、
  y = 0 に水平辺が無いため `Baseline` は `parenleft`／
  `bracketleft`／`braceleft` とも `TH004` です。
  `CapHeight` は形で分かれます。`H` が無い状態では帯域が
  `head.yMax`（括弧が押し上げた1700）に追随し、上端が
  y = 1700 の水平辺である `bracketleft`／`braceleft` は
  受け付け（`bracketleft` では `Extremes.Top` の代わりに
  使えます）、斜めの先端の `parenleft` は `TH004` です。
  それでも `OS/2` の `sCapHeight` は0のままです。
  `Descender`／`XHeight` は `bracketleft` で `TH004`、
  `HorizontalBar.Middle` は3形とも `TH004` で、角括弧の
  セリフは水平バーとして認識されません。
  `VerticalPair.Leftmost` は3形とも受け付けられ、
  `parenleft`／`braceleft` では `Extremes.Left` の代わりに
  使えます。対の扱いを揃えるなら `Extremes` の
  Left／Bottom／Top で拘束してください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでの括弧の対応付け・右から左への横書きでの
  鏡像・行高による背の高いインクの切り取り・フォールバック
  と、ラスタライザでの描画は未検証です。

### 通貨記号（`sterling`／`Euro`）で詰まる

実例は [`../examples/currency-symbols.tsharp`](../examples/currency-symbols.tsharp)
（`dollar`／`cent`／`sterling`／`currency`／`yen`／
`Euro`。輪郭は
[`../examples/outline-currency.json`](../examples/outline-currency.json)）で、
次を実測しています。

- **`pound` と `euro` は入りません。** バインドされる
  名前は `dollar` U+0024、`cent` U+00A2、`sterling`
  U+00A3、`currency` U+00A4、`yen` U+00A5、`Euro`
  U+20AC です（cmap は Format 4／12 とも）。字面の
  `$`／`£`／`€`／`¥` との両宣言は `TH040` です。
  `pound`／`euro` は警告なしで生成されても cmap に
  入らず、`sterling`／`Euro` の隣で死にグリフとして
  共存します。`Dollar`／`uni20AC` と接尾辞付きの
  `dollar.oldstyle`／`euro.alt`／`yen.full`／
  `dollar.tabular`／`Euro.alt` も入りません。
- **他の通貨名は混在します。** `dollarSign`／
  `centSign`／`poundSign`／`yenSign`／`euroSign`／
  `currencySign`／`wonSign`／`rupeeSign` と `won`／
  `rupee`／`ruble`／`bitcoin`／`peso`／`IndianRupee`／
  `indianrupee` は入りません。`florin` U+0192、`franc`
  U+20A3、`lira` U+20A4、`peseta` U+20A7、`dong`
  U+20AB は入りますが `shekel` は入りません。字面は
  常に入り、`$`／`¢`／`£`／`¤`／`¥` は字面そのものが
  post 名、`€` は `uni20AC` になります。全角字面は
  U+FF04／U+FFE0／U+FFE1／U+FFE5／U+FFE6、新しい
  通貨字面 `₩`／`₹`／`₽`／`₿`／`₺`／`₴`／`₸` は
  U+20A9／U+20B9／U+20BD／U+20BF／U+20BA／U+20B4／
  U+20B8 で入ります。英語名が入らない通貨は、ここで
  実測した範囲では字面が唯一の経路です。
- `OS/2` の `ulUnicodeRange` 0x00000003／0／0／0 と
  `ulCodePageRange` 0x20000001／0 は、`dollar` 単独で
  0x1 とコードページ全体、`cent` 単独で 0x2 と
  コードページ 0x1、`Euro` 単独ではどちらも0です。
  U+20AC はどちらの値にも寄与しません。
- **`metrics` 省略は非対称な `Euro` だけずれます。**
  全省略でも生成され、対称な送り幅は再現されますが、
  `Euro`（lsb／rsb 150／300）は1250から1100へ落ち
  ます。送り幅4096は `TH202`、650は `TH201`＋`TH202`
  でどちらも生成されます。
- **縦棒が下へはみ出しても `Baseline` は使えます。**
  `dollar`／`cent` の縦棒は y = −100 まで伸びますが
  本体の下辺が y = 0 にあるため `Baseline` を受け付け、
  `sterling`／`yen`／`Euro` と合わせて5種で
  `Contour[0].Extremes.Bottom` の代わりに使えます。
  y = 200〜1200 に浮いた `currency` は `TH004` です。
  `CapHeight` は縦棒上端1500が `head.yMax` の
  `dollar`／`cent` だけ受け付け（`dollar` では
  `Contour[0].Extremes.Top` の代わりに使えます）、
  上端1400の `sterling`／`yen`／`Euro` と上端1200の
  `currency` は `TH004` です。それでも `OS/2` の
  `sCapHeight` は0のままです。`HorizontalBar.Middle`
  は横棒1本の `sterling` と横棒2本の `yen` で受け付け
  られ（どちらも `Contour[0].Extremes.Bottom` の代替可）、
  `dollar`／`Euro` は候補が一意でなく `TH067`、
  `currency` は `TH004` です。横棒2本でも `yen` と
  `Euro` で挙動が違います。`VerticalPair.Leftmost` は
  `dollar` で受け付けられ `Contour[0].Extremes.Left` の
  代替可ですが、`Euro` は `TH067`、`currency` は
  `TH068` です。`Descender`／`XHeight` は `sterling`
  で `TH004` です。扱いを揃えるなら `Extremes` の
  Left／Bottom／Top で拘束してください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでの金額表記・右から左への
  横書きでの配置・フォールバックと、ラスタライザでの
  描画は未検証です。

### キリル文字（`А`／`Б`／`Ё`）で詰まる

実例は [`../examples/cyrillic-letters.tsharp`](../examples/cyrillic-letters.tsharp)
（字面の `А`／`Б`／`В`／`Г`／`Д`／`Ё`／`Ж`。輪郭は
[`../examples/outline-cyrillic.json`](../examples/outline-cyrillic.json)）で、
次を実測しています。

- **入る ASCII 名がありません。** `Acy`／`Becy`／`Vecy`／
  `Gecy`／`Decy`／`Zhecy`／`Iocy` と小文字形、`A-cy`／
  `Be-cy`／`Ve-cy`／`Ghe-cy`／`De-cy`／`Zhe-cy`／`Io-cy`、
  旧 `afii10017`〜`afii10023`、`uni0410`／`uni0411`／
  `u0410`／`cyrA`／`CyrillicA` は警告なしで生成されても
  cmap に入りません。バインドされるのは字面だけで、
  `А` U+0410、`Б` U+0411、`В` U+0412、`Г` U+0413、
  `Д` U+0414、`Ё` U+0401、`Ж` U+0416 です（cmap は
  Format 4／12 とも）。post 名は `uni0410` 等になります
  が、`glyph("uni0410")` と字面 `А` の両宣言は post 名
  衝突で `TH050` です。死に名前 `Acy` は字面 `А` の隣で
  共存し、接尾辞付き字面 `А.alt`／`Б.small` は入らず
  post 名 `_0410.alt`／`_0411.small` で、`А.alt` は `А`
  と共存します。
- **同形字は別グリフで、混入は警告されません。** ラテン
  `A B C E H K M O P T X` とキリル `А В С Е Н К М О Р Т Х`
  の11組、ラテン `a c e o p x y` とキリル `а с е о р х у`
  の7組は全て共存し、それぞれ自分のコードポイントへ
  入ります。同じ字面の二重宣言は `TH050` です。
- ブロックの残りも字面で入ります。ロシア語大文字全てと
  小文字の標本、ウクライナ語・セルビア語・マケドニア語
  の文字（`Ґ`／`Є`／`І`／`Ї`／`Ў`／`Џ`／`Ђ`／`Ѓ`／
  `Ѕ`／`Ј`／`Љ`／`Њ`／`Ћ`／`Ќ` と小文字）、改革前文字
  `Ѣ`／`Ѳ`／`Ѵ`／`ѣ`／`ѳ`／`ѵ`／`Ҁ`／`ҁ`、キリル結合
  記号 U+0483〜U+0489 は全て `uni04xx` の post 名で
  入ります。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 は、キリル `А` 単独でどちらも0、
  `space` 単独で範囲ビット 0x1 とコードページ0、ラテン
  `A` 単独で 0x1 とコードページ 0x20000001 です。範囲
  ビットは `space` 由来で、キリルのコードページビットは
  立ちません。
- **`metrics` 省略は非対称な `Б` だけずれます。** 全省略
  でも生成され、対称な送り幅は再現されますが、`Б`
  （lsb／rsb 200／250）は1150から1100へ落ちます。送り幅
  4096は `TH202`、650は `TH201`＋`TH202` でどちらも
  生成されます。
- **`CapHeight` のアンカーは `Ё` の点です。** `Baseline`
  は脚が y = −200 まで届く `Д` を含む7種全てで受け付け
  られ、7種とも `Contour[0].Extremes.Bottom` の代替可
  です。`CapHeight` は点の上端1750が `head.yMax` になる
  `Ё` だけ受け付け（`Contour[0].Extremes.Top` の代替可）、
  頂点1450の `А` と上端1400の他は `TH004` です。それでも
  `OS/2` の `sCapHeight` は0のままです。`XHeight` と
  `Descender` は7種全て `TH004` です。
  `HorizontalBar.Middle` は `Б`／`Ё`／`Ж` で受け付けられ
  （3種とも `Contour[0].Extremes.Bottom` の代替可）、
  `А` は `TH004`、`В`／`Г`／`Д` は `TH068` です。
  `VerticalPair.Leftmost` は `Г`／`Д`／`Ж` で受け付け
  られ（3種とも `Contour[0].Extremes.Left` の代替可）、
  `А` は `TH004`、`Б`／`В`／`Ё` は `TH067` です。扱いを
  揃えるなら全輪郭を `Extremes` の Left／Bottom／Top で
  拘束してください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでのロシア語・ウクライナ語の
  組版・フォールバック・同形字の扱いと、ラスタライザでの
  描画は未検証です。

### ヘブライ文字（`א`／`ם`／`ן`）で詰まる

実例は [`../examples/hebrew-letters.tsharp`](../examples/hebrew-letters.tsharp)
（字面の `א`／`ב`／`ה`／`ל`／`מ`／`ם`／`ן`。輪郭は
[`../examples/outline-hebrew.json`](../examples/outline-hebrew.json)）で、
次を実測しています。

- **語末形は別グリフです。** `מ` U+05DE と `ם` U+05DD は
  それぞれ自分のコードポイントへ入り、他の対 `כ`／`ך`、
  `נ`／`ן`、`פ`／`ף`、`צ`／`ץ` も同様です。出力に GSUB
  テーブルはないため、語末でどちらが出るかはフォントで
  なくテキスト中のコードポイントで決まります。
- **入る転写名がありません。** `alef`／`bet`／`gimel`／
  `dalet`／`he`／`vav`／`zayin`／`het`／`tet`／`yod`／
  `kaf`／`lamed`／`mem`／`nun`／`samekh`／`ayin`／`pe`／
  `tsadi`／`qof`／`resh`／`shin`／`tav`、`kaf-final`／
  `mem-final`／`nun-final`／`pe-final`／`tsadi-final` と
  `kaffinal`／`memfinal`／`nunfinal`／`pefinal`／
  `tsadifinal`／`finalkaf`／`finalmem`、`uni05D0`／
  `uni05D1`／`u05D0`／`uni05DA`／`uni05DD` は警告なしで
  生成されても cmap に入りません。バインドされるのは
  字面だけで、`א` U+05D0、`ב` U+05D1、`ה` U+05D4、
  `ל` U+05DC、`מ` U+05DE、`ם` U+05DD、`ן` U+05DF です
  （cmap は Format 4／12 とも）。post 名は `uni05D0` 等に
  なりますが、`glyph("uni05D0")` と字面 `א` の両宣言は
  post 名衝突で `TH050` です。死に名前 `alef` は字面 `א`
  の隣で共存し、接尾辞付き字面 `א.alt`／`ב.small` は
  入らず post 名 `_05D0.alt`／`_05D1.small` で、`א.alt`
  は `א` と共存します。
- **近い綴り2つは別の場所へ入ります。** `aleph` はアレフ
  記号 ℵ（U+2135）、`tau` はギリシャ小文字 τ（U+03C4）で、
  文字 `א`（U+05D0）や `ת`（U+05EA）ではありません。
  `beth`／`gimmel`／`daleth`／`heh`／`waw`／`zain`／
  `cheth`／`teth`／`yodh`／`kaph`／`lamedh`／`samech`／
  `ain`／`phe`／`tzadi`／`kof`／`sin` と `alef-hb`／
  `alefhebrew`／`hebrew-alef` は入りません。同じ字面の
  二重宣言は `TH050` です。
- ブロックの残りも字面で入ります。語末形5つを含む全27文字、
  ニクード U+05B0〜U+05BD の14件、約物（`־`／`׃`／`׀`／
  `׆`／`׳`／`״`）、表示形 U+FB20〜U+FB4F の標本44件は
  全て `uni05xx`／`uniFBxx` の post 名で入ります。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 は、ヘブライ `א` 単独でどちらも
  0、`space` 単独で範囲ビット 0x1 とコードページ0、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001 です。
  範囲ビットは `space` 由来で、ヘブライのコードページ
  ビットは立ちません。
- **`metrics` 省略は非対称な `ב` だけずれます。** 全省略
  でも生成され、対称な送り幅は再現されますが、`ב`
  （lsb／rsb 200／250）は1150から1100へ落ちます。送り幅
  4096は `TH202`、650は `TH201`＋`TH202` でどちらも
  生成されます。
- **`Baseline` は `ן` で止まります。** `Baseline` は `א`／
  `ב`／`ה`／`ל`／`מ`／`ם` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可）、縦棒が y = 0 に
  辺を持たず −650 まで通過する `ן` では `TH004` です。
  `CapHeight` は上端1750が `head.yMax` になる `ל` だけ
  受け付け（`Contour[0].Extremes.Top` の代替可）、上端
  1400の他は `TH004` です。それでも `OS/2` の
  `sCapHeight` は0のままです。`XHeight` と `Descender` は
  7種全て `TH004` です（`Descender` は −650 の `ן` でも）。
  `HorizontalBar.Middle` は7種とも不可で、`א`／`ב`／`ל`
  は `TH004`、`ה`／`מ`／`ם`／`ן` は `TH068` です。
  `VerticalPair.Leftmost` は `ב`／`ה`／`ל`／`מ`／`ם`／
  `ן` で受け付けられ、`א` は `TH004` です。ただし `ה`
  では `Contour[0].Extremes.Left` の代替にすると分離した
  左脚が未拘束（`TH002`）になるため、扱いを揃えるなら
  全輪郭を `Extremes` の Left／Bottom／Top で拘束して
  ください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでの右横書きの組版・語末形の
  選択・ニクードの配置・フォールバックと、ラスタライザ
  での描画は未検証です。

### アラビア文字（`ا`／`ب`／`لا`）で詰まる

実例は [`../examples/arabic-letters.tsharp`](../examples/arabic-letters.tsharp)
（字面の `ا`／`ب`／`س`／`ع`／`ل`／`م`／`ه`。輪郭は
[`../examples/outline-arabic.json`](../examples/outline-arabic.json)）で、
次を実測しています。

- **結合形は選ばれません。** 7文字は `ا` U+0627、`ب`
  U+0628、`س` U+0633、`ع` U+0639、`ل` U+0644、`م`
  U+0645、`ه` U+0647 へ入るだけで、出力に GSUB テーブルは
  ないため語頭・語中・語末形の選択はこのフォントでは
  行われません。表示形は別コードポイントで、7文字の
  独立形・語末形・語頭形・語中形とラーム・アリフ合字形
  U+FEFB／U+FEFC の28件は字面で宣言すれば `uniFExx` の
  post 名で入りますが、通常の文字へ畳み込まれません。
  2文字の字面名 `لا` も入らず、post 名 `_0644_0627` の
  死にグリフとして `ل` と `ا` の隣に共存します。合字は
  2文字を名前に書いても作れません。
- **入る転写名がありません。** `alef`／`beh`／`seen`／
  `ain`／`lam`／`meem`／`heh`／`teh`／`jeem`／`dal`／
  `reh`／`kaf`／`noon`／`waw`／`yeh`、`-ar` 接尾辞形
  （`alef-ar`／`beh-ar` 等）、結合形名 `beh.init`／
  `beh.medi`／`beh.fina`／`beh.isol`／`alef.fina`／
  `beh-ar.init`／`beh-ar.medi`、`lam-alef`／`lam_alef`／
  `lamalef`、`afii57409`／`afii57410`／`uni0627`／
  `uni0628`／`u0627`／`uni0644`／`alefarabic`／
  `arabicalef` は警告なしで生成されても cmap に
  入りません。バインドされるのは字面だけです（cmap は
  Format 4／12 とも）。post 名は `uni0627` 等になります
  が、`glyph("uni0627")` と字面 `ا` の両宣言は post 名
  衝突で `TH050` です。死に名前 `beh` は字面 `ب` の隣で
  共存し、接尾辞付き字面 `ب.init`／`ب.medi`／`ا.fina`
  は入らず post 名 `_0628.init`／`_0628.medi`／
  `_0627.fina` で、`ب.init` は `ب` と共存します。同じ
  字面の二重宣言は `TH050` です。
- ブロックの残りも字面で入ります。U+0621〜U+064A の
  42件（タトウィール U+0640 を含む）、ハラカート
  U+064B〜U+0652、数字2系統 U+0660〜U+0669 と
  U+06F0〜U+06F9、約物・記号（U+060C／U+061B／U+061F／
  U+066A〜U+066C／U+06DD／U+06DE／U+06E9／U+FDF2／
  U+FDFD）、ペルシア語・ウルドゥー語の拡張文字（`پ`／
  `چ`／`گ`／`ڧ`／`ڭ`／`ڨ`／`ٹ`／`ڈ`／`ڑ`／`ے`／
  `ھ`）は全て `uni06xx`／`uniFDxx` の post 名で
  入ります。結合制御 U+200C／U+200D も字面だけが入り、
  `zwnj`／`zwj`／`zerowidthnonjoiner` は入りません。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 は、アラビア `ا` 単独でどちらも
  0、`space` 単独で範囲ビット 0x1 とコードページ0、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001 です。
  範囲ビットは `space` 由来で、アラビアのコードページ
  ビットは立ちません。
- **`metrics` 省略は非対称な `ل` だけずれます。** 全省略
  でも生成され、対称な送り幅は再現されますが、`ل`
  （lsb／rsb 200／250）は1150から1100へ落ちます。送り幅
  4096は `TH202`、650は `TH201`＋`TH202` でどちらも
  生成されます。
- **`Baseline` は `ع`／`م` で止まります。** `Baseline` は
  `ا`／`ب`／`س`／`ل`／`ه` で受け付けられ（5種とも
  `Contour[0].Extremes.Bottom` の代替可。点がベース
  ライン下にある `ب` でも鉢の底に y = 0 の辺があるため
  可）、y = 0 に辺を持たず通過する `ع`／`م` では
  `TH004` です。`CapHeight` は上端1750が `head.yMax` に
  なる `ا` だけ受け付け（`Contour[0].Extremes.Top` の
  代替可）、上端1500の `ل` を含む他は `TH004` です。
  それでも `OS/2` の `sCapHeight` は0のままです。
  `XHeight` と `Descender` は7種全て `TH004` です
  （`Descender` は −650 の `ع`／`م` でも）。
  `HorizontalBar.Middle` は `س` だけ受け付けられ
  （`Contour[0].Extremes.Bottom` の代替可）、`ا`／`ب`／
  `م`／`ه` は `TH068`、`ع`／`ل` は `TH004` です。
  `VerticalPair.Leftmost` は `م`（`TH068`）以外で
  受け付けられますが、`ع` では
  `Contour[0].Extremes.Left` の代替にすると上の鉤が
  未拘束（`TH002`）になるため、扱いを揃えるなら全輪郭を
  `Extremes` の Left／Bottom／Top で拘束してください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでの右横書きの組版・結合形の
  選択・ラーム・アリフ合字の形成・ハラカートの配置・
  タトウィールの伸長・フォールバックと、ラスタライザ
  での描画は未検証です。

### デーヴァナーガリー文字（`क`／`क्`／`क्ष`）で詰まる

実例は [`../examples/devanagari-letters.tsharp`](../examples/devanagari-letters.tsharp)
（字面の `अ`／`क`／`ग`／`त`／`न`／`म`／`र`。輪郭は
[`../examples/outline-devanagari.json`](../examples/outline-devanagari.json)）で、
次を実測しています。

- **半形・結合字は作られません。** 7文字は `अ`
  U+0905、`क` U+0915、`ग` U+0917、`त` U+0924、`न`
  U+0928、`म` U+092E、`र` U+0930 へ入るだけで、出力に
  GSUB／GPOS／GDEF テーブルはないため半形・結合字
  合字・レーフ／ラカール・イー・マトラの並べ替え・
  ヌクタ合成はこのフォントでは行われません。文字列を
  グリフ名に書いても入らず、`का`／`कि`／`की`／`कु`／
  `के`／`कै`／`को`／`कं`／`कः`／`क़` と `क`＋
  ヴィラーマ＋ZWJ／ZWNJ は post 名 `_0915_093E`／
  `_0915_093F` 等／`_0915_093C`／`_0915_094D_200D`／
  `_0915_094D_200C` の死にグリフで、`क्`／`क्ष`／
  `त्र`／`ज्ञ`／`क्र`／`र्क` も同様です。部品は別々に
  入ります。`क्` を `क` とヴィラーマ `्` の隣に宣言
  すると `क्` は死んだまま共存し、`क` と `्` が
  U+0915 と U+094D へ入ります。
- **入る転写名がありません。** `a-deva`／`ka-deva`／
  `ga-deva`／`ta-deva`／`na-deva`／`ma-deva`／
  `ra-deva`、ハイフンなしの `adeva`／`kadeva`／
  `gadeva`／`tadeva`／`nadeva`／`madeva`／`radeva`、
  裸の `ka`／`ga`／`ta`／`na`／`ma`／`ra`、
  `devanagari`／`devanagariletterka`／`letterka`／
  `devanagari-ka`／`ka-devanagari`、半形・結合字名
  `ka.half`／`kadeva.half`／`ka-deva.half`／`halfka`／
  `ksha`／`kshadeva`／`kSha`／`jnya`／`tra`／`gya`／
  `dya`／`rka`／`reph`／`rakar`／`halant`／`virama`、
  マトラ・記号名 `aa-matra`／`aamatra`／`matraaa`／
  `i-matra`／`u-matra`／`virama-deva`／`nukta`／
  `anusvara`／`candrabindu`／`visarga`／`danda`／
  `doubledanda`／`om`／`aum`、数字名 `zero-deva`／
  `one-deva`／`zerodeva`／`onedeva`／
  `devanagaridigitone`／`digitone`、`uni0905`／
  `uni0915`／`u0905`／`u0915`／`uni092E`／`uni0930`
  は警告なしで生成されても cmap に入りません。
  バインドされるのは字面だけです（cmap は Format
  4／12 とも）。post 名は `uni0905` 等になりますが、
  `glyph("uni0915")` と字面 `क` の両宣言は post 名
  衝突で `TH050` です。死に名前 `kadeva` は字面 `क`
  の隣で共存し、接尾辞付き字面 `क.half`／`क.alt`／
  `अ.alt` は入らず post 名 `_0915.half`／
  `_0915.alt`／`_0905.alt` で、`क.half` は `क` と
  共存します。同じ字面の二重宣言は `TH050` です。
- ブロックの残りも字面で入ります。独立母音
  U+0904〜U+0914 の17件、子音 U+0915〜U+0939 の
  37件、従属母音記号とヴィラーマ U+093E〜U+094D の
  16件、記号 U+0900〜U+0903・ヌクタ U+093C・
  アヴァグラハ U+093D・オーム U+0950・アクセント
  記号 U+0951〜U+0954、ダンダ U+0964／U+0965 と
  数字 U+0966〜U+096F、ヌクタ付き合成済み文字
  U+0958〜U+0961 の10件、追加母音 U+0972〜U+0977、
  Devanagari Extended の記号（U+A8E0／U+A8F1／
  U+A8F2／U+A8FE／U+A8FF）は全て `uni09xx`／
  `uniA8xx` の post 名で入ります。マトラ・記号に
  送り幅0は自動では付きません。`ा`／`ि`／`ं`／`्`
  を `metrics` なしで幅800・lsb 150 の輪郭で宣言
  すると全て送り幅1100になりますので、送り幅0は
  `metrics` に明示してください。Devanagari
  Extended-A（U+11B00／U+11B09／U+11B5F）は cmap
  Format 12 のみに `u11Bxx` で入り、
  `ulUnicodeRange` は第2語に 0x2000000 が立ちます。
  結合制御 U+200C／U+200D も字面だけが入り、
  `zwnj`／`zwj` は入りません。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 は、デーヴァナーガリー `क`
  単独でどちらも0、`space` 単独で範囲ビット 0x1 と
  コードページ0、ラテン `A` 単独で 0x1 とコード
  ページ 0x20000001 です。範囲ビットは `space`
  由来で、デーヴァナーガリーのコードページビットは
  立ちません。
- **`metrics` 省略は非対称な `र` だけずれます。**
  全省略でも生成され、対称な送り幅は再現されますが、
  `र`（lsb／rsb 200／250）は1200から1150へ
  落ちます。送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成されます。
- **`Baseline` は `ग` で止まります。** `Baseline` は
  `अ`／`क`／`त`／`न`／`म`／`र` で受け付けられ
  （6種とも `Contour[0].Extremes.Bottom` の代替可。
  左部が y = 300 止まりの `क` でも右縦棒が y = 0 に
  届くため可、中央が −500 まで下りる `म` でも両側の
  縦棒が y = 0 で終わるため可）、下端350で吊り下がる
  `ग` では `TH004` です。`CapHeight` は上端1750が
  `head.yMax` になる `अ` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、頭線の上端
  1600の他は `TH004` です。それでも `OS/2` の
  `sCapHeight` は0のままです。`XHeight` と
  `Descender` は7種全て `TH004` です（`Descender`
  は −500 の `म` でも）。`HorizontalBar.Middle` は
  `क`／`म`／`र` で受け付けられ
  （`Contour[0].Extremes.Bottom` の代替可）、`अ`／
  `ग` は `TH068`、`त`／`न` は `TH004` です（歯が
  基部バーの上にあり頭線バーが分離している `न`
  でも）。`VerticalPair.Leftmost` は7種全てで
  受け付けられ、`Contour[0].Extremes.Left` の代替に
  もなります。扱いを揃えるなら全輪郭を `Extremes`
  の Left／Bottom／Top で拘束してください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでの半形・結合字の形成・
  レーフ／ラカールの配置・イー・マトラの並べ替え・
  ヌクタ合成・頭線の接続・フォールバックと、
  ラスタライザでの描画は未検証です。

### タイ文字（`ก`／`เก`／`กำ`）で詰まる

実例は [`../examples/thai-letters.tsharp`](../examples/thai-letters.tsharp)
（字面の `ก`／`ข`／`ค`／`ง`／`จ`／`น`／`ม`。輪郭は
[`../examples/outline-thai.json`](../examples/outline-thai.json)）で、
次を実測しています。

- **上下記号・声調記号の配置は行われません。** 7文字は
  `ก` U+0E01、`ข` U+0E02、`ค` U+0E04、`ง` U+0E07、`จ`
  U+0E08、`น` U+0E19、`ม` U+0E21 へ入るだけで、出力に
  GSUB／GPOS／GDEF テーブルはないため上下の母音記号や
  声調記号の配置・重ね置き・子音結合の置換・
  タントゥカートの無音化・サラ・アムの分解／合成は
  このフォントでは行われません。文字列をグリフ名に
  書いても入らず、`กา`／`กิ`／`กี`／`กุ`、前置母音の
  `เก`／`แก`／`โก`／`ไก`、`กำ` と分解形 `กํา`、
  `ก่`／`ก๊`／`ก์`／`กฺ` は post 名 `_0E01_0E32`／
  `_0E01_0E34` 等／`_0E40_0E01` 等／`_0E01_0E33`／
  `_0E01_0E4D_0E32`／`_0E01_0E48`／`_0E01_0E4A`／
  `_0E01_0E4C`／`_0E01_0E3A` の死にグリフで、子音結合
  `กร`／`กว`／`กล`／`ทร`／`อย`／`รร`／`กระ` も
  同様です。部品は別々に入ります。`กา` を `ก` と `า`、
  `เก` を `เ` と `ก`、`กำ` を `ก` と `ำ`、`กํา` を `ก` と
  `ํ` と `า` の隣に宣言すると文字列名は死んだまま
  共存し、部品がそれぞれのコードポイントへ入ります。
- **入る転写名がありません。** `ko-thai`／`kho-thai`／
  `ngo-thai`／`cho-thai`／`no-thai`／`mo-thai`、
  `ko-kai`／`kho-khai`／`kho-khwai`／`ngo-ngu`／
  `cho-chan`／`no-nu`／`mo-ma`、`koKai`／`khoKhai`／
  `khoKhwai`／`ngoNgu`／`choChan`／`noNu`／`moMa`、
  連結形 `kokai`／`khokhai`／`khokhwai`／`ngongu`／
  `chochan`／`nonu`／`moma`、`kothai`／`khothai`／
  `ngothai`／`chothai`／`nothai`／`mothai`、
  `kokai-thai`／`thaikokai`、裸の `ko`／`kho`／`ngo`／
  `cho`／`no`／`mo`、`thai`／`thailetterkokai`／
  `letterkokai`／`thai-kokai`／`thai-ko-kai`、母音・
  記号名 `saraaa`／`sara-aa`／`saraa`／`sarai`／
  `sara-i`／`saraii`／`saraam`／`sara-am`／`maiek`／
  `mai-ek`／`maitho`／`mai-tho`／`maitri`／
  `maichattawa`／`thanthakhat`／`nikhahit`／`phinthu`／
  `maihanakat`／`maitaikhu`／`sarae`／`sara-e`／
  `saraae`／`sarao`／`sara-o`／`saraaimaimuan`／
  `saraaimaimalai`／`lakkhangyao`／`yamakkan`、数字・
  記号・通貨名 `zerothai`／`one-thai`／`onethai`／
  `thaidigitone`／`digitone`／`baht`／`bahtthai`／
  `thai-baht`／`paiyannoi`／`maiyamok`／`fongman`／
  `angkhankhu`／`khomut`／`ru`／`lu`、`uni0E01`／
  `uni0E02`／`u0E01`／`u0E02`／`uni0E19`／`uni0E21` は
  警告なしで生成されても cmap に入りません。`baht` も
  入らないのでバーツ記号は字面 `฿` でしか届きません。
  バインドされるのは字面だけです（cmap は Format
  4／12 とも）。post 名は `uni0E01` 等になりますが、
  `glyph("uni0E01")` と字面 `ก` の両宣言は post 名
  衝突で `TH050` です。死に名前 `kokai` は字面 `ก` の
  隣で共存し、接尾辞付き字面 `ก.alt`／`ก.mark`／
  `ม.alt` は入らず post 名 `_0E01.alt`／`_0E01.mark`／
  `_0E21.alt` で、`ก.alt` は `ก` と共存します。同じ
  字面の二重宣言は `TH050` です。
- ブロックの残りも字面で入ります。子音 U+0E01〜U+0E2E の
  46件、パイヤンノーイとサラ・ア／マイ・ハンアーカート／
  サラ・アー／サラ・アム U+0E2F〜U+0E33 の5件、上下の
  母音記号とピントゥ U+0E34〜U+0E3A の7件、バーツ記号
  U+0E3F、前置母音とラックハンギャーオ／マイ・ヤモック
  U+0E40〜U+0E46 の7件、マイ・タイクー・声調記号・
  タントゥカート・ニッカヒット・ヤマッカン
  U+0E47〜U+0E4E の8件、フォンマンと数字と
  アンクハンカー／コームート U+0E4F〜U+0E5B の13件は
  全て `uni0Exx` の post 名で入ります（未割り当ての
  U+0E3B〜U+0E3E は含めていません）。結合記号に
  送り幅0は自動では付きません。`ิ`／`ุ`／`่`／`์` を
  `metrics` なしで幅800・lsb 150 の輪郭で宣言すると
  全て送り幅1100になり、間隔母音 `า`／`เ` も1100に
  なりますので、送り幅0は `metrics` に明示して
  ください。語境界の U+200B（ZWSP）は字面だけが入り
  （U+200C／U+200D も同様）、`zwsp`／`zwnj`／`zwj` は
  入りません。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 は、タイ `ก` 単独でどちらも0
  （バーツ記号・タイ数字単独でも0／0）、`space` 単独で
  範囲ビット 0x1 とコードページ0、ラテン `A` 単独で
  0x1 とコードページ 0x20000001 です。範囲ビットは
  `space` 由来で、タイのコードページビットは
  立ちません。
- **`metrics` 省略は非対称な `ม` だけずれます。**
  全省略でも生成され、対称な送り幅は再現されますが、
  `ม`（lsb／rsb 200／250）は1200から1150へ
  落ちます。送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成されます。
- **`Baseline` は `ค` で止まります。** `Baseline` は
  `ก`／`ข`／`ง`／`จ`／`น`／`ม` で受け付けられ
  （6種とも `Contour[0].Extremes.Bottom` の代替可。
  左部が y = 300 止まりの `ข` でも右縦棒が y = 0 に
  届くため可、中央が −500 まで下りる `น` でも両側の
  縦棒が y = 0 で終わるため可）、下端350で吊り下がる
  `ค` では `TH004` です。`CapHeight` は上端1750が
  `head.yMax` になる `ก` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1600の
  他は `TH004` です。それでも `OS/2` の `sCapHeight` は
  0のままです。`XHeight` と `Descender` は7種全て
  `TH004` です（`Descender` は −500 の `น` でも）。
  `HorizontalBar.Middle` は `ข`／`น`／`ม` で受け付け
  られ（`Contour[0].Extremes.Bottom` の代替可）、
  `ก`／`ค` は `TH068`、`ง`／`จ` は `TH004` です（歯が
  基部バーの上にあり上バーが分離している `จ` でも）。
  `VerticalPair.Leftmost` は7種全てで受け付けられ、
  `Contour[0].Extremes.Left` の代替にもなります。扱いを
  揃えるなら全輪郭を `Extremes` の Left／Bottom／Top で
  拘束してください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでの上下記号・声調記号の配置と
  重ね置き・前置母音の配置・サラ・アムの分解・
  タントゥカートの無音化・子音結合の形成・ZWSP での
  語境界・フォールバックと、ラスタライザでの描画は
  未検証です。

### ハングル音節（`가`／`가`／`ㄱㅏ`）で詰まる

実例は [`../examples/hangul-syllables.tsharp`](../examples/hangul-syllables.tsharp)
（字面の `가`／`나`／`다`／`라`／`마`／`바`／`사`。輪郭は
[`../examples/outline-hangul.json`](../examples/outline-hangul.json)）で、
次を実測しています。

- **字母合成・分解は行われません。** 7音節は `가`
  U+AC00、`나` U+B098、`다` U+B2E4、`라` U+B77C、`마`
  U+B9C8、`바` U+BC14、`사` U+C0AC へ入るだけで、出力に
  GSUB／GPOS／GDEF テーブルはないため初声＋中声
  （＋終声）の合成・音節の分解・互換字母の置換・
  声調記号の配置はこのフォントでは行われません。
  文字列をグリフ名に書いても入らず、分解形 `가`
  （U+1100 U+1161）／`한`（U+1112 U+1161 U+11AB）、
  互換字母の綴り `ㄱㅏ`（U+3131 U+314F）、音節＋終声の
  `각`（U+AC00 U+11A8）、2音節の `한글`／`가나` は
  post 名 `_1100_1161`／`_1112_1161_11AB`／
  `_3131_314F`／`_AC00_11A8`／`_D55C_AE00`／
  `_AC00_B098` の死にグリフです。部品は別々に
  入ります。`가` を `ᄀ` と `ᅡ` と `가`、`한` を `ᄒ` と
  `ᅡ` と `ᆫ` と `한`、`ㄱㅏ` を `ㄱ` と `ㅏ` と `가` の隣に
  宣言すると文字列名は死んだまま共存し、部品が
  それぞれのコードポイントへ入ります。合成済み音節と
  分解形は別宣言で、どちらも他方へ正規化されません。
  送り幅1200は全角（＝UPEM 2048）ではありませんが
  強制されず、`사` を送り幅2048・rsb 1098 にすると
  警告なし、送り幅だけ2048で rsb 250 を残すと
  `TH202` です。
- **入る転写名がありません。** ローマ字表記 `ga`／`na`／
  `da`／`ra`／`ma`／`ba`／`sa`、`hangulga`／
  `ga-hangul`／`hangul-ga`／`syllablega`／
  `hangulsyllablega`／`gahangul`／
  `ga-hangul-syllable`／`hangul-syllable-ga`、`hangul`／
  `syllable`／`hangeul`／`hanguljamo`／`jamo`／
  `choseong`／`jungseong`／`jongseong`／`batchim`、
  字母名 `kiyeok`／`nieun`／`tikeut`／`rieul`／
  `mieum`／`pieup`／`sios`／`giyeok`／`giyeog`、
  `choseongkiyeok`／`jungseonga`／`jongseongkiyeok`／
  `hangulkiyeok`／`hangulletterkiyeok`／
  `letterkiyeok`／`kiyeokhangul`／`kiyeok-a`／
  `a-hangul`／`hangula`、フィラー・声調記号名
  `filler`／`choseongfiller`／`jungseongfiller`／
  `hangulfiller`／`hangulsingledottonemark`／
  `singledottonemark`／`doubledottonemark`／
  `tonemark`、ウォン記号名 `won`／`Won`／`wonsign`／
  `won-sign`／`wonhangul`／`hangulwon`／`koreanwon`／
  `won-kr`／`krw`／`KRW`、`uniAC00`／`uAC00`／
  `uniB098`／`uB098`／`uni1100`／`uni3131` は警告なしで
  生成されても cmap に入りません。`won` も入らない
  のでウォン記号は字面 `₩`（U+20A9）でしか届きません
  （全角 `￦` U+FFE6 も字面で入ります）。バインド
  されるのは字面だけです（cmap は Format 4／12 とも）。
  post 名は `uniAC00` 等になりますが、
  `glyph("uniAC00")` と字面 `가` の両宣言は post 名
  衝突で `TH050` です。死に名前 `ga` は字面 `가` の
  隣で共存し、接尾辞付き字面 `가.alt`／`가.mark`／
  `사.alt` は入らず post 名 `_AC00.alt`／
  `_AC00.mark`／`_C0AC.alt` で、`가.alt` は `가` と
  共存します。同じ字面の二重宣言は `TH050` です。
- ブロックの残りも字面で入ります。音節
  U+AC00〜U+D7A3 の全11172件（空輪郭で一括宣言）、
  字母 U+1100〜U+11FF の256件（フィラー U+115F／
  U+1160 含む）、互換字母 U+3131〜U+318E の94件、
  字母拡張A U+A960〜U+A97C の29件、字母拡張B
  U+D7B0〜U+D7C6 と U+D7CB〜U+D7FB の72件、半角字母
  U+FFA0〜U+FFBE・U+FFC2〜U+FFC7・U+FFCA〜U+FFCF・
  U+FFD2〜U+FFD7・U+FFDA〜U+FFDC の52件（半角
  フィラー U+FFA0 含む）、声調記号 U+302E／U+302F は
  全て `uniXXXX` の post 名で入ります（未割り当ては
  含めていません）。字母に送り幅は自動では付き
  ません。`ᄀ`／`ᅡ`／`ᆨ`／`ㄱ`／`ㅏ` を `metrics`
  なしで幅800・lsb 150 の輪郭で宣言すると全て
  送り幅1100になりますので、送り幅0も全角も
  `metrics` に明示してください。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 は、`가` 単独でどちらも0
  （`힣`・`ㄱ`・`ᄀ`・`ᅡ`・`ᆨ`・`₩`・`￦`・半角字母・
  拡張A／B字母単独でも0／0）、`space` 単独で範囲
  ビット 0x1 とコードページ0、ラテン `A` 単独で 0x1 と
  コードページ 0x20000001 です。範囲ビットは `space`
  由来で、韓国語のコードページビットは立ちません。
- **`metrics` 省略は非対称な `사` だけずれます。**
  全省略でも生成され、対称な送り幅は再現されますが、
  `사`（lsb／rsb 200／250）は1200から1150へ
  落ちます。送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成されます。
- **`Baseline` は `다` で止まります。** `Baseline` は
  `가`／`나`／`라`／`마`／`바`／`사` で受け付けられ
  （6種とも `Contour[0].Extremes.Bottom` の代替可。
  左部が y = 300 止まりの `나` でも右縦棒が y = 0 に
  届くため可、中央が −500 まで下りる `바` でも両側の
  縦棒が y = 0 で終わるため可）、下端350で吊り下がる
  `다` では `TH004` です。`CapHeight` は上端1750が
  `head.yMax` になる `가` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1600の
  他は `TH004` です。それでも `OS/2` の `sCapHeight` は
  0のままです。`XHeight` と `Descender` は7種全て
  `TH004` です（`Descender` は −500 の `바` でも）。
  `HorizontalBar.Middle` は `나`／`바`／`사` で受け付け
  られ（`Contour[0].Extremes.Bottom` の代替可）、
  `가`／`다` は `TH068`、`라`／`마` は `TH004` です
  （歯が基部バーの上にあり上バーが分離している `마`
  でも）。`VerticalPair.Leftmost` は7種全てで受け付け
  られ、`Contour[0].Extremes.Left` の代替にもなります。
  扱いを揃えるなら全輪郭を `Extremes` の
  Left／Bottom／Top で拘束してください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでの字母合成・分解・
  NFC／NFD 正規化・互換字母の扱い・フィラー挿入・
  声調記号の配置・フォールバックと、ラスタライザでの
  描画（縦書き含む）は未検証です。

### ジョージア文字（`ა`／`Ა`／`Ⴀ`）で詰まる

実例は [`../examples/georgian-letters.tsharp`](../examples/georgian-letters.tsharp)
（字面の `ა`／`ბ`／`გ`／`დ`／`ე`／`ვ`／`ზ`。輪郭は
[`../examples/outline-georgian.json`](../examples/outline-georgian.json)）で、
次を実測しています。

- **大文字・書体間の変換は行われません。** 7文字は
  `ა` U+10D0 から `ზ` U+10D6 まで各自のコード
  ポイントへ入るだけで、出力に GSUB／GPOS／GDEF
  テーブルはないためムヘドルリからムタヴルリ大文字
  `Ა`（U+1C90）・アソムタヴルリ `Ⴀ`（U+10A0）・
  ヌスフリ `ⴀ`（U+2D00）への変換、スモールキャップ
  置換、結合記号の配置はこのフォントでは行われ
  ません。他の書体は別々に入り、`ა`／`Ა`／`Ⴀ`／
  `ⴀ` を並べて宣言すると U+10D0／U+1C90／U+10A0／
  U+2D00 へそれぞれ入ります。文字列をグリフ名に
  書いても入らず、`ააბ`／`აბგ`、結合ダイアレシス
  付き `ა̈`（U+10D0 U+0308）、`Აა`
  （U+1C90 U+10D0）、`Ⴀⴀ`（U+10A0 U+2D00）は post 名
  `_10D0_10D0_10D1`／`_10D0_10D1_10D2`／
  `_10D0_0308`／`_1C90_10D0`／`_10A0_2D00` の死に
  グリフです。部品は別々に入ります。`ააბ` を `ა` と
  `ბ`、`Აა` を `Ა` と `ა`、`Ⴀⴀ` を `Ⴀ` と `ⴀ`、
  ダイアレシス付き文字列を `ა` の隣に宣言すると
  文字列名は死んだまま共存し、部品がそれぞれの
  コードポイントへ入ります。
- **入る転写名がありません。** 文字名 `an`／`ban`／
  `gan`／`don`／`en`／`vin`／`zen`／`tan`／`in`／
  `kan`／`las`／`man`／`nar`／`on`／`par`／`zhar`／
  `rae`／`san`／`tar`／`un`／`phar`／`khar`／
  `ghan`／`qar`／`shin`／`chin`／`can`／`jil`／
  `cil`／`char`／`xan`／`jhan`／`hae`／`he`／`hie`／
  `we`／`har`／`hoe`／`fi`／`yn`／`elifi`／`ain`／
  `aen`（`fi` も入らず fi 合字へも届きません）、
  書体名 `georgianan`／`an-georgian`／
  `georgian-an`／`angeorgian`／`georgian`／
  `mkhedruli`／`mtavruli`／`asomtavruli`／
  `nuskhuri`／`anmkhedruli`／`mkhedrulian`／
  `capitalan`／`an.capital`／`An`／`AN`／`Ban`／
  `a-georgian`／`georgian-a`／`letteran`／
  `anletter`、ラリ記号名 `lari`／`Lari`／
  `larisign`／`lari-sign`／`gel`／`GEL`／
  `georgianlari`、`uni10D0`／`u10D0`／`uni1C90`／
  `uni10A0`／`uni2D00`／`uni20BE` は警告なしで
  生成されても cmap に入りません。`lari` も入らない
  のでラリ記号は字面 `₾`（U+20BE）でしか届き
  ません。バインドされるのは字面だけです（cmap は
  Format 4／12 とも）。post 名は `uni10D0` 等に
  なりますが、`glyph("uni10D0")` と字面 `ა` の
  両宣言は post 名衝突で `TH050` です。死に名前
  `an` は字面 `ა` の隣で共存し、接尾辞付き字面
  `ა.alt`／`ა.capital`／`ა.sc`／`ა.smcp` は入らず
  post 名 `_10D0.alt`／`_10D0.capital`／`_10D0.sc`／
  `_10D0.smcp` です。同じ字面の二重宣言は `TH050`
  です。
- ブロックの残りも字面で入ります。アソムタヴルリ
  U+10A0〜U+10C5 と U+10C7・U+10CD の40件、
  ムヘドルリ U+10D0〜U+10FA と段落区切り U+10FB・
  修飾文字 U+10FC・U+10FD〜U+10FF の48件、
  ムタヴルリ U+1C90〜U+1CBA と U+1CBD〜U+1CBF の
  46件、ヌスフリ U+2D00〜U+2D25 と U+2D27・
  U+2D2D の40件、ラリ記号 U+20BE は全て
  `uniXXXX` の post 名で入ります（未割り当ては
  含めていません）。送り幅は自動では付きません。
  `ჼ`（U+10FC）／`჻`（U+10FB）／`ა`／`Ა`／`Ⴀ`／
  `ⴀ` を `metrics` なしで幅800・lsb 150 の輪郭で
  宣言すると全て送り幅1100になりますので、修飾
  文字の送り幅0等は `metrics` に明示してください。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 は、`ა` 単独でどちらも0
  （`Ა`・`Ⴀ`・`ⴀ`・`₾`・`ჼ`・`჻` 単独でも0／0）、
  `space` 単独で範囲ビット 0x1 とコードページ0、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001
  です。範囲ビットは `space` 由来で、ジョージア
  文字のコードページビットは立ちません。
- **`metrics` 省略は非対称な `ზ` だけずれます。**
  全省略でも生成され、対称な送り幅は再現されます
  が、`ზ`（lsb／rsb 200／250）は1200から1150へ
  落ちます。送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成されます。
- **`Baseline` は `გ` で止まります。** `Baseline` は
  `ა`／`ბ`／`დ`／`ე`／`ვ`／`ზ` で受け付けられ
  （6種とも `Contour[0].Extremes.Bottom` の代替可。
  左部が y = 300 止まりの `ბ` でも右縦棒が y = 0 に
  届くため可、中央が −500 まで下りる `ვ` でも両側
  の縦棒が y = 0 で終わるため可）、下端350で
  吊り下がる `გ` では `TH004` です。`CapHeight` は
  上端1750が `head.yMax` になる `ა` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1600
  の他は `TH004` です。それでも `OS/2` の
  `sCapHeight` は0のままです。`XHeight` と
  `Descender` は7種全て `TH004` です（`Descender`
  は −500 の `ვ` でも）。`HorizontalBar.Middle` は
  `ბ`／`ვ`／`ზ` で受け付けられ
  （`Contour[0].Extremes.Bottom` の代替可）、
  `ა`／`გ` は `TH068`、`დ`／`ე` は `TH004` です
  （歯が基部バーの上にあり上バーが分離している
  `ე` でも）。`VerticalPair.Leftmost` は7種全てで
  受け付けられ、`Contour[0].Extremes.Left` の代替
  にもなります。扱いを揃えるなら全輪郭を
  `Extremes` の Left／Bottom／Top で拘束して
  ください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでの大文字・小文字変換・
  スモールキャップ置換・結合記号の配置・
  フォールバックと、ラスタライザでの描画（縦書き
  含む）は未検証です。

### アルメニア文字（`ա`／`Ա`／`և`）で詰まる

実例は [`../examples/armenian-letters.tsharp`](../examples/armenian-letters.tsharp)
（字面の `ա`／`բ`／`գ`／`դ`／`ե`／`զ`／`է`。輪郭は
[`../examples/outline-armenian.json`](../examples/outline-armenian.json)）で、
次を実測しています。

- **大文字変換・合字置換は行われません。** 7文字は
  `ա` U+0561 から `է` U+0567 まで各自のコード
  ポイントへ入るだけで、出力に GSUB／GPOS／GDEF
  テーブルはないため `ա` から大文字 `Ա`（U+0531）
  への変換、`ե`＋`ւ`（U+0565 U+0582）から合字
  `և`（U+0587）への置換、スモールキャップ置換、
  結合記号の配置はこのフォントでは行われません。
  他の形は別々に入り、`ա`／`Ա`／`և`／`֏` を並べて
  宣言すると U+0561／U+0531／U+0587／U+058F へ
  それぞれ入ります。文字列をグリフ名に書いても
  入らず、`աաբ`／`աբգ`／`եւ`（U+0565 U+0582）／
  `Աա`（U+0531 U+0561）／結合ダイアレシス付き
  `ա̈`（U+0561 U+0308）は post 名
  `_0561_0561_0562`／`_0561_0562_0563`／`_0565_0582`／
  `_0531_0561`／`_0561_0308` の死にグリフです。
  部品は別々に入ります。`եւ` を `ե` と `ւ`、
  ダイアレシス付き文字列を `ա` の隣に宣言すると
  文字列名は死んだまま共存し、部品がそれぞれの
  コードポイントへ入ります。
- **入る転写名がありません。** 文字名 `ayb`／`ben`／
  `gim`／`da`／`ech`／`za`／`eh`／`et`／`to`／
  `zhe`／`ini`／`liwn`／`xeh`／`ca`／`ken`／`ho`／
  `ja`／`ghad`／`cheh`／`men`／`yi`／`now`／`sha`／
  `vo`／`cha`／`peh`／`jheh`／`ra`／`seh`／`vew`／
  `tiwn`／`reh`／`co`／`yiwn`／`piwr`／`keh`／`oh`／
  `feh`、書体・大小名 `Ayb`／`Ben`／`AYB`／
  `ayb-armenian`／`armenian-ayb`／`armenianayb`／
  `armenian`／`aybarmenian`／`capitalayb`／
  `ayb.capital`／`a-armenian`／`armenian-a`／
  `letterayb`／`aybletter`／`smallayb`／`ayb.small`、
  合字・ドラム名 `echyiwn`／`ech-yiwn`／`ech_yiwn`／
  `ev`／`dram`／`Dram`／`dramsign`／`dram-sign`／
  `amd`／`AMD`／`armeniandram`／`mennow`／`menech`／
  `menini`／`vewnow`／`menxeh`、`uni0561`／`u0561`／
  `uni0531`／`uni0587`／`uni058F`／`uniFB13` は
  警告なしで生成されても cmap に入りません。
  `dram` も `ev` も入らないのでドラム記号は字面
  `֏`（U+058F）、合字は字面 `և`（U+0587）でしか
  届きません。バインドされるのは字面だけです
  （cmap は Format 4／12 とも）。post 名は
  `uni0561` 等になりますが、`glyph("uni0561")` と
  字面 `ա` の両宣言は post 名衝突で `TH050` です。
  死に名前 `ayb` は字面 `ա` の隣で共存し、接尾辞
  付き字面 `ա.alt`／`ա.capital`／`ա.sc`／`ա.smcp`
  は入らず post 名 `_0561.alt`／`_0561.capital`／
  `_0561.sc`／`_0561.smcp` です。同じ字面の二重
  宣言は `TH050` です。
- ブロックの残りも字面で入ります。大文字
  U+0531〜U+0556 の38件、修飾文字・約物
  U+0559〜U+055F の7件、転倒 ayb・小文字・合字等
  U+0560〜U+0588 の41件、句点 U+0589・ハイフン
  U+058A・永遠記号 U+058D／U+058E・ドラム記号
  U+058F の5件、提示形合字 U+FB13〜U+FB17 の5件は
  全て `uniXXXX` の post 名で入ります（未割り当ては
  含めていません）。送り幅は自動では付きません。
  `ՙ`（U+0559）／`ա`／`Ա`／`և`／`֏`／`ե` を
  `metrics` なしで幅800・lsb 150 の輪郭で宣言
  すると全て送り幅1100になりますので、修飾文字の
  送り幅0等は `metrics` に明示してください。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 は、`ա` 単独でどちらも0
  （`Ա`・`և`・`֏`・`ՙ` 単独でも0／0）、`space`
  単独で範囲ビット 0x1 とコードページ0、ラテン
  `A` 単独で 0x1 とコードページ 0x20000001 です。
  範囲ビットは `space` 由来で、アルメニア文字の
  コードページビットは立ちません。
- **`metrics` 省略は非対称な `է` だけずれます。**
  全省略でも生成され、対称な送り幅は再現されます
  が、`է`（lsb／rsb 200／300）は1200から1100へ
  落ちます。送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成されます。
- **`Baseline` は `գ` で止まります。** `Baseline` は
  `ա`／`բ`／`դ`／`ե`／`զ`／`է` で受け付けられ
  （6種とも `Contour[0].Extremes.Bottom` の代替可。
  左部が y = 300 止まりの `բ` でも右縦棒が y = 0 に
  届くため可、中央が −450 まで下りる `զ` でも両側
  の縦棒が y = 0 で終わるため可）、下端400で
  吊り下がる `գ` では `TH004` です。`CapHeight` は
  上端1700が `head.yMax` になる `ա` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1550
  の他は `TH004` です。それでも `OS/2` の
  `sCapHeight` は0のままです。`XHeight` と
  `Descender` は7種全て `TH004` です（`Descender`
  は −450 の `զ` でも）。`HorizontalBar.Middle` は
  `բ`／`զ`／`է` で受け付けられ
  （`Contour[0].Extremes.Bottom` の代替可）、
  `ա`／`գ` は `TH068`、`դ`／`ե` は `TH004` です
  （歯が基部バーの上にあり上バーが分離している
  `ե` でも）。`VerticalPair.Leftmost` は7種全てで
  受け付けられ、`Contour[0].Extremes.Left` の代替
  にもなります。扱いを揃えるなら全輪郭を
  `Extremes` の Left／Bottom／Top で拘束して
  ください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでの大文字・小文字変換・
  合字置換・スモールキャップ置換・結合記号の
  配置・フォールバックと、ラスタライザでの描画
  （縦書き含む）は未検証です。

### エチオピア文字（`ሀ`／`ሇ`／`፡`）で詰まる

実例は [`../examples/ethiopic-syllables.tsharp`](../examples/ethiopic-syllables.tsharp)
（字面の `ሀ`／`ሁ`／`ሂ`／`ሃ`／`ሄ`／`ህ`／`ሆ`。輪郭は
[`../examples/outline-ethiopic.json`](../examples/outline-ethiopic.json)）で、
次を実測しています。

- **音節の合成・分解は行われません。** 7音節は
  `ሀ` U+1200 から `ሆ` U+1206 まで各自のコード
  ポイントへ入るだけで、出力に GSUB／GPOS／GDEF
  テーブルはないため部品からの音節合成、`ሀ` の
  子音・母音への分解、結合記号（重音記号 U+135F
  等）の配置、単語間隔 `፡`（U+1361）の代用はこの
  フォントでは行われません。他の形は別々に入り、
  `ሀ`／`ሇ`／`፡`／`።`／`፩` を並べて宣言すると
  U+1200／U+1207／U+1361／U+1362／U+1369 へ
  それぞれ入ります。文字列をグリフ名に書いても
  入らず、`ሀሀሁ`／`ሀሁሂ`／`ሃሄ`／結合重音記号付き
  `ሀ፟`（U+1200 U+135F）／`ሀ፡`（U+1200 U+1361）は
  post 名 `_1200_1200_1201`／`_1200_1201_1202`／
  `_1203_1204`／`_1200_135F`／`_1200_1361` の
  死にグリフです。部品は別々に入ります。`ሀሁሂ` を
  `ሀ` と `ሁ` と `ሂ`、`ሃሄ` を `ሃ` と `ሄ`、`ሀ፡` を
  `ሀ` と `፡`、重音記号付き文字列を `ሀ` の隣に宣言
  すると文字列名は死んだまま共存し、部品がそれぞれの
  コードポイントへ入ります。
- **入る転写名がありません。** 音節名 `ha`／`hu`／
  `hi`／`haa`／`hee`／`he`／`ho`／`hoa`／`hha`／
  `la`／`ma`／`sa`／`ra`／`ba`／`ta`／`na`／`ka`／
  `wa`／`za`／`ya`／`da`／`ga`／`pa`／`fa`／`va`／
  `qa`／`xa`／`ca`／`ja`／`nya`／`tza`／`tsa`／
  `ppa`、書体名 `Ha`／`HA`／`Hu`／`ha-ethiopic`／
  `ethiopic-ha`／`ethiopicha`／`haethiopic`／
  `ethiopic`／`amharic`／`geez`／`fidel`／
  `syllableha`／`ha-syllable`／`letterha`／
  `ha-letter`／`capitalha`／`ha.capital`／`smallha`、
  約物・数字・ブル名 `wordspace`／
  `ethiopicwordspace`／`word-space`／
  `ethiopic-wordspace`／`fullstop`／
  `ethiopicfullstop`／`sectionmark`／`digitone`／
  `ethiopicdigitone`／`numberten`／`birr`／`Birr`／
  `ETB`／`etb`／`ethiopianbirr`／`gemination`／
  `vowellength`、`uni1200`／`u1200`／`uni1207`／
  `uni1361`／`uni1362`／`uni1369`／`uni135F`／
  `uni2D80`／`uniAB01` は警告なしで生成されても
  cmap に入りません。`wordspace` も `birr` も
  入らないので単語間隔は字面 `፡`（U+1361）でしか
  届きません。バインドされるのは字面だけです
  （cmap は Format 4／12 とも）。post 名は
  `uni1200` 等になりますが、`glyph("uni1200")` と
  字面 `ሀ` の両宣言は post 名衝突で `TH050` です。
  死に名前 `ha` は字面 `ሀ` の隣で共存し、接尾辞
  付き字面 `ሀ.alt`／`ሀ.capital`／`ሀ.sc`／`ሀ.smcp`
  は入らず post 名 `_1200.alt`／`_1200.capital`／
  `_1200.sc`／`_1200.smcp` です。同じ字面の二重
  宣言は `TH050` です。
- ブロックの残りも字面で入ります。エチオピア文字
  ブロックの割り当て済み358件（音節と結合記号・
  約物・数字 U+135D〜U+137C）、Supplement 26件
  （U+1380〜U+1399）、Extended 79件、Extended-A
  32件、Extended-B 28件（Format 12、`uXXXXX` の
  post 名）は入ります（未割り当ては含めていません）。
  送り幅は自動では付きません。結合重音記号
  （U+135F）／`ሀ`／`ሇ`／`፡`／`።`／`፩` を
  `metrics` なしで幅800・lsb 150 の輪郭で宣言
  すると全て送り幅1100になりますので、結合記号の
  送り幅0等は `metrics` に明示してください。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 は、`ሀ` 単独でどちらも0
  （`ሇ`・`፡`・`፩`・結合記号単独でも0／0）、
  `space` 単独で範囲ビット 0x1 とコードページ0、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001
  です。範囲ビットは `space` 由来で、エチオピア
  文字のコードページビットは立ちません。
- **`metrics` 省略は非対称な `ሆ` だけずれます。**
  全省略でも生成され、対称な送り幅は再現されます
  が、`ሆ`（lsb／rsb 200／280）は1200から1120へ
  落ちます。送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成されます。
- **`Baseline` は `ሂ` で止まります。** `Baseline` は
  `ሀ`／`ሁ`／`ሃ`／`ሄ`／`ህ`／`ሆ` で受け付けられ
  （6種とも `Contour[0].Extremes.Bottom` の代替可。
  左部が y = 280 止まりの `ሁ` でも右縦棒が y = 0 に
  届くため可、中央が −420 まで下りる `ህ` でも両側の
  縦棒が y = 0 で終わるため可）、下端380で
  吊り下がる `ሂ` では `TH004` です。`CapHeight` は
  上端1650が `head.yMax` になる `ሀ` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1500
  の他は `TH004` です。それでも `OS/2` の
  `sCapHeight` は0のままです。`XHeight` と
  `Descender` は7種全て `TH004` です（`Descender`
  は −420 の `ህ` でも）。`HorizontalBar.Middle` は
  `ሁ`／`ህ`／`ሆ` で受け付けられ
  （`Contour[0].Extremes.Bottom` の代替可）、
  `ሀ`／`ሂ` は `TH068`、`ሃ`／`ሄ` は `TH004` です
  （歯が基部バーの上にあり上バーが分離している
  `ሄ` でも）。`VerticalPair.Leftmost` は7種全てで
  受け付けられ、`Contour[0].Extremes.Left` の代替
  にもなります。扱いを揃えるなら全輪郭を
  `Extremes` の Left／Bottom／Top で拘束して
  ください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでの音節合成・結合記号の
  配置・単語間隔の扱い・フォールバックと、
  ラスタライザでの描画（縦書き含む）は未検証です。

### ルーン文字（`ᚠ`／`ᚦ`／`᛫`）で詰まる

実例は [`../examples/runic-letters.tsharp`](../examples/runic-letters.tsharp)
（字面の `ᚠ`／`ᚢ`／`ᚦ`／`ᚨ`／`ᚱ`／`ᚲ`／`ᚷ`。輪郭は
[`../examples/outline-runic.json`](../examples/outline-runic.json)）で、
次を実測しています。

- **結合ルーンの合成は行われません。** 7文字は
  `ᚠ` U+16A0 から `ᚷ` U+16B7 まで各自のコード
  ポイントへ入るだけで、出力に GSUB／GPOS／GDEF
  テーブルはないため結合ルーンへの接続、単一約物
  `᛫`（U+16EB）の代用、長枝・短枝の異体字間変換は
  このフォントでは行われません。他の形は別々に入り、
  `ᚠ`／`ᚡ`／`᛫`／`᛬`／`ᛮ` を並べて宣言すると
  U+16A0／U+16A1／U+16EB／U+16EC／U+16EE へ
  それぞれ入ります。文字列をグリフ名に書いても
  入らず、`ᚠᚢ`／`ᚠᚢᚦ`／`ᚨᚱ`／単一約物付き `ᚠ᛫`
  （U+16A0 U+16EB）／ZWJ 付き文字列
  （U+16A0 U+200D U+16A2）は post 名 `_16A0_16A2`／
  `_16A0_16A2_16A6`／`_16A8_16B1`／`_16A0_16EB`／
  `_16A0_200D_16A2` の死にグリフです。部品は別々に
  入ります。`ᚠᚢᚦ` を `ᚠ` と `ᚢ` と `ᚦ`、`ᚨᚱ` を
  `ᚨ` と `ᚱ`、`ᚠ᛫` を `ᚠ` と `᛫`、ZWJ 文字列を
  `ᚠ` と `ᚢ` の隣に宣言すると文字列名は死んだまま
  共存し、部品がそれぞれのコードポイントへ入ります。
- **名前の罠は両方向です。** ルーン名 `fehu`／
  `feoh`／`uruz`／`thurisaz`／`thurs`／`ansuz`／
  `raido`／`rad`／`reid`／`kauna`／`cen`／`kaun`／
  `gebo`／`gyfu`／`wunjo`／`wynn`／`hagalaz`／
  `haegl`／`naudiz`／`isaz`／`jeran`／`iwaz`／
  `eoh`／`pertho`／`peorth`／`algiz`／`sowilo`／
  `sigel`／`tiwaz`／`tir`／`tyr`／`berkanan`／
  `beorc`／`ehwaz`／`mannaz`／`laukaz`／`lagu`／
  `ingwaz`／`dagaz`／`daeg`／`othalan`／`ethel`／
  `cweorth`／`calc`／`stan`／`arlaug`／`tvimadur`／
  `belgthor`、書体名 `Fehu`／`FEHU`／`Uruz`／
  `fehu-runic`／`runic-fehu`／`runicfehu`／
  `fehurunic`／`runic`／`runes`／`rune`／`futhark`／
  `elderfuthark`／`youngerfuthark`／`letterfehu`／
  `fehu-letter`／`capitalfehu`／`fehu.capital`／
  `smallfehu`／`longbranch`／`shorttwig`／
  `long-branch-oss`／`short-twig-oss`／`dotted-n`／
  `bindrune`／`bind-rune`、約物名
  `singlepunctuation`／`multiplepunctuation`／
  `crosspunctuation`／`runicsinglepunctuation`／
  `runicmultiplepunctuation`／
  `runiccrosspunctuation`／`runicpunctuation`／
  `worddivider`／`word-divider`、`uni16A0`／`u16A0`／
  `uni16A2`／`uni16EB`／`uni16EC`／`uni16EE`／
  `uni16F1`／`uni00FE` は警告なしで生成されても
  cmap に入りません。一方 `thorn`／`eth`／`ae`／
  `oe` は入りますが行き先はラテン文字 þ（U+00FE）／
  ð（U+00F0）／æ（U+00E6）／œ（U+0153）で、ルーン
  ではありません。`thorn` と字面 `ᚦ` は共存し
  cmap に U+00FE と U+16A6 が並びます。転写の単独
  文字 `f`／`u`／`a`／`r`／`k`／`g`／`v`／`w`／
  `y`／`q`／`x` も ASCII へ入ります。バインドされる
  ルーンは字面だけです（cmap は Format 4／12 とも）。
  post 名は `uni16A0` 等になりますが、
  `glyph("uni16A0")` と字面 `ᚠ` の両宣言は post 名
  衝突で `TH050` です。死に名前 `fehu` は字面 `ᚠ` の
  隣で共存し、接尾辞付き字面 `ᚠ.alt`／
  `ᚠ.capital`／`ᚠ.sc`／`ᚠ.smcp` は入らず post 名
  `_16A0.alt`／`_16A0.capital`／`_16A0.sc`／
  `_16A0.smcp` です。同じ字面の二重宣言は `TH050`
  です。
- ブロックの残りも字面で入ります。ルーン文字
  ブロックの割り当て済み89件（U+16A0〜U+16F8、
  約物・記号を含む）は入ります。送り幅は自動では
  付きません。`ᚠ`／`ᚡ`／`᛫`／`᛬`／`ᛮ` を
  `metrics` なしで幅800・lsb 150 の輪郭で宣言
  すると全て送り幅1100になります。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 は、`ᚠ` 単独でどちらも0
  （`ᚡ`・`᛫`・`ᛮ` 単独でも0／0）、`space` 単独で
  範囲ビット 0x1 とコードページ0、ラテン `A` 単独で
  0x1 とコードページ 0x20000001、`thorn` 単独で
  範囲ビット 0x2 とコードページ 0x1 です。範囲
  ビットは `space` 由来で、ルーン文字のコード
  ページビットは立ちません。
- **`metrics` 省略は非対称な `ᚷ` だけずれます。**
  全省略でも生成され、対称な送り幅は再現されます
  が、`ᚷ`（lsb／rsb 200／280）は1200から1120へ
  落ちます。送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成されます。
- **`Baseline` は `ᚦ` で止まります。** `Baseline` は
  `ᚠ`／`ᚢ`／`ᚨ`／`ᚱ`／`ᚲ`／`ᚷ` で受け付けられ
  （6種とも `Contour[0].Extremes.Bottom` の代替可。
  左部が y = 280 止まりの `ᚢ` でも右縦棒が y = 0 に
  届くため可、中央が −420 まで下りる `ᚲ` でも両側の
  縦棒が y = 0 で終わるため可）、下端380で
  吊り下がる `ᚦ` では `TH004` です。`CapHeight` は
  上端1650が `head.yMax` になる `ᚠ` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1500
  の他は `TH004` です。それでも `OS/2` の
  `sCapHeight` は0のままです。`XHeight` と
  `Descender` は7種全て `TH004` です（`Descender`
  は −420 の `ᚲ` でも）。`HorizontalBar.Middle` は
  `ᚢ`／`ᚲ`／`ᚷ` で受け付けられ
  （`Contour[0].Extremes.Bottom` の代替可）、
  `ᚠ`／`ᚦ` は `TH068`、`ᚨ`／`ᚱ` は `TH004` です
  （歯が基部バーの上にあり上バーが分離している
  `ᚱ` でも）。`VerticalPair.Leftmost` は7種全てで
  受け付けられ、`Contour[0].Extremes.Left` の代替
  にもなります。扱いを揃えるなら全輪郭を
  `Extremes` の Left／Bottom／Top で拘束して
  ください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでの結合ルーン合成・約物の
  扱い・異体字選択・フォールバックと、
  ラスタライザでの描画（縦書き含む）は未検証です。

### モンゴル文字（`ᠠ`／`᠋`／`᠎`）で詰まる

実例は [`../examples/mongolian-letters.tsharp`](../examples/mongolian-letters.tsharp)
（字面の `ᠠ`／`ᠡ`／`ᠢ`／`ᠣ`／`ᠤ`／`ᠥ`／`ᠦ`。輪郭は
[`../examples/outline-mongolian.json`](../examples/outline-mongolian.json)）で、
次を実測しています。

- **文脈形の選択は行われません。** 7文字は
  `ᠠ` U+1820 から `ᠦ` U+1826 まで各自のコード
  ポイントへ入るだけで、出力に GSUB／GPOS／GDEF
  テーブルはなく、`vhea`／`vmtx`／`VORG` もないため
  語頭・語中・語末・独立形の選択、FVS1〜FVS4
  （U+180B〜U+180D と U+180F）の適用、母音分離子
  （U+180E）後の分離、ニルグ（U+180A）の延長、
  縦書きメトリクスの供給はこのフォントでは行われ
  ません。他の形は別々に入り、`ᠠ`／`ᠧ`／`ᠨ`／FVS1
  `᠋`／FVS2 `᠌`／FVS3 `᠍`／FVS4 `᠏`／母音分離子
  `᠎`／ニルグ `᠊`／`᠆`／`᠀`／`᠁`／`᠐` を並べて
  宣言すると U+1820／U+1827／U+1828／U+180B／
  U+180C／U+180D／U+180F／U+180E／U+180A／U+1806／
  U+1800／U+1801／U+1810 へそれぞれ入ります。文字列を
  グリフ名に書いても入らず、FVS1／FVS2 付き `ᠠ`、
  母音分離子を挟んだ `ᠠ`＋`᠎`＋`ᠡ`、ニルグを挟んだ
  `ᠠ`＋`᠊`＋`ᠨ`、ZWJ 付き文字列
  （U+1820 U+200D U+1821）、`ᠨᠠ`／`ᠠᠡ` は post 名
  `_1820_180B`／`_1820_180C`／`_1820_180E_1821`／
  `_1820_180A_1828`／`_1820_200D_1821`／`_1828_1820`／
  `_1820_1821` の死にグリフです。部品は別々に入り
  ます。FVS1 文字列を `ᠠ` と `᠋`、母音分離子文字列を
  `ᠠ` と `᠎` と `ᠡ`、ニルグ文字列を `ᠠ` と `᠊` と
  `ᠨ`、ZWJ 文字列を `ᠠ` と `ᠡ` の隣に宣言すると
  文字列名は死んだまま共存し、部品がそれぞれの
  コードポイントへ入ります。
- **名前の罠は両方向です。** 文字・書体名
  `mongoliana`／`mongoliane`／`mongoliani`／
  `mongoliano`／`mongolianu`／`mongolianoe`／
  `mongolianue`／`mongolianlettera`／`lettera`／
  `a-mongolian`／`mongolian-a`／`mongolian`／`mongol`／
  `MongolianA`／`MONGOLIANA`／`todo`／`sibe`／
  `manchu`／`aligali`／`cha`／`chawithtwodots`／
  `anusvara`／`baluda`／`lha`／`a.mongolian`／
  `a.init`／`a.medi`／`a.fina`／`a.isol`／`a.vert`、
  制御・約物名 `fvs1`／`fvs`／
  `freevariationselectorone`／`vowelseparator`／
  `mongolianvowelseparator`／`nirugu`／
  `mongoliannirugu`／`birga`／`mongolianbirga`／
  `fullstop`／`fourdots`／`softhyphen`／
  `mongoliancomma`／`mongolianfullstop`／
  `mongoliancolon`／`mongolianellipsis`／
  `mongolianfourdots`／`manchucomma`／
  `manchufullstop`／`sibesyllableboundarymarker`／
  `todosofthyphen`／`mongoliandigitzero`／
  `mongolianzero`、転写の二重文字 `ue`／`ee`／`na`／
  `ang`／`ba`／`pa`／`qa`／`ga`／`ma`／`la`、
  `uni1820`／`u1820`／`uni1821`／`uni180B`／
  `uni180E`／`uni180A`／`uni00F3` は警告なしで生成
  されても cmap に入りません。一方転写の単独文字
  `a`／`e`／`i`／`o`／`u` は ASCII へ、`oe` は
  ラテン文字 œ（U+0153）へ入ります。`oe` と字面 `ᠥ`
  は共存し cmap に U+0153 と U+1825 が並び、`a` と
  字面 `ᠠ` では U+0061 と U+1820 が並びます。数字名
  `zero`〜`nine` は U+0030〜U+0039 へ入りモンゴル
  数字ではなく、`ellipsis`／`comma`／`colon`／
  `hyphen`／`period` は U+2026／U+002C／U+003A／
  U+002D／U+002E へ入ります。`ellipsis` と字面 `᠁`、
  `comma` と字面 `᠂` は共存します。バインドされる
  モンゴル文字は字面だけです（cmap は Format 4／12
  とも）。post 名は `uni1820` 等になりますが、
  `glyph("uni1820")` と字面 `ᠠ` の両宣言は post 名
  衝突で `TH050` です。死に名前 `mongoliana` は字面
  `ᠠ` の隣で共存し、接尾辞付き字面 `ᠠ.alt`／
  `ᠠ.init`／`ᠠ.medi`／`ᠠ.fina`／`ᠠ.isol`／
  `ᠠ.vert`／`ᠠ.vrt2` は入らず post 名
  `_1820.alt`／`_1820.init`／`_1820.medi`／
  `_1820.fina`／`_1820.isol`／`_1820.vert`／
  `_1820.vrt2` です。同じ字面の二重宣言は `TH050`
  です。
- ブロックの残りも字面で入ります。モンゴル文字
  ブロックの割り当て済み158件（U+1800〜U+1819、
  U+1820〜U+1878、U+1880〜U+18AA）は入ります。
  割り当て有無は検査されず、未割り当ての隙間
  U+181A／U+1879／U+18AB も入るため、バインドは
  割り当て済みの証拠にはなりません。送り幅は自動では
  付きません。`ᠠ`／FVS1 `᠋`／母音分離子 `᠎`／ニルグ
  `᠊`／数字ゼロ `᠐` を `metrics` なしで幅800・
  lsb 150 の輪郭で宣言すると全て送り幅1100になり、
  制御文字にも送り幅0は付きません。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 は、`ᠠ` 単独でどちらも0
  （FVS1・母音分離子・ニルグ単独でも0／0）、
  `space` 単独で範囲ビット 0x1 とコードページ0、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001、
  `oe` 単独で0／0 です。範囲ビットは `space` 由来で、
  モンゴル文字のコードページビットは立ちません。
- **`metrics` 省略は非対称な `ᠦ` だけずれます。**
  全省略でも生成され、対称な送り幅は再現されます
  が、`ᠦ`（lsb／rsb 200／280）は1200から1120へ
  落ちます。送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成されます。
- **`Baseline` は `ᠢ` で止まります。** `Baseline` は
  `ᠠ`／`ᠡ`／`ᠣ`／`ᠤ`／`ᠥ`／`ᠦ` で受け付けられ
  （6種とも `Contour[0].Extremes.Bottom` の代替可。
  左部が y = 280 止まりの `ᠡ` でも右縦棒が y = 0 に
  届くため可、中央が −420 まで下りる `ᠥ` でも両側の
  縦棒が y = 0 で終わるため可）、下端380で
  吊り下がる `ᠢ` では `TH004` です。`CapHeight` は
  上端1650が `head.yMax` になる `ᠠ` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1500の
  他は `TH004` です。それでも `OS/2` の
  `sCapHeight` は0のままです。`XHeight` と
  `Descender` は7種全て `TH004` です（`Descender`
  は −420 の `ᠥ` でも）。`HorizontalBar.Middle` は
  `ᠡ`／`ᠥ`／`ᠦ` で受け付けられ
  （`Contour[0].Extremes.Bottom` の代替可）、
  `ᠠ`／`ᠢ` は `TH068`、`ᠣ`／`ᠤ` は `TH004` です
  （歯が基部バーの上にあり上バーが分離している
  `ᠤ` でも）。`VerticalPair.Leftmost` は7種全てで
  受け付けられ、`Contour[0].Extremes.Left` の代替
  にもなります。扱いを揃えるなら全輪郭を
  `Extremes` の Left／Bottom／Top で拘束して
  ください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL／`vhea`／
  `vmtx`／`VORG` テーブルはありません。実シェーパでの
  文脈形選択・自由異体字セレクタ・母音分離子・ニルグ
  接続・縦書き配置・フォールバックと、ラスタライザ
  での描画は未検証です。

### チベット文字（`ཀ`／`ྐ`／`ི`）で詰まる

実例は [`../examples/tibetan-letters.tsharp`](../examples/tibetan-letters.tsharp)
（字面の `ཀ`／`ཁ`／`ག`／`གྷ`／`ང`／`ཅ`／`ཆ`。輪郭は
[`../examples/outline-tibetan.json`](../examples/outline-tibetan.json)）で、
次を実測しています。

- **下接字の積み重ね・母音記号配置は行われません。**
  7文字は `ཀ` U+0F40 から `ཆ` U+0F46 まで各自の
  コードポイントへ入るだけで、出力に GSUB／GPOS／
  GDEF テーブルはないため下接字を基字の下へ積む
  こと、上下の母音記号の配置、結合字の形成、
  ハランタ（U+0F84）の適用、ツェク（U+0F0B）での
  音節区切りはこのフォントでは行われません。他の形は
  別々に入り、`ཀ`／`ཁ`／下接 ka `ྐ`／下接 kha `ྑ`／
  下接 ga `ྒ`／母音記号 aa `ཱ`／i `ི`／u `ུ`／e `ེ`／
  o `ོ`／ハランタ `྄`／ツェク `་`／シャド `།`／
  オーム `ༀ`／数字ゼロ `༠`／`ཾ`／文字 a `ཨ` を
  並べて宣言すると U+0F40／U+0F41／U+0F90／U+0F91／
  U+0F92／U+0F71／U+0F72／U+0F74／U+0F7A／U+0F7C／
  U+0F84／U+0F0B／U+0F0D／U+0F00／U+0F20／U+0F7E／
  U+0F68 へそれぞれ入ります。文字列をグリフ名に
  書いても入らず、`ཀྐ`／`ཀྒ`／`ཀི`／`ཀུ`／`ཀེ`／
  `ཀོ`／`ཀ྄`／`ཨོཾ`／`ཀ་ཀ`／ZWJ 付き文字列
  （U+0F40 U+200D U+0F90）／`བཀ`／`རྒྱ`／`ཀྲ`／`ཀྱ`
  は post 名 `_0F40_0F90`／`_0F40_0F92`／
  `_0F40_0F72`／`_0F40_0F74`／`_0F40_0F7A`／
  `_0F40_0F7C`／`_0F40_0F84`／`_0F68_0F7C_0F7E`／
  `_0F40_0F0B_0F40`／`_0F40_200D_0F90`／`_0F56_0F40`／
  `_0F62_0F92_0FB1`／`_0F40_0FB2`／`_0F40_0FB1` の
  死にグリフです。部品は別々に入ります。積み重ね名を
  `ཀ` と `ྐ`、母音記号名を `ཀ` と `ི`、ハランタ名を
  `ཀ` と `྄`、ツェク名を `ཀ` と `་`、ZWJ 名を `ཀ` と
  `ྐ`、オーム文字列を `ཨ` と `ོ` と `ཾ` と合成済み
  `ༀ` の隣に宣言すると文字列名は死んだまま共存し、
  部品がそれぞれのコードポイントへ入ります。
- **名前の罠は両方向です。** 文字・書体名
  `tibetanka`／`tibetankha`／`tibetanga`／
  `tibetangha`／`tibetannga`／`tibetanca`／
  `tibetancha`／`letterka`／`ka-tibetan`／
  `tibetan-ka`／`katibetan`／`tibetan`／`tibet`／
  `TibetanKa`／`TIBETANKA` と裸の転写 `ka`／`kha`／
  `ga`／`gha`／`nga`／`ca`／`cha`／`ja`／`nya`／
  `tta`／`ttha`／`dda`／`ddha`／`nna`／`ta`／`tha`／
  `da`／`dha`／`na`／`pa`／`pha`／`ba`／`bha`／`ma`／
  `tsa`／`tsha`／`dza`／`dzha`／`wa`／`zha`／`za`／
  `ya`／`ra`／`la`／`sha`／`ssa`／`sa`／`ha`／`kssa`／
  `kka`／`rra`、下接字・母音記号名 `subjoinedka`／
  `subjoinedkha`／`kasubjoined`／`ka.sub`／
  `ka.subjoined`／`ka.stack`／`stackedka`／
  `fixedformwa`／`vowelsignaa`／`vowelsigni`／
  `vowelsignu`／`vowelsigne`／`vowelsigno`／`aasign`／
  `isign`／`usign`／`esign`／`osign`／`aa-matra`／
  `i-matra`／`matra`／`halanta`／`virama`／`tsheg`／
  `intersyllabictsheg`／`shad`／`nyisshad`／`om`／
  `aum`／`anusvara`／`rjes`／`candrabindu`／
  `visarga`／`nukta`／`danda`／`paluta`／`lce`／
  `mchu`、数字・約物名 `tibetandigitzero`／
  `tibetanzero`／`tibetandigitone`／`digitzero`／
  `halfone`／`tibetanhalfone`／`fullstop`／
  `verticalbar`、`uni0F40`／`u0F40`／`uni0F41`／
  `uni0F90`／`uni0F72`／`uni0F0B`／`uni0F84`／
  `uni00F3` は警告なしで生成されても cmap に入り
  ません。一方単独の母音文字 `a`／`e`／`i`／`o`／`u`
  は ASCII へ入ります。`a` と字面 `ཨ` は共存し cmap に
  U+0061 と U+0F68 が並びます。数字名 `zero`〜`nine`
  は U+0030〜U+0039 へ入りチベット数字ではなく、
  `period`／`comma`／`hyphen`／`asterisk`／`bar`／
  `slash`／`bracketleft`／`bracketright`／
  `parenleft`／`parenright`／`backslash` は U+002E／
  U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／
  U+005D／U+0028／U+0029／U+005C へ入ります。
  `period` と字面 `་`、`bar` と字面 `།`、`asterisk` と
  字面 `ༀ`、`zero` と字面 `༠` は共存します。
  バインドされるチベット文字は字面だけです（cmap は
  Format 4／12 とも）。post 名は `uni0F40` 等に
  なりますが、`glyph("uni0F40")` と字面 `ཀ` の両宣言は
  post 名衝突で `TH050` です。死に名前 `tibetanka` は
  字面 `ཀ` の隣で共存し、接尾辞付き字面 `ཀ.alt`／
  `ཀ.sub`／`ཀ.subjoined`／`ཀ.stack`／`ཀ.init`／
  `ཀ.medi`／`ཀ.fina`／`ཀ.vert` は入らず post 名
  `_0F40.alt`／`_0F40.sub`／`_0F40.subjoined`／
  `_0F40.stack`／`_0F40.init`／`_0F40.medi`／
  `_0F40.fina`／`_0F40.vert` です。同じ字面の二重
  宣言は `TH050` です。
- ブロックの残りも字面で入ります。チベット文字
  ブロックの割り当て済み211件（U+0F00〜U+0F47、
  U+0F49〜U+0F6C、U+0F71〜U+0F97、U+0F99〜U+0FBC、
  U+0FBE〜U+0FCC、U+0FCE〜U+0FDA）は入ります。
  割り当て有無は検査されず、未割り当ての隙間
  U+0F48／U+0F6D／U+0F98／U+0FBD／U+0FCD／U+0FDB も
  入るため、バインドは割り当て済みの証拠にはなり
  ません。送り幅は自動では付きません。`ཀ`／下接 ka
  `ྐ`／母音記号 i `ི`／ハランタ `྄`／ツェク `་`／
  数字ゼロ `༠` を `metrics` なしで幅800・lsb 150 の
  輪郭で宣言すると全て送り幅1100になり、結合する
  下接字・母音記号・ハランタにも送り幅0は付き
  ません。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 は、`ཀ` 単独でどちらも0
  （下接 ka・母音記号 i・ツェク・シャド・オーム単独
  でも0／0）、`space` 単独で範囲ビット 0x1 と
  コードページ0、ラテン `A` 単独で 0x1 と
  コードページ 0x20000001 です。範囲ビットは `space`
  由来で、チベット文字のコードページビットは立ち
  ません。
- **`metrics` 省略は非対称な `ཆ` だけずれます。**
  全省略でも生成され、対称な送り幅は再現されます
  が、`ཆ`（lsb／rsb 200／250）は1200から1150へ
  落ちます。送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成されます。
- **`Baseline` は `ག` で止まります。** `Baseline` は
  `ཀ`／`ཁ`／`གྷ`／`ང`／`ཅ`／`ཆ` で受け付けられ
  （6種とも `Contour[0].Extremes.Bottom` の代替可。
  左部が y = 280 止まりの `ཁ` でも右縦棒が y = 0 に
  届くため可、中央が −480 まで下りる `ཅ` でも両側の
  縦棒が y = 0 で終わるため可）、下端350で吊り下がる
  `ག` では `TH004` です。`CapHeight` は上端1700が
  `head.yMax` になる `ཀ` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1550の
  他は `TH004` です。それでも `OS/2` の
  `sCapHeight` は0のままです。`XHeight` と
  `Descender` は7種全て `TH004` です（`Descender`
  は −480 の `ཅ` でも）。`HorizontalBar.Middle` は
  `ཁ`／`ཅ`／`ཆ` で受け付けられ
  （`Contour[0].Extremes.Bottom` の代替可）、
  `ཀ`／`ག` は `TH068`、`གྷ`／`ང` は `TH004` です
  （歯が基部バーの上にあり上バーが分離している
  `ང` でも）。`VerticalPair.Leftmost` は7種全てで
  受け付けられ、`Contour[0].Extremes.Left` の代替
  にもなります。扱いを揃えるなら全輪郭を
  `Extremes` の Left／Bottom／Top で拘束して
  ください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでの下接字の積み重ね・母音
  記号配置・結合字形成・ハランタ・ツェクでの音節
  区切り・フォールバックと、ラスタライザでの描画は
  未検証です。

### ラーオ文字（`ກ`／`ເກ`／`ກິ`）で詰まる

実例は [`../examples/lao-letters.tsharp`](../examples/lao-letters.tsharp)
（字面の `ກ`／`ຂ`／`ຄ`／`ງ`／`ຈ`／`ນ`／`ມ`。輪郭は
[`../examples/outline-lao.json`](../examples/outline-lao.json)）で、
次を実測しています。

- **母音記号・声調記号の配置、前置母音の並べ替えは
  行われません。** 7文字は `ກ` U+0E81、`ຂ` U+0E82、
  `ຄ` U+0E84、`ງ` U+0E87、`ຈ` U+0E88、`ນ` U+0E99、
  `ມ` U+0EA1 へ各自のコードポイントへ入るだけで、
  出力に GSUB／GPOS／GDEF テーブルはないため上下の
  母音記号・声調記号の配置、記号の積み重ね、前置
  母音の並べ替え、am `ຳ`（U+0EB3）の分解・合成、
  ho no／ho mo `ໜ`／`ໝ` への `ຫນ`／`ຫມ` の置換、
  消去記号（U+0ECC）・ko la（U+0EC6）の適用、
  ZWSP での単語区切りはこのフォントでは行われません。
  他の形は別々に入り、`ກ`／`ຂ`／母音記号 a `ະ`／
  aa `າ`／am `ຳ`／i `ິ`／ii `ີ`／u `ຸ`／uu `ູ`／
  e `ເ`／ei `ແ`／o `ໂ`／ay `ໃ`／ai `ໄ`／声調
  mai ek `່`／mai tho `້`／消去記号 `໌`／
  ニッガヒータ `ໍ`／半母音記号 lo `ຼ`／ko la `ໆ`／
  省略記号 `ຯ`／数字ゼロ `໐`／ho no `ໜ`／ho mo
  `ໝ`／文字 o `ອ` を並べて宣言するとそれぞれの
  コードポイントへ入ります。文字列をグリフ名に
  書いても入らず、`ກາ`／`ກິ`／`ກີ`／`ກຸ`／`ເກ`／
  `ແກ`／`ໂກ`／`ໄກ`／`ໃກ`／`ກຳ`／`ກໍາ`／`ກ່`／
  `ກ້`／`ກ໌`／`ຫນ`／`ຫມ`／`ຫຼ`／`ກວ`／ZWJ 付き
  文字列（U+0E81 U+200D U+0EB4）／`ກາ່` は post 名
  `_0E81_0EB2`／`_0E81_0EB4`／`_0E81_0EB5`／
  `_0E81_0EB8`／`_0EC0_0E81`／`_0EC1_0E81`／
  `_0EC2_0E81`／`_0EC4_0E81`／`_0EC3_0E81`／
  `_0E81_0EB3`／`_0E81_0ECD_0EB2`／`_0E81_0EC8`／
  `_0E81_0EC9`／`_0E81_0ECC`／`_0EAB_0E99`／
  `_0EAB_0EA1`／`_0EAB_0EBC`／`_0E81_0EA7`／
  `_0E81_200D_0EB4`／`_0E81_0EB2_0EC8` の死に
  グリフです。部品は別々に入ります。`ກາ` を `ກ` と
  `າ`、`ເກ` を `ເ` と `ກ`、`ກຳ` を `ກ` と `ຳ`、
  `ກໍາ` を `ກ` と `ໍ` と `າ`、`ຫນ` を `ຫ` と `ນ` と
  合成済み `ໜ`、`ຫຼ` を `ຫ` と `ຼ`、`ກ່` を `ກ` と
  `່` の隣に宣言すると文字列名は死んだまま共存し、
  部品がそれぞれのコードポイントへ入ります。
- **名前の罠は両方向です。** 文字・書体名 `laoko`／
  `laokhosung`／`laokhotam`／`laongo`／`laoco`／
  `laono`／`laomo`／`letterko`／`ko-lao`／`lao-ko`／
  `kolao`／`lao`／`laoletterko`／`LaoKo`／`LAOKO` と
  裸の転写 `ko`／`kho`／`khosung`／`khotam`／`ngo`／
  `co`／`so`／`nyo`／`do`／`to`／`tho`／`no`／`bo`／
  `po`／`pho`／`fo`／`mo`／`yo`／`lo`／`wo`／`ho`／
  `khmugo`、母音・記号名 `vowelsigna`／
  `vowelsignaa`／`vowelsignam`／`vowelsigni`／
  `vowelsignu`／`vowelsigne`／`vowelsigno`／
  `vowelsignai`／`aasign`／`isign`／`usign`／`esign`／
  `osign`／`aisign`／`maiek`／`mai-ek`／`maitho`／
  `mai-tho`／`maiti`／`maicatawa`／`tonemaiek`／
  `cancellationmark`／`niggahita`／`yamakkan`／
  `semivowelsignlo`／`hono`／`homo`／`kola`／
  `laokola`／`ellipsislao`／`laoellipsis`、数字・
  通貨名 `laodigitzero`／`laozero`／`laodigitone`／
  `digitzero`／`kip`／`kipsign`／`laokip`／
  `currencykip`／`fullstop`／`verticalbar`、
  `uni0E81`／`u0E81`／`uni0E82`／`uni0EB4`／
  `uni0EC8`／`uni0ED0`／`uni20AD` は警告なしで
  生成されても cmap に入りません。キープ記号は字面
  `₭`（U+20AD）でだけ届き、死に名前 `kip` と
  共存します。一方単独の母音文字 `a`／`e`／`i`／
  `o`／`u` は ASCII へ入ります。`o` と字面 `ອ` は
  共存し cmap に U+006F と U+0EAD が並びます。数字名
  `zero`〜`nine` は U+0030〜U+0039 へ入りラーオ数字
  ではなく、`period`／`comma`／`hyphen`／
  `asterisk`／`bar`／`slash`／`bracketleft`／
  `bracketright`／`parenleft`／`parenright`／
  `backslash`／`ellipsis` は U+002E／U+002C／
  U+002D／U+002A／U+007C／U+002F／U+005B／U+005D／
  U+0028／U+0029／U+005C／U+2026 へ入ります。
  `period` と字面 `ຯ`、`ellipsis` と字面 `ຯ`、`zero`
  と字面 `໐` は共存します。バインドされるラーオ文字は
  字面だけです（cmap は Format 4／12 とも）。post 名は
  `uni0E81` 等になりますが、`glyph("uni0E81")` と
  字面 `ກ` の両宣言は post 名衝突で `TH050` です。
  死に名前 `laoko` は字面 `ກ` の隣で共存し、接尾辞
  付き字面 `ກ.alt`／`ກ.mark`／`ກ.init`／`ກ.medi`／
  `ກ.fina`／`ກ.vert`／`ມ.alt` は入らず post 名
  `_0E81.alt`／`_0E81.mark`／`_0E81.init`／
  `_0E81.medi`／`_0E81.fina`／`_0E81.vert`／
  `_0EA1.alt` です。`ກ.alt` は字面 `ກ` と共存します。
  同じ字面の二重宣言は `TH050` です。
- ブロックの残りも字面で入ります。ラーオ文字
  ブロックの割り当て済み83件（U+0E81〜U+0E82、
  U+0E84、U+0E86〜U+0E8A、U+0E8C〜U+0EA3、U+0EA5、
  U+0EA7〜U+0EBD、U+0EC0〜U+0EC4、U+0EC6、
  U+0EC8〜U+0ECE、U+0ED0〜U+0ED9、U+0EDC〜U+0EDF）
  は入ります。割り当て有無は検査されず、未割り当ての
  隙間 U+0E80／U+0E83／U+0E85／U+0E8B／U+0EA4／
  U+0EA6／U+0EBE／U+0EC5／U+0EC7／U+0ECF／U+0EDA も
  入るため、バインドは割り当て済みの証拠にはなり
  ません。送り幅は自動では付きません。`ກ`／母音記号
  i `ິ`／u `ຸ`／声調 mai ek `່`／aa `າ`／前置母音
  e `ເ`／数字ゼロ `໐` を `metrics` なしで幅800・
  lsb 150 の輪郭で宣言すると全て送り幅1100になり、
  結合する母音記号・声調記号にも送り幅0は付き
  ません。U+200B（ZWSP）／U+200C／U+200D は字面で
  入りますが `zwsp`／`zwnj`／`zwj` は入りません。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 は、`ກ` 単独でどちらも0
  （母音記号 i・声調 mai ek・省略記号・数字ゼロ・
  キープ記号単独でも0／0）、`space` 単独で範囲
  ビット 0x1 とコードページ0、ラテン `A` 単独で 0x1
  とコードページ 0x20000001 です。範囲ビットは
  `space` 由来で、ラーオ文字のコードページビットは
  立ちません。
- **`metrics` 省略は非対称な `ມ` だけずれます。**
  全省略でも生成され、対称な送り幅は再現されます
  が、`ມ`（lsb／rsb 200／260）は1200から1140へ
  落ちます。送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成されます。
- **`Baseline` は `ຄ` で止まります。** `Baseline` は
  `ກ`／`ຂ`／`ງ`／`ຈ`／`ນ`／`ມ` で受け付けられ
  （6種とも `Contour[0].Extremes.Bottom` の代替可。
  左部が y = 260 止まりの `ຂ` でも右縦棒が y = 0 に
  届くため可、中央が −460 まで下りる `ນ` でも両側の
  縦棒が y = 0 で終わるため可）、下端340で吊り下がる
  `ຄ` では `TH004` です。`CapHeight` は上端1680が
  `head.yMax` になる `ກ` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1520の
  他は `TH004` です。それでも `OS/2` の
  `sCapHeight` は0のままです。`XHeight` と
  `Descender` は7種全て `TH004` です（`Descender`
  は −460 の `ນ` でも）。`HorizontalBar.Middle` は
  `ຂ`／`ນ`／`ມ` で受け付けられ
  （`Contour[0].Extremes.Bottom` の代替可）、
  `ກ`／`ຄ` は `TH068`、`ງ`／`ຈ` は `TH004` です
  （歯が基部バーの上にあり上バーが分離している
  `ຈ` でも）。`VerticalPair.Leftmost` は7種全てで
  受け付けられ、`Contour[0].Extremes.Left` の代替
  にもなります。扱いを揃えるなら全輪郭を
  `Extremes` の Left／Bottom／Top で拘束して
  ください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでの上下母音記号・声調記号の
  配置と積み重ね、前置母音の並べ替え、am の分解、
  ho no／ho mo 置換、消去記号、ko la、ZWSP での
  単語区切り、フォールバックと、ラスタライザでの
  描画は未検証です。

### クメール文字（`ក`／`ក្ក`／`កិ`）で詰まる

実例は [`../examples/khmer-letters.tsharp`](../examples/khmer-letters.tsharp)
（字面の `ក`／`ខ`／`គ`／`ង`／`ច`／`ន`／`ម`。輪郭は
[`../examples/outline-khmer.json`](../examples/outline-khmer.json)）で、
次を実測しています。

- **下接字（coeng）の結合、母音記号の配置は
  行われません。** 7文字は `ក` U+1780、`ខ` U+1781、
  `គ` U+1782、`ង` U+1784、`ច` U+1785、`ន` U+1793、
  `ម` U+1798 へ各自のコードポイントへ入るだけで、
  出力に GSUB／GPOS／GDEF テーブルはないため coeng
  `្`（U+17D2）＋後続子音の下接形化、上下・周囲の
  母音記号の配置、前置母音記号の並べ替え、音域転換
  記号 muusikatoan `៉`（U+17C9）／triisap `៊`
  （U+17CA）、robat `៌`（U+17CC）、消音記号
  toandakhiat `៍`（U+17CD）の適用、lek too `ៗ`
  （U+17D7）での語の反復、ZWSP での単語区切りは
  このフォントでは行われません。他の形は別々に
  入り、`ក`／`ខ`／文字 qa `អ`／母音記号 aa `ា`／
  i `ិ`／ii `ី`／u `ុ`／uu `ូ`／e `េ`／ae `ែ`／
  ai `ៃ`／oo `ោ`／au `ៅ`／nikahit `ំ`／reahmuk
  `ះ`／muusikatoan `៉`／triisap `៊`／bantoc `់`／
  robat `៌`／toandakhiat `៍`／coeng `្`／khan `។`／
  camnuc pii kuuh `៖`／lek too `ៗ`／リエル記号
  `៛`／数字ゼロ `០`／固有母音 aq `឴`／aa `឵` を
  並べて宣言するとそれぞれのコードポイントへ
  入ります。文字列をグリフ名に書いても入らず、
  `កា`／`កិ`／`កី`／`កុ`／`កេ`／`កែ`／`កៃ`／
  `កោ`／`កៅ`／`កំ`／`កះ`／`ក៉`／`ក៊`／`ក់`／
  `ក៌`／`ក៍`／`ក្ក`／`ក្ខ`／`ក្ម`／`ក្រ`／`ក្ល`／
  `ក្វ`／`ក្ស`／`ក្កា`／`ក្កិ`／`គេ`／ZWJ 付き
  文字列（U+1780 U+200D U+17B7）／`ក្កំ` は post 名
  `_1780_17B6`／`_1780_17B7`／`_1780_17B8`／
  `_1780_17BB`／`_1780_17C1`／`_1780_17C2`／
  `_1780_17C3`／`_1780_17C4`／`_1780_17C5`／
  `_1780_17C6`／`_1780_17C7`／`_1780_17C9`／
  `_1780_17CA`／`_1780_17CB`／`_1780_17CC`／
  `_1780_17CD`／`_1780_17D2_1780`／`_1780_17D2_1781`／
  `_1780_17D2_1798`／`_1780_17D2_179A`／
  `_1780_17D2_179B`／`_1780_17D2_179C`／
  `_1780_17D2_179F`／`_1780_17D2_1780_17B6`／
  `_1780_17D2_1780_17B7`／`_1782_17C1`／
  `_1780_200D_17B7`／`_1780_17D2_1780_17C6` の死に
  グリフです。部品は別々に入ります。`កា` を `ក` と
  `ា`、`កិ` を `ក` と `ិ`、`កេ` を `ក` と `េ`、
  `ក្ក` を `ក` と `្`、`ក្ម` を `ក` と `្` と `ម`、
  `ក់` を `ក` と `់`、`កំ` を `ក` と `ំ` の隣に
  宣言すると文字列名は死んだまま共存し、部品が
  それぞれのコードポイントへ入ります。
- **名前の罠は両方向です。** 文字・書体名 `khmerka`／
  `khmerkha`／`khmerko`／`khmerngo`／`khmerca`／
  `khmerno`／`khmermo`／`letterka`／`ka-khmer`／
  `khmer-ka`／`kakhmer`／`khmer`／`khmerletterka`／
  `KhmerKa`／`KHMERKA` と裸の転写 `ka`／`kha`／`ko`／
  `ngo`／`ca`／`cha`／`co`／`cho`／`nyo`／`da`／
  `ta`／`tha`／`to`／`tho`／`no`／`ba`／`pha`／
  `po`／`pho`／`mo`／`yo`／`ro`／`lo`／`vo`／`sa`／
  `ha`／`la`／`qa`／`khmugo`、母音・記号名
  `vowelsignaa`／`vowelsigni`／`vowelsignii`／
  `vowelsignu`／`vowelsignuu`／`vowelsigne`／
  `vowelsignae`／`vowelsignai`／`vowelsignoo`／
  `vowelsignau`／`aasign`／`isign`／`usign`／
  `esign`／`osign`／`coeng`／`signcoeng`／
  `khmercoeng`／`subscript`／`nikahit`／`reahmuk`／
  `muusikatoan`／`triisap`／`bantoc`／`robat`／
  `toandakhiat`／`kakabat`／`ahsda`／
  `samyoksannya`／`viriam`／`bathamasat`／`khan`／
  `bariyoosan`／`camnucpiikuuh`／`lektoo`／
  `beyyal`／`phnaekmuan`／`koomuut`／
  `avakrahasanya`／`atthacan`／`inherent`／
  `inherentaq`／`inherentaa`、数字・通貨名
  `khmerdigitzero`／`khmerzero`／`khmerdigitone`／
  `digitzero`／`riel`／`rielsign`／`khmerriel`／
  `currencyriel`／`lekattak`／`lekattakson`／
  `fullstop`／`verticalbar`、`uni1780`／`u1780`／
  `uni1781`／`uni17B7`／`uni17D2`／`uni17D4`／
  `uni17DB`／`uni17E0` は警告なしで生成されても
  cmap に入りません。リエル記号は字面 `៛`
  （U+17DB）でだけ届き、死に名前 `riel` と
  共存します。一方単独の母音文字 `a`／`e`／`i`／
  `o`／`u` は ASCII へ入ります。`a` と字面 `ា`、`o`
  と字面 `អ` は共存し cmap に U+0061 と U+17B6、
  U+006F と U+17A2 が並びます。数字名 `zero`〜`nine`
  は U+0030〜U+0039 へ入りクメール数字ではなく、
  `period`／`comma`／`hyphen`／`asterisk`／`bar`／
  `slash`／`bracketleft`／`bracketright`／
  `parenleft`／`parenright`／`backslash`／
  `ellipsis`／`colon` は U+002E／U+002C／U+002D／
  U+002A／U+007C／U+002F／U+005B／U+005D／U+0028／
  U+0029／U+005C／U+2026／U+003A へ入ります。
  `period` と字面 `។`、`colon` と字面 `៖`、`zero`
  と字面 `០` は共存します。バインドされるクメール
  文字は字面だけです（cmap は Format 4／12 とも）。
  post 名は `uni1780` 等になりますが、
  `glyph("uni1780")` と字面 `ក` の両宣言は post 名
  衝突で `TH050` です。死に名前 `khmerka` は字面
  `ក` の隣で共存し、接尾辞付き字面 `ក.alt`／
  `ក.mark`／`ក.sub`／`ក.blwf`／`ក.pstf`／`ក.vert`／
  `ម.alt` は入らず post 名 `_1780.alt`／
  `_1780.mark`／`_1780.sub`／`_1780.blwf`／
  `_1780.pstf`／`_1780.vert`／`_1798.alt` です。
  `ក.alt` は字面 `ក` と共存します。同じ字面の
  二重宣言は `TH050` です。
- ブロックの残りも字面で入ります。クメール文字
  ブロックの割り当て済み114件（U+1780〜U+17DD、
  U+17E0〜U+17E9、lek attak 記号 U+17F0〜U+17F9）は
  入ります。割り当て有無は検査されず、未割り当ての
  隙間 U+17DE／U+17DF／U+17EA〜U+17EF／
  U+17FA〜U+17FF も入るため、バインドは割り当て
  済みの証拠にはなりません。送り幅は自動では
  付きません。`ក`／母音記号 i `ិ`／u `ុ`／bantoc
  `់`／aa `ា`／前置母音 e `េ`／coeng `្`／
  数字ゼロ `០` を `metrics` なしで幅800・lsb 150 の
  輪郭で宣言すると全て送り幅1100になり、結合する
  母音記号・bantoc・coeng にも送り幅0は付き
  ません。U+200B（ZWSP）／U+200C／U+200D は字面で
  入りますが `zwsp`／`zwnj`／`zwj` は入りません。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 は、`ក` 単独でどちらも0
  （母音記号 i・coeng・khan・数字ゼロ・リエル記号
  単独でも0／0）、`space` 単独で範囲ビット 0x1 と
  コードページ0、ラテン `A` 単独で 0x1 と
  コードページ 0x20000001 です。範囲ビットは
  `space` 由来で、クメール文字のコードページビットは
  立ちません。
- **`metrics` 省略は非対称な `ម` だけずれます。**
  全省略でも生成され、対称な送り幅は再現されます
  が、`ម`（lsb／rsb 200／240）は1200から1160へ
  落ちます。送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成されます。
- **`Baseline` は `គ` で止まります。** `Baseline` は
  `ក`／`ខ`／`ង`／`ច`／`ន`／`ម` で受け付けられ
  （6種とも `Contour[0].Extremes.Bottom` の代替可。
  左部が y = 260 止まりの `ខ` でも右縦棒が y = 0 に
  届くため可、中央が −420 まで下りる `ន` でも両側の
  縦棒が y = 0 で終わるため可）、下端360で吊り下がる
  `គ` では `TH004` です。`CapHeight` は上端1720が
  `head.yMax` になる `ក` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1560の
  他は `TH004` です。それでも `OS/2` の
  `sCapHeight` は0のままです。`XHeight` と
  `Descender` は7種全て `TH004` です（`Descender`
  は −420 の `ន` でも）。`HorizontalBar.Middle` は
  `ខ`／`ន`／`ម` で受け付けられ
  （`Contour[0].Extremes.Bottom` の代替可）、
  `ក`／`គ` は `TH068`、`ង`／`ច` は `TH004` です
  （歯が基部バーの上にあり上バーが分離している
  `ច` でも）。`VerticalPair.Leftmost` は7種全てで
  受け付けられ、`Contour[0].Extremes.Left` の代替
  にもなります。扱いを揃えるなら全輪郭を
  `Extremes` の Left／Bottom／Top で拘束して
  ください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでの coeng 下接結合、母音
  記号の配置と前置母音の並べ替え、音域転換記号、
  robat、消音記号、lek too の反復、ZWSP での単語
  区切り、フォールバックと、ラスタライザでの
  描画は未検証です。

### ミャンマー文字（`က`／`င်္က`／`ကိ`）で詰まる

実例は [`../examples/myanmar-letters.tsharp`](../examples/myanmar-letters.tsharp)
（字面の `က`／`ခ`／`ဂ`／`င`／`စ`／`န`／`မ`。輪郭は
[`../examples/outline-myanmar.json`](../examples/outline-myanmar.json)）で、
次を実測しています。

- **kinzi・重ね・medial・母音記号の配置は
  行われません。** 7文字は `က` U+1000、`ခ` U+1001、
  `ဂ` U+1002、`င` U+1004、`စ` U+1005、`န` U+1014、
  `မ` U+1019 へ各自のコードポイントへ入るだけで、
  出力に GSUB／GPOS／GDEF テーブルはないため `င`＋
  asat `်`（U+103A）＋virama `္`（U+1039）の kinzi
  化、virama での子音の重ね、asat での末子音消去、
  medial ya `ျ`（U+103B）／ra `ြ`（U+103C）／wa
  `ွ`（U+103D）／ha `ှ`（U+103E）の付着、上下・
  周囲の母音記号の配置、前置母音記号 e `ေ`
  （U+1031）の並べ替え、anusvara `ံ`（U+1036）・
  dot below `့`（U+1037）・visarga `း`（U+1038）の
  適用、ZWSP での単語区切りはこのフォントでは
  行われません。他の形は別々に入り、`က`／`ခ`／
  独立母音 a `အ`／i `ဣ`／u `ဥ`／e `ဧ`／o `ဩ`／
  母音記号 tall aa `ါ`／aa `ာ`／i `ိ`／ii `ီ`／
  u `ု`／uu `ူ`／e `ေ`／ai `ဲ`／anusvara `ံ`／
  dot below `့`／visarga `း`／virama `္`／asat `်`／
  medial ya `ျ`／ra `ြ`／wa `ွ`／ha `ှ`／great sa
  `ဿ`／数字ゼロ `၀`／little section `၊`／section
  `။`／aforementioned `၎`／genitive `၏` を並べて
  宣言するとそれぞれのコードポイントへ入ります。
  文字列をグリフ名に書いても入らず、`ကာ`／`ကိ`／
  `ကီ`／`ကု`／`ကေ`／`ကဲ`／`ကံ`／`က့`／`ကား`／
  `က်`／`ကျ`／`ကြ`／`ကွ`／`ကှ`／`ကြွ`／`ကြှ`／
  `ကျာ`／`ကြာ`／`ကော`／`ကော်`／kinzi の `င်္က`／
  `င်္`／重ねの `က္က`／`က္`／`မ္မ`／ZWJ 付き
  文字列（U+1000 U+200D U+102D）／`ကျော်`／`ဿာ`
  は post 名 `_1000_102C`／`_1000_102D`／
  `_1000_102E`／`_1000_102F`／`_1000_1031`／
  `_1000_1032`／`_1000_1036`／`_1000_1037`／
  `_1000_102C_1038`／`_1000_103A`／`_1000_103B`／
  `_1000_103C`／`_1000_103D`／`_1000_103E`／
  `_1000_103C_103D`／`_1000_103C_103E`／
  `_1000_103B_102C`／`_1000_103C_102C`／
  `_1000_1031_102C`／`_1000_1031_102C_103A`／
  `_1004_103A_1039_1000`／`_1004_103A_1039`／
  `_1000_1039_1000`／`_1000_1039`／`_1019_1039_1019`／
  `_1000_200D_102D`／`_1000_103B_1031_102C_103A`／
  `_103F_102C` の死にグリフです。部品は別々に
  入ります。`ကာ` を `က` と `ာ`、`ကိ` を `က` と `ိ`、
  `ကေ` を `က` と `ေ`、`ကျ` を `က` と `ျ`、`ကြွ` を
  `က` と `ြ` と `ွ`、`က်` を `က` と `်`、`က္က` を
  `က` と `္`、`င်္က` を `င` と `်` と `္` と `က`、
  `က့` を `က` と `့`、`ကံ` を `က` と `ံ` の隣に
  宣言すると文字列名は死んだまま共存し、部品が
  それぞれのコードポイントへ入ります。
- **名前の罠は両方向です。** 文字・書体名
  `myanmarka`／`myanmarkha`／`myanmarga`／
  `myanmarnga`／`myanmarca`／`myanmarna`／
  `myanmama`／`burmeseka`／`letterka`／`ka-myanmar`／
  `myanmar-ka`／`kamyanmar`／`myanmar`／`burmese`／
  `myanmarletterka`／`MyanmarKa`／`MYANMARKA` と裸の
  転写 `ka`／`kha`／`ga`／`gha`／`nga`／`ca`／
  `cha`／`ja`／`jha`／`nya`／`nnya`／`tta`／
  `ttha`／`dda`／`ddha`／`nna`／`ta`／`tha`／`da`／
  `dha`／`na`／`pa`／`pha`／`ba`／`bha`／`ma`／
  `ya`／`ra`／`la`／`wa`／`sa`／`ha`／`lla`／
  `shana`／`mone`／`greatsa`、母音・記号名
  `vowelsigntallaa`／`vowelsignaa`／`vowelsigni`／
  `vowelsignii`／`vowelsignu`／`vowelsignuu`／
  `vowelsigne`／`vowelsignai`／`aasign`／`isign`／
  `usign`／`esign`／`anusvara`／`dotbelow`／
  `visarga`／`virama`／`asat`／`medialya`／
  `medialra`／`medialwa`／`medialha`／
  `consonantsignmedialya`／`kinzi`／`signvirama`／
  `signasat`／`signanusvara`／`signdotbelow`／
  `signvisarga`／`littlesection`／`locative`／
  `completed`／`aforementioned`／`genitive`／
  `symbolgenitive`／`shanone`／`shanexclamation`／
  `tone1`／`hathi`、数字・通貨名
  `myanmardigitzero`／`myanmarzero`／
  `myanmardigitone`／`digitzero`／`kyat`／
  `kyatsign`／`myanmarkyat`／`currencykyat`／`pya`／
  `shandigitzero`、`uni1000`／`u1000`／`uni1001`／
  `uni102D`／`uni1039`／`uni103A`／`uni1040`／
  `uni104B` は警告なしで生成されても cmap に
  入りません。死に名前 `kyat` は字面 `က` の隣で
  共存します。一方単独の母音文字 `a`／`e`／`i`／
  `o`／`u` は ASCII へ入ります。`a` と字面 `အ`、
  `e` と `ဧ`、`i` と `ဣ`、`o` と `ဩ`、`u` と `ဥ`
  は共存し cmap に U+0061 と U+1021、U+0065 と
  U+1027、U+0069 と U+1023、U+006F と U+1029、
  U+0075 と U+1025 が並びます。数字名 `zero`〜`nine`
  は U+0030〜U+0039 へ入りミャンマー数字ではなく、
  `period`／`comma`／`hyphen`／`asterisk`／`bar`／
  `slash`／`bracketleft`／`bracketright`／
  `parenleft`／`parenright`／`backslash`／
  `ellipsis`／`colon` は U+002E／U+002C／U+002D／
  U+002A／U+007C／U+002F／U+005B／U+005D／U+0028／
  U+0029／U+005C／U+2026／U+003A へ入ります。
  `period` と字面 `။`、`comma` と字面 `၊`、`zero` と
  字面 `၀` は共存します。記号名のうち `section`
  だけは死なず U+00A7 へ入り section `။`（U+104B）
  ではなく、字面 `။` と共存して cmap に U+00A7 と
  U+104B が並びます。バインドされるミャンマー文字は
  字面だけです（cmap は Format 4／12 とも）。post 名は
  `uni1000` 等になりますが、`glyph("uni1000")` と
  字面 `က` の両宣言は post 名衝突で `TH050` です。
  死に名前 `myanmarka` は字面 `က` の隣で共存し、
  接尾辞付き字面 `က.alt`／`က.mark`／`က.sub`／
  `က.blwf`／`က.pstf`／`က.vert`／`က.abvm`／`မ.alt`
  は入らず post 名 `_1000.alt`／`_1000.mark`／
  `_1000.sub`／`_1000.blwf`／`_1000.pstf`／
  `_1000.vert`／`_1000.abvm`／`_1019.alt` です。
  `က.alt` は字面 `က` と共存します。同じ字面の
  二重宣言は `TH050` です。
- ブロックの残りも字面で入ります。ミャンマー文字
  ブロック U+1000〜U+109F の160件全て（未割り当ての
  隙間なし）は入ります（3回に分けて実測）。送り幅は
  自動では付きません。`က`／母音記号 i `ိ`／u `ု`／
  dot below `့`／aa `ာ`／前置母音 e `ေ`／virama
  `္`／asat `်`／medial ya `ျ`／数字ゼロ `၀` を
  `metrics` なしで幅800・lsb 150 の輪郭で宣言すると
  全て送り幅1100になり、結合する母音記号・
  dot below・virama・asat・medial ya にも送り幅0は
  付きません。U+200B（ZWSP）／U+200C／U+200D は字面で
  入りますが `zwsp`／`zwnj`／`zwj` は入りません。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 は、`က` 単独でどちらも0
  （母音記号 i・virama・section `။`・数字ゼロ・
  shan exclamation 単独でも0／0）、`space` 単独で
  範囲ビット 0x1 とコードページ0、ラテン `A` 単独で
  0x1 とコードページ 0x20000001 です。範囲ビットは
  `space` 由来で、ミャンマー文字のコードページ
  ビットは立ちません。
- **`metrics` 省略は非対称な `မ` だけずれます。**
  全省略でも生成され、対称な送り幅は再現されます
  が、`မ`（lsb／rsb 200／240）は1200から1160へ
  落ちます。送り幅4096は `TH202`、700は
  `TH201`＋`TH202` でどちらも生成されます。
- **`Baseline` は `ဂ` で止まります。** `Baseline` は
  `က`／`ခ`／`င`／`စ`／`န`／`မ` で受け付けられ
  （6種とも `Contour[0].Extremes.Bottom` の代替可。
  左部が y = 260 止まりの `ခ` でも右縦棒が y = 0 に
  届くため可、中央が −420 まで下りる `န` でも両側の
  縦棒が y = 0 で終わるため可）、下端360で吊り下がる
  `ဂ` では `TH004` です。`CapHeight` は上端1720が
  `head.yMax` になる `က` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1560の
  他は `TH004` です。それでも `OS/2` の
  `sCapHeight` は0のままです。`XHeight` と
  `Descender` は7種全て `TH004` です（`Descender`
  は −420 の `န` でも）。`HorizontalBar.Middle` は
  `န`／`မ` で受け付けられ
  （`Contour[0].Extremes.Bottom` の代替可）、
  `က`／`ခ`／`ဂ` は `TH068`、`င`／`စ` は `TH004`
  です（歯が基部バーの上にあり上バーが分離している
  `စ` でも）。`VerticalPair.Leftmost` は7種全てで
  受け付けられ、`Contour[0].Extremes.Left` の代替
  にもなります。扱いを揃えるなら全輪郭を
  `Extremes` の Left／Bottom／Top で拘束して
  ください。
- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
  ありません。実シェーパでの kinzi、virama の重ね、
  asat の末子音、medial の付着、母音記号の配置と
  前置母音の並べ替え、anusvara／dot below／visarga、
  ZWSP での単語区切り、フォールバックと、
  ラスタライザでの描画は未検証です。

### シンハラ文字（`ක`／`ක්‍ෂ`／`කි`）で詰まる

実例は 
[`../examples/sinhala-letters.tsharp`](../examples/sinhala-letters.tsharp)
（字面の `ක`／`ඛ`／`ග`／`ඞ`／`ච`／`න`／`ම`。輪郭は 
[`../examples/outline-sinhala.json`](../examples/outline-sinhala.json)）
で、次を実測しています。

- **al-lakuna 結合字・前置母音・母音記号の配置は行われません。**
  7文字は U+0D9A／U+0D9B／U+0D9C／U+0D9E／U+0DA0／U+0DB1／U+0DB8
  へ入るだけで、出力に GSUB／GPOS／GDEF はないため al-lakuna `්`
  （U+0DCA）での子音の結合、ZWJ 付き結合字 `ක්‍ෂ`（kssa）／
  `ත්‍ර`（rakaransaya）／`ක්‍ර`／`ක්‍ය`（yansaya）／`ර්‍ක`（
  repaya）の形成、前置母音記号 kombuva `ෙ`（U+0DD9）／diga 
  kombuva `ේ`（U+0DDA）／kombu deka `ෛ`（U+0DDB）と二部構成の 
  kombuva haa aela-pilla `ො`（U+0DDC）の並べ替え、上下・周囲の母
  音記号の配置、anusvaraya `ං`（U+0D82）／visargaya `ඃ`（U+0D83）／
  candrabindu `ඁ`（U+0D81）の適用はこのフォントでは行われません
  （実測）。他の形は別々に入り、`ක`／`ඛ`／独立母音 ayanna `අ`／
  aayanna `ආ`／aeyanna `ඇ`／iyanna `ඉ`／uyanna `උ`／eyanna `එ`／
  oyanna `ඔ`／母音記号 aela-pilla `ා`／ketti aeda-pilla `ැ`／
  ketti is-pilla `ි`／diga is-pilla `ී`／ketti paa-pilla `ු`／
  diga paa-pilla `ූ`／gaetta-pilla `ෘ`／kombuva `ෙ`／diga 
  kombuva `ේ`／kombu deka `ෛ`／kombuva haa aela-pilla `ො`／
  kombuva haa diga aela-pilla `ෝ`／kombuva haa gayanukitta `ෞ`／
  gayanukitta `ෟ`／anusvaraya `ං`／visargaya `ඃ`／candrabindu 
  `ඁ`／al-lakuna `්`／lith 数字ゼロ `෦`／kunddaliya `෴` を並べて
  宣言するとそれぞれのコードポイントへ入ります。文字列をグリフ名
  に書いても入らず、`කා`／`කි`／`කී`／`කු`／`කූ`／`කෙ`／`කේ`／
  `කෛ`／`කො`／`කෝ`／`කෞ`／`කැ`／`කෑ`／`කෘ`／`කං`／`කඃ`／`ක්`／
  `ක්ක`／`ක්‍ක`／`ක්‍ෂ`／`ත්‍ර`／`ක්‍ර`／`ක්‍ය`／`ර්‍ක`／`ර්‍ය`／
  `ක‍ි`／`කෟ`／`කෲ` は post 名 `_0D9A_0DCF`／`_0D9A_0DD2`／
  `_0D9A_0DD3`／`_0D9A_0DD4`／`_0D9A_0DD6`／`_0D9A_0DD9`／
  `_0D9A_0DDA`／`_0D9A_0DDB`／`_0D9A_0DDC`／`_0D9A_0DDD`／
  `_0D9A_0DDE`／`_0D9A_0DD0`／`_0D9A_0DD1`／`_0D9A_0DD8`／
  `_0D9A_0D82`／`_0D9A_0D83`／`_0D9A_0DCA`／`_0D9A_0DCA_0D9A`／
  `_0D9A_0DCA_200D_0D9A`／`_0D9A_0DCA_200D_0DC2`／
  `_0DAD_0DCA_200D_0DBB`／`_0D9A_0DCA_200D_0DBB`／
  `_0D9A_0DCA_200D_0DBA`／`_0DBB_0DCA_200D_0D9A`／
  `_0DBB_0DCA_200D_0DBA`／`_0D9A_200D_0DD2`／`_0D9A_0DDF`／
  `_0D9A_0DF2` の死にグリフです。部品は別々に入ります。`කා` を 
  `ක` と `ා`、`කි` を `ක` と `ි`、`කෙ` を `ක` と `ෙ`、`කො` を 
  `ක` と `ො`、`ක්` を `ක` と `්`、`ක්ක` を `ක` と `්`、`ක්‍ෂ` を
  `ක` と `්` と `ෂ`、`ත්‍ර` を `ත` と `්` と `ර`、`ර්‍ක` を `ර` 
  と `්` と `ක`、`කං` を `ක` と `ං` の隣に宣言すると文字列名は死
  んだまま共存し、部品がそれぞれのコードポイントへ入ります（実測）。

- **名前の罠は両方向です。** 文字・書体名 `sinhalaka`／
  `sinhalakha`／`sinhalaga`／`sinhalanga`／`sinhalaca`／
  `sinhalana`／`sinhalama`／`sinhaleseka`／`letterka`／
  `ka-sinhala`／`sinhala-ka`／`kasinhala`／`sinhala`／
  `sinhalese`／`sinhalaletterka`／`SinhalaKa`／`SINHALAKA` と裸
  の転写 `ka`／`kha`／`ga`／`gha`／`nga`／`ca`／`cha`／`ja`／
  `jha`／`nya`／`tta`／`ttha`／`dda`／`ddha`／`nna`／`ta`／`tha`／
  `da`／`dha`／`na`／`pa`／`pha`／`ba`／`bha`／`ma`／`ya`／`ra`／
  `la`／`va`／`sa`／`ha`／`lla`、Unicode 名由来 `fa`／
  `alpapraanakayanna`／`kayanna`／`gayanna`／`mayanna`／
  `nayanna`／`cayanna`／`ayanna`／`aayanna`／`aeyanna`／`iyanna`／
  `uyanna`／`eyanna`／`oyanna`／`kantajanaasikyaya`／
  `sanyakagayanna`／`ambabayanna`、母音・記号名 `aelapilla`／
  `aedapilla`／`ketiaedapilla`／`digaaedapilla`／`ispilla`／
  `ketiispilla`／`digaispilla`／`paapilla`／`ketipaapilla`／
  `digapaapilla`／`kombuva`／`digakombuva`／`kombudeka`／
  `kombuvahaaaelapilla`／`gayanukitta`／`digagayanukitta`／
  `gaettapilla`／`digagaettapilla`／`allakuna`／`al-lakuna`／
  `signallakuna`／`virama`／`anusvaraya`／`visargaya`／
  `candrabindu`／`signanusvaraya`／`signvisargaya`／
  `signcandrabindu`／`vowelsignaelapilla`／`vowelsignkombuva`／
  `vowelsignispilla`／`vowelsignpaapilla`／`aasign`／`isign`／
  `usign`／`esign`／`osign`／`anusvara`／`visarga`／`kunddaliya`／
  `punctuationkunddaliya`／`repaya`／`yansaya`／`rakaransaya`／
  `bandi`／`touching`／`conjunct`／`halant`、数字・通貨名 
  `sinhaladigitzero`／`sinhalalithdigitzero`／`lithdigitzero`／
  `lithzero`／`sinhalazero`／`digitzero`／`rupee`／`rupees`／
  `srilankanrupee`／`rs`／`cents`、`uni0D9A`／`u0D9A`／`uni0D9B`／
  `uni0DCA`／`uni0DCF`／`uni0DD9`／`uni0DE6`／`uni0DF4` は警告な
  しで生成されても cmap に入りません。死に名前 `rupee` は字面 
  `ක` の隣で共存します。一方単独の母音文字 `a`／`e`／`i`／`o`／
  `u` は ASCII へ入ります。`a` と字面 `අ`、`e` と `එ`、`i` と 
  `ඉ`、`o` と `ඔ`、`u` と `උ` は共存し cmap に U+0061 と U+0D85、
  U+0065 と U+0D91、U+0069 と U+0D89、U+006F と U+0D94、U+0075 
  と U+0D8B が並びます。数字名 `zero`〜`nine` は U+0030〜U+0039 
  へ入り lith 数字ではなく、`period`／`comma`／`hyphen`／
  `asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`／
  `parenleft`／`parenright`／`backslash`／`ellipsis`／`colon` は
  U+002E／U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／U+005D／
  U+0028／U+0029／U+005C／U+2026／U+003A へ入ります。`period` と
  字面 `෴`、`zero` と字面 `෦` は共存します。通貨名のうち `cent` 
  だけは死なず U+00A2 へ入りシンハラのセントではなく、字面 `ක` 
  と共存して cmap に U+00A2 と U+0D9A が並びます。バインドされる
  シンハラ文字は字面だけです（cmap は Format 4／12 とも）。post 
  名は `uni0D9A` 等になりますが、`glyph("uni0D9A")` と字面 `ක` 
  の両宣言は post 名衝突で `TH050` です。死に名前 `sinhalaka` は
  字面 `ක` の隣で共存し、接尾辞付き字面 `ක.alt`／`ක.mark`／
  `ක.half`／`ක.blws`／`ක.abvs`／`ක.pstf`／`ක.pres`／`ම.alt` は入
  らず post 名 `_0D9A.alt`／`_0D9A.mark`／`_0D9A.half`／
  `_0D9A.blws`／`_0D9A.abvs`／`_0D9A.pstf`／`_0D9A.pres`／
  `_0DB8.alt` です。`ක.alt` は字面 `ක` と共存します。同じ字面の
  二重宣言は `TH050` です。

- **ブロックの残りも字面で入ります。** シンハラ文字ブロック 
  U+0D80〜U+0DFF の128件全て（未割り当ての隙間も含む）は 
  `uniXXXX` の post 名で入ります（U+0D80〜U+0DBF、U+0DC0〜U+0DFF
  の2回に分けて実測）。送り幅は自動では付かず、`ක`／母音記号 
  ketti is-pilla `ි`／ketti paa-pilla `ු`／間隔のある aela-pilla
  `ා`／前置母音 kombuva `ෙ`／al-lakuna `්`／anusvaraya `ං`／lith
  数字ゼロ `෦`／kunddaliya `෴`／ketti aeda-pilla `ැ` を 
  `metrics` なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅
  1100です（実測）。結合する母音記号・al-lakuna・anusvaraya にも
  送り幅0は付きません。U+200B（ZWSP）／U+200C／U+200D は字面で入
  りますが `zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と 
  `ulCodePageRange` 0／0 について、分離実測では `ක` 単独でどちら
  も0（母音記号 ketti is-pilla・al-lakuna・kunddaliya・lith 数字
  ゼロ・anusvaraya 単独でも0／0）、`space` 単独で範囲ビット 0x1、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001 です（実測）。
  範囲ビットは `space` 由来です。シンハラ文字のコードページビッ
  トは立ちません。

- **`metrics` 省略は非対称な `ම` だけずれます。** 全て省略しても
  警告なしで生成され、他の送り幅は再現されますが、非対称な `ම`（
  lsb／rsb 200／230）だけ送り幅が1200から1170へ落ちます（実測）。
  `ම` の送り幅4096は `TH202`、700は `TH201`＋`TH202` で生成はさ
  れます（実測）。

- **`Baseline` は `ග` で止まります。** `Baseline` は `ක`／`ඛ`／
  `ඞ`／`ච`／`න`／`ම` で受け付けられ（6種とも 
  `Contour[0].Extremes.Bottom` の代替可。左部が y = 280 止まりの
  `ඛ` でも右縦棒が y = 0 に届くため可、中央が −400 まで下りる 
  `න` でも両側の縦棒が y = 0 で終わるため可）、下端380で吊り下が
  る `ග` では `TH004` です（実測）。`CapHeight` は上端1740が 
  `head.yMax` になる `ක` だけ受け付け（`Contour[0].Extremes.Top`
  の代替可）、上端1580の他は `TH004` で、`sCapHeight` は0のまま
  です。`XHeight`／`Descender` は7種全て `TH004` です（
  `Descender` は −400 の `න` でも）。`HorizontalBar.Middle` は 
  `න`／`ම` で可（`Contour[0].Extremes.Bottom` の代替可）で、`ක`／
  `ඛ`／`ග` は `TH068`、`ඞ`／`ච` は `TH004`、
  `VerticalPair.Leftmost` は7種全てで可で 
  `Contour[0].Extremes.Left` の代替にもなります（実測）。扱いを
  揃えるなら全輪郭を `Extremes` の Left／Bottom／Top で拘束して
  ください。

- 出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。実シ
  ェーパでの al-lakuna 結合字（ZWJ 有無とも）、rakaransaya／
  yansaya／repaya、前置母音記号の並べ替えと二部構成母音記号、母
  音記号の配置、anusvaraya／visargaya／candrabindu、フォールバッ
  クと、ラスタライザでの見え方は未検証です。

### マラヤーラム文字（`ക`／`ന്‍`／`കി`）で詰まる

実例は
[`../examples/malayalam-letters.tsharp`](../examples/malayalam-letters.tsharp)（字面の `ക`／`ഖ`／`ഗ`／`ങ`／
`ച`／`ന`／`മ`。輪郭は
[`../examples/outline-malayalam.json`](../examples/outline-malayalam.json)）で、次を実測しています。

- **chandrakkala の結合字・chillu・dot reph・前置母音・母音記号の配
  置は行われません。** 7文字は U+0D15／U+0D16／U+0D17／U+0D19／U+0D1A
  ／U+0D28／U+0D2E へ入るだけで、出力に GSUB／GPOS／GDEF はないため
  virama（chandrakkala）`്`（U+0D4D）での子音の結合、子音+virama+ZWJ
  からの chillu 形成（`ന്‍`／`ര്‍`／`ല്‍`／`ള്‍`／`ണ്‍`／`ക്‍`）と原子
  chillu 文字の扱い、dot reph `ൎ`（U+0D4E）の処理、前置母音記号 e `െ`
  （U+0D46）／ee `േ`（U+0D47）／ai `ൈ`（U+0D48）と二部構成の o `ൊ`（
  U+0D4A）／oo `ോ`（U+0D4B）／au `ൌ`（U+0D4C）の並べ替え、上下・周囲の
  母音記号の配置、anusvara `ം`（U+0D02）／visarga `ഃ`（U+0D03）／
  candrabindu `ഁ`（U+0D01）の適用はこのフォントでは行われません（実測
  ）。シェーピングはテキストエンジン側の仕事で、未検証です。他の形は別
  々に入ります。`ക`／`ഖ`／独立母音 a `അ`（U+0D05）／aa `ആ`（U+0D06）／
  i `ഇ`（U+0D07）／u `ഉ`（U+0D09）／e `എ`（U+0D0E）／o `ഒ`（U+0D12）／
  母音記号 aa `ാ`（U+0D3E）／i `ി`（U+0D3F）／ii `ീ`（U+0D40）／u `ു`
  （U+0D41）／uu `ൂ`（U+0D42）／vocalic r `ൃ`（U+0D43）／e `െ`（U+0D46
  ）／ee `േ`（U+0D47）／ai `ൈ`（U+0D48）／o `ൊ`（U+0D4A）／oo `ോ`（
  U+0D4B）／au `ൌ`（U+0D4C）／au length mark `ൗ`（U+0D57）／anusvara
  `ം`（U+0D02）／visarga `ഃ`（U+0D03）／candrabindu `ഁ`（U+0D01）／
  virama（chandrakkala）`്`（U+0D4D）／dot reph `ൎ`（U+0D4E）／chillu
  n `ൻ`（U+0D7B）／chillu rr `ർ`（U+0D7C）／chillu l `ൽ`（U+0D7D）／
  chillu ll `ൾ`（U+0D7E）／chillu k `ൿ`（U+0D7F）／数字ゼロ `൦`（
  U+0D66）／date mark `൹`（U+0D79）／fraction one half `൴`（U+0D74）／
  para `൏`（U+0D4F） を並べて宣言するとそれぞれのコードポイントへ入り
  ます（実測）。文字列をそのままグリフ名に書いても入らず、`കാ`／`കി`／
  `കീ`／`കു`／`കൂ`／`കൃ`／`കെ`／`കേ`／`കൈ`／`കൊ`／`കോ`／`കൌ`／`ക`+au
  length mark（U+0D15 U+0D57）／`കം`／`കഃ`／`ക്`／`ക്ക`／`ക്ഷ`／`ങ്ക`
  ／`മ്പ`／`ന്റ`／ZWJ 付き chillu 文字列 `ന്‍`／`ര്‍`／`ല്‍`／`ള്‍`／
  `ണ്‍`／`ക്‍`／`ര്‍ക`／dot reph+`ക` `ൎക`／`ക`+ZWJ+`ി`（U+0D15 U+200D
  U+0D3F） は post 名 `_0D15_0D3E`／`_0D15_0D3F`／`_0D15_0D40`／
  `_0D15_0D41`／`_0D15_0D42`／`_0D15_0D43`／`_0D15_0D46`／`_0D15_0D47`
  ／`_0D15_0D48`／`_0D15_0D4A`／`_0D15_0D4B`／`_0D15_0D4C`／
  `_0D15_0D57`／`_0D15_0D02`／`_0D15_0D03`／`_0D15_0D4D`／
  `_0D15_0D4D_0D15`／`_0D15_0D4D_0D37`／`_0D19_0D4D_0D15`／
  `_0D2E_0D4D_0D2A`／`_0D28_0D4D_0D31`／`_0D28_0D4D_200D`／
  `_0D30_0D4D_200D`／`_0D32_0D4D_200D`／`_0D33_0D4D_200D`／
  `_0D23_0D4D_200D`／`_0D15_0D4D_200D`／`_0D30_0D4D_200D_0D15`／
  `_0D4E_0D15`／`_0D15_200D_0D3F` の死にグリフです（実測）。部品は別々
  に入ります。`കാ` を `ക` と `ാ`、`കി` を `ക` と `ി`、`കെ` を `ക` と
  `െ`、`കൊ` を `ക` と `ൊ`、`ക്` を `ക` と `്`、`ക്ക` を `ക` と `്`、
  `ക്ഷ` を `ക` と `്` と `ഷ`、ZWJ 付き chillu 文字列 `ന്‍` を原子
  chillu `ൻ`、`ൎക` を `ൎ` と `ക`、`കം` を `ക` と `ം` の隣に宣言すると
  文字列名は死んだまま共存し、部品（と原子 chillu）がそれぞれのコード
  ポイントへ入ります（実測）。

- **名前の罠は両方向です。** 文字・書体名・裸の転写 `malayalamka`／
  `malayalamkha`／`malayalamga`／`malayalamnga`／`malayalamca`／
  `malayalamna`／`malayalamma`／`letterka`／`ka-malayalam`／
  `malayalam-ka`／`kamalayalam`／`malayalam`／`malayalee`／
  `malayalamletterka`／`MalayalamKa`／`MALAYALAMKA`／`ka`／`kha`／`ga`
  ／`gha`／`nga`／`ca`／`cha`／`ja`／`jha`／`nya`／`tta`／`ttha`／
  `dda`／`ddha`／`nna`／`ta`／`tha`／`da`／`dha`／`na`／`nnna`／`pa`／
  `pha`／`ba`／`bha`／`ma`／`ya`／`ra`／`rra`／`la`／`lla`／`llla`／
  `va`／`sha`／`ssa`／`sa`／`ha`／`ttta`、母音・記号・chillu 名
  `aasign`／`isign`／`iisign`／`usign`／`uusign`／`vocalicrsign`／
  `esign`／`eesign`／`aisign`／`osign`／`oosign`／`ausign`／
  `aulengthmark`／`vowelsignaa`／`vowelsigni`／`vowelsigne`／
  `vowelsigno`／`chandrakkala`／`virama`／`signvirama`／`anusvara`／
  `visarga`／`candrabindu`／`combininganusvaraabove`／`signanusvara`／
  `signvisarga`／`signcandrabindu`／`dotreph`／`reph`／`letterdotreph`
  ／`chillu`／`chillunn`／`chillun`／`chillurr`／`chillul`／`chillull`
  ／`chilluk`／`chillum`／`chilluy`／`chillulll`／`letterchillun`／
  `avagraha`／`signavagraha`／`verticalbarvirama`／`circularvirama`／
  `para`／`signpara`／`datemark`、数字・分数・通貨・uni 名
  `malayalamdigitzero`／`digitzero`／`malayalamzero`／`numberten`／
  `numberhundred`／`numberthousand`／`malayalamfractiononehalf`／
  `fractiononehalf`／`fractiononequarter`／`rupee`／`rupees`／
  `indianrupee`／`rupeesymbol`／`rs`／`cents`／`uni0D15`／`u0D15`／
  `uni0D16`／`uni0D4D`／`uni0D3E`／`uni0D46`／`uni0D7B`／`uni0D4E`／
  `uni0D66`／`uni0D79` は全て cmap に入らない死にグリフです（実測）。
  `rupee` も入らず、死に名前 `rupee` は字面 `ക` の隣に共存します（実測
  ）。一方単独の母音文字 `a`／`e`／`i`／`o`／`u` は入りますが、行き先
  はマラヤーラムの独立母音ではなく ASCII のコードポイントです（実測）
  。`a` を字面 `അ`、`e` を `എ`、`i` を `ഇ`、`o` を `ഒ`、`u` を `ഉ` の
  隣に宣言すると共存し、cmap には U+0061 と U+0D05、U+0065 と U+0D0E、
  U+0069 と U+0D07、U+006F と U+0D12、U+0075 と U+0D09 が並びます（実
  測）。数字名 `zero`〜`nine` も U+0030〜U+0039 へ入り、マラヤーラム数
  字 U+0D66〜U+0D6F ではありません。`period`／`comma`／`hyphen`／
  `asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`／
  `parenleft`／`parenright`／`backslash`／`ellipsis`／`colon` は
  U+002E／U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／U+005D／
  U+0028／U+0029／U+005C／U+2026／U+003A へ入り、date mark `൹`（U+0D79
  ）ではありません（実測）。`period` と字面 `൹`、`zero` と字面 `൦` は
  共存し、cmap に U+002E と U+0D79、U+0030 と U+0D66 が並びます（実測
  ）。通貨名・分数名は死なず他所へ入ります。`cent` は U+00A2 へ入りマ
  ラヤーラムのセントではなく、字面 `ക` と共存して cmap に U+00A2 と
  U+0D15 が並びます（実測）。`onequarter`／`onehalf`／`threequarters`
  ／`oneeighth`／`fraction` は U+00BC／U+00BD／U+00BE／U+215B／U+2044
  へ入りマラヤーラムの分数ではなく、`onequarter` と字面 `൳`、`onehalf`
  と字面 `൴`、`threequarters` と字面 `൵` は共存して cmap に U+00BC と
  U+0D73、U+00BD と U+0D74、U+00BE と U+0D75 が並びます（実測）。マラ
  ヤーラム文字のコードポイントへ入るのは字面だけで、post 名は
  `uni0D15`／`uni0D16`／`uni0D17`／`uni0D19`／`uni0D1A`／`uni0D28`／
  `uni0D2E` になります（読み戻し実測）。つまり `uni0D15` は字面 `ക` の
  行き先であって宣言して届く名前ではなく、`glyph("uni0D15")` と字面
  `ക` の両宣言は post 名の衝突で `TH050` です（実測）。死に名前
  `malayalamka` は字面 `ക` の隣に警告なしで共存します（実測）。接尾辞
  付き字面 `ക.alt`／`ക.mark`／`ക.half`／`ക.blws`／`ക.abvs`／`ക.pstf`／
  `ക.pres`／`മ.alt` も入らず post 名は `_0D15.alt`／`_0D15.mark`／
  `_0D15.half`／`_0D15.blws`／`_0D15.abvs`／`_0D15.pstf`／`_0D15.pres`
  ／`_0D2E.alt` です（実測）。`ക.alt` は字面 `ക` と共存します（実測）
  。同じ字面の二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** マラヤーラム文字ブロック
  U+0D00〜U+0D7F の128件全て（未割り当ての隙間も含む）は `uniXXXX` の
  post 名で入ります（U+0D00〜U+0D3F、U+0D40〜U+0D7F の2回に分けて実測
  ）。送り幅はコードポイントから自動では付きません。`ക`／母音記号 i
  `ി`／u `ു`／間隔のある aa `ാ`／前置母音 e `െ`／virama `്`／anusvara
  `ം`／数字ゼロ `൦`／date mark `൹`／chillu n `ൻ` を `metrics` なしで幅
  800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実測）。結合する
  母音記号・virama・anusvara にもカテゴリ由来の送り幅0は付かず、送り幅
  0は `metrics` に明示する必要があります。chillu は ZWJ の有無で形が変
  わるため制御文字が問題になります。U+200B（ZWSP）／U+200C／U+200D は
  字面で入りますが `zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測では `ക` 単独でどちらも0（
  母音記号 i・virama・date mark・数字ゼロ・anusvara・chillu n・dot
  reph 単独でも0／0）、`space` 単独で範囲ビット 0x1、ラテン `A` 単独で
  0x1 とコードページ 0x20000001 です（実測）。範囲ビットは `space` 由
  来です。マラヤーラム文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `മ` だけずれます。** 全て省略しても警告
  なしで生成され、他の送り幅は再現されますが、非対称な `മ`（lsb／rsb
  200／230）だけ送り幅が1200から1170へ落ちます（実測）。`മ` の送り幅
  4096は `TH202`、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ക`／
  `ഖ`／`ങ`／`ച`／`ന`／`മ` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が y = 280 止まりの `ഖ`
  でも右縦棒が y = 0 に届くため可、中央が −400 まで下りる `ന` でも両側
  の縦棒が y = 0 で終わるため可）、下端380で吊り下がる `ഗ` では
  `TH004` です（実測）。`CapHeight` は上端1740が `head.yMax` になる
  `ക` だけ受け付け（`Contour[0].Extremes.Top` の代替可）、上端1580の他
  は `TH004` で、`sCapHeight` は0のままです。`XHeight`／`Descender` は
  7種全て `TH004` です（`Descender` は −400 の `ന` でも）。
  `HorizontalBar.Middle` は `ന`／`മ` で可（
  `Contour[0].Extremes.Bottom` の代替可）で、`ക`／`ഖ`／`ഗ` は `TH068`
  、`ങ`／`ച` は `TH004`、`VerticalPair.Leftmost` は7種全てで可で
  `Contour[0].Extremes.Left` の代替にもなります（実測）。例では全輪郭
  を `Extremes` の Left／Bottom／Top で拘束して扱いを揃えています。

- 読み戻して確認した値: グリフ順は
  `['.notdef', 'uni0D15', 'uni0D16', 'uni0D17', 'uni0D19', 'uni0D1A', 'uni0D28', 'uni0D2E', 'space']`
  、cmap は Format 4／12 とも U+0020 とマラヤーラム7件の8件、外接矩形
  は `ക` (200, 0, 1000, 1740)、`ഖ` (200, 0, 1000, 1580)、`ഗ` (200, 380
  , 1000, 1580)、`ങ` (200, 0, 1000, 1580)、`ച` (200, 0, 1000, 1580)、
  `ന` (200, −400, 1000, 1580)、`മ` (200, 0, 970, 1580)、命令長はグリフ
  順に26／26／14／14／26／14／14バイト、`hmtx` は7文字とも (1200, 200)
  、`space` (512, 0) です。`head` 矩形は (100, −400, 1000, 1740)（xMin
  は `.notdef`、yMin は `ന`、xMax は幅1000の文字、yMax は `ക` 由来）、
  `hhea` の ascent／descent 1740／−400、`advanceWidthMax` 1200、`OS/2`
  の `sTypoAscender`／`sTypoDescender` 1740／−400、`usWinAscent`／
  `usWinDescent` 1740／400で、`sxHeight` と `sCapHeight` はどちらも0で
  す。出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。全体チ
  ェックサムは `0xB1B0AFBA`（1548バイト）です。実シェーパでの
  chandrakkala の結合字、ZWJ 付き chillu 形成と原子 chillu、dot reph、
  前置母音記号の並べ替えと二部構成母音記号、母音記号の配置、anusvara／
  visarga／candrabindu、フォールバックと、ラスタライザでの見え方は未検
  証です。

### チェロキー文字（`Ꭰ`／`ꭰ`／`Ꭶ`）で詰まる

実例は [`../examples/cherokee-letters.tsharp`](
../examples/cherokee-letters.tsharp)（字面の `Ꭰ`／`Ꭱ`／`Ꭲ`／`Ꭳ`／`Ꭴ`／
`Ꭵ`／`Ꭶ`。輪郭は [`../examples/outline-cherokee.json`](
../examples/outline-cherokee.json)）で、次を実測しています。

- **大文字・小文字の変換も音節の分解も行われません。** 7文字は U+13A0／
  U+13A1／U+13A2／U+13A3／U+13A4／U+13A5／U+13A6 へ入るだけで、出力に
  GSUB／GPOS／GDEF はないため、大文字を宣言しても小文字 `ꭰ`／`ꭱ`／`ꭲ`／
  `ꭳ`／`ꭴ`／`ꭵ`／`ꭶ`（U+AB70〜U+AB76）は付いて来ず、逆に小文字だけを宣言
  しても大文字は入りません（単独宣言の cmap で実測）。小文字の置き場所も
  一様ではなく、a〜ya の小文字はチェロキー補助ブロック U+AB70〜U+ABBF、
  ye〜mv の小文字 `ᏸ`／`ᏹ`／`ᏺ`／`ᏻ`／`ᏼ`／`ᏽ` は大文字と同じブロックの
  U+13F8〜U+13FD です。音節文字 `Ꭶ`（ga）が子音と母音へ分解されることも、
  母音なしの `Ꮝ`（s、U+13CD）や結合アクセント（U+0301）の配置、ZWJ／ZWNJ
  での結合もこのフォントでは行われません（実測）。大小変換とシェーピング
  はテキストエンジン側の仕事で、未検証です。他の形は別々に入ります。`Ꭰ`／
  `Ꭱ`／小文字 a `ꭰ`（U+AB70）／e `ꭱ`（U+AB71）／i `ꭲ`（U+AB72）／o `ꭳ`（
  U+AB73）／u `ꭴ`（U+AB74）／v `ꭵ`（U+AB75）／ga `ꭶ`（U+AB76）／ka `Ꭷ`（
  U+13A7）／ge `Ꭸ`（U+13A8）／gi `Ꭹ`（U+13A9）／go `Ꭺ`（U+13AA）／gu `Ꭻ`
  （U+13AB）／gv `Ꭼ`（U+13AC）／s `Ꮝ`（U+13CD）／小文字 s `ꮝ`（U+AB9D）／
  ye `Ᏸ`（U+13F0）／yi `Ᏹ`（U+13F1）／yo `Ᏺ`（U+13F2）／yu `Ᏻ`（U+13F3）／
  yv `Ᏼ`（U+13F4）／mv `Ᏽ`（U+13F5）／小文字 ye `ᏸ`（U+13F8）／yi `ᏹ`（
  U+13F9）／yo `ᏺ`（U+13FA）／yu `ᏻ`（U+13FB）／yv `ᏼ`（U+13FC）／mv `ᏽ`
  （U+13FD）を並べて宣言するとそれぞれのコードポイントへ入ります（実測）。
  文字列をそのままグリフ名に書いても入らず、`ᎠᎡ`／`ᎦᎠ`／`Ꭶꭰ`／`ꭶꭰ`／`Ꭰ`+
  結合アクセント（U+13A0 U+0301）／`Ꭶ`+結合アクセント（U+13A6 U+0301）／
  `Ꭰ`+ZWJ+`Ꭱ`（U+13A0 U+200D U+13A1）／`ᎦᎦ`／`ꭰꭱ`／`ᏍᎠ`／`ᎧᎠ`／`Ꭰ`+ZWNJ+
  `Ꭱ`（U+13A0 U+200C U+13A1）は post 名 `_13A0_13A1`／`_13A6_13A0`／
  `_13A6_AB70`／`_AB76_AB70`／`_13A0_0301`／`_13A6_0301`／
  `_13A0_200D_13A1`／`_13A6_13A6`／`_AB70_AB71`／`_13CD_13A0`／
  `_13A7_13A0`／`_13A0_200C_13A1` の死にグリフです（実測）。部品は別々に
  入ります。`ᎦᎠ` を `Ꭶ` と `Ꭰ`、`Ꭰ`+結合アクセントを `Ꭰ` と結合アクセン
  ト字面の隣に宣言すると文字列名は死んだまま共存し、部品がそれぞれのコー
  ドポイントへ入ります（実測）。大小の組も別々です。小文字 `ꭶ` と大文字
  `Ꭶ`、小文字 `ꭰ` と大文字 `Ꭰ`、小文字 `ᏸ` と大文字 `Ᏸ` は共存して cmap
  に U+AB76 と U+13A6、U+AB70 と U+13A0、U+13F8 と U+13F0 が並びます（実
  測）。

- **名前の罠は両方向です。** 文字・書体名 `cherokeea`／`cherokeee`／
  `cherokeei`／`cherokeeo`／`cherokeeu`／`cherokeev`／`cherokeega`／
  `cherokeeka`／`cherokeesmallga`／`smallga`／`letterga`／`ga-cherokee`／
  `cherokee-ga`／`gacherokee`／`cherokee`／`tsalagi`／`cherokeeletterga`／
  `CherokeeGa`／`CHEROKEEGA`／`cherokeesyllabary`／`sequoyah`／
  `cherokeesmallletterga`／`smallletterga`、裸の転写 `ga`／`ka`／`ge`／
  `gi`／`go`／`gu`／`gv`／`ha`／`he`／`hi`／`ho`／`hu`／`hv`／`la`／`le`／
  `li`／`lo`／`lu`／`lv`／`ma`／`me`／`mi`／`mo`／`na`／`hna`／`nah`／
  `ne`／`ni`／`no`／`nv`／`qua`／`que`／`qui`／`quo`／`quu`／`quv`／`sa`／
  `se`／`si`／`so`／`su`／`sv`／`da`／`ta`／`de`／`te`／`di`／`ti`／`do`／
  `du`／`dv`／`dla`／`tla`／`tle`／`tli`／`tlo`／`tlu`／`tlv`／`tsa`／
  `tse`／`tsi`／`tso`／`tsu`／`tsv`／`wa`／`we`／`wi`／`wo`／`wu`／`wv`／
  `ya`／`ye`／`yi`／`yo`／`yu`／`yv`／`mv`、数字・通貨・uni 名
  `cherokeedigitzero`／`digitzero`／`cherokeezero`／`numberten`／
  `numberhundred`／`rupee`／`rupees`／`cents`／`dollars`／`apostrophe`／`uni13A0`／
  `u13A0`／`uni13A6`／`uniAB70`／`uniAB76`／`uni13F8`／`uni13CD`／
  `uni13F5` は全て cmap に入らない死にグリフです（実測）。転写の例外は
  `mu`／`nu` で、死なずに `mu` は U+00B5、`nu` は U+03BD へ入り、字面
  `Ꮍ`（mu、U+13BD）／`Ꮔ`（nu、U+13C4）と共存してcmap に U+00B5 と U+13BD、
  U+03BD と U+13C4 が並びます（実測）。一方単独の `a`／`e`／`i`／`o`／
  `u`／`v`／`s` は入りますが、行き先はチェロキー文字ではなく ASCII の
  U+0061／U+0065／U+0069／U+006F／U+0075／U+0076／U+0073 です（実測）。
  大文字の `A`／`E`／`I`／`O`／`U`／`V`／`S` もASCII の U+0041／U+0045／
  U+0049／U+004F／U+0055／U+0056／U+0053 へ入ります（実測）。`a` を字面
  `ꭰ` とも `Ꭰ` とも、`A` を `Ꭰ`、`v` を `Ꭵ` とも `ꭵ` とも、`s` を `Ꮝ` と
  も `ꮝ` とも隣に宣言すると共存し、cmap には U+0061 と U+AB70、U+0061 と
  U+13A0、U+0041 と U+13A0、U+0076 と U+13A5、U+0076 と U+AB75、U+0073
  と U+13CD、U+0073 と U+AB9D が並びます（実測）。数字名 `zero`〜`nine`
  も U+0030〜U+0039 へ入ります。`period`／`comma`／`hyphen`／`asterisk`／
  `bar`／`slash`／`bracketleft`／`bracketright`／`parenleft`／
  `parenright`／`backslash`／`ellipsis`／`colon`／`question`／`exclam`／
  `quotedbl`／`quotesingle`／`semicolon` は U+002E／U+002C／U+002D／
  U+002A／U+007C／U+002F／U+005B／U+005D／U+0028／U+0029／U+005C／U+2026／
  U+003A／U+003F／U+0021／U+0022／U+0027／U+003B へ入ります（実測）。
  `period` と字面 `Ꭰ`、`zero` と字面 `Ꭰ` は共存して cmap に U+002E と
  U+13A0、U+0030 と U+13A0 が並びます（実測）。通貨名も死なず他所へ入り
  ます。`dollar` は U+0024、`cent` は U+00A2 へ入り、どちらも字面 `Ꭰ` と
  共存して cmap に U+0024 と U+13A0、U+00A2 と U+13A0 が並びます（実測）。
  チェロキー文字のコードポイントへ入るのは字面だけで、post 名は
  `uni13A0`／`uni13A1`／`uni13A2`／`uni13A3`／`uni13A4`／`uni13A5`／
  `uni13A6` になります（読み戻し実測）。つまり `uni13A0` は字面 `Ꭰ` の行
  き先であって宣言して届く名前ではなく、`glyph("uni13A0")` と字面 `Ꭰ` の
  両宣言は post 名の衝突で `TH050` です（実測）。死に名前 `cherokeega`／
  `ga` は字面 `Ꭶ` の隣に警告なしで共存します（実測）。接尾辞付き字面
  `Ꭰ.alt`／`Ꭰ.smcp`／`Ꭰ.case`／`Ꭰ.sups`／`Ꭰ.init`／`Ꭶ.alt`／`ꭰ.alt` も入
  らず post 名は `_13A0.alt`／`_13A0.smcp`／`_13A0.case`／`_13A0.sups`／
  `_13A0.init`／`_13A6.alt`／`_AB70.alt` です（実測）。`Ꭰ.alt` は字面
  `Ꭰ` と共存します（実測）。同じ字面の二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** チェロキー文字ブロック U+13A0〜
  U+13FF の96件全て（未割り当ての U+13F6／U+13F7／U+13FE／U+13FF も含む）
  は `uniXXXX` の post 名で入ります（U+13A0〜U+13CF、U+13D0〜U+13FF の2
  回に分けて実測）。チェロキー補助ブロック U+AB70〜U+ABBF の80件も同様で
  す（U+AB70〜U+AB97、U+AB98〜U+ABBF の2回に分けて実測）。送り幅はコード
  ポイントから自動では付きません。大文字 `Ꭰ`／小文字 `ꭰ`／大文字 `Ꭶ`／小
  文字 `ꭶ`／ye `Ᏸ`／小文字 ye `ᏸ`／s `Ꮝ`／小文字 s `ꮝ` を `metrics` なし
  で幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実測）。小文字
  だからといって小さい送り幅が自動で付くことはなく、大小で送り幅を変える
  なら `metrics` に明示する必要があります。U+200B（ZWSP）／U+200C／
  U+200D は字面で入りますが `zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0／
  0 について、分離実測では `Ꭰ` 単独でどちらも0（小文字 `ꭰ`・ye `Ᏸ`・小文
  字 ye `ᏸ`・s `Ꮝ`・小文字 s `ꮝ` 単独でも0／0）、`space` 単独で範囲ビッ
  ト 0x1、ラテン `A`／`a` 単独で 0x1 とコードページ 0x20000001 です（実
  測）。範囲ビットは `space` 由来です。チェロキー文字のコードページビッ
  トは立ちません。

- **`metrics` 省略は非対称な `Ꭶ` だけずれます。** 全て省略しても警告なし
  で生成され、他の送り幅は再現されますが、非対称な `Ꭶ`（lsb／rsb 200／
  230）だけ送り幅が1200から1170へ落ちます（実測）。`Ꭶ` の送り幅4096は
  `TH202`、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `Ꭰ`／`Ꭱ`／
  `Ꭳ`／`Ꭴ`／`Ꭵ`／`Ꭶ` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が y = 280 止まりの `Ꭱ` で
  も右縦棒が y = 0 に届くため可、中央が −400 まで下りる `Ꭵ` でも両側の縦
  棒が y = 0 で終わるため可）、下端380で吊り下がる `Ꭲ` では `TH004` です
  （実測）。`CapHeight` は上端1740が `head.yMax` になる `Ꭰ` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1580の他は `TH004` で、
  `sCapHeight` は0のままです。`XHeight`／`Descender` は7種全て `TH004`
  です（`Descender` は −400 の `Ꭵ` でも）。`HorizontalBar.Middle` は `Ꭵ`／
  `Ꭶ` で可（`Contour[0].Extremes.Bottom` の代替可）で、`Ꭰ`／`Ꭱ`／`Ꭲ` は
  `TH068`、`Ꭳ`／`Ꭴ` は `TH004`、`VerticalPair.Leftmost` は7種全てで可で
  `Contour[0].Extremes.Left` の代替にもなります（実測）。例では全輪郭を
  `Extremes` の Left／Bottom／Top で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni13A0', 'uni13A1', 'uni13A2', 'uni13A3', 'uni13A4', 'uni13A5', 'uni13A6', 'space']`、
cmap は Format 4／12 とも U+0020 とチェロキー7件の8件、外接矩形は `Ꭰ` (
200, 0, 1000, 1740)、`Ꭱ` (200, 0, 1000, 1580)、`Ꭲ` (200, 380, 1000, 1580
)、`Ꭳ` (200, 0, 1000, 1580)、`Ꭴ` (200, 0, 1000, 1580)、`Ꭵ` (200, −400,
1000, 1580)、`Ꭶ` (200, 0, 970, 1580)、命令長はグリフ順に26／26／14／14／
26／14／14バイト、`hmtx` は7文字とも (1200, 200)、`space` (512, 0) です。
`head` 矩形は (100, −400, 1000, 1740)（xMin は `.notdef`、yMin は `Ꭵ`、
xMax は幅1000の文字、yMax は `Ꭰ` 由来）、`hhea` の ascent／descent 1740／
−400、`advanceWidthMax` 1200、`OS/2` の `sTypoAscender`／
`sTypoDescender` 1740／−400、`usWinAscent`／`usWinDescent` 1740／400で、
`sxHeight` と `sCapHeight` はどちらも0です。出力に GSUB／GPOS／GDEF／
COLR／CPAL テーブルはありません。全体チェックサムは `0xB1B0AFBA`（1488バ
イト）です。実シェーパでの大小変換・ケースフォールディング、音節の分解・
結合、結合アクセントの配置、ZWJ／ZWNJ の扱い、フォールバックと、ラスタラ
イザでの見え方は未検証です。

### ベンガル文字（`ক্ক`／`কি`／`ড়`）で詰まる

実例は [`../examples/bengali-letters.tsharp`](
../examples/bengali-letters.tsharp)（字面の `অ`／`আ`／`ক`／`র`／
`ি`／`্`／`ড়`。輪郭は [`../examples/outline-bengali.json`](
../examples/outline-bengali.json)）で、次を実測しています。

- **結合字・repha・前置母音記号・二部構成母音記号・nukta 合成は行われ
  ません。** 7グリフは U+0985／U+0986／U+0995／U+09B0／U+09BF／
  U+09CD／U+09DC へ入るだけで、出力に GSUB／GPOS／GDEF はないため、
  `ক` と `্` を宣言しても結合字 `ক্ক` は作られず、`র` と
  `্` を宣言しても `র্ক` の repha は作られず、`কি` の前置
  母音記号 `ি` の並べ替え・配置も、`কো` の二部構成母音記号が
  `কো` へ分かれる（逆も）ことも、`ড়`（U+09DC）が `ড`＋nukta
  `়` へ分解される（逆に組み立てられる）こともありません（実測）。
  シェーピングはテキストエンジン側の仕事で、未検証です。他の形は別々に
  入ります。`অ`／`আ`／`ই`（i、U+0987）／`এ`（e、U+098F）／
  `ও`（o、U+0993）／`ক`／`খ`（kha、U+0996）／`গ`（ga、
  U+0997）／`ড`（dda、U+09A1）／`ঢ`（ddha、U+09A2）／`ত`（ta、
  U+09A4）／`প`（pa、U+09AA）／`ম`（ma、U+09AE）／`য`（ya、
  U+09AF）／`র`／`ল`（la、U+09B2）／`স`（sa、U+09B8）／`হ`
  （ha、U+09B9）／`়`（nukta、U+09BC）／`া`（母音記号 aa、
  U+09BE）／`ি`／`ী`（母音記号 ii、U+09C0）／`ু`（母音記号
  u、U+09C1）／`ে`（母音記号 e、U+09C7）／`ৈ`（母音記号 ai、
  U+09C8）／`ো`（母音記号 o、U+09CB）／`ৌ`（母音記号 au、
  U+09CC）／`্`／`ৎ`（khanda ta、U+09CE）／`ৗ`（au length
  mark、U+09D7）／`ড়`／`ঢ়`（rha、U+09DD）／`য়`（yya、
  U+09DF）／`০`（数字0、U+09E6）／`১`（数字1、U+09E7）／`৯`
  （数字9、U+09EF）／`৲`（rupee mark、U+09F2）／`৳`（rupee
  sign、U+09F3）／`ঁ`（candrabindu、U+0981）／`ং`（anusvara、
  U+0982）／`ঃ`（visarga、U+0983）／`ঽ`（avagraha、U+09BD）を
  並べて宣言するとそれぞれのコードポイントへ入ります（実測）。文字列を
  そのままグリフ名に書いても入らず、`ক্ক`／`র্ক`／
  `কি`／`কা`／`কো`／`কো`／`ড়`／`য়`／`ক্`+ZWJ
  （U+0995 U+09CD U+200D）／`ক্`+ZWNJ+`ক`／`ক`+結合アクセント
  （U+0995 U+0301）／`ক্র`／`ত্`+ZWJ／`কু`／`অআ` は post 名
  `_0995_09CD_0995`／`_09B0_09CD_0995`／`_0995_09BF`／`_0995_09BE`／
  `_0995_09CB`／`_0995_09C7_09BE`／`_09A1_09BC`／`_09AF_09BC`／
  `_0995_09CD_200D`／`_0995_09CD_200C_0995`／`_0995_0301`／
  `_0995_09CD_09B0`／`_09A4_09CD_200D`／`_0995_09C1`／`_0985_0986` の
  死にグリフです（実測）。部品は別々に入ります。`ক্ক` を `ক`
  と `্`、`কি` を `ক` と `ি` の隣に宣言すると文字列名は
  死んだまま共存し、部品がそれぞれのコードポイントへ入ります（実測）。
  nukta の組も別々です。`ড়` を `ড়`・`ড`・`়`、`য়` を
  `য়`・`য`・`়` の隣に宣言すると共存し、cmap には U+09DC と
  U+09A1 と U+09BC、U+09DF と U+09AF と U+09BC だけが並びます（実
  測）。分解列の名前が合成済みコードポイントへ入ることはありません。

- **名前の罠は両方向です。** 文字・書体名 `bengalia`／`bengalika`／
  `bengalira`／`bengalii`／`bengalivirama`／`bengalinukta`／
  `ka-bengali`／`bengali-ka`／`kabengali`／`bengali`／`bangla`／
  `bengaliletterka`／`letterka`／`bengalisignvirama`／`signvirama`／
  `virama`／`hasant`／`hasanta`／`nukta`／`candrabindu`／`anusvara`／
  `visarga`／`avagraha`／`khandata`／`repha`／`raphalaphala`、裸の転写
  `aa`／`ii`／`uu`／`vocalicr`／`ai`／`au`／`ka`／`kha`／`ga`／`gha`／
  `nga`／`ca`／`cha`／`ja`／`jha`／`nya`／`tta`／`ttha`／`dda`／`ddha`／
  `nna`／`ta`／`tha`／`da`／`dha`／`na`／`pa`／`pha`／`ba`／`bha`／`ma`／
  `ya`／`ra`／`la`／`sha`／`ssa`／`sa`／`ha`／`rra`／`rha`／`yya`、母音記
  号名 `vowelsignaa`／`vowelsigni`／`vowelsignii`／`vowelsignu`／
  `vowelsignuu`／`vowelsigne`／`vowelsignai`／`vowelsigno`／
  `vowelsignau`／`matra`／`ikar`／`aakar`、数字・通貨・uni 名
  `bengalidigitzero`／`digitzero`／`bengalizero`／`taka`／`takas`／
  `rupee`／`rupees`／`bengalirupee`／`bengalirupeesign`／`rupeesign`／
  `rupeemark`／`paisa`／`poisha`／`cents`／`dollars`／`apostrophe`／
  `uni0985`／`u0985`／`uni0995`／`uni09BF`／`uni09CD`／`uni09DC`／
  `uni09E6`／`uni09F3` は全て cmap に入らない死にグリフです（実測）。転
  写の例外は単独の `e`／`o` で、死なずに `e` は U+0065、`o` は U+006F
  へ入ります。同様に `a`／`i`／`u` は U+0061／U+0069／U+0075 へ入り
  （実測）、大文字の `A`／`E`／`I`／`O`／`U` も ASCII の U+0041／
  U+0045／U+0049／U+004F／U+0055 へ入ります（実測）。行き先はベンガル
  文字ではありません。`a` を字面 `অ`、`A` を `অ`、`i` を `ি` の隣
  に宣言すると共存し、cmap には U+0061 と U+0985、U+0041 と U+0985、
  U+0069 と U+09BF が並びます（実測）。数字名 `zero`〜`nine` も U+0030
  〜U+0039 へ入ります。`period`／`comma`／`hyphen`／`asterisk`／`bar`／
  `slash`／`bracketleft`／`bracketright`／`parenleft`／`parenright`／
  `backslash`／`ellipsis`／`colon`／`question`／`exclam`／`quotedbl`／
  `quotesingle`／`semicolon` は U+002E／U+002C／U+002D／U+002A／U+007C／
  U+002F／U+005B／U+005D／U+0028／U+0029／U+005C／U+2026／U+003A／
  U+003F／U+0021／U+0022／U+0027／U+003B へ入ります（実測）。`period`
  と字面 `ক`、`zero` と字面 `০` は共存して cmap に U+002E と
  U+0995、U+0030 と U+09E6 が並びます（実測）。通貨名も死なず他所へ入り
  ます。`dollar` は U+0024、`cent` は U+00A2、`sterling` は U+00A3、
  `Euro` は U+20AC、`yen` は U+00A5 へ入ります（実測）。`dollar`／
  `cent` はどちらも字面 `ক` と共存して cmap に U+0024 と U+0995、
  U+00A2 と U+0995 が並びます（実測）。ベンガル文字のコードポイントへ入
  るのは字面だけで、post 名は `uni0985`／`uni0986`／`uni0995`／
  `uni09B0`／`uni09BF`／`uni09CD`／`uni09DC` になります（読み戻し実
  測）。つまり `uni0985` は字面 `অ` の行き先であって宣言して届く名前で
  はなく、`glyph("uni0985")` と字面 `অ` の両宣言は post 名の衝突で
  `TH050` です（実測）。死に名前 `bengalika`／`ka` は字面 `ক` の隣に
  警告なしで共存します（実測）。接尾辞付き字面 `অ.alt`／`অ.half`／
  `ক.half`／`ক.alt`／`ক.init`／`ি.alt`／`্.alt`／`ড়.alt`
  も入らず post 名は `_0985.alt`／`_0985.half`／`_0995.half`／
  `_0995.alt`／`_0995.init`／`_09BF.alt`／`_09CD.alt`／`_09DC.alt` です
  （実測）。`ক.half` は字面 `ক` と共存します（実測）。同じ字面の二
  重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** ベンガル文字ブロック U+0980〜
  U+09FF の128件全て（未割り当ての隙間も含む）は `uniXXXX` の post 名
  で入ります（U+0980〜U+09BF、U+09C0〜U+09FF の2回に分けて実測）。送
  り幅はコードポイントから自動では付きません。`অ`／`ক`／`ি`／
  `্`／`ড়`／`০`／`৳` を `metrics` なしで幅800・lsb 150 の輪
  郭で宣言すると全て送り幅1100です（実測）。母音記号・virama だからと
  いって送り幅0が自動で付くことはなく、変えるなら `metrics` に明示する
  必要があります。この例では `ি`／`্` にも他と同じ1200を明示して
  います。U+200B（ZWSP）／U+200C／U+200D は字面で入りますが `zwsp`／
  `zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0／
  0 について、分離実測では `অ` 単独でどちらも0（`ক`・`ি`・
  `্`・`ড়`・`০`・`৳` 単独でも0／0）、`space` 単独で範囲ビッ
  ト 0x1、ラテン `A`／`a` 単独で 0x1 とコードページ 0x20000001 です（実
  測）。範囲ビットは `space` 由来です。ベンガル文字のコードページビッ
  トは立ちません。

- **`metrics` 省略は非対称な `ড়` だけずれます。** 全て省略しても警告
  なしで生成され、他の送り幅は再現されますが、非対称な `ড়`（lsb／
  rsb 200／230）だけ送り幅が1200から1170へ落ちます（実測）。`ড়` の
  送り幅4096は `TH202`、700は `TH201`＋`TH202` で生成はされます（実
  測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `অ`／
  `আ`／`র`／`ি`／`্`／`ড়` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が y = 280 止まりの `আ`
  でも右縦棒が y = 0 に届くため可、中央が −400 まで下りる `্` でも
  両側の縦棒が y = 0 で終わるため可）、下端380で吊り下がる `ক` では
  `TH004` です（実測）。`CapHeight` は上端1740が `head.yMax` になる
  `অ` だけ受け付け（`Contour[0].Extremes.Top` の代替可）、上端1580の
  他は `TH004` で、`sCapHeight` は0のままです。`XHeight`／`Descender`
  は7種全て `TH004` です（`Descender` は −400 の `্` でも）。
  `HorizontalBar.Middle` は `্`／`ড়` で可
  （`Contour[0].Extremes.Bottom` の代替可）で、`অ`／`আ`／`ক` は
  `TH068`、`র`／`ি` は `TH004`、`VerticalPair.Leftmost` は7種全
  てで可で `Contour[0].Extremes.Left` の代替にもなります（実測）。例では
  全輪郭を `Extremes` の Left／Bottom／Top で拘束して扱いを揃えていま
  す。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni0985', 'uni0986', 'uni0995', 'uni09B0', 'uni09BF', 'uni09CD', 'uni09DC', 'space']`、
cmap は Format 4／12 とも U+0020 とベンガル7件の8件、外接矩形は `অ` (
200, 0, 1000, 1740)、`আ` (200, 0, 1000, 1580)、`ক` (200, 380, 1000,
1580)、`র` (200, 0, 1000, 1580)、`ি` (200, 0, 1000, 1580)、`্`
(200, −400, 1000, 1580)、`ড়` (200, 0, 970, 1580)、命令長はグリフ順に
26／26／14／14／26／14／14バイト、`hmtx` は7グリフとも (1200, 200)、
`space` (512, 0) です。`head` 矩形は (100, −400, 1000, 1740)（xMin は
`.notdef`、yMin は `্`、xMax は幅1000のグリフ、yMax は `অ` 由来）、
`hhea` の ascent／descent 1740／−400、`advanceWidthMax` 1200、`OS/2` の
`sTypoAscender`／`sTypoDescender` 1740／−400、`usWinAscent`／
`usWinDescent` 1740／400で、`sxHeight` と `sCapHeight` はどちらも0です。
出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。全体チェック
サムは `0xB1B0AFBA`（1588バイト）です。実シェーパでの結合字・repha 形
成、前置母音記号の並べ替え、二部構成母音記号の分割、nukta 合成、virama
+ ZWJ／ZWNJ の扱い、結合アクセントの配置、フォールバックと、ラスタライ
ザでの見え方は未検証です。


### グジャラート文字（`ક્ક`／`કિ`／`ડ઼`）で詰まる

実例は
[`../examples/gujarati-letters.tsharp`](../examples/gujarati-letters.tsharp)（字面の
`અ`／`આ`／`ક`／`ર`／`િ`／`્`／`ળ`。輪郭は
[`../examples/outline-gujarati.json`](../examples/outline-gujarati.json)）で、次を実測しています。

- **結合字・repha・前置母音記号・二部構成母音記号・nukta 列は行われませ
  ん。** 7グリフは U+0A85／U+0A86／U+0A95／U+0AB0／U+0ABF／U+0ACD／U+0AB
  3 へ入るだけで、出力に GSUB／GPOS／GDEF はないため、`ક` と `્` を宣言
  しても結合字 `ક્ક` は作られず、`ર` と `્` を宣言しても `ર્ક` の repha
  は作られず、`કિ` の前置母音記号 `િ` の並べ替え・配置も、`કો` の二部構
  成母音記号が `કેા` へ分かれる（逆も）ことも、`ડ઼`／`જ઼` のような nukta
  列が1グリフへ合成されることもありません（実測）。シェーピングはテキス
  トエンジン側の仕事で、未検証です。他の形は別々に入ります。`અ`／`આ`／
  `ઇ`（i、U+0A87）／`એ`（e、U+0A8F）／`ઓ`（o、U+0A93）／`ક`／`ખ`（kha、U
  +0A96）／`ગ`（ga、U+0A97）／`ડ`（dda、U+0AA1）／`ઢ`（ddha、U+0AA2）／
  `ત`（ta、U+0AA4）／`પ`（pa、U+0AAA）／`મ`（ma、U+0AAE）／`ય`（ya、U+0A
  AF）／`ર`／`લ`（la、U+0AB2）／`ળ`（lla、U+0AB3）／`સ`（sa、U+0AB8）／
  `હ`（ha、U+0AB9）／`઼`（nukta、U+0ABC）／`ા`（母音記号 aa、U+0ABE）／
  `િ`／`ી`（母音記号 ii、U+0AC0）／`ુ`（母音記号 u、U+0AC1）／`ે`（母音
  記号 e、U+0AC7）／`ૈ`（母音記号 ai、U+0AC8）／`ો`（母音記号 o、U+0ACB
  ）／`ૌ`（母音記号 au、U+0ACC）／`્`／`ૐ`（om、U+0AD0）／`ૠ`（vocalic r
  r、U+0AE0）／`ૹ`（zha、U+0AF9）／`૦`（数字0、U+0AE6）／`૧`（数字1、U+0
  AE7）／`૯`（数字9、U+0AEF）／`૰`（abbreviation sign、U+0AF0）／`૱`（ru
  pee sign、U+0AF1）／`ઁ`（candrabindu、U+0A81）／`ં`（anusvara、U+0A82
  ）／`ઃ`（visarga、U+0A83）／`ઽ`（avagraha、U+0ABD）を並べて宣言すると
  それぞれのコードポイントへ入ります（実測）。文字列をそのままグリフ名に
  書いても入らず、`ક્ક`／`ર્ક`／`કિ`／`કા`／`કો`／`કેા`／`ડ઼`／`જ઼`／
  `ક્`+ZWJ（U+0A95 U+0ACD U+200D）／`ક્`+ZWNJ+`ક`／`ક`+結合アクセント（U
  +0A95 U+0301）／`ક્ર`／`ત્`+ZWJ／`કુ`／`અઆ`／`ક્ષ`／`જ્ઞ` は post 名
  `_0A95_0ACD_0A95`／`_0AB0_0ACD_0A95`／`_0A95_0ABF`／`_0A95_0ABE`／
  `_0A95_0ACB`／`_0A95_0AC7_0ABE`／`_0AA1_0ABC`／`_0A9C_0ABC`／
  `_0A95_0ACD_200D`／`_0A95_0ACD_200C_0A95`／`_0A95_0301`／
  `_0A95_0ACD_0AB0`／`_0AA4_0ACD_200D`／`_0A95_0AC1`／`_0A85_0A86`／
  `_0A95_0ACD_0AB7`／`_0A9C_0ACD_0A9E` の死にグリフです（実測）。部品は
  別々に入ります。`ક્ક` を `ક` と `્`、`કિ` を `ક` と `િ` の隣に宣言する
  と文字列名は死んだまま共存し、部品がそれぞれのコードポイントへ入ります
  （実測）。nukta 列も別々です。`ડ઼` を `ડ`・`઼`・`ળ`、`જ઼` を `જ`・`઼`
  ・`ૹ` の隣に宣言すると共存し、cmap には U+0AA1 と U+0ABC と U+0AB3、U+
  0A9C と U+0ABC と U+0AF9 だけが並びます（実測）。

- **名前の罠は両方向です。** 文字・書体名 `gujaratia`／`gujaratika`／
  `gujaratira`／`gujaratii`／`gujarativirama`／`gujaratinukta`／
  `ka-gujarati`／`gujarati-ka`／`kagujarati`／`gujarati`／
  `gujaratiletterka`／`letterka`／`gujaratisignvirama`／`signvirama`／
  `virama`／`halant`／`halanta`／`nukta`／`candrabindu`／`anusvara`／
  `visarga`／`avagraha`／`repha`／`om`／`abbreviation`、裸の転写 `aa`／
  `ii`／`uu`／`vocalicr`／`vocalicrr`／`vocalicl`／`ai`／`au`／`ka`／
  `kha`／`ga`／`gha`／`nga`／`ca`／`cha`／`ja`／`jha`／`nya`／`tta`／
  `ttha`／`dda`／`ddha`／`nna`／`ta`／`tha`／`da`／`dha`／`na`／`pa`／
  `pha`／`ba`／`bha`／`ma`／`ya`／`ra`／`la`／`lla`／`va`／`sha`／`ssa`
  ／`sa`／`ha`／`zha`、母音記号名 `vowelsignaa`／`vowelsigni`／
  `vowelsignii`／`vowelsignu`／`vowelsignuu`／`vowelsigne`／
  `vowelsignai`／`vowelsigno`／`vowelsignau`／`vowelsigncandrae`／
  `vowelsigncandrao`／`vowelsignvocalicr`／`matra`／`ikar`／`aakar`、数
  字・通貨・uni 名 `gujaratidigitzero`／`digitzero`／`gujaratizero`／
  `rupee`／`rupees`／`gujaratirupee`／`gujaratirupeesign`／`rupeesign`／
  `paisa`／`cents`／`dollars`／`apostrophe`／`uni0A85`／`u0a85`／
  `uni0A95`／`uni0ABF`／`uni0ACD`／`uni0AB3`／`uni0AE6`／`uni0AF1` は全
  て cmap に入らない死にグリフです（実測）。転写の例外は単独の `e`／`o`
  で、死なずに `e` は U+0065、`o` は U+006F へ入ります。同様に `a`／`i`
  ／`u` は U+0061／U+0069／U+0075 へ入り（実測）、大文字の `A`／`E`／`I`
  ／`O`／`U` も ASCII の U+0041／U+0045／U+0049／U+004F／U+0055 へ入りま
  す（実測）。行き先はグジャラート文字ではありません。`a` を字面 `અ`、
  `A` を `અ`、`i` を `િ` の隣に宣言すると共存し、cmap には U+0061 と U+0
  A85、U+0041 と U+0A85、U+0069 と U+0ABF が並びます（実測）。数字名
  `zero`〜`nine` も U+0030〜U+0039 へ入ります。`period`／`comma`／
  `hyphen`／`asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`／
  `parenleft`／`parenright`／`backslash`／`ellipsis`／`colon`／
  `question`／`exclam`／`quotedbl`／`quotesingle`／`semicolon` は U+002E
  ／U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／U+005D／U+0028／U+00
  29／U+005C／U+2026／U+003A／U+003F／U+0021／U+0022／U+0027／U+003B へ
  入ります（実測）。`period` と字面 `ક`、`zero` と字面 `૦` は共存して cm
  ap に U+002E と U+0A95、U+0030 と U+0AE6 が並びます（実測）。通貨名も
  死なず他所へ入ります。`dollar` は U+0024、`cent` は U+00A2、`sterling`
  は U+00A3、`Euro` は U+20AC、`yen` は U+00A5 へ入ります（実測）。
  `dollar`／`cent` はどちらも字面 `ક` と共存して cmap に U+0024 と U+0A9
  5、U+00A2 と U+0A95 が並びます（実測）。グジャラート文字のコードポイン
  トへ入るのは字面だけで、post 名は `uni0A85`／`uni0A86`／`uni0A95`／
  `uni0AB0`／`uni0ABF`／`uni0ACD`／`uni0AB3` になります（読み戻し実測）
  。つまり `uni0A85` は字面 `અ` の行き先であって宣言して届く名前ではなく
  、`glyph("uni0A85")` と字面 `અ` の両宣言は post 名の衝突で `TH050` で
  す（実測）。死に名前 `gujaratika`／`ka` は字面 `ક` の隣に警告なしで共
  存します（実測）。接尾辞付き字面 `અ.alt`／`અ.half`／`ક.half`／`ક.alt`
  ／`ક.init`／`િ.alt`／`્.alt`／`ળ.alt` も入らず post 名は `_0A85.alt`／
  `_0A85.half`／`_0A95.half`／`_0A95.alt`／`_0A95.init`／`_0ABF.alt`／
  `_0ACD.alt`／`_0AB3.alt` です（実測）。`ક.half` は字面 `ક` と共存しま
  す（実測）。同じ字面の二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** グジャラート文字ブロック U+0A80〜
  U+0AFF の128件全て（未割り当ての隙間も含む）は `uniXXXX` の post 名で
  入ります（U+0A80〜U+0ABF、U+0AC0〜U+0AFF の2回に分けて実測）。送り幅は
  コードポイントから自動では付きません。`અ`／`ક`／`િ`／`્`／`ળ`／`૦`／
  `૱` を `metrics` なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100
  です（実測）。母音記号・virama だからといって送り幅0が自動で付くことは
  なく、変えるなら `metrics` に明示する必要があります。この例では `િ`／
  `્` にも他と同じ1200を明示しています。U+200B（ZWSP）／U+200C／U+200D
  は字面で入りますが `zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0
  ／0 について、分離実測では `અ` 単独でどちらも0（`ક`・`િ`・`્`・`ળ`・
  `૦`・`૱` 単独でも0／0）、`space` 単独で範囲ビット 0x1、ラテン `A`／`a`
  単独で 0x1 とコードページ 0x20000001 です（実測）。範囲ビットは
  `space` 由来です。グジャラート文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ળ` だけずれます。** 全て省略しても警告なし
  で生成され、他の送り幅は再現されますが、非対称な `ળ`（lsb／rsb 200／23
  0）だけ送り幅が1200から1170へ落ちます（実測）。`ળ` の送り幅4096は
  `TH202`、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `અ`／`આ`／
  `ર`／`િ`／`્`／`ળ` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代替可。左部が y = 280 止まりの `આ` で
  も右縦棒が y = 0 に届くため可、中央が −400 まで下りる `્` でも両側の縦
  棒が y = 0 で終わるため可）、下端380で吊り下がる `ક` では `TH004` です
  （実測）。`CapHeight` は上端1740が `head.yMax` になる `અ` だけ受け付け
  （`Contour[0].Extremes.Top` の代替可）、上端1580の他は `TH004` で、
  `sCapHeight` は0のままです。`XHeight`／`Descender` は7種全て `TH004`
  です（`Descender` は −400 の `્` でも）。`HorizontalBar.Middle` は `્`
  ／`ળ` で可（`Contour[0].Extremes.Bottom` の代替可）で、`અ`／`આ`／`ક`
  は `TH068`、`ર`／`િ` は `TH004`、`VerticalPair.Leftmost` は7種全てで可
  で `Contour[0].Extremes.Left` の代替にもなります（実測）。例では全輪郭
  を `Extremes` の Left／Bottom／Top で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は
`['.notdef', 'uni0A85', 'uni0A86', 'uni0A95', 'uni0AB0', 'uni0ABF', 'uni0ACD', 'uni0AB3', 'space']`
、cmap は Format 4／12 とも U+0020 とグジャラート7件の8件、外接矩形は
`અ`(200, 0, 1000, 1740)、`આ` (200, 0, 1000, 1580)、`ક` (200, 380, 1000,
1580)、`ર` (200, 0, 1000, 1580)、`િ` (200, 0, 1000, 1580)、`્` (200,
−400, 1000, 1580)、`ળ` (200, 0, 970,
1580)、命令長はグリフ順に26／26／14／14／26／14／14バイト、`hmtx`
は7グリフとも (1200, 200)、`space` (512, 0) です。`head` 矩形は (100,
−400, 1000, 1740)（xMin は `.notdef`、yMin は `્`、xMax
は幅1000のグリフ、yMax は `અ`由来）、`hhea` の ascent／descent
1740／−400、`advanceWidthMax` 1200、`OS/2` の `sTypoAscender`
／`sTypoDescender` 1740／−400、`usWinAscent`／`usWinDescent`
1740／400で、`sxHeight` と `sCapHeight`はどちらも0です。出力に
GSUB／GPOS／GDEF／COLR／CPAL テーブルはありません。全体チェックサムは
`0xB1B0AFBA`（1588バイト）です。実シェーパでの結合字・repha
形成、前置母音記号の並べ替え、二部構成母音記号の分割、nukta
列の扱い、virama + ZWJ／ZWNJ
の扱い、結合アクセントの配置、フォールバックと、ラスタライザでの見え方は未検証です。

### グルムキー文字（`ਕ੍ਕ`／`ਕਿ`／`ਪੱਕਾ`）で詰まる

実例は
[`../examples/gurmukhi-letters.tsharp`](../examples/gurmukhi-letters.tsharp)
（字面の `ਅ`／`ਆ`／`ਕ`／`ਰ`／`ਿ`／`੍`／`ੱ`。輪郭は
[`../examples/outline-gurmukhi.json`](../examples/outline-gurmukhi.json)
）で、次を実測しています。

- **結合字・pairin（下接）形・前置母音記号（sihari）・addak による重子音
  ・tippi／bindi の配置・nukta 列は行われません。** 7グリフは U+0A05／U+
  0A06／U+0A15／U+0A30／U+0A3F／U+0A4D／U+0A71 へ入るだけで、出力に GSUB
  ／GPOS／GDEF はないため、`ਕ` と `੍` を宣言しても結合字 `ਕ੍ਕ` は作られ
  ず、`ਕ੍ਰ`／`ਕ੍ਹ` の pairin ra／ha も作られず、`ਕਿ` の前置母音記号`ਿ`（
  sihari）の並べ替え・配置も、`ਪੱਕਾ` の addak による重子音も、`ਕੰ`／`ਕਂ`
  の tippi／bindi の配置も、`ਖ਼`／`ਲ਼`／`ਗ਼` のような nukta 列が1グリフ
  へ合成されることもありません（実測）。シェーピングはテキストエンジン側
  の仕事で、未検証です。他の形は別々に入ります。`ਅ`／`ਆ`／`ਇ`（i、U+0A07
  ）／`ਏ`（ee、U+0A0F）／`ਓ`（oo、U+0A13）／`ਕ`／`ਖ`（kha、U+0A16）／`ਗ`
  （ga、U+0A17）／`ਡ`（dda、U+0A21）／`ਢ`（ddha、U+0A22）／`ਤ`（ta、U+0A
  24）／`ਪ`（pa、U+0A2A）／`ਮ`（ma、U+0A2E）／`ਯ`（ya、U+0A2F）／`ਰ`／`ਲ
  `（la、U+0A32）／`ਲ਼`（lla、U+0A33）／`ਸ`（sa、U+0A38）／`ਹ`（ha、U+0A3
  9）／`਼`（nukta、U+0A3C）／`ਾ`（母音記号 aa、U+0A3E）／`ਿ`／`ੀ`（母音
  記号 ii、U+0A40）／`ੁ`（母音記号 u、U+0A41）／`ੇ`（母音記号 ee、U+0A47
  ）／`ੈ`（母音記号 ai、U+0A48）／`ੋ`（母音記号 oo、U+0A4B）／`ੌ`（母音
  記号 au、U+0A4C）／`੍`／`ੑ`（udaat、U+0A51）／`ਖ਼`（khha、U+0A59）／`ਜ਼`
  （za、U+0A5B）／`ੜ`（rra、U+0A5C）／`ਫ਼`（fa、U+0A5E）／`੦`（数字0、U+0
  A66）／`੧`（数字1、U+0A67）／`੯`（数字9、U+0A6F）／`ੰ`（tippi、U+0A70
  ）／`ੱ`／`ੲ`（iri、U+0A72）／`ੳ`（ura、U+0A73）／`ੴ`（ek onkar、U+0A74
  ）／`ੵ`（yakash、U+0A75）／`੶`（abbreviation sign、U+0A76）／`ਁ`（adak
  bindi、U+0A01）／`ਂ`（bindi、U+0A02）／`ਃ`（visarga、U+0A03）を並べて
  宣言するとそれぞれのコードポイントへ入ります（実測）。文字列をそのまま
  グリフ名に書いても入らず、`ਕ੍ਕ`／`ਕ੍ਰ`／`ਕ੍ਹ`／`ਕਿ`／`ਕਾ`／`ਪੱਕਾ`／`ਖ਼
  `／`ਲ਼`／`ਕ੍`+ZWJ（U+0A15 U+0A4D U+200D）／`ਕ੍`+ZWNJ+`ਕ`／`ਕ`+結合アク
  セント（U+0A15 U+0301）／`ਤ੍`+ZWJ／`ਕੁ`／`ਅਆ`／`ਕੰ`／`ਕਂ`／`ਗ਼` は pos
  t 名 `_0A15_0A4D_0A15`／`_0A15_0A4D_0A30`／`_0A15_0A4D_0A39`／`_0A15_0
  A3F`／`_0A15_0A3E`／`_0A2A_0A71_0A15_0A3E`／`_0A16_0A3C`／`_0A32_0A3C`
  ／`_0A15_0A4D_200D`／`_0A15_0A4D_200C_0A15`／`_0A15_0301`／`_0A24_0A4D
  _200D`／`_0A15_0A41`／`_0A05_0A06`／`_0A15_0A70`／`_0A15_0A02`／`_0A17
  _0A3C` の死にグリフです（実測）。部品は別々に入ります。`ਕ੍ਕ` を `ਕ` と
  `੍`、`ਕਿ` を `ਕ` と `ਿ` の隣に宣言すると文字列名は死んだまま共存し、部
  品がそれぞれのコードポイントへ入ります（実測）。nukta 列も別々です。`ਖ
  ਼` を `ਖ`・`਼`・`ਖ਼`、`ਲ਼` を `ਲ`・`਼`・`ਲ਼` の隣に宣言すると共存し、cma
  p には U+0A16 と U+0A3C と U+0A59、U+0A32 と U+0A3C と U+0A33 だけが並
  びます（実測）。addak 列も別々で、`ਪੱਕਾ` を `ਪ`・`ੱ`・`ਕ` の隣に宣言す
  ると共存し、cmap には U+0A2A と U+0A71 と U+0A15 だけが並びます（実測
  ）。

- **名前の罠は両方向です。** 文字・書体名 `gurmukhia`／`gurmukhika`／`gu
  rmukhira`／`gurmukhii`／`gurmukhivirama`／`gurmukhinukta`／`ka-gurmukh
  i`／`gurmukhi-ka`／`kagurmukhi`／`gurmukhi`／`gurmukhiletterka`／`lett
  erka`／`gurmukhisignvirama`／`signvirama`／`virama`／`halant`／`nukta`
  ／`tippi`／`addak`／`bindi`／`adakbindi`／`visarga`／`udaat`／`yakash`
  ／`ekonkar`／`ikoankar`／`iri`／`ura`／`sihari`／`pairin`／`abbreviati
  on`／`punjabi`／`punjabika`、裸の転写 `aa`／`ii`／`uu`／`ee`／`ai`／`o
  o`／`au`／`ka`／`kha`／`ga`／`gha`／`nga`／`ca`／`cha`／`ja`／`jha`／`
  nya`／`tta`／`ttha`／`dda`／`ddha`／`nna`／`ta`／`tha`／`da`／`dha`／`
  na`／`pa`／`pha`／`ba`／`bha`／`ma`／`ya`／`ra`／`la`／`lla`／`va`／`s
  ha`／`sa`／`ha`／`khha`／`ghha`／`za`／`rra`／`fa`、母音記号名 `vowels
  ignaa`／`vowelsigni`／`vowelsignii`／`vowelsignu`／`vowelsignuu`／`vow
  elsignee`／`vowelsignai`／`vowelsignoo`／`vowelsignau`／`matra`／`aaka
  r`、数字・通貨・uni 名 `gurmukhidigitzero`／`digitzero`／`gurmukhizero
  `／`rupee`／`rupees`／`gurmukhirupee`／`paisa`／`cents`／`dollars`／`a
  postrophe`／`uni0A05`／`u0a05`／`uni0A15`／`uni0A3F`／`uni0A4D`／`uni0
  A71`／`uni0A66`／`uni0A74` は全て cmap に入らない死にグリフです（実測
  ）。転写の例外は単独の `e`／`o`で、死なずに `e` は U+0065、`o` は U+00
  6F へ入ります。同様に `a`／`i`／`u` は U+0061／U+0069／U+0075 へ入り（
  実測）、大文字の `A`／`E`／`I`／`O`／`U` も ASCII の U+0041／U+0045／U
  +0049／U+004F／U+0055 へ入ります（実測）。行き先はグルムキー文字ではあ
  りません。`a` を字面 `ਅ`、`A` を `ਅ`、`i` を `ਿ` の隣に宣言すると共存
  し、cmap には U+0061 と U+0A05、U+0041 と U+0A05、U+0069 と U+0A3F が
  並びます（実測）。数字名 `zero`〜`nine` も U+0030〜U+0039 へ入ります。
  `period`／`comma`／`hyphen`／`asterisk`／`bar`／`slash`／`bracketleft`
  ／`bracketright`／`parenleft`／`parenright`／`backslash`／`ellipsis`／
  `colon`／`question`／`exclam`／`quotedbl`／`quotesingle`／`semicolon`
  は U+002E／U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／U+005D／U+0
  028／U+0029／U+005C／U+2026／U+003A／U+003F／U+0021／U+0022／U+0027／U
  +003B へ入ります（実測）。`period` と字面 `ਕ`、`zero` と字面 `੦` は共
  存して cmap に U+002E と U+0A15、U+0030 と U+0A66 が並びます（実測）。
  通貨名も死なず他所へ入ります。`dollar` は U+0024、`cent` は U+00A2、`s
  terling` は U+00A3、`Euro` は U+20AC、`yen` は U+00A5 へ入ります（実測
  ）。`dollar`／`cent` はどちらも字面 `ਕ` と共存して cmap に U+0024 と U
  +0A15、U+00A2 と U+0A15 が並びます（実測）。グルムキー文字のコードポイ
  ントへ入るのは字面だけで、post 名は `uni0A05`／`uni0A06`／`uni0A15`／`
  uni0A30`／`uni0A3F`／`uni0A4D`／`uni0A71` になります（読み戻し実測）。
  つまり `uni0A05` は字面 `ਅ` の行き先であって宣言して届く名前ではなく、
  `glyph("uni0A05")` と字面 `ਅ` の両宣言は post 名の衝突で `TH050` です
  （実測）。死に名前 `gurmukhika`／`ka` は字面 `ਕ` の隣に警告なしで共存
  します（実測）。接尾辞付き字面 `ਅ.alt`／`ਅ.half`／`ਕ.half`／`ਕ.alt`／`
  ਕ.init`／`ਿ.alt`／`੍.alt`／`ੱ.alt` も入らず post 名は `_0A05.alt`／`_0
  A05.half`／`_0A15.half`／`_0A15.alt`／`_0A15.init`／`_0A3F.alt`／`_0A4
  D.alt`／`_0A71.alt` です（実測）。`ਕ.half` は字面 `ਕ` と共存します（実
  測）。同じ字面の二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** グルムキー文字ブロック U+0A00〜U+
  0A7F の128件全て（未割り当ての隙間も含む）は `uniXXXX` の post 名で入
  ります（U+0A00〜U+0A3F、U+0A40〜U+0A7F の2回に分けて実測）。送り幅はコ
  ードポイントから自動では付きません。`ਅ`／`ਕ`／`ਿ`／`੍`／`ੱ`／`੦`／`ੴ`
  を `metrics` なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です
  （実測）。母音記号・virama・addak だからといって送り幅0が自動で付くこ
  とはなく、変えるなら `metrics` に明示する必要があります。この例では `ਿ
  `／`੍`／`ੱ` にも他と同じ1200を明示しています。U+200B（ZWSP）／U+200C／
  U+200D は字面で入りますが `zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0
  ／0 について、分離実測では `ਅ` 単独でどちらも0（`ਕ`・`ਿ`・`੍`・`ੱ`・`੦
  `・`ੴ` 単独でも0／0）、`space` 単独で範囲ビット 0x1、ラテン `A`／`a`
  単独で 0x1 とコードページ 0x20000001 です（実測）。範囲ビットは `space
  ` 由来です。グルムキー文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ੱ` だけずれます。** 全て省略しても警告なし
  で生成され、他の送り幅は再現されますが、非対称な `ੱ`（lsb／rsb 200／23
  0）だけ送り幅が1200から1170へ落ちます（実測）。`ੱ` の送り幅4096は `TH2
  02`、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ਅ`／`ਆ`／`
  ਰ`／`ਿ`／`੍`／`ੱ` で受け付けられ（6種とも `Contour[0].Extremes.Bottom`
  の代替可。左部が y = 280 止まりの `ਆ` でも右縦棒が y = 0 に届くため可
  、中央が −400 まで下りる `੍` でも両側の縦棒が y = 0 で終わるため可）、
  下端380で吊り下がる `ਕ` では `TH004` です（実測）。`CapHeight` は上端1
  740が `head.yMax` になる `ਅ` だけ受け付け（`Contour[0].Extremes.Top`
  の代替可）、上端1580の他は `TH004` で、`sCapHeight` は0のままです。`XH
  eight`／`Descender` は7種全て `TH004` です（`Descender` は −400 の `੍`
  でも）。`HorizontalBar.Middle` は `੍`／`ੱ` で可（`Contour[0].Extremes.
  Bottom` の代替可）で、`ਅ`／`ਆ`／`ਕ` は `TH068`、`ਰ`／`ਿ` は `TH004`、`
  VerticalPair.Leftmost` は7種全てで可で `Contour[0].Extremes.Left` の代
  替にもなります（実測）。例では全輪郭を `Extremes` の Left／Bottom／Top
  で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni0A05', 'uni0A06', 'uni
0A15', 'uni0A30', 'uni0A3F', 'uni0A4D', 'uni0A71', 'space']`、cmap は Fo
rmat 4／12 とも U+0020 とグルムキー7件の8件、外接矩形は `ਅ`(200, 0, 1000
, 1740)、`ਆ` (200, 0, 1000, 1580)、`ਕ` (200, 380, 1000, 1580)、`ਰ` (200,
0, 1000, 1580)、`ਿ` (200, 0, 1000, 1580)、`੍` (200, −400, 1000, 1580)、`
ੱ` (200, 0, 970, 1580)、命令長はグリフ順に26／26／14／14／26／14／14バイ
ト、`hmtx` は7グリフとも (1200, 200)、`space` (512, 0) です。`head` 矩形
は (100, −400, 1000, 1740)（xMin は `.notdef`、yMin は `੍`、xMax は幅100
0のグリフ、yMax は `ਅ`由来）、`hhea` の ascent／descent 1740／−400、`adv
anceWidthMax` 1200、`OS/2` の `sTypoAscender`／`sTypoDescender` 1740／−4
00、`usWinAscent`／`usWinDescent` 1740／400で、`sxHeight` と `sCapHeight
`はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありませ
ん。全体チェックサムは `0xB1B0AFBA`（1588バイト）です。実シェーパでの結
合字・pairin 形成、前置母音記号（sihari）の並べ替え、addak による重子音
、tippi／bindi の配置、nukta 列の扱い、virama + ZWJ／ZWNJ の扱い、結合ア
クセントの配置、フォールバックと、ラスタライザでの見え方は未検証です。

### オリヤー文字（`କ୍କ`／`କି`／`କୋ`）で詰まる

実例は
[`../examples/oriya-letters.tsharp`](../examples/oriya-letters.tsharp)
（字面の `ଅ`／`ଆ`／`କ`／`ର`／`ି`／`୍`／`ଡ଼`。輪郭は
[`../examples/outline-oriya.json`](../examples/outline-oriya.json)
）で、次を実測しています。

- **結合字・下接形（phala）・前置母音記号の並べ替え・二部構成母音記号・candr
  abindu／anusvara／visarga の配置・nukta 列は行われません。** 7グリフは U+0
  B05／U+0B06／U+0B15／U+0B30／U+0B3F／U+0B4D／U+0B5C へ入るだけで、出力に G
  SUB／GPOS／GDEF はないため、`କ` と `୍` を宣言しても結合字 `କ୍କ` は作られず
  、`କ୍ର`／`କ୍ଯ` の下接 ra／ya も、`ର୍କ` の形も作られず、`କି`／`କେ` の前置母
  音記号の並べ替え・配置も、`କୋ`／`କୌ` の二部構成母音記号の分割・配置も、`କଁ
  `／`କଂ`／`କଃ` の配置も、`ଡ଼`／`ଢ଼`／`ଯ଼` のような nukta 列が1グリフへ合成
  されることもありません（実測）。シェーピングはテキストエンジン側の仕事で、
  未検証です。他の形は別々に入ります。`ଅ`／`ଆ`／`ଇ`（i、U+0B07）／`ଏ`（e、U+
  0B0F）／`ଓ`（o、U+0B13）／`କ`／`ଖ`（kha、U+0B16）／`ଗ`（ga、U+0B17）／`ଡ`
  （dda、U+0B21）／`ଢ`（ddha、U+0B22）／`ତ`（ta、U+0B24）／`ପ`（pa、U+0B2A）
  ／`ମ`（ma、U+0B2E）／`ଯ`（ya、U+0B2F）／`ର`／`ଲ`（la、U+0B32）／`ଳ`（lla、
  U+0B33）／`ସ`（sa、U+0B38）／`ହ`（ha、U+0B39）／`଼`（nukta、U+0B3C）／`ଽ`
  （avagraha、U+0B3D）／`ା`（母音記号 aa、U+0B3E）／`ି`／`ୀ`（母音記号 ii、U
  +0B40）／`ୁ`（母音記号 u、U+0B41）／`େ`（母音記号 e、U+0B47）／`ୈ`（母音記
  号 ai、U+0B48）／`ୋ`（母音記号 o、U+0B4B）／`ୌ`（母音記号 au、U+0B4C）／`୍
  `／`୕`（overline、U+0B55）／`ୖ`（ai length mark、U+0B56）／`ୗ`（au length 
  mark、U+0B57）／`ଡ଼`／`ଢ଼`（rha、U+0B5D）／`ୟ`（yya、U+0B5F）／`୦`（数字0、U
  +0B66）／`୧`（数字1、U+0B67）／`୯`（数字9、U+0B6F）／`୰`（isshar、U+0B70）
  ／`ୱ`（wa、U+0B71）／`୲`（分数1/4、U+0B72）／`୳`（分数1/2、U+0B73）／`୴`（
  分数3/4、U+0B74）／`ଁ`（candrabindu、U+0B01）／`ଂ`（anusvara、U+0B02）／`ଃ
  `（visarga、U+0B03）を並べて宣言するとそれぞれのコードポイントへ入ります（
  実測）。文字列をそのままグリフ名に書いても入らず、`କ୍କ`／`କ୍ର`／`କ୍ଯ`／`ର୍
  କ`／`କି`／`କେ`／`କୋ`／`କୌ`／`ଡ଼`／`ଢ଼`／`କ୍`+ZWJ（U+0B15 U+0B4D U+200D）／
  `କ୍`+ZWNJ+`କ`／`କ`+結合アクセント（U+0B15 U+0301）／`କୁ`／`ଅଆ`／`କଁ`／`କଂ`
  ／`କଃ`／`ଯ଼` は post 名 `_0B15_0B4D_0B15`／`_0B15_0B4D_0B30`／`_0B15_0B4D_
  0B2F`／`_0B30_0B4D_0B15`／`_0B15_0B3F`／`_0B15_0B47`／`_0B15_0B4B`／`_0B15
  _0B4C`／`_0B21_0B3C`／`_0B22_0B3C`／`_0B15_0B4D_200D`／`_0B15_0B4D_200C_0B
  15`／`_0B15_0301`／`_0B15_0B41`／`_0B05_0B06`／`_0B15_0B01`／`_0B15_0B02`
  ／`_0B15_0B03`／`_0B2F_0B3C` の死にグリフです（実測）。部品は別々に入りま
  す。`କ୍କ` を `କ` と `୍`、`କ୍ର` を `କ`・`୍`・`ର`、`କି` を `କ` と `ି` の隣に
  宣言すると文字列名は死んだまま共存し、部品がそれぞれのコードポイントへ入り
  ます（実測）。二部構成も別々で、`କୋ` を `କ`・`େ`・`ା`・`ୋ` の隣に宣言する
  と共存し、cmap には U+0B15 と U+0B47 と U+0B3E と U+0B4B だけが並びます（
  実測）。nukta 列も別々です。`ଡ଼` を `ଡ`・`଼`・`ଡ଼`、`ଢ଼` を `ଢ`・`଼`・`ଢ଼` 
  の隣に宣言すると共存し、cmap には U+0B21 と U+0B3C と U+0B5C、U+0B22 と U+
  0B3C と U+0B5D だけが並びます（実測）。candrabindu 列も別々で、`କଁ` を `କ`
  ・`ଁ` の隣に宣言すると共存し、cmap には U+0B15 と U+0B01 だけが並びます（
  実測）。

- **名前の罠は両方向です。** 文字・書体名 `oriyaa`／`oriyaka`／`oriyara`／`o
  riyai`／`oriyavirama`／`oriyanukta`／`ka-oriya`／`oriya-ka`／`kaoriya`／`o
  riya`／`oriyalettera`／`letterka`／`oriyasignvirama`／`signvirama`／`viram
  a`／`halant`／`nukta`／`candrabindu`／`anusvara`／`visarga`／`avagraha`／`
  isshar`／`odia`／`odiaka`／`phala`／`repha`、裸の転写 `aa`／`ii`／`uu`／`v
  ocalicr`／`vocalicl`／`ee`／`ai`／`oo`／`au`／`ka`／`kha`／`ga`／`gha`／`n
  ga`／`ca`／`cha`／`ja`／`jha`／`nya`／`tta`／`ttha`／`dda`／`ddha`／`nna`
  ／`ta`／`tha`／`da`／`dha`／`na`／`pa`／`pha`／`ba`／`bha`／`ma`／`ya`／`r
  a`／`la`／`lla`／`va`／`sha`／`ssa`／`sa`／`ha`／`rra`／`rha`／`yya`／`wa`
  、母音記号名 `vowelsignaa`／`vowelsigni`／`vowelsignii`／`vowelsignu`／`vo
  welsignuu`／`vowelsignee`／`vowelsignai`／`vowelsignoo`／`vowelsignau`／`m
  atra`／`aakar`／`ailengthmark`／`aulengthmark`／`overline`、数字・通貨・un
  i 名 `oriyadigitzero`／`digitzero`／`oriyazero`／`rupee`／`rupees`／`oriya
  rupee`／`paisa`／`cents`／`dollars`／`apostrophe`／`uni0B05`／`u0b05`／`un
  i0B15`／`uni0B3F`／`uni0B4D`／`uni0B5C`／`uni0B66`／`fractiononequarter`／
  `onesixteenth`／`threesixteenths` は全て cmap に入らない死にグリフです（実
  測）。転写の例外は単独の `e`／`o`で、死なずに `e` は U+0065、`o` は U+006F
   へ入ります。同様に `a`／`i`／`u` は U+0061／U+0069／U+0075 へ入り（実測）
  、大文字の `A`／`E`／`I`／`O`／`U` も ASCII の U+0041／U+0045／U+0049／U+0
  04F／U+0055 へ入ります（実測）。行き先はオリヤー文字ではありません。`a` を
  字面 `ଅ`、`A` を `ଅ`、`i` を `ି` の隣に宣言すると共存し、cmap には U+0061 
  と U+0B05、U+0041 と U+0B05、U+0069 と U+0B3F が並びます（実測）。数字名 `
  zero`〜`nine` も U+0030〜U+0039 へ入ります。`period`／`comma`／`hyphen`／`
  asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`／`parenleft`／`pa
  renright`／`backslash`／`ellipsis`／`colon`／`question`／`exclam`／`quoted
  bl`／`quotesingle`／`semicolon` は U+002E／U+002C／U+002D／U+002A／U+007C
  ／U+002F／U+005B／U+005D／U+0028／U+0029／U+005C／U+2026／U+003A／U+003F／
  U+0021／U+0022／U+0027／U+003B へ入ります（実測）。`period` と字面 `କ`、`z
  ero` と字面 `୦` は共存して cmap に U+002E と U+0B15、U+0030 と U+0B66 が並
  びます（実測）。通貨名も死なず他所へ入ります。`dollar` は U+0024、`cent` 
  は U+00A2、`sterling` は U+00A3、`Euro` は U+20AC、`yen` は U+00A5 へ入り
  ます（実測）。`dollar`／`cent` はどちらも字面 `କ` と共存して cmap に U+002
  4 と U+0B15、U+00A2 と U+0B15 が並びます（実測）。分数名も分かれます。`one
  quarter` は U+00BC、`onehalf` は U+00BD、`threequarters` は U+00BE、`oneei
  ghth` は U+215B へ入り（実測）、`onequarter` と字面 `୲`、`onehalf` と `୳`
  、`oneeighth` と `୶`（分数1/8、U+0B76）は共存して cmap に U+00BC と U+0B72
  、U+00BD と U+0B73、U+215B と U+0B76 が並びます（実測）。`onesixteenth`／`
  threesixteenths` の方は死に名前です（上記実測）。オリヤー文字のコードポイ
  ントへ入るのは字面だけで、post 名は `uni0B05`／`uni0B06`／`uni0B15`／`uni0
  B30`／`uni0B3F`／`uni0B4D`／`uni0B5C` になります（読み戻し実測）。つまり `
  uni0B05` は字面 `ଅ` の行き先であって宣言して届く名前ではなく、`glyph("uni0
  B05")` と字面 `ଅ` の両宣言は post 名の衝突で `TH050` です（実測）。死に名
  前 `oriyaka`／`ka` は字面 `କ` の隣に警告なしで共存します（実測）。接尾辞付
  き字面 `ଅ.alt`／`ଅ.half`／`କ.half`／`କ.alt`／`କ.init`／`ି.alt`／`୍.alt`／`
  ଡ଼.alt` も入らず post 名は `_0B05.alt`／`_0B05.half`／`_0B15.half`／`_0B15.
  alt`／`_0B15.init`／`_0B3F.alt`／`_0B4D.alt`／`_0B5C.alt` です（実測）。`କ
  .half` は字面 `କ` と共存します（実測）。同じ字面の二重宣言は `TH050` です
  （実測）。

- **ブロックの残りも字面で入ります。** オリヤー文字ブロック U+0B00〜U+0B7F 
  の128件全て（未割り当ての隙間も含む）は `uniXXXX` の post 名で入ります（U+
  0B00〜U+0B3F、U+0B40〜U+0B7F の2回に分けて実測）。送り幅はコードポイントか
  ら自動では付きません。`ଅ`／`କ`／`ି`／`୍`／`ଡ଼`／`୦`／`୰` を `metrics` なし
  で幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実測）。母音記号・v
  irama だからといって送り幅0が自動で付くことはなく、変えるなら `metrics` に
  明示する必要があります。この例では `ି`／`୍` にも他と同じ1200を明示していま
  す。U+200B（ZWSP）／U+200C／U+200D は字面で入りますが `zwsp`／`zwnj`／`zwj
  ` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0／0 
  について、分離実測では `ଅ` 単独でどちらも0（`କ`・`ି`・`୍`・`ଡ଼`・`୦`・`୰` 
  単独でも0／0）、`space` 単独で範囲ビット 0x1、ラテン `A`／`a` 単独で 0x1 
  とコードページ 0x20000001 です（実測）。範囲ビットは `space` 由来です。オ
  リヤー文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ଡ଼` だけずれます。** 全て省略しても警告なしで生
  成され、他の送り幅は再現されますが、非対称な `ଡ଼`（lsb／rsb 200／240）だけ
  送り幅が1200から1160へ落ちます（実測）。`ଡ଼` の送り幅4096は `TH202`、700は 
  `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ଅ`／`ଆ`／`ର`／
  `ି`／`୍`／`ଡ଼` で受け付けられ（6種とも `Contour[0].Extremes.Bottom` の代替
  可。左部が y = 280 止まりの `ଆ` でも右縦棒が y = 0 に届くため可、中央が −3
  80 まで下りる `୍` でも両側の縦棒が y = 0 で終わるため可）、下端360で吊り下
  がる `କ` では `TH004` です（実測）。`CapHeight` は上端1720が `head.yMax` 
  になる `ଅ` だけ受け付け（`Contour[0].Extremes.Top` の代替可）、上端1560の
  他は `TH004` で、`sCapHeight` は0のままです。`XHeight`／`Descender` は7種
  全て `TH004` です（`Descender` は −380 の `୍` でも）。`HorizontalBar.Middl
  e` は `୍`／`ଡ଼` で可（`Contour[0].Extremes.Bottom` の代替可）で、`ଅ`／`ଆ`／
  `କ` は `TH068`、`ର`／`ି` は `TH004`、`VerticalPair.Leftmost` は7種全てで可
  で `Contour[0].Extremes.Left` の代替にもなります（実測）。例では全輪郭を `
  Extremes` の Left／Bottom／Top で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni0B05', 'uni0B06', 'uni0B15
', 'uni0B30', 'uni0B3F', 'uni0B4D', 'uni0B5C', 'space']`、cmap は Format 4／
12 とも U+0020 とオリヤー7件の8件、外接矩形は `ଅ`(200, 0, 1000, 1720)、`ଆ` (
200, 0, 1000, 1560)、`କ` (200, 360, 1000, 1560)、`ର` (200, 0, 1000, 1560)、`
ି` (200, 0, 1000, 1560)、`୍` (200, −380, 1000, 1560)、`ଡ଼` (200, 0, 960, 1560
)、命令長はグリフ順に26／26／14／14／26／14／14バイト、`hmtx` は7グリフとも 
(1200, 200)、`space` (512, 0) です。`head` 矩形は (100, −380, 1000, 1720)（x
Min は `.notdef`、yMin は `୍`、xMax は幅1000のグリフ、yMax は `ଅ`由来）、`hh
ea` の ascent／descent 1720／−380、`advanceWidthMax` 1200、`OS/2` の `sTypoA
scender`／`sTypoDescender` 1720／−380、`usWinAscent`／`usWinDescent` 1720／3
80で、`sxHeight` と `sCapHeight`はどちらも0です。出力に GSUB／GPOS／GDEF／CO
LR／CPAL テーブルはありません。全体チェックサムは `0xB1B0AFBA`（1588バイト）
です。実シェーパでの結合字・下接形（phala）形成、前置母音記号の並べ替え、二
部構成母音記号の分割・配置、candrabindu／anusvara／visarga の配置、nukta 列
の扱い、virama + ZWJ／ZWNJ の扱い、結合アクセントの配置、フォールバックと、
ラスタライザでの見え方は未検証です。

### 複合グリフ（`compose`）の書き方と止まり方

Standalone では、成分グリフを参照する複合グリフを
`compose` で書けます。実例は
[`../examples/compose-acute.tsharp`](../examples/compose-acute.tsharp)
（`A`＋`acute`→`Aacute`、輪郭は
[`../examples/outline-compose.json`](../examples/outline-compose.json)）、
解説は [`tutorial.md`](tutorial.md) 第2.6節です。

- 複合グリフ自身の輪郭項目は輪郭入力に要りません。
  成分の輪郭だけを与えます。`@(x, y)` は成分の配置
  オフセット（funits）で、省略すると (0, 0) です。
- 送り幅を省略すると、成分を展開した外接矩形から補完
  されます（例では `Aacute` が (1400, 100)）。
  `metrics("Aacute")` で明示もできます。
- 拘束は成分グリフ側に書きます。複合グリフの中の幾何
  セレクタは `TH032` です（純粋な `compute` ブロックは
  置け、命令列として保持されます）。`compose` 文は
  1グリフに1つ書いてください。
- 成分名が宣言に無いと `TH028`、成分を展開した外接矩形が
  int16 の範囲を超えると `TH063` で止まります。黙って
  切り捨てたり単純輪郭へ落としたりはしません。
- **Modify では意味が違います。** 既存フォントの複合構造を
  新規に作ったり、成分やオフセットを変えたりはできません。
  `compose` 宣言が入力フォントの既存成分列（成分名と
  オフセット、名前の大文字小文字を含む）と一致する場合
  だけ受理され、不一致は `TH073` です（DejaVu Sans の
  `Aacute` は成分が `A@(0, 0)`／`Acute@(1212, 373)` で、
  `acute` と小文字で書くと不一致になることを実測）。

### 文字が cmap に入らない／入る名前（Standalone）

Standalone 出力の cmap（Format 4／12）は、グリフ名から
コードポイントが決まるものだけをバインドします。
実測した規則は次のとおりです。

| グリフ名の形 | 例 | cmap |
|---|---|---|
| 単一文字 | `A`、`H` | その文字（U+0041、U+0048） |
| AGL 名 | `space`、`acute`、`Aacute`、`Alpha` | U+0020、U+00B4、U+00C1、U+0391 |
| エスケープ書きの単一文字 | `"\u{3042}"` | U+3042 |
| 開発用名 | `uni0043`、`u1F600`、`base_stem` | 入らない |
| `.notdef` | （自動合成） | 入らない |
| 字面の U+FFFF | `"\uffff"` | 入らない（センチネル） |

- 「グリフはあるのに文字として引けない」場合は、まず
  名前が上のどれかを確認してください。`uniXXXX` 形式の
  名前は他ツールではコードポイントを表す慣習がありますが、
  TrueSharp ではバインドされません。文字として引かせたい
  グリフは単一文字名か AGL 名で宣言してください。
- 同じコードポイントへ2つのグリフがバインドされる形
  （例: `acute` と字面の `´` の両方を宣言）は `TH040`
  で止まります。どちらか一方にしてください。
- AGL 名の判定表は fontTools の `AGL2UV`（586件）です。
  AGL 2.0 の `glyphlist.txt` との完全一致は未検証のため、
  表に無い名前は開発用名として扱われ、cmap に入りません。
  特定の名前が入るかどうかは、生成後に fontTools で
  cmap を読み戻して確認するのが確実です。
- Modify では cmap は入力フォントのものを保持規則に従って
  引き継ぎます。上表は Standalone 合成時の規則です。

## Modify の安全な手順

1. **元のフォントを原本として保持する。** 入力フォント自体は
   上書きされませんが、再実行のたびに原本から始めるのが原則です
   （下記「再適用で積み上がる」参照）。
2. **形式を確認する。** 対応は単一の TrueType 輪郭（`glyf`）
   フォントのみです。拡張子が `.ttf` でも中身が CFF のことが
   あります。fontTools で確認できます。

   ```python
   from fontTools.ttLib import TTFont
   f = TTFont("input.ttf")
   print(f.sfntVersion)            # 'OTTO' なら CFF 輪郭で非対応
   print(sorted(f.keys()))         # 'glyf' が無ければ非対応
   print(f["head"].unitsPerEm)     # Modify は 16〜16384
   print("fvar" in f)              # True なら可変フォントで非対応
   ```

3. **`--check` で先に検証する**（出力は書かれませんが生成までは
   行います）。
4. **まず既定の `keep-append` で試す。** 既存命令を保持して
   追加するので、`replace` より競合が起きにくい形です。
5. **出力を確認する。** fontTools で開けること、対象グリフに
   命令が入っていることを見られます。

   ```python
   f = TTFont("output.ttf")
   g = f["glyf"]["H"]
   print(len(g.program.bytecode) if hasattr(g, "program") else 0)
   ```

   ただし「命令が入っている」ことと「描画で効いている」ことは
   別です。ラスタライザによる挙動の同一性は保証範囲外です
   （[`../LIMITATIONS.md`](../LIMITATIONS.md) 参照）。

### 出力フォントへもう一度 Modify すると積み上がる

`keep-append` は冪等ではありません。出力フォントを入力にして
同じソースを再適用すると、命令がさらに追加されます
（実測例: DejaVuSans の `H` の命令は 44 バイト → 1回目 128 バイト
→ 2回目 212 バイト）。試行錯誤では毎回**原本**を入力にしてください。

### `replace` が `TH073` で拒否される

`replace` は、保持される既存命令が置換対象（fpgm／cvt、割当が
戻る Storage）を参照しないことを静的走査で証明できた範囲だけ
受理します。実在フォントでは参照グリフが千件規模になることも
珍しくありません。手順は次のとおりです。

1. `--list-references` で孤立参照を全件列挙します。出力は書かれず、
   参照が残れば終了コード 1、無ければ 0 です。この 1 は
   「生成の失敗」ではなく「参照が残っている」という結果です。
   列挙の前に件数の要約行（内訳・除去可／不可・総行数等）が
   出るので、規模を先に知ることができます。
   設定へ貼れる `[[modify.glyphs]]` 対象リストも出ます。
2. 対象リストを設定へ貼るか、明示オプトインの
   `--auto-remove-referencing-glyphs` を使います。後者は参照
   グリフの**既存命令そのものを除去**するので、それらのグリフの
   既存ヒンティングは失われます。除去された gid は報告されます。
   保持される prep／fpgm 側の参照は解消できず、その場合は
   部分除去せず `TH073` のままです。
3. どちらも望ましくなければ `keep-append` に戻してください。
   参照命令自体の自動書き換えは未実装で、到達不能な参照も
   列挙・除去対象になる保守的な判定です。

なお `TH073` は孤立参照専用ではありません。Storage[0]／stab の
host-time 共存（`--stab-host-time` 参照）、オプション競合、
asm 絶対参照の再配置不能でも出ます。診断の詳細文（1行目の
`TH073 ...:` の後ろ）で原因を判別してください。

### コンポーネント別モードと `gasp`

コンポーネント別モード（`[modify.components]`）は設定ファイルでのみ
指定できます。省略したコンポーネントは `mode` に従いますが、
`gasp` のみ既定は `keep` です。「全体を `replace` にしたのに
`gasp` が残っている」のは仕様どおりです。

### タミル文字（`க்க`／`கி`／`கொ`）で詰まる

実例は
[`../examples/tamil-letters.tsharp`](../examples/tamil-letters.tsharp)
（字面の `அ`／`ஆ`／`க`／`ர`／`ி`／`்`／`ற`。輪郭は
[`../examples/outline-tamil.json`](../examples/outline-tamil.json)
）で、次を実測しています。

- **結合字・前置母音記号の並べ替え・二部構成母音記号・akh 列・au length ma
  rk 列は行われません。** 7グリフは U+0B85／U+0B86／U+0B95／U+0BB0／U+0B
  BF／U+0BCD／U+0BB1 へ入るだけで、出力に GSUB／GPOS／GDEF はないため、`
  க` と `்` を宣言しても結合字 `க்க` は作られず、Grantha の `க்ஷ`（ksha
  ）や `ஸ்ரீ`（sri）も作られず、`கி`／`கெ` の前置母音記号の並べ替え・配
  置も、`கொ`／`கௌ` の二部構成母音記号の分割・配置も、`ஃக` や `கௌௗ` が1グ
  リフへ合成されることもありません（実測）。シェーピングはテキストエンジ
  ン側の仕事で、未検証です。他の形は別々に入ります。`ஃ`（akh、U+0B83）／
  `அ`／`ஆ`／`இ`（i、U+0B87）／`எ`（e、U+0B8E）／`ஒ`（o、U+0B92）／`க`／`
  ங`（nga、U+0B99）／`ச`（ca、U+0B9A）／`ஜ`（ja、U+0B9C）／`ஞ`（nya、U+0
  B9E）／`ட`（tta、U+0B9F）／`ண`（nna、U+0BA3）／`த`（ta、U+0BA4）／`ந`
  （na、U+0BA8）／`ப`（pa、U+0BAA）／`ம`（ma、U+0BAE）／`ய`（ya、U+0BAF
  ）／`ர`／`ற`／`ல`（la、U+0BB2）／`ள`（lla、U+0BB3）／`ழ`（zha、U+0BB4
  ）／`வ`（va、U+0BB5）／`ஶ`（sha、U+0BB6）／`ஷ`（ssa、U+0BB7）／`ஸ`（sa
  、U+0BB8）／`ஹ`（ha、U+0BB9）／`ா`（母音記号 aa、U+0BBE）／`ி`／`ீ`（
  母音記号 ii、U+0BC0）／`ு`（母音記号 u、U+0BC1）／`ெ`（母音記号 e、U+0
  BC6）／`ே`（母音記号 ee、U+0BC7）／`ை`（母音記号 ai、U+0BC8）／`ொ`（母
  音記号 o、U+0BCA）／`ோ`（母音記号 oo、U+0BCB）／`ௌ`（母音記号 au、U+0B
  CC）／`்`／`ௐ`（om、U+0BD0）／`ௗ`（au length mark、U+0BD7）／`௧`（数字
  1、U+0BE7）／`௯`（数字9、U+0BEF）／`௰`（number ten、U+0BF0）／`௹`（rup
  ee sign、U+0BF9）／`௺`（number sign、U+0BFA） を並べて宣言するとそれぞ
  れのコードポイントへ入ります（実測）。文字列をそのままグリフ名に書いて
  も入らず、`க்க`／`க்ஷ`／`ஸ்ரீ`／`கி`／`கெ`／`கொ`／`கௌ`／`க்‍`／`க்‌க`
  ／`க́`／`கு`／`அஆ`／`ஃக`／`கௌௗ`／`ங்க`／`ட்ட`／`ர்க`／`கை`／`ழ்` は po
  st 名 `_0B95_0BCD_0B95`／`_0B95_0BCD_0BB7`／`_0BB8_0BCD_0BB0_0BC0`／`_
  0B95_0BBF`／`_0B95_0BC6`／`_0B95_0BCA`／`_0B95_0BCC`／`_0B95_0BCD_200D
  `／`_0B95_0BCD_200C_0B95`／`_0B95_0301`／`_0B95_0BC1`／`_0B85_0B86`／`
  _0B83_0B95`／`_0B95_0BCC_0BD7`／`_0B99_0BCD_0B95`／`_0B9F_0BCD_0B9F`／
  `_0BB0_0BCD_0B95`／`_0B95_0BC8`／`_0BB4_0BCD` の死にグリフです（実測）
  。部品は別々に入ります。`க்க` を `க` と `்`、`க்ஷ` を `க`・`்`・`ஷ`、`
  கி` を `க` と `ி` の隣に宣言すると文字列名は死んだまま共存し、部品がそ
  れぞれのコードポイントへ入ります（実測）。二部構成も別々で、`கொ` を `க
  `・`ெ`・`ா`・`ொ` の隣に宣言すると共存し、cmap には U+0B95 と U+0BC6 と
   U+0BBE と U+0BCA だけが並びます（実測）。sri 列も別々で、`ஸ்ரீ` を `ஸ
  `・`்`・`ர`・`ீ` の隣に宣言すると共存し、cmap には U+0BB8 と U+0BCD と
   U+0BB0 と U+0BC0 だけが並びます（実測）。akh 列も別々で、`ஃக` を `ஃ`
  ・`க` の隣に宣言すると共存し、cmap には U+0B83 と U+0B95 だけが並びま
  す（実測）。

- **名前の罠は両方向です。** 文字・書体名 `tamila`／`tamilka`／`tamilra`／
  `tamili`／`tamilvirama`／`tamilpulli`／`ka-tamil`／`tamil-ka`／`katami
  l`／`tamil`／`tamillettera`／`letterka`／`tamilsignvirama`／`signviram
  a`／`virama`／`pulli`／`akh`／`aytham`／`aytam`／`grantha`／`ksha`／`s
  ri`／`om`、裸の転写 `aa`／`ii`／`uu`／`ee`／`ai`／`oo`／`au`／`ka`／`n
  ga`／`ca`／`nya`／`tta`／`nna`／`ta`／`na`／`pa`／`ma`／`ya`／`ra`／`r
  ra`／`la`／`lla`／`zha`／`va`／`sha`／`ssa`／`sa`／`ha`、母音記号名 `v
  owelsignaa`／`vowelsigni`／`vowelsignii`／`vowelsignu`／`vowelsignuu`
  ／`vowelsignee`／`vowelsignai`／`vowelsignoo`／`vowelsignau`／`matra`
  ／`aakar`／`aulengthmark`、数字・通貨・uni 名 `tamildigitone`／`digito
  ne`／`tamilone`／`rupee`／`rupees`／`tamilrupee`／`paisa`／`cents`／`d
  ollars`／`uni0B85`／`u0b85`／`uni0B95`／`uni0BBF`／`uni0BCD`／`uni0BB1
  `／`uni0BE7`／`numberten`／`numberhundred`／`numberthousand`／`ten`／`
  hundred`／`thousand`／`daysign`／`monthsign`／`yearsign`／`debitsign`
  ／`creditsign` は全て cmap に入らない死にグリフです（実測）。転写の例
  外は単独の `e`／`o`で、死なずに `e` は U+0065、`o` は U+006F へ入りま
  す。同様に `a`／`i`／`u` は U+0061／U+0069／U+0075 へ入り（実測）、大
  文字の `A`／`E`／`I`／`O`／`U` も ASCII の U+0041／U+0045／U+0049／U+0
  04F／U+0055 へ入ります（実測）。行き先はタミル文字ではありません。`a` 
  を字面 `அ`、`A` を `அ`、`i` を `ி` の隣に宣言すると共存し、cmap には U
  +0061 と U+0B85、U+0041 と U+0B85、U+0069 と U+0BBF が並びます（実測）
  。数字名 `zero`〜`nine` も U+0030〜U+0039 へ入ります。`period`／`comma
  `／`hyphen`／`asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`
  ／`parenleft`／`parenright`／`backslash`／`ellipsis`／`colon`／`questi
  on`／`exclam`／`quotedbl`／`quotesingle`／`semicolon` は U+002E／U+002
  C／U+002D／U+002A／U+007C／U+002F／U+005B／U+005D／U+0028／U+0029／U+0
  05C／U+2026／U+003A／U+003F／U+0021／U+0022／U+0027／U+003B へ入ります
  （実測）。`period` と字面 `க`、`zero` と字面 `௧` は共存して cmap に U+
  002E と U+0B95、U+0030 と U+0BE7 が並びます（実測）。通貨名も死なず他
  所へ入ります。`dollar` は U+0024、`cent` は U+00A2、`sterling` は U+00
  A3、`Euro` は U+20AC、`yen` は U+00A5 へ入ります（実測）。`dollar`／`c
  ent` はどちらも字面 `க` と共存して cmap に U+0024 と U+0B95、U+00A2 と
   U+0B95 が並びます（実測）。`numbersign` も死なず、タミルの number sig
  n U+0BFA でなく U+0023（`#`）へ入ります（実測）。`numbersign` と字面 `
  ௺` は共存して cmap に U+0023 と U+0BFA が並びます（実測）。タミル文字
  のコードポイントへ入るのは字面だけで、post 名は `uni0B85`／`uni0B86`／
  `uni0B95`／`uni0BB0`／`uni0BBF`／`uni0BCD`／`uni0BB1` になります（読み
  戻し実測）。つまり `uni0B85` は字面 `அ` の行き先であって宣言して届く名
  前ではなく、`glyph("uni0B85")` と字面 `அ` の両宣言は post 名の衝突で `
  TH050` です（実測）。死に名前 `tamilka`／`ka` は字面 `க` の隣に警告な
  しで共存します（実測）。接尾辞付き字面 `அ.alt`／`அ.half`／`க.half`／`க
  .alt`／`க.init`／`ி.alt`／`்.alt`／`ற.alt` も入らず post 名は `_0B85.a
  lt`／`_0B85.half`／`_0B95.half`／`_0B95.alt`／`_0B95.init`／`_0BBF.alt
  `／`_0BCD.alt`／`_0BB1.alt` です（実測）。`க.half` は字面 `க` と共存し
  ます（実測）。同じ字面の二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** タミル文字ブロック U+0B80〜U+0BFF 
  の128件全て（未割り当ての隙間も含む）は `uniXXXX` の post 名で入ります
  （U+0B80〜U+0BBF、U+0BC0〜U+0BFF の2回に分けて実測）。送り幅はコードポ
  イントから自動では付きません。`அ`／`க`／`ி`／`்`／`ற`／`௧`／`௹` を `me
  trics` なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実測
  ）。母音記号・virama だからといって送り幅0が自動で付くことはなく、変え
  るなら `metrics` に明示する必要があります。この例では `ி`／`்` にも他
  と同じ1200を明示しています。U+200B（ZWSP）／U+200C／U+200D は字面で入
  りますが `zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0／0
   について、分離実測では `அ` 単独でどちらも0（`க`・`ி`・`்`・`ற`・`௧`・
  `௹` 単独でも0／0）、`space` 単独で範囲ビット 0x1、ラテン `A`／`a` 単独
  で 0x1 とコードページ 0x20000001 です（実測）。範囲ビットは `space` 由
  来です。タミル文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ற` だけずれます。** 全て省略しても警告なしで
  生成され、他の送り幅は再現されますが、非対称な `ற`（lsb／rsb 200／240
  ）だけ送り幅が1200から1160へ落ちます（実測）。`ற` の送り幅4096は `TH20
  2`、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `அ`／`ஆ`／`ர`
  ／`ி`／`்`／`ற` で受け付けられ（6種とも `Contour[0].Extremes.Bottom` 
  の代替可。左部が y = 280 止まりの `ஆ` でも右縦棒が y = 0 に届くため可
  、中央が −380 まで下りる `்` でも両側の縦棒が y = 0 で終わるため可）、
  下端360で吊り下がる `க` では `TH004` です（実測）。`CapHeight` は上端1
  720が `head.yMax` になる `அ` だけ受け付け（`Contour[0].Extremes.Top` 
  の代替可）、上端1560の他は `TH004` で、`sCapHeight` は0のままです。`XH
  eight`／`Descender` は7種全て `TH004` です（`Descender` は −380 の `்`
   でも）。`HorizontalBar.Middle` は `்`／`ற` で可（`Contour[0].Extremes
  .Bottom` の代替可）で、`அ`／`ஆ`／`க` は `TH068`、`ர`／`ி` は `TH004`、
  `VerticalPair.Leftmost` は7種全てで可で `Contour[0].Extremes.Left` の
  代替にもなります（実測）。例では全輪郭を `Extremes` の Left／Bottom／T
  op で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni0B85', 'uni0B86', 'uni
0B95', 'uni0BB0', 'uni0BBF', 'uni0BCD', 'uni0BB1', 'space']`、cmap は Fo
rmat 4／12 とも U+0020 とタミル7件の8件、外接矩形は `அ`(200, 0, 1000, 17
20)、`ஆ` (200, 0, 1000, 1560)、`க` (200, 360, 1000, 1560)、`ர` (200, 0, 
1000, 1560)、`ி` (200, 0, 1000, 1560)、`்` (200, −380, 1000, 1560)、`ற` 
(200, 0, 960, 1560)、命令長はグリフ順に26／26／14／14／26／14／14バイト
、`hmtx` は7グリフとも (1200, 200)、`space` (512, 0) です。`head` 矩形は
 (100, −380, 1000, 1720)（xMin は `.notdef`、yMin は `்`、xMax は幅1000
のグリフ、yMax は `அ`由来）、`hhea` の ascent／descent 1720／−380、`adva
nceWidthMax` 1200、`OS/2` の `sTypoAscender`／`sTypoDescender` 1720／−38
0、`usWinAscent`／`usWinDescent` 1720／380で、`sxHeight` と `sCapHeight`
はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありませ
ん。全体チェックサムは `0xB1B0AFBA`（1584バイト）です。実シェーパでの結
合字（ksha・sri 含む）形成、前置母音記号の並べ替え、二部構成母音記号の分
割・配置、akh 列・au length mark 列の扱い、virama + ZWJ／ZWNJ の扱い、結
合アクセントの配置、フォールバックと、ラスタライザでの見え方は未検証です
。


### カンナダ文字（`ಕ್ಕ`／`ಕಿ`／`ಕೊ`）で詰まる

実例は [`../examples/kannada-letters.tsharp`](../examples/kannada-letter
s.tsharp)（字面の `ಅ`／`ಆ`／`ಕ`／`ರ`／`ಿ`／`್`／`ಱ`。輪郭は [`../example
s/outline-kannada.json`](../examples/outline-kannada.json)）で、次を実測
しています。

- **結合字（ksha・jna・arkavattu 含む）・母音記号の並べ替え／分割・anusv
ara／visarga の配置は行われません。** 7グリフは U+0C85／U+0C86／U+0C95／
U+0CB0／U+0CBF／U+0CCD／U+0CB1 へ入るだけで、出力に GSUB／GPOS／GDEF は
ないため、`ಕ` と `್` を宣言しても結合字 `ಕ್ಕ` は作られず、`ಕ್ಷ`（ksha）
や `ಜ್ಞ`（jna）も作られず、`ರ್ಕ` が arkavattu 形へ変わることもなく、`ಕಿ`
／`ಕೆ`／`ಕೊ`／`ಕೌ` の母音記号の並べ替え・分割・配置も、`ಕಂ`／`ಕಃ` が1グ
リフへ合成されることもありません（実測）。母音記号 o（U+0CCA）は U+0CC6 
+ U+0CC2 へ、oo（U+0CCB）／ee（U+0CC7）は length mark（U+0CD5）と、ai（U
+0CC8）は ai length mark（U+0CD6）と、ii（U+0CC0）は母音記号 i と length
 mark へ分解される関係にありますが、その分解・合成も行われません（実測）
。シェーピングはテキストエンジン側の仕事で、未検証です。他の形は別々に入
ります。`ಀ`（spacing candrabindu、U+0C80）／`ಁ`（candrabindu、U+0C81）／
`ಂ`（anusvara、U+0C82）／`ಃ`（visarga、U+0C83）／`಄`（siddham、U+0C84）
／`ಅ`／`ಆ`／`ಇ`（i、U+0C87）／`ಎ`（e、U+0C8E）／`ಒ`（o、U+0C92）／`ಕ`／`
ಙ`（nga、U+0C99）／`ಚ`（ca、U+0C9A）／`ಜ`（ja、U+0C9C）／`ಞ`（nya、U+0C9
E）／`ಟ`（tta、U+0C9F）／`ಣ`（nna、U+0CA3）／`ತ`（ta、U+0CA4）／`ನ`（na
、U+0CA8）／`ಪ`（pa、U+0CAA）／`ಮ`（ma、U+0CAE）／`ಯ`（ya、U+0CAF）／`ರ`
／`ಱ`／`ಲ`（la、U+0CB2）／`ಳ`（lla、U+0CB3）／`ವ`（va、U+0CB5）／`ಶ`（sh
a、U+0CB6）／`ಷ`（ssa、U+0CB7）／`ಸ`（sa、U+0CB8）／`ಹ`（ha、U+0CB9）／`
಼`（nukta、U+0CBC）／`ಽ`（avagraha、U+0CBD）／`ಾ`（母音記号 aa、U+0CBE）
／`ಿ`／`ೀ`（母音記号 ii、U+0CC0）／`ು`（母音記号 u、U+0CC1）／`ೆ`（母音
記号 e、U+0CC6）／`ೇ`（母音記号 ee、U+0CC7）／`ೈ`（母音記号 ai、U+0CC8）
／`ೊ`（母音記号 o、U+0CCA）／`ೋ`（母音記号 oo、U+0CCB）／`ೌ`（母音記号 a
u、U+0CCC）／`್`／`ೕ`（length mark、U+0CD5）／`ೖ`（ai length mark、U+0CD
6）／`೧`（数字1、U+0CE7）／`೯`（数字9、U+0CEF）／`ೱ`（jihvamuliya、U+0CF
1）／`ೲ`（upadhmaniya、U+0CF2） を並べて宣言するとそれぞれのコードポイン
トへ入ります（実測）。文字列をそのままグリフ名に書いても入らず、`ಕ್ಕ`／`
ಕ್ಷ`／`ಜ್ಞ`／`ರ್ಕ`／`ಕಿ`／`ಕೆ`／`ಕೊ`／`ಕೌ`／`ಕ್‍`／`ಕ್‌ಕ`／`ಕ́`／`ಕು`／`
ಅಆ`／`ಕಂ`／`ಕಃ`／`ಕೀ`／`ಕೇ`／`ಕೈ`／`ಕೋ`／`ಙ್ಕ`／`ಟ್ಟ`／`ಕ಼`／`ಓಂ` は pos
t 名 `_0C95_0CCD_0C95`／`_0C95_0CCD_0CB7`／`_0C9C_0CCD_0C9E`／`_0CB0_0CC
D_0C95`／`_0C95_0CBF`／`_0C95_0CC6`／`_0C95_0CCA`／`_0C95_0CCC`／`_0C95_
0CCD_200D`／`_0C95_0CCD_200C_0C95`／`_0C95_0301`／`_0C95_0CC1`／`_0C85_0
C86`／`_0C95_0C82`／`_0C95_0C83`／`_0C95_0CC0`／`_0C95_0CC7`／`_0C95_0CC
8`／`_0C95_0CCB`／`_0C99_0CCD_0C95`／`_0C9F_0CCD_0C9F`／`_0C95_0CBC`／`_
0C93_0C82` の死にグリフです（実測）。部品は別々に入ります。`ಕ್ಕ` を `ಕ` 
と `್`、`ಕ್ಷ` を `ಕ`・`್`・`ಷ`、`ರ್ಕ` を `ರ`・`್`・`ಕ`、`ಕಿ` を `ಕ` と `
ಿ` の隣に宣言すると文字列名は死んだまま共存し、部品がそれぞれのコードポ
イントへ入ります（実測）。分解形も別々で、`ಕೊ` を `ಕ`・`ೆ`・`ೂ`・`ೊ` の
隣に宣言すると共存し、cmap には U+0C95 と U+0CC6 と U+0CC2 と U+0CCA だ
けが並びます（実測）。`ಕೋ` を `ಕ`・`ೊ`・`ೕ`・`ೋ`、`ಕೈ` を `ಕ`・`ೆ`・`ೖ`
・`ೈ` の隣に宣言した場合も同様に共存し、cmap には部品と完成形のコードポ
イントだけが並びます（実測）。anusvara 列も別々で、`ಕಂ` を `ಕ`・`ಂ` の隣
に宣言すると共存し、cmap には U+0C95 と U+0C82 だけが並びます（実測）。

- **名前の罠は両方向です。** 文字・書体名 `kannadaa`／`kannadaka`／`kann
adara`／`kannadai`／`kannadavirama`／`ka-kannada`／`kannada-ka`／`kakann
ada`／`kannada`／`kannadalettera`／`letterka`／`kannadasignvirama`／`sig
nvirama`／`virama`／`halant`／`pulli`／`arkavattu`／`reph`／`ksha`／`jna
`／`om`／`siddham`／`avagraha`／`jihvamuliya`／`upadhmaniya`／`candrabin
du`／`anusvara`／`visarga`／`nukta`、裸の転写 `aa`／`ii`／`uu`／`ee`／`a
i`／`oo`／`au`／`ka`／`kha`／`ga`／`nga`／`ca`／`ja`／`nya`／`tta`／`nna
`／`ta`／`na`／`pa`／`ma`／`ya`／`ra`／`rra`／`la`／`lla`／`va`／`sha`／
`ssa`／`sa`／`ha`／`fa`、母音記号・length mark 名 `vowelsignaa`／`vowels
igni`／`vowelsignii`／`vowelsignu`／`vowelsignuu`／`vowelsigne`／`vowels
ignee`／`vowelsignai`／`vowelsigno`／`vowelsignoo`／`vowelsignau`／`matr
a`／`aakar`／`lengthmark`／`ailengthmark`、数字・通貨・uni 名 `kannadadi
gitone`／`digitone`／`kannadaone`／`rupee`／`rupees`／`kannadarupee`／`p
aisa`／`cents`／`dollars`／`uni0C85`／`u0c85`／`uni0C95`／`uni0CBF`／`un
i0CCD`／`uni0CB1`／`uni0CE7` は全て cmap に入らない死にグリフです（実測
）。転写の例外は単独の `e`／`o`で、死なずに `e` は U+0065、`o` は U+006F
 へ入ります。同様に `a`／`i`／`u` は U+0061／U+0069／U+0075 へ入り（実測
）、大文字の `A`／`E`／`I`／`O`／`U` も ASCII の U+0041／U+0045／U+0049
／U+004F／U+0055 へ入ります（実測）。行き先はカンナダ文字ではありません
。`a` を字面 `ಅ`、`A` を `ಅ`、`i` を `ಿ` の隣に宣言すると共存し、cmap に
は U+0061 と U+0C85、U+0041 と U+0C85、U+0069 と U+0CBF が並びます（実測
）。数字名 `zero`〜`nine` も U+0030〜U+0039 へ入ります。`period`／`comma
`／`hyphen`／`asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`／
`parenleft`／`parenright`／`backslash`／`ellipsis`／`colon`／`question`
／`exclam`／`quotedbl`／`quotesingle`／`semicolon` は U+002E／U+002C／U+
002D／U+002A／U+007C／U+002F／U+005B／U+005D／U+0028／U+0029／U+005C／U+
2026／U+003A／U+003F／U+0021／U+0022／U+0027／U+003B へ入ります（実測）
。`period` と字面 `ಕ`、`zero` と字面 `೧` は共存して cmap に U+002E と U+
0C95、U+0030 と U+0CE7 が並びます（実測）。通貨名も死なず他所へ入ります
。`dollar` は U+0024、`cent` は U+00A2、`sterling` は U+00A3、`Euro` は 
U+20AC、`yen` は U+00A5 へ入ります（実測）。`dollar`／`cent` はどちらも
字面 `ಕ` と共存して cmap に U+0024 と U+0C95、U+00A2 と U+0C95 が並びま
す（実測）。カンナダ文字のコードポイントへ入るのは字面だけで、post 名は 
`uni0C85`／`uni0C86`／`uni0C95`／`uni0CB0`／`uni0CBF`／`uni0CCD`／`uni0C
B1` になります（読み戻し実測）。つまり `uni0C85` は字面 `ಅ` の行き先であ
って宣言して届く名前ではなく、`glyph("uni0C85")` と字面 `ಅ` の両宣言は p
ost 名の衝突で `TH050` です（実測）。死に名前 `kannadaka`／`ka` は字面 `
ಕ` の隣に警告なしで共存します（実測）。接尾辞付き字面 `ಅ.alt`／`ಅ.half`
／`ಕ.half`／`ಕ.alt`／`ಕ.init`／`ಿ.alt`／`್.alt`／`ಱ.alt` も入らず post 
名は `_0C85.alt`／`_0C85.half`／`_0C95.half`／`_0C95.alt`／`_0C95.init`
／`_0CBF.alt`／`_0CCD.alt`／`_0CB1.alt` です（実測）。`ಕ.half` は字面 `ಕ
` と共存します（実測）。同じ字面の二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** カンナダ文字ブロック U+0C80〜U+0C
FF の128件全て（未割り当ての隙間も含む）は `uniXXXX` の post 名で入りま
す（U+0C80〜U+0CBF、U+0CC0〜U+0CFF の2回に分けて実測）。送り幅はコードポ
イントから自動では付きません。`ಅ`／`ಕ`／`ಿ`／`್`／`ಱ`／`೧`／`ಂ` を `metr
ics` なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実測）。
母音記号・virama だからといって送り幅0が自動で付くことはなく、変えるなら
 `metrics` に明示する必要があります。この例では `ಿ`／`್` にも他と同じ120
0を明示しています。U+200B（ZWSP）／U+200C／U+200D は字面で入りますが `zw
sp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0
／0 について、分離実測では `ಅ` 単独でどちらも0（`ಕ`・`ಿ`・`್`・`ಱ`・`೧`
・`ಂ` 単独でも0／0）、`space` 単独で範囲ビット 0x1、ラテン `A`／`a` 単独
で 0x1 とコードページ 0x20000001 です（実測）。範囲ビットは `space` 由来
です。カンナダ文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ಱ` だけずれます。** 全て省略しても警告なし
で生成され、他の送り幅は再現されますが、非対称な `ಱ`（lsb／rsb 200／220
）だけ送り幅が1200から1180へ落ちます（実測）。`ಱ` の送り幅4096は `TH202`
、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ಅ`／`ಆ`／`
ರ`／`ಿ`／`್`／`ಱ` で受け付けられ（6種とも `Contour[0].Extremes.Bottom` 
の代替可。左部が y = 300 止まりの `ಆ` でも右縦棒が y = 0 に届くため可、
中央が −360 まで下りる `್` でも両側の縦棒が y = 0 で終わるため可）、下端
340で吊り下がる `ಕ` では `TH004` です（実測）。`CapHeight` は上端1740が 
`head.yMax` になる `ಅ` だけ受け付け（`Contour[0].Extremes.Top` の代替可
）、上端1580の他は `TH004` で、`sCapHeight` は0のままです。`XHeight`／`D
escender` は7種全て `TH004` です（`Descender` は −360 の `್` でも）。`Ho
rizontalBar.Middle` は `್`／`ಱ` で可（`Contour[0].Extremes.Bottom` の代
替可）で、`ಅ`／`ಆ`／`ಕ` は `TH068`、`ರ`／`ಿ` は `TH004`、`VerticalPair.L
eftmost` は7種全てで可で `Contour[0].Extremes.Left` の代替にもなります（
実測）。例では全輪郭を `Extremes` の Left／Bottom／Top で拘束して扱いを
揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni0C85', 'uni0C86', 'uni
0C95', 'uni0CB0', 'uni0CBF', 'uni0CCD', 'uni0CB1', 'space']`、cmap は Fo
rmat 4／12 とも U+0020 とカンナダ7件の8件、外接矩形は `ಅ`(200, 0, 1000, 
1740)、`ಆ` (200, 0, 1000, 1580)、`ಕ` (200, 340, 1000, 1580)、`ರ` (200, 0
, 1000, 1580)、`ಿ` (200, 0, 1000, 1580)、`್` (200, −360, 1000, 1580)、`ಱ
` (200, 0, 980, 1580)、命令長はグリフ順に26／26／14／14／26／14／14バイ
ト、`hmtx` は7グリフとも (1200, 200)、`space` (512, 0) です。`head` 矩形
は (100, −360, 1000, 1740)（xMin は `.notdef`、yMin は `್`、xMax は幅100
0のグリフ、yMax は `ಅ`由来）、`hhea` の ascent／descent 1740／−360、`adv
anceWidthMax` 1200、`OS/2` の `sTypoAscender`／`sTypoDescender` 1740／−3
60、`usWinAscent`／`usWinDescent` 1740／360で、`sxHeight` と `sCapHeight
`はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありませ
ん。全体チェックサムは `0xB1B0AFBA`（1588バイト）です。実シェーパでの結
合字（ksha・jna・arkavattu 含む）形成、母音記号の並べ替え・分解／合成・
配置、anusvara／visarga／nukta の扱い、virama + ZWJ／ZWNJ の扱い、結合ア
クセントの配置、フォールバックと、ラスタライザでの見え方は未検証です。

### テルグ文字（`క్క`／`కి`／`కొ`）で詰まる

実例は [`../examples/telugu-letters.tsharp`](../examples/telugu-letters.
tsharp)（字面の `అ`／`ఆ`／`క`／`ర`／`ి`／`్`／`ఱ`。輪郭は [`../examples/
outline-telugu.json`](../examples/outline-telugu.json)）で、次を実測して
います。

- **結合字（下接形 vattu、ksha・jna 含む）・母音記号の並べ替え／分割・an
usvara／visarga の配置は行われません。** 7グリフは U+0C05／U+0C06／U+0C1
5／U+0C30／U+0C3F／U+0C4D／U+0C31 へ入るだけで、出力に GSUB／GPOS／GDEF 
はないため、`క` と `్` を宣言しても結合字 `క్క` は作られず、`క్ష`（ksha
）や `జ్ఞ`（jna）も作られず、`ర్క` が ra+virama の形へ変わることもなく、
`కి`／`కె`／`కొ`／`కౌ` の母音記号の並べ替え・分割・配置も、`కం`／`కః` が
1グリフへ合成されることもありません（実測）。母音記号 ai（U+0C48）は U+0
C46 + U+0C56（ai length mark）へ分解される関係にありますが、その分解・合
成も行われません（実測）。シェーピングはテキストエンジン側の仕事で、未検
証です。他の形は別々に入ります。`ఀ`（combining candrabindu above、U+0C00
）／`ఁ`（candrabindu、U+0C01）／`ం`（anusvara、U+0C02）／`ః`（visarga、U
+0C03）／`ఄ`（combining anusvara above、U+0C04）／`అ`／`ఆ`／`ఇ`（i、U+0C
07）／`ఎ`（e、U+0C0E）／`ఒ`（o、U+0C12）／`క`／`ఙ`（nga、U+0C19）／`చ`（
ca、U+0C1A）／`జ`（ja、U+0C1C）／`ఞ`（nya、U+0C1E）／`ట`（tta、U+0C1F）
／`ణ`（nna、U+0C23）／`త`（ta、U+0C24）／`న`（na、U+0C28）／`ప`（pa、U+0
C2A）／`మ`（ma、U+0C2E）／`య`（ya、U+0C2F）／`ర`／`ఱ`／`ల`（la、U+0C32）
／`ళ`（lla、U+0C33）／`ఴ`（llla、U+0C34）／`వ`（va、U+0C35）／`శ`（sha、
U+0C36）／`ష`（ssa、U+0C37）／`స`（sa、U+0C38）／`హ`（ha、U+0C39）／`఼`
（nukta、U+0C3C）／`ఽ`（avagraha、U+0C3D）／`ా`（母音記号 aa、U+0C3E）／
`ి`／`ీ`（母音記号 ii、U+0C40）／`ు`（母音記号 u、U+0C41）／`ె`（母音記
号 e、U+0C46）／`ే`（母音記号 ee、U+0C47）／`ై`（母音記号 ai、U+0C48）／
`ొ`（母音記号 o、U+0C4A）／`ో`（母音記号 oo、U+0C4B）／`ౌ`（母音記号 au
、U+0C4C）／`్`／`ౕ`（length mark、U+0C55）／`ౖ`（ai length mark、U+0C56
）／`ౘ`（tsa、U+0C58）／`ౙ`（dza、U+0C59）／`ౝ`（nakaara pollu、U+0C5D）
／`౧`（数字1、U+0C67）／`౯`（数字9、U+0C6F）／`౷`（siddham、U+0C77）／`౿
`（tuumu、U+0C7F） を並べて宣言するとそれぞれのコードポイントへ入ります
（実測）。文字列をそのままグリフ名に書いても入らず、`క్క`／`క్ష`／`జ్ఞ`
／`ర్క`／`కి`／`కె`／`కొ`／`కౌ`／`క్‍`／`క్‌క`／`క́`／`కు`／`అఆ`／`కం`／
`కః`／`కీ`／`కే`／`కై`／`కో`／`ఙ్క`／`ట్ట`／`క఼`／`ఓం` は post 名 `_0C15
_0C4D_0C15`／`_0C15_0C4D_0C37`／`_0C1C_0C4D_0C1E`／`_0C30_0C4D_0C15`／`_
0C15_0C3F`／`_0C15_0C46`／`_0C15_0C4A`／`_0C15_0C4C`／`_0C15_0C4D_200D`
／`_0C15_0C4D_200C_0C15`／`_0C15_0301`／`_0C15_0C41`／`_0C05_0C06`／`_0C
15_0C02`／`_0C15_0C03`／`_0C15_0C40`／`_0C15_0C47`／`_0C15_0C48`／`_0C15
_0C4B`／`_0C19_0C4D_0C15`／`_0C1F_0C4D_0C1F`／`_0C15_0C3C`／`_0C13_0C02`
の死にグリフです（実測）。部品は別々に入ります。`క్క` を `క` と `్`、`క్
ష` を `క`・`్`・`ష`、`ర్క` を `ర`・`్`・`క`、`కి` を `క` と `ి` の隣に宣
言すると文字列名は死んだまま共存し、部品がそれぞれのコードポイントへ入り
ます（実測）。分解形も別々で、`కై` を `క`・`ె`・`ౖ`・`ై` の隣に宣言する
と共存し、cmap には U+0C15 と U+0C46 と U+0C56 と U+0C48 だけが並びます
（実測）。`కొ` を `క`・`ొ`、`కో` を `క`・`ో` の隣に宣言した場合も同様に
共存し、cmap には部品と完成形のコードポイントだけが並びます（実測）。anu
svara 列も別々で、`కం` を `క`・`ం` の隣に宣言すると共存し、cmap には U+0
C15 と U+0C02 だけが並びます（実測）。

- **名前の罠は両方向です。** 文字・書体名 `telugua`／`teluguka`／`telugu
ra`／`telugui`／`teluguvirama`／`ka-telugu`／`telugu-ka`／`katelugu`／`t
elugu`／`telugulettera`／`letterka`／`telugusignvirama`／`signvirama`／`
virama`／`halant`／`pulli`／`vattu`／`subjoined`／`reph`／`ksha`／`jna`
／`om`／`siddham`／`avagraha`／`candrabindu`／`anusvara`／`visarga`／`nu
kta`／`tuumu`／`nakaarapollu`／`tsa`／`dza`、裸の転写 `aa`／`ii`／`uu`／
`ee`／`ai`／`oo`／`au`／`ka`／`kha`／`ga`／`nga`／`ca`／`ja`／`nya`／`tt
a`／`nna`／`ta`／`na`／`pa`／`ma`／`ya`／`ra`／`rra`／`la`／`lla`／`llla
`／`va`／`sha`／`ssa`／`sa`／`ha`／`fa`／`rrra`、母音記号・length mark 
名 `vowelsignaa`／`vowelsigni`／`vowelsignii`／`vowelsignu`／`vowelsignu
u`／`vowelsigne`／`vowelsignee`／`vowelsignai`／`vowelsigno`／`vowelsign
oo`／`vowelsignau`／`matra`／`aakar`／`lengthmark`／`ailengthmark`、数字
・通貨・uni 名 `telugudigitone`／`digitone`／`teluguone`／`rupee`／`rupe
es`／`telugurupee`／`paisa`／`cents`／`dollars`／`uni0C05`／`u0c05`／`un
i0C15`／`uni0C3F`／`uni0C4D`／`uni0C31`／`uni0C67` は全て cmap に入らな
い死にグリフです（実測）。転写の例外は単独の `e`／`o`で、死なずに `e` は
U+0065、`o` は U+006F へ入ります。同様に `a`／`i`／`u` は U+0061／U+0069
／U+0075 へ入り（実測）、大文字の `A`／`E`／`I`／`O`／`U` も ASCII の U+
0041／U+0045／U+0049／U+004F／U+0055 へ入ります（実測）。行き先はテルグ
文字ではありません。`a` を字面 `అ`、`A` を `అ`、`i` を `ి` の隣に宣言す
ると共存し、cmap には U+0061 と U+0C05、U+0041 と U+0C05、U+0069 と U+0C
3F が並びます（実測）。数字名 `zero`〜`nine` も U+0030〜U+0039 へ入りま
す。`period`／`comma`／`hyphen`／`asterisk`／`bar`／`slash`／`bracketlef
t`／`bracketright`／`parenleft`／`parenright`／`backslash`／`ellipsis`／
`colon`／`question`／`exclam`／`quotedbl`／`quotesingle`／`semicolon` は
U+002E／U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／U+005D／U+0028／
U+0029／U+005C／U+2026／U+003A／U+003F／U+0021／U+0022／U+0027／U+003B 
へ入ります（実測）。`period` と字面 `క`、`zero` と字面 `౧` は共存して cm
ap に U+002E と U+0C15、U+0030 と U+0C67 が並びます（実測）。通貨名も死
なず他所へ入ります。`dollar` は U+0024、`cent` は U+00A2、`sterling` は 
U+00A3、`Euro` は U+20AC、`yen` は U+00A5 へ入ります（実測）。`dollar`／
`cent` はどちらも字面 `క` と共存して cmap に U+0024 と U+0C15、U+00A2 と
U+0C15 が並びます（実測）。テルグ文字のコードポイントへ入るのは字面だけ
で、post 名は `uni0C05`／`uni0C06`／`uni0C15`／`uni0C30`／`uni0C3F`／`un
i0C4D`／`uni0C31` になります（読み戻し実測）。つまり `uni0C05` は字面 `అ
` の行き先であって宣言して届く名前ではなく、`glyph("uni0C05")` と字面 `అ
` の両宣言は post 名の衝突で `TH050` です（実測）。死に名前 `teluguka`／
`ka` は字面 `క` の隣に警告なしで共存します（実測）。接尾辞付き字面 `అ.al
t`／`అ.half`／`క.half`／`క.alt`／`క.init`／`ి.alt`／`్.alt`／`ఱ.alt` も
入らず post 名は `_0C05.alt`／`_0C05.half`／`_0C15.half`／`_0C15.alt`／`
_0C15.init`／`_0C3F.alt`／`_0C4D.alt`／`_0C31.alt` です（実測）。`క.half
` は字面 `క` と共存します（実測）。同じ字面の二重宣言は `TH050` です（実
測）。

- **ブロックの残りも字面で入ります。** テルグ文字ブロック U+0C00〜U+0C7F
の128件全て（未割り当ての隙間も含む）は `uniXXXX` の post 名で入ります（
U+0C00〜U+0C3F、U+0C40〜U+0C7F の2回に分けて実測）。送り幅はコードポイン
トから自動では付きません。`అ`／`క`／`ి`／`్`／`ఱ`／`౧`／`ం` を `metrics`
なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実測）。母音
記号・virama だからといって送り幅0が自動で付くことはなく、変えるなら `me
trics` に明示する必要があります。この例では `ి`／`్` にも他と同じ1200を
明示しています。U+200B（ZWSP）／U+200C／U+200D は字面で入りますが `zwsp`
／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0
／0 について、分離実測では `అ` 単独でどちらも0（`క`・`ి`・`్`・`ఱ`・`౧`
・`ం` 単独でも0／0）、`space` 単独で範囲ビット 0x1、ラテン `A`／`a` 単独
で 0x1 とコードページ 0x20000001 です（実測）。範囲ビットは `space` 由来
です。テルグ文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ఱ` だけずれます。** 全て省略しても警告なし
で生成され、他の送り幅は再現されますが、非対称な `ఱ`（lsb／rsb 200／240
）だけ送り幅が1200から1160へ落ちます（実測）。`ఱ` の送り幅4096は `TH202`
、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `అ`／`ఆ`／`
ర`／`ి`／`్`／`ఱ` で受け付けられ（6種とも `Contour[0].Extremes.Bottom` 
の代替可。左部が y = 280 止まりの `ఆ` でも右縦棒が y = 0 に届くため可、
中央が −340 まで下りる `్` でも両側の縦棒が y = 0 で終わるため可）、下端
320で吊り下がる `క` では `TH004` です（実測）。`CapHeight` は上端1720が 
`head.yMax` になる `అ` だけ受け付け（`Contour[0].Extremes.Top` の代替可
）、上端1560の他は `TH004` で、`sCapHeight` は0のままです。`XHeight`／`D
escender` は7種全て `TH004` です（`Descender` は −340 の `్` でも）。`Ho
rizontalBar.Middle` は `ఆ`／`్`／`ఱ` で可（`Contour[0].Extremes.Bottom` 
の代替可）で、`అ`／`క` は `TH068`、`ర`／`ి` は `TH004`、`VerticalPair.Le
ftmost` は7種全てで可で `Contour[0].Extremes.Left` の代替にもなります（
実測）。例では全輪郭を `Extremes` の Left／Bottom／Top で拘束して扱いを
揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni0C05', 'uni0C06', 'uni
0C15', 'uni0C30', 'uni0C3F', 'uni0C4D', 'uni0C31', 'space']`、cmap は Fo
rmat 4／12 とも U+0020 とテルグ7件の8件、外接矩形は `అ`(200, 0, 1000, 17
20)、`ఆ` (200, 0, 1000, 1560)、`క` (200, 320, 1000, 1560)、`ర` (200, 0, 
1000, 1560)、`ి` (200, 0, 1000, 1560)、`్` (200, −340, 1000, 1560)、`ఱ` 
(200, 0, 960, 1560)、命令長はグリフ順に26／26／14／14／26／14／14バイト
、`hmtx` は7グリフとも (1200, 200)、`space` (512, 0) です。`head` 矩形は
(100, −340, 1000, 1720)（xMin は `.notdef`、yMin は `్`、xMax は幅1000の
グリフ、yMax は `అ`由来）、`hhea` の ascent／descent 1720／−340、`advanc
eWidthMax` 1200、`OS/2` の `sTypoAscender`／`sTypoDescender` 1720／−340
、`usWinAscent`／`usWinDescent` 1720／340で、`sxHeight` と `sCapHeight`
はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありませ
ん。全体チェックサムは `0xB1B0AFBA`（1588バイト）です。実シェーパでの結
合字（下接形・ksha・jna 含む）形成、ra+virama の形、母音記号の並べ替え・
分解／合成・配置、anusvara／visarga／nukta の扱い、virama + ZWJ／ZWNJ の
扱い、結合アクセントの配置、フォールバックと、ラスタライザでの見え方は未
検証です。

### シリア文字（`ܒܐ`／`ܠܐ`／`ܒܰ`）で詰まる

実例は [`../examples/syriac-letters.tsharp`](../examples/syriac-letters.
tsharp)（字面の `ܐ`／`ܒ`／`ܕ`／`ܘ`／`ܤ`／`ܰ`／`݁`。輪郭は [`../examples/
outline-syriac.json`](../examples/outline-syriac.json)）で、次を実測して
います。

- **結合形（初期形・中間形・末尾形・孤立形）の選択、lamadh-alaph 合字、
母音点・硬軟点の配置は行われません。** 7グリフは U+0710／U+0712／U+0715
／U+0718／U+0724／U+0730／U+0741 へ入るだけで、出力に GSUB／GPOS／GDEF
はないため、`ܒ` と `ܐ` を宣言しても結合した形は作られず、`ܠܐ`（lamadh-al
aph）も合字にならず、`ܒܰ`／`ܒܱ` の母音点（pthaha）の上下配置も、`ܒ݁`（qu
shshaya、硬点）／`ܒ݂`（rukkakha、軟点）の点の配置も、`ܕ݃` の2点（two ver
tical dots above）も1グリフへ合成されることはありません（実測）。右から
左への並べ替えもこの出力の仕事ではありません。シェーピングはテキストエン
ジン側の仕事で、未検証です。他の形は別々に入ります。`܀`（end of paragrap
h、U+0700）／`܁`（supralinear full stop、U+0701）／`܂`（sublinear full s
top、U+0702）／`܃`（supralinear colon、U+0703）／`܄`（sublinear colon、U
+0704）／`܅`（horizontal colon、U+0705）／`܆`（colon skewed left、U+0706
）／`܇`（colon skewed right、U+0707）／`܈`（supralinear colon skewed lef
t、U+0708）／`܉`（sublinear colon skewed right、U+0709）／`܊`（contracti
on、U+070A）／`܋`（Harklean obelus、U+070B）／`܌`（Harklean metobelus、U
+070C）／`܍`（Harklean asteriscus、U+070D）／`܏`（abbreviation mark、U+0
70F）／`ܐ`／`ܑ`（superscript alaph、U+0711）／`ܒ`／`ܓ`（gamal、U+0713）
／`ܔ`（gamal garshuni、U+0714）／`ܕ`／`ܖ`（dotless dalath rish、U+0716）
／`ܗ`（he、U+0717）／`ܘ`／`ܙ`（zain、U+0719）／`ܚ`（heth、U+071A）／`ܛ`
（teth、U+071B）／`ܜ`（teth garshuni、U+071C）／`ܝ`（yudh、U+071D）／`ܞ`
（yudh he、U+071E）／`ܟ`（kaph、U+071F）／`ܠ`（lamadh、U+0720）／`ܡ`（mi
m、U+0721）／`ܢ`（nun、U+0722）／`ܣ`（semkath、U+0723）／`ܤ`／`ܥ`（e、U+
0725）／`ܦ`（pe、U+0726）／`ܧ`（reversed pe、U+0727）／`ܨ`（sadhe、U+072
8）／`ܩ`（qaph、U+0729）／`ܪ`（rish、U+072A）／`ܫ`（shin、U+072B）／`ܬ`
（taw、U+072C）／`ܭ`（Persian bheth、U+072D）／`ܮ`（Persian ghamal、U+07
2E）／`ܯ`（Persian dhalath、U+072F）／`ܰ`／`ܱ`（pthaha below、U+0731）／
`ܲ`（pthaha dotted、U+0732）／`ܳ`（zqapha above、U+0733）／`ܴ`（zqapha b
elow、U+0734）／`ܵ`（zqapha dotted、U+0735）／`ܶ`（rbasa above、U+0736）
／`ܷ`（rbasa below、U+0737）／`ܸ`（dotted zlama horizontal、U+0738）／`ܹ
`（dotted zlama angular、U+0739）／`ܺ`（hbasa above、U+073A）／`ܻ`（hbas
a below、U+073B）／`ܼ`（hbasa-esasa dotted、U+073C）／`ܽ`（esasa above、
U+073D）／`ܾ`（esasa below、U+073E）／`ܿ`（rwaha、U+073F）／`݀`（feminin
e dot、U+0740）／`݁`／`݂`（rukkakha、U+0742）／`݃`（two vertical dots ab
ove、U+0743）／`݄`（two vertical dots below、U+0744）／`݅`（three dots a
bove、U+0745）／`݆`（three dots below、U+0746）／`݇`（oblique line above
、U+0747）／`݈`（oblique line below、U+0748）／`݉`（music、U+0749）／`݊`
（barrekh、U+074A）／`ݍ`（Sogdian zhain、U+074D）／`ݎ`（Sogdian khaph、U
+074E）／`ݏ`（Sogdian fe、U+074F） を並べて宣言するとそれぞれのコードポ
イントへ入ります（実測）。文字列をそのままグリフ名に書いても入らず、`ܒܐ`
／`ܒܒ`／`ܠܐ`／`ܒܰ`／`ܒܱ`／`ܒ݁`／`ܒ݂`／`ܕ݃`／`ܒ‍`／`ܒ‌ܒ`／`ܒ́`／`ܐܒ`／`ܒ܃
`／`ܒ܏`／`ܒ݀`／`ܗܘ`／`ܝܗ`／`ܒܺ`／`ܒܾ`／`ܫܰ`／`ܒ݅`／`ܐܰ`／`ܠܐܰ`／`ܒܰ݁` は
post 名 `_0712_0710`／`_0712_0712`／`_0720_0710`／`_0712_0730`／`_0712_0
731`／`_0712_0741`／`_0712_0742`／`_0715_0743`／`_0712_200D`／`_0712_200
C_0712`／`_0712_0301`／`_0710_0712`／`_0712_0703`／`_0712_070F`／`_0712_
0740`／`_0717_0718`／`_071D_0717`／`_0712_073A`／`_0712_073E`／`_072B_07
30`／`_0712_0745`／`_0710_0730`／`_0720_0710_0730`／`_0712_0730_0741`の
死にグリフです（実測）。部品は別々に入ります。`ܒܐ` を `ܒ` と `ܐ`、`ܠܐ`
を `ܠ`・`ܐ`、`ܒܰ` を `ܒ` と `ܰ`、`ܒ݁` を `ܒ` と `݁`、`ܕ݃` を `ܕ` と `݃`
の隣に宣言すると文字列名は死んだまま共存し、部品がそれぞれのコードポイン
トへ入ります（実測）。`ܝܗ` を `ܝ`・`ܗ`・`ܞ`（yudh he）の隣に宣言した場合
も同様に共存し、cmap には U+071D と U+0717 と U+071E だけが並びます（実
測）。

- **名前の罠は両方向です。** 文字・書体名 `syriacalaph`／`syriacbeth`／`
syriacdalath`／`syriacwaw`／`syriacfinalsemkath`／`syriacpthaha`／`syria
cqushshaya`／`alaph-syriac`／`syriac-alaph`／`alaph`／`syriac`／`syriacl
etteralaph`／`letteralaph`／`syriacpthahaabove`／`pthahaabove`／`pthaha`
／`qushshaya`／`rukkakha`／`seyame`／`garshuni`／`estrangelo`／`serto`／
`madnhaya`／`abbreviationmark`／`contraction`、裸の転写 `beth`／`gamal`
／`dalath`／`he`／`waw`／`zain`／`heth`／`teth`／`yudh`／`kaph`／`lamadh
`／`mim`／`nun`／`semkath`／`pe`／`sadhe`／`qaph`／`rish`／`shin`／`taw`
／`alef`／`bet`／`gimel`／`dalet`／`vav`／`zayin`／`het`／`tet`／`yod`／
`kaf`／`lamed`／`mem`／`samekh`／`ayin`／`peh`／`tsadi`／`qof`／`resh`／
`tav`、母音点・約物・結合形名 `zqapha`／`rbasa`／`zlama`／`hbasa`／`esas
a`／`rwaha`／`femininedot`／`supralinearfullstop`／`sublinearfullstop`／
`supralinearcolon`／`horizontalcolon`／`harkleanobelus`／`barrekh`／`mus
ic`／`finalsemkath`／`dotlessdalathrish`／`superscriptalaph`／`gamalgars
huni`／`tethgarshuni`／`yudhhe`／`reversedpe`／`persianbheth`／`sogdianz
hain`／`pthahabelow`／`pthahadotted`／`zqaphaabove`／`hbasaabove`／`esas
aabove`／`twodotsabove`／`threedotsabove`／`obliquelineabove`／`vowelpoi
nt`／`harddot`／`softdot`／`pluraldots`／`lamadhalaph`／`ligature`／`joi
ning`／`initial`／`medial`／`final`／`isolated`、数字・通貨・uni 名 `syr
iacdigitone`／`digitone`／`syriacone`／`rupee`／`rupees`／`paisa`／`cent
s`／`dollars`／`uni0710`／`u0710`／`uni0712`／`uni0715`／`uni0724`／`uni
0730`／`uni0741` は全て cmap に入らない死にグリフです（実測）。転写の例
外は `aleph` で、死なずに U+2135（ALEF SYMBOL）へ入ります。`alaph`／`ale
f` は入らないのに `aleph` だけ他所へ入ります（実測）。同様に `a`／`e`／`
i`／`o`／`u` は U+0061／U+0065／U+0069／U+006F／U+0075 へ入り（実測）、
大文字の `A`／`E`／`I`／`O`／`U` も ASCII の U+0041／U+0045／U+0049／U+0
04F／U+0055 へ入ります（実測）。行き先はシリア文字ではありません。`a` を
字面 `ܐ`、`A` を `ܐ`、`aleph` を `ܐ` の隣に宣言すると共存し、cmap には U
+0061 と U+0710、U+0041 と U+0710、U+2135 と U+0710 が並びます（実測）。
数字名 `zero`〜`nine` も U+0030〜U+0039 へ入ります。`period`／`comma`／`
hyphen`／`asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`／`par
enleft`／`parenright`／`backslash`／`ellipsis`／`colon`／`question`／`ex
clam`／`quotedbl`／`quotesingle`／`semicolon` は U+002E／U+002C／U+002D
／U+002A／U+007C／U+002F／U+005B／U+005D／U+0028／U+0029／U+005C／U+2026
／U+003A／U+003F／U+0021／U+0022／U+0027／U+003B へ入ります（実測）。`pe
riod` と字面 `ܒ`、`zero` と字面 `܁` は共存して cmap に U+002E と U+0712
、U+0030 と U+0701 が並びます（実測）。通貨名も死なず他所へ入ります。`do
llar` は U+0024、`cent` は U+00A2、`sterling` は U+00A3、`Euro` は U+20A
C、`yen` は U+00A5 へ入ります（実測）。`dollar`／`cent` はどちらも字面 `
ܒ` と共存して cmap に U+0024 と U+0712、U+00A2 と U+0712 が並びます（実
測）。シリア文字のコードポイントへ入るのは字面だけで、post 名は `uni0710
`／`uni0712`／`uni0715`／`uni0718`／`uni0724`／`uni0730`／`uni0741` にな
ります（読み戻し実測）。つまり `uni0710` は字面 `ܐ` の行き先であって宣言
して届く名前ではなく、`glyph("uni0710")` と字面 `ܐ` の両宣言は post 名の
衝突で `TH050` です（実測）。死に名前 `syriacbeth`／`beth`／`alaph` は字
面 `ܒ`／`ܐ` の隣に警告なしで共存します（実測）。結合形の接尾辞付き字面 `
ܐ.alt`／`ܐ.init`／`ܒ.init`／`ܒ.medi`／`ܒ.fina`／`ܕ.alt`／`ܰ.alt`／`݁.alt
`／`ܤ.alt` も入らず post 名は `_0710.alt`／`_0710.init`／`_0712.init`／`
_0712.medi`／`_0712.fina`／`_0715.alt`／`_0730.alt`／`_0741.alt`／`_0724
.alt` です（実測）。`ܒ.init` は字面 `ܒ` と共存します（実測）。同じ字面の
二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** シリア文字ブロック U+0700〜U+074F
の80件全て（未割り当ての U+070E／U+074B／U+074C も含む）は `uniXXXX` の
post 名で入ります（U+0700〜U+072F、U+0730〜U+074F の2回に分けて実測）。
送り幅はコードポイントから自動では付きません。`ܐ`／`ܒ`／`ܕ`／`ܘ`／`ܤ`／`
ܰ`／`݁` を `metrics` なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅11
00です（実測）。母音点・硬点だからといって送り幅0が自動で付くことはなく
、変えるなら `metrics` に明示する必要があります。この例では `ܰ`／`݁` に
も他と同じ1200を明示しています。結合の制御に使う U+200B（ZWSP）／U+200C
（ZWNJ）／U+200D（ZWJ）は字面で入りますが `zwsp`／`zwnj`／`zwj` は入りま
せん（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0
／0 について、分離実測では `ܐ` 単独でどちらも0（`ܒ`・`ܕ`・`ܘ`・`ܤ`・`ܰ`
・`݁` 単独でも0／0、`aleph` 単独でも0／0）、`space` 単独で範囲ビット 0x1
、ラテン `A`／`a` 単独で 0x1 とコードページ 0x20000001 です（実測）。範
囲ビットは `space` 由来です。シリア文字のコードページビットは立ちません
。

- **`metrics` 省略は非対称な `ܤ` だけずれます。** 全て省略しても警告なし
で生成され、他の送り幅は再現されますが、非対称な `ܤ`（lsb／rsb 200／240
）だけ送り幅が1200から1160へ落ちます（実測）。`ܤ` の送り幅4096は `TH202`
、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ܐ`／`ܒ`／`
ܘ`／`ܤ`／`ܰ`／`݁` で受け付けられ（6種とも `Contour[0].Extremes.Bottom`
の代替可。左部が y = 280 止まりの `ܒ` でも右縦棒が y = 0 に届くため可、
中央が −340 まで下りる `݁` でも両側の縦棒が y = 0 で終わるため可）、下端
320で吊り下がる `ܕ` では `TH004` です（実測）。`CapHeight` は上端1720が
`head.yMax` になる `ܐ` だけ受け付け（`Contour[0].Extremes.Top` の代替可
）、上端1560の他は `TH004` で、`sCapHeight` は0のままです。`XHeight`／`D
escender` は7種全て `TH004` です（`Descender` は −340 の `݁` でも）。`Ho
rizontalBar.Middle` は `ܤ`／`݁` で可（`Contour[0].Extremes.Bottom` の代
替可）で、`ܐ`／`ܒ`／`ܕ` は `TH068`、`ܘ`／`ܰ` は `TH004`、`VerticalPair.L
eftmost` は7種全てで可で `Contour[0].Extremes.Left` の代替にもなります（
実測）。例では全輪郭を `Extremes` の Left／Bottom／Top で拘束して扱いを
揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni0710', 'uni0712', 'uni
0715', 'uni0718', 'uni0724', 'uni0730', 'uni0741', 'space']`、cmap は Fo
rmat 4／12 とも U+0020 とシリア7件の8件、外接矩形は `ܐ`(200, 0, 1000, 17
20)、`ܒ` (200, 0, 1000, 1560)、`ܕ` (200, 320, 1000, 1560)、`ܘ` (200, 0,
1000, 1560)、`ܤ` (200, 0, 960, 1560)、`ܰ` (200, 0, 1000, 1560)、`݁` (200
, −340, 1000, 1560)、命令長はグリフ順に26／26／14／14／14／26／14バイト
、`hmtx` は7グリフとも (1200, 200)、`space` (512, 0) です。`head` 矩形は
(100, −340, 1000, 1720)（xMin は `.notdef`、yMin は `݁`、xMax は幅1000の
グリフ、yMax は `ܐ`由来）、`hhea` の ascent／descent 1720／−340、`advanc
eWidthMax` 1200、`OS/2` の `sTypoAscender`／`sTypoDescender` 1720／−340
、`usWinAscent`／`usWinDescent` 1720／340で、`sxHeight` と `sCapHeight`
はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありませ
ん。全体チェックサムは `0xB1B0AFBA`（1612バイト）です。実シェーパでの結
合形（初期形・中間形・末尾形・孤立形）の選択、lamadh-alaph 合字、母音点
・硬軟点・2点の配置、ZWJ／ZWNJ による結合の制御、右から左への並べ替え、
結合アクセントの配置、フォールバックと、ラスタライザでの見え方は未検証で
す。

### ター�ナ文字（`ހަ`／`ހި`／`ހް`）で詰まる

実例は [`../examples/thaana-letters.tsharp`](../examples/thaana-letters.tsha
rp)（字面の `ހ`／`ށ`／`ނ`／`ބ`／`ަ`／`ި`／`ް`。輪郭は [`../examples/outline-
thaana.json`](../examples/outline-thaana.json)）で、次を実測しています。

- **母音記号（fili）の上下配置、sukun の配置、alifu を母音の担い手にする合成
、結合・合字のシェーピングは行われません。** 7グリフは U+0780／U+0781／U+078
2／U+0784／U+07A6／U+07A8／U+07B0 へ入るだけで、出力に GSUB／GPOS／GDEF はな
いため、`ހަ`／`ހި` の fili が子音の上・下へ配置されたり1グリフへ合成されたり
することはなく、`ހް` も母音なしの形へ変換されず、alifu＋fili の列（`އަ` 等）
も合字になりません（実測）。右から左への並べ替えもこの出力の仕事ではありませ
ん。シェーピングはテキストエンジン側の仕事で、未検証です。他の文字・fili は
別々に入ります。`ހ`／`ށ`／`ނ`／`ރ`（raa、U+0783）／`ބ`／`ޅ`（lhaviyani、U+07
85）／`ކ`（kaafu、U+0786）／`އ`（alifu、U+0787）／`ވ`（vaavu、U+0788）／`މ`
（meemu、U+0789）／`ފ`（faafu、U+078A）／`ދ`（dhaalu、U+078B）／`ތ`（thaa、U
+078C）／`ލ`（laamu、U+078D）／`ގ`（gaafu、U+078E）／`ޏ`（gnaviyani、U+078F
）／`ސ`（seenu、U+0790）／`ޑ`（daviyani、U+0791）／`ޒ`（zaviyani、U+0792）／
`ޓ`（taviyani、U+0793）／`ޔ`（yaa、U+0794）／`ޕ`（paviyani、U+0795）／`ޖ`（j
aviyani、U+0796）／`ޗ`（chaviyani、U+0797）／`ޘ`（ttaa、U+0798）／`ޙ`（hhaa
、U+0799）／`ޚ`（khaa、U+079A）／`ޛ`（thaalu、U+079B）／`ޜ`（zaa、U+079C）／
`ޝ`（sheenu、U+079D）／`ޞ`（saadhu、U+079E）／`ޟ`（daadhu、U+079F）／`ޠ`（to
、U+07A0）／`ޡ`（zo、U+07A1）／`ޢ`（ainu、U+07A2）／`ޣ`（ghainu、U+07A3）／`
ޤ`（qaafu、U+07A4）／`ޥ`（waavu、U+07A5）／`ަ`／`ާ`（aabaafili、U+07A7）／`ި
`／`ީ`（eebeefili、U+07A9）／`ު`（ubufili、U+07AA）／`ޫ`（ooboofili、U+07AB
）／`ެ`（ebefili、U+07AC）／`ޭ`（eybeyfili、U+07AD）／`ޮ`（obofili、U+07AE）
／`ޯ`（oaboafili、U+07AF）／`ް`／`ޱ`（naa、U+07B1） を並べて宣言するとそれぞ
れのコードポイントへ入ります（実測）。文字列をそのままグリフ名に書いても入ら
ず、`ހަ`／`ހި`／`ހް`／`ހހ`／`އަ`／`އި`／`އެް`／`ން`／`ނަ`／`ބަ`／`ށި`／`ދިވެ
ހި`／`ތާނަ`／`ހ‍`／`ހ‌ހ`／`ހ́`／`ަހ`／`ހަް`／`ހާ`／`ހު`／`ހެ`／`ންނ`／`ހްހ`／
`އް` は post 名 `_0780_07A6`／`_0780_07A8`／`_0780_07B0`／`_0780_0780`／`_07
87_07A6`／`_0787_07A8`／`_0787_07AC_07B0`／`_0782_07B0`／`_0782_07A6`／`_078
4_07A6`／`_0781_07A8`／`_078B_07A8_0788_07AC_0780_07A8`／`_078C_07A7_0782_07
A6`／`_0780_200D`／`_0780_200C_0780`／`_0780_0301`／`_07A6_0780`／`_0780_07A
6_07B0`／`_0780_07A7`／`_0780_07AA`／`_0780_07AC`／`_0782_07B0_0782`／`_0780
_07B0_0780`／`_0787_07B0` の死にグリフです（実測）。部品は別々に入ります。`ހ
ަ` を `ހ` と `ަ`、`ހި` を `ހ` と `ި`、`ހް` を `ހ` と `ް`、`އަ` を `އ`・`ަ`、
`ން` を `ނ` と `ް`、`ހ‍` を `ހ` と ZWJ の隣に宣言すると文字列名は死んだまま
共存し、部品がそれぞれのコードポイントへ入ります（実測）。`ތާނަ` を `ތ`・`ާ`
・`ނ`・`ަ` の隣に宣言した場合も同様に共存し、cmap には U+078C と U+07A7 と U
+0782 と U+07A6 だけが並びます（実測）。

- **名前の罠は両方向です。** 文字・書体名 `thaanahaa`／`thaanashaviyani`／`t
haanaabafili`／`thaanasukun`／`haa-thaana`／`thaana-haa`／`haa`／`thaana`／`
dhivehi`／`maldivian`／`maldives`／`rufiyaa`／`laari`／`fili`、fili・sukun・
シェーピング名 `abafili`／`aabaafili`／`ibifili`／`eebeefili`／`ubufili`／`o
oboofili`／`ebefili`／`eybeyfili`／`obofili`／`oaboafili`／`sukun`／`vowelma
rk`／`prenasal`／`gemination`／`ligature`／`joining`／`initial`／`medial`／`
final`／`isolated`／`rtl`／`righttoleft`、裸の転写 `shaviyani`／`noonu`／`ra
a`／`baa`／`lhaviyani`／`kaafu`／`alifu`／`vaavu`／`meemu`／`faafu`／`dhaalu
`／`thaa`／`laamu`／`gaafu`／`gnaviyani`／`seenu`／`daviyani`／`zaviyani`／`
taviyani`／`yaa`／`paviyani`／`javiyani`／`chaviyani`／`ttaa`／`hhaa`／`khaa
`／`thaalu`／`zaa`／`sheenu`／`saadhu`／`daadhu`／`to`／`zo`／`ainu`／`ghain
u`／`qaafu`／`waavu`／`naa`、短い転写 `ha`／`sha`／`no`／`ra`／`ba`／`lha`／
`kaa`／`ali`／`vaa`／`mee`／`faa`／`dhaa`／`laa`／`gaa`／`gna`／`see`／`da`
／`za`／`ta`／`pa`／`ja`／`cha`／`tta`／`hha`／`kha`／`shee`／`saa`／`daa`／
`ai`／`ghai`／`qaa`／`waa`／`na`、数字・通貨・uni 名 `thaanadigitone`／`digi
tone`／`thaanaone`／`rupee`／`rupees`／`paisa`／`cents`／`dollars`／`uni0780
`／`u0780`／`uni0781`／`uni0782`／`uni0784`／`uni07A6`／`uni07A8`／`uni07B0`
 は全て cmap に入らない死にグリフです（実測）。一方 `a`／`e`／`i`／`o`／`u` 
は U+0061／U+0065／U+0069／U+006F／U+0075 へ入り（実測）、大文字の `A`／`E`
／`I`／`O`／`U` も ASCII の U+0041／U+0045／U+0049／U+004F／U+0055 へ入りま
す（実測）。行き先はター�ナ文字ではありません。`a` を字面 `ހ`、`A` を `ހ`、`
alpha` を `ހ` の隣に宣言すると共存し、cmap には U+0061 と U+0780、U+0041 と 
U+0780、U+03B1 と U+0780 が並びます（実測）。ギリシャ名 `alpha`／`nu`／`pi`
／`omega` は U+03B1／U+03BD／U+03C0／U+03C9 へ入り、`mu` は U+00B5（MICRO SI
GN）、`aleph` は U+2135（ALEF SYMBOL）へ入ります（実測）。`mu` と字面 `ަ` は
共存して cmap に U+00B5 と U+07A6 が並びます（実測）。数字名 `zero`〜`nine` 
も U+0030〜U+0039 へ入ります。`period`／`comma`／`hyphen`／`asterisk`／`bar`
／`slash`／`bracketleft`／`bracketright`／`parenleft`／`parenright`／`backsl
ash`／`ellipsis`／`colon`／`question`／`exclam`／`quotedbl`／`quotesingle`／
`semicolon` は U+002E／U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／U+005
D／U+0028／U+0029／U+005C／U+2026／U+003A／U+003F／U+0021／U+0022／U+0027／U
+003B へ入ります（実測）。`period` と字面 `ށ`、`zero` と字面 `އ` は共存して 
cmap に U+002E と U+0781、U+0030 と U+0787 が並びます（実測）。通貨名も死な
ず他所へ入ります。`dollar` は U+0024、`cent` は U+00A2、`sterling` は U+00A3
、`Euro` は U+20AC、`yen` は U+00A5 へ入ります（実測）。`dollar`／`cent` は
どちらも字面 `ށ` と共存して cmap に U+0024 と U+0781、U+00A2 と U+0781 が並
びます（実測）。ター�ナ文字のコードポイントへ入るのは字面だけで、post 名は `
uni0780`／`uni0781`／`uni0782`／`uni0784`／`uni07A6`／`uni07A8`／`uni07B0` 
になります（読み戻し実測）。つまり `uni0780` は字面 `ހ` の行き先であって宣言
して届く名前ではなく、`glyph("uni0780")` と字面 `ހ` の両宣言は post 名の衝突
で `TH050` です（実測）。死に名前 `thaanahaa`／`haa`／`abafili` は字面 `ހ`／
`ަ` の隣に警告なしで共存します（実測）。結合形の接尾辞付き字面 `ހ.alt`／`ހ.i
nit`／`ށ.init`／`ށ.medi`／`ށ.fina`／`ނ.alt`／`ަ.alt`／`ް.alt`／`ބ.alt` も入
らず post 名は `_0780.alt`／`_0780.init`／`_0781.init`／`_0781.medi`／`_0781
.fina`／`_0782.alt`／`_07A6.alt`／`_07B0.alt`／`_0784.alt` です（実測）。`ށ.
init` は字面 `ށ` と共存します（実測）。同じ字面の二重宣言は `TH050` です（実
測）。

- **ブロックの残りも字面で入ります。** ター�ナ文字ブロック U+0780〜U+07BF の
64件全て（未割り当ての U+07B2〜U+07BF も含む）は `uniXXXX` の post 名で入り
ます（U+0780〜U+079F、U+07A0〜U+07BF の2回に分けて実測）。送り幅はコードポイ
ントから自動では付きません。`ހ`／`ށ`／`ނ`／`ބ`／`ަ`／`ި`／`ް` を `metrics` 
なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実測）。fili・suk
un だからといって送り幅0が自動で付くことはなく、変えるなら `metrics` に明示
する必要があります。この例では `ަ`／`ި`／`ް` にも他と同じ1200を明示していま
す。結合の制御に使う U+200B（ZWSP）／U+200C（ZWNJ）／U+200D（ZWJ）は字面で入
りますが `zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0／0 
について、分離実測では `ހ` 単独でどちらも0（`ށ`・`ނ`・`ބ`・`ަ`・`ި`・`ް` 単
独でも0／0、`alpha` 単独でも0／0）、`space` 単独で範囲ビット 0x1、ラテン `A`
／`a` 単独で 0x1 とコードページ 0x20000001 です（実測）。範囲ビットは `space
` 由来です。ター�ナ文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ބ` だけずれます。** 全て省略しても警告なしで生
成され、他の送り幅は再現されますが、非対称な `ބ`（lsb／rsb 200／240）だけ送
り幅が1200から1160へ落ちます（実測）。`ބ` の送り幅4096は `TH202`、700は `TH2
01`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ހ`／`ށ`／`ބ`／
`ަ`／`ި`／`ް` で受け付けられ（6種とも `Contour[0].Extremes.Bottom` の代替可
。左部が y = 300 止まりの `ށ` でも右縦棒が y = 0 に届くため可、中央が −340 
まで下りる `ް` でも両側の縦棒が y = 0 で終わるため可）、下端320で吊り下がる 
`ނ` では `TH004` です（実測）。`CapHeight` は上端1720が `head.yMax` になる `
ހ` だけ受け付け（`Contour[0].Extremes.Top` の代替可）、上端1560の他は `TH004
` で、`sCapHeight` は0のままです。`XHeight`／`Descender` は7種全て `TH004` 
です（`Descender` は −340 の `ް` でも）。`HorizontalBar.Middle` は `ބ`／`ް` 
で可（`Contour[0].Extremes.Bottom` の代替可）で、`ހ`／`ށ`／`ނ` は `TH068`、`
ަ`／`ި` は `TH004`、`VerticalPair.Leftmost` は7種全てで可で `Contour[0].Extr
emes.Left` の代替にもなります（実測）。例では全輪郭を `Extremes` の Left／Bo
ttom／Top で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni0780', 'uni0781', 'uni0782
', 'uni0784', 'uni07A6', 'uni07A8', 'uni07B0', 'space']`、cmap は Format 4／
12 とも U+0020 とター�ナ7件の8件、外接矩形は `ހ`(200, 0, 1000, 1720)、`ށ` (2
00, 0, 1000, 1560)、`ނ` (200, 320, 1000, 1560)、`ބ` (200, 0, 960, 1560)、`ަ`
 (200, 0, 1000, 1560)、`ި` (200, 0, 1000, 1560)、`ް` (200, −340, 1000, 1560)
、命令長はグリフ順に26／26／14／14／26／14／14バイト、`hmtx` は7グリフとも (
1200, 200)、`space` (512, 0) です。`head` 矩形は (100, −340, 1000, 1720)（xM
in は `.notdef`、yMin は `ް`、xMax は幅1000のグリフ、yMax は `ހ` 由来）、`hh
ea` の ascent／descent 1720／−340、`advanceWidthMax` 1200、`OS/2` の `sTypoA
scender`／`sTypoDescender` 1720／−340、`usWinAscent`／`usWinDescent` 1720／3
40で、`sxHeight` と `sCapHeight` はどちらも0です。出力に GSUB／GPOS／GDEF／C
OLR／CPAL テーブルはありません。全体チェックサムは `0xB1B0AFBA`（1572バイト
）です。実シェーパでの fili の上下配置、sukun の配置、alifu を母音の担い手に
する合成、結合・合字のシェーピング、ZWJ／ZWNJ による制御、右から左への並べ替
え、結合アクセントの配置、フォールバックと、ラスタライザでの見え方は未検証で
す。

### ンンコ文字（`ߓߊ`／`ߊ߫`／`ߊ߲`）で詰まる

実例は [`../examples/nko-letters.tsharp`]
(../examples/nko-letters.tsharp)（字面の
`ߊ`／`ߓ`／`ߞ`／`ߟ`／`߫`／`߲`／`ߴ`。輪郭は [`../e
xamples/outline-nko.json`](../examples
/outline-nko.json)）で、次を実測しています。

- **結合形の選択、声調記号・鼻音化記号の配置、合字のシェーピングは行われ
ません。** 7グリフは U+07CA／U+07D3／U+07DE／U+07
DF／U+07EB／U+07F2／U+07F4 へ入るだけで、出力に
GSUB／GPOS／GDEF はないため、`ߓߊ`／`ߓߞ`
の文字が前後とつながる形へ選ばれたり、`ߊ߫` の声調記号や `ߊ߲` の鼻
音化記号が基字の上・下へ配置されたり1グリフへ合成されたりすることはなく、`
ߊߴ` の声調アポストロフィも合字になりません（実測）。右から左への並べ替え
もこの出力の仕事ではありません。シェーピングはテキストエンジン側の仕事で、未
検証です。他の文字・記号は別々に入ります。`߀`（digit
zero、U+07C0）／`߁`（digit
one、U+07C1）／`߂`（digit
two、U+07C2）／`߃`（digit
three、U+07C3）／`߄`（digit
four、U+07C4）／`߅`（digit
five、U+07C5）／`߆`（digit
six、U+07C6）／`߇`（digit
seven、U+07C7）／`߈`（digit
eight、U+07C8）／`߉`（digit
nine、U+07C9）／`ߊ`／`ߋ`（letter
ee、U+07CB）／`ߌ`（letter
i、U+07CC）／`ߍ`（letter
e、U+07CD）／`ߎ`（letter
u、U+07CE）／`ߏ`（letter
oo、U+07CF）／`ߐ`（letter
o、U+07D0）／`ߑ`（letter
dagbasinna、U+07D1）／`ߒ`（letter
n、U+07D2）／`ߓ`／`ߔ`（letter
pa、U+07D4）／`ߕ`（letter
ta、U+07D5）／`ߖ`（letter
ja、U+07D6）／`ߗ`（letter
cha、U+07D7）／`ߘ`（letter
da、U+07D8）／`ߙ`（letter
ra、U+07D9）／`ߚ`（letter
rra、U+07DA）／`ߛ`（letter
sa、U+07DB）／`ߜ`（letter
gba、U+07DC）／`ߝ`（letter
fa、U+07DD）／`ߞ`／`ߟ`／`ߠ`（letter na
woloso、U+07E0）／`ߡ`（letter
ma、U+07E1）／`ߢ`（letter
nya、U+07E2）／`ߣ`（letter
na、U+07E3）／`ߤ`（letter
ha、U+07E4）／`ߥ`（letter
wa、U+07E5）／`ߦ`（letter
ya、U+07E6）／`ߧ`（letter nya
woloso、U+07E7）／`ߨ`（letter jona
ja、U+07E8）／`ߩ`（letter jona
cha、U+07E9）／`ߪ`（letter jona
ra、U+07EA）／`߫`／`߬`（combining short low
tone、U+07EC）／`߭`（combining short
rising tone、U+07ED）／`߮`（combining long
descending tone、U+07EE）／`߯`（combining
long high tone、U+07EF）／`߰`（combining
long low tone、U+07F0）／`߱`（combining
long rising
tone、U+07F1）／`߲`／`߳`（combining double
dot above、U+07F3）／`ߴ`／`ߵ`（low tone
apostrophe、U+07F5）／`߶`（symbol oo
dennen、U+07F6）／`߷`（symbol gbakurunen、U
+07F7）／`߸`（comma、U+07F8）／`߹`（exclamati
on mark、U+07F9）／`ߺ`（lajanyalan、U+07FA）
／`߽`（dantayalan、U+07FD）／`߾`（dorome
sign、U+07FE）／`߿`（taman sign、U+07FF） を並
べて宣言するとそれぞれのコードポイントへ入ります（実測）。文字列をそのままグ
リフ名に書いても入らず、`ߊ߫`／`ߊ߲`／`ߓߊ`／`ߓߞ`／`ߞߟ`／`
ߊߊ`／`ߊߴ`／`ߊߵ`／`ߊߺ`／`ߊ߽`／`ߒߞߐ`／`ߓ߫ߟߌ`／`
ߊ‍`／`ߓ‌ߓ`／`ߊ́`／`߫ߊ`／`ߊ߲߫`／`ߊ߬`／`ߊ߳`／`ߞ
߫ߞ`／`߁߂`／`ߊ߸`／`ߊ߹`／`߾߿` は post 名 `_07C
A_07EB`／`_07CA_07F2`／`_07D3_07CA`／`_07
D3_07DE`／`_07DE_07DF`／`_07CA_07CA`／`_0
7CA_07F4`／`_07CA_07F5`／`_07CA_07FA`／`_
07CA_07FD`／`_07D2_07DE_07D0`／`_07D3_07
EB_07DF_07CC`／`_07CA_200D`／`_07D3_200C
_07D3`／`_07CA_0301`／`_07EB_07CA`／`_07C
A_07EB_07F2`／`_07CA_07EC`／`_07CA_07F3`
／`_07DE_07EB_07DE`／`_07C1_07C2`／`_07CA
_07F8`／`_07CA_07F9`／`_07FE_07FF`
の死にグリフです（実測）。部品は別々に入ります。`ߊ߫` を `ߊ` と
`߫`、`ߊ߲` を `ߊ` と `߲`、`ߓߊ` を `ߓ` と
`ߊ`、`ߓߞ` を `ߓ` と `ߞ`、`ߊߴ` を `ߊ` と
`ߴ`、`ߊ‍` を `ߊ` と ZWJ の隣に宣言すると文字列名は死んだま
ま共存し、部品がそれぞれのコードポイントへ入ります（実測）。`ߒߞߐ` を
`ߒ`・`ߞ`・`ߐ` の隣に宣言した場合も同様に共存し、cmap には
U+07D2 と U+07DE と U+07D0 だけが並びます（実測）。

- **名前の罠は両方向です。** 文字・書体名 `nkoa`／`nkoee
`／`nkoi`／`nkoe`／`nkou`／`nkooo`／`nkoo`／
`nkoba`／`nkoka`／`nkola`／`nko-a`／`a-nko
`／`nko`／`maninka`／`manding`／`mandingo`
／`bambara`／`dyula`／`guinea`／`mali`、声調・
鼻音化・シェーピング名 `shorthightone`／`shortlowt
one`／`shortrisingtone`／`longdescending
tone`／`longhightone`／`longlowtone`／`lo
ngrisingtone`／`nasalization`／`nasalisa
tion`／`nasalizationmark`／`doubledotabo
ve`／`hightoneapostrophe`／`lowtoneapost
rophe`／`lajanyalan`／`dantayalan`／`oode
nnen`／`gbakurunen`／`joining`／`initial`
／`medial`／`final`／`isolated`／`cursive`
／`ligature`／`rtl`／`righttoleft`／`vowel
mark`／`tonemark`／`lengthmark`／`tone`／`
high`／`low`／`rising`／`descending`／`apo
strophe`、裸の転写 `ee`／`oo`／`dagbasinna`／`
ba`／`pa`／`ta`／`ja`／`cha`／`da`／`ra`／`rr
a`／`sa`／`gba`／`fa`／`ka`／`la`／`nawoloso
`／`ma`／`nya`／`na`／`ha`／`wa`／`ya`／`nyaw
oloso`／`jonaja`／`jonacha`／`jonara`、数字・
通貨・uni 名 `nkodigitone`／`digitone`／`nko
one`／`dorome`／`taman`／`francs`／`cfa`／`
cents`／`dollars`／`uni07CA`／`u07CA`／`un
i07D3`／`uni07DE`／`uni07DF`／`uni07EB`／`
uni07F2`／`uni07F4` は全て cmap
に入らない死にグリフです（実測）。一方
`a`／`e`／`i`／`o`／`u` は
U+0061／U+0065／U+0069／U+006F／U+0075
へ入り（実測）、大文字の `A`／`E`／`I`／`O`／`U` も
ASCII の
U+0041／U+0045／U+0049／U+004F／U+0055
へ入ります（実測）。`n`／`N` も U+006E／U+004E
へ入ります。行き先はンンコ文字ではありません。`a` を字面 `ߊ`、`A`
を `ߊ`、`n` を `ߒ`、`alpha` を `ߊ`
の隣に宣言すると共存し、cmap には U+0061 と
U+07CA、U+0041 と U+07CA、U+006E と
U+07D2、U+03B1 と U+07CA が並びます（実測）。ギリシャ名
`alpha`／`nu`／`pi`／`omega` は
U+03B1／U+03BD／U+03C0／U+03C9 へ入り、`mu` は
U+00B5（MICRO SIGN）、`aleph` は
U+2135（ALEF SYMBOL）へ入ります（実測）。`mu` と字面
`߫` は共存して cmap に U+00B5 と U+07EB
が並びます（実測）。数字名 `zero`〜`nine` も
U+0030〜U+0039 へ入ります。`period`／`comma`／`
hyphen`／`asterisk`／`bar`／`slash`／`brac
ketleft`／`bracketright`／`parenleft`／`p
arenright`／`backslash`／`ellipsis`／`col
on`／`question`／`exclam`／`quotedbl`／`qu
otesingle`／`quoteleft`／`quoteright`／`s
emicolon` は U+002E／U+002C／U+002D／U+002
A／U+007C／U+002F／U+005B／U+005D／U+0028／U
+0029／U+005C／U+2026／U+003A／U+003F／U+00
21／U+0022／U+0027／U+2018／U+2019／U+003B 
へ入ります（実測）。ンンコ文字の読点・感嘆符の行き先ではありません。`com
ma` と字面 `߸`、`exclam` と字面 `߹`、`period`
と字面 `ߓ`、`zero` と字面 `߁` は共存して cmap に
U+002C と U+07F8、U+0021 と U+07F9、U+002E
と U+07D3、U+0030 と U+07C1
が並びます（実測）。通貨名も死なず他所へ入ります。`dollar` は
U+0024、`cent` は U+00A2、`sterling` は
U+00A3、`Euro` は U+20AC、`yen` は
U+00A5、`franc` は U+20A3（FRENCH FRANC
SIGN）へ入ります（実測）。`franc` と字面 `߾`（dorome
sign）、`dollar`／`cent` と字面 `ߓ` は共存して
cmap に U+20A3 と U+07FE、U+0024 と
U+07D3、U+00A2 と U+07D3
が並びます（実測）。ンンコ文字のコードポイントへ入るのは字面だけで、post
名は `uni07CA`／`uni07D3`／`uni07DE`／`uni0
7DF`／`uni07EB`／`uni07F2`／`uni07F4`
になります（読み戻し実測）。つまり `uni07CA` は字面 `ߊ` の行
き先であって宣言して届く名前ではなく、`glyph("uni07CA")`
と字面 `ߊ` の両宣言は post 名の衝突で `TH050`
です（実測）。死に名前
`nkoa`／`ba`／`shorthightone` は字面
`ߊ`／`ߓ`／`߫`
の隣に警告なしで共存します（実測）。結合形の接尾辞付き字面 `ߊ.alt`／
`ߊ.init`／`ߓ.init`／`ߓ.medi`／`ߓ.fina`／`ߞ
.alt`／`߫.alt`／`ߴ.alt`／`ߟ.alt` も入らず
post 名は `_07CA.alt`／`_07CA.init`／`_07D
3.init`／`_07D3.medi`／`_07D3.fina`／`_07
DE.alt`／`_07EB.alt`／`_07F4.alt`／`_07DF
.alt` です（実測）。`ߓ.init` は字面 `ߓ`
と共存します（実測）。同じ字面の二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** ンンコ文字ブロック
U+07C0〜U+07FF の64件全て（未割り当ての
U+07FB／U+07FC も含む）は `uniXXXX` の post
名で入ります（U+07C0〜U+07DF、U+07E0〜U+07FF の2回
に分けて実測）。送り幅はコードポイントから自動では付きません。`ߊ`／`ߓ`
／`ߞ`／`ߟ`／`߫`／`߲`／`ߴ` を `metrics`
なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実
測）。結合声調記号・鼻音化記号だからといって送り幅0が自動で付くことはなく、
変えるなら `metrics` に明示する必要があります。この例では
`߫`／`߲`／`ߴ`
にも他と同じ1200を明示しています。結合の制御に使う U+200B（ZWS
P）／U+200C（ZWNJ）／U+200D（ZWJ）は字面で入りますが
`zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange`
0x00000001／0／0／0 と `ulCodePageRange`
0／0 について、分離実測では `ߊ`
単独でどちらも0（`ߓ`・`ߞ`・`ߟ`・`߫`・`߲`・`ߴ`
単独でも0／0、`alpha` 単独でも0／0）、`space`
単独で範囲ビット 0x1、ラテン `A`／`a` 単独で 0x1
とコードページ 0x20000001 です（実測）。範囲ビットは
`space` 由来です。ンンコ文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ߟ` だけずれます。**
全て省略しても警告なしで生成され、他の送り幅は再現されますが、非対称な
`ߟ`（lsb／rsb
200／240）だけ送り幅が1200から1160へ落ちます（実測）。`ߟ`
の送り幅4096は `TH202`、700は `TH201`＋`TH202`
で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline`
は `ߊ`／`ߓ`／`ߟ`／`߫`／`߲`／`ߴ` で受け付けられ（6種とも
`Contour[0].Extremes.Bottom` の代替可。左部が
y = 300 止まりの `ߓ` でも右縦棒が y = 0
に届くため可、中央が −340 まで下りる `ߴ` でも両側の縦棒が y =
0 で終わるため可）、下端320で吊り下がる `ߞ` では `TH004`
です（実測）。`CapHeight` は上端1720が
`head.yMax` になる `ߊ`
だけ受け付け（`Contour[0].Extremes.Top`
の代替可）、上端1560の他は `TH004` で、`sCapHeight`
は0のままです。`XHeight`／`Descender` は7種全て
`TH004` です（`Descender` は −340 の `ߴ`
でも）。`HorizontalBar.Middle` は `ߟ`／`ߴ`
で可（`Contour[0].Extremes.Bottom`
の代替可）で、`ߊ`／`ߓ`／`ߞ` は `TH068`、`߫`／`߲` は
`TH004`、`VerticalPair.Leftmost`
は7種全てで可で `Contour[0].Extremes.Left`
の代替にもなります（実測）。例では全輪郭を `Extremes` の
Left／Bottom／Top で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は `['.notdef',
'uni07CA', 'uni07D3', 'uni07DE',
'uni07DF', 'uni07EB', 'uni07F2',
'uni07F4', 'space']`、cmap は Format
4／12 とも U+0020 とンンコ7件の8件、外接矩形は
`ߊ`(200, 0, 1000, 1720)、`ߓ` (200, 0,
1000, 1560)、`ߞ` (200, 320, 1000,
1560)、`ߟ` (200, 0, 960, 1560)、`߫`
(200, 0, 1000, 1560)、`߲` (200, 0,
1000, 1560)、`ߴ` (200, −340, 1000, 1560
)、命令長はグリフ順に26／26／14／14／26／14／14バイト、`hm
tx` は7グリフとも (1200, 200)、`space` (512,
0) です。`head` 矩形は (100, −340, 1000,
1720)（xMin は `.notdef`、yMin は `ߴ`、xMax
は幅1000のグリフ、yMax は `ߊ` 由来）、`hhea` の
ascent／descent
1720／−340、`advanceWidthMax`
1200、`OS/2` の
`sTypoAscender`／`sTypoDescender`
1720／−340、`usWinAscent`／`usWinDescent`
1720／340で、`sxHeight` と `sCapHeight`
はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL
テーブルはありません。全体チェックサムは `0xB1B0AFBA`（1592
バイト）です。実シェーパでの結合形の選択、声調記号・鼻音化記号の配置、声調ア
ポストロフィ・lajanyalan・dantayalan
の扱い、合字のシェーピング、ZWJ／ZWNJ による制御、右から左への並べ替
え、結合アクセントの配置、フォールバックと、ラスタライザでの見え方は未検証で
す。

### オガム文字（`᚛ᚁᚂ᚜`／` ᚁ`）で詰まる

実例は [`../examples/ogham-letters.tsharp
`](../examples/ogham-letters.tsharp)（字
面の ` `／`ᚁ`／`ᚂ`／`ᚅ`／`ᚐ`／`᚛`／`᚜`。輪郭は [`.
./examples/outline-ogham.json`](../exa
mples/outline-ogham.json)）で、次を実測しています。

- **幹線（stem line）への接続、羽根印による囲み、縦書き配置、合
字のシェーピングは行われません。** 7グリフは U+1680／U+1681
／U+1682／U+1685／U+1690／U+169B／U+169C
へ入るだけで、出力に GSUB／GPOS／GDEF はないため、`᚛ᚁᚂ᚜`
が羽根印で囲まれた1つの碑文として幹線でつながったり、`ᚁᚂ` が合字になっ
たり、縦方向へ配置されたりすることはありません（実測）。シェーピングと配置は
テキストエンジン側の仕事で、未検証です。他の文字は別々に入ります。`ᚃ`（l
etter fearn、U+1683）／`ᚄ`（letter
sail、U+1684）／`ᚆ`（letter
uath、U+1686）／`ᚇ`（letter
dair、U+1687）／`ᚈ`（letter
tinne、U+1688）／`ᚉ`（letter
coll、U+1689）／`ᚊ`（letter
ceirt、U+168A）／`ᚋ`（letter
muin、U+168B）／`ᚌ`（letter
gort、U+168C）／`ᚍ`（letter
ngeadal、U+168D）／`ᚎ`（letter
straif、U+168E）／`ᚏ`（letter
ruis、U+168F）／`ᚑ`（letter
onn、U+1691）／`ᚒ`（letter
ur、U+1692）／`ᚓ`（letter
eadhadh、U+1693）／`ᚔ`（letter
iodhadh、U+1694）／`ᚕ`（letter
eabhadh、U+1695）／`ᚖ`（letter
or、U+1696）／`ᚗ`（letter
uilleann、U+1697）／`ᚘ`（letter
ifin、U+1698）／`ᚙ`（letter
eamhancholl、U+1699）／`ᚚ`（letter
peith、U+169A） を並べて宣言するとそれぞれのコードポイントへ入り
ます（実測）。文字列をそのままグリフ名に書いても入らず、`᚛ᚁ`／`ᚁᚂ`／
` ᚁ`／`ᚁ `／`ᚐᚑ`／`ᚁᚁ`／`᚛ᚁᚂ᚜`／`ᚁ‍`／`ᚁ‌ᚂ`／
`ᚁ́`／`᚜ᚁ`／`ᚁᚐ`／`ᚒᚐ`／`ᚁᚋ`／`ᚐᚑᚒ`／`᚛᚜`／`ᚅ
ᚐ`／`ᚂᚅ`／`ᚁ᚛`／`  `／`ᚃᚄ`／`ᚁᚚ`／`᚛ᚁ᚜`／`ᚐᚓ`
は post 名 `_169B_1681`／`_1681_1682`／`_1
680_1681`／`_1681_1680`／`_1690_1691`／`_
1681_1681`／`_169B_1681_1682_169C`／`_16
81_200D`／`_1681_200C_1682`／`_1681_0301
`／`_169C_1681`／`_1681_1690`／`_1692_169
0`／`_1681_168B`／`_1690_1691_1692`／`_16
9B_169C`／`_1685_1690`／`_1682_1685`／`_1
681_169B`／`_1680_1680`／`_1683_1684`／`_
1681_169A`／`_169B_1681_169C`／`_1690_16
93` の死にグリフです（実測）。部品は別々に入ります。`᚛ᚁᚂ᚜` を
`᚛`・`ᚁ`・`ᚂ`・`᚜`、` ᚁ` を ` ` と `ᚁ`、`ᚁ `
を `ᚁ` と ` `、`ᚁᚂ` を `ᚁ` と `ᚂ`、`ᚐᚑ` を
`ᚐ` と `ᚑ`、`ᚁ‍` を `ᚁ` と ZWJ の隣に宣言すると文字列
名は死んだまま共存し、部品がそれぞれのコードポイントへ入ります（実測）。

- **名前の罠は両方向です。** 文字名 `oghambeith`／`be
ith`／`luis`／`fearn`／`sail`／`nion`／`uat
h`／`dair`／`tinne`／`coll`／`ceirt`／`muin
`／`gort`／`ngeadal`／`straif`／`ruis`／`ai
lm`／`onn`／`ur`／`eadhadh`／`iodhadh`／`ea
bhadh`／`or`／`uilleann`／`ifin`／`eamhanc
holl`／`peith`、書体・印・幹名 `ogham`／`oghamsp
acemark`／`spacemark`／`feathermark`／`re
versedfeathermark`／`feather`／`stemline
`／`stem`／`forfeda`／`aicme`／`ogam`／`ogh
amletterbeith`／`letterbeith`／`vertical
`／`upright`／`inscription`／`joining`／`l
igature`、複数文字の転写 `ng`／`st`／`ea`／`oi`／`
ui`／`ia`／`blfsn`、数字・通貨・uni 名 `uni1680`
／`uni1681`／`uni1682`／`uni1685`／`uni169
0`／`uni169B`／`uni169C`／`u1681`／`digito
ne`／`oneogham`／`pound`／`pounds`／`cents
`／`dollars` は全て cmap
に入らない死にグリフです（実測）。一方、1文字の転写 `b`／`l`／`f`
／`s`／`n`／`h`／`d`／`t`／`c`／`m`／`g`／`r`／`
p` と母音 `a`／`o`／`u`／`e`／`i` は ASCII の U
+0062／U+006C／U+0066／U+0073／U+006E／U+00
68／U+0064／U+0074／U+0063／U+006D／U+0067／
U+0072／U+0070 と
U+0061／U+006F／U+0075／U+0065／U+0069
へ入り（実測）、大文字の
`B`／`L`／`N`／`A`／`O`／`U`／`E`／`I` も
ASCII
へ入ります（実測）。行き先はオガム文字ではありません。`space` を字面
` `、`b` を `ᚁ`、`l` を `ᚂ`、`n` を `ᚅ`、`a`
を `ᚐ`、`bracketleft` を
`᚛`、`bracketright` を `᚜`、`bar` を
`ᚁ`、`mu` を `ᚋ`、`alpha` を `ᚐ`、`dollar`
を `ᚁ` の隣に宣言すると共存し、cmap には U+0020 と
U+1680、U+0062 と U+1681、U+006C と
U+1682、U+006E と U+1685、U+0061 と
U+1690、U+005B と U+169B、U+005D と
U+169C、U+007C と U+1681、U+00B5 と
U+168B、U+03B1 と U+1690、U+0024 と U+1681
が並びます（実測）。ギリシャ名 `alpha`／`beta`／`lambda
`／`nu`／`pi`／`omega` は U+03B1／U+03B2／U+
03BB／U+03BD／U+03C0／U+03C9 へ入り、`mu` は
U+00B5（MICRO SIGN。letter muin
の行き先ではありません）、`aleph` は U+2135（ALEF
SYMBOL）へ入ります（実測）。数字名 `zero`〜`nine` も
U+0030〜U+0039 へ入ります。`space`／`period`／`
comma`／`hyphen`／`asterisk`／`bar`／`slas
h`／`bracketleft`／`bracketright`／`paren
left`／`parenright`／`backslash`／`ellips
is`／`colon`／`question`／`exclam`／`quote
dbl`／`quotesingle`／`quoteleft`／`quoter
ight`／`semicolon`／`underscore` は U+002
0／U+002E／U+002C／U+002D／U+002A／U+007C／U
+002F／U+005B／U+005D／U+0028／U+0029／U+00
5C／U+2026／U+003A／U+003F／U+0021／U+0022／
U+0027／U+2018／U+2019／U+003B／U+005F
へ入ります（実測）。`space` はオガムの空白印（U+1680）、`br
acketleft`／`bracketright` は羽根印、`bar`
は幹線の行き先ではありません。通貨名も死なず他所へ入ります。`dollar`
は U+0024、`cent` は U+00A2、`sterling` は
U+00A3、`Euro` は U+20AC、`yen` は
U+00A5、`franc` は U+20A3（FRENCH FRANC
SIGN）へ入ります（実測。`pound`
は入りません）。オガム文字のコードポイントへ入るのは字面だけで、post
名は `uni1680`／`uni1681`／`uni1682`／`uni1
685`／`uni1690`／`uni169B`／`uni169C`
になります（読み戻し実測）。つまり `uni1681` は字面 `ᚁ` の行
き先であって宣言して届く名前ではなく、`glyph("uni1681")`
と字面 `ᚁ` の両宣言は post 名の衝突で `TH050`
です（実測）。死に名前
`beith`／`spacemark`／`feathermark` は字面
`ᚁ`／` `／`᚛` の隣に警告なしで共存します（実測）。接尾辞付き字面 
`ᚁ.alt`／`ᚁ.init`／`ᚂ.alt`／`ᚅ.alt`／`ᚐ.al
t`／`᚛.alt`／`᚜.alt`／` .alt`／`ᚁ.vert`
も入らず post 名は `_1681.alt`／`_1681.init`／
`_1682.alt`／`_1685.alt`／`_1690.alt`／`_
169B.alt`／`_169C.alt`／`_1680.alt`／`_16
81.vert` です（実測）。`ᚁ.vert` は字面 `ᚁ`
と共存します（実測）。同じ字面の二重宣言は `TH050` です（実測）。

- **ブロックの残りも字面で入ります。** オガム文字ブロック
U+1680〜U+169F の32件全て（未割り当ての
U+169D〜U+169F も含む）は `uniXXXX` の post 名
で入ります（1回で実測）。送り幅はコードポイントから自動では付きません。` 
`／`ᚁ`／`ᚂ`／`ᚅ`／`ᚐ`／`᚛`／`᚜` を `metrics`
なしで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実
測）。空白印・羽根印だからといって空白らしい送り幅や送り幅0が自動で付くこと
はなく、変えるなら `metrics` に明示する必要があります。この例では
` `／`᚛`／`᚜`
にも他と同じ1200を明示しています。結合の制御に使う U+200B（ZWS
P）／U+200C（ZWNJ）／U+200D（ZWJ）は字面で入りますが
`zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange`
0x00000001／0／0／0 と `ulCodePageRange`
0／0 について、分離実測では ` `
単独でどちらも0（`ᚁ`・`ᚂ`・`ᚅ`・`ᚐ`・`᚛`・`᚜`
単独でも0／0、`alpha` 単独でも0／0）、`space`
単独で範囲ビット 0x1、ラテン `A`／`a` 単独で 0x1
とコードページ 0x20000001 です（実測）。範囲ビットは
`space` 由来です。オガム文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ᚅ` だけずれます。**
全て省略しても警告なしで生成され、他の送り幅は再現されますが、非対称な
`ᚅ`（lsb／rsb
200／240）だけ送り幅が1200から1160へ落ちます（実測）。`ᚅ`
の送り幅4096は `TH202`、700は `TH201`＋`TH202`
で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline`
は `ᚁ`／`ᚂ`／`ᚅ`／`ᚐ`／`᚛`／`᚜` で受け付けられ（6種とも
`Contour[0].Extremes.Bottom` の代替可。左部が
y = 300 止まりの `ᚂ` でも右縦棒が y = 0
に届くため可、中央が −340 まで下りる `᚜` でも両側の縦棒が y =
0 で終わるため可）、下端320で吊り下がる ` ` では `TH004`
です（実測）。`CapHeight` は上端1720が
`head.yMax` になる `ᚁ`
だけ受け付け（`Contour[0].Extremes.Top`
の代替可）、上端1560の他は `TH004` で、`sCapHeight`
は0のままです。`XHeight`／`Descender` は7種全て
`TH004` です（`Descender` は −340 の `᚜`
でも）。`HorizontalBar.Middle` は `ᚅ`／`᚜`
で可（`Contour[0].Extremes.Bottom`
の代替可）で、` `／`ᚁ`／`ᚂ` は `TH068`、`ᚐ`／`᚛` は
`TH004`、`VerticalPair.Leftmost`
は7種全てで可で `Contour[0].Extremes.Left`
の代替にもなります（実測）。例では全輪郭を `Extremes` の
Left／Bottom／Top で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は `['.notdef',
'uni1680', 'uni1681', 'uni1682',
'uni1685', 'uni1690', 'uni169B',
'uni169C', 'space']`、cmap は Format
4／12 とも U+0020 とオガム7件の8件、外接矩形は ` `
(200, 320, 1000, 1560)、`ᚁ` (200, 0,
1000, 1720)、`ᚂ` (200, 0, 1000,
1560)、`ᚅ` (200, 0, 960, 1560)、`ᚐ`
(200, 0, 1000, 1560)、`᚛` (200, 0,
1000, 1560)、`᚜` (200, −340, 1000, 1560
)、命令長はグリフ順に14／26／26／14／26／14／14バイト、`hm
tx` は7グリフとも (1200, 200)、`space` (512,
0) です。`head` 矩形は (100, −340, 1000,
1720)（xMin は `.notdef`、yMin は `᚜`、xMax
は幅1000のグリフ、yMax は `ᚁ` 由来）、`hhea` の
ascent／descent
1720／−340、`advanceWidthMax`
1200、`OS/2` の
`sTypoAscender`／`sTypoDescender`
1720／−340、`usWinAscent`／`usWinDescent`
1720／340で、`sxHeight` と `sCapHeight`
はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL
テーブルはありません。全体チェックサムは `0xB1B0AFBA`（1552
バイト）です。実シェーパでの幹線への接続、羽根印による囲み、縦書き配置、合字
のシェーピング、ZWJ／ZWNJ による制御、結合アクセントの配置、フォール
バックと、ラスタライザでの見え方は未検証です。

### ティフィナグ文字（`ⴱ⵿ⴳ`／`⵰ⴱ`）で詰まる

実例は [`../examples/tifinagh-letters.tsharp`](../examples/tifinagh-lett
ers.tsharp)（字面の `ⴰ`／`ⴱ`／`ⴳ`／`ⴻ`／`ⵉ`／`⵰`／`⵿`。輪郭は [`../examp
les/outline-tifinagh.json`](../examples/outline-tifinagh.json)）で、次を
実測しています。

- **子音結合子による結合、区切り印の扱い、唇音化記号の配置、合字のシェー
ピングは行われません。** 7グリフは U+2D30／U+2D31／U+2D33／U+2D3B／U+2D4
9／U+2D70／U+2D7F へ入るだけで、出力に GSUB／GPOS／GDEF はないため、`ⴱ⵿ⴳ
` が結合子で1つに結合したり、`ⴱⴳ` が合字になったり、唇音化記号 `ⵯ` が前
の子音へ配置されたりすることはありません（実測）。シェーピングと配置はテ
キストエンジン側の仕事で、未検証です。他の文字は別々に入ります。`ⴲ`（let
ter yabh、U+2D32）／`ⴴ`（letter yaghh、U+2D34）／`ⴵ`（letter berber acad
emy yaj、U+2D35）／`ⴶ`（letter yaj、U+2D36）／`ⴷ`（letter yad、U+2D37）
／`ⴸ`（letter yadh、U+2D38）／`ⴹ`（letter yadd、U+2D39）／`ⴺ`（letter ya
ddh、U+2D3A）／`ⴼ`（letter yaf、U+2D3C）／`ⴽ`（letter yak、U+2D3D）／`ⴾ`
（letter tuareg yak、U+2D3E）／`ⴿ`（letter yakhh、U+2D3F）／`ⵀ`（letter 
yah、U+2D40）／`ⵁ`（letter berber academy yah、U+2D41）／`ⵂ`（letter tua
reg yah、U+2D42）／`ⵃ`（letter yahh、U+2D43）／`ⵄ`（letter yaa、U+2D44）
／`ⵅ`（letter yakh、U+2D45）／`ⵆ`（letter tuareg yakh、U+2D46）／`ⵇ`（le
tter yaq、U+2D47）／`ⵈ`（letter tuareg yaq、U+2D48）／`ⵊ`（letter yazh、
U+2D4A）／`ⵋ`（letter ahaggar yazh、U+2D4B）／`ⵌ`（letter tuareg yazh、U
+2D4C）／`ⵍ`（letter yal、U+2D4D）／`ⵎ`（letter yam、U+2D4E）／`ⵏ`（lett
er yan、U+2D4F）／`ⵐ`（letter tuareg yagn、U+2D50）／`ⵑ`（letter tuareg 
yang、U+2D51）／`ⵒ`（letter yap、U+2D52）／`ⵓ`（letter yu、U+2D53）／`ⵔ`
（letter yar、U+2D54）／`ⵕ`（letter yarr、U+2D55）／`ⵖ`（letter yagh、U+
2D56）／`ⵗ`（letter tuareg yagh、U+2D57）／`ⵘ`（letter ayer yagh、U+2D58
）／`ⵙ`（letter yas、U+2D59）／`ⵚ`（letter yass、U+2D5A）／`ⵛ`（letter y
ash、U+2D5B）／`ⵜ`（letter yat、U+2D5C）／`ⵝ`（letter yath、U+2D5D）／`ⵞ
`（letter yach、U+2D5E）／`ⵟ`（letter yatt、U+2D5F）／`ⵠ`（letter yav、U
+2D60）／`ⵡ`（letter yaw、U+2D61）／`ⵢ`（letter yay、U+2D62）／`ⵣ`（lett
er yaz、U+2D63）／`ⵤ`（letter tawellemet yaz、U+2D64）／`ⵥ`（letter yazz
、U+2D65）／`ⵦ`（letter ye、U+2D66）／`ⵧ`（letter yo、U+2D67）／`ⵯ`（mod
ifier letter labialization mark、U+2D6F） を並べて宣言するとそれぞれのコ
ードポイントへ入ります（実測）。文字列をそのままグリフ名に書いても入らず
、`ⴱ⵿ⴳ`／`ⴱⴳ`／`ⴰⴱ`／`ⴱⴰ`／`ⵉⵓ`／`ⴱⴱ`／`ⴱ⵿`／`ⴱ‍`／`ⴱ‌ⴳ`／`ⴱ́`／`⵰ⴱ`／`ⴱ
⵰`／`ⴻⵉ`／`ⴰⵦ`／`ⴱⵎ`／`ⵉⵧ`／`⵰⵿`／`⵿ⴱ`／`ⴱⵯ`／`ⵯⴱ`／`ⴰⴰ`／`ⴱⵣ`／`ⴱ⵿ⴳ⵰`／
`ⵉⵓⵔ` は post 名 `_2D31_2D7F_2D33`／`_2D31_2D33`／`_2D30_2D31`／`_2D31_2
D30`／`_2D49_2D53`／`_2D31_2D31`／`_2D31_2D7F`／`_2D31_200D`／`_2D31_200
C_2D33`／`_2D31_0301`／`_2D70_2D31`／`_2D31_2D70`／`_2D3B_2D49`／`_2D30_
2D66`／`_2D31_2D4E`／`_2D49_2D67`／`_2D70_2D7F`／`_2D7F_2D31`／`_2D31_2D
6F`／`_2D6F_2D31`／`_2D30_2D30`／`_2D31_2D63`／`_2D31_2D7F_2D33_2D70`／`
_2D49_2D53_2D54` の死にグリフです（実測）。部品は別々に入ります。`ⴱ⵿ⴳ` 
を `ⴱ`・`⵿`・`ⴳ`、`⵰ⴱ` を `⵰` と `ⴱ`、`ⴱ⵰` を `ⴱ` と `⵰`、`ⴱⴳ` を `ⴱ` と
`ⴳ`、`ⵉⵓ` を `ⵉ` と `ⵓ`、`ⴱ‍` を `ⴱ` と ZWJ の隣に宣言すると文字列名は死
んだまま共存し、部品がそれぞれのコードポイントへ入ります（実測）。

- **名前の罠は両方向です。** 文字名 `tifinaghya`／`ya`／`yab`／`yabh`／`
yag`／`yaghh`／`yaj`／`yad`／`yadh`／`yadd`／`yaddh`／`yey`／`yaf`／`yak
`／`yakhh`／`yah`／`yahh`／`yaa`／`yakh`／`yaq`／`yi`／`yazh`／`yal`／`y
am`／`yan`／`yap`／`yu`／`yar`／`yarr`／`yagh`／`yas`／`yass`／`yash`／`
yat`／`yath`／`yach`／`yatt`／`yav`／`yaw`／`yay`／`yaz`／`yazz`／`ye`／
`yo`、書体・印・結合子名 `tifinagh`／`tifinaghletterya`／`letterya`／`se
paratormark`／`consonantjoiner`／`joiner`／`separator`／`labializationma
rk`／`modifierletterlabializationmark`／`berber`／`amazigh`／`tuareg`／`
ahaggar`／`ayer`／`tawellemet`／`berberacademy`／`academy`／`labializati
on`／`modifier`／`punctuation`／`ligature`／`joining`、複数文字の転写 `g
h`／`kh`／`zh`／`sh`／`ch`／`tt`／`ss`／`rr`／`dd`／`tifinaghletters`、
数字・通貨・uni 名 `uni2D30`／`uni2D31`／`uni2D33`／`uni2D3B`／`uni2D49`
／`uni2D70`／`uni2D7F`／`u2d30`／`digitone`／`onetifinagh`／`pound`／`po
unds`／`cents`／`dollars`／`dirham`／`dinar` は全て cmap に入らない死に
グリフです（実測）。一方、1文字の転写 `a`／`b`／`g`／`d`／`e`／`f`／`k`
／`h`／`q`／`i`／`l`／`m`／`n`／`p`／`r`／`s`／`t`／`v`／`w`／`y`／`z` 
は ASCII の U+0061／U+0062／U+0067／U+0064／U+0065／U+0066／U+006B／U+00
68／U+0071／U+0069／U+006C／U+006D／U+006E／U+0070／U+0072／U+0073／U+00
74／U+0076／U+0077／U+0079／U+007A へ入り（実測）、大文字の `A`／`B`／`G
`／`D`／`E`／`I`／`K`／`L`／`M`／`N`／`P`／`R`／`S`／`T`／`V`／`Y`／`Z` 
も ASCII へ入ります（実測）。行き先はティフィナグ文字ではありません。`sp
ace` を字面 `⵰`、`a` を `ⴰ`、`b` を `ⴱ`、`g` を `ⴳ`、`e` を `ⴻ`、`i` を 
`ⵉ`、`colon` を `⵰`、`plus` を `⵰`、`mu` を `ⵎ`、`alpha` を `ⴰ`、`dollar
` を `ⴱ` の隣に宣言すると共存し、cmap には U+0020 と U+2D70、U+0061 と U
+2D30、U+0062 と U+2D31、U+0067 と U+2D33、U+0065 と U+2D3B、U+0069 と U
+2D49、U+003A と U+2D70、U+002B と U+2D70、U+00B5 と U+2D4E、U+03B1 と U
+2D30、U+0024 と U+2D31 が並びます（実測）。ギリシャ名 `alpha`／`beta`／
`lambda`／`nu`／`pi`／`omega` は U+03B1／U+03B2／U+03BB／U+03BD／U+03C0
／U+03C9 へ入り、`mu` は U+00B5（MICRO SIGN。letter yam の行き先ではあり
ません）、`aleph` は U+2135（ALEF SYMBOL）へ入ります（実測）。数字名 `ze
ro`〜`nine` も U+0030〜U+0039 へ入ります。`space`／`period`／`comma`／`h
yphen`／`asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`／`pare
nleft`／`parenright`／`backslash`／`ellipsis`／`colon`／`question`／`exc
lam`／`quotedbl`／`quotesingle`／`quoteleft`／`quoteright`／`semicolon`
／`underscore`／`plus`／`equal`／`numbersign`／`percent`／`ampersand`／`
at` は U+0020／U+002E／U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／U
+005D／U+0028／U+0029／U+005C／U+2026／U+003A／U+003F／U+0021／U+0022／U
+0027／U+2018／U+2019／U+003B／U+005F／U+002B／U+003D／U+0023／U+0025／U
+0026／U+0040 へ入ります（実測）。`space`／`colon`／`plus` は区切り印（U
+2D70）の行き先ではありません。通貨名も死なず他所へ入ります。`dollar` は
U+0024、`cent` は U+00A2、`sterling` は U+00A3、`Euro` は U+20AC、`yen` 
は U+00A5、`franc` は U+20A3（FRENCH FRANC SIGN）へ入ります（実測。`poun
d`／`dirham`／`dinar` は入りません）。ティフィナグ文字のコードポイントへ
入るのは字面だけで、post 名は `uni2D30`／`uni2D31`／`uni2D33`／`uni2D3B`
／`uni2D49`／`uni2D70`／`uni2D7F` になります（読み戻し実測）。つまり `un
i2D30` は字面 `ⴰ` の行き先であって宣言して届く名前ではなく、`glyph("uni2
D30")` と字面 `ⴰ` の両宣言は post 名の衝突で `TH050` です（実測）。死に
名前 `ya`／`separatormark`／`consonantjoiner` は字面 `ⴰ`／`⵰`／`⵿` の隣
に警告なしで共存します（実測）。接尾辞付き字面 `ⴰ.alt`／`ⴰ.init`／`ⴱ.alt
`／`ⴳ.alt`／`ⴻ.alt`／`ⵉ.alt`／`⵰.alt`／`⵿.alt`／`ⴱ.vert` も入らず post 
名は `_2D30.alt`／`_2D30.init`／`_2D31.alt`／`_2D33.alt`／`_2D3B.alt`／`
_2D49.alt`／`_2D70.alt`／`_2D7F.alt`／`_2D31.vert` です（実測）。`ⴱ.vert
` は字面 `ⴱ` と共存します（実測）。同じ字面の二重宣言は `TH050` です（実
測）。

- **ブロックの残りも字面で入ります。** ティフィナグ文字ブロック U+2D30〜
U+2D7F の80件全て（未割り当ての U+2D68〜U+2D6E、U+2D71〜U+2D7E も含む）
は `uniXXXX` の post 名で入ります（1回で実測）。送り幅はコードポイントか
ら自動では付きません。`ⴰ`／`ⴱ`／`ⴳ`／`ⴻ`／`ⵉ`／`⵰`／`⵿` を `metrics` な
しで幅800・lsb 150 の輪郭で宣言すると全て送り幅1100です（実測）。区切り
印・子音結合子だからといって空白らしい送り幅や送り幅0が自動で付くことは
なく、変えるなら `metrics` に明示する必要があります。この例では `⵰`／`⵿`
にも他と同じ1200を明示しています。結合の制御に使う U+200B（ZWSP）／U+200
C（ZWNJ）／U+200D（ZWJ）は字面で入りますが `zwsp`／`zwnj`／`zwj` は入り
ません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0
／0 について、分離実測では `ⴰ` 単独でどちらも0（`ⴱ`・`ⴳ`・`ⴻ`・`ⵉ`・`⵰`
・`⵿` 単独でも0／0、`alpha` 単独でも0／0）、`space` 単独で範囲ビット 0x1
、ラテン `A`／`a` 単独で 0x1 とコードページ 0x20000001 です（実測）。範
囲ビットは `space` 由来です。ティフィナグ文字のコードページビットは立ち
ません。

- **`metrics` 省略は非対称な `ⴻ` だけずれます。** 全て省略しても警告なし
で生成され、他の送り幅は再現されますが、非対称な `ⴻ`（lsb／rsb 200／240
）だけ送り幅が1200から1160へ落ちます（実測）。`ⴻ` の送り幅4096は `TH202`
、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ⴱ`／`ⴳ`／`
ⴻ`／`ⵉ`／`⵰`／`⵿` で受け付けられ（6種とも `Contour[0].Extremes.Bottom` 
の代替可。左部が y = 300 止まりの `ⴳ` でも右縦棒が y = 0 に届くため可、
中央が −340 まで下りる `⵿` でも両側の縦棒が y = 0 で終わるため可）、下端
320で吊り下がる `ⴰ` では `TH004` です（実測）。`CapHeight` は上端1720が 
`head.yMax` になる `ⴱ` だけ受け付け（`Contour[0].Extremes.Top` の代替可
）、上端1560の他は `TH004` で、`sCapHeight` は0のままです。`XHeight`／`D
escender` は7種全て `TH004` です（`Descender` は −340 の `⵿` でも）。`Ho
rizontalBar.Middle` は `ⴻ`／`⵿` で可（`Contour[0].Extremes.Bottom` の代
替可）で、`ⴰ`／`ⴱ`／`ⴳ` は `TH068`、`ⵉ`／`⵰` は `TH004`、`VerticalPair.L
eftmost` は7種全てで可で `Contour[0].Extremes.Left` の代替にもなります（
実測）。例では全輪郭を `Extremes` の Left／Bottom／Top で拘束して扱いを
揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni2D30', 'uni2D31', 'uni
2D33', 'uni2D3B', 'uni2D49', 'uni2D70', 'uni2D7F', 'space']`、cmap は Fo
rmat 4／12 とも U+0020 とティフィナグ7件の8件、外接矩形は `ⴰ` (200, 320,
1000, 1560)、`ⴱ` (200, 0, 1000, 1720)、`ⴳ` (200, 0, 1000, 1560)、`ⴻ` (20
0, 0, 960, 1560)、`ⵉ` (200, 0, 1000, 1560)、`⵰` (200, 0, 1000, 1560)、`⵿
` (200, −340, 1000, 1560)、命令長はグリフ順に14／26／26／14／26／14／14
バイト、`hmtx` は7グリフとも (1200, 200)、`space` (512, 0) です。`head` 
矩形は (100, −340, 1000, 1720)（xMin は `.notdef`、yMin は `⵿`、xMax は
幅1000のグリフ、yMax は `ⴱ` 由来）、`hhea` の ascent／descent 1720／−340
、`advanceWidthMax` 1200、`OS/2` の `sTypoAscender`／`sTypoDescender` 17
20／−340、`usWinAscent`／`usWinDescent` 1720／340で、`sxHeight` と `sCap
Height` はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルは
ありません。全体チェックサムは `0xB1B0AFBA`（1592バイト）です。実シェー
パでの子音結合子による結合、区切り印の扱い、唇音化記号の配置、合字のシェ
ーピング、ZWJ／ZWNJ による制御、結合アクセントの配置、フォールバックと、
ラスタライザでの見え方は未検証です。

### グラゴル文字（`Ⰰⰰ`／`Ⰰ𞀀`）で詰まる

実例は [`../examples/glagolitic-letters.tsharp`](../examples/glagolitic-
letters.tsharp)（字面の `Ⰰ`／`ⰰ`／`Ⰳ`／`ⰳ`／`Ⱄ`／`Ⱔ`／`ⱘ`。輪郭は [`../e
xamples/outline-glagolitic.json`](../examples/outline-glagolitic.json)）
で、次を実測しています。

- **大文字・小文字の対応付け、結合グラゴル文字の配置、合字のシェーピング
は行われません。** 7グリフは U+2C00／U+2C30／U+2C03／U+2C33／U+2C14／U+2
C24／U+2C58 へ入るだけで、出力に GSUB／GPOS／GDEF はないため、`Ⰰ` と `ⰰ`
（capital／small letter azu）が大文字・小文字として対応付けられたり、結
合グラゴル文字 `𞀀`（combining letter azu、U+1E000）が前の文字の上へ配置
されたり、`Ⰳⰳ` が合字になったりすることはありません（実測）。大文字・小
文字変換やシェーピングと配置はテキストエンジン側の仕事で、未検証です。他
の文字は別々に入ります。`Ⰱ`（capital letter buky、U+2C01）／`Ⰲ`（capital
letter vede、U+2C02）／`Ⰴ`（capital letter dobro、U+2C04）／`Ⰵ`（capital
letter yestu、U+2C05）／`Ⰶ`（capital letter zhivete、U+2C06）／`Ⰷ`（capi
tal letter dzelo、U+2C07）／`Ⰸ`（capital letter zemlja、U+2C08）／`Ⰹ`（c
apital letter izhe、U+2C09）／`Ⰺ`（capital letter initial izhe、U+2C0A）
／`Ⰻ`（capital letter i、U+2C0B）／`Ⰼ`（capital letter djervi、U+2C0C）
／`Ⰽ`（capital letter kako、U+2C0D）／`Ⰾ`（capital letter ljudije、U+2C0
E）／`Ⰿ`（capital letter myslite、U+2C0F）／`Ⱀ`（capital letter nashi、U
+2C10）／`Ⱁ`（capital letter onu、U+2C11）／`Ⱂ`（capital letter pokoji、
U+2C12）／`Ⱃ`（capital letter ritsi、U+2C13）／`Ⱅ`（capital letter tvrid
o、U+2C15）／`Ⱆ`（capital letter uku、U+2C16）／`Ⱇ`（capital letter frit
u、U+2C17）／`Ⱈ`（capital letter heru、U+2C18）／`Ⱉ`（capital letter otu
、U+2C19）／`Ⱊ`（capital letter pe、U+2C1A）／`Ⱋ`（capital letter shta、
U+2C1B）／`Ⱌ`（capital letter tsi、U+2C1C）／`Ⱍ`（capital letter chrivi
、U+2C1D）／`Ⱎ`（capital letter sha、U+2C1E）／`Ⱏ`（capital letter yeru
、U+2C1F）／`Ⱐ`（capital letter yeri、U+2C20）／`Ⱑ`（capital letter yati
、U+2C21）／`Ⱒ`（capital letter spidery ha、U+2C22）／`Ⱓ`（capital lette
r yu、U+2C23）／`Ⱕ`（capital letter small yus with tail、U+2C25）／`Ⱖ`（
capital letter yo、U+2C26）／`Ⱗ`（capital letter iotated small yus、U+2C
27）／`Ⱘ`（capital letter big yus、U+2C28）／`Ⱙ`（capital letter iotated
big yus、U+2C29）／`Ⱚ`（capital letter fita、U+2C2A）／`Ⱛ`（capital lett
er izhitsa、U+2C2B）／`Ⱜ`（capital letter shtapic、U+2C2C）／`Ⱝ`（capita
l letter trokutasti a、U+2C2D）／`Ⱞ`（capital letter latinate myslite、U
+2C2E）／`Ⱟ`（capital letter caudate chrivi、U+2C2F）／`ⰱ`（small letter
buky、U+2C31）／`ⰲ`（small letter vede、U+2C32）／`ⰴ`（small letter dobr
o、U+2C34）／`ⰵ`（small letter yestu、U+2C35）／`ⰶ`（small letter zhivet
e、U+2C36）／`ⰷ`（small letter dzelo、U+2C37）／`ⰸ`（small letter zemlja
、U+2C38）／`ⰹ`（small letter izhe、U+2C39）／`ⰺ`（small letter initial
izhe、U+2C3A）／`ⰻ`（small letter i、U+2C3B）／`ⰼ`（small letter djervi
、U+2C3C）／`ⰽ`（small letter kako、U+2C3D）／`ⰾ`（small letter ljudije
、U+2C3E）／`ⰿ`（small letter myslite、U+2C3F）／`ⱀ`（small letter nashi
、U+2C40）／`ⱁ`（small letter onu、U+2C41）／`ⱂ`（small letter pokoji、U
+2C42）／`ⱃ`（small letter ritsi、U+2C43）／`ⱄ`（small letter slovo、U+2
C44）／`ⱅ`（small letter tvrido、U+2C45）／`ⱆ`（small letter uku、U+2C46
）／`ⱇ`（small letter fritu、U+2C47）／`ⱈ`（small letter heru、U+2C48）
／`ⱉ`（small letter otu、U+2C49）／`ⱊ`（small letter pe、U+2C4A）／`ⱋ`（
small letter shta、U+2C4B）／`ⱌ`（small letter tsi、U+2C4C）／`ⱍ`（small
letter chrivi、U+2C4D）／`ⱎ`（small letter sha、U+2C4E）／`ⱏ`（small let
ter yeru、U+2C4F）／`ⱐ`（small letter yeri、U+2C50）／`ⱑ`（small letter
yati、U+2C51）／`ⱒ`（small letter spidery ha、U+2C52）／`ⱓ`（small lette
r yu、U+2C53）／`ⱔ`（small letter small yus、U+2C54）／`ⱕ`（small letter
small yus with tail、U+2C55）／`ⱖ`（small letter yo、U+2C56）／`ⱗ`（smal
l letter iotated small yus、U+2C57）／`ⱙ`（small letter iotated big yus
、U+2C59）／`ⱚ`（small letter fita、U+2C5A）／`ⱛ`（small letter izhitsa
、U+2C5B）／`ⱜ`（small letter shtapic、U+2C5C）／`ⱝ`（small letter troku
tasti a、U+2C5D）／`ⱞ`（small letter latinate myslite、U+2C5E）／`ⱟ`（sm
all letter caudate chrivi、U+2C5F） を並べて宣言するとそれぞれのコードポ
イントへ入ります（実測。89件）。文字列をそのままグリフ名に書いても入らず
、`Ⰰⰰ`／`ⰰⰀ`／`Ⰳⰳ`／`ⰳⰃ`／`Ⰰ𞀀`／`Ⱄ𞀔`／`ⰰ‍`／`ⰰ‌ⰳ`／`ⰰ́`／`ⰧⰤ`／`ⰤⰥ`／`ⱘⱙ
`／`ⰊⰉ`／`ⰹⰺ`／`ⰀⰀ`／`ⰰⰰ`／`ⰔⰤ`／`Ⱔⱘ`／`ⰛⰔ`／`ⰃⰔ`／`ⰀⰤⰰ`／`ⰰ𞀀ⰳ`／`𞀀Ⰰ`／`
ⱘⱔ` は post 名 `_2C00_2C30`／`_2C30_2C00`／`_2C03_2C33`／`_2C33_2C03`／`
_2C00_1E000`／`_2C14_1E014`／`_2C30_200D`／`_2C30_200C_2C33`／`_2C30_030
1`／`_2C27_2C24`／`_2C24_2C25`／`_2C58_2C59`／`_2C0A_2C09`／`_2C39_2C3A`
／`_2C00_2C00`／`_2C30_2C30`／`_2C14_2C24`／`_2C24_2C58`／`_2C1B_2C14`／
`_2C03_2C14`／`_2C00_2C24_2C30`／`_2C30_1E000_2C33`／`_1E000_2C00`／`_2C
58_2C54` の死にグリフです（実測）。部品は別々に入ります。`Ⰰⰰ` を `Ⰰ` と
`ⰰ`、`ⰰⰀ` を `ⰰ` と `Ⰰ`、`Ⰰ𞀀` を `Ⰰ` と `𞀀`、`Ⱄ𞀔` を `Ⱄ` と `𞀔`、`Ⰳⰳ` を
`Ⰳ` と `ⰳ`、`ⰰ‍` を `ⰰ` と ZWJ の隣に宣言すると文字列名は死んだまま共存
し、部品がそれぞれのコードポイントへ入ります（実測）。

- **名前の罠は両方向です。** 文字名 `azu`／`buky`／`vede`／`glagoli`／`d
obro`／`yestu`／`zhivete`／`dzelo`／`zemlja`／`izhe`／`initializhe`／`dj
ervi`／`kako`／`ljudije`／`myslite`／`nashi`／`onu`／`pokoji`／`ritsi`／
`slovo`／`tvrido`／`uku`／`fritu`／`heru`／`otu`／`pe`／`shta`／`tsi`／`
chrivi`／`sha`／`yeru`／`yeri`／`yati`／`spideryha`／`yu`／`smallyus`／`
bigyus`／`iotatedsmallyus`／`iotatedbigyus`／`fita`／`izhitsa`／`shtapic
`／`trokutastia`／`latinatemyslite`／`caudatechrivi`／`smallyuswithtail`
／`yo`、書体・大小・結合名 `glagolitic`／`capitalazu`／`smallazu`／`glag
oliticcapitalletterazu`／`glagoliticsmallletterazu`／`capital`／`small`
／`combining`／`combiningazu`／`combiningglagoliticletterazu`／`titlo`／
`cyrillic`／`oldchurchslavonic`／`slavonic`／`croatian`／`churchslavonic
`／`numeral`／`ligature`／`ha`／`spidery`／`yus`／`iotated`／`initial`／
`letter`／`letters`／`glagoliticletters`、複数文字の転写 `zh`／`dz`／`lj
`／`nj`／`ch`／`sh`／`sht`／`ts`／`kh`、数字・通貨・uni 名 `uni2C00`／`u
ni2C30`／`uni2C03`／`uni2C33`／`uni2C14`／`uni2C24`／`uni2C58`／`u2c00`
／`digitone`／`oneglagolitic`／`pound`／`pounds`／`cents`／`dollars`／`l
ev`／`kuna`／`denar`／`dinar`／`ruble`／`rouble`／`hryvnia`／`zloty`／`k
oruna`／`leu`／`lek`／`dram`／`lari`／`manat`／`som`／`tenge`／`tugrik`
は全て cmap に入らない死にグリフです（実測）。一方、1文字の転写 `a`／`b`
／`v`／`g`／`d`／`e`／`z`／`i`／`j`／`k`／`l`／`m`／`n`／`o`／`p`／`r`／
`s`／`t`／`u`／`f`／`h`／`c` は ASCII の U+0061／U+0062／U+0076／U+0067
／U+0064／U+0065／U+007A／U+0069／U+006A／U+006B／U+006C／U+006D／U+006E
／U+006F／U+0070／U+0072／U+0073／U+0074／U+0075／U+0066／U+0068／U+0063
へ入り（実測）、大文字の `A`／`B`／`V`／`G`／`D`／`E`／`Z`／`I`／`J`／`K
`／`L`／`M`／`N`／`O`／`P`／`R`／`S`／`T`／`U`／`F`／`H`／`C` も ASCII
へ入ります（実測）。行き先はグラゴル文字ではありません。`a` を字面 `Ⰰ`、
`A` を `Ⰰ`、`a` を `ⰰ`、`g` を `Ⰳ`、`s` を `Ⱄ`、`mu` を `Ɀ`、`alpha` を
`Ⰰ`、`dollar` を `Ⰱ`、`space` を `Ⰰ` の隣に宣言すると共存し、cmap には U
+0061 と U+2C00、U+0041 と U+2C00、U+0061 と U+2C30、U+0067 と U+2C03、U
+0073 と U+2C14、U+00B5 と U+2C3F、U+03B1 と U+2C00、U+0024 と U+2C01、U
+0020 と U+2C00 が並びます（実測）。ギリシャ名 `alpha`／`beta`／`lambda`
／`nu`／`pi`／`omega` は U+03B1／U+03B2／U+03BB／U+03BD／U+03C0／U+03C9
へ入り、`mu` は U+00B5（MICRO SIGN。small letter myslite の行き先ではあ
りません）、`aleph` は U+2135（ALEF SYMBOL）へ入ります（実測）。数字名 `
zero`〜`nine` も U+0030〜U+0039 へ入ります。`space`／`period`／`comma`／
`hyphen`／`asterisk`／`bar`／`slash`／`bracketleft`／`bracketright`／`pa
renleft`／`parenright`／`backslash`／`ellipsis`／`colon`／`question`／`e
xclam`／`quotedbl`／`quotesingle`／`quoteleft`／`quoteright`／`semicolon
`／`underscore`／`plus`／`equal`／`numbersign`／`percent`／`ampersand`／
`at` は U+0020／U+002E／U+002C／U+002D／U+002A／U+007C／U+002F／U+005B／
U+005D／U+0028／U+0029／U+005C／U+2026／U+003A／U+003F／U+0021／U+0022／
U+0027／U+2018／U+2019／U+003B／U+005F／U+002B／U+003D／U+0023／U+0025／
U+0026／U+0040 へ入ります（実測）。通貨名も死なず他所へ入ります。`dollar
` は U+0024、`cent` は U+00A2、`sterling` は U+00A3、`Euro` は U+20AC、`
yen` は U+00A5、`franc` は U+20A3（FRENCH FRANC SIGN）へ入ります（実測。
`pound`／`lev`／`kuna`／`denar`／`ruble` は入りません）。グラゴル文字の
コードポイントへ入るのは字面だけで、post 名は `uni2C00`／`uni2C30`／`uni
2C03`／`uni2C33`／`uni2C14`／`uni2C24`／`uni2C58` になります（読み戻し実
測）。つまり `uni2C00` は字面 `Ⰰ` の行き先であって宣言して届く名前ではな
く、`glyph("uni2C00")` と字面 `Ⰰ` の両宣言は post 名の衝突で `TH050` で
す（実測）。死に名前 `azu`／`glagolitic`／`combiningazu` は字面 `Ⰰ`／`Ⰰ`
／`𞀀` の隣に警告なしで共存します（実測）。接尾辞付き字面 `Ⰰ.alt`／`ⰰ.alt
`／`Ⰳ.alt`／`ⰳ.alt`／`Ⱄ.alt`／`Ⱔ.alt`／`ⱘ.alt`／`Ⰰ.init`／`ⰰ.vert` も入
らず post 名は `_2C00.alt`／`_2C30.alt`／`_2C03.alt`／`_2C33.alt`／`_2C1
4.alt`／`_2C24.alt`／`_2C58.alt`／`_2C00.init`／`_2C30.vert` です（実測
）。`ⰰ.vert` は字面 `ⰰ` と共存します（実測）。同じ字面の二重宣言は `TH05
0` です（実測）。

- **ブロックの残りも字面で入ります。** グラゴル文字ブロック U+2C00〜U+2C
5F の96件全ては `uniXXXX` の post 名で入ります（1回で実測）。結合グラゴ
ル文字 U+1E000〜U+1E02A の43件（未割り当ての隙間を含む）は post 名 `u1E0
00`〜`u1E02A` で Format 12 にだけ入り、Format 4 には入りません（実測）。
送り幅はコードポイントから自動では付きません。`Ⰰ`／`ⰰ`／`Ⰳ`／`ⰳ`／`Ⱄ`／`
Ⱔ`／`ⱘ` と結合文字 `𞀀` を `metrics` なしで幅800・lsb 150 の輪郭で宣言す
ると全て送り幅1100です（実測）。結合文字だからといって送り幅0が自動で付
くことはなく、変えるなら `metrics` に明示する必要があります。結合の制御
に使う U+200B（ZWSP）／U+200C（ZWNJ）／U+200D（ZWJ）は字面で入りますが `
zwsp`／`zwnj`／`zwj` は入りません（実測）。

- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と `ulCodePageRange` 0
／0 について、分離実測では `Ⰰ` 単独でどちらも0（`ⰰ`・`Ⰳ`・`ⰳ`・`Ⱄ`・`Ⱔ`
・`ⱘ` 単独でも0／0、`alpha` 単独でも0／0）、結合文字 `𞀀` 単独で `ulUnico
deRange` 0／0x02000000／0／0、`space` 単独で範囲ビット 0x1、ラテン `A`／
`a` 単独で 0x1 とコードページ 0x20000001 です（実測）。範囲ビットは `spa
ce` 由来です。グラゴル文字のコードページビットは立ちません。

- **`metrics` 省略は非対称な `ⰳ` だけずれます。** 全て省略しても警告なし
で生成され、他の送り幅は再現されますが、非対称な `ⰳ`（lsb／rsb 200／240
）だけ送り幅が1200から1160へ落ちます（実測）。`ⰳ` の送り幅4096は `TH202`
、700は `TH201`＋`TH202` で生成はされます（実測）。

- **アンカーは文字体系でなく形に合わせます。** `Baseline` は `ⰰ`／`Ⰳ`／`
ⰳ`／`Ⱄ`／`Ⱔ`／`ⱘ` で受け付けられ（6種とも `Contour[0].Extremes.Bottom`
の代替可。左部が y = 300 止まりの `Ⰳ` でも右縦棒が y = 0 に届くため可、
中央が −340 まで下りる `ⱘ` でも両側の縦棒が y = 0 で終わるため可）、下端
320で吊り下がる `Ⰰ` では `TH004` です（実測）。`CapHeight` は上端1720が
`head.yMax` になる `ⰰ` だけ受け付け（`Contour[0].Extremes.Top` の代替可
。大文字 `Ⰰ`／`Ⰳ` でも上端1560のため不可）、上端1560の他は `TH004` で、`
sCapHeight` は0のままです。`XHeight`／`Descender` は7種全て `TH004` です
（`Descender` は −340 の `ⱘ` でも）。`HorizontalBar.Middle` は `ⰳ`／`ⱘ`
で可（`Contour[0].Extremes.Bottom` の代替可）で、`Ⰰ`／`ⰰ`／`Ⰳ` は `TH068
`、`Ⱄ`／`Ⱔ` は `TH004`、`VerticalPair.Leftmost` は7種全てで可で `Contour
[0].Extremes.Left` の代替にもなります（実測）。例では全輪郭を `Extremes`
の Left／Bottom／Top で拘束して扱いを揃えています。

読み戻して確認した値: グリフ順は `['.notdef', 'uni2C00', 'uni2C30', 'uni
2C03', 'uni2C33', 'uni2C14', 'uni2C24', 'uni2C58', 'space']`、cmap は Fo
rmat 4／12 とも U+0020 とグラゴル7件の8件、外接矩形は `Ⰰ` (200, 320, 100
0, 1560)、`ⰰ` (200, 0, 1000, 1720)、`Ⰳ` (200, 0, 1000, 1560)、`ⰳ` (200,
0, 960, 1560)、`Ⱄ` (200, 0, 1000, 1560)、`Ⱔ` (200, 0, 1000, 1560)、`ⱘ` (
200, −340, 1000, 1560)、命令長はグリフ順に14／26／26／14／26／14／14バイ
ト、`hmtx` は7グリフとも (1200, 200)、`space` (512, 0) です。`head` 矩形
は (100, −340, 1000, 1720)（xMin は `.notdef`、yMin は `ⱘ`、xMax は幅100
0のグリフ、yMax は `ⰰ` 由来）、`hhea` の ascent／descent 1720／−340、`ad
vanceWidthMax` 1200、`OS/2` の `sTypoAscender`／`sTypoDescender` 1720／−
340、`usWinAscent`／`usWinDescent` 1720／340で、`sxHeight` と `sCapHeigh
t` はどちらも0です。出力に GSUB／GPOS／GDEF／COLR／CPAL テーブルはありま
せん。全体チェックサムは `0xB1B0AFBA`（1612バイト）です。実シェーパでの
大文字・小文字変換、結合グラゴル文字の配置、合字のシェーピング、ZWJ／ZWN
J による制御、結合アクセントの配置、フォールバックと、ラスタライザでの見
え方は未検証です。

## 対応範囲の早見

| 入力・操作 | 結果 |
|---|---|
| 単一 TrueType 輪郭（`glyf`）フォントへの Modify | 対応（UPEM 16〜16384） |
| CFF／CFF2（`OTTO`）、TTC、WOFF／WOFF2、可変フォント | `TH070` で停止（変換しません） |
| カラー／SVG グリフへの幾何操作 | 未対応 |
| 実署名付き DSIG（署名1件以上） | `TH070` で拒否。署名数0のダミーは保持 |
| テーブルチェックサム不一致のみ | 既定は停止。`--allow-checksum-mismatch` で続行可（構造破損は依然失敗、出力チェックサムは再計算） |
| 複合グリフへの幾何操作 | `TH032`。コンポーネント側の単純グリフで指定 |
| 輪郭そのものの編集、グリフの追加・削除・並べ替え | できません |
| 全グリフ一括適用 | 性能保証なし。セレクタ抽出は実在グリフで重く、実用にならない水準です。対象グリフを絞ってください |

フォント形式を変換してから入力する場合は、変換自体の可否・品質は
TrueSharp の保証範囲外です。変換後のフォントが上記の対応範囲に
入っているか、改めて確認してください。

## 診断の読み方

テキスト形式は次の形です。

```text
bad.tsharp:1:14: error: TH004 UndefinedSelector [geometry]
  glyph("A") { Nope.AlignToGrid(); }
               ^
  説明: 指定されたトポロジー要素がグリフ内に存在しない
  修正提案: セレクタ名の綴りと、そのトポロジー要素がグリフ内に存在するか確認してください（存在しない要素は指定できません）。
  具体策: その要素が輪郭に無い場合は、Contour[i].Extremes.* または unsafe(RawPoints) の raw_pt(...) で直接指定できます。
```

- 1行目: `ファイル:行:列: error: コード 名前 [フェーズ]`。
  Modify 側の診断は位置を持たない場合があり、その場合は
  `ファイル: error: TH070 ...: 具体的理由` の形になります。
  この具体的理由が最も情報量が多いので、まずそこを読んでください。
- `説明:` は仕様 7.1 節の本文（コードの一般的な意味）、
  `修正提案:` は一般的な直し方、`具体策:` は文脈で確定できる
  場合の具体的な代替案です。優先順位は
  **具体的理由 ＞ 具体策 ＞ 修正提案 ＞ 説明** です。
- `--format json` では同じ内容が `code`／`name`／`severity`／
  `phase`／`line`／`column`／`message`（説明）／`hint`（修正提案）／
  `context_hint`（具体策）／`detail`（Modify 側の具体的理由）に
  入ります。
- 診断コードは全94コードに説明と修正提案がありますが、
  全診断の発火条件の完全性は保証範囲外です。
- `7 // 2`／`x //= 2` のような床除算のつもりの `//` は
  行コメントで、行の残り（`;` や `}` を含む）が
  コメント化します。形が一意に判別できる場合は
  `TH001` の診断位置を無実の次行ではなく原因の `//`
  自体へ寄せ、テキストの `注記:` 行と JSON の
  `reported_line`／`reported_column`（寄せた実行でのみ
  出ます）にパーサの元の報告位置を残します。除算は
  `/`、複合代入は `x /= 2;` と書いてください。
  コメント本文全体が飲み込まれたコード末尾そのもの
  （`7 // y; }`、`7 // y + 1; }` のような式右辺を含む）や、
  後続コードの無い EOF 報告の形も寄せます。セミコロンなし
  でも、複合式・数値・複合代入で閉じ括弧で終わる末尾
  （`7 // y + 1 }`、EOF の `7 // 2 }`、`x //= 2 }`）は
  寄せます。比較・論理・ビット・シフト演算子や単項
  `!`／`~` を含む末尾、セミコロン前の閉じ括弧
  （`max(3, 7 // y); }`）、閉じ括弧が続く引数カンマ継続、
  条件式の開き括弧末尾（`if (7 // y > 1) {`）も寄せます。
  裸の識別子でセミコロンなし（`7 // y }`）や
  閉じ括弧のない裸の EOF 末尾（`7 // 2`）、散文コメントの
  ように通常コメントと区別できない形は寄せず、報告位置の
  ままです。文字列内・ブロックコメント内の
  `//2` や継続後の無関係なエラーでは具体策は出ません。
- 設定 TOML や輪郭 JSON の書き間違い（非文字列・空の列挙値、
  空のパス、真偽値の数値・文字列表記、引用符付き整数、
  負の `selector_band`／`gid`、`uni0041` 形のコードポイント、
  裸のキー・列挙値のタイプミス、閉じていない文字列・配列、
  輪郭 JSON のスカラー／`null`・重複キー・不正エスケープ・
  ZIP／XML／ソースの誤投入等）には、直し方を名指しする
  具体ヒントが付きます。受理範囲・診断コード・終了コードは
  変わりません（詳細は
  [cli-reference.md](cli-reference.md) の設定ファイル節）。

### よく出るコードの判別

| コード | 意味 | まず見ること |
|---|---|---|
| `TH001` | 構文エラー | キャレット位置前後の括弧・セミコロン・綴り |
| `TH002` | 未拘束の自由度 | 反対側セレクタへの拘束追加（上記） |
| `TH004` | セレクタ候補なし | 綴り、その要素が字形にあるか |
| `TH014` | セレクタ型に合わないメソッド／軸 | セレクタの型とメソッドの組み合わせ |
| `TH019` | 再帰呼出 | ループへ書き換え（再帰は禁止。停止性も保証外） |
| `TH032` | 複合グリフへの幾何操作 | コンポーネント側グリフで指定 |
| `TH067` | セレクタ候補が一意でない | 具体策の代替指定。タイブレークでは選びません |
| `TH070` | 非対応フォント形式・輪郭スキーマ違反 | CFF／TTC／可変／DSIG／UPEM 等（早見表） |
| `TH071` | 対象グリフが見つからない | グリフ名・unicode・gid と入力フォント内の存在 |
| `TH072` | グリフ指定が曖昧・不一致 | 併記した `unicode`／`name`／`gid` 同士の食い違い |
| `TH073` | Modify の競合・孤立参照 | 詳細文で原因判別。孤立参照なら `--list-references` |
| `TH104` | 型不一致 | 単位（funits／px／int 等）。`cast` で明示変換 |
| `TH116` | Storage 書込み違反 | `asm` の `WS[]`／`RS[]` が割当範囲・所有領域内か |
| `TH238` | `stab select = All` 断片単独の命令数上限リスク（警告） | 出力は生成されますが完走保証ではありません |
| `TH239` | 実行単位ごとの合算命令数上限リスク（警告） | 出力は生成され終了コードも変わりませんが完走保証ではありません |
| `TH033`／`TH042` | `kerning`／`metrics` のグリフ名が無い | 宣言（Modify では入力フォント内）のグリフ名 |
| `TH201`／`TH202` | メトリクスの食い込み／`rsb` 不整合（警告） | `advance`／`lsb`／`rsb` と輪郭幅の整合。出力は生成されます |
| `TH055`／`TH108` | 補間の基準点が未拘束／輪郭番号が範囲外 | 基準点の先行拘束、`Contour[i]` の `i` |
| `TH028`／`TH063` | `compose` の成分が未宣言／展開後矩形が int16 超過 | 成分名の宣言、オフセットの大きさ |
| `TH040` | 同一コードポイントへの重複バインド | `acute` と字面 `´` のような二重宣言 |

紛らわしい組み合わせ:

- **`TH004` と `TH067`**: 候補が**無い**のが `TH004`、候補が
  複数あって**一意に決まらない**のが `TH067` です。serif 系などで
  真に曖昧な場合は常に `TH067` で停止するのが beta2 の確定仕様で、
  代替の `Contour[i].Extremes` は単一頂点の指定であり、ステム対の
  意味論の代替ではありません。
- **`TH070`／`TH071`／`TH072`／`TH073`**: フォント形式・構造の
  問題が `TH070`、対象グリフが無いのが `TH071`、指定同士が
  食い違うのが `TH072`、モード・参照の競合が `TH073` です。
  グリフ名は入力フォント内の名前と一致する必要があります
  （文字そのものではなく、フォント側のグリフ名です）。
  `[[modify.glyphs]]` で `unicode`／`name`／`gid` を併記した場合は
  全指定が同一 gid を指す必要があります。
- **型まわり**: 小数リテラルには `.px` サフィックスが必要です
  （無い場合は `TH029`）。単位の違う値同士の演算・比較は
  `TH104`／`TH023` 等で止まります。注釈なしの単位不一致が
  素通りする既知の問題は、公開面でない Modify 直接 API 側の
  話であり、CLI 経由のソース言語とは区別してください
  （[`../LIMITATIONS.md`](../LIMITATIONS.md) 参照）。

### `--selector-band` と `--stab-host-time` はいつ触るか

- `--selector-band` は Baseline／CapHeight 判定の帯域半幅
  （funits）で、既定は UPEM 比例（UPEM 2048 で 20）です。
  Modify 専用で、Standalone の帯域半幅は 20 funits 固定です。
  Baseline／CapHeight の抽出が意図と違う場合の調整用であり、
  大きくすれば直るものではありません（帯域外 `TH004` の
  `実測:` 行が、最も近い辺が入る半幅と他の辺も加わり得る
  注意を示します）。設定値を既定へ戻すには
  `--selector-band none` を使います。
- `--stab-host-time` は Storage[0]／stab の host-time 共存の扱いで、
  既定 `forbid` は共存を `TH073` で拒否し、`relocate` は移設して
  共存させます。`stab` を使っていないのにこの競合が出たら、
  まず詳細文で原因を確認してください。

### `TH238`／`TH239` 警告が出た／出なかった

`TH238` は `stab select = All` 断片単独の総命令数上限
リスクの警告、`TH239` は実行単位（グリフ／prep／fpgm）
ごとの合算推定（stab 断片に他コード・既存命令を加えた
risk 推定）の超過の警告です。合算推定は CLI のテキスト／
JSON 要約（`instruction_estimate`）にも出ます。警告が出ても出力は
生成されますが、実行時に FreeType の総命令数上限
（検証範囲 2.12.1／2.13.2）で途中打ち切りになる恐れが
あります。逆に警告が出ないことは完走保証ではありません
（推定誤差帯、実行時依存ループ等の上限不明が残ります）。
頂点数を減らすか `select = RandomSinglePoint` への切り替えを
検討してください。

## 遅い

セレクタ抽出の性能保証はありません。実在グリフでは重く、
全グリフ一括適用や CJK 全量 Modify は実用にならない／数十秒級の
水準です。対象グリフを必要なものだけに絞るのが現実的な対処です。
`--check` や `--list-references` も生成・走査を行うため、
速い事前検査にはなりません。

## 内部エラー（終了コード 3）が出たら

想定外の経路です。`--verbose` でトレースバックを表示して、
次の情報を一緒に記録してください。完成後の保守はベストエフォートであり、不具合修正中心です。次期版の約束はありません。

- `truesharp --version`（または `python3 truesharp.py --version`）の出力
- 実行したコマンド全体と終了コード
- 最小化した再現ソース（`.tsharp`／`.trs`）
- 入力フォントの形式（`glyf`／CFF、UPEM、対象グリフ名）。
  フォントファイル自体の再配布可否はそのフォントのライセンスに
  従ってください
- `--format json` の出力（あれば）と `--verbose` のトレースバック

## ライセンスと配布

TrueSharp 本体は Apache-2.0 です（7.1.0-rc1 以降。
[`../LICENSE`](../LICENSE)／[`../NOTICE`](../NOTICE)）。
TrueSharp で生成・改造したフォントの権利は利用者に帰属しますが、
入力フォント自体のライセンス条件（改変・再配布の可否等）は
別途そのフォントの条件に従ってください。
