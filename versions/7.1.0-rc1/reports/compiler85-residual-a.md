# コンパイラ第八十三弾（compiler85）系統A 報告（2026-12-23）

残FAIL「Unicode `cmap` を持たない形」の調査と部分是正。
全入口を一律 `TH070` で止める形では閉じられないことを
実測し、編集範囲内（`modify/modify_proto.py` 系）で
閉じられる入口は既存コード `TH071` で是正した。
ソース・生成経路の未捕捉例外は編集範囲外
（`modify/source.py`・`modify/generate.py`。系統Bと
分離のため `kit/patched/fullpath.py`・generate系には
触れていない）のため残FAILとして残す。無理に一律停止
で閉じていない。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴85・統合回帰・ZIP・pushは統合
担当が直列実施する。serif系TH067緩和はユーザー裁定が
必要なため触れていない。受け入れ31件は分母分離のため
統合報告側で単独実行する。

## 実測（是正前）

Unicode `cmap` を持たない形として、空 `cmap`、
Mac (1,0) 形式6のみ、symbol (3,0) 形式4のみ、
Windows非Unicode (3,2) 形式4のみ、形式14 (0,5) のみ
（直接形）を測った。いずれも `getBestCmap()` は
`None` を返す（空の Unicode 辞書形は `{}` で別形）。

- 保持経路は正当であった。全形で `open_input`
  （`cmap` 不実体化）、`modify_file`（空 Payload・
  gid Payload、出力 `cmap` バイトは入力と一致）、
  直接 `make_plan`・`plan_bases`、`apply_modify`
  迂回、`generate_payload`（空 Program・gid/name
  空ops）、`resolve_glyph` の gid/name 指定が受理
  された。仕様5.7.1.1は `cmap` テーブルの存在のみを
  必須とし、5.7.5.1は `cmap` をバイト列保持、
  5.7.3は gid/name 指定を認める。compiler80が空
  `cmap` 直接形の受理を既存受理として固定している
  こととも整合する。したがって全入口一律 `TH070`
  は正当な保持・gid/name 指定の誤拒否になり、
  採らなかった。
- 安全側でない部分は `getBestCmap()` の `None` への
  未対応による未捕捉例外であった。
  - `resolve_glyph(unicode_cp=)`（gid併記含む）と、
    それ経由の `generate_payload`（unicode_cp 指定）
    が未捕捉 `AttributeError`。
  - `program_from_source`・`modify_source` が
    `modify/source.py` の `cmap` 反復
    （`for cp, gname in cmap.items()` 等）で未捕捉
    `TypeError`（`modify_source` は出力なし）。
  - `generate_payload` の gid/name 幾何opsが
    `modify/generate.py` の `cap_height_ref` で
    未捕捉 `AttributeError`。

## 是正内容（本系統の編集範囲内）

- `modify/modify_proto.py` の `resolve_glyph` で、
  Unicode `cmap` が無い場合の unicode 指定を
  未収録符号位置と同じ既存コード `TH071`
  （仕様5.7.3-4、新規診断なし）とした。これにより
  `generate_payload` の unicode_cp 指定入口も
  `TH071` で止まる。gid/name 指定と保持経路の既存
  受理は維持し、正常入力バイトは不変である
  （DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83/84 と一致。合成
  正常入力の `modify_source` 出力も
  `673015a6643118e7…` で固定した）。旧期待追随は
  無い（既存テストの期待変更なし。緩和ではない）。
- `_check_cmap_references` の docstring にも、
  Unicode `cmap` を持たない形を本判定では止めない
  境界と、残FAILの所在を明記した。

## 残FAIL（閉じられなかった部分と正しい是正）

- `program_from_source`・`modify_source` の未捕捉
  `TypeError` と、`generate_payload` 幾何opsの
  `cap_height_ref` 未捕捉 `AttributeError` は、
  `modify/source.py`（`_name_to_cp` と
  `program_from_source` の `cmap` 取得2箇所）と
  `modify/generate.py`（`cap_height_ref` 1箇所）の
  修正が要るため、本系統の編集範囲では閉じられ
  なかった。新規テストでは残FAIL境界として未捕捉
  例外の現状を固定しており、是正時に要更新である。
