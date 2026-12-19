# TrueSharp 7.1.0-rc1 compiler30: MayLeak 過剰近似と asm ブロック間状態の是正 (残FAIL系統A)

日付: 2026-12-20 (JST)。作業場
`~/workspace/projects/truesharp/7.1.0-rc1/`。
対象は compiler29 で記録のみとした「入口 loop 依存・
動的/範囲外個数・MUL/DIV 由来個数の過剰近似、fullpath
asm 解析のブロック間 loop/ZP 持ち越し未追跡」である。
安全性を弱めず是正できる範囲を是正し、是正しない方が
よい部分は理由と疑い直す条件を明記して残した。調査の
過程で、fullpath 側の MUL/DIV 畳み込みとブロック間
状態初期化は保守的近似ですらなく安全側でない食い違い
であることを実測で確認し、あわせて是正した。
GA・完了・凍結宣言はしていない。ZIP 再梱包・push・統合
回帰・STATUS／README 追随・Lean 生成表の再生成／sync は
統合側に委ねる (本弾では触れていない。並行系統の K08
作業ファイル `ga-lean/`・生成表には触れていない)。
仕様編集に伴い Lean 生成表は stale である。rc64 凍結版は
不変である (凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認)。tz_* と注釈なし素通りは現裁定どおり FAIL
維持である。

## 是正した部分

### MUL/DIV 由来個数の exact 畳み込み (三者統一)

- `tsc._fold_fixed` と複写 `storage_plan._ml_fold_fixed` は
  MUL/DIV を一切畳み込まなかった。F26Dot6 丸めは実装依存
  (仕様 7.3.2) だが、数学的に exact な場合 (MUL は積が
  64 で割り切れる、DIV は被除数×64 が除数で割り切れる)
  は丸め方式によらず同値である。中間積が符号付き32bit
  内に収まる場合に限り畳み込むようにした (中間溢れの
  規約差も排除)。非 exact・0除算・中間積32bit超は従来
  どおり未知で MayLeakAsm。
- `fullpath._asm_analyze` は逆に MUL を `(b*a)>>6`、DIV を
  `int((b<<6)/a)` で無条件に畳み込んでおり、非 exact
  個数 (例 `MUL(12,12)=2.25` を SLOOP 2 と確定扱いし
  SHP 2点形を受理) が別 VM の丸めで異なる pop 数に
  なり得る安全側でない食い違いがあった。exact のみに
  統一し、非 exact 形は TH115 化する (安全側変化、
  誤拒否増はこの形に限る)。
- あわせて fullpath の単項畳み込み (NOT/NEG/ABS/FLOOR/
  CEILING) が、畳み込み dict の全評価で `b=None` の
  TypeError により全て効いていなかった点を pops 分岐で
  是正し、ADD/SUB/NEG/ABS の32bitラップも tsc と統一
  した。ABS=0x64／NEG=0x65 の畳み込み値自体は従来から
  正しく、紛らわしいコメント順のみ修正した。

### 連続 raw 文の loop 持ち越し (MayLeak 導出)

- `tsc.may_leak_fns` と複写 `storage_plan._derive_may_leak_fns`
  は raw 列単体で入口 loop 未知として判定していたため、
  同一関数本体内で連続する raw 文
  (`raw(SLOOP 2 のみ); raw(SHP 2点);`) でも2列目が
  MayLeakAsm になり関数全体へ保護列が入っていた。
  トップレベルで連続する raw 文の間では証明済み出口
  loop を次文の入口へ持ち越すようにした (間に生成列が
  入らないためレジスタ値はそのまま)。介在文・入れ子
  raw (if/while 内) では連鎖が切れ入口未知に戻る。
- 関数入口 loop=1 は仮定しない。direct-asm 関数は入口
  GS 復元で 1 に固定されるが、単体 tsc 生成には入口
  復元が無く、MayLeak 導出は両経路で共有されるため、
  入口仮定は不健全である (疑い直す条件: 導出が生成
  経路ごとに分かれ、入口復元の保証が経路側で証明
  できる場合)。

### fullpath asm 解析のブロック間 loop/ZP 持ち越し

- 従来はブロックごとに loop=1・ZP=[1,1,1] から開始して
  いたため、実測で次の食い違いがあった: 前ブロックが
  `SLOOP 2` を残した下の `SHP` 1点形 (実 VM は2 pop で
  深度不足/呼出元消費) を受理し、均衡な2点形を TH115
  にし、前ブロックの `SZP2=0` を忘れて twilight 要求
  (点5参照で要求6) を 0 と見逃していた。
