# コンパイラ compiler118 系統A 報告（2026-12-24）

残FAIL「影のない DefaultTable 生バイト列形 cmap の
`program_from_source` 未捕捉 `AttributeError`」
（`reports/compiler117.md`・
`reports/compiler117-residual-a.md` の残FAIL）を是正した。
影のない生バイト列形 cmap は他入口
（`plan_bases`・`make_plan`・`apply_modify`・
`generate_payload`）と対象限定入口
（`_name_to_cp`・`cap_height_ref`・`resolve_glyph`）が
受理し保存内容も生バイト列のまま定まるのに、
`program_from_source` だけが `font.getBestCmap()` で
未捕捉 `AttributeError` となっていた。既知グリフ・
文字別名の決定を `_name_to_cp` と同じ
`_best_unicode_cmap`（compiler107）へ寄せ、生バイト列は
複製を展開して読むことで、実体化済み形と同一の結果で
受理する。元の実体は置き換えず保存内容は生バイト列の
ままである。新規診断コードはなく、既存 `TH070` 境界
（影・duck 形は compiler117、破損・空の生バイト列と
`tables` 属性併存形は既存文面）は変えていない。
正常入力バイトは不変、旧期待追随なし、期待緩和なし。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知
残FAILは未解消（FAIL表示を維持）。仕様変更履歴118・
統合回帰・ZIP・pushは統合担当が直列実施する。仕様・
STATUS・統合報告・kit/fullpath系・ga-leanには触れて
いない。serif系TH067緩和はユーザー裁定が必要なため
触れていない。受け入れ31件は分母分離のため統合報告側で
単独実行する。

## 候補比較と選定理由

- 候補は「cmap以外のテーブル内部部品の compile
  上書き」「影なし生バイト列形 cmap の
  `program_from_source` 未捕捉例外」「未知版 `OS/2`
  生バイト保持」だった。内部部品 compile 上書きは
  範囲が広く（GSUB 配下・kern サブテーブル・座標
  オブジェクト・コンポーネント等）部品ごとの境界
  設計が要る。未知版 `OS/2` 生バイト保持は、将来版の
  欄構成を現行の意味論で閉じると保持出力を壊し得る
  ため compiler99 が意図して残した形であり、止める
  根拠が弱い。生形 cmap は、他入口・対象限定入口が
  既に受理して結果も定まっている形が1入口だけ未捕捉
  例外になる入口間不整合であり、既存の読み手
  （`_best_unicode_cmap`）へ寄せるだけで閉じられる
  ため先に是正した。
- 止める（`TH070` 化する）案は採らなかった。生形は
  保存内容がバイト列で一意に定まり、対象限定入口は
  既に複製展開で読めているため、ソース経路だけ拒否
  する理由がない。受理して実体化済み形と同一結果に
  する方が既存受理の範囲と一致する。
- `font.getBestCmap()` を try/except で空辞書へ落とす
  案も採らなかった。文字別名・既知グリフが黙って
  消え、`glyph("A")` が `A.alt` へ解決できなくなる
  保存内容乖離になるためである。

## 実測（是正前）

- 3グリフ合成フォント（`.notdef`・H・A、cmap は形式4と
  形式12）の展開済み構築形で測った。影のない
  DefaultTable 生バイト列形（bytes・bytearray・
  上書きのないサブクラス・reader 残存形・
  `tableVersion` 属性併存形）は `plan_bases`・
  `make_plan`・`apply_modify`・`generate_payload` を
  受理し、`program_from_source` だけが未捕捉
  `AttributeError`（`'DefaultTable' object has no
  attribute 'getBestCmap'`）となった。post 名と異なる
  `A.alt` が U+0041 に対応する形、Mac のみ・空
  サブテーブル列の生形でも同じだった。実体化済み形は
  全入口受理された。
- `_best_unicode_cmap` は生形でも複製を展開して
  `{0x41: 'A', 0x48: 'H'}` を返し、`_name_to_cp` も
  生形で解決できていた（対象限定入口との不整合）。
- 破損生バイト列・空生バイト列・`tables` 属性を併せ
  持つ生形は是正前から全入口 `TH070`（既存文面）で
  あり、本系統では変えていない。影・duck 形の
  `TH070`（compiler117）も維持する。
- システムフォント1,849ファイル（TTC 4件は読込対象外、
  残り1,845件）の cmap を実体化し、`getBestCmap()` と
  `_best_unicode_cmap` の結果が全1,845件で一致する
  こと、生形化（compile したバイト列を DefaultTable
  へ置換）しても `_best_unicode_cmap` の結果が全件
  一致することを確認した（不一致・未捕捉例外0件。
  cmap 欠落0件）。

## 是正内容

