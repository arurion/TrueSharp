# TrueSharp チュートリアル

TrueSharp 7.1.0（正式版、2026-12-30宣言）。対応範囲内で既知 FAIL はなく、範囲外は診断で安全に止まります。主張は証拠の範囲内です。その参照コンパイラを、同梱の
`examples/` で一通り動かす入門です。対応範囲は現行の単一 `glyf`／CLI／Standalone UPEM 2048 に限定し、新機能は追加しません。
完成後の保守はベストエフォートであり、不具合修正中心です。次期版の約束はありません。
言語の全仕様は
[`../spec/truesharp-spec-7.1.0.md`](../spec/truesharp-spec-7.1.0.md)、
CLI の全項目は [`cli-reference.md`](cli-reference.md)、
制限の一覧は [`../LIMITATIONS.md`](../LIMITATIONS.md)、
残 FAIL の台帳は [`../STATUS.md`](../STATUS.md) を参照してください。

TrueSharp の必須用途は3つで、本書の例はその順に辿れるように
なっています。いずれも実際に CLI で実行して成功を確認した
例だけを載せています（確認範囲は [`examples.md`](examples.md)）。

| 必須用途 | 入口の例 | 発展例 | 本書 |
|---|---|---|---|
| 1. チューリング完全で遊ぶ | `compute.trs` | `turing-sieve.trs` | 第4節 |
| 2. ヒンティングを楽にする | `hello.tsharp`／`standalone-H.tsharp` | `hint-ppem.tsharp` | 第1・2節 |
| 3. 既存フォントを改造する | `hint-H.tsharp` | `modify-capitals.tsharp` | 第3節 |

コマンドは作業場ルートから `python3 truesharp.py ...` と書きます。
パッケージをインストール済みなら `truesharp ...` に読み替えて
ください（インストール方法は [`../README.md`](../README.md)）。

## 0. 準備

- Python 3.10〜3.13（実測点 3.10.22／3.11.18／3.12.3／
  3.13.18、6組合せでクリーン環境実測済み。
  3.14 以降は主張外。詳細は
  [`compatibility.md`](compatibility.md)）
- `fonttools>=4.46,<4.70`（作業場から直接実行する場合も
  必要です）
- Modify の例では、既存の TrueType フォントが1つ必要です。
  以下では DejaVu Sans のパスを使いますが、環境に合わせて
  読み替えてください。`glyf` 輪郭を持つ単体フォントが対象で、
  CFF フォント（多くの `.otf`）や可変フォントは `TH070` で
  止まります。

まず版とヘルプを確認します。

```sh
python3 truesharp.py --version
python3 truesharp.py --help
```

## 1. Standalone: ソースからフォントを合成する

いちばん小さい例が [`examples/hello.tsharp`](../examples/hello.tsharp) です。

```text
glyph("A") {
  VerticalPair.Leftmost.AlignToGrid();
  HorizontalBar.Middle.AlignToGrid();
}
```

`glyph("A")` がグリフ宣言、`VerticalPair.Leftmost`（左端の
垂直ステムペア）と `HorizontalBar.Middle`（中央の水平バー）が
幾何セレクタ、`.AlignToGrid()` がグリッドへの拘束です。
頂点番号を書かず、字形の意味で要素を選ぶのが TrueSharp の
基本形です。

```sh
python3 truesharp.py examples/hello.tsharp -o hello.ttf
# ok: examples/hello.tsharp -> hello.ttf (standalone, N bytes)
```

**ここで注意**: 輪郭入力を与えていないため、生成される
グリフ輪郭は参照モデルのプレースホルダであり、描画された
「A」ではありません。コンパイルとヒンティング命令の合成を
確かめるための出力です。実輪郭は次の節で与えます。

出力先を省略すると、ソース名の拡張子を `.ttf` に変えた
ファイル（この例では `examples/hello.ttf`）へ書きます。
`--check` を付けると、生成まで行って出力ファイルは作りません。

```sh
python3 truesharp.py examples/hello.tsharp --check
# ok: examples/hello.tsharp (standalone, check only, N bytes would be written)
```

## 2. Standalone + 実輪郭

実輪郭の与え方は2通りあります。どちらも
[`examples/standalone-H.tsharp`](../examples/standalone-H.tsharp)
（グリフ `H` と空白グリフ `space` の宣言）で試せます。

### 2.1 JSON で輪郭を与える（`--outline-json`）

```sh
python3 truesharp.py examples/standalone-H.tsharp \
  --outline-json examples/outline-H.json -o H.ttf
```

[`examples/outline-H.json`](../examples/outline-H.json) は
仕様 1.1.2 の正規スキーマです。要点だけ挙げます。

- `unitsPerEm` は Standalone では **2048 固定**です。違う値は
  黙って換算されず `TH070` になります。
- `glyphs` はグリフ名から `contours`（輪郭の列）への対応です。
  各頂点は `x`／`y`（整数 funits、原点はベースライン上の
  グリフ原点、y は上向き）と `onCurve`（真偽値、省略不可）を
  持ちます。
- 空白グリフは `"contours": []` と明示します。空の輪郭
  （頂点0個の輪郭）はスキーマ違反です。
- 宣言したグリフに対応する輪郭項目が無いと `TH071`、
  重複や不一致は `TH072`、未知フィールドは `TH070` です。
  輪郭項目だけあってソース宣言が無いグリフは、出力へ
  加わりません。

### 2.2 既存フォントから輪郭だけ借りる（`--outline-font`）

```sh
python3 truesharp.py examples/standalone-H.tsharp \
  --outline-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf -o H.ttf
```

UPEM 2048 の TrueType フォントから、宣言グリフの輪郭だけを
借ります。メトリクスやカーニングは借りず、送り幅は仕様の
補完か `metrics()` の明示によります。UPEM が 2048 でない
フォントは `TH070` で拒否されます（そのフォント自体を
ヒントしたい場合は次の Modify を使ってください）。

`--outline-json` と `--outline-font` は併用できません。
どちらも Standalone 専用で、Modify とは組み合わせられません
（使用法エラー、終了コード 2）。

### 2.3 トークンと ppem 帯: `hint-ppem.tsharp`（必須用途2）

実輪郭が与えられたら、点番号ではなく意味的セレクタで部品を
指定し、ステム幅のような設計値をトークンとして名前付け
できます。[`examples/hint-ppem.tsharp`](../examples/hint-ppem.tsharp)
がその実例です。

```text
tokens {
  val stem = 300.funits;
}
glyph("H") {
  VerticalPair.Leftmost.Width.ConstrainTo(Tokens.stem);
  VerticalPair.Rightmost.AlignToGrid();
  Baseline.AlignToGrid();
  CapHeight.AlignToGrid();
  when (ppem) {
    in 9..12 => VerticalPair.Leftmost.Inner.ShiftX(0.5.px);
    in 13..20 => VerticalPair.Leftmost.Inner.ShiftX(0.25.px);
  }
}
glyph("space") {}
```

```sh
python3 truesharp.py examples/hint-ppem.tsharp \
  --outline-json examples/outline-H.json -o H-ppem.ttf
```

- `tokens` の値は CVT へ入り、`.Width.ConstrainTo(...)` が
  その値でステム幅を拘束します（この例の出力 `cvt` は
  `[300]`）。同じ設計値を複数グリフで共有できます。
- `when (ppem)` は解像度帯ごとの変位です。帯の外では変位
  しません。既定の delta 適用帯域は ppem 9〜56 で、それを
  はみ出す帯を書くと `TH206` 警告が出ます（この例は帯域の
  内側に収めてあるため警告なしで通ります）。
- トークン値と変位量は `outline-H.json` の幾何に合わせた
  実演値です。実書体では再調整してください。
- セレクタが字形に対して曖昧な場合は黙って選ばず `TH067`
  で止まります。例えばこの `H` 輪郭で
  `HorizontalBar.Middle.Top` を使うと `TH067` になります。
  その場合は `Contour[i].Extremes.*` 等の明示指定へ
  切り替えてください。

### 2.4 フォントとして仕上げる: `font-metrics.tsharp`

実輪郭とヒンティングがあっても、送り幅・カーニング・描画
フラグが既定任せではフォントとして仕上がりません。
[`examples/font-metrics.tsharp`](../examples/font-metrics.tsharp)
がその3点を明示する例です。

```text
[Render(GridFit = true, Grayscale = true,
        SymmetricGridFit = false, ClearType = false)]
metrics("H") {
  advance = 1400.funits;
  lsb = 100.funits;
  rsb = 100.funits;
}
metrics("space") { advance = 512.funits; }
kerning { pair("H", "H") => -40.funits; }
glyph("H") {
  VerticalPair.Leftmost.AlignToGrid();
  Baseline.AlignToGrid();
}
glyph("space") {}
```

```sh
python3 truesharp.py examples/font-metrics.tsharp \
  --outline-json examples/outline-H.json -o H-metrics.ttf
```

- `metrics` の値はコンパイル時定数の `funits` 式です。
  `advance`／`lsb`／`rsb` は一部だけ書いてもよく、残りは
  輪郭から整合的に補完されます（仕様 5.2.2）。全部省略した
  場合の既定値も同節の規則で決まるため、意図した字幅が
  あるなら明示してください。空白グリフも同様です。
- 宣言 `rsb` が輪郭からの計算値と食い違うと警告 `TH202`、
  送り幅が字形に食い込むと警告 `TH201` が出ます。どちらも
  出力は生成され終了コードは 0 なので、警告を見落とさない
  ようにしてください。宣言に無いグリフ名は `TH042` です。
- `kerning` は GPOS の `kern` フィーチャ
  （`PairPosFormat1`）として出力されます。旧来の `kern`
  テーブルは作られません。宣言に無いグリフ名は `TH033`、
  同一ペアの重複は `TH050` です。シェイパー側の適用範囲は
  仕様 7.2 節11項の制限（`DFLT` スクリプトのみ等）を
  確認してください。
- `[Render(...)]` は `gasp` フラグです。**書かなかった
  フラグはすべて `false`** になり、属性自体を省略した場合の
  既定（4フラグすべて true、`0x000F`）とは違います。
  この例の出力 `gasp` は全帯域 `0x0003` です。
  `PreserveClearTypeV40` は gasp ビットではなく、`prep`
  先頭の `INSTCTRL` を抑止する別スイッチです（仕様 4.1.1。
  副作用の注意も同節にあります）。

### 2.5 セレクタが合わないとき: `explicit-points.tsharp`

意味的セレクタは、候補が無ければ `TH004`、一意に決まら
なければ `TH067` で止まります。タイブレークで黙って選ぶ
ことはありません。その要素だけ明示指定へ落とす例が
[`examples/explicit-points.tsharp`](../examples/explicit-points.tsharp)
です。

```text
unsafe(RawPoints) glyph("H") {
  Contour[0].Extremes.Left.AlignToGrid();
  Contour[0].Extremes.Bottom.AlignToGrid();
  Contour[0].Extremes.Right.AlignToGrid();
  Contour[0].Extremes.Top.AlignToGrid();
  raw_pt(9).ShiftX(0.25.px);
  raw_pt(2).InterpolateBetween(
    Contour[0].Extremes.Bottom, Contour[0].Extremes.Top);
}
glyph("space") {}
```

```sh
python3 truesharp.py examples/explicit-points.tsharp \
  --outline-json examples/outline-H.json -o H-explicit.ttf
```

- `Contour[i].Extremes.(Top|Bottom|Left|Right)` は輪郭 `i`
  の極値にある単一の on-curve 頂点です（同点では最小の
  頂点番号）。ステム対ではないので、幅拘束の代替には
  なりません。輪郭番号が範囲外なら `TH108` です。
- `raw_pt(n)` は物理頂点番号の直接指定で、
  `unsafe(RawPoints)` が必要です（無いと `TH007`）。
  **番号の範囲は検査されません。** 頂点数以上でも
  コンパイルは通り、描画時の挙動は未定義です
  （仕様 7.2 節4項）。番号は輪郭入力の頂点順に依存する
  ため、輪郭を差し替えたら数え直してください。
- `InterpolateBetween(a, b)` は対象頂点を、対象軸で既に
  拘束された2基準点の間へ補間配置します。基準点が未拘束
  なら `TH055`、循環すれば `TH064` です。
- 順序としては、まず意味的セレクタで書き、合わない要素
  だけを明示指定へ落としてください。全面を `raw_pt` で
  書くと、輪郭の頂点順が変わるたびに壊れます。

### 2.6 複合グリフと cmap: `compose-acute.tsharp`

アクセント付き文字のように、既存グリフの組み合わせで
作れる字形は、輪郭をコピーせず成分参照（Composite Glyph）
として書けます。
[`examples/compose-acute.tsharp`](../examples/compose-acute.tsharp)
は `A` と `acute` から `Aacute`（Á）を作る例です。

```text
glyph("Aacute") {
  compose("A" @(0.funits, 0.funits),
          "acute" @(400.funits, 1550.funits));
}
glyph("space") {}
```

```sh
python3 truesharp.py examples/compose-acute.tsharp \
  --outline-json examples/outline-compose.json -o Aacute.ttf
```

- 輪郭入力（[`examples/outline-compose.json`](../examples/outline-compose.json)）
  に要るのは成分 `A`／`acute` と `space` の輪郭だけで、
  `Aacute` 自身の輪郭項目は要りません。`acute` の輪郭は
  原点付近に描いてあり、オフセット (400, 1550) がそれを
  `A` の上へ持ち上げます。`@(x, y)` の省略は (0, 0) です。
- 出力の `Aacute` は複合レコード（`numberOfContours = -1`）
  で、成分は `A@(0, 0)`／`acute@(400, 1550)`、展開後の
  外接矩形は (100, 0, 1300, 1800)、送り幅はその矩形から
  補完されて `hmtx` で (1400, 100) になります
  （`metrics("Aacute")` で明示もできます）。読み戻しで
  確認済みです。
- 拘束は成分グリフ側に書きます。複合グリフの中に幾何
  セレクタを書くと `TH032` です（純粋な `compute` は
  置けます）。`compose` 文は1グリフに1つ、成分名が宣言に
  無ければ `TH028`、展開後の矩形が int16 を超えれば
  `TH063` です。
- cmap には名前からコードポイントが決まるグリフが
  入ります。この例では Format 4／12 とも
  `U+0020 → space`、`U+0041 → A`、`U+00B4 → acute`、
  `U+00C1 → Aacute` です。単一文字名と AGL 名
  （`space`／`acute`／`Aacute` 等）はバインドされ、
  `uni0043`／`u1F600`／`base_stem` のような開発用名は
  されません。規則の詳細と制限は
  [`faq.md`](faq.md) を参照してください。
- Modify では `compose` で複合構造を作ったり変えたりは
  できません。宣言が入力フォントの既存成分列と一致する
  場合だけ受理され、不一致は `TH073` です（第3節）。

### 2.7 曲線字形とオーバーシュート: `round-O.tsharp`

`H` のような直線字形では `Baseline`／`CapHeight` が
そのまま使えましたが、`O`・`0`・`C` のような丸字形は
ベースラインと大文字高を少しはみ出す（オーバーシュート）
のが普通で、帯域セレクタが合わなくなります。
[`examples/round-O.tsharp`](../examples/round-O.tsharp) は
外形 y = −25〜1425（上下25 funits のオーバーシュート）と
カウンターを持つ2輪郭の `O` の例です。

```sh
python3 truesharp.py examples/round-O.tsharp \
  --outline-json examples/outline-O.json -o O.ttf
```

- この `O` へ `Baseline.AlignToGrid()` を書くと `TH004`
  です（実測）。帯域は 0±20 で、最も近い水平候補辺は
  平均Y −25 と、帯域下限より5 funits 下にあります。
  `CapHeight` も、ymax 1400 の `H` を宣言した状態では
  帯域 1400±20 に対して上端1425が外れて `TH004` です。
  診断の `実測:` 行が帯域と最近辺を示すので、まずそこを
  読んでください。
- 代わりに各輪郭の極値頂点を
  `Contour[i].Extremes.(Left|Right|Bottom|Top)` で拘束
  します。例では外形（輪郭0）とカウンター（輪郭1）の
  上下左右すべてを `AlignToGrid()` しています。
- 拘束アンカーは輪郭ごとに両軸必要です。外形だけ拘束
  するとカウンターが未拘束で `TH002` になります（実測）。
  各輪郭へ `Left` と `Bottom` だけでも通りますが、
  オーバーシュート頂点自体を合わせたい場合は `Top`／
  `Bottom` の極値も明示してください。
- 読み戻し確認済み: `O` は2輪郭・24頂点、外接矩形
  (100, −25, 1300, 1425)、`hmtx` は `O = (1400, 100)`、
  cmap は `U+0020 → space` と `U+004F → O` です。
  ラスタライザでの見え方は未検証です。

### 2.8 小文字: 分離した点とディセンダー `lowercase-i-p.tsharp`

小文字には大文字にない形が2つあります。`i` の点のように
本体から分離した輪郭と、`p` のようにベースラインより下へ
伸びるディセンダーです。
[`examples/lowercase-i-p.tsharp`](../examples/lowercase-i-p.tsharp)
は矩形の実演輪郭（`i`: ステム y = 0〜1000＋点
y = 1250〜1550、`p`: ステム下端 y = −500＋ボウルと
カウンター）でその2つを示します。

```sh
python3 truesharp.py examples/lowercase-i-p.tsharp \
  --outline-json examples/outline-lowercase.json -o lowercase.ttf
```

- **x-height／ディセンダー用のセレクタはありません。**
  `XHeight`／`Descender` と書くと未知のセレクタで `TH004`
  です（実測）。x-height の上端は `Contour[i].Extremes.Top`、
  ディセンダーの下端は `Contour[i].Extremes.Bottom` で
  直接拘束してください。
- `CapHeight` は代用になりません。`H` を宣言していないと
  帯域中心はフォント全体の最上端（この例では `i` の点の
  上端1550）になるため、`p` への `CapHeight` は `TH004`、
  `i` への `CapHeight` はステムではなく点を拘束します
  （実測）。診断の `実測:` 行で中心とその由来を確認して
  ください。
- `i` では `VerticalPair.Leftmost`／`Rightmost` が使えません。
  ステムと点の x 範囲が同じで候補が一意に決まらず `TH067`
  です（実測）。分離輪郭は輪郭ごとに `Extremes` で両軸を
  拘束してください。点やカウンターを放置すると `TH002`
  です。
- `p` では意味的セレクタが働きます。
  `VerticalPair.Leftmost` はディセンダー付きステムを、
  `Baseline` は y = 0 のボウル下辺を捉えます。そこへ
  `Extremes.Bottom`／`.Top` を足してディセンダー下端と
  x-height 上端もグリッドへ合わせるのが例の形です。
- 読み戻し確認済み: `i` の外接矩形は (400, 0, 700, 1550)、
  `p` は (100, −500, 1200, 1000)、cmap は `U+0069 → i` と
  `U+0070 → p` を含み、`hhea` の ascent／descent は
  1550／−500 です。一方 `OS/2` の `sxHeight`／`sCapHeight`
  は0のままで、`i`／`p` からは導出されません。
  ラスタライザでの見え方は未検証です。

### 2.9 約物: グリフごとに違う軸アンカー `punctuation.tsharp`

約物には専用セレクタが無く、ベースラインとの位置関係で
合うアンカーが変わります。
[`examples/punctuation.tsharp`](../examples/punctuation.tsharp)
は実演輪郭（`period`: y = 0〜300 の四角、`comma`: 尾が
y = −300 まで下がる多角形、`hyphen`: y = 600〜800 の横棒）
でその3形を示します。

```sh
python3 truesharp.py examples/punctuation.tsharp \
  --outline-json examples/outline-punctuation.json \
  -o punctuation.ttf
```

- `period` は下辺がベースライン上にあるので
  `Baseline.AlignToGrid()` が使えます。
- `comma` は頭（y = 0〜300）と尾（y = −300 まで）で
  ベースラインを跨ぎますが、y = 0 に水平辺が無いため
  `Baseline` は帯域 0±20 に候補が無く `TH004` です
  （実測。最近辺は −300 と300）。跨いでいることと
  帯域内に辺があることは別です。尾の下端と頭の上端を
  `Contour[0].Extremes.Bottom`／`.Top` で拘束してください。
- `hyphen` はベースラインから離れて浮く横棒なので
  `Baseline` は `TH004`（実測。最近辺600）で、棒そのものを
  指す `HorizontalBar.Middle.AlignToGrid()` が合います。
  メンバーは `Middle` のみで、`HorizontalBar.Top` は
  `TH014` です（実測）。上端・下端そのものなら
  `Extremes.Top`／`.Bottom` です。
- 名前は AGL 名（`period`／`comma`／`hyphen`）で
  U+002E／U+002C／U+002D へバインドされます。字面の
  `"."` でも同じですが、両方宣言すると重複で `TH040`
  です（実測）。
- 送り幅は `metrics` で明示しています。省略すると
  `rsb` は `lsb` と同値に補完され、`comma` の送り幅は
  `period` と揃わず550になります（実測）。
- 読み戻し確認済み: `hmtx` は `period = (600, 150)`、
  `comma = (600, 100)`、`hyphen = (800, 100)`、cmap は
  U+0020／U+002C／U+002D／U+002E の4件です。`hhea` の
  ascent 1400 は約物ではなく自動 `.notdef` 由来です。
  ラスタライザでの見え方は未検証です。

### 2.10 数字: 等幅ライニング数字 `tabular-digits.tsharp`

数字は、インク幅が違っても送り幅を揃える等幅
（tabular）で使うことが多い字種です。
[`examples/tabular-digits.tsharp`](../examples/tabular-digits.tsharp)
は実演輪郭（`one`: x = 100〜900、`seven`: x = 100〜1100、
どちらも y = 0〜1400）でその形を示します。

```sh
python3 truesharp.py examples/tabular-digits.tsharp \
  --outline-json examples/outline-digits.json \
  -o tabular-digits.ttf
```

- 送り幅は `metrics` で両方とも1200に固定し、差は
  サイドベアリングで吸収します（`one` 100／300、
  `seven` 100／100）。省略すると補完規則で
  `one` 1000／`seven` 1200 になり桁が揃わず（実測）、
  食い違う値を明示しても警告は出ません（実測）。
  等幅の維持は作者側の責任です。
- `one` は垂直ステムに `VerticalPair.Leftmost` が使えます。
  `seven` の斜め画には専用セレクタが無く（`Diagonal` は
  `TH004`。実測）、垂直ステム対も無いため
  `VerticalPair.Leftmost` も `TH004` です。上辺の横棒も
  下辺が斜め画に切られていて `HorizontalBar.Middle` では
  抽出されません（`TH004`。実測）。`Contour[0].Extremes.Left`
  で拘束してください。
