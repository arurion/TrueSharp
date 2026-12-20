# コンパイラ第五十五弾 統合報告（2026-12-20）

K05残FAIL縮小（系統A）とK08共有なし異節・行距離113–121層の
全件裁定（系統B）を統合した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## 系統A（`reports/compiler57-residual.md`）

- `head` バウンディングボックス＋`hhea` 4欄
  （`advanceWidthMax`／`minLeftSideBearing`／
  `minRightSideBearing`／`xMaxExtent`）が実態より小さい
  破損入力の保持を是正した。是正前は `head` 全0・
  `advanceWidthMax=1`・`minLeftSideBearing=
  minRightSideBearing=500`・`xMaxExtent=1` の入力
  （実態 `head (100,0,924,1400)`、1024、100、100、924）が
  整列のみで受理・生成され、出力も破損宣言のままだった
  安全側でない既存受理である。
- グリフヘッダbbox（出力でも保持される）と `hmtx`
  advance／lsbから実態を数え（座標展開なし、輪郭数0は
  対象外）、宣言を包含方向へだけ広げる。`hhea`／`hmtx` は
  生バイト列で判定し修復時のみ `hhea` を実体化する
  （正常入力では両方未実体化をテストで固定）。切断ヘッダ・
  `numberOfHMetrics` 不正・int16超過分は数えず残FAIL。
  `ascender`／`descender`・`OS/2` の `sTypo*`／`usWin*` は
  設計上の行メトリクスで包含しない実書体が実在するため
  対象外とした（システムフォント1,844件中
  `usWinAscent < yMax` 468件、`usWinDescent < -yMin` 560件）。
- 新規`modify/test_compiler57_k05.py` 30/30 PASS。旧期待
  追随1件（`test_compiler9_save_perf.py` の pipeline anchor
  SHA。Sazanamiの `minRightSideBearing` 宣言-51が
  ヘッダ基準実態-53を包含しておらず修復で広がるため、
  理由コメント付きで更新、緩和ではない）。分類不変形
  ハッシュ3件一致。関連回帰38スイート逐次全exit 0。
- 仕様は変更履歴57追記のみ、条項新設なし。MUST行300・
  出現423不変。編集後仕様SHA-256 `beca7c5b…0ce6d`。
  `modify/modify-profile.md`へ追随。CVT規範の本文明記は
  生成表再生成と一体で判断する課題として残置。
- 残FAIL: 切断ヘッダ・bbox属性なし展開済みグリフ・
  証明できない `hmtx` の実態、int16超過分、ヘッダbbox自体が
  座標より小さい形の座標実態、`ascender`／`descender`・
  `OS/2` 系、循環・欠落・切断・var複合の平坦化、
  後方ジャンプ越し保持状態、非単点・動的・範囲外
  オフセット、構造跨ぎ着地、呼出越し状態、上界証明不能な
  動的添字・点番号、ROUND/NROUND自体由来、非単点FDEF ID、
  警告付き保持ピーク、CVT規範本文明記、注釈なし素通り
  （意図的維持）、serif TH067、UNINTEGRATED 3件。

## 系統B（`reports/compiler57-k08.md`）

- 共有なし異節・行距離113–121 主373／曖昧94（計467
  ペア）を全件裁定した（主C1/D372、曖昧C0/D94、確定
  矛盾0件はスライス内のみ、義務矛盾不在は未証明）。
  113–120は424、113–122は513ペアのため実測で上端を
  121へ調整した。根拠名指し機械照合欠落0、分割算術・
  ペア単位一致・マスク述語等価性を機械検証し生成器へ
  取り込み済み。新規`ga-lean/test_compiler57_k08.py`
  15チェック全PASS。K08関連回帰55スイート全exit 0（4並列）。
- 統合時に生成器2件・sync `--check` PASSを再確認した。
  条項527・曖昧70・全ペア集合は不変（系統Aの仕様編集に
  よる差分は仕様ハッシュ行のみ）。
- semantic71単体（18,399行）Lean 4.22.0コンパイルは
  timeout 60秒で未完了・成功未確認。主Lean全体
  単一ファイルも未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし異節・距離122以上
  主41,775／曖昧11,480、素のマーカーなし義務、
  マーク付き曖昧形式の独立義務ペアリング、
  may/shouldペアリング、df境界依存（既存スライス）。

## 統合回帰

- 統合回帰は`logs/compiler57-integration-regression.log`
  （前弾114スイート＋新規2スイート＝116スイート逐次、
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
  K08義務矛盾不在未証明・未裁定層（共有なし異節・距離122以上
  41,775/11,480等）・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067、
  DSIG暗号検証なし、Python 3.10/3.11未検証、
  ライセンス未宣言。rc64凍結版は不変。
