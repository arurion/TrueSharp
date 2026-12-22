# コンパイラ第七十八弾（compiler80）系統A 報告（2026-12-23）

残FAIL縮小。compiler79統合報告の残FAIL候補
「`cmap` の参照先欠落」の安全側でない既存受理を実測し
是正した。GA・凍結・完了宣言ではない。UNINTEGRATED
3件ほか既知残FAILは未解消（FAIL表示を維持）。rc64
凍結ZIP SHA-256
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
- 境界は「参照先を特定・証明するのに要る構造」までと
  した。生 `cmap` は形式0・2・4・6・12・13・14 の全参照
  gid が 0 か `numGlyphs` 未満であること、記録・長さ・
  セグメント／グループの単調性・配列範囲が読めることを
  判定する。形式8・10・未知形式は fontTools が `cmap`
  辞書を持たず保存時に未捕捉 `AttributeError` となるため、
  参照先を証明できない形として拒否する。
- 実体化済みは、未展開 `data` 形を生バイト列として、
  展開済み辞書形はキーが形式容量内の整数で参照先名が
  グリフ順にあること（形式14は `uvsDict`）を判定する。
  属性は `__dict__` から直接読み、fontTools の遅延展開を
  起こさない。`DefaultTable` へ生バイト列を入れた構築形も
  生 `cmap` として判定する。
- 順が未導出の辞書形だけ順を導出して確かめる（`cmap`
  実体化済みのためバイト保持の対象外。導出が起きた場合は
  順そのものも再判定する）。lazy 生 `cmap` は順を導出
  せず `numGlyphs` で判定し、`post`・`cmap` を実体化
  しない。
- 既存受理として維持した形: gid=0・`.notdef` 対応、空の
  `cmap`・空辞書、重複した記録・同一形式の辞書共有、
  形式6の末尾余分バイト、`cmap` 版数・reserved・
  searchRange 等の参照先と無関係な欄、サロゲート範囲の
  コード。システムの glyf フォント1,844件を走査し、lazy
  検査で `post`・`cmap` の実体化は無く、全件本判定を
  通り誤拒否は無かった。

## 発見（是正前の実測）

- 生形式12で gid=99・3（`numGlyphs=3`）を指すファイルは
  `open_input`・`modify_file`・`modify_source` を素通り
  し、出力で U+0041 が存在しない `glyph00099`・
  `glyph00003` を指した。グループ範囲の末尾だけ範囲外
  （0x41..0x50 → gid 2..17）も同様だった。
- 形式0・2・4（idDelta・glyphIndexArray）・6・13・
  14（non-default UVS）の範囲外 gid も `glyphNNNNN` 名
  として黙って出力された。形式4の最終セグメントが
  0xFFFF でない形・重なるセグメント、形式12の重なる・
  逆転したグループは対応が黙って捨てられ、記録 offset
  範囲外・切断・形式8/10/未知形式は未捕捉例外となった。
- 直接 TTFont の実体化済み辞書で参照先名が無い・空・
  非文字列の形は保存時に未捕捉 `KeyError`、キー形不正
  （文字列・`None`・負・形式容量超過）は未捕捉例外、
  bool/float キーは黙って別コードへ化け、形式12の
  U+110000 キーは不正なコードのまま出力された。
- `cmap.tables`・`tableVersion`・サブテーブル欄の形
  不正、形式とクラスの不一致（形式4クラスを形式6と
  偽る形は化けた出力）、未展開 `data` と辞書の併存、
  `data` 内 gid=99、形式違いの辞書共有（保存時の重複
  排除で後方が消える）も未捕捉例外か黙った消失・化けと
  なった。post 形式3.0・順未導出で欠落名を持つ形も
  未捕捉 `KeyError` だった。

## 是正内容

- `modify/modify_proto.py` に `_check_cmap_references`
  ほか生サブテーブル・辞書・`uvsDict` の判定を新設し、
  `_check_glyph_order` の末尾と早期復帰路（lazy
  未キャッシュ、post 形式3.0一時属性 `None`、形式が
  読めない形）から呼ぶ。既存コード `TH070`（新規診断
  なし）で止める。
- 判定は既存の `_check_glyph_order` 配線により
  `open_input`・`make_plan`・`apply_modify`・
  `plan_bases`（`generate_payload` 経由）・
  `program_from_source` の全入口で、グリフ順を導出する
  段より前に行われる。`make_plan` 後に壊された形や
  `make_plan` を経ない直接 `apply_modify` でも部分変更
  前に止まる。編集は `modify_proto.py` のみで、
  `source.py`・`generate.py` の配線変更は不要だった。
