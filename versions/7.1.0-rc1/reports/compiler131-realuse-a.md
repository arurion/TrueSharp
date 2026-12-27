# compiler131 系統A 実使用検証（beta2保守モード）

能動的FAIL掘りはせず（K08感度・敵対的オブジェクト上書き探索なし）、
必須用途3つをcompiler130とは別の実フォント・実例で端から端まで
通し、踏んだ摩擦のうち診断表示に直結するものを直した。
編集は `truesharp.py` / `diag_catalog.py` と新規
`test_compiler131_realuse_a.py` のみ。examples/docs/modify配下は
触っていない。版番号は上げていない。GA・凍結・完了宣言ではない。

compiler130系統Aとの差分: 130はDejaVu Sans/Serif、fib+Collatz、
Modify診断の位置復元が中心。本系統はLiberation Serif /
Noto Sans / FreeSerif / IPAゴシック / Liberation Mono、
バブルソート、小文字+曲線zero、設定ファイル経由Modifyである。

## 必須用途3つの実測（修正前、単発の壁時計）

### 1. チューリング完全で遊ぶ: バブルソート＋チェックサム

`tape<int,16>` 上で8値 `[42,7,19,73,3,58,26,11]` を
fpgm関数 `swap_if_needed`（tape要素の読み書き＋条件分岐）と
入れ子forでバブルソートし、グリフ `E`（Liberation Serifから
`--outline-font` で輪郭借用）のcomputeで重み付きチェックサム
（ソート後 `[3,7,11,19,26,42,58,73]`、交換15回、
チェックサム1498）を数えて `ShiftX(cast<px>(checksum % 2))`
で変位に変えた。

- 成功、0.50秒、出力4,692バイト、SHA-256
  `40062a21a3480cb96a457fd957571f0f4672cdb8a55d422d696f2c55388ea961`
- 読み戻し: glyphOrder `[.notdef, E, space]`、E命令297バイト、
  fpgm 3,103バイト、prep 277バイト
- 途中の摩擦: Eに `CapHeight.AlignToGrid()` を付けると
  Liberation SerifではTH004（帯域外）。診断の具体策は
  Contour[i].Extremes/raw_ptへの誘導のみで、CapHeight帯域の
  話は出ない。今回はCapHeightを外して通した（下記残課題）。

### 2. ヒンティングを楽にする: 小文字n/x＋曲線zero

Liberation Serif輪郭で `n`（トークン `stem=180.funits` を
`Width.ConstrainTo`、ppem帯9..12/13..18のShiftX）、`x`、
`zero` を1ソースに書いた。

- 成功、0.44秒、出力1,444バイト、SHA-256
  `9ddd87c9923f491a18dc8c40da84c21810b9c7dc87be436abb76cfb2c2f4b984`
- 読み戻し: cvt `[180]`、n命令148バイト、x 35バイト、
  zero（2輪郭）18バイト
- 踏んだ摩擦（本系統の主修正）: zeroに
  `VerticalPair.Leftmost`（X軸）＋`Baseline`（Y軸）を付けても
  TH002。旧具体策は「不足する軸へアンカーを追加」と言うが、
  両軸とも追加済みだった。実因は輪郭単位の自由度で、内側
  カウンター輪郭にアンカーが無く、外側曲線のオーバーシュート
  もBaseline帯域外。`Contour[0]` と `Contour[1]` の両方へ
  `Extremes.Left`＋`Extremes.Bottom` を付けて初めて通った。
  o/eightでも同じTH002、n/x/T/Fは直線系で成功、という
  切り分けも実測した。`unsafe(IgnoreDof)` の配置形
  （グリフ宣言の前）も文書・診断のどちらにも無く、
  `glyph("zero") unsafe(...)` はTH001になった。

### 3. 既存フォントを改造する: Noto Sans＋設定ファイル

Noto Sans Regular（UPEM 1000、3,317グリフ）の `n` へ
左右ステム＋Baselineを追加。プロジェクト直下の
`truesharp.toml`（`[modify] input/output/mode`、相対パスは
設定ファイル基準）発見経由で実行した。

- 成功、1.49秒、出力507,776バイト、SHA-256
  `78e878f70896b65931e6aab7f9513b26a17ccffeec29494d73f32a3bd751ba6a`
- 読み戻し: `n` 命令80→182バイト、グリフ数3,317不変、
  fpgm 3,596バイト不変（keep-append）
- replaceの `--list-references`: 0.90秒、終了コード1、
  孤立参照2,588件・10,522行を列挙し `[[modify.glyphs]]`
  貼り付けリスト付き。列挙自体は正しいが、実フォントでは
  この規模になることは利用者が事前に知る術がない（残課題）。
- 他書体の実測: FreeSerif（13,477グリフ）T/F Modifyは成功
  したが20.95秒・出力3,670,060バイト（性能保証なしの既知
  制限の範囲）。IPAゴシックはpost形式2.0の `.null` 重なりで
  TH070、Liberation Monoの `I` はTH067、Noto Sansの `x` は
  TH004で停止（いずれも黙って選ばない正しい停止）。

