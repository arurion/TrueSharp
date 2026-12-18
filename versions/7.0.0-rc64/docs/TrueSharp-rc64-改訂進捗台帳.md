# TrueSharp rc64 改訂進捗台帳

- 更新日: 2026-12-17
- 作業場: `~/workspace/projects/truesharp/rc64-revision/`
- 原本: `~/workspace/projects/truesharp/rc64-pre6/` は未変更

## 初回成果物

| 系統 | 成果物 | 状態 |
|---|---|---|
| 仕様中核 | `spec/spec-patch-plan.md` | A群、C群、D01、E群、F群の39IDについて差分案作成済み。本文反映・実装・受け入れテストは未対応 |
| Modify Profile | `modify/modify-profile.md`、`modify/modify_proto.py`、`modify/test_modify.py` | 仕様案と最小プロトタイプ作成済み。DejaVuSansで49/49 PASS。HarfBuzz/OTSは未検証FAIL |
| GA・Lean | `ga-lean/ga-lean-patch-plan.md` | G01-G06、H01-H05、J01-J03の差分案作成済み。本文反映は未対応 |
| 検証キット | `kit/PLAN.md`、`kit/harness/acceptance.py`、`kit/patched/` | 衛生修正と受け入れテスト31件登録済み。PASS 9 / FAIL 22 |

## 統合で直した衝突

仕様中核案とModify Profile案で新規診断コードが衝突していたため、次へ統一した。

- `TH067 AmbiguousSelectorExtraction`
- `TH068 ConstraintConflict`
- `TH069 EmptyGlyphSideEffectDisallowed`
- `TH070 UnsupportedFontProfile`
- `TH071 GlyphMappingNotFound`
- `TH072 AmbiguousGlyphMapping`
- `TH073 ModifyProfileConflict`
- `TH113 ModifyOffsetOverflow`
- `TH115 StackMergeMismatch`
- `TH116 StorageWriteViolation`

Modify Profileのプロトタイプとテストもこの割当へ合わせ、再実行して49/49 PASSを確認した。

## 現在のFAIL・未対応

- 仕様本文への差分反映は未対応。
- GA報告・Lean説明への差分反映は未対応。
- 受け入れテストは PASS 9 / FAIL 22。Modify Profileプロトタイプ単体では49/49 PASSだが、3用途受け入れハーネス側のM01-M10はまだ接続されていない。
- HarfBuzz／OTS受理は未検証FAIL。
- `gasp` replaceは未実装FAIL。
- 曲線、微傾斜、複合`TH032`、`when`、IUP、診断系の受け入れテストは未実装FAIL。
- 素数、状態遷移、計算結果によるグリフ変形、資源上限診断、再帰`TH019`診断は未実装FAIL。
- セレクタ抽出の数値しきい値、Baseline／CapHeight帯域丸め、Storage割当順序照合、単位型内部値域、非2048 UPEMの`cast`丸め、診断優先順位全件照合は未決定。

## 次の作業

1. 差分案を仕様ドラフト、GAドラフト、Lean説明へ反映する。
2. Modify Profileプロトタイプを受け入れハーネスM01-M10へ接続する。
3. チューリング完全性とヒンティングのFAILケースを実装する。
4. HarfBuzz／OTS検証環境を用意するか、未検証FAILとして残す理由を明記する。
5. P0対応状況をIDごとに台帳化し、凍結判定へ進める。

## 第2段階（2026-12-17）

- ドラフト反映: 仕様・GA・Leanドラフトへ差分案を反映。未反映はD02/D04/D05/D06、E11内部値域表、E12/E14/F01全件照合、E15 tape境界検査要否、Lean反映後コンパイル未確認など。
- Modify接続: 受け入れハーネスM01-M10を実判定化し、ModifyはPASS 5 / FAIL 5。
- チューリング・ヒンティング: T03-T08、H03-H08を実判定化し全件PASS。ただし診断・抽出の一部は参照チェッカ／参照抽出器の範囲で、フルコンパイラ統合は未実施。
- 全体: PASS 26 / FAIL 5 / 全31件。残FAILはM02 gasp replace未実装、M04実在1000UPEM未検証、M06 XY_SCALE/2x2未検証、M07 HarfBuzz/OTS未検証、M08可変フォント入力未検証。
- GA・凍結宣言はしない。FAILが残る間は凍結可能と言わない。

