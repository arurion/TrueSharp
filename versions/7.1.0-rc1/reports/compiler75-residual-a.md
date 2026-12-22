# コンパイラ第七十五弾 系統A 報告（2026-12-22）

残FAIL縮小。候補3クラス（`post` 形式別内容の切断・
`numGlyphs` とグリフ実態の不整合・`indexToLocFormat` と
`loca` 実態の不整合）を実測し、最も安全側でない
`numGlyphs` とグリフ実態の不整合を是正した。GA・凍結・
完了宣言ではない。UNINTEGRATED 3件ほか既知残FAILは
未解消（FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
と beta1 成果物ZIP SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
の不変を照合した（どちらも上書きしていない）。仕様・
`STATUS.md`・`README.md`・`ga-lean/`・`generate`／
`storage_plan` 系・ZIP・pushには触れていない（仕様変更
履歴・統合は親に残す）。serif系TH067緩和はユーザー裁定が
必要なため触れていない。受け入れ31件は触れていないため
報告しない（分母分離）。

## 選定理由（候補3クラスの実測比較）

- `post` 形式別内容の切断: 形式2.0 の名前索引列切断
  （長さ34〜39B）は `open_input` を素通りし
  `modify_file`・`modify_source` で未捕捉
  `TTLibError`／`AttributeError`、名前索引の範囲外
  （258・999・65535、追加名なし）と形式4.0 切断は
  グリフ名が黙って `glyphNNNNN` 化して出力されていた。
- `indexToLocFormat` と `loca` 実態の不整合: 短形式
  `loca` のまま宣言を1へ反転したファイルは既存の生走査で
  TH070、`loca` 過長と直接 TTFont の反転・
  `loca.locations` 切断／逆転／範囲外は未捕捉
  `TTLibError`／`KeyError` で、黙って壊れた出力に至る形は
  過長 `locations` の黙った正規化だけだった。大半は
  既に止まっていた。
- `numGlyphs` とグリフ実態の不整合: 下記のとおり
  グリフ自体の黙った消失と壊れた出力に至っていたため、
  最も安全側でないと判断して選んだ。グリフ数は他の全
  テーブルの解釈の前提であり、宣言と実態のどちらへ
  寄せてもグリフ・グリフ名が黙って消えるか化けるため、
  修復せず拒否する境界とした。
- システムの glyf フォント1,844件（生バイト列走査）では
  全件 `loca` 長が宣言形式×(`numGlyphs`+1) と一致し
  末尾が `glyf` 長と一致・単調・先頭0、`post` 形式2.0 の
  1,843件は `numGlyphs` 欄が `maxp` と一致し名前索引列・
  追加名が厳密に読め、形式3.0 の1件は長さ32Bだった。
  正常フォントの誤拒否はない（検査関数を lazy 入力へ
  直接適用しても1,844件全件通過・実体化なし）。

## 発見（是正前の実測）

- 実態3グリフ（`.notdef`／`H`／`A`）の合成フォントで
  チェックサム整合した生 `maxp.numGlyphs=2` のファイルは
  `open_input`・`modify_file` を素通りし、グリフ `A` が
  出力から消え `cmap` の U+0041 は存在しない
  `glyph00002` を指したまま生成された。`numGlyphs=1` は
  通常は metrics 宣言の不整合で TH070 だったが、
  `numberOfHMetrics` も1に合わせると `H`・`A` が消えた
  出力が生成された。`numGlyphs=0` のファイルは
  `open_input` を素通りし `modify_file`・
  `modify_source` で未捕捉 `TTLibError` となった
  （4・99・65535 は既存の `loca`／metrics 検査で
  TH070 だった）。
- 直接 TTFont の `numGlyphs=0`・実態超過（4・99・65536）・
  float・文字列・None・属性欠落は全入口
  （`make_plan`・`plan_bases`・`generate_payload`・
  `program_from_source`・`apply_modify`）で未捕捉
  `ValueError`／`KeyError`／`TypeError`／
  `AttributeError`、`-1` は計画を素通りして読取時に
  `ValueError` となる壊れた出力となった。
- 直接 TTFont の `numGlyphs=1`・`2`・`True` は計画入口を
  素通りし、結果は `glyphOrder` がキャッシュ済みかで
  変わった。未キャッシュではグリフ順が宣言に合わせて
  切り捨てられてグリフが消え、キャッシュ済みでは保存時に
  実態へ黙って修復された。`setGlyphOrder` でグリフ順を
  切り捨てた形（`numGlyphs` も追随）・`font.glyphOrder`
  直接代入の切断・過長・文字列・非文字列要素も、グリフ
  消失・壊れた出力・未捕捉例外となった。
