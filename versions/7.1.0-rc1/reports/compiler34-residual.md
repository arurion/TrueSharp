# TrueSharp 7.1.0-rc1 compiler34: K05 残FAIL縮小 (系統A)

日付: 2026-12-20 (JST)。作業場
`~/workspace/projects/truesharp/7.1.0-rc1/`。
対象は compiler33 残FAILのうち「ユーザー呼出介在・
推移呼出の常時リセット証明」である。全戻り経路で直接
asm 関数を呼ぶ推移呼出 (呼出先が loop=1／ZP=[1,1,1]／
丸め RTG を保証する形) を成分ごとの関数要約として証明し、
証明できない成分は従来の may 合流のまま残した。入口
loop=1・入口丸めモードの仮定のような保証弱化はして
いない。tz_*・注釈なし素通りは現裁定どおり FAIL 維持
である。
GA・完了・凍結宣言はしていない。ZIP 再梱包・push・統合
回帰・STATUS／README 追随・Lean 生成表の再生成／sync は
統合側に委ねる (本弾では触れていない。並行系統の
`ga-lean/` にも触れていない)。仕様編集に伴い Lean
生成表は stale である。rc64 凍結版は不変である (凍結 ZIP
SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認)。

## 選定理由

- compiler32 で推移呼出を may 合流へ是正した際、全経路で
  リセットする呼出先まで一律 may になったため、均衡形が
  誤拒否されていた (`g() { return f(); }` の下の SHP
  1点形・RTG 形 ODD が TH115、是正前に実測)。compiler33
  の出口種類別合流・ヘッダモデル・短絡モデルがそのまま
  呼出先本体の評価に使えるため、同じ枠で要約証明が閉じる。
- 要約は成分 (loop／ZP0-2／丸め) ごとに「全戻り経路で
  定数」「全戻り経路で入口保持」「may 合流」の3値であり、
  証明できない成分は従来の may 合流と同一である。したがって
  誤拒否は増えず (呼出側 loop=1 の条件付き推移呼出の受理
  ガード形で固定)、安全側の判定 (条件付き・短絡右辺・
  ループ本体／update のみの呼出での両形 TH115) も維持される。

## 是正した部分

### 推移呼出の成分別要約証明 (fullpath)

- `_asm_refine_fn_summaries`: may 関数 (直接 asm を含まず
  推移的に直接 asm 関数へ到達し得る関数) の本体を
  `_asm_seq_exits` で未知・代替 (loop=2／ZP=0／ROFF)・
  リセット (loop=1／ZP=[1,1,1]／RTG) の3入口状態から
  評価し、fallthrough と return の出口を合流する。
  モデル化された遷移は成分ごとに「自身・定数・may 合流・
  未知」のいずれかへしか移らず、may 本体には asm ブロック
  が無いため成分間相互作用もない。よって3出力から成分
  要約が一意に決まる: 未知入口から既知値が出れば全戻り
  経路でその定数、代替→代替かつリセット→リセットなら
  入口保持、代替→未知かつリセット→リセットなら may 合流。
  それ以外 (when/stab/compose・解析不能構造は全出力未知化
  する) は証明なしとして従来成分を保持する。
- 要約は単調に精緻化するだけ (may → 定数／入口保持、
  成分ごとに高々1回) ため、呼出元への作業リスト伝播は
  逆順定義・2段推移でも終了する (再帰自体は TH019 で
  別途診断される)。精緻化は現在の健全な過大近似に対して
  のみ受け入れる。
- 呼出箇所 (`_asm_gap_token`) は要約を成分ごとに適用する。
  短絡右辺・while/for ヘッダ・ループ本体 prefix/suffix の
  反復不変性判定は既存モデルがそのまま要約呼出を扱う
  (短絡右辺の常時証明 g は実行前状態と合流して may 化、
  while 条件の g は出口状態を固定、毎反復 g で戻る入口
  loop=1 は出口 loop=2 でも不変)。
- return 後の到達不能な asm 呼出だけを持つ関数は入口保持
  と証明され、証明済み loop=2 が保持される (SHP 2点形
  受理・1点形 TH115)。
- 安全側でない既存受理は今回の調査範囲では見つからな
  かった。条件付き推移呼出・短絡右辺・while 本体のみ・
  for update のみの呼出、呼出側短絡右辺の常時証明呼出は
  いずれも従来どおり両形／均衡形 TH115 であることを
  新規テストで固定した。

## 生成バイトの変化と不変範囲 (実測)

