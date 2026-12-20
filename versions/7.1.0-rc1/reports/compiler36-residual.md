# TrueSharp 7.1.0-rc1 compiler36: K05 残FAIL縮小 (系統A)

日付: 2026-12-20 (JST)。作業場
`~/workspace/projects/truesharp/7.1.0-rc1/`。
対象は compiler35 残FAILのうち「when/stab/compose
合流」である。合法配置の when は Phase 4（被補間点
では Phase 5 Post-IP）、stab は Phase 7 で実行され、
Phase 3 の全 asm ブロックと Phase 3 出口の
RestoreDefaultGS より後であり（仕様 5.3）、compose
はグリフ構造の宣言で当該グリフの命令列には何も
出さない。生成側のスカラー列も三者を読み飛ばすため
挟まれた raw ブロック同士は生成列では既に隣接して
いる。したがって Phase 3 の loop/ZP/丸め状態に
対する三者の遷移は恒等であり、その恒等遷移を
ギャップモデルへ入れることで均衡形の誤拒否を
縮小した。入口 loop=1・入口丸めモードの仮定の
ような保証弱化はしていない。tz_*・注釈なし素通りは
現裁定どおり FAIL 維持である。
GA・完了・凍結宣言はしていない。ZIP 再梱包・push・
統合回帰・STATUS／README 追随・Lean 生成表の
再生成／sync は統合側に委ねる（本弾では触れて
いない。並行系統の `ga-lean/` にも触れていない）。
仕様編集に伴い Lean 生成表は stale である。rc64
凍結版は不変である（凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認）。

## 選定理由

- 従来は文レベル asm 解析のギャップモデル
  （`_asm_seq_exits`）が when/stab/compose 文を
  未モデル構造として全出口を未知化していたため、
  証明済み loop=2 のブロックと均衡な SHP 2点
  ブロックの間にこれらがテキスト上挟まるだけで、
  均衡形もリーク形（SHP 1点）も一律 TH115 だった
  （是正前に実測。RTG 下 ODD 均衡形、SZP2=0 下の
  Zone 0 計上形も同様）。
- 候補のうち SROUND 追跡は period/phase の文面
  一意化が前提で、入口 loop/入口丸め依存は入口状態
  の仮定なしには閉じない（第一ブロック前の呼出に
  よる RTG 証明は、Phase 3 スカラー列と asm
  ブロックの実行順序の文脈別証明が前提）。一方
  when/stab/compose は仕様 5.3 のフェーズ順序その
  ものが証明であり、新たな前提を置かない。
- 安全側でない既存受理は今回の調査範囲では
  見つからなかった。リーク形・条件付きリセット
  合流・ROFF 下 ODD・SROUND 下 ODD・入口依存形は
  TH115 維持をテストで固定した。

## 是正した部分

### when/stab/compose 文の恒等遷移 (fullpath)

- `_asm_seq_exits` で when（括弧ヘッダ＋波括弧
  スパン）・stab（波括弧スパン）・compose
  （括弧スパン＋任意の `;`）の文全体を読み飛ばし、
  loop/ZP/丸め状態を変えずに継続する。スパンが
  解析できない場合は従来どおり全出口を未知化する。
  stray else の未知化も従来どおりである。
- これにより、ブロック間ギャップだけでなく、
  ループ入口前・単一/入れ子ループ内ブロックへの
  到達・Shift/直接 asm 関数呼出との組合せ・推移
  呼出要約（`_asm_refine_fn_summaries`）でも同じ
  恒等遷移が合成される。tsc / storage_plan は
  触れていない（raw 文列には phase 文は現れず、
  連続 raw の持ち越し分類と一致する）。
- 違法配置は受理にならない。compute/control 内
  when（TH056）、prep/fn 内 when/stab（TH022）、
  複合グリフ内 when（TH032）、compute 内 stab
  （TH046）、AllowCorruptor 無し stab（TH047）、
  グリフ外 compose・when 内 asm（TH001）は配置
  診断が残る。違法配置でも Phase 3 列には生成
  されないため、均衡形の余分な TH115 だけが消え、
  リーク形の TH115 は `all_diagnostics` に残る
  ことをテストで固定した。