- 高さは `Baseline`＋`CapHeight` です（上端1400が帯域内。
  `H` 未宣言では帯域中心は `head.yMax`／自動 `.notdef` の
  ymax 1400）。ただし `OS/2` の `sCapHeight` は0のままで、
  数字からは導出されません（実測）。
- 名前は AGL 名 `one`／`seven` で U+0031／U+0037 へ
  バインドされます。字面 `"1"` との両宣言は重複で
  `TH040` です（実測）。
- 読み戻し確認済み: `hmtx` は `one = (1200, 100)`、
  `seven = (1200, 100)`、cmap は U+0020／U+0031／U+0037
  の3件です。ラスタライザでの見え方は未検証です。

### 2.11 全角かな: 送り幅＝UPEM と字面名 `fullwidth-kana.tsharp`

ラテン文字・数字・約物と違い、全角かなは送り幅が
`unitsPerEm` そのものになる字種です。
[`examples/fullwidth-kana.tsharp`](../examples/fullwidth-kana.tsharp)
は実演輪郭（`あ`: x = 200〜1850、y = 0〜1800 の十字型＋
分離した塊、`ー`: x = 200〜1850、y = 950〜1150 の横棒）で
その形を示します。

```sh
python3 truesharp.py examples/fullwidth-kana.tsharp \
  --outline-json examples/outline-kana.json \
  -o fullwidth-kana.ttf
```

- 送り幅は `metrics` で両方とも2048（＝UPEM）に固定し、
  インク幅1650を lsb 200／rsb 198 で内側に置きます。
  省略すると補完規則で両方とも2050になり em をはみ出し
  （実測）、1024を明示すると警告 `TH201` が出ます（実測）。
  全角の維持は作者側の責任です。
- 名前はソース・輪郭 JSON とも字面（`あ`／`ー`）で
  書いてください。cmap は U+3042／U+30FC へバインドされ、
  出力 post 名は `uni3042`／`uni30FC` になります。
  `uni3042` と宣言すると post 名は同じでも cmap に
  入りません（実測）。エスケープ書き `"\u{3042}"` は
  輪郭 JSON の字面キーと一致せず `TH071` で、エスケープ
  キーで合わせても post 名が文字列のまま残ります（実測）。
- `あ` の上端はキャップハイトではなく em ボックスの
  上端なので `Contour[0].Extremes.Top` で拘束します
  （`CapHeight` でも通りますが指す帯域が違います。実測）。
  分離した第2輪郭には輪郭ごとのアンカーが要り、省くと
  `TH002` です（実測）。`ー` は浮いているため
  `Baseline` は `TH004` で（実測）、`HorizontalBar.Middle`
  を使います。
- 読み戻し確認済み: `hmtx` は `uni3042 = (2048, 200)`、
  `uni30FC = (2048, 200)`、cmap は U+0020／U+3042／
  U+30FC の3件です。ラスタライザでの見え方と縦書きは
  未検証です。

### 2.12 結合記号: 送り幅0と原点左のインク `combining-marks.tsharp`

第2.6節の `acute` は幅を持つ spacing アクセント
（U+00B4）でした。直前の基底文字に重なる結合記号は
書き方が違います。
[`examples/combining-marks.tsharp`](../examples/combining-marks.tsharp)
は実演輪郭（`acutecomb`／`gravecomb` とも
x = −700〜−100、y = 1250〜1550）でその形を示します。

```sh
python3 truesharp.py examples/combining-marks.tsharp \
  --outline-json examples/outline-marks.json \
  -o combining-marks.ttf
```

- 結合の仕組みは2点だけです。`metrics` で送り幅を0に
  固定してペンを進めず、インクを原点の左（負の x）、
  基底文字の上に描きます。省略すると警告なしで送り幅
  600（インク幅）になり spacing 化し（実測）、インクを
  正の x に描いても警告なしで通って後続に重なります
  （実測）。どちらも作者側の責任です。
- 負の lsb は通常警告 `TH201` ですが、明示した
  `advance = 0` で `rsb` が省略または幾何 rsb
  （−xMax、この例では100）と一致する場合だけ、ゼロ幅
  結合記号として警告が出ません。`advance = 0` だけでも
  `hmtx` は (0, −700) になります（実測）。`rsb` の誤り
  （300）や正の送り幅（512）では `TH201`＋`TH202` が
  出ますが生成はされます（実測）。
- 名前は AGL の結合名 `acutecomb`／`gravecomb` で
  U+0301／U+0300 へバインドされます。`acute` と名付けると
  送り幅0でも spacing の U+00B4 になります（実測）。
  字面の結合文字との両宣言は重複で `TH040` です（実測）。
- 記号は浮いているため `Baseline` は `TH004`、斜めの
  平行四辺形には `VerticalPair.Leftmost`／
  `HorizontalBar.Middle` も無く `TH004` です（実測）。
  `Contour[0].Extremes` で極値を拘束してください。
- 読み戻し確認済み: `hmtx` は両方とも (0, −700)、cmap は
  U+0020／U+0300／U+0301 の3件、出力に GPOS／GDEF は無く
  マーク付着の位置決めは生成されません。基底文字＋
  結合記号のシェーピングとラスタライザでの見え方は
  未検証です。

### 2.13 空白類: インクの無いグリフと送り幅 `whitespace.tsharp`

空白グリフは輪郭が無く、送り幅だけが仕事です。
[`examples/whitespace.tsharp`](../examples/whitespace.tsharp)
は `space`／NBSP（U+00A0）／en space（U+2002）／
em space（U+2003）／figure space（U+2007）／
punctuation space（U+2008）／thin space（U+2009）／
zero width space（U+200B）を、全件 `"contours": []` の
輪郭（[`examples/outline-whitespace.json`](../examples/outline-whitespace.json)）と
明示 `metrics` で宣言します。送り幅は慣用値（実演値）
で 512／512／1024／2048／1200／600／410／0 です
（figure は第2.10節の等幅数字、punctuation は第2.9節の
`period` と同じ値）。

```sh
python3 truesharp.py examples/whitespace.tsharp \
  --outline-json examples/outline-whitespace.json \
  -o whitespace.ttf
```

- 慣用値は強制されません。em space を512や4096に
  しても警告なしで通ります（実測）。逆に `metrics` を
  省略すると、`space`／NBSP の512と ZWSP の0だけが
  残り、en／figure／punctuation／thin は全て汎用既定
  2048になります（実測）。字幅は明示してください。
- 名前に注意してください。`nbspace`／`emspace`／
  `uni00A0` は警告なしで生成されても cmap へ入りません
  （実測）。エスケープ書き `"\u{00A0}"` をソースと輪郭
  JSON のキーの両方に書けばバインドされますが、post 名
  はその文字列のまま残ります（実測）。字面の空白文字も
  バインドされますがソース上で見えないため、エスケープ
  書きが無難です。字面とエスケープの両宣言は `TH050`、
  `nbspace` との併存は警告なしで通りエスケープ側だけが
  バインドされます（実測）。
- 空白グリフに拘束・計算は書けません（`Baseline` は
  `TH004`、`compute` は `TH069`。実測）。輪郭入力なしの
  空本体は空白ではなく `TH002`、輪郭項目の欠落は
  `TH071` です（実測）。
- 読み戻し確認済み: 全グリフ輪郭数0・空の `glyf`
  レコード、cmap は8コードポイント、`hmtx` は上記の
  送り幅で `lsb` は全て0、`head`／`hhea` の垂直値は
  自動 `.notdef` 由来です。改行可否・両端揃え・
  シェーピングとラスタライザでの見え方は未検証です。

### 2.14 追加面グリフ: cmap Format 12 だけが持つ `astral-plane.tsharp`

U+FFFF を超える追加面のコードポイントも、宣言の書き方は
BMP と同じです。[`examples/astral-plane.tsharp`](../examples/astral-plane.tsharp)
は `𠀀`（U+20000、CJK 統合漢字拡張B、全角の送り幅
2048）と `𝄞`（U+1D11E、ト音記号、送り幅1400、
y = −250〜1850）を、字面の名前と輪郭
（[`examples/outline-astral.json`](../examples/outline-astral.json)）で
宣言します。

```sh
python3 truesharp.py examples/astral-plane.tsharp \
  --outline-json examples/outline-astral.json \
  -o astral-plane.ttf
```

- 違うのは cmap の分担だけです。Format 4 は U+FFFF 超を
  表せないため U+0020 → `space` だけを持ち、
  U+1D11E／U+20000 は Format 12（platform 3、
  encoding 10）にだけ入ります（読み戻し実測）。
  Format 4 しか読まない環境では追加面グリフが
  見えません。`OS/2` の `ulUnicodeRange` は
  0x00000001／0x02000000／0／0で、汎用の Non-Plane 0
  ビット（57）のみが立ち、CJK 拡張B（59）や
  Musical Symbols（88）の個別ビットは立ちません
  （実測）。
- 名前は字面で書いてください。出力 post 名は
  `u20000`／`u1D11E` になります。宣言名を
  `u20000`／`u1D11E` や `uni20000`／`uni1D11E` に
  すると、警告なしで生成されても cmap に入らず
  `ulUnicodeRange2` も0です（実測）。エスケープ書き
  `"\u{20000}"` はバインドされますが、輪郭 JSON の
  キーも同じエスケープ書きでないと `TH071` で、
  post 名は文字列のまま残ります。字面とエスケープの
  両宣言は `TH050` です（実測）。エスケープは
  スカラ値で、サロゲート `"\u{D83D}"` と範囲外
  `"\u{110000}"` は `TH001`、上限 `"\u{10FFFF}"` は
  Format 12 へバインドされます（実測）。
- 送り幅は明示してください。省略すると警告なしで
  2050／1350になります（実測）。`𝄞` のように
  ベースラインを横切っても帯域内に水平辺が無い
  字形では `Baseline` は `TH004` なので、
  `Contour[0].Extremes.Bottom`／`.Top` を使って
  ください（実測）。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'u20000', 'u1D11E', 'space']`、`hmtx` は
  (2048, 200)／(1400, 250)／(512, 0)、`head` 矩形
  (100, −250, 1850, 1850)、`hhea` ascent／descent
  1850／−250、出力に GSUB／GPOS／GDEF／COLR／CPAL は
  無く単色輪郭です。実シェーパでのフォールバックと
  ラスタライザでの見え方は未検証です。

### 2.15 矢印: AGL 名で入る4方向 `arrows.tsharp`

矢印は AGL 名のまま宣言できます。
[`examples/arrows.tsharp`](../examples/arrows.tsharp)
は `arrowleft`（← U+2190）／`arrowright`（→ U+2192）／
`arrowup`（↑ U+2191）／`arrowdown`（↓ U+2193）を、
輪郭（[`examples/outline-arrows.json`](../examples/outline-arrows.json)）
と共通の送り幅1800で宣言します。水平対はインク
x = 200〜1600、y = 350〜1250、垂直対は
x = 350〜1450、y = 100〜1500 です。

```sh
python3 truesharp.py examples/arrows.tsharp \
  --outline-json examples/outline-arrows.json \
  -o arrows.ttf
```

- cmap Format 4／12 の両方が U+0020 と
  U+2190〜U+2193 を持ちます（読み戻し実測）。字面の
  文字でもバインドされ post 名は `uni2190` 等に
  なりますが、字面と AGL 名の両宣言は重複マッピング
  で `TH040` です（実測）。`uni2190`／`leftarrow`／
  `rightarrow`／`arrow-left` は警告なしで生成されても
  cmap に入らず、`uni2190` は `arrowleft` の隣で
  死にグリフとして共存します（実測）。斜め矢印の
  名前 `arrowne` 等も入らないため、斜め・二重矢印は
  字面で書いてください（`arrowboth`／`arrowupdn`／
  `arrowdblleft` は名前で入ります。いずれも実測）。
  `OS/2` の `ulUnicodeRange` は 0x00000001／0／0／0で
  矢印ブロックのビットは立ちません（実測）。
- 共通送り幅も向きも強制されません。`arrowright` の
  送り幅4096は `TH202`、1200は `TH201`＋`TH202` で
  どちらも生成され、左右の輪郭の入れ替えは警告なし
  で通ります（実測）。`metrics` を全て省略しても
  1800×4／512 になりますが、対称ベアリングの偶然で、
  インクを100 funits ずらすと既定は2000になります
  （実測）。
- アンカーは軸に合わせてください。水平対では
  `Baseline`／`CapHeight`／`VerticalPair` が `TH004`
  で軸は `HorizontalBar.Middle`、垂直対では
  `HorizontalBar`／`Baseline`／`CapHeight` が `TH004`
  で軸は `VerticalPair.Leftmost` です（実測）。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'arrowleft', 'arrowright', 'arrowup', 'arrowdown', 'space']`、
  `hmtx` は (1800, 200)／(1800, 200)／(1800, 350)／
  (1800, 350)／(512, 0)、命令長は各29バイト、`head`
  矩形 (100, 0, 1600, 1500)、`hhea` ascent／descent
  1500／0、出力に GSUB／GPOS／GDEF／COLR／CPAL は
  ありません。実シェーパでのフォールバック・RTL
  文脈での鏡像化とラスタライザでの見え方は未検証です。

### 2.16 ギリシャ文字: 名前がブロック外へ入る3つ `greek-letters.tsharp`

ギリシャ文字は名前で宣言できますが、3つだけ行き先が
違います。[`examples/greek-letters.tsharp`](../examples/greek-letters.tsharp)
は `Alpha`／`Delta`／`Omega`／`alpha`／`omega`／`mu`／
`sigma`／`sigma1` を輪郭
（[`examples/outline-greek.json`](../examples/outline-greek.json)）
と送り幅（`Alpha` 1700、`Delta`／`Omega` 1600、
`alpha` 1200、`omega` 1400、`mu`／`sigma`／`sigma1`
1300、`space` 512）で宣言します。大文字はインク
y = 0〜1400、小文字は y = 0〜1000、`mu`／`sigma1` は
y = -400 まで下がります。

```sh
python3 truesharp.py examples/greek-letters.tsharp \
  --outline-json examples/outline-greek.json \
  -o greek.ttf
```

- `Alpha`（U+0391）／`alpha`（U+03B1）／`omega`
  （U+03C9）／`sigma`（U+03C3）／`sigma1`（U+03C2）は
  ギリシャブロックへ入りますが、`Delta` は U+2206、
  `Omega` は U+2126、`mu` は U+00B5 で、この例の cmap
  （Format 4／12 とも9件、読み戻し実測）に U+0394／
  U+03A9／U+03BC はありません。字面の Δ／Ω／μ は
  その欠けた側へ `uni0394`／`uni03A9`／`uni03BC` で
  入り、名前側と共存できます（警告なしで6グリフ。
  実測）。名前と字面が一致する Α＋`Alpha` や
  ς＋`sigma1` の両宣言は `TH040` です（実測）。
  `ohm`／`micro`／`finalsigma`／`uni03A9` 等は
  cmap に入らない死にグリフです（実測）。
- `OS/2` の `ulUnicodeRange` 0x00000003／0／0／0 と
  `ulCodePageRange` 1／0 はギリシャ文字由来では
  ありません。`alpha`／`omega`／`sigma` だけでは
  どちらも0で、0x1 ビットは `space`、0x2 ビットと
  コードページ1は `mu` 単独で立ちます（実測）。
- `metrics` を全て省略しても生成されますが、非対称な
  `Alpha`（lsb／rsb 200／300）だけ送り幅が1700から
  1600へ落ちます（実測）。`Alpha` の送り幅4096は
  `TH202`、1200は `TH201`＋`TH202` で生成はされます
  （実測）。
- アンカーは形で選びます。平らな上端の `Alpha`／
  `Omega` は `CapHeight`、点の頂点しかない `Delta` と
  上端 y = 1000 の `alpha` では `CapHeight` が
  `TH004` で `Contour[0].Extremes.Top` を使います。
  `XHeight`／`Descender` セレクタはありません
  （`TH004`）。`mu` は `Baseline`＋`Extremes.Bottom`、
  y = 0 に水平辺の無い `sigma1` では `Baseline` が
  `TH004` です（いずれも実測）。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'Alpha', 'Delta', 'Omega', 'alpha', 'omega', 'mu', 'sigma', 'sigma1', 'space']`、
  `hmtx` は (1700, 200)／(1600, 200)／(1600, 200)／
  (1200, 200)／(1400, 200)／(1300, 200)／(1300, 200)／
  (1300, 200)／(512, 0)、命令長は `Alpha` 34／
  `Delta` 28／`Omega` 34／`alpha` 20／`omega` 24／
  `mu` 24／`sigma` 20／`sigma1` 14バイト、`head`
  矩形 (100, -400, 1400, 1400)、`hhea`
  ascent／descent 1400／-400、出力に GSUB／GPOS／
  GDEF／COLR／CPAL はありません。実シェーパでの
  ギリシャ本文・語末シグマ・U+2126／U+00B5 の正規化・
  フォールバックとラスタライザでの見え方は未検証です。

### 2.17 数学演算子: `minus` は U+002D でない `math-operators.tsharp`

数学演算子は名前で宣言できますが、`minus` だけ行き先が
違います。[`examples/math-operators.tsharp`](../examples/math-operators.tsharp)
は `plus`／`minus`／`multiply`／`divide`／`equal`／
`less`／`greater`／`plusminus` を輪郭
（[`examples/outline-math.json`](../examples/outline-math.json)）
と送り幅（全演算子1400、`plusminus` だけ1500、
`space` 512）で宣言します。インクは数学軸の周りに
浮いており（`plus` y = 100〜1100、`minus`
y = 500〜700、`multiply`／`less`／`greater`
y = 250〜950、`divide` y = 150〜1050、`equal`
y = 350〜850、`plusminus` y = 200〜1100）、
ベースラインに乗るものはありません。

```sh
python3 truesharp.py examples/math-operators.tsharp \
  --outline-json examples/outline-math.json \
  -o math.ttf
```

- `plus`（U+002B）／`equal`（U+003D）／`less`
  （U+003C）／`greater`（U+003E）は ASCII、
  `multiply`（U+00D7）／`divide`（U+00F7）／
  `plusminus`（U+00B1）は Latin-1 へ入りますが、
  `minus` は U+2212（MINUS SIGN）で、この例の cmap
  （Format 4／12 とも9件、読み戻し実測）に U+002D は
  ありません。字面の `-` は U+002D へ post 名 `-` で
  入り、`minus` と共存できます（警告なし。実測）。
  名前と字面が一致する `+`＋`plus`、−＋`minus`、
  ×＋`multiply`、±＋`plusminus`、`=`＋`equal` の
  両宣言は `TH040` です（実測）。`minusplus`／
  `hyphenminus`／`times`／`division`／`uni2212` 等は
  cmap に入らない死にグリフです（実測）。
- `OS/2` の `ulUnicodeRange` 0x00000003／0／0／0 と
  `ulCodePageRange` 0x20000001／0 に `minus` は
  寄与しません。`minus` 単独ではどちらも0で、0x1
  ビットとコードページ全体は `plus` 単独、0x2 ビット
  とコードページ1は `multiply` 単独で立ちます
  （実測）。
- `metrics` を全て省略しても生成されますが、非対称な
  `plusminus`（lsb／rsb 200／300）だけ送り幅が1500
  から1400へ落ちます（実測）。`plusminus` の送り幅
  4096は `TH202`、1100は `TH201`＋`TH202` で生成は
  されます（実測）。
- アンカーは形で選びます。y = 0 に水平辺が無いため
  `Baseline` は `plus` でも `minus` でも `TH004`、
  `plus` では `CapHeight` も `TH004` です（実測）。
  浮いたインクは `Extremes` と、水平バーが1本だけの
  `plus`／`minus`／`divide` では `HorizontalBar.Middle`
  で拘束します。バーが2本の `equal` では曖昧で
  `TH067`、バーが無い `multiply`／`less` では
  `TH004` です（実測）。多輪郭グリフは輪郭ごとに
  アンカーします。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'plus', 'minus', 'multiply', 'divide', 'equal', 'less', 'greater', 'plusminus', 'space']`、
  `hmtx` は (1400, 200)／(1400, 200)／(1400, 300)／
  (1400, 200)／(1400, 200)／(1400, 300)／(1400, 300)／
  (1500, 200)／(512, 0)、命令長は `plus` 37／
  `minus` 29／`multiply` 14／`divide` 41／`equal`
  18／`less` 14／`greater` 14／`plusminus` 22バイト、
  `head` 矩形 (100, 0, 1200, 1400)、`hhea`
  ascent／descent 1400／0、出力に GSUB／GPOS／GDEF／
  COLR／CPAL はありません。実シェーパでの
  ハイフンマイナスの置換・演算子の間隔・フォールバックと
  ラスタライザでの見え方は未検証です。

### 2.18 括弧類: 背の高いインクと形で変わるセレクタ `brackets.tsharp`

括弧は名前で宣言できますが、アンカーは形ごとに違います。
[`examples/brackets.tsharp`](../examples/brackets.tsharp)
は `parenleft`／`parenright`／`bracketleft`／
`bracketright`／`braceleft`／`braceright` を輪郭
（[`examples/outline-brackets.json`](../examples/outline-brackets.json)）
と送り幅
（全括弧900、`braceright` だけ1000、`space` 512）で宣言
します。インクは全て y = −300〜1700 と背が高く、
ベースラインの下と自動 `.notdef` の上端1400の上へ
はみ出します。右側は左側の鏡像です。

```sh
python3 truesharp.py examples/brackets.tsharp \
  --outline-json examples/outline-brackets.json \
  -o brackets.ttf
```

- 6名は ASCII の U+0028／U+0029／U+005B／U+005D／U+007B／
  U+007D へ入ります（cmap は Format 4／12 とも7件、読み戻し
  実測）。字面の `(`／`[`／`{` との両宣言は `TH040` です
  （実測）。`parenLeft`／`leftparen`／`squarebracketleft`／
  `curlybracketleft`／`uni0028` 等や、大型括弧の部品名
  `parenlefttp`／`braceleftmid`／`braceex` 等は cmap に
  入らない死にグリフです（実測）。
- 他の括弧系の名前は行き先を確認してください。
  `angleleft`／`angleright` は U+27E8／U+27E9 ではなく
  U+2329／U+232A へ入り、字面の ⟨ は U+27E8（post 名
  `uni27E8`）で共存できます（実測）。`guilsinglleft`／
  `guilsinglright` は U+2039／U+203A、`guillemotleft`／
  `guillemotright` は U+00AB／U+00BB です（実測）。CJK の
  `cornerbracketleft` 等は入らず、字面の 「 は U+300C
  （post 名 `uni300C`）、字面の全角 （ は U+FF08
  （post 名 `uniFF08`）で入ります（実測）。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0x20000001／0 は `parenleft` 単独でも
  同じ組で、`space` 単独ではコードページ0です（実測）。
