# TrueSharp 7.1.0-rc1 compiler33: K05 残FAIL縮小 (系統A)

日付: 2026-12-20 (JST)。作業場
`~/workspace/projects/truesharp/7.1.0-rc1/`。
対象は compiler32 残FAILのうち「gap 内 break/return」と
「リセットを含む while/for ヘッダ」の2件である。あわせて
調査の過程で見つけた安全側でない食い違い3件 (短絡右辺
リセットの常時実行誤認、for update の初回本体入口への
適用、ループ本体内ブロックの反復間状態変化の見落とし)
を優先して是正した。入口 loop=1・入口丸めモードの仮定の
ような保証弱化はしていない。tz_*・注釈なし素通りは現裁定
どおり FAIL 維持である。
GA・完了・凍結宣言はしていない。ZIP 再梱包・push・統合
回帰・STATUS／README 追随・Lean 生成表の再生成／sync は
統合側に委ねる (本弾では触れていない。並行系統の
`ga-lean/` にも触れていない)。仕様編集に伴い Lean
生成表は stale である。rc64 凍結版は不変である (凍結 ZIP
SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認)。

## 選定理由

- gap 内 break/continue/return と while/for ヘッダは、
  compiler32 で入れた成分ごと合流・条件付き遷移評価の
  同じ枠に乗る。遷移は各成分について「自身・定数・未知」
  のいずれかへしか移らないため、出口種類別の合流と
  ヘッダ到達状態の不動点反復 (合流は既知成分を未知化
  する方向にしか動かない) が安全に閉じる。
- ヘッダの実行位置は生成列の意味論から一意に決まる:
  while 条件はヘッダ到達ごとと出口で再評価され、for は
  init 1回・条件はヘッダ/出口・update は本体
  fallthrough/continue 後だけである。したがって条件内の
  常時リセット呼出は出口状態を固定し、update のみの
  リセットは0回反復の入口状態と合流する。
- 調査で上記3件の安全側でない受理を実測したため、
  課題の指示どおり優先して是正した (いずれも同じ
  ギャップ遷移の枠内の是正である)。

## 是正した部分

### 出口種類別のギャップ合流 (fullpath)

- トークン列評価を `_asm_seq_exits` に替えた。出口を
  fallthrough / break / continue / return に分け、
  if/else・else-if 連鎖は種類ごとに成分合流する
  (else 無しは skip 経路)。break/continue/return の
  後ろのトークンはその経路では到達不能として扱う。
  asm ブロックは証明済み出口状態への遷移として踏む
  (スタック効果が証明できない場合は未知)。
  when/stab/compose・迷子の else・解析不能構造は
  全出口未知のままである。
- ブロック入口・合流側 (`_asm_block_entry`) も追随した:
  枝が break/return のみで終わる場合は合流へ
  fallthrough を出さず、else 入口・then 出口の記録も
  fallthrough の有無 (None) を保持する。ループを出る
  合流は記録したヘッダ到達状態からループ全体を
  `_asm_loop_exits` で評価する (break 脱出状態が合流に
  入り、条件の出口再評価が本体の変更を上書きする)。

### while/for ヘッダのモデル化 (fullpath)

- `_asm_loop_exits`: ヘッダ到達状態を不動点まで反復し、
  条件は到達ごとと出口で評価、update は本体
  fallthrough/continue の到達にだけ適用、break は
  update と最終条件評価を迂回する。空の for 条件は
  break のみが出口である。may リセット呼出 (推移的
  asm 呼出) を含む条件/update は合流のまま保守側である。
- 本体内ブロックの入口は init+条件のみを跨ぐ
  (ヘッダ到達状態は条件評価前として別に記録)。

### 安全側でない食い違いの是正3件

1. 短絡右辺リセット: `cnt == 1 && f() == 1` (f は直接
   asm 関数) の右辺呼出は短絡で非評価があり得るのに、
   従来の線形走査は常時リセットとみなし、証明済み
   loop=2 の下で残留する SHP 1点形を受理し均衡な
   2点形を TH115 にしていた (是正前に実測)。直線列・
   ヘッダ式の遷移を短絡対応 (`_asm_expr_transition`) に
   し、右辺の Shift/asm 呼出リセットは実行前状態と
   合流させる。括弧フレームごとに segment-may を保持し、
   `;` で文境界、`,` で引数境界としてリセットする
   (第2引数の呼出は常時評価として受理を維持)。
