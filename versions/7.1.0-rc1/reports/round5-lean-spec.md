# TrueSharp 7.1.0-rc1 round5: TH069仕様反映とLean生成表の本体統合

日付: 2026-12-18 (JST)
対象: `spec/truesharp-spec-7.1.0-rc1-draft.md`（TH069反映4箇所＋
変更履歴）、`ga-lean/` 生成表2件の再生成と本体Leanへの統合、
対応テストのスナップショット追随、GA報告のハッシュ・件数追随、
本報告。実装（`modify/modify_proto.py` 等）は変更していない。
`STATUS.md` は編集していない（統合側判断）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
不変を照合した。外部出力なし。GA・完了・凍結の宣言はしない。
FAIL・未完は明記する。期待値の書き換えはしていない
（テストの件数スナップショット更新は下記のとおり仕様編集・
統合への追随であり、FAILの成功扱いではない）。

背景: round5で型注釈（`reports/round5-spec-types.md`）と輪郭数0
グリフTH069（`reports/round5-zero-contour.md`、実装・
modify-profile先行、仕様反映4箇所の提案）が入った。本担当で
TH069提案を仕様へ反映し、生成表を最新仕様へ追随させた上で、
round4-k08 §3で「機械的には統合可能、前提4点」と判定されていた
Lean本体統合の可否を再判定し、実施した。

## 1. TH069仕様反映（提案4箇所＋変更履歴）

実装 `modify/modify_proto.py` の `_check_zero_contour_glyph_instr`
（Replace空列受理、Keep+AppendはGS初期化列42B込みで空列でも
TH069、KeepはTH073、複合例外、範囲外gidはTH071へ委譲）と
`maxSizeOfInstructions` 算定（輪郭数0グリフ不算入）に一致する
よう、`spec/truesharp-spec-7.1.0-rc1-draft.md` へ反映した。
仕様SHA-256は
`435a5e6f1a8321cee8ae73b04557c5a1787e99be8569a729cc7e4e10c65cd065`
→ `c3a2a486a824470f954c71535d0162529adca114669fecb9908bcd1c207c1e22`
（2,420→2,422行。5.7.1.3表へのTH069行追加と変更履歴項目5追加
による）。

1. **5.3節「空白グリフの副作用禁止」段落**へ追記: Modify
   Profile直接Payload経路でも、輪郭数0単純グリフへの実効追加長
   が正の命令列指定は長さによらず `TH069` を送出しなければ
   ならない (MUST)。`TH073` へ潰してはならない (MUST NOT)。
   実効追加長はReplaceでは指定命令列自体（空列は
   `BytecodeLen_g = 0` そのもので受理）、Keep+Appendでは
   5.7.7.3節GS初期化列42バイトを含む長さ（空列でも `TH069`、
   対象指定自体を取り除くよう誘導）。Keepは対象外で対象指定
   競合として `TH073`。複合グリフは直接Payload経路でも対象外
   （`WE_HAVE_INSTRUCTIONS` で保存可、構成要素がすべて空白
   グリフでも同じ）。`TH069` は型検査・静的意味解析フェーズと
   して資源算定（`TH111` 等）・プロファイル検証
   （`TH073`／`TH113`）より先に判定する。
2. **5.7.1.3節診断表**へ `TH069` 行を追加し、直後の文を
   「本プロファイルでは `TH069`、`TH070`、`TH071`、`TH072`、
   `TH073`、`TH113` を使う」へ更新した。
3. **7.1.1節 `TH069` 登録行**の条件へ、直接Payload経路の上記
   条件（Replace空列は除く、Keep+AppendはGS初期化列42バイトを
   含むため空列も含む、Keepの対象指定は `TH073`、複合グリフは
   対象外）を追記した。
4. **5.7.8節 `maxSizeOfInstructions`** へ、輪郭数0グリフの
   命令列は `glyf` へ保存されないため算入してはならない
   (MUST NOT) ことを明記した。
5. **変更履歴7.4** の7.1.0-rc1に項目5として追記した。

### maxSizeOfInstructions の prep算入矛盾（未決定・FAIL）

勝手には決めていない。5.2節は式
`maxSizeOfInstructions = max_g(BytecodeLen_g)` と
「`prep` および `fpgm` のバイトコード長は規格に基づき
`maxSizeOfInstructions` の算定対象外である」とする一方、
5.7.8節（と `modify/modify-profile.md` §8、現行Modify実装）は
「`prep` と全グリフ命令列の最大長」とする。文面だけでは、
5.2節がStandalone Profile側の定義でModify Profileが意図的に
別定義なのか、どちらかが誤りなのか一意に決まらないため、
5.7.8節に「仕様内で矛盾している。現行Modify実装は本項に
従って `prep` を算入するが、どちらを規範とするかは未決定
であり、本ドラフトではこの矛盾を解消していない（FAIL）」と
明記するに留めた。輪郭数0不算入はこの矛盾とは独立に確定
として書いた。解消には仕様判断（規格上の定義確認と、
既存フォント保持時の扱いの決定）が要る。