## 第3段階（2026-12-17）

- Modify残FAIL M02/M04/M06/M07/M08を解消。Modifyテスト単体66/66 PASS。
- ただし受け入れ結果は再監査により3区分化し、現時点は PASS 24 / PASS（参照モデル範囲）3 / FAIL 4 / 全31件。
- FAILはT07、H04、H05、H08。参照モデル範囲はT08、H03、H06。
- 31/31 PASS表示は過大なため採用しない。GA・凍結可能とは言わない。

## 第4段階（2026-12-17）

- FAIL T07/H04/H05/H08をソース駆動参照チェッカと仕様ドラフト確定しきい値で解消。
- 受け入れ結果は PASS 28 / PASS（参照モデル範囲）3 / FAIL 0 / 全31件。
- ただし参照チェッカでありフルコンパイラではない。型検査全件、診断優先順位全組合せ、Phase順序全体、ftruncnt実測は未検証。
- GA・凍結宣言はしない。

## 第5段階（2026-12-17）

- 再監査により PASS 28 / 参照3 / FAIL 0 表示を撤回。
- H05取りこぼしを修正し、T07/H04/H05/H08は参照モデル範囲へ格下げ。
- 現在の受け入れ結果は PASS 24 / PASS（参照モデル範囲）7 / FAIL 0 / 全31件。
- E12/E14/F01全件照合を実施。ただし参照パーサ実装、TH002/TH068同時成立優先、ConstExpr完全対応表は未完。
- GA・凍結宣言はしない。

## 第6段階（2026-12-17）

- TH002/TH068同時成立時は同一グリフ内でTH068優先と確定。
- ConstExpr文脈14行の完全対応表を仕様ドラフトへ追加。
- 参照パーサ／フルコンパイラ実装と受け入れテストは未実施でFAIL／要検証。

## 第7段階（2026-12-17）

- 参照パーサ133/133、E01-E10代表ケース40/40、A01/A05二実装比較42/42を追加。いずれも参照範囲であり、acceptance見出し PASS 24 / PASS（参照モデル範囲）7 / FAIL 0 / 全31件へ算入しない。
- TH074 StaticPpemOutOfRangeを新規割当し診断登録91件。§5.2と§5.5.1のStorage配置矛盾を統一。
- P0最終台帳を作成。P0 61件は閉34／参照範囲26／FAIL残1（J04）、全体96件は閉41／参照32／FAIL11／次版送り12。凍結ゲートは閉じていない。

## 第8段階（2026-12-17）参照範囲26件の詰め

- C群: 曲線分割・水平バー・対形成一意化・Phase生成・when境界422実行・警告順序を実生成／FreeType確認へ寄せ、8/8 PASS（参照モデル範囲）。
- E群: E07/E08評価順序を生成バイトコードで実機判別、E06任意版schrage実物比較、E01-E05/E09/E10実機・フル経路寄せ。最終14/14 PASS、未解決FAILは残存明記。
- A01/A05: パディング・チェックサム配置・cmap/GPOS順序・ヘルパ実サイズ差の配置変種24/24 PASS（参照モデル範囲）。GPOS一般等価性・ヘルパ目安差等は制限FAILとして残存。
- D/I群: TH019名前解決寄せ、資源会計実ソース化、H03/H04/H06/H07のppem8..64全57値×両ビルド不一致0、ftruncnt計装構築と実測。35/35 PASS（参照モデル範囲）。
- 詰めで発見した実問題3件を修正: (1)対称2バーの交差対形成→輪郭内側向き・対向必須でTH067、(2)tsc.py引数逆順→左→右退避方式、schrage算定147B→実測284Bへ是正、(3)Modifyチェックサム未検証→既定TH070・明示許可継続を実装し単体74/74 PASS。
- P0台帳へ反映し機械照合: 96行・重複なし、P0 閉34／参照範囲26／FAIL残1、全体 閉41／参照32／FAIL11／次版送り12。分類繰り上げは行わず、参照範囲26件の内訳根拠だけを更新した。
- acceptance見出しは不変。GA・凍結宣言はしない。凍結ゲートは閉じていない。

