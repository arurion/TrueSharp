# コンパイラ第八十六弾（compiler88）系統A 報告（2026-12-23）

残FAIL「直接 Payload 経路の実体化済み `post` `numGlyphs` 欄
不整合」を中心に実測した。直接 Payload 入口
（`modify_proto.make_plan`・`apply_modify`・`plan_bases`）は
`modify/modify_proto.py` にあり、系統Aの編集範囲
（`modify/source.py`・`modify/generate.py`）の判定を通らない
ため、その経路自体は本系統では閉じられず残FAILとして維持する
（理由と統合担当への明記は下記）。一方、同じ evasion が
ソース・生成経路の形式別内容にも残っていたため、reader が
残る生 `post` 全体の判定へ拡張して是正した。いずれも既存
コード `TH070`（新規診断なし、文面も既存と同一）。正常入力
バイトは不変、誤拒否は追加していない。GA・凍結・完了宣言
ではない。UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴88・統合回帰・ZIP・pushは統合担当が
直列実施する。`modify/modify_proto.py`（系統B）・仕様・
STATUS・統合報告・ZIP・ga-lean配下には触れていない。
serif系TH067緩和はユーザー裁定が必要なため触れていない。
受け入れ31件は分母分離のため統合報告側で単独実行する。

## 実測（是正前）

- 直接 Payload 経路: 形式2.0 `numGlyphs=4`・形式4.0 長さ
  違いを `post` 実体化済み・reader 残存形で渡すと
  `plan_bases`・`make_plan`・`apply_modify` が受理し、
  保存まで通ってグリフ順は3件のまま黙って正規化された
  （未実体化では既存 `TH070`）。形式2.0 末尾余分1B等の
  内容不整合も実体化済み形では `make_plan` が受理した。
  入口が modify_proto 側にあり、generate/source 側の判定を
  追加してもこの経路は通らない。モンキーパッチや新規
  ラッパーAPI追加では既存経路は閉じないため、本系統では
  無理に閉じず残FAILとする。
- ソース・生成経路の内容 evasion: 形式2.0 の末尾余分1B・
  未使用追加名・追加名+末尾余分、形式1.0・3.0 の長さ33B
  は、未実体化では compiler76 の既存 `TH070` だが、`post`
  を先に実体化すると `program_from_source`・
  `generate_payload`（空・幾何opsとも）・`extract_outline`・
  `cap_height_ref` が受理した（compiler87 の `numGlyphs`
  欄と同じく、実体化で余分バイトの情報が落ちるが reader
  が残る形では生内容がまだ読める）。
- `extract_outline`・`cap_height_ref` は未実体化でも形式別
  内容を判定しておらず、追加名切断（索引258・999）・空名・
  標準名重なり・追加名切断・末尾余分を受理した。名前索引列
  切断（長さ34・36B）、固定ヘッダ切断（長さ0・3・20・31B）、
  不正 `formatType`（0.0・2.5・5.0）では `cap_height_ref`
  が未捕捉例外（`IndexError`・`ValueError`・`struct.error`・
  `TTLibError`）となった。
- 対照として、reader が無い構築形の末尾余分、実体化後に
  `formatType` を変えた形、WOFF の抽出・CapHeight、正常な
  追加名・索引重複・形式1.0/3.0/4.0 正常形は既存受理である。

## 是正内容

- `modify/generate.py` の `_check_post_num_glyphs_raw` を、
  reader に残る生 `post` 全体の判定へ拡張した。判定は
  固定ヘッダ長32B未満、不正 `formatType`（1.0・2.0・3.0・
  4.0 以外）、形式1.0・3.0 の固定長32Bと形式1.0 の
  `maxp.numGlyphs` 258件上限、形式2.0 の `numGlyphs` 欄
  （切断・`maxp` との不一致）・名前索引列切断・追加名の
  厳密解析（切断・空・標準名重なり）・末尾余分バイト、
  形式4.0 の長さである。文面は compiler72・75・76 と同一、
  既存コード `TH070` のみで新規診断はない。呼び出し箇所は
  従来どおり `generate_payload`・`extract_outline`・
  `cap_height_ref` と `modify/source.py` の
  `program_from_source`（`modify_source`・
  `modify_generated` はこの経由）であり、コメントへ
  compiler88 の範囲を追記した。`post` は実体化せず
  reader 位置も戻す。
