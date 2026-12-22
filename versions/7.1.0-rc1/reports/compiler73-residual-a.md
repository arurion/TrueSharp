# コンパイラ第七十一弾 系統A 報告（2026-12-22）

残FAIL縮小。`maxp` 各欄（`numGlyphs` 以外の13欄）の
形・範囲の不正と生 `maxp` 長の不正を是正した。GA・
凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知
残FAILは未解消（FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
と beta1 成果物ZIP SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
の不変を照合した（どちらも上書きしていない）。
仕様・`ga-lean/`・`kit/`・`STATUS.md`・`README.md`・
ZIP・pushには触れていない（仕様変更履歴・生成表再生成・
統合は親に残す）。serif系TH067緩和はユーザー裁定が
必要なため触れていない。受け入れ31件は触れていない
ため報告しない（分母分離）。

## 選定理由

- compiler72残FAIL「必須テーブル内容の構造不正全般
  （`head` 他欄・`maxp` 各欄・`post` 形式別内容等）」
  から、`maxp` 各欄を選んだ。Version 1.0 の `maxp` は
  固定長32Bで、`numGlyphs` 以外の13欄
  （`maxPoints`・`maxContours`・`maxCompositePoints`・
  `maxCompositeContours`・`maxZones`・
  `maxTwilightPoints`・`maxStorage`・
  `maxFunctionDefs`・`maxInstructionDefs`・
  `maxStackElements`・`maxSizeOfInstructions`・
  `maxComponentElements`・`maxComponentDepth`）は
  いずれも uint16 の宣言欄であり、形・範囲の境界に
  設計値の判断が入らない。
- システムの glyf フォント1,844件（生バイト列走査）では
  全件 `maxp` 長32B・版数 `0x00010000` で、13欄は
  uint16 範囲内、`maxZones` は 1 が146件・2 が1,698件
  だった。正常フォントの誤拒否はない。
- uint16 範囲内の宣言値そのものは対象外とした。実態より
  小さい宣言（0 を含む）は compiler48〜56 等の実態修復・
  再計算、`maxZones` の 0・3〜65535 は compiler48 の
  1..2 正規化、大きい宣言は保持という既存受理を壊さない。
  `numGlyphs` とグリフ実態の不整合は残FAILへ明記する。

## 発見（是正前の実測）

- 合成フォント（`.notdef`／`H`／`A`）の13欄を各々
  負（-1）・65536・True・1.5・文字列・None・属性欠落に
  した直接 TTFont は、`make_plan`・`plan_bases`・
  `generate_payload`・`program_from_source` の多くを
  素通りし、`apply_modify` の `maxp` 再計算段（部分変更
  の後）や保存時に未捕捉
  `TypeError`／`AttributeError`／`struct.error` となった。
- 負・True・float の一部は `max(既存値, 実態)` の実態
  修復に紛れて黙って正規化され（例: `maxCompositePoints`
  True→1、`maxPoints` 1.5→8）、`maxZones` の負・65536は
  1..2 へ正規化され、`maxSizeOfInstructions` の全不正形と
  replace 時の `maxFunctionDefs`・`maxStorage` の一部は
  上書きで黙って消えた。`maxStorage` の文字列・None・
  属性欠落は `plan_bases`・`program_from_source` でも
  未捕捉例外となった。
- チェックサム整合した生 `maxp` が固定長32Bでない
  ファイル（0B・4B・5B・6B・20B・31B の切断、33B・40B の
  過長）は `open_input` を素通りし、版数検査の実体化で
  未捕捉 `struct.error`／`AssertionError` となった
  （`modify_file` も同様）。
- uint16 範囲内の宣言は従来どおり処理されていた:
  ファイル経路で `maxZones` 0→1・5→2・65535→2、
  `maxPoints` 0→8（実態修復）・65535 は保持、
  `maxSizeOfInstructions` 60000 は再計算値へ。本弾でも
  維持した。

## 是正内容

- `modify/modify_proto.py` に `_check_maxp_fields` を
  新設し、13欄が 0..65535 の整数でない形（bool・float・
  文字列・None・属性欠落）と生 `maxp` が32Bでない形を
  既存コード `TH070` で止める（新規診断コードなし。
  bool・float の取り違えは compiler68〜72 と同じ境界と
  する。`maxp` 欠落も必須テーブル欠落として `TH070`）。
- 上書き・実態修復で結果が定まる欄
  （`maxSizeOfInstructions`、replace 時の
  `maxFunctionDefs`・`maxStorage` 等）でも形の取り違えは
  止める。計画・ソース変換の入口では再計算されず素通り
  するためであり、compiler68〜72 の形境界と同扱いである
  （仕様5.7.1.4節）。宣言値の実態修復（compiler48〜56）
  自体は uint16 範囲内の値について従来どおり維持する。
- 判定は `open_input`・`make_plan` 冒頭・
  `apply_modify` 冒頭・`plan_bases`
  （`generate_payload` 経由、モード検証の後）・
  `program_from_source`（`modify/source.py`）の全入口で、
  版数検査（compiler71）が `maxp` を実体化する前に行う。
  `make_plan` 後に壊された形や `make_plan` を経ない
  直接 `apply_modify` でも部分変更前に止まる。
