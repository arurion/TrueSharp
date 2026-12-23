# コンパイラ第八十四弾（compiler86）系統A 報告（2026-12-23）

残FAIL「Unicode `cmap` を持たない形」のソース・
生成経路を是正した。compiler85 で `resolve_glyph`
は `TH071` 化済みであったが、`program_from_source`・
`modify_source`・`generate_payload` 幾何ops は
`getBestCmap()` の `None` 未対応で未捕捉例外のまま
残っていた。本弾では `modify/source.py`・
`modify/generate.py` の3箇所で `None` を空辞書として
扱い、空の Unicode 辞書形の既存挙動と一致させた。
一律停止はしておらず、保持経路と gid/name 指定の
既存受理は維持し、誤拒否は追加していない。正常入力
バイトは不変である。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。仕様変更履歴86・統合回帰・ZIP・pushは統合
担当が直列実施する。`modify/modify_proto.py`・仕様・
STATUS・統合報告・ZIP・生成器には触れていない。
serif系TH067緩和はユーザー裁定が必要なため触れて
いない。受け入れ31件は分母分離のため統合報告側で
単独実行する。

## 実測（是正前）

空 `cmap`、Mac (1,0) 形式6のみ、symbol (3,0)
形式4のみ、Windows非Unicode (3,2) 形式4のみの
各ファイル形と、形式14 (0,5) のみ直接形で測った。
いずれも `getBestCmap()` は `None` を返す。

- `program_from_source`（宣言あり・空ソースとも）と
  `modify_source` が `modify/source.py` の `cmap`
  反復で未捕捉 `TypeError`
  （`'NoneType' object is not iterable`）。
  `modify_source` は出力なし。
- `generate_payload` の gid/name 幾何opsと
  `cap_height_ref` 単体が `modify/generate.py` で
  未捕捉 `AttributeError`
  （`'NoneType' object has no attribute 'get'`）。
- `_name_to_cp` も未捕捉 `AttributeError`
  （`'items'`）であった。
- 対照の空 Unicode 辞書形（`getBestCmap()` が `{}`）
  では、`program_from_source` は受理し、
  `modify_source` は宣言グリフについて `TH071`
  （U+0041 が cmap にない）、空ソースは受理して
  `cmap` バイト保持、`cap_height_ref` は
  `head.yMax` フォールバック、gid/name 幾何opsは
  受理、unicode_cp 幾何opsは `TH071` であった。
  これが是正後の期待である。

## 是正内容

- `modify/source.py` の `_name_to_cp` と
  `program_from_source`、`modify/generate.py` の
  `cap_height_ref` の3箇所で
  `font.getBestCmap() or {}` とし、`None` を空辞書
  として扱う。各箇所に境界のコメントを付けた。
  新規診断は無い。
- 是正後の挙動は空 Unicode 辞書形と一致する。
  `program_from_source` は受理し（宣言グリフは
  unicode_cp へ写る）、`modify_source` は宣言ありで
  既存コード `TH071`（compiler85 の `resolve_glyph`
  判定。「Unicode cmap を持たず U+0041 が cmap に
  ない」）となり出力は作らない。宣言の無いソース
  （空ソース、`[[modify.glyphs]]` の gid/name 指定
  のみ）は受理し、`cmap` バイトを保持する。
  `generate_payload` の gid/name 幾何opsは受理し
  （両指定の命令列は同一）、CapHeight 参照は H
  不在時の `head.yMax` フォールバック（仕様
  5.7.4.2）へ落ちる。unicode_cp 指定は `TH071` の
  ままである。
- 複数文字の post 名宣言（例 `glyph("Alpha")`）は
  空 Unicode 辞書形と同様に `TH071`（診断あり。
  未捕捉例外ではない）で、name 指定の生成自体は
  受理する。正常形では同宣言は受理する。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83/84/85
  と一致。正常形の `cap_height_ref` は `head.yMax`
  を変えても H の ymax のままであることを固定
  した）。
