# コンパイラ第七十九弾（compiler81）系統A 報告（2026-12-23）

残FAIL縮小。compiler80統合報告の残FAIL候補
「必須テーブル内容の構造不正の残り（`loca` の値自体、
実体化済み `post` での `numGlyphs` 欄不整合、Unicode
`cmap` を持たない形等）」から、`loca` の値自体の安全側
でない既存受理を実測し是正した。GA・凍結・完了宣言では
ない。UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL
表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
と beta1 成果物ZIP SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
の不変を照合した（どちらも上書きしていない）。仕様・
`STATUS.md`・生成器・ga-lean・fullpath系・統合報告・
ZIP・pushには触れていない（仕様変更履歴・統合は親に
残す）。serif系TH067緩和はユーザー裁定が必要なため
触れていない。受け入れ31件は触れていないため報告
しない（分母分離）。

## 選定理由・境界

- 候補は実測で安全側でない受理だったため、そのまま
  1クラスとして閉じた（次善候補への切替なし）。
  実体化済み `post` の `numGlyphs` 欄は欄自体を保持
  しないため証明不能、Unicode `cmap` を持たない形は
  `modify_file` の既存受理を壊す判断が要るのに対し、
  `loca` の値はグリフ消失・未捕捉例外に直結していた。
- 境界は「`loca` 区間列が `glyf` の非ゼロバイト全体を
  覆うこと」までとした。値は宣言形式で書ける整数
  （短形式は偶数・131070以下、長形式は uint32。bool・
  float・文字列は数えない）で単調非減少であり、生
  `glyf` 長が読める場合は末尾が `glyf` 長を超えず、
  先頭より前・末尾より後はゼロパディングのみである
  ことを判定する。生 `glyf` 長が読めない構築形
  （stub・一から組んだ TTFont）では先頭0だけを判定し
  末尾整合は残FAILとする。
- 既存受理として維持した形: 空グリフ（隣接値が等しい
  形）、グリフ間パディング（区間がグリフデータより
  長い形）、長形式の奇数オフセット、`glyf` 両端の
  ゼロパディング、tuple・array 形の `loca.locations`。
  末尾完全一致（末尾＝`glyf` 長）を当初境界としたが、
  Sazanami Gothic が末尾より4B長い `glyf`（残りは
  ゼロ4B）を持つ実在形で誤拒否になるため、非ゼロ
  バイト被覆へ境界を定めた。システムの glyf フォント
  1,844件は全件先頭0・単調・末尾が `glyf` 長と一致し
  （長形式806件中17件に奇数オフセット実在）、lazy
  検査で head・maxp・`loca`・`glyf`・`post`・hmtx の
  実体化は無く、全件本判定を通り誤拒否は無かった。
- 区間の中間ずれ（単調性・両端は正しいがグリフ境界が
  データ内部と食い違う形。実測では中間値−4で未捕捉
  `struct.error`、隣接値を次の値へ寄せた形では中間
  グリフが空化して黙って出力）はグリフデータ自体の
  構造判定であり対象外として残FAILに残す。空グリフ・
  パディングと `loca` だけでは区別できないためである。

## 発見（是正前の実測）

- 実態3グリフ（`loca`=[0,40,66,92]・`glyf` 長92B）の
  合成フォントで生 `loca` 末尾切断 [0,40,66,66] は
  `modify_file` を素通りし、末尾グリフ A が空化して
  出力された。末尾78・88は未捕捉 `struct.error`、
  先頭40・全ゼロ・全末尾値は先頭・全グリフが空化して
  黙って出力され、逆転・末尾192は `open_input` の
  輪郭数0生走査だけが `TH070` としていた。