- 未実体化の lazy 入力は `post`・`cmap` を実体化しない
  （生バイト列だけを見る）。

## 生成バイト

- 変化は、`cmap` 参照先欠落・形不正の従来の「存在
  しないグリフへの黙った対応・対応消失・未捕捉例外・
  黙った受理」から `TH070` 拒否への変更のみである
  （正常入力は不変）。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随は無し（関連回帰で旧テストの期待変更は
  不要だった）。

## テスト

- 新規`modify/test_compiler80_k05a.py` 104/104 PASS
  （分母は本スイート104件のみ）。ファイル生形式12の
  gid=3/99・グループ末尾範囲外・形式4 idDelta、他形式
  （0・2・4配列・6・13・14）の範囲外 gid、形式8/10/
  未知形式、最終セグメント・重なり・逆転・コード範囲外、
  記録・長さ・切断7形、直接辞書の参照先6形・キー6形・
  形式12欠落名/範囲外キー、テーブル・サブテーブル形
  13形、未展開 `data` 5形と `DefaultTable` 生形、形式14
  `uvsDict` 不正3形、post形式3.0順未導出の欠落/正常、
  他入口3形、`make_plan` 後破壊と `make_plan` 迂回の
  `apply_modify` `TH070`（テーブル集合不変付き）、既存
  受理の維持（正常・lazy・`modify_source`・gid=0・
  `.notdef`・空 `cmap`/空辞書・重複記録・同一サブ
  テーブル重複・形式6末尾余分・版数1・サロゲート・
  形式14正常・生各形式正常6形）、stub 単体4形、実
  フォント5件の正常・不実体化、分類不変ハッシュ3件を
  含む。
- システムフォント標本: glyf フォント1,844件の走査で
  lazy 検査による `post`・`cmap` 実体化は無く、全件
  本判定を通った（誤拒否なし）。
- 関連回帰59スイートを逐次実行し、全てexit 0
  （分母は各スイート単独、合算しない。受け入れ31件は
  統合側）: compiler78a、77a、76a、75a、74a、73a、
  72、71、70、69、68、67、66、65、64、63、62、59、58、
  57、56、55、54、53、52、51、50、49、48、47、46、45、
  44、43、42、41、40、39、38（いずれも
  `modify/test_compiler*_k05.py`、78〜73は
  `test_compiler*_k05a.py`）、k05_modify_api、
  k05_modify_types、storage_plan、stackpeak、
  test_modify、integration、integration2、
  integration3、gs_errata、compiler2_replace、
  d03_shadow_modify、round5_zero_contour、
  round6_k06、compiler8_cjk_perf、
  compiler9_save_perf、test_compiler4、
  test_compiler5_refs、test_compiler60_beta、
  test_compiler61_license、test_cli。

## 仕様・文書

- 仕様は編集していない（変更履歴追記は統合担当に
  残す。本弾の編集可能ファイル外）。変更履歴には、
  `TH070` の境界へ「`cmap` の参照先 gid が範囲外の形、
  参照先名がグリフ順に無い形、参照先を特定する構造が
  読めない形（形式8/10/未知形式を含む）」を含める旨を
  統合担当が書くこと。
- `STATUS.md`・`README.md`・
  `modify/modify-profile.md`・ZIP再梱包・push・
  統合報告は統合担当に残す（本弾では触れていない）。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler80_k05a.py`（新規）
- `reports/compiler80-residual-a.md`（本報告）

## 残FAIL

- `loca` の値自体（単調性・`glyf` 範囲・末尾整合。
  直接 `loca.locations` 逆転・範囲外・文字列値は未捕捉
  例外、生 `loca` の末尾切断・中間ずれも未捕捉例外）、
  実体化済み `post` での `numGlyphs` 欄不整合（欄を
  保持しないため証明不能。生バイト列が読める形は
  compiler75で判定）、`glyf` テーブル側 `glyphOrder`
  属性の陳腐化、lazy 入力へ手で置いたキャッシュの長い
  名の `mapping` 判定、グリフ順が読めない形での
  metrics 欠落・値不正、生バイト列が読めない形の
  `hhea`／`vhea` 宣言・長さ、必須テーブルが存在するが
  内容が構造不正な形の全般検証（個別是正済みの範囲を
  除く）。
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

- 必須テーブルの内容の構造検証全般（`loca` の値自体
  等）を入口へ持ち込む判断が出た場合（現行は有無＋
  個別是正済み範囲）。
- 形式8・10 の `cmap` を fontTools 側の対応または
  自前変換で受理する判断が出た場合（現行は再コンパイル
  できず参照先を証明できないため拒否）。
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
