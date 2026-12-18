# Modify 別名セレクタ幾何操作の接続 (modify-alias)

日付: 2026-12-17
対象: `modify/source.py` が未変換検出で一括 `TH073` にしていた
別名セレクタ (`val e = VerticalPair.Leftmost.Outer; e.AlignToGrid();`
等) の幾何操作を接続し、`TH073` 停止を縮小した。

**GA/凍結宣言ではない。** acceptance 見出しは
**PASS 24 / PASS (参照モデル範囲) 7 / FAIL 0 / 全31件** のまま不変
(単独再実行で確認)。本段のテスト件数は見出しへ加算しない。
原本 (`rc64-pre6/` 3ファイル + ZIP) の SHA-256 は不変を確認した。
外部出力は行っていない。P0 台帳の分類は変更していない。

## 接続したもの

fullpath の幾何型付け環境 (`geo_envs` / `token_envs`: 別名・別名の
別名・型注釈・アップキャストでも終端チェーン・軸・由来を保持) を
正として、直接チェーンと別名チェーンを同一の解決経路
(`_resolve_chain`) で同一 op へ落とす形に統一した。

- ペア別名 `AlignToGrid`、EdgeRef 別名 (`.Outer` 等) `AlignToGrid`
  (直接形 `VerticalPair.Leftmost.Outer.AlignToGrid()` も従来 `TH073`
  だったため同時に接続)、`StemPair` アップキャスト経由 `.Outer`
- ペア別名 `Width`/`Height.ConstrainTo`、TokenRef 別名・その別名の
  `ConstrainTo` 引数。Outer Align + ConstrainTo 併合 (MDAP[1] 化・
  二重発行なし) は別名経由でも効く
- EdgeRef/PointRef/Baseline 別名 `Shift`/`ShiftX`/`ShiftY`
  (固有軸保持)。解決済み点集合への `shift_pts` op を新設し、
  s_tmp は BaseStorage 後ろの確保スロットを使う
- `when` アームの別名 Shift (Baseline 別名は `when_edge` 経路)。
  `Shift` の軸は固有軸から決める (従来は ShiftX 以外を一律 Y 軸に
  していた)
- `Touch` 別名、`InterpolateBetween` の対象・参照別名、
  `Contour[i].Extremes` PointRef 別名、`raw_pt` 別名
- `stab` exceptions 左辺の別名。あわせて左辺がペア全体の場合は
  仕様 5.6.2 どおり `TH014` で止める (直接形も同じ)

生成側の追加は最小限: `geo.compile_geo` に `align_pts`
(MDAP[1] アンカー + SHP バッチ、ConstrainTo 併合判定付き) と
未発行だった `align ('stem_outer', …)` の発行、`generate.py` に
`shift_pts` 処理。

## 途中で見つけて直したバグ (fullpath / stage4 側)

`stab` exceptions 左辺セレクタは直接形でも誤診断されていた。

1. stage4 Checker が stab ブロック内のセレクタ参照を一律 `TH004`
   にしていた。例外アーム左辺 (`… =>` の前) は正当な変位ターゲット
   指定なので診断しないよう修正 (複合グリフの `TH032` は維持)。
2. fullpath の別名再代入検出 (`TH009`) が `e => 1.px` の `=` を
   再代入と誤読していた。`=>` を除外。

## TH073 の縮小と診断の分離

- 別名幾何操作は `TH073` でなくなった。診断は本来のコードで止まる:
  `Selector` アップキャスト後の操作 `TH014`、未知レシーバ `TH004`、
  stab 例外ペア指定 `TH014`。
- 未変換検出は出現数と変換数の照合に置き換え、`when` 内の未対応
  形式 (区間形式違い・Shift 以外) も黙って落とさず `TH073` で止める
  ようにした (従来は when ブロックごと除去され、未変換アームが
  無言で落ち得た)。