## 第9段階（2026-12-17）ヘルパ残件・材料同一性・生成連携・フル経路

- ヘルパ残件: cast_px 411B／cast_funits 318Bの算定行を追加し全ヘルパ合計19,136Bへ再計算。funcStorageはライブネス下限と照合しsigned_tdiv・signed_mod・ashrの自値を是正。schrageリーフ895B主張は撤回し実測3,577B・深度1・ピーク4へ同期。helper_size_auditは0 FAIL。別実装が正規値を超えない境界保証は未証明でFAIL残。
- 穴・重なり輪郭: 走査線材料同一性（nonzero winding塗り・巻き数層境界・被覆率1/2以上）を§3.6.1へ必須化。穴・重なり・逆巻き相殺・被覆率境界7/7 PASS、c_group 8/8・stage4・二実装42/42退行なし。曲線は弦近似、二実装Bへの移植は未実施でC02/C03は参照範囲のまま。
- Modify生成連携: `modify/generate.py`で輪郭抽出→資源申告→Base確定→オフセット織込み生成→原子書出のKeep+Append経路を作成し、DejaVuSans／NotoSans-Regularで23/23 PASS、判別確認・保持・チェックサム・FreeType受理を確認。MIRP cut-inとWCVTP/WCVTF取り違えを実測で発見・修正。入力は内部形式で、ソース生成・曲線抽出・ヘルパFID再配置・when/stab・Replace生成は未実装FAIL。
- フル経路統合: `fullpath.py`単一入口で字句・構文・名前解決・型検査部分集合・幾何・資源・診断順序・Phase生成（P2/P3/P4/P6）を接続し39/39 PASS（参照モデル範囲）。フル文法・フル型推論・別名生成・ConstrainTo等生成・compute生成接続・Modify/Standalone合成接続は未統合FAIL。
- acceptance再実行: H03/H04一時FAILは共有固定名`.ttf`への並行書込み競合と確定。一時ファイル分離後、並行60実行FAIL 0、単独再実行で PASS 24 / PASS（参照モデル範囲）7 / FAIL 0 / 全31件（見出し不変）。acceptance経路外の固定名と結果ファイル並行上書きは未分離FAIL。
- P0台帳へ反映し機械照合: 分類繰り上げは行わず、P0 閉34／参照範囲26／FAIL残1、全体 閉41／参照32／FAIL11／次版送り12を維持。原本3ファイルSHA-256不変。GA・凍結宣言はしない。凍結ゲートは閉じていない。

## 第10段階（2026-12-17）フル経路第2段階・Modify連携第2段

- フル経路第2段階: tokens/metrics/kerning、ConstrainTo/Touch/別名生成、InterpolateBetween、when First-Match、compute/関数本体生成、asm、stab Discrete生成を単一入口へ統合し50/50 PASS（参照モデル範囲、FreeType両ビルド確認含む）。フル型推論、Continuous生成、資源会計詳細、テーブル合成、属性生成、raw_pt権限検査は未統合FAIL。
- Modify連携第2段: 曲線輪郭、geo shift Storage再配置、共有ヘルパFID再配置、when/stab申告、Replace生成、max_stack照合、MIRP cut-in仕様確定を実装し39/39 PASS。回帰は単体74/74、連携23/23、acceptance見出し不変。ソース入力、stab本体、非2048 castヘルパ、whenソース生成は未実装FAIL。
- P0台帳へ反映し機械照合: 分類繰り上げは行わず、P0 閉34／参照範囲26／FAIL残1、全体 閉41／参照32／FAIL11／次版送り12を維持。原本3ファイルSHA-256不変。GA・凍結宣言はしない。凍結ゲートは閉じていない。

## 第11段階（2026-12-17）フル経路第3段階・Modify連携第3段

