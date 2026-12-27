# compiler136 系統C 報告（例・チュートリアル・FAQ）

beta2 保守モード。既存例が文字（直線 `H`／`A`、曲線
`O`、小文字 `i`／`p`、複合 `Aacute`）と約物
（`period`／`comma`／`hyphen`）中心だったため、重複しない
実用例として数字（等幅ライニング数字 `one`／`seven`）の
例を1件追加し、実際に CLI で実行し出力フォントを
fontTools で読み戻して確認したものだけを文書化した。
編集範囲は `examples/`・`docs/`・`MANIFEST.in`・
`setup.py` の例リスト追随、`test_compiler136_examples_c.py`
（新規）と本報告のみ。コード本体（`diag_catalog.py`・
`truesharp.py`・`cli_config.py`・`outline_input.py`）・
仕様・STATUS・LIMITATIONS は触っていない。版番号は
上げていない。GA・凍結・完了宣言ではない。
push・ZIP・統合回帰はしていない。

## 追加した例（1件＋輪郭JSON 1件）

### `examples/tabular-digits.tsharp`＋`examples/outline-digits.json`

実演用の多角形輪郭で、`one`（x = 100〜900、垂直ステム＋
旗＋足）と `seven`（x = 100〜1100、上辺の横棒＋斜め画）は
どちらも y = 0〜1400 のライニング数字だがインク幅が違う。
等幅（tabular）にするため `metrics` で送り幅を両方とも
1200に固定し、差をサイドベアリングで吸収する
（`one` lsb／rsb 100／300、`seven` 100／100）。
アンカーは `one` が `VerticalPair.Leftmost`＋`Baseline`＋
`CapHeight`、`seven` が `Contour[0].Extremes.Left`＋
`Baseline`＋`CapHeight`。

```sh
python3 truesharp.py --no-config examples/tabular-digits.tsharp \
  --outline-json examples/outline-digits.json \
  -o /tmp/c136/final/tabular-digits.ttf
# ok: ... (standalone, 1108 bytes), exit 0、警告なし
```

読み戻し確認（SHA-256 `5bf66b02…`）:

- グリフ順 `['.notdef', 'one', 'seven', 'space']`
- 外接矩形 `one` (100, 0, 900, 1400)、
  `seven` (100, 0, 1100, 1400)、命令列41／26バイト
- `hmtx`: `one = (1200, 100)`、`seven = (1200, 100)`、
  `space = (512, 0)`
- cmap Format 4／12 とも
  `{U+0020: space, U+0031: one, U+0037: seven}`
- `head` 矩形 (100, 0, 1100, 1400)、`hhea`
  ascent／descent 1400／0、`OS/2`
  `sTypoAscender`／`sTypoDescender` 1400／0、
  `usWinAscent`／`usWinDescent` 1400／0、
  `sxHeight`／`sCapHeight` はどちらも0
  （`CapHeight` 使用・数字宣言では埋まらない）
- 全体チェックサム `0xB1B0AFBA`

## 文書の追記・同期

- `examples/README.md`: 一覧へ2件追加。
- `docs/examples.md`: 一覧へ2件追加、
  `tabular-digits.tsharp と outline-digits.json` 節を
  新設（実行コマンド、読み戻し値、下表の実測）。
- `docs/tutorial.md`: 第2.10節「数字: 等幅ライニング数字」
  を新設（既存の節番号は不変）。
- `docs/faq.md`: 「数字（等幅・ライニング）で詰まる」を
  新設（約物節の後、複合グリフ節の前）。
- `MANIFEST.in`／`setup.py`: examples include 行と
  `EXAMPLES` リストへ2件追随（例リストのみ）。
  `examples/` 実ファイル22件（README 含む）＝
  MANIFEST 記載22件、`EXAMPLES` 21件＝実ファイルから
  README を除いた21件、を機械照合で確認した
  （`test_compiler136_examples_c.py` に固定）。

## 文書に書いた挙動の実測一覧

すべて本系統で実際に発火・読み戻しして確認した
（変種ソースは `/tmp` で実行し、例ファイル自体は
成功形のみを置いている）:

