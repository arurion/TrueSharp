# TrueSharp 7.1.0-rc1 compiler8 C: K04/K05 残FAILの前進

日付: 2026-12-19 (JST)。作業場 `~/workspace/projects/truesharp/7.1.0-rc1/`。
対象は STATUS 残FAILのうち、K05 未追跡ケース（条件付き大域
書込み片枝・算術値大域書込み・複数 return 等）から安全に
閉じられる範囲と、K04 抽出残件（censored 影響測定の継続と
抽出入力形式の検証）。
rc64 限定凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を開始時・終了時とも照合し不変（終了時照合は本報告末尾）。
rc64 凍結版は変更していない。GA・完了・凍結宣言はしていない。
ZIP 再梱包・push・STATUS 追随は統合側に委ねる。
並行する compiler8 他系統（strict_types 等）の変更には
触れていない。仕様編集に伴い Lean 生成表は stale であり、
統合時の再生成・再裁定確認が前提である。

## K05: 必須大域書込み・必須戻り値の選言制約

### 裁定（何が安全に閉じられるか）

従来の関係伝播は「全経路で同じ仮引数・大域由来値を書く」
等式だけであり、算術値（`g=p*q`）・枝違いの値
（`g=p` / `g=q`）・複数 `return` の値違いは未追跡だった。
最終値が全経路で必ず書かれる／返る場合、その型は各経路の
値型のいずれかであるため、可能性集合の和集合として呼出側へ
伝播できる。これは最終値保証に基づく判定であり、最終値が
保証されない片枝のみ・書込み後の上書き・ループ内書込み・
書込み前 return 経路は従来どおり意図的受理のままである
（片枝書込みは、書かれなかった経路の旧値が使用型と合う
可能性を排除できないため、等式として閉じると誤拒否になる。
定数条件 `if true` / `if false` の片枝だけは最終値が確定
するため対象に含めた）。

### 実装（modify/generate.py、検証のみ・生成バイト不変）

- `_must_write_values`: 全経路の最終大域書込み値集合を求める
  必須書込み解析。`if`/`else` 両枝・定数条件・無条件書込み・
  枝内 return 後の書込みを確定し、片枝のみ・上書き・
  ループ内・書込み前 return・値式自体が当該大域を書き得る
  形・`tcompound` 乗除剰余は保証しない。
- `_must_return_values`: 全経路で返る値集合。落下経路・
  `returnvoid`・ループ内 return は対象外。
- `_expr_type_possibilities`: 値式の結果型と仮引数・書かない
  大域端点の可能性集合。乗除剰余は型規則表、加減算・比較は
  両辺一致、ビット演算は `int`、比較・論理は `bool`、
  cast/`rcvt`/`ppem`/注釈 lit は確定型、入れ子式は再帰的に
  結合する。変数・tape 読出しの端点は値コピー等式で結ばれた
  仮引数ラベルと書かない大域スロットの「いずれか」として
  扱う（枝違いコピーでも誤拒否しない弱い形）。未知局所・
  注釈なし lit・ユーザー呼出を含む値は追跡せず制約自体を
  作らない。スロットの確定型そのものは使わない
  （再代入・分岐合流後の型を呼出前型と混同しないため）。
- `_must_value_constraint`: 経路ごとの可能性の和集合を
  最終値端点（大域キーまたは `return`）を含む選言シグネチャ
  制約にする。その経路で使われない端点は自由とし、自明・
  過大な制約は作らない。既存の選言シグネチャ適用経路
  （呼出側の遅延制約）へそのまま乗る。
- `prep_call` 生値境界の漏れ防止: 注釈アンカー伝播で、
  注釈剪定の前から一意だった端点型（cast 結果・ビット演算
  戻り `int` 等の本体推論）は、制約が注釈アンカーに触れて
  いても伝播させないよう是正した。注釈（または注釈依存で
  確定した端点）による剪定で初めて一意化した型だけを
  確定する。これが無いと、注釈 `bool` 仮引数から cast で
  返す `int` 戻りが CVT 格納照合へ漏れて従来形式を誤拒否
  した（round11 ガードで検出）。

