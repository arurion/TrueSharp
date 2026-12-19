# コンパイラ第二十八弾 統合報告（2026-12-20）

MayLeak過剰近似とasmブロック間状態の是正（系統A）と、
K08ゲート外表層共有残余df17..18帯層の全件裁定
（系統B）を統合した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## 系統A（`reports/compiler30-residual.md`）

- MUL/DIV由来個数は、数学的にexactで中間積が符号付き
  32bit内に収まる場合のみ畳み込むよう、tsc／
  storage_plan／fullpathで統一した。fullpathが非exact
  個数を受理していた安全側でない不整合を是正し、
  非exact形はTH115化する。単項畳み込み不具合と
  ADD/SUB/NEG/ABSの32bitラップも統一した。
- 連続raw文では証明済み出口loopを次文へ持ち越し、
  fullpath asm解析ではブロック間loop/ZP持ち越しの
  保守的状態機械を実装した。入口loop=1は仮定しない。
- 新規 `modify/test_compiler30_k05.py` 52/52、関連回帰
  全てexit 0、旧期待追随0件、受け入れ31/31。
  生成バイト変化3件（保護列が外れる是正そのもの）、
  分類不変4件はハッシュ一致。
- 仕様変更履歴29追加、条項新設なし、MUST行300・
  出現423不変。
- 残FAIL: 入口loop単独raw、介在文経由の持ち越し、
  動的個数、非exact MUL/DIV、ODD/EVEN・
  ROUND/NROUND由来個数、合流後未知化、動的点番号の
  Zone 0計上なし、tz_*、注釈なし素通り、型証明不能
  WS[]、保持上限超過、UNINTEGRATED 3件。

## 系統B（`reports/compiler30-k08.md`）

- K08ゲート外表層共有残余df17..18帯層 主577／曖昧67を
  全件裁定し、主C30/D547・曖昧C3/D64、確定矛盾0件
  （このスライス内のみ）。生成器へ取り込み済み、
  新規 `ga-lean/test_compiler30_k08.py` 26/26、
  K08回帰全緑。
- semantic71単体3,755行はLean 4.22.0 `-j1`で
  exit 0・警告なし（18分51秒）。主Lean全体単一
  ファイルは未実施、義務矛盾不在は未証明。
- 系統A仕様編集前後で条項527・曖昧70・スライス
  ペア集合が同一（新規0／消滅0）であることを確認し、
  生成表は再生成・sync済み。統合時にも現行仕様
  SHA-256
  `f1a5c5c2a564cd9df5c336b75c6dabc856dfc30bd7a9bad5ec7ea51f66ce5467`
  で生成器2件とsyncの `--check` がPASSし、再生成は
  不要だった（候補ペア計数は生成器出力で不変）。
- 残余ゲート 主3,953／曖昧694、その他未裁定層も
  多数残る。次帯候補はdf20..（df20のみ主+31、
  df20..25主+171は選定時実測）。

## 統合回帰

- 統合回帰は `logs/compiler30-integration-regression.log`
  （前弾60スイート＋新規2スイート＝62スイート逐次、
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
