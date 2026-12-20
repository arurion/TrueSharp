# コンパイラ第四十弾 系統A 報告（2026-12-20）

K05残FAIL縮小。compiler41 の上界スタックを区間
`[lo, hi]` へ拡張し、両側クランプされた動的値の
Zone 0 計上と、単点へ潰れる区間の正確値による
個数解決を是正した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。`ga-lean/` と生成表には触れて
いない（仕様編集に伴い生成表は stale で、再生成・
sync は統合側）。ZIP・push・統合回帰・STATUS/README/
朝統合報告の更新は統合側に残す。

## 選定理由と調査範囲

- 候補のうち SROUND 下/同点 ODD・EVEN と
  ROUND/NROUND 個数は、super-rounding の
  period/phase/threshold とエンジン補償量が仕様文面で
  一意化されていないため、そのままでは閉じない
  （compiler36 以来の疑い直す条件）。ただし結果を
  単点へクランプした形は、丸め値そのものを知らなく
  ても個数が確定する。同じ単点原理は MUL 0・AND 0・
  OR 1・区間で決まる比較にも効く。
- compiler41 の上界のみでは下界が無いため、
  両側クランプ形の ABS/NEG/ADD/SUB/MUL/DIV の上界が
  証明できず、Zone 0 計上が残っていた。区間化は
  その直接の続きであり、入口状態の仮定を増やさず、
  注釈なし素通り（意図的維持、strict_types あり）と
  serif TH067 には触れない。
- プローブ範囲: 両側クランプの区間伝播（ABS/NEG/
  ADD/SUB/MUL/DIV・IF 合流・FLOOR/CEILING 単点）、
  単点個数（SLOOP/DELTAP/CINDEX/MINDEX・BYTE 経路・
  ROUND/SROUND-ODD クランプ・比較確定）、単点
  SZP/RP/WS スロット、raw 列 MayLeak（tsc /
  storage_plan 複写）、Modify ソース経路、巻き戻り
  方向の区間規則境界。

## 発見（是正前の実測）

- `MAX(MIN(MPPEM, 5), 0)` の ABS、`clamp[0,5] +
  clamp[0,7]`、`clamp[0,5] - clamp[-3,7]`、
  `NEG clamp[-5,0]`、`MUL clamp[0,5]*64`、
  `DIV clamp[0,320]/32` 等を Zone 0 点とする GC は
  いずれも twilight 計上 0 で受理されていた。実行時に
  点 5 等へ着地すると確保されていない Zone 0 点への
  範囲外アクセスになる安全側でない既存受理だった。
- 単点形 `MAX(MIN(MPPEM, 2), 2)` の SLOOP 均衡形、
  MUL 0+1・AND 0+1・OR 1・区間で決まる比較・
  ROUND 結果や SROUND 下 ODD 結果を単点へクランプ
  した個数は一律 TH115（asm）/ MayLeakAsm（raw）で、
  均衡形の誤拒否だった。単点 SZP2=1 は未知ゾーン
  として twilight 6 の過剰計上だった。

## 是正内容

- `kit/patched/fullpath.py`:
  - `_asm_interval` を追加し、asm 抽象解析へ定数・
    上界スタックと平行な下界スタックを入れた。
    導出規則は全入力・符号付き32bit巻き戻り込みで
    成立するものだけに限る: MIN/MAX の片側規則、
    比較・AND/OR/NOT/ODD/EVEN の [0,1] と区間で
    決まる単点、ABS/NEG（-2^31 を含み得る場合は
    証明しない）、ADD/SUB（和/差の全域が int32 内の
    場合と、compiler41 の定数符号片側規則および
    その下界鏡像）、MUL/DIV（両区間と中間積が
    int32 内の場合に、正確な F26Dot6 商範囲の
    floor/ceil で挟むため丸め方式に依存しない）、
    FLOOR/CEILING（単点は正確値、非単点の上界は
    compiler41 のまま）。ROUND/NROUND と測定読み
    （GC/MD/RS/RCVT/GETINFO/MPPEM/MPS）は区間を
    証明しない。IF 合流は lo の最小・hi の最大、
    DUP/SWAP/ROLL/CINDEX/MINDEX は区間を伝播する。
  - 単点区間は正確値として loop/デルタ個数・
    CINDEX/MINDEX 添字・Zone レジスタ・RP 代入・
    Zone 0 点で使う。単点の Zone 0 点が 65,534 を
    超える形は定数点と同じく TH109（上界のみの形の
    65,535 頭打ちは維持）。スタック要素自体は動的
    値のまま残し、WS[]/RS[] スロットは単点でも
    動的スロット分類を維持する（E03 ガードで安全に
    なっている形を TH116 へ再分類しないため。
    compiler41 の「上界はスロットを証明しない」の
    維持であり、Modify では従来どおり TH073）。
