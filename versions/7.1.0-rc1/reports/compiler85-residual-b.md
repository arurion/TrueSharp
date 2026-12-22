# コンパイラ第八十三弾（compiler85）系統B 報告（2026-12-23）

残FAIL修正。候補は compiler84 統合報告の残FAIL
「空・複合グリフの展開後点数」。点参照証明そのものは
安全側であった（空グリフの asm/compute は `TH069`、
複合グリフの asm 点参照は展開後点数が確定しないため
`TH025`、輪郭参照は `TH108` で止まる過剰拒否）が、
点数上限・maxp 計上側に安全側でない既存受理があり、
既存診断 `TH063` で是正した。GA・凍結・完了宣言では
ない。UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL
表示を維持）。`modify/modify_proto.py`（系統A）・仕様
本文・`STATUS.md`・`ga-lean/`・統合報告・ZIP・push には
触れていない（仕様変更履歴85は統合担当に残す。境界は
下記「変更履歴85に載せるべき境界」）。serif系TH067
緩和はユーザー裁定が必要なため触れていない。受け入れ
31件は触れていないため報告しない（分母分離）。

## 発見（是正前の実測）

- 点参照証明: Standalone/Modify とも、空グリフへの
  asm/compute は `TH069`、複合グリフ（実輪郭あり、
  Modify の一致 compose 含む）への asm 点参照は点0でも
  `TH025`、輪郭0でも `TH108` で止まっていた。fn 経由
  でも同様。展開後点数が実際に有効な参照も止まる
  安全側過剰拒否であり、安全側でない受理ではなかった。
- 上限・計上: 輪郭・点数系 maxp 6欄（`maxPoints` /
  `maxContours` / `maxCompositePoints` /
  `maxCompositeContours` / `maxComponentElements` /
  `maxComponentDepth`）は uint16 欄で、仕様5.2節は実態が
  65,535 を超える形（例: 30,000点グリフ3個の合成で
  展開後90,000点）を `TH063: BinaryFieldOverflow` と
  定めるが、次が全て診断なく受理されていた。
  - Standalone: 30,000点×3 compose（展開後90,000点）、
    入れ子複合（展開後120,000点）、展開後90,000輪郭、
    65,536輪郭の単純グリフ。65,536点の単純グリフは
    合成失敗の `TH111` だった。合成 maxp は実態を
    覆っておらず、複合系欄は0のままだった。
  - Modify: 展開後90,000点・90,000輪郭の複合グリフ、
    65,536点の単純グリフ、65,536要素の複合グリフを
    持つ入力が `modify_source` / `generate_payload` /
    `program_from_source` で受理され、適用段の実態修復
    （compiler56）が 65,535 で頭打ちにした maxp で
    出力されていた（compiler56 の残FAILとして記録
    されていた超過分そのもの）。

## 是正内容

- 展開後点数・輪郭数・要素数・深さを、65,536で飽和
  させるメモ化 DAG 計数（菱形複合でも指数展開しない、
  仕様5.2節の計算量規範どおり）で数え、65,535 を
  超えたら既存コード `TH063`（新規診断なし）で止める。
  - `kit/patched/fullpath.py` `_maxp_outline_overflow`
    （resource 段）: 宣言グリフの単純点数・輪郭数と
    compose グラフの平坦化合計・要素数・深さ。空は
    0点0輪郭、自動 `.notdef` は8点2輪郭。欠落輪郭・
    Modify 入力で直接輪郭に写らないグリフ等、証明
    できない成分はその平坦化だけ数えず推測しない
    （Modify 実態は生成系が数える）。循環は既存
    `TH026`、欠落コンポーネントは既存 `TH028` のまま。
  - `modify/generate.py` `_check_outline_maxp_overflow`:
    入力フォントの実態を適用段の実態修復と同一定義
    （生 `glyf` ヘッダ・endPts・コンポーネント列のみ、
    座標は展開しない。展開済みは endPts/coordinates・
    components）で数え、`generate_payload` 入口で止める。
  - `modify/source.py` `program_from_source` でも同一
    判定を前倒しし、ソース変換単体でも頭打ち出力へ
    進ませない。
- 旧テスト期待の破れは無かった（下記テスト節）。
  65,536点単純グリフの Standalone 診断は合成失敗
  `TH111` から仕様どおりの `TH063` へ変わる（緩和では
  ない）。

## 変更履歴85に載せるべき境界

- 輪郭・点数系 maxp 6欄（`maxPoints` / `maxContours` /
  `maxCompositePoints` / `maxCompositeContours` /
  `maxComponentElements` / `maxComponentDepth`）の実態が
  65,535 を超える形は、Standalone 宣言グリフ・compose
  展開後合計と Modify 入力フォント実態の双方で既存
  コード `TH063`（新規診断なし）とする。計数は飽和
  加算のメモ化 DAG 計数で、空グリフは0点0輪郭、
  ちょうど65,535点/輪郭・65,535要素は受理し宣言修復で
  正確に計上する。正常入力の生成バイトは不変である。
  直接 Payload 経路（`open_input` / `make_plan` /
  `apply_modify` / `plan_bases`）は `modify_proto.py`
  側の範囲で本判定を通らず頭打ち maxp のまま受理される
  こと、循環・欠落・切断・var 複合の平坦化は証明
  できないため数えないこと、複合グリフの asm 点参照を
  展開後点数で証明して通す形は未実施で `TH025` のまま
  であることは残FAILとして維持する。

