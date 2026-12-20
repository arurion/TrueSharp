# コンパイラ第四十一弾 系統A 報告（2026-12-20）

K05残FAIL縮小。compiler42 の区間解析へ区間の
入力源を拡張した: `MPPEM` の下界 0、`raw` の
`DEPTH` 下界、`FLOOR`／`CEILING` 区間端点の
厳密化と `CEILING` int32 溢れ域の是正。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件
ほか既知残FAILは未解消（FAIL表示を維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。`ga-lean/` と
`reports/compiler43-k08.md` には触れていない
（仕様編集に伴い生成表は stale で、再生成・
sync は統合側）。ZIP・push・統合回帰・
STATUS/README/朝統合報告の更新は統合側に残す。

## 選定理由と調査範囲

- 残FAIL候補のうち、SROUND 下/同点 ODD・EVEN と
  ROUND/NROUND 個数はエンジン補償量が文面で
  一意化されておらず閉じない（compiler31 以来の
  疑い直す条件）。注釈なし素通りは後方互換のため
  意図的維持、serif TH067 はユーザー裁定必須で
  触れない。
- 区間解析の入力源を点検したところ、仕様
  7.3.4節1項が `ppem = MPPEM[] >= 0` と明記する
  のに測定読みは一律未証明だった。`MPS` には
  文面に下界の明記が無いため与えず、入口・測定値
  の仮定は増やしていない。`DEPTH` は呼出側深度
  非負から下界だけが証明できる。
  `FLOOR`／`CEILING` は端点が緩く単点へ潰れる
  形を取りこぼしており、`CEILING` 溢れ域では
  区間・畳み込みに int32 範囲外の `2^31` が
  入っていた。
- プローブ範囲: MPPEM 下界の Zone 0 点・RP・
  DELTAP・BYTE 経路、MPPEM/DEPTH/FLOOR/CEILING
  由来個数、MPS/GETINFO/GC 由来の残FAIL、
  CEILING 溢れ境界、raw MayLeak（tsc /
  storage_plan 複写）、Modify ソース経路。

## 発見（是正前の実測）

- `MIN(MPPEM, 5)` の `ABS`、`-1`、`NEG+5` を
  Zone 0 点とする `GC` はいずれも twilight
  計上 0 で受理されていた。MPPEM>=0 なら点は
  それぞれ最大 5/4/5 に着地し得るため、確保
  されていない Zone 0 点への範囲外アクセスに
  なる安全側でない既存受理だった。
- `MPPEM>=0`（=1）・`MPPEM<0`（=0）・
  `MIN(MPPEM,0)`（=0）由来の SLOOP 均衡形、
  `FLOOR[64,127]=64`・`CEILING[65,128]=128`
  由来個数、raw の `DEPTH>=0` 個数は一律
  TH115 / MayLeakAsm の誤拒否だった。
  `FLOOR[64,127]` 点は 128、`CEILING
  MIN(MPPEM,320)` 点は 384 と過剰計上だった。
- `CEILING` 区間は入力 `[2147483640,
  2147483647]` で下界 `2147483648` を返し、
  上界未証明でも `ceil64(xlo)` を下界として
  いた（溢れ入力がその下へ着地し得る）。
  定数畳み込みも `CEILING(2147483647)` に
  `2147483648` を返していた。

## 是正内容

- `kit/patched/fullpath.py` / `kit/patched/tsc.py` /
  `modify/storage_plan.py`（区間・畳み込み3複写）:
  - `MPPEM` 結果へ区間 `[0, 未証明]` を与えた
    （仕様7.3.4節1項の明記が根拠。`MPS`・
    `GETINFO`・`GC`・`MD`・`RS`・`RCVT` は
    未証明のまま）。
  - raw `DEPTH` へ列内純スタック長を下界として
    与えた（呼出側深度は未知だが非負。上界は
    未証明。fullpath asm の正確値は従来どおり）。
  - `FLOOR` 上界を `floor64(xhi)`、`CEILING`
    両端を `ceil64` へ厳密化した。`CEILING` は
    入力が int32 溢れし得る場合（上界未証明を
    含む）両端未証明とし、溢れ定数は畳み込ま
    ない。補助畳み込み（`modify/generate.py`・
    `modify/stackpeak.py`・`kit/patched/ws_guard.py`・
    storage_plan の `analyze_raw_access`）も
    同じ溢れ未知化へ揃えた。
  - 3複写の一致はランダム区間 4,000 件
    （極値込み）で照合し不一致 0、FLOOR/CEILING
    健全性はサンプル点検で違反 0。
