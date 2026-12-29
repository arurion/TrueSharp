# compiler178 A系統報告: F2決着の実装

- 版番号は 7.1.0-beta2 のまま。新機能追加なし。正式完成宣言ではない。
- 同期・commit・push はしていない（統合担当）。
- 根拠: `docs/formal-completion-decisions.md` F2節、
  `reports/compiler177-b.md` の8件実測と決定、
  `docs/formal-completion-criteria.md` 修正条項。

## 実装内容（8件）

1. **床除算尾（表示のみ）**: `diag_catalog.floor_div_comment_position`
   の尾形条件（次行報告形・EOF報告形とも）を外し、未完結条件
   （`//` の前が未完結）を満たせば尾の形によらず `//` 位置へ
   診断位置を寄せ具体策を出す。`truesharp.py` の
   `_floor_div_prev_is_prose` の旧尾条件による早期終了も外した
   （最終判定は diag_catalog の未完結ガード）。完結文＋コメント
   ＋次行の無関係な構文エラーは寄せない。受理範囲・TH001・
   終了コード1は不変。`_floor_div_extended_position` は
   diag_catalog 側が尾条件を外した後は冗長だが、最小編集のため
   残した（影響なしをテストで確認）。
2. **空値CLI（現行規範化）**: コード不変。`docs/cli-reference.md`
   に「空値と略記」節を追加。パス系空値＝CLI層未指定で設定値を
   取り消さない、列挙・真偽・数値系空値＝終了コード2、空白は
   字面どおりのパス、`--selector-band none` がリセット手段で
   空値は終了コード2、前方一致略記は受理継続だが非契約で将来
   曖昧化すれば終了コード2になり得ること、契約は正式名と
   値分類であることを明記。
3. **複数compose（実装決着・唯一の破壊的変更）**:
   `kit/patched/fullpath.py` の `_glyph_decl_stage` で、同一
   グリフ本体の brace 深度0にある2回目以降の `compose(` 文を
   名前解決フェーズの `TH050` とした。`diag_catalog.py` に
   compose 用具体策（成分を順序とオフセットを保って1文へ統合、
   生成バイト不変）を追加。優先関係の実測: 空 compose は
   TH001（字句）が先、未知成分は TH028（同じ名前解決フェーズ、
   位置順）が先、循環 TH026・複合グリフ内幾何 TH032 より
   TH050 が先（仕様5.5.6どおり）。
4. **TH068名指し（実装決着）**: 中核 `kit/patched/stage4_cases.py`
   の Checker が競合記録（頂点・軸・相手文位置・種別）を
   `conflict_info` に残し、`fullpath.py` の geometry_stage が
   `Diagnostic.detail`（`refparser.py` に任意フィールド追加）へ
   載せ、Modify 経路（`modify/source.py`）でも例外へ detail を
   付けて保持する。`truesharp.py` の `_th068_note` は表示層の
   推測候補列挙を廃止し、中核記録だけを描画する。相手が
   取れない形（退化補間・同一文内重なり・記録なし）は候補なし。
   テキスト注記と JSON `constraint_conflict.candidates`
   （`exact: true`、`conflicts` の頂点・軸・種別付き）の両方を
   正確化。TH068・終了コード1・発火条件は不変。
5. **TH002再分類（現行規範化）**: コード不変。仕様3.6節末尾に
   アンカー軸×Shift軸の対応例、FAQ TH002節に同内容を追加。
   平行 Shift 可、垂直 Shift のみ／アンカーなしは TH002、
   TH014 へ移さない。軸不整合メンバーは TH014 のまま。
6. **高さセレクタ（追加しない）**: コード不変（既知高さ名の
   具体策は既存）。仕様2.5.2節と FAQ セレクタ節に、名前のある
   水平線は Baseline と CapHeight のみ、xHeight・ascender・
   descender・typo/win/hhea 系や別名は追加せず、他は
   `Contour[i].Extremes.Top` / `.Bottom` へ案内することを明記。
   小文字名 TH010・大文字／既知セレクタ形 TH004 の現行分類を
   テスト固定。
7. **文字列リテラル（追加しない・表示是正）**: 仕様2.6.2節と
   FAQ に、文字列型・一般の文字列リテラルは追加せず名前指定
   専用で確定、エスケープは `\n`・`\t`・`\"`・`\\`・`\u{...}`
   のみで `\r`・`\x` 等は追加しないことを明記。
   `diag_catalog.py` の文字列案内を、名前指定位置でない文字列
   リテラル全般（`return "hi";`、引数、被演算子、裸文等）へ
   拡張し、エスケープ案内に `\u{...}` を含めた
   （`\uXXXX` 形式の案内も是正）。
