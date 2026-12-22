# コンパイラ第七十二弾 系統A 報告（2026-12-22）

残FAIL縮小。`head` 他欄（`magicNumber`／`glyphDataFormat`／
`tableVersion`／`unitsPerEm` 以外の13欄）の形・範囲の不正と
生 `head` 長の不正を是正した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
と beta1 成果物ZIP SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
の不変を照合した（どちらも上書きしていない）。
仕様・`STATUS.md`・`ga-lean/`・`generate`／`storage_plan` 系・
`modify/modify-profile.md`・ZIP・pushには触れていない
（仕様変更履歴・統合は親に残す）。serif系TH067緩和は
ユーザー裁定が必要なため触れていない。受け入れ31件は
触れていないため報告しない（分母分離）。

## 選定理由

- compiler73残FAIL「必須テーブル内容の構造不正全般
  （`head` 他欄・`post` 形式別内容等）」から、`head` 他欄を
  選んだ。`head` は固定長54Bで、未検査の13欄
  （`fontRevision`・`checkSumAdjustment`・`flags`・
  `created`・`modified`・`xMin`・`yMin`・`xMax`・`yMax`・
  `macStyle`・`lowestRecPPEM`・`fontDirectionHint`・
  `indexToLocFormat`）はいずれも型・列挙値の境界に
  設計値の判断が入らない（`fontDirectionHint` は仕様の
  列挙値 -2..2、`indexToLocFormat` は 0/1）。
- システムの glyf フォント1,844件（生バイト列走査）では
  全件 `head` 長54B・`fontDirectionHint=2`・
  `indexToLocFormat` は 0 が1,038件／1 が806件で、他欄は
  型範囲内だった。`created=0` が7件あるが、これは
  fontTools の展開時正規化（unix 時刻扱い）で受理される
  形であり、本弾でもファイル経路の受理を維持した。
  正常フォントの誤拒否はない。
- 型範囲内の宣言値そのものは対象外とした。bbox が実態を
  包含しない宣言は compiler57 の実態修復、`flags`／
  `macStyle` の予約ビット、`lowestRecPPEM=0`、
  `fontRevision` の負値等の設計値は既存受理を壊さない。

## 発見（是正前の実測）

- 合成フォント（`.notdef`／`H`／`A`）の13欄を各々
  型範囲外・True・float・文字列・None・属性欠落にした
  直接 TTFont は、`make_plan`・`plan_bases`・
  `generate_payload`・`program_from_source` を素通りし、
  `apply_modify` の bbox 修復段（部分変更の後）や保存時に
  未捕捉 `TypeError`／`AttributeError`／`KeyError`／
  `struct.error` となった。
- `indexToLocFormat` の 0/1 以外（-1・2・True・1.5・
  文字列）は計画段で未捕捉 `TTLibError` となり、None・
  False は 0 として黙って出力された（ファイル経路の
  生値だけは従来の走査で `TH070` だった）。
- True は他欄でも 1 として、bbox 欄の範囲外・float・
  True の一部は compiler57 の実態修復に紛れて
  （例: `xMin=32768`→100、`yMin=1.5`→0）、
  `checkSumAdjustment` は再計算で、`modified` は
  `recalcTimestamp` 時の上書きで、`created` の uint32
  超過は fontTools の上位バイト切り捨てで
  （例: 2^63→2082840000）、`fontRevision` の int・True は
  1.0 化、Fixed で表せない float は量子化で
  （例: 1.1→1.100006103515625）、それぞれ黙って
  正規化されていた。`fontRevision` の NaN・inf・
  32768.0 以上は保存時に未捕捉例外となった。
- チェックサム整合した生 `head` が固定長54Bでない
  ファイル（0B・20B・53B の切断、55B・60B の過長）は
  `open_input` を素通りし、実体化で未捕捉
  `struct.error`／`AssertionError` となった
  （`modify_file` も同様）。末尾ゼロ2バイトの56B形は
  fontTools が明示的に許容し受理・54Bへ正規化されて
  いたため、本弾でも維持した。
- `fontDirectionHint` の列挙値外（5・-3）はファイル
  経路でも全入口を素通りし不正値のまま出力されていた。
- 型範囲内の宣言は従来どおり処理されていた:
  `flags`／`macStyle=0xFFFF`・`lowestRecPPEM=0`・
  `fontDirectionHint=-2` は保持、bbox 逆転宣言
  （`xMin=5000`・`xMax=-5000`）は実態修復で 100/924、
  生 `created=0`・uint32 超過は展開時正規化で
  2082840000。本弾でも維持した。

## 是正内容

- `modify/modify_proto.py` に `_check_head_other_fields` を
  新設し、13欄が型範囲の形でない場合と生 `head` が54B
  （末尾ゼロ2バイトの56B形を除く）でない形を既存コード
  `TH070` で止める（新規診断コードなし）。
  `fontRevision` は Fixed のため float のみを受理し、
  Fixed 16.16 で正確に表せる値（1/65536 の倍数）以外は
  量子化で値が変わるため止める。`created`／`modified` は
  fontTools が展開時に上位4バイトを捨てるため、直接
  TTFont では往復できる uint32 範囲までとする
  （生値の 0・uint32 超過は展開時正規化の既存受理を
  維持）。bool・float の取り違えは compiler68〜73 と
  同じ境界とする。`head` 欠落も必須テーブル欠落として
  `TH070`。
- 上書き・実態修復で結果が定まる欄
  （`checkSumAdjustment`・`modified`・bbox 欄）でも形の
  取り違えは止める。計画・ソース変換の入口では再計算
  されず素通りするためであり、compiler68〜73 の形境界と
  同扱いである（仕様5.7.1.4節）。型範囲内の宣言の
  実態修復（compiler57）・保持自体は従来どおり維持する。
