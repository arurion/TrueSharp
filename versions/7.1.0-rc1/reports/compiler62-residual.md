# コンパイラ第六十弾 系統A 報告（2026-12-22）

K05残FAIL縮小。残FAIL「証明できない `hmtx`
（`numberOfHMetrics` が0／グリフ数超過等）の実態」を是正した。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知残FAILは
未解消（FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
と beta1 成果物ZIP SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
の不変を照合した（beta1 ZIPは上書きしていない）。
`ga-lean/`と生成表には触れていない（仕様編集に伴い生成表は
staleで、再生成・syncは統合側）。ZIP再梱包・push・STATUS・
統合報告は統合担当に残す。注釈なし素通りは意図的維持のまま、
serif系TH067緩和はユーザー裁定が必要なため触れていない。

## 選定理由

- compiler59残FAIL候補のうち、実測で再現できる安全側でない
  既存受理であり、compiler57（head/hhea宣言修復）の直接の
  続きである。compiler57は `numberOfHMetrics` 不正を
  「証明できない hmtx」として数えず残していたが、宣言自体が
  構造不正な形は、hhea 4欄以前に metrics そのものが読めない
  出力を黙って生成する点で一段重い。
- 修復の根拠が一意である。メトリクステーブルの生長が
  `4*cand + 2*(numGlyphs-cand)` の形では生長と整合する宣言は
  `cand` のみであり、実フォントの生長はこの厳密長に一致する
  （システムフォント1,845件で生長=厳密長が全件、宣言不正・
  過長・切断は0件）。入口状態・測定条件の仮定を増やさず、
  正常入力の生成バイト不変を保てる。

## 発見（是正前の実測）

- `numberOfHMetrics=0`／`99`（グリフ数3）／`3`（hmtx生長
  10Bで不足）の入力は整列のみで受理・生成され、出力の
  `numberOfHMetrics` も破損したままだった。出力 `hmtx` を
  fontTools で読むと `IndexError`（0の場合）／
  `TTLibError: not enough 'hmtx' table data`（99・3の場合）
  となり、metrics の読めないフォントが出力されていた。
  hhea 4欄も破損宣言のまま保持されていた（compiler57の
  修復は証明できない hmtx を数えていなかった）。
- metrics 明示時はもっと悪く、直接Payload metrics
  （`numberOfHMetrics=0`）は未捕捉 `IndexError`、ソース
  metrics 指定（`numberOfHMetrics=99`）は未捕捉 `TTLibError`
  で落ちていた。診断コードの付かないクラッシュである。
- `vhea.numberOfVMetrics=0`／`vmtx` も同形で、出力
  `vmtx` が読めないまま受理されていた。

## 是正内容

- `modify/modify_proto.py`に `_repair_metrics_count` を追加し、
  `open_input`（ソース metrics 読取り・Payload metrics の
  テーブル実体化より前）と `apply_modify` 冒頭（open_input を
  経ない直接 TTFont。冪等）の両方で呼ぶ。
- `hhea`/`hmtx` と `vhea`/`vmtx` の両組について、宣言が
  構造的に有効（`1<=宣言<=numGlyphs` かつ生長が宣言の要求長
  以上。末尾余分バイトは保持）なら何もしない（hhea/hmtx も
  実体化しない）。宣言が不正で生長が厳密長
  `4*cand + 2*(numGlyphs-cand)`（`1<=cand<=numGlyphs`）の
  形では宣言を `cand` へ修復する。宣言が不正で生長から
  一意に定まらない形（切断・奇数長・過長）は構造として
  読めない入力として `TH070` で止める（仕様5.7.1節の
  loca 切断・glyf 切断と同扱い。新規診断コードなし）。
- 修復後は compiler57 の hhea 4欄修復も実態で効くようになる
  （破損 hhea 4欄＋`numberOfHMetrics=0` の入力が両方実態へ
  修復されることをテストで固定）。
- メトリクスが実体化済みの形は保存時の再コンパイルが宣言を
  再計算するため触れない。片方だけのテーブル（`vhea` のみ
  等）と、宣言欄自体が読めない切断 `hhea`/`vhea` は数えず
  残FAILとする。
- 正常不変の実測: システムフォント1,845件で生長=厳密長・
  宣言有効が全件。DejaVuSans・DejaVuSansMono・
  NotoSans-BoldItalic・Sazanami は修復0件で
  hhea/hmtx 未実体化のままであることをテストで固定した。

