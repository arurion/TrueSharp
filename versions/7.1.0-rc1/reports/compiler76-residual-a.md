# コンパイラ第七十四弾 系統A 報告（2026-12-22）

残FAIL縮小。前弾compiler75系統Aが候補として実測し残FAILに
残した「`post` 形式別内容の切断」を是正した。既に閉じた
範囲（compiler72の `formatType` 形・値と生 `post` 32B未満、
compiler75の形式2.0 `numGlyphs` 欄・形式4.0長さ）とは
重複しない残りである。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
と beta1 成果物ZIP SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
の不変を照合した（どちらも上書きしていない）。仕様・
`STATUS.md`・`README.md`・`ga-lean/`・kit/patched/fullpath系・
K08・ZIP・pushには触れていない（仕様変更履歴・統合は親に
残す）。serif系TH067緩和はユーザー裁定が必要なため触れて
いない。受け入れ31件は触れていないため報告しない
（分母分離）。

## 選定理由・境界

- `post` はグリフ名の解釈そのものを決めるため、内容が
  切断・範囲外のまま素通りすると、未捕捉例外だけでなく
  グリフ名の黙った `glyphNNNNN` 化・余分バイトの黙った
  破棄・標準索引への黙った正規化に至る（下記実測）。
  補完・修復すれば名前が化けるため、修復せず拒否する
  境界とした（compiler72・75と同じ扱い）。
- 重複したグリフ名・追加名は拒否しない。システムの
  LiberationSerif 系4件に実在し、fontTools が `#` 連番で
  区別して保持する既存受理である。空白・記号・latin-1
  非ASCII文字を含む追加名も往復で保持されるため受理を
  維持した。実体化済み `extraNames` の未使用名は保存時に
  保持されるため対象外とし、生バイト列で索引が指さない
  追加名・末尾余分バイト（保存時に破棄される）だけを
  止める。
- システムの glyf フォント1,844件（生バイト列走査）では
  形式2.0 の1,843件が全件、名前索引列・追加名が厳密に
  読め末尾余分・空名・標準名との重なりは無く、形式3.0 の
  1件は長さ32Bだった。重複追加名は上記4件のみ。検査
  関数を lazy 入力へ直接適用しても1,844件全件通過し
  `post`・`hmtx` の実体化は無かった。正常フォントの
  誤拒否はない。

## 発見（是正前の実測）

- 形式2.0 の名前索引列が切断されたファイル（3グリフで
  長さ34〜39B）は `open_input` を素通りし `modify_file`・
  `modify_source` で未捕捉 `TTLibError`／`AttributeError`
  となった。
- 追加名の切断（索引258・259 に対し追加名が無い・途中で
  切れる長さ40〜50B）と名前索引の範囲外（258・259・999・
  65535 で追加名なし、260 で追加名2件）は、グリフ名が
  黙って `glyph00001` 等へ化けた出力が生成された。追加名
  が空の形・長さ欄が実データを超える形も同様だった。
- 索引が指さない追加名と内容末尾の余分バイト（1B・3B）は
  保存時に黙って破棄され、追加名が標準名（`H`）と重なる
  形は標準索引へ黙って正規化された。形式1.0・3.0 の
  固定長32Bを超える形（33B・40B）も余分バイトが黙って
  破棄された。
- 形式1.0 で `numGlyphs` が258を超える形（300グリフ）は
  グリフ順全体が cmap 由来の名へ黙って化けて出力された
  （258ちょうどは標準名列で読める正常形）。
- 直接 TTFont の形式2.0 で `extraNames` が文字列・None・
  属性欠落・非文字列要素・256文字以上・latin-1 で書けない
  名、`mapping` が属性欠落・非文字列値・長すぎる値・
  latin-1 で書けない値は、計画入口を素通りし保存時に
  未捕捉 `TypeError`／`AttributeError`／`ValueError`／
  `UnicodeEncodeError` となった。`extraNames` の標準名・
  空文字列要素は黙った正規化、`mapping` の空文字列値は
  `glyphNNNNN` 化、非辞書 `mapping`・非文字列キー・空
  キーは黙って無視された。