- 分類変化: MPPEM 下界で Zone 0 要求が計上され
  （compiler41/42 の旧期待 9 件が厳密化方向へ
  追随、下記）、MPPEM/DEPTH/FLOOR/CEILING
  単点個数が受理化し、FLOOR/CEILING 点の
  過剰計上が下がる。入口状態の仮定は増えて
  いない。TH115 維持形（MPS>=0 個数、ROUND
  未クランプ、有界のみ SLOOP、リーク形）は
  テストで固定した。

## 生成バイト

- 変化は、MPPEM 下界で Zone 0 要求が正になる
  形の `maxp.maxTwilightPoints`（とチェック
  サム。例: Standalone `MIN(MPPEM,5)` ABS GC
  は maxp 0→6、Modify `MIN(MPPEM,100)` ABS
  点は maxTwilightPoints 16→101）、
  FLOOR/CEILING 厳密化で要求が下がる形
  （例: `CEILING MIN(MPPEM,320)` GC は
  384→321、`FLOOR[64,127]` GC は 128→65）、
  単点個数で受理化する形、raw 個数確定で
  MayLeak 保護列が外れる形に限る。
- 分類不変形は compiler40/41 のピンでハッシュ
  一致: Standalone 単独SHP1 `a3b67c187929913b`、
  Alignのみ `9d2643200f39f2b7`、ZP=1 の GC
  `51dd492be1a4b661`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随: 9件（いずれも理由コメント付き、
  厳密化方向で期待緩和ではない）。compiler42
  6件（`MIN(MPPEM,7) MAX -3` が `[-3,7]` で
  なく `[0,7]`、`MIN(MPPEM,0)` が単点 0、
  負クランプ MUL/DIV の被演算子が `[0,320]`、
  下界なし ABS/-1 形が計上化）、compiler41
  3件（CEILING 上界 383→320、下界なし
  ABS/-1 形が計上化）。下界の無い形の残FAIL
  固定は MPS 版で新規テストが引き継いだ。

## テスト

- 新規 `modify/test_compiler43_k05.py` 52/52 PASS
  （分母は本スイート52件のみ）。MPPEM下界点
  6形・単点個数7形・厳密化3形・残FAIL 8形・
  区間規則/溢れ11件・raw MayLeak 9形・Modify
  4形・分類不変ハッシュ4件を含む。
- 関連回帰を逐次実行し全て exit 0（分母は各
  スイート単独、合算しない）: compiler43
  52/52、42 69/69、41 53/53、40 67/67、
  39 33/33、38 46/46、37 56/56、36 44/44、
  35 52/52、34 44/44、33 56/56、32 56/56、
  31 65/65、30 52/52、29 60/60、28 42/42、
  k05_modify_api 110/110、k05_modify_types
  49/49、k06_when_modify 33/33、k06_modify
  56/56、integration3 31/31、d03_shadow_modify
  78/78、storage_plan 39/39、compiler8_
  unintegrated 31/31、round11・round12・
  integration・integration2・integration4・
  integration5・round4_glyph_instr_splice・
  test_modify・test_stackpeak・round8_fullpath_
  modify_entry・gs_errata（fails=0）は exit 0、
  kit/patched 内の phase_test・test_k06_when・
  test_k06_stab・test_k05_typecheck・
  test_unintegrated・test_e03_guard も exit 0
  （UNINTEGRATED 3件の FAIL 表示は維持）。
  受け入れは PASS 31 / FAIL 0 / 全31件（分母は
  31件のみ、他スイートと合算しない。
  kit/results は更新済み）。