- 直接 TTFont の `loca.locations` 逆転・範囲外・負・
  文字列・`None`・bool・短形式の奇数は `glyf` 未実体化
  で未捕捉例外（`TTLibError`・`ValueError`・
  `TypeError`・`struct.error`）、float（40.5・40.0）・
  数値文字列は黙って変換され、末尾切断・先頭40は
  グリフ空化のまま出力された。`glyf` 実体化済みでは
  逆転・文字列・範囲外が保存時に黙って正規化されて
  おり、実体化状態で結果が変わっていた。

## 是正内容

- `modify/modify_proto.py` に `_check_loca_values` ほか
  生 `glyf` 長・範囲非ゼロ判定を新設し、既存の
  `_check_num_glyphs`（compiler75）の `loca` 件数判定に
  続けて呼ぶ。既存コード `TH070`（新規診断なし）で
  止める。生 `loca` は生バイト列だけを読み、実体化
  済みは `loca.locations` を見る。生 `glyf` 長は
  DefaultTable 等の生バイト列、無ければ reader 宣言長
  を使い、`glyf` 実体化済みでも reader が残っていれば
  宣言長で判定する（実体化状態で結果が変わる形を
  止めるため）。
- 判定は既存の `_check_num_glyphs` 配線により
  `open_input`・`make_plan`・`apply_modify`・
  `plan_bases`（`generate_payload` 経由）・
  `program_from_source` の全入口で、グリフ順を導出する
  段より前に行われる。`make_plan` 後に壊された形や
  `make_plan` を経ない直接 `apply_modify` でも部分変更
  前に止まる。編集は `modify_proto.py` のみで、
  `source.py`・`generate.py` の配線変更は不要だった。
- 未実体化の lazy 入力は `loca`・`glyf` を実体化しない
  （生バイト列と reader 宣言長・両端範囲だけを見る）。

## 生成バイト

- 変化は、`loca` の値不正の従来の「グリフ空化の黙った
  出力・未捕捉例外・黙った変換／正規化」から `TH070`
  拒否への変更のみである（正常入力は不変）。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随は無し（関連回帰で旧テストの期待変更は
  不要だった）。

## テスト

- 新規`modify/test_compiler81_k05a.py` 64/64 PASS
  （分母は本スイート64件のみ）。ファイル生短形式の
  末尾切断・末尾超過・先頭40/2・逆転・全ゼロ・全末尾
  値、末尾78の `open_input`、末尾88の `modify_source`、
  生長形式の正常・末尾切断・逆転・奇数オフセット受理、
  直接 `loca.locations` の逆転・範囲外末尾・末尾切断・
  先頭40・文字列・数値文字列・float 2形・bool・
  `None`・負・短形式奇数・短形式容量超過・array浮動
  小数、`glyf` 実体化済みでの逆転・文字列・末尾切断、
  他入口3形、`make_plan` 後破壊と `make_plan` 迂回の
  `apply_modify` `TH070`（テーブル集合不変付き）、
  既存受理の維持（正常・lazy・`modify_source`・末尾
  空グリフ・空グリフ複数・グリフ間パディング・`glyf`
  両端ゼロパディング・tuple/array形）、stub 単体8形
  （`glyf` 長不明の末尾ずれ受理＝残FAIL境界のピン
  含む）、実フォント5件の正常・不実体化、分類不変
  ハッシュ3件を含む。
- システムフォント標本: glyf フォント1,844件の走査で
  lazy 検査による head・maxp・`loca`・`glyf`・`post`・
  hmtx 実体化は無く、全件本判定を通った（誤拒否なし）。
- 関連回帰62スイートを逐次実行し、全てexit 0
  （分母は各スイート単独、合算しない。受け入れ31件は
  統合側）: compiler80a、80b、79a、78a、77a、76a、
  75a、74a、73a、72、71、70、69、68、67、66、65、64、
  63、62、59、58、57、56、55、54、53、52、51、50、49、
  48、47、46、45、44、43、42、41、40、39、38（いずれも
  `modify/test_compiler*_k05.py`、80〜73は
  `test_compiler*_k05a.py`、80bは `test_compiler80_k05b.py`）、
  k05_modify_api、k05_modify_types、storage_plan、
  stackpeak、test_modify、integration、integration2、
  integration3、gs_errata、compiler2_replace、
  d03_shadow_modify、round5_zero_contour、round6_k06、
  compiler8_cjk_perf、compiler9_save_perf、
  test_compiler4、test_compiler5_refs、
  test_compiler60_beta、test_compiler61_license、
  test_cli。

