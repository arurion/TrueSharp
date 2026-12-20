# コンパイラ第三十四弾 統合報告（2026-12-20）

K05残FAIL縮小（系統A）とK08ゲート残余
df>54帯・must有り/mustNotなし「場合」残余の
coded mustのみ部分層の全件裁定（系統B）を統合した。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか
既知残FAILは未解消（FAIL表示を維持）。rc64凍結ZIP
SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## 系統A（`reports/compiler36-residual.md`）

- when/stab/compose 合流を是正した。合法 when は
  Phase 4（被補間点は Phase 5 Post-IP）、stab は
  Phase 7 で Phase 3 全 asm と RestoreDefaultGS より後、
  compose は構造宣言で命令なし。生成スカラー列も
  三者を読み飛ばし raw 同士は既に隣接しているため、
  Phase 3 の loop/ZP/丸め状態への遷移は恒等である。
  従来は未モデルとして全出口未知化し、証明済み
  loop=2 と均衡 SHP 2点の間に挟まるだけで均衡形も
  リーク形も一律 TH115 だった。
- 入口状態の仮定なし。スパン解析不能・stray else・
  asm自体が when/stab 内の形は従来どおり未知化し、
  誤拒否を増やさない。安全側でない既存受理は
  調査範囲で見つからず、リーク形・条件付き合流・
  ROFF/SROUND下ODD・入口依存形の TH115 維持と、
  違法配置では配置診断が残り受理にならないことを
  テストで固定した。
- 新規 `modify/test_compiler36_k05.py` 44/44、
  旧期待追随0件。生成バイト変化は受理化3件のみ、
  分類不変4件はハッシュ一致（when第一ブロック前／
  全asm後の同一ハッシュが Phase 順序の裏付け）。
- 仕様は変更履歴35追記のみ、条項新設なし、
  MUST行300・出現423不変。編集後仕様 SHA-256
  `0e9a42036a40cf3dc30bddaa32dfc012d2127a725c146f021587b430f3fe2b56`。
- 残FAIL: 入口loop/入口丸め依存・第一ブロック前
  呼出のRTG未証明、SROUND下/同点ODD・EVEN、
  ROUND/NROUND、非exact MUL/DIV、証明不能推移呼出
  may合流、到達不能入れ子ブロック入口証明、
  動的点番号Zone0計上なし、tz_*、注釈なし素通り、
  型証明不能WS[]、保持上限超過、UNINTEGRATED 3件。

## 系統B（`reports/compiler36-k08.md`）

- ゲート残余 主1,736/曖昧99 から、df>54帯・
  must有り/mustNotなし「場合」残余の coded mustのみ
  部分層 主475/曖昧0 を実測選定し全件裁定した
  （主C32/D443、確定矛盾0件はこのスライス内のみ）。
  根拠文の全メンバー名指しを機械照合（欠落0）。
  帯分割算術（場合残余1,015＝本スライス475＋
  mustNot側coded残余540）と compiler35 残余との
  ペア単位一致を機械検証した。eligible-df0..1層
  主721/曖昧99 は表現変更が Lean コンパイル
  未完了状況へ直接乗るため見送った。
- 生成器へ取り込み済み、新規
  `ga-lean/test_compiler36_k08.py` 23/23、
  K08回帰全緑。生成器2件・sync の `--check` PASS を
  統合時点でも再確認した。系統A仕様編集前後で
  条項527・曖昧70・本スライスのペア集合が同一
  （新規0/消滅0）であることを機械確認し、生成表は
  再生成・sync済み（差分は仕様ハッシュ行のみ）。
- semantic71単体（6,744行）の Lean コンパイルは
  この環境に lean バイナリがなく未実施・成功未確認。
  主Lean全体単一ファイルも未実施、義務矛盾不在は未証明。
- 残余ゲート 主1,261/曖昧99（mustNot側coded
  場合残余540/0＋eligible層721/99）、その他
  未裁定層も残る。次候補は540/0の全件裁定で
  df>54帯完結。

## 統合回帰

- 統合回帰は `logs/compiler36-integration-regression.log`
  （前弾72スイート＋新規2スイート＝74スイート逐次、
  全てexit 0）。受け入れは PASS 31 / FAIL 0 / 全31件
  （分母は31件のみ、他スイートと合算しない）。
  UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05 tz_*最終値・注釈なし
  素通り・型証明不能WS[]・入口loop/入口丸め依存等の
  MayLeak過剰近似・保持上限超過等、K06総命令数上限、
  K08義務矛盾不在未証明・未裁定層・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067、
  DSIG暗号検証なし、Python 3.10/3.11未検証、
  ライセンス未宣言。rc64凍結版は不変。