## 踏んだ摩擦と修正

意味論のバグは踏まなかった。修正は全て診断表示で、
生成意味論・診断コード・終了コードは不変。

1. **TH002具体策の書き換え**（diag_catalog.py）:
   「両軸＋輪郭ごとに両軸」「0・o・8とカウンター輪郭では
   Contour[i].Extremes.Left/Bottomを各輪郭へ」
   「unsafe(IgnoreDof) glyph("...") { ... } の配置形」を明記。
2. **未宣言名へのdid-you-mean**（TH005/TH010/TH057）:
   従来は宣言が同じソースの数行上にあっても候補なしだった
   （`cuont`→`count`、`doubleit`→`double_it`、
   `Tokens.stme`→`stem`）。ソース自身の宣言
   （var/val/tape/仮引数、fn、tokens内val/const）だけを候補に
   し、コメント・文字列内の名前は候補にしない。
   CLIは診断へソース全文を渡すよう配線（text/JSON共通、
   JSONは `context_hint` に入る。detail・line/column不変）。
3. **TH051/TH012の誤候補是正**: 行全体を走査していたため
   `var x: integr` で変数名 `x` に対して「もしかして `px`」
   と出ていた。診断列の単語だけを見るようにし
   `integr`→`int` になった。TH012も同様。
4. **TH001の具体策追加**: 単一引用符 `glyph('H')`（二重引用符
   の案内）、条件式内の単独 `=`（`if (x = 1)` → `==`）、
   セミコロン漏れ（次の文の先頭で報告されるため正しい行が
   指されているように読めた。直前行が文らしい形で終わり
   エラーが次行先頭のときだけ可能性として提示）。
5. **キャレットの表示幅**（truesharp.py）: 列は文字数だが
   端末はセル数。タブ字下げ行と日本語コメントの後ろでは
   キャレットが対象トークンより左にずれていた。タブ（8セル
   止め）と全角文字（2セル）を数えるようにした。ASCII行の
   表示はバイト同一、JSONのline/columnは不変。
   実測: タブ行は空白8個＋`^` でBaseline直下、全角3文字
   コメント後は空白28個＋`^` でNope直下。
6. **TH070/TH071の具体策追加**: CFF（Loma.otf実測）・TTC
   （NotoSansCJK-Regular.ttc実測）・WOFFに次の手
   （glyf単体.ttf／フェイス取り出し）を追加。
   `glyph("H ")` の末尾空白は「空白は取り除かれず別名」と明記。

## 正常入力の生成バイト不変（修正前後SHA-256比較）

| ケース | バイト数 | SHA-256（前後同一） |
|---|---:|---|
| examples/hello.tsharp | 968 | `9d2643200f39f2b7…` |
| examples/compute.trs | 1,172 | `44429d537b01aa67…` |
| examples/turing-sieve.trs | 9,180 | `b066db33e566e705…` |
| examples/hint-ppem.tsharp＋outline-H.json | 1,252 | `ab7ee5a907c323c8…` |
| standalone-H＋Liberation Sans輪郭 | 992 | `c2a0eac21c420514…` |
| Modify Liberation Sans H | 407,388 | `ec066ffd0abae807…` |
| 本系統 sort（Liberation Serif E） | 4,692 | `40062a21a3480cb9…` |
| 本系統 lower（n/x/zero） | 1,444 | `9ddd87c9923f491a…` |
| 本系統 Modify Noto Sans n（設定経由） | 507,776 | `78e878f70896b659…` |

9件全て修正前後でSHA-256一致。

## テスト

- 新規 `test_compiler131_realuse_a.py`: **26/26 PASS**
  （必須用途3つの端から端まで＋上記診断修正。
  実行壁時計は並行系統の負荷込みで約31秒、user約6秒）
- 既存 `test_cli.py`: 60/60 PASS
- 既存 `test_compiler130_realuse_a.py`: 17/17 PASS
- 既存 `test_outline_cli.py`: 38/38 PASS
- 統合回帰全体は統合担当の範囲（本系統では未実行）。

## 残課題・正直に残すもの

- CapHeight/Baseline帯域外（EのTH004、曲線オーバーシュート）
  の診断は、帯域値や実測y座標を出さないため、利用者は
  「なぜ候補が無いか」を数値で確かめられない。帯域・座標の
  提示は抽出側（modify/kit）の情報が要るため本系統の
  編集範囲外として残す。
- `--list-references` は実フォントで数千件・1万行超になる。
  件数だけ先に知る手段（要約表示）は未実装のまま。
- 出力拡張子が `.otf` でもTrueTypeバイトを黙って書く
  （実測: hello→out.otf、968バイト成功）。警告を出すかは
  既存利用者の期待を変える判断のため、本系統では触らず
  申し送る。
- FreeSerif級（1.3万グリフ）Modifyの約21秒は既知の
  性能制限の範囲で、保証はしない。
- 残FAIL・既知制限はLIMITATIONS.mdのとおり不変。
  型検査網羅性未証明、K08義務矛盾不在未証明、Lean未完等を
  本系統の実使用で解消したとは主張しない。