- `metrics` を全て省略しても生成されますが、非対称な
  `braceright`（lsb／rsb 200／300）だけ送り幅が1000から
  900へ落ちます（実測）。省略で波括弧の対が揃うのは宣言を
  捨てた結果です。`braceright` の送り幅4096は `TH202`、
  650は `TH201`＋`TH202` で生成はされます（実測）。
- アンカーは形で選びます。y = 0 に水平辺が無いため
  `Baseline` は3形とも `TH004` です（実測）。
  `CapHeight` の帯域は `H` が無い状態では `head.yMax`
  （この例では括弧が押し上げた1700）に追随し、上端が水平辺の
  `bracketleft`／`braceleft` は受け付けますが、斜めの先端の
  `parenleft` は `TH004` です（実測）。それでも
  `sCapHeight` は0のままです。`HorizontalBar.Middle` は
  3形とも `TH004` で角括弧のセリフは水平バーになりません。
  `VerticalPair.Leftmost` は3形とも使えます（実測）。例では
  全括弧を `Extremes` の Left／Bottom／Top で拘束して対の
  扱いを揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'parenleft', 'parenright', 'bracketleft', 'bracketright', 'braceleft', 'braceright', 'space']`、
  `hmtx` は (900, 250)／(900, 250)／(900, 250)／(900, 250)／
  (900, 200)／(1000, 200)／(512, 0)、命令長は全括弧
  14バイト、`head` 矩形 (100, −300, 924, 1700)、`hhea`
  ascent／descent 1700／−300、`advanceWidthMax` 1024
  （`.notdef` 由来）、出力に GSUB／GPOS／GDEF／COLR／CPAL は
  ありません。実シェーパでの括弧の対応付け・右から左への横書きでの
  鏡像・行高による切り取り・フォールバックと、ラスタライザ
  での見え方は未検証です。

### 2.19 通貨記号: `pound`／`euro` は入らない `currency-symbols.tsharp`

通貨記号は名前選びが罠です。
[`examples/currency-symbols.tsharp`](../examples/currency-symbols.tsharp)
は `dollar`／`cent`／`sterling`／`currency`／`yen`／
`Euro` を輪郭
（[`examples/outline-currency.json`](../examples/outline-currency.json)）
と送り幅（`Euro` 1250、他1100、`space` 512）で宣言
します。`dollar`／`cent` の縦棒は y = −100〜1500 と
本体の上下へはみ出し、`currency` は y = 200〜1200 に
浮いています。

```sh
python3 truesharp.py examples/currency-symbols.tsharp \
  --outline-json examples/outline-currency.json \
  -o currency-symbols.ttf
```

- 6名は U+0024／U+00A2／U+00A3／U+00A4／U+00A5／
  U+20AC へ入ります（cmap は Format 4／12 とも7件、
  読み戻し実測）。字面の `$`／`£`／`€`／`¥` との両宣言は
  `TH040` です（実測）。直感的な `pound` と `euro` は
  cmap に入らない死にグリフで `sterling`／`Euro` と
  共存します（実測）。正解は `sterling` と大文字始まりの
  `Euro` です。`Dollar`／`uni20AC` や接尾辞付きの名前も
  入りません。
- 他の通貨名も確認してください。`*Sign` 形
  （`dollarSign`／`euroSign` 等8件）と `won`／`rupee`／
  `ruble`／`bitcoin`／`peso`／`IndianRupee` は入らず、
  `florin` U+0192／`franc` U+20A3／`lira` U+20A4／
  `peseta` U+20A7／`dong` U+20AB は入って `shekel` は
  入りません（実測）。字面は常に入り、`$`／`¢`／`£`／
  `¤`／`¥` は字面が post 名になる一方 `€` は
  `uni20AC` になります。全角字面と新しい通貨字面
  （`₩`／`₹`／`₽`／`₿` 等）も `uniFFxx`／`uni20xx` の
  post 名で入ります（実測）。
- `OS/2` の `ulUnicodeRange` 0x00000003／0／0／0 と
  `ulCodePageRange` 0x20000001／0 について、分離実測では
  `dollar` 単独で 0x1 とコードページ全体、`cent` 単独で
  0x2 とコードページ 0x1、`Euro` 単独ではどちらも0です
  （実測）。
- `metrics` を全て省略しても生成されますが、非対称な
  `Euro`（lsb／rsb 150／300）だけ送り幅が1250から
  1100へ落ちます（実測）。`Euro` の送り幅4096は
  `TH202`、650は `TH201`＋`TH202` で生成はされます
  （実測）。
- アンカーは形で選びます。`Baseline` は縦棒が
  y = −100 まで伸びる `dollar`／`cent` でも受け付けられ
  （本体の下辺が y = 0）、`sterling`／`yen`／`Euro` と
  合わせて5種で `Contour[0].Extremes.Bottom` の代わりに
  使えます。浮いた `currency` は `TH004` です（実測）。
  `CapHeight` は縦棒上端1500が `head.yMax` の
  `dollar`／`cent` だけ可で、上端1400／1200 の他は
  `TH004` です。それでも `sCapHeight` は0のままです。
  `HorizontalBar.Middle` は `sterling`（横棒1本）と
  `yen`（横棒2本）で可、`dollar`／`Euro` は候補が
  一意でなく `TH067`、`currency` は `TH004` です
  （実測）。横棒2本でも `yen` と `Euro` で違います。
  例では全グリフを `Extremes` の Left／Bottom／Top で
  拘束して扱いを揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'dollar', 'cent', 'sterling', 'currency', 'yen', 'Euro', 'space']`、
  `hmtx` は (1100, 250)／(1100, 300)／(1100, 200)／
  (1100, 200)／(1100, 200)／(1250, 150)／(512, 0)、
  命令長は `dollar`／`cent`／`currency` 26バイト・他
  14バイト、`head` 矩形 (100, −100, 950, 1500)、
  `hhea` ascent／descent 1500／−100、
  `advanceWidthMax` 1250（`Euro` 由来）、出力に
  GSUB／GPOS／GDEF／COLR／CPAL はありません。
  実シェーパでの金額表記・右から左への横書きでの配置・
  フォールバックと、ラスタライザでの見え方は未検証です。

### 2.20 キリル文字: ASCII 名は入らず字面だけ `cyrillic-letters.tsharp`

キリル文字は名前選びがギリシャ文字や通貨記号と逆向きの
罠です。
[`examples/cyrillic-letters.tsharp`](../examples/cyrillic-letters.tsharp)
は字面の `А`／`Б`／`В`／`Г`／`Д`／`Ё`／`Ж` を輪郭
（[`examples/outline-cyrillic.json`](../examples/outline-cyrillic.json)）と
送り幅（`Б` 1150、他1100／1050、`space` 512）で宣言
します。`Д` の脚は y = −200 まで届き、`Ё` の点は
y = 1550〜1750 に分離しています。

```sh
python3 truesharp.py examples/cyrillic-letters.tsharp \
  --outline-json examples/outline-cyrillic.json \
  -o cyrillic-letters.ttf
```

- 入る ASCII 名はありません（実測）。`Acy`／`Becy` 等の
  AGL 形、`A-cy` 等のハイフン形、旧 `afii10017`〜
  `afii10023`、`uni0410`／`u0410`／`cyrA` は全て cmap に
  入らない死にグリフです。字面の7文字は U+0410／U+0411／
  U+0412／U+0413／U+0414／U+0401／U+0416 へ入り
  （cmap は Format 4／12 とも8件、読み戻し実測）、post 名は
  `uni0410` 等になります。`glyph("uni0410")` と字面 `А`
  の両宣言は post 名衝突で `TH050`、死に名前 `Acy` は
  `А` と共存します（実測）。
- 同形字は別グリフです。ラテン `A B C E H K M O P T X` と
  キリル `А В С Е Н К М О Р Т Х` の11組、ラテン
  `a c e o p x y` とキリル `а с е о р х у` の7組は警告なしで
  共存し、それぞれ自分のコードポイントへ入ります
  （実測）。混入してもビルドは警告しません。同じ字面の
  二重宣言は `TH050` です。
- ブロックの残りも字面で入ります。ロシア語大文字全て、
  ウクライナ語・セルビア語・マケドニア語の文字、改革前
  文字（`Ѣ`／`Ѳ`／`Ѵ` 等）、キリル結合記号
  U+0483〜U+0489 は `uni04xx` の post 名で入ります
  （実測）。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測ではキリル
  `А` 単独でどちらも0、`space` 単独で範囲ビット 0x1、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001 です
  （実測）。範囲ビットは `space` 由来です。
- `metrics` を全て省略しても生成されますが、非対称な
  `Б`（lsb／rsb 200／250）だけ送り幅が1150から1100へ
  落ちます（実測）。`Б` の送り幅4096は `TH202`、650は
  `TH201`＋`TH202` で生成はされます（実測）。
- アンカーは形で選びます。`Baseline` は脚が y = −200 まで
  届く `Д` を含む7種全てで受け付けられ、7種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます
  （実測）。`CapHeight` は点の上端1750が `head.yMax` の
  `Ё` だけ可ですが、アンカーは本体（上端1400）でなく
  分音符の点で、`Contour[0].Extremes.Top` の代替可です。
  頂点1450の `А` と上端1400の他は `TH004` で、
  `sCapHeight` は0のままです。`XHeight`／`Descender` は
  7種全て `TH004` です。`HorizontalBar.Middle` は
  `Б`／`Ё`／`Ж` で可、`А` は `TH004`、`В`／`Г`／`Д` は
  `TH068`、`VerticalPair.Leftmost` は `Г`／`Д`／`Ж` で
  可、`А` は `TH004`、`Б`／`В`／`Ё` は `TH067` です
  （実測）。例では全輪郭を `Extremes` の
  Left／Bottom／Top で拘束して扱いを揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'uni0410', 'uni0411', 'uni0412', 'uni0413', 'uni0414', 'uni0401', 'uni0416', 'space']`、
  `hmtx` は (1100, 150)／(1150, 200)／(1050, 200)／
  (1100, 200)／(1100, 100)／(1050, 200)／(1100, 100)／
  (512, 0)、命令長はグリフ順に26／26／38／14／26／38／
  14バイト、`head` 矩形 (100, −200, 1000, 1750)、
  `hhea` ascent／descent 1750／−200、
  `advanceWidthMax` 1150（`Б` 由来）、出力に
  GSUB／GPOS／GDEF／COLR／CPAL はありません。
  実シェーパでのロシア語・ウクライナ語の組版・
  フォールバック・同形字の扱いと、ラスタライザでの
  見え方は未検証です。

### 2.21 ヘブライ文字: 語末形は別コードポイント `hebrew-letters.tsharp`

ヘブライ文字は語末形と名前選びが罠です。
[`examples/hebrew-letters.tsharp`](../examples/hebrew-letters.tsharp)
は字面の `א`／`ב`／`ה`／`ל`／`מ`／`ם`／`ן` を輪郭
（[`examples/outline-hebrew.json`](../examples/outline-hebrew.json)）と
送り幅（`ב` 1150、他1100、`space` 512）で宣言します。
`ל` は y = 1750 まで届き、`ן` の縦棒は y = −650 まで
下ります。

```sh
python3 truesharp.py examples/hebrew-letters.tsharp \
  --outline-json examples/outline-hebrew.json \
  -o hebrew-letters.ttf
```

- 語末形は別グリフです。`מ`（U+05DE）と `ם`（U+05DD）は
  それぞれ自分のコードポイントへ入り、他の対 `כ`／`ך`、
  `נ`／`ן`、`פ`／`ף`、`צ`／`ץ` も同様です（実測）。
  出力に GSUB はないため、どちらが出るかはテキスト中の
  コードポイントで決まります。
- 入る転写名はありません（実測）。`alef`／`bet` 等の
  転写名、`mem-final` 等の語末形名、`uni05D0`／`u05D0`
  は全て cmap に入らない死にグリフです。字面の7文字は
  U+05D0／U+05D1／U+05D4／U+05DC／U+05DE／U+05DD／U+05DF
  へ入り（cmap は Format 4／12 とも8件、読み戻し実測）、
  post 名は `uni05D0` 等になります。`glyph("uni05D0")`
  と字面 `א` の両宣言は post 名衝突で `TH050`、死に名前
  `alef` は `א` と共存します（実測）。近い綴りでは
  `aleph` がアレフ記号 ℵ（U+2135）へ、`tau` がギリシャ
  小文字 τ（U+03C4）へ入ります（実測）。
- ブロックの残りも字面で入ります。語末形を含む全27文字、
  ニクード U+05B0〜U+05BD、約物（`־`／`׃`／`׳` 等）、
  表示形 U+FB20〜U+FB4F の標本44件は `uni05xx`／
  `uniFBxx` の post 名で入ります（実測）。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測ではヘブライ
  `א` 単独でどちらも0、`space` 単独で範囲ビット 0x1、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001 です
  （実測）。範囲ビットは `space` 由来です。
- `metrics` を全て省略しても生成されますが、非対称な
  `ב`（lsb／rsb 200／250）だけ送り幅が1150から1100へ
  落ちます（実測）。`ב` の送り幅4096は `TH202`、650は
  `TH201`＋`TH202` で生成はされます（実測）。
- アンカーは形で選びます。`Baseline` は `א`／`ב`／`ה`／
  `ל`／`מ`／`ם` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます）、
  y = 0 に辺を持たず −650 まで通過する `ן` では `TH004`
  です（実測）。`CapHeight` は上端1750が `head.yMax` の
  `ל` だけ可で、`Contour[0].Extremes.Top` の代替可です。
  上端1400の他は `TH004` で、`sCapHeight` は0のままです。
  `XHeight`／`Descender` は7種全て `TH004` です
  （`Descender` は −650 の `ן` でも）。`HorizontalBar.Middle`
  は7種とも不可で、`א`／`ב`／`ל` は `TH004`、`ה`／`מ`／
  `ם`／`ן` は `TH068`、`VerticalPair.Leftmost` は `א`
  以外で可（`א` は `TH004`）ですが、`ה` では
  `Contour[0].Extremes.Left` の代替にすると左脚が
  未拘束（`TH002`）になります（実測）。例では全輪郭を
  `Extremes` の Left／Bottom／Top で拘束して扱いを
  揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'uni05D0', 'uni05D1', 'uni05D4', 'uni05DC', 'uni05DE', 'uni05DD', 'uni05DF', 'space']`、
  `hmtx` は (1100, 100)／(1150, 200)／(1100, 150)／
  (1100, 300)／(1100, 150)／(1100, 200)／(1100, 350)／
  (512, 0)、命令長はグリフ順に14／14／26／14／26／26／
  14バイト、`head` 矩形 (100, −650, 1000, 1750)、
  `hhea` ascent／descent 1750／−650、
  `advanceWidthMax` 1150（`ב` 由来）、出力に
  GSUB／GPOS／GDEF／COLR／CPAL はありません。
  実シェーパでの右横書きの組版・語末形の選択・ニクードの
  配置・フォールバックと、ラスタライザでの見え方は
  未検証です。

### 2.22 アラビア文字: 結合形は選ばれない `arabic-letters.tsharp`

アラビア文字は結合形と名前選びが罠です。
[`examples/arabic-letters.tsharp`](../examples/arabic-letters.tsharp)
は字面の `ا`／`ب`／`س`／`ع`／`ل`／`م`／`ه` を輪郭
（[`examples/outline-arabic.json`](../examples/outline-arabic.json)）と
送り幅（`ل` 1150、他1100、`space` 512）で宣言します。
`ا` は y = 1750 まで届き、`ب` の点は y = −450〜−250、
`ع` の下鉢と `م` の縦棒は y = −650 まで下ります。

```sh
python3 truesharp.py examples/arabic-letters.tsharp \
  --outline-json examples/outline-arabic.json \
  -o arabic-letters.ttf
```

- 結合形は別グリフではありません。7文字は U+0627／
  U+0628／U+0633／U+0639／U+0644／U+0645／U+0647 へ
  入るだけで、出力に GSUB はないため語頭・語中・語末形の
  選択はこのフォントでは行われません（実測）。表示形は
  別コードポイントで、7文字の独立形・語末形・語頭形・
  語中形とラーム・アリフ合字形 U+FEFB／U+FEFC の28件は
  字面で宣言すれば `uniFExx` で入ります（実測）が、通常の
  文字へ畳み込まれません。2文字名 `لا` も入らず post 名
  `_0644_0627` で `ل`／`ا` と共存します（実測）。
- 入る転写名はありません（実測）。`alef`／`beh` 等の
  転写名、`beh-ar` 等の `-ar` 形、`beh.init`／
  `beh.medi`／`beh.fina`／`beh.isol` 等の結合形名、
  `lam-alef`／`lam_alef`、`uni0627`／`u0627` は全て cmap
  に入らない死にグリフです。字面の7文字は上記の
  コードポイントへ入り（cmap は Format 4／12 とも8件、
  読み戻し実測）、post 名は `uni0627` 等になります。
  `glyph("uni0627")` と字面 `ا` の両宣言は post 名衝突で
  `TH050`、死に名前 `beh` は `ب` と共存します（実測）。
  接尾辞付き字面 `ب.init`／`ب.medi`／`ا.fina` も入らず
  `_0628.init` 等になります（実測）。
- ブロックの残りも字面で入ります。U+0621〜U+064A の
  42件（タトウィール U+0640 を含む）、ハラカート
  U+064B〜U+0652、数字2系統 U+0660〜U+0669／
  U+06F0〜U+06F9、約物・記号、ペルシア語・ウルドゥー語の
  拡張文字（`پ`／`چ`／`گ` 等）は `uni06xx`／`uniFDxx`
  の post 名で入ります（実測）。結合制御 U+200C／U+200D
  も字面だけが入り、`zwnj`／`zwj` は入りません（実測）。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測ではアラビア
  `ا` 単独でどちらも0、`space` 単独で範囲ビット 0x1、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001 です
  （実測）。範囲ビットは `space` 由来です。
- `metrics` を全て省略しても生成されますが、非対称な
  `ل`（lsb／rsb 200／250）だけ送り幅が1150から1100へ
  落ちます（実測）。`ل` の送り幅4096は `TH202`、650は
  `TH201`＋`TH202` で生成はされます（実測）。
- アンカーは形で選びます。`Baseline` は `ا`／`ب`／`س`／
  `ل`／`ه` で受け付けられ（5種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます。点が
  下にある `ب` でも可）、y = 0 に辺を持たず通過する
  `ع`／`م` では `TH004` です（実測）。`CapHeight` は
  上端1750が `head.yMax` の `ا` だけ可で、
  `Contour[0].Extremes.Top` の代替可です。上端1500の `ل`
  を含む他は `TH004` で、`sCapHeight` は0のままです。
  `XHeight`／`Descender` は7種全て `TH004` です
  （`Descender` は −650 の `ع`／`م` でも）。
  `HorizontalBar.Middle` は `س` だけ可
  （`Contour[0].Extremes.Bottom` の代替可）で、`ا`／`ب`／
  `م`／`ه` は `TH068`、`ع`／`ل` は `TH004`、
  `VerticalPair.Leftmost` は `م`（`TH068`）以外で可
  ですが、`ع` では `Contour[0].Extremes.Left` の代替に
  すると上の鉤が未拘束（`TH002`）になります（実測）。
  例では全輪郭を `Extremes` の Left／Bottom／Top で
  拘束して扱いを揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'uni0627', 'uni0628', 'uni0633', 'uni0639', 'uni0644', 'uni0645', 'uni0647', 'space']`、
  `hmtx` は (1100, 400)／(1100, 150)／(1100, 150)／
  (1100, 200)／(1150, 200)／(1100, 300)／(1100, 200)／
  (512, 0)、命令長はグリフ順に14／26／14／26／14／26／
  26バイト、`head` 矩形 (100, −650, 950, 1750)、
  `hhea` ascent／descent 1750／−650、
  `advanceWidthMax` 1150（`ل` 由来）、出力に
  GSUB／GPOS／GDEF／COLR／CPAL はありません。
  実シェーパでの右横書きの組版・結合形の選択・ラーム・
  アリフ合字の形成・ハラカートの配置・タトウィールの
  伸長・フォールバックと、ラスタライザでの見え方は
  未検証です。

### 2.23 デーヴァナーガリー文字: 半形・結合字は作られない `devanagari-letters.tsharp`

デーヴァナーガリー文字は結合字と名前選びが罠です。
[`examples/devanagari-letters.tsharp`](../examples/devanagari-letters.tsharp)
は字面の `अ`／`क`／`ग`／`त`／`न`／`म`／`र` を輪郭
（[`examples/outline-devanagari.json`](../examples/outline-devanagari.json)）と
送り幅（7種とも1200、`space` 512）で宣言します。
`अ` は y = 1750 まで届き、`ग` の下端は350、`म` の
中央の縦棒は y = −500 まで下ります。

```sh
python3 truesharp.py examples/devanagari-letters.tsharp \
  --outline-json examples/outline-devanagari.json \
  -o devanagari-letters.ttf
