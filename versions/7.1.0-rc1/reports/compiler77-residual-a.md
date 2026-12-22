# コンパイラ第七十七弾 系統A 報告（2026-12-22）

残FAIL縮小。前弾compiler76系統Aが候補として実測し残FAILに
残した「`post` ヘッダ他欄8欄の形・範囲」を是正した。
既に閉じた範囲（compiler72の `formatType` 形・値と生
`post` 32B未満、compiler75の形式2.0 `numGlyphs` 欄・
形式4.0長さ、compiler76の形式別内容の切断・構造不正）
とは重複しない残りである。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
と beta1 成果物ZIP SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
の不変を照合した（どちらも上書きしていない）。仕様・
`STATUS.md`・`README.md`・`ga-lean/`・生成器・
kit/patched/fullpath系・K08・ZIP・pushには触れていない
（仕様変更履歴・統合は親に残す）。serif系TH067緩和は
ユーザー裁定が必要なため触れていない。受け入れ31件は
触れていないため報告しない（分母分離）。

## 選定理由・境界

- `post` 固定ヘッダ32Bは形式によらず常時再コンパイル
  されるため、他欄8欄（`italicAngle`・
  `underlinePosition`・`underlineThickness`・
  `isFixedPitch`・`minMemType42`・`maxMemType42`・
  `minMemType1`・`maxMemType1`）の形・範囲が不正な
  直接 TTFont は、計画・生成・ソース変換の入口を
  素通りしたうえで保存時に未捕捉例外になるか、
  bool・int・量子化で黙って正規化されていた（下記
  実測）。値を補完・修復すれば宣言が化けるため、
  修復せず拒否する境界とした（compiler68〜76の
  head・maxp・post 各欄と同じ扱い）。
- 型範囲内の宣言値そのものは判定しない。
  `isFixedPitch` の2以上（仕様上は非0が等幅）、
  `min/maxMem` の0（情報なし）や min が max を超える
  形、`underlineThickness` の0・負値、`italicAngle`
  の正値・極端な角度等の設計値は、往復で正確に保持
  される既存受理として維持した。生バイト列の欄も型
  範囲内として読める形のみのため、生 `post` が固定
  ヘッダ長32B以上であれば受理する（32B未満は
  compiler72・76と同じく `TH070`）。
- システムの glyf フォント1,844件（生バイト列走査）
  では `italicAngle` -16.333…〜0.0（0.0が1,654件・
  -12.0が185件等）、`underlinePosition` -393〜-2、
  `underlineThickness` 20〜215、`isFixedPitch` 0が
  1,799件・1が45件、`min/maxMem` 4欄は全件0で、
  いずれも型範囲内だった。検査関数を lazy 入力へ
  直接適用しても1,844件全件通過し `post`・`hmtx` の
  実体化は無かった。正常フォントの誤拒否はない。

## 発見（是正前の実測）

- 直接 TTFont で8欄のいずれかを型範囲外・True・
  float（`italicAngle` は int）・文字列・None・属性
  欠落にすると、`make_plan`・`plan_bases`・
  `generate_payload`・`program_from_source` を
  素通りし、`apply_modify` の後保存時に未捕捉
  `TypeError`／`ValueError`／`OverflowError`／
  `KeyError`／`struct.error` となった。形式1.0・
  3.0・4.0 でもヘッダは常時再コンパイルされるため
  同形だった（`extraNames`／`mapping` と違い形式で
  使われない欄ではない）。
- True/False は整数欄で1/0、`italicAngle` では
  1.0/0.0 として、`italicAngle` の int（0・1）は
  float として、Fixed 16.16 で表せない float
  （0.1）は量子化（0.100006…）で値が変わって、
  それぞれ黙って正規化された出力が生成された。
  `italicAngle` の範囲外（32768.0・40000.0・
  NaN・inf）は保存時に未捕捉例外だった。
