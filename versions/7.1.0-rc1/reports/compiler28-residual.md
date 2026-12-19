# TrueSharp 7.1.0-rc1 compiler28: 計画表他 opcode 全数監査と是正 (残FAIL系統A)

日付: 2026-12-20 (JST)。作業場
`~/workspace/projects/truesharp/7.1.0-rc1/`。
対象は compiler27 残FAIL「計画表の他 opcode 食い違い
(GPV/GFV 等)」である。全数監査のうえ安全に是正できるものを
全て是正した。GA・完了・凍結宣言はしていない。ZIP 再梱包・
push・統合回帰・STATUS／README 追随・Lean 生成表の再生成／
sync は統合側に委ねる (本弾では触れていない。並行系統Bの
K08 作業中につき `ga-lean/`・生成表には触れていない)。
仕様編集に伴い Lean 生成表は stale である。rc64 凍結版は
不変である (凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認)。tz_* と注釈なし素通りは現裁定どおり FAIL 維持で
ある。

## 全数監査の方法と結果

固定効果表6件 (計画段 `storage_plan._RAW_EFFECT` 168件・
`storage_plan._MAY_LEAK_FIXED` 171件、ガード
`ws_guard._EFFECT` 167件、型追跡
`generate._RAW_FIXED_EFFECT` 136件、`stackpeak._EFFECT`
172件、`tsc._RAW_FIXED` 171件。件数は是正後) を全256
opcode で横断し、VM 意味論 (OpenType 標準表) と照合した。
是正後は6表間で値の食い違い **0件** である (新規テストで
固定)。計画段表とガード表の差は RS (0x43、ガード側は個別
処理) のみである。

是正した食い違いは次のとおりである。是正前の値は
「計画段 / ガード」、VM 意味論を併記する。

| opcode | VM意味論 | 是正前 | 是正後 |
|---|---|---|---|
| GPV 0x0C / GFV 0x0D | (0,2) | (2,0) / (0,2) | (0,2) / (0,2) |
| SFVTPV 0x0E | (0,0) | (1,0) / (0,0)※ | (0,0) / (0,0) |
| ISECT 0x0F | (5,0) | (1,0) / (5,0) | (5,0) / (5,0) |
| ALIGNPTS 0x27 | (2,0) | 表に無し / 表に無し | (2,0) / (2,0) |
| SHC 0x34-35 / SHZ 0x36-37 | (1,0)固定 | 未知扱い / loop pop | (1,0) / (1,0) |
| SHPIX 0x38 | loop+1 pop | 固定(2,0) / loop+1※ | loop+1 / loop+1 |
| ROFF 0x7A | (0,0) | (1,0) / (1,0) | (0,0) / (0,0) |
| RUTG 0x7C / RDTG 0x7D | (0,0) | (2,0) / (0,0) | (0,0) / (0,0) |
| SDPVTL 0x86-87 | (2,0) | (1,0) / (2,0) | (2,0) / (2,0) |
| 予約 0x7B/0x83/0x84/0x8F | 予約 | (1,0) / 0x7Bのみ(1,0) | 両表から削除 |
| DEBUG 0x4F | (1,0)・拒否 | (0,0) / 拒否 | 計画段表から削除 |

※ SFVTPV はガード表に (1,0) と (0,0) の二重登録があり最終値
(0,0) が正しかった (二重登録を解消)。SHPIX はガード側に
loop+1 の個別処理があり、固定表の (2,0) は到達不能だった
(表から削除)。あわせて参照されていない
`generate._STACK_EFFECT` の INSTCTRL (1,0)->(2,0)・
MINDEX (1,1)->(2,1) を是正した (生成バイトへの影響なし)。

## 是正前の実測 (誤拒否と迂回)

compiler26/27 と同じ条件付き最終値形の足場 (既知許可
スロット153、既存スロット5) で各群の正当形13件と迂回形
12件、予約4件を実測した。

- 誤拒否: SDPVTL0/1・ISECT・SHPIX (loop=2) の正当形が
  「スロット9／3」等と誤認され TH116 (4件)、ALIGNPTS
  正当形が未知 opcode として TH073 (1件)。
- 未知扱い: GPV/GFV/SFVTPV/RUTG/RDTG/SHC/SHZ 正当形は
  計画段でスロット未知となり、余分な shadow／ガード対象に
  なっていた (ROFF 正当形はガードまで挿入されていた)。
- 迂回 (無ガード受理): 迂回形12件すべてが是正前に受理
  されていた。実スタックでは既存スロット5への書込みだが、
  計画段が許可スロット153と誤認する形 (SFVTPV/ROFF/
  RUTG/RDTG/SDPVTL/ISECT/SHPIX) と、計画段が未知扱いで
  TH116 にならずガード側も既知5として素通しする形
  (GPV/GFV/SHC/SHZ) の両方があった。compiler27 報告の
  「ガード分類が正しいため無ガードの禁止書込みは起きない」
  は不正確で、計画段の未知扱いとガードの既知扱いが
  組み合わさると TH116 もガードも入らない。
- 予約: 0x7B を含む形がガードなしで受理され予約 opcode が
  そのまま出力されていた。0x83/0x84/0x8F は計画段を通り
  ガード段で TH073 になっていた (不整合)。

是正後は正当形13件が全て既知153として受理され、迂回形
12件が全て TH116 (スロット5)、予約4件が全て TH073 に
なる (新規テストで固定)。

