# TrueSharp 7.1.0-rc1 compiler35: K05 残FAIL縮小 (系統A)

日付: 2026-12-20 (JST)。作業場
`~/workspace/projects/truesharp/7.1.0-rc1/`。
対象は compiler34 残FAILのうち「入れ子ループ内 asm の
反復不変性」である。最外ループ全体を記録済み head 状態
から出口種類別モデルで評価し、対象ブロック入口の全反復
合流を捕捉して不動点で判定することで、均衡形の誤拒否を
縮小した。入口 loop=1・入口丸めモードの仮定のような
保証弱化はしていない。tz_*・注釈なし素通りは現裁定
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

- compiler33 で単一ループの反復不変性を合成したが、
  入れ子ループでは入口を未知化していたため、均衡形
  (loop=1 の SHP 1点、証明済み loop=2 を消費して
  loop=2 へ戻す形、RTG 下の ODD 形) もリーク形も
  一律 TH115 だった (是正前に実測)。
- 出口種類別モデル (`_asm_seq_exits` /
  `_asm_loop_exits`) は内側 head・外側 suffix/prefix・
  break/continue/return・for update・cond 再評価・
  分岐合流・短絡 may リセット・別 asm ブロック・
  Shift・asm 関数呼出を既に合成できるため、最外
  ループ全体の評価で対象ブロック入口を捕捉する形で
  同じ枠のまま閉じる。when/stab/compose 合流や
  SROUND 追跡のようなフェーズ順序・文面一意化の
  前提を新たに置かない。
- 未モデル構造・head 未記録・モデルが到達しない
  ブロックは従来どおり未知化し、条件付きリセット・
  suffix／外側 suffix での状態変更等の反復間変化形は
  両形 TH115 を維持するため、誤拒否は増えず安全側
  判定も弱まらない。安全側でない既存受理は今回の
  調査範囲では見つからなかった (下記 TH115 維持形で
  固定)。なお同一文脈キーで別 body の head を使う
  可能性があった箇所は、body 同一性を確認してから
  head を使うよう安全側に締めた。

## 是正した部分

### 入れ子ループ内 asm の反復不変性 (fullpath)

- `_asm_nested_loop_entry`: 対象ブロックの最外ループ
  (path 上の最初の while/for) の外側は文脈実行ごとに
  高々1回しか実行されず再進入もしないため、ブロック
  への到達はすべて最外ループ実行内で生成される。
  最外ループを記録済み head 状態 (for init 後・cond
  前) から `_asm_loop_exits` で評価し、対象ブロック
  (トークン同一性で特定) への到達ごとに入口状態を
  成分ごと合流して捕捉する。既知の捕捉成分は全ての
  モデル到達が一致する成分である。
- `_asm_seq_exits` / `_asm_loop_exits` に任意の capture
  を追加した。対象ブロックでは捕捉入口を記録し、
  呼出側が現在の合流入口で証明した出口状態で継続
  する。呼出側は捕捉入口を合流して再解析し、安定
  するまで繰り返す (変化のたびに成分が未知化する
  ため高々5回で安定)。判定は出口と合流入口が一致
  する不動点でのみ行われるため、捕捉入口と食い違う
  出口で後続到達を計算しても、合流による未知化と
  再計算で吸収される。
- 未モデル構造 (when/stab/compose・解析不能な
  ヘッダ／本体・head 固定点非収束) が最外ループ内
  のどこかにある場合と、モデルがブロックへ到達
  しない場合 (break／return 後等の到達不能形) は
  捕捉を捨てて未知入口とし、従来判定を維持する。
- 三重ループ、入れ子 for、if/else/else-if 内、
  break 後、内側／外側 cond の asm 呼出、prefix／
  suffix の asm 呼出・Shift、2ブロック目、if が
  外側ループを包む形、連続する入れ子ループ、fn 内
  でも証明が働く。SHP が loop を消費して戻さない
  形 (pre SLOOP 2 + SHP 2点のみ) は2反復目から
  入口 loop=1 になるため TH115 のままである
  (実測で確認し、テストに固定)。

## 生成バイトの変化と不変範囲 (実測)

`compile_source` の `font_bytes` の SHA-256 先頭16桁で
測った。fullpath 側は診断・twilight 計上の変化のみで
生成列そのものは変えない。tsc / storage_plan は触れて
いない (MayLeakAsm 保護列の分類は従来どおり保守側)。

- 変化 (受理化で生成が通る是正そのもの):
  入れ子 SHP 1点形 `6085fed9e1d09db7`、
  pre SLOOP 2 + CONS2 形 `d329a09550abd276`、
  SZP2=0 + SHP 5点形 `e15822ebd9e7ad8c`
  (いずれも compiler34 時点は TH115 で生成なし)。
- 不変 (分類不変形、compiler34 時点ハッシュと一致):
  単一ループ SHP 1点形 `7b2b841df9fc1400`、
  自己完結入れ子ブロック `d3ebcc2a690e4f35`、
  scalar while + SHP 2点形 `4b6b7f6d0ce8ebb2`。