- フル経路第3段階: 型推論スカラー拡張（TH104/TH023/TH038/TH024）、stab Continuous生成（D_s/D_{s+1}+lerp32、負時刻・RandomSinglePoint・k=1、両ビルド確認）、asmスタック効果解析（TH115/TH102、BYTE等はMayLeakAsm）、生成分資源会計、Standaloneテーブル合成（glyf/hmtx/cmap/GPOS/cvt/fpgm/prep/maxp、fontTools・FreeType両ビルド確認）、raw_pt権限検査（TH007/TH022）を統合し43/43 PASS（参照モデル範囲）。回帰は39/39・50/50・参照パーサ133/133。acceptanceは未再実行のため見出し不変とは主張しない。幾何ハンドル型付け、Continuous 16倍アンロール、正規Storage会計と生成割当の一致、Modifyへのテーブル合成接続、属性生成は未統合FAIL。
- Modify連携第3段: フルソース統合サブセット（modify/source.py、未対応構文はTH073）、非2048 cast一般化（Noto UPEM1000で両方向・両ビルド確認）、stab本体（Discrete/Continuous(All)/RandomSinglePoint(Discrete)、t=0変位場全点一致）、when EdgeRef複数区間、コンポーネント混在モード、max_stack厳密化（CFG抽象解釈、stackpeak55/55）を実装し31/31 PASS。回帰は74/74・23/23・39/39。抽出器間不一致（DejaVu 'H'でfullpath抽出器TH067/TH004対geo.py解決）、Continuous+RandomSinglePoint TH073、t≠0実機未確認、cast飽和境界網羅未実施はFAIL残。
- P0台帳へ反映し機械照合: 分類繰り上げは行わず、P0 閉34／参照範囲26／FAIL残1、全体 閉41／参照32／FAIL11／次版送り12を維持。原本3ファイルSHA-256不変。GA・凍結宣言はしない。凍結ゲートは閉じていない。

## 第12段階（2026-12-17）幾何ハンドル型付け・Storage会計統一・Modifyソース連携第2段・回帰スイープ

- 幾何ハンドル型付け: fullpathへgeometry-type段階を実装し、静的型・具体型・固有軸・由来メタデータを別名/型注釈/アップキャストで保持、メソッド可否を静的型で判定（TH014/TH104/TH054/TH009等）。別名生成と直接チェーンのバイト同一、TokenRef伝播、複合グリフでのTH032優先維持、未知幾何風チェーンのTH004委譲を新規51/51 PASSで確認（参照モデル範囲）。回帰は39/39・50/50・43/43・参照パーサ133/133・Modify連携第3段31/31、acceptance単独再実行で見出し不変。幾何別名の厳密ブロックスコープ/シャドーイング、宣言・メソッド走査の正規表現依存、prep/fpgm文脈の診断優先（TH022/TH054）不整合は未解消FAIL。
- Storage会計統一: 正規Storage会計と生成割当を単一の割当計画へ統一し、TH101を計画総量で一度だけ判定する形へ変更（二重計上回避のため生成側で判定しない特例を削除）。参照ヘルパのみ計上、グリフ一時領域は全グリフ最大、フレーム干渉割当、scratch・shadow・stab変数を計画へ算入し、境界65535受理/65536 TH101等を24/24 PASSで確認（参照モデル範囲）。Modify側BaseStorageオフセット付き計画、asm WS[]絶対書込みの退避・復元生成、ローカル生存区間再利用は未接続FAIL。
- Modifyソース連携第2段: compute/asm/prep本体/tape/metrics/kerning/compose完全一致/Touch/InterpolateBetweenを接続し、TH073停止を再配置不能・保持規則衝突の個別ケースへ縮小。新規34/34 PASSで座標・整形結果により判別確認（kerning GPOS二重適用とcast2 MPPEM引数漏れを発見・修正）。回帰は74/74・23/23・39/39・31/31・stackpeak55/55、acceptance見出し不変。別名セレクタ経由の幾何操作、composeによる複合構造変更、asm絶対参照命令の再配置はTH073のままFAIL。
- 回帰スイープ: 単独逐次実行でacceptance見出しPASS 24／PASS（参照モデル範囲）7／FAIL 0／全31件・終了コード0を確定。主要回帰20件中19件が終了コード0だが、スイープ時点ではtest_fullpath 37/39（`geo-composite-alias` TH054対期待TH032、`geo-undefined-selector` TH014対期待TH004、終了コード1）が実FAILとして残り、「回帰全体が緑」とは主張しない。その後の幾何ハンドル型付け報告ではtest_fullpath 39/39とされたが、回帰スイープ自体の再実行による再確認は未実施として残す。
- P0台帳へ反映し機械照合: 分類繰り上げは行わず、P0 閉34／参照範囲26／FAIL残1、全体 閉41／参照32／FAIL11／次版送り12を維持。原本3ファイルSHA-256不変。GA・凍結宣言はしない。凍結ゲートは閉じていない。

