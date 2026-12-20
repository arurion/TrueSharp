# コンパイラ第四十三弾 系統A 報告（2026-12-20）

K05残FAIL縮小。残FAIL候補「stackpeak / ws_guard /
generate 補助解析が区間を持たない保守性」を
選定し、補助解析へ証明区間追跡を配線した。
調査で保守性どころか安全側でない既存受理が
見つかったため、その是正を含む。GA・凍結・
完了宣言ではない。UNINTEGRATED 3件ほか既知
残FAILは未解消（FAIL表示を維持）。rc64凍結ZIP
SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を着手時・完了時に照合した。`ga-lean/`
には触れていない（仕様編集に伴い生成表は
stale で、再生成・sync は統合側）。ZIP・push・
統合回帰・STATUS/README/朝統合報告の更新は
統合側に残す。

## 選定理由と調査範囲

- 残FAIL候補のうち、SROUND 下/同点 ODD・EVEN と
  ROUND/NROUND 個数はエンジン補償量・丸め値が
  文面で一意化されておらず閉じない。注釈なし
  素通りは後方互換のため意図的維持、serif
  TH067 緩和はユーザー裁定必須で触れない。
- 区間[1,2]添字の CINDEX/MINDEX 受理は、仕様
  E09（5.1節）が非定数添字を効果不定として
  TH115 と明記するため閉じない（単点区間は
  正確値として既に解決済み）。IF 条件確定時の
  死枝剪定は、仕様5.2節4項が両枝走査・
  AsmZone0 両枝最大を規定するため asm 解析では
  行わない（既存バイトコードの上限推定である
  stackpeak では実施）。maxZones 要求0でも2は、
  全フォントの生成バイトが変わる割に価値が
  小さく、安全側過剰として従来裁定を維持する。
  MPS/GETINFO/GPV/GFV 等への測定値下界追加は
  文面に明記がなく、入口・測定値の仮定を
  増やさない原則に反するため行わない
  （MPPEM>=0 は7.3.4節1項明記で既存）。
- 補助解析（ws_guard / storage_plan の
  analyze_raw_access / generate の型由来解析 /
  stackpeak / source の TH116 事前検査）を
  点検したところ、区間を持たない保守性に加え、
  旧式畳み込みによる安全側でない既存受理が
  見つかった。

## 発見（是正前の実測）

- `kit/patched/ws_guard.py` の `_fold` が
  compiler30/31 の exact 畳み込み統一から漏れた
  唯一の複写だった。非 exact MUL/DIV を切り捨て
  畳み込みし、ADD/SUB/NEG/ABS は int32 wrap
  なし。実測では `MUL(12,12)`（F26Dot6 で
  2.25、VM 丸めで 2 か 3）をスロットとする
  WS[] が「既知スロット 2」と誤認され、E03
  ガードなしで受理・生成されていた
  （Standalone glyph asm で codes=[]、生成
  glyph バイト列に `b10c0c63 b063 42` の素
  WS[] が残存し、asm_peak=7 でガードピークは
  算入済みなのにガード実物なし）。DIV 非 exact
  も同様に無ガードだった。
- `modify/source.py` の `_asm_static_th116` にも
  同じ旧式畳み込み（MUL `>>6`、DIV 切り捨て、
  wrap なし）が残存し、Modify 経路の TH116
  優先判定の誤判定要因だった（例: `MUL(12,12)`
  スロットは区間[2,3]で、BaseStorage=3 なら
  実際は 3 で既存範囲外なのに切り捨て 2 で
  TH116 と誤判定し得る。DejaVu 実測では両値とも
  既存範囲内なので TH116 自体は偶然正しかった）。
- ws_guard / `storage_plan.analyze_raw_access`
  は区間を持たず、単点個数
  （`MAX(MIN(MPPEM,2),2)` の SLOOP 等）で追跡が
  切れ、分類側（fullpath）が既知と判定した
  定数スロットをガード側が動的としてガードして
  いた（ガードピーク算入と実物の不一致）。
  逆に動的個数消費後は「長さ保持・値不明」
  追跡のため、後続 CINDEX/DEPTH が消費済み
  要素を複製・計測し得た。MINDEX 動的時の
  深度追跡ずれ（実際は net-1）もあった。
