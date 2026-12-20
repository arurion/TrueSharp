# コンパイラ第四十五弾 統合報告（2026-12-20）

K05残FAIL縮小（系統A）とK08共有なし異節・行距離21–34層の
全件裁定（系統B）を統合した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## 系統A（`reports/compiler47-residual.md`）

- 資源計上の対称性から安全側でない既存受理
  「maxFunctionDefsの出力欠落」を発見し是正。仕様5.2節の式は
  `maxFunctionDefs = Count(ReachableUserFunctions) +
  Count(ReferencedCompilerHelpers)` で資源段も算定・TH110判定
  するのに、Standaloneのmaxp出力は80固定だった。到達可能
  関数81件（100件・200件、79件＋除算helper2件でも）が
  codes=[]で受理・生成され、fpgmにFDEF 81件出るのに
  `maxp.maxFunctionDefs=80`。Zone 0点（compiler40）・CVT添字
  （compiler46）と同形の計上済み資源の出力欠落。
- `kit/patched/fullpath.py` の `_synthesize_tables` で
  `max_fdefs=max(80, function_count)` を書くよう変更。80の下限は
  maxZones=2・maxStackElements下限32と同種の安全側過剰として
  残し、80件以下は生成バイト不変。診断追加・誤拒否追加なし。
  Modifyは従来から正しく変更なし。
- CVT規範の本文明記は、義務条項数とK08生成表へ影響するため
  本弾では行わず、変更履歴46に判断を明記して生成表再生成と
  一体で判断する次弾以降の課題として残置。
- 新規`modify/test_compiler47_k05.py` 18/18、旧期待追随なし。
  生成バイト変化はfunction_count>80の形の
  `maxp.maxFunctionDefs`（とチェックサム）のみに限定。
  分類不変形ハッシュ4件一致。
- 仕様は変更履歴46追記のみ、条項新設なし、MUST行300・
  出現423不変。編集後仕様SHA-256
  `774b01b2a5ec9d1bacbfd9e5626f3a1ac4953e071fa0bc04af107a1177496ada`。
- 残FAIL: 負/無界CVT添字、直接API raw CVT参照、CVT規範の
  本文明記、MPS/GETINFO/GC/MD/RS/RCVT由来とMPPEMそのものの
  動的点番号、証明できないRP間接参照、単独raw入口依存・
  入口未証明経路、SROUND下/同点ODD・EVEN、ROUND/NROUND個数、
  tz_*最終値、注釈なし素通り（意図的維持）、型証明不能WS[]、
  保持上限超過、maxZones要求0でも2とmaxFunctionDefs下限80の
  安全側過剰、UNINTEGRATED 3件。

## 系統B（`reports/compiler47-k08.md`）

- 共有なし異節・行距離21–34 主363／曖昧86（計449ペア）を
  全件裁定した（主C5/D358、曖昧C1/D85、確定矛盾0件は
  スライス内のみ、義務矛盾不在は未証明）。根拠名指し
  機械照合欠落0、分割算術（386+363+45,337=46,086、
  74+86+12,581=12,741）・ペア単位一致・マスク述語等価性を
  機械検証し生成器へ取り込み済み。
  新規`ga-lean/test_compiler47_k08.py` 15チェック全PASS。
- 系統Aの仕様編集で仕様ハッシュが移動したが、再生成・sync
  済みで条項527・曖昧70・全ペア集合は不変、生成差分は
  仕様ハッシュ行のみ。統合時点でも生成器2件・sync
  `--check` PASSを再確認した。
- semantic71単体（11,967行）Leanコンパイルは
  timeout 90秒で未完了・成功未確認。主Lean全体
  単一ファイルも未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし異節・距離35以上
  主45,337／曖昧12,581、素のマーカーなし義務、
  マーク付き曖昧形式の独立義務ペアリング、
  may/shouldペアリング、df境界依存（既存スライス）。

## 統合回帰

- 統合回帰は`logs/compiler47-integration-regression.log`
  （前弾94スイート＋新規2スイート＝96スイート逐次）。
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
  K08義務矛盾不在未証明・未裁定層（共有なし異節・距離35以上
  45,337/12,581等）・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067、
  DSIG暗号検証なし、Python 3.10/3.11未検証、
  ライセンス未宣言。rc64凍結版は不変。