## 2. 生成表の再生成（最新仕様への追随）

`ga-lean/extract_normative71.py` と
`ga-lean/extract_semantic71.py` を再実行した（型注釈反映後の
生成表が起点）。

- NormativeLaw71: 節115（不変）、相互参照460→463
  （5.7.7.3節・5.3節・5.2節参照の追加）、MUST出現410→413
  （must 284→285、mustNot 125→127、may 1）、優先順位56
  （不変）、変更履歴開始行2,172→2,173。生成物SHA-256
  `dcd04eeb78ed4efb66493a528e5b2f0365d750c2137d4cf9bf62d271726b3f2d`
  （1,326行）。
- NormativeSemantic71: 条項489→492（must 322→323、
  mustNot 152→154、may 8・should 6・shouldNot 1は不変）、
  marker kind en 232／ja-only 72／bilingual 185→188、
  明示条件156→157、診断コード共起124→126、明示行為者73
  （不変）。生成物SHA-256
  `2ffe923cc5a678ef650587be2ed6fbbfcada7b9af8d19607270cfd887bc25741`
  （658行）。
- **義務矛盾候補は従来10コード
  `[4, 25, 67, 68, 74, 111, 112, 113, 116, 203]` のままで
  新規候補は増えなかった。** 新規TH069義務条項はthEmitに
  69を持ち、禁止側の「`TH073` へ潰してはならない」は
  thMentionに73のみを持つため候補にならない。よって再裁定は
  不要で、未裁定の新規候補はない。ただし矛盾の不在は証明
  していない（round4から継続）。
- 両生成器 `--check` PASS。

## 3. Lean本体統合: 再判定と実施

**判定: 統合可能であり、実施した。** round4-k08 §3の前提4点を
次のとおり満たした。

- (a) 本体ヘッダの開示・宣言数更新:
  `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean` 冒頭を
  更新し、round5統合（生成表の数値・候補10コード）、
  宣言スナップショット277/475/54/42/1＝849
  （theorem/def/inductive/structure/abbrev、行頭近似）、
  「still NOT a full re-extraction」「not a one-to-one」の
  範囲開示を明記した。
- (b) 旧 `NormativeLaw` は歴史表として残置: 削除・差し替えは
  せず（マスター監査定理 `normative_law_master_audit` /
  `prose_deontic_no_contradiction` の参照を壊さない）、
  ヘッダと同namespace直前のバナー
  （`NormativeLaw.lean (HISTORICAL TABLE)`）で、目録としては
  `NormativeLaw71` に置き換わり現行条項表として読んでは
  ならない旨を明記した。
- (c) 生成表は手編集禁止・生成器再実行運用: 生成表2件を
  本体末尾の `BEGIN/END GENERATED: normative71|semantic71`
  マーカー区間へ逐語埋め込んだ。運用はヘッダと新規
  `ga-lean/sync_generated_into_main.py` のdocstringに明記した:
  仕様編集時は (1) `extract_normative71.py`、
  (2) `extract_semantic71.py`（新規候補が出れば再裁定）、
  (3) `sync_generated_into_main.py` で埋め込み区間を丸ごと
  差し替え、(4) 本体再コンパイルと宣言数・ハッシュ追随。
  同スクリプトは `--check`（埋め込み区間＝生成物の逐語一致
  検査）付きで、再実行しても無変更であること（冪等）を
  確認した（複製上で生成物へ改変を加えると `--check` が
  FAILし、同期後にPASSへ戻ることも確認した）。新規テストも
  区間逐語一致を検査するので、生成表だけ再生成して本体へ
  未反映の状態はテストFAILになる。
- (d) 意味論層の開示: ヘッダに「candidate generation + human
  adjudication, NOT a proof of absence of contradiction」と
  候補10コードの裁定済みである旨を移した。

統合後の本体は12,014行・827,304バイト、SHA-256
`257c775752257add0a7e27ceeefcb6c2d7b3dd8017ddefe743dfa13bc2a56a31`。
名前空間 `TrueSharp.NormativeLaw71` /
`TrueSharp.NormativeSemantic71` は既存と衝突しなかった
（round4の連結試行と同じ配置を本体へ正式化した形）。

### コンパイル結果

LeanバイナリはPATHに無く、過去ラウンドの所在
`~/workspace/projects/truesharp/audit-rc64-pre6/repro/lean/`
配下のものを使った。

- Lean 4.22.0（`lean-4.22.0-linux/bin/lean`）: 統合後の本体
  全体をコンパイルし、**警告なし・終了コード0**（実時間
  2分7.8秒）。
- Lean 4.15.0（`toolchain-4.15.0/lean-4.15.0-linux/bin/lean`）:
  統合後の本体全体をコンパイルし、**警告なし・終了コード0**
  （実時間5分42.9秒）。本体ヘッダの「Lean 4.15.0 and 4.22.0」
  の記述は統合後の実体でも裏付けがある。