- `modify/source.py` の `program_from_source` で、
  既知グリフ・文字別名を決める cmap 取得を
  `font.getBestCmap()` から `mp._best_unicode_cmap(font)`
  へ寄せた。優先順は `getBestCmap` と同一
  （(3,10)>(0,6)>(0,4)>(3,1)>(0,3)>(0,2)>(0,1)>(0,0)、
  同順位は先勝ち）であり、実体化済み形・lazy 形の
  結果は不変である。Unicode cmap が無い形（Mac のみ・
  空サブテーブル列）は従来どおり空辞書として扱う
  （compiler86 の境界）。生バイト列は複製を展開して
  読むだけで元の実体・data は置き換えず、生成・適用・
  保存後も cmap バイト列は保持される（テストで確認）。
  本経路では cmap 実体構造が `_check_glyph_order`
  経由の `_check_cmap_references` で判定済みのため、
  この寄せで新たに止まる形はない。
- `modify/modify_proto.py` は `_best_unicode_cmap` の
  docstring に `program_from_source`（compiler118）を
  追記したのみで、判定本体は変えていない。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜117
  と一致）。システムフォントの実測は上記のとおりで、
  誤拒否の追加なし・未捕捉例外の追加なし。
- 旧期待追随はなし。期待緩和はない。

## テスト

- 新規 `modify/test_compiler118_residual_a.py`
  33/33 PASS（分母は本スイート33件のみ）。
  生形全入口5件、文字別名解決・実体/data不変・
  保存再読込・cmapバイト保持・命令対象6件、生形と
  実体化形の Program 一致1件、優先順1件、補助平面
  別名1件、生形変種6件（bytearray・サブクラス・
  `tableVersion` 属性・Macのみ・空サブテーブル列・
  reader残存）、既存 `TH070` 維持5件（影・duck・
  破損・空・`tables` 属性併存）、実体化形・lazy
  維持2件、実フォント生形 program 3件＋
  NotoColorEmoji の `TH070` 維持、出力バイト不変2件を
  含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない。UNINTEGRATED の FAIL 表示は
  維持）:
  `modify/test_compiler117_residual_a.py` 73/73、
  115残A 89/89、112残A 97/97、107残A 209/209、
  compiler80_k05a 104/104、85_k05a 61/61、
  86_k05a 73/73、k05_modify_api 110/110、
  test_modify 74/74、integration 23/23、
  integration5 75/75（11スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴118に、影のない DefaultTable 生バイト列形
  cmap（bytearray・上書きのないサブクラス・reader
  残存形を含む）が `program_from_source` でも受理され、
  既知グリフ・文字別名は `_best_unicode_cmap`
  （優先順は `getBestCmap` と同一）で生バイト列の
  複製を展開して決まること、元の実体は置き換えず
  保存内容は生バイト列のままであることを明記する
  こと。従来は他入口・対象限定入口が受理するのに
  ソース経路だけ未捕捉 `AttributeError` となったこと、
  Unicode cmap が無い形は空辞書境界を維持すること、
  影・duck 形と破損・空・`tables` 属性併存形の既存
  `TH070` は不変であること、正常入力バイト不変、
  旧期待追随なしも併記すること。

## 変更ファイル

- `modify/source.py`（`program_from_source` の cmap
  取得を `_best_unicode_cmap` へ寄せ、コメント追記）
- `modify/modify_proto.py`（`_best_unicode_cmap`
  docstring 追記のみ）
- `modify/test_compiler118_residual_a.py`（新規）
- `reports/compiler118-residual-a.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版
  `OS/2` の生バイト保持、cmap 以外のテーブル内部部品
  （GSUB 配下・kern サブテーブル・座標オブジェクト・
  コンポーネント等）の compile 上書き、判定/保存経路で
  呼ばれないメソッド（cmap の `toXML`・`fromXML` 等）の
  上書き、正規クラスでない cmap 実体の `decompile`
  上書き、`tables` 列・cmap 辞書のサブクラス上書き、
  出自まで偽る差し替え等の判定材料自体を偽るもの、
  タグと対応しない正規クラスの配置、生成側 post 名の
  正規化形そのもの、Modify 既知グリフ名との post 名
  照合等）。なお `tables` 属性を併せ持つ生形は全入口
  `TH070` だが、対象限定入口の `_best_unicode_cmap`
  単体では `tables` 側を読む形が残る（全入口では
  先行判定で止まるため結果には出ない）。
- 既知残FAIL（UNINTEGRATED 3件、K04/K05/K06/K08 の
  未解消分、serif系TH067緩和の裁定待ち等）は本系統では
  触れていない。
- GA・凍結・完了宣言なし。rc64凍結版は不変。

## 仕様変更履歴118 追記文案

影のない DefaultTable 生バイト列形 cmap（bytearray・
上書きのないサブクラス・reader 残存形を含む）は
program_from_source でも受理され、既知グリフ・文字
別名は _best_unicode_cmap（優先順は getBestCmap と
同一）で生バイト列の複製を展開して決まる。元の実体は
置き換えず、保存内容は生バイト列のままである。従来は
他入口・対象限定入口が受理するのにソース経路だけ
未捕捉 AttributeError となった。Unicode cmap が無い形
（Mac のみ・空サブテーブル列）は空辞書として扱う既存
境界を維持する。影・duck 形（compiler117）と破損・
空・tables 属性併存形の既存 TH070 は不変である。
正常入力バイトは不変、旧期待追随なし。