- `modify/generate.py` の `_raw_may_write` は
  loop 個数依存命令で型由来追跡が切れていた。
- `modify/stackpeak.py` は区間を持たず、単点
  個数 SLOOP で出口深度上限が過剰（実測: 単点2
  SLOOP 均衡形で exit_depth=(None,2)、真値は0）、
  単点デルタ件数でも同様、単点ジャンプ
  オフセットは `unknown_jump_offset` 警告＋
  unbounded、単点 fid の CALL は未知呼出扱い
  だった。これは Modify Keep+Append の既存部
  出口残余合成（`modify_proto.existing_exit_residual`、
  警告なし・exit_depth 上限が確定する場合のみ
  合成）の精度に直結する。

## 是正内容

- `kit/patched/ws_guard.py`: 区間規則複写
  （`_interval_fixed` / `_round_value` /
  `_ROUND_MODES` / `_wrap32`）を追加し、`_fold`
  を exact 化（MUL/DIV は数学的 exact かつ
  中間積 int32 内のみ、ODD/EVEN は列内 setter
  で証明できた平坦モード下の非同点のみ、
  CEILING 溢れ域は畳まない、ADD/SUB/NEG/ABS は
  wrap32、ROUND/NROUND は畳まない）。
  `rewrite_raw` は定数スタックと平行に証明区間
  スタック・丸めモード・loop_const・
  depth_unknown を追跡し、単点区間の loop/デルタ
  個数・CINDEX/MINDEX 添字を解決する。スロット
  自体は定数スタックでのみ既知とし、区間単点
  スロット（クランプ単点）は compiler42 裁定
  どおり動的のままガードする。個数未知の
  消費者は追跡スタックごと捨てて depth_unknown
  化し、後続 CINDEX/DEPTH の誤複製・誤計測を
  防ぐ。IF/ELSE/EIF 合流は定数一致・区間 hull・
  loop/丸め一致時のみ保持。MPPEM 区間[0,未証明]。
  入口 loop=1・入口深度の前提は従来どおり。
- `modify/storage_plan.py` の
  `analyze_raw_access`: ws_guard と対になるよう
  既存の `_ml_interval_fixed` / `_ml_fold_fixed`
  で区間スタック・丸めモード・loop_const・
  depth_unknown を追跡。単点個数・添字解決、
  スロットは定数スタックのみで確定、個数未知
  消費者は追跡破棄、CALL/JMPR 後は
  depth_unknown。入口前提は従来どおり。
- `modify/generate.py` の `_raw_may_write`:
  抽象値へ証明区間を追加し、単点 loop/デルタ
  個数・単点添字を解決して型由来追跡を続ける。
  入口 loop は未証明のため未知から始め、列内
  SLOOP の単点証明でのみ解決する（入口依存形は
  従来どおり追跡不能）。MPPEM 区間[0,未証明]、
  ODD/EVEN は証明済み平坦モード下の非同点のみ
  畳み込む。
- `modify/source.py` の `_asm_static_th116`:
  畳み込みを exact のみへ統一し区間スタックを
  併走。定数スロット禁止に加え、非単点区間の
  全値が予約/既存範囲にある場合（区間上端が
  0 以下または BaseStorage 未満）は TH116 優先
  とする。区間単点スロットは compiler42 裁定
  どおり TH116 化しない（回帰で検出し是正済み）。
- `modify/stackpeak.py`: 区間規則複写を追加し、
  状態へ上位4要素の証明区間を持たせた。IF/JROT/
  JROF 条件の区間剪定、単点ジャンプオフセット
  解決、SLOOP 有界区間→loop 区間、DELTAP/C
  有界区間→pop 区間[2lo+1,2hi+1]、DUP/SWAP/
  ROLL 区間伝播、CINDEX/MINDEX 単点添字、
  DEPTH 区間、CALL/LOOPCALL 単点 fid・単点
  count 解決、二項/単項演算の区間伝播（丸め
  モード未追跡のため ODD/EVEN は(0,1)、
  ROUND/NROUND 未証明）、MPPEM 区間[0,未証明]。
  ABS 畳み込みは wrap32 へ統一。後方ジャンプ
  増分ループで区間端が際限なく広がる場合は
  widening（既定32回超で未証明へ倒す）で停止
  する（増分ループ実測0.003秒で unbounded）。
