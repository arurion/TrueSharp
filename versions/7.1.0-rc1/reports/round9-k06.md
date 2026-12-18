# TrueSharp 7.1.0-rc1 round9 K06 報告

日付: 2026-12-19 (JST)
対象: round8 残 peak 不均一（Standalone fn 呼出基底、
align/interpolate/shadow/GS 復元フロア、MayLeakAsm 保護列、
Modify 既存部残余）のうち実装可能なものの均一化と実測裏付け。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
不変を照合した。rc64凍結版は変更していない。
GA・完了・凍結宣言はしていない。外部出力なし。仕様編集は
5.2節 stabRelPeak 項への round9 実装反映の追記と
`modify/modify-profile.md` §8 の maxStackElements 項への
括弧追記のみで、MUST 出現数は変えていない。

## Standalone: fn 呼出基底と MayLeakAsm 保護列

式フロアを `(peak, net, may_leak, const)` の要約
`_expr_summary` へ一般化した。`net` は評価後のスタック高さ
（値式では 1＋リーク要素数）、`may_leak` は MayLeakAsm。
二項演算は
$\max(\mathrm{relPeak}(A),\ \mathrm{net}(A)+\mathrm{relPeak}(B),\
\mathrm{net}(A)+\mathrm{net}(B)+\mathrm{opRelPeak})$
となり、両 net=1 では round8 式に一致する。

ユーザー関数ごとに要約
（`peak_internal`・出口リーク量・MayLeakAsm・戻り値有無・
プロローグ peak・fid 幅）を底上げ計算し、呼出箇所で合成する。
`peak_internal` は fn 本体フロア・本体 asm peak・tape
アクセスフロアの最大で、直接 asm fn では入口
RestoreDefaultGS の +1 と出口の ret＋leak＋1 を含む。
呼出列は、引数評価＋多引数退避列（`PCS s_k; SWAP; WS`）＋
逆順再読込列（`PCS s_k; RS`）＋呼出遷移 $N+w(\mathrm{fid})$
＋プロローグ $\max_i((N-i+1)+w(\mathrm{slot}_i))$＋
`peak_internal` を引数評価後のリーク基底へ合成する。
到達可能 fn の internal は入口相対でも床として残し
（トークン走査が届かない呼出箇所で旧フロアを落とさない）、
Dead fn は寄与しない。循環は TH019 既出のため peak
モデルでは 0 として発散・偽 TH102 を避ける。
`resource['fn_peak_internal']` に到達可能分を出す。

実測（新規テスト）:

- `return a >> 3` の fn は internal 64、代入呼出は
  slot 先積み込みで peak 65（round8 は入口相対 64）。
  asm リーク191＋呼出は 256 で TH102 なし、192 では
  257 で TH102（TH115 は両方）。
- 左辺オペランド下の呼出 `1 + f()` は 66。
- fn 内リーク100の上で入れ子呼出する fn は internal 164、
  代入呼出 165。
- 8引数呼出は退避・再読込・遷移込みで代入 peak 10。
- 直接 asm fn（リーク8）は GS 出口列込み internal 10、
  代入呼出 11。その戻り値を変位とする EdgeRef Shift は
  dx 先行評価（peak 10、net 9）→ s_tmp 格納 → リーク基底8
  上の2点 SHPIX バッチで peak 11（MayLeakAsm 保護列）。
- 複合代入は旧値が RHS 下に積まれる分を是正し
  `y += x >> 3` は 66（round8 は 65）。while 条件は
  JROF オフセット列込みで 65。

## Standalone: align/interpolate/shadow/GS フロア

実行時点深度へ合成するフロアを追加した。

- Phase 2 align/touch/constrain: MDAP/MDRP/MIRP の
  プッシュ幅と ≤254点 SHP バッチ
  $\max_j(j+w(\mathrm{pt}_j))$。入口深度0。geo 対象の
  最大を取るため、生成側の併合・包含で消える操作の
  バッチは覆う操作に支配され、最大値は生成断片の最大と
  一致する。静的 geo 操作は Phase 3 式文フロアでは
  数えない（ソース位置の残余で誤合成しないため）。
- Phase 3 EdgeRef Shift バッチ: s_tmp 格納後の
  ≤254点 SHPIX バッチを、MayLeakAsm 変位ではリーク基底
  上で数える。
- Phase 5 interpolate: SRP1/SRP2/SLOOP/IP 列を Phase 3
  出口残余＋1（点番号幅が大きい場合はその幅）で数える。
- シャドウ保存（prep 終端、prep 出口残余上）と復元
  （Phase 0、入口深度0）: $\max(w(s_{bak}),1+w(s))$ /
  $\max(w(s),1+w(s_{bak}))$。
- GS 復元: グリフ Phase 3 出口・prep 終端とも残余＋1。
  Preserve の Phase 1 列と Phase 3 後再設定列も +1。

実測裏付け: 左辺200点の align はフロア 199 で、生成
バイト列を modify/stackpeak CFG 解析した実 peak も 199。
同輪郭の EdgeRef Shift はフロア 201・実 peak 201。
リーク254＋interpolate は 255、リーク255＋GS 復元は
256（TH102 なし）、シャドウ保存・復元はフロア 2。