```

- 半形・結合字は作られません。7文字は U+0905／
  U+0915／U+0917／U+0924／U+0928／U+092E／U+0930 へ
  入るだけで、出力に GSUB／GPOS／GDEF はないため
  半形・結合字合字・レーフ／ラカール・イー・マトラの
  並べ替え・ヌクタ合成はこのフォントでは行われません
  （実測）。文字列をグリフ名に書いても入らず、`का`／
  `कि`／`क़`／`क्`／`क्ष` や `क`＋ヴィラーマ＋ZWJ は
  `_0915_093E`／`_0915_093F`／`_0915_093C`／
  `_0915_094D`／`_0915_094D_0937`／`_0915_094D_200D`
  等の死にグリフです（実測）。部品は別々に入り、`क्`
  は `क`（U+0915）と `्`（U+094D）の隣で死んだまま
  共存します（実測）。
- 入る転写名はありません（実測）。`ka-deva`／
  `kadeva` 等の `-deva` 形とハイフンなし形、裸の
  `ka`／`ga` 等、`ka.half`／`ksha`／`reph`／`rakar`／
  `virama` 等の半形・結合字名、`aa-matra`／`nukta`／
  `anusvara`／`danda`／`om` 等のマトラ・記号名、
  `zero-deva` 等の数字名、`uni0915`／`u0915` は全て
  cmap に入らない死にグリフです。字面の7文字は上記の
  コードポイントへ入り（cmap は Format 4／12 とも
  8件、読み戻し実測）、post 名は `uni0905` 等に
  なります。`glyph("uni0915")` と字面 `क` の両宣言は
  post 名衝突で `TH050`、死に名前 `kadeva` は `क` と
  共存します（実測）。接尾辞付き字面 `क.half`／
  `क.alt`／`अ.alt` も入らず `_0915.half` 等になります
  （実測）。
- ブロックの残りも字面で入ります。独立母音
  U+0904〜U+0914 の17件、子音 U+0915〜U+0939 の
  37件、従属母音記号とヴィラーマ U+093E〜U+094D の
  16件、記号・ヌクタ・アヴァグラハ・オーム・
  アクセント記号、ダンダと数字 U+0964〜U+096F、
  ヌクタ付き合成済み文字 U+0958〜U+0961 の10件、
  追加母音 U+0972〜U+0977、Devanagari Extended の
  記号は `uni09xx`／`uniA8xx` の post 名で入ります
  （実測）。マトラ・記号に送り幅0は自動では付かず、
  `ा`／`ि`／`ं`／`्` を `metrics` なしで幅800・
  lsb 150 の輪郭で宣言すると全て送り幅1100です
  （実測）。Devanagari Extended-A（U+11B00 等）は
  cmap Format 12 のみに `u11Bxx` で入ります（実測）。
  結合制御 U+200C／U+200D も字面だけが入り、
  `zwnj`／`zwj` は入りません（実測）。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測では
  デーヴァナーガリー `क` 単独でどちらも0、`space`
  単独で範囲ビット 0x1、ラテン `A` 単独で 0x1 と
  コードページ 0x20000001 です（実測）。範囲ビットは
  `space` 由来です。
- `metrics` を全て省略しても生成されますが、非対称な
  `र`（lsb／rsb 200／250）だけ送り幅が1200から
  1150へ落ちます（実測）。`र` の送り幅4096は
  `TH202`、700は `TH201`＋`TH202` で生成はされます
  （実測）。
- アンカーは形で選びます。`Baseline` は `अ`／`क`／
  `त`／`न`／`म`／`र` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます。
  左部が300止まりの `क` でも、中央が −500 まで下りる
  `म` でも可）、下端350の `ग` では `TH004` です
  （実測）。`CapHeight` は上端1750が `head.yMax` の
  `अ` だけ可で、`Contour[0].Extremes.Top` の代替可
  です。頭線の上端1600の他は `TH004` で、
  `sCapHeight` は0のままです。`XHeight`／
  `Descender` は7種全て `TH004` です（`Descender`
  は −500 の `म` でも）。`HorizontalBar.Middle` は
  `क`／`म`／`र` で可（`Contour[0].Extremes.Bottom`
  の代替可）で、`अ`／`ग` は `TH068`、`त`／`न` は
  `TH004`、`VerticalPair.Leftmost` は7種全てで可で
  `Contour[0].Extremes.Left` の代替にもなります
  （実測）。例では全輪郭を `Extremes` の
  Left／Bottom／Top で拘束して扱いを揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'uni0905', 'uni0915', 'uni0917', 'uni0924', 'uni0928', 'uni092E', 'uni0930', 'space']`、
  `hmtx` は7文字とも (1200, 200)、`space` (512, 0)、
  命令長はグリフ順に26／26／14／14／26／14／14
  バイト、`head` 矩形 (100, −500, 1000, 1750)、
  `hhea` ascent／descent 1750／−500、
  `advanceWidthMax` 1200、出力に
  GSUB／GPOS／GDEF／COLR／CPAL はありません。
  実シェーパでの半形・結合字の形成・レーフ／
  ラカールの配置・イー・マトラの並べ替え・ヌクタ
  合成・頭線の接続・フォールバックと、ラスタライザ
  での見え方は未検証です。

### 2.24 タイ文字: 上下記号の配置は行われない `thai-letters.tsharp`

タイ文字は上下の記号と名前選びが罠です。
[`examples/thai-letters.tsharp`](../examples/thai-letters.tsharp)
は字面の `ก`／`ข`／`ค`／`ง`／`จ`／`น`／`ม` を輪郭
（[`examples/outline-thai.json`](../examples/outline-thai.json)）と
送り幅（7種とも1200、`space` 512）で宣言します。
`ก` は y = 1750 まで届き、`ค` の下端は350、`น` の
中央の縦棒は y = −500 まで下ります。

```sh
python3 truesharp.py examples/thai-letters.tsharp \
  --outline-json examples/outline-thai.json \
  -o thai-letters.ttf
```

- 上下記号・声調記号の配置は行われません。7文字は
  U+0E01／U+0E02／U+0E04／U+0E07／U+0E08／U+0E19／
  U+0E21 へ入るだけで、出力に GSUB／GPOS／GDEF は
  ないため上下の母音記号や声調記号の配置・重ね置き・
  子音結合の置換・タントゥカートの無音化・サラ・アムの
  分解／合成はこのフォントでは行われません（実測）。
  文字列をグリフ名に書いても入らず、`กา`／`กิ`／
  `เก`／`กำ`／`กํา`／`ก์` や子音結合 `กร`／`ทร` は
  `_0E01_0E32`／`_0E01_0E34`／`_0E40_0E01`／
  `_0E01_0E33`／`_0E01_0E4D_0E32`／`_0E01_0E4C`／
  `_0E01_0E23`／`_0E17_0E23` 等の死にグリフです
  （実測）。部品は別々に入り、`กา` は `ก`（U+0E01）と
  `า`（U+0E32）、`เก` は `เ`（U+0E40）と `ก`、`กำ` は
  `ก` と `ำ`（U+0E33）、`กํา` は `ก` と `ํ`（U+0E4D）と
  `า` の隣で死んだまま共存します（実測）。
- 入る転写名はありません（実測）。`ko-kai`／`kokai`／
  `koKai` 等のハイフン形・連結形・camelCase 形、裸の
  `ko`／`kho` 等、`saraaa`／`maiek`／`thanthakhat`／
  `nikhahit` 等の母音・記号名、`baht` 等の数字・記号・
  通貨名、`uni0E01`／`u0E01` は全て cmap に入らない
  死にグリフです。`baht` も入らないのでバーツ記号は
  字面 `฿` でしか届きません。字面の7文字は上記の
  コードポイントへ入り（cmap は Format 4／12 とも
  8件、読み戻し実測）、post 名は `uni0E01` 等に
  なります。`glyph("uni0E01")` と字面 `ก` の両宣言は
  post 名衝突で `TH050`、死に名前 `kokai` は `ก` と
  共存します（実測）。接尾辞付き字面 `ก.alt`／
  `ก.mark`／`ม.alt` も入らず `_0E01.alt` 等になります
  （実測）。
- ブロックの残りも字面で入ります。子音
  U+0E01〜U+0E2E の46件、パイヤンノーイと
  サラ・ア／マイ・ハンアーカート／サラ・アー／
  サラ・アム U+0E2F〜U+0E33 の5件、上下の母音記号と
  ピントゥ U+0E34〜U+0E3A の7件、バーツ記号 U+0E3F、
  前置母音等 U+0E40〜U+0E46 の7件、声調記号等
  U+0E47〜U+0E4E の8件、フォンマン・数字・
  アンクハンカー／コームート U+0E4F〜U+0E5B の13件は
  `uni0Exx` の post 名で入ります（実測。未割り当ての
  U+0E3B〜U+0E3E は含めていません）。結合記号に
  送り幅0は自動では付かず、`ิ`／`ุ`／`่`／`์` を
  `metrics` なしで幅800・lsb 150 の輪郭で宣言すると
  全て送り幅1100で、間隔母音 `า`／`เ` も1100です
  （実測）。語境界の U+200B（ZWSP）は字面だけが入り、
  `zwsp` は入りません（実測）。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測では
  タイ `ก` 単独でどちらも0、`space` 単独で範囲ビット
  0x1、ラテン `A` 単独で 0x1 とコードページ
  0x20000001 です（実測）。範囲ビットは `space`
  由来です。
- `metrics` を全て省略しても生成されますが、非対称な
  `ม`（lsb／rsb 200／250）だけ送り幅が1200から
  1150へ落ちます（実測）。`ม` の送り幅4096は
  `TH202`、700は `TH201`＋`TH202` で生成はされます
  （実測）。
- アンカーは形で選びます。`Baseline` は `ก`／`ข`／
  `ง`／`จ`／`น`／`ม` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます。
  左部が300止まりの `ข` でも、中央が −500 まで下りる
  `น` でも可）、下端350の `ค` では `TH004` です
  （実測）。`CapHeight` は上端1750が `head.yMax` の
  `ก` だけ可で、`Contour[0].Extremes.Top` の代替可
  です。上端1600の他は `TH004` で、`sCapHeight` は
  0のままです。`XHeight`／`Descender` は7種全て
  `TH004` です（`Descender` は −500 の `น` でも）。
  `HorizontalBar.Middle` は `ข`／`น`／`ม` で可
  （`Contour[0].Extremes.Bottom` の代替可）で、
  `ก`／`ค` は `TH068`、`ง`／`จ` は `TH004`、
  `VerticalPair.Leftmost` は7種全てで可で
  `Contour[0].Extremes.Left` の代替にもなります
  （実測）。例では全輪郭を `Extremes` の
  Left／Bottom／Top で拘束して扱いを揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'uni0E01', 'uni0E02', 'uni0E04', 'uni0E07', 'uni0E08', 'uni0E19', 'uni0E21', 'space']`、
  `hmtx` は7文字とも (1200, 200)、`space` (512, 0)、
  命令長はグリフ順に26／26／14／14／26／14／14
  バイト、`head` 矩形 (100, −500, 1000, 1750)、
  `hhea` ascent／descent 1750／−500、
  `advanceWidthMax` 1200、出力に
  GSUB／GPOS／GDEF／COLR／CPAL はありません。
  実シェーパでの上下記号・声調記号の配置と重ね置き・
  前置母音の配置・サラ・アムの分解・タントゥカートの
  無音化・子音結合の形成・ZWSP での語境界・
  フォールバックと、ラスタライザでの見え方は
  未検証です。

### 2.25 ハングル音節: 字母合成は行われない `hangul-syllables.tsharp`

ハングルは字母合成と名前選びが罠です。
[`examples/hangul-syllables.tsharp`](../examples/hangul-syllables.tsharp)
は字面の `가`／`나`／`다`／`라`／`마`／`바`／`사` を輪郭
（[`examples/outline-hangul.json`](../examples/outline-hangul.json)）と
送り幅（7種とも1200、`space` 512）で宣言します。
`가` は y = 1750 まで届き、`다` の下端は350、`바` の
中央の縦棒は y = −500 まで下ります。1200 は全角
送り幅（＝UPEM 2048）ではありませんが強制されず、
`사` を送り幅2048・rsb 1098 にすると警告なし、送り幅
だけ2048で rsb 250 を残すと `TH202` です（実測）。

```sh
python3 truesharp.py examples/hangul-syllables.tsharp \
  --outline-json examples/outline-hangul.json \
  -o hangul-syllables.ttf
```

- 字母合成・分解は行われません。7音節は U+AC00／
  U+B098／U+B2E4／U+B77C／U+B9C8／U+BC14／U+C0AC へ
  入るだけで、出力に GSUB／GPOS／GDEF はないため
  初声＋中声（＋終声）の合成・音節の分解・互換字母の
  置換・声調記号の配置はこのフォントでは行われません
  （実測）。文字列をグリフ名に書いても入らず、分解形
  `가`／`한`、互換字母の `ㄱㅏ`、音節＋終声の
  `각`、2音節の `한글` は `_1100_1161`／
  `_1112_1161_11AB`／`_3131_314F`／`_AC00_11A8`／
  `_D55C_AE00` 等の死にグリフです（実測）。部品は
  別々に入り、`가` は `ᄀ`（U+1100）と `ᅡ`（U+1161）と
  `가`、`한` は `ᄒ` と `ᅡ` と `ᆫ` と `한`、`ㄱㅏ` は
  `ㄱ` と `ㅏ` と `가` の隣で死んだまま共存します
  （実測）。合成済み音節と分解形は別宣言で、どちらも
  他方へ正規化されません。
- 入る転写名はありません（実測）。`ga`／`na` 等の
  ローマ字表記、`hangulga`／`ga-hangul` 等、`kiyeok`／
  `choseongkiyeok` 等の字母名、`filler`／
  `tonemark` 等、`won` 等のウォン記号名、`uniAC00`／
  `uAC00` は全て cmap に入らない死にグリフです。
  `won` も入らないのでウォン記号は字面 `₩`（U+20A9）
  でしか届きません。字面の7音節は上記のコード
  ポイントへ入り（cmap は Format 4／12 とも8件、
  読み戻し実測）、post 名は `uniAC00` 等になります。
  `glyph("uniAC00")` と字面 `가` の両宣言は post 名
  衝突で `TH050`、死に名前 `ga` は `가` と共存します
  （実測）。接尾辞付き字面 `가.alt`／`가.mark`／
  `사.alt` も入らず `_AC00.alt` 等になります（実測）。
- ブロックの残りも字面で入ります。音節
  U+AC00〜U+D7A3 の全11172件（空輪郭で一括宣言）、
  字母 U+1100〜U+11FF の256件（フィラー含む）、
  互換字母 U+3131〜U+318E の94件、字母拡張A
  U+A960〜U+A97C の29件、字母拡張B U+D7B0〜U+D7C6 と
  U+D7CB〜U+D7FB の72件、半角字母52件（半角フィラー
  U+FFA0 含む）、声調記号 U+302E／U+302F は
  `uniXXXX` の post 名で入ります（実測。未割り当ては
  含めていません）。字母に送り幅は自動では付かず、
  `ᄀ`／`ᅡ`／`ᆨ`／`ㄱ`／`ㅏ` を `metrics` なしで
  幅800・lsb 150 の輪郭で宣言すると全て送り幅1100
  です（実測）。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測では `가`
  単独でどちらも0、`space` 単独で範囲ビット 0x1、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001
  です（実測）。範囲ビットは `space` 由来です。
- `metrics` を全て省略しても生成されますが、非対称な
  `사`（lsb／rsb 200／250）だけ送り幅が1200から
  1150へ落ちます（実測）。`사` の送り幅4096は
  `TH202`、700は `TH201`＋`TH202` で生成はされます
  （実測）。
- アンカーは形で選びます。`Baseline` は `가`／`나`／
  `라`／`마`／`바`／`사` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます。
  左部が300止まりの `나` でも、中央が −500 まで下りる
  `바` でも可）、下端350の `다` では `TH004` です
  （実測）。`CapHeight` は上端1750が `head.yMax` の
  `가` だけ可で、`Contour[0].Extremes.Top` の代替可
  です。上端1600の他は `TH004` で、`sCapHeight` は
  0のままです。`XHeight`／`Descender` は7種全て
  `TH004` です（`Descender` は −500 の `바` でも）。
  `HorizontalBar.Middle` は `나`／`바`／`사` で可
  （`Contour[0].Extremes.Bottom` の代替可）で、
  `가`／`다` は `TH068`、`라`／`마` は `TH004`、
  `VerticalPair.Leftmost` は7種全てで可で
  `Contour[0].Extremes.Left` の代替にもなります
  （実測）。例では全輪郭を `Extremes` の
  Left／Bottom／Top で拘束して扱いを揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'uniAC00', 'uniB098', 'uniB2E4', 'uniB77C', 'uniB9C8', 'uniBC14', 'uniC0AC', 'space']`、
  `hmtx` は7音節とも (1200, 200)、`space` (512, 0)、
  命令長はグリフ順に26／26／14／14／26／14／14
  バイト、`head` 矩形 (100, −500, 1000, 1750)、
  `hhea` ascent／descent 1750／−500、
  `advanceWidthMax` 1200、出力に
  GSUB／GPOS／GDEF／COLR／CPAL はありません。
  実シェーパでの字母合成・分解・NFC／NFD 正規化・
  互換字母の扱い・フィラー挿入・声調記号の配置・
  フォールバックと、ラスタライザでの見え方（縦書き
  含む）は未検証です。

### 2.26 ジョージア文字: 大文字変換は行われない `georgian-letters.tsharp`

ジョージア文字は書体間の変換と名前選びが罠です。
[`examples/georgian-letters.tsharp`](../examples/georgian-letters.tsharp)
は字面の `ა`／`ბ`／`გ`／`დ`／`ე`／`ვ`／`ზ` を輪郭
（[`examples/outline-georgian.json`](../examples/outline-georgian.json)）と
送り幅（7種とも1200、`space` 512）で宣言します。
`ა` は y = 1750 まで届き、`გ` の下端は350、`ვ` の
中央の縦棒は y = −500 まで下ります。

```sh
python3 truesharp.py examples/georgian-letters.tsharp \
  --outline-json examples/outline-georgian.json \
  -o georgian-letters.ttf
```

- 大文字・書体間の変換は行われません。7文字は
  U+10D0〜U+10D6 へ入るだけで、出力に
  GSUB／GPOS／GDEF はないためムヘドルリ `ა` から
  ムタヴルリ `Ა`（U+1C90）・アソムタヴルリ
  `Ⴀ`（U+10A0）・ヌスフリ `ⴀ`（U+2D00）への変換や
  スモールキャップ置換・結合記号の配置はこの
  フォントでは行われません（実測）。他の書体は
  別々に入り、`ა`／`Ა`／`Ⴀ`／`ⴀ` を並べると
  U+10D0／U+1C90／U+10A0／U+2D00 へ入ります。
  文字列をグリフ名に書いても入らず、`ააბ`／`აბგ`／
  結合ダイアレシス付き `ა̈`／`Აა`／`Ⴀⴀ` は
  `_10D0_10D0_10D1`／`_10D0_0308`／`_1C90_10D0`／
  `_10A0_2D00` 等の死にグリフです（実測）。部品は
  別々に入り、`ააბ` は `ა` と `ბ`、`Აა` は `Ა` と
  `ა`、`Ⴀⴀ` は `Ⴀ` と `ⴀ` の隣で死んだまま
  共存します（実測）。
- 入る転写名はありません（実測）。`an`／`ban` 等の
  文字名（`fi` も入らず fi 合字へも届きません）、
  `georgianan`／`mkhedruli`／`mtavruli` 等の書体名、
  `lari` 等のラリ記号名、`uni10D0`／`u10D0` は全て
  cmap に入らない死にグリフです。`lari` も入らない
  のでラリ記号は字面 `₾`（U+20BE）でしか届き
  ません。字面の7文字は上記のコードポイントへ
  入り（cmap は Format 4／12 とも8件、読み戻し
  実測）、post 名は `uni10D0` 等になります。
  `glyph("uni10D0")` と字面 `ა` の両宣言は post 名
  衝突で `TH050`、死に名前 `an` は `ა` と共存します
  （実測）。接尾辞付き字面 `ა.alt`／`ა.capital`／
  `ა.sc`／`ა.smcp` も入らず `_10D0.alt` 等に
  なります（実測）。
- ブロックの残りも字面で入ります。アソムタヴルリ
  40件（U+10A0〜U+10C5・U+10C7・U+10CD）、
  ムヘドルリ48件（U+10D0〜U+10FA・段落区切り
  U+10FB・修飾文字 U+10FC・U+10FD〜U+10FF）、
  ムタヴルリ46件（U+1C90〜U+1CBA・
  U+1CBD〜U+1CBF）、ヌスフリ40件
  （U+2D00〜U+2D25・U+2D27・U+2D2D）、ラリ記号
  U+20BE は `uniXXXX` の post 名で入ります（実測。
  未割り当ては含めていません）。送り幅は自動では
  付かず、`ჼ`／`჻`／`ა`／`Ა`／`Ⴀ`／`ⴀ` を
  `metrics` なしで幅800・lsb 150 の輪郭で宣言
  すると全て送り幅1100です（実測）。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測では `ა`
  単独でどちらも0、`space` 単独で範囲ビット 0x1、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001
  です（実測）。範囲ビットは `space` 由来です。
- `metrics` を全て省略しても生成されますが、
  非対称な `ზ`（lsb／rsb 200／250）だけ送り幅が
  1200から1150へ落ちます（実測）。`ზ` の送り幅
  4096は `TH202`、700は `TH201`＋`TH202` で生成は
  されます（実測）。
- アンカーは形で選びます。`Baseline` は `ა`／`ბ`／
  `დ`／`ე`／`ვ`／`ზ` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます。
  左部が300止まりの `ბ` でも、中央が −500 まで
  下りる `ვ` でも可）、下端350の `გ` では `TH004`
  です（実測）。`CapHeight` は上端1750が
  `head.yMax` の `ა` だけ可で、
  `Contour[0].Extremes.Top` の代替可です。上端1600
  の他は `TH004` で、`sCapHeight` は0のままです。
  `XHeight`／`Descender` は7種全て `TH004` です
  （`Descender` は −500 の `ვ` でも）。
  `HorizontalBar.Middle` は `ბ`／`ვ`／`ზ` で可
  （`Contour[0].Extremes.Bottom` の代替可）で、
  `ა`／`გ` は `TH068`、`დ`／`ე` は `TH004`、
  `VerticalPair.Leftmost` は7種全てで可で
  `Contour[0].Extremes.Left` の代替にもなります
  （実測）。例では全輪郭を `Extremes` の
  Left／Bottom／Top で拘束して扱いを揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'uni10D0', 'uni10D1', 'uni10D2', 'uni10D3', 'uni10D4', 'uni10D5', 'uni10D6', 'space']`、
  `hmtx` は7文字とも (1200, 200)、`space` (512, 0)、
  命令長はグリフ順に26／26／14／14／26／14／14
  バイト、`head` 矩形 (100, −500, 1000, 1750)、
  `hhea` ascent／descent 1750／−500、
  `advanceWidthMax` 1200、出力に
  GSUB／GPOS／GDEF／COLR／CPAL はありません。
  実シェーパでの大文字・小文字変換・スモール
  キャップ置換・結合記号の配置・フォールバックと、
  ラスタライザでの見え方（縦書き含む）は未検証です。

### 2.27 アルメニア文字: 合字置換は行われない `armenian-letters.tsharp`

アルメニア文字は合字置換と名前選びが罠です。
[`examples/armenian-letters.tsharp`](../examples/armenian-letters.tsharp)
は字面の `ա`／`բ`／`գ`／`դ`／`ե`／`զ`／`է` を輪郭
（[`examples/outline-armenian.json`](../examples/outline-armenian.json)）と
送り幅（7種とも1200、`space` 512）で宣言します。
`ա` は y = 1700 まで届き、`գ` の下端は400、`զ` の
中央の縦棒は y = −450 まで下ります。

```sh
python3 truesharp.py examples/armenian-letters.tsharp \
  --outline-json examples/outline-armenian.json \
  -o armenian-letters.ttf
