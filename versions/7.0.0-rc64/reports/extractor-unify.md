# 抽出器間不一致の統一（'H' Rightmost/Middle）

- 原本未変更（SHA-256記録値一致）、外部出力なし、GA・凍結宣言なし。
- acceptance見出し PASS 24／参照モデル範囲7／FAIL 0 不変（再実行確認）。

## 原因

DejaVuSans 'H'（単一輪郭12点）で候補対自体は両実装一致していたが選択規則が違った。

- Rightmost: 右ステム内辺が横棒接合で上下2区間（x=1137、y 881–1493／0–711）に分断され、stage4は中心X同順位で `TH067`、geoは最大座標＋頂点番号で上区間だけを解決。
- Middle: ステム端部対（y=0–1493、重なり202）が中心距離0で2件同順位となりstage4は `TH067`、geoは重なり最大で横棒（y=711–881、重なり734）を解決。

## 仕様規則（ドラフト3.6.1節6項へ追記）

1. 同一輪郭内で両境界の平均座標が一致する対は、接合部で分断された同一物理ステム／バーとして1候補へ統合する。構成頂点は和集合、射影重なりは区間重なりの和。別輪郭の同座標対は統合せず、同順位なら `TH067`（積み重ね矩形の既存ケース維持）。
2. `HorizontalBar.Middle` は中央帯15%〜85%内の候補のうち射影重なり最大、同重なりでは中心距離最小。同順位は `TH067`。
3. Leftmost／Rightmost は中心座標の最小／最大、同順位は `TH067`（geo側にも `Ambiguous` として実装。従来は頂点番号で黙って解決）。

## 実装

- `kit/patched/stage4_cases.py`: `extract_stems`／`extract_bars` に統合（`_merge_pairs`）、`sel_bar` の順序を重なり優先へ。
- `kit/patched/geo.py`: `stems()` に同じ統合と順序、同順位で `Ambiguous`。候補辺を完全一致ランから傾斜しきい値0.25の区間辺へ寄せ、重なり1/2条件も追加。
- `kit/patched/geo_test.py`: `Ambiguous` を未解決として扱うよう追随。
- `kit/patched/test_extractor_unify.py`: 実フォント輪郭で両実装を比較する回帰テスト追加。

## 確認（実フォント）

DejaVuSans 'H' は構成頂点まで完全一致:

- Leftmost: 左辺[0,11] x=201、右辺[1,2] x=403
- Rightmost: 左辺[3,4,7,8] x=1137（分断区間の和集合）、右辺[5,6] x=1339
- Middle: 下辺[8,9] y=711、上辺[2,3] y=881

DejaVuSans／DejaVuSerif の62グリフ×3セレクタ=186件比較では不一致6件まで減った（従来は 'H' 含め曲線グリフでも不一致）。

回帰: test_contour_material 7/7、c_group 8/8、stage4 H04／H08、acceptance PASS 24／参照7／FAIL 0。

## FAILとして残すもの

- 186件中6件不一致が残る: Sans 's' Middle、'x'／'7' Middle、Serif '1' Leftmost、'5'／'7' Middle。geo側に走査線材料同一性（nonzero winding被覆）判定がなく、空隙・空洞を挟む対や全高の捏造バーを候補に残すため。stage4側の材料判定が正。geoへの材料判定移植は未実施で、この範囲は参照範囲のまま。
- 曲線グリフでは構成頂点集合の完全一致までは確認していない（座標と診断の一致で比較）。
