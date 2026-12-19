# コンパイラ第二十九弾 統合報告（2026-12-20）

K05残FAIL縮小（系統A）とK08ゲート外表層共有残余
df19..38帯層の全件裁定（系統B）を統合した。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか
既知残FAILは未解消（FAIL表示を維持）。rc64凍結ZIP
SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## 系統A（`reports/compiler31-residual.md`）

- loop不変と証明できる介在スカラー文を跨いでも
  証明済み出口loopを持ち越せるようにした
  （ユーザー呼出介在は連鎖切断維持、入口loop=1は
  仮定しない）。
- ODD/EVEN由来個数は列内setterで証明できた平坦
  モード下・非同点のみ畳み込み、tsc／storage_plan／
  fullpathで統一した。ROUND/NROUNDはエンジン補償量が
  文面で固定されないため未知維持。
- fullpath合流判定を成分ごと合流へ精緻化し、
  else入口汚染の安全側でない食い違いを是正した
  （証明済みloop=2下で均衡形をTH115にしリーク形を
  受理していた実測あり）。
- 補助解析（generate／storage_plan／stackpeak）の
  非exact MUL/DIV切り捨てとODD/EVEN畳み込みを
  exactのみ／未知へ統一した。
- 新規 `modify/test_compiler31_k05.py` 65/65、
  関連回帰全てexit 0、旧期待追随1件
  （compiler30のdecl介在均衡形の分類変更）、
  受け入れ31/31。生成バイト変化2件（保護列が
  外れる是正そのもの）、分類不変3件はハッシュ一致。
- 仕様変更履歴30追記のみ、条項新設なし、
  MUST行300・出現423不変。
- 残FAIL: 入口loop単独raw、ユーザー呼出介在、
  動的個数、非exact MUL/DIV、入口／SROUND下／
  同点ODD/EVEN、ROUND/NROUND、asm無し制御介在・
  else-if連鎖・when等の合流未知化、ブロック跨ぎ
  丸めモード未追跡、動的点番号Zone0計上なし、
  tz_*、注釈なし素通り、型証明不能WS[]、
  保持上限超過、UNINTEGRATED 3件。

## 系統B（`reports/compiler31-k08.md`）

- K08ゲート外表層共有残余df19..38帯層
  主432／曖昧17を全件裁定し、主C15/D417・
  曖昧C0/D17、確定矛盾0件（このスライス内のみ）。
  生成器へ取り込み済み、新規
  `ga-lean/test_compiler31_k08.py` 28/28、
  K08回帰全緑。生成器・syncの `--check` PASS。
- semantic71単体はLean 4.22.0 `-j1`でexit 0・
  警告なし（系統A仕様編集前版。編集後再生成版との
  差分は仕様ハッシュ行のみだが再生成版そのものの
  再コンパイルは未実施）。主Lean全体単一ファイルは
  未実施、義務矛盾不在は未証明。
- 系統A仕様編集前後で条項527・曖昧70・本スライス
  ペア集合が同一（新規0／消滅0）であることを
  機械確認し、生成表は再生成・sync済み。
- 残余ゲート 主3,521／曖昧677、その他未裁定層も
  多数残る。次候補は `K:グリフ`／`J:場合` 帯か
  eligible-df0..1層（主721／曖昧99）の費用対効果
  見極め。

## 統合回帰

- 統合回帰は `logs/compiler31-integration-regression.log`
  （前弾62スイート＋新規2スイート＝64スイート逐次、
  全てexit 0）。受け入れは PASS 31 / FAIL 0 / 全31件
  （分母は31件のみ、他スイートと合算しない）。
  UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05 tz_*最終値・注釈なし
  素通り・型証明不能WS[]・入口loop単独raw等の
  MayLeak過剰近似・保持上限超過等、K06総命令数上限、
  K08義務矛盾不在未証明・未裁定層・df境界依存、
  Lean全体未完、CFF/TTC/可変フォント未対応、
  serif系TH067、DSIG暗号検証なし、Python 3.10/3.11
  未検証、ライセンス未宣言。rc64凍結版は不変。
