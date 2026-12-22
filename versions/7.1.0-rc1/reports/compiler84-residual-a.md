# コンパイラ第八十二弾（compiler84）系統A 報告（2026-12-23）

残FAIL縮小。候補の実体化済み `post` での `numGlyphs`
欄不整合は安全側でない既存受理として閉じられない
ことを実測し、同じ `modify_proto` 系残FAILから輪郭数
-2以下（var複合・未定義）の安全側でない受理を是正
した。GA・凍結・完了宣言ではない。UNINTEGRATED 3件
ほか既知残FAILは未解消（FAIL表示を維持）。仕様変更
履歴84・統合回帰・ZIP・pushは統合担当が直列実施する。
serif系TH067緩和はユーザー裁定が必要なため触れて
いない。`kit/patched/fullpath.py` 系と `ga-lean` の
ファイルには触れていない。受け入れ31件は分母分離の
ため統合報告側で単独実行する。

## 候補の実測（選定理由）

- 形式2.0 で生 `post.numGlyphs` が大きい側（4・99、
  追加索引・追加名付き含む）は、実体化すると欄・余分
  索引・追加名の情報自体が失われ、`post.glyphOrder`・
  `extraNames`・`mapping` が正常形と一致して
  `make_plan` を受理した。正常形と区別できないため、
  止めれば正常入力の誤拒否になる。
- 形式2.0 の小さい側（1・2）は実体化後も既存
  `TH070`（`post.mapping` の空名）で止まり、0 は
  実体化自体が fontTools の未捕捉 `ValueError` で
  入口へ到達しない。
- 形式4.0 の長さ違い（索引2件・4件・0件）も実体化後は
  `glyphNNNNN` 名の正常な無名グリフと区別できない。
- キャッシュ済み `glyphOrder` と残存
  `post.glyphOrder` の件数違いは compiler78 が保存で
  使われず出力不変として既存受理と明示した形である。
- Unicode `cmap` を持たない形（空・Mac形式のみ）は
  `modify_file` の保持が正当で、`modify_source`・
  `program_from_source` の未捕捉 `TypeError` のみが
  問題であり、`modify_proto` の全入口停止では正当な
  保持まで壊すため選ばなかった。

## 発見（是正前の実測）

- 生 `glyf` の H ヘッダ輪郭数を -2・-3・-4・-32768 に
  したファイルは `open_input` を素通りし、
  `modify_file`・直接 `make_plan`・
  `program_from_source` が未捕捉
  `IndexError`/`struct.error` となった。
- 正規の var複合（輪郭数-2、軸数0の部品2件で区間
  ちょうど）も `modify_file` は保持したが
  `modify_source` は未捕捉 `NotImplementedError`
  （VarComposite 描画不可）であった。ゼロパディング
  付きではパディングが余分な `.notdef` 部品として
  読まれる形もあった。
- 直接 TTFont で展開済みグリフ・未展開 `data`・属性
  だけの輪郭数-2・-3 は `make_plan`・`plan_bases`・
  `generate_payload` を素通りし、保存時に未捕捉
  `AttributeError` か輪郭数-3 のままの不正出力、区間が
  縮む黙った正規化となった。構築形（reader なし）でも
  同形であった。

## 是正内容

- 輪郭数-2以下を既存コード `TH070`（新規診断なし）で
  全入口（`open_input`・`make_plan`・`apply_modify`・
  `plan_bases`・`generate_payload`・
  `program_from_source`）共通に、部分変更前に止める。
  -2 は var複合で可変フォントの構造であり
  `fvar`・バリエーションテーブルと同様に対象外、
  -3以下は未定義であるため、消費長を証明して保持
  するのではなく対象外構造として止める。