- 既存受理として維持した形: 索引257（標準名の最後）、
  重複追加名（両方参照）・重複グリフ名、空白・スラッシュ・
  0xFF を含む追加名、形式1.0・3.0（32B）と形式4.0厳密長、
  実体化済み `extraNames` の tuple・空列・未使用名・重複・
  255文字、`mapping` による PostScript 名の付け替え。

## 是正内容

- `modify/modify_proto.py` に `_check_post_content` を
  新設し（`modify/source.py`・`modify/generate.py` にも
  配線）、既存コード `TH070`（新規診断なし）で止める。
  判定する整合は、生形式2.0 の名前索引列が `numGlyphs`
  件分あること、索引258以上が指す追加名（最大索引から
  定まる件数）が Pascal 文字列として厳密に読め空でなく
  標準名と重ならず内容末尾に余分バイトが無いこと、
  生形式1.0・3.0 が固定長32Bであること、形式1.0 の
  `numGlyphs` が258以下であること、実体化済み形式2.0 の
  `extraNames` が空でない255文字以下の latin-1 文字列の列
  で標準名と重ならず、`mapping` が空でない文字列キーから
  空でない255文字以下の latin-1 文字列への辞書であること
  である。形式4.0 の長さは compiler75、`formatType` の
  形・値は compiler72 の判定へ委ね重ねない。形式1.0・
  3.0・4.0 の実体化済み `extraNames`／`mapping` は再
  コンパイルで使われないため判定しない。
- 判定は `open_input`・`make_plan`・`apply_modify`・
  `plan_bases`（`generate_payload` 経由）・
  `program_from_source` の全入口で、`_check_num_glyphs`
  の後、`glyphOrder` を導出する metrics 検査や `glyf` を
  読む段より前に行う。`generate_payload` 直接呼出しでも
  `getGlyphOrder` より前に `formatType` 検査と併せて行う
  （従来は形式不正が未捕捉例外になり得た）。`make_plan`
  後に壊された形や `make_plan` を経ない直接
  `apply_modify` でも部分変更前に止まる。
- 未実体化の lazy 入力は生バイト列だけを見て `post`・
  `hmtx` を実体化しない。形式1.0 の上限判定に使う
  `numGlyphs` も生欄・実体化済み欄だけを見て `maxp` を
  実体化しない。

## 生成バイト

- 変化は、`post` 形式別内容の切断・構造不正の従来の
  「未捕捉例外・グリフ名の黙った `glyphNNNNN` 化・余分
  バイトの黙った破棄・標準索引への黙った正規化」から
  `TH070` 拒否への変更のみである（受理範囲の縮小はこの
  構造として読めない形のみ。正常入力は不変）。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随は無し（関連回帰で旧テストの期待変更は
  不要だった）。

## テスト

- 新規`modify/test_compiler76_k05a.py` 102/102 PASS
  （分母は本スイート102件のみ）。ファイル形式2.0 索引列
  切断6形と `open_input` 1形、追加名切断11形、名前索引
  範囲外5形、空名・長さ超過、標準名追加名・未使用追加名・
  末尾余分2形、形式1.0・3.0 の32B超過4形、形式1.0
  `numGlyphs` 258受理／259拒否、直接 TTFont の
  `extraNames` 形不正7形（値・テーブル集合不変付き）と
  属性欠落、`mapping` 形不正8形と属性欠落、他入口
  （`plan_bases`／`generate_payload`／
  `program_from_source`／`modify_source`）6形、
  `make_plan` 後破壊と `make_plan` 迂回の `apply_modify`
  `TH070`（テーブル集合不変付き）、既存受理の維持
  （正常形式2.0、索引257、重複追加名、非ASCII・空白・
  スラッシュ名、形式1.0・3.0・4.0、実体化済み tuple・
  空列・未使用名・重複・255文字・`mapping` 付け替え、
  正常入力）、stub 単体8形、lazy 実体化なし、実フォント
  5件（重複追加名を持つ LiberationSerif 含む）の内容正常・
  不実体化、分類不変ハッシュ3件を含む。
