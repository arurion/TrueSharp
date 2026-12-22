# コンパイラ第七十弾 系統A 報告（2026-12-22）

残FAIL縮小。`post` 形式欄（`formatType`）の不正を
是正した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
と beta1 成果物ZIP SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
の不変を照合した（beta1 ZIPは上書きしていない）。
`ga-lean/`・`STATUS.md`・`README.md`・ZIP・pushには
触れていない（生成表再生成・統合は親に残す）。
serif系TH067緩和はユーザー裁定が必要なため触れて
いない。受け入れ31件は触れていないため報告しない
（分母分離）。

## 選定理由

- compiler71残FAILの筆頭候補「必須テーブル内容の構造
  不正全般（`head` 他欄・`maxp` 各欄・`post` 形式等）」
  から、`post` 形式欄を選んだ。`formatType` はグリフ名の
  格納形式を決める欄であり、読める形式は
  `1.0`・`2.0`・`3.0`（OpenType）と `4.0`（Apple形式。
  fontToolsが展開・再コンパイルでき従来も受理・出力
  されていた）に限られる。設計値の判断が入らない。
  システムの glyf フォント1,844件では `2.0` が1,843件・
  `3.0` が1件で、生 `post` 長は最小32B（固定ヘッダ長）
  だった。`2.5` は Apple の旧形式だが fontTools が展開も
  再コンパイルもできず現行経路では未捕捉例外になる形
  であり、正常に処理できていた形の誤拒否にはならない。
  未実体化の lazy 入力は生バイト列だけを見て判定でき、
  `post`・`hmtx` の実体化を増やさない。`head` 他欄・
  `maxp` 各欄は残FAILへ明記する。

## 発見（是正前の実測）

- 合成フォント（`.notdef`／`H`／`A`）の
  `post.formatType` を `0.0`・`2.5`・`5.0`・文字列・
  None・属性欠落にした直接 TTFont は、`make_plan`・
  `plan_bases`・`generate_payload`・
  `program_from_source`・`apply_modify` を素通りし、
  保存時に未捕捉 `TTLibError`／`TypeError`／`KeyError`
  となった。
- `post.formatType` の int `2` は `2.0` として、True は
  `1.0` として黙って出力され、後者はグリフ名が標準名列
  （`.notdef`／`.null`／`nonmarkingreturn`）へ化けた。
- チェックサム整合した `formatType=0.0`・`5.0`・`2.5`・
  `2.000015…` のファイルは `open_input` を素通りし、
  `modify_file`・`modify_source` が未捕捉 `TTLibError`
  （illegal use of getGlyphOrder()）となった。生 `post`
  が固定ヘッダ長32B未満（0B・20B・31B等）のファイルも
  同様に素通りして未捕捉例外となった。
- 正常形式 `1.0`・`3.0`・`4.0` は直接 TTFont でも
  ファイル経路でも従来どおり受理・保持されていたため、
  本弾でも維持した。

## 是正内容

- `modify/modify_proto.py` に `_check_post_format` を
  新設し、`post.formatType` が `1.0`・`2.0`・`3.0`・
  `4.0` の float でない形（bool・int の取り違え・
  文字列・None・属性欠落）と生 `post` が32B未満の形を
  既存コード `TH070` で止める（新規診断コードなし。
  bool・int の取り違えは compiler68〜71 と同じ境界と
  する。`post` 欠落も必須テーブル欠落として `TH070`）。
- 固定形式へ書き換える修復は採らなかった。形式は
  グリフ順・グリフ名の解釈を決める欄であり、読めない
  形式では解釈を信頼できず、固定形式へ書き換えれば
  グリフ名が化ける。`2.5` の変換継続も、fontTools が
  展開・再コンパイルできず変換根拠が無いため採らな
  かった。宣言修復（compiler56〜59）とは異なり、構造
  として読めない入力として扱う（仕様5.7.1.4節、
  compiler62〜71 と同扱い）。
- 判定は `open_input`・`make_plan` 冒頭・
  `apply_modify` 冒頭・`plan_bases`
  （`generate_payload` 経由、モード検証の後）・
  `program_from_source`（`modify/source.py`、
  セレクタ帯域・解像度変換の前）の全入口で行う
  （CLI・ソース経路・`modify_file` はこの経路を通る）。
  `make_plan` 後に壊された形や `make_plan` を経ない
  直接 `apply_modify` でも部分変更前に止まる。
- 未実体化の lazy 入力は `_table_state` の生バイト列
  だけを見て判定し、`post`・`hmtx` を実体化しない
  （システムフォント1,844件全件で検査通過・`post`
  不実体化を確認）。正常形式は従来どおり受理・保持
  する。

## 生成バイト

