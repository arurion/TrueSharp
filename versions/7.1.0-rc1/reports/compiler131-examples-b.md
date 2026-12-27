# compiler131 系統B 報告（例・チュートリアル・FAQ）

beta2 保守モード。編集は `examples/` と `docs/` のみ。
コード・仕様・STATUS・LIMITATIONS・MANIFEST.in・setup.py は
触っていない。新規例は実際に CLI で実行し、出力フォントを
fontTools で読み戻して確認したものだけを置いた。版番号は
上げていない。GA・凍結・完了宣言ではない。

## 追加した例（2件）

既存例は必須3用途（チューリング完全・ヒンティング容易化・
既存フォント改造）まで揃っていたため、未カバーだった
「フォントとして仕上げる」と「セレクタが合わないときの
明示指定」を補った。どちらも既存の `outline-H.json` で
動くため、新規の輪郭ファイルは増やしていない。

### `examples/font-metrics.tsharp`（38行）

`metrics`（advance/lsb/rsb、空白グリフの advance 明示）・
`kerning`・`[Render(...)]` の実例。

```sh
python3 truesharp.py --no-config examples/font-metrics.tsharp \
  --outline-json examples/outline-H.json -o /tmp/H-metrics.ttf
# ok: examples/font-metrics.tsharp -> ... (standalone, 1088 bytes), exit 0
```

読み戻し確認: `hmtx` は `H=(1400,100)`、`space=(512,0)`。
カーニングは旧 `kern` テーブルではなく GPOS `kern`
フィーチャ `PairPosFormat1` で `H`→`H` の
`XAdvance=-40`。`gasp={65535:3}`（GridFit+Grayscale）。
全体チェックサム `0xB1B0AFBA`。

### `examples/explicit-points.tsharp`（30行）

`TH004`／`TH067` で止まった要素の明示指定:
`Contour[0].Extremes.*` の4方向拘束、
`unsafe(RawPoints)` の `raw_pt(9).ShiftX(...)`、
`raw_pt(2).InterpolateBetween(Extremes.Bottom, Extremes.Top)`。

```sh
python3 truesharp.py --no-config examples/explicit-points.tsharp \
  --outline-json examples/outline-H.json -o /tmp/H-explicit.ttf
# ok: ... (standalone, 992 bytes), exit 0
```

読み戻し確認: グリフ順・`hmtx`・全体チェックサム
`0xB1B0AFBA`。`Extremes` が単一頂点指定でステム幅の
代替にならない点、`raw_pt` 番号が範囲検査されない点
（下記実測）を例内コメントと文書の両方に明記した。

## 文書の追記

- `examples/README.md`: 一覧へ2件追加。
- `docs/examples.md`: 一覧へ2件追加し、各例の節を新設
  （実行コマンド、読み戻し確認値、注意点）。
- `docs/tutorial.md`: 第2.4節「フォントとして仕上げる」、
  第2.5節「セレクタが合わないとき」を新設（既存の節番号は
  変えていない）。第6節末尾に「スクリプトから使う
  （標準入力と JSON）」を追加し、実測した JSON 出力例を
  載せた。
- `docs/faq.md`: 「送り幅・カーニング・gasp はどこで
  決まるか」「セレクタが TH004／TH067 で止まる。代替指定の
  注意」を新設し、診断早見表へ `TH033`／`TH042`／
  `TH201`／`TH202`／`TH055`／`TH108` の行を追加。

文書に書いた診断はすべて実際に発火させて確認した:

| 確認した挙動 | 結果 |
|---|---|
| `[Render(GridFit = true)]` のみ | 成功、`gasp=0x0001`（未指定フラグは false） |
| 宣言 `rsb` が幾何値と不一致 | 警告 `TH202`、出力生成、exit 0 |
| `advance` が字形に食い込む | 警告 `TH201`、出力生成、exit 0 |
| `metrics("Z")`（未宣言） | `TH042`、exit 1 |
| `kerning pair("H","Z")` | `TH033`、exit 1 |
| 12頂点の H へ `raw_pt(99)` | 警告なしで成功、exit 0（仕様 7.2 節4項の未定義動作どおり。FAQ に明記） |
| 標準入力＋`--format json` | `ok:true`、`source:"<stdin>"`、`config:null`、exit 0 |

