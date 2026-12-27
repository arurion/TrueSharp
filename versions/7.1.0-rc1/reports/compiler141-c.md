# compiler141 系統C 報告（第百三十九弾・例／チュートリアル／FAQ）

beta2保守モード。能動的FAIL掘りはせず、既存examples
（最小例・必須用途3件・font-metrics・explicit-points・
compose・round-O・小文字・約物・等幅数字・全角かな・
結合記号・空白類・追加面）と重複しない新規例を1件
追加した。版番号は上げていない（7.1.0-beta2のまま）。
GA・凍結・完了宣言ではない。コード本体には触って
いない。

## 新規例

- `examples/arrows.tsharp`＋`examples/outline-arrows.json`
  （矢印4方向 `arrowleft` U+2190／`arrowright` U+2192／
  `arrowup` U+2191／`arrowdown` U+2193＋`space`。
  軸＋三角の頭の実演多角形、共通送り幅1800、水平対は
  インク x = 200〜1600・y = 350〜1250、垂直対は
  x = 350〜1450・y = 100〜1500）。

## 実測して文書化した挙動（CLI実行＋読み戻し）

- 警告なしで生成（1312バイト）。グリフ順
  `['.notdef', 'arrowleft', 'arrowright', 'arrowup',
  'arrowdown', 'space']`、cmap Format 4（3,1）／12
  （3,10）の両方が U+0020 と U+2190〜U+2193 を
  バインド。外接矩形は水平対 (200, 350, 1600, 1250)、
  垂直対 (350, 100, 1450, 1500)、命令長は各29バイト、
  `hmtx` は (1800, 200)／(1800, 200)／(1800, 350)／
  (1800, 350)／`space` (512, 0)、`head` 矩形
  (100, 0, 1600, 1500)、`hhea` ascent／descent
  1500／0・`advanceWidthMax` 1800、`OS/2` typo/win
  1500／0、sxHeight／sCapHeight 0、`ulUnicodeRange`
  0x00000001／0／0／0（`space` 由来の Basic Latin
  ビットのみで矢印ブロックのビットなし）、
  `ulCodePageRange` 0／0、GSUB／GPOS／GDEF／COLR／
  CPAL なし、全体チェックサム `0xB1B0AFBA`。
- AGL 名 `arrowleft` 等がそのままバインドされる。
  字面でもバインドされ post 名は `uni2190` 等だが、
  字面と AGL 名の両宣言は重複マッピングで `TH040`
  （綴り違い重複の `TH050` とは別）。
- `uni2190`／`leftarrow`／`rightarrow`／`arrow-left`
  は警告なしで生成されても cmap に入らず、`uni2190`
  は `arrowleft` の隣で死にグリフとして共存する。
  `arrowboth`（U+2194）／`arrowupdn`（U+2195）／
  `arrowdblleft`（U+21D0）は名前で入り、斜め名
  `arrowne`／`arrowse`／`arrowsw`／`arrownw` と
  `dblarrowleft` は入らない。斜め・二重・長矢印は
  字面（U+2196〜U+2199、U+21D0〜U+21D3、U+27F5／
  U+27F6）で `uniXXXX` post 名として入る。
- 共通送り幅も向きも強制されない。`arrowright`
  送り幅4096は `TH202`、1200は `TH201`＋`TH202` で
  どちらも生成され、左右輪郭の入れ替えは警告なし。
  `metrics` 全省略で1800×4／512 になるのは対称
  ベアリングの偶然で、インクを100 funits 右へ
  ずらすと既定送り幅は2000になる。
- アンカーは軸で選ぶ。水平対では `Baseline`／
  `CapHeight`／`VerticalPair.Leftmost` が `TH004` で
  軸は `HorizontalBar.Middle`、垂直対では
  `HorizontalBar.Middle`／`Baseline`／`CapHeight` が
  `TH004` で軸は `VerticalPair.Leftmost`。

未検証と明記したもの: 実シェーパでのフォールバック
（本文フォントに無い矢印の補完、RTL文脈での鏡像化等）
とラスタライザでの描画。

## 文書・梱包同期

- `examples/README.md`（表2行）、`docs/examples.md`
  （一覧2行＋専用節）、`docs/tutorial.md`（第2.15節を
  新設）、`docs/faq.md`（「矢印（←→↑↓）で詰まる」を
  新設）へ実測挙動のみ同期した。
- `MANIFEST.in` と `setup.py` の `EXAMPLES` へ2件を
  追随し、機械照合で examples/ 実ファイル32件＝
  MANIFEST.in 32件、setup.py 31件（README.md を除く
  全件）と一致を確認した。

## テスト

- 新規 `test_compiler141_examples_c.py` **41/41 PASS**
  （例の実行・読み戻し、metrics省略／ずらし、送り幅
  変形、輪郭入れ替え、字面／AGL名／死に名前／斜め・
  二重矢印、セレクタ `TH004` 6形、文書同期4件、
  梱包追随2件を固定）。

## 編集範囲

`examples/arrows.tsharp`、`examples/outline-arrows.json`、
`examples/README.md`、`docs/examples.md`、
`docs/tutorial.md`、`docs/faq.md`、`MANIFEST.in`、
`setup.py`、`test_compiler141_examples_c.py`、
本報告のみ。コード本体・版番号は不変。
