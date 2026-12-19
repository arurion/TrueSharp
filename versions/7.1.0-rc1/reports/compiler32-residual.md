# TrueSharp 7.1.0-rc1 compiler32: K05 残FAIL縮小 (系統A)

日付: 2026-12-20 (JST)。作業場
`~/workspace/projects/truesharp/7.1.0-rc1/`。
対象は compiler31 残FAILのうち、誤拒否・安全側でない受理を
生まずに縮小できる範囲である。候補1（ブロック跨ぎ丸め
モード追跡）と候補2（asm ブロックを含まない制御構造を
挟んだ合流・else-if 連鎖の合流）の両方を実装した。
入口 loop=1・入口丸めモードの仮定のような保証弱化は
していない。tz_*・注釈なし素通りは現裁定どおり FAIL
維持である（理由と疑い直す条件は後述）。
GA・完了・凍結宣言はしていない。ZIP 再梱包・push・統合
回帰・STATUS／README 追随・Lean 生成表の再生成／sync は
統合側に委ねる（本弾では触れていない。並行系統の
`ga-lean/` にも触れていない）。仕様編集に伴い Lean
生成表は stale である。rc64 凍結版は不変である（凍結 ZIP
SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認）。

## 選定理由

- 候補1: fullpath asm 状態は既に (loop, ZP) の成分ごと
  合流基盤があり、round 成分の追加は同じ合流・ギャップ
  遷移に乗る。生成列側の根拠も確認できた: 丸め setter を
  発行するのは RestoreDefaultGS（RTG）と asm ブロック
  自身のみで、スカラー列・共有ヘルパ・幾何列は発行
  しない。Shift リセット列は SZPS 1／SLOOP 1 のみで
  丸めモードを戻さないため、Shift 介在では round を
  持ち越す（loop/ZP だけリセット）。直接 asm 関数呼出は
  入口／出口 RestoreDefaultGS が RTG を再発行するため
  round=RTG へリセットする。文脈入口モードは仮定しない
  （setter 無し第一ブロックの ODD は TH115 のまま。
  Modify 入口の不確実性を避けるため、入口 RTG 証明には
  踏み込まなかった）。
- 候補2: ギャップ遷移の各成分は「自身・定数・未知」の
  いずれかへしか移らない（Shift／asm 呼出リセットと
  合流のみ）ため、枝内トークンを両枝分評価して成分ごと
  合流する判定が安全に閉じる。while/for も入口と本体
  出口の合流で閉じる（入口と1回通過で一致した成分は
  不動点）。else-if 連鎖は else 枝としての再帰評価で
  同じ枠に乗る。
- あわせて tsc／storage_plan 複写の raw 文間にも同じ
  round 持ち越しを同期した（loop と同じ連鎖。介在
  スカラー文と共有ヘルパは丸め setter を発行しない）。
  三者（tsc／storage_plan／fullpath）の判定を揃えるため
  である。

## 是正した部分

### ブロック跨ぎ丸めモード追跡 (fullpath)

- asm 状態を (loop, ZP, round) へ拡張した
  (`_ASM_STATE_INIT` の round は未知、
  `_ASM_STATE_RESET` は loop=1／ZP=[1,1,1]／round=RTG)。
  合流は成分ごと、while/for の asm ブロック不動点判定は
  round 含む完全一致、`_asm_stack_effect` は
  `entry_round` を受け `exit_round` を返す。
- ギャップ遷移: Shift は loop/ZP のみリセットし round
  持ち越し、直接 asm 関数呼出は全成分リセット
  （round=RTG）、スカラー・幾何・非 asm 呼出は不変。
- SROUND／S45ROUND はブロック内でモード未知へ戻す
  （従来どおり）。period/phase/threshold 追跡は残す。

### raw 文間丸めモード持ち越し (tsc / storage_plan)