## 仕様・文書

- 仕様は変更履歴42追記のみ、条項新設なし、
  MUST行300・出現423不変を実測。編集後仕様
  SHA-256
  `67eedac275a5569de0af747a94368b14947941fe807106c483452cd512f42dba`。
  系統Bの生成表は旧仕様ハッシュで生成されて
  いるため、統合時に再生成・sync が必要である。
- `modify/modify-profile.md` の compiler42 文の
  後に compiler43 追随文を追加。

## 変更ファイル

- `kit/patched/fullpath.py`
- `kit/patched/tsc.py`
- `kit/patched/ws_guard.py`（CEILING溢れ畳み込み）
- `modify/storage_plan.py`
- `modify/generate.py`（CEILING溢れ畳み込み）
- `modify/stackpeak.py`（CEILING溢れ畳み込み）
- `modify/test_compiler43_k05.py`（新規）
- `modify/test_compiler42_k05.py`（旧期待追随6件）
- `modify/test_compiler41_k05.py`（旧期待追随3件）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴42）
- `modify/modify-profile.md`（追随文）
- `reports/compiler43-residual.md`（本報告）
- `kit/results/acceptance.{json,md}`（受け入れ実行で更新）

## STATUS/README 追随文案（統合側用）

- STATUS 第四十一弾・系統A: 「K05残FAIL縮小
  （区間の入力源拡張。仕様明記の MPPEM>=0 を
  区間下界として MIN(MPPEM,5) の ABS 等を
  Zone 0 計上し、raw DEPTH 下界と
  FLOOR/CEILING 端点厳密化で単点個数を解決、
  CEILING int32 溢れ域の区間・畳み込みを
  未知化。MPS は文面に下界明記が無いため
  未証明のまま。52/52、旧期待追随9件は
  厳密化方向、分類不変形ハッシュ一致）」
- README 残FAIL一覧への追記は不要（型検査の
  素通り項の範囲は不変）。

## 残FAIL

- `MPS`／`GETINFO`／`GC`／`MD`／`RS`／`RCVT`
  由来と `MPPEM` そのもの（上界なし）の
  区間証明できない動的点番号、証明できない
  RP 間接参照（glyph 入口 RP、glyph の片枝
  のみ SRP 合流等）の Zone 0 計上、上界が
  65,534 を超える形の頭打ち分。
- 入口に依存する単独 raw、入口未証明経路
  （保持 prep 上の glyph 等）の単独ブロック、
  単点クランプの無い SROUND 下/同点
  ODD・EVEN（個数）、ROUND/NROUND 由来個数、
  非 exact MUL/DIV の正確値、CEILING 溢れ域
  の値、証明不能推移呼出 may 合流、到達不能
  入れ子ブロック入口証明、tz_*最終値、注釈
  なし素通り（後方互換のため意図的維持、
  strict_types あり）、型証明不能 WS[]、
  保持上限超過。stackpeak / ws_guard /
  generate 側の補助解析は区間を持たないため、
  単点個数のピーク推定と単点スロットの
  ガードは保守的なままである。maxZones が
  要求0でも2である点は仕様式に対する安全側
  過剰として残る。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・
  完了宣言なし。rc64凍結版は不変。

## 疑い直す条件

- `MPPEM[] >= 0` の仕様明記（7.3.4節1項）が
  対象 VM の実挙動と異なる証拠が出た場合。
- `MPS` 等の測定読みの下界・上界が仕様文面で
  明記され、同じ入力源拡張を適用できる場合。
- `CEILING` 溢れ域の挙動（巻き戻り／飽和）が
  文面で一意化され、溢れ域も畳み込める場合。
- super-rounding の丸め値・エンジン補償量が
  文面で一意化され、SROUND 下 ODD・
  ROUND/NROUND 個数を直接畳み込める場合。