- asm ブロック自体が when/stab 構造内にある形
  （ブロック入口の構造進入/退出、ループ内
  セグメント、入れ子捕捉でモデルが到達しない形）
  は従来どおり未知化する。

## 生成バイトの変化と不変範囲 (実測)

`compile_source` の `font_bytes` の SHA-256 先頭16桁で
測った。fullpath 側は診断・twilight 計上の変化のみで
生成列そのものは変えない。

- 変化（受理化で生成が通る是正そのもの）:
  when 間均衡形 `4c8eaa1428e224af`、
  stab 間均衡形 `c8f7a8bdb7f6ddf3`、
  compose 間均衡形 `885cde74e7043ed2`
  （いずれも compiler35 時点は TH115 で生成なし）。
- 不変（分類不変形、compiler35 時点ハッシュと一致）:
  phase 文なし `e5ade0b7d8ad0b2c`、
  when が第一ブロック前 `8d34eceb541efad0`、
  when が全 asm 後 `8d34eceb541efad0`
  （前後で同一ハッシュなのは Phase 順序の裏付け）、
  stab が全 asm 後 `cc63a76de7bd4a50`。
- twilight 計上は ZP 成分の保持で精緻化する:
  SZP2=0 の後に when/stab を挟んだ SHP 5点形は
  計上 6 を維持し（従来は TH115）、ZP2=1 証明形は
  計上なしである。

新規テストは上記ハッシュ7件を固定する。

## 是正しなかった部分と疑い直す条件

- SROUND/S45ROUND 下・同点の ODD/EVEN、ROUND/NROUND
  由来個数: 従来どおり。疑い直す条件: super-rounding
  の丸め値・エンジン補償量が文面で一意化され、
  setter 引数の定数証明と合わせて畳み込める場合。
- 入口 loop/入口丸めモードに依存する単独 raw・単独
  ブロック、第一 asm ブロック前の呼出による入口
  丸め証明、動的・範囲外の loop/デルタ個数:
  保守的 MayLeakAsm/TH115 のまま。疑い直す条件:
  導出が生成経路ごとに分かれ、入口 GS 復元の保証が
  経路側で証明できる場合（入口 loop=1・入口 RTG は
  仮定しない）。
- 証明できない推移呼出（条件付き・短絡右辺・while
  本体のみ・for update のみの asm 呼出、呼出先
  本体内の解析不能構造）: may 合流のまま。
- 到達不能な入れ子ブロック（break/return 後の
  ブロック等）: モデルが到達しないため未知化の
  まま（誤拒否方向）。
- 非 exact MUL/DIV: 丸めが仕様で一意化される場合に
  疑い直す。
- 動的点番号の Zone 0 計上、ISECT/ALIGNPTS 等の
  ZP 参照命令の twilight 計上範囲: 従来範囲のまま
  残す。
- tz_*・注釈なし素通り: 現裁定どおり FAIL 維持。
  tz_* はゼロ多相・存在量化のため最終値型を
  一意化できず、注釈なし素通りは後方互換のため
  既定受理で `strict_types` オプトインのみ必須化
  している。疑い直す条件: tz_* は型推論側で
  存在量化を解消できる表現が入る場合、注釈なし
  素通りは後方互換を切る裁定がユーザーから出た場合。

## 仕様・Lean (K08 統合への影響)

- 仕様の変更履歴に 7.1.0-rc1 項目35を追加した。
  条項の新設は無く、既存規定（5.3 のフェーズ順序、
  5.1 E09 の定数 loop/デルタ解決と効果未確定の
  TH115）への実装追随である。MUST を含む行数は
  300・MUST 出現数は423で編集前後とも不変を
  実測した。文面が動くため Lean 生成表は stale で
  あり、再生成は統合側で確認すること（編集後仕様
  SHA-256
  `0e9a42036a40cf3dc30bddaa32dfc012d2127a725c146f021587b430f3fe2b56`）。
  変更は変更履歴の追記1項目のみで、条項本文・
  診断表・フェーズ規定には触れていないため、
  系統Bのペア集合への影響は変更履歴セグメントの
  追加分に限られる見込みである（機械確認は統合側）。
