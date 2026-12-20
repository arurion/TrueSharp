# コンパイラ第四十六弾 統合報告（2026-12-20）

K05残FAIL縮小（系統A）とK08共有なし異節・行距離35–44層の
全件裁定（系統B）を統合した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## 系統A（`reports/compiler48-residual.md`）

- 資源計上の対称性監査をmaxp他フィールドへ広げ、Modifyの
  maxZones出力欠落を発見し是正。Modifyは
  `maxTwilightPoints = max(既存値, payload.max_twilight)` と
  上げるだけでmaxZonesを素通ししており、maxZones=1・
  twilight=0の入力へZone 0点100参照（要求101点）を足すと
  出力はtwilight=101なのにmaxZones=1のまま受理・生成された
  （maxZones=0入力でも0のまま、既存の不整合も伝播）。
  仕様5.2節の式（twilight>0で2、=0で1）と5.7.8節（生成
  要求量と既存値の大きい方）に反する、compiler40/46/47と
  同形の計上済み資源の出力欠落。
- `modify/modify_proto.py` の `apply_modify` で、結果twilightが
  正ならmaxZones=2、0なら既存値を1..2へ正規化。twilight=0で
  既存1・2は不変（正常入力はバイト不変）、診断・誤拒否追加
  なし。直接Payload APIも同じ段で連動。StandaloneとModifyの
  他フィールド（輪郭・点数系、maxInstructionDefs、
  maxSizeOfInstructions等）は整合を確認。
- CVT規範の本文明記は義務条項数とK08生成表へ影響するため
  本弾では行わず、変更履歴48に明記して生成表再生成と一体で
  判断する次弾以降の課題として残置。
- 新規`modify/test_compiler48_k05.py` 19/19、旧期待追随なし。
  生成バイト変化は入力maxZonesが結果twilightと不整合な形の
  `maxp.maxZones`（とチェックサム）のみに限定。
  分類不変形ハッシュ4件一致。
- 仕様は変更履歴48追記のみ、条項新設なし、MUST行300・
  出現423不変。編集後仕様SHA-256
  `163fb9c1d1f3b64e7276d56cedc27fe75dd8b9e78263dbaee5b2595e74317970`。
- 残FAIL: 負/無界CVT添字、直接API raw CVT参照、CVT規範の
  本文明記、MPS/GETINFO/GC/MD/RS/RCVT由来とMPPEMそのものの
  動的点番号、証明できないRP間接参照、単独raw入口依存・
  入口未証明経路、SROUND下/同点ODD・EVEN、ROUND/NROUND個数、
  tz_*最終値、注釈なし素通り（意図的維持）、型証明不能WS[]、
  保持上限超過、maxZones要求0でも2（Standalone）と
  maxFunctionDefs下限80の安全側過剰、輪郭・点数系が実態より
  小さい破損Modify入力の保持（仕様5.7.8で保持可）、
  UNINTEGRATED 3件。

## 系統B（`reports/compiler48-k08.md`）

- 共有なし異節・行距離35–44 主350／曖昧114（計464ペア）を
  全件裁定した（主C1/D349、曖昧C0/D114、確定矛盾0件は
  スライス内のみ、義務矛盾不在は未証明）。距離35–48は
  主493／曖昧158で目安超過のため35–44へ実測調整。
  根拠名指し機械照合欠落0、分割算術
  （386+363+350+44,987=46,086、74+86+114+12,467=12,741）・
  ペア単位一致・マスク述語等価性を機械検証し生成器へ
  取り込み済み。新規`ga-lean/test_compiler48_k08.py`
  15チェック全PASS。
- 系統Aの仕様編集で仕様ハッシュが移動したが、再生成・sync
  済みで条項527・曖昧70・全ペア集合は不変。統合時点でも
  生成器2件・sync `--check` PASSを再確認した。
- semantic71単体（12,564行）Leanコンパイルは
  timeout 90秒で未完了・成功未確認。主Lean全体
  単一ファイルも未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし異節・距離45以上
  主44,987／曖昧12,467、素のマーカーなし義務、
  マーク付き曖昧形式の独立義務ペアリング、
  may/shouldペアリング、df境界依存（既存スライス）。

## 統合回帰

- 統合回帰は`logs/compiler48-integration-regression.log`
  （前弾96スイート＋新規2スイート＝98スイート逐次）。
  受け入れは PASS 31 / FAIL 0 / 全31件（分母は31件のみ、
  他スイートと合算しない）。UNINTEGRATEDのFAIL表示は
  維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05 tz_*最終値・注釈なし素通り・
  型証明不能WS[]・入口未証明経路等のMayLeak過剰近似・
  区間の証明できない動的点番号/RP間接参照のZone0計上・
  負/無界CVT添字・CVT規範の本文明記・保持上限超過等、
  K06総命令数上限、
  K08義務矛盾不在未証明・未裁定層（共有なし異節・距離45以上
  44,987/12,467等）・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067、
  DSIG暗号検証なし、Python 3.10/3.11未検証、
  ライセンス未宣言。rc64凍結版は不変。
