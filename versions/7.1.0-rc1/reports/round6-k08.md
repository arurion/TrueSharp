# TrueSharp 7.1.0-rc1 round6 K08: subject/条件分類とコード無し義務矛盾候補

日付: 2026-12-19 (JST)
対象: `ga-lean/extract_semantic71.py` の機械化拡張、生成表再生成・
本体sync、候補裁定、本報告。仕様本文は編集していない
（他系統が並行編集中のため、生成表は統合時に再生成・再裁定・
再syncする前提。下記数値は round6 再生成時点のスナップショット）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
不変を照合した。GA・完了・凍結の宣言はしない。外部出力なし。
**矛盾の不在を証明したとは主張しない。** FAIL・未裁定は明記する。

背景: round5 残FAILのうち、意味論条項の subject 分類・条件重なり・
コード無し義務同士の矛盾検査が未実施だった（`reports/round5.md`、
`reports/round5-lean-spec.md`）。本弾は機械化可能な範囲を生成器へ
追加し、生成された候補を裁定した。

## 1. 生成器へ追加した機械化範囲

`ga-lean/extract_semantic71.py`（生成物は手編集禁止、`--check`付き）:

- **subject分類**: 明示キーワード語彙14件（優先順位付き、
  `SUBJECTS`）をセグメント全体へ適用し、`subjectMask`（全ヒット）と
  `primarySubject`（優先順位最初のヒット+1、0=未分類）を条項へ付与。
  結果は分類済み415/492、複数ヒット300、未分類77。複数ヒットが
  多いため primary は優先順位規約であって意味論的主題の証明では
  ない。未分類には字句・抽出数値・原子性等の条項が残る。
- **条件重なり**: 明示条件マーカー（場合/とき/ならば/限り/
  においては）までの条件スパンを切り出し、ファセット語彙18件で
  `condMask`、スパン内数値リテラルを `condNums` として付与。
  結果はファセット分類済み89/492、条件スパン数値あり80。
  明示条件157件のうち68件はファセット不明であり、
  Standalone/Replace/Keep+Append/Keep ファセットは条件スパン内
  ヒット0件（プロファイル条件は通常「場合」形式で書かれない）。
  ファセットの互いに素性は候補の剪定には使っていない
  （条件が互いに素である証明にならないため）。ペアは
  条件重なりクラス（両無条件/片方無条件/共有または不明/
  既知ファセット互いに素）で分類するだけである。
- **コード無し義務矛盾候補**: 診断コードを emit/mention ともに
  持たない must/mustNot 条項（言及・歴史を除く349件、must 224・
  mustNot 125）のうち、特異オブジェクトトークン（バッククォート
  識別子・数値を正規化し、コード無し条項内文書頻度2〜5のもの
  112件）を共有するペアを候補とする。subject/条件マスクは
  裁定用の分類であり剪定には使わないため、語彙の取りこぼしで
  特異トークンペアが隠れることはない。汎用トークン
  （文書頻度6超、tape/fpgm/prep/asm/unsafe/stab/SHPIX/compute/
  when/.notdef/PUSH/EdgeRef/[PreserveNativeOutlines]/cmap/
  glyf/MayLeakAsm）のみを共有するペア225件は**未裁定残件**として
  数え、黙って落としていない。トークンを一切持たないコード無し
  条項189件、特異トークンを持たない条項238件も候補生成の外である。

Lean側は `SClause` へ5フィールド追加、`subjectNames`/
`condFacetNames`/`specificTokenNames` 辞書、
`subject_classified_count`/`cond_facet_classified_count` 定理、
`codelessEligible`/`codelessConflictPair`/`codelessCandidatePairs`
（事前フィルタ済みリストから計算。全体表を must ごとに走査する
形は heartbeat 超過で落ちたため組み替えた）、
`codelessCandidatePairs_eq`、`condOverlapClass`、
合成ペアによる非空虚性定理を追加した。

## 2. 候補裁定

コード無し候補は**65ペア**（mustNot条項19件に集約）。
条件重なりクラスは [両無条件35, 片方無条件21, 共有/不明8,
既知ファセット互いに素1]、subjectマスク重なり49/65、
同一行6/65。全件を原文で裁定し、**確定矛盾0件**だった。
裁定表は `ga-lean/test_k08_round6_k08.py` に埋め込み、新規ペアが
出ればテストがFAILして再裁定を強制する。内訳の型:

- 同一セグメント相補: UPEM=2048義務と黙った換算禁止、
  onCurve必須と省略を真とみなす禁止、b=0でSLOOP/SHP出力禁止と
  b≧1バッチ分割義務、SHPIXインラインプッシュ禁止と事前格納義務、
  minimum_distanceビット残置禁止とフラグゼロ化義務。
- プロファイル/範囲分離: Standalone固定値のModify自動適用禁止、
  保持GPOS/GSUB変更禁止（明示kerning挿入は例外明記）、
  複合グリフ内直接幾何/when/stab禁止と単純グリフ側定義、
  Phantom PointsのModify抽出除外、U+FFFF→GID≧1格納禁止と
  終端センチネル（GID 0）付加義務。
- 行為相違（オブジェクトトークン共有のみ）: 中間セレクタ構造の
  単独評価禁止、tape第一級値禁止、別名宣言のペア全体同点判定
  禁止、.Outer.AlignToGrid省略禁止、範囲外raw_pt救済禁止、
  名前解決省略禁止、stab確保量重ね禁止、メタデータ上書き禁止。

なお条項422/423は同一文の重複行である（全角括弧 `（MUST NOT）`
が日英併記マージ条件の半角 `(` に当たらない既存規約の帰結。
本弾では条項分割規約を変えていない）。