- 未実体化の lazy 入力は `_table_state` の生バイト列
  だけを見て判定し、`maxp`・`hmtx` を実体化しない。
  生欄は uint16 として読める形のみのため、長さ32Bの
  生 `maxp` はそのまま通す（版数は compiler71 の担当）。
  版数 0.5 の短い形（生6B・実体化済みで欄が無い形）は
  欄構成自体が異なるため本検査では触れず、版数検査の
  `TH070` に委ねる（compiler71 の診断を維持）。

## 生成バイト

- 変化は、`maxp` 各欄の形・範囲の不正と生 `maxp` 長
  不正の従来の「素通り後に未捕捉例外、または黙った
  正規化・上書き」から `TH070` 拒否への変更のみである
  （受理範囲の縮小はこの構造として読めない形のみ。
  uint16 範囲内の宣言・正常入力は不変）。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随は無し（関連回帰で旧テストの期待変更は
  不要だった。下記並行作業の影響を除く）。

## テスト

- 新規`modify/test_compiler73_k05a.py` 148/148 PASS
  （分母は本スイート148件のみ）。
  13欄×不正6形（-1・65536・True・1.5・文字列・None）の
  `make_plan` `TH070` と値・テーブル集合不変、属性欠落
  13欄、他入口（`plan_bases`／`generate_payload`／
  `program_from_source`）3形×3入口、replace 上書き欄
  3形、`make_plan` 後破壊と `make_plan` 迂回の
  `apply_modify` `TH070`、生 `maxp` 長不正6形×2入口と
  `modify_source` 2形、uint16 範囲内宣言の修復・保持
  6形、宣言0一括実態修復、`maxZones` 過剰保持、stub
  単体10形、maxp 0.5形の版数検査委譲2形、正常入力の不変、lazy `maxp`・`hmtx`
  不実体化、実フォント4件の欄正常・不実体化、分類不変
  ハッシュ3件を含む。
- システムフォント標本: glyf フォント1,844件の生走査で
  全件 `maxp` 長32B・版数 `0x00010000`・13欄 uint16
  範囲内を確認（`maxZones` は 1 が146件・2 が1,698件。
  他欄の最小・最大は 0〜10,198 の範囲で、0 の欄も
  実在する）。
- 関連回帰57スイートを逐次実行し、最終的に全てexit 0
  （分母は各スイート単独、合算しない。受け入れ31件は
  統合側）: compiler73a 148/148、72、71、70、69、68、
  67、66、65、64、63、62、59、58、57、56、55、54、53、
  52、51、50、49、48、47、46、45、44、43、42、41、40、
  39、38（いずれも `modify/test_compiler*_k05.py`）、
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
  test_cli。初回実行では10スイートがexit 1だった:
  compiler71は本弾の生長検査が版数検査より先に
  `TH070`（メッセージ違い）で止めたためで、maxp 0.5形
  （生6B・実体化済み欄なし）は版数検査へ委ねる形へ
  直して69/69 PASS。残り9スイート
  （69・68・67・66・65・64・63・62・59）は並行系統の
  `generate.py`／`storage_plan.py` 編集途中状態
  （`analyze_raw_access` 未定義）による未捕捉
  `AttributeError` で、本弾の変更とは無関係だった。
  並行編集の落ち着いた後に10スイートを再実行し全て
  exit 0を確認した。

## 仕様・文書

- 仕様は編集していない（変更履歴追記は統合担当に残す。
  本弾の編集可能ファイル外）。
- `modify/modify-profile.md`のcompiler72文の後に
  compiler73追随文を追加した。
- `STATUS.md`・`README.md`・ZIP再梱包・push・統合報告は
  統合担当に残す（本弾では触れていない）。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/source.py`（配線のみ）
- `modify/test_compiler73_k05a.py`（新規）
- `modify/modify-profile.md`（追随）
- `reports/compiler73-residual-a.md`（本報告）

## 残FAIL

- `numGlyphs` とグリフ実態の不整合、グリフ順が読めない
  形での metrics 欠落・値不正、生バイト列が読めない形の
  `hhea`／`vhea` 宣言・長さ、宣言が有効だが生長に末尾
  余分バイトがある形の余分バイト自体（保持。解釈は宣言
  どおり）、必須テーブルが存在するが内容が構造不正な形の
  全般検証（個別是正済みの範囲を除く。`head` の他欄
  （`indexToLocFormat` の直接 TTFont 形・
  `fontDirectionHint` 等）・`post` の形式別内容の切断
  （形式2.0の名前索引列不足等）等の形・範囲は未検証）。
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
  `numGlyphs` とグリフ実態の不整合・`post` の形式別
  内容等）を入口へ持ち込む判断が出た場合（現行は有無＋
  個別是正済み範囲）。
- 上書き・実態修復で結果が定まる欄の形不正
  （`maxSizeOfInstructions` の文字列等）を受理して
  修復する境界へ変える判断が出た場合（現行は
  compiler68〜72 と同じく形の取り違えを拒否）。
- `maxZones` の uint16 範囲内だが 1..2 外の値（0・
  3〜65535）を拒否する境界へ変える判断が出た場合
  （現行は compiler48 の正規化で受理・修復）。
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