- 区間規則の複写は fullpath / tsc /
  storage_plan / ws_guard / stackpeak の5複写
  となり、ランダム区間2,000件×10演算で一致を
  照合し不一致0。

## 生成バイト

- 変化は次の限定範囲のみ: 非 exact MUL/DIV
  スロット WS[]/RS[] へのガード挿入（ピークは
  従来から算入済みで、実物が入るようになった）、
  単点個数・単点添字で既知化するスロットの
  ガード除去（分類も既知化するため TH116/許可
  と一致）、stackpeak 推定値の低下による
  maxStackElements 合成値の変化（例: ODD 由来
  個数区間[1,2]の SHP pop 区間解決で payload
  max_stack が下がる形）。
- 分類不変形は compiler40/41 のピンでハッシュ
  一致: Standalone 単独SHP1 `a3b67c187929913b`、
  Alignのみ `9d2643200f39f2b7`、ZP=1 の GC
  `51dd492be1a4b661`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随: 2スイート5件、いずれも理由
  コメント付きで期待緩和なし。compiler31 の
  ODD均衡 payload ハッシュ1件と compiler32 の
  ODD 形 payload ハッシュ4件は、stackpeak の
  区間追跡でピーク推定が下がり max_stack 合成値
  が下がったことによる変化（raw バイト列と
  分類は不変）。

## テスト

- 新規 `modify/test_compiler45_k05.py` 45/45 PASS
  （分母は本スイート45件のみ）。fold exact化6件・
  access/guard 一致12形・Standalone 生成3形・
  stackpeak 11形・source 事前検査5形・generate
  型由来3形・区間規則5複写一致1件・分類不変
  ハッシュ4件を含む。残FAIL形（MPPEM スロット、
  SROUND 下 ODD、ROUND、動的個数、入口 loop
  未証明）もテストで固定した。
- 関連回帰を逐次実行し全て exit 0（分母は各
  スイート単独、合算しない）: compiler45
  45/45、44 54/54、43 52/52、42 69/69、
  41 53/53、40 67/67、39 33/33、38 46/46、
  37 56/56、36 44/44、35 52/52、34 44/44、
  33 56/56、32 56/56、31 65/65、30 52/52、
  29 60/60、28 42/42、27 23/23、26 26/26、
  25 30/30、23 33/33、22 30/30、21 34/34、
  20 35/35、18 41/41、17 32/32、
  k05_modify_api 110/110、k05_modify_types
  49/49、k06_when_modify 33/33、k06_modify
  56/56、integration3 31/31、d03_shadow_modify
  78/78、storage_plan 39/39、
  compiler8_unintegrated 31/31、round11・
  round12・integration・integration2・
  integration4・integration5・
  round4_glyph_instr_splice・test_modify・
  test_stackpeak・round8_fullpath_modify_entry・
  gs_errata（fails=0）は exit 0、kit/patched 内の
  phase_test・test_k06_when・test_k06_stab・
  test_k05_typecheck・test_unintegrated・
  test_e03_guard も exit 0（UNINTEGRATED 3件の
  FAIL 表示は維持）。
  受け入れは PASS 31 / FAIL 0 / 全31件（分母は
  31件のみ、他スイートと合算しない。
  kit/results は更新済み）。

## 仕様・文書

- 仕様は変更履歴44追記のみ、条項新設なし、
  MUST行300・出現423不変を実測。編集後仕様
  SHA-256
  `aeba778eada63e899a1f2756e08fed874a2f36330aa87fa1f166de1dcbfa7b16`。
  系統Bの生成表は旧仕様ハッシュで生成されて
  いるため、統合時に再生成・sync が必要である
  （変更履歴追記のみのため条項・候補集合の
  変化は想定しないが、統合時に要確認）。
