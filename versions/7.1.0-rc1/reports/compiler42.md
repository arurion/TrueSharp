# コンパイラ第四十弾 統合報告（2026-12-20）

K05残FAIL縮小（系統A）とK08共有なし同一節・行距離7–20層の
全件裁定（系統B）を統合した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## 系統A（`reports/compiler42-residual.md`）

- compiler41の上界解析を区間 `[lo, hi]` へ拡張した。是正前は
  両側クランプ形でも下界が無く上界が証明できず、
  `MAX(MIN(MPPEM,5),0)` のABS、クランプ同士のADD/SUB、NEG、
  MUL/DIVをZone0点とするGCがtwilight計上0で受理されていた
  （安全側でない既存受理）。
- `kit/patched/fullpath.py` に `_asm_interval` と下界スタックを
  追加し、MIN/MAX・比較・AND/OR/NOT/ODD/EVEN・ABS/NEG・
  ADD/SUB・MUL/DIV・FLOOR/CEILINGの区間規則（巻き戻り込みで
  全入力に成立するもののみ。MUL/DIVは中間積がint32内で正確な
  商範囲のfloor/ceilで挟み丸め方式非依存）とIF合流を配線した。
  単点へ潰れる区間はloop/デルタ個数・CINDEX/MINDEX添字・
  Zoneレジスタ・RP代入・Zone0点で正確値として解決し、均衡形の
  TH115/MayLeak誤拒否と単点SZP2=1の過剰計上を解消した。
  単点点65,535以上は定数点と同じくTH109（上界のみの
  65,535頭打ちは維持）。同一規則を `kit/patched/tsc.py` と
  `modify/storage_plan.py` へ複写し、3複写の一致をランダム区間
  4,000件で照合（不一致0）、区間規則の健全性をサンプル全数で
  点検（違反0）。WS[]/RS[]スロットは単点でも動的分類のまま
  維持し、入口状態の仮定は増やしていない。
- 新規`modify/test_compiler42_k05.py` 69/69、旧期待追随0件。
  生成バイト変化は区間でZone0要求が正になる形の
  `maxTwilightPoints`（+チェックサム）、単点SZPで要求が下がる
  形、単点個数で受理化する形、raw単点個数でMayLeak保護列が
  外れる形に限定。分類不変形はcompiler40/41ピンでハッシュ一致。
- 仕様は変更履歴41追記のみ、条項新設なし、MUST行300・
  出現423不変。編集後仕様SHA-256
  `f2d9820531b6350e9b224ebbcc4991f46785321465e724a18ba0ad34bfea74a1`。
  `modify/modify-profile.md` へ追随文を追加。
- 残FAIL: 区間の証明できない動的点番号（下界の無いABS等）と
  証明できないRP間接参照のZone0計上、上界頭打ち分、入口依存の
  単独raw、入口未証明経路、単点クランプの無いSROUND下/同点
  ODD・EVENとROUND/NROUND由来個数、非exact MUL/DIVの正確値、
  証明不能推移呼出、到達不能入れ子ブロック、tz_*最終値、
  注釈なし素通り（意図的維持、strict_typesあり）、
  型証明不能WS[]、保持上限超過、UNINTEGRATED 3件。
  stackpeak/ws_guard/generate側の補助解析は区間を持たず
  保守的なまま。

## 系統B（`reports/compiler42-k08.md`）

- 共有なし同一節・距離7以上（主1,225／曖昧251）から
  行距離7–20層 主318／曖昧79（計397ペア）を選定し全件
  裁定した（主C20/D298、曖昧C5/D74、確定矛盾0件は
  このスライス内のみ、義務矛盾不在は未証明）。根拠名指し
  機械照合欠落0、分割算術（主宇宙58,500・曖昧宇宙16,080、
  距離7–20＋距離21以上＝前弾残余1,225/251等）と
  compiler22分割カテゴリとのペア単位一致（順序含む）、
  マスク述語と`shares_no_token`の両宇宙等価性（不一致0）を
  機械検証した。
- 生成器へ取り込み済み（`share_nothing_near_analysis`拡張、
  生成時assert付き、Lean述語・ペア表318/79・非空虚性定理
  追加）。新規`ga-lean/test_compiler42_k08.py` 18/18。
  系統Aの仕様編集でハッシュが移動したため現行仕様で生成表を
  再生成・syncし、条項527・曖昧70・全ペア集合は不変
  （差分は仕様ハッシュ行のみ）、生成器2件・syncの
  `--check` PASSを統合時点でも再確認した。
- semantic71単体（9,405行）のLeanコンパイルはtimeout
  180秒で未完了・成功未確認。主Lean全体単一ファイルも
  未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし同一節・距離21以上
  主907／曖昧172、共有なし異節 主46,086／曖昧12,741、
  素のマーカーなし義務、マーク付き曖昧形式の独立義務
  ペアリング、may/shouldペアリング、df境界依存
  （既存スライス）。

## 統合回帰

- 統合回帰は`logs/compiler42-integration-regression.log`
  （前弾84スイート＋新規2スイート＝86スイート逐次、全て
  exit 0）。受け入れは PASS 31 / FAIL 0 / 全31件
  （分母は31件のみ、他スイートと合算しない）。
  UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05 tz_*最終値・注釈なし素通り・
  型証明不能WS[]・入口未証明経路等のMayLeak過剰近似・
  区間の証明できない動的点番号/RP間接参照のZone0計上・
  保持上限超過等、K06総命令数上限、
  K08義務矛盾不在未証明・未裁定層・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067、
  DSIG暗号検証なし、Python 3.10/3.11未検証、
  ライセンス未宣言。rc64凍結版は不変。