- 文脈 (glyph/prep/fn) ごとに証明済み出口状態
  (loop, ZP0–ZP2) を持ち越し、入口状態を次で決める
  保守的状態機械を入れた (`_scan_blocks` が構造 path と
  span を返すよう拡張)。
  - 文脈入口は loop=1・ZP=[1,1,1]。正当化: prep/top は
    VM 初期 GS (fpgm は定義のみ)、glyph Phase 3 入口は
    prep 出口 GS 復元または初期 GS の後で Phase 1/2 幾何
    を経るが、幾何の SLOOP バッチは常に消費され loop は
    1 に戻り、SZP 発行は GS 復元のみ。direct-asm 関数は
    入口 GS 復元がある。
  - 同一構造 path の連続ブロックは出口状態を介在遷移
    経由で持ち越す。scalar 文・幾何文 (Phase 2/4/5 で
    Phase 3 scalar 列へ割り込まない)・非 asm 関数/ヘルパ
    呼出 (生成 scalar 列に SLOOP/SZP なし) は不変。
    Shift 文 (direct-asm glyph のリセット列) と asm 関数
    呼出 (入口/出口 GS 復元) は初期状態へリセット。
    return・制御構造の介在は未知化。
  - 構造進入は進入時状態を持ち越し記録し、else 兄弟は
    記録した進入時状態から再開する。合流後 (構造を
    出た後) は枝出口を合流判定しないため未知化する
    (保守的誤拒否方向。疑い直す条件: 両枝出口の一致
    判定を入れる場合)。
  - while/for 内ブロックは入口状態が不動点 (出口=入口)
    の場合のみ確定入口で解析し、不一致なら入口未知で
    再解析する (反復2回目以降の入口は前回出口のため)。
  - known=False のブロック (絶対 CALL・ジャンプ・動的
    個数等) の出口状態は全未知化する。TH001 ブロックも
    状態連鎖を切る。
- ZP 未知 (動的 SZP 値・証明できない入口) 時の Zone 0
  参照は twilight 要求へ計上するようにした (従来は
  計上なしで見逃し方向。過剰計上は安全側)。動的点
  番号は計上量が決まらないため従来どおり計上なしで
  残す。

## 生成バイトの変化と不変範囲 (実測)

二項右辺で raw 関数を呼ぶ形で `sha256(repr(payload))`
を測った。

- 変化 (保護列が外れる是正そのもの): exact MUL
  `4098e46e…`、exact DIV `c4d9056f…`、連続 raw
  `1d96be84…` (単一 raw 列の定数 SLOOP+SHP 形と同値で、
  列分割自体は生成バイトに現れない)。
- 不変 (分類不変形、compiler29 ハッシュと一致): CLEAR
  `46678748…`、SLOOP 無し SHPIX `2c68e4d5…`、均衡
  PUSH/POP `2428a9df…`、SHC `ce73cccd…`。
- fullpath 診断変化: 持越しリーク形・非 exact MUL/DIV
  形・合流後・while 非不動点形が TH115 化 (安全側)、
  持越し均衡形・exact MUL/DIV 形が受理化。ZP 持越し形
  は twilight 要求 0→6 (maxp へ反映される安全側変化)。

新規テストは上記 payload ハッシュ7件を固定する。分類が
変わる形以外で生成バイトが変わる経路は無い (保護列・
scratch 計上は MayLeak 集合からのみ決まり、集合の変化は
上記分類変化の形に限る。twilight 計上は ZP 証明が
変わる形に限る)。

## 是正しなかった部分と疑い直す条件

- 入口 loop に依存する単独 raw、動的・範囲外の
  loop/デルタ個数: 保守的 MayLeakAsm／TH115 のまま。
  個数が一意確定しない限り純増減も確定しないため、
  区間証明を入れても均衡判定は解消しない (一点に
  潰れる形は定数解析で拾える)。疑い直す条件: 列を
  跨いだ loop 状態の文脈追跡が MayLeak 導出へ入る
  場合 (連続 raw 分は本弾で実施済み。介在 scalar 文
  経由の持ち越しは、scalar 生成列が loop 不変である
  ことの経路横断保証が取れれば可能だが、呼出文の
  被呼出出口状態まで含めた保証が要るため残した)。
- 非 exact MUL/DIV・ODD/EVEN・ROUND/NROUND 由来個数:
  丸め/round state 依存で畳み込まない。疑い直す条件:
  丸めが仕様で一意化される場合。
- 合流後の loop/ZP: 枝出口の合流判定は未実装で未知化
  する (誤拒否方向)。else-if 形も未知化する。疑い
  直す条件: 両枝出口一致判定を入れる場合。
- 動的点番号の Zone 0 計上、ISECT/ALIGNPTS 等の
  ZP 参照命令の twilight 計上範囲: 従来範囲のまま
  残す (本弾の対象外)。
- tz_*・注釈なし素通り: 現裁定どおり FAIL 維持
  (後方互換・誤拒否回避)。

## 仕様・Lean (K08 統合への影響)

- 仕様の変更履歴に 7.1.0-rc1 項目29を追加した。条項の
  新設は無く、既存規定 (5.1 E09 の定数 loop/デルタ
  解決と効果未確定の TH115、5.2 の GS 復元) への実装
  追随である。MUST を含む行数は300・MUST 出現数は423で
  編集前後とも不変を実測した。文面が動くため Lean
  生成表は stale であり、再生成は統合側で確認すること。