```

- 大文字変換・合字置換は行われません。7文字は
  U+0561〜U+0567 へ入るだけで、出力に
  GSUB／GPOS／GDEF はないため `ա` から大文字
  `Ա`（U+0531）への変換や `ե`＋`ւ` から合字
  `և`（U+0587）への置換・スモールキャップ置換・
  結合記号の配置はこのフォントでは行われません
  （実測）。他の形は別々に入り、`ա`／`Ա`／`և`／
  `֏` を並べると U+0561／U+0531／U+0587／U+058F へ
  入ります。文字列をグリフ名に書いても入らず、
  `աաբ`／`աբգ`／`եւ`／`Աա`／結合ダイアレシス付き
  `ա̈` は `_0561_0561_0562`／`_0565_0582`／
  `_0531_0561`／`_0561_0308` 等の死にグリフです
  （実測）。部品は別々に入り、`եւ` は `ե` と `ւ` の
  隣で死んだまま共存します（実測）。
- 入る転写名はありません（実測）。`ayb`／`ben` 等の
  文字名、`armenian`／`capitalayb` 等の書体・大小名、
  `ev`／`dram` 等の合字・ドラム名、`uni0561`／
  `u0561` は全て cmap に入らない死にグリフです。
  `dram` も `ev` も入らないのでドラム記号は字面
  `֏`（U+058F）、合字は字面 `և`（U+0587）でしか
  届きません。字面の7文字は上記のコードポイントへ
  入り（cmap は Format 4／12 とも8件、読み戻し
  実測）、post 名は `uni0561` 等になります。
  `glyph("uni0561")` と字面 `ա` の両宣言は post 名
  衝突で `TH050`、死に名前 `ayb` は `ա` と共存します
  （実測）。接尾辞付き字面 `ա.alt`／`ա.capital`／
  `ա.sc`／`ա.smcp` も入らず `_0561.alt` 等に
  なります（実測）。
- ブロックの残りも字面で入ります。大文字38件
  （U+0531〜U+0556）、修飾文字・約物7件
  （U+0559〜U+055F）、転倒 ayb・小文字・合字等41件
  （U+0560〜U+0588）、句点・ハイフン・永遠記号・
  ドラム記号5件（U+0589・U+058A・U+058D／U+058E・
  U+058F）、提示形合字5件（U+FB13〜U+FB17）は
  `uniXXXX` の post 名で入ります（実測。未割り当ては
  含めていません）。送り幅は自動では付かず、`ՙ`／
  `ա`／`Ա`／`և`／`֏`／`ե` を `metrics` なしで
  幅800・lsb 150 の輪郭で宣言すると全て送り幅
  1100です（実測）。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測では `ա`
  単独でどちらも0、`space` 単独で範囲ビット 0x1、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001
  です（実測）。範囲ビットは `space` 由来です。
- `metrics` を全て省略しても生成されますが、
  非対称な `է`（lsb／rsb 200／300）だけ送り幅が
  1200から1100へ落ちます（実測）。`է` の送り幅
  4096は `TH202`、700は `TH201`＋`TH202` で生成は
  されます（実測）。
- アンカーは形で選びます。`Baseline` は `ա`／`բ`／
  `դ`／`ե`／`զ`／`է` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます。
  左部が300止まりの `բ` でも、中央が −450 まで
  下りる `զ` でも可）、下端400の `գ` では `TH004`
  です（実測）。`CapHeight` は上端1700が
  `head.yMax` の `ա` だけ可で、
  `Contour[0].Extremes.Top` の代替可です。上端1550
  の他は `TH004` で、`sCapHeight` は0のままです。
  `XHeight`／`Descender` は7種全て `TH004` です
  （`Descender` は −450 の `զ` でも）。
  `HorizontalBar.Middle` は `բ`／`զ`／`է` で可
  （`Contour[0].Extremes.Bottom` の代替可）で、
  `ա`／`գ` は `TH068`、`դ`／`ե` は `TH004`、
  `VerticalPair.Leftmost` は7種全てで可で
  `Contour[0].Extremes.Left` の代替にもなります
  （実測）。例では全輪郭を `Extremes` の
  Left／Bottom／Top で拘束して扱いを揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'uni0561', 'uni0562', 'uni0563', 'uni0564', 'uni0565', 'uni0566', 'uni0567', 'space']`、
  `hmtx` は7文字とも (1200, 200)、`space` (512, 0)、
  命令長はグリフ順に26／26／14／14／26／14／14
  バイト、`head` 矩形 (100, −450, 1000, 1700)、
  `hhea` ascent／descent 1700／−450、
  `advanceWidthMax` 1200、出力に
  GSUB／GPOS／GDEF／COLR／CPAL はありません。
  実シェーパでの大文字・小文字変換・合字置換・
  スモールキャップ置換・結合記号の配置・
  フォールバックと、ラスタライザでの見え方（縦書き
  含む）は未検証です。

### 2.28 エチオピア文字: 音節の合成・分解は行われない `ethiopic-syllables.tsharp`

エチオピア文字は音節の扱いと名前選びが罠です。
[`examples/ethiopic-syllables.tsharp`](../examples/ethiopic-syllables.tsharp)
は字面の `ሀ`／`ሁ`／`ሂ`／`ሃ`／`ሄ`／`ህ`／`ሆ`
（ha 系列の母音順）を輪郭
（[`examples/outline-ethiopic.json`](../examples/outline-ethiopic.json)）と
送り幅（7種とも1200、`space` 512）で宣言します。
`ሀ` は y = 1650 まで届き、`ሂ` の下端は380、`ህ` の
中央の縦棒は y = −420 まで下ります。

```sh
python3 truesharp.py examples/ethiopic-syllables.tsharp \
  --outline-json examples/outline-ethiopic.json \
  -o ethiopic-syllables.ttf
```

- 音節の合成・分解は行われません。7音節は
  U+1200〜U+1206 へ入るだけで、出力に
  GSUB／GPOS／GDEF はないため部品からの音節合成や
  `ሀ` の子音・母音への分解、結合記号（U+135F 等）の
  配置、単語間隔 `፡`（U+1361）の代用はこの
  フォントでは行われません（実測）。他の形は
  別々に入り、`ሀ`／`ሇ`／`፡`／`።`／`፩` を並べると
  U+1200／U+1207／U+1361／U+1362／U+1369 へ
  入ります。文字列をグリフ名に書いても入らず、
  `ሀሀሁ`／`ሀሁሂ`／`ሃሄ`／結合重音記号付き `ሀ፟`／
  `ሀ፡` は `_1200_1200_1201`／`_1203_1204`／
  `_1200_135F`／`_1200_1361` 等の死にグリフです
  （実測）。部品は別々に入り、`ሀሁሂ` は `ሀ`／`ሁ`／
  `ሂ` の隣で死んだまま共存します（実測）。
- 入る転写名はありません（実測）。`ha`／`hu` 等の
  音節名、`ethiopic`／`amharic`／`fidel` 等の
  書体名、`wordspace`／`birr` 等の約物・数字・
  ブル名、`uni1200`／`u1200` は全て cmap に
  入らない死にグリフです。`wordspace` も `birr` も
  入らないので単語間隔は字面 `፡`（U+1361）でしか
  届きません。字面の7音節は上記のコードポイントへ
  入り（cmap は Format 4／12 とも8件、読み戻し
  実測）、post 名は `uni1200` 等になります。
  `glyph("uni1200")` と字面 `ሀ` の両宣言は post 名
  衝突で `TH050`、死に名前 `ha` は `ሀ` と共存します
  （実測）。接尾辞付き字面 `ሀ.alt`／`ሀ.capital`／
  `ሀ.sc`／`ሀ.smcp` も入らず `_1200.alt` 等に
  なります（実測）。
- ブロックの残りも字面で入ります。エチオピア文字
  ブロックの割り当て済み358件（音節と結合記号・
  約物・数字 U+135D〜U+137C）、Supplement 26件
  （U+1380〜U+1399）、Extended 79件、Extended-A
  32件、Extended-B 28件（Format 12、`uXXXXX` の
  post 名）は入ります（実測。未割り当ては含めて
  いません）。送り幅は自動では付かず、結合重音記号
  （U+135F）／`ሀ`／`ሇ`／`፡`／`።`／`፩` を
  `metrics` なしで幅800・lsb 150 の輪郭で宣言
  すると全て送り幅1100です（実測）。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測では `ሀ`
  単独でどちらも0、`space` 単独で範囲ビット 0x1、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001
  です（実測）。範囲ビットは `space` 由来です。
- `metrics` を全て省略しても生成されますが、
  非対称な `ሆ`（lsb／rsb 200／280）だけ送り幅が
  1200から1120へ落ちます（実測）。`ሆ` の送り幅
  4096は `TH202`、700は `TH201`＋`TH202` で生成は
  されます（実測）。
- アンカーは形で選びます。`Baseline` は `ሀ`／`ሁ`／
  `ሃ`／`ሄ`／`ህ`／`ሆ` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます。
  左部が280止まりの `ሁ` でも、中央が −420 まで
  下りる `ህ` でも可）、下端380の `ሂ` では `TH004`
  です（実測）。`CapHeight` は上端1650が
  `head.yMax` の `ሀ` だけ可で、
  `Contour[0].Extremes.Top` の代替可です。上端1500
  の他は `TH004` で、`sCapHeight` は0のままです。
  `XHeight`／`Descender` は7種全て `TH004` です
  （`Descender` は −420 の `ህ` でも）。
  `HorizontalBar.Middle` は `ሁ`／`ህ`／`ሆ` で可
  （`Contour[0].Extremes.Bottom` の代替可）で、
  `ሀ`／`ሂ` は `TH068`、`ሃ`／`ሄ` は `TH004`、
  `VerticalPair.Leftmost` は7種全てで可で
  `Contour[0].Extremes.Left` の代替にもなります
  （実測）。例では全輪郭を `Extremes` の
  Left／Bottom／Top で拘束して扱いを揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'uni1200', 'uni1201', 'uni1202', 'uni1203', 'uni1204', 'uni1205', 'uni1206', 'space']`、
  `hmtx` は7音節とも (1200, 200)、`space` (512, 0)、
  命令長はグリフ順に26／26／14／14／26／14／14
  バイト、`head` 矩形 (100, −420, 1000, 1650)、
  `hhea` ascent／descent 1650／−420、
  `advanceWidthMax` 1200、出力に
  GSUB／GPOS／GDEF／COLR／CPAL はありません。
  実シェーパでの音節合成・結合記号の配置・単語間隔の
  扱い・フォールバックと、ラスタライザでの見え方
  （縦書き含む）は未検証です。

### 2.29 ルーン文字: 結合ルーンの合成は行われない `runic-letters.tsharp`

ルーン文字は結合ルーンの扱いと名前選びが罠です。
[`examples/runic-letters.tsharp`](../examples/runic-letters.tsharp)
は字面の `ᚠ`／`ᚢ`／`ᚦ`／`ᚨ`／`ᚱ`／`ᚲ`／`ᚷ`
（fehu／uruz／thurisaz／ansuz／raido／kauna／gebo）を
輪郭（[`examples/outline-runic.json`](../examples/outline-runic.json)）と
送り幅（7種とも1200、`space` 512）で宣言します。
`ᚠ` は y = 1650 まで届き、`ᚦ` の下端は380、`ᚲ` の
中央の縦棒は y = −420 まで下ります。

```sh
python3 truesharp.py examples/runic-letters.tsharp \
  --outline-json examples/outline-runic.json \
  -o runic-letters.ttf
```

- 結合ルーンの合成は行われません。7文字は
  U+16A0／U+16A2／U+16A6／U+16A8／U+16B1／U+16B2／
  U+16B7 へ入るだけで、出力に GSUB／GPOS／GDEF は
  ないため結合ルーンへの接続、単一約物 `᛫`
  （U+16EB）の代用、長枝・短枝の異体字間変換はこの
  フォントでは行われません（実測）。他の形は
  別々に入り、`ᚠ`／`ᚡ`／`᛫`／`᛬`／`ᛮ` を並べると
  U+16A0／U+16A1／U+16EB／U+16EC／U+16EE へ
  入ります。文字列をグリフ名に書いても入らず、
  `ᚠᚢ`／`ᚠᚢᚦ`／`ᚨᚱ`／`ᚠ᛫`／ZWJ 付き文字列は
  `_16A0_16A2`／`_16A8_16B1`／`_16A0_16EB`／
  `_16A0_200D_16A2` 等の死にグリフです（実測）。
  部品は別々に入り、`ᚠᚢᚦ` は `ᚠ`／`ᚢ`／`ᚦ` の隣で
  死んだまま共存します（実測）。
- 名前の罠は両方向です（実測）。`fehu`／`uruz` 等の
  ルーン名、`runic`／`futhark` 等の書体名、
  `singlepunctuation` 等の約物名、`uni16A0`／
  `u16A0` は全て cmap に入らない死にグリフです。
  一方 `thorn`／`eth`／`ae`／`oe` は入りますが
  行き先はラテン文字 þ（U+00FE）／ð（U+00F0）／
  æ（U+00E6）／œ（U+0153）で、ルーンではありません。
  `thorn` と字面 `ᚦ` は共存し cmap に U+00FE と
  U+16A6 が並びます。転写の単独文字 `f`／`u`／`a`／
  `r`／`k`／`g` 等も ASCII へ入ります。字面の7文字は
  上記のコードポイントへ入り（cmap は Format 4／12
  とも8件、読み戻し実測）、post 名は `uni16A0` 等に
  なります。`glyph("uni16A0")` と字面 `ᚠ` の両宣言は
  post 名衝突で `TH050`、死に名前 `fehu` は `ᚠ` と
  共存します（実測）。接尾辞付き字面 `ᚠ.alt`／
  `ᚠ.capital`／`ᚠ.sc`／`ᚠ.smcp` も入らず
  `_16A0.alt` 等になります（実測）。
- ブロックの残りも字面で入ります。ルーン文字
  ブロックの割り当て済み89件（U+16A0〜U+16F8、
  約物・記号を含む）は入ります（実測）。送り幅は
  自動では付かず、`ᚠ`／`ᚡ`／`᛫`／`᛬`／`ᛮ` を
  `metrics` なしで幅800・lsb 150 の輪郭で宣言
  すると全て送り幅1100です（実測）。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測では `ᚠ`
  単独でどちらも0、`space` 単独で範囲ビット 0x1、
  ラテン `A` 単独で 0x1 とコードページ 0x20000001、
  `thorn` 単独で範囲ビット 0x2 とコードページ 0x1
  です（実測）。範囲ビットは `space` 由来です。
- `metrics` を全て省略しても生成されますが、
  非対称な `ᚷ`（lsb／rsb 200／280）だけ送り幅が
  1200から1120へ落ちます（実測）。`ᚷ` の送り幅
  4096は `TH202`、700は `TH201`＋`TH202` で生成は
  されます（実測）。
- アンカーは形で選びます。`Baseline` は `ᚠ`／`ᚢ`／
  `ᚨ`／`ᚱ`／`ᚲ`／`ᚷ` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます。
  左部が280止まりの `ᚢ` でも、中央が −420 まで
  下りる `ᚲ` でも可）、下端380の `ᚦ` では `TH004`
  です（実測）。`CapHeight` は上端1650が
  `head.yMax` の `ᚠ` だけ可で、
  `Contour[0].Extremes.Top` の代替可です。上端1500
  の他は `TH004` で、`sCapHeight` は0のままです。
  `XHeight`／`Descender` は7種全て `TH004` です
  （`Descender` は −420 の `ᚲ` でも）。
  `HorizontalBar.Middle` は `ᚢ`／`ᚲ`／`ᚷ` で可
  （`Contour[0].Extremes.Bottom` の代替可）で、
  `ᚠ`／`ᚦ` は `TH068`、`ᚨ`／`ᚱ` は `TH004`、
  `VerticalPair.Leftmost` は7種全てで可で
  `Contour[0].Extremes.Left` の代替にもなります
  （実測）。例では全輪郭を `Extremes` の
  Left／Bottom／Top で拘束して扱いを揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'uni16A0', 'uni16A2', 'uni16A6', 'uni16A8', 'uni16B1', 'uni16B2', 'uni16B7', 'space']`、
  `hmtx` は7文字とも (1200, 200)、`space` (512, 0)、
  命令長はグリフ順に26／26／14／14／26／14／14
  バイト、`head` 矩形 (100, −420, 1000, 1650)、
  `hhea` ascent／descent 1650／−420、
  `advanceWidthMax` 1200、出力に
  GSUB／GPOS／GDEF／COLR／CPAL はありません。
  実シェーパでの結合ルーン合成・約物の扱い・異体字
  選択・フォールバックと、ラスタライザでの見え方
  （縦書き含む）は未検証です。

### 2.30 モンゴル文字: 文脈形の選択は行われない `mongolian-letters.tsharp`

モンゴル文字は文脈形・自由異体字セレクタ・母音分離子・
縦書きと名前選びが罠です。
[`examples/mongolian-letters.tsharp`](../examples/mongolian-letters.tsharp)
は字面の `ᠠ`／`ᠡ`／`ᠢ`／`ᠣ`／`ᠤ`／`ᠥ`／`ᠦ`
（a／e／i／o／u／oe／ue）を輪郭
（[`examples/outline-mongolian.json`](../examples/outline-mongolian.json)）と
送り幅（7種とも1200、`space` 512）で宣言します。
`ᠠ` は y = 1650 まで届き、`ᠢ` の下端は380、`ᠥ` の
中央の縦棒は y = −420 まで下ります。

```sh
python3 truesharp.py examples/mongolian-letters.tsharp \
  --outline-json examples/outline-mongolian.json \
  -o mongolian-letters.ttf
```

- 文脈形の選択は行われません。7文字は
  U+1820／U+1821／U+1822／U+1823／U+1824／U+1825／
  U+1826 へ入るだけで、出力に GSUB／GPOS／GDEF は
  なく、`vhea`／`vmtx`／`VORG` もないため語頭・語中・
  語末・独立形の選択、FVS1〜FVS4（U+180B〜U+180D と
  U+180F）の適用、母音分離子（U+180E）後の分離、
  ニルグ（U+180A）の延長、縦書きメトリクスの供給は
  このフォントでは行われません（実測）。他の形は
  別々に入り、`ᠠ`／`ᠧ`／`ᠨ`／FVS1 `᠋`／FVS2 `᠌`／
  FVS3 `᠍`／FVS4 `᠏`／母音分離子 `᠎`／ニルグ `᠊`／
  `᠆`／`᠀`／`᠁`／`᠐` を並べると U+1820／U+1827／
  U+1828／U+180B／U+180C／U+180D／U+180F／U+180E／
  U+180A／U+1806／U+1800／U+1801／U+1810 へ入ります。
  文字列をグリフ名に書いても入らず、FVS1／FVS2 付き
  `ᠠ`、母音分離子・ニルグを挟んだ文字列、ZWJ 付き
  文字列、`ᠨᠠ`／`ᠠᠡ` は `_1820_180B`／
  `_1820_180E_1821`／`_1820_180A_1828`／
  `_1820_200D_1821` 等の死にグリフです（実測）。部品は
  別々に入り、FVS1 文字列は `ᠠ`／`᠋` の隣で死んだ
  まま共存します（実測）。
- 名前の罠は両方向です（実測）。`mongoliana` 等の
  文字・書体名、`fvs1`／`nirugu` 等の制御・約物名、
  `ue`／`ee`／`na` 等の転写二重文字、`uni1820`／
  `u1820` は全て cmap に入らない死にグリフです。一方
  転写の単独文字 `a`／`e`／`i`／`o`／`u` は ASCII へ、
  `oe` はラテン文字 œ（U+0153）へ入ります。`oe` と
  字面 `ᠥ` は共存し cmap に U+0153 と U+1825 が
  並び、`a` と字面 `ᠠ` では U+0061 と U+1820 が
  並びます。数字名 `zero`〜`nine` は U+0030〜U+0039
  へ入りモンゴル数字ではありません。`ellipsis`／
  `comma`／`colon`／`hyphen`／`period` も U+2026／
  U+002C／U+003A／U+002D／U+002E へ入ります。字面の
  7文字は上記のコードポイントへ入り（cmap は
  Format 4／12 とも8件、読み戻し実測）、post 名は
  `uni1820` 等になります。`glyph("uni1820")` と字面
  `ᠠ` の両宣言は post 名衝突で `TH050`、死に名前
  `mongoliana` は `ᠠ` と共存します（実測）。接尾辞付き
  字面 `ᠠ.alt`／`ᠠ.init`／`ᠠ.medi`／`ᠠ.fina`／
  `ᠠ.isol`／`ᠠ.vert`／`ᠠ.vrt2` も入らず
  `_1820.alt` 等になります（実測）。
- ブロックの残りも字面で入ります。モンゴル文字
  ブロックの割り当て済み158件（U+1800〜U+1819、
  U+1820〜U+1878、U+1880〜U+18AA）は入ります
  （実測）。割り当て有無は検査されず、未割り当ての
  隙間 U+181A／U+1879／U+18AB も入ります（実測）。
  送り幅は自動では付かず、`ᠠ`／FVS1 `᠋`／母音分離子
  `᠎`／ニルグ `᠊`／数字ゼロ `᠐` を `metrics` なしで
  幅800・lsb 150 の輪郭で宣言すると全て送り幅1100
  です（実測）。制御文字にも送り幅0は付きません。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測では `ᠠ`
  単独でどちらも0（FVS1・母音分離子・ニルグ単独でも
  0／0）、`space` 単独で範囲ビット 0x1、ラテン `A`
  単独で 0x1 とコードページ 0x20000001、`oe` 単独で
  0／0 です（実測）。範囲ビットは `space` 由来です。
- `metrics` を全て省略しても生成されますが、
  非対称な `ᠦ`（lsb／rsb 200／280）だけ送り幅が
  1200から1120へ落ちます（実測）。`ᠦ` の送り幅
  4096は `TH202`、700は `TH201`＋`TH202` で生成は
  されます（実測）。
