# コンパイラ第八十八弾（compiler90）系統A 報告（2026-12-23）

残FAIL「reader が無い構築形の実体化済み `post` での欄・
内容不整合」「実体化後に `formatType` 自体を変えた形」の
うち、実体化済み属性（グリフ順・`extraNames`・`mapping`）
から宣言形式でグリフ名を表せないことが証明できる形を
是正した。compiler89 は reader に残る生 `post` の不整合を
全入口で止めたが、構築形と形式変更形は生情報が落ちるため
残FAILだった。本弾は `_check_post_content` の実体化済み
判定へ宣言形式との整合を加え、`open_input`（lazy は生
判定）・`plan_bases`・`make_plan`・`apply_modify`
（`modify_file` は `open_input` 経由）・`generate_payload`・
`program_from_source` の全入口で既存コード `TH070`
（新規診断なし）で部分変更前に止める。正常入力バイトは
不変、誤拒否は追加していない。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を維持）。
仕様変更履歴90・統合回帰・ZIP・pushは統合担当が直列実施
する。仕様・STATUS・統合報告・kit系には触れていない。
serif系TH067緩和はユーザー裁定が必要なため触れていない。
受け入れ31件は分母分離のため統合報告側で単独実行する。

## 実測（是正前）

- 3グリフ合成フォントの構築形（reader 無し）と形式変更形
  （reader 残存・実体化後に `formatType` 変更）で、形式1.0
  のグリフ順が標準名列でない形（`.notdef,H,A`）は全入口を
  受理し、保存・再読込で全グリフ名が標準名
  （`.notdef,.null,nonmarkingreturn`）へ化け cmap の指す
  名も変わった。
- 形式4.0 で文字コードへ往復できない名は、foo・AB・
  A.swash・u1F600・uniFFFF が `glyphNNNNN` へ、uni0048 が
  H へ、単独の H#1 が H へ黙って化け、uniZZZZ・uni004G
  等の uni+非16進名は保存時に未捕捉 `ValueError` となった。
- 形式2.0 の末尾未使用追加名（`extraNames=['ZZZ']`）は
  保存した出力自体が末尾余分バイトとして生 `post` 検査に
  `TH070` で弾かれる壊れた出力になった。`mapping` の
  キーがグリフ順に無い形は保存時に黙って破棄され、
  PostScript 名重複が #連番形でない形（`{'H':'A'}`、
  `{'H':'ZZZ','A':'ZZZ'}`）は再読込で後方が #連番へ
  黙って改名され、使われる追加名の索引が65,535を超える
  形（追加名65,279件で末尾を使用）は保存時に未捕捉
  `OverflowError` となった。
- 対照として、形式1.0 標準名列・形式3.0 内部名・形式4.0
  の `.notdef,H,A`／`glyph00000`／`glyph00001`／
  `H,H#1`／uni0000、形式2.0 の `mapping` 付け替え・
  重複 #連番形・末尾でない未使用追加名・重複追加名は
  保存・再読込で保持される既存受理だった。生 `post` の
  末尾余分・`numGlyphs` 欄不整合が落ちた構築形と形式3.0
  への変更形は実体化済み属性が正常形と一致し区別できない。

## 是正内容

- `modify/modify_proto.py` の `_check_post_content`
  実体化済み判定へ次を加えた（いずれも既存 `TH070`）。
  形式1.0 はグリフ順が標準名列の先頭 `numGlyphs` 件と
  一致すること。形式4.0 は各名が AGL 名・uniXXXX・
  `glyphNNNNN`（gid位置と一致）・重複の #連番形として
  文字コードへ往復すること（uni+非16進名は未捕捉例外に
  なるため明示して止める。gid0 の `.notdef` は文字コード
  無し 0xFFFF の慣用名として往復扱いする）。形式2.0 は
  `mapping` キーがグリフ順に含まれること、PostScript 名
  重複の再読込結果（`build_psNameMapping` と同一規則の
  シミュレーション）がグリフ順と一致すること、使われる
  名前索引が65,535以下であること、追加が無く末尾の
  追加名が未使用でないこと（付け替え先等の新しい追加名が
  後ろへ付く形では元の末尾も再読込で読まれるため受理）。
- グリフ順は font のキャッシュ済み `glyphOrder`、無ければ
  `post.glyphOrder` 一時属性だけを見て新たに導出せず、
  列でない・空名・重複・件数不一致の形は既存の
  glyphOrder／numGlyphs 検査の診断へ委ねる。グリフ順が
  証明できない stub 形は判定しない。名前を持たない
  形式3.0 の内部名、`mapping` 付け替え自体（PostScript 名
  が重複しない形）、末尾でない未使用追加名・重複追加名、
  重複名の #連番形は既存受理として維持する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ `673015a6643118e7…`、
  DejaVuSans Modify Align の出力ハッシュ
  `a44655de8212…` は compiler83〜89 と一致）。
  システムの glyf フォント1,844件（形式2.0 が1,843件・
  3.0 が1件、glyf/post を欠く1件は対象外）を `post`
  実体化済み・グリフ順導出済みで本判定に通し、誤拒否
  0件だった。