- `modify/modify-profile.md` の compiler44 文の
  後に compiler45 追随文を追加。

## 変更ファイル

- `kit/patched/ws_guard.py`
- `modify/storage_plan.py`
- `modify/generate.py`
- `modify/source.py`
- `modify/stackpeak.py`
- `modify/test_compiler45_k05.py`（新規）
- `modify/test_compiler31_k05.py`（旧期待追随、
  理由コメント付き）
- `modify/test_compiler32_k05.py`（旧期待追随、
  理由コメント付き）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴44）
- `modify/modify-profile.md`（追随文）
- `reports/compiler45-residual.md`（本報告）
- `kit/results/acceptance.{json,md}`（受け入れ実行で更新）

## STATUS/README 追随文案（統合側用）

- STATUS 第四十三弾・系統A: 「K05残FAIL縮小
  （補助解析への区間追跡配線。ws_guard の旧式
  切り捨て畳み込みで非 exact MUL/DIV スロット
  WS[] が無ガード受理されていた安全側でない
  既存受理を是正し、ws_guard/analyze_raw_access/
  generate 型由来/stackpeak/source 事前検査へ
  証明区間を持たせて単点個数・単点添字・単点
  オフセット/fid を解決。区間単点スロットは
  compiler42 裁定どおり動的・ガード維持、入口
  依存 raw は残FAILのまま。45/45、旧期待追随
  5件は max_stack 合成値低下によるもの、
  分類不変形ハッシュ一致）」
- README 残FAIL一覧への追記は不要（型検査の
  素通り項の範囲は不変）。

## 残FAIL

- `MPS`／`GETINFO`／`GC`／`MD`／`RS`／`RCVT`
  由来と `MPPEM` そのもの（上界なし）の
  区間証明できない動的点番号、暗黙極値の
  大きさに依存する端（`MIN(MPPEM, 1) * MPPEM`
  の上界等）、巻き戻り・中間積溢れを排除
  できない `ADD`／`SUB`／`MUL`、被除数が
  未証明な `DIV`・符号未証明の除数、証明
  できない RP 間接参照（glyph 入口 RP、glyph の
  片枝のみ SRP 合流等）の Zone 0 計上、上界が
  65,534 を超える形の頭打ち分。
- 入口に依存する単独 raw、入口未証明経路
  （保持 prep 上の glyph 等）の単独ブロック、
  ws_guard / analyze_raw_access の入口 loop=1・
  入口深度前提、generate 型由来解析の入口 loop
  未証明形、単点クランプの無い SROUND 下/同点
  ODD・EVEN（個数）、ROUND/NROUND 由来個数、
  非 exact MUL/DIV の正確値、CEILING 溢れ域
  の値、証明不能推移呼出 may 合流、到達不能
  入れ子ブロック入口証明、tz_*最終値、注釈
  なし素通り（後方互換のため意図的維持、
  strict_types あり）、型証明不能 WS[]、
  保持上限超過。stackpeak は上位4要素の区間と
  widening 閾値の範囲での推定であり、丸め
  モードは追跡しない。maxZones が要求0でも2で
  ある点は仕様式に対する安全側過剰として残る。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・
  完了宣言なし。rc64凍結版は不変。

## 疑い直す条件

- MUL/DIV 丸めが文面で一意化され、非 exact
  結果も畳み込めるようになった場合。
- 区間単点スロットの分類裁定（compiler42:
  動的のままガード）が変わり、既知スロット
  として TH116/無ガードへ寄せる裁定が出た場合。
- 入口 loop・入口深度が文脈ごとに証明できる
  ようになり、入口依存 raw の前提を外せる場合。
- stackpeak の区間 widening 閾値や上位4要素
  制限が実フォントで精度不足と実測された場合。
- super-rounding の丸め値・エンジン補償量が
  文面で一意化され、SROUND 下 ODD・
  ROUND/NROUND 個数を直接畳み込める場合。