- アンカーは形で選びます。`Baseline` は `ᠠ`／`ᠡ`／
  `ᠣ`／`ᠤ`／`ᠥ`／`ᠦ` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます。
  左部が280止まりの `ᠡ` でも、中央が −420 まで
  下りる `ᠥ` でも可）、下端380の `ᠢ` では `TH004`
  です（実測）。`CapHeight` は上端1650が
  `head.yMax` の `ᠠ` だけ可で、
  `Contour[0].Extremes.Top` の代替可です。上端1500の
  他は `TH004` で、`sCapHeight` は0のままです。
  `XHeight`／`Descender` は7種全て `TH004` です
  （`Descender` は −420 の `ᠥ` でも）。
  `HorizontalBar.Middle` は `ᠡ`／`ᠥ`／`ᠦ` で可
  （`Contour[0].Extremes.Bottom` の代替可）で、
  `ᠠ`／`ᠢ` は `TH068`、`ᠣ`／`ᠤ` は `TH004`、
  `VerticalPair.Leftmost` は7種全てで可で
  `Contour[0].Extremes.Left` の代替にもなります
  （実測）。例では全輪郭を `Extremes` の
  Left／Bottom／Top で拘束して扱いを揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'uni1820', 'uni1821', 'uni1822', 'uni1823', 'uni1824', 'uni1825', 'uni1826', 'space']`、
  `hmtx` は7文字とも (1200, 200)、`space` (512, 0)、
  命令長はグリフ順に26／26／14／14／26／14／14
  バイト、`head` 矩形 (100, −420, 1000, 1650)、
  `hhea` ascent／descent 1650／−420、
  `advanceWidthMax` 1200、出力に
  GSUB／GPOS／GDEF／COLR／CPAL／`vhea`／`vmtx`／
  `VORG` はありません。実シェーパでの文脈形選択・
  自由異体字セレクタ・母音分離子・ニルグ接続・縦書き
  配置・フォールバックと、ラスタライザでの見え方は
  未検証です。

### 2.31 チベット文字: 下接字の積み重ねは行われない `tibetan-letters.tsharp`

チベット文字は下接字の積み重ね・母音記号配置と
名前選びが罠です。
[`examples/tibetan-letters.tsharp`](../examples/tibetan-letters.tsharp)
は字面の `ཀ`／`ཁ`／`ག`／`གྷ`／`ང`／`ཅ`／`ཆ`
（ka／kha／ga／gha／nga／ca／cha）を輪郭
（[`examples/outline-tibetan.json`](../examples/outline-tibetan.json)）と
送り幅（7種とも1200、`space` 512）で宣言します。
`ཀ` は y = 1700 まで届き、`ག` の下端は350、`ཅ` の
中央の縦棒は y = −480 まで下ります。

```sh
python3 truesharp.py examples/tibetan-letters.tsharp \
  --outline-json examples/outline-tibetan.json \
  -o tibetan-letters.ttf
```

- 下接字の積み重ね・母音記号配置は行われません。
  7文字は U+0F40／U+0F41／U+0F42／U+0F43／U+0F44／
  U+0F45／U+0F46 へ入るだけで、出力に GSUB／GPOS／
  GDEF はないため下接字を基字の下へ積むこと、上下の
  母音記号の配置、結合字の形成、ハランタ
  （U+0F84）の適用、ツェク（U+0F0B）での音節区切りは
  このフォントでは行われません（実測）。他の形は
  別々に入り、`ཀ`／`ཁ`／下接 ka `ྐ`／下接 kha `ྑ`／
  下接 ga `ྒ`／母音記号 aa `ཱ`／i `ི`／u `ུ`／e `ེ`／
  o `ོ`／ハランタ `྄`／ツェク `་`／シャド `།`／
  オーム `ༀ`／数字ゼロ `༠`／`ཾ`／文字 a `ཨ` を
  並べると U+0F40／U+0F41／U+0F90／U+0F91／U+0F92／
  U+0F71／U+0F72／U+0F74／U+0F7A／U+0F7C／U+0F84／
  U+0F0B／U+0F0D／U+0F00／U+0F20／U+0F7E／U+0F68 へ
  入ります。文字列をグリフ名に書いても入らず、
  `ཀྐ`／`ཀི`／`ཀ྄`／`ཨོཾ`／`ཀ་ཀ`／ZWJ 付き文字列／
  `བཀ`／`རྒྱ` は `_0F40_0F90`／`_0F40_0F72`／
  `_0F40_0F84`／`_0F68_0F7C_0F7E`／`_0F40_0F0B_0F40`／
  `_0F40_200D_0F90` 等の死にグリフです（実測）。部品は
  別々に入り、積み重ね名は `ཀ`／`ྐ` の隣で死んだ
  まま共存します（実測）。
- 名前の罠は両方向です（実測）。`tibetanka` 等の
  文字・書体名、裸の転写 `ka`／`kha`／`ga` 等、
  `subjoinedka`／`halanta`／`tsheg`／`om` 等の
  下接字・母音記号名、`uni0F40`／`u0F40` は全て
  cmap に入らない死にグリフです。一方単独の母音文字
  `a`／`e`／`i`／`o`／`u` は ASCII へ入ります。`a` と
  字面 `ཨ` は共存し cmap に U+0061 と U+0F68 が
  並びます。数字名 `zero`〜`nine` は U+0030〜U+0039
  へ入りチベット数字ではありません。`period`／
  `comma`／`hyphen`／`asterisk`／`bar`／`slash` 等も
  U+002E／U+002C／U+002D／U+002A／U+007C／U+002F へ
  入ります。字面の7文字は上記のコードポイントへ
  入り（cmap は Format 4／12 とも8件、読み戻し実測）、
  post 名は `uni0F40` 等になります。
  `glyph("uni0F40")` と字面 `ཀ` の両宣言は post 名
  衝突で `TH050`、死に名前 `tibetanka` は `ཀ` と
  共存します（実測）。接尾辞付き字面 `ཀ.alt`／
  `ཀ.sub`／`ཀ.subjoined`／`ཀ.stack`／`ཀ.init`／
  `ཀ.medi`／`ཀ.fina`／`ཀ.vert` も入らず
  `_0F40.alt` 等になります（実測）。
- ブロックの残りも字面で入ります。チベット文字
  ブロックの割り当て済み211件（U+0F00〜U+0F47、
  U+0F49〜U+0F6C、U+0F71〜U+0F97、U+0F99〜U+0FBC、
  U+0FBE〜U+0FCC、U+0FCE〜U+0FDA）は入ります
  （実測）。割り当て有無は検査されず、未割り当ての
  隙間 U+0F48／U+0F6D／U+0F98／U+0FBD／U+0FCD／
  U+0FDB も入ります（実測）。送り幅は自動では付かず、
  `ཀ`／下接 ka `ྐ`／母音記号 i `ི`／ハランタ `྄`／
  ツェク `་`／数字ゼロ `༠` を `metrics` なしで
  幅800・lsb 150 の輪郭で宣言すると全て送り幅1100
  です（実測）。結合する下接字・母音記号・ハランタ
  にも送り幅0は付きません。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測では `ཀ`
  単独でどちらも0（下接 ka・母音記号 i・ツェク・
  シャド・オーム単独でも0／0）、`space` 単独で範囲
  ビット 0x1、ラテン `A` 単独で 0x1 とコードページ
  0x20000001 です（実測）。範囲ビットは `space` 由来
  です。
- `metrics` を全て省略しても生成されますが、
  非対称な `ཆ`（lsb／rsb 200／250）だけ送り幅が
  1200から1150へ落ちます（実測）。`ཆ` の送り幅
  4096は `TH202`、700は `TH201`＋`TH202` で生成は
  されます（実測）。
- アンカーは形で選びます。`Baseline` は `ཀ`／`ཁ`／
  `གྷ`／`ང`／`ཅ`／`ཆ` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます。
  左部が280止まりの `ཁ` でも、中央が −480 まで
  下りる `ཅ` でも可）、下端350の `ག` では `TH004`
  です（実測）。`CapHeight` は上端1700が
  `head.yMax` の `ཀ` だけ可で、
  `Contour[0].Extremes.Top` の代替可です。上端1550の
  他は `TH004` で、`sCapHeight` は0のままです。
  `XHeight`／`Descender` は7種全て `TH004` です
  （`Descender` は −480 の `ཅ` でも）。
  `HorizontalBar.Middle` は `ཁ`／`ཅ`／`ཆ` で可
  （`Contour[0].Extremes.Bottom` の代替可）で、
  `ཀ`／`ག` は `TH068`、`གྷ`／`ང` は `TH004`、
  `VerticalPair.Leftmost` は7種全てで可で
  `Contour[0].Extremes.Left` の代替にもなります
  （実測）。例では全輪郭を `Extremes` の
  Left／Bottom／Top で拘束して扱いを揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'uni0F40', 'uni0F41', 'uni0F42', 'uni0F43', 'uni0F44', 'uni0F45', 'uni0F46', 'space']`、
  `hmtx` は7文字とも (1200, 200)、`space` (512, 0)、
  命令長はグリフ順に26／26／14／14／26／14／14
  バイト、`head` 矩形 (100, −480, 1000, 1700)、
  `hhea` ascent／descent 1700／−480、
  `advanceWidthMax` 1200、出力に
  GSUB／GPOS／GDEF／COLR／CPAL はありません。
  実シェーパでの下接字の積み重ね・母音記号配置・
  結合字形成・ハランタ・ツェクでの音節区切り・
  フォールバックと、ラスタライザでの見え方は
  未検証です。

### 2.32 ラーオ文字: 前置母音の並べ替えは行われない `lao-letters.tsharp`

ラーオ文字は母音記号・声調記号の配置、前置母音の
並べ替えと名前選びが罠です。
[`examples/lao-letters.tsharp`](../examples/lao-letters.tsharp)
は字面の `ກ`／`ຂ`／`ຄ`／`ງ`／`ຈ`／`ນ`／`ມ`
（ko／kho sung／kho tam／ngo／co／no／mo）を輪郭
（[`examples/outline-lao.json`](../examples/outline-lao.json)）と
送り幅（7種とも1200、`space` 512）で宣言します。
`ກ` は y = 1680 まで届き、`ຄ` の下端は340、`ນ` の
中央の縦棒は y = −460 まで下ります。

```sh
python3 truesharp.py examples/lao-letters.tsharp \
  --outline-json examples/outline-lao.json \
  -o lao-letters.ttf
```

- 母音記号・声調記号の配置、前置母音の並べ替えは
  行われません。7文字は U+0E81／U+0E82／U+0E84／
  U+0E87／U+0E88／U+0E99／U+0EA1 へ入るだけで、
  出力に GSUB／GPOS／GDEF はないため上下の母音
  記号・声調記号の配置、記号の積み重ね、前置母音の
  並べ替え、am `ຳ` の分解・合成、ho no／ho mo
  `ໜ`／`ໝ` への置換、消去記号・ko la の適用、
  ZWSP での単語区切りはこのフォントでは行われません
  （実測）。他の形は別々に入り、`ກ`／`ຂ`／母音記号
  a `ະ`／aa `າ`／am `ຳ`／i `ິ`／ii `ີ`／u `ຸ`／
  uu `ູ`／e `ເ`／ei `ແ`／o `ໂ`／ay `ໃ`／ai `ໄ`／
  声調 mai ek `່`／mai tho `້`／消去記号 `໌`／
  ニッガヒータ `ໍ`／半母音記号 lo `ຼ`／ko la `ໆ`／
  省略記号 `ຯ`／数字ゼロ `໐`／ho no `ໜ`／ho mo
  `ໝ`／文字 o `ອ` を並べるとそれぞれの
  コードポイントへ入ります。文字列をグリフ名に
  書いても入らず、`ກາ`／`ກິ`／`ເກ`／`ກຳ`／`ກໍາ`／
  `ກ່`／`ຫນ`／`ຫຼ`／ZWJ 付き文字列は
  `_0E81_0EB2`／`_0E81_0EB4`／`_0EC0_0E81`／
  `_0E81_0EB3`／`_0E81_0ECD_0EB2`／`_0E81_0EC8`／
  `_0EAB_0E99`／`_0EAB_0EBC`／`_0E81_200D_0EB4` 等の
  死にグリフです（実測）。部品は別々に入り、文字列名は
  部品の隣で死んだまま共存します（実測）。
- 名前の罠は両方向です（実測）。`laoko` 等の文字・
  書体名、裸の転写 `ko`／`kho`／`ngo` 等、
  `vowelsignaa`／`maiek`／`niggahita`／`hono` 等の
  母音・記号名、`kip`、`uni0E81`／`u0E81` は全て
  cmap に入らない死にグリフです。キープ記号は字面
  `₭`（U+20AD）でだけ届きます。一方単独の母音文字
  `a`／`e`／`i`／`o`／`u` は ASCII へ入ります。`o` と
  字面 `ອ` は共存し cmap に U+006F と U+0EAD が
  並びます。数字名 `zero`〜`nine` は U+0030〜U+0039
  へ入りラーオ数字ではありません。`period`／
  `comma`／`hyphen`／`asterisk`／`bar`／`slash`／
  `ellipsis` 等も U+002E／U+002C／U+002D／U+002A／
  U+007C／U+002F／U+2026 へ入り、ラーオの省略記号
  `ຯ`（U+0EAF）ではありません。字面の7文字は上記の
  コードポイントへ入り（cmap は Format 4／12 とも
  8件、読み戻し実測）、post 名は `uni0E81` 等に
  なります。`glyph("uni0E81")` と字面 `ກ` の両宣言は
  post 名衝突で `TH050`、死に名前 `laoko` は `ກ` と
  共存します（実測）。接尾辞付き字面 `ກ.alt`／
  `ກ.mark`／`ກ.init`／`ກ.medi`／`ກ.fina`／
  `ກ.vert`／`ມ.alt` も入らず `_0E81.alt` 等になります
  （実測）。`ກ.alt` は字面 `ກ` と共存します。
- ブロックの残りも字面で入ります。ラーオ文字
  ブロックの割り当て済み83件（U+0E81〜U+0E82、
  U+0E84、U+0E86〜U+0E8A、U+0E8C〜U+0EA3、U+0EA5、
  U+0EA7〜U+0EBD、U+0EC0〜U+0EC4、U+0EC6、
  U+0EC8〜U+0ECE、U+0ED0〜U+0ED9、U+0EDC〜U+0EDF）
  は入ります（実測）。割り当て有無は検査されず、
  未割り当ての隙間 U+0E80／U+0E83／U+0E85／U+0E8B／
  U+0EA4／U+0EA6／U+0EBE／U+0EC5／U+0EC7／U+0ECF／
  U+0EDA も入ります（実測）。送り幅は自動では付かず、
  `ກ`／母音記号 i `ິ`／u `ຸ`／声調 mai ek `່`／
  aa `າ`／前置母音 e `ເ`／数字ゼロ `໐` を
  `metrics` なしで幅800・lsb 150 の輪郭で宣言すると
  全て送り幅1100です（実測）。結合する母音記号・
  声調記号にも送り幅0は付きません。U+200B（ZWSP）は
  字面で入りますが `zwsp` は入りません（実測）。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測では `ກ`
  単独でどちらも0（母音記号 i・声調 mai ek・
  省略記号・数字ゼロ・キープ記号単独でも0／0）、
  `space` 単独で範囲ビット 0x1、ラテン `A` 単独で
  0x1 とコードページ 0x20000001 です（実測）。
  範囲ビットは `space` 由来です。
- `metrics` を全て省略しても生成されますが、
  非対称な `ມ`（lsb／rsb 200／260）だけ送り幅が
  1200から1140へ落ちます（実測）。`ມ` の送り幅
  4096は `TH202`、700は `TH201`＋`TH202` で生成は
  されます（実測）。
- アンカーは形で選びます。`Baseline` は `ກ`／`ຂ`／
  `ງ`／`ຈ`／`ນ`／`ມ` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます。
  左部が260止まりの `ຂ` でも、中央が −460 まで
  下りる `ນ` でも可）、下端340の `ຄ` では `TH004`
  です（実測）。`CapHeight` は上端1680が
  `head.yMax` の `ກ` だけ可で、
  `Contour[0].Extremes.Top` の代替可です。上端1520の
  他は `TH004` で、`sCapHeight` は0のままです。
  `XHeight`／`Descender` は7種全て `TH004` です
  （`Descender` は −460 の `ນ` でも）。
  `HorizontalBar.Middle` は `ຂ`／`ນ`／`ມ` で可
  （`Contour[0].Extremes.Bottom` の代替可）で、
  `ກ`／`ຄ` は `TH068`、`ງ`／`ຈ` は `TH004`、
  `VerticalPair.Leftmost` は7種全てで可で
  `Contour[0].Extremes.Left` の代替にもなります
  （実測）。例では全輪郭を `Extremes` の
  Left／Bottom／Top で拘束して扱いを揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'uni0E81', 'uni0E82', 'uni0E84', 'uni0E87', 'uni0E88', 'uni0E99', 'uni0EA1', 'space']`、
  `hmtx` は7文字とも (1200, 200)、`space` (512, 0)、
  命令長はグリフ順に26／26／14／14／26／14／14
  バイト、`head` 矩形 (100, −460, 1000, 1680)、
  `hhea` ascent／descent 1680／−460、
  `advanceWidthMax` 1200、出力に
  GSUB／GPOS／GDEF／COLR／CPAL はありません。
  実シェーパでの上下母音記号・声調記号の配置と積み
  重ね、前置母音の並べ替え、am の分解、ho no／ho mo
  置換、消去記号、ko la、ZWSP での単語区切り、
  フォールバックと、ラスタライザでの見え方は
  未検証です。

### 2.33 クメール文字: 下接字（coeng）の結合は行われない `khmer-letters.tsharp`

クメール文字は下接字（coeng）の結合、母音記号の
配置と名前選びが罠です。
[`examples/khmer-letters.tsharp`](../examples/khmer-letters.tsharp)
は字面の `ក`／`ខ`／`គ`／`ង`／`ច`／`ន`／`ម`
（ka／kha／ko／ngo／ca／no／mo）を輪郭
（[`examples/outline-khmer.json`](../examples/outline-khmer.json)）と
送り幅（7種とも1200、`space` 512）で宣言します。
`ក` は y = 1720 まで届き、`គ` の下端は360、`ន` の
中央の縦棒は y = −420 まで下ります。

```sh
python3 truesharp.py examples/khmer-letters.tsharp \
  --outline-json examples/outline-khmer.json \
  -o khmer-letters.ttf
```

- 下接字（coeng）の結合、母音記号の配置は
  行われません。7文字は U+1780／U+1781／U+1782／
  U+1784／U+1785／U+1793／U+1798 へ入るだけで、
  出力に GSUB／GPOS／GDEF はないため coeng `្`＋
  後続子音の下接形化、上下・周囲の母音記号の配置、
  前置母音記号の並べ替え、音域転換記号
  muusikatoan／triisap、robat、消音記号
  toandakhiat の適用、lek too での語の反復、ZWSP
  での単語区切りはこのフォントでは行われません
  （実測）。他の形は別々に入り、`ក`／`ខ`／文字 qa
  `អ`／母音記号 aa `ា`／i `ិ`／ii `ី`／u `ុ`／
  uu `ូ`／e `េ`／ae `ែ`／ai `ៃ`／oo `ោ`／au `ៅ`／
  nikahit `ំ`／reahmuk `ះ`／muusikatoan `៉`／
  triisap `៊`／bantoc `់`／robat `៌`／
  toandakhiat `៍`／coeng `្`／khan `។`／
  camnuc pii kuuh `៖`／lek too `ៗ`／リエル記号
  `៛`／数字ゼロ `០`／固有母音 aq `឴`／aa `឵` を
  並べるとそれぞれのコードポイントへ入ります。
  文字列をグリフ名に書いても入らず、`កា`／`កិ`／
  `កេ`／`កំ`／`ក់`／`ក្ក`／`ក្ម`／`ក្រ`／`ក្កា`／
  ZWJ 付き文字列は `_1780_17B6`／`_1780_17B7`／
  `_1780_17C1`／`_1780_17C6`／`_1780_17CB`／
  `_1780_17D2_1780`／`_1780_17D2_1798`／
  `_1780_17D2_179A`／`_1780_17D2_1780_17B6`／
  `_1780_200D_17B7` 等の死にグリフです（実測）。
  部品は別々に入り、文字列名は部品の隣で死んだまま
  共存します（実測）。
- 名前の罠は両方向です（実測）。`khmerka` 等の文字・
  書体名、裸の転写 `ka`／`kha`／`ko` 等、
  `vowelsignaa`／`coeng`／`nikahit`／`robat` 等の
  母音・記号名、`riel`、`uni1780`／`u1780` は全て
  cmap に入らない死にグリフです。リエル記号は字面
  `៛`（U+17DB）でだけ届きます。一方単独の母音文字
  `a`／`e`／`i`／`o`／`u` は ASCII へ入ります。`a` と
  字面 `ា`、`o` と字面 `អ` は共存し cmap に
  U+0061 と U+17B6、U+006F と U+17A2 が並びます。
  数字名 `zero`〜`nine` は U+0030〜U+0039 へ入り
  クメール数字ではありません。`period`／`comma`／
  `hyphen`／`asterisk`／`bar`／`slash`／`colon` 等も
  U+002E／U+002C／U+002D／U+002A／U+007C／U+002F／
  U+003A へ入り、khan `។`（U+17D4）や
  camnuc pii kuuh `៖`（U+17D6）ではありません。
  字面の7文字は上記のコードポイントへ入り（cmap は
  Format 4／12 とも8件、読み戻し実測）、post 名は
  `uni1780` 等になります。`glyph("uni1780")` と字面
  `ក` の両宣言は post 名衝突で `TH050`、死に名前
  `khmerka` は `ក` と共存します（実測）。接尾辞付き
  字面 `ក.alt`／`ក.mark`／`ក.sub`／`ក.blwf`／
  `ក.pstf`／`ក.vert`／`ម.alt` も入らず `_1780.alt`
  等になります（実測）。`ក.alt` は字面 `ក` と
  共存します。
- ブロックの残りも字面で入ります。クメール文字
  ブロックの割り当て済み114件（U+1780〜U+17DD、
  U+17E0〜U+17E9、lek attak 記号 U+17F0〜U+17F9）は
  入ります（実測）。割り当て有無は検査されず、
  未割り当ての隙間 U+17DE／U+17DF／U+17EA〜U+17EF／
  U+17FA〜U+17FF も入ります（実測）。送り幅は自動では
  付かず、`ក`／母音記号 i `ិ`／u `ុ`／bantoc `់`／
  aa `ា`／前置母音 e `េ`／coeng `្`／数字ゼロ `០`
  を `metrics` なしで幅800・lsb 150 の輪郭で宣言すると
  全て送り幅1100です（実測）。結合する母音記号・
  bantoc・coeng にも送り幅0は付きません。U+200B
  （ZWSP）は字面で入りますが `zwsp` は入りません
  （実測）。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測では `ក`
  単独でどちらも0（母音記号 i・coeng・khan・
  数字ゼロ・リエル記号単独でも0／0）、`space` 単独で
  範囲ビット 0x1、ラテン `A` 単独で 0x1 と
  コードページ 0x20000001 です（実測）。
  範囲ビットは `space` 由来です。
- `metrics` を全て省略しても生成されますが、
  非対称な `ម`（lsb／rsb 200／240）だけ送り幅が
  1200から1160へ落ちます（実測）。`ម` の送り幅
  4096は `TH202`、700は `TH201`＋`TH202` で生成は
  されます（実測）。
- アンカーは形で選びます。`Baseline` は `ក`／`ខ`／
  `ង`／`ច`／`ន`／`ម` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます。
  左部が260止まりの `ខ` でも、中央が −420 まで
  下りる `ន` でも可）、下端360の `គ` では `TH004`
  です（実測）。`CapHeight` は上端1720が
  `head.yMax` の `ក` だけ可で、
  `Contour[0].Extremes.Top` の代替可です。上端1560の
  他は `TH004` で、`sCapHeight` は0のままです。
  `XHeight`／`Descender` は7種全て `TH004` です
  （`Descender` は −420 の `ន` でも）。
  `HorizontalBar.Middle` は `ខ`／`ន`／`ម` で可
  （`Contour[0].Extremes.Bottom` の代替可）で、
  `ក`／`គ` は `TH068`、`ង`／`ច` は `TH004`、
  `VerticalPair.Leftmost` は7種全てで可で
  `Contour[0].Extremes.Left` の代替にもなります
  （実測）。例では全輪郭を `Extremes` の
  Left／Bottom／Top で拘束して扱いを揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'uni1780', 'uni1781', 'uni1782', 'uni1784', 'uni1785', 'uni1793', 'uni1798', 'space']`、
  `hmtx` は7文字とも (1200, 200)、`space` (512, 0)、
  命令長はグリフ順に26／26／14／14／26／14／14
  バイト、`head` 矩形 (100, −420, 1000, 1720)、
  `hhea` ascent／descent 1720／−420、
  `advanceWidthMax` 1200、出力に
  GSUB／GPOS／GDEF／COLR／CPAL はありません。
  実シェーパでの coeng 下接結合、母音記号の配置と
  前置母音の並べ替え、音域転換記号、robat、消音
  記号、lek too の反復、ZWSP での単語区切り、
  フォールバックと、ラスタライザでの見え方は
  未検証です。

