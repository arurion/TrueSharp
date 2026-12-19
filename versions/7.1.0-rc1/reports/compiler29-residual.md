# TrueSharp 7.1.0-rc1 compiler29: MayLeak 表欠落の是正 (残FAIL系統A)

日付: 2026-12-20 (JST)。作業場
`~/workspace/projects/truesharp/7.1.0-rc1/`。
対象は compiler28 で記録のみとした「MayLeak 表の欠落
(S45ROUND・SHC/SHZ・loop/デルタ系等、保守的過剰近似)」である。
安全性を後退させず是正できる範囲を全て是正し、是正しない
方がよい部分は理由と疑い直す条件を明記して残した。
GA・完了・凍結宣言はしていない。ZIP 再梱包・push・統合
回帰・STATUS／README 追随・Lean 生成表の再生成／sync は
統合側に委ねる (本弾では触れていない。並行系統の K08
作業ファイル `ga-lean/`・生成表には触れていない)。
仕様編集に伴い Lean 生成表は stale である。rc64 凍結版は
不変である (凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を再確認)。tz_* と注釈なし素通りは現裁定どおり FAIL 維持で
ある。

## 是正した欠落

### 固定効果 SHC/SHZ・S45ROUND

- `tsc._RAW_FIXED` と複写 `storage_plan._MAY_LEAK_FIXED`
  (171件→176件、両表同一を新規テストで固定) に
  SHC/SHZ (0x34-0x37、輪郭/ゾーン番号1個の固定 (1,0)、
  loop 非消費) と S45ROUND (0x77、(1,0)) を追加した。
  是正前は均衡な列でも MayLeakAsm 扱いで、関数呼出の
  オペランド保護列と scratch 計上が余分に入っていた。
- `fullpath` 側は保守的近似ですらなかった。S45ROUND は
  ニモニック表に無く名前形が TH001、BYTE 0x77 は復号不能で
  TH115 だった (仕様 4.4「標準表の全ニモニック受理」と
  食い違う)。SHC/SHZ は loop 個数 pop として解析していた
  ため、`SLOOP 2` の下で実スタック純増 +1 のリーク形
  (`PUSHB[0] 2; SLOOP[]; PUSHB[1] 0, 1; SHC[0];`) を
  受理し、均衡形 (`... PUSHB[0] 0; SHC[0]; PUSHB[1] 0, 1;
  SHP[1];`) を TH115 にしていた。是正後は前者が TH115、
  後者が受理、S45ROUND 名前形・BYTE 形とも受理になる
  (新規テストで固定)。ニモニック表・効果表・BYTE 復号表
  の3箇所へ追加し、SHC/SHZ を loop 消費群から外した。
  SHC/SHZ が pop する輪郭/ゾーン番号は Zone 0 頂点
  インデックスではない (仕様 5.2) ため Zone 0 算入は
  従来どおり行わない。

### loop/デルタ系の定数解決

`raw_may_leak` (tsc と storage_plan 複写) を深度のみの
判定から、定数スタック (int または未知 None) と loop
レジスタの抽象解釈へ拡張した。

- loop 消費命令 SHP/SHPIX (loop+1)/IP/ALIGNRP/FLIPPT は、
  同一 raw 列内の定数 SLOOP (k>=1) が全経路で個数を
  確定し、深度が足りる場合だけ解決する。消費後は
  loop=1 が確定する。分岐合流では両枝の loop が一致する
  場合だけ確定を維持する。
- DELTAP/DELTAC は列内定数 n>=0 かつ深度が 2n 以上
  (件数自体の pop を除く) の場合だけ解決する。
- 個数の定数畳み込みは厳密な整数演算 (ADD/SUB・比較・
  論理・MAX/MIN・NOT/ABS/NEG/FLOOR/CEILING、32bit
  ラップ込み) のみ行う。MUL/DIV は F26Dot6 丸めが
  実装依存のため畳み込まず、由来する個数は未知のまま
  MayLeakAsm とする。
- 入口 loop は未知とする。先行 raw ブロックや生成列が
  任意の loop 値を残し得て、関数入口/出口の GS 復元
  だけが 1 に固定するため、列単体で入口 loop=1 と
  仮定するのは不健全である。したがって SLOOP 無しの
  loop 消費 (例: 既存テストの SHPIX 単独形) は従来
  どおり MayLeakAsm で、既存期待の追随は不要だった。

### CINDEX/MINDEX の動的添字 (安全側への是正)

従来は固定効果 (1,1)/(2,1) として深度だけを見ていた
ため、均衡な動的 MINDEX 列 (添字が GETINFO 由来等) が
非 MayLeak だった。動的・範囲外添字は呼出元スタック
要素を読み (CINDEX)、動かして (MINDEX) 破壊し得るため、
定数・範囲内添字の場合だけ自己完結とし、それ以外は
MayLeakAsm とした。仕様 E09 の「非定数添字の
CINDEX/MINDEX は効果未確定」と整合する方向であり、
保護列が増える側の変更である。

## 生成バイトの変化と不変範囲 (実測)

二項右辺で raw 関数を呼ぶ形 (保護列の有無が payload に
現れる形) で `sha256(repr(payload))` を是正前後で測った。

