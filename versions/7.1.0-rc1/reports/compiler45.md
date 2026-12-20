# コンパイラ第四十三弾 統合報告（2026-12-20）

K05残FAIL縮小（系統A）とK08共有なし同一節・行距離61以上層の
全件裁定（系統B）を統合した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## 系統A（`reports/compiler45-residual.md`）

- 補助解析への区間追跡配線。`kit/patched/ws_guard.py` の
  `_fold` が exact 畳み込み統一から漏れた唯一の複写で、
  非exact MUL/DIVを切り捨て畳み込みしていたため、
  `MUL(12,12)` スロットWS[]が既知スロットと誤認され
  E03ガードなしで受理・生成されていた（安全側でない
  既存受理）。`modify/source.py` のTH116事前検査にも
  同じ旧式畳み込みが残存していた。
- ws_guard / storage_plan.analyze_raw_access /
  generate._raw_may_write / source事前検査 / stackpeak へ
  証明区間スタックを配線（区間規則5複写、ランダム
  2,000件×10演算で一致照合・不一致0）。単点個数・
  単点添字・単点オフセット/fidを解決。スロット自体は
  定数でのみ既知とし、区間単点スロットはcompiler42
  裁定どおり動的・ガード維持。非単点区間の全値が
  禁止範囲にあるWS/RSはTH116優先。
- 新規`modify/test_compiler45_k05.py` 45/45、旧期待追随
  2スイート5件（stackpeak区間追跡によるmax_stack合成値
  低下、理由コメント付き、期待緩和なし）。生成バイト
  変化は非exact MUL/DIVスロットへのガード挿入、単点
  個数・添字で既知化するスロットのガード除去、
  stackpeak推定低下によるmaxStackElements合成値の変化に
  限定。分類不変形ハッシュ4件一致。
- 仕様は変更履歴44追記のみ、条項新設なし、MUST行300・
  出現423不変。編集後仕様SHA-256
  `aeba778eada63e899a1f2756e08fed874a2f36330aa87fa1f166de1dcbfa7b16`。
- 残FAIL: MPS/GETINFO/GC/MD/RS/RCVT由来とMPPEMそのもの
  の動的点番号、暗黙極値依存端、巻き戻り・溢れ排除
  不能形、被除数未証明DIV、証明できないRP間接参照、
  上界65,534超頭打ち、単独raw入口依存・入口未証明経路、
  SROUND下/同点ODD・EVEN、ROUND/NROUND個数、tz_*最終値、
  注釈なし素通り（意図的維持）、型証明不能WS[]、
  保持上限超過、maxZones要求0でも2の過剰、UNINTEGRATED 3件。

## 系統B（`reports/compiler45-k08.md`）

- 共有なし同一節・行距離61以上 主253／曖昧12（計265
  ペア）を全件裁定し、同一節カテゴリ（主1,726／曖昧391）
  が完結した（主C0/D253、曖昧C0/D12、確定矛盾0件は
  スライス内のみ、義務矛盾不在は未証明）。根拠名指し
  機械照合欠落0、分割算術・ペア単位一致・マスク述語
  等価性（不一致0）を機械検証し生成器へ取り込み済み。
  新規`ga-lean/test_compiler45_k08.py` 18/18。
- 統合時に系統Aの仕様編集後の現行仕様で生成表を
  再生成・syncし、条項527・曖昧70・全ペア集合不変、
  生成器2件・sync `--check` PASSを再確認した。
  lean_splitのmain_sha256ピンは実測値へ追随
  （期待緩和なし）。
- semantic71単体（10,826行）Leanコンパイルは
  timeout 60秒で未完了・成功未確認。主Lean全体
  単一ファイルも未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし異節 主46,086／曖昧12,741、
  素のマーカーなし義務、マーク付き曖昧形式の独立義務
  ペアリング、may/shouldペアリング、df境界依存
  （既存スライス）。

## 統合回帰

- 統合回帰は`logs/compiler45-integration-regression.log`
  （前弾90スイート＋新規2スイート＝92スイート逐次。
  初回lean_splitのmain_sha256ピンstale 1件は実測値へ
  追随後の個別再実行で緑、全てexit 0）。受け入れは
  PASS 31 / FAIL 0 / 全31件（分母は31件のみ、他スイートと
  合算しない）。UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05 tz_*最終値・注釈なし素通り・
  型証明不能WS[]・入口未証明経路等のMayLeak過剰近似・
  区間の証明できない動的点番号/RP間接参照のZone0計上・
  保持上限超過等、K06総命令数上限、
  K08義務矛盾不在未証明・未裁定層（共有なし異節
  46,086/12,741等）・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067、
  DSIG暗号検証なし、Python 3.10/3.11未検証、
  ライセンス未宣言。rc64凍結版は不変。
