# compiler135 系統C 報告（例・チュートリアル・FAQ）

beta2 保守モード。既存例が文字（直線 `H`／`A`、曲線
`O`、小文字 `i`／`p`、複合 `Aacute`）中心だったため、
重複しない実用例として約物（`period`／`comma`／
`hyphen`）の例を1件追加し、実際に CLI で実行し出力
フォントを fontTools で読み戻して確認したものだけを
文書化した。編集範囲は `examples/`・`docs/`・
`MANIFEST.in`・`setup.py` の例リスト追随、
`test_compiler135_examples_c.py`（新規）と本報告のみ。
コード本体・`diag_catalog.py`・`truesharp.py`・
`modify/`・仕様・STATUS・LIMITATIONS は触っていない。
版番号は上げていない。GA・凍結・完了宣言ではない。
push・ZIP・統合報告更新・統合回帰はしていない。

## 追加した例（1件＋輪郭JSON 1件）

### `examples/punctuation.tsharp`＋`examples/outline-punctuation.json`

実演用の図形輪郭で、`period` はベースラインに座る四角
（x = 150〜450、y = 0〜300）、`comma` は同じ頭に
y = −300 まで下がる尾を付けた多角形（x = 100〜450）、
`hyphen` は y = 600〜800 に浮く横棒（x = 100〜700）。
約物専用セレクタは無く、Y 軸アンカーはグリフごとに
違う: `period` は `Baseline`、`comma` は
`Contour[0].Extremes.Bottom`／`.Top`、`hyphen` は
`HorizontalBar.Middle`（実輪郭での使用例はこれが初。
従来は `hello.tsharp` のプレースホルダのみ）。送り幅は
`metrics` で明示（`period`／`comma` とも600、
`hyphen` 800、`space` 512）。

```sh
python3 truesharp.py --no-config examples/punctuation.tsharp \
  --outline-json examples/outline-punctuation.json \
  -o /tmp/c135/punctuation.ttf
# ok: ... (standalone, 1104 bytes), exit 0、警告なし
```

読み戻し確認（SHA-256 `57c7776e…`）:

- グリフ順 `['.notdef', 'period', 'comma', 'hyphen', 'space']`
- 外接矩形 `period` (150, 0, 450, 300)、
  `comma` (100, −300, 450, 300)、
  `hyphen` (100, 600, 700, 800)、命令列16／14／25バイト
- `hmtx`: `period = (600, 150)`、`comma = (600, 100)`、
  `hyphen = (800, 100)`、`space = (512, 0)`
- cmap Format 4／12 とも
  `{U+0020: space, U+002C: comma, U+002D: hyphen, U+002E: period}`
- `head` 矩形 (100, −300, 924, 1400)、`hhea`
  ascent／descent 1400／−300、`OS/2`
  `sTypoAscender`／`sTypoDescender` 1400／−300、
  `usWinAscent`／`usWinDescent` 1400／300、
  `sxHeight`／`sCapHeight` はどちらも0。ascent と
  xMax 924 は約物（最高点は `hyphen` 上端800）ではなく
  自動 `.notdef` 由来
- 全体チェックサム `0xB1B0AFBA`

## 文書の追記・同期

- `examples/README.md`: 一覧へ2件追加。
- `docs/examples.md`: 一覧へ2件追加、
  `punctuation.tsharp と outline-punctuation.json` 節を
  新設（実行コマンド、読み戻し値、下表の実測）。
- `docs/tutorial.md`: 第2.9節「約物: グリフごとに違う
  軸アンカー」を新設（既存の節番号は不変）。
- `docs/faq.md`: 「約物（`period`／`comma`／`hyphen`）で
  詰まる」を新設。
- `MANIFEST.in`／`setup.py`: examples include 行と
  `EXAMPLES` リストへ2件追随（例リストのみ）。
  `examples/` 実ファイル20件（README 含む）＝
  MANIFEST 記載20件、`EXAMPLES` 19件＝実ファイルから
  README を除いた19件、を機械照合で確認した
  （`test_compiler135_examples_c.py` に固定）。

## 文書に書いた挙動の実測一覧

すべて本系統で実際に発火・読み戻しして確認した
（変種ソースは `/tmp` で実行し、例ファイル自体は
成功形のみを置いている）:

| 確認した挙動 | 結果 |
|---|---|
| `punctuation` 本体 | exit 0、警告なし、読み戻し値は上記のとおり |
| `comma` へ `Baseline` | `TH004`、exit 1。実測行: 帯域 0±20、最近辺 −300／300（両側とも280外） |
| `hyphen` へ `Baseline` | `TH004`、exit 1。最近辺600（帯域上限より580上） |
| `period`／`comma`／`hyphen` へ `CapHeight`（`H` 未宣言） | いずれも `TH004`、exit 1。中心は自動 `.notdef` の ymax 1400、最近辺300／300／800 |
| `HorizontalBar.Top`／`.Bottom`（`hyphen`） | `TH014`、exit 1（メンバーは `Middle` のみ。具体策が `Extremes.Top`／`.Bottom` を案内） |
| `hyphen` へ `Extremes.Left`＋`.Bottom` のみ | exit 0（960バイト） |
| `period`＋字面 `"."` の両宣言 | `TH040`、exit 1（同一コードポイント重複） |
| 字面名 `"."`／`","`／`"-"` のみで宣言 | exit 0、cmap は U+002E／U+002C／U+002D へ同じくバインド |
| `metrics` 全省略 | exit 0、送り幅 `period` 600／`comma` 550／`hyphen` 800（`rsb` は `lsb` と同値に補完） |
| `period` へ `Extremes.Left` のみ | `TH002`、exit 1（Y 軸未拘束。文書には書いていない） |

文書では、ラスタライザでの描画が未検証であることを
例ファイル・`docs/examples.md`・チュートリアルに
明記した。輪郭が実演用の図形であり描かれた字形でない
ことも明記した。

## テスト・既存例の再実行（回帰確認）

- 新規 `test_compiler135_examples_c.py`: 22/22 PASS
  （本体の読み戻し値、`TH004`／`TH014`／`TH040` の
  発火、`metrics` 省略時の補完、例リスト機械照合、
  4文書への記載）。
- 全例を `--no-config` で再実行し、すべて exit 0 を
  確認した: `hello`、`standalone-H`（`--outline-json` と
  `--outline-font` の両方）、`font-metrics`、
  `explicit-points`、`compose-acute`、`round-O`、
  `lowercase-i-p`、`punctuation`（新規）、`hint-ppem`、
  `compute --check`、`turing-sieve`（実輪郭。未宣言
  `space` の輪郭項目を無視する旨の note が出るが警告
  ではなく exit 0。従来どおり）、`hint-H` と
  `modify-capitals`（DejaVu Sans への Modify）。
- 梱包追随の確認として `test_compiler9_sdist.py` を
  単独実行し 14/14 PASS（sdist 内の相対リンク103件が
  全て解決、wheel は runtime-only のまま56ファイル＝
  従来54＋新規例2件）。統合回帰全体は統合担当の範囲で
  本系統では未実行。

## 申し送り・残制限

- **診断の不審点（バグ候補、本系統では未修正）**:
  `Baseline`／`CapHeight` の `TH004` で、直前の文が
  `Contour[0].Extremes.Left.AlignToGrid();` だと
  `具体策:` 行が「`Extremes.Left.AlignToGrid` の `Left`
  は既知のメンバーではありません。もしかして
  `Leftmost` ですか」と、実際は有効な `Extremes.Left`
  を誤って咎める形を実測した（`comma`／`hyphen` の
  `Baseline`、`period`／`comma`／`hyphen` の
  `CapHeight` の計5形）。文順を入れ替えて
  `Baseline` を先に書くと具体策は通常の案内に戻る。
  `実測:` 行自体は正しい。FAQ にはこの具体策の文言を
  引用していない。根本修正はバグ修正系統の範囲と
  考える。
- 新規例は Standalone＋輪郭JSONでのみ確認した。
  `--outline-font` で実書体の約物輪郭を借りる形と、
  Modify で実書体の約物へ同じ拘束を付ける形は置いて
  いない（実測していないため文書化していない）。
  セレクタ抽出は書体依存であり、実書体では `TH004`／
  `TH067` になり得る。特に実書体の `comma` は曲線で
  水平辺の有無が本例の多角形と異なり得るため、
  `Baseline` の可否を一般化できない。
- 他の約物（`colon`／`semicolon`／引用符／括弧等）は
  扱っていない。分離輪郭を持つ約物は小文字 `i` の点と
  同じく輪郭ごとの両軸アンカーが要るはずだが、未実測
  のため文書化していない。
- 生成フォントの描画（ラスタライザでの見え方）は
  確認していない。確認範囲は CLI の終了コード・診断と
  fontTools 読み戻し（輪郭・命令列長・cmap・hmtx・
  `head`／`hhea`／`OS/2`・チェックサム）までである。
- 既存の残 FAIL・既知制限は `LIMITATIONS.md` のとおり
  残る。本系統の変更で解消したものはない。