- twilight 計上のみ精緻化する形 (自己完結入れ子
  ブロック): 入口 ZP=[1,1,1] の証明で計上 1→0 へ
  下がるが font_bytes は上記のとおり compiler34
  時点と一致する。suffix で ZP2=0 になる形は入口
  ZP2 未知として安全側計上 6 を維持する。

新規テストは上記ハッシュ6件を固定する。

## 是正しなかった部分と疑い直す条件

- 到達不能な入れ子ブロック (break／return 後の
  ブロック等): モデルが到達しないため未知化のまま
  (誤拒否方向)。疑い直す条件: 到達不能性を出口
  種類別モデルから証明して入口判定を免除する場合。
- when／stab／compose 合流: 未知化のまま (誤拒否
  方向)。疑い直す条件: フェーズ実行順序込みの
  遷移モデルが入る場合。
- 証明できない推移呼出 (条件付き・短絡右辺・while
  本体のみ・for update のみの asm 呼出、呼出先
  本体内の when/stab/compose・解析不能構造): may
  合流のまま。疑い直す条件: フェーズ実行順序込み
  の遷移モデルが入る場合 (when/stab/compose 合流と
  同一条件)。
- 第一 asm ブロック前の呼出による入口丸め証明:
  直接 asm 関数呼出でも第一ブロック入口は丸め未知の
  ままである。疑い直す条件: Phase 3 スカラー列と
  asm ブロックの実行順序が文脈ごとに証明できる場合。
- 入口 loop／入口丸めモードに依存する単独 raw・単独
  ブロック、動的・範囲外の loop/デルタ個数: 保守的
  MayLeakAsm／TH115 のまま。疑い直す条件: 導出が生成
  経路ごとに分かれ、入口 GS 復元の保証が経路側で証明
  できる場合 (入口 loop=1・入口 RTG は仮定しない)。
- 非 exact MUL/DIV: 丸めが仕様で一意化される場合に
  疑い直す。
- SROUND／S45ROUND 下・同点の ODD/EVEN、ROUND/NROUND
  由来個数: 従来どおり。疑い直す条件: super-rounding
  の丸め値・エンジン補償量が文面で一意化され、setter
  引数の定数証明と合わせて畳み込める場合。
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

- 仕様の変更履歴に 7.1.0-rc1 項目34を追加した。条項の
  新設は無く、既存規定 (5.1 E09 の定数 loop/デルタ解決と
  効果未確定の TH115、5.2 の GS 復元、3.4 の短絡評価)
  への実装追随である。MUST を含む行数は300・MUST
  出現数は423で編集前後とも不変を実測した。文面が
  動くため Lean 生成表は stale であり、再生成は統合側で
  確認すること (編集後仕様 SHA-256
  `15f3281d36f97b60ea53cfe58f6db113bde6eee6f6958c89025b1290e170f5dd`)。
- `modify/modify-profile.md` の該当段落へ是正範囲を
  追記した。

## テスト結果 (分母明記、逐次実行)

- 新規 `modify/test_compiler35_k05.py`: **52/52 PASS**
  (不変性証明22件、TH115維持19件、twilight 5件、
  font_bytes ハッシュ6件。分母は本スイートのみ)。
- 旧期待追随1件: `modify/test_compiler33_k05.py` の
  「入れ子ループCONS2_TH115維持」は本是正で受理化
  するため期待を更新した (理由コメント付き)。
- K05 関連回帰 (分母は各スイートのみで合算しない):
  `test_compiler34_k05.py` 44/44、
  `test_compiler33_k05.py` 56/56 (旧期待追随1件、上記)、
  `test_compiler32_k05.py` 56/56、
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
  when/stab/compose 合流・到達不能な入れ子ブロックの
  入口証明の未知化 (誤拒否方向)、証明できない推移呼出の
  may 合流、第一ブロック前の呼出による入口丸め未証明、
  動的点番号の Zone 0 計上なし。
- 既知スロットの論理同一性そのものは追跡しない
  (may-write 弱化の代償)。スタック効果が証明できない
  raw、保持上限超過等も不変。UNINTEGRATED 3件は FAIL
  表示を継続する。K05 完了とは主張しない。

## 変更ファイル

- `kit/patched/fullpath.py` (入れ子ループ入口捕捉、
  出口種類別モデルへの capture 追加、head の body
  同一性確認)
- `modify/test_compiler35_k05.py` (新規)、
  `modify/test_compiler33_k05.py` (旧期待追随1件)
- `spec/truesharp-spec-7.1.0-rc1-draft.md` (変更履歴34)、
  `modify/modify-profile.md` (追随)
- 本報告 `reports/compiler35-residual.md`
- STATUS.md / README.md / ZIP / Lean 生成表 / `ga-lean/` は
  編集していない (統合側で追随のこと)。push もしていない。