`compile_source` の `font_bytes` の SHA-256 先頭16桁で
測った。fullpath 側は診断・twilight 計上の変化のみで
生成列そのものは変えない。tsc / storage_plan は触れて
いない (MayLeakAsm 保護列の分類は従来どおり保守側)。

- 変化 (受理化で生成が通る是正そのもの):
  g 常時 + SHP 1点形 `7627f8894bd8f9f1`、
  while 条件 g + SHP 1点形 `0ebcc973435a9eef`
  (いずれも compiler33 時点は TH115 で生成なし)。
- 不変 (分類不変形、compiler33 時点ハッシュと一致):
  条件付き g + 呼出側 loop=1 + SHP 1点形
  `ccd2fe34285c09bd`、純粋関数 + SHP 2点形
  `3bfd97d5bf521011`、scalar while + SHP 2点形
  `4b6b7f6d0ce8ebb2`。
- twilight 計上のみ精緻化する形 (SZP2=0 → g 常時 →
  SHP 5点): 計上 6→0 へ下がるが font_bytes は
  `002400c57b11ad4a` で compiler33 時点と一致する
  (条件付き g では安全側計上 6 を維持)。

新規テストは上記ハッシュ6件を固定する。

## 是正しなかった部分と疑い直す条件

- 証明できない推移呼出 (条件付き・短絡右辺・while 本体
  のみ・for update のみの asm 呼出、呼出先本体内の
  when/stab/compose・解析不能構造): may 合流のまま。
  疑い直す条件: フェーズ実行順序込みの遷移モデルが
  入る場合 (when/stab/compose 合流と同一条件)。
- 第一 asm ブロック前の呼出による入口丸め証明:
  直接 asm 関数呼出でも第一ブロック入口は丸め未知の
  ままである (実測)。疑い直す条件: Phase 3 スカラー列と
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

- 仕様の変更履歴に 7.1.0-rc1 項目33を追加した。条項の
  新設は無く、既存規定 (5.1 E09 の定数 loop/デルタ解決と
  効果未確定の TH115、5.2 の GS 復元、3.4 の短絡評価)
  への実装追随である。MUST を含む行数は300・MUST
  出現数は423で編集前後とも不変を実測した。文面が
  動くため Lean 生成表は stale であり、再生成は統合側で
  確認すること (編集後仕様 SHA-256
  `f2790951e8f6cbf52009e929ba96adf350a32434fd690baeaf961ef981f07233`)。
- `modify/modify-profile.md` の該当段落へ是正範囲を
  追記した。

## テスト結果 (分母明記、逐次実行)

- 新規 `modify/test_compiler34_k05.py`: **44/44 PASS**
  (常時証明18件、may維持14件、恒等4件、twilight 2件、
  font_bytes ハッシュ6件。分母は本スイートのみ)。
- 旧期待追随3件: `modify/test_compiler32_k05.py` の
  「推移呼出_SHP1均衡形TH115保守」「ROFF_推移呼出_RTG形
  TH115保守」と `modify/test_compiler33_k05.py` の
  「while_cond_may呼出_SHP1_TH115保守」は本是正で受理化
  するため期待を更新した (理由コメント付き)。
- K05 関連回帰 (分母は各スイートのみで合算しない):
  `test_compiler33_k05.py` 56/56 (旧期待追随1件、上記)、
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
  不変性の未知化 (誤拒否方向)、証明できない推移呼出の
  may 合流、第一ブロック前の呼出による入口丸め未証明、
  動的点番号の Zone 0 計上なし。
- 既知スロットの論理同一性そのものは追跡しない
  (may-write 弱化の代償)。スタック効果が証明できない
  raw、保持上限超過等も不変。UNINTEGRATED 3件は FAIL
  表示を継続する。K05 完了とは主張しない。

## 変更ファイル

- `kit/patched/fullpath.py` (推移呼出の成分別要約証明、
  呼出箇所への要約適用)
- `modify/test_compiler34_k05.py` (新規)、
  `modify/test_compiler32_k05.py` (旧期待追随2件)、
  `modify/test_compiler33_k05.py` (旧期待追随1件)
- `spec/truesharp-spec-7.1.0-rc1-draft.md` (変更履歴33)、
  `modify/modify-profile.md` (追随)
- 本報告 `reports/compiler34-residual.md`
- STATUS.md / README.md / ZIP / Lean 生成表 / `ga-lean/` は
  編集していない (統合側で追随のこと)。push もしていない。