- 判定は `open_input`・`make_plan` 冒頭・
  `apply_modify` 冒頭・`plan_bases`
  （`generate_payload` 経由、モード検証の後）・
  `program_from_source`（`modify/source.py`）の全入口で、
  `head` を実体化する `unitsPerEm` 等の検査や `glyf` を
  読む段より前に行う。`make_plan` 後に壊された形や
  `make_plan` を経ない直接 `apply_modify` でも部分変更前に
  止まる。
- 未実体化の lazy 入力は `_table_state` の生バイト列
  だけを見て判定し、`head`・`hmtx` を実体化しない。
  生欄は型範囲内として読める形のみのため、生検査は
  長さと列挙値（`fontDirectionHint`・
  `indexToLocFormat`）だけを見る。

## 生成バイト

- 変化は、`head` 他欄の形・範囲の不正と生 `head` 長
  不正の従来の「素通り後に未捕捉例外、または黙った
  正規化・上書き・不正値出力」から `TH070` 拒否への
  変更のみである（受理範囲の縮小はこの構造として
  読めない形のみ。型範囲内の宣言・正常入力は不変）。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随は無し（関連回帰で旧テストの期待変更は
  不要だった）。

## テスト

- 新規`modify/test_compiler74_k05a.py` 150/150 PASS
  （分母は本スイート150件のみ）。
  整数12欄×不正6形（下限-1・上限+1・True・1.5・
  文字列・None）の `make_plan` `TH070` と値・テーブル
  集合不変、`fontRevision` 不正9形、属性欠落13欄、
  他入口（`plan_bases`／`generate_payload`／
  `program_from_source`）3形×3入口、`make_plan` 後破壊と
  `make_plan` 迂回の `apply_modify` `TH070`、生 `head` 長
  不正5形×2入口と56B末尾非ゼロ、`fontDirectionHint`
  列挙値外ファイル2形、既存受理の維持（56B末尾ゼロ、
  生 `created=0`・uint32 超過、予約ビット・
  `lowestRecPPEM=0`・`fontDirectionHint=-2`、境界値10形、
  bbox 逆転宣言の実態修復）、stub 単体7形、正常入力の
  不変、lazy `head`・`hmtx` 不実体化、実フォント4件の
  欄正常・不実体化、分類不変ハッシュ3件を含む。
- システムフォント標本: glyf フォント1,844件の生走査で
  全件 `head` 長54B・`fontDirectionHint=2`・
  `indexToLocFormat` 0/1・他欄は型範囲内を確認
  （`created=0` が7件、`flags` は3〜31、`macStyle` は
  0〜3、`lowestRecPPEM` は6〜9、`fontRevision` は
  1.0〜約102.1）。
- 関連回帰57スイートを逐次実行し、全てexit 0
  （分母は各スイート単独、合算しない。受け入れ31件は
  統合側）: compiler73a、72、71、70、69、68、67、66、
  65、64、63、62、59、58、57、56、55、54、53、52、51、
  50、49、48、47、46、45、44、43、42、41、40、39、38
  （いずれも `modify/test_compiler*_k05.py`、73は
  `test_compiler73_k05a.py`）、k05_modify_api、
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
  test_cli。並行系統Bの編集途中による失敗は無かった。

## 仕様・文書

- 仕様は編集していない（変更履歴追記は統合担当に残す。
  本弾の編集可能ファイル外）。
- `STATUS.md`・`README.md`・`modify/modify-profile.md`・
  ZIP再梱包・push・統合報告は統合担当に残す
  （本弾では触れていない）。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/source.py`（配線のみ）
- `modify/test_compiler74_k05a.py`（新規）
- `reports/compiler74-residual-a.md`（本報告）

## 残FAIL

- `numGlyphs` とグリフ実態の不整合、`indexToLocFormat`
  と `loca` 実態の不整合（直接 TTFont で 1 に変えた形は
  `glyf` 展開で未捕捉例外になり得る）、グリフ順が読めない
  形での metrics 欠落・値不正、生バイト列が読めない形の
  `hhea`／`vhea` 宣言・長さ、宣言が有効だが生長に末尾
  余分バイトがある形の余分バイト自体（保持。解釈は宣言
  どおり）、必須テーブルが存在するが内容が構造不正な形の
  全般検証（個別是正済みの範囲を除く。`post` の形式別
  内容の切断（形式2.0の名前索引列不足等）等の形・範囲は
  未検証）。`head` の設計値（`flags`／`macStyle` の
  予約ビット、`lowestRecPPEM=0`、`fontRevision` の負値、
  実態の無い bbox 逆転宣言）と生 `created`／`modified` の
  展開時正規化（0・uint32 超過）は既存受理として維持。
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

- 必須テーブルの内容の構造検証全般（`numGlyphs` と
  グリフ実態の不整合・`post` の形式別内容等）を入口へ
  持ち込む判断が出た場合（現行は有無＋個別是正済み範囲）。
- 上書き・実態修復で結果が定まる欄の形不正
  （`checkSumAdjustment` の文字列等）を受理して修復する
  境界へ変える判断が出た場合（現行は compiler68〜73 と
  同じく形の取り違えを拒否）。
- `fontDirectionHint` の列挙値外（3以上・-3以下）を
  保持する境界へ変える判断が出た場合（現行は仕様の
  列挙値 -2..2 のみ受理。システムフォント1,844件は
  全件2）。
- `created`／`modified` が uint32 を超える日付
  （2040年以降の Mac 時刻）を直接 TTFont で受理する
  判断が出た場合（現行は fontTools が展開時に上位
  バイトを捨てるため往復できる範囲まで。生値の
  正規化受理は維持）。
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
