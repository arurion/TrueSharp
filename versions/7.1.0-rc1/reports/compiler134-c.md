# compiler134 系統C 報告（例・チュートリアル・FAQ）

beta2 保守モード。既存例が大文字（直線 `H`／`A`、曲線
`O`）中心だったため、重複しない実用例として小文字
（`i` の分離した点＋ `p` のディセンダー）の例を1件追加し、
実際に CLI で実行し出力フォントを fontTools で読み戻して
確認したものだけを文書化した。編集範囲は `examples/`・
`docs/`・`MANIFEST.in`・`setup.py` の例リスト追随と本報告
のみ。コード本体・`diag_catalog.py`・`truesharp.py`・
`modify/`・仕様・STATUS・LIMITATIONS は触っていない。
版番号は上げていない。GA・凍結・完了宣言ではない。
push・ZIP・統合報告更新・統合回帰はしていない。

## 追加した例（1件＋輪郭JSON 1件）

### `examples/lowercase-i-p.tsharp`＋`examples/outline-lowercase.json`

実演用の矩形輪郭で、`i` はステム（x = 400〜700、
y = 0〜1000。上が x-height）と分離した点の輪郭
（y = 1250〜1550）、`p` は y = −500 まで下がるステムと
ボウル（y = 0〜1000）・カウンター輪郭。送り幅は
`metrics` で明示（`i` advance 1100／lsb 400／rsb 400、
`p` advance 1300／lsb 100／rsb 100、`space` advance 512）。

```sh
python3 truesharp.py --no-config examples/lowercase-i-p.tsharp \
  --outline-json examples/outline-lowercase.json -o /tmp/lowercase.ttf
# ok: ... (standalone, 1120 bytes), exit 0、警告なし
```

読み戻し確認（SHA-256 `0fa46655…`）:

- グリフ順 `['.notdef', 'i', 'p', 'space']`
- `i` は2輪郭・8頂点（輪郭終端 `[3, 7]`）、外接矩形
  (400, 0, 700, 1550)、命令列26バイト
- `p` は2輪郭・10頂点（輪郭終端 `[5, 9]`）、外接矩形
  (100, −500, 1200, 1000)、命令列47バイト
- `hmtx`: `i = (1100, 400)`、`p = (1300, 100)`、
  `space = (512, 0)`
- cmap Format 4／12 とも
  `{U+0020: space, U+0069: i, U+0070: p}`
- `head` 矩形 (100, −500, 1200, 1550)、`hhea`
  ascent／descent 1550／−500、`OS/2`
  `sTypoAscender`／`sTypoDescender` 1550／−500、
  `usWinAscent`／`usWinDescent` 1550／500、
  `sxHeight`／`sCapHeight` はどちらも0
- 全体チェックサム `0xB1B0AFBA`

## 文書の追記・同期

- `examples/README.md`: 一覧へ2件追加。
- `docs/examples.md`: 一覧へ2件追加、
  `lowercase-i-p.tsharp と outline-lowercase.json` 節を
  新設（実行コマンド、読み戻し値、下表の実測）。
- `docs/tutorial.md`: 第2.8節「小文字: 分離した点と
  ディセンダー」を新設（既存の節番号は不変）。
- `docs/faq.md`: 「小文字（`i` の点・`p` の
  ディセンダー）で詰まる」を新設。あわせて `TH002` 節へ、
  下記「申し送り」のグリフ名表示の実測注意を追記。
- `MANIFEST.in`／`setup.py`: examples include 行と
  `EXAMPLES` リストへ2件追随（例リストのみ）。
  `examples/` 実ファイル17件＝`EXAMPLES` 17件＝
  MANIFEST 記載17件、を機械照合で確認した。編集した
  4文書の相対リンク切れも0件。

## 文書に書いた挙動の実測一覧

すべて本系統で実際に発火・読み戻しして確認した
（変種ソースは `/tmp` で実行し、例ファイル自体は
成功形のみを置いている）:

| 確認した挙動 | 結果 |
|---|---|
| `lowercase-i-p` 本体 | exit 0、警告なし、読み戻し値は上記のとおり |
| `XHeight.AlignToGrid()`（`p`） | `TH004`、exit 1（未知のセレクタ。`CapHeight` への「もしかして」付き） |
| `Descender.AlignToGrid()`（`p`） | `TH004`、exit 1（未知のセレクタ） |
| `i` へ `VerticalPair.Leftmost` のみ＋`Baseline` | `TH067`、exit 1（ステムと点の x 範囲が同じで候補が一意でない） |
| `i` へ `VerticalPair.Rightmost`（点は Extremes 拘束済み） | `TH067`、exit 1 |
| `i` 各輪郭へ Extremes Left＋Bottom のみ | exit 0（984バイト） |
| `i` ステム Left＋`Baseline`、点 Left＋Bottom | exit 0（988バイト。`Baseline` はステム下辺を拘束） |
| `i` ステム Left＋`CapHeight`、点 Left＋Bottom | `TH002`、exit 1（`CapHeight` は点側を拘束しステムのY軸が未拘束） |
| `i` ステム Left＋Bottom、点 Left のみ＋`CapHeight` | exit 0（988バイト。`CapHeight` が点のY軸アンカーになることを確認） |
| `p` へ `VerticalPair.Leftmost`＋`Baseline` のみ | `TH002`、exit 1（カウンター未拘束） |
| `p` 上記＋カウンター Extremes Left＋Bottom | exit 0（1012バイト） |
| `p` 単独宣言で `CapHeight` 追加 | `TH004`、exit 1。実測行: 帯域 1400±20（中心は自動 `.notdef` の ymax）、最近辺1000 |
| `i`＋`p` 宣言で `p` へ `CapHeight` | `TH004`、exit 1。実測行: 帯域 1550±20（中心は宣言グリフ `i` の ymax）、最近辺1000（下限より530下） |
| `i` へ `HorizontalBar.Middle`（ステム Left、点 Extremes 拘束済み） | exit 0（996バイト。文書には書いていない） |

文書では、ラスタライザでの描画が未検証であることを
例ファイル・`docs/examples.md`・チュートリアルに明記した。
輪郭が実演用の矩形であり描かれた字形でないことも明記した。

## 既存例の再実行（回帰確認）

全例を `--no-config` で再実行し、すべて exit 0 を
確認した: `hello`、`standalone-H`（`--outline-json` と
`--outline-font` の両方）、`font-metrics`、
`explicit-points`、`compose-acute`、`round-O`、
`lowercase-i-p`（新規）、`hint-ppem`、`compute --check`、
`turing-sieve`（実輪郭。未宣言 `space` の輪郭項目を
無視する旨の note が出るが警告ではなく exit 0。
従来どおり）、`hint-H` と `modify-capitals`
（DejaVu Sans への Modify）。

梱包追随の確認として `test_compiler9_sdist.py` を単独実行し
14/14 PASS（sdist 内の相対リンク100件が全て解決、wheel は
runtime-only のまま54ファイル＝従来52＋新規例2件）。
統合回帰全体は統合担当の範囲で本系統では未実行。

## 申し送り・残制限

- **診断の不審点（バグ候補、本系統では未修正）**:
  `TH002` の `具体策:` 行に出るグリフ名が、実際に
  未拘束のグリフではなくソース末尾の宣言を指す形を
  実測した。カウンター未拘束の `p` の後ろに
  `glyph("space") {}` があると「グリフ `space` で
  未拘束」と表示され、宣言順を入れ替える（`space` を
  先、`p` を後）と正しく `p` と表示された。点未拘束の
  `i` の後ろに拘束済みの `p` がある形でも `p` と表示
  された（3形で再現）。FAQ の `TH002` 節には現行挙動
  として注意書きを入れたが、根本修正はバグ修正系統の
  範囲と考える。修正されたら FAQ の注意書きは削除が
  望ましい。
- 新規例は Standalone＋輪郭JSONでのみ確認した。
  `--outline-font` で実書体の `i`／`p` 輪郭を借りる形と、
  Modify で実書体の小文字へ同じ拘束を付ける形は置いて
  いない（実測していないため文書化していない）。
  セレクタ抽出は書体依存であり、実書体では `TH004`／
  `TH067` になり得る。特に実書体の `i` は点とステムの
  x 範囲がずれる場合があり、`VerticalPair` の可否は
  本例の矩形輪郭での結果を一般化できない。
- 生成フォントの描画（ラスタライザでの見え方）は
  確認していない。確認範囲は CLI の終了コード・診断と
  fontTools 読み戻し（輪郭・命令列長・cmap・hmtx・
  `head`／`hhea`／`OS/2`・チェックサム）までである。
- 既存の残 FAIL・既知制限は `LIMITATIONS.md` のとおり
  残る。本系統の変更で解消したものはない。