- `_raw_may_leak_state` が (may_leak, exit_loop,
  exit_round) を返し、`may_leak_fns` と複写
  `_derive_may_leak_fns` が出口 loop と同じ連鎖で出口
  丸めモードを持ち越す。ユーザー呼出・幾何 shift・
  入れ子 raw・未知文で連鎖は切れる。関数入口モードは
  仮定しない。

### asm 無し制御構造・else-if 連鎖の合流 (fullpath)

- ギャップ遷移を、完全なトークン列については条件付き
  遷移の再帰評価へ替えた (`_asm_gap_seq`)。if/else・
  else-if 連鎖・else 無し skip 経路・入れ子・while/for
  （入口と本体出口の合流）を成分ごと合流する。構造
  ヘッダ片（進入時）は従来の線形走査のままである。
- while/for ヘッダ内の Shift・asm 関数呼出は未知のまま
  残す（ヘッダは反復ごとと出口で再評価され、for
  ヘッダのどの部分が最後に実行されたかをモデル化して
  いないため）。when／stab／compose、return／break／
  continue を含むギャップも未知のままである。

### 推移的 asm 関数呼出介在の是正 (安全側でない食い違い)

調査の過程で、既存のギャップ遷移が直接 asm 関数呼出
だけを GS リセットとみなし、asm 関数を呼ぶ通常関数
介在では証明済み状態を保持していたことを実測で確認し
是正した。

- 実測（是正前）: 証明済み loop=2 の後、`g()`（内部で
  直接 asm 関数 `f()` を呼ぶ）介在で SHP 2点形を受理し
  均衡な1点形を TH115 にしていた。実行時は `f` 出口の
  RestoreDefaultGS で loop=1 のため、2点形は1残留する
  リーク形である。
- 是正: asm 関数へ推移的に到達し得る関数の呼出は
  「リセットしたかもしれない」として入口状態とリセット
  状態（loop=1／ZP=[1,1,1]／round=RTG）を成分ごと
  合流させる。条件付き呼出でも安全側である。直接 asm
  関数呼出は従来どおり常時リセット。両形とも TH115 に
  なるのが正しい保守側であり、均衡形の受理化（常時
  リセット証明）は残す（疑い直す条件: 全経路で asm
  呼出が実行されることの証明を入れる場合）。

## 生成バイトの変化と不変範囲 (実測)

二項右辺で raw 関数を呼ぶ形で `sha256(repr(payload))`
を測った。

- 変化（保護列が外れる是正そのもの）: raw 跨ぎ
  ROFF+ODD 均衡 `8c45845f…`→`0af53725…`、decl 介在
  `b9b8217e…`→`216b64f3…`。
- 不変（分類不変形、compiler31 時点ハッシュと一致）:
  SROUND 跨ぎ `1d37a818…`、単独 ODD `39c39d89…`。
- fullpath 診断変化: ROFF 跨ぎ ODD 均衡形（Shift／幾何／
  制御介在・両枝 ROFF 合流・fn／prep 文脈含む）、
  asm 無し制御介在の scalar／両枝 Shift／else-if 全枝
  Shift 形、両枝 asm 呼出介在形が受理化。片枝 Shift・
  枝不一致・SROUND 跨ぎ・while Shift・ヘッダ asm 呼出・
  break 介在は TH115 のまま。推移呼出介在はリーク形が
  TH115 化（安全側変化）。ZP 合流形は scalar 介在で
  twilight 要求 6 を計上、両枝 Shift で計上なし、片枝
  Shift で未知として安全側計上する。fullpath 側は診断・
  計上の変化のみで生成列は変えない。

新規テストは上記 payload ハッシュ4件を固定する。分類が
変わる形以外で生成バイトが変わる経路は無い（保護列・
scratch 計上は MayLeak 集合からのみ決まり、集合の変化は
上記分類変化の形に限る）。

## 是正しなかった部分と疑い直す条件

- 入口 loop／入口丸めモードに依存する単独 raw・単独
  ブロック、動的・範囲外の loop/デルタ個数: 保守的
  MayLeakAsm／TH115 のまま。疑い直す条件: 導出が生成
  経路ごとに分かれ、入口 GS 復元の保証が経路側で証明
  できる場合（入口 loop=1・入口 RTG は仮定しない）。
