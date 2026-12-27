# compiler138 系統C 報告（例・チュートリアル・FAQ）

beta2 保守モード。既存例がラテン文字（直線 `H`／`A`、
曲線 `O`、小文字 `i`／`p`、spacing 複合 `Aacute`）・約物
（`period`／`comma`／`hyphen`）・数字（等幅ライニング
`one`／`seven`）・全角かな（`あ`／`ー`）中心だったため、
重複しない実用例として結合記号（`acutecomb` U+0301／
`gravecomb` U+0300、送り幅0・原点左のインク）の例を
1件追加し、実際に CLI で実行し出力フォントを fontTools で
読み戻して確認したものだけを文書化した。編集範囲は
`examples/`・`docs/`・`MANIFEST.in`・`setup.py` の例リスト
追随、`test_compiler138_examples_c.py`（新規）と本報告のみ。
コード本体（`diag_catalog.py`・`truesharp.py`・
`cli_config.py`・`outline_input.py`）・仕様・STATUS・
LIMITATIONS は触っていない。版番号は上げていない。
GA・凍結・完了宣言ではない。push・ZIP・統合回帰は
していない。

## 追加した例（1件＋輪郭JSON 1件）

### `examples/combining-marks.tsharp`＋`examples/outline-marks.json`

実演用の平行四辺形輪郭で、`acutecomb`／`gravecomb` とも
x = −700〜−100、y = 1250〜1550（原点の左、基底文字の上に
来る位置）は描かれた字形ではない。結合の仕組みは
送り幅0を明示してペンを進めず、インクを原点左へ描く
ことだけである。名前は AGL の結合名で、cmap は
U+0301／U+0300 へバインドされる（既存 `compose-acute` の
spacing `acute` U+00B4 とは別物）。アンカーは両グリフとも
`Contour[0].Extremes.Left`／`.Bottom`／`.Top`。

```sh
python3 truesharp.py --no-config examples/combining-marks.tsharp \
  --outline-json examples/outline-marks.json \
  -o /tmp/c138/final/combining-marks.ttf
# ok: ... (standalone, 1064 bytes), exit 0、警告なし
```

読み戻し確認（SHA-256 `a358e0b4…`）:

- グリフ順 `['.notdef', 'acutecomb', 'gravecomb', 'space']`
- 外接矩形は両方とも (−700, 1250, −100, 1550)、
  命令列14／14バイト
- `hmtx`: `acutecomb = (0, -700)`、`gravecomb = (0, -700)`、
  `space = (512, 0)`
- cmap Format 4／12 とも
  `{U+0020: space, U+0300: gravecomb, U+0301: acutecomb}`
- `head` 矩形 (−700, 0, 924, 1550)（xMin は記号の左端、
  xMax・yMin は自動 `.notdef` 由来）、`hhea`
  ascent／descent 1550／0、`OS/2`
  `sTypoAscender`／`sTypoDescender` 1550／0、
  `usWinAscent`／`usWinDescent` 1550／0、
  `sxHeight`／`sCapHeight` はどちらも0
- 出力テーブルに GPOS／GDEF は無い（マーク付着の
  位置決めは生成されない）
- 全体チェックサム `0xB1B0AFBA`

## 文書の追記・同期

- `examples/README.md`: 一覧へ2件追加。
- `docs/examples.md`: 一覧へ2件追加、
  `combining-marks.tsharp と outline-marks.json` 節を
  新設（実行コマンド、読み戻し値、下表の実測）。
- `docs/tutorial.md`: 第2.12節「結合記号: 送り幅0と
  原点左のインク」を新設（既存の節番号は不変）。
- `docs/faq.md`: 「結合記号（`acutecomb`／`gravecomb`）で
  詰まる」を新設（全角かな節の後、複合グリフ節の前）。
- `MANIFEST.in`／`setup.py`: examples include 行と
  `EXAMPLES` リストへ2件追随（例リストのみ）。
  `examples/` 実ファイル26件（README 含む）＝
  MANIFEST 記載26件、`EXAMPLES` 25件＝実ファイルから
  README を除いた25件、を機械照合で確認した
  （`test_compiler138_examples_c.py` に固定）。

## 文書に書いた挙動の実測一覧

すべて本系統で実際に発火・読み戻しして確認した
（変種ソースは `/tmp` で実行し、例ファイル自体は
成功形のみを置いている）:

| 確認した挙動 | 結果 |
|---|---|
| `combining-marks` 本体 | exit 0、警告なし、読み戻し値は上記のとおり |
| `metrics` 全省略 | exit 0、警告なし、送り幅両方とも600（spacing 化） |
| `advance = 0` のみ明示 | exit 0、警告なし、`hmtx` (0, −700) |
| `rsb = 300`（幾何 rsb 100 と不一致） | exit 0、警告 `TH201`＋`TH202` |
| 送り幅512＋負の lsb | exit 0、警告 `TH201`＋`TH202` |
| インクを正の x（100〜700）＋送り幅0 | exit 0、警告なし（後続に重なる形でも通る） |
| 宣言名 `acute`＋送り幅0 | exit 0、cmap は spacing の U+00B4 |
| 字面の結合文字（U+0301）を名前に | exit 0、U+0301 へバインド、post 名 `uni0301` |
| `acutecomb`＋字面の両宣言 | `TH040`、exit 1（重複バインド） |
| `Baseline` | `TH004`、exit 1（帯域 0±20、最近辺 y = 1250） |
| `VerticalPair.Leftmost` | `TH004`、exit 1（垂直ステム対なし） |
| `HorizontalBar.Middle` | `TH004`、exit 1（横棒として抽出されない） |

文書では、基底文字＋結合記号のシェーピングと
ラスタライザでの描画が未検証であること、GPOS／GDEF が
無くマーク付着の位置決めが生成されないことを例ファイル・
`docs/examples.md`・チュートリアル・FAQ に明記した。
輪郭が実演用の図形であり描かれた字形でないことも明記した。

## テスト・既存例の再実行（回帰確認）

- 新規 `test_compiler138_examples_c.py`: 29/29 PASS
  （本体の読み戻し値と GPOS／GDEF 不在、`metrics` 省略・
  `advance = 0` のみ・誤 `rsb`・正の送り幅・正の x の
  インクの挙動、`acute`／字面名の cmap、`TH040`／
  `TH004`×3 の発火、例リスト機械照合、4文書への記載）。
- 全例を文書記載のコマンドで `--no-config` 再実行し、
  すべて exit 0 を確認した: `hello`、`standalone-H`
  （`--outline-json` と `--outline-font` の両方）、
  `font-metrics`、`explicit-points`、`compose-acute`、
  `round-O`、`lowercase-i-p`、`punctuation`、
  `tabular-digits`、`fullwidth-kana`、
  `combining-marks`（新規）、`hint-ppem`、
  `compute --check`、`turing-sieve`（実輪郭。未宣言
  `space` の輪郭項目を無視する旨の note が出るが警告では
  なく exit 0。従来どおり）、`hint-H` と
  `modify-capitals`（DejaVu Sans への Modify）。
- 梱包追随の確認として `test_compiler9_sdist.py` を
  単独実行し 14/14 PASS（sdist 内の相対リンク112件が
  全て解決、wheel は runtime-only のまま62ファイル＝
  従来60＋新規例2件）。統合回帰全体は統合担当の範囲で
  本系統では未実行。

## 申し送り・残制限

- 新規例は Standalone＋輪郭JSONでのみ確認した。
  `--outline-font` で実書体の結合記号輪郭を借りる形と、
  Modify で実書体の結合記号へ同じ拘束を付ける形は置いて
  いない（実測していないため文書化していない）。
  セレクタ抽出は書体依存であり、実書体では `TH004`／
  `TH067` になり得る。
- 他の結合記号（下付きの結合記号、重ね打ち、結合用
  囲み記号等）や、基底文字側のアンカー、OpenType の
  `mark`／`mkmk` フィーチャとしての付着は扱っていない。
  出力に GPOS／GDEF が無いことは読み戻しで確認したが、
  シェーパー側の既定配置（基底文字幅への追随等）は
  未実測のため文書化していない。
- 生成フォントの描画（ラスタライザでの見え方、基底文字＋
  結合記号の実際の組版）は確認していない。確認範囲は
  CLI の終了コード・診断と fontTools 読み戻し（輪郭・
  命令列長・cmap・hmtx・`head`／`hhea`／`OS/2`・
  テーブル一覧・チェックサム）までである。
- 既存の残 FAIL・既知制限は `LIMITATIONS.md` のとおり
  残る。本系統の変更で解消したものはない。