- システムフォント標本: glyf フォント1,844件の生走査で
  形式2.0 の1,843件は全件名前索引列・追加名が厳密に読め
  末尾余分・空名・標準名との重なりなし（重複追加名は
  LiberationSerif 系4件のみ、追加名の最大長41文字）、
  形式3.0 の1件は32B。検査関数を lazy 入力へ直接適用
  しても1,844件全件通過し `post`・`hmtx` の実体化は
  無かった。
- 関連回帰59スイートを逐次実行し、全てexit 0（分母は各
  スイート単独、合算しない。受け入れ31件は統合側）:
  compiler75a、74a、73a、72、71、70、69、68、67、66、65、
  64、63、62、59、58、57、56、55、54、53、52、51、50、49、
  48、47、46、45、44、43、42、41、40、39、38（いずれも
  `modify/test_compiler*_k05.py`、75・74・73は
  `test_compiler*_k05a.py`）、k05_modify_api、
  k05_modify_types、storage_plan、stackpeak、test_modify、
  integration、integration2、integration3、gs_errata、
  compiler2_replace、d03_shadow_modify、
  round5_zero_contour、round6_k06、compiler8_cjk_perf、
  compiler9_save_perf、kit/patched/test_fullpath3
  （UNINTEGRATEDのFAIL表示は維持）、
  kit/patched/test_storage_accounting、
  kit/patched/test_k05_typecheck（UNINTEGRATED表示
  維持）、test_compiler4、test_compiler5_refs、
  test_compiler60_beta、test_compiler61_license、
  test_cli。並行系統の編集途中による失敗は無かった。

## 仕様・文書

- 仕様は編集していない（変更履歴追記は統合担当に残す。
  本弾の編集可能ファイル外）。