## 仕様・文書

- 仕様は編集していない（変更履歴追記は統合担当に
  残す。本弾の編集可能ファイル外）。変更履歴81には、
  `TH070` の境界へ「`loca` の値が宣言形式で書ける
  整数でない形、単調でない形、`loca` 区間列が `glyf`
  の非ゼロバイト全体を覆わない形（末尾が `glyf` 長を
  超える形、先頭より前・末尾より後に非ゼロデータが
  残る形）」を含める旨を統合担当が書くこと。あわせて、
  空グリフ・グリフ間パディング・長形式の奇数
  オフセット・`glyf` 両端のゼロパディングは既存受理と
  して維持し、区間の中間ずれと生 `glyf` 長が読めない
  構築形での末尾整合は残FAILである境界も明記すること。
- `STATUS.md`・`README.md`・
  `modify/modify-profile.md`・ZIP再梱包・push・
  統合報告は統合担当に残す（本弾では触れていない）。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler81_k05a.py`（新規）
- `reports/compiler81-residual-a.md`（本報告）

## 残FAIL

- `loca` 区間の中間ずれ（単調性・両端は正しいが
  グリフ境界がデータ内部と食い違う形。中間値−4は
  未捕捉 `struct.error`、隣接値を次の値へ寄せた形は
  中間グリフ空化の黙った出力）、生 `glyf` 長が読めない
  構築形での末尾整合、実体化済み `post` での
  `numGlyphs` 欄不整合（欄を保持しないため証明不能。
  生バイト列が読める形は compiler75で判定）、`glyf`
  テーブル側 `glyphOrder` 属性の陳腐化、lazy 入力へ手で
  置いたキャッシュの長い名の `mapping` 判定、グリフ順が
  読めない形での metrics 欠落・値不正、生バイト列が
  読めない形の `hhea`／`vhea` 宣言・長さ、必須テーブルが
  存在するが内容が構造不正な形の全般検証（個別是正済み
  の範囲を除く）。
- Unicode `cmap` を持たない形（空 `cmap`・Mac 形式のみ
  等。`modify_file` では既存受理、`modify_source` では
  `getBestCmap()` が `None` となり未捕捉例外）、
  サロゲート範囲のコード、`cmap` 版数・reserved・
  searchRange/entrySelector/rangeShift・記録の重複・
  サブテーブルの部分重なり・末尾余分バイト等の参照先と
  無関係な欄・形。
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
  証明不能形とRP間接参照は compiler77/78系統Bが
  `TH109` 化した範囲を除き、保持命令列側の
  twilight 頭打ちは残る。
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

- 必須テーブルの内容の構造検証全般（`loca` 区間の
  中間ずれ＝グリフデータ自体の構造判定等）を入口へ
  持ち込む判断が出た場合（現行は有無＋個別是正済み
  範囲）。
- `glyf` 両端のゼロパディングや長形式の奇数
  オフセットまで拒否する判断が出た場合（現行は実在形
  のため既存受理として維持）。
- Unicode `cmap` を持たない形やサロゲート範囲コード、
  `cmap` 版数等の参照先と無関係な欄まで拒否する判断が
  出た場合（現行は既存受理として維持）。
- 逆引きキャッシュの陳腐化を再構築で修復して継続
  する境界へ変える判断が出た場合（現行は名前引きと
  gid 対応のどちらが正か定まらず拒否する。正規の
  変更手段は `setGlyphOrder`）。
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
