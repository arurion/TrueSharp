# コンパイラ第四十二弾 系統A 報告（2026-12-20）

K05残FAIL縮小。compiler42/43 の区間解析で、
片側だけ証明できる `ADD`／`SUB`／`MUL`／`DIV`
の端点を完成させた。GA・凍結・完了宣言では
ない。UNINTEGRATED 3件ほか既知残FAILは未解消
（FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。`ga-lean/` には触れていない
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
- 区間演算の端点規則を点検したところ、片側だけ
  証明できる形が一律未証明だった。未証明端は
  スタック値が int32 範囲を出ないことから
  「超えられない極値」として巻き戻り・中間積の
  検査には使えるが、その極値自体を端点として
  主張すると `MPPEM` そのもの（上界なし、残FAIL
  として維持してきた形）まで計上対象になり
  要求量が頭打ちへ跳ぶため、極値は検査にだけ
  使い端点としては主張しない形に限定した。
  入口・測定値の仮定は増やしていない
  （`MPS` 等に下界は与えていない）。
- プローブ範囲: 片側端点の Zone 0 点・RP・
  DELTAP・BYTE 経路、片側端点由来の単点個数、
  巻き戻り・中間積溢れ・符号未証明の残FAIL、
  raw MayLeak（tsc / storage_plan 複写）、
  Modify ソース経路、区間規則の境界と
  3複写一致・健全性サンプル。

## 発見（是正前の実測）

- `MAX(5 - MPPEM, 0)`、`MAX(MIN(MPPEM, 5) +
  MIN(MPS, 0), 0)`、`MIN(MIN(MPPEM, 1) * MPPEM,
  5)` の `ABS` を Zone 0 点とする `GC` は
  いずれも twilight 計上 0 で受理されていた。
  点はそれぞれ最大 5 に着地し得るため、確保
  されていない Zone 0 点への範囲外アクセスに
  なる安全側でない既存受理だった。
  `MIN(MPPEM, 5) / MAX(MPPEM, 1)` を Zone 0 点と
  する `GC` も計上 0 で、点は最大 320 に
  着地し得た。SRP1・DELTAP・BYTE 経路、Modify
  経路（`MAX(100 - MPPEM, 0)` で要求 0）も同様。
- `MAX(5 - MPPEM, 5) = 5` 由来個数など、片側
  端点が単点へ潰れる形は一律 TH115 /
  MayLeakAsm の誤拒否だった。

## 是正内容

- `kit/patched/fullpath.py` / `kit/patched/tsc.py` /
  `modify/storage_plan.py`（区間規則3複写）:
  - `ADD`／`SUB`: 両オペランドで証明できた端
    （`xhi + yhi`、`xlo + ylo`、`xhi - ylo`、
    `xlo - yhi`）を、未証明端を int32 極値と
    読んだ全範囲が int32 内に収まる場合に主張
    する。従来の単一定数規則は併合して残し、
    従来証明できた端は失わない。
  - `MUL`: 積範囲は未証明端を int32 極値と
    読んで中間積検査に使い、結果の端は極値積が
    証明済み端同士の角で達成される場合だけ
    主張する（`MIN(MPPEM, 1) * MPPEM` は
    下界 0 のみで上界は未証明のまま）。
  - `DIV`: 被除数区間の両端証明と除数の符号
    証明（`ylo > 0` または `yhi < 0`）で足りる
    ようにした。遠端の角の商は中間積 bound より
    絶対値 1 未満なので、その端は `-1`／`0`／`1`
    の符号端に限られ、暗黙極値の大きさは
    主張されない。
  - 3複写の一致はランダム区間 4,000 件×4演算
    （極値込み）で照合し不一致 0、健全性は
    標本点検（巻き戻り込み ADD/SUB、中間積が
    int32 内の MUL/DIV の商 floor/ceil 両端）で
    違反 0。
- 分類変化: 片側端点で Zone 0 要求が計上され、
  単点個数が受理化する。巻き戻り・中間積溢れを
  排除できない形（`[-5, 5] + MIN(MPS, 0)`、
  `2 * MPPEM`）、被除数未証明の `DIV`、除数符号
  未証明、`MPPEM` そのものと `MUL` 上界など
  暗黙極値の大きさに依存する端は未証明のまま
  テストで固定した。入口状態の仮定は増えて
  いない。