- `post` 形式2.0 の `numGlyphs` 欄が `maxp` と食い違う
  ファイル（0・1・2・4・99）は未捕捉 `TTLibError` か、
  グリフ名が黙って `glyph00001` 等へ化けた出力となった
  （欄自体の切断＝長さ32・33Bも未捕捉例外）。形式4.0 の
  長さが 32+2×`numGlyphs` でない形は、切断で黙った改名、
  奇数長で未捕捉例外、過長で余分バイトの黙った破棄と
  なった。
- `loca` 長が宣言形式×(`numGlyphs`+1) でないファイルは
  過長（10・12・16・20B）で `open_input` を素通りし
  未捕捉 `TTLibError`、実体化済み `loca.locations` の
  切断・属性欠落は未捕捉 `KeyError`／`AttributeError`、
  過長は黙って正規化された。実体化済み `glyf` 辞書から
  グリフが欠けた形・辞書でない形も未捕捉例外だった。
- 既存受理として維持した形: 単独 `.notdef` フォント
  （`numGlyphs=1` の正常形）、`post` 形式1.0・3.0（32B）と
  形式4.0 厳密長、グリフ順に無い余分な `glyf` 辞書項目
  （保存時に無視される。metrics の余分項目と同扱い）。

## 是正内容

- `modify/modify_proto.py` に `_check_num_glyphs` を新設し
  （`modify/source.py` にも配線）、既存コード `TH070`
  （新規診断なし）で止める。判定する整合は、
  `numGlyphs` の形（1..65535 の整数。`.notdef` を欠く0と
  bool・float・文字列・None・属性欠落は不正）、
  `loca` 長・`loca.locations` 件数が `indexToLocFormat`
  と `numGlyphs` から定まる件数と一致すること、生 `post`
  形式2.0 の `numGlyphs` 欄（欄自体の切断を含む）と
  形式4.0 の長さが `numGlyphs` と一致すること、
  キャッシュ済み `glyphOrder` の件数（文字列・非文字列
  要素の形を含む）と実体化済み `glyf` 辞書の欠落が無い
  ことである。`head`／`maxp`／`loca` 欠落も必須テーブル
  欠落として `TH070`。
- 保存時に再計算されて結果が定まる形（`glyphOrder`
  キャッシュ済みでの `numGlyphs` ずれ、`glyf` 展開後の
  `loca.locations` ずれ）でも、キャッシュ状態で結果が
  変わる形は compiler68〜74 と同じ境界で止める。
  `loca` 件数の等式は `indexToLocFormat` 反転の生形も
  同時に閉じる（値自体の単調性・範囲は残FAIL）。
- 判定は `open_input`・`make_plan`・`apply_modify`・
  `plan_bases`（`generate_payload` 経由）・
  `program_from_source` の全入口で、`head` 他欄検査
  （compiler74）の後、`glyphOrder` を導出する metrics
  検査や `glyf` を読む段より前に行う。`make_plan` 後に
  壊された形や `make_plan` を経ない直接 `apply_modify`
  でも部分変更前に止まる。
- 未実体化の lazy 入力は生テーブルの長さと先頭だけを
  見て（`_table_state_prefix` 新設。グリフ数に比例する
  `loca`・`post` を丸ごと複写しない）、`head`・`maxp`・
  `loca`・`post`・`hmtx` を実体化しない。未キャッシュの
  グリフ順は `numGlyphs` から導出されるため導出しない
  （導出自体が `post` 切断等で落ち得る）。実体化済み
  `post` は `numGlyphs` 欄を保持しないため、その形での
  欄不整合は証明できず残FAILとする。

## 生成バイト

- 変化は、`numGlyphs` とグリフ実態の不整合の従来の
  「グリフ消失・黙った改名・壊れた出力・未捕捉例外」から
  `TH070` 拒否への変更のみである（受理範囲の縮小はこの
  構造として読めない形のみ。正常入力は不変）。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随は1件のみで計上強化方向:
  `modify/test_compiler72_k05.py` のファイル正常形式
  フィクスチャが形式4.0 を長さ40B（形式2.0 内容の形式欄
  だけ差し替え）で受理期待していた分を、各形式の厳密長
  （1.0・3.0 は32B、4.0 は38B）で作る形へ追随した。
  形式値の受理という意図は不変で、本弾で閉じる長さ
  不整合の受理期待だけを外した（緩和ではない）。

## テスト