| 確認した挙動 | 結果 |
|---|---|
| `tabular-digits` 本体 | exit 0、警告なし、読み戻し値は上記のとおり |
| `metrics` 全省略 | exit 0、送り幅 `one` 1000／`seven` 1200（等幅が崩れる） |
| 送り幅1200／1300と食い違う明示 | exit 0、警告なし（等幅の一致は検査されない） |
| `seven` へ `VerticalPair.Leftmost` | `TH004`、exit 1（垂直ステム対が無い） |
| `seven` へ `HorizontalBar.Middle` | `TH004`、exit 1（上辺の横棒は下辺が斜め画に切られ抽出されない） |
| `one` へ `HorizontalBar.Middle` | `TH004`、exit 1（足も抽出されない） |
| `seven` へ `Diagonal` | `TH004`、exit 1（具体策が「`Diagonal` セレクタはありません」と案内） |
| `one`＋字面 `"1"` の両宣言 | `TH040`、exit 1（同一コードポイント重複） |
| 字面名 `"1"`／`"7"` のみで宣言 | exit 0、cmap は U+0031／U+0037 へ同じくバインド |
| `CapHeight`（`H` 未宣言、上端1400） | 両数字とも exit 0。ただし `sCapHeight` は0のまま |

文書では、ラスタライザでの描画が未検証であることを
例ファイル・`docs/examples.md`・チュートリアルに
明記した。輪郭が実演用の図形であり描かれた字形でない
ことも明記した。`HorizontalBar` が抽出されない理由は
「下辺が斜め画に切られているためか」と推測であることを
含めて書き、抽出条件そのものは断定していない。

## テスト・既存例の再実行（回帰確認）

- 新規 `test_compiler136_examples_c.py`: 25/25 PASS
  （本体の読み戻し値、`TH004` 4形／`TH040` の発火、
  `metrics` 省略・不一致時の送り幅、字面名バインド、
  例リスト機械照合、4文書への記載）。
- 全例を `--no-config` で再実行し、すべて exit 0 を
  確認した: `hello`、`standalone-H`（`--outline-json` と
  `--outline-font` の両方）、`font-metrics`、
  `explicit-points`、`compose-acute`、`round-O`、
  `lowercase-i-p`、`punctuation`、`tabular-digits`（新規）、
  `hint-ppem`、`compute --check`、`turing-sieve`（実輪郭。
  未宣言 `space` の輪郭項目を無視する旨の note が出るが
  警告ではなく exit 0。従来どおり）、`hint-H` と
  `modify-capitals`（DejaVu Sans への Modify）。
- 梱包追随の確認として `test_compiler9_sdist.py` を
  単独実行し 14/14 PASS（sdist 内の相対リンク106件が
  全て解決、wheel は runtime-only のまま58ファイル＝
  従来56＋新規例2件）。統合回帰全体は統合担当の範囲で
  本系統では未実行。

## 申し送り・残制限

- 新規例は Standalone＋輪郭JSONでのみ確認した。
  `--outline-font` で実書体の数字輪郭を借りる形と、
  Modify で実書体の数字へ同じ拘束を付ける形は置いて
  いない（実測していないため文書化していない）。
  セレクタ抽出は書体依存であり、実書体では `TH004`／
  `TH067` になり得る。特に実書体の `seven` は横棒＋
  垂直画の形もあり、その場合は `VerticalPair`／
  `HorizontalBar` の可否が本例と異なり得るため、
  一般化できない。
- 他の数字（`zero` のカウンター、`four` の交差、
  オールドスタイル数字、分数等）は扱っていない。
  `zero` は曲線字形 `round-O` と重なるため避けた。
  等幅でないプロポーショナル数字や、OpenType の
  `tnum`／`lnum` フィーチャとしての切り替えは
  本例の範囲外で、未実測のため文書化していない。
- 生成フォントの描画（ラスタライザでの見え方、桁揃えの
  実際の組版）は確認していない。確認範囲は CLI の
  終了コード・診断と fontTools 読み戻し（輪郭・
  命令列長・cmap・hmtx・`head`／`hhea`／`OS/2`・
  チェックサム）までである。
- 既存の残 FAIL・既知制限は `LIMITATIONS.md` のとおり
  残る。本系統の変更で解消したものはない。