- 既存受理として維持した形: 型範囲内の通常値・
  極端値（`italicAngle` -32768.0・
  32767.99998…・1/65536・正値、underline 2欄の
  int16 両端、`underlineThickness` の0・-1、
  `isFixedPitch` の2・4294967295、`min/maxMem` の
  0・4294967295・min>max）は直接 TTFont でも
  チェックサム整合した生ファイルでも正確に保持
  されて出力されていた。

## 是正内容

- `modify/modify_proto.py` に
  `_check_post_header_fields` を新設し
  （`modify/source.py`・`modify/generate.py` にも
  配線）、既存コード `TH070`（新規診断なし）で
  止める。判定は、実体化済み `post` の
  `italicAngle` が Fixed 16.16 で正確に表せる
  float（-32768.0〜32767.0+65535/65536、1/65536の
  倍数）であること、`underlinePosition`・
  `underlineThickness` が int16 の整数、
  `isFixedPitch` と `min/maxMem` 4欄が uint32 の
  整数であることである。bool は整数として数えず、
  `italicAngle` の int・bool も数えない
  （compiler68〜74の Fixed 欄と同じ境界）。
  `formatType` の形・値は compiler72、形式別内容は
  compiler76 の判定へ委ね重ねない。
- 判定は `open_input`・`make_plan`・`apply_modify`・
  `plan_bases`（`generate_payload` 経由）・
  `program_from_source` の全入口で、
  `glyphOrder` を導出する metrics 検査や `glyf` を
  読む段より前に行う。`generate_payload` 直接
  呼出しでも `getGlyphOrder` より前に行う。
  `make_plan` 後に壊された形や `make_plan` を経ない
  直接 `apply_modify` でも部分変更前に止まる。
- 未実体化の lazy 入力は生ヘッダ先頭32Bだけを見て
  （`_table_state_prefix`）`post`・`hmtx` を
  実体化しない。

## 生成バイト

- 変化は、`post` ヘッダ他欄8欄の形・範囲不正の
  従来の「未捕捉例外・bool/int の黙った正規化・
  Fixed 量子化」から `TH070` 拒否への変更のみで
  ある（受理範囲の縮小は型として書けない形のみ。
  正常入力は不変）。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随は無し（関連回帰で旧テストの期待変更は
  不要だった）。

## テスト

- 新規`modify/test_compiler77_k05a.py` 95/95 PASS
  （分母は本スイート95件のみ）。直接 TTFont の
  `italicAngle` 形不正12形、underline 2欄の形不正
  各6形、`isFixedPitch`・`min/maxMem` 4欄の形不正
  各6形＋`isFixedPitch=False`、8欄の属性欠落、
  形式1.0・3.0・4.0 でのヘッダ判定、他入口
  （`plan_bases`／`generate_payload`／
  `program_from_source`）3形、生 `post` 31B の
  `open_input`、`make_plan` 後破壊と `make_plan`
  迂回の `apply_modify` `TH070`（テーブル集合不変
  付き）、既存受理の維持（通常値・極端値2組・
  正の `italicAngle` 最小刻みの直接 TTFont 保持、
  生ファイル極端値の保持、正常入力
  `modify_source`）、stub 単体6形、lazy 実体化
  なし、実フォント5件のヘッダ正常・不実体化、
  分類不変ハッシュ3件を含む。各形不正では値・
  テーブル集合・グリフ順の不変も確認した。
- システムフォント標本: glyf フォント1,844件の
  生走査で8欄はいずれも型範囲内（分布は上記
  「選定理由・境界」）。検査関数を lazy 入力へ
  直接適用しても1,844件全件通過し `post`・`hmtx`
  の実体化は無かった。