- `kit/patched/tsc.py` / `modify/storage_plan.py`:
  同一区間規則を `_interval_fixed` /
  `_ml_interval_fixed` として複写し、raw 列解析へ
  区間スタックを入れた。単点個数・単点添字の raw 列は
  非 MayLeakAsm になり、保護列が外れる。3複写の
  一致はランダム区間 4,000 件で照合した（不一致0）。
  区間規則の健全性は小さい区間のサンプル全数で
  点検した（違反0、MUL/DIV は丸め方式4種込み）。
- 分類変化: 単点個数の均衡形が受理化し、単点 SZP で
  過剰計上が外れ、区間 Zone 0 要求が計上され、
  単点点 65,535 以上が TH109 になる。入口状態の
  仮定は増えていない。TH115 維持形（単点個数の
  リーク形、有界のみの SLOOP、ROUND 未クランプ
  個数、ODD 同点）はテストで固定した。

## 生成バイト

- 変化は、区間で Zone 0 要求が正になる形の
  `maxp.maxTwilightPoints`（とチェックサム）、単点
  SZP で要求が下がる形、単点個数で受理化する形、
  raw 単点個数で MayLeak 保護列が外れる形に限る。
  例: Standalone clamp[0,5] ABS GC は maxp 0→6、
  単点 SLOOP 均衡形は生成可（font_bytes 先頭16桁
  `c3cbfeb20946825b`）、Modify clamp ABS 点<=100 は
  maxTwilightPoints 16→101、Modify 単点 SZP2=1 は
  生成要求 6→0（既存16が支配し出力不変）。
- 分類不変形は compiler40/41 のピンでハッシュ一致:
  Standalone 単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、ZP=1 の GC `51dd492be1a4b661`、
  Modify既定SHP1出力 `53c105f0ba31503a`。
- 旧期待追随: 0件。

## テスト

- 新規 `modify/test_compiler42_k05.py` 69/69 PASS
  （分母は本スイート69件のみ）。区間点13形・単点
  個数17形・単点SZP/RP/WS 5形・残FAIL 7形・区間
  規則境界10件・raw MayLeak 9形・Modify 4形・
  分類不変ハッシュ4件を含む。
- 関連回帰を逐次実行し全て exit 0（分母は各スイート
  単独、合算しない）: compiler42 69/69、41 53/53、
  40 67/67、39 33/33、38 46/46、37 56/56、36 44/44、
  35 52/52、34 44/44、33 56/56、32 56/56、31 65/65、
  30 52/52、29 60/60、28 42/42、k05_modify_api
  110/110、k05_modify_types 49/49、k06_when_modify
  33/33、k06_modify 56/56、round11 45/45、
  round12 45/45、integration 23/23、integration2
  39/39、integration3 31/31、integration4 38/38、
  integration5 75/75、d03_shadow_modify 78/78、
  round4_glyph_instr_splice 31/31、storage_plan
  39/39、gs_errata fails=0、test_modify 74/74、
  test_stackpeak 55/55、round8_fullpath_modify_entry
  27/27、compiler8_unintegrated 31/31、phase_test・
  kit test_k06_when/test_k06_stab/test_k05_typecheck・
  test_unintegrated（kit/patched 内で実行）は exit 0
  （UNINTEGRATED 3件の FAIL 表示は維持）。
  受け入れは PASS 31 / FAIL 0 / 全31件（分母は31件
  のみ、他スイートと合算しない。kit/results は更新済み）。