閉じた例（いずれも TH104）: `g=p*q` で `f(funits,int)` 後
`g` を `px` 使用、両枝 `g=p*q`、`g=p/q` の `int` 結果、
入れ子 `(p*q)*q`、局所コピー `x=p; g=x*q`、書かない大域を
端点とする `g=p*g2`、`twrite gt=p*q`、`g=p<q` の `bool`、
`g=p&q` の `int`、枝違い `g=p/g=q`（両引数 `funits`）・
`g=p*q/g=p`、定数条件の片枝、複数 return `p*q/p`・`p/q`。
受理ガード: 型の合う呼出、枝違い `g=p/g=rcvt`、片枝のみ、
上書き後、ループ内、書込み前 return、注釈なし `prep_call`
生値、注釈 `bool` 仮引数＋cast `int` 戻りの CVT 格納。

仕様 5.7.6.4 節・限界項・変更履歴13と
`modify/modify-profile.md` へ反映した（本弾の編集では
MUST を含む行を増やしていない）。`modify/test_k05_round10_types.py` の旧残FAIL
2件（複数 return・算術値大域書込み）は理由コメント付きで
TH104 期待へ追随した（分母不変、56/56 PASS）。

### K05 残FAIL（正直に残す）

- 片枝のみ・上書き・ループ内の条件付き大域書込みは最終値が
  保証されないため依然として関係を作らない（意図的受理）。
  枝違いコピーで仮引数同士が等式化される既存の過大近似
  （`g=p/g=q` で `f(funits,px)` が弾かれる形）も不変であり、
  本弾では緩めていない。
- 局所算術結果経由（`x=p*q; g=x` / `return x`）、推移的
  大域書込み（`h(p,q){f(p,q)}`）、`raw`/`tz_*` を含む本体、
  ユーザー呼出結果の書込み、代替端点が3つ以上の値、
  端点数・可能性数が上限を超える制約は未追跡。
- 注釈もアンカーも無い直接 API 単位不一致の素通り、
  `prep_call` 生値境界の注釈アンカー無し推論型の不適用、
  raw asm 内の単位対象外は不変。UNINTEGRATED 型関連1件は
  FAIL 表示を継続する。K05 完了とは主張しない。

## K04: censored 影響測定の継続と抽出入力検証

### 影響測定の継続（censored 残存、性能保証なし）

round12 の resume 対応スクリプト
（`logs/round12_k04_measure.py`）を壁時計予算480秒・
2並行・バッチ120で再実行し、未測定分から新たに600件を
解決した（Tangut 200件・Sazanami 400件。うち露出分は両版を
実際に抽出して比較、非露出1件は式から同一）。修正前後の
stems/bars 全構成署名の変化は0件、打切り（30秒ガード）・
エラー・判定不能も0件だった。生データは
`logs/round12-k04-data.jsonl` へ追記し、実行ログは
`logs/compiler8-k04-measure.log`。

- 累計被覆は Tangut 3,224/6,893件（46.8%）、
  Sazanami 6,415/13,525件（47.4%）。6書体累計は
  round12 の20,019件＋600件＝20,619件で署名変化0件
  （分母はこの測定範囲のみ）。構成例では実際に反転するし、
  censored 分・他書体で変化するグリフが無いとは主張しない。
- censored は11,379件から10,779件へ減った。内訳は未開始
  10,669件と、重複輪郭の参照先自体が未測定の110件である。
  resume 時に重複の重複（参照先が重複記録）55件が解決済み
  のように記録される問題を見つけ、参照先未解決の重複は
  pending（censored）として数え直し、測定スクリプトと
  `kit/patched/test_k04_round12.py` の判定も追随させた。
  解決済みとは主張しない。
- 仕様・抽出意味論は無編集（下記入力検証は整数座標入力の
  結果を変えない）。性能剪定は本弾では行っていない。
  **性能保証はしない。**

### 抽出入力検証（TH070）

