# コンパイラ第七十八弾 系統A 報告（2026-12-22）

残FAIL縮小。前弾compiler77系統Aが候補として残した
「`post.glyphOrder` 一時属性と `font.glyphOrder=None`
の形、空名・重複グリフ順の実態」を実測し是正した。
既に閉じた範囲（compiler75のキャッシュ済み
`glyphOrder` の型・件数、compiler76の `post` 形式別
内容）とは重複しない残りである。GA・凍結・完了宣言では
ない。UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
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

- グリフ順は `glyf`・`hmtx`・`cmap` の名前引きの前提
  であり、重複・空名を補完・改名すればグリフ・グリフ名が
  黙って消えるか化けるため、修復せず拒否する境界とした
  （compiler62〜77の `post` 各欄と同じ扱い）。
- 前弾の注記「重複は実フォントに実在するため受理維持」は
  生 `post` の重複 PostScript 名のことであり、これは
  維持した。fontTools は導出時に `#連番` と `mapping` で
  一意化するため、導出後の `glyphOrder` 自体は重複しない
  （LiberationSerif系で実測。合成ファイルの重複PS名も
  `H#1` として保持されることを新規テストで固定した）。
  拒否するのは導出では生じ得ない、キャッシュ・一時属性
  段階での重複・空名である。
- 形式3.0の `post.glyphOrder=None` は fontTools の正常な
  一時状態（cmap由来名への導出）であり維持した。font
  キャッシュ済みでの `post.glyphOrder` 残存は保存で
  使われず出力不変のため判定しない。tuple、空白・記号・
  latin-1非ASCII・255文字の名、`mapping` で付け替え
  られた256文字以上・latin-1外の内部名、形式1.0・3.0・
  4.0の長い内部名（その形式では名を書かない）も既存受理
  として維持した。
- システムの glyf フォント1,844件を導出まで走査し、
  `glyphOrder` に重複・空名・256文字以上・latin-1外の名は
  無く、形式2.0が1,843件・3.0が1件だった。検査関数を
  lazy 入力へ直接適用しても `post`・`hmtx` の実体化は
  無かった。正常フォントの誤拒否はない。

## 発見（是正前の実測）

- 直接 TTFont で `font.glyphOrder` を重複名
  （`['.notdef', 'H', 'H']`、tuple・`setGlyphOrder` 経由
  含む）にすると `make_plan`・`plan_bases`・
  `generate_payload` を素通りし、`glyf` 辞書のキー衝突で
  一方の輪郭が消えた（未実体化では後勝ちで前方の輪郭が
  消え、実体化済みでは `hmtx` が名前引きで他方の値に
  なった）。保存・再読込で後方は `H#1` へ黙って改名され
  cmap の U+0041 もその名を指した。形式1.0・3.0・4.0
  でも輪郭消失は同形だった。
- 空名（中間・`.notdef` 位置・全て空）は
  `glyphNNNNN` へ黙って改名されて出力された
  （`glyf` 実体化済みでは compiler75 の欠落判定が先に
  `TH070`）。`font.glyphOrder=None` は全入口で未捕捉
  `TypeError`、キャッシュを消して一時属性も消費済みの形は
  未捕捉 `TTLibError`（illegal use of getGlyphOrder()）
  となった。
- `post` 実体化済み・font 未キャッシュで
  `post.glyphOrder` 一時属性を重複・空名にすると上記と
  同じ壊れた出力、切断・形式2.0での `None` は cmap由来名
  への黙った再導出（カスタム名は化ける）、削除は未捕捉
  `TTLibError`、文字列・非文字列要素・過長は後段の再判定
  で `TH070` だった。実体化済み `post` 形式2.0で
  `mapping` に無い256文字以上・latin-1で書けない名は
  保存時に未捕捉 `ValueError`／`UnicodeEncodeError`
  となった。
- 既存受理として維持した形: 生 `post` の重複PS名
  （`#連番` + `mapping` で保持）、形式3.0の一時属性
  `None`・列、キャッシュ済みでの一時属性残存、tuple、
  255文字・latin-1非ASCII・空白・記号・`#連番` の名、
  `glyf` 未実体化での改名、`mapping` 付け替え済みの長い
  内部名、形式1.0・3.0の長い内部名、lazy 未キャッシュ
  入力はいずれも従来どおり受理・保持されていた。

## 是正内容

- `modify/modify_proto.py` に `_check_glyph_order` を
  新設し（`modify/source.py`・`modify/generate.py` にも
  配線）、既存コード `TH070`（新規診断なし）で止める。
  判定は、キャッシュ済み `font.glyphOrder` が `None` で
  なく空名・重複を含まないグリフ名の列で件数が
  `maxp.numGlyphs` と一致すること、font 未キャッシュで
  `post` 実体化済みの場合は `post.glyphOrder` 一時属性が
  存在し同じ形であること（形式3.0の `None` は正常な
  一時状態として通し、形式が読めない形は compiler72 へ
  委ねる）、実体化済み `post` 形式2.0で `mapping` に無い
  名が255文字以下の latin-1 文字列であることである。
  型・件数は compiler75 と重なるが、一時属性側にも同じ
  判定を当てるためここでも見る。