## 第13段階（2026-12-17）近接6件の単一入口直接テストと繰り上げ

- 繰り上げ基準G1-G7（reports/promotion-criteria.md）の近接6件（C09・E05・E07・E08・C04・E04）について、fullpath単一入口`compile_source()`経由の直接テストを新規27/27 PASSで実施（kit/patched/test_promotion_near6.py）。観測可能な意味論はFreeType両ビルドで誤順序・誤代表点と判別した。
- E07ではtape複合代入の添字二重評価という実バグを発見し、tcompound生成（添字1回→旧値読取→右辺→格納）へ修正。Modify生成側（modify/generate.py）も同期した。
- 6件すべて基準を満たしたためP0台帳で「閉」へ繰り上げ。P0 閉40／参照範囲20／FAIL残1、全体 閉47／参照26／FAIL11／次版送り12（96行・ID重複なしを機械照合）。
- 回帰逐次再実行: acceptance PASS 24／参照7／FAIL 0／全31件で見出し不変、対象テストは緑。ただしmodify/test_integration4はasm-call 1件FAIL（33/34）で、回帰全体が緑とは主張しない。
- 原本3ファイルSHA-256不変。GA・凍結宣言はしない。凍結ゲートは閉じていない。

## 第14段階（2026-12-17）次近接6件の判定

- C01・C03・C06・C08・E02・E10をG1-G7で判定し、C03・C06・C08・E02を「閉」へ繰り上げ。C01は曲線弦近似の反例で、E10はTH074解析到達範囲で参照範囲のまま。
- P0 閉44／参照範囲16／FAIL残1、全体 閉51／参照22／FAIL11／次版送り12。acceptance見出し不変。凍結ゲートは閉じていない。

## 第15段階（2026-12-17）E10 TH074解析到達範囲

- TH074必須静的解析範囲を仕様§3.5.1へ一意化（PPEM区間・別名変数・bool述語・解析可能な関数呼出・val定数伝播。範囲外は静的確定とみなさず、範囲外解析のみでの診断も禁止）。
- fullpathへ別名／述語／関数要約・呼出先cast解析／val伝播を実装。新規test_e10_th074 4/4（58件＋Modify入口、範囲外ケースの非診断含む）、回帰test_promotion_e10_c08 29/29、acceptance PASS 24／参照7／FAIL 0で見出し不変。
- E10を「閉」へ繰り上げ。P0 閉45／参照範囲15／FAIL残1、全体 閉52／参照21／FAIL11／次版送り12（96行・ID重複なしを機械照合）。
- 原本3ファイルSHA-256不変。GA・凍結宣言はしない。凍結ゲートは閉じていない。

## 第16段階（2026-12-17）C01曲線材料判定の反例解消