公開抽出API（`extract_stems`/`extract_bars`/`sel_pair`/
`sel_bar`/`baseline_cap_pts`/`extreme`/`curve_extreme`/
`material_coverage`）の入口で輪郭入力形式を検証するように
した（`kit/patched/extraction.py` の `_validate_contours`）。
仕様3.6.1の入力座標は整数であり、従来は float 座標で生の
`TypeError`、Fraction 座標で曲線片の float 表現による
丸め（厳密判定の前提破壊）が起き得た。今後は float /
Fraction / 文字列 / bool 座標、不正な on-curve フラグ、
点形式の崩れ、輪郭・点の非リストを `TH070`
（輪郭入力スキーマ違反）で止める。2要素点と bool フラグは
従来どおり受理し、整数座標入力の抽出結果は不変である。
非整数座標を渡す直接 API 入力は従来の生例外・丸めから
診断へ変わる破壊的変更であり、仕様3.6.1節と変更履歴13へ
明記した。あわせて平行移動・3倍拡大に対する抽出対の
不変性（厳密 Fraction 値）を新規テストで固定した。
鏡像不変性は対形成が低位辺から最近傍高位辺への有向手順
であるため仕様上要求されず、主張しない。

### K04 残FAIL（正直に残す）

- Tangut・Sazanami は累計でも各47%級までで全グリフ未測定
  （censored 10,779件）。他書体・Noto CJK（CFF）は未測定、
  漢字は Sazanami 1書体のみ。臨界集合の完全性は形式証明
  ではない。rc64 側の同欠陥は記録のみ・無修正。
- 実在グリフ性能は依然として重く性能保証はしない
  （判定回数削減・終結式次数削減は未実施）。
- 帯端極端近接の undetermined 逃がし、2^52 超座標の
  直接API厳密主張外、候補同一性・ov 併合等の未規定は不変。
  K04 完了とは主張しない。

## テスト結果（分母明記、逐次実行）

- 新規 `modify/test_compiler8_k04k05.py`: **41/41 PASS**
  （K05 厳密化・互換ガード・残FAIL明示と、K04 入力検証・
  受理・不変性。分母は本スイートのみ）。
- 関連回帰: `modify/test_k05_round10_types.py` 56/56、
  `modify/test_round11_k05k06.py` 45/45、
  `modify/test_round12_k05k06.py` 45/45、
  `modify/test_k05_modify_api.py` 110/110、
  `modify/test_k05_round4_source_types.py` 27/27、
  `modify/test_integration4.py` 終了コード0、
  `kit/patched/test_k04_extraction.py` 23/23、
  `kit/patched/test_k04_round2.py` 47/47、
  `kit/patched/test_extractor_unify.py` checked=186
  mismatch=0、`kit/patched/test_k04_round12.py` 8/8、
  `test_k04_round11.py` 8/8、`test_k04_round10.py` 22/22、
  `test_k04_round9.py` 16/16（いずれも終了コード0）。
- modify 全体の結果は統合側の回帰を
  正とする（並行する他系統の変更が同じ作業場に入っており、
  本弾の記録時点では `modify/test_modify.py` が Replace
  孤立参照まわりで失敗していた。これは本弾の変更範囲外の
  並行作業に起因する可能性が高く、本弾では触れていない。
  統合時に切り分けること）。

## 変更ファイル

- `modify/generate.py`（必須値選言制約・prep_call 漏れ防止・
  冒頭コメント追随。並行系統の strict_types 変更と同一
  ファイルのため統合時に競合確認のこと）
- `kit/patched/extraction.py`（輪郭入力検証 TH070）
- `modify/test_compiler8_k04k05.py`（新規）
- `modify/test_k05_round10_types.py`（旧残FAIL 2件を TH104
  期待へ追随）
- `kit/patched/test_k04_round12.py`（重複の重複を censored
  として数える追随）
- `logs/round12_k04_measure.py`（resume 時 dup pending 記録）
- `logs/round12-k04-data.jsonl`（測定600件＋重複記録55件を
  追記）、`logs/compiler8-k04-measure.log`（新規）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（5.7.6.4・限界項・
  3.6.1・変更履歴13）、`modify/modify-profile.md`（追随）
- 本報告 `reports/compiler8-k04k05.md`
- STATUS.md は編集していない（統合側で追随のこと）