- 正しい是正は一律 `TH070` ではなく、各箇所で
  `getBestCmap()` の `None` を空辞書として扱うこと
  である。根拠は空の Unicode 辞書形の既存挙動で、
  `program_from_source` は受理し `modify_source`
  は `TH071`（U+0041 が cmap にない）となることを
  実測した。`cap_height_ref` は H 不在時の
  `head.yMax` フォールバック（仕様5.7.4.2）へ
  落ちるのが正しい。統合担当または次弾で
  source/generate 系を編集できる系統が実施する
  こと。その際は本報告の残FAIL境界チェック
  （`test_compiler85_k05a.py` の4件）を、受理・
  `TH071` の期待へ更新すること。

## テスト

- 新規 `modify/test_compiler85_k05a.py` 61/61 PASS
  （分母は本スイート61件のみ）。Unicode `cmap` を
  持たない4形×（`getBestCmap` None・`open_input`
  不実体化・`modify_file` 空/gid Payload の
  `cmap` バイト保持・`make_plan`/`plan_bases`・
  `generate_payload` 空/gid/name・`resolve_glyph`
  gid/name 受理・unicode/gid併記 `TH071`・
  `generate_payload` unicode_cp `TH071`）、
  `apply_modify` 迂回、形式14のみ直接形、残FAIL
  境界4件と出力なし、空 Unicode 辞書形との対照
  4件、正常入力の解決・出力バイト不変2件・幾何
  ops受理、実フォント5件（DejaVuSans・
  DejaVuSansMono・NotoSans-BoldItalic・
  LiberationSerif・Sazanami）の Unicode `cmap`
  あり・H解決を含む。
- 関連回帰は下記のとおり（分母は各スイート単独、
  合算しない）。

- 関連回帰16スイートを実行し全て全件PASS:
  `modify/test_compiler78_k05a.py` 79/79、79a 51/51、
  80a 104/104、81a 64/64、82a 54/54、83a 54/54、
  84a 48/48、compiler2_replace 42/42、
  k05_modify_api 110/110、k05_modify_types 49/49、
  test_modify 74/74、integration 23/23、
  integration2 39/39、integration3 31/31、
  integration4 38/38、integration5 75/75（分母は各
  スイート単独、合算しない）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴85に、Unicode `cmap` を持たない形
  （空 `cmap`・Mac/symbol等の非Unicodeサブテーブル
  のみ・形式14のみ）の境界を明記すること。保持
  経路（`open_input`・`modify_file`・`make_plan`・
  `apply_modify`・`plan_bases`・`generate_payload`
  空/gid/name空ops）と gid/name 指定は既存受理の
  まま、`cmap` バイト保持も維持する。unicode 指定
  は既存コード `TH071`（新規診断なし）である。
  正常入力バイト不変も併記すること。
- `program_from_source`・`modify_source`・
  `generate_payload` 幾何opsの未捕捉例外は残FAIL
  として維持すること（正しい是正は source/generate
  側で `None` を空辞書として扱うことであり、一律
  `TH070` ではない）。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler85_k05a.py`（新規）
- `reports/compiler85-residual-a.md`（本報告）

## 残FAIL

- Unicode `cmap` を持たない形のソース・生成経路
  （上記。`modify/source.py`・`modify/generate.py`
  の `getBestCmap()` None 未対応）、実体化済み
  `post` での `numGlyphs` 欄不整合（正常形と区別
  できない形）、グリフ順が証明できない実体化済み
  形の輪郭数、パディング配分の範囲内で境界を
  ずらした形、区間が偶然有効な別グリフとして
  読める形、必須テーブル内容の構造不正全般の
  残り、後方ジャンプ越し保持状態、上界証明不能な
  動的添字/点番号、非単点 FDEF ID、CVT 規範の
  本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