- 仕様§3.6.1へ区間分解（implied on-curve結合点・全off-curve区間）・割線方向判定・構成頂点和集合・平均座標・射影極値・同一区間対形成禁止・真の二次曲線nonzero winding材料同一性（被覆率1/2以上、弦多角形近似禁止）を確定し、stage4/geo両抽出器へ実装。
- オラクルtest_c01_curve_blocker 10/10（従来3/6・終了コード1）。非対称極値・implied on-curve構成頂点欠落を解消し、空洞対捏造はTH067（サブバー同順位）で停止。被覆率1/2境界・割線しきい値境界・転置・全off-curveも確認。
- 実フォント分母1128件: 解決805（従来802）／TH067 73／TH004 250。抽出器統一186件不一致0。acceptance PASS 24／参照7／FAIL 0で見出し不変、本件ケースは算入しない。
- C01を「閉」へ繰り上げ。P0 閉46／参照範囲14／FAIL残1、全体 閉53／参照20／FAIL11／次版送り12。
- 原本3ファイルSHA-256不変。GA・凍結宣言はしない。凍結ゲートは閉じていない。自己交差曲線の数値厳密性等はC02残件として明示。

## 第22段階（2026-12-18）A05/E06 境界保証

- 正規算定値を規範的上限化（適合実装は実生成を正規値以下にし、診断は正規算定のみ、上限超えは実装不適合でプログラム診断にしない）。サイズ上限へスロット/FID幅調整式を追加し、funcStorageを実スロット数へ保守化した。
- 新規test_a05_e06_boundary 100/100、関連回帰すべて終了コード0、acceptance PASS 31／参照0／FAIL 0で不変。
- A05・E06を「閉」へ繰り上げ。P0 閉55／参照範囲5／FAIL残1、全体 閉62／参照11／FAIL11／次版送り12。凍結ゲートは閉じていない。GA・凍結宣言はしない。

## 第23段階（2026-12-18）E03 動的WS/RS生成時ガード

- 未知WS/RSを生成時ガードで安全側に定義（許可区間=G+文脈所有非スクラッチ、禁止着地no-op、範囲外RSは0、peak+5/+3一意算入、迂回命令TH115/TH073・TH116優先）。仕様§5.5.1等へ反映、fullpath/Modify両経路へ実装。
- 新規test_e03_guard 77/77、旧残FAILはPASS化（test_d03_e03_shadow 80件残FAIL0）、関連回帰すべて終了コード0、acceptance PASS 31／参照0／FAIL 0で不変。
- E03を「閉」へ繰り上げ。P0 閉56／参照範囲4／FAIL残1、全体 閉63／参照10／FAIL11／次版送り12。参照残はA01・D03・I06・I07。凍結ゲートは閉じていない。GA・凍結宣言はしない。
- 原本3ファイルSHA-256不変。詳細は `~/workspace/projects/truesharp/rc64-revision/reports/e03-guard.md`。

## 第24段階（2026-12-18）D03/I06/I07・A01 GPOS/盲検

- D03はqemu証拠の十分性を判別ケースで判定し（ネイティブi386未確認は明記、実機追認K08）、I06/I07とともに「閉」。P0 閉59／参照範囲1（A01）／FAIL残1。
- A01はGPOS配置自由の許容範囲を列挙規範化し、仕様のみ盲検実装との比較で実バグ2件を修正。ただし盲検範囲が部分集合のため参照範囲のまま。

## 第25段階（2026-12-18）A01 U01–U15確定・盲検拡大

- 仕様未確定U01–U15を仕様ドラフトへ確定反映（輪郭入力スキーマ、曲線材料有限手続き、和集合・同点規則、scratch閉形式・ヘルパ参照表、深度根、TH019位置、シャドウ、字句分類、複合判定時期、tape/var同一性、輪郭欠落診断）。
- 盲検を全91診断・曲線抽出・生成意味論予測へ拡大（自己テスト108件・91/91発火）。単一入口比較は診断87件一致・不一致0（Modify専用4件は別入口回帰で裏付け）、抽出・predict 40/40一致。不一致25件は仕様裁定で修正。
- A01を「閉」へ繰り上げ。P0 閉60／参照範囲0／FAIL残1（J04凍結判断自体）、全体 閉67／参照6／FAIL11／次版送り12。acceptance PASS 31／参照0／FAIL 0で不変・算入なし。原本3ファイルSHA-256不変。
- GA・凍結宣言はしない。詳細は `~/workspace/projects/truesharp/rc64-revision/reports/a01-close.md`。