- 残る `TH073` (個別理由付き): `when` の `in lo..hi` 以外の区間
  形式、定数 px 以外の変位式、Tokens.val/TokenRef 別名以外の
  ConstrainTo 引数、compose 構造変更、asm 絶対参照命令、metrics
  範囲外等。`modify-profile.md` §12 に明記した。

## テスト

新規 `modify/test_integration5.py`: **70/70 PASS** (失敗時非0終了)。
判別は「別名形と直接形でグリフ命令バイト列が一致」+ FreeType
両ビルド (master / 2.12.1) 座標一致で行い、受理だけでは合格に
していない。

- ペア別名の別名 / EdgeRef 別名 / アップキャスト / ConstrainTo
  (TokenRef 別名の別名) / Outer+Constrain 併合 / HorizontalBar 別名
  Height / EdgeRef Shift (base 差分 +64 でも判別) / Baseline ShiftY /
  PointRef 別名 / when 別名 (ppem16 変位・ppem32 無変位) /
  when Baseline 別名 / Touch 別名 (置換モード ppem13 で丸めなし
  pt0 x=82) / InterpolateBetween 別名 / stab 例外別名:
  いずれも命令一致・座標一致・チェックサム正常
- 診断分離: Selector 操作 `TH014`、未知レシーバ `TH004`、
  stab 例外ペア別名 `TH014`、when 非対応区間 `TH073`

回帰 (いずれも従来件数のまま全 PASS):

- `test_modify.py` 74/74、`test_integration.py` 23/23、
  `test_integration2.py` 39/39、`test_integration3.py` 31/31、
  `test_integration4.py` 34/34、`test_stackpeak.py` 55/55
- `test_geometry_typing.py` 51/51、`test_fullpath.py` 39/39、
  `test_fullpath2.py` 50/50、`test_fullpath3.py` 43/43
  (参照モデル範囲、UNINTEGRATED の FAIL 表示は従来どおり)
- `test_contour_material.py` 7/7、`c_group_tightening.py` 8/8、
  `geo_test.py 0 20` 不一致 0 (比較範囲 41.5% の注記付き)
- acceptance 単独再実行: **24 / 7 / 0** 不変

## 残る FAIL / 未対応 (正直に残す)

- 別名の厳密なブロックスコープ/シャドーイングは fullpath 側が
  グリフ単位環境のまま (既存 FAIL)。同名別名の再宣言・内側
  ブロック限定別名の外側使用は正しく扱えない場合がある。
- 幾何メソッド走査は空白除去テキストへの正規表現。文字列リテラル
  内の `.AlignToGrid(` 等は誤読しうる (既存の参照モデル限界)。
- `when` 区間形式 `<`/`<=`/`>`/`>=`/`==` と複数文アームは
  Modify ソース連携未対応 (`TH073` で明示停止)。
- 変位式は定数 px のみ。式・Tokens 経由の Shift 変位は未対応。
- 全グリフ・全 ppem での別名/直接一致は未検証 (代表グリフ H・
  代表 ppem のみ)。曲線グリフの別名抽出一致も未確認。
- フル型推論・compose 構造変更・asm 絶対参照再配置・stab
  Continuous+RandomSinglePoint 等、従来の残件は不変。
- P0 台帳の分類は本段では変更していない。凍結ゲートは閉じていない。

## 変更ファイル

- `modify/source.py` (別名解決・統一チェーン変換・出現数照合)
- `modify/generate.py` (`shift_pts` 生成・shift スロット確保条件)
- `kit/patched/geo.py` (`align_pts`・ConstrainTo 併合・
  `stem_outer` 発行)
- `kit/patched/stage4_cases.py` (stab 例外左辺の誤診断修正)
- `kit/patched/fullpath.py` (別名再代入検出の `=>` 誤読修正)
- `modify/modify-profile.md` (§12 未対応・別名接続の明記)
- `modify/test_integration5.py` (新規 70件)
