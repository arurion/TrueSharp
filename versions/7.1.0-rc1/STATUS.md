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
- 優先4項目（K05・K04・K06・K08）はいずれも round7 まで
  進んだが、**完了とは主張しない**。残FAILは下記と各報告書
  （`reports/round3.md`・`reports/round4.md`・`reports/round5.md`・
  `reports/round6.md`・`reports/round7.md` ほか）に明記する。
- テスト件数は各報告書の分母のままであり、合算して見出し化しない。
  UNINTEGRATED 3件（型検査網羅性と Modify 直接APIの注釈なし
  単位不一致素通り、stab select=All 総命令数上限、Modify表合成が
  fullpath 外にあること）は FAIL 行として表示され続け、成功扱いに
  していない。round4 で見つかった Modify グリフ命令総量
  32,768〜65,535B の未捕捉 `struct.error` は splice 移植で修正済み
  だが、UNINTEGRATED 3件自体は残る（下記 K06・round4 報告参照）。
- 本 STATUS は round7 統合時点の作業場実態へ追随させた。
  ZIP は round7 時点で再梱包済み（作成記録は
  `reports/package-7.1.md`、ZIP自身のハッシュ記録のためZIP外）。

## 入ったもの

### GS初期化 errata（Gemini指摘）

- §5.7.7.3 の Graphics State 初期化列の誤り（`PUSHB[1]`/`PUSHW[1]`
  表記、`SCVTCI=1`、`SSWCI=1`、`RTDG[]`）を、仕様・実装とも
  `RestoreDefaultGS` と同一の42バイト完全列
  （`SCVTCI=68`、`SSWCI=0`、`RTG[]`、RP0–RP2・SCANCTRL・SCANTYPE
  初期化含む）へ差し替えた。記録は `reports/gemini-errata-gs.md`。
- rc64凍結版側の表・実装は誤りのまま残る（凍結のため）。
  是正は 7.1.0-rc1 以降にのみ入る。

### K05 フル型検査（第一弾〜第4弾、round5〜round7）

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

残FAIL: 型検査はトークン走査ベースで網羅性はプローブ裏付けのみ・
未証明。注釈もアンカーも無い直接API単位不一致（素の `lit` 同士等）は
依然素通りする（注釈必須化は従来形式を壊すため採らない）。
値コピーでない式経由（`x = y + 0` 等）、文脈を跨ぐ等式、
`return`／呼出引数経由の等式は未追跡で、tape異種再利用は
逐次再利用ガードの代償として意図的受理に残る。`raw` asm 内の
単位自体は対象外で、`raw`／`tz_*`／呼出で等式を切るため
その前後のコピー経由不一致も素通りし得る。`prep_call` 生値
境界の推論戻り型（`px`/`int`）の CVT 格納は意図的受理として
残る。同一スロットを単位を変えて逐次再利用する従来形式は
TH104 になる（再宣言・再代入 epoch 切断で回避可）。
上記の素通り自体は残り、UNINTEGRATED 型関連1件として
FAIL 表示を継続する。

### K04 抽出規範化（第一弾・第二弾、round3〜round7）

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

残FAIL: **実在グリフ性能は依然として重い。** 通常曲線グリフでも
両軸中央値0.06〜0.28秒級、200〜399頂点級で中央値
0.38〜0.68秒級、400頂点級以上は中央値0.9〜4.3秒級、標本内
最悪9.11秒。標本内の20秒打切りは0件になったが真の最悪値は
未測定（全グリフ実測未実施、層化サンプル＋加重推定の下限
のみ）であり、性能保証はしない。全グリフ加重推定（下限）も
書体あたり62〜1,804秒で、フォント全体一括適用型用途では
依然実用にならない水準である。構造は依然として判定回数×
（クラスタ構築＋相異なる辺の臨界生成）であり、判定回数自体の
削減・終結式の次数削減・区間臨界点走査の索引化は未実施。
200頂点級の病理的
自己交差多角形も依然超線形で重い。全グリフ実測は未実施
（層化サンプル＋加重推定の下限のみ）。Noto CJK（CFF）は
未測定、漢字はSazanami 1書体のみ。複合グリフは展開輪郭での
API水準測定でありModify経路の実コストではない。
曲線被覆は認定区間化したが、帯端極端近接（精密化下限幅未満）は
undetermined として逃がし、2^52 超座標の直接APIは厳密主張外。
候補同一性属性・診断表・ov併合等の未規定、Modify
`curve_extreme` 別意味論、歴史的暫定抽出 `stage2_cases.py` の
残置、Standalone CapHeight 基準の複合 H 展開、共有頂点除外の
実フォント全グリフ影響未測定、blind2 oracle の既知欠陥などが残る。

### K06 when/stab 自動生成一致（第一弾、round3、round4 splice、round6・round7）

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

残FAIL: select=All総命令数上限自体は未解消（実行命令数は意味論上
O(P) で、TH238 は警告であり完走させるものではない。推定は stab
断片単独で無警告は完走保証でない。UNINTEGRATEDに実測境界付きで
明記）。Continuous中域k（2^25直上）の TH238 誤警告帯
（最大約15%過大）と r_t=0.4k の約1〜2%見逃し側誤差が残る。
静的 peak 算入の不均一（式・tapeフロアへの残余合成未実施等）も
解消していない。fontTools の読み戻し側 `>h` unpack により、
32,768B 超グリフの TTFont 展開検証は信頼できない（生 glyf
解析か FreeType で検証する）。保持した輪郭0埋め込み命令は
FreeType では実行されず OTS サニタイズでは除去される
（バイト列保持であり実行・外部ツール往復の保証ではない）。
`open_input` を経ず直接 TTFont を渡され fontTools 展開で既に
捨てられた埋め込み命令は検出できない。命令長0ヘッダのみの
輪郭0グリフは空グリフへ正規化され bbox は保持されない。
Continuous Storage算定のP依存などが残る。

### K08 GA再現（第一弾、round3〜round7 Lean/GPOS）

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

残FAIL: **義務矛盾の不在は未証明。** 候補生成は特異・汎用・
表層の3経路のみであり、共有トークンの無いペア、両側に
非共有バッククォートトークンを持つペア、トークン無し同士でも
表層トークンを共有しないペア、マーカー無し義務・曖昧形は
対象外の未裁定残件である。表層トークンは形態素解析なしの
表層形である。subject分類は表層語彙の下限（複数ヒット300・
未分類77）、条件ファセットはプロファイル条件をほぼ捕捉できず、
行為単位の作用範囲・条件の意味論的重なり判定は未実施。
未再現2行、ネイティブIA32実機追認、旧 NormativeLaw は
歴史表として残ること、閾値言及・用語DAG・代表点形式化・
全面形式化は未完、GPOS 件数差、部分対応8行の一部、
静的peak算入の不均一。仕様が動けば生成表の再生成・
再裁定が必要。

## 同梱物・除外（round7 再梱包ZIPの記録）

以下は round7 時点で再梱包したZIPの記録である。作成記録の詳細
（サイズ・ハッシュ・マニフェスト照合）は `reports/package-7.1.md`
（ZIP外）を正とする。

- 同梱: `README.md`、`STATUS.md`、`MANIFEST.sha256`、`docs/`
  （キックオフ計画）、`spec/`、`ga-lean/`、`kit/`、`modify/`、
  `reports/`。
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
  `reports/round7.md` および各系統の最新弾
  （`reports/round7-k04.md`・`round7-k05.md`・
  `round7-k06.md`・`round7-k08.md`）を正とする。