## 生成バイト

- 変化は、構造不正宣言の修復（とそれに伴う hhea 4欄修復・
  チェックサム）に限定される。宣言が構造的に有効な正常入力
  は不変である。生長から一意に定まらない不正形は従来の
  「黙って壊れた出力／未捕捉クラッシュ」から `TH070` 拒否へ
  変わる（受理範囲の縮小はこの構造として読めない形のみ）。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随は1形のみ（計上強化方向）:
  `test_compiler57_k05.py` の `numberOfHMetrics=0/99` が
  「hhea保持」から「宣言修復・hhea/head修復」へ変わった。
  理由コメント付き。

## テスト

- 新規`modify/test_compiler62_k05.py` 31/31 PASS
  （分母は本スイート31件のみ）。`numberOfHMetrics=0/99/3`
  の修復・metrics読可・hhea実態、破損hhea4欄との同時修復、
  replace系、直接Payload／ソース metrics 明示（是正前は
  未捕捉クラッシュ）、`numberOfVMetrics=0/99`、正常不変、
  切断hmtxの `TH070`、stub単体（cand下限1・上限numGlyphs、
  有効宣言の厳密長／末尾余分／生長余りの保持、奇数長・
  過長・切断・候補なしの `TH070`、実体化済みmetrics・
  片方テーブル・切断hheaの保持、h/v両方修復）、実フォント
  4件の修復0件・未実体化、分類不変ハッシュ3件を含む。
- 関連回帰44スイートを逐次実行し全てexit 0（分母は各
  スイート単独、合算しない。受け入れ31件は統合側）:
  compiler62 31/31、59 38/38、58 37/37、57 30/30、
  56 26/26、55 52/52、54 64/64、53 61/61、52 58/58、
  51 50/50、50 25/25、49 26/26、48 19/19、47 18/18、
  46 30/30、45 45/45、44 54/54、43 52/52、42 69/69、
  41 53/53、40 67/67、39 33/33、38 46/46、
  k05_modify_api 110/110、k05_modify_types 49/49、
  storage_plan 39/39、stackpeak 55/55、test_modify
  （exit 0）、integration3 31/31、gs_errata（fails=0）、
  compiler2_replace（exit 0）、d03_shadow_modify 78/78、
  round5_zero_contour（exit 0）、round6_k06（exit 0）、
  compiler8_cjk_perf 29/29、compiler9_save_perf 34/34、
  kit/patched/test_fullpath3（exit 0、UNINTEGRATEDの
  FAIL表示は維持）、
  kit/patched/test_storage_accounting 24/24、
  kit/patched/test_k05_typecheck（exit 0、UNINTEGRATED
  表示維持）、test_compiler4 35/35、
  test_compiler5_refs 25/25、test_compiler60_beta 43/43、
  test_compiler61_license 23/23、test_cli 60/60。

## 仕様・文書

- 仕様は変更履歴62追記のみ、条項新設なし、MUSTを含む行数
  300不変を実測。編集後仕様SHA-256
  `34e07d1acfae383a366a41830d326dc057ed5330239879bf0d3bca3781c8e03a`。
  系統Bの生成表は旧仕様ハッシュで生成されているため、
  統合時に再生成・syncが必要である（変更履歴追記のみの
  ため条項・候補集合の変化は想定しないが、統合時に
  要確認）。CVT規範の本文明記は生成表再生成と一体で
  判断する課題として残置した。
- `modify/modify-profile.md`のcompiler59文の後に
  compiler62追随文を追加した。
