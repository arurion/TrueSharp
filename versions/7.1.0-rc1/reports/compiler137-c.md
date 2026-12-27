# compiler137 系統C 報告（例・チュートリアル・FAQ）

beta2 保守モード。既存例がラテン文字（直線 `H`／`A`、
曲線 `O`、小文字 `i`／`p`、複合 `Aacute`）・約物
（`period`／`comma`／`hyphen`）・数字（等幅ライニング
`one`／`seven`）中心だったため、重複しない実用例として
全角かな（`あ` U+3042／`ー` U+30FC、送り幅＝UPEM）の
例を1件追加し、実際に CLI で実行し出力フォントを
fontTools で読み戻して確認したものだけを文書化した。
編集範囲は `examples/`・`docs/`・`MANIFEST.in`・
`setup.py` の例リスト追随、`test_compiler137_examples_c.py`
（新規）と本報告のみ。コード本体（`diag_catalog.py`・
`truesharp.py`・`cli_config.py`・`outline_input.py`）・
仕様・STATUS・LIMITATIONS は触っていない。版番号は
上げていない。GA・凍結・完了宣言ではない。
push・ZIP・統合回帰はしていない。

## 追加した例（1件＋輪郭JSON 1件）

### `examples/fullwidth-kana.tsharp`＋`examples/outline-kana.json`

実演用の多角形輪郭で、`あ`（十字型の輪郭 x = 200〜1850、
y = 0〜1800＋分離した塊の第2輪郭）と `ー`（x = 200〜1850、
y = 950〜1150 の横棒）は描かれた字形ではない。全角の
約束事として送り幅を `unitsPerEm` と同じ2048に固定し、
インク幅1650を lsb 200／rsb 198 で内側に置く。名前は
ソース・輪郭JSONとも字面で書き、出力 post 名は
`uni3042`／`uni30FC` になる。アンカーは `あ` が
`Contour[0].Extremes.Left`＋`Baseline`＋
`Contour[0].Extremes.Top`＋第2輪郭用の
`Contour[1].Extremes.Left`／`.Bottom`、`ー` が
`Contour[0].Extremes.Left`＋`HorizontalBar.Middle`。

```sh
python3 truesharp.py --no-config examples/fullwidth-kana.tsharp \
  --outline-json examples/outline-kana.json \
  -o /tmp/c137/final/fullwidth-kana.ttf
# ok: ... (standalone, 1124 bytes), exit 0、警告なし
```

読み戻し確認（SHA-256 `f0b5facc…`）:

- グリフ順 `['.notdef', 'uni3042', 'uni30FC', 'space']`
- 外接矩形 `uni3042` (200, 0, 1850, 1800)、
  `uni30FC` (200, 950, 1850, 1150)、命令列28／25バイト
- `hmtx`: `uni3042 = (2048, 200)`、`uni30FC = (2048, 200)`、
  `space = (512, 0)`、`head.unitsPerEm` 2048
- cmap Format 4／12 とも
  `{U+0020: space, U+3042: uni3042, U+30FC: uni30FC}`
- `head` 矩形 (100, 0, 1850, 1800)（xMin 100 は自動
  `.notdef` 由来）、`hhea` ascent／descent 1800／0、
  `OS/2` `sTypoAscender`／`sTypoDescender` 1800／0、
  `usWinAscent`／`usWinDescent` 1800／0、
  `sxHeight`／`sCapHeight` はどちらも0
- 全体チェックサム `0xB1B0AFBA`

## 文書の追記・同期

- `examples/README.md`: 一覧へ2件追加。
- `docs/examples.md`: 一覧へ2件追加、
  `fullwidth-kana.tsharp と outline-kana.json` 節を
  新設（実行コマンド、読み戻し値、下表の実測）。
- `docs/tutorial.md`: 第2.11節「全角かな: 送り幅＝UPEM
  と字面名」を新設（既存の節番号は不変）。
- `docs/faq.md`: 「全角かな（`あ`／`ー`）で詰まる」を
  新設（数字節の後、複合グリフ節の前）。
- `MANIFEST.in`／`setup.py`: examples include 行と
  `EXAMPLES` リストへ2件追随（例リストのみ）。
  `examples/` 実ファイル24件（README 含む）＝
  MANIFEST 記載24件、`EXAMPLES` 23件＝実ファイルから
  README を除いた23件、を機械照合で確認した
  （`test_compiler137_examples_c.py` に固定）。

## 文書に書いた挙動の実測一覧

