# compiler133 系統A 実使用検証（beta2保守モード）

能動的FAIL掘りはせず（K08感度・敵対的オブジェクト探索なし）、
必須用途3つをcompiler130〜132とは別の実フォント・実例で端から
端まで通し、踏んだ摩擦のうち診断表示に直結するものを直した。
編集は `diag_catalog.py` と新規 `test_compiler133_realuse_a.py`
および本報告のみ（`truesharp.py`・`modify/`・`examples/`・
`docs/` は触っていない。作業中に他系統が `truesharp.py` /
`cli_config.py` を更新していた）。版番号は上げていない。
GA・凍結・完了宣言ではない。

compiler130〜132との差分: 130はDejaVu Sans/Serif・fib+Collatz、
131はLiberation Serif / Noto Sans・バブルソート・n/x/zero、
132はLiberation Sans Bold / FreeSans・Rule 110・m/u/k。
本系統はDejaVu Sans Mono / Liberation Sans Italic /
FreeMono Bold、ライフゲームのグライダー、小文字a/t/s、
大文字M＋小文字wのModifyである。

## 必須用途3つの実測（単発の壁時計）

### 1. チューリング完全で遊ぶ: ライフゲームのグライダー

`tape<int,130>` 上の8×8トーラスにグライダーを置き、fpgm関数
`next_state`（生存数による生死判定）と二重バッファで4世代
回し（グライダーは形を保って (+1,+1) へ移動）、グリフ `Q`
（DejaVu Sans Monoから `--outline-font` で輪郭借用）のcomputeで
生存数5・重み付き添字合計107を数えて
`ShiftX(cast<px>(weighted % 3))`（=2px）で変位に変えた。
期待値（生存5・合計107）はPython側の独立実装でも一致を確認。

- 成功、0.48秒、出力5,240バイト、SHA-256
  `2a4bbffb12276bec16c5f5f5cce6ffe860102cbb1b73a955aa32d75dad61a3a4`
- 読み戻し: glyphOrder `[.notdef, Q, space]`、Q命令308バイト、
  fpgm 3,204バイト、prep 684バイト

### 2. ヒンティングを楽にする: イタリック小文字a/t/s

Liberation Sans Italic輪郭で `a`（両輪郭Extremes＋ppem帯
9..12/13..20のShiftX）、`t`（トークン `stem=240.funits` を
`Width.ConstrainTo`）、`s`（Extremes）を1ソースに書いた。

- 成功、0.49秒、出力1,536バイト、SHA-256
  `a7f253cc5fac664685cd95b8c90ca0af589249ad0bc9b40a87a9faaf7a014078`
- 読み戻し: cvt `[240]`、a命令74バイト、t 92バイト、s 10バイト
- 途中の摩擦: 最初は `a` に `VerticalPair.Leftmost`＋
  `Baseline` を付け、TH002がグリフブロックの閉じ括弧行で
  報告され、どのグリフが失敗したか名前が出なかった
  （複数グリフのソースではブロックを数える必要があった）。

### 3. 既存フォントを改造する: FreeMono Bold M+w

FreeMono Bold（UPEM 1000、3,488グリフ）の `M` と `w` へ
左右ステム＋Baselineをkeep-appendで追加した。

- 成功、2.79秒（再実行時は1.70秒、並行系統の負荷込み）、
  出力458,444バイト、SHA-256
  `8f2dd0dd5df57150f4a41cb9682a223b283911c3e90bbec82fe880b6c7dfac64`
- 読み戻し: M命令136→242バイト、w 184→290バイト、
  グリフ数3,488不変、fpgm 613バイト不変

## 踏んだ摩擦と修正（全て diag_catalog.py）

意味論のバグは踏まなかった。修正は全て診断表示で、
生成意味論・診断コード・終了コードは不変。

1. **TH002で失敗グリフ名を明示**: 診断位置（文・whenアーム・
   閉じ括弧のいずれか）より前の最後の `glyph("...")` 宣言から
   「グリフ `a` で未拘束の軸が残っています」と出すようにした。
