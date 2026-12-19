# TrueSharp 7.1.0-rc1 compiler27: K05 残FAIL縮小 (残FAIL系統A)

日付: 2026-12-20 (JST)。作業場
`~/workspace/projects/truesharp/7.1.0-rc1/`。
対象は compiler26 残FAILの次候補「GETINFO 計画表是正の可否」
である。結論は是正可能であり、実装して GETINFO 由来 WS[] を
型証明範囲へ加えた。GA・完了・凍結宣言はしていない。ZIP
再梱包・push・統合回帰・STATUS／README 追随・Lean 生成表の
再生成／sync は統合側に委ねる (本弾では触れていない)。
仕様編集に伴い Lean 生成表は stale である。rc64 凍結版は
不変である (凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認)。tz_* と注釈なし素通りは compiler26 の裁定
(FAIL 維持) を覆していない。

## 調査結果: 是正は安全に可能 (むしろ必要)

GETINFO (0x88) の固定スタック効果は VM 意味論で
(1 pop, 1 push) だが、次の2表だけが (0, 1) だった。

- `modify/storage_plan.py` の `_RAW_EFFECT` (計画段の
  `analyze_raw_access`: TH116 分類・必須 shadow・復元対象)。
- `kit/patched/ws_guard.py` の `_EFFECT` (生成時ガードの
  既知／未知スロット分類)。

他の全表 (`storage_plan._MAY_LEAK_FIXED`、
`generate._RAW_FIXED_EFFECT`、`stackpeak._EFFECT`、
`tsc._RAW_FIXED`、`fullpath._ASM_EFFECT`) は既に (1, 1) で
一致していた。是正前の実測 (compiler26 の条件付き最終値形):

- 正当形 `PUSHW 153; PUSHB 1; GETINFO; WS[]` は計画段で
  「WS[] スロット 1 は既存スロットへの書込み」TH116 になる
  (誤拒否。実スロットは 153)。
- 迂回形 `PUSHB 5; PUSHW 153; PUSHB 1; GETINFO; POP; WS[]`
  は実スタックでは既存スロット 5 への書込みだが、計画段・
  ガードとも「許可スロット 153 への既知書込み」と判定し、
  ガードなしで受理されていた (E03 ガード迂回)。
- 動的スロット形 `MPPEM; PUSHB 1; GETINFO; WS[]` も
  スロット 1 と誤認して TH116 だった。

つまり両表の誤りは型診断の順序問題にとどまらず、誤拒否と
無ガード書込み受理の両方を起こしていた。是正は両表を
(1, 1) に揃えるだけで、計画段・ガード・型追跡が同じ
スタックモデルになるため、安全に実施できる。

## 実施内容

- `modify/storage_plan.py`: `_RAW_EFFECT[0x88]` を
  (0, 1) から (1, 1) へ是正 (コメント追随)。
- `kit/patched/ws_guard.py`: GETINFO を (0, 1) 群から
  (1, 1) 群へ移動 (MPPEM/MPS は (0, 1) のまま)。
- `modify/generate.py`: `_raw_may_write_uncached` へ
  GETINFO = `int` の型由来を追加 (selector を pop)。
  スロット論理同一性は従来どおり決め付けず、型付き
  may-write 代替への弱化のままである。冒頭コメントの
  GETINFO 対象外理由を是正記録へ書き換えた。
- `modify/test_compiler27_k05.py` 新規 (23件)。
  `modify/test_compiler26_k05.py` は GETINFO 解析期待
  1件と冒頭説明を追随 (分母・生成バイト基準は不変)。
- 仕様・modify-profile 追随 (下記)。

閉じた例 (いずれも条件付き最終値形、型の合う使用は受理
ガードで確認): GETINFO 既知スロット書込み、動的スロット
書込み、GETINFO+定数の算術、GETINFO/RCVT 分岐合流
{int, px}、GETINFO を既知スロットへ書いて RS[] で読む
連鎖が残る最終値は TH104 になる。迂回形は TH116
(スロット 5) になる。

## 生成バイト不変の範囲と確認方法

是正はスロット分類を変えるため、分類が変わる GETINFO 形
では生成バイト・診断が変わるのが是正そのものである。
不変を確認したのは次の範囲である。

- GETINFO を含まない形: compiler26 の代表13件ハッシュが
  全て一致 (同テスト 26/26 で確認)。
- 是正前後で分類が変わらない GETINFO 形8件: WS 無し、
  POP 後既知スロット書込み、GETINFO 値を動的スロットへ
  書く形、動的スロット定数値、動的 CINDEX/MINDEX の
  添字源、GPV 形、GC 形。payload の
  `sha256(repr(payload))` が是正前記録値と一致する
  (新規テストで固定。動的スロット定数値の是正前値は
  旧表への monkeypatch 再現でも同値を確認した)。
- 分類が変わる形の変化は2方向のみ: 誤 TH116 だった
  正当形5件が新規受理 (ハッシュを新規受理として固定)、
  無ガード受理されていた既存スロット書込み形が TH116。

既存テストコーパスに GETINFO を含む受理形は compiler26 の
動的 CINDEX/MINDEX 形のみで、その生成バイトは不変だった。

## 仕様・Lean (K08 統合への影響)

