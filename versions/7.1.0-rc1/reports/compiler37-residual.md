# TrueSharp 7.1.0-rc1 compiler37: K05 残FAIL縮小 (系統A)

日付: 2026-12-20 (JST)。作業場
`~/workspace/projects/truesharp/7.1.0-rc1/`。
対象は compiler36 残FAILのうち「第一ブロック前呼出の
RTG 未証明」である。文脈 (glyph/prep/fn) の第一 asm
ブロック入口は従来常に丸め未知で、直前に直接 asm
関数呼出があっても、呼出先出口の RestoreDefaultGS
(仕様 5.5.3 節 8 項) が RTG を再発行するにも
かかわらず均衡な ODD/EVEN 形もリーク形も一律
TH115 だった。compiler36 でフェーズ実行順序の
モデルが入ったため、文脈ごとの実行順序が証明
できるようになり、本弾は第一ブロック入口の丸め
成分だけを後続ブロックと同じギャップ遷移で証明
した成分に替えた。入口 loop/入口丸めモード自体の
仮定はしていない (呼出なし・Shift のみの第一
ブロック ODD は TH115 のまま)。tz_*・注釈なし
素通りは現裁定どおり FAIL 維持である。
GA・完了・凍結宣言はしていない。ZIP 再梱包・push・
統合回帰・STATUS/README 追随・Lean 生成表の
再生成/sync は統合側に委ねる (本弾では触れて
いない。並行系統の `ga-lean/` にも触れていない)。
仕様編集に伴い Lean 生成表は stale である。rc64
凍結版は不変である (凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認)。

## 選定理由

- compiler34/35 の疑い直す条件は「Phase 3 スカラー列と
  asm ブロックの実行順序が文脈ごとに証明できる場合」
  で、compiler36 の when/stab/compose 恒等遷移が
  その証明 (合法 when は Phase 4、stab は Phase 7、
  compose は構造宣言、幾何文は Phase 2、スカラー列は
  ソース順に Phase 3 で asm とインターリーブ) を
  既にモデルへ入れている。残る作業は第一ブロック
  入口で証明済み丸め成分を捨てている箇所
  (`_asm_block_entry` の first 分岐) の是正だけである。
- 候補のうち SROUND 追跡は period/phase の文面
  一意化が前提、入口 loop/入口丸め依存の単独
  ブロックは入口状態の仮定なしには閉じず、非 exact
  MUL/DIV・ROUND/NROUND は丸め/エンジン補償量の
  一意化が前提、動的点番号 Zone 0 計上・保持上限
  超過・型証明不能 WS[] は本弾の範囲では安全に
  閉じない。第一ブロック前呼出は既存モデルの合成
  だけで閉じる。
- 安全側でない既存受理は今回の調査範囲では
  見つからなかった。条件付き・短絡右辺・ループ
  本体のみ・for update のみの呼出、may 推移呼出、
  別文脈の呼出、return 後のブロック、呼出後の
  ROFF/SROUND 上書きは TH115 維持をテストで固定
  した。定数式位置 (tape 長・幾何添字) や when 腕内
  の呼出は配置/型診断 (TH044/TH014) が残り受理には
  ならないことも固定した。

## 是正した部分

### 第一ブロック入口の丸め成分 (fullpath)

- `_asm_block_entry` の first 分岐で、loop/ZP は
  従来どおり INIT (1/[1,1,1]: スカラーコードは
  書かず、幾何 SLOOP バッチは消費され、Shift/asm
  関数呼出はリセットする) のまま、丸め成分だけを
  INIT から評価したギャップ遷移
  (`_asm_gap_transition`: 出口種類別合流・短絡
  may 合流・while/for ヘッダ区別・when/stab/compose
  恒等遷移・推移呼出要約) の証明済み成分に替えた。
  構造進入 (if/else/while/for) の記録済み入口・
  ヘッダ状態も同じ遷移で評価済みのものを使う。
- これにより、全経路が実行する直接 asm 関数呼出
  (裸呼出・compute 内・両枝・条件式・短絡左辺・
  引数内・while 条件/本体・for init・入れ子
  ループ内・fn/prep 内) と、丸め成分が定数 RTG と
  証明できる推移呼出は第一ブロック入口を RTG に
  固定し、均衡な ODD/EVEN 形が受理化する。出口
  状態にも伝播するため、呼出→均衡ブロック→ODD
  ブロックの第二ブロックも証明できる。
- 証明できない形は従来どおり丸め未知である。
  条件付き呼出後の合流、then 枝呼出と else 枝
  ブロック、短絡右辺、while 本体のみ/for update
  のみの呼出 (ゼロ反復・初回本体前では未実行)、
  may 推移呼出、純粋関数呼出、別グリフ/prep の
  呼出 (文脈を跨がない)、return 後などギャップ
  モデルが到達しないブロック (fallthrough 不在) は
  TH115 を維持する。呼出後に ROFF/SROUND ブロックが
  上書きする形も従来どおりである。
- tsc / storage_plan は触れていない。raw 列側の
  入口丸めは従来どおり未知として MayLeakAsm に
  倒れ、保護列・ピーク計上は安全側のままである
  (生成列は変えない)。

## 生成バイトの変化と不変範囲 (実測)

`compile_source` の `font_bytes` の SHA-256 先頭16桁で
測った。fullpath 側は診断・出口状態の変化のみで
生成列そのものは変えない。