- 新規`modify/test_compiler75_k05a.py` 94/94 PASS
  （分母は本スイート94件のみ。うち4件は統合工程で
  追加した `generate_payload` 直接呼出しの形不正）。ファイル
  `maxp.numGlyphs` 不整合6形×2入口と `numH` 合わせ1形、
  `post` 形式2.0 欄不整合5形×2入口と欄切断2形、形式4.0
  長さ不整合5形、`loca` 長不整合5形と形式反転1形、直接
  TTFont の形不正7形（値・テーブル集合不変）と属性欠落、
  実態不整合4形と他入口3形、`make_plan` 後破壊と
  `make_plan` 迂回の `apply_modify` `TH070`、グリフ順・
  `loca.locations`・`glyf` 辞書の不整合13形、既存受理の
  維持（単独 `.notdef`、`post` 形式1.0・3.0・4.0厳密長、
  余分な `glyf` 辞書項目、正常入力）、stub 単体9形、
  lazy 実体化なし、実フォント4件の整合・不実体化、
  分類不変ハッシュ3件を含む。
- システムフォント標本: glyf フォント1,844件の生走査で
  全件 `loca` 長が宣言形式×(`numGlyphs`+1) と一致し
  末尾が `glyf` 長と一致・単調・先頭0、`post` 形式2.0 の
  1,843件は `numGlyphs` 欄が `maxp` と一致し名前索引列・
  追加名が厳密に読め索引も範囲内、形式3.0 の1件は
  長さ32B、`hmtx` 長も全件厳密長と一致。検査関数を
  lazy 入力へ直接適用しても1,844件全件通過し
  `head`・`maxp`・`loca`・`post`・`hmtx` の実体化は
  無かった。
- 関連回帰58スイートを逐次実行し、`test_compiler72_k05`
  は旧期待追随（上記）の後に再実行して66/66 PASS、
  他57スイートは全てexit 0（分母は各スイート単独、
  合算しない。受け入れ31件は統合側）: compiler74a、
  73a、72、71、70、69、68、67、66、65、64、63、62、59、
  58、57、56、55、54、53、52、51、50、49、48、47、46、
  45、44、43、42、41、40、39、38（いずれも
  `modify/test_compiler*_k05.py`、74・73は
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
- `modify/generate.py`（統合工程で申し送りを閉じた配線のみ:
  `generate_payload` 直接呼出しでもグリフ順導出より前に
  `_check_num_glyphs` を行い、形不正も `TH070` とする）
- `modify/test_compiler75_k05a.py`（新規）
- `modify/test_compiler72_k05.py`（旧期待追随のみ。
  上記「生成バイト」参照）
- `reports/compiler75-residual-a.md`（本報告）

## 残FAIL

- `post` 形式2.0 の名前索引列・追加名の切断（長さ34〜39B
  等）と名前索引の範囲外（黙った `glyphNNNNN` 化）、
  実体化済み `post` での `numGlyphs` 欄不整合（欄を保持
  しないため証明不能。生バイト列が読める形は本弾で
  判定）、`loca` の値自体（単調性・`glyf` 範囲。ファイル
  経路は生走査が既に TH070、直接 TTFont の
  `loca.locations` 逆転・範囲外は未捕捉例外）、
  `glyphOrder` 重複、`cmap` の参照先欠落（グリフ順と
  `loca`・`numGlyphs` を揃えて切り捨てた形等）、
  グリフ順が読めない形での metrics 欠落・値不正、
  生バイト列が読めない形の `hhea`／`vhea` 宣言・長さ、
  宣言が有効だが生長に末尾余分バイトがある形の余分
  バイト自体（保持。解釈は宣言どおり）、必須テーブルが
  存在するが内容が構造不正な形の全般検証（個別是正済み
  の範囲を除く）。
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

- 必須テーブルの内容の構造検証全般（`post` 形式別内容の
  切断等）を入口へ持ち込む判断が出た場合（現行は有無＋
  個別是正済み範囲）。
- `numGlyphs` と実態の不整合を宣言側・実態側のどちらか
  へ修復して継続する境界へ変える判断が出た場合（現行は
  グリフ・グリフ名が黙って消えるか化けるため拒否。
  システムフォント1,844件は全件整合）。
- `post` 形式2.0 の `numGlyphs` 欄が `maxp` より小さい
  旧フォント（残りグリフ無名）を `glyphNNNNN` 補完で
  受理する境界へ変える判断が出た場合（現行は名前の
  黙った化けを避けて拒否）。
- `loca` 長の末尾余分バイト（整列パディング等）を保持
  受理する境界へ変える判断が出た場合（現行は厳密長のみ。
  システムフォント1,844件は全件厳密長）。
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