- 旧期待追随は `modify/test_compiler85_k05a.py` の
  残FAIL境界4件を是正後の受理・`TH071` 期待へ
  更新したのみである（compiler85 報告の指示どおり。
  件数は61件のまま。期待緩和ではない）。

## テスト

- 新規 `modify/test_compiler86_k05a.py` 73/73 PASS
  （分母は本スイート73件のみ）。Unicode `cmap` を
  持たない4形×12件（`getBestCmap` None・
  `program_from_source` 宣言あり/空ソース受理・
  `modify_source` 宣言あり `TH071` と出力なし・
  空ソース受理と `cmap` バイト保持・
  `cap_height_ref` の `head.yMax` フォールバック・
  `generate_payload` gid/name 幾何ops受理と命令列
  一致・unicode_cp 幾何ops `TH071`・`_name_to_cp`
  単文字/対応なし名）、形式14のみ直接形4件、空
  Unicode 辞書形との対照5件、`[[modify.glyphs]]`
  設定経由4件（gid/name 指定受理・unicode 指定と
  gid指定+宣言ありの `TH071`）、複数文字 post 名
  3件、正常入力の出力バイト不変・CapHeight・
  unicode_cp 幾何ops受理と Modify Align バイト
  不変、実フォント5件（DejaVuSans・
  DejaVuSansMono・NotoSans-BoldItalic・
  LiberationSerif・Sazanami）の Unicode `cmap`
  あり・H解決・`cap_height_ref` 受理を含む。
- 関連回帰17スイートを実行し全て全件PASS:
  `modify/test_compiler78_k05a.py` 79/79、79a 51/51、
  80a 104/104、81a 64/64、82a 54/54、83a 54/54、
  84a 48/48、85a 61/61、compiler2_replace 42/42、
  k05_modify_api 110/110、k05_modify_types 49/49、
  test_modify 74/74、integration 23/23、
  integration2 39/39、integration3 31/31、
  integration4 38/38、integration5 75/75（分母は各
  スイート単独、合算しない）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴86に、Unicode `cmap` を持たない形
  （空 `cmap`・Mac/symbol等の非Unicodeサブテーブル
  のみ・形式14のみ）のソース・生成経路の境界を
  明記すること。`getBestCmap()` の `None` は空辞書
  として扱い、空 Unicode 辞書形と同一に
  `program_from_source` は受理、`modify_source` は
  宣言ありで既存コード `TH071`・宣言なしは受理して
  `cmap` バイト保持、`generate_payload` の gid/name
  幾何opsは受理し CapHeight は `head.yMax`
  フォールバック、unicode 指定は `TH071` である。
  保持経路と gid/name 指定の既存受理、正常入力
  バイト不変も併記すること。新規診断は無い。
- compiler85 報告の残FAIL「ソース・生成経路の
  未捕捉例外」は本弾で閉じた。Unicode `cmap` を
  持たない形そのものは一律停止の対象ではなく、
  保持・gid/name 指定は正当な既存受理のままである。

## 変更ファイル

- `modify/source.py`
- `modify/generate.py`
- `modify/test_compiler86_k05a.py`（新規）
- `modify/test_compiler85_k05a.py`（旧期待追随4件）
- `reports/compiler86-residual-a.md`（本報告）

## 残FAIL

- 実体化済み `post` での `numGlyphs` 欄不整合
  （正常形と区別できない形）、グリフ順が証明
  できない実体化済み形の輪郭数、パディング配分の
  範囲内で境界をずらした形、区間が偶然有効な別
  グリフとして読める形、必須テーブル内容の構造
  不正全般の残り、後方ジャンプ越し保持状態、上界
  証明不能な動的添字/点番号、非単点 FDEF ID、
  CVT 規範の本文明記、注釈なし素通り（意図的
  維持）、UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
