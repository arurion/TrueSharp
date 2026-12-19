# TrueSharp 7.1.0-rc1 現状ドラフト一式 — 状態説明

作成日: 2026-12-18 (JST)
対象: 7.0.0-rc64 限定凍結版に対する次版 7.1.0-rc1 の作業途中スナップショット。

## 看板を盛らないための明記

- **GA宣言ではない。凍結でもない。** 7.1.0-rc1 は未凍結ドラフトであり、
  本ZIPは現状記録のための梱包である。
- 前版 7.0.0-rc64 は 2026-12-18 に安全中核仕様として限定凍結済み
  （GAではない）。凍結版ZIP
  `TrueSharp-7.0.0-rc64-revision-draft.zip` の SHA-256 は
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
  で、本作業でも不変を確認した。rc64凍結版には変更を入れていない。
- 優先4項目（K05・K04・K06・K08）はいずれも round12 まで
  進んだが、**完了とは主張しない**。残FAILは下記と各報告書
  （`reports/round3.md`・`reports/round4.md`・`reports/round5.md`・
  `reports/round6.md`・`reports/round7.md`・`reports/round8.md`・
  `reports/round9.md`・`reports/round10.md`・`reports/round11.md`・
  `reports/round12.md` ほか）に明記する。**round8新規発見の
  境界値枝切替臨界点の欠落（下記K04）は round9 で等距離条件へ
  是正済みである（仕様適合修正であり、判定結果が変わり得る。
  実在グリフ標本415件では構成署名の変化0件。round11で
  測定を14,015グリフへ拡大し、round12で未標本のうち
  6,004件を追加解決して累計20,019件でも署名変化0件
  だったが、Tangut・Sazanamiの残り11,379件は
  censored-by-budget（未測定）で他書体も未測定であり、
  変化するグリフが無いとは主張しない）。同じ欠陥は
  rc64凍結版側にも存在するが、凍結のため記録のみで修正して
  いない。**
- テスト件数は各報告書の分母のままであり、合算して見出し化しない。
  UNINTEGRATED 3件（型検査網羅性と Modify 直接APIの注釈なし
  単位不一致素通り、stab select=All 総命令数上限、Modify表合成の
  実装が fullpath 外の `modify/` にあること。round8で単一入口
  `compile_entry(profile="modify")` から遅延委譲で到達できるように
  なったが、合成本体の実装統合ではない）は FAIL 行として表示され
  続け、成功扱いにしていない。round4 で見つかった Modify グリフ命令総量
  32,768〜65,535B の未捕捉 `struct.error` は splice 移植で修正済み
  だが、UNINTEGRATED 3件自体は残る（下記 K06・round4 報告参照）。
- round11 で移植した31件受け入れハーネスを round12 統合時
  に再実行した。結果は **PASS 31 / FAIL 0 / 全31件**である
  （分母は本ハーネスの31件のみ。他スイートの件数を合算
  していない。H01/H02 は K05/K04 の再掲。記録は
  `kit/results/acceptance.{json,md}` と `reports/round12.md`）。
  これは31ケースの範囲の主張であり、GA・凍結・完了の
  宣言ではない。UNINTEGRATED 3件と各系統の残FAILは
  解消していない。
- 本 STATUS は round12 統合時点の作業場実態へ追随させた後、
  2026-12-19 のコンパイラ第二弾統合時点へも追随させた
  （末尾「コンパイラ第二弾」節）。ZIP は第二弾統合時点で
  再梱包済み（作成記録は `reports/package-7.1.md`、
  ZIP自身のハッシュ記録のためZIP外）。

## 入ったもの

### GS初期化 errata（Gemini指摘）

- §5.7.7.3 の Graphics State 初期化列の誤り（`PUSHB[1]`/`PUSHW[1]`
  表記、`SCVTCI=1`、`SSWCI=1`、`RTDG[]`）を、仕様・実装とも
  `RestoreDefaultGS` と同一の42バイト完全列
  （`SCVTCI=68`、`SSWCI=0`、`RTG[]`、RP0–RP2・SCANCTRL・SCANTYPE
  初期化含む）へ差し替えた。記録は `reports/gemini-errata-gs.md`。
- rc64凍結版側の表・実装は誤りのまま残る（凍結のため）。
  是正は 7.1.0-rc1 以降にのみ入る。

### K05 フル型検査（第一弾〜第4弾、round5〜round12）

- 棚卸しで、未統合と明示されていなかった範囲の素通りを複数発見・修正:
  式文関数呼出の引数無検査、`for` 条件無検査、ゼロ多相の算術・
  複合代入への過剰適用、同名異型スコープの型環境漏れ、注釈なし
  void 初期化、`AlignToGrid(引数)` 無検査、`when` アーム非変位、
  `TokenRef` 別名の `Shift` 漏れ、幾何別名添字、未宣言名への代入、
  単項演算子の幾何ハンドル素通り、Shift単一変数引数の無検査など。
- tape要素型・幾何別名・大域スカラの型環境をスコープ化し、
  平坦表3件（`var_types`・`geo_env_all`・`tape_types`）を削除。
- 仕様判断3件を確定: EdgeRef両軸Shiftは両軸認可が正、
  `.Touch` は rc64 文面では確定不能な仕様欠落として 7.1 で正式化
  （`Touch` 保護識別子化は破壊的変更）、ConstExpr の診断優先順位
  違反（TH044）を修正。仕様ヘッダは 7.1.0-rc1・未凍結ドラフト表記。
- `test_fail11_group3.py` は rc64 専用テストとして 7.1 回帰から
  切り離した（2026-12-18 ユーザー決定。削除せず、既定 SKIP、
  強制実行時の FAIL は除外理由の記録であり合格ではない）。
- 新規 `test_k05_typecheck.py` は 154/154 PASS。関連回帰は緑。
- round3: Modify 直接 `generate.Program` API に任意型注釈
  （decl/lit/tape/top_tapes 末尾要素、関数 param_types/return_type）
  と型確定アンカー（cast2・旧cast形式・rcvt・ppem・比較/論理結果）
  からの推論検査を入れた。注釈は検証後に除去した複写で生成する
  ため生成バイト列・呼出側 Program は不変。新規
  `modify/test_k05_modify_types.py` 49/49 PASS
  （`reports/round3-k05.md`）。
- round4: ソース経路が型注釈付き AST を出すようになった
  （fullpath `_scalar_stmts(typed=True)`、関数シグネチャ・
  top_tapes 要素型の伝播。内部計画・生成経路は untyped のまま）。
  ソース由来 Program は下流でも単位整合を再検査される。
  ゼロ多相の素の `0` は無注釈のまま。prep 兄弟ブロック再宣言の
  平坦化に合わせ、prep decl 再宣言は型を置き換える扱いにした
  （直接APIの同名異型 prep decl 競合は宣言時点では診断されなく
  なった代償を含む）。新規
  `modify/test_k05_round4_source_types.py` 27/27 PASS
  （`reports/round4-k05.md`）。
- round5: 仕様ドラフト 5.7.6.4 と `modify/modify-profile.md` へ
  注釈形式・型注釈付き AST を反映した
  （`reports/round5-spec-types.md`）。
- round6: 直接APIの注釈なし素通りを後方互換な範囲で縮小した。
  確定文脈での使用（相手オペランド・条件・cast・呼出引数・
  tape添字等）によるスロット型の絞り込み（アンカー拡張）、
  分岐・ループ内確定型の分岐前スロットへの合流（影束縛は
  合流しない）、`tcompound` 要素型の絞り込み、`hcall` 共有
  ヘルパの型規則、未注釈シグネチャの本体確定分推論
  （呼出側からは推論しないため単位多相な関数は多相のまま）を
  入れた。`prep_call` 生値境界には本体推論型を適用せず明示
  注釈分だけ検査する（推論適用は従来形式の後方互換破壊のため
  撤回）。新規 `modify/test_k05_round6_types.py` 48/48 PASS、
  modify 全20本・kit 型検査154/154 が緑（`reports/round6-k05.md`）。
- round7: 別名代入経由の不一致を値コピー等式の追跡で閉じた
  （変数・tape読出し・その単項マイナスのコピーで等式を張り、
  確定文脈の絞り込みを伝播。仮引数由来コピーはシグネチャ推論へ
  記録し単位多相関数は多相のまま）。再代入・再宣言・tape書込みの
  型付けは旧コピーへ伝播させず等式を切り替える epoch 切断で、
  逐次再利用・兄弟再宣言・影束縛は従来どおり受理する。
  `hcall` の `tz_*` は `int`→`int` カーソルとして検査するよう
  になり、`px`/`bool` 引数・結果への `funits` 代入は TH104。
  `raw` asm は単位自体は対象外のまま、等式・仮引数由来を切る
  安全範囲のみ実施。生成バイト列は不変。新規
  `modify/test_k05_round7_types.py` 41/41 PASS
  （`reports/round7-k05.md`）。