## 生成バイト

- 変化は、片側端点で Zone 0 要求が正になる形の
  `maxp.maxTwilightPoints`（とチェックサム。
  例: Standalone `MAX(5 - MPPEM, 0)` GC は
  maxp 0→6、`MIN(MPPEM, 5) / MAX(MPPEM, 1)` GC
  は 0→321、Modify `MAX(100 - MPPEM, 0)` 点は
  maxTwilightPoints 16→101）、単点個数で
  受理化する形、raw 個数確定で MayLeak 保護列が
  外れる形に限る。
- 分類不変形は compiler40/41 のピンでハッシュ
  一致: Standalone 単独SHP1 `a3b67c187929913b`、
  Alignのみ `9d2643200f39f2b7`、ZP=1 の GC
  `51dd492be1a4b661`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随: 0件（関連既存スイートは無修正で
  全て緑。期待緩和なし）。

## テスト

- 新規 `modify/test_compiler44_k05.py` 54/54 PASS
  （分母は本スイート54件のみ）。片側端点点
  12形・単点個数6形＋リーク1形・残FAIL 8形・
  区間規則15件＋3複写一致/健全性1件・raw
  MayLeak 4形・Modify 3形・分類不変ハッシュ
  4件を含む。
- 関連回帰を逐次実行し全て exit 0（分母は各
  スイート単独、合算しない）: compiler44
  54/54、43 52/52、42 69/69、41 53/53、
  40 67/67、39 33/33、38 46/46、37 56/56、
  36 44/44、35 52/52、34 44/44、33 56/56、
  32 56/56、31 65/65、30 52/52、29 60/60、
  28 42/42、k05_modify_api 110/110、
  k05_modify_types 49/49、k06_when_modify
  33/33、k06_modify 56/56、integration3 31/31、
  d03_shadow_modify 78/78、storage_plan 39/39、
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

- 仕様は変更履歴43追記のみ、条項新設なし、
  MUST行300・出現423不変を実測。編集後仕様
  SHA-256
  `8cc7d0061ca5c6c34da40f4f7291fc2db8ae67d941f5e49d7276269c025a2102`。
  系統Bの生成表は旧仕様ハッシュで生成されて
  いるため、統合時に再生成・sync が必要である
  （変更履歴追記のみのため条項・候補集合の
  変化は想定しないが、統合時に要確認）。
- `modify/modify-profile.md` の compiler43 文の
  後に compiler44 追随文を追加。

## 変更ファイル

- `kit/patched/fullpath.py`
- `kit/patched/tsc.py`
- `modify/storage_plan.py`
- `modify/test_compiler44_k05.py`（新規）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴43）
- `modify/modify-profile.md`（追随文）
- `reports/compiler44-residual.md`（本報告）
- `kit/results/acceptance.{json,md}`（受け入れ実行で更新）

## STATUS/README 追随文案（統合側用）

- STATUS 第四十二弾・系統A: 「K05残FAIL縮小
  （区間演算の片側端点完成。未証明端を int32
  極値として巻き戻り・中間積検査にだけ使い
  端点としては主張しない形で、MAX(5-MPPEM,0)
  等と MIN(MPPEM,5)/MAX(MPPEM,1) の Zone 0 点を
  計上し、単点個数を解決。MPPEM そのものの
  上界と巻き戻り・溢れ排除不能形は未証明の
  まま。54/54、旧期待追随0件、分類不変形
  ハッシュ一致）」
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

- スタック値が int32 範囲を出ない前提、または
  `MPPEM[] >= 0` の仕様明記（7.3.4節1項）が
  対象 VM の実挙動と異なる証拠が出た場合。
- `MUL`／`DIV` の中間積溢れ域の挙動（巻き戻り／
  飽和／高精度中間値）が文面で一意化され、
  溢れ域も区間へ入れられる場合。
- 暗黙極値の大きさに依存する端（`MPPEM` その
  ものの上界等）を頭打ち計上する裁定が
  出た場合（現行は残FAILとして計上しない）。
- super-rounding の丸め値・エンジン補償量が
  文面で一意化され、SROUND 下 ODD・
  ROUND/NROUND 個数を直接畳み込める場合。