`sorry`/`axiom` の行頭出現はテストでも不在を確認した。
コンパイル成功は表・モデルの内部整合性確認であり、仕様全体の
形式化・証明ではない。

## 4. テスト（逐次実行）

件数スナップショット追随（いずれも理由コメント付き）:
`ga-lean/test_k08_round3_lean.py`（相互参照463・条項413・
modality 285/127、本体開示チェックを統合後の文面へ）、
`ga-lean/test_k08_round4_semantic.py`（条項492・modality
323/154・marker kind・行為者分母）、
`kit/patched/test_k08_ga_lean.py`（宣言数816→849、GA開示
チェックを「旧 `NormativeLaw` は歴史表として残置」へ）。
GA報告（`ga-lean/GA-readiness-report-7.1.0-rc1-draft.md`）は
冒頭の仕様・本体Lean・生成表2件のハッシュと件数を追随させ、
§3-4と対応表Lean行へround5更新を加え、§5にround5追記節を
追加した（同報告自身の「仕様を編集したら本ハッシュと本報告を
更新すること」に従った。kitテストがこの整合を検査する）。

新規 `ga-lean/test_k08_round5_lean_spec.py`（20件）:
仕様4箇所＋変更履歴の文面、prep矛盾の未決定FAIL明記、
生成表の仕様ハッシュ、埋め込み区間の逐語一致と
`sync_generated_into_main.py --check`、ヘッダ開示4点、
宣言スナップショット、候補集合不変を検査する。

実行結果（分母明記）:

- `ga-lean/extract_normative71.py --check` /
  `extract_semantic71.py --check` /
  `sync_generated_into_main.py --check`: すべてPASS。
- `ga-lean/test_k08_round5_lean_spec.py`: **20/20 PASS**。
- `ga-lean/test_k08_round3_lean.py`: **16/16 PASS**。
- `ga-lean/test_k08_round4_semantic.py`: **16/16 PASS**
  （候補集合＝裁定済み集合、旧引用170/204不変）。
- `ga-lean/test_k08_round2_lean.py`: **17/17 PASS**。
- `kit/patched/test_k08_ga_lean.py`: **39/39 PASS**
  （GA報告記録ハッシュが現行仕様・本体Leanと一致、宣言数849）。
- 参考（仕様反映先の実装側）:
  `modify/test_round5_zero_contour.py`: **25/25 PASS**。

## 5. 変更ファイル

- `spec/truesharp-spec-7.1.0-rc1-draft.md`（§1の5点）
- `ga-lean/truesharp-7.1.0-rc1-normative71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-semantic71-draft.lean`（再生成）
- `ga-lean/truesharp-7.1.0-rc1-lean4-all-draft.lean`
  （ヘッダ更新、歴史表バナー、生成表2件の逐語統合）
- `ga-lean/sync_generated_into_main.py`（新規、同期＋`--check`）
- `ga-lean/test_k08_round5_lean_spec.py`（新規、20/20 PASS）
- `ga-lean/test_k08_round2_lean.py`（docstringの旧記述更新）/
  `ga-lean/test_k08_round3_lean.py` /
  `ga-lean/test_k08_round4_semantic.py` /
  `kit/patched/test_k08_ga_lean.py`（スナップショット追随）
- `ga-lean/GA-readiness-report-7.1.0-rc1-draft.md`
  （ハッシュ・件数・round5追記）
- `reports/round5-lean-spec.md`（本報告）

## 残FAIL・未完

- **`maxSizeOfInstructions` のprep算入矛盾（5.2節 vs 5.7.8節）
  は未決定のままFAIL。** 仕様5.7.8節と変更履歴に明記した。
  現行Modify実装は5.7.8節側（prep算入）に従うため、無変更に
  近いModifyでも出力maxSizeがprep長まで膨らみ得る
  （`reports/round5-zero-contour.md` の実測どおり）。
  期待値は書き換えていない。
- 義務矛盾の不在は未証明。意味論分割は明示マーカー語彙による
  下限で、subject／condKey分類・条件重なり判定・行為単位の
  作用範囲・閾値言及・用語DAG・代表点形式化は未完。
  生成表の本体統合はこの限界を解消しない。
- 旧 `NormativeLaw`（rc63基盤204条項）は歴史表として本体に
  残る。マスター監査定理は旧表の内部整合性のみを検査し、
  現行仕様の条項数・矛盾不在を示さない。
- 輪郭数0まわりの残件は `reports/round5-zero-contour.md` の
  とおり継続: 入力フォント側で輪郭数0グリフに埋まった命令
  バイト列の保持不可、コンポーネント0個複合の未検証、
  Keep+Append全グリフ空列エントリ呼び出し側の移行確認未実施。
- `STATUS.md` への追随（生成表本体未統合・TH069仕様反映未実施
  等の旧記述の更新）は統合側に残す。
- GA・完了・凍結の宣言はしない。
