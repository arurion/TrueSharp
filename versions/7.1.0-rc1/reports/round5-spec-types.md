# K05 round5: 仕様への型注釈形式反映（5.7.6.4 / modify-profile §6.4）

日付: 2026-12-18
対象: `spec/truesharp-spec-7.1.0-rc1-draft.md` 5.7.6.4 節と
7.4 変更履歴（7.1.0-rc1 項目4）、`modify/modify-profile.md`
§6.4、ga-lean 生成表2件と対応テストのスナップショット、
`ga-lean/GA-readiness-report-7.1.0-rc1-draft.md` のハッシュ・
件数追随、本報告。実装（`modify/generate.py` / `source.py`、
`kit/patched/fullpath.py`）は変更していない。`STATUS.md` は
編集していない（統合側判断）。rc64 凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
不変を照合した。外部出力なし。GA・完了・凍結の宣言はしない。
FAIL・未完は明記する。期待値の書き換えはしていない
（テストの件数スナップショット更新は下記のとおり仕様編集への
追随であり、FAIL の成功扱いではない）。

背景: round3 で Modify 直接 API の任意型注釈と型確定アンカー
推論、round4 でソース経路の型注釈付き AST が実装されたが、
仕様ドラフト 5.7.6.4 と `modify-profile.md` への反映は
「仕様が動くと K08 生成表の再生成・再裁定が要る」ため
見送られていた（`round4.md` / `round4-k05.md` / `round3-k05.md`）。
本ラウンドで反映し、生成表も追随させた。

## 1. 仕様への反映内容

実装（`generate.Program` docstring と `_validate_program` /
`_validate_expr` / `_validate_stmts` / `_bind_decl_type` /
`_strip_type_annotations`、`source.program_from_source`、
fullpath `_scalar_stmts(typed=True)` / `_scalar_expr`）から
読み取った形式を、5.7.6.4 節の既存段落の後に4段落
（注釈形式・検査範囲・ソース経路・限界）として追記した。
新節は立てていない。`modify-profile.md` は §6.4 内に
同内容の要約版を追記し、それ以外の箇所は触っていない
（競合の兆候なし。編集時点で同ファイルの最終更新は
2026-12-17 で、他担当の同時編集は観測されなかった）。

- 注釈形式（任意、従来形式も受理 MUST）:
  `('decl', 名前, 式[, 型])` / `('lit', 値[, 型])` /
  `('tape', 名前, 長さ[, 要素型])` /
  `top_tapes` の `(名前, 長さ[, 要素型])` /
  関数 `dict(params, body[, param_types][, return_type])`。
  `assign` に注釈位置はない。型名は
  `int`/`bool`/`funits`/`px`/`frames`、`void` は
  `return_type` のみ、どの位置でも `None` は型不明。
  型不明はワイルドカードであり `int` と決め付けない
  (MUST NOT)。`bool` 注釈リテラルは 0/1 のみ。
- 検査範囲: 注釈と型確定アンカー（`cast2` 対象型・入力型
  （省略時は px 変換＝funits 入力／funits 変換＝px 入力）、
  旧 `cast` 形式の入出力型、`rcvt`=px、`ppem`=int、
  比較・論理・`!` 結果 bool、確定 tape 要素型・注釈戻り型）
  から確定する型同士の不一致を計画・生成前に診断する
  (MUST)。演算は 3.4 節演算表・3.5 節 cast 表、不明
  オペランドは結果型が一意に定まる場合のみ伝播。束縛・
  代入、条件 bool、`dyn_shift` 変位 px、tape 添字 int、
  tape 書込み・複合代入結果、呼出引数、`return`、
  `void` と本体 return 形、`prep_call` CVT 書込み funits
  （bool 生値 0/1）を明記。診断は原則 TH104、比較 TH023、
  単位型対非ゼロ多相 int 比較 TH038、単項 TH024、
  条件 TH107、return TH017、戻り型形不一致 TH021、
  未知型名 TH051、注釈形式不正 TH073。
- 束縛規則: 大域スロット型の文脈間共有、大域同名 decl の
  大域書込み扱い、局所 decl・グリフ tape・prep decl
  再宣言の型置き換え（型不明 prep 再宣言は大域型を消さない。
  直接 API 同名異型 prep decl 競合が宣言時点で診断されず
  後続使用が最後の宣言型で判定される代償も明記）、
  大域 tape 注釈同士の競合診断、型不明スロットの書込み
  型付け、分岐内確定型の非伝播、シグネチャは注釈時のみ
  固定（未注釈・`hcall`・`raw` asm は対象外）。
- ソース経路: 型注釈付き AST を出す (MUST)。prep・関数・
  グリフ全スカラー文の decl/lit/tape 注釈、関数
  `param_types`/`return_type`（戻り型注釈なしは `void`）、
  `top_tapes` 要素型の伝播。decl は明示注釈→初期化式推論→
  推論不能なら無注釈。lit は単位・bool・非ゼロ int・
  `Tokens.const` 定数型・`tape.length` int（0 でも）・
  `~x` 合成 `-1` int・空 for 条件合成 `1` bool。
  素の `0` はゼロ多相のため無注釈（`px == 0` 誤拒否回避）、
  単位付きゼロ・`Tokens.const` の 0・`tape.length` の 0
  には型を付ける。注釈は検証後に除去した複写で生成し
  生成バイト列を変えない (MUST NOT)、呼出側 Program 不変、
  内部経路 AST は従来形式。
