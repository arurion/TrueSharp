# compiler127 系統A（Modify表合成の統合）

UNINTEGRATED 第3件「Modify Profile表合成が fullpath 単一入口へ
統合されていない」を実装で閉じた。従来の残件定義は
`kit/patched/fullpath.py` の旧文面どおりで、(1) 合成コードが
`modify/`（source.py + generate.py + modify_proto.py）にあり
fullpath 本体に無い、(2) 直接 `generate.Program` API が入口を
迂回する、(3) `compile_entry` の結果型がプロファイルで異なる
（Result vs generate.Generated。compiler8 の
`compile_entry_unified` で統一形はあった）の3点だった。
ソース経路自体は round8 で入口から到達でき、直接
`modify_source` とバイト同一であることは既存テストで固定済み
だった（是正前実測: round8 27/27、compiler8 31/31 PASS）。

GA・凍結・完了宣言ではない。仕様変更なし（入口は内部 API で
言語仕様の条項ではないため。MUST を含む行数300に触れていない）、
push・ZIP・統合報告更新・統合回帰なし。serif系TH067の緩和なし。
K08感度・敵対的オブジェクト上書き探索は行っていない。
編集は `kit/patched/fullpath.py`（入口部と UNINTEGRATED 表示）、
旧期待追随2テスト、新規テスト・本報告のみ。

## 実装

- `compile_entry(profile='modify')` が合成入力3種すべてを受ける
  ようにした: `src` テキスト（従来どおり）／
  `program=` 直接 `generate.Program`／
  `payload=` 直接 `modify_proto.Payload`。合成入力はちょうど
  1つで、併記・欠落は `ValueError`（黙って無視しない）。
- program/payload は経路2種を受ける: ファイル経路
  （`input_path`+`output_path`。program は
  `generate.modify_generated`、payload は
  `modify_proto.modify_file` へ委譲）とメモリ内経路
  （`font=TTFont`。program は `generate.generate_payload`、
  payload は `make_plan`+`apply_modify` で呼出側フォントを
  破壊的に変更し保存はしない）。経路の併記・欠落も
  `ValueError`。src 経路は従来どおりファイル経路のみ
  （`font=` 併記は `ValueError`。ソース→Program 変換段
  `program_from_source` は内部段のまま）。
- ヘルパ `compile_modify_program` / `compile_modify_payload`
  を追加し、既存 `compile_modify_source` と対にした。
  `config` は全経路で None／dict／ModifyConfig を受ける
  （従来ソース経路のみだった dict 形を揃えた。直接経路の
  既存呼出は ModifyConfig 必須のまま不変）。
- `compile_entry_unified` も program/payload/font を受け、
  EntryResult へ統一する（raw は Generated／Plan、payload
  経路の warnings は空、メモリ内経路の output_path は None）。
  `compile_entry` 自体はプロファイル固有型を返す従来契約を
  維持した（CLI 等の既存呼出を壊さないため）。
- いずれも modify/ の既存経路への委譲そのもので、検証・生成・
  計画・書出の段は一切変えていない。診断は既存 TH コードの
  まま伝播し、失敗時に出力ファイルは作らない。新規診断
  コードなし。
- `UNINTEGRATED` から第3件を除去し、閉鎖記録コメントへ
  置き換えた。合成コード自体は modify/ モジュールに残るが、
  それはモジュール構造であって未統合の経路ではない、という
  整理である（27k行規模の合成実装を fullpath へ物理統合する
  形は採っていない）。検証時点で一覧は0件だったが、他2件の
  閉鎖は系統B・Cの作業であり、本系統の主張は第3件のみ。

## 検証

- 新規 `modify/test_compiler127_residual_a.py` 33/33 PASS。
  program ファイル／メモリ内、payload ファイル／メモリ内、
  src の各経路で入口と直接呼出の出力バイト・payload・plan・
  warnings 一致、dict config と ModifyConfig の一致、
  ヘルパ一致、unified の EntryResult 形（program/payload/
  font）、診断伝播（不正 op TH073・範囲外 gid TH071・
  出力なし）、引数規律13形、fresh process で standalone が
  modify/ を読まず program 経路で初めて遅延到達すること、
  UNINTEGRATED に表合成項目が無いことを含む。
- 正常入力バイト不変（編集前後で実測一致）:
  Standalone 合成フォント 968B、SHA-256
  `9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`。
  Modify ソース経路（DejaVuSans + H align）752,812B、SHA-256
  `a44655de8212ebc828373a292d1b7892f679649248b79b774a2f53856833b55c`。
  CLI 経由（examples/hello.tsharp、examples/hint-H.tsharp +
  DejaVuSans）も exit 0 で同バイト数・同ハッシュ（hello）。
- 関連回帰4スイート全 exit 0:
  `modify/test_round8_fullpath_modify_entry.py` 27/27、
  `modify/test_compiler8_unintegrated.py` 31/31、
  `modify/test_round4_glyph_instr_splice.py` 31/31
  （32768..65535B splice の固定）、
  `kit/patched/test_unintegrated.py` failures 0。
- 旧期待追随2件は是正対象そのもの:
  round8 と compiler8 の「UNINTEGRATED 3件維持・not merged」
  期待を「表合成項目なし」へ置き換えた（他項目の有無は
  各系統の裁定に属するため見ていない）。期待緩和は他に無い。

## 残る未統合・制限

- 合成実装の物理配置は modify/ のまま（上記のとおり経路の
  未統合ではない）。内部段関数（`program_from_source`、
  `generate_payload`、`make_plan`、`apply_modify` 等）を
  直接呼ぶことは引き続き可能だが、公開 API は CLI と
  ソース言語のみで、これらは内部 API である（README 既述）。
- src テキスト + メモリ内フォントの組合せは入口に無い
  （既存の直接経路にも無く、迂回として残っていた形では
  ない。必要なら program_from_source + program 経路で組める）。
- round4 の glyph instructionLength splice
  （32768..65535B、単純・複合）は固定済みのまま。fontTools
  の TTFont 読戻しがその範囲で信頼できない点は道具側の
  制限として残る（合成の欠落ではない）。
- STATUS.md・README・docs・spec 変更履歴等に残る
  「UNINTEGRATED 3件」表記の同期は統合担当の範囲とし、
  本系統では触れていない。
- その他 compiler126 報告の残FAIL（K04/K05/K06/K08 等）は
  本系統では不変。