- 関連回帰60スイートを逐次実行し、全てexit 0
  （分母は各スイート単独、合算しない。受け入れ
  31件は統合側）: compiler76a、75a、74a、73a、
  72、71、70、69、68、67、66、65、64、63、62、
  59、58、57、56、55、54、53、52、51、50、49、
  48、47、46、45、44、43、42、41、40、39、38
  （いずれも `modify/test_compiler*_k05.py`、
  76・75・74・73は `test_compiler*_k05a.py`）、
  k05_modify_api、k05_modify_types、storage_plan、
  stackpeak、test_modify、integration、
  integration2、integration3、gs_errata、
  compiler2_replace、d03_shadow_modify、
  round5_zero_contour、round6_k06、
  compiler8_cjk_perf、compiler9_save_perf、
  kit/patched/test_fullpath3（UNINTEGRATEDのFAIL
  表示は維持）、kit/patched/test_storage_accounting、
  kit/patched/test_k05_typecheck（UNINTEGRATED表示
  維持）、test_compiler4、test_compiler5_refs、
  test_compiler60_beta、test_compiler61_license、
  test_cli。初回実行は並行系統B（Zone 0点の
  `TH109` 化）の編集途中と重なり compiler40〜44
  の5スイートが系統Bの旧期待28件で失敗したが、
  系統Bの旧期待更新後にその5スイートを再実行し
  全てexit 0を確認した（本系統の変更による失敗は
  無かった）。

## 仕様・文書

- 仕様は編集していない（変更履歴追記は統合担当に
  残す。本弾の編集可能ファイル外）。
