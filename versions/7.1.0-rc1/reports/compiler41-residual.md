# コンパイラ第三十九弾 系統A 報告（2026-12-20）

K05残FAIL縮小。残FAIL「動的点番号と証明できない RP
間接参照の Zone 0 計上」のうち、証明可能な部分集合
（上界が証明できる動的点番号、上界のみ証明できる RP、
証明できる prep/fn 入口 RP）を是正した。GA・凍結・
完了宣言ではない。UNINTEGRATED 3件ほか既知残FAILは
未解消（FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。`ga-lean/` と生成表には触れていない
（仕様編集に伴い生成表は stale で、再生成・sync は
統合側）。ZIP・push・統合回帰・STATUS/README/朝統合
報告の更新は統合側に残す。

## 調査範囲と仕様根拠

- 仕様3.2.2節3項(b)・5.2節3項は Zone 0 算入を「Zone
  レジスタが定数 0 かつ非負の定数ポイント番号」の場合
  に定め、5.2節は初期状態 `RP0=RP1=RP2=Const(0)` と
  `RestoreDefaultGS` の `SRP0/1/2=0` 再発行を定める。
  動的な点番号の静的確保上限超過は7.2節9項の未定義
  動作であり、`TH109` は静的に算定した要求量の
  65,535 超過に対する診断である。したがって本弾は
  動的形を新たに拒否せず、証明できる上界まで確保を
  広げる方向だけを是正した（上界のみの要求が 65,535 を
  超える場合は頭打ちとし、`TH109` にしない）。
- プローブ範囲: 直接参照（GC/FLIPRGON/DELTAP/SHP/
  SHPIX 等）の有界点、RP 間接参照（SHP/ALIGNRP）の
  有界 RP、入口 RP（glyph/prep/fn、Standalone/Modify）、
  IF・言語 if・ブロック跨ぎ・条件付き may 呼出・常時
  リセット呼出・while の合流、BYTE 復号経路、上界の
  非証明範囲（SLOOP/DELTAP 回数、WS スロット、SZP 値）。

## 発見（是正前の実測、いずれも twilight 計上 0 で受理）

- `MIN(MPPEM, 5)` を Zone 0 点とする GC、MAX/MIN
  クランプ、比較（EQ）・ODD・AND の結果（0/1）を点と
  する GC、`MUL` 0、有界値への非負定数 ADD、IF 両枝で
  5/7 の点番号は計上 0。実行時に点 5 等へ着地すると
  確保されていない Zone 0 点への範囲外アクセスになる
  安全側でない既存受理だった。
- `MIN` クランプ値を `SRP1` した後の `SHP[1]`（ZP0=0）、
  IF 両枝で `SRP1=5/7` の合流、言語 if 両枝で
  `SRP1=5/7` の合流も計上 0（RP 成分は定数か未知の
  2値で、上界を保持できなかった）。
- prep 入口（VM 初期 GS、Modify keep-append では
  GS_INIT）と直接 asm 関数入口（入口 RestoreDefaultGS）
  は仕様5.2節の初期状態どおり RP=(0,0,0) が証明できる
  のに、入口 RP は文脈によらず未知とされ、prep/fn 入口
  の `SHP[1]`（ZP0=0）も計上 0 だった。glyph 入口は
  Phase 1/2 幾何が MDAP/MDRP/MIRP で RP を設定し得る
  ため未知が正しく、こちらは残FAILとして維持した。

## 是正内容