2. for update 入口: 本体内 asm ブロックの入口状態に
   for ヘッダ全体を線形走査していたため、update の
   asm 呼出が初回本体前に実行されたことになり、
   loop=2 の下の SHP 1点形を受理していた (実測)。
   入口遷移は init+条件のみとした (両形 TH115 が
   正しい保守側。init/条件の asm 呼出形は受理維持)。
3. 反復不変性: ループ本体内ブロックの固定点判定が
   ブロック自身の出口と入口の一致だけだったため、
   ブロック後の Shift・asm 呼出・別 asm ブロック・
   for update が反復間で状態を変える形 (入口 loop=2 を
   消費して戻す CONS2 の後に Shift) を受理していた
   (実測。2回目の反復で残留する)。残りの反復
   (suffix・update・条件・prefix。prefix の continue
   到達と初回 continue 到達を含む) を合成した次反復
   入口と証明済み入口を合流させ、安定するまで再解析
   する。成分が一致する分は保持されるため、毎反復
   Shift でリセットされる入口 loop=1 の形 (出口
   loop=2 でも) や if/else 内 CONS2 は受理される。
   入れ子ループ内 asm は未知化の保守側に残す。

## 生成バイトの変化と不変範囲 (実測)

`compile_source` の `font_bytes` の SHA-256 先頭16桁で
測った。fullpath 側は診断・twilight 計上の変化のみで
生成列そのものは変えない。tsc / storage_plan は触れて
いない。

- 変化 (受理化で生成が通る是正そのもの):
  break scalar + SHP 2点形 `7c87cd959c7e8a98`
  (compiler32 時点は TH115 で生成なし)、
  while 条件 asm 呼出 + SHP 1点形 `06a41a9d2c193f0d`
  (同上)。
- 変化 (TH115 化で生成が止まる是正そのもの):
  短絡右辺 asm + SHP 1点形、本体 for update asm +
  SHP 1点形はいずれも compiler32 時点の受理
  (`73a7f84158796a0b` / `02fa2a32561384ee`) から
  TH115・生成なしへ。
- 不変 (分類不変形、compiler32 時点ハッシュと一致):
  scalar while 介在 SHP 2点形 `4b6b7f6d0ce8ebb2`、
  単独 SHP 1点形 `a3b67c187929913b`。

新規テストは上記ハッシュ6件を固定する。twilight 計上は
ZP0 ループ + Shift 後形で未知として安全側計上 6 を維持
する (実測)。

## 是正しなかった部分と疑い直す条件

- 入口 loop／入口丸めモードに依存する単独 raw・単独
  ブロック、動的・範囲外の loop/デルタ個数: 保守的
  MayLeakAsm／TH115 のまま。疑い直す条件: 導出が生成
  経路ごとに分かれ、入口 GS 復元の保証が経路側で証明
  できる場合 (入口 loop=1・入口 RTG は仮定しない)。
- ユーザー呼出介在時の状態持ち越し、推移的 asm 呼出の
  常時リセット証明: 残す。疑い直す条件: 全経路で asm
  呼出が実行されること／GS を変えないことの証明を
  関数要約として入れる場合 (tsc / storage_plan 複写との
  三者統一が要る)。
- 非 exact MUL/DIV: 丸めが仕様で一意化される場合に
  疑い直す。
- SROUND／S45ROUND 下・同点の ODD/EVEN、ROUND/NROUND
  由来個数: 従来どおり。疑い直す条件: super-rounding
  の丸め値・エンジン補償量が文面で一意化され、setter
  引数の定数証明と合わせて畳み込める場合。
- when／stab／compose 合流: 未知化のまま (誤拒否方向)。
  疑い直す条件: フェーズ実行順序込みの遷移モデルが
  入る場合。
- 入れ子ループ内 asm の反復不変性: 未知化のまま。
  疑い直す条件: 外側ループの反復に対する入口状態の
  不変性を、内側ループ出口・外側 suffix/prefix まで
  合成して判定する場合。
- 動的点番号の Zone 0 計上、ISECT/ALIGNPTS 等の
  ZP 参照命令の twilight 計上範囲: 従来範囲のまま残す。