- 判定は生 `glyf` 区間ヘッダ
  （`_check_loca_intervals`）と、実体化済み `glyf` で
  グリフ順が証明できる範囲（キャッシュ・`glyf`/`post`
  一時属性）のグリフ実体（`numberOfContours` 属性・
  未展開 `data` 先頭のどちらかが -2以下）である。
  `make_plan` 後破壊・`make_plan` 迂回でも
  `apply_modify` が部分変更前に止める。
- 空グリフ・輪郭数0・単純・複合（-1）・グリフ順に
  無い余分な辞書項目・lazy 正常入力は既存受理のまま
  で、正常入力バイトは不変である（Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83 と一致）。
  旧期待追随は `test_compiler82_k05a.py` の stub
  var複合受理1件を `TH070` へ変えたのみで、期待緩和
  ではない。

## テスト

- 新規 `modify/test_compiler84_k05a.py` 48/48 PASS
  （分母は本スイート48件のみ）。候補境界5件（大きい
  側3形・小さい側既存 `TH070`・形式4.0）、生輪郭数
  -2・-3・-4・-32768 の `open_input`/`modify_file`
  `TH070` と出力なし、正規 var複合の3入口、直接
  TTFont 3形、構築形の他入口3件、`make_plan` 後破壊と
  迂回の `apply_modify` `TH070`（テーブル集合不変
  付き）、stub 生・実体・順未導出残FAIL境界、既存
  受理（正常・複合・輪郭数0・余分な辞書項目・lazy
  不実体化と正常受理・`modify_source` 正常）、実
  フォント5件（DejaVuSans 6,253・DejaVuSansMono
  3,377・NotoSans-BoldItalic 3,327・LiberationSerif
  2,602・Sazanami 13,584グリフ）の正常・不実体化、
  LiberationSerif 展開済み構築形の受理、出力バイト
  再現一致を含む。
- 関連回帰21スイートを実行し全て exit 0:
  `modify/test_compiler56_k05.py` 26/26、
  58 37/37、73a 148/148、74a 150/150、75a 94/94、
  76a 102/102、77a 95/95、78a 79/79、79a 51/51、
  80a 104/104、81a 64/64、82a 54/54、83a 54/54、
  k05_modify_api 110/110、k05_modify_types 49/49、
  test_modify 74/74、integration 23/23、
  integration2 39/39、integration3 31/31、
  integration4 38/38、integration5 75/75（分母は各
  スイート単独、合算しない）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴84に、輪郭数-2以下（-2 var複合・
  -3以下未定義）の `TH070` 境界を明記すること。
  判定範囲は生 `glyf` 区間ヘッダと、実体化済み
  `glyf` でグリフ順が証明できる範囲のグリフ実体
  （属性・未展開 `data` 先頭）であり、全入口共通・
  部分変更前である。空グリフ・輪郭数0・単純・複合
  （-1）・余分な辞書項目・lazy 正常入力の既存受理と
  正常入力バイト不変も併記すること。
- 候補の実体化済み `post` `numGlyphs` 欄不整合は
  正常形と区別できないため残FAILとして維持すること
  （大きい側・形式4.0 長さ違い。小さい側の形式2.0 は
  既存 `TH070`）。Unicode `cmap` を持たない形、
  グリフ順が証明できない実体化済み形の輪郭数も
  残FAILとして維持すること。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler84_k05a.py`（新規）
- `modify/test_compiler82_k05a.py`（旧期待追随1件）
- `reports/compiler84-residual-a.md`（本報告）

## 残FAIL

- 実体化済み `post` での `numGlyphs` 欄不整合
  （正常形と区別できない形）、Unicode `cmap` を
  持たない形、グリフ順が証明できない実体化済み形の
  輪郭数、パディング配分の範囲内で境界をずらした形、
  グリフ順・compile 長が証明できない構築形、区間が
  偶然有効な別グリフとして読める形、必須テーブル
  内容の構造不正全般の残り、後方ジャンプ越し保持
  状態、上界証明不能な動的添字/点番号、非単点
  FDEF ID、CVT 規範の本文明記、注釈なし素通り
  （意図的維持）、UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