- round8: 非コピー式経由と `return`／呼出引数経由の型等式追跡を
  入れた。型保存式（加減算の両辺、剰余の左辺、相手が `int`
  アンカーの乗除算、`mod_mul_div`／`lerp32`／`signed_mod` 等の
  同型引数）の背後スロットと dest を等式で結び、確定文脈の
  期待型を背後スロットへ伝播する。加減算・比較の両辺同士、
  `lerp32` の D0/D1 にも等式を張る。関係シグネチャ推論
  （戻り型と一致する仮引数、本体で等式で結ばれた仮引数同士）を
  呼出側の実引数等式・戻り値由来へ運び、単位多相関数は多相の
  まま受理する。epoch 切断・逐次再利用ガードは round7 のまま。
  生成バイト列は不変。新規
  `modify/test_k05_round8_types.py` 50/50 PASS、
  `test_k05_round7_types.py` の旧残FAIL 1件は理由コメント付きで
  TH104 期待へ追随し41/41 PASS（`reports/round8-k05.md`）。

- round9: 型保存でない乗除剰余（`*`・`/`・`%`、tape複合代入
  含む）の結果・オペランド型の可能性集合を遅延制約として保持し、
  後から確定した型で剪定して一意に定まるスロット型だけを
  絞り込むようにした（選言のまま残る場合は決め付けない）。
  大域関係シグネチャ（大域を書かない関数の戻り値・仮引数・
  大域同士の型等式、無条件の最終書込みで大域へ入る仮引数
  由来値との等式）と、`prep` 外で書かれない大域同士の prep
  等式・制約の文脈跨ぎ伝播も入れた。仕様5.7.6.4節・限界項と
  modify-profile §6.4へ反映し、生成バイト列は不変。新規
  `modify/test_k05_round9_types.py` 48/48 PASS、
  `test_k05_round8_types.py` の旧残FAIL 2件は理由コメント付きで
  TH104 期待へ追随し50/50 PASS（`reports/round9-k05.md`）。

- round10: 入れ子の型保存でない式の結果一時型変数（内側・外側
  制約と dest・確定文脈を連鎖。epoch 切断で逐次再利用・影束縛は
  誤って弾かない）、選言シグネチャ（本体の遅延制約を仮引数・
  単一 `return` の戻り値・書かない大域の端点へ射影して呼出側へ
  適用。推移的呼出も伝播。`raw`／`tz_*` を含む本体と書込み大域
  端点・複数 `return` の戻り値端点は射影から外す）、全経路
  条件付き大域書込み（`if`/`else` 全経路で同じ仮引数由来・大域
  由来値を最後に書く形を型等式として伝播）を入れた。仕様
  5.7.6.4節・限界項と modify-profile §6.4へ反映し、生成バイト列
  は不変。新規 `modify/test_k05_round10_types.py` 56/56 PASS、
  `test_k05_round9_types.py` の旧残FAIL 2件は理由コメント付きで
  TH104 期待へ追随し48/48 PASS（`reports/round10-k05.md`）。

- round11: `prep_call` 生値境界へ注釈アンカー伝播を入れた。
  生値境界の従来契約（本体推論型は適用しない）は維持し、
  明示注釈（仮引数・戻り型・大域decl・大域tape要素型）から
  関係シグネチャ・大域関係・選言シグネチャで一意に定まる
  端点型だけを伝播して bool 生値0/1・CVT格納 funits と
  照合する（TH104）。注釈アンカーに触れていない選言制約は
  伝播させない（従来形式の誤拒否を回帰で検出して是正した
  安全条件）。無注釈従来形式・一意に定まらない選言・cast
  経由の正当形は従来どおり受理し、生成バイト列は不変。
  仕様5.7.6.4節・限界項と modify-profile へ反映した。
  新規 `modify/test_round11_k05k06.py` 45/45 PASS
  （K06分含む。`reports/round11-k05k06.md`）。

- round12: `prep_call` 生値境界へ注釈依存差分を入れた。
  生値境界の従来契約（本体推論型は適用しない）は維持し、
  全注釈を剥離した複写への再推論との差分で「注釈が無ければ
  確定しなかった」端点型だけを追加で照合する（TH104）。
  本体内の局所 `decl`/`lit` 注釈・被呼出側注釈を種とする
  確定と、本体冒頭の仮引数コピー `decl` 注釈の直接種付け分を
  拾う。注釈なしでも確定する使用推論型は従来どおり受理し、
  生成バイト列は不変。仕様5.7.6.4節・限界項と
  modify-profile へ反映した。新規
  `modify/test_round12_k05k06.py` 45/45 PASS
  （K06分含む。`reports/round12-k05k06.md`）。

残FAIL: 型検査はトークン走査ベースで網羅性はプローブ裏付けのみ・
未証明。注釈もアンカーも無い直接API単位不一致（素の `lit`
同士等）は依然素通りする（注釈必須化は従来形式を壊すため採らない）。
`raw`／`tz_*` を含む本体の選言シグネチャ、複数 `return` の
戻り値選言、書込み大域端点を含む選言、全経路でない条件付き
大域書込み（片枝のみ・枝違い・ループ内）・書込み後の上書きを
挟む大域関係、算術値の大域書込み（`g=p*q`）、`prep` 外で
書かれる大域を含む prep 等式の文脈跨ぎ伝播は未追跡で、tape異種再利用は
逐次再利用ガードの代償として意図的受理に残る。`raw` asm 内の
単位自体は対象外で、`raw`／`tz_*`／呼出で等式・制約を切るため
その前後の等式経由不一致も素通りし得る。`prep_call` 生値境界では
注釈アンカー伝播（round11）と注釈依存差分（round12）の分
だけを検査し、注釈なしでも確定する使用推論型（恒等関数の
生値・CVT格納、int/px戻り値、bool使用仮引数への生値2等）と、
注釈と使用推論の両方で確定する型（冒頭コピー `decl` 注釈の
直接種付け分を除く）は適用しない（意図的受理として残る）。
prep 内の局所注釈経由で大域型が確定する形も差分に出ず
素通りし得る。
同一スロット（大域スロット含む）を単位を変えて逐次再利用する
従来形式は TH104 になる（再宣言・再代入 epoch 切断で回避可）。
上記の素通り自体は残り、UNINTEGRATED 型関連1件として FAIL
表示を継続する。

### K04 抽出規範化（第一弾・第二弾、round3〜round12）

- 最大の発見: 抽出が経路ごとに別物だった。実フォント62グリフで
  Outer不一致42件、Baseline/CapHeight 33件、Extremes 143件。
  Modify生成が on-curve フラグを捨て制御点ポリゴンで材料判定して
  いた仕様 MUST NOT 違反も発見・修正。
- Outer/Inner、Baseline/CapHeight、Extremes、材料被覆の三値化
  （undetermined 帯では選択を変え得る場合のみ TH067）を統一・規範化。
- 抽出を単一API `kit/patched/extraction.py` へ一本化し、Modify生成段の
  セレクタ名再抽出を解消（仕様3.6.1節11項に再抽出禁止を明記）。
- 性能: 頂点数の規範上限・上限診断は新設しない判断とし、結果不変な
  高速化のみ実施。ランダム多角形50頂点 0.15秒、100頂点 1.83秒。
- 新規テスト 23/23・12/12 PASS、extractor_unify 186件不一致0、
  ランダム240グリフ独立比較不一致0。関連回帰は緑。
- round3: ペア別名 Outer の判定を使用箇所・使用部分単位へ遅延
  （仕様3.6.1節7項。未使用別名は従来どおり TH067）。曲線被覆を
  float 推定から認定区間判定（Sturm 分離＋厳密比較）へ置換し、
  ランダム曲線123対で独立実装と不一致0。直線経路の結果不変な
  高速化で 200頂点は競合時51秒→壁時計10.5〜19秒。新規
  `test_k04_round3.py` 25/25 PASS（`reports/round3-k04.md`）。
- round4: 200頂点性能の結果不変な高速化のみ（走査線キャッシュ
  への prefix 同梱、直線キー等値判定、臨界列の平行リスト化等）。
  200頂点 seed0 両軸 CPU時間 12.29秒→3.6〜4.0秒、seed0/1/2 合計
  CPU 33.86秒→11.93秒（約2.8倍）。ただし壁時計は競合下で
  10秒を超え得る。新規 `test_k04_round4.py` 35/35 PASS
  （brute 参照・round3 スナップショットハッシュ一致）
  （`reports/round4-k04.md`）。
- round5: 実在グリフ性能を測定した（6書体、層化サンプル。
  `reports/round5-real-glyph-perf.md`）。認定曲線経路が支配的で、
  通常の曲線グリフでも両軸0.1〜1秒級、全グリフ加重推定は
  書体あたり数百〜数千秒の下限。結果不変の剪定3点で
  加重推定1.5〜2.1倍の改善を入れた。
- round6: 結果不変を等価性テストで裏付けられる範囲の構造的
  高速化（臨界点の区間索引化＋refine負債、文脈の引き回し、
  ピースu範囲索引、2次無理根の代数形式分離、整数Sturm、
  交点定数の事前計算、厳密検証付きfloat順序付け）を入れた。
  意味論・閾値は不変。round5と同条件の実在グリフ再測定で
  全グリフ加重推定（下限）が書体あたり2.11〜2.83倍、
  同一グリフ対中央値で2.58〜3.21倍改善し、20秒打切りは
  計41件→10件になった。新規 `test_k04_round6.py` 16/16 PASS
  （`reports/round6-k04.md`、生データ
  `reports/round6-k04-perf.json`）。