- `STATUS.md`・`README.md`・`modify/modify-profile.md`・
  ZIP再梱包・push・統合報告は統合担当に残す
  （本弾では触れていない）。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/source.py`（配線のみ）
- `modify/generate.py`（配線のみ: `generate_payload`
  直接呼出しでも `getGlyphOrder` より前に `formatType` と
  形式別内容を判定する）
- `modify/test_compiler76_k05a.py`（新規）
- `reports/compiler76-residual-a.md`（本報告）

## 残FAIL

- `post` ヘッダ他欄（`italicAngle`・`underlinePosition`・
  `underlineThickness`・`isFixedPitch`・`minMemType42`・
  `maxMemType42`・`minMemType1`・`maxMemType1`）の形・
  範囲（直接 TTFont で文字列・None・範囲外・属性欠落に
  すると保存時に未捕捉例外、bool は1として黙って出力
  されることを実測済み。次候補）、`post.glyphOrder` 一時
  属性と `font.glyphOrder=None` の形、空名・重複グリフ順
  の実態（重複は実フォントに実在するため受理維持）、
  実体化済み `post` での `numGlyphs` 欄不整合（欄を保持
  しないため証明不能。生バイト列が読める形は compiler75
  で判定）、`loca` の値自体（単調性・`glyf` 範囲。直接
  TTFont の `loca.locations` 逆転・範囲外は未捕捉例外）、
  `cmap` の参照先欠落、グリフ順が読めない形での metrics
  欠落・値不正、生バイト列が読めない形の `hhea`／`vhea`
  宣言・長さ、必須テーブルが存在するが内容が構造不正な
  形の全般検証（個別是正済みの範囲を除く）。
- 先行点の無いアンカー・範囲外点番号（ファントム点
  含む）・循環・欠落コンポーネント・var複合・切断
  グリフヘッダ・非整数座標の実態、平坦化点数上限
  （262,144点）超過、タイト実態のint16超過分、差1未満
  の内向き丸め（正常範囲として意図的に維持）、ソース
  経路metricsのrsb幅計算が修復前ヘッダを使う点、bbox
  属性の無い展開済みグリフ、`minRightSideBearing`／
  `xMaxExtent` 実態のint16超過分、`hhea.ascender`／
  `descender`・`OS/2` メトリクス系（設計値のため
  対象外）、循環・欠落・切断・var複合の平坦化（輪郭・
  点数系maxp）、実態が65,535を超える形の頭打ち分。
- 後方ジャンプ（ループ出口・2周目で変わる状態）越しの
  保持添字・点番号・FDEF ID、非単点・動的・範囲外
  オフセットのジャンプ、命令境界でない着地、構造
  （FDEF/IDEF/IF対応）を跨ぐ着地、呼出・再定義opcode
  越しの状態、入口・他コンポーネントから持ち越される
  ZP/RP/loop/丸め状態下の保持Zone 0参照、未知loopの
  最初の点群、動的IDEF以後の復号、IDEF再定義opcodeの
  使用箇所の復号、直接PayloadのZone 0参照／Storage／
  CVT添字（呼出側申告の範囲）。
- 上界の証明できない動的・負・65,535以上の保持点番号／
  Storage／CVT添字、`ROUND`／`NROUND`自体由来の
  添字・点番号、深さ不一致合流・片枝のみの深さ変化
  （条件が証明できない場合）で証明が切れる形。
- 非単点・動的・範囲外・呼出越し・再定義opcode越しの
  保持FDEF ID（新規関数が無い場合のその宣言不足、
  `keep-append`で新規関数を足す場合の保持`fpgm`証明
  不能FDEFはTH073）、警告付き保持命令列と関数本体
  ピーク＋呼出深度合成の保持スタックピーク、直接
  Program APIのraw CVT参照、CVTパディング＋TH105規範
  の本文明記（変更履歴45が唯一の記述）。
- 負の定数CVT添字と上界の証明できない動的CVT添字
  （生成側）、`MPS`／`GETINFO`／`GC`／`MD`／`RS`／
  `RCVT`由来と`MPPEM`そのもの（上界なし）の区間証明
  できない動的点番号、暗黙極値の大きさに依存する端、
  巻き戻り・中間積溢れを排除できない`ADD`／`SUB`／
  `MUL`、被除数が未証明な`DIV`・符号未証明の除数、
  証明できないRP間接参照のZone 0計上、上界が65,534を
  超える形の頭打ち分。
- 入口に依存する単独raw、入口未証明経路（保持prep上の
  glyph等）の単独ブロック、ws_guard /
  analyze_raw_accessの入口loop=1・入口深度前提、
  generate型由来解析の入口loop未証明形、単点クランプの
  無いSROUND下/同点ODD・EVEN（個数）、ROUND/NROUND
  由来個数、非exact MUL/DIVの正確値、CEILING溢れ域の
  値、証明不能推移呼出may合流、到達不能入れ子ブロック
  入口証明、tz_*最終値、注釈なし素通り（後方互換のため
  意図的維持、strict_typesあり）、型証明不能WS[]、
  保持上限超過。stackpeakは上位4要素の区間とwidening
  閾値の範囲での推定であり、丸めモードは追跡しない。
  maxZonesが要求0でも2（Standalone）と
  maxFunctionDefs下限80の安全側過剰は残る。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・完了宣言なし。
  rc64凍結版は不変。

## 疑い直す条件

- 必須テーブルの内容の構造検証全般（`post` ヘッダ他欄等）
  を入口へ持ち込む判断が出た場合（現行は有無＋個別是正
  済み範囲）。
- `post` 形式2.0 の末尾余分バイト・未使用追加名を保持
  受理する境界へ変える判断が出た場合（現行は保存時に
  破棄されるため拒否。システムフォント1,844件は全件
  厳密長）。
- 追加名が標準名と重なる形を標準索引への正規化で受理
  する境界へ変える判断が出た場合（現行は黙った正規化を
  避けて拒否。システムフォントでは実在しない）。
- 形式1.0 で `numGlyphs` が258を超える旧フォントを
  cmap 由来の名で受理する境界へ変える判断が出た場合
  （現行はグリフ名が黙って化けるため拒否）。
- 後方ジャンプの不動点解析（ループ2周目の状態合流）を
  保持解析へ持ち込む判断が出た場合。
- 入口・コンポーネント跨ぎのZP/RP/loop/丸め状態（保持
  prep出口、呼出先の状態要約）を保持解析へ持ち込む
  判断が出た場合。
- 非単点FDEF IDの上界をBaseFDEF・maxFunctionDefsへ
  反映する判断が出た場合（現行は衝突判定の誤拒否を
  避けるため単点のみ確定とする）。
- CVT規範の本文明記を生成表再生成と一体で行う判断が
  出た場合。