## 生成バイト

- 変化は、実態が65,535を超える従来の「診断なく受理
  （頭打ち・未計上 maxp で出力）」から `TH063` 拒否への
  変更のみである。
- 正常入力はバイト不変である。是正前後で実測
  ハッシュ一致: Standalone Alignのみ
  `9d2643200f39f2b7`、展開後65,535点複合
  `5332f9b7a5a6fba1`、空コンポーネント複合
  `f0b26e9076889caf`、Modify DejaVuSans Align
  `a44655de8212ebc8`。新規テストで固定した。

## テスト

- 新規 `modify/test_compiler85_k05b.py` 34/34 PASS
  （分母は本スイート34件のみ）。Standalone 超過6件
  （展開後90,000点・65,538点・入れ子120,000点・
  90,000輪郭・単純65,536点・65,536輪郭）、境界内・
  空・正常形5件（展開後65,535点ハッシュ、単純
  65,535点と maxp 実測、空コンポーネント複合
  ハッシュ、空のみ、Alignハッシュ）、既存診断境界
  5件（循環 `TH026`・欠落 `TH028`・複合点 `TH025`・
  複合輪郭 `TH108`・空点 `TH069`）、Modify 超過5形
  ×3入口 `TH063`＋直接 Payload 残FAIL境界5件、
  境界内・空・循環5形の全入口受理、宣言0から
  65,535への正確な修復1件、実フォント正常入力
  ハッシュ1件を含む。
- 関連回帰は下記のとおり（分母は各スイート単独、
  合算しない）。

- 関連回帰24スイートを実行し全て exit 0（旧期待の
  破れなし）: `modify/test_compiler*_k05b.py` 13件
  （73b〜85b）、compiler56_k05、compiler84_k05a、
  compiler85_k05a、test_modify、integration〜
  integration5、k05_modify_api、round5_zero_contour。
  追加9スイートも全て exit 0: test_compiler4（35/35）、
  test_compiler5_refs（25/25）、test_compiler60_beta
  （43/43）、test_compiler61_license（23/23）、
  test_cli（60/60）、modify/test_storage_plan（39/39）、
  compiler40_k05（67/67）、compiler41_k05（53/53）、
  compiler48_k05（19/19）。

## 変更ファイル

- `kit/patched/fullpath.py`
- `modify/generate.py`
- `modify/source.py`（`program_from_source` へ同一判定を
  前倒しする小変更のみ）
- `modify/test_compiler85_k05b.py`（新規）
- `reports/compiler85-residual-b.md`（本報告）

## 残FAIL

- 直接 Payload 経路（`open_input` / `make_plan` /
  `apply_modify` / `plan_bases`）では展開後90,000点等が
  頭打ち maxp で受理されたままである。`modify_proto.py`
  側で同じ飽和計数を `TH063` にするのが正しい是正で、
  本系統の編集範囲では閉じられなかった。新規テストでは
  残FAIL境界として現状を固定しており、是正時に要更新
  である。
- 循環・欠落コンポーネント・切断形・var 複合
  （輪郭数-2以下）の平坦化は証明できないため数えない
  （直接のコンポーネント個数だけは数える）。循環複合を
  持つ入力は生成系でも受理されたままである。
- 複合グリフの asm 点・輪郭参照を展開後点数・輪郭数で
  証明して通す形は未実施で、実際に有効な参照も
  `TH025` / `TH108` になる（安全側過剰拒否）。生成側
  （Standalone 合成・Modify 生成）も複合グリフ命令列を
  実態どおりには出さないため、証明だけ先に緩める
  ことはしていない。
- 深さ65,535超は、Modify ではグリフ数上限の内側で
  到達できず、Standalone では宣言グリフ数自体の上限
  超過と重なるため、単独の実測はしていない（計数
  ロジックは他欄と同一の飽和判定に含まれる）。
- 保持命令列側の輪郭番号・twilight頭打ち・保持側
  ゾーン番号、呼出箇所深度集合の証明、区間証明
  できない形の過剰拒否、必須テーブル内容の構造不正
  全般、注釈なし素通り、型証明不能 WS[]、tz_*最終値、
  保持上限超過、stackpeak の推定範囲等、compiler84
  残FAILのうち本弾で触れていないもの全般。
- UNINTEGRATED 3件は FAIL 維持。GA・凍結・完了宣言
  なし。rc64 凍結版は不変。

## 疑い直す条件

- `modify_proto.py` 側で直接 Payload 経路へ同じ飽和
  計数・`TH063` を入れる判断が出た場合（現行は生成系
  入口のみ。新規テストの残FAIL境界5件を更新する）。
- 複合グリフ命令列の生成（Standalone 合成・Modify
  生成）を実態どおりにし、展開後点数・輪郭数で asm
  点・輪郭参照を証明して通す判断が出た場合（現行は
  `TH025` / `TH108` の安全側過剰拒否）。
- 循環・欠落コンポーネント等の平坦化不能形を
  `TH070` 等で止める判断が出た場合（現行は数えず
  受理し、要素数だけ数える）。
- 動的添字へ生成時ガード（クランプ）を挿入する境界
  へ変える判断が出た場合（現行は診断する）。