2. **TH014の無言ケース**: `Extremes.Leftmost`（Leftmostは
   VerticalPair側の名前で既知メンバー扱いになり具体策なし
   だった）→ `Extremes.Left`、`VerticalPair.Leftmost.ShiftX`
   （`.Inner` 漏れ）→ `.Inner.ShiftX` の形、
   `HorizontalBar.Top` → Middleのみであること、を明記。
3. **TH059の単位サフィックス**: `180.funit` / `180.pt` /
   `1.pixels` / `1.em` 等に、正しい `.funits` / `.px` を明記。
4. **TH104の単位漏れ**: `metrics` の `advance = 1400;` /
   `advance = 1400.px;`（後者は従来、誤誘導のcast具体策が
   出ていた）→ funits型であること、`var x: px = 1;` /
   `var x: funits = 180;` → 単位付きリテラル形を明記。
5. **他言語の癖・第2弾（TH001）**: `elif`（条件後の `{` で
   報告される）、三項演算子 `? :`、`#` コメント、`1_000`、
   `glyph(H)` / `glyph "H"`、prep内・トップレベルの `fn`
   （fpgm内のみ）、`px(x)` 形式の変換（`cast<px>(...)`）、
   for-in、`if`/`while` の括弧漏れ、`**`、`metrics` の
   `advance:`、`kerning` の `pair(...) =`、文字列変数、
   ブロック後の `;`、末尾カンマに、それぞれ正しい形の
   具体策を追加した。
6. **TH010/TH057/TH050/TH107**: `True`/`False`→小文字、
   `None`/`null` は無いこと、未宣言のforループ変数への
   宣言形、`len(t)`→`t.length`、`min`/`max`/`abs`/`print`
   の組み込みが無いこと、重複グリフ宣言のグリフ名明示、
   `if (x)` → `if (x != 0)` の比較形を追加した。

## 正常入力の生成バイト不変（修正前後SHA-256比較）

| ケース | バイト数 | SHA-256（前後同一） |
|---|---:|---|
| examples/hello.tsharp | 968 | `9d2643200f39f2b7…` |
| examples/compute.trs | 1,172 | `44429d537b01aa67…` |
| examples/turing-sieve.trs | 9,180 | `b066db33e566e705…` |
| examples/font-metrics.tsharp＋outline-H.json | 1,108 | `1115c71978c11aa6…` |
| 本系統 life（DejaVu Sans Mono Q） | 5,240 | `2a4bbffb12276bec…` |
| 本系統 italic a/t/s | 1,536 | `a7f253cc5fac6646…` |
| 本系統 Modify FreeMono Bold M+w | 458,444 | `8f2dd0dd5df57150…` |

7件全て修正前後でSHA-256一致（本系統3件は修正前に生成した
出力との比較、他4件は修正前後の再生成比較）。

## テスト

- 新規 `test_compiler133_realuse_a.py`: **45/45 PASS**
  （必須用途3つの端から端まで＋上記診断修正＋正常入力
  ハッシュ。壁時計約10秒）
- 既存 `test_cli.py`: 60/60 PASS
- 既存 `test_compiler130_realuse_a.py`: 17/17 PASS
- 既存 `test_compiler131_realuse_a.py`: 26/26 PASS
- 既存 `test_compiler132_realuse_a.py`: 29/29 PASS
- 統合回帰全体は統合担当の範囲（本系統では未実行）。

## 残課題・報告のみ（編集範囲外）

- TH002の診断位置自体は文末・閉じ括弧など一定せず、不足
  している輪郭・軸を位置では指さない。本系統では具体策に
  グリフ名を出すところまでで、位置の改善は意味論側の判断。
- 前弾までの申し送り（空ソース警告、帯域値の診断提示、
  `.otf` 拡張子警告、`Baseline.ShiftX` のTH002分類、
  `--list-references` の規模）は本系統の編集範囲外のため
  未着手で、状態は変わっていない。
- FreeMono Bold級（3,488グリフ）Modifyの数秒は既知の性能
  制限の範囲で、保証はしない。
- 残FAIL・既知制限はLIMITATIONS.mdのとおり不変。
  型検査網羅性未証明、K08義務矛盾不在未証明、Lean未完等を
  本系統の実使用で解消したとは主張しない。