- reader が無い構築形、実体化後に `formatType` 自体を
  変えた形（形式変換の編集と区別できない）、WOFF 等の
  flavor 形、生 `post` が読めない形は証明できないため
  判定しない（残FAIL、既存受理維持）。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜87 と一致）。
  システムの glyf フォント1,844件を `post` 実体化済み・
  reader 残存形で本判定に通し、誤拒否0件だった
  （glyf/post を欠く1件は対象外）。
- 旧期待追随は無い（既存テストの期待変更なし）。

## テスト

- 新規 `modify/test_compiler88_k05a.py` 96/96 PASS
  （分母は本スイート96件のみ）。実体化済み内容不整合
  5形×5入口 `TH070`、未実体化内容不整合6形×
  extract/cap、切断・不正形式7形×extract/cap、形式1.0
  `maxp.numGlyphs=259` の extract/cap、生判定の不実体化・
  reader位置不変、構築形・`formatType` 変更の残FAIL境界
  受理、正常な追加名AB（未実体化・実体化済み）×5入口、
  正常形式4形×3入口、ファイル入口 `modify_source`
  `TH070` と出力なし、WOFF 抽出・CapHeight 受理、
  実フォント5件（DejaVuSans・DejaVuSansMono・
  NotoSans-BoldItalic・LiberationSerif・Sazanami）の
  実体化済み post・CapHeight 受理、出力バイト不変2件を
  含む。直接 Payload 経路の受理は、系統B・統合担当が
  同弾で閉じる場合と競合しないよう境界として固定して
  いない。
- 関連回帰22スイートを実行し全て全件PASS:
  `modify/test_compiler75_k05a.py` 94/94、76a 102/102、
  77a 95/95、78a 79/79、79a 51/51、80a 104/104、
  81a 64/64、82a 54/54、83a 54/54、84a 48/48、
  85a 61/61、86a 73/73、87a 87/87、
  compiler2_replace 42/42、k05_modify_api 110/110、
  k05_modify_types 49/49、test_modify 74/74、
  integration 23/23、integration2 39/39、
  integration3 31/31、integration4 38/38、
  integration5 75/75（分母は各スイート単独、合算しない）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴88に、reader が残る生 `post` の形式別内容
  不整合の境界を明記すること。固定ヘッダ長・`formatType`・
  形式1.0/3.0 固定長と形式1.0 の258件上限・形式2.0 の
  `numGlyphs` 欄と名前索引列・追加名・末尾余分・形式4.0
  長さが不整合な形を、ソース・生成経路
  （`program_from_source`・`generate_payload`・
  `extract_outline`・`cap_height_ref`）で実体化の有無に
  よらず既存コード `TH070`（新規診断なし）とする。
  構築形・`formatType` 変更形・WOFF 抽出/CapHeight・
  正常入力バイト不変も併記すること。
- 直接 Payload 経路（`make_plan`・`apply_modify`・
  `plan_bases`）の実体化済み `post` 欄・内容不整合は、
  入口が modify_proto 系にあるため本系統では閉じて
  いないことを明記すること。閉じる場合は modify_proto
  側の入口判定（`_check_num_glyphs` の生 `post` 節や
  `_check_post_content`）で、実体化済みでも reader が
  残る形では生宣言・生内容を読む形が、ソース・生成
  経路と同一境界になる。

## 変更ファイル

- `modify/generate.py`
- `modify/source.py`（呼び出し箇所コメントのみ）
- `modify/test_compiler88_k05a.py`（新規）
- `reports/compiler88-residual-a.md`（本報告）

## 残FAIL

- 直接 Payload 経路の実体化済み `post` `numGlyphs` 欄・
  形式別内容不整合（modify_proto 系、本系統の編集範囲
  では閉じられない）、reader が無い構築形の実体化済み
  `post` での欄・内容不整合（正常形と区別できない形）、
  実体化後に `formatType` 自体を変えた形、WOFF 等
  flavor 形の内容不整合、パディング配分の範囲内で境界を
  ずらした形、区間が偶然有効な別グリフとして読める形、
  必須テーブル内容の構造不正全般の残り、後方ジャンプ
  越し保持状態、上界証明不能な動的添字/点番号、非単点
  FDEF ID、CVT 規範の本文明記、注釈なし素通り（意図的
  維持）、UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