- `STATUS.md`・`README.md`・
  `modify/modify-profile.md`・ZIP再梱包・push・
  統合報告は統合担当に残す（本弾では触れていない）。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/source.py`（配線のみ）
- `modify/generate.py`（配線のみ:
  `generate_payload` 直接呼出しでも
  `getGlyphOrder` より前にヘッダ他欄を判定する）
- `modify/test_compiler77_k05a.py`（新規）
- `reports/compiler77-residual-a.md`（本報告）

## 残FAIL

- `post.glyphOrder` 一時属性と
  `font.glyphOrder=None` の形、空名・重複グリフ順
  の実態（重複は実フォントに実在するため受理維持）、
  実体化済み `post` での `numGlyphs` 欄不整合（欄を
  保持しないため証明不能。生バイト列が読める形は
  compiler75で判定）、`loca` の値自体（単調性・
  `glyf` 範囲。直接 TTFont の `loca.locations`
  逆転・範囲外は未捕捉例外）、`cmap` の参照先欠落、
  グリフ順が読めない形での metrics 欠落・値不正、
  生バイト列が読めない形の `hhea`／`vhea` 宣言・
  長さ、必須テーブルが存在するが内容が構造不正な
  形の全般検証（個別是正済みの範囲を除く）。
- 先行点の無いアンカー・範囲外点番号（ファントム点
  含む）・循環・欠落コンポーネント・var複合・切断
  グリフヘッダ・非整数座標の実態、平坦化点数上限
  （262,144点）超過、タイト実態のint16超過分、差1
  未満の内向き丸め（正常範囲として意図的に維持）、
  ソース経路metricsのrsb幅計算が修復前ヘッダを
  使う点、bbox属性の無い展開済みグリフ、
  `minRightSideBearing`／`xMaxExtent` 実態のint16
  超過分、`hhea.ascender`／`descender`・`OS/2`
  メトリクス系（設計値のため対象外）、循環・欠落・
  切断・var複合の平坦化（輪郭・点数系maxp）、
  実態が65,535を超える形の頭打ち分。
- 後方ジャンプ（ループ出口・2周目で変わる状態）
  越しの保持添字・点番号・FDEF ID、非単点・動的・
  範囲外オフセットのジャンプ、命令境界でない着地、
  構造（FDEF/IDEF/IF対応）を跨ぐ着地、呼出・再定義
  opcode越しの状態、入口・他コンポーネントから
  持ち越されるZP/RP/loop/丸め状態下の保持Zone 0
  参照、未知loopの最初の点群、動的IDEF以後の復号、
  IDEF再定義opcodeの使用箇所の復号、直接Payloadの
  Zone 0参照／Storage／CVT添字（呼出側申告の範囲）。
- 上界の証明できない動的・負・65,535以上の保持
  点番号／Storage／CVT添字、`ROUND`／`NROUND`
  自体由来の添字・点番号、深さ不一致合流・片枝
  のみの深さ変化（条件が証明できない場合）で証明が
  切れる形。Zone 0点の直接参照の負・無界・上界
  証明不能形は本弾系統Bが `TH109` 化した範囲を
  除く（RP間接参照・保持命令列側の twilight
  頭打ちは残る）。
- 非単点・動的・範囲外・呼出越し・再定義opcode
  越しの保持FDEF ID（新規関数が無い場合のその宣言
  不足、`keep-append`で新規関数を足す場合の保持
  `fpgm`証明不能FDEFはTH073）、警告付き保持命令列と
  関数本体ピーク＋呼出深度合成の保持スタック
  ピーク、直接Program APIのraw CVT参照、CVT
  パディング＋TH105規範の本文明記（変更履歴45が
  唯一の記述）。
- 負の定数CVT添字と上界の証明できない動的CVT添字
  （生成側）、`MPS`／`GETINFO`／`GC`／`MD`／
  `RS`／`RCVT`由来と`MPPEM`そのもの（上界なし）の
  区間証明できない動的点番号、暗黙極値の大きさに
  依存する端、巻き戻り・中間積溢れを排除できない
  `ADD`／`SUB`／`MUL`、被除数が未証明な`DIV`・
  符号未証明の除数、証明できないRP間接参照の
  Zone 0計上、上界が65,534を超える形の頭打ち分。
- 入口に依存する単独raw、入口未証明経路（保持prep
  上のglyph等）の単独ブロック、ws_guard /
  analyze_raw_accessの入口loop=1・入口深度前提、
  generate型由来解析の入口loop未証明形、単点
  クランプの無いSROUND下/同点ODD・EVEN（個数）、
  ROUND/NROUND由来個数、非exact MUL/DIVの正確値、
  CEILING溢れ域の値、証明不能推移呼出may合流、
  到達不能入れ子ブロック入口証明、tz_*最終値、
  注釈なし素通り（後方互換のため意図的維持、
  strict_typesあり）、型証明不能WS[]、保持上限
  超過。stackpeakは上位4要素の区間とwidening
  閾値の範囲での推定であり、丸めモードは追跡
  しない。maxZonesが要求0でも2（Standalone）と
  maxFunctionDefs下限80の安全側過剰は残る。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・完了
  宣言なし。rc64凍結版は不変。

## 疑い直す条件

- 必須テーブルの内容の構造検証全般（`loca` の値
  自体等）を入口へ持ち込む判断が出た場合（現行は
  有無＋個別是正済み範囲）。
- `post` ヘッダの設計値（`isFixedPitch` の2以上・
  `min/maxMem` の min>max・`underlineThickness`
  の0・負値・極端な `italicAngle`）を意味の整合
  として拒否する境界へ変える判断が出た場合（現行は
  型範囲内は往復で正確に保持されるため受理。
  システムフォント1,844件では `isFixedPitch` は
  0/1、`min/maxMem` は全件0、`underlineThickness`
  は20〜215）。
- `italicAngle` の int を float として受理する
  境界へ変える判断が出た場合（現行は他の Fixed 欄
  と同じく float のみ）。
- 後方ジャンプの不動点解析（ループ2周目の状態
  合流）を保持解析へ持ち込む判断が出た場合。
- 入口・コンポーネント跨ぎのZP/RP/loop/丸め状態
  （保持prep出口、呼出先の状態要約）を保持解析へ
  持ち込む判断が出た場合。
- 非単点FDEF IDの上界をBaseFDEF・
  maxFunctionDefsへ反映する判断が出た場合（現行は
  衝突判定の誤拒否を避けるため単点のみ確定とする）。
- CVT規範の本文明記を生成表再生成と一体で行う
  判断が出た場合。