- `kit/patched/fullpath.py` のみ（生成器・生成表は
  不変更）:
  - asm 抽象解析へ定数スタックと平行な上界スタックを
    追加した。導出規則は全入力・オーバーフロー込みで
    成立するものだけに限る: 比較・AND/OR/NOT/ODD/EVEN
    は上界 1、MIN は各オペランドの上界の最小、MAX は
    両上界の最大、非負定数の ADD と非正定数の SUB は
    上界へ定数を加える（逆符号は下側巻き戻りで上界を
    破り得るため証明しない）、MUL 0 は上界 0、FLOOR は
    上界維持、CEILING は上界+63。IF 合流は上界の最大値、
    DUP/SWAP/ROLL/CINDEX/MINDEX は上界を伝播する。
    ABS/NEG/ROUND/NROUND・測定読み（GC/MD/RS/RCVT/
    GETINFO/MPPEM/MPS）は上界を証明しない。
  - RP 成分を定数／`('le', 上界)`／未知の3値にし、
    SRP 代入・MDAP/MIAP・MDRP/MIRP/MSIRP の RP 更新、
    ブロック間状態、言語 if/while 合流、関数要約
    （may 合流は上界の最大値を保持、常時リセット証明は
    RP=0 に確定）へ配線した。
  - Zone 0 計上は定数点に加えて上界でも数える
    （直接参照・ループ点群・DELTAP pt_i・RP 間接参照
    とも）。上界のみの要求は 65,535 で頭打ちとし
    TH109 にしない。負上界・ZP=1 は従来どおり非計上、
    未知ゾーンは従来どおり安全側に計上する。
  - 入口状態を文脈別にした: 証明できる prep/fn 入口は
    RP=(0,0,0)（リセット状態）、glyph 入口は RP 未知
    （従来 INIT）。入口状態の仮定は増えていない。
  - 上界はループ/デルタ回数・WS スロット・Zone
    レジスタの証明には使わない（有界 SLOOP/DELTAP は
    TH115 維持、有界 WS スロットは動的スロットのまま、
    有界 SZP 値は未知ゾーンとして計上する）ことを
    テストで固定した。
- 分類変化: なし（新規拒否なし）。要求量が増える形は
  `maxTwilightPoints` が増えるだけである。

## 生成バイト

- 変化は上界/入口 RP で Zone 0 要求が正になる形の
  `maxp.maxTwilightPoints`（とチェックサム）のみ。
  命令列は不変。例: Standalone MINクランプ GC 点<=5 は
  maxp 0→6、prep/fn 入口 SHP[1] は 0→1、Modify 有界
  GC 点<=100 は 16→101（既存値との大きい方）。
- 分類不変形は compiler40 のピンでハッシュ一致:
  Standalone 単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、ZP=1 の GC `51dd492be1a4b661`、
  Modify既定SHP1出力 `53c105f0ba31503a`。
- 旧期待追随: 0件。

## テスト

- 新規 `modify/test_compiler41_k05.py` 53/53 PASS
  （分母は本スイート53件のみ）。有界点24形・RP上界
  伝播7形・入口RP 5形・非計上/残FAIL 6形・上界頭打ち・
  上界非証明3形・Modify 3形・分類不変ハッシュ4件を
  含む。
- 関連回帰を逐次実行し全て exit 0（分母は各スイート
  単独、合算しない）: compiler41 53/53、40 67/67、
  39 33/33、38 46/46、37 56/56、36 44/44、35 52/52、
  34 44/44、33 56/56、32 56/56、31 65/65、30 52/52、
  29 60/60、28 42/42、k05_modify_api 110/110、
  k05_modify_types 49/49、k06_when_modify 33/33、
  k06_modify 56/56、round11 45/45、round12 45/45、
  integration 23/23、integration2 39/39、
  integration3 31/31、integration4 38/38、
  integration5 75/75、d03_shadow_modify 78/78、
  round4_glyph_instr_splice 31/31、storage_plan 39/39、
  gs_errata fails=0、test_modify 74/74、
  test_stackpeak 55/55、round8_fullpath_modify_entry
  27/27、compiler8_unintegrated 31/31、phase_test・
  kit test_k06_when/test_k06_stab/test_k05_typecheck・
  test_unintegrated（kit/patched 内で実行）は exit 0
  （UNINTEGRATED 3件の FAIL 表示は維持）。
  受け入れは PASS 31 / FAIL 0 / 全31件（分母は31件
  のみ、他スイートと合算しない。kit/results は更新済み）。