- round7: 判定回数自体は減らさず（ベンチの判定回数は旧版と
  全件一致）、判定ごとに繰り返されていた標本走査線・境界値・
  終結式分離を判定間・軸間で共有し、辺臨界点走査と候補対
  適格走査を剪定した。意味論・閾値は不変で等価性テストで
  裏付けた。round6と同条件の実在グリフ再測定で全グリフ
  加重推定（下限）が書体あたり1.21〜1.95倍、同一グリフ対
  中央値で1.16〜1.63倍改善し、20秒打切りは計10件→0件に
  なった（標本内）。新規 `test_k04_round7.py` 13/13 PASS
  （`reports/round7-k04.md`、生データ
  `reports/round7-k04-perf.json`）。

- round8: 判定回数削減の認証可能な剪定条件は見つからず
  （内向き符号・重複・単調性・対向距離の各候補を実測で棄却、
  空隙証人伝播は副作用再現の負担で見送り）、終結式の次数削減も
  利得上限が小さく等価性の裏付け範囲を超えるため不採用とした。
  代わりに区間臨界点走査の索引化（無効な負債更新の省略を証明）、
  2次無理根・二根の直接二進区間化、形式比較の高速路を結果不変・
  等価性テスト付きで入れた。判定回数は旧版と全件一致し減らして
  いない。round7と同条件の実在グリフ再測定で全グリフ加重推定
  （下限）が書体あたり0.99〜1.14倍、同一グリフ対中央値で
  0.99〜1.10倍、20秒打切りは0件のまま（標本内）。新規
  `test_k04_round8.py` 8/8 PASS（`reports/round8-k04.md`、
  生データ `reports/round8-k04-perf.json`）。
  **新規発見（当時残FAIL最優先、round9で修正）**: 境界値の
  枝切替臨界点の生成式（`_edge_crits` の branch-switch
  resultant）に係数の疑いがあり、等距離条件に対して αu の項が
  二重に引かれている（α=0 のときのみ一致）。候補辺として
  実現可能な入力で、臨界点なしに境界値が跳ぶ例を実測した
  （輪郭 `[(0,0,1),(54,42,0),(180,-6,0),(100,13,1),
  (100,-300,1),(0,-300,1)]` の水平候補辺で u=113→113.1 の間に
  境界値が約9.98→約19.43 と跳ぶが、[113,113.1] 内に臨界点が
  無い）。本roundでは意味論変更禁止・結果不変の制約のため
  修正しなかった。
- round9: 上記の疑いを裁定し、旧式は誤りと確定して等距離条件
  （偏差和0、すなわち $v_i+v_j=2(\alpha u+\beta)$）へ是正した
  （`extraction.py` と二実装 `a01_a05_two_impl.py` の曲線経路。
  仕様3.6.1節5項・有限手続き(iv)に該当規定が既にあるため仕様
  編集なし）。これは等価性維持の高速化ではなく結果が変わる
  仕様適合修正であり、実現可能な候補対で被覆判定が True→False
  に反転し bars から1件消える例を実測した（真の被覆率約0.43586
  対しきい値1/2−10^-9）。一方、実在グリフ標本415件（round8と
  同条件）では stems/bars の全構成署名の変化は0件だった
  （臨界集合自体は236グリフ・4,254候補辺で変化。全グリフ実測は
  未実施で、標本外で変化するグリフが無いとは主張しない）。
  新規 `test_k04_round9.py` 16/16 PASS（`reports/round9-k04.md`）。
  **同じ欠陥は rc64凍結版側（`rc64-revision/kit/patched/` の
  `geo.py`・`stage4_cases.py`・`a01_a05_two_impl.py` と
  リポジトリ取り込み版 `versions/7.0.0-rc64/` の同3ファイル）にも
  存在するが、rc64は限定凍結済みのため記録のみで修正していない**
  （GS errata と同じ扱い。是正は7.1.0-rc1以降にのみ入る）。

- round10: 是正後の臨界点を拡大独立検証した（変換した切替
  既知答、6分布・複数片辺482件・ギャップ79,521件の枝同一性で
  不一致0、述語も独立化した密標本76対で不一致0）。臨界点生成式
  全箇所（仕様有限手続き(i)–(v)、単一APIと二実装）を導出照合し
  既知答テストを付け、係数誤りは見つからなかった（形式証明では
  ない。blind2 oracle の既知欠陥と終結式退化ケースは従来どおり）。
  あわせて結果不変な射影範囲剪定を `_edge_crits` に入れた
  （辺射影と素な片の臨界点生成を省略。被覆値・margin判定・
  抽出対は不変、臨界リストからは範囲外臨界点のみ消える。
  露出実測で辺臨界点総数12.8%減、速度向上率は主張しない）。
  仕様編集なし。新規 `test_k04_round10.py` 22/22 PASS
  （`reports/round10-k04.md`）。

- round11: round9是正の影響測定を標本415件から拡大した。
  既存6書体の14,015グリフ（4書体は輪郭あり全グリフ
  10,980件、Tangut・Sazanamiは層化大標本3,035件）で、
  修正前後の stems/bars 全構成署名の変化は0件、
  打切り・エラー・判定不能も0件だった（露出グリフ
  8,411件は両版を実際に抽出して比較し、露出辺の無い
  5,604件は式から同一。構成例では実際に反転するし、
  未標本分で変化が無いとは主張しない）。あわせて現行版の
  性能を再測定した（全グリフ書体は実測合計で書体あたり
  68〜385秒、標本書体の加重推定は1,269秒・1,368秒。
  最悪グリフ5.24秒。測定条件が round8 と同一ではないため
  速度向上は主張しない）。仕様・実装は無編集。新規
  `test_k04_round11.py` 8/8 PASS（`reports/round11-k04.md`・
  `reports/round11-k04-perf.json`）。

- round12: Tangut・Sazanami 未標本17,383件への影響測定を
  壁時計予算1,500秒内で拡大した。解決した6,004件
  （Tangut 1,651・Sazanami 4,353。うち露出5,598件は両版を
  実際に抽出して比較、非露出同一162件、重複輪郭繰越し
  244件）で修正前後の stems/bars 全構成署名の変化は0件、
  打切り・エラー・判定不能も0件だった。残り11,379件は
  censored-by-budget（未開始11,324件＋重複参照先未開始
  55件）であり、変化が無いとは主張しない。累計被覆は
  Tangut 3,024/6,893件（43.9%）・Sazanami 6,015/13,525件
  （44.5%）、6書体累計20,019件で署名変化0件（分母はこの
  測定範囲のみ）。仕様・実装は無編集、性能剪定は行って
  いない。新規 `test_k04_round12.py` 8/8 PASS
  （`reports/round12-k04k08.md`・
  `reports/round12-k04-summary.json`）。

残FAIL: 枝切替臨界点の欠落自体は round9 で是正し round10 で
拡大検証・生成式棚卸しをし、round11・round12 で影響測定を
累計20,019グリフまで拡大したが、
臨界集合の完全性は仕様の有限手続き(i)–(v)への対応確認と
ランダム検査で裏付けた範囲の主張であり形式証明ではない
（終結式の退化ケースでは余分な臨界点を出さない経路があり、
切替が他種の臨界点で割れることを個別確認した範囲に限る）。
実在グリフへの影響は累計20,019グリフで署名変化0件まで
測ったが、Tangut・Sazanamiの censored 11,379件と他書体は
未測定であり、変化するグリフが無いとは主張しない。
rc64側の同欠陥は
上記のとおり記録のみ・無修正である。次いで**実在グリフ性能は
依然として重い。** round11再測定（両軸・冷キャッシュ・
CPU時間）でも通常曲線グリフの中央値は書体あたり
0.03〜0.21秒級、400頂点級以上の中央値は1.0〜1.8秒級、
最悪グリフは5.24秒だった。全グリフ実測合計は書体あたり
68〜385秒（4書体）、標本書体の加重推定は1,269秒・
1,368秒であり、性能保証はしない。フォント全体一括適用型用途では
依然実用にならない水準である。構造は依然として判定回数×
（辺臨界点生成＋クラスタ構築＋標本評価）であり、round8は
区間臨界点走査を索引化し判定あたりの定数を削ったに過ぎない。
判定回数自体の削減は認証可能な剪定条件が見つからず未実施
（空隙証人伝播は副作用再現の負担で見送り）、終結式の次数削減も
未実施。
200頂点級の病理的
自己交差多角形も依然超線形で重い。Tangut・Sazanamiは
累計でも各44%級までで全グリフ未測定である（round12の
コスト記録でも露出分の中央値は Tangut 0.221秒・
Sazanami 0.096秒、最大1.434秒・1.255秒で、性能主張
ではない）。Noto CJK（CFF）は
未測定、漢字はSazanami 1書体のみ。複合グリフは展開輪郭での
API水準測定でありModify経路の実コストではない。
曲線被覆は認定区間化したが、帯端極端近接（精密化下限幅未満）は
undetermined として逃がし、2^52 超座標の直接APIは厳密主張外。
候補同一性属性・診断表・ov併合等の未規定、Modify
`curve_extreme` 別意味論、歴史的暫定抽出 `stage2_cases.py` の
残置、Standalone CapHeight 基準の複合 H 展開、共有頂点除外の
実フォント全グリフ影響未測定、blind2 oracle の既知欠陥などが残る。

### K06 when/stab 自動生成一致（第一弾、round3、round4 splice、round6〜round12）