- 変化 (受理化で生成が通る是正そのもの):
  呼出→ODD `4ee2b58cd02eb713`、
  推移呼出→ODD `0ea53a37be64596f`、
  prep 呼出→ODD `092022911287f401`、
  fn 呼出→ODD `17edf716c12b0d9f`
  (いずれも compiler36 時点は TH115 で生成なし)。
- 不変 (分類不変形、compiler36 時点ハッシュと一致):
  呼出→SHP 1点 `50628dbfc8951d43`、
  呼出なし SHP 1点 `a3b67c187929913b`、
  RTG ブロック→ODD `41a41b935054fbc0`、
  呼出→when→SHP 1点 `7b1b1c0ae0c81e99`。

新規テストは上記ハッシュ8件を固定する。

## 是正しなかった部分と疑い直す条件

- 入口 loop/入口丸めモードに依存する単独 raw・単独
  ブロック (呼出なし第一ブロック含む)、動的・範囲外
  の loop/デルタ個数: 保守的 MayLeakAsm/TH115 の
  まま。疑い直す条件: 導出が生成経路ごとに分かれ、
  入口 GS 復元の保証が経路側で証明できる場合
  (入口 loop=1・入口 RTG は仮定しない)。prep 呼出
  から glyph 第一ブロックへの文脈跨ぎ証明も同じ
  条件で残す。
- SROUND/S45ROUND 下・同点の ODD/EVEN、ROUND/NROUND
  由来個数: 従来どおり。疑い直す条件: super-rounding
  の丸め値・エンジン補償量が文面で一意化され、
  setter 引数の定数証明と合わせて畳み込める場合。
- 証明できない推移呼出 (条件付き・短絡右辺・while
  本体のみ・for update のみの asm 呼出、呼出先
  本体内の解析不能構造): may 合流のまま。
- 到達不能な入れ子ブロック (break/return 後の
  ブロック等): モデルが到達しないため未知化の
  まま (誤拒否方向)。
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

- 仕様の変更履歴に 7.1.0-rc1 項目36を追加した。
  条項の新設は無く、既存規定 (5.3 のフェーズ順序、
  5.5.3 節 8 項の出口 RestoreDefaultGS、5.1 E09 の
  定数 loop/デルタ解決と効果未確定の TH115) への
  実装追随である。MUST を含む行数は300・MUST
  出現数は423で編集前後とも不変を実測した。
  文面が動くため Lean 生成表は stale であり、
  再生成は統合側で確認すること (編集後仕様
  SHA-256
  `767e475df3ae2b738be6ce93aebad5582ab2d33106d77ad91e5cea5ff8a86795`)。
  変更は変更履歴の追記1項目のみで、条項本文・
  診断表・フェーズ規定には触れていないため、
  系統Bのペア集合への影響は変更履歴セグメントの
  追加分に限られる見込みである (機械確認は統合側)。
- `modify/modify-profile.md` の該当段落へ是正範囲を
  追記した。

## テスト結果 (分母明記、逐次実行)

- 新規 `modify/test_compiler37_k05.py`: **56/56 PASS**
  (RTG証明23件、TH115維持18件、違法配置4件、
  Modify ソース経路3件、font_bytes ハッシュ8件。
  分母は本スイートのみ)。
- 旧期待追随: なし (0件)。
- K05 関連回帰 (分母は各スイートのみで合算しない):
  `test_compiler36_k05.py` 44/44、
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
- kit 側 (kit/patched を cwd として実行):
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
  PASS 31 / FAIL 0 / 全31件 (他スイートと合算しない)。

## K05 残FAIL (正直に残す)

- tz_* が最終値として残る経路 (ゼロ多相・存在量化。
  現裁定のまま)。
- 注釈なし素通り (後方互換のため既定受理、
  `strict_types` オプトインのみ必須化。現裁定のまま)。
- 書込み値の型が証明できない WS[] (定数・未知 RS[]
  由来・GPV/GFV 由来・異型加算等) を含む raw が
  最終値として残る経路。
- 入口 loop/入口丸めモード依存の単独 raw・ブロック・
  動的個数の loop/デルタ・非 exact MUL/DIV・
  SROUND 下/同点の ODD/EVEN・ROUND/NROUND 由来
  個数の MayLeak 過剰近似 (上記疑い直す条件参照)。
  fullpath asm 解析の到達不能な入れ子ブロックの
  入口証明の未知化 (誤拒否方向)、証明できない
  推移呼出の may 合流、動的点番号の Zone 0 計上なし。
- 既知スロットの論理同一性そのものは追跡しない
  (may-write 弱化の代償)。スタック効果が証明
  できない raw、保持上限超過等も不変。UNINTEGRATED
  3件は FAIL 表示を継続する。K05 完了とは主張しない。

## 変更ファイル

- `kit/patched/fullpath.py` (`_asm_block_entry` の
  first 分岐で丸め成分をギャップ遷移の証明済み
  成分へ、関連コメント追随)
- `modify/test_compiler37_k05.py` (新規)
- `spec/truesharp-spec-7.1.0-rc1-draft.md` (変更履歴36)、
  `modify/modify-profile.md` (追随)
- 本報告 `reports/compiler37-residual.md`
- STATUS.md / README.md / ZIP / Lean 生成表 /
  `ga-lean/` は編集していない (統合側で追随のこと)。
  push もしていない。