8. **tokens px値（現行規範化）**: `diag_catalog.py` の具体策
   2箇所を「tokens の val（CVT登録）に置けるのは funits の値
   だけ。px の定数は const に置ける（int/bool/frames も const）」
   へ是正。仕様3.4.3節の表直後に val/const 境界（val は
   funits 定数式のみで px/frames/int/bool は TH104、px からの
   cast は TH044、const は px 等を置けて格納・演算・比較・
   Shift 使用可、funits 要求箇所へ px const は TH104、CVT
   要求箇所へ const は TH036）を明記。FAQ にも使い分けを追加。

## 実測値

- 複数compose: `compose("A"); compose("H");` は TH050・
  終了コード1・診断位置は2回目の compose（4行28列、代表形）。
  1文統合形の生成バイトを固定:
  - 2成分（オフセット付き）1172バイト、SHA-256
    `72a5cba41293c223a859422a41eb21fb2c82cf14ef844082095c04d1d6eb9b8f`
  - 3成分（オフセット付き）1180バイト、SHA-256
    `a55b57592d45ec9d3ffbd2283b11b889c2b5916dc572eb0e9b838eab8a4924d5`
  - 分割形が統合形と同一バイトだったことは compiler177-b の
    実測（および変更前の事前実測）による。統合後のバイト同一は
    上記ハッシュ固定で担保する。
  - `examples/*.tsharp`（52件）を機械照合し、同一グリフ内
    複数 compose は無かった（`compose-acute.tsharp` は1文で、
    コメントにも one compose statement per glyph とある）。
    例の修正は不要だった。
- TH068: Width 競合の間に Right 文、後ろに別の Width 文を
  置いた形で、診断4行目・候補は真の相手3行目のみ
  （変更前は5行目も誤候補）。JSON は
  `exact: true, candidate_count: 1, candidates: [{line: 3}],
  conflicts: [{vertex: 1, axis: "X", kind: "static",
  candidate_line: 3}]`。Height 競合でも相手3行目のみ。
  退化補間（参照点同一）は候補なしでその旨を注記。
- 床除算尾: 尾が `2;`・`y;`・`-y;`・`!y;`・`else;`・`y<z;`・
  `+y;`・`>y;`・`==y;`・`y+=z;`・`+=y;`・`TODO }`・
  `prose words here` の全形で `//` 位置（1行55列、代表形）へ
  寄り具体策が出た。EOF 散文尾も寄った（1行39列）。
  完結文＋コメント＋次行エラーは次行の正しい位置（2行15列）
  のままで誤寄せなし。正しい除算 `7 / 2`＋通常コメントは受理。
- 空値CLI: `--output=` 受理（設定ファイルの output を保持する
  ことを実ファイル生成で確認）、`--format=`・`--check=`・
  `--selector-band=`・`--profile=`・`--mode=` は終了コード2、
  `--selector-band none` は受理、略記 `--outp=` は受理、
  空白パスは字面どおり（`--output ' '` 受理、
  `--input-font ' '` は終了コード2）。
- TH002: 水平線アンカー＋ShiftX 受理／ShiftY のみ TH002、
  垂直線アンカー＋ShiftY 受理／ShiftX のみ TH002、
  `Baseline.ShiftY` 単独 TH002、ShiftX＋ShiftY 受理、
  軸不整合メンバー TH014。
- 高さ: xHeight・ascender・descender・typoAscender・
  winDescent は TH010、XHeight・Ascender・Descender は TH004、
  いずれも Baseline/CapHeight のみ＋Extremes 案内付き。
  Baseline＋CapHeight は受理。
- 文字列: return・変数初期化・引数・被演算子・裸文の
  `"hi"` は TH001 で「文字列型はありません」案内付き。
  `\u{48}` 受理、`\r`・`\x`・`\uXXXX` は TH001 で
  `\u{...}` 案内付き。compose 成分名は受理。
- tokens: `val a = 8.px` は TH104 で是正済み具体策、
  val frames/int は TH104、val の px cast は TH044、
  `const a = 8.px` 受理、px const の Shift 使用・演算・比較
  受理、px const を metrics へは TH104、const を
  ConstrainTo へは TH036。
- 通常入力バイト不変: `examples/hello.tsharp` 968バイト、
  SHA-256
  `9d2643200f39f2b7356ff70b84173395e4befa2e69bff87dfb8edf9a2f4a2004`。

## テスト

- 新規 `test_compiler178_f2_a.py`: **86/86 PASS**（全件実行）。
  上記8件の代表形・負例・文書明記の機械照合・examples 照合・
  生成バイトハッシュ固定を含む。
- 既存関連テスト:
  - `test_compiler176_cli_d.py`: 144/144 PASS
  - `test_compiler176_examples_c.py`: 139/139 PASS
  - `test_compiler176_realuse_a.py`: 143/143 PASS
  - `test_compiler176_handoff_b.py`: 538/589 PASS、**51 FAIL**
    （下記、すべて F2 決定により supersede された旧期待。
    期待は緩めていない）

