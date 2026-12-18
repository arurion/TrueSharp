# K04 抽出規範化 第一弾（2026-12-18）

優先順位2位 K04 に着手。**K04 完了ではない。GA／完了宣言なし。**
rc64 凍結 ZIP は不変（SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`）。
外部出力なし。

## 棚卸しで分かった最大の問題：抽出が経路ごとに別物だった

抽出実装は実質3経路（stage4=検証・Standalone生成、geo=Modify生成、
Modify直接API）で、同じセレクタが経路で違う結果になっていた。
実フォント（DejaVu Sans/Serif、62グリフ）実測で不一致：
Outer 42件、Baseline/CapHeight 33件、Extremes 143件。
既存の extractor_unify テストは lo/hi 座標と診断しか比べておらず、
これらを見逃していた。

主な食い違いと今回の統一：

1. **Outer/Inner（垂直）**: stage4/fullpath は常に Outer=左。
   仕様3.6.1-8 の中心距離に統一。距離の定義も確定した：
   実頂点（off-curve含む、Phantom除く）bbox 中点との
   対向軸平均座標の絶対差、同距離は左／下が Outer。
   `Rightmost.Outer` は右辺になる（従来の左辺は誤り）。
2. **Baseline/CapHeight**: geo は同Yラン＋インク方向フィルタで、
   斜め底辺・曲線底辺・巻き方向逆転で TH004 になっていた。
   仕様3.6.1-9 の候補辺和集合（フィルタなし）に統一。
   帯域半幅は検証・生成で共有（Modify は UPEM比例、
   `ModifyConfig.selector_band` 明示指定可・非負整数検証付き）。
   CapHeight 基準値も共有：展開済み 'H' ymax、なければ head.yMax
   （Modify生成は従来、自グリフ ymax を使っていた）。
3. **Extremes**: geo は on/off 無視で制御点を選んでいた。
   on-curve 優先・全off時のみフォールバック・タイ最小番号に統一。
   空輪郭は例外でなく TH004（geo は Undef）。仕様6.1に
   混在輪郭・implied結合点除外・空輪郭を明記。
4. **Modify生成が on-curve フラグを捨てていた**: 輪郭を (x,y) のみで
   geo へ渡し、全頂点 on-curve として制御点ポリゴンで材料判定
   していた（仕様3.6.1 MUST NOT 違反）。フラグ付きで渡すよう修正。
   `geo.Ambiguous` が生例外で漏れていたのも TH067 へ変換。
5. **同一候補タイ**: 構成頂点が同一の候補同士で TH067 を出して
   いた経路があった。同一物理ペアは畳んでからタイ判定する。

## 材料被覆 undetermined（三値化）

- 直線輪郭は有理数厳密判定で undetermined なし。
- 曲線は推定値がしきい値 `1/2-10^-9` から `10^-10` 未満の距離
  にある場合を undetermined とし、最近傍グループで選択結果を
  変え得る場合のみ TH067。構成頂点同一の重複・遠方で影響しない
  ものは診断しない。仕様3.6.1・7.2-10 に明記。
- 帯幅の経緯：当初 10^-6（blind実装の前例）→ 対称輪郭の
  被覆率ちょうど 1/2 を大量に弾くため棄却。次に
  (1/2-2e-9, 1/2) → 推定誤差 ~4e-11 の実ケース
  （c02 fuzz #220、推定 0.49999999996）を弾くため棄却。
  最終的にしきい値中心 ±10^-10 未満とした。
- 性能：全曲線対で推定値を最後まで計算すると遅いため、
  しきい値から 10^-7 以上離れて確定した時点で早期終了する
  margin 判定を入れた。

## 表現依存性の明記

同じ形状でも頂点表現（on/off配置・区間分割・重複頂点）で
候補・診断が変わり得ること、全off-curve輪郭が1区間となり
対形成できない場合があること、退化線分輪郭同士でも対が
成立し得ることを仕様に明記した。正規化はしない。

## テスト

新規 `kit/patched/test_k04_extraction.py` **23/23 PASS**：
Outer左右・タイ、Baseline斜め/曲線/巻き方向/帯域、Extremes
優先・空輪郭、undetermined伝播（両抽出器）、実フォント62グリフで
stage4↔geo の Outer/Inner・Baseline/CapHeight・Extremes 一致。

回帰（逐次）：
- kit: extractor_unify 186 mismatch=0、contour_material 7/7、
  c01 10/10、c02 16/16、geometry_typing、fullpath 39/50/43、
  k05_typecheck、promotion_c06_c03、ref6_e12_e13 278/278、
  i06_i07 7/7、scope_diagnostics 43/43（いずれも exit 0、
  UNINTEGRATED 3件の FAIL 行は分母外で従来どおり表示）
- modify: test_modify 74/74、gs_errata、stackpeak 55/55、
  storage_plan 39/39、integration 23/39/31/38、
  integration5 75/75、d03_shadow 78/78
- 期待値変更は1件のみ：integration5 の shift/when-alias が
  旧 Outer=左辺前提で pt3 の変位を見ていたため、右辺 pt5 へ
  変更（理由コメント付き）。命令一致・座標一致は不変。
- 未実行：a01_blind2_compare（6分超で打ち切り。従来も重い
  テストであり、今回の変更起因かは未切り分け＝FAIL として残す）、
  qemu 系、acceptance ハーネス（7.1作業場に単体では無い）。

## 残 FAIL（K04 未完了）

- 抽出コードの二重実装（stage4/geo）は残る。単一API化は未実施。
  Modify生成は名前で再抽出しており、検証済み構成頂点を
  そのまま渡してはいない（規則・フラグ・帯域・基準値は統一済み）。
- 曲線被覆は float 推定であり厳密代数判定ではない。推定誤差が
  帯幅 10^-10 を超える病的入力では undetermined 判定自体が
  実装依存になり得る（仕様7.2-10に保証外と明記）。
  臨界位置の近似・一致区間の無限交点・割線外挿の列挙不足も残る。
- 候補同一性で保持する属性（区間・分枝）の未規定、重複頂点・
  退化・共有頂点ペアの診断表、併合規則の ov 単純和（区間重なりで
  膨らむ）と同座標別ステム併合、タイ判定の使用部分単位化は未着手。
- Modify直接API `curve_extreme` は真曲線極値という第三の意味論の
  まま（Extremes とは別物として残置。輪郭範囲外は TH108 に修正）。
- Standalone の CapHeight 基準は宣言グリフ 'H' 由来で、複合 H の
  展開は Modify 経路のみ。抽出の超線形性能も未改善。

## プローブB（独立比較）の結果

ランダム240グリフで geo 対集合 vs 独立実装B（認証付き厳密有理数）
480件不一致0、候補辺400件0、材料被覆直接判定205対0。
geo vs stage4 の一致は抽出関数13個がAST完全同一のため同語反復であり、
単一実装化の主対象であることの裏付け。決定論性（反復・始点回転・
巻き方向反転・PYTHONHASHSEED）も差なし。境界（傾斜0.25、重なり1/2、
被覆1/2、Middle帯端、Outerタイ等）は geo＝B で仕様どおり。

残存として追加：
- **性能**: 50頂点ランダム多角形で stems 32.8秒、100頂点で60秒超。
  対候補 O(E²) × 材料判定が原因。上限・高速化・診断化は未検討。
- blind2 は oracle として欠陥あり（中点レベル退化で被覆0、
  空洞帯見落としで被覆1.0、on-curve 1点輪郭の候補消失）。
  a01_blind2_compare の不一致が出た場合はまず blind2 側を疑うこと。
- geo API の不正引数（未知セレクタ名・範囲外輪郭番号）が
  None/IndexError/wrap になる。内部呼び出しのみなら低優先。
- lo/hi/ov が float のため厳密 ov 同点が崩れ得る（実測不一致なし）。
- 統合キー `(両coord, a.contour, b.contour)` は cross-contour 対
  同士も統合し ov 合算する。仕様3.6.1(6)「同一輪郭内で」の意図と
  一致するか未確認（blind2 は全同一輪郭要求）。