## 第26段階（2026-12-18）残FAIL11件

- J04（凍結判断）を除く10件を実施。D05・D06・E11・J02を「閉」へ繰り上げ、E15・E16・F05・G06・I09・J01は残件を狭めてFAIL据え置き。
- 発見・修正: ゼロ除算ガードの呼出側配置（ヘルパ内へ移設、正規値同期）、定数tape添字TH025漏れ、tz常時全段生成、prep/top可視性逆転、変数呼出TH065位置依存、点/輪郭/軸ごとDoF素通り。
- 新規test_fail11_group1 132/132・group2 106/106・group3 66/66（残FAILは分母外明示）。acceptance PASS 31／参照0／FAIL 0で不変・算入なし。既存回帰の陳腐化（TH028優先、C03とDoF分離、TH058等）も仕様根拠で是正し126/126・130/130・39/39。
- 全体 閉71／参照6／FAIL7（E15・E16・F05・G06・I09・J01・J04）／次版送り12。P0は閉60／参照0／FAIL1で不変。原本3ファイルSHA-256不変。
- GA・凍結宣言はしない。詳細は `~/workspace/projects/truesharp/rc64-revision/reports/fail11-next.md`。

## 第27段階（2026-12-18）

- E15・E16・F05を「閉」へ繰り上げ。E15はModify大tapeのtz階層化・同名tape非共有割当・unsafeクランプ省略・tz会計（31/31）、E16はasm識別子スコープ・大文字未宣言名の位置分類・文法サブセット外名前解決（132/132）、F05はgeo_usedゲート撤廃・輪郭数0 raw_pt TH069・InterpolateBetween対象軸解決（56/56）。
- 統合是正でTokens.const添字の幾何解決とModify kerning/metrics/compose名のフォント内解決の実バグも修正。c05_f01 123/123・c06_c03 126/126・d01 130/130・integration4 38/38・group3 66/66、acceptance PASS 31／参照0／FAIL 0で不変・算入なし。
- 全体 閉74／参照6／FAIL4（G06・I09・J01・J04）／次版送り12。P0は閉60／参照0／FAIL1で不変。原本3ファイルSHA-256不変。
- GA・凍結宣言はしない。詳細は `~/workspace/projects/truesharp/rc64-revision/reports/fail7-next.md`。

## 第28段階（2026-12-18）参照範囲6件

- A06・C10・C11・E12・E13・E14（すべてP1）を単一入口compile_source経由の検証へ移し、6件とも「閉」へ繰り上げ。新規148/148・278/278・189/189・残件修正39/39（acceptance算入なし）。
- 実バグ多数を修正（stab例外無言落下、同一操作二重発行、BOM素通り、単項マイナス例外限定、ConstExpr型検査迂回、Modify動的Shift等）。
- 全体 閉80／参照0／FAIL4（G06・I09・J01・J04、凍結依存）／次版送り12。P0は閉60／参照0／FAIL1で不変。acceptance PASS 31／参照0／FAIL 0不変。原本3ファイルSHA-256不変。
- GA・凍結宣言はしない。詳細は `~/workspace/projects/truesharp/rc64-revision/reports/ref6-final.md`。

## 第29段階（2026-12-18）限定凍結

- 凍結判断メモの推奨に基づき、安定性優先の限定凍結（安全中核仕様）を実施。GA宣言ではない。
- 凍結日2026-12-18を仕様・GA・STATUSへ記入（J01）、I09条件不明GA数値14行を主張範囲外・未補填と明記、最終回帰逐次（acceptance PASS 31、fullpath 39/39・50/50・43/43、UNINTEGRATED残3件は成功扱いにしない）、原本ハッシュ不変、凍結版ZIP再作成、ZIPハッシュはZIP外記録（G06）、J04判断実施。
- 全体 閉84／参照0／FAIL0／次版送り12。P0は閉61／参照0／FAIL0。保証外9項目は明記のまま。
- 詳細は `~/workspace/projects/truesharp/rc64-revision/reports/limited-freeze.md`、宣言文面は `TrueSharp-rc64-限定凍結宣言-2026-12-18.md`。