### 2.34 ミャンマー文字: kinzi・重ね・medial は行われない `myanmar-letters.tsharp`

ミャンマー文字は kinzi、virama の重ね、medial の
付着、母音記号の配置と名前選びが罠です。
[`examples/myanmar-letters.tsharp`](../examples/myanmar-letters.tsharp)
は字面の `က`／`ခ`／`ဂ`／`င`／`စ`／`န`／`မ`
（ka／kha／ga／nga／ca／na／ma）を輪郭
（[`examples/outline-myanmar.json`](../examples/outline-myanmar.json)）と
送り幅（7種とも1200、`space` 512）で宣言します。
`က` は y = 1720 まで届き、`ဂ` の下端は360、`န` の
中央の縦棒は y = −420 まで下ります。

```sh
python3 truesharp.py examples/myanmar-letters.tsharp \
  --outline-json examples/outline-myanmar.json \
  -o myanmar-letters.ttf
```

- kinzi・重ね・medial・母音記号の配置は
  行われません。7文字は U+1000／U+1001／U+1002／
  U+1004／U+1005／U+1014／U+1019 へ入るだけで、
  出力に GSUB／GPOS／GDEF はないため `င`＋asat＋
  virama の kinzi 化、virama での子音の重ね、asat
  での末子音消去、medial ya／ra／wa／ha の付着、
  上下・周囲の母音記号の配置、前置母音記号 e の
  並べ替え、anusvara／dot below／visarga の適用、
  ZWSP での単語区切りはこのフォントでは行われません
  （実測）。他の形は別々に入り、`က`／`ခ`／独立母音
  a `အ`／i `ဣ`／u `ဥ`／e `ဧ`／o `ဩ`／母音記号
  tall aa `ါ`／aa `ာ`／i `ိ`／ii `ီ`／u `ု`／
  uu `ူ`／e `ေ`／ai `ဲ`／anusvara `ံ`／dot below
  `့`／visarga `း`／virama `္`／asat `်`／medial
  ya `ျ`／ra `ြ`／wa `ွ`／ha `ှ`／great sa `ဿ`／
  数字ゼロ `၀`／little section `၊`／section `။`／
  aforementioned `၎`／genitive `၏` を並べると
  それぞれのコードポイントへ入ります。文字列を
  グリフ名に書いても入らず、`ကာ`／`ကိ`／`ကေ`／
  `ကံ`／`က့`／`က်`／`ကျ`／`ကြွ`／`ကော`／kinzi の
  `င်္က`／重ねの `က္က`／ZWJ 付き文字列は
  `_1000_102C`／`_1000_102D`／`_1000_1031`／
  `_1000_1036`／`_1000_1037`／`_1000_103A`／
  `_1000_103B`／`_1000_103C_103D`／`_1000_1031_102C`／
  `_1004_103A_1039_1000`／`_1000_1039_1000`／
  `_1000_200D_102D` 等の死にグリフです（実測）。
  部品は別々に入り、文字列名は部品の隣で死んだまま
  共存します（実測）。
- 名前の罠は両方向です（実測）。`myanmarka` 等の
  文字・書体名、裸の転写 `ka`／`kha`／`ga` 等、
  `vowelsignaa`／`virama`／`asat`／`medialya`／
  `kinzi` 等の母音・記号名、`kyat`、`uni1000`／
  `u1000` は全て cmap に入らない死にグリフです。
  一方単独の母音文字 `a`／`e`／`i`／`o`／`u` は
  ASCII へ入ります。`a` と字面 `အ`、`e` と `ဧ`、
  `i` と `ဣ`、`o` と `ဩ`、`u` と `ဥ` は共存し
  cmap に U+0061 と U+1021 等が並びます。数字名
  `zero`〜`nine` は U+0030〜U+0039 へ入り
  ミャンマー数字ではありません。`period`／`comma`／
  `hyphen`／`asterisk`／`bar`／`slash`／`colon` 等も
  U+002E／U+002C／U+002D／U+002A／U+007C／U+002F／
  U+003A へ入り、little section `၊`（U+104A）や
  section `။`（U+104B）ではありません。記号名の
  うち `section` だけは死なず U+00A7 へ入り、字面
  `။` と共存します（実測）。字面の7文字は上記の
  コードポイントへ入り（cmap は Format 4／12 とも
  8件、読み戻し実測）、post 名は `uni1000` 等に
  なります。`glyph("uni1000")` と字面 `က` の両宣言は
  post 名衝突で `TH050`、死に名前 `myanmarka` と
  `kyat` は `က` と共存します（実測）。接尾辞付き
  字面 `က.alt`／`က.mark`／`က.sub`／`က.blwf`／
  `က.pstf`／`က.vert`／`က.abvm`／`မ.alt` も入らず
  `_1000.alt` 等になります（実測）。`က.alt` は字面
  `က` と共存します。
- ブロックの残りも字面で入ります。ミャンマー文字
  ブロック U+1000〜U+109F の160件全て（未割り当ての
  隙間なし）は入ります（3回に分けて実測）。送り幅は
  自動では付かず、`က`／母音記号 i `ိ`／u `ု`／
  dot below `့`／aa `ာ`／前置母音 e `ေ`／virama
  `္`／asat `်`／medial ya `ျ`／数字ゼロ `၀` を
  `metrics` なしで幅800・lsb 150 の輪郭で宣言すると
  全て送り幅1100です（実測）。結合する母音記号・
  dot below・virama・asat・medial ya にも送り幅0は
  付きません。U+200B（ZWSP）は字面で入りますが
  `zwsp` は入りません（実測）。
- `OS/2` の `ulUnicodeRange` 0x00000001／0／0／0 と
  `ulCodePageRange` 0／0 について、分離実測では `က`
  単独でどちらも0（母音記号 i・virama・section `။`・
  数字ゼロ・shan exclamation 単独でも0／0）、
  `space` 単独で範囲ビット 0x1、ラテン `A` 単独で
  0x1 とコードページ 0x20000001 です（実測）。
  範囲ビットは `space` 由来です。
- `metrics` を全て省略しても生成されますが、
  非対称な `မ`（lsb／rsb 200／240）だけ送り幅が
  1200から1160へ落ちます（実測）。`မ` の送り幅
  4096は `TH202`、700は `TH201`＋`TH202` で生成は
  されます（実測）。
- アンカーは形で選びます。`Baseline` は `က`／`ခ`／
  `င`／`စ`／`န`／`မ` で受け付けられ（6種とも
  `Contour[0].Extremes.Bottom` の代わりに使えます。
  左部が260止まりの `ခ` でも、中央が −420 まで
  下りる `န` でも可）、下端360の `ဂ` では `TH004`
  です（実測）。`CapHeight` は上端1720が
  `head.yMax` の `က` だけ可で、
  `Contour[0].Extremes.Top` の代替可です。上端1560の
  他は `TH004` で、`sCapHeight` は0のままです。
  `XHeight`／`Descender` は7種全て `TH004` です
  （`Descender` は −420 の `န` でも）。
  `HorizontalBar.Middle` は `န`／`မ` で可
  （`Contour[0].Extremes.Bottom` の代替可）で、
  `က`／`ခ`／`ဂ` は `TH068`、`င`／`စ` は `TH004`、
  `VerticalPair.Leftmost` は7種全てで可で
  `Contour[0].Extremes.Left` の代替にもなります
  （実測）。例では全輪郭を `Extremes` の
  Left／Bottom／Top で拘束して扱いを揃えています。
- 読み戻し確認済み: グリフ順
  `['.notdef', 'uni1000', 'uni1001', 'uni1002', 'uni1004', 'uni1005', 'uni1014', 'uni1019', 'space']`、
  `hmtx` は7文字とも (1200, 200)、`space` (512, 0)、
  命令長はグリフ順に26／26／14／14／26／14／14
  バイト、`head` 矩形 (100, −420, 1000, 1720)、
  `hhea` ascent／descent 1720／−420、
  `advanceWidthMax` 1200、出力に
  GSUB／GPOS／GDEF／COLR／CPAL はありません。
  実シェーパでの kinzi、virama の重ね、asat の
  末子音、medial の付着、母音記号の配置と前置母音の
  並べ替え、anusvara／dot below／visarga、ZWSP での
  単語区切り、フォールバックと、ラスタライザでの
  見え方は未検証です。

### 2.35 シンハラ文字: al-lakuna の結合字・前置母音は行われない `sinhala-letters.tsharp`

シンハラ文字は al-lakuna の結合字、前置母音記号の並べ替え、母音
記号の配置と名前選びが罠です。
[`examples/sinhala-letters.tsharp`](../examples/sinhala-letters.tsharp)
は字面の `ක`／`ඛ`／`ග`／`ඞ`／`ච`／`න`／`ම`（ka／kha／ga／nga／ca／
na／ma）を輪郭（
[`examples/outline-sinhala.json`](../examples/outline-sinhala.json)）
と送り幅（7種とも1200、`space` 512）で宣言します。`ක` は y = 
1740 まで届き、`ග` の下端は380、`න` の中央の縦棒は y = −400 まで
下ります。

```sh
python3 truesharp.py examples/sinhala-letters.tsharp \
  --outline-json examples/outline-sinhala.json \
  -o sinhala-letters.ttf
```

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
  `ඁ`／al-lakuna `්`／lith 数字ゼロ `෦`／kunddaliya `෴` を並べる
  とそれぞれのコードポイントへ入ります。文字列をグリフ名に書いて
  も入らず、`කා`／`කි`／`කී`／`කු`／`කූ`／`කෙ`／`කේ`／`කෛ`／`කො`／
  `කෝ`／ZWJ 付き結合字 `ක්‍ෂ`／`ත්‍ර`／`ර්‍ක` 等は `_0D9A_0DCF`／
  `_0D9A_0DD2`／`_0D9A_0DD3`／`_0D9A_0DD4`／`_0D9A_0DD6`／
  `_0D9A_0DD9`／`_0D9A_0DDA`／`_0D9A_0DDB`／`_0D9A_0DDC`／
  `_0D9A_0DDD` 等の死にグリフです（実測）。部品は別々に入り、文
  字列名は部品の隣で死んだまま共存します（実測）。

- **名前の罠は両方向です（実測）。** `sinhalaka` 等の文字・書体
  名、裸の転写 `ka`／`kha`／`ga` 等、`aelapilla`／`kombuva`／
  `allakuna`／`repaya` 等の母音・記号名、`rupee`、`uni0D9A`／
  `u0D9A` は全て cmap に入らない死にグリフです。一方単独の母音文
  字 `a`／`e`／`i`／`o`／`u` は ASCII へ入ります。`a` と字面 `අ`、
  `e` と `එ`、`i` と `ඉ`、`o` と `ඔ`、`u` と `උ` は共存し cmap 
  に U+0061 と U+0D85 等が並びます。数字名 `zero`〜`nine` は 
  U+0030〜U+0039 へ入り lith 数字ではありません。`period`／
  `comma`／`hyphen`／`asterisk`／`bar`／`slash`／`colon` 等も 
  U+002E／U+002C／U+002D／U+002A／U+007C／U+002F／U+003A へ入り、
  kunddaliya `෴`（U+0DF4）ではありません。通貨名のうち `cent` だ
  けは死なず U+00A2 へ入り、字面 `ක` と共存します（実測）。字面
  の7文字は上記のコードポイントへ入り（cmap は Format 4／12 とも
  8件、読み戻し実測）、post 名は `uni0D9A` 等になります。
  `glyph("uni0D9A")` と字面 `ක` の両宣言は post 名衝突で `TH050`、
  死に名前 `sinhalaka` と `rupee` は `ක` と共存します（実測）。
  接尾辞付き字面 `ක.alt`／`ක.mark`／`ක.half`／`ක.blws`／`ක.abvs`／
  `ක.pstf`／`ක.pres`／`ම.alt` も入らず `_0D9A.alt` 等になります
  （実測）。`ක.alt` は字面 `ක` と共存します。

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
  範囲ビットは `space` 由来です。

- **`metrics` を全て省略しても生成されますが、** 全て省略しても
  警告なしで生成され、他の送り幅は再現されますが、非対称な `ම`（
  lsb／rsb 200／230）だけ送り幅が1200から1170へ落ちます（実測）。
  `ම` の送り幅4096は `TH202`、700は `TH201`＋`TH202` で生成はさ
  れます（実測）。

- **アンカーは形で選びます。** `Baseline` は `ක`／`ඛ`／`ඞ`／`ච`／
  `න`／`ම` で受け付けられ（6種とも `Contour[0].Extremes.Bottom` 
  の代替可。左部が y = 280 止まりの `ඛ` でも右縦棒が y = 0 に届
  くため可、中央が −400 まで下りる `න` でも両側の縦棒が y = 0 で
  終わるため可）、下端380で吊り下がる `ග` では `TH004` です（実
  測）。`CapHeight` は上端1740が `head.yMax` になる `ක` だけ受け
  付け（`Contour[0].Extremes.Top` の代替可）、上端1580の他は 
  `TH004` で、`sCapHeight` は0のままです。`XHeight`／`Descender`
  は7種全て `TH004` です（`Descender` は −400 の `න` でも）。
  `HorizontalBar.Middle` は `න`／`ම` で可（
  `Contour[0].Extremes.Bottom` の代替可）で、`ක`／`ඛ`／`ග` は 
  `TH068`、`ඞ`／`ච` は `TH004`、`VerticalPair.Leftmost` は7種全
  てで可で `Contour[0].Extremes.Left` の代替にもなります（実測）。
  例では全輪郭を `Extremes` の Left／Bottom／Top で拘束して扱い
  を揃えています。

- **読み戻し確認済み:** グリフ順 
  `['.notdef', 'uni0D9A', 'uni0D9B', 'uni0D9C', 'uni0D9E', 'uni0DA0', 'uni0DB1', 'uni0DB8', 'space']`、
  `hmtx` は7文字とも (1200, 200)、`space` (512, 0)、命令長はグリ
  フ順に26／26／14／14／26／14／14バイト、`head` 矩形 (100, −400
  , 1000, 1740)、`hhea` ascent／descent 1740／−400、
  `advanceWidthMax` 1200、出力に GSUB／GPOS／GDEF／COLR／CPAL は
  ありません。実シェーパでの al-lakuna 結合字（ZWJ 有無とも）、
  rakaransaya／yansaya／repaya、前置母音記号の並べ替えと二部構成
  母音記号、母音記号の配置、anusvaraya／visargaya／candrabindu、
  フォールバックと、ラスタライザでの見え方は未検証です。

### 2.36 マラヤーラム文字: chandrakkala の結合字・chillu は行われない `malayalam-letters.tsharp`

マラヤーラム文字は chandrakkala の結合字、chillu 形成、dot reph、前
置母音記号の並べ替え、母音記号の配置と名前選びが罠です。
[`examples/malayalam-letters.tsharp`](../examples/malayalam-letters.tsharp) は字面の `ക`／`ഖ`／`ഗ`／`ങ`／
`ച`／`ന`／`മ`（ka／kha／ga／nga／ca／na／ma）を輪郭（
[`examples/outline-malayalam.json`](../examples/outline-malayalam.json)）と送り幅（7種とも1200、`space`
512）で宣言します。`ക` は y = 1740 まで届き、`ഗ` の下端は380、`ന` の
中央の縦棒は y = −400 まで下ります。

```sh
python3 truesharp.py examples/malayalam-letters.tsharp \
  --outline-json examples/outline-malayalam.json \
  -o malayalam-letters.ttf
```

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

読み戻して確認した値: グリフ順は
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

### 2.37 チェロキー文字: 大小変換・音節分解は行われない `cherokee-letters.tsharp`

チェロキー文字は大文字・小文字が別コードポイントで、小文字の置き場所が2
ブロックに分かれることと名前選びが罠です。[`examples/cherokee-letters.tsharp`](../examples/cherokee-letters.tsharp)
は字面の `Ꭰ`／`Ꭱ`／`Ꭲ`／`Ꭳ`／`Ꭴ`／`Ꭵ`／`Ꭶ`（a／e／i／o／u／v／ga）を輪郭
（[`examples/outline-cherokee.json`](../examples/outline-cherokee.json)）
と送り幅（7種とも1200、`space` 512）で宣言します。`Ꭰ` は y = 1740 まで届
き、`Ꭲ` の下端は380、`Ꭵ` の中央の縦棒は y = −400 まで下ります。

```sh
python3 truesharp.py examples/cherokee-letters.tsharp \
  --outline-json examples/outline-cherokee.json \
  -o cherokee-letters.ttf
```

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

### 2.38 ベンガル文字: 結合字・repha・前置母音記号は行われない `bengali-letters.tsharp`

ベンガル文字は virama による結合字・repha、前置母音記号の並べ替え、二部
構成母音記号と nukta 合成がシェーピング側の仕事であることと、名前選びが
罠です。[`examples/bengali-letters.tsharp`](../examples/bengali-letters.tsharp)
は字面の `অ`／`আ`／`ক`／`র`／`ি`／`্`／`ড়`（a／aa／ka／
ra／母音記号 i／virama／rra）を輪郭
（[`examples/outline-bengali.json`](../examples/outline-bengali.json)）
と送り幅（7種とも1200、`space` 512）で宣言します。`অ` は y = 1740 まで
届き、`ক` の下端は380、`্` の中央の縦棒は y = −400 まで下ります。

```sh
python3 truesharp.py examples/bengali-letters.tsharp \
  --outline-json examples/outline-bengali.json \
  -o bengali-letters.ttf
```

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


### 2.39 グジャラート文字: 結合字・repha・前置母音記号は行われない `gujarati-letters.tsharp`

グジャラート文字は virama
による結合字・repha、前置母音記号の並べ替え、二部構成母音記号と nukta
列がシェーピング側の仕事であることと、名前選びが罠です。[`examples/gujarati-letters.tsharp`](../examples/gujarati-letters.tsharp)
は字面の `અ`／`આ`／`ક`／`ર`／`િ`／`્`／`ળ`（a／aa／ka／ra／母音記号
i／virama／lla）を輪郭（[`examples/outline-gujarati.json`](../examples/outline-gujarati.json)）と送り幅（7種とも1200、`space`
512）で宣言します。`અ` は y = 1740 まで届き、`ક` の下端は380、`્`
の中央の縦棒は y = −400 まで下ります。

```sh
python3 truesharp.py examples/gujarati-letters.tsharp \
  --outline-json examples/outline-gujarati.json \
  -o gujarati-letters.ttf
```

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


### 2.40 グルムキー文字: 結合字・pairin 形・前置母音記号は行われない `gurmukhi-letters.tsharp`

グルムキー文字は virama による結合字・pairin（下接）形、前置母音記号（si
hari）の並べ替え、addak による重子音、tippi／bindi の配置と nukta 列がシ
ェーピング側の仕事であることと、名前選びが罠です。
[`examples/gurmukhi-letters.tsharp`](../examples/gurmukhi-letters.tsharp)
は字面の `ਅ`／`ਆ`／`ਕ`／`ਰ`／`ਿ`／`੍`／`ੱ`（a／aa／ka／ra／母音記号 i／v
irama／addak）を輪郭（
[`examples/outline-gurmukhi.json`](../examples/outline-gurmukhi.json)）
と送り幅（7種とも1200、`space` 512）で宣言します。`ਅ` は y = 1740 まで届
き、`ਕ` の下端は380、`੍` の中央の縦棒は y = −400 まで下ります。

```sh
python3 truesharp.py examples/gurmukhi-letters.tsharp \
  --outline-json examples/outline-gurmukhi.json \
  -o gurmukhi-letters.ttf
```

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


### 2.41 オリヤー文字: 結合字・下接形・前置母音記号は行われない `oriya-letters.tsharp`

オリヤー文字は virama による結合字・下接形（phala）、前置母音記号の並べ替え
、二部構成母音記号の分割・配置、candrabindu／anusvara／visarga の配置と nukt
a 列がシェーピング側の仕事であることと、名前選びが罠です。
[`examples/oriya-letters.tsharp`](../examples/oriya-letters.tsharp)
は字面の `ଅ`／`ଆ`／`କ`／`ର`／`ି`／`୍`／`ଡ଼`（a／aa／ka／ra／母音記号 i／virama／rra）を輪郭（
[`examples/outline-oriya.json`](../examples/outline-oriya.json)）
と送り幅（7種とも1200、`space` 512）で宣言します。`ଅ` は y = 1720 まで届き、`କ` の下端は360、`୍` の中央の縦棒は y = −380 まで下ります。

```sh
python3 truesharp.py examples/oriya-letters.tsharp \
  --outline-json examples/outline-oriya.json \
  -o oriya-letters.ttf
```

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

### 2.42 タミル文字: 結合字・前置母音記号は行われない `tamil-letters.tsharp`