## 仕様・文書

- 仕様は変更履歴40追記のみ、条項新設なし、MUST行
  300・出現423不変を実測。編集後仕様SHA-256
  `0c7e5145faa7c5109b36b5ed94eb3a01d3f95a826adc4b2b52681ad588d1599b`。
  系統Bの生成表は旧仕様ハッシュで生成されているため、
  統合時に再生成・sync が必要である。
- `modify/modify-profile.md` の compiler40 文の後に
  compiler41 追随文を追加。

## 変更ファイル

- `kit/patched/fullpath.py`
- `modify/test_compiler41_k05.py`（新規）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴40）
- `modify/modify-profile.md`（追随文）
- `reports/compiler41-residual.md`（本報告）
- `kit/results/acceptance.{json,md}`（受け入れ実行で更新）

## STATUS/README 追随文案（統合側用）

- STATUS 第三十九弾・系統A: 「K05残FAIL縮小（有界
  動的点番号と入口RPのZone0計上。MINクランプ・比較
  結果・IF合流等の上界が証明できる動的点番号と上界の
  み証明できるRP間接参照を計上し、証明できるprep/fn
  入口はRP=(0,0,0)とする。glyph入口RP・上界の証明
  できない動的点番号は残FAIL。53/53、旧期待追随0件、
  分類不変形ハッシュ一致）」
- README 残FAIL一覧の「動的点番号Zone0計上」は
  「上界の証明できない動的点番号・RP間接参照の
  Zone0計上（有界形とprep/fn入口RPはcompiler41で
  計上）」への置換を提案する。

## 残FAIL

- 上界の証明できない動的点番号（MPPEM そのもの、ABS・
  負定数 ADD の巻き戻り形・片方無界の MAX・ROUND/
  NROUND/MUL/DIV 由来等）と証明できない RP 間接参照
  （glyph 入口 RP、glyph の片枝のみ SRP 合流、言語
  while 出口でゼロ回反復経路と合流する形等）の Zone 0
  計上、上界が 65,534 を超える形の頭打ち分（65,535
  確保で点 65,535 以上は未定義動作範囲のまま）。
- 入口に依存する単独 raw、入口未証明経路（保持 prep
  上の glyph 等）の単独ブロック、SROUND下/同点
  ODD・EVEN（個数）、ROUND/NROUND 由来個数、非 exact
  MUL/DIV、証明不能推移呼出 may 合流、到達不能
  入れ子ブロック入口証明、tz_*最終値、注釈なし素通り
  （後方互換のため意図的維持、strict_typesあり）、
  型証明不能 WS[]、保持上限超過。maxZones が要求0
  でも2である点は仕様式に対する安全側過剰として残る。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・完了宣言
  なし。rc64凍結版は不変。

## 疑い直す条件

- 上界導出規則の前提（比較・論理・ODD/EVEN の結果が
  0/1、MUL 0 が F26Dot6 で厳密に 0、FLOOR/CEILING の
  増分上限、ADD/SUB の巻き戻り方向）が対象 VM で
  異なる証拠が出た場合。
- prep/fn 入口で RP が 0 でない生成経路（GS_INIT を
  出さない keep-append、入口復元を出さない直接 asm
  関数等）が見つかった場合。glyph 入口については
  Phase 1/2 幾何が RP を設定しない形を証明できる
  ようになった場合に限り入口 RP 証明を広げる。
- 上界のみの要求の頭打ち（65,535）を TH109 化すべき
  という仕様裁定が出た場合、または仕様5.2節3項の
  算入条件が定数点以外へ明示的に拡張された場合。
- RP 上界が関数要約・ループ合流で単調でなくなり
  不動点が収束しない形が見つかった場合（現状は上界の
  最大値合流のみで、RP をスタックへ読む命令がない
  ため上界はソース中の定数で抑えられる）。
