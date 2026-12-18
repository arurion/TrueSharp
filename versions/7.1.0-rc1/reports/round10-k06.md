# TrueSharp 7.1.0-rc1 round10 K06 — MayLeakAsm 保護ローワリング生成

日付: 2026-12-19 (JST)。作業場 `~/workspace/projects/truesharp/7.1.0-rc1/`。
GA/完了/凍結宣言はしない。外部出力なし。rc64 限定凍結版は不触
（ZIP SHA-256 `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を開始時・終了時とも再確認）。

## 結論

round9 残 FAIL「MayLeakAsm 保護列は peak 計上のみで、代入/二項/tape/条件
オペランドでは生成されていない」を、仕様 5.5.1/5.5.2 と照合して可能な範囲で
生成へ実装した。Standalone/Modify 共通生成（`kit/patched/tsc.py` の
`Comp`）に保護列を入れ、退避スロットは計画 scratch プールから取り、
Standalone のトークンスキャン peak は同じ列をモデル化し、Modify の peak は
生成バイト列の CFG 実測に追随する。FreeType 両ビルド実測で、
`CLEAR[]` を含む受理可能な MayLeakAsm 関数が先行オペランドを壊さないことを
確認した。

## 仕様照合（5.5.1/5.5.2 等）

受理可能な MayLeakAsm は主に `HasAsmReset`（`CLEAR[]`）を含む関数である。
リークする asm 関数自体は 5.1 E09 で `TH115`（Modify 絶対 CALL 等は
`TH073`）のままで、保護列はそれを受理可能にしない。均衡 asm
（`PUSHB[0] 1; POP[];` 等）は MayLeakAsm ではなく、保護列も追加
scratch も付けない。判定は推移閉包（MayLeak 関数を呼ぶ関数も MayLeak）。

| 文脈 | 仕様の列 | round10 生成 | scratch | peak |
|---|---|---|---|---|
| スカラー代入/初期化 RHS=MayLeak | RHS→slot→SWAP→WS | 実装 | 0 | `max(need(RHS), net+1)` |
| スカラー複合代入 RHS=MayLeak | `s_old` 退避列 | 脱糖後の二項 `s_lhs` 退避＋代入保護で等価 | 1 | 同上＋演算尾 |
| 二項 `A op B` B=MayLeak | A を `s_lhs` 退避→B→再読込→SWAP→尾 | 実装 | 1 | `max(need(A), 1+need(B))` 系 |
| tape 書込 RHS=MayLeak | `s_addr` 退避→RHS→再読込→SWAP→WS | 実装 | 1 | `max(need(idx), 1+need(RHS))` 系 |
| tape 複合 RHS=MayLeak | `s_addr`＋`s_old` 退避、旧値読込は RHS 前 | 実装 | 2 | `max(need(idx), 2+need(RHS))` 系 |
| tape 複合 idx のみ MayLeak | `s_addr` 退避列 | 実装（従来のアドレス保持列から仕様列へ） | 1 | `max(need(idx), 1+need(RHS))` 系 |
| while/for 条件=MayLeak | 条件→offset→SWAP→JROF | 実装 | 0 | `max(need(cond), net+1)` |
| Shift 変位=MayLeak | 変位先行評価（5.3） | 既存列のトリガを正確な MayLeak 集合へ是正（推移含む、均衡 asm 除外） | 既存 | 既存 |
| 多引数呼出 | 引数退避（5.5.3） | 既存（変更なし） | 既存 | 既存 |

保護列が不要な文脈（先行オペランドが無い／結果が最上段で消費される）:
`if` 条件、短絡 `&&`/`||`、単項/キャスト、return、tape 読出
（clamp 済み idx の後に base を積む）、tape 書込 idx のみ MayLeak
（アドレスは idx の後に計算）、break/continue、式文 pop、単一引数呼出。

## 実装

- `kit/patched/tsc.py`: 生 asm の MayLeak 判定（固定効果表、IF/ELSE/EIF
  深さ照合、CLEAR/CALL/動的 pop/切断 push/深さ不一致は保守的に MayLeak）、
  `may_leak_fns` 推移閉包、`expr_may_leak`、`scratch_demand`
  （呼出引数＋保護 spill の合成需要）、`Comp._spill`（計画プール＋
  `_scratch_depth` 規律、入れ子で同時生存 spill が衝突しない）、
  `_bin_tail` 共通化、`_tape_write`/`_tape_compound` 共通化、
  代入/二項/while/for 条件の保護列。
- `kit/patched/fullpath.py`: 計画に `may_leak_fns` を保持し scratch 需要へ
  伝播、ガード変換前の本体から求めた集合を生成へ渡す、Shift トリガ是正、
  トークンスキャン peak（`_expr_summary` 二項、代入/tape/while/for）を
  保護列へ整合、`fn_summary` の MayLeak を正確な集合へ（均衡 asm 関数を
  過剰に MayLeak 扱いしない）。
- `modify/generate.py`: `_GenComp` の scratch プールフック
  （不足は `TH073`）、tape 列を共通実装へ委譲、Shift トリガ是正、
  `build_plan` へ `may_leak_fns` を渡し生成側にも同じ集合を設定。
- `modify/storage_plan.py`: `scratch_demand`/`context_info`/`build_plan`
  が `may_leak_fns` を受け取り保護 spill を数える。
- 仕様最小編集: 5.2 `stabRelPeak` 実装反映括弧へ round10 の1文、
  `modify/modify-profile.md` の maxStackElements 項目へ1文。
  MUST 出現数は 299 のまま不変。rc64 仕様・凍結物は不触。

## FreeType 実測（両ビルド一致）

Standalone（`kit/patched/test_k06_round10.py`、31/31 PASS）:
左辺基準 x=64（26.6 単位、ppem16）、ShiftX 1/2/3/5px で
x=128/192/256/384。代入・二項 B・推移 wrap・複合代入・tape 書込・
tape 複合・while 条件（真/偽）・for 条件・入れ子二項の全ケースで
`codes=[]`、両ビルド一致、`storage_match` 真、未計画スロットなし。
均衡 asm は glyph バイト列が純粋関数版と同一（保護列なし）。

peak 実測: `>>`（内部 peak 64）を A、MayLeak を B とする二項＋代入は
peak 64（保護なし列なら 66）。残余 254 の下の保護代入は peak 256、
残余 255 では 257（glyph asm 自体は `TH115`）。入れ子二項は計画
scratch 2 枠（glyph_ephemeral が単一 spill 比 +1）。

Modify（`modify/test_k06_round10.py`、8/8 PASS）:
直接 API で代入 scratch 0、二項 1、推移 wrap 1、入れ子 2、
tape 複合 2、while 条件 0 を計画し、全ケース実測 peak 3・
maxStackElements 3。ソース経路では保護二項の結果で分岐する
DejaVu H の pt3 が両ビルドで +64（26.6 単位）。

round9 テスト期待値の是正（仕様正当化つき）: MayLeak 関数の代入 peak
165→164、11→10（slot を RHS の下に積まない保護列のため）。

## 回帰（逐次実行、全て exit 0）

kit/patched: test_k06_round10 31/31、test_k06_round9 17/17、
test_k06_round8 25/25、test_k06_round7 33/33、test_k06_when、
test_k06_stab、test_k06_round2、test_fullpath、test_fullpath2、
test_fullpath3（以上 exit 0、UNINTEGRATED 3 件表示は従来どおり）、
test_k05_typecheck 154/154、test_e15_residual 31/31、
test_promotion_near6 27/27、test_promotion_e09 PASS 83、
test_storage_accounting 24/24、test_d03_e03_shadow PASS 80、
test_e03_guard PASS 77、test_unintegrated PASS 33。

modify: test_k06_round10 8/8、test_k06_round9 9/9、
test_k06_round8 10/10、test_k06_round7 16/16、test_stackpeak 55/55、
test_storage_plan PASS 39、test_d03_shadow_modify PASS 78、
test_integration2 39/39、test_integration3 PASS 31、
test_modify 74/74、test_k06_round3 PASS 41、test_k06_modify PASS 56、
test_k06_when_modify PASS 33、test_round6_k06 PASS 39、
test_round8_fullpath_modify_entry 27/27（UNINTEGRATED 3 件表示）。

## 残 FAIL / 未了（正直に残す）

- リーク/未知効果 asm は `TH115`/`TH073` のまま。保護列は受理範囲を
  広げない。
- 動的 pop を含む生 asm 列は、実際は均衡でも保守的に MayLeak 扱いし
  過剰保護する（安全側）。
- `storage_plan.build_plan` を直接呼んで `may_leak_fns` を渡さない
  呼出側は保護 spill を数えない（生成経路は渡す）。
- 手組み直接 API の `hcall` に MayLeak ユーザー呼出引数が先行引数の
  後にある形は未保護（内部 stab の hcall にはユーザー呼出が無い）。
- spill/slot 番号 ≥32768 の push 幅を peak 式は 1 と仮定し、1 過小の
  可能性（従来残 FAIL）。
- `CLEAR` によるリーク和 peak の過大評価、共有ヘルパ peak 表への信頼、
  tape idx リーク/for 更新/単項・キャストのトークンスキャン近似は従来どおり。
- Modify 既存部未知 CALL 残余の未合成、`select=All` の TH238 推定誤差、
  UNINTEGRATED 3 件は不変。
- Lean 再生成・同期、STATUS 更新、ZIP 再梱包、リポジトリ取り込みは
  統合時作業であり本タスクでは未実施。K06 完了・GA・凍結は宣言しない。
