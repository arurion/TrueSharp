# コンパイラ第五十弾 統合報告（2026-12-20）

K05残FAIL縮小（系統A）とK08共有なし異節・行距離72–79層の
全件裁定（系統B）を統合した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## 系統A（`reports/compiler52-residual.md`）

- 残FAIL「証明できない保持FDEF IDの`maxFunctionDefs`反映」の
  証明可能な部分集合として、保持FDEF IDの証明範囲を拡大した。
  50+50の計算でID 100を定義する保持FDEFが、`fpgm=keep`・
  宣言1では`maxFunctionDefs=51`、保持prepでは宣言1のまま
  受理・生成され、`keep-append`では`BaseFDEF=51`で新規関数が
  保持関数100へ衝突し得た（安全側でない既存受理）。逆に
  保持prep／グリフの計算IDは直前PUSHでないため証明不能と
  され、衝突しない新規関数追加でもTH073だった（誤拒否）。
- `modify/modify_proto.py`に定数スタック模擬のFDEF ID証明走査
  `_scan_fdef_ids`を新設し、既存fpgm最大ID（BaseFDEF・keep
  宣言修復）と保持prep/グリフ確定ID（衝突ガード・宣言修復）の
  両方へ使用。定数演算（exact MUL/DIV含む、ODD/EVEN・
  ROUND/NROUNDは畳まない）・スタック操作・両枝一致分岐合流・
  FDEF/IDEF本体セグメントで決まるIDだけ確定とし、入口
  スタックは仮定しない。呼出・同一セグメントのジャンプ・
  再定義opcode実行・動的/範囲外IDは証明不能のまま。
  他コンポーネント/PayloadのIDEF再定義は実行順序で遮断。
  `keep-append`で新規関数を足す際の証明不能保持fpgm FDEFは
  TH073（診断追加はこの形のみ）。
- 新規`modify/test_compiler52_k05.py` 60/60 PASS、旧期待
  追随1件（FDEF本体内ジャンプの証明拡大）。生成バイト変化は
  計算で決まる保持IDが宣言/BaseFDEFより大きい形の
  `maxp.maxFunctionDefs`と新規関数ID配置（とチェックサム）、
  および粗い旧走査の過大計上形で宣言/BaseFDEFが正確値へ
  下がる分のみ。分類不変形ハッシュ3件一致。
- 仕様は変更履歴52追記のみ、条項新設なし。MUST行300・
  出現423不変。編集後仕様SHA-256
  `2880c9525f25f2c7fce958e34ca7abc18d1b2a065d035d704f5e2781ae192c3d`。
  `modify/modify-profile.md`へ追随。CVT規範の本文明記は
  生成表再生成と一体で判断する課題として残置。
- 残FAIL: 動的・範囲外・ジャンプ後・呼出越し・再定義opcode
  越しの保持FDEF ID、動的IDEF以後の復号、入口・呼出越し
  ZP/RP/loop状態下の保持Zone 0参照、動的/負/65,535以上の
  保持点番号・Storage/CVT添字、SROUND下/同点ODD・EVEN、
  ROUND/NROUND由来個数、区間証明不能な動的点番号/RP
  間接参照Zone0計上、負/無界CVT添字、CVT規範本文明記、
  tz_*最終値、注釈なし素通り（意図的維持）、型証明不能WS[]、
  保持上限超過、警告付き保持ピーク、serif TH067、
  UNINTEGRATED 3件。

## 系統B（`reports/compiler52-k08.md`）

- 共有なし異節・行距離72–79 主349／曖昧90（計439ペア）を
  全件裁定した（主C2/D347、曖昧C0/D90、確定矛盾0件は
  スライス内のみ、義務矛盾不在は未証明）。根拠名指し機械
  照合欠落0、分割算術・ペア単位一致・マスク述語等価性を
  機械検証し生成器へ取り込み済み。新規
  `ga-lean/test_compiler52_k08.py` 15チェック全PASS。
- 系統Aの仕様編集によるハッシュ移動後も再生成・sync済みで
  条項527・曖昧70・全ペア集合は不変。統合時点でも生成器
  2件・sync `--check` PASSを再確認した。
- semantic71単体（15,032行）Lean 4.22.0コンパイルは
  timeout 60秒で未完了・成功未確認。主Lean全体
  単一ファイルも未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし異節・距離80以上
  主43,527／曖昧12,057、素のマーカーなし義務、
  マーク付き曖昧形式の独立義務ペアリング、
  may/shouldペアリング、df境界依存（既存スライス）。

## 統合回帰

- 統合回帰は`logs/compiler52-integration-regression.log`
  （前弾104スイート＋新規2スイート＝106スイート逐次、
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
  K08義務矛盾不在未証明・未裁定層（共有なし異節・距離80以上
  43,527/12,057等）・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067、
  DSIG暗号検証なし、Python 3.10/3.11未検証、
  ライセンス未宣言。rc64凍結版は不変。