既存テストの追随（理由コメント付き）: kit round8 の
3件（式がリークに先行する例は GS 復元込み 250、
複合代入は旧値込み 315、fn 呼出は呼出基底合成で 65）。

## Modify: 既存部残余の合成

Keep+Append の追加部は既存部が残す深度の上で実行される
（間に GS_INIT の +1）が、従来は既存宣言
maxStackElements と追加部 peak の大きい方のみだった。
既存部を stackpeak CFG 解析し、警告なしで出口残余が
確定する場合に限り、chunk 別追加 peak と合成した
$\mathrm{residual}+\max(1,\mathrm{added\_peak})$ を
申告上限判定（TH073）と maxStackElements へ反映する
（prep/fpgm/グリフ。直接 Payload 経路は chunk 別 peak が
不明なため申告 max_stack を上限として合成し、
generate 経路は合成済みフラグで二重合成を避ける）。
既存 peak 自体は既存 maxStackElements 側の値として
合成対象に含めない。

警告付き既存部は合成しない。未知 CALL 署名では引数が
残る保守モデルとなり、DejaVuSans prep の出口深度は
1040 と実測された。これを合成すると実フォントで
maxStackElements 膨張・偽 TH073 になるためである。

実測（合成既存部、新規テスト）:

- 既存リーク100＋追加 peak 67（`>>` fn 本体）= 167。
- 既存リーク190＋67 = 257 は TH073。
- 均衡既存部・未知 CALL 既存部は 67 のまま
  （後者は残FAILとして明記）。
- 直接 Payload は残余100＋申告10 = 110 を maxp へ反映。

## テスト結果（分母明記、逐次実行）

新規:

- `kit/patched/test_k06_round9.py` **17/17 PASS**
  （fn internal・呼出基底境界191/192・オペランド下呼出・
  入れ子・Dead fn・多引数保護列・asm fn GS 出口・
  MayLeakAsm Shift・align/Shift バッチのバイト列実測一致・
  interpolate/shadow/GS フロア・複合代入・while 条件）。
- `modify/test_k06_round9.py` **9/9 PASS**
  （残余確定の単体・合成167・257 TH073・均衡・未知 CALL
  不合成・直接 Payload maxp 110）。

関連回帰（逐次実行、すべて終了コード0）:

- kit: test_k06_round8 25/25（上記3件追随後）、
  test_k06_round7 33/33、test_k06_when 71/71
  （UNINTEGRATED FAIL行3件表示継続）、test_k06_stab 64/64、
  test_k06_round2 36/36、test_fullpath 39/39、
  test_fullpath2 50/50、test_fullpath3 43/43、
  test_k05_typecheck 154/154、test_e15_residual 31/31、
  test_promotion_near6 27/27、test_storage_accounting
  24/24、test_d03_e03_shadow・test_e03_guard
  （件数表示なし・終了コード0）、test_unintegrated
  （FAIL行3件表示継続）。
- modify: test_k06_round8 10/10、test_k06_round7 16/16、
  test_stackpeak 55/55、test_integration2 39/39、
  test_modify 74/74、test_k06_round3・test_k06_modify・
  test_k06_when_modify・test_round6_k06・test_integration3
  （件数表示のないものは終了コード0のみ確認）。

## 残FAIL・統合待ち

- MayLeakAsm 保護は生成が実際に下ろす列（多引数退避・
  再読込、Shift 変位先行評価）だけをモデル化した。
  代入・二項演算・tape・条件オペランドについては生成が
  slot 先積み／オペランド先積みのままで保護列を下ろさない
  ため、生成列どおりに数えている（仕様の保護式より
  大きい側。リーク・CLEAR する被呼出側では順序自体が
  TH115／未定義寄りであり、peak の厳密性以前の問題として
  残る）。生成側の保護ローワリング自体は未実施。
- 退避スロット・一部スロット幅は通常域の 1 とした
  （計画で分かる箇所は正確な幅。スロット番号 32768 以上
  では +1 過小であり得る）。被呼出側の CLEAR はリーク和を
  過大評価し得る。共有ヘルパ peak は仕様表値
  （opRelPeak 経由）の信頼が残る。静的 peak の網羅性は
  プローブ裏付けのみで未証明。
- Modify 既存部のうち未知 CALL/LOOPCALL 署名等で出口
  残余が確定しないものは合成されず、従来の max 合流の
  ままである（実フォントの多くはこちら）。既存 fpgm
  関数の署名推定による確定化は未実施。
- select=All 総命令数上限・TH238 の見逃し側誤差等、
  従来 K06 残FAIL は不変。UNINTEGRATED 3件も FAIL 継続。
- 仕様編集に伴う Lean 生成表の再生成・再裁定・本体 sync、
  STATUS.md 追随、ZIP 再梱包、リポジトリ取り込みは
  並行作業との競合回避のため本担当では行っていない。
  統合時に実施すること。
- K06 完了・GA・凍結とは主張しない。