既知の `maxSizeOfInstructions` prep算入矛盾（5.2節 vs 5.7.8節、
未決定FAIL）は本候補生成では捕捉されなかった（共有トークン
`prep` が汎用側で未裁定残件に入る）。これは本検査の限界の
実例であり、矛盾不在の証拠にはならない。

## 3. 生成表再生成・本体sync・Lean確認

仕様は他系統が並行編集中であり、本弾の作業中にも仕様SHA-256が
`c3a2a486…`（round5時点）から `7d157fcd…` へ動いた
（条項数492・診断コード候補10件・コード無し候補65ペアは不変、
汎用のみ残件は231→225）。**生成表は統合時に再生成・再裁定・
再syncする前提**であり、以下は仕様SHA-256
`7d157fcd8ddd3edea9f8471c120042207708eb8af5b9c29a3524a4c7fafc59f0`
時点の再生成スナップショットである。

- NormativeLaw71: 節115・相互参照463・MUST出現413・優先順位56
  （不変）、SHA-256
  `fe4a5f27983eb1433cfb650f4a53908aa771f484b10599783bc776157d85e19c`。
- NormativeSemantic71: 条項492、診断コード候補は従来10コード
  `[4, 25, 67, 68, 74, 111, 112, 113, 116, 203]` のまま新規なし。
  subject分類415・条件ファセット89・コード無し候補65ペア・
  汎用のみ残件225。791行、SHA-256
  `ddba733cbe9be954b297bf37c5c6b2d70ad786b13629aacfd28647d8448c2e09`。
- 本体へ `sync_generated_into_main.py` でsyncし、ヘッダへ
  round6開示（分類数・候補65・未裁定残件225・統合時再生成前提・
  矛盾不在証明でない旨）と宣言数スナップショット
  281/484/54/42/1=862（theorem+4/def+9）を反映した。
  本体12,162行、SHA-256
  `09a0dc659da19598c0de1d9ebc4093bdd00208a4bbb1995c4c4f0525e1437a77`。
- Lean確認: 本体全体をLean 4.22.0（実時間10分46.9秒、並行負荷下）と
  Lean 4.15.0（実時間12分39.1秒、並行負荷下）でコンパイルし、
  いずれも**警告なし・終了コード0**。意味論生成表単体も
  Lean 4.22.0で警告なし・終了コード0を確認した
  （初回は候補ペアdecideがheartbeat超過で失敗し、事前
  フィルタ形へ組み替えて解消した）。コンパイル成功は表・
  モデルの内部整合性確認であり、仕様全体の形式化・証明ではない。
- GA報告（`ga-lean/GA-readiness-report-7.1.0-rc1-draft.md`）の
  仕様・本体・生成表ハッシュと意味論条項行を追随させ、
  §5へround6追記を追加した。

## 4. テスト（逐次実行）

- 新規 `ga-lean/test_k08_round6_k08.py`: **18/18 PASS**
  （分類スナップショット、Lean行の新フィールド逐語照合、
  候補ペア集合=裁定済み集合、条件クラス、合成注入、
  生成器/sync `--check`）。
- `ga-lean/test_k08_round4_semantic.py`: **16/16 PASS**
  （行パーサを新フィールドへ追随。旧フィールド比較は不変）。
- `ga-lean/test_k08_round5_lean_spec.py`: **20/20 PASS**
  （宣言数スナップショット862へ理由コメント付き追随）。
- `ga-lean/test_k08_round3_lean.py`: **16/16 PASS**。
- `ga-lean/test_k08_round2_lean.py`: **17/17 PASS**。
- `kit/patched/test_k08_ga_lean.py`: **39/39 PASS**
  （宣言数862、ヘッダ窓を4000字へ拡大）。
- 生成器2件・syncの `--check`: すべてPASS（上記仕様ハッシュ時点）。

## 5. 変更ファイル

- `ga-lean/extract_semantic71.py`（subject/条件/コード無し候補）
- `ga-lean/truesharp-7.1.0-rc1-semantic71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-normative71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`
  （ヘッダ開示・宣言数、生成区間sync）
- `ga-lean/test_k08_round6_k08.py`（新規、18/18 PASS）
- `ga-lean/test_k08_round4_semantic.py` /
  `ga-lean/test_k08_round5_lean_spec.py` /
  `kit/patched/test_k08_ga_lean.py`（スナップショット追随）
- `ga-lean/GA-readiness-report-7.1.0-rc1-draft.md`
  （ハッシュ・round6追記）
- `reports/round6-k08.md`（本報告）

仕様本文・`STATUS.md` は編集していない（統合側判断）。

## 残FAIL・未完

- **義務矛盾の不在は未証明。** 本弾の候補生成は特異トークン共有
  ペアのみであり、汎用トークンのみ225ペアは未裁定、トークン無し
  コード無し条項189件・マーカー無し義務・曖昧形は対象外。
  既知のprep算入矛盾も本検査では捕捉されなかった。
- subject分類は表層語彙の下限（複数ヒット300・未分類77）。
  条件ファセットは明示条件157件中68件が不明で、プロファイル
  条件はほぼ捕捉できない。行為単位の作用範囲・条件の意味論的
  重なり判定は未実施。
- 仕様は並行編集中のため、生成表・候補・スナップショットは
  統合時に再生成・再裁定が必要。新規候補が出れば
  round6テストがFAILする設計である。
- 旧 `NormativeLaw` 歴史表残置、未再現2行、ネイティブIA32
  実機未確認、GPOS件数差、部分対応8行の一部、閾値言及・
  用語DAG・代表点形式化・全面形式化は従来どおり未完。
- K08完了・GA・凍結とは主張しない。