- `modify/modify-profile.md` の該当段落へ是正範囲を
  追記した。

## テスト結果 (分母明記、逐次実行)

- 新規 `modify/test_compiler30_k05.py`: **52/52 PASS**
  (非 MayLeak 6件、MayLeak 維持5件、中間積32bit超
  1件、may_leak_fns 連続 raw 5件、payload ハッシュ
  7件、ソース asm 診断9件、twilight 4件、状態遷移
  15件。分母は本スイートのみ)。
- K05 関連回帰 (分母は各スイートのみで合算しない):
  `test_compiler29_k05.py` 60/60、
  `test_compiler28_k05.py` 42/42、
  `test_compiler27_k05.py` 23/23、
  `test_compiler26_k05.py` 26/26、
  `test_compiler25_k05.py` 30/30、
  `test_compiler23_k05.py` 33/33、
  `test_compiler22_k05.py` 30/30、
  `test_compiler21_k05.py` 34/34、
  `test_compiler20_k05.py` 35/35、
  `test_compiler18_k05.py` 41/41、
  `test_compiler17_k05.py` 32/32、
  `test_compiler13_k05.py` 45/45、
  `test_compiler12_k05.py` 40/40、
  `test_compiler11_k05.py` 41/41、
  `test_compiler10_k05.py` 39/39、
  `test_compiler8_k04k05.py` 41/41、
  `test_k05_round7_types.py` 41/41、
  `test_k05_round8_types.py` 50/50、
  `test_k05_round9_types.py` 48/48、
  `test_k05_round10_types.py` 56/56、
  `test_k05_modify_api.py` 110/110、
  `test_round11_k05k06.py` 45/45、
  `test_round12_k05k06.py` 45/45、
  `test_d03_shadow_modify.py` 78/78、
  `test_storage_plan.py` 39/39、
  `test_stackpeak.py` 55/55、
  `modify/test_k06_round10.py` 8/8、
  `test_k06_modify.py` 56/56。全て終了コード0。
  旧期待の追随は不要だった (0件)。
- kit 側: `test_promotion_e09.py` 82/82、
  `test_e03_guard.py` 失敗0件、
  `test_fail7_e16.py` 132/132、
  `test_k06_round10.py` 31/31 (kit/patched を cwd として
  実行。作業場直下からでは `./ftrun` 不在で起動失敗
  する既存の cwd 依存)、
  `test_k06_round9.py` 17/17、
  `test_k06_round8.py` 25/25、
  `test_k06_round7.py` 34/34、
  `test_d03_e03_shadow.py` 失敗0件、
  `test_storage_accounting.py` 24/24。
  `test_fullpath2.py`・`test_fullpath3.py`・
  `test_unintegrated.py`・`test_k05_typecheck.py` は
  終了コード0で UNINTEGRATED FAIL 表示を維持。
- 受け入れ `kit/harness/acceptance.py` は
  PASS 31 / FAIL 0 / 全31件 (他スイートと合算しない)。

## K05 残FAIL (正直に残す)

- tz_* が最終値として残る経路 (ゼロ多相・存在量化。
  現裁定のまま)。
- 注釈なし素通り (後方互換のため既定受理、
  `strict_types` オプトインのみ必須化。現裁定のまま)。
- 書込み値の型が証明できない WS[] (定数・未知 RS[] 由来・
  GPV/GFV 由来・異型加算等) を含む raw が最終値として
  残る経路。
- 入口 loop 依存の単独 raw・介在文経由の loop 持ち越し・
  動的個数の loop/デルタ・非 exact MUL/DIV・ODD/EVEN・
  ROUND/NROUND 由来個数の MayLeak 過剰近似 (上記疑い
  直す条件参照)。fullpath asm 解析の合流後 loop/ZP
  未知化 (誤拒否方向) と動的点番号の Zone 0 計上なし。
- 既知スロットの論理同一性そのものは追跡しない
  (may-write 弱化の代償)。スタック効果が証明できない
  raw、保持上限超過等も不変。UNINTEGRATED 3件は FAIL
  表示を継続する。K05 完了とは主張しない。

## 変更ファイル

- `kit/patched/tsc.py` (exact MUL/DIV 畳み込み、
  `_raw_may_leak_state` 化と連続 raw 文の loop 持ち越し)
- `modify/storage_plan.py` (同複写の同期)
- `kit/patched/fullpath.py` (畳み込み exact 化・単項
  畳み込み是正・32bitラップ統一、ZP 未知時 twilight
  計上、`_scan_blocks` の path/span 拡張とブロック間
  loop/ZP 状態追跡)
- `modify/test_compiler30_k05.py` (新規)
- `spec/truesharp-spec-7.1.0-rc1-draft.md` (変更履歴29)、
  `modify/modify-profile.md` (追随)
- 本報告 `reports/compiler30-residual.md`
- STATUS.md / README.md / ZIP / Lean 生成表 / `ga-lean/` は
  編集していない (統合側で追随のこと)。push もしていない。