- 判定は `open_input`・`make_plan`・`apply_modify`・
  `plan_bases`（`generate_payload` 経由）・
  `program_from_source` の全入口で、`glyphOrder` を導出
  する metrics 検査や `glyf` を読む段より前に行う。
  `generate_payload` 直接呼出しでも `getGlyphOrder` より
  前に行う。`make_plan` 後に壊された形や `make_plan` を
  経ない直接 `apply_modify` でも部分変更前に止まる。
- 未実体化の lazy 入力は `post`・`hmtx` を実体化しない
  （生 `post` の重複PS名は導出時の一意化に委ねる）。

## 生成バイト

- 変化は、`glyphOrder` 重複・空名・`None`、一時属性の
  欠落・切断・形式不一致の `None`、形式2.0で書けない名の
  従来の「輪郭消失・黙った改名・再導出・未捕捉例外」から
  `TH070` 拒否への変更のみである（受理範囲の縮小は導出
  では生じ得ない形のみ。正常入力は不変）。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随は無し（関連回帰で旧テストの期待変更は
  不要だった）。

## テスト

- 新規`modify/test_compiler78_k05a.py` 79/79 PASS
  （分母は本スイート79件のみ）。キャッシュ済み重複6形
  （tuple・`setGlyphOrder`・形式1.0・3.0・4.0含む）・
  空名4形・`None`・キャッシュ削除・書けない名2形、
  一時属性の重複・空名・切断・過長・文字列・非文字列
  要素・書けない名・形式別 `None`／削除／重複／切断、
  他入口（`plan_bases`／`generate_payload`／
  `program_from_source`）9形、`make_plan` 後破壊と
  `make_plan` 迂回の `apply_modify` `TH070`（テーブル
  集合不変付き）、既存受理の維持（tuple・255文字・
  latin-1非ASCII・空白・記号・`#連番`・改名・
  `mapping` 付け替え・形式別長い内部名・一時属性残存・
  形式3.0一時属性・lazy・生重複PS名ファイル・正常入力
  `modify_source`）、stub 単体9形、lazy 実体化なし、
  実フォント5件の正常・不実体化と LiberationSerif の
  重複PS名保持、分類不変ハッシュ3件を含む。各形不正では
  テーブル集合の不変も確認した。
- システムフォント標本: glyf フォント1,844件の導出走査で
  重複・空名・256文字以上・latin-1外の名は無く、形式は
  2.0が1,843件・3.0が1件だった。
- 関連回帰62スイートを逐次実行し、全てexit 0
  （分母は各スイート単独、合算しない。受け入れ
  31件は統合側）: compiler77a、76a、75a、74a、73a、
  77b、72、71、70、69、68、67、66、65、64、63、62、
  59、58、57、56、55、54、53、52、51、50、49、
  48、47、46、45、44、43、42、41、40、39、38
  （いずれも `modify/test_compiler*_k05.py`、77・76・
  75・74・73は `test_compiler*_k05a.py`、77bは
  `test_compiler77_k05b.py`）、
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
  test_cli。初回実行は並行系統B（RP間接参照の
  `TH109` 化）の編集途中と重なり compiler77b・41・40
  の3スイートが系統Bの旧期待で失敗したが、系統Bの
  旧期待更新後にその3スイートを再実行し全てexit 0
  （77b: 60/60、41: 53/53、40: 67/67）を確認した
  （本系統の変更による失敗は無かった）。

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
  `getGlyphOrder` より前に判定する）
- `modify/test_compiler78_k05a.py`（新規）
- `reports/compiler78-residual-a.md`（本報告）

## 残FAIL

- 逆引きキャッシュ（`_reverseGlyphOrderDict`）の陳腐化
  （`glyphOrder` のその場書換え後も古い gid を返す形。
  本経路の出力への影響は実測で確認できなかった）、
  lazy 入力へ手で置いたキャッシュの長い名の `mapping`
  判定（`post` 未実体化では生 `post` が保持され保存で
  落ちないため判定しない）、実体化済み `post` での
  `numGlyphs` 欄不整合（欄を保持しないため証明不能。
  生バイト列が読める形は compiler75で判定）、`loca` の
  値自体（単調性・`glyf` 範囲。直接 TTFont の
  `loca.locations` 逆転・範囲外は未捕捉例外）、`cmap` の
  参照先欠落、グリフ順が読めない形での metrics 欠落・
  値不正、生バイト列が読めない形の `hhea`／`vhea` 宣言・
  長さ、必須テーブルが存在するが内容が構造不正な形の
  全般検証（個別是正済みの範囲を除く）。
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
  証明不能形は compiler77系統Bが `TH109` 化した範囲を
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
- 重複・空名のグリフ順を `#連番`・`glyphNNNNN` への
  改名で修復して継続する境界へ変える判断が出た場合
  （現行は輪郭・metrics の名前引きが既に衝突して
  いるため修復では元の対応を復元できず拒否する。
  生 `post` の重複PS名は導出時の一意化で対応が
  定まるため受理維持）。
- 形式1.0・3.0・4.0の長い・latin-1外の内部名や、
  キャッシュ済みでの `post.glyphOrder` 残存を意味の
  不整合として拒否する境界へ変える判断が出た場合
  （現行は形式の意味どおり捨てられる・使われないため
  受理）。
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
