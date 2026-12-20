# コンパイラ第五十一弾 統合報告（2026-12-20）

K05残FAIL縮小（系統A）とK08共有なし異節・行距離80–86層の
全件裁定（系統B）を統合した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## 系統A（`reports/compiler53-residual.md`）

- 保持コード定数資源走査（compiler50 Storage/CVT/IDEF・
  compiler51 Zone 0点）の証明範囲を拡大した。根本原因は
  定数スタック模擬が2箇所にあり規則が乖離していたこと：
  資源走査は `ADD/SUB/MAX/MIN・ABS/NEG` のみ＋分岐合流で
  stack破棄、compiler52のFDEF ID証明は exact `MUL/DIV・
  FLOOR/CEILING・比較/論理・NOT`＋両枝一致合流まで証明可能
  だった。
- 是正前は `PUSH 100,64; MUL; RS`（RS[100]）保持prep＋
  `maxStorage=1`、両枝 `PUSH 100` のRS＋宣言1、MUL由来
  `RCVT[100]`＋cvt 1件、`SZP2=0`＋MUL由来GC点100＋
  `maxTwilightPoints=0` がいずれも宣言不足のまま受理・生成
  されていた。Storage/CVTは割当ベースも宣言値から決まるため
  新規割当が保持スロット/エントリへ重なり得る安全側でない
  既存受理だった。`SZP/SLOOP/SRP` 値・IDEF opcodeも同じ
  畳み込み不足で証明不能だった。
- `modify/modify_proto.py` の畳み込みを
  `_fold_binary/_fold_unary` へ一本化し両走査で共用
  （MUL/DIVはexactのみ、溢れ・0除算は未知化、ODD/EVEN・
  ROUND/NROUNDは畳まない）。資源走査の分岐合流でZP/RP/loop
  状態に加えstackも両枝一致分だけ保持（深さ不一致は破棄）。
  入口状態は仮定せず、診断追加なし。計算IDEF opcodeが確定
  するようになり、他命令列のZone 0計上は全面停止ではなく
  当該opcode遮断のみになった。
- 新規`modify/test_compiler53_k05.py` 65/65 PASS、旧期待
  追随0件。生成バイト変化は今回証明できるようになった保持
  添字・点番号が宣言/割当ベースを超える形の
  `maxp.maxStorage/maxTwilightPoints/maxZones`・cvt件数
  （0パディング）・新規Storage/CVT割当位置（とチェックサム）
  のみに限定。分類不変形ハッシュ3件一致。DejaVuSans保持
  要求量 (148, 254, 0) ≤ 宣言 (153, 255, 16) で過大計上なし。
- 仕様は変更履歴53追記のみ、条項新設なし。MUST行300・
  出現423不変。編集後仕様SHA-256
  `0b6d13e60b335f0ceb622f0ed49f38b4b2a0cc370c0bf325abedfa8126483113`。
  `modify/modify-profile.md`へ追随。CVT規範の本文明記は
  生成表再生成と一体で判断する課題として残置。
- 残FAIL: 動的・負・65,535以上の保持点番号/Storage/CVT
  添字、非exact MUL/DIV・ODD/EVEN・ROUND/NROUND由来、
  両枝不一致・呼出・ジャンプ後に証明が切れる形、入口・
  呼出越しZP/RP/loop状態下の保持Zone 0参照、動的IDEF以後
  の復号・再定義opcode越し、動的/範囲外/ジャンプ後等の保持
  FDEF ID、警告付き保持ピーク、負/無界CVT添字（生成側）、
  CVT規範本文明記、SROUND下/同点ODD・EVEN、ROUND/NROUND
  由来個数、tz_*最終値、注釈なし素通り（意図的維持）、
  型証明不能WS[]、保持上限超過、serif系TH067、
  UNINTEGRATED 3件。

## 系統B（`reports/compiler53-k08.md`）

- 共有なし異節・行距離80–86 主336／曖昧113（計449ペア）を
  全件裁定した（主C2/D334、曖昧C0/D113、確定矛盾0件は
  スライス内のみ、義務矛盾不在は未証明）。根拠名指し機械
  照合欠落0、分割算術・ペア単位一致・マスク述語等価性を
  機械検証し生成器へ取り込み済み。新規
  `ga-lean/test_compiler53_k08.py` 15チェック全PASS。
- 系統Aの仕様編集によるハッシュ移動後も再生成・sync済みで
  条項527・曖昧70・全ペア集合は不変。統合時点でも生成器
  2件・sync `--check` PASSを再確認した。
- semantic71単体（15,666行）Lean 4.22.0コンパイルは
  timeout 60秒で未完了・成功未確認。主Lean全体
  単一ファイルも未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし異節・距離87以上
  主43,191／曖昧11,944、素のマーカーなし義務、
  マーク付き曖昧形式の独立義務ペアリング、
  may/shouldペアリング、df境界依存（既存スライス）。

## 統合回帰

- 統合回帰は`logs/compiler53-integration-regression.log`
  （前弾106スイート＋新規2スイート＝108スイート逐次、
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
  K08義務矛盾不在未証明・未裁定層（共有なし異節・距離87以上
  43,191/11,944等）・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067、
  DSIG暗号検証なし、Python 3.10/3.11未検証、
  ライセンス未宣言。rc64凍結版は不変。