## 既存例の再実行（回帰確認）

全既存例を `--no-config` で再実行し、すべて exit 0 を
確認した: `hello`、`standalone-H`（`--outline-json` と
`--outline-font` の両方）、`hint-ppem`、`compute --check`、
`turing-sieve`（実輪郭）、`hint-H` と `modify-capitals`
（DejaVuSans への Modify）。文書内リンクは
`tutorial.md`／`examples.md`／`faq.md`／`examples/README.md`
の全相対リンクが実在することを機械確認した。

## 申し送り1: MANIFEST.in／setup.py への追随（統合担当）

新規例2件はまだ梱包対象に入っていない。統合時に次を
追随すること（compiler130 系統B と同じ形）:

- `MANIFEST.in` の examples include 行へ
  `examples/font-metrics.tsharp examples/explicit-points.tsharp`
  を追加する。これがないと、sdist 内で
  `docs/examples.md` 等から新規例への相対リンクが解決
  しない（`test_compiler9_sdist.py` のリンク整合で検出
  されるはず）。
- `setup.py` の `EXAMPLES` リストへ
  `"font-metrics.tsharp", "explicit-points.tsharp"` を
  追加する（wheel への同梱）。

追随後に sdist リンク整合テストの再実行が必要。本系統では
未実行（編集範囲外のため）。

## 申し送り2: 実使用で踏んだ疑い（例にしなかったもの）

`compose` の例を試作した過程で、仕様と食い違う疑いのある
挙動を2件観測した。本系統の編集範囲（examples/docs）では
直せないため、例にはせずここに残す。保守モードの
「実使用で踏んだ実バグ」候補として、統合担当／他系統で
判断してほしい。いずれも原因の断定はしていない。

### (a) `compose` グリフが複合レコードにならない

仕様 5.5.6 節は `compose` を Composite Glyph レコードへ
コンパイルする（MUST）と定めるが、最小再現では出力が
複合にならなかった:

```text
glyph("A") { VerticalPair.Leftmost.AlignToGrid(); Baseline.AlignToGrid(); }
glyph("B") { VerticalPair.Leftmost.AlignToGrid(); Baseline.AlignToGrid(); }
glyph("C") { compose("A" @(0.funits, 0.funits), "B" @(500.funits, 0.funits)); }
```

輪郭入力なしで exit 0。読み戻すと `C` は
`isComposite()=False`、1輪郭4頂点で、`A`／`B` と同じ
プレースホルダ矩形だった（オフセット 500 は反映されて
いない）。`--outline-json` で実輪郭を与えた形
（`A`＋`acute`→`Á`）では、複合グリフ側が
`numberOfContours=0` の空グリフになり、`advance` も
既定の 2048 になった。黙って壊れた出力を出す形なので、
優先度は高いと考える。

### (b) `space`／`acute` が cmap に入らない

既存例 `standalone-H.tsharp`＋`outline-H.json` の出力は
グリフ順 `['.notdef', 'H', 'space']` だが、cmap
（Format 4／12 とも）は `{72: 'H'}` のみで、`space` の
U+0020 が無い。仕様 5.2.5 節は AGL 名の Unicode
バインドを定めており、`space` はその対象のはずである。
上記 (a) の試作でも `acute`（U+00B4）が cmap に
入らなかった。空白グリフだけの問題か、AGL バインド
全般の問題かは切り分けていない。

なお (a)(b) とも、文書側では「できる」とも「できない」とも
書いていない。修正された場合は `compose` の例と
cmap の説明を追加する余地がある。

## 残制限・未検証

- 新規例は Standalone＋`outline-H.json` でのみ確認した。
  Modify 経路での `metrics`／`kerning`／`[Render]` の
  扱いは例にしておらず、未検証である。
- 生成フォントの描画（ラスタライザでの見え方）は確認して
  いない。確認範囲は CLI の終了コード・警告の有無と、
  fontTools での読み戻し（hmtx／GPOS／gasp／チェックサム）
  までである。
- 既存の残 FAIL・既知制限は `LIMITATIONS.md` のとおり
  残る。本系統の変更で解消したものはない。