すべて本系統で実際に発火・読み戻しして確認した
（変種ソースは `/tmp` で実行し、例ファイル自体は
成功形のみを置いている）:

| 確認した挙動 | 結果 |
|---|---|
| `fullwidth-kana` 本体 | exit 0、警告なし、読み戻し値は上記のとおり |
| `metrics` 全省略 | exit 0、送り幅両方とも2050（補完規則で em をはみ出す） |
| 送り幅1024を明示 | exit 0、警告 `TH201`（MetricOverlap） |
| 宣言名 `uni3042`／`uni30FC` | exit 0、post 名は同じだが cmap は U+0020 のみ |
| エスケープ書き `"\u{3042}"`（輪郭入力なし） | exit 0、U+3042 へバインド |
| エスケープ名＋輪郭JSON字面キー | `TH071`、exit 1 |
| エスケープ名＋輪郭JSONエスケープキー | exit 0、ただし post 名は文字列 `"\u{3042}"` のまま |
| 字面＋エスケープ書きの両宣言 | `TH050`、exit 1（重複宣言） |
| `ー` へ `Baseline` | `TH004`、exit 1（浮いた横棒） |
| `あ` 第2輪郭のアンカー省略 | `TH002`、exit 1（輪郭ごとに両軸が必要） |
| `あ` 上端へ `CapHeight`（`Extremes.Top` の代わり） | exit 0（通るが指す帯域がラテンのキャップハイトになる） |

文書では、ラスタライザでの描画と縦書き（`vmtx`／
`vert`）が未検証であることを例ファイル・
`docs/examples.md`・チュートリアルに明記した。輪郭が
実演用の図形であり描かれた字形でないことも明記した。
当初エスケープ名＋エスケープキーも `TH071` と誤認しかけた
が、テストで通ることを確認し、文書は実測どおり
「post 名が文字列のまま残る」へ訂正済みである。

## テスト・既存例の再実行（回帰確認）

- 新規 `test_compiler137_examples_c.py`: 27/27 PASS
  （本体の読み戻し値、`metrics` 省略・半角送り幅時の
  挙動、`uniXXXX` 名の cmap 欠落、エスケープ書き3形、
  `TH004`／`TH002`／`TH050`／`TH071` の発火、
  `CapHeight` 代替、例リスト機械照合、4文書への記載）。
- 全例を文書記載のコマンドで `--no-config` 再実行し、
  すべて exit 0 を確認した: `hello`、`standalone-H`
  （`--outline-json` と `--outline-font` の両方）、
  `font-metrics`、`explicit-points`、`compose-acute`、
  `round-O`、`lowercase-i-p`、`punctuation`、
  `tabular-digits`、`fullwidth-kana`（新規）、
  `hint-ppem`、`compute --check`、`turing-sieve`（実輪郭。
  未宣言 `space` の輪郭項目を無視する旨の note が出るが
  警告ではなく exit 0。従来どおり）、`hint-H` と
  `modify-capitals`（DejaVu Sans への Modify）。
- 梱包追随の確認として `test_compiler9_sdist.py` を
  単独実行し 14/14 PASS（sdist 内の相対リンク109件が
  全て解決、wheel は runtime-only のまま60ファイル＝
  従来58＋新規例2件）。統合回帰全体は統合担当の範囲で
  本系統では未実行。

## 申し送り・残制限

- 新規例は Standalone＋輪郭JSONでのみ確認した。
  `--outline-font` で実書体のかな輪郭を借りる形と、
  Modify で実書体のかなへ同じ拘束を付ける形は置いて
  いない（実測していないため文書化していない）。
  セレクタ抽出は書体依存であり、実書体では `TH004`／
  `TH067` になり得る。特に実書体の `あ` は曲線と交差を
  含むため、アンカーの可否が本例と異なり得る。
- 他の全角字種（漢字、半角カナ、全角約物 `、。`、
  縦書き用グリフ、プロポーショナルかな等）は扱って
  いない。縦書き（`vmtx`／`vert`／`vrt2`）と
  OpenType フィーチャとしての切り替えは本例の範囲外で、
  未実測のため文書化していない。
- 生成フォントの描画（ラスタライザでの見え方、全角
  グリッドへの実際の組版）は確認していない。確認範囲は
  CLI の終了コード・診断と fontTools 読み戻し（輪郭・
  命令列長・cmap・hmtx・`head`／`hhea`／`OS/2`・
  チェックサム）までである。
- 既存の残 FAIL・既知制限は `LIMITATIONS.md` のとおり
  残る。本系統の変更で解消したものはない。
