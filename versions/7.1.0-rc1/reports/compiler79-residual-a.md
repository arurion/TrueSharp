# コンパイラ第七十九弾 系統A 報告（2026-12-23）

残FAIL縮小。compiler78統合報告の残FAIL候補
（`cmap` の参照先欠落、`loca` の値自体の不正、実体化
済み `post` での `numGlyphs` 欄不整合、逆引き
キャッシュの陳腐化）から、modify/modify_proto.py 系の
1クラスとして「逆引きキャッシュ
（`_reverseGlyphOrderDict`）の陳腐化」を選び、実測して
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

- 候補のうち、実体化済み `post` の `numGlyphs` 欄は
  欄自体を保持しないため証明不能で対象外。`cmap`
  参照先欠落（生形式12の gid 範囲外が `glyph00099`
  名として黙って出力される形、直接 TTFont の欠落名が
  保存時未捕捉 `KeyError` となる形）と `loca` の値
  自体（直接 `loca.locations` 逆転・範囲外が未捕捉
  `TTLibError`、生 `loca` の末尾切断・中間ずれが
  未捕捉例外となる形）も実測で安全側でない受理を
  確認したが、生 `cmap` 全形式の走査や `glyf` 実態
  との照合は範囲が広く、今回は境界が一意に定まる
  逆引きキャッシュを選んだ（両者は残FAILに残す）。
- 逆引きキャッシュは `glyphOrder` から一意に定まる
  派生値であり、正規の構築（`getReverseGlyphMap`）と
  `setGlyphOrder`（キャッシュ削除）では常に完全一致
  か不在である。不一致のとき、名前で引くテーブル
  （実体化済み `cmap` 等）と gid で保持される対応の
  どちらが正かは定まらないため、再構築で修復せず
  拒否する境界とした（compiler78の重複・空名と同じ
  扱い）。順が未導出の形（lazy 未キャッシュ、post
  形式3.0一時属性 `None`）にキャッシュだけがある形
  も、正規の構築では順のキャッシュが先に立つため
  生じ得ず、実体化して確かめる代わりに証明不能として
  拒否する（lazy 入力のバイト保持を壊さない）。
- システムの glyf フォント1,844件を走査し、lazy
  検査で `post`・`cmap` の実体化は無く、導出後の
  逆引きは全件完全一致で誤拒否は無かった。

## 発見（是正前の実測）

- 直接 TTFont で `cmap` を実体化し逆引きを構築した
  うえで `font.glyphOrder` を代入・その場書換えで
  H/A 入れ替えると、`make_plan`・`apply_modify`・
  保存を素通りし、再読込で U+0041/U+0048 の指す
  グリフが黙って入れ替わった（壊れた出力の黙った
  生成）。改名形（H→X）も gid 対応のまま名前だけ
  化けて出力された。
- 手で置いた逆引きの値入替も同じ入れ替わりとなり、
  float・文字列値と辞書でない形（`None`・list）は
  保存時に未捕捉 `TypeError`、欠落・空・余分・
  bool 値は黙って受理された。
- `post` 一時属性と食い違う逆引き、post 形式3.0
  一時属性 `None` や lazy 未キャッシュへ手で置いた
  逆引き（正しい対応の形を含む）は、順が未導出の
  ため対応を証明できないまま受理された（`cmap`
  未実体化の形では生バイト保持で出力は壊れなかった
  が、実体化の有無で結果が変わる形だった）。
- 既存受理として維持した形: 逆引き完全一致、
  `setGlyphOrder` 入替（キャッシュ削除）、キャッシュ
  不在、tuple の順と完全一致する逆引き、`post`
  一時属性と一致する逆引き、辞書派生形、lazy 正常
  入力はいずれも従来どおり受理・保持されていた。

## 是正内容

- `modify/modify_proto.py` に
  `_check_reverse_glyph_order` を新設し、
  `_check_glyph_order` の末尾と早期復帰路（lazy
  未キャッシュ、post 形式3.0一時属性 `None`、形式が
  読めない形）から呼ぶ。既存コード `TH070`（新規
  診断なし）で止める。判定は、逆引きキャッシュが
  存在する場合はグリフ順（キャッシュ済み
  `font.glyphOrder`、または font 未キャッシュ時の
  `post.glyphOrder` 一時属性）と件数・全対応が完全
  一致する辞書（値は bool でない整数）であること、
  順が未導出なら証明不能として拒否することである。