- when非in区間・first-match・帯域分割、stab Discrete/Continuous ×
  All/RandomSinglePoint の t≠0 は FreeType両ビルドで仕様モデルと
  一致（主プローブ109/109）。
- 素通り・不一致を修正: 先行ゼロMatchRangeのクラッシュ、16進非in形式の
  誤拒否、ModifyのDELTAPピーク誤推定による誤拒否、EdgeRef昇格SHPIXの
  正規形違反（DELTAP127ペア／SHPIX254頂点バッチ化、300頂点
  `in 9..56` が受理可能に）、fullpath RandomSinglePoint生成のO(1)化
  （P=1000でも生成可）、Standalone命令長>32,767Bで黙って空になる問題
  （65,535Bまで合成、失敗はTH111。Modify側の同範囲は round4 splice
  で別途修正）、Modify RSPのexceptions無視と
  Continuous+RSP未実装、stab例外別名の黙殺など。
- select=All完走境界の実測値（Discrete138／Continuous54・68・19）を
  仕様5.6.2に明記。
- 新規テスト 71/71・64/64・56/56・32/32 PASS。関連回帰は緑。
- round3: Modify 側（直接API・ソース経路とも）に TH238 を実装。
  旧 Modify 生成は頂点ごとインライン展開で P≧31 で未捕捉
  クラッシュしていたため、生成を16倍アンロール＋共有ヘルパ形へ
  揃えてコード量・Storage を O(1) 化した（Discrete 5,367B／
  Continuous 10,538B、確保一律20）。推定係数は Modify 実測で
  約1%以内一致し、仕様5.6.2(3) に両プロファイル係数共有を明記。
  新規 `modify/test_k06_round3.py` 41/41 PASS
  （`reports/round3-k06.md`）。
- round4: UNINTEGRATED 棚卸しで、Modify グリフ命令総量
  （Keep+Append では既存＋GS_INIT 42B＋追加、Replace では置換
  総量）が 32,768〜65,535B のとき未捕捉 `struct.error` で落ちる
  残件を再現確認した（`reports/round4-unintegrated.md`）。
  round4 統合で Standalone `fullfont.py` の splice（空プログラム
  で compile し `>H` 長＋命令列を差し込む）を `modify_proto.py`
  へ移植し、単純・複合グリフとも修正した。新規
  `modify/test_round4_glyph_instr_splice.py` 31/31 PASS
  （境界32,767/32,768/65,535、Replace/Keep+Append、生 glyf
  読み戻し、FreeType pedantic、超過時 TH111/TH113）。
- round5: 輪郭0グリフへの直接 Payload 命令の黙殺を修正し、
  実効追加長が正なら TH069 で止まる（仕様5.3節等へ反映済み。
  `reports/round5-zero-contour.md`）。
- round6: `maxSizeOfInstructions` の prep 算入矛盾を裁定した。
  規範はグリフ命令列のみ（仕様5.2節）で、`prep`・`fpgm` は
  算入しない（OpenType定義・実フォント30件実測・既存Standalone
  算定の三者一致。旧Modify実装は無変更に近い変換でも
  DejaVuSans の値を534→1384へ膨らませていた）。仕様5.7.8節・
  modify-profile §8・Modify実装を統一した。あわせて入力側の
  輪郭数0グリフ埋め込み命令を保持するようになった（生 glyf
  走査で捕捉し splice で保存、往復保持確認。解釈不能な埋め込みは
  TH070、fpgm/cvt 置換時の非対象埋め込み残存は TH073、
  True# 生成分の追加は従来どおり TH069、Replace 空列の明示
  対象指定のみ明示削除）。新規 `modify/test_round6_k06.py`
  38/38 PASS（`reports/round6-k06.md`）。
- round7: (1) TH238 推定を実測境界とP 1刻みで照合し、軸コストの
  振幅依存と例外選択コスト（単点6・範囲11）の系統誤差2件を
  係数是正した（基準条件の推定値は不変）。Continuous中域kの
  lerp過大推定（最大約15%誤警告帯）と r_t 最悪点の約1〜2%
  見逃し側誤差は残FAILとして明記した。(2) Modify when の
  点展開束ね推定を廃止し、ソース経路は1アクション＝1
  `when_pts` 点集合opを出すようになった（直接APIの単頂点
  `when` 列は各々1操作。旧・点展開列の束ね扱いは意味変更として
  明記）。(3) asm 残余深度込み peak 算定を入れた（asmブロックの
  逐次合成、whenバッチ peak への Phase 3 出口残余深度加算）。
  (4) P=0 死に条項を仕様から削除し TH069 到達不能とP>0前提を
  明記した（実装ガードは防御として残置）。新規
  `kit/patched/test_k06_round7.py` 33/33・
  `modify/test_k06_round7.py` 16/16 PASS
  （`reports/round7-k06.md`）。

- round8: (1) 静的 peak 算入の不均一を棚卸しして均一化した。
  Standalone は asm 残余タイムラインへ式フロア（代入・複合代入
  RHS の slot 先積み `1+relPeak`、条件、for 条件、return、
  Shift 変位、式文、fn 本体）、tape アクセス、Phase 4 when、
  Phase 7 stab（stabRelPeak 9 を新規算入）を合成する。Modify は
  ユーザー関数 CALL peak の一律16を廃止し、関数ごとの CFG peak を
  呼出グラフ上で固定点反復して呼出箇所へ合成する（`>>` 本体
  peak 67、残余190上の呼出は257で TH073）。統合時に、通常形
  Shift 文が式文フロアに飲まれて s_tmp 格納の +1 を欠き括弧付き
  形と peak が食い違う不整合（生成物同一で peak 1 対 2）を見つけ、
  仕様5.3(3) の式に合わせて修正した。(2) TH238 Continuous 中域 k
  誤警告帯は係数改善可能と実測判定し、lerp 項を連続対数形へ
  是正した（最悪 $r_t$ は $k/2$ でなく $k/3$〜$0.45k$ 付近。
  格子55点で推定／実測比は旧式0.87〜1.23から0.96〜1.10へ）。
  警告開始 P は $k=2^{25}$ で29→32、$k=10^9+7$ で20→19。
  新規 `kit/patched/test_k06_round8.py` 25/25・
  `modify/test_k06_round8.py` 10/10 PASS
  （`reports/round8-k06.md`）。あわせて UNINTEGRATED 第3件の
  縮小として単一入口 `compile_entry` を追加し、
  `profile="modify"` から Modify 表合成へ遅延委譲で到達できる
  ようにした（既存 `modify_source` と出力バイト列一致を4系統で
  確認。新規 `modify/test_round8_fullpath_modify_entry.py`
  27/27 PASS、`reports/round8-unintegrated.md`）。合成本体の
  実装統合ではなく、UNINTEGRATED 3件は FAIL 継続である。

- round9: 静的 peak の残不均一を均一化した。Standalone は式
  フロアを `(peak, net, may_leak, const)` 要約へ一般化し、
  ユーザー関数ごとの要約（`peak_internal`・出口リーク量・
  MayLeakAsm・プロローグ peak 等）を底上げ計算して呼出箇所へ
  合成する（引数評価・多引数退避／再読込列・呼出遷移・
  プロローグ込み。リーク191＋呼出は256で TH102 なし、192では
  257で TH102）。Phase 2 align/touch/constrain の SHP バッチ、
  Phase 3 EdgeRef Shift の SHPIX バッチ（MayLeakAsm 変位は
  リーク基底上）、Phase 5 interpolate、シャドウ保存／復元、
  GS 復元列のフロアも実行時点深度へ合成する（align 200点は
  フロア199・生成バイト列実測199、Shift は201・実測201で一致）。
  複合代入の旧値分・while 条件の JROF オフセット列も是正した。
  Modify は Keep+Append で既存部を stackpeak CFG 解析し、警告
  なしで出口残余が確定する場合に限り追加部 peak へ合成する
  （既存リーク100＋追加67=167、190＋67=257は TH073。警告付き
  既存部は合成しない）。仕様5.2節 stabRelPeak 項と
  modify-profile §8へ実装反映を追記した（MUST出現数不変）。
  新規 `kit/patched/test_k06_round9.py` 17/17・
  `modify/test_k06_round9.py` 9/9 PASS（`reports/round9-k06.md`）。

- round10: round9 残FAILだった MayLeakAsm 保護ローワリングを
  生成へ実装した。Standalone/Modify 共通生成（`tsc.py` の
  `Comp`）に仕様5.5.1/5.5.2の保護列（スカラー代入・二項 B・
  tape 書込／複合・while/for 条件。複合代入は脱糖後の二項＋
  代入保護で等価）を入れ、退避スロットは計画 scratch プール
  から取り、peak は保護列へ整合させた。受理範囲は広げておらず、
  リークする asm 関数は `TH115`（Modify 絶対 CALL 等は `TH073`）
  のまま、均衡 asm には保護列も追加 scratch も付けない。
  FreeType 両ビルド実測で先行オペランドが壊れないことを確認。
  仕様5.2節と modify-profile へ実装反映1文ずつ（MUST出現数
  299のまま）。新規 `kit/patched/test_k06_round10.py` 31/31・
  `modify/test_k06_round10.py` 8/8 PASS（`reports/round10-k06.md`）。