- 変化は、`post` 形式欄の不正の従来の「素通り後に
  未捕捉例外、または黙った正規化でグリフ名が化ける」
  から `TH070` 拒否への変更のみである（受理範囲の
  縮小はこの構造として読めない形のみ。正常入力は
  不変）。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随は無し（関連回帰全exit 0で、旧テストの
  期待変更は不要だった）。

## テスト

- 新規`modify/test_compiler72_k05.py` 66/66 PASS
  （分母は本スイート66件のみ）。
  `post.formatType` 不正8形（各 `make_plan` `TH070` と
  値・テーブル集合不変）、属性欠落、`plan_bases`／
  `generate_payload`／`program_from_source` の各2形、
  `make_plan` 後破壊と `make_plan` 迂回の
  `apply_modify` `TH070`、ファイル経路4形×3入口
  （`open_input`／`modify_file`／`modify_source`）、
  生 `post` 32B未満3形×2入口、正常形式4形の直接保持と
  ファイル経路3形の保持、stub単体6形（正常・`post`
  欠落・属性欠落・int・bool・2.5）、正常入力の不変、
  lazy `post`・`hmtx` 不実体化、実フォント4件の形式・
  不実体化、分類不変ハッシュ3件を含む。
- システムフォント標本: glyf フォント1,844件全件で
  `_check_post_format` 通過・`post` 不実体化を確認
  （`formatType` は `2.0` 1,843件・`3.0` 1件、生
  `post` 長最小32B）。
- 関連回帰56スイートを逐次実行し全てexit 0（分母は各
  スイート単独、合算しない。受け入れ31件は統合側）:
  compiler72 66/66、71、70、69、68、67、66、65、64、
  63、62、59、58、57、56、55、54、53、52、51、50、49、
  48、47、46、45、44、43、42、41、40、39、38
  （いずれも `modify/test_compiler*_k05.py`）、
  k05_modify_api、k05_modify_types、storage_plan、
  stackpeak、test_modify、integration、integration2、
  integration3、gs_errata、compiler2_replace、
  d03_shadow_modify、round5_zero_contour、
  round6_k06、compiler8_cjk_perf、
  compiler9_save_perf、
  kit/patched/test_fullpath3
  （UNINTEGRATEDのFAIL表示は維持）、
  kit/patched/test_storage_accounting、
  kit/patched/test_k05_typecheck（UNINTEGRATED表示
  維持）、test_compiler4、test_compiler5_refs、
  test_compiler60_beta、test_compiler61_license、
  test_cli。

## 仕様・文書

- 仕様は変更履歴72追記のみ、条項新設なし、MUSTを含む
  行数300不変（300→300）を実測。編集前仕様SHA-256
  `fc19d00b6bbc94fe3bb84161a5ae76100bf24711d696019da3b2d2a1896af467`
  （compiler71統合終了状態と一致）、編集後
  `216fa59772386477442ef7c547d3d510fb73fdda39535282d7fcd91c1e2d9c6f`。
  生成表再生成はしていない（並行系統Bが `ga-lean/` を
  編集するため、統合時に親が行う）。
- `modify/modify-profile.md`のcompiler71文の後に
  compiler72追随文を追加した。
- `STATUS.md`・`README.md`・ZIP再梱包・push・統合報告は
  統合担当に残す（本弾では触れていない）。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/source.py`
- `modify/test_compiler72_k05.py`（新規）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴72）
- `modify/modify-profile.md`（追随）
- `reports/compiler72-residual.md`（本報告）

## 残FAIL

- グリフ順が読めない形での metrics 欠落・値不正、
  生バイト列が読めない形の `hhea`／`vhea` 宣言・
  長さ、宣言が有効だが生長に末尾余分バイトがある形の
  余分バイト自体（保持。解釈は宣言どおり）、必須
  テーブルが存在するが内容が構造不正な形の全般検証
  （個別是正済みの範囲を除く。`head` の他欄
  （`indexToLocFormat` の直接 TTFont 形・
  `fontDirectionHint` 等）・`maxp` 各欄（`numGlyphs`
  とグリフ実態の不整合等）・`post` の形式別内容の
  切断（形式2.0の名前索引列不足等）等の形・範囲は
  未検証）。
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

- 必須テーブルの内容の構造検証全般（`head` の他欄・
  `maxp` 各欄・`post` の形式別内容等）を入口へ持ち込む
  判断が出た場合（現行は有無＋個別是正済み範囲）。
- `post.formatType=2.5`（Apple旧形式）を変換して継続
  する境界へ変える判断が出た場合（現行は fontTools が
  展開・再コンパイルできず `TH070`）。
- `post.formatType=4.0`（Apple形式）を非対応として
  拒否する境界へ変える判断が出た場合（現行は従来どおり
  受理・保持）。
- int `2` の `post.formatType` 等、黙って正規化される
  形を受理する境界へ変える判断が出た場合（現行は
  compiler68〜71 と同じく形の取り違えを拒否）。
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