- 判定は既存の `_check_glyph_order` 配線により
  `open_input`・`make_plan`・`apply_modify`・
  `plan_bases`（`generate_payload` 経由）・
  `program_from_source` の全入口で、グリフ順を導出
  する段より前に行われる。`make_plan` 後に壊された
  形や `make_plan` を経ない直接 `apply_modify` でも
  部分変更前に止まる。編集は `modify_proto.py` のみ
  で、`source.py`・`generate.py` の配線変更は不要
  だった。
- 未実体化の lazy 入力は `post`・`cmap` を実体化
  しない（キャッシュ不在なら即復帰）。

## 生成バイト

- 変化は、逆引き陳腐化・形不正・証明不能形の従来の
  「cmap の黙った入れ替わり・改名・未捕捉例外・
  黙った受理」から `TH070` 拒否への変更のみである
  （正常入力は不変）。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随は無し（関連回帰で旧テストの期待変更は
  不要だった）。

## テスト

- 新規`modify/test_compiler79_k05a.py` 51/51 PASS
  （分母は本スイート51件のみ）。代入・その場書換え
  の入替・改名4形、手置き逆引き12形（値入替・
  欠落・空・余分・同件数別キー・bool/float/文字列/
  負値・`None`/list/文字列）、順未導出形4形
  （post一時属性不一致・形式3.0 `None`・lazy手置き
  陳腐化/正対応、実体化なし確認付き）、他入口3形、
  `make_plan` 後破壊と `make_plan` 迂回の
  `apply_modify` `TH070`（テーブル集合不変付き）、
  既存受理の維持（完全一致・tuple順・
  `setGlyphOrder`入替・post一時属性一致・辞書派生
  形・lazy・正常入力 `modify_source`）、stub 単体
  5形、実フォント5件の正常・不実体化、分類不変
  ハッシュ3件を含む。
- システムフォント標本: glyf フォント1,844件の走査
  で lazy 検査による `post`・`cmap` 実体化は無く、
  導出後の逆引きは全件完全一致だった（誤拒否なし）。
- 関連回帰59スイートを逐次実行し、全てexit 0
  （分母は各スイート単独、合算しない。受け入れ
  31件は統合側）: compiler78a、77a、76a、75a、
  74a、73a、72、71、70、69、68、67、66、65、64、
  63、62、59、58、57、56、55、54、53、52、51、50、
  49、48、47、46、45、44、43、42、41、40、39、38
  （いずれも `modify/test_compiler*_k05.py`、78〜73は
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
  `TH070` の境界へ「逆引きキャッシュ
  `_reverseGlyphOrderDict` がグリフ順と完全一致
  しない形、順未導出で証明できない形」を含める旨を
  統合担当が書くこと。
- `STATUS.md`・`README.md`・
  `modify/modify-profile.md`・ZIP再梱包・push・
  統合報告は統合担当に残す（本弾では触れていない）。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler79_k05a.py`（新規）
- `reports/compiler79-residual-a.md`（本報告）

## 残FAIL

- `cmap` の参照先欠落（生形式12の gid 範囲外が
  `glyph00099` 名として黙って出力、直接 TTFont の
  欠落名・非文字列値・不正キーが保存時未捕捉例外）、
  `loca` の値自体（単調性・`glyf` 範囲・末尾整合。
  直接 `loca.locations` 逆転・範囲外・文字列値は
  未捕捉例外、生 `loca` の末尾切断・中間ずれも
  未捕捉例外）、実体化済み `post` での `numGlyphs`
  欄不整合（欄を保持しないため証明不能。生バイト列
  が読める形は compiler75で判定）、`glyf` テーブル
  側 `glyphOrder` 属性の陳腐化、lazy 入力へ手で
  置いたキャッシュの長い名の `mapping` 判定、
  グリフ順が読めない形での metrics 欠落・値不正、
  生バイト列が読めない形の `hhea`／`vhea` 宣言・
  長さ、必須テーブルが存在するが内容が構造不正な形
  の全般検証（個別是正済みの範囲を除く）。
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

- 必須テーブルの内容の構造検証全般（`cmap` の参照
  先、`loca` の値自体等）を入口へ持ち込む判断が
  出た場合（現行は有無＋個別是正済み範囲）。
- 逆引きキャッシュの陳腐化を再構築で修復して継続
  する境界へ変える判断が出た場合（現行は名前引きと
  gid 対応のどちらが正か定まらず拒否する。正規の
  変更手段は `setGlyphOrder`）。
- 順未導出形の手置き逆引きを、実体化して照合する
  境界へ変える判断が出た場合（現行は lazy バイト
  保持を優先し証明不能として拒否）。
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