- 変化 (保護列が外れる是正そのもの): SHC
  `4dc5fcb1…`→`ce73cccd…`、SHZ `a0da948a…`→
  `1776a358…`、S45ROUND `c4a37058…`→`cc579671…`、
  定数 SLOOP+SHP `7297f0da…`→`1d96be84…`、定数
  DELTAP `532720c1…`→`0028cff3…`。
- 変化 (保護列が入る安全側是正): 動的 MINDEX
  `d2eabae7…`→`be3934c4…`。
- 不変 (分類不変形、是正前ハッシュと一致): CLEAR
  `46678748…`、SLOOP 無し SHPIX `2c68e4d5…`、均衡
  PUSH/POP `2428a9df…`。

新規テストは是正後ハッシュ9件を固定する。分類が変わる
形以外で生成バイトが変わる経路は無い (保護列・scratch
計上は MayLeak 集合からのみ決まり、集合の変化は上記
分類変化の形に限る)。

## 是正しなかった部分と疑い直す条件

- 入口 loop に依存する loop 消費、動的・範囲外の
  loop/デルタ個数、MUL/DIV 由来の個数: 保守的
  MayLeakAsm のまま。疑い直す条件: 列を跨いだ loop
  状態の文脈追跡 (仕様 5.2 の reg 継承) が MayLeak
  導出へ入る場合、または MUL/DIV 丸めが仕様で一意化
  される場合。なお fullpath の asm 解析はブロックごとに
  loop=1・ZP=[1,1,1] から開始しており、ブロック間の
  loop/ZP 持ち越しは従来から追跡していない (本弾の
  対象外として残す。疑い直す条件は同上。語彙順走査で
  排他分岐のブロックを逐次合成する既存の残余深度合成と
  同じ近似であり、直す場合は分岐文脈の扱いと合わせて
  設計する必要がある)。
- CLEAR・CALL/LOOPCALL・ジャンプ・FDEF/IDEF/ENDF・
  DEBUG/GETVARIATION・予約/未知 opcode・切断 push・
  分岐深度不一致: MayLeakAsm のまま (リセット/未知
  効果であり是正対象ではない)。
- tz_*・注釈なし素通り: 現裁定どおり FAIL 維持
  (後方互換・誤拒否回避)。疑い直す条件は compiler28
  報告の記載どおり。

## 仕様・Lean (K08 統合への影響)

- 仕様の変更履歴に 7.1.0-rc1 項目28を追加した。条項の
  新設は無く、既存規定 (4.4 全ニモニック受理、5.1 E09
  定数 loop/デルタ解決と動的添字未確定、5.2 SHC/SHZ
  固定効果) への実装追随である。MUST を含む行数は300・
  MUST 出現数は423で編集前後とも不変を実測した。文面が
  動くため Lean 生成表は stale であり、再生成は統合側で
  確認すること。
- `modify/modify-profile.md` の該当段落へ是正範囲を
  追記した。

## テスト結果 (分母明記、逐次実行)

- 新規 `modify/test_compiler29_k05.py`: **60/60 PASS**
  (表同期・全表横断0件・fullpath 3表5件、非 MayLeak
  19件、MayLeak 維持20件、may_leak_fns 1件、payload
  ハッシュ9件、ソース asm 診断6件。分母は本スイート
  のみ)。
- K05 関連回帰 (分母は各スイートのみで合算しない):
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
  `modify/test_k06_round10.py` 8/8。全て終了コード0。
  旧期待の追随は不要だった (0件)。
- kit 側 `test_k06_round10.py`・`test_k06_round9.py`・
  `test_promotion_e09.py`・`test_e03_guard.py`・
  `test_fail7_e16.py`: 全て失敗0件 (終了コード0)。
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
- 入口 loop 依存・動的個数の loop/デルタ・MUL/DIV 由来
  個数の MayLeak 過剰近似 (上記疑い直す条件参照)。
  fullpath asm 解析のブロック間 loop/ZP 持ち越し未追跡。
- 既知スロットの論理同一性そのものは追跡しない
  (may-write 弱化の代償)。スタック効果が証明できない
  raw、保持上限超過等も不変。UNINTEGRATED 3件は FAIL
  表示を継続する。K05 完了とは主張しない。

## 変更ファイル

- `kit/patched/tsc.py` (`_RAW_FIXED` へ SHC/SHZ・
  S45ROUND 追加、`raw_may_leak` の定数スタック+loop
  抽象解釈化)
- `modify/storage_plan.py` (同複写の同期)
- `kit/patched/fullpath.py` (S45ROUND ニモニック・
  効果・BYTE 復号追加、SHC/SHZ を loop 消費群から
  固定効果へ)
- `modify/test_compiler29_k05.py` (新規)
- `spec/truesharp-spec-7.1.0-rc1-draft.md` (変更履歴28)、
  `modify/modify-profile.md` (追随)
- 本報告 `reports/compiler29-residual.md`
- STATUS.md / README.md / ZIP / Lean 生成表 / `ga-lean/` は
  編集していない (統合側で追随のこと)。push もしていない。