- 仕様 5.7.6.4 節: 型由来列挙へ `GETINFO`＝`int` を追加し、
  証明不能列挙から `GETINFO` を除いた。変更履歴
  7.1.0-rc1 項目26を追加した (項目25は当時の記録として
  残す)。条項の新設は無く、既存段落内の文面変更と
  変更履歴1行追加のみである。MUST を含む行数は300・
  MUST 出現数は423で、編集前後とも不変を実測した。
  条項数・曖昧区間への影響は生成表再生成時に統合側で
  確認すること (文面が動くため Lean 生成表は stale。
  本弾では生成表・sync に触れていない)。
- `modify/modify-profile.md` の該当段落も同範囲へ追随した。

## テスト結果 (分母明記、逐次実行)

- 新規 `modify/test_compiler27_k05.py`: **23/23 PASS**
  (効果表・解析4件、条件付き最終値の閉じた形5形×2、
  迂回形 TH116 1件、生成バイト不変8件。分母は本
  スイートのみ)。
- K05 関連回帰 (いずれも分母は各スイートのみで合算
  しない): `test_compiler26_k05.py` 26/26、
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
  `test_storage_plan.py` 39/39。全て終了コード0。
  旧期待の追随は compiler26 の GETINFO 解析1件のみ。
- ガード側 `kit/patched/test_e03_guard.py`: 失敗0件
  (終了コード0)。
- 受け入れ `kit/harness/acceptance.py` は
  PASS 31 / FAIL 0 / 全31件 (他スイートと合算しない)。

## K05 残FAIL (正直に残す)

- tz_* が最終値として残る経路 (ゼロ多相・存在量化。
  compiler26 裁定のまま)。疑い直す条件: 最終値検査が
  全称量化へ変わる、またはゼロ専用型が仕様へ入る場合。
- 注釈なし素通り (後方互換のため既定受理、
  `strict_types` オプトインのみ必須化。compiler26
  裁定のまま)。疑い直す条件: メジャーバージョンで
  後方互換を切る裁定、または直接 API 利用側の移行完了。
- 書込み値の型が証明できない WS[] (定数・未知 RS[] 由来・
  GPV/GFV 由来・異型加算・型集合の全組合せで証明
  できない算術・片枝のみ書込み済みスロットへの RS[] 等)
  を含む raw が最終値として残る経路。GETINFO 由来は
  本弾で対象から外れた。
- 既知スロットの論理同一性そのものは追跡しない
  (may-write 弱化の代償)。
- スタック効果が証明できない raw、等式 epoch・選言
  シグネチャ射影の除外、代替和集合の保持上限超過
  (端点256・代替256・総可能性16,384。本弾では拡張
  していない)、prep_call 生値境界の注釈アンカー無し
  推論型、raw asm 内の単位対象外は不変。UNINTEGRATED
  3件は FAIL 表示を継続する。K05 完了とは主張しない。

## 調査で見つけた計画表の残不一致 (本弾では未修正)

全表横断監査で、GETINFO 以外にも計画段 `_RAW_EFFECT` と
VM 意味論の食い違いが残っていることを実測した。

- GPV/GFV (2, 0) 対 (0, 2)、SFVTPV (1, 0) 対 (0, 0)、
  ISECT (1, 0) 対 (5, 0)、ROFF (1, 0) 対 (0, 0)、
  RUTG/RDTG (2, 0) 対 (0, 0)、SDPVTL (1, 0) 対 (2, 0)。
  ガード表 `ws_guard._EFFECT` は ROFF (1, 0) 対 (0, 0)
  を除き正しいため、無ガードの禁止書込みは起きない
  (ガード分類が正しい)。計画段の誤分類は誤 TH116・
  必須 shadow の過剰・未知扱いによるガード挿入として
  現れる。是正すると受理済み形の生成バイトが変わる
  (例: compiler26 の GPV 形は未知スロット扱いから
  既知153扱いになりガードが外れ shadow 計画も動く)
  ため、本弾の範囲 (GETINFO) を超える。疑い直す条件:
  計画表全体の是正を課題化し、受理形の生成バイト変化を
  許容する裁定が出たとき。
- 予約 opcode 0x7B/0x83/0x84/0x8F が `_RAW_EFFECT` に
  (1, 0) で載っており `raw_bypass_reason` を通る
  (0x83/0x84/0x8F はガード段で GuardError になり
  TH073、0x7B はガード表にも (1, 0) で載り素通りする)。
  SHPIX (0x38) も計画段では固定 (2, 0) 扱いで loop
  個数依存を反映しない。いずれも上と同じく計画表全体の
  是正課題として残す。

## 変更ファイル

- `modify/storage_plan.py` (`_RAW_EFFECT` の GETINFO 是正)
- `kit/patched/ws_guard.py` (`_EFFECT` の GETINFO 是正)
- `modify/generate.py` (`_raw_may_write_uncached` へ
  GETINFO = int 追加、関連コメント追随)
- `modify/test_compiler27_k05.py` (新規)、
  `modify/test_compiler26_k05.py` (GETINFO 期待追随)
- `spec/truesharp-spec-7.1.0-rc1-draft.md` (5.7.6.4・
  変更履歴26)、`modify/modify-profile.md` (追随)
- 本報告 `reports/compiler27-residual.md`
- STATUS.md / README.md / ZIP / Lean 生成表は編集して
  いない (統合側で追随のこと)。push もしていない。