### 既存テストの残FAIL内訳（51件、すべて旧期待）

`test_compiler176_handoff_b.py` は判断待ち項目の旧挙動を固定した
テストであり、F2 決定で意図的に変わった形だけが落ちている。
統合担当がこのテストを更新するか（旧期待の書き換え）判断する
材料として内訳を残す。実装不具合と判断したものは無い。

- 床除算尾 35件: 演算子始まり・複合代入等の尾34形が
  「寄らない」旧期待に対し `//` 位置へ寄るようになったもの、
  および shiftX 形が具体策のみ（報告位置1行49列）から
  `//` 位置（1行51列）への寄せに変わったもの。
- 複数compose 6件: 6成分3+3分割・2+2+2分割・オフセット
  5成分2+3分割の受理と単一文形とのバイト同一を期待したもの。
  現在は TH050（単一文形のハッシュ自体は不変）。
- TH068 10件: 候補に余分な行が混入する旧期待
  （例 `W/Right/Wv` は候補 [3,5] 期待に対し現在 [3]）。
  現在は真の相手のみ。

## 編集ファイル一覧

共有ファイル（他系統と並行編集あり。いずれも局所編集）:

- `diag_catalog.py`（床除算尾の尾条件撤去、文字列案内拡張、
  エスケープ案内、tokens 具体策、TH050 compose 具体策）
- `truesharp.py`（`_th068_note` を中核記録描画へ置換、
  Standalone/Modify 両経路へ detail 伝播、
  `_floor_div_prev_is_prose` の旧尾条件撤去、docstring 更新）
- `kit/patched/fullpath.py`（複数compose TH050、
  TH068 detail の Diagnostic への付与。B系統 F3 の編集と
  同時進行だったため、編集直前に該当箇所を再読して
  文字列一致の局所編集とした）
- `docs/cli-reference.md`（空値と略記節を追加）
- `docs/faq.md`（TH002 軸対応、セレクタ節へ高さ・文字列・
  tokens の確定事項を追加）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（下記条項）

その他:

- `kit/patched/stage4_cases.py`（TH068 競合記録）
- `kit/patched/refparser.py`（`Diagnostic.detail` 追加）
- `modify/source.py`（TH068 detail を例外へ保持）
- `test_compiler178_f2_a.py`（新規）
- `reports/compiler178-a.md`（本報告）

統合報告・スナップショット・決定記録は編集していない。
`LIMITATIONS.md`・`README.md`・release-notes も触っていない。

### 仕様編集の条項根拠と変更履歴178の要否

仕様本文の編集は、既存条項（複数compose TH050、文字列名前
専用、エスケープ集合、tokens val/const、EdgeRef Shift の
TH002 関係）が既にある前提で、F2 決定の明確化に限った:

- 2.5.2節: 名前のある水平線は Baseline/CapHeight のみ、
  高さセレクタ・別名は追加しない（決定6）。
- 2.6.2節: 文字列型・一般文字列リテラルは追加せず名前指定
  専用で確定、エスケープは閉じた集合（決定7）。
- 3.4.3節表直後: tokens val/const 境界（決定8）。
- 3.6節末尾: アンカー軸×Shift軸の対応例（決定5）。

診断メッセージ抽出対象の7.1節表は触っていない。
変更履歴は compiler129 で止まっており、178 だけ追加すると
不整合になるため、変更履歴178は追加せず条項本文の明確化に
留めた（統合時に履歴運用を決める材料として明記）。

## F2ゲートの進捗と残り

- F2 の8件は、実装（compose TH050、TH068名指し、床除算尾、
  文字列・tokens の表示是正）と文書同期（空値CLI、TH002、
  高さ、文字列、tokens）と新規テスト86件で閉じた。
- 残り／後段（F2 の範囲外として過大主張しない）:
  - 仕様 draft 表記の固定、診断凍結全体は後段ゲート。
  - `test_compiler176_handoff_b.py` の旧期待51件の更新は
    統合担当の判断（本系統では期待を緩めていない）。
  - TH068 で中核記録が取れない形は候補なしになる
    （誤った相手を名指ししない側に倒した設計。退化補間・
    同一文内重なりはその旨を注記する）。
  - 補間対象が静的拘束済みの形（pred_static 経由）は
    相手文位置を記録する実装を入れたが、代表形の CLI 実測では
    TH055 等が先に出る形しか作れず、新規テストでは固定して
    いない。取れた場合は正確な相手のみ、取れない場合は
    候補なしになる。

## 残FAIL

- 上記 `test_compiler176_handoff_b.py` 51件（旧期待。
  内訳は前節）。新規テスト86件と他の既存関連テスト
  （176 cli/examples/realuse）は全件 PASS。
- 未検証: pred_static 経由 TH068 の代表形（前節）、
  Modify 実フォント経由の TH068 表示（detail 伝播は実装済み
  だが実フォントでの目視確認はしていない）。