- `modify/modify-profile.md` の該当段落へ是正範囲を
  追記した。

## テスト結果 (分母明記、逐次実行)

- 新規 `modify/test_compiler36_k05.py`: **44/44 PASS**
  （恒等遷移14件、TH115維持9件、違法配置9件、
  twilight 3件、Modify ソース経路2件、
  font_bytes ハッシュ7件。分母は本スイートのみ）。
- 旧期待追随: なし（0件）。
- K05 関連回帰（分母は各スイートのみで合算しない）:
  `test_compiler35_k05.py` 52/52、
  `test_compiler34_k05.py` 44/44、
  `test_compiler33_k05.py` 56/56、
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
  `test_k06_when_modify.py` 33/33、
  `test_integration.py` 23/23、`test_integration2.py`
  39/39、`test_integration3.py` 31/31、
  `test_integration4.py` 38/38、`test_integration5.py`
  75/75、`test_k05_modify_types.py` 49/49、
  `test_modify.py` 74/74。全て終了コード0。
- kit 側（kit/patched を cwd として実行）:
  `test_promotion_e09.py` 82/82、
  `test_e03_guard.py` 失敗0件、
  `test_fail7_e16.py` 132/132、
  `test_k06_round10.py` 31/31、
  `test_k06_round9.py` 17/17、
  `test_k06_round8.py` 25/25、
  `test_k06_round7.py` 34/34、
  `test_k06_when.py`・`test_k06_stab.py`
  終了コード0で UNINTEGRATED FAIL 表示を維持、
  `test_d03_e03_shadow.py` 失敗0件、
  `test_storage_accounting.py` 24/24。
  `test_fullpath.py`・`test_fullpath2.py`・
  `test_fullpath3.py`・`test_unintegrated.py`・
  `test_k05_typecheck.py` は終了コード0で
  UNINTEGRATED FAIL 表示を維持。
- 受け入れ `kit/harness/acceptance.py` は
  PASS 31 / FAIL 0 / 全31件（他スイートと合算しない）。

## K05 残FAIL (正直に残す)

- tz_* が最終値として残る経路（ゼロ多相・存在量化。
  現裁定のまま）。
- 注釈なし素通り（後方互換のため既定受理、
  `strict_types` オプトインのみ必須化。現裁定のまま）。
- 書込み値の型が証明できない WS[]（定数・未知 RS[]
  由来・GPV/GFV 由来・異型加算等）を含む raw が
  最終値として残る経路。
- 入口 loop/入口丸めモード依存の単独 raw・ブロック・
  第一ブロック前の呼出による入口丸め未証明・動的
  個数の loop/デルタ・非 exact MUL/DIV・SROUND 下/
  同点の ODD/EVEN・ROUND/NROUND 由来個数の MayLeak
  過剰近似（上記疑い直す条件参照）。fullpath asm
  解析の到達不能な入れ子ブロックの入口証明の未知化
  （誤拒否方向）、証明できない推移呼出の may 合流、
  動的点番号の Zone 0 計上なし。
- 既知スロットの論理同一性そのものは追跡しない
  （may-write 弱化の代償）。スタック効果が証明
  できない raw、保持上限超過等も不変。UNINTEGRATED
  3件は FAIL 表示を継続する。K05 完了とは主張しない。

## 変更ファイル

- `kit/patched/fullpath.py`（`_asm_seq_exits` の
  when/stab/compose 恒等遷移、関連コメント追随）
- `modify/test_compiler36_k05.py`（新規）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴35）、
  `modify/modify-profile.md`（追随）
- 本報告 `reports/compiler36-residual.md`
- STATUS.md / README.md / ZIP / Lean 生成表 /
  `ga-lean/` は編集していない（統合側で追随のこと）。
  push もしていない。