- round11: 手組み `hcall` の MayLeak 引数保護と
  `build_plan` の may_leak 省略計上を入れた。先行引数の後に
  MayLeakAsm 引数がある手組み形では全引数を計画 scratch
  プールへ退避してから再読込してヘルパを呼ぶ共通生成
  （Standalone/Modify両経路）に寄せ、`scratch_demand` も
  同じ形を数える。内部生成 hcall・MayLeak引数が先頭のみの
  形・均衡asm引数は従来列のまま。FreeType両ビルド実測で
  先行引数が壊れないことを確認した。`build_plan` は
  `may_leak_fns` 省略時に渡された関数定義から MayLeakAsm
  集合を導出して保護spillを計上する（明示集合は尊重し、
  空集合は「なし」の明示主張として計上しない）。仕様5.2節
  stabRelPeak実装反映と modify-profile へ追随した
  （MUST出現数299のまま）。新規テストは上記
  `modify/test_round11_k05k06.py` 45/45 PASS に含む
  （`reports/round11-k05k06.md`）。

- round12: `build_plan` の明示 `may_leak_fns` 集合（空集合・
  誤った部分集合を含む）を、渡された関数定義から導出した
  MayLeakAsm 集合との和集合にし、誤った主張で計上漏れに
  しないようにした（余分な名前は過大計上方向にだけ残る）。
  `scratch_demand` / `context_info` 単体（tsc・storage_plan・
  fullpath）の `may_fns` 既定を省略（`None`）に変え、
  省略時は `functions=` があれば正確に導出（明示集合とは
  和集合）、無ければ全ユーザー呼出を保守的に MayLeakAsm と
  みなす上限値を返す。`functions` なしの明示集合は呼出側の
  主張として尊重する。内部呼出はすべて明示集合を渡すため
  生成経路の計画・生成バイト列は不変。仕様5.2節の実装反映と
  modify-profile へ追随した（MUSTを含む行数299のまま）。
  新規テストは上記 `modify/test_round12_k05k06.py`
  45/45 PASS に含む（`reports/round12-k05k06.md`）。

残FAIL: select=All総命令数上限自体は未解消（実行命令数は意味論上
O(P) で、TH238 は警告であり完走させるものではない。推定は stab
断片単独で無警告は完走保証でない。UNINTEGRATEDに実測境界付きで
明記）。TH238 は警告であり完走保証でない。$r_t$ の真の最悪点は
未標本であり、未標本の $r_t$・仮数部で数%の見逃し側誤差が
残り得る。静的 peak の残不均一として、動的 pop を含む生 asm 列は均衡でも
保守的に MayLeak 扱いして過剰保護すること（hcall保護は
全引数退避のため引数個数ぶんのscratchを使う）、
`build_plan` の明示集合の余分な名前が過大計上として
残ること、`scratch_demand` / `context_info` の省略時
上限値が正確値ではないこと（均衡呼出でも過大計上）、
`functions` なしの明示空集合・誤った集合は検証材料が
無いため依然として尊重され計上漏れになり得ること、
導出表は tsc との複写であり片側更新で乖離し得ること
（一致はテストで照合するが構造的な単一化ではない）、
退避スロット等の
幅を通常域の1とした箇所（スロット番号32768以上では+1過小に
なり得る）、被呼出側 CLEAR によるリーク和の過大評価、
共有ヘルパ peak の仕様表値信頼が残り、網羅性は未証明である。
Modify 既存部のうち未知 CALL/LOOPCALL 署名等で出口残余が
確定しないもの（実フォントの多くはこちら。DejaVuSans prep の
出口深度は保守モデルで1040と実測）は合成されず従来の max
合流のままであり、既存 fpgm 関数の署名推定による確定化は
未実施である。
Modify 表合成の実装は `modify/` に残り、直接
`generate.Program` API は単一入口を迂回し、戻り型も
プロファイルで異なる（UNINTEGRATED 第3件 FAIL 継続）。fontTools の読み戻し側 `>h` unpack により、
32,768B 超グリフの TTFont 展開検証は信頼できない（生 glyf
解析か FreeType で検証する）。保持した輪郭0埋め込み命令は
FreeType では実行されず OTS サニタイズでは除去される
（バイト列保持であり実行・外部ツール往復の保証ではない）。
`open_input` を経ず直接 TTFont を渡され fontTools 展開で既に
捨てられた埋め込み命令は検出できない。命令長0ヘッダのみの
輪郭0グリフは空グリフへ正規化され bbox は保持されない。
Continuous Storage算定のP依存などが残る。

### K08 GA再現（第一弾、round3〜round12 Lean/GPOS）

- rc64で主張範囲外・未補填とした条件不明GA数値14行を処分:
  - 同条件で再現ドライバを整備し一致した4行（7.3ヘルパ13,004件、
    PushConst32 21境界×2ビルド、DELTAP 12,288実行、
    cmap 8,068照会、不一致0）。
  - GA数値が無く7.1で条件を固定して新規実測した7行
    （再現ではなく新規検証記録）。
  - 抽出手順を実装したが原数値と不一致の2行
    （コード断片85/221に対し203件中59件、診断連鎖19件に対し20件）。
    GA-FAILとして残置し、期待値は書き換えていない。
  - 32-bitは qemu判別20/20。ネイティブIA32は本VMのseccompで不可
    （SIGSYS）を再確認し、実機追認は未確認のまま。
- 実バグ発見・修正: ヘルパ深度のTH112算入漏れ
  （ユーザー31段＋葉の除算＝総深度33が受理されていた）。
- 7.1向け `ga-lean/` を新設（GA報告ドラフトとLeanコピー、
  対応検査39/39）。Lean本体は当初 rc64版コピーだったが、
  round5 で生成表2件を本体へ統合した（下記）。
- round3: 生成器 `ga-lean/extract_normative71.py` で機械目録を
  再抽出した（節115・相互参照454・MUST出現405・診断優先順位
  56件。生成Leanは Lean 4.22.0/4.15.0 警告なし、対応検査
  16/16・39/39）。HarfBuzz脚を実行し、GPOS checked=2,389・
  不一致0だが GA 2,390 と1件差で部分対応のまま
  （`reports/round3-k08.md`）。
- round4: 意味論的条項分割の生成器
  `ga-lean/extract_semantic71.py` で484条項（must 319・
  mustNot 150・may 8・should 6・shouldNot 1）を抽出し、義務矛盾
  検査を「診断コード thEmit 共起による候補生成＋人手裁定」へ
  再設計した。候補10コードは全件裁定済みで確定矛盾0件だが、
  **矛盾の不在は証明していない**。本体＋生成表2件の連結
  コンパイル試行は成功したが本体統合は未実施。GPOS 1件差は
  small の相異なるペア数 D の抽選揺らぎ（固定seedで D=289、
  GA は D−empty=290 が必要）で機構を特定したが、GA実行の記録が
  無く証明はできず、行は部分対応（GA-FAIL）のまま。新規テスト
  16/16・ラッパ9/9（GA-FAIL 1行別計上）
  （`reports/round4-k08.md`）。

- round5: 型注釈形式と輪郭0 TH069 の仕様反映を受けて生成表を
  再生成し（相互参照463・MUST出現413・意味論条項492、義務矛盾
  候補は従来10コードのまま新規なし）、前提4点（ヘッダ開示更新、
  旧 NormativeLaw は歴史表として残置、生成表手編集禁止と
  生成器再実行運用、矛盾不在証明でない旨の開示）を満たして
  Lean本体へ統合した。統合後12,014行、Lean 4.22.0/4.15.0 とも
  警告なしコンパイル（`reports/round5-lean-spec.md`）。
- round6: 意味論生成器へ表層語彙による subject 分類
  （分類済み415/492、複数ヒット300、未分類77）、条件スパン
  ファセット分類（89/492、明示条件157件中68件はファセット
  不明）、コード無し must/mustNot 条項（349件）の特異トークン
  共有による矛盾候補生成を追加した。候補65ペアは全件裁定済みで
  確定矛盾0件だが、汎用トークンのみを共有する225ペアは
  未裁定残件として残る（既知の prep 算入矛盾も本検査では
  捕捉されなかった）。統合時に仕様最終状態で生成表2件を
  再生成し、候補65ペアが裁定済み集合と完全一致（新規なし）・
  診断コード候補は従来10コードのままであることを再確認して
  本体へ再syncした。新規 `ga-lean/test_k08_round6_k08.py`
  18/18 PASS（`reports/round6-k08.md`、統合確認は
  `reports/round6.md`）。
- round7: 汎用トークンのみを共有する225ペアを明示列挙・
  機械分類して全件裁定し（確定矛盾0件）、トークン無し
  コード無し条項189件への表層トークン候補生成を追加して
  その259ペアも全件裁定した（確定矛盾0件。特異65と合わせ
  計549ペア、3経路は互いに素）。統合時に仕様最終状態
  （SHA-256 `54821701…`）で生成表2件を再生成し、候補3経路と
  診断コード候補10件が裁定済み集合と完全一致（新規なし）で
  あることを再確認して本体へ再syncした（節115・相互参照466・
  MUST出現413・優先順位56、条項492、本体12,348行・宣言
  スナップショット871）。新規
  `ga-lean/test_k08_round7_k08.py` 22/22 PASS
  （`reports/round7-k08.md`、統合確認は `reports/round7.md`）。