## 仕様・文書

- 仕様は変更履歴41追記のみ、条項新設なし、MUST行
  300・出現423不変を実測。編集後仕様SHA-256
  `f2d9820531b6350e9b224ebbcc4991f46785321465e724a18ba0ad34bfea74a1`。
  系統Bの生成表は旧仕様ハッシュで生成されている
  ため、統合時に再生成・sync が必要である。
- `modify/modify-profile.md` の compiler41 文の後に
  compiler42 追随文を追加。

## 変更ファイル

- `kit/patched/fullpath.py`
- `kit/patched/tsc.py`
- `modify/storage_plan.py`
- `modify/test_compiler42_k05.py`（新規）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴41）
- `modify/modify-profile.md`（追随文）
- `reports/compiler42-residual.md`（本報告）
- `kit/results/acceptance.{json,md}`（受け入れ実行で更新）

## STATUS/README 追随文案（統合側用）

- STATUS 第四十弾・系統A: 「K05残FAIL縮小（区間解析。
  compiler41 の上界を区間 [lo, hi] へ拡張し、両側
  クランプ形の ABS/NEG/ADD/SUB/MUL/DIV を Zone 0
  計上し、単点へ潰れる区間は正確値として loop/
  デルタ個数・添字・Zone レジスタ・RP を解決する。
  ROUND/SROUND-ODD 結果の単点クランプ個数を含む。
  WS スロットは単点でも動的分類のまま。69/69、
  旧期待追随0件、分類不変形ハッシュ一致）」
- README 残FAIL一覧の「SROUND下/同点ODD・EVEN、
  ROUND/NROUND個数」は「単点クランプの無い
  SROUND下/同点ODD・EVEN・ROUND/NROUND由来個数
  （単点クランプ形は compiler42 で解決）」への
  置換を提案する。

## 残FAIL

- 区間の証明できない動的点番号（MPPEM そのもの、
  下界の無い ABS・負定数 ADD の巻き戻り形・片方
  無界の MAX・ROUND/NROUND/MUL/DIV 由来等）と
  証明できない RP 間接参照（glyph 入口 RP、glyph
  の片枝のみ SRP 合流等）の Zone 0 計上、上界が
  65,534 を超える形の頭打ち分。
- 入口に依存する単独 raw、入口未証明経路（保持
  prep 上の glyph 等）の単独ブロック、単点
  クランプの無い SROUND 下/同点 ODD・EVEN（個数）、
  ROUND/NROUND 由来個数、非 exact MUL/DIV の
  正確値、証明不能推移呼出 may 合流、到達不能
  入れ子ブロック入口証明、tz_*最終値、注釈なし
  素通り（後方互換のため意図的維持、strict_types
  あり）、型証明不能 WS[]、保持上限超過。
  stackpeak / ws_guard / generate 側の補助解析は
  区間を持たないため、単点個数のピーク推定と
  単点スロットのガードは保守的なままである。
  maxZones が要求0でも2である点は仕様式に対する
  安全側過剰として残る。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・完了宣言
  なし。rc64凍結版は不変。

## 疑い直す条件

- 区間規則の前提（比較・論理・ODD/EVEN の結果が
  0/1、MUL/DIV の結果が正確な商の floor/ceil の
  範囲内、ADD/SUB/ABS/NEG の巻き戻り方向）が対象
  VM で異なる証拠が出た場合。
- 単点スロットを WS[]/RS[] 分類へ使うべきという
  仕様裁定が出た場合（現状は E03 ガード適用形の
  TH116 再分類を誤拒否として避けている）。
- super-rounding の丸め値・エンジン補償量が文面で
  一意化され、setter 引数の定数証明と合わせて
  SROUND 下 ODD・ROUND/NROUND 個数を直接畳み
  込める場合。
- 区間がブロック間・関数要約へ伝播するようになり、
  合流で単調でなくなる形が見つかった場合（現状は
  ブロック内と IF 合流のみで、RP 上界の既存配線を
  除き区間は文脈を跨がない）。