- `STATUS.md`・ZIP再梱包・push・統合報告は統合担当に
  残す（本弾では触れていない）。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler62_k05.py`（新規）
- `modify/test_compiler57_k05.py`（旧期待追随1形、理由
  コメント付き）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴62）
- `modify/modify-profile.md`（追随）
- `reports/compiler62-residual.md`（本報告）

## 残FAIL

- 片方だけのメトリクステーブル（`vhea` のみ・`vmtx` のみ等）、
  宣言欄自体が読めない切断 `hhea`/`vhea`、実体化済み
  metrics 辞書のグリフ欠落、宣言が有効だが生長に末尾余分
  バイトがある形の余分バイト自体（保持。解釈は宣言どおり）。
- 先行点の無いアンカー・範囲外点番号（ファントム点含む）・
  循環・欠落コンポーネント・var複合・切断グリフヘッダ・
  非整数座標の実態、平坦化点数上限（262,144点）超過、
  タイト実態のint16超過分、差1未満の内向き丸め（正常
  範囲として意図的に維持）、ソース経路metricsのrsb幅
  計算が修復前ヘッダを使う点、bbox属性の無い展開済み
  グリフ、`minRightSideBearing`／`xMaxExtent` 実態の
  int16超過分、`hhea.ascender`／`descender`・`OS/2`
  メトリクス系（設計値のため対象外）、循環・欠落・切断・
  var複合の平坦化（輪郭・点数系maxp）、実態が65,535を
  超える形の頭打ち分。
- 後方ジャンプ（ループ出口・2周目で変わる状態）越しの
  保持添字・点番号・FDEF ID、非単点・動的・範囲外
  オフセットのジャンプ、命令境界でない着地、構造
  （FDEF/IDEF/IF対応）を跨ぐ着地、呼出・再定義opcode越しの
  状態、入口・他コンポーネントから持ち越される
  ZP/RP/loop/丸め状態下の保持Zone 0参照、未知loopの最初の
  点群、動的IDEF以後の復号、IDEF再定義opcodeの使用箇所の
  復号、直接PayloadのZone 0参照／Storage／CVT添字
  （呼出側申告の範囲）。
- 上界の証明できない動的・負・65,535以上の保持点番号／
  Storage／CVT添字、`ROUND`／`NROUND`自体由来の
  添字・点番号、深さ不一致合流・片枝のみの深さ変化
  （条件が証明できない場合）で証明が切れる形。
- 非単点・動的・範囲外・呼出越し・再定義opcode越しの保持
  FDEF ID（新規関数が無い場合のその宣言不足、
  `keep-append`で新規関数を足す場合の保持`fpgm`証明不能
  FDEFはTH073）、警告付き保持命令列と関数本体ピーク＋
  呼出深度合成の保持スタックピーク、直接Program APIの
  raw CVT参照、CVTパディング＋TH105規範の本文明記
  （変更履歴45が唯一の記述）。
- 負の定数CVT添字と上界の証明できない動的CVT添字
  （生成側）、`MPS`／`GETINFO`／`GC`／`MD`／`RS`／
  `RCVT`由来と`MPPEM`そのもの（上界なし）の区間証明
  できない動的点番号、暗黙極値の大きさに依存する端、
  巻き戻り・中間積溢れを排除できない`ADD`／`SUB`／
  `MUL`、被除数が未証明な`DIV`・符号未証明の除数、
  証明できないRP間接参照のZone 0計上、上界が65,534を
  超える形の頭打ち分。
- 入口に依存する単独raw、入口未証明経路（保持prep上の
  glyph等）の単独ブロック、ws_guard / analyze_raw_accessの
  入口loop=1・入口深度前提、generate型由来解析の入口
  loop未証明形、単点クランプの無いSROUND下/同点ODD・
  EVEN（個数）、ROUND/NROUND由来個数、非exact MUL/DIVの
  正確値、CEILING溢れ域の値、証明不能推移呼出may合流、
  到達不能入れ子ブロック入口証明、tz_*最終値、注釈なし
  素通り（後方互換のため意図的維持、strict_typesあり）、
  型証明不能WS[]、保持上限超過。stackpeakは上位4要素の
  区間とwidening閾値の範囲での推定であり、丸めモードは
  追跡しない。maxZonesが要求0でも2（Standalone）と
  maxFunctionDefs下限80の安全側過剰は残る。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・完了宣言なし。
  rc64凍結版は不変。

## 疑い直す条件

- 構造不正宣言の修復ではなく破損入力として一律診断する
  裁定が出た場合（現行は生長から一意に定まる形だけ修復し、
  定まらない形は TH070 とする）。
- 生長が厳密長でなくても宣言を推定する判断が出た場合
  （現行は一意に定まる厳密長のみ修復し、過長・切断は
  TH070。末尾パディングを持つ実書体が見つかれば再検討）。
- 片方だけのメトリクステーブルや切断 `hhea`/`vhea` を
  診断対象へ広げる判断が出た場合（現行は残FAILとして保持）。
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