- tz_*・注釈なし素通り: 現裁定どおり FAIL 維持。tz_* は
  ゼロ多相・存在量化のため最終値型を一意化できず、
  注釈なし素通りは後方互換のため既定受理で
  `strict_types` オプトインのみ必須化している。疑い直す
  条件: tz_* は型推論側で存在量化を解消できる表現が
  入る場合、注釈なし素通りは後方互換を切る裁定が
  ユーザーから出た場合。

## 仕様・Lean (K08 統合への影響)

- 仕様の変更履歴に 7.1.0-rc1 項目32を追加した。条項の
  新設は無く、既存規定 (5.1 E09 の定数 loop/デルタ解決と
  効果未確定の TH115、5.2 の GS 復元、3.4 の短絡評価)
  への実装追随である。MUST を含む行数は300・MUST
  出現数は423で編集前後とも不変を実測した。文面が
  動くため Lean 生成表は stale であり、再生成は統合側で
  確認すること (編集後仕様 SHA-256
  `3d62690c433b933f33ec7100edbb1a0de729aef311d3eea78097de1541dc3e6d`)。
- `modify/modify-profile.md` の該当段落へ是正範囲を
  追記した。

## テスト結果 (分母明記、逐次実行)

- 新規 `modify/test_compiler33_k05.py`: **56/56 PASS**
  (gap合流10件、ヘッダ18件、短絡7件、不変性14件、
  twilight 1件、font_bytes ハッシュ6件。分母は
  本スイートのみ)。
- 旧期待追随2件: `modify/test_compiler32_k05.py` の
  「whileヘッダasm呼出TH115維持」と「gap内break_TH115
  維持」は本是正で受理化するため期待を更新した
  (理由コメント付き)。
- K05 関連回帰 (分母は各スイートのみで合算しない):
  `test_compiler32_k05.py` 56/56 (旧期待追随2件、上記)、
  `test_compiler31_k05.py` 65/65、
  `test_compiler30_k05.py` 52/52、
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
  `test_k06_modify.py` 56/56、
  `test_integration.py` 23/23、`test_integration2.py`
  39/39、`test_integration3.py` 31/31、
  `test_integration4.py` 38/38、`test_integration5.py`
  75/75、`test_k05_modify_types.py` 49/49、
  `test_modify.py` 74/74。全て終了コード0。
- kit 側 (kit/patched を cwd として実行):
  `test_promotion_e09.py` 82/82、
  `test_e03_guard.py` 失敗0件、
  `test_fail7_e16.py` 132/132、
  `test_k06_round10.py` 31/31、
  `test_k06_round9.py` 17/17、
  `test_k06_round8.py` 25/25、
  `test_k06_round7.py` 34/34、
  `test_d03_e03_shadow.py` 失敗0件、
  `test_storage_accounting.py` 24/24。
  `test_fullpath.py`・`test_fullpath2.py`・
  `test_fullpath3.py`・`test_unintegrated.py`・
  `test_k05_typecheck.py` は終了コード0で UNINTEGRATED
  FAIL 表示を維持。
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
- 入口 loop／入口丸めモード依存の単独 raw・ブロック・
  動的個数の loop/デルタ・非 exact MUL/DIV・SROUND 下/
  同点の ODD/EVEN・ROUND/NROUND 由来個数の MayLeak
  過剰近似 (上記疑い直す条件参照)。fullpath asm 解析の
  when/stab/compose 合流・入れ子ループ内 asm の反復
  不変性の未知化 (誤拒否方向)、ユーザー呼出介在・
  推移的 asm 呼出の常時リセット未証明、動的点番号の
  Zone 0 計上なし。
- 既知スロットの論理同一性そのものは追跡しない
  (may-write 弱化の代償)。スタック効果が証明できない
  raw、保持上限超過等も不変。UNINTEGRATED 3件は FAIL
  表示を継続する。K05 完了とは主張しない。

## 変更ファイル

- `kit/patched/fullpath.py` (出口種類別ギャップ合流、
  while/for ヘッダモデル、短絡対応の直線列遷移、
  for 入口の init+条件化、反復不変性判定)
- `modify/test_compiler33_k05.py` (新規)、
  `modify/test_compiler32_k05.py` (旧期待追随2件)
- `spec/truesharp-spec-7.1.0-rc1-draft.md` (変更履歴32)、
  `modify/modify-profile.md` (追随)
- 本報告 `reports/compiler33-residual.md`
- STATUS.md / README.md / ZIP / Lean 生成表 / `ga-lean/` は
  編集していない (統合側で追随のこと)。push もしていない。