- round8: K08固有の新規弾はなく、round8仕様編集（K05型等式・
  K06 peak均一化とTH238係数）を受けて統合時に仕様最終状態
  （SHA-256 `4a29c08c…`）で生成表2件を再生成した。
  NormativeLaw71は節115・相互参照466・MUST出現413・
  優先順位56で不変（差分は仕様ハッシュ行のみ）、
  NormativeSemantic71は条項492・候補549ペアで不変
  （TH238条項の文面変更で explicit-actor のみ73→72）。
  候補3経路のペア集合と診断コード候補10件は裁定済み集合と
  完全一致し新規候補なし（再裁定不要を確認）。本体へ再syncし
  （12,361行・宣言スナップショット871不変）、生成器2件・syncの
  `--check` はすべてPASS、Lean 4.22.0で警告なしコンパイル
  （実時間3分40.3秒。統合確認は `reports/round8.md`）。

- round9: マーカー無し義務・曖昧形への候補生成拡張として、
  既存禁止マーカーの一般形「てはならない／てはならず」と
  連用形「禁止され、」を本表へ昇格した（mustNot条項27件追加で
  492→519条項、診断コード候補10→16コード、特異候補65不変・
  汎用225→241・表層259→291ペア。新規候補は全件裁定し確定矛盾
  0件。再帰禁止が (MUST) のみで義務として数えられていた
  セグメントの誤分類是正を含む。表層6ペアは共有トークンの
  df境界跨ぎで経路を離れたもので解決ではない）。マーカー無し
  セグメントの曖昧形62件（ambProhib 18・ambPermit 32・
  ambDuty 5・ambShould 7）は本表モダリティ数へ算入せず別層に
  目録化し、強信号候補65ペアを全件裁定した（確定矛盾0件）。
  統合時に仕様最終状態（SHA-256 `cc3ac06c…`）で生成表2件を
  再生成し、両表とも差分は仕様ハッシュ行のみで候補集合は
  裁定済み集合と完全一致（新規候補なし）を確認して本体へ
  再syncした（12,632行・宣言スナップショット883）。生成器2件・
  syncの `--check` はすべてPASS、意味論生成表単体はLean 4.22.0、
  本体全体はLean 4.22.0と4.15.0の両方で警告なしコンパイルを
  統合時に確認した（`reports/round9-k08.md`・`reports/round9.md`）。

- round10: round9 で未裁定残件とした曖昧形の弱信号ペア
  （汎用トークンのみ218・表層トークンのみ169）を列挙・機械
  分類して全件裁定した（確定矛盾0件）。df境界対策として希少
  トークン経路（コード無し df 0..1 の330語、11ペアも全件裁定）
  を追加し、特異／汎用／希少が全バッククォートトークン458語を
  分割する形にしたため、バッククォート・診断コード共有の
  曖昧形ペア和集合463件は df に依存せず経路間を移動するだけに
  なった（裁定被覆は和集合で検査）。表層側には同等の分割が
  成立せず、df>5表層トークンのみ共有するオーバーフロー
  （本体2,283・曖昧形1,018ペア）は未裁定残件として計数し、
  境界依存ペア（本体22/0/101・曖昧形5/10/44）を機械分類した。
  統合時に仕様最終状態（SHA-256 `2ff85d96…`）で生成表2件を
  再生成し、両表とも差分は仕様ハッシュ行のみで候補集合は
  裁定済み集合と完全一致（新規候補なし）を確認して本体へ
  再syncした（12,839行・宣言スナップショット894）。生成器2件・
  syncの `--check` はすべてPASS、Lean確認は統合時に実施した
  （詳細は `reports/round10-k08.md`・`reports/round10.md`）。

- round11: 表層オーバーフロー全3,301ペア（本体2,283・
  曖昧形1,018）を機械分類し、裁定可能な信号部分集合
  （df6..8帯の共有語／共有オーバーフロー語2語以上／同行
  のいずれか。本体479・曖昧形146ペア）を列挙して全件
  裁定した（確定矛盾0件）。残り本体1,804・曖昧形872ペア
  （単一共有語df>=9・異行、「場合」「グリフ」等の汎用
  表層語が支配的）は未裁定残件として生成ヘッダへ計数する。
  統合時に仕様最終状態（SHA-256 `65e981e9…`）で生成表
  2件を再生成し、候補集合は裁定済み集合と完全一致
  （新規候補なし。表の差分は信号部分集合ペア列2件の
  decide が既定heartbeat上限で時間切れになったため
  上限を1600000へ上げた2行のみ）を確認して本体へ
  再syncした（ヘッダ開示も追随し13,061行・宣言
  スナップショット905）。生成器2件・
  syncの `--check` はすべてPASS、Lean確認は統合時に実施
  した（詳細は `reports/round11-k08.md`・`reports/round11.md`）。

- round12: 信号部分集合へ第4信号（同節。secIdx が存在して
  一致）を追加し、部分集合は本体479→616・曖昧形146→202
  ペアになった。新規の同節のみ137ペア（50 mustNot群）・
  56ペア（15曖昧形群）を列挙して全件裁定した（確定矛盾
  0件）。残り本体1,667・曖昧形816ペア（単一共有語df>=9・
  異行・異節）は未裁定残件として生成ヘッダへ計数する。
  統合時に仕様最終状態（SHA-256 `4093ada6…`）で生成表
  2件を再生成し、両表ともK08作業時点とバイト同一で候補
  集合は裁定済み集合と完全一致（新規候補なし）を確認して
  本体へ再syncした（無変更、13,107行・宣言スナップ
  ショット905）。生成器2件・syncの `--check` はすべて
  PASS。Lean確認は統合時に実施した（意味論生成表単体
  4.22.0で207秒、本体全体4.22.0で296秒、いずれも警告
  なし・終了コード0。詳細は `reports/round12-k04k08.md`・
  `reports/round12.md`）。

残FAIL: **義務矛盾の不在は未証明。** 候補生成は本体3経路
（特異65・汎用241・表層291）と曖昧形4経路（強信号65・
弱汎用218・希少11・弱表層169、和集合463）、および表層
オーバーフローの信号部分集合（本体616・曖昧形202）まで
であり、オーバーフロー残件（本体1,667・曖昧形816ペア）、
共有トークンの無いペア、両側に非共有バッククォート
トークンを持つ本体ペア、表層トークンを共有しない
トークン無し同士、素の「する／とする」マーカー無し義務、
マーカー付きセグメント内の曖昧形22件は未裁定残件である。
表層ペアが共有トークンのdf 5→6で候補生成を離れ、
部分集合の帯のみペアがdf 8→9で残件へ移り、同節のみ
ペアが共有語のdf 5↔6でオーバーフロー自体へ出入りする
性質自体は未解消であり（対策はオーバーフロー計数・
境界分類・和集合/部分集合検査による明示除去の強制
まで。表層側をdf非依存にする分割は成立していない）、
表層トークンは形態素解析なしの表層形である。
subject分類は
表層語彙の下限（複数ヒット314・未分類81）、条件ファセットは
プロファイル条件をほぼ捕捉できず（明示条件160件中70件
ファセット不明）、行為単位の作用範囲・条件の意味論的重なり
判定は未実施。未再現2行、ネイティブIA32実機追認、旧
NormativeLaw は歴史表として残ること、閾値言及・用語DAG・
代表点形式化・全面形式化は未完、GPOS 件数差、部分対応8行の
一部、静的peak算入の残不均一（上記K06）。仕様が動けば生成表の
再生成・再裁定が必要。

### 受け入れハーネス移植（round11）と再実行（round12）

- rc64-revision 側の31件受け入れ（K01–K05・T01–T08・
  H01–H08・M01–M10。H01/H02 は K05/K04 の再掲）を
  `kit/harness/acceptance.py` として7.1作業場へ移植した。
  ケース登録・判定基準は rc64 版と同一で基準を緩めていない。
  単一入口は作業場ルートから `python3 kit/harness/acceptance.py`。
- 実行結果は **PASS 31 / FAIL 0 / 全31件**（分母は本
  ハーネスの31件のみ。他スイートの件数を合算していない。
  round12統合時に再実行しても同じ結果だった）。
  依存ELF等が欠ければ該当ケースはFAILとして記録され、
  ZIP単体のツリーではELF除外のためPASSまで実行できない。
  本結果はGA・凍結・完了の宣言ではなく、UNINTEGRATED 3件と
  各系統の残FAILは解消していない
  （`reports/round11-acceptance.md`・`reports/round12.md`）。

## 同梱物・除外（コンパイラ第二弾統合時 再梱包ZIPの記録）

以下は 2026-12-19 コンパイラ第二弾統合時点で再梱包したZIPの
記録である。作成記録の詳細（サイズ・ハッシュ・マニフェスト照合）は
`reports/package-7.1.md`（ZIP外）を正とする。

- 同梱: `README.md`、`STATUS.md`、`MANIFEST.sha256`、`docs/`
  （キックオフ計画）、`truesharp.py`、`cli_config.py`、
  `diag_catalog.py`、`outline_input.py`、`test_cli.py`、
  `test_outline_cli.py`、`pyproject.toml`、`setup.py`、
  `MANIFEST.in`、`.gitignore`、`examples/`、`spec/`、`ga-lean/`、
  `kit/`、`modify/`、`packaging/`、`reports/`。