- 非 exact MUL/DIV: 丸めが仕様で一意化される場合に
  疑い直す。
- SROUND／S45ROUND 下・同点の ODD/EVEN、ROUND/NROUND
  由来個数: 従来どおり。SROUND の period/phase/
  threshold 追跡は残す（疑い直す条件: super-rounding
  の丸め値が文面で一意化され、setter 引数の定数証明と
  合わせて畳み込める場合）。
- when／stab／compose 合流、リセットを含む while/for
  ヘッダ、ギャップ内 return／break／continue: 未知化の
  まま（誤拒否方向）。疑い直す条件: when 等はフェーズ
  実行順序込みの遷移モデルが入る場合、ヘッダは再評価
  位置（for の init／cond／update 区別）をモデル化する
  場合、break はループ出口への中間状態合流を入れる場合。
- 推移的 asm 呼出の常時リセット証明（均衡形の受理化）:
  上記のとおり残す。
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

- 仕様の変更履歴に 7.1.0-rc1 項目31を追加した。条項の
  新設は無く、既存規定（5.1 E09 の定数 loop/デルタ解決と
  効果未確定の TH115、5.2 の GS 復元）への実装追随で
  ある。MUST を含む行数は300・MUST 出現数は423で編集
  前後とも不変を実測した。文面が動くため Lean 生成表は
  stale であり、再生成は統合側で確認すること（編集後
  仕様 SHA-256
  `8a1cb073bb2cdc7f509b329bf84aa6448c9e7facddc935b3fd1ce4ad37e4949e`）。
- `modify/modify-profile.md` の該当段落へ是正範囲を
  追記した。

## テスト結果 (分母明記、逐次実行)

- 新規 `modify/test_compiler32_k05.py`: **56/56 PASS**
  (may_leak_fns round 持ち越し11件、payload ハッシュ
  4件、ブロック跨ぎ round 14件、制御合流18件、
  twilight 3件、推移呼出6件。分母は本スイートのみ)。
- 旧期待追随1件: `modify/test_compiler30_k05.py` の
  「制御介在未知TH115」（scalar のみ if 介在で SHP 2点形
  を TH115 と固定）は本是正で受理化するため「制御介在
  scalar合流受理」へ期待を更新した（理由コメント付き）。
- K05 関連回帰 (分母は各スイートのみで合算しない):
  `test_compiler31_k05.py` 65/65、
  `test_compiler30_k05.py` 52/52 (旧期待追随1件、上記)、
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
  when/stab/compose 合流・リセットを含む while/for
  ヘッダ・ギャップ内 break/return の合流未知化 (誤拒否
  方向)、推移的 asm 呼出の常時リセット未証明、動的
  点番号の Zone 0 計上なし。
- 既知スロットの論理同一性そのものは追跡しない
  (may-write 弱化の代償)。スタック効果が証明できない
  raw、保持上限超過等も不変。UNINTEGRATED 3件は FAIL
  表示を継続する。K05 完了とは主張しない。

## 変更ファイル

- `kit/patched/fullpath.py` (asm 状態へ round 成分追加、
  ギャップ条件付き遷移評価・else-if 合流、推移的 asm
  呼出の may-reset 合流)
- `kit/patched/tsc.py` (raw 文間丸めモード持ち越し)
- `modify/storage_plan.py` (同複写の同期)
- `modify/test_compiler32_k05.py` (新規)、
  `modify/test_compiler30_k05.py` (旧期待追随1件)
- `spec/truesharp-spec-7.1.0-rc1-draft.md` (変更履歴31)、
  `modify/modify-profile.md` (追随)
- 本報告 `reports/compiler32-residual.md`
- STATUS.md / README.md / ZIP / Lean 生成表 / `ga-lean/` は
  編集していない (統合側で追随のこと)。push もしていない。