タミル文字は virama（pulli）による結合字（Grantha の ksha・sri 含む）、
前置母音記号の並べ替え、二部構成母音記号の分割・配置、akh 列と au length
 mark 列がシェーピング側の仕事であることと、名前選びが罠です。[`examples
/tamil-letters.tsharp`](../examples/tamil-letters.tsharp) は字面の `அ`／
`ஆ`／`க`／`ர`／`ி`／`்`／`ற`（a／aa／ka／ra／母音記号 i／virama／rra）を
輪郭（[`examples/outline-tamil.json`](../examples/outline-tamil.json)）
と送り幅（7種とも1200、`space` 512）で宣言します。`அ` は y = 1720 まで届
き、`க` の下端は360、`்` の中央の縦棒は y = −380 まで下ります。

```sh
python3 truesharp.py examples/tamil-letters.tsharp \
  --outline-json examples/outline-tamil.json \
  -o tamil-letters.ttf
```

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


### 2.43 カンナダ文字: 結合字・母音記号の並べ替えは行われない `kannada-letters.tsharp`

カンナダ文字は virama による結合字（ksha・jna・arkavattu 含む）、母音記
号の並べ替え・分解／合成・配置、anusvara／visarga の配置がシェーピング側
の仕事であることと、名前選びが罠です。[`examples/kannada-letters.tsharp`
](../examples/kannada-letters.tsharp) は字面の `ಅ`／`ಆ`／`ಕ`／`ರ`／`ಿ`／
`್`／`ಱ`（a／aa／ka／ra／母音記号 i／virama／rra）を輪郭（[`examples/out
line-kannada.json`](../examples/outline-kannada.json)）と送り幅（7種とも
1200、`space` 512）で宣言します。`ಅ` は y = 1740 まで届き、`ಕ` の下端は3
40、`್` の中央の縦棒は y = −360 まで下ります。

```sh
python3 truesharp.py examples/kannada-letters.tsharp \
  --outline-json examples/outline-kannada.json \
  -o kannada-letters.ttf
```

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

### 2.44 テルグ文字: 結合字・母音記号の並べ替えは行われない `telugu-letters.tsharp`

テルグ文字は virama による結合字（下接形 vattu、ksha・jna 含む）、母音記
号の並べ替え・分解／合成・配置、anusvara／visarga の配置がシェーピング側
の仕事であることと、名前選びが罠です。[`examples/telugu-letters.tsharp`]
(../examples/telugu-letters.tsharp) は字面の `అ`／`ఆ`／`క`／`ర`／`ి`／`్
`／`ఱ`（a／aa／ka／ra／母音記号 i／virama／rra）を輪郭（[`examples/outli
ne-telugu.json`](../examples/outline-telugu.json)）と送り幅（7種とも1200
、`space` 512）で宣言します。`అ` は y = 1720 まで届き、`క` の下端は320、
`్` の中央の縦棒は y = −340 まで下ります。

```sh
python3 truesharp.py examples/telugu-letters.tsharp \
  --outline-json examples/outline-telugu.json \
  -o telugu-letters.ttf
```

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

### 2.45 シリア文字: 結合形の選択・母音点の配置は行われない `syriac-letters.tsharp`

シリア文字は結合形（初期形・中間形・末尾形・孤立形）の選択、lamadh-alaph
合字、母音点・硬軟点の配置、右から左への並べ替えがシェーピング側の仕事で
あることと、名前選びが罠です。[`examples/syriac-letters.tsharp`](../exam
ples/syriac-letters.tsharp) は字面の `ܐ`／`ܒ`／`ܕ`／`ܘ`／`ܤ`／`ܰ`／`݁`（
alaph／beth／dalath／waw／final semkath／pthaha above／qushshaya）を輪郭
（[`examples/outline-syriac.json`](../examples/outline-syriac.json)）と
送り幅（7種とも1200、`space` 512）で宣言します。`ܐ` は y = 1720 まで届き
、`ܕ` の下端は320、`݁` の中央の縦棒は y = −340 まで下ります。

```sh
python3 truesharp.py examples/syriac-letters.tsharp \
  --outline-json examples/outline-syriac.json \
  -o syriac-letters.ttf
```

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

### 2.46 ター�ナ文字: fili の配置・sukun の配置は行われない `thaana-letters.tsharp`

ター�ナ文字は母音記号（fili）の上下配置、sukun の配置、alifu を母音の担い手
にする合成、右から左への並べ替えがシェーピング側の仕事であることと、名前選び
が罠です。[`examples/thaana-letters.tsharp`](../examples/thaana-letters.tsha
rp) は字面の `ހ`／`ށ`／`ނ`／`ބ`／`ަ`／`ި`／`ް`（haa／shaviyani／noonu／baa／
abafili／ibifili／sukun）を輪郭（[`examples/outline-thaana.json`](../example
s/outline-thaana.json)）と送り幅（7種とも1200、`space` 512）で宣言します。`ހ
` は y = 1720 まで届き、`ނ` の下端は320、`ް` の中央の縦棒は y = −340 まで下
ります。

```sh
python3 truesharp.py examples/thaana-letters.tsharp \
  --outline-json examples/outline-thaana.json \
  -o thaana-letters.ttf
```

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

### 2.47 ンンコ文字: 結合形の選択・声調記号の配置は行われない `nko-letters.tsharp`

ンンコ文字は結合形の選択、声調記号・鼻音化記号の配置、右から左への並べ替えが
シェーピング側の仕事であることと、名前選びが罠です。[`examples/n
ko-letters.tsharp`](../examples/nko-le
tters.tsharp) は字面の
`ߊ`／`ߓ`／`ߞ`／`ߟ`／`߫`／`߲`／`ߴ`（letter
a／ba／ka／la／combining short high
tone／combining nasalization mark／high
tone apostrophe）を輪郭（[`examples/outline
-nko.json`](../examples/outline-nko.js
on)）と送り幅（7種とも1200、`space`
512）で宣言します。`ߊ` は y = 1720 まで届き、`ߞ`
の下端は320、`ߴ` の中央の縦棒は y = −340 まで下ります。

```sh
python3 truesharp.py examples/nko-letters.tsharp \
  --outline-json examples/outline-nko.json \
  -o nko-letters.ttf
```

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

### 2.48 オガム文字: 幹線への接続・縦書き配置は行われない `ogham-letters.tsharp`

オガム文字は幹線への接続、羽根印による囲み、縦書き配置がシェーピング・配置側
の仕事であることと、名前選びが罠です。[`examples/ogham-le
tters.tsharp`](../examples/ogham-lette
rs.tsharp) は字面の
` `／`ᚁ`／`ᚂ`／`ᚅ`／`ᚐ`／`᚛`／`᚜`（space
mark／letter beith／letter luis／letter
nion／letter ailm／feather mark／reversed
feather mark）を輪郭（[`examples/outline-og
ham.json`](../examples/outline-ogham.j
son)）と送り幅（7種とも1200、`space`
512）で宣言します。`ᚁ` は y = 1720 まで届き、` `
の下端は320、`᚜` の中央の縦棒は y = −340 まで下ります。

```sh
python3 truesharp.py examples/ogham-letters.tsharp \
  --outline-json examples/outline-ogham.json \
  -o ogham-letters.ttf
```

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

### 2.49 ティフィナグ文字: 子音結合子による結合・区切り印の扱いは行われない `tifinagh-letters.tsharp`

ティフィナグ文字は子音結合子による結合、区切り印の扱い、唇音化記号の配置
がシェーピング・配置側の仕事であることと、名前選びが罠です。[`examples/t
ifinagh-letters.tsharp`](../examples/tifinagh-letters.tsharp) は字面の `
ⴰ`／`ⴱ`／`ⴳ`／`ⴻ`／`ⵉ`／`⵰`／`⵿`（letter ya／letter yab／letter yag／let
ter yey／letter yi／separator mark／consonant joiner）を輪郭（[`examples
/outline-tifinagh.json`](../examples/outline-tifinagh.json)）と送り幅（7
種とも1200、`space` 512）で宣言します。`ⴱ` は y = 1720 まで届き、`ⴰ` の
下端は320、`⵿` の中央の縦棒は y = −340 まで下ります。

```sh
python3 truesharp.py examples/tifinagh-letters.tsharp \
  --outline-json examples/outline-tifinagh.json \
  -o tifinagh-letters.ttf
```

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

### 2.50 グラゴル文字: 大文字・小文字の対応付け・結合文字の配置は行われない `glagolitic-letters.tsharp`

グラゴル文字は大文字・小文字の対応付け、結合グラゴル文字の配置がシェーピ
ング・配置側の仕事であることと、名前選びが罠です。[`examples/glagolitic-
letters.tsharp`](../examples/glagolitic-letters.tsharp) は字面の `Ⰰ`／`ⰰ
`／`Ⰳ`／`ⰳ`／`Ⱄ`／`Ⱔ`／`ⱘ`（capital letter azu／small letter azu／capita
l letter glagoli／small letter glagoli／capital letter slovo／capital le
tter small yus／small letter big yus）を輪郭（[`examples/outline-glagoli
tic.json`](../examples/outline-glagolitic.json)）と送り幅（7種とも1200、
`space` 512）で宣言します。`ⰰ` は y = 1720 まで届き、`Ⰰ` の下端は320、`ⱘ
` の中央の縦棒は y = −340 まで下ります。

```sh
python3 truesharp.py examples/glagolitic-letters.tsharp \
  --outline-json examples/outline-glagolitic.json \
  -o glagolitic-letters.ttf
```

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

## 3. Modify: 既存フォントへヒンティングを追加する

[`examples/hint-H.tsharp`](../examples/hint-H.tsharp) は、
既存フォントのグリフ `H` に拘束を2つ追加する例です。

```text
glyph("H") {
  VerticalPair.Leftmost.AlignToGrid();
  Baseline.AlignToGrid();
}
```

```sh
python3 truesharp.py examples/hint-H.tsharp \
  --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf \
  -o DejaVuSans-hinted.ttf
# ok: examples/hint-H.tsharp -> DejaVuSans-hinted.ttf (modify, N bytes)
```

- `--input-font` があると Modify になります。入力フォントは
  上書きされず、出力先を入力と同じパスにすると使用法エラーに
  なります。
- 既定のモード `keep-append` は、既存のヒンティング命令を
  保持して追加します。対象外のグリフやテーブルは保持規則
  （仕様 5.7.5）に従います。入力フォントとのバイト同一性は
  保証しません。
- 対象グリフが入力フォントに無いと `TH071`、指定方法間で
  食い違うと `TH072` です。非対応形式（CFF／TTC／WOFF／
  可変フォント等）は `TH070` です。
- `--check` は Modify でも実生成経路を通して検証し、出力
  ファイルだけ作りません（弱い検査ではありません）。

セレクタが字形に合わないこともあります。例えば円弧の
オーバーシュートで `Baseline` の帯域から外れる字形では
`TH004`（候補なし）や `TH067`（候補が一意でない）が出ます。
その場合は診断の具体策が示す代替（`Contour[i].Extremes.*` や
`unsafe(RawPoints)` の `raw_pt(...)`）を検討してください。
セレクタ抽出は実在グリフで重く、性能保証はありません。
フォント全体への一括適用は実用にならない水準です。

### 3.1 replace モードと孤立参照

既存命令を置き換える場合は `--mode replace` です。

```sh
python3 truesharp.py examples/hint-H.tsharp \
  --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf \
  --mode replace -o DejaVuSans-replaced.ttf
```

ただし replace は無条件には通りません。保持される既存命令が
置換対象（fpgm／cvt、割当が戻る Storage）を参照していない
ことを静的走査で証明できた範囲だけ受理し、証明できない
場合は `TH073` で拒否します。素の実フォントで一部グリフだけ
replace すると、たいていここで止まります。

そのときの進め方は次の順です。

1. まず列挙だけする（出力ファイルは作られません。参照が
   残れば終了コード 1、無ければ 0）。

   ```sh
   python3 truesharp.py examples/hint-H.tsharp \
     --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf \
     --mode replace --list-references
   ```

   参照保持コードの全件と、設定へ貼れる
   `[[modify.glyphs]]` 対象リストが出ます。

2. 対象リストを設定へ貼って、参照グリフの命令除去を
   明示する（宣言の無い指定グリフは、replace では既存命令の
   明示除去として扱われます）。設定の書き方は第5節。

3. あるいは `--auto-remove-referencing-glyphs` で自動除去を
   明示オプトインする。原因が全て glyph 命令 replace の
   参照グリフである場合だけ除去し、除去した gid を報告
   します。保持 prep／fpgm の参照は解消できず、その場合は
   部分除去せず `TH073` です。

参照命令自体の自動書き換えは、健全性を証明できないため
未実装です。到達不能な参照も列挙・除去対象になるなど、
判定は保守側です。

### 3.2 複数グリフへまとめて追加する: `modify-capitals.tsharp`（必須用途3）

1グリフの `hint-H.tsharp` に慣れたら、複数グリフを1ソースに
書けます。[`examples/modify-capitals.tsharp`](../examples/modify-capitals.tsharp)
は `H`／`I`／`E`／`L` へ同じ形の拘束（左ステム、必要なら
右ステム、`Baseline`、`CapHeight`）を追加する例です。

```sh
python3 truesharp.py examples/modify-capitals.tsharp \
  --input-font /usr/share/fonts/truetype/dejavu/DejaVuSans.ttf \
  -o DejaVuSans-capitals.ttf
```

- 既定の `keep-append` では、対象グリフの既存命令列が保たれ、
  その後ろへ新しい命令が追加されます。対象外グリフと
  グリフ順は保持規則に従います（DejaVu Sans で読み戻して
  確認済み）。
- セレクタ抽出は書体依存です。このソースは DejaVu Sans と
  DejaVu Sans Bold で成功しますが、DejaVu Serif と
  DejaVu Sans Mono では `TH067` で止まります。書体を替えたら
  まず `--check` で通るか確かめ、止まったら診断の具体策に
  従ってセレクタを絞ってください。
- 抽出は実グリフで重く、4グリフでも数秒かかります。
  対象を増やすほど線形以上に効いてくるため、フォント全体への
  一括適用は実用になりません。必要なグリフだけを対象に
  してください。

## 4. 計算を書く: `.trs` と `compute`

拡張子 `.trs` は `.tsharp` の短形で、同一言語です。
[`examples/compute.trs`](../examples/compute.trs) は、
ヒンティングの中で計算を回す例です。

```text
tape<int, 8> t;
fpgm {
  fn dbl(p: int) -> int { return p * 2; }
}
prep {
  t[0] = dbl(21);
}
glyph("H") {
  VerticalPair.Leftmost.AlignToGrid();
  Baseline.AlignToGrid();
  compute {
    var x: int = t[0] + 1;
    while (x > 0) { x = x - 1; }
  }
}
```

- `tape<int, 8> t;` は要素型と長さを持つメモリ（Storage）です。
- `fpgm` ブロックに関数、`prep` ブロックに初期化を書きます。
- グリフ内の `compute` ブロックで `while` 等の制御構文が
  使えます。静的幾何拘束（`AlignToGrid` 等）は `compute` の
  中には書けません（`TH056`）。グリフ直下に書きます。
- 再帰呼出は禁止（`TH019`）で、停止性は保証されません。
  Storage・スタック・命令数等の物理上限を超えると診断で
  止まります（黙って切り捨てません）。

```sh
python3 truesharp.py examples/compute.trs --check
```

型は `int`／`bool`／`funits`／`px`／`frames` 等の物理次元を
区別します。単位の不一致は原則 `TH104` ですが、注釈も
アンカーも無い Modify 直接 API 等の素通りが残っています
（残 FAIL。ソース経路の通常の書き方では型注釈を付けるのが
安全です）。

### 4.1 計算結果で字形を動かす: `turing-sieve.trs`（必須用途1）

[`examples/turing-sieve.trs`](../examples/turing-sieve.trs) は、
計算を「回すだけ」で終わらせず、結果をグリフの変位として
観測できる形にした例です。

```sh
python3 truesharp.py examples/turing-sieve.trs -o sieve.ttf
python3 truesharp.py examples/turing-sieve.trs \
  --outline-json examples/outline-H.json -o sieve.ttf
```

流れは3段階です。

1. `prep` で `tape<int, 33>` 上にエラトステネスの篩を回します
   （入れ子の `for` と `if`。`sieve[i] = 1` が素数候補です）。
2. グリフ `H` の `compute` で `while` ループとビット演算
   （関数 `is_odd` の `p & 1`）により32未満の奇素数を数え、
   結果をテープの結果スロット `sieve[32]` へ書き戻します。
3. `VerticalPair.Rightmost.Inner.ShiftX(cast<px>(count % 3))`
   で、個数（10）から決まる 1px の変位を右ステム内側辺へ
   与えます。`cast<px>(...)` が `int` から `px` への明示変換
   です。

変位量の対応付けは実演用であり、タイポグラフィ上の推奨では
ありません。要点は、変数・テープ・分岐・ループ・非再帰関数・
整数／ビット演算という計算一式が、フォントのヒンティング
命令の中で実行される形にコンパイルされることです。再帰は
禁止（`TH019`）で、停止性は保証されません。無限ループを
書けばレンダリング時に止まらなくなるため、ループの終了条件は
自分で保証してください。

## 5. 設定ファイルで繰り返しを省く

入力フォントやモードが固定なら、`truesharp.toml` に書いて
おけます。カレントディレクトリとソースのディレクトリから
上方探索されます。雛形は
[`examples/truesharp.toml.example`](../examples/truesharp.toml.example)
です。

```toml
# truesharp.toml（プロジェクトのルートに置く）
[modify]
input  = "fonts/DejaVuSans.ttf"
output = "build/DejaVuSans-hinted.ttf"
mode   = "keep-append"
```

```sh
python3 truesharp.py hint-H.tsharp
```

- 優先順位は CLI 引数 ＞ 設定ファイル ＞ 既定値です。
  真偽値フラグは `--no-check` のように否定形で設定の `true`
  を上書きできます。
- 相対パスは設定ファイルのディレクトリ基準です（実行時の
  カレントディレクトリ基準ではありません）。
- 未知キー・型不正・列挙値不正は、キー名と候補付きで
  終了コード 2 になります。黙って無視されません。
- `--config PATH` で明示指定、`--no-config` で無効化できます。
  意図しない設定を拾っていないか不安なときは `--no-config`
  か `--format json`（使った設定パスが `config` に入ります）で
  確認してください。
- 対象グリフのリストは `[[modify.glyphs]]` で書けます
  （`unicode`／`name`／`gid`、併記した場合は一致が必須で
  不一致は `TH072`、不在は `TH071`）。ソース宣言はその
  部分集合でなければならず、外れると `TH073` です。

全項目は [`cli-reference.md`](cli-reference.md) の設定節に
あります。

## 6. 診断の読み方

わざと壊したソースで見てみます。

```sh
printf 'glyph("A") { Nope.AlignToGrid(); }\n' > bad.tsharp
python3 truesharp.py --no-config bad.tsharp -o bad.ttf
echo $?
```

```text
bad.tsharp:1:14: error: TH004 UndefinedSelector [geometry]
  glyph("A") { Nope.AlignToGrid(); }
               ^
  説明: 指定されたトポロジー要素がグリフ内に存在しない
  修正提案: セレクタ名の綴りと、そのトポロジー要素がグリフ内に存在するか確認してください（存在しない要素は指定できません）。
  具体策: その要素が輪郭に無い場合は、Contour[i].Extremes.* または unsafe(RawPoints) の raw_pt(...) で直接指定できます。
```

終了コードは 1 です。1行目が `ファイル:行:列: error: コード
名前 [フェーズ]`、続けてソース行とキャレット、`説明:` が
仕様 7.1 節の本文、`修正提案:` が直し方、`具体策:` が文脈で
確定できる場合の具体的な代替案です。致命的エラーは最初に
確定した1件で止まり、出力は生成されません。警告のみの場合は
出力が生成され、終了コードは 0 です。

機械処理する場合は `--format json` を使います。標準出力に
1オブジェクトが出て、診断は `diagnostics` 配列に入ります。

```sh
python3 truesharp.py --no-config --format json bad.tsharp -o bad.ttf
```

よく出るコードだけ先に挙げます（全94コードの説明は CLI が
表示します）。

| コード | 意味 | まず見ること |
|---|---|---|
| `TH001` | 構文エラー | キャレット位置の前後 |
| `TH004` | セレクタ候補なし | 綴り、その要素が字形にあるか |
| `TH067` | セレクタ候補が一意でない | 代替セレクタの具体策 |
| `TH070` | 非対応フォント形式・輪郭スキーマ違反 | CFF／可変／UPEM 等 |
| `TH071` | 対象グリフが見つからない | グリフ名・unicode・輪郭項目 |
| `TH072` | グリフ指定が曖昧・不一致 | 併記した指定同士 |
| `TH073` | Modify の競合・孤立参照 | `--list-references` の列挙 |
| `TH104` | 型不一致 | 単位（funits／px／int 等） |
| `TH238` | `stab select = All` の命令数上限リスク（警告） | 完走保証ではない点 |

終了コードは 0 成功（警告可）／1 コンパイル診断／2 使用法・
I/O・設定／3 内部エラーです。3 が出たら `--verbose` で
トレースバックを表示できます。それは想定外の経路なので、
再現ソースと一緒に記録してください。

### スクリプトから使う（標準入力と JSON）

ソースは標準入力からも読めます（`-o` が必須。
`--check`／`--list-references` では不要）。
`--format json` は成功・診断・使用法エラーのいずれでも
標準出力へ1オブジェクトを出すので、スクリプトでは
終了コードと合わせて `ok`／`diagnostics` の `severity` を
見てください（警告のみでは終了コード 0 のままです）。

```sh
cat examples/hello.tsharp | \
  python3 truesharp.py --no-config --format json - -o hello.ttf
# {"version": "...", "ok": true, "diagnostics": [],
#  "config": null, "profile": "standalone",
#  "source": "<stdin>", "output": "hello.ttf",
#  "glyphs": ["A"], "bytes": 968}
```

バイト数は入力と版で変わります。JSON スキーマの項目細部は
診断契約面の凍結外であり、互換版で変わり得ます
（終了コードと診断コードIDの意味は凍結範囲です。項目一覧は
[`cli-reference.md`](cli-reference.md)）。意図しない
`truesharp.toml` を拾っていないかは `config` フィールドで
確認でき、切り分けには `--no-config` を使います。

## 7. 次に読むもの

- [`cli-reference.md`](cli-reference.md) — 全オプションと設定項目
- [`examples.md`](examples.md) — 各 example の説明と確認範囲
- [`../LIMITATIONS.md`](../LIMITATIONS.md) — 制限の網羅一覧
- [`../spec/truesharp-spec-7.1.0.md`](../spec/truesharp-spec-7.1.0.md)
  — 言語仕様（正式版 7.1.0、2026-12-30宣言。
  保証範囲と保証外範囲の明記あり）
- [`../STATUS.md`](../STATUS.md) — 残 FAIL の台帳。
  「できそうに見える」ことと「保証されている」ことの区別は
  ここが正です