- 除外: `__pycache__/`・`*.pyc`、生成途中 `*.ttf`、および
  qemu・OTS・FreeTypeドライバ等のELFバイナリ
  （`kit/tools/ftruncnt/qemu-i386-static`、
  `kit/tools/ots-build/build/ots-sanitize`、
  `kit/patched/ftrun*`・`ftcmap*`・`ftruncnt`・`ftruncnt32.elf`）。
  バイナリは公開配布元・同梱ビルドスクリプト
  （`kit/tools/ftruncnt/README.md`、`build_ftruncnt*.py`）から
  再取得・再生成する前提であり、除外したテスト
  （qemu系・実機系）は本ZIP単体では実行できない。
- ZIP作成記録 `reports/package-7.1.md` はZIP自身のハッシュ記録のため
  ZIP外に置く。
- `MANIFEST.sha256` は同梱ファイル（MANIFEST自身を除く）の
  SHA-256一覧で、ZIP内パス相対で照合できる。

## 原本・前版について

- rc64原本3ファイルと凍結版ZIPは変更していない。
- 過去の段階報告には各段階時点の件数が含まれる。現在値は本STATUSと
  `reports/round12.md` および各系統の最新弾
  （`reports/round12-k04k08.md`・`round12-k05k06.md`）を正とする。

## 参照コンパイラ CLI（2026-12-19）

- 作業場ルート `truesharp.py` を追加した。単一入口
  `compile_entry` の前段で、Standalone/Modify 出力、診断表示
  （位置・名前・キャレット）、終了コード（0/1/2/3）、
  `--check`、`--format json`、`--help` を持つ。
  使用例は `examples/`、テストは `test_cli.py` 31/31 PASS
  （実在フォント3書体・OTS含む。受け入れ31件へ合算しない）。
  記録は `reports/compiler-cli.md`。
- これは利便性の追加であり、GA・凍結・完了宣言ではない。
  Standalone 輪郭はプレースホルダ、UNINTEGRATED 3件ほか
  上記残FAILは解消していない。

## コンパイラ第二弾（2026-12-19 統合）

統合報告は `reports/compiler2.md`。4系統:

- A Standalone輪郭入力: `outline_input.py`、`--outline-json`
  （仕様1.1.2、UPEM 2048固定）／`--outline-font`（UPEM 2048の
  既存フォントから宣言グリフの輪郭のみ借用）。
  `test_outline_cli.py` 38/38 PASS。借りるのは輪郭のみで
  メトリクス・カーニングは借りず、UPEM≠2048は TH070。
  輪郭入力なしのプレースホルダは不変。
- B Modify replace緩和: 保持命令が置換対象（fpgm/cvt/Storage）を
  参照しないことの静的証明を実装し、証明できた範囲だけ受理
  （仕様5.7.6.1）。`modify/test_compiler2_replace.py` 42/42 PASS。
  素の実フォントで一部グリフだけの replace は依然 TH073。
  prep初期化副作用への依存は証明範囲外。
- C 診断本文・修正提案＋設定ファイル: `diag_catalog.py`
  （仕様7.1節92コード全件、機械照合済み）、`cli_config.py`
  （`truesharp.toml`、CLI＞設定＞既定）。`test_cli.py` 56/56 PASS。
  `[[modify.glyphs]]` は未対応として明示拒否（残FAIL）。
- D パッケージ配布: `pyproject.toml`／`setup.py`
  （allowlist staging、新モジュール・新examples込み）／
  `MANIFEST.in`／`packaging/truesharp/`。wheel/sdistのローカル
  ビルドに加え、2026-12-19にユーザーの明示承認を受けて
  **別venvへのインストール実測を実施済み**
  （`reports/compiler3-venv.md`、17/17 PASS）: console script
  `truesharp` で `--help`／examples 5件／Modify（DejaVuSans）を
  作業場外cwdから実行し、出力TTFが作業場CLIとバイト同一、
  sdist別venvでも同一出力を確認した。その後
  `reports/compiler5-packaging.md` で素のvenv（依存込み、
  fontTools 4.69.1解決）とeditable installも実測し、
  `--help`使用例の `truesharp` 表記化、依存範囲の是正
  （`fonttools>=4.46`、3.10向け `tomli` 条件付き依存）を行った。
  ただし実測はPython 3.12.3のみで、Python 3.10/3.11実機と
  tomli経路は未検証（残FAIL）。外部公開はしていない。
  ライセンス未宣言（private前提）。

統合時主要回帰（逐次、全てexit 0、分母は各スイートのみ）:
test_cli 56/56、test_outline_cli 38/38、test_fullpath 39/39、
test_k05_typecheck 154/154、modify/test_modify 74/74、
modify/test_integration4 38/38、
modify/test_compiler2_replace 42/42、受け入れハーネス
PASS 31 / FAIL 0 / 全31件。UNINTEGRATED 3件と上記残FAILは
解消していない。GA・凍結・完了宣言ではない。

## 拡張子 .tsharp / .trs（2026-12-19、ユーザー決定）

ソース拡張子は `.tsharp`（長形）と `.trs`（短形）の両方。
仕様1.2節・examples（compute.trs が短形実例）・CLI help・
READMEへ反映し、同一ソースの両拡張子で出力TTFバイト同一を
test_cli 60/60 で確認。旧使用例の `.ts` は廃止。
報告は `reports/compiler4-extensions.md`。
UNINTEGRATED 3件ほか残FAILは不変。GA・完了宣言ではない。

## コンパイラ第四弾（2026-12-19、実用不足改善）

報告は `reports/compiler6-practical.md`。`[[modify.glyphs]]`
対象リスト対応（空操作対象による replace 明示除去含む）、
`--no-*` による設定 true 上書きと `--selector-band none`、
文脈依存の具体策 hint、保持 FDEF の ID 範囲証明による
replace 緩和＋keep-append 衝突ガード、実フォント8書体追加
実測（serif 系は TH067 安全停止＋Extremes 代替で成功）。
新規 `test_compiler4.py` 34/34、test_cli 60/60、受け入れ
PASS 31 / FAIL 0 / 全31件。ただし
`ga-lean/test_k08_round12_k08.py` は仕様編集で表層ペア集合が
動き 13/18 PASS（FAIL 5件、新規ペア裁定未実施）であり、
合格とは主張しない。UNINTEGRATED 3件ほか残FAILは不変。
GA・凍結・完了宣言ではない。

## コンパイラ第五弾（2026-12-19、K08裁定・参照列挙・CJK/可変）

統合報告は `reports/compiler7.md`。

- K08: 新規表層ペア125件を全件裁定（確定矛盾0件）し
  `ga-lean/test_k08_round12_k08.py` は 13/18 → 18/18 PASS。
  オーバーフロー残件 本体1,685・曖昧形885ペアは未裁定で、
  義務矛盾の不在は依然未証明。
- 参照: 孤立参照の全件列挙、TH073具体策スニペット、
  `--list-references`、明示オプトインの自動除去
  （`auto_remove_referencing_glyphs`、既定False）を実装。
  参照命令自体の自動書き換えは未実装（健全性証明不能）。
  新規 `test_compiler5_refs.py` 25/25。
- CJK/可変: Sazanami Gothic実在で漢・日・鬱の全量Modify成功
  （Extremes方式）。Noto CJK TTCと実在可変フォントはTH070安全停止。
  fvar除去派生の穴（gvar等残存でOTS拒否出力を出していた）を
  TH070化。CFF/可変へのヒント付与は未対応。
  新規 `test_compiler5_fonts.py` 26/26。
- 統合回帰は全てexit 0（test_cli 60/60、test_compiler4 34/34、
  modify/test_modify 74/74、受け入れ PASS 31 / FAIL 0 / 全31件ほか。
  分母は各スイートのみ）。UNINTEGRATED 3件ほか残FAILは不変。
  GA・凍結・完了宣言ではない。

## コンパイラ第六弾（2026-12-19、CJK性能・UNINTEGRATED・K04/K05・docs）

統合報告は `reports/compiler8.md`。

- A CJK性能: Sazanami Gothic Modify全量 CPU 11–12s → 4.0–4.2s
  （遅延輪郭・生glyf保持走査・チェックサム一括化、結果不変のみ）。
  5ケース出力SHA-256一致。新規 `modify/test_compiler8_cjk_perf.py`
  29/29。保存時全グリフ再コンパイルが残支配項で性能保証なし。
- B UNINTEGRATED 3件: いずれも前進したが解消とは主張せず
  FAIL表示を維持する。①明示オプトイン注釈必須モード
  `Program(strict_types=True)`（既定の注釈なし素通りは残FAIL）。
  ②stab偶奇生成の定数削減で完走境界 Discrete P=138→184、
  Continuous k=10 P=54→68（r_t=5）／91（r_t=0）、k=1e9+7 P=19不変。
  代償としてグリフ命令列 +9.7KB／+19.4KBで TH111 余裕は減る。
  実行命令数は依然 O(P) で完走保証なし。③入口結果型統一
  `compile_entry_unified`／`EntryResult`（合成本体は依然
  `modify/`、直接APIは入口を迂回する）。新規
  `modify/test_compiler8_unintegrated.py` 31/31。
