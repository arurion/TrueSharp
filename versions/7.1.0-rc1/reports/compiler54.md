# コンパイラ第五十二弾 統合報告（2026-12-20）

K05残FAIL縮小（系統A）とK08共有なし異節・行距離87–95層の
全件裁定（系統B）を統合した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## 系統A（`reports/compiler54-residual.md`）

- 保持コード資源走査（`_scan_constant_resources`）と保持FDEF
  ID証明（`_scan_fdef_ids`）へ、生成側compiler41–45と同一
  規則の証明区間 `[lo, hi]` を配線した。生成側が区間を持つ
  一方で保持側だけ定数exactのみだった規則乖離が根本原因。
- 是正前は両枝不一致 `PUSH 100/99` 合流の `RS`、`ODD` 由来
  `RS`、`MIN(MPPEM,100)` の `RS`、`MIN(ROUND[0],100)` の
  `RCVT`、非exact `MUL`（商範囲上界99）の `RS` 等が要求量0で
  宣言不足のまま受理・生成され、Storage/CVT割当ベースも保持
  スロット／エントリへ重なり得た。両枝 `SZP2=0/1`・片枝のみ
  `SZP2=0`・`ODD` 由来 `SZP2` の `GC` 点100、単点 `SLOOP` の
  点群、未知 `loop` 消費後の `FLIPPT` 点100、両枝
  `RP0=100/99` の `MDRP` 間接参照も
  `maxTwilightPoints=0/maxZones=1` のまま出力された。単点
  区間の `IDEF` opcode は動的扱いで他命令列のZone 0計上を
  全面停止し、単点区間の保持 `FDEF` ID 100は
  `maxFunctionDefs=1` のまま出力された。
- 区間規則 `_interval_fixed` を追加（生成側
  `storage_plan._ml_interval_fixed` の複写、一致をテストで
  照合）。`ODD/EVEN` は `[0,1]`、列内setterで証明できた
  平坦丸めモード下で同点でなければ単点。`ROUND/NROUND`
  自体は未証明のまま、クランプで上界が証明できる場合だけ
  計上。`MPPEM` 下界0のみ供給し、
  `MPS/GETINFO/GC/MD/RS/RCVT/DEPTH` は未証明のまま。
  資源要求量は証明済み上界で計上し、FDEF ID・IDEF opcode・
  デルタ個数等は単点区間だけ確定（非単点IDは確定とせず
  誤拒否を増やさない）。ZPは明示 `SZP*` で証明できる可能
  集合、RP/loopは証明済み有限上界、丸めモードは列内setter
  証明分だけ追跡。入口状態・呼出／ジャンプ越し状態は仮定
  せず、診断追加なし。
- 新規`modify/test_compiler54_k05.py` 64/64 PASS。旧期待
  追随は test_compiler53 の3形と test_compiler51 の1形を
  計上強化方向へ（理由コメント付き、期待緩和なし）。
  生成バイト変化は今回証明できる保持添字・点番号・FDEF IDが
  宣言／割当ベースを超える形の
  `maxStorage/maxTwilightPoints/maxZones/maxFunctionDefs`・
  cvt件数・新規割当位置（とチェックサム）のみに限定。
  分類不変形ハッシュ3件一致。DejaVu要求量
  (148,254,0) ≤ 宣言 (153,255,16)、システムフォント
  1,874件も全件要求量≤宣言。
- 仕様は変更履歴54追記のみ、条項新設なし。MUST行300・
  出現423不変。編集後仕様SHA-256
  `f60dce4b18babb64aa0619246fb10f646b765481d6b6e63a50547bce5b42e4a9`。
  `modify/modify-profile.md`へ追随。CVT規範の本文明記は
  生成表再生成と一体で判断する課題として残置。
- 残FAIL: 上界の証明できない動的・負・65,535以上の保持
  添字／点番号、`ROUND/NROUND` 自体由来、深さ不一致・
  呼出・ジャンプ後に証明が切れる形、入口・呼出越し
  ZP/RP/loop/丸め状態、未知loopの最初の点群、動的IDEF
  以後の復号・再定義opcode越し、非単点・動的・範囲外
  保持FDEF ID、警告付き保持ピーク、CVT規範本文明記、
  負／無界CVT添字（生成側）、注釈なし素通り（意図的維持）、
  serif TH067、UNINTEGRATED 3件。

## 系統B（`reports/compiler54-k08.md`）

- 共有なし異節・行距離87–95 主317／曖昧139（計456ペア）を
  全件裁定した（主C2/D315、曖昧C0/D139、確定矛盾0件は
  スライス内のみ、義務矛盾不在は未証明）。87–93は計349
  ペアで目安に届かなかったため実測で上端を95へ調整した。
  根拠名指し機械照合欠落0、分割算術・ペア単位一致・
  マスク述語等価性を機械検証し生成器へ取り込み済み。
  新規`ga-lean/test_compiler54_k08.py` 15チェック全PASS。
- 系統Aの仕様編集（変更履歴54）で仕様ハッシュが移動した
  ため、統合時に生成表を再生成・syncした。条項527・
  曖昧70・全ペア集合は不変で、生成器2件・sync `--check`
  PASSを統合時点でも再確認した。lean_splitのmain_sha256
  ピンは実測値へ追随（期待緩和なし）。
- semantic71単体（16,342行）Lean 4.22.0コンパイルは
  timeout 60秒で未完了・成功未確認。主Lean全体
  単一ファイルも未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし異節・距離96以上
  主42,874／曖昧11,805、素のマーカーなし義務、
  マーク付き曖昧形式の独立義務ペアリング、
  may/shouldペアリング、df境界依存（既存スライス）。

## 統合回帰

- 統合回帰は`logs/compiler54-integration-regression.log`
  （前弾108スイート＋新規2スイート＝110スイート逐次、
  全てexit 0）。受け入れは PASS 31 / FAIL 0 / 全31件（分母は
  31件のみ、他スイートと合算しない）。UNINTEGRATEDの
  FAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05 tz_*最終値・注釈なし素通り・
  型証明不能WS[]・入口未証明経路等のMayLeak過剰近似・
  区間の証明できない動的点番号/RP間接参照のZone0計上・
  負/無界CVT添字・CVT規範の本文明記・保持上限超過等、
  K06総命令数上限、
  K08義務矛盾不在未証明・未裁定層（共有なし異節・距離96以上
  42,874/11,805等）・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067、
  DSIG暗号検証なし、Python 3.10/3.11未検証、
  ライセンス未宣言。rc64凍結版は不変。
