# compiler133 系統B 報告（例・チュートリアル・FAQ）

beta2 保守モード。既存例が直線字形（`H`／`A`）中心だった
ため、重複しない実用例として曲線字形（オーバーシュート＋
カウンター）の例を1件追加し、実際に CLI で実行し出力
フォントを fontTools で読み戻して確認したものだけを
文書化した。編集範囲は `examples/`・`docs/`・`MANIFEST.in`・
`setup.py` の例リスト追随と本報告のみ。コード本体・
`diag_catalog.py`・`truesharp.py`・`modify/`・仕様・STATUS・
LIMITATIONS は触っていない。版番号は上げていない。
GA・凍結・完了宣言ではない。push・ZIP・統合回帰は
していない。

## 追加した例（1件＋輪郭JSON 1件）

### `examples/round-O.tsharp`＋`examples/outline-O.json`

外形（x = 100〜1300、y = −25〜1425。ベースラインと
大文字高1400を上下25 funits オーバーシュート）と
カウンター（x = 400〜1000、y = 275〜1125）の2輪郭・
各12頂点（極値 on-curve 頂点＋off-curve 制御点）の `O` を、
各輪郭の `Contour[i].Extremes.(Left|Right|Bottom|Top)` の
`AlignToGrid()` で拘束する Standalone 例。送り幅は
`metrics` で明示（`O` は advance 1400／lsb 100／rsb 100、
`space` は advance 512）。

```sh
python3 truesharp.py --no-config examples/round-O.tsharp \
  --outline-json examples/outline-O.json -o /tmp/O.ttf
# ok: ... (standalone, 1048 bytes), exit 0、警告なし
```

読み戻し確認（SHA-256 `8ea12a48…`）:

- グリフ順 `['.notdef', 'O', 'space']`
- `O` は2輪郭・24頂点（輪郭終端 `[11, 23]`）、
  外接矩形 (100, −25, 1300, 1425)、入力座標・
  on/off-curve フラグを保持
- グリフ命令列34バイト。対象頂点番号は
  3・9・0・6（外形 Left・Right・Bottom・Top）と
  21・15・12・18（カウンター Left・Right・Bottom・Top）で、
  宣言した極値頂点と一致
- `hmtx`: `O = (1400, 100)`、`space = (512, 0)`
- cmap Format 4／12 とも
  `{U+0020: space, U+004F: O}`
- 全体チェックサム `0xB1B0AFBA`

## 文書の追記・同期

- `examples/README.md`: 一覧へ2件追加。
- `docs/examples.md`: 一覧へ2件追加、
  `round-O.tsharp と outline-O.json` 節を新設
  （実行コマンド、読み戻し値、帯域外 `TH004` の実測、
  輪郭ごとの拘束要否）。
- `docs/tutorial.md`: 第2.7節「曲線字形と
  オーバーシュート」を新設（既存の節番号は不変）。
- `docs/faq.md`: 「丸字形（`O`・`0` 等）で
  `Baseline`／`CapHeight` が `TH004` になる」を新設。
- `MANIFEST.in`／`setup.py`: examples include 行と
  `EXAMPLES` リストへ2件追随（例リストのみ）。
  `examples/` 実ファイル15件＝`EXAMPLES` 15件＝
  MANIFEST 記載、を機械照合で確認した。

## 文書に書いた挙動の実測一覧

すべて本系統で実際に発火・読み戻しして確認した
（変種ソースは `/tmp` で実行し、例ファイル自体は
成功形のみを置いている）:

| 確認した挙動 | 結果 |
|---|---|
| `round-O` 本体（極値8拘束） | exit 0、警告なし、読み戻し値は上記のとおり |
| `Baseline.AlignToGrid()` のみ | `TH004`、exit 1。実測行: 帯域 0±20、最近の水平候補辺の平均Y −25（下限より5下） |
| `CapHeight.AlignToGrid()` のみ（`H` 未宣言） | `TH004` にはならず `TH002`、exit 1 |
| `H`（ymax 1400）宣言＋`O` へ `CapHeight` | `TH004`、exit 1。実測行: 帯域 1400±20、最近辺1425（上限より5上） |
| `HorizontalBar.Middle.AlignToGrid()` のみ | `TH004`、exit 1 |
| 外形（輪郭0）の極値4拘束のみ | `TH002`、exit 1（カウンター未拘束） |
| 各輪郭へ `Left`＋`Bottom` のみ | exit 0（1032バイト） |
| `VerticalPair.Leftmost`＋外形 `Bottom`＋カウンター `Left`／`Bottom` | exit 0（1052バイト。この輪郭では左ステム対が抽出できる） |
| `metrics` の rsb 不整合（advance 1500／rsb 100 の試作） | 警告 `TH202`、exit 0。例では整合値（1400／100）に修正済み |

文書では、ラスタライザでの描画（小サイズでの見え方）が
未検証であることを例ファイル・`docs/examples.md`・
チュートリアルに明記した。`CapHeight` 帯域中心の決まり方
そのものは仕様の説明に委ね、FAQ には「`H` 宣言の有無で
結果が変わること」と「診断の実測行で確認すること」だけを
書いた（中心値の一般則は主張していない）。

## 既存例の再実行（回帰確認）

全例を `--no-config` で再実行し、すべて exit 0 を
確認した: `hello`、`standalone-H`（`--outline-json` と
`--outline-font` の両方）、`font-metrics`、
`explicit-points`、`compose-acute`、`round-O`（新規）、
`hint-ppem`、`compute --check`、`turing-sieve`（実輪郭。
未宣言 `space` の輪郭項目を無視する旨の note が出るが
警告ではなく exit 0。従来どおり）、`hint-H` と
`modify-capitals`（DejaVu Sans への Modify）。

梱包追随の確認として `test_compiler9_sdist.py` を単独実行し
14/14 PASS（sdist 内の相対リンク97件が全て解決、wheel は
runtime-only のまま52ファイル）。統合回帰全体は統合担当の
範囲で本系統では未実行。

## 申し送り・残制限

- コード本体のバグは本系統では踏んでいない（上表の
  診断はいずれも仕様・診断文の説明と一致する挙動）。
- 新規例は Standalone＋輪郭JSONでのみ確認した。
  `--outline-font` で実書体の `O` 輪郭を借りる形と、
  Modify で実書体の丸字形へ同じ拘束を付ける形は
  置いていない（実測していないため文書化していない）。
  セレクタ抽出は書体依存であり、実書体では `TH004`／
  `TH067` になり得る。
- 生成フォントの描画（ラスタライザでの見え方）は
  確認していない。確認範囲は CLI の終了コード・診断と
  fontTools 読み戻し（輪郭・命令列・cmap・hmtx・
  チェックサム）までである。
- 既存の残 FAIL・既知制限は `LIMITATIONS.md` のとおり
  残る。本系統の変更で解消したものはない。