- 旧期待追随はいずれも計上強化方向のみで期待緩和では
  ない。`modify/test_compiler72_k05.py` の正常形式1.0
  フィクスチャを標準名列の正常形へ寄せ、
  `modify/test_compiler77_k05a.py` の形式1.0 ヘッダ検査
  フィクスチャも標準名列へ寄せ、
  `modify/test_compiler78_k05a.py` の形式1.0 256文字
  内部名の受理期待を `TH070` へ更新し、
  `modify/test_compiler76_k05a.py` の `mapping`
  付け替え先 bar（標準名のため元の追加名 foo が末尾
  未使用となり出力が末尾余分になる形）を非標準名 qux
  へ寄せた。各テストの本来の意図（形式値・ヘッダ欄・
  長い内部名・付け替え自体の受理）は不変である。

## テスト

- 新規 `modify/test_compiler90_residual_a.py` 93/93 PASS
  （分母は本スイート93件のみ）。構築形の不整合10形×
  直接3入口 `TH070`、apply_modify 拒否時のテーブル集合・
  グリフ順不変、形式変更形5形の make_plan `TH070`、
  generate/program 同一境界3形×2入口、正常13形×直接
  3入口、stub 2件、ファイル入口の正常形式1.0・4.0 受理、
  実フォント5件（DejaVuSans・DejaVuSansMono・
  NotoSans-BoldItalic・LiberationSerif・Sazanami）の
  実体化済み post 本判定・plan_bases 受理、出力バイト
  不変2件を含む。
- 関連回帰31スイートを実行し全て exit 0:
  `modify/test_compiler72_k05.py` 66/66、73a 148/148、
  74a 150/150、75a 94/94、76a 102/102、77a 95/95、
  78a 79/79、79a 51/51、80a 104/104、81a 64/64、
  82a 54/54、83a 54/54、84a 48/48、85a 61/61、
  86a 73/73、87a 87/87、88a 96/96、88b 44/44、
  89残A 73/73、90残A 93/93、k05_modify_api 110/110、
  k05_modify_types 49/49、k06_modify 56/56、
  integration3 31/31、ほか compiler2_replace・
  compiler25_dsig・test_modify・integration・
  integration2・integration4・integration5 は exit 0
  （分母は各スイート単独、合算しない）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴90に、reader が無い構築形と実体化後に
  `formatType` を変えた形のうち宣言形式でグリフ名を
  表せない形（形式1.0 標準名列との不一致、形式4.0
  文字コードへ往復できない名・uni+非16進名、形式2.0 の
  `mapping` キー不在・PostScript 名重複の非 #連番形・
  末尾未使用追加名・名前索引65,535超過）が全入口で
  既存コード `TH070`（新規診断なし）になることを明記
  すること。形式3.0 内部名・`mapping` 付け替え・末尾で
  ない未使用追加名・重複追加名・#連番形・gid0 の
  `.notdef`（形式4.0）の既存受理、区別できない構築形と
  形式3.0 への変更形の残FAIL、正常入力バイト不変も
  併記すること。
- 旧期待追随は test_compiler72・76・77・78 の上記4件
  のみで計上強化方向であることも併記すること。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/generate.py`・`modify/source.py`
  （残FAIL境界コメントの追随のみ）
- `modify/test_compiler72_k05.py`・
  `modify/test_compiler76_k05a.py`・
  `modify/test_compiler77_k05a.py`・
  `modify/test_compiler78_k05a.py`（旧期待追随）
- `modify/test_compiler90_residual_a.py`（新規）
- `reports/compiler90-residual-a.md`（本報告）

## 残FAIL

- 生 `post` の欄・内容そのものが落ちた構築形（末尾余分・
  `numGlyphs` 欄の不整合等で実体化済み属性が正常形と
  一致する形）、形式3.0 への変更形と形式3.0 の内部名
  不整合、WOFF 等 flavor 形の内容不整合、パディング
  配分の範囲内で境界をずらした形、区間が偶然有効な別
  グリフとして読める形、必須テーブル内容の構造不正
  全般の残り、後方ジャンプ越し保持状態、上界証明不能な
  動的添字/点番号、非単点 FDEF ID、CVT 規範の本文明記、
  注釈なし素通り（意図的維持）、UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