- 限界（FAIL として明記）: 注釈もアンカーも無い直接 API
  単位不一致（例 `decl a = lit 100; decl b = a + lit 10`）
  は素通りする意図的受理であり、ソース型検査の代替では
  ない。推論不能 decl 経由、分岐内確定型、未注釈
  シグネチャ、`hcall`、`raw` asm も不完全・対象外で、
  型検査の網羅性は主張しない。
- 変更履歴: 7.4 節 7.1.0-rc1 に項目4として追記した。

規範語彙は既存文体（日本語義務表現＋括弧内 MUST/MUST NOT）
に合わせ、追加は MUST 3件・MUST NOT 2件に限った。

## 2. 生成表の追随（K08）

仕様編集により生成表がずれたため、生成器を再実行した。

- `ga-lean/extract_normative71.py`: 節115（不変）、
  相互参照 454→460（3.1/3.4/3.5/3.8/2.6.1/3.4 節参照の追加）、
  MUST 出現 405→410（must 281→284、mustNot 123→125、
  may 1）、優先順位56（不変）、変更履歴開始行 2152→2172。
- `ga-lean/extract_semantic71.py`: 条項 484→489
  （must 319→322、mustNot 150→152、may 8・should 6・
  shouldNot 1 は不変）、marker kind en 230→232 /
  ja-only 72 / bilingual 182→185（「決め付けてはならない」
  「変えてはならない」は ja marker 正規表現
  `してはならない` に当たらず en のみで数えられるため）、
  明示行為者 73（不変）。
- 義務矛盾候補は従来10コード
  `[4, 25, 67, 68, 74, 111, 112, 113, 116, 203]` のままで
  新規候補は増えなかった。よって再裁定は不要であり、
  未裁定の新規候補はない。ただし矛盾の不在は証明して
  いない（round4 から継続）。
- 仕様 SHA-256:
  `435a5e6f1a8321cee8ae73b04557c5a1787e99be8569a729cc7e4e10c65cd065`
  （旧 `b28df177...`）。生成表 SHA-256 は normative71
  `76cfe922ee36a797335f010bdaa64749988652e668e8d671f0950bd447af6531`、
  semantic71
  `f8ebc42052804f8aaa15374db76f0ce79509df997e3521817e4978be026b5a00`。
  `modify-profile.md` SHA-256 は
  `846a65ad2c711ffe1931bd7040cf38034e7582084612702a2b8e5e49061b9f04`。
- テストのスナップショット追随:
  `ga-lean/test_k08_round3_lean.py`（相互参照460・条項410・
  modality 284/125）と `ga-lean/test_k08_round4_semantic.py`
  （条項489・modality・marker kind・行為者分母）の件数を
  更新し、理由をコメントに残した。後者の旧引用照合は
  本文範囲が `spec_lines[:2151]` と行数固定だったため、
  抽出器と同じ「7.4 見出しより前」の定義へ置き換えた
  （期待値 170/204 は不変で PASS）。
- GA レポート（`GA-readiness-report-7.1.0-rc1-draft.md`）は
  冒頭の仕様・生成表ハッシュと件数を追随させ、意味論条項
  Lean の行と §5 round5 追記を加えた（同レポート自身の
  「仕様を編集したら本ハッシュと本報告を更新すること」に
  従った。kit テストがこの整合を検査する）。

## 3. テスト（逐次実行）

- `extract_normative71.py --check` / `extract_semantic71.py
  --check`: どちらも PASS（表は仕様と一致）。
- `ga-lean/test_k08_round3_lean.py`: **16/16 PASS**。
- `ga-lean/test_k08_round4_semantic.py`: **16/16 PASS**
  （候補集合＝裁定済み集合、旧引用 170/204 不変）。
- `kit/patched/test_k08_ga_lean.py`: **39/39 PASS**
  （GA レポート記録ハッシュが現行仕様と一致）。
- `modify/test_k05_modify_types.py`: **49/49 PASS**。
- `modify/test_k05_round4_source_types.py`: **27/27 PASS**。
- `modify/test_k05_modify_api.py`: **110/110 PASS**。

Lean コンパイラはこの環境の PATH に無く、生成表2件の
Lean コンパイルは本ラウンドでは未実行である（上記テストは
いずれも Lean を起動しない設計）。生成表本体への統合
（round4-k08 §3 の前提）も未実施のままである。

## 残FAIL・未完

- **注釈も型確定アンカーも無い直接 API 単位不一致は
  依然として素通りする**（仕様 5.7.6.4 と modify-profile
  §6.4 に FAIL として明記した。閉じるには注釈必須化が
  要るが従来形式を壊すため採らない）。K05 完了とは
  主張しない。ソース型検査の代替でもない。
- 推論不能な decl 経由の不一致、分岐内確定型の分岐外
  伝播なし、未注釈シグネチャ、`hcall`、`raw` asm 内単位は
  不完全・対象外（仕様に明記済み）。
- prep decl 再宣言の型置き換えにより、直接 API の同名・
  異型 prep decl 競合は宣言時点では診断されない
  （仕様に代償として明記済み）。
- 義務矛盾の不在は未証明。生成表の Lean コンパイルは
  本ラウンド未実行、本体統合は未実施。
- `STATUS.md` への追随（「仕様・modify-profile への
  注釈形式反映未実施」の旧記述の更新）は統合側に残す。
- GA・完了・凍結の宣言はしない。