## 生成バイト不変の範囲と変化の理由

分類が変わる形では生成バイト・診断が変わるのが是正その
ものである。具体的には ROFF 正当形はガード除去で payload
ハッシュが変化し、SDPVTL/ISECT/SHPIX (loop=2)/ALIGNPTS
正当形は新規受理、迂回形は TH116 化、予約は TH073 化
した。一方 GPV/GFV/SFVTPV/RUTG/RDTG/SHC/SHZ 正当形は
分類が未知->既知153へ変わっても payload ハッシュは是正前
と一致した (実測7件。compiler26 の GPV 形ハッシュも不変
で、既存テストの期待値変更は不要だった)。

分類不変範囲は `sha256(repr(payload))` で確認した:
対象 opcode の WS 無し形6件 (GPV/SFVTPV/ROFF/RUTG/
SDPVTL/ISECT)、SHPIX loop=1 の既知書込み1件、SHC WS
無し1件、GETINFO 形1件の計9件が是正前記録値と一致する
(新規テストで固定)。

## 仕様・Lean (K08 統合への影響)

- 仕様の変更履歴に 7.1.0-rc1 項目27を追加した。条項の
  新設は無く、既存規定 (予約 opcode の TH115/TH073、
  SHPIX の loop+1 pop、ALIGNPTS の固定効果) への実装
  追随である。MUST を含む行数は300・MUST 出現数は423で
  編集前後とも不変を実測した。文面が動くため Lean 生成表
  は stale であり、再生成は統合側で確認すること。
- `modify/modify-profile.md` の該当段落へ是正範囲を追記
  した。

## テスト結果 (分母明記、逐次実行)

- 新規 `modify/test_compiler28_k05.py`: **42/42 PASS**
  (全表横断0件・効果表・予約・解析4件、正当形受理13件、
  迂回形 TH116 12件、予約 TH073 4件、バイト不変9件。
  分母は本スイートのみ)。
- K05 関連回帰 (分母は各スイートのみで合算しない):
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
  `test_stackpeak.py` 55/55。全て終了コード0。
  旧期待の追随は不要だった (0件)。
- ガード側 `kit/patched/test_e03_guard.py`: 失敗0件
  (終了コード0)。
- 受け入れ `kit/harness/acceptance.py` は
  PASS 31 / FAIL 0 / 全31件 (他スイートと合算しない)。

## 記録のみとした食い違い (危険・保守的のため未修正)

- MayLeak 表 (`tsc._RAW_FIXED`・`storage_plan._MAY_LEAK_FIXED`・
  `fullpath._ASM_EFFECT`) に S45ROUND (0x77、(1,0))・
  SHC/SHZ・loop/デルタ系が無く、保守的に MayLeakAsm 扱いに
  なる。安全側の過剰近似であり、是正すると scratch 計画・
  生成バイトが変わる割に安全性の利得が無いため本弾では
  触れていない。疑い直す条件: MayLeak 過剰による scratch
  上限超過や生成バイトの安定性が課題化したとき。
- `generate._RAW_FIXED_EFFECT` は型追跡に必要な部分表で
  あり、算術等は `_raw_may_write_uncached` 側で個別処理
  する。値の食い違いは無い。
- `fullpath._ASM_EFFECT` の欠落 (S45ROUND 等) も保守的
  MayLeak 扱いであり同上。

## K05 残FAIL (正直に残す)

- tz_* が最終値として残る経路 (ゼロ多相・存在量化。現裁定
  のまま)。疑い直す条件: 最終値検査が全称量化へ変わる、
  またはゼロ専用型が仕様へ入る場合。
- 注釈なし素通り (後方互換のため既定受理、`strict_types`
  オプトインのみ必須化。現裁定のまま)。疑い直す条件:
  メジャーバージョンで後方互換を切る裁定、または直接
  API 利用側の移行完了。
- 書込み値の型が証明できない WS[] (定数・未知 RS[] 由来・
  GPV/GFV 由来・異型加算等) を含む raw が最終値として
  残る経路。GPV/GFV は分類是正後も F2Dot14 成分に対応
  するスカラー型が無いため型証明対象外のままである。
- 既知スロットの論理同一性そのものは追跡しない
  (may-write 弱化の代償)。スタック効果が証明できない
  raw、保持上限超過等も不変。UNINTEGRATED 3件は FAIL
  表示を継続する。K05 完了とは主張しない。

## 変更ファイル

- `modify/storage_plan.py` (`_RAW_EFFECT` 全数是正、
  `_RAW_SPECIAL` へ SHPIX 追加・SHC/SHZ 削除、
  `analyze_raw_access` の SHPIX loop+1 処理)
- `kit/patched/ws_guard.py` (`_EFFECT` の ROFF/ALIGNPTS/
  SHC/SHZ 是正、予約 0x7B・SHPIX 固定項削除、`_LOOP_OPS`
  から SHC/SHZ 削除)
- `modify/generate.py` (未参照 `_STACK_EFFECT` の
  INSTCTRL/MINDEX 是正のみ)
- `modify/test_compiler28_k05.py` (新規)
- `spec/truesharp-spec-7.1.0-rc1-draft.md` (変更履歴27)、
  `modify/modify-profile.md` (追随)
- 本報告 `reports/compiler28-residual.md`
- STATUS.md / README.md / ZIP / Lean 生成表 / `ga-lean/` は
  編集していない (統合側で追随のこと)。push もしていない。