- C K05/K04: 全経路で最終値が定まる大域書込み・複数 return の
  必須値選言制約（片枝のみ・上書き・ループ内は意図的受理のまま）、
  K04 censored 600件追加解決し累計20,619件で署名変化0件
  （censored 10,779件残存、性能保証なし）、抽出入力検証 TH070。
  新規 `modify/test_compiler8_k04k05.py` 41/41。
- D docs: README全面書き換え、`docs/tutorial.md`・
  `docs/cli-reference.md`・`docs/examples.md`・
  `docs/development.md`・`examples/README.md` 新規。
  **docsはZIP・リポジトリには入れるが、wheel allowlist
  （`setup.py`）と sdist `MANIFEST.in` には入れない判断とした**
  （実行時不要の文書で、wheelは実行物のみという従来方針を維持。
  sdist同梱README単体では docs リンク先が無いことは残FAIL）。
- Lean/K08: 仕様編集（strict_types MUST条項463/464追加、条項
  524→526）を受け生成表2件を再生成し本体へ再syncした。
  本体候補ペア（特異65・汎用241・表層292・オーバーフロー
  616/214）は恒等で不変、新規は曖昧形の弱汎用+2・希少+4件で
  全件裁定（確定矛盾0件）、オーバーフロー残件へ+6件
  （本体1,685・曖昧形891ペア未裁定）。K08テスト6本は全て緑。
  ただし本統合環境にLeanバイナリが無く、Leanコンパイルは
  未検証である（生成器・syncの `--check` はPASS）。
  義務矛盾の不在は依然未証明。
- 統合回帰は全てexit 0（test_cli 60/60、test_compiler4 34/34、
  test_compiler5_refs 25/25、test_compiler5_fonts 26/26、
  test_outline_cli 38/38、modify/test_modify 74/74、
  modify/test_integration4 38/38、compiler8新規3本 29/29・
  31/31・41/41、K05代表 56/56・45/45・45/45、K04代表 8/8、
  K08 18/18・22/22・18/18・29/29・26/26・18/18、
  受け入れ PASS 31 / FAIL 0 / 全31件。分母は各スイートのみ）。
  UNINTEGRATED 3件ほか残FAILは解消していない。
  GA・凍結・完了宣言ではない。

## コンパイラ第七弾（2026-12-19、sdist docs同梱分）

報告は `reports/compiler9-sdist-docs.md`（統合報告は別途）。
第六弾 D の残FAIL「sdist 同梱 README の docs リンク切れ」へ
対処し、`MANIFEST.in` へ `docs/` 4件・`examples/README.md`
に加え、リンク先として必要だった `STATUS.md` も追加した
（第六弾節の「MANIFEST.in には入れない判断」は本節で
上書き）。wheel allowlist（`setup.py`）は無変更で、wheel は
実行物のみの方針を維持する。新規 `test_compiler9_sdist.py`
14/14: sdist 実ビルド、tar 内で同梱確認、README/docs/
examples-README の相対リンク51件全てが sdist 内で解決、
展開した sdist からオフラインで wheel 再構築でき docs が
wheel に混入しないことを機械照合した。回帰 test_cli 60/60。
ただし現行 sdist そのものの別 venv インストール実測、
リンクのアンカー先妥当性は未検証。UNINTEGRATED 3件ほか
残FAILは不変。GA・凍結・完了宣言ではない。

## コンパイラ第七弾（2026-12-19、フォント保存高速化分）

報告は `reports/compiler9-save-perf.md`（統合報告は別途）。
Sazanami Gothic Modify全量の保存経路をプロファイルし
（支配項は全グリフ展開+再コンパイル、副次項は
`font.save(reorderTables=False)` の再配置パスによる
チェックサム重複と open_input 3回のチェックサム再計算）、
出力バイト不変の高速化3件を実装した: 命令なし単純グリフの
高速展開・再コンパイル（状態・バイト列とも従来と同一、
対象外は従来経路）、テーブル順保持保存の1パス化、
入力チェックサムの内容アドレスキャッシュ。全量CPU
4.0–4.2s → 2.3–2.6s、ベンチ5ケース出力SHA-256一致。
新規 `modify/test_compiler9_save_perf.py` 34/34
（Sazanami・DejaVu 全グリフ照合、パイプラインSHA照合3件）。
生 glyf 保持は意味論的には同等で更に速いが、出力バイト列が
変わるため未実装とし、仕様裁定とセットの将来案として報告に
記録した。性能保証はしない。UNINTEGRATED 3件ほか残FAILは
不変。GA・凍結・完了宣言ではない。

## コンパイラ第七弾（2026-12-19、統合）

統合報告は `reports/compiler9.md`。3系統: Lean実コンパイル
（公式Lean 4.22.0取得、生成表2件＋本体部10,243行は警告なし
exit 0。ただし本体全体13,134行の単一ファイルは本環境OOMで
未完であり、分割では同居時の相互作用は未検証）、sdist docs
同梱（MANIFEST.inへdocs・examples/README・STATUS追加、
リンク51件解決、test_compiler9_sdist 14/14。現行sdistの
別venv実測は未実施）、保存高速化（バイト不変3件でSazanami
全量CPU 4.0–4.2s→2.3–2.6s、出力SHA一致、
test_compiler9_save_perf 34/34。生glyf保持はバイト列変更の
ため仕様裁定待ちで未実装）。統合回帰は全てexit 0
（受け入れ PASS 31 / FAIL 0 / 全31件、分母は各スイートのみ）。
UNINTEGRATED 3件ほか残FAILは解消していない。
GA・凍結・完了宣言ではない。

## コンパイラ第八弾（2026-12-19、統合）

統合報告は `reports/compiler10.md`。3系統＋統合修正:
sdist別venv実測でfontTools 4.69.1解決時にModifyが署名不一致で
落ちる実バグを検出し、compileCoordinates差し替えの署名互換
（optimizeSize=False・非拡張cubicはstock委譲）で修正して
32/32 PASS・作業場CLIとバイト同一。Lean分割検証は境界機械
照合（衝突0）とスケルトン同居・normative71実物の4.22/4.15
コンパイルまで強化したが、本体全体13,136行単一ファイルは
依然未完。K05は呼出前大域端点で片枝・ループ内・上書き・
算術値・推移的書込み等を選言制約伝播し39/39、生成バイト不変。
仕様編集に伴うK08新規候補72件は全件裁定・確定矛盾0件、
オーバーフロー残件1,685/891不変。統合回帰は全てexit 0
（受け入れ PASS 31 / FAIL 0 / 全31件、分母は各スイートのみ）。
UNINTEGRATED 3件ほか残FAILは解消していない。
GA・凍結・完了宣言ではない。

## コンパイラ第九弾（2026-12-19、統合）

統合報告は `reports/compiler11.md`。3系統＋統合（Lean再生成）:
sdist `PKG-INFO` の `Requires-Dist` 欠落を setup.py の sdist
サブクラスで修正（原因は setuptools 68.1.2 が書かないこと。
宣言は pyproject 単一のまま導出、冪等。21/21、別venv実測
32/32・作業場CLIとバイト同一）、K04 censored 1,200件追加解決
（累計21,819件で署名変化0件、censored 9,579件残存、性能保証
なし）、K05到達定義で再代入・分岐/ループ内局所・中間大域/tape・
代替端点3〜4・ループ条件呼出・raw/tz確定最終値を追跡
（41/41、生成バイト不変）。仕様編集を受けLean生成表2件を
再生成・本体へ再sync（条項526・曖昧形66不変、K08候補集合は
裁定済み集合と完全一致で新規候補0件、オーバーフロー残件
1,685/891不変、義務矛盾不在は依然未証明。Leanコンパイルは
本統合では未実施）。統合回帰は全てexit 0（受け入れ
PASS 31 / FAIL 0 / 全31件、分母は各スイートのみ）。
UNINTEGRATED 3件ほか残FAILは解消していない。
GA・凍結・完了宣言ではない。

## コンパイラ第十弾（2026-12-19、統合）

統合報告は `reports/compiler12.md`。3系統＋統合（Lean再生成・
K08移動ペア裁定）: K04 censored 2,079件追加解決
（累計23,898件で署名変化0件、censored 7,500件残存、性能保証
なし）、K05不動点代替・射影制約で自己参照ループ・代替5〜6・
未知書込み後の型確定書込み等を追跡（40/40、生成バイト不変）、
K08次帯df9〜10（本体136・曖昧形57ペア、テスト層裁定・
確定矛盾0件、生成器の帯拡張取り込みは未実施）。仕様編集を
受けLean生成表2件を再生成・本体へ再sync（条項526・曖昧形66・
本体13,136行不変）。ペア移動はamb 62限界項拡張のみで、
曖昧形オーバーフロー+34ペアのうち信号部分集合+3・次帯+1を
全件裁定（確定矛盾0件）、30件は未裁定残件へ入り残件は
本体1,685・曖昧形922ペア（次帯136/58はテスト層裁定済みだが
生成ヘッダは残件に計数、義務矛盾不在は依然未証明。
Leanコンパイルは本統合では未実施）。統合回帰は30スイート
全てexit 0（受け入れ PASS 31 / FAIL 0 / 全31件、
分母は各スイートのみ）。
UNINTEGRATED 3件ほか残FAILは解消していない。
GA・凍結・完了宣言ではない。
