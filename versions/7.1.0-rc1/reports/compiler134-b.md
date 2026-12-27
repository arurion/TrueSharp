# compiler134 系統B（前弾申し送り処理）

beta2保守モード。能動的FAIL掘りはせず、compiler133統合報告と
系統D・Aの申し送りのうち、(1) CLIフラグ側の無効指定の警告、
(2) 位置なしTH004候補複数時の実測を処理し、(3) TH002再分類と
診断位置は仕様判断が要るため決めずに材料整理に留めた。
診断コード・意味論・終了コード・生成バイトは変えていない。
版番号は上げていない（7.1.0-beta2のまま）。GA・凍結・完了
宣言ではない。push・ZIP・統合報告更新・統合回帰はしていない。
beta2成果物・rc64凍結ZIPには触れていない。

編集は `truesharp.py`、`docs/faq.md`、`docs/cli-reference.md`、
新規 `test_compiler134_handoff_b.py`、`test_compiler133_cli_d.py`
の旧期待2件の追随（下記2）と本報告のみ。作業中、他系統も
`truesharp.py`・`docs/faq.md` 等を編集中だったため、本系統の
変更は該当箇所へ局所的に入れた。統合時の競合確認は統合担当の
範囲である。

## 1. CLIフラグ側の無効指定の警告

compiler133は明示Standalone下の `[modify]` 設定を警告したが、
同じModify専用オプションをCLIフラグで指定した場合は無警告で
捨てられていた（実測: 下記5種すべて、明示・`auto` とも
exit 0・stderr空・hello 968バイト）。

- 対象: `--mode`、`--selector-band`（`none` 含む）、
  `--stab-host-time`、`--allow-checksum-mismatch`、
  `--auto-remove-referencing-glyphs`（いずれも `--no-...` 形
  含む）。実効プロファイルがStandaloneなら、明示・`auto` を
  問わず、効いていないオプションを名指しして1件警告する
  （テキストはstderr、JSONは `warnings`、`--quiet` でも抑止
  しない。`--selector-band` 指定時はStandalone帯域半幅が
  20 funits固定であることも述べる）。
- CLI指定と設定由来の区別は、設定マージ前のスナップショット
  （`None` = CLI未指定、`False` = `--no-...`／`none` の明示）
  で行う。設定由来の `[modify]` 値はcompiler133の規則のまま
  （明示Standaloneで警告、`auto` の共有設定は無警告。
  compiler125/126の固定を維持）で、CLI警告として二重には
  出ない。明示Standaloneで設定とCLIの両方がある場合は
  出所別に2件出る。省略形（`--mod` 等、argparseが一意に
  解決する形）もスナップショット経由で拾うことを実測した。
- Modify側の同種の無効指定も1件処理した: CLIの
  `--auto-remove-referencing-glyphs` は glyph命令が replace
  のときだけ除去が起きるため、keep-append／keep
  （`[modify.components] glyph_instr = "keep"` で
  `--mode replace` を上書きした場合を含む）や
  `--list-references` 併用では、除去されない旨と理由を
  警告する。replaceで実際に除去が起きる実行では警告は出ない
  （hint-Hで1,014グリフ除去を実測）。設定由来の
  `auto_remove_referencing_glyphs = true` はCLI指定ではない
  ため対象外（共有設定の無警告を維持）。
- 既に使用法エラー（exit 2）の組合せはそのまま:
  Standaloneでの `--input-font`／`--list-references`、
  Modifyでの `--outline-json`／`--outline-font`。
  `--check` 下の `-o` 無視も従来どおり無警告
  （test_compiler125が stderr空を固定）。
- 警告はプロファイル確定時点で出すため、後段の使用法エラー
  （例: Standaloneで `--selector-band -1` は警告＋exit 2）や
  コンパイル診断と併せて出る場合がある。これはcompiler133の
  設定警告と同じ位置・同じ扱いである。

## 2. 位置なしTH004候補複数時の実測

compiler133のフォールバックは、帯域外候補がちょうど1件の
場合だけ実測を付け、複数候補では誤帰属を避けて無言だった。
候補であることを明示すれば誤帰属にならないため、複数候補
でも候補ごとの実測を一覧するようにした（提示層のみ）。

- テキスト: `実測: 診断位置だけでは対象を1件に特定できない
  ため、帯域外候補N件の実測を並べます（どの候補が原因かの
  断定ではありません）:` に続けて候補ごとに箇条書き
  （先頭10件まで、残りは件数とJSONへの誘導）。
- JSON: `diagnostics[].selector_band` が
  `{"ambiguous": true, "candidate_count": N,
  "candidates": [候補ごとの従来項目]}` になる。従来この形では
  `selector_band` 自体が出なかったため、既存の単一候補形
  （`selector`／`glyph`／`band` 等）は不変である。
- 実測例（DejaVu Sans、生成段形のヘルパ単体。compiler133と
  同じく通常のCLIソースからは任意に再現できないため単体で
  検証）: `x`・`y` 両グリフの `CapHeight` が帯域外の
  「セレクタ未定義: CapHeight」では候補2件（帯域
  y=1493±20、最近辺1120、下限より353下。`y` はY範囲
  [-426, 1120]）。セレクタ名が無い場合は `y` の `Baseline`
  （帯域0±20、最近辺は下側-272・上側1120）も加わり候補3件。
  x-height小文字13グリフでは候補13件、テキスト10件＋他3件、
  JSONは全13件。
- 帯域内に候補辺がある場合・VerticalPair等のTH004では
  従来どおり付けない（誤帰属防止をテスト固定）。
- これに伴い、`test_compiler133_cli_d.py` の「曖昧な場合は
  無言」を固定していた2件を新挙動へ追随させた（同スイートの
  他の固定は不変）。

## 3. TH002再分類・診断位置（材料整理のみ、未決定）

### 実測（現行分類）

| 形 | 結果 |
|---|---|
| `Baseline.ShiftX(0.5.px)` 単独 | TH002（3行目・閉じ括弧位置）＋軸注記 |
| 上記＋`VerticalPair.Leftmost`＋`Baseline.AlignToGrid()` | 成功（976バイト） |
| `CapHeight.ShiftX(...)` 単独 | TH002＋軸注記 |
| `HorizontalBar.Middle.ShiftX(...)` | TH014（2行目・文位置） |
| `VerticalPair.Leftmost.ShiftY(...)` | TH014 |
| `VerticalPair.Leftmost.Inner.ShiftY(...)` 単独 | TH002（閉じ括弧位置） |
| Standalone `glyph("space") { compute {...} }` | TH002（compute末尾位置）＋プレースホルダ注記 |
| Standalone `glyph("space") {}` | TH002（宣言行位置）＋注記 |
| Standalone space＋両軸アンカー＋compute | 成功（964バイト） |
| `unsafe(IgnoreDof) glyph("space") { compute {...} }` | 成功（932バイト） |
| 同じspace computeをModify／`"contours": []` で | TH069 |
| `Baseline` のみ（X軸不足）／`VerticalPair` のみ（Y軸不足） | どちらもTH002（閉じ括弧位置） |
| 複数グリフで2件目が片軸のみ | TH002、具体策にグリフ名（compiler133 A） |
| round-Oで外形のみ拘束（カウンター未拘束） | TH002。位置は不足輪郭を指さない |

### 仕様条項との関係

- 仕様のセレクタ表（EdgeRef `.ShiftX`／`.ShiftY`）は
  「指定軸が固有軸と異なっても認可され（`TH014` ではない）、
  DoF・補間拘束・`TH062` の軸算入は指定軸のみとする。
  固有軸が別途未拘束なら `TH002` となる」と明記している。
  つまり `Baseline.ShiftX` 単独のTH002は現行仕様の明文どおり
  であり、再分類は仕様条項の変更を伴う。
- TH069は「輪郭数0の単純グリフ」への副作用禁止（仕様5.3節・
  7.1節）であり、輪郭入力なしStandaloneのプレースホルダ
  輪郭（参照モデルのRECT）は輪郭数0ではない。明示
  `"contours": []` と輪郭項目の欠落・プレースホルダは
  区別されている（仕様1.1.2節側の規則）。

### 選択肢と影響（判断材料）

1. **現行維持（TH002＋注記）**: 仕様条項と一致。通っている
   プログラム・診断コード・生成バイトすべて不変。紛らわしさは
   compiler133の注記で緩和済み。
2. **`Baseline.ShiftX` を、Y拘束が無い場合だけTH014化**:
   失敗するプログラムの診断コードだけが変わり、通っている
   形は壊れない。ただし上記仕様条項の書き換えが要る。
   同じグリフでX軸も不足している場合にTH014とTH002の
   どちらを先に出すか、別名・when腕・compute内変位等の形を
   どこまで拾うか、`VerticalPair.Leftmost.Inner.ShiftY` の
   ようなEdgeRef軸違い一般へ広げるか（広げないと
   Baseline/CapHeightだけ例外になる）の決定が要る。
3. **`Baseline.ShiftX` を無条件TH014化**: Y拘束と併用して
   通っているプログラム（上表976バイトの形）を壊す意味論
   変更になる。
4. **プレースホルダの `space` を輪郭数0扱い**: 空本体は
   成功側へ、computeはTH069側へ寄る。ただしプレースホルダは
   輪郭入力なしの全グリフに付く参照モデルの輪郭であり、
   `space` という名前だけの特例にするか、`glyph("H") {}` の
   ような他グリフの空本体も含めるかで一貫性が変わる。
   アンカー＋computeで通っている形（964バイト）の出力輪郭・
   グリフ一覧・送り幅への影響範囲の確定も要る。
5. **space computeだけTH069化**: 空本体TH002との不整合が
   残り、asm／when／stab／raw_pt形の扱いも別途決めることに
   なる。

### 診断位置の選択肢

現行位置は形により閉じ括弧・compute末尾・宣言行とばらつき、
不足している軸・輪郭は位置では分からない（グリフ名は
compiler133 Aで具体策に出るようになった）。

- (a) 現行維持＋グリフ名具体策。
- (b) 位置をグリフ宣言へ寄せる: 安定するが局所性は失われ、
  全TH002が同じ見え方になる。
- (c) 位置を最後の幾何操作／閉じ括弧へ統一: ばらつきは
  減るが、不足軸・不足輪郭は依然分からない。
- (d) 診断自体へグリフ・輪郭・軸の情報を持たせる: 最も
  情報量が多いが、現行の診断はコード＋位置のみでModify経路
  では `ソース診断 THxxx (pos=N)` へ潰れるため、両経路の
  診断構造とJSON詳細欄の設計変更になる。

いずれも本系統では決めていない。現行分類は新規テストで
固定し、判断が下りたときに差分が測れるようにした。

## 契約の維持・正常入力バイト不変

- 終了コード契約不変: 無効指定警告は0（診断・使用法エラーと
  併出する場合はその終了コード）、TH002／TH004は1。
- 診断コード不変（新規コードなし。警告はTHコードを持たない
  CLI警告、TH004候補一覧は既存 `selector_band` の提示拡張）。
- 正常入力の生成バイトは修正前後でSHA-256一致:
  hello `9d264320…`（968バイト）、standalone-H（輪郭JSON）
  `ef754e1d…`、round-O `8ea12a48…`、DejaVuSans Modify
  hint-H `a44655de…`。警告が出る実行（hello＋`--mode
  replace`）でもバイトは同一。
- stderr／JSONが増えるのは上記の警告・候補一覧のみで、
  該当条件のときだけ出る。正常時の形状は不変
  （`warnings` フィールド自体が出ない）。

## テスト

- 新規 `test_compiler134_handoff_b.py`: **43/43 PASS**
  （Standalone CLIフラグ9形＋複合・JSON・quiet・設定との
  区別、Modify auto-remove無効3形と有効形、TH004候補
  1件／2件／3件／13件と無言ケース、TH002現行分類の固定、
  正常入力ハッシュ4件、文書同期）。
- 関連既存スイート全てPASS: test_compiler133_cli_d 42/42
  （旧期待2件追随後）、test_cli 60/60、test_outline_cli
  38/38、compiler132_cli_d 26/26、compiler131_cli_d 51/51、
  compiler122 25/25、123 43/43、124 45/45、125 49/49、
  126 22/22、compiler5_refs 25/25。統合回帰全体は統合担当の
  範囲（本系統では未実行）。

## 残課題・申し送り

- TH002の2形の再分類と診断位置の改善は、上記材料のとおり
  仕様判断待ち（本系統では未決定・未変更）。
- 効いていない指定の警告の対象外として残るもの:
  `auto` 下の `[modify]` 設定（共有設定として無警告を固定）、
  設定由来 `auto_remove_referencing_glyphs` のkeep-append下
  無効、 `--check`／`--list-references` 下の `-o` 無視
  （いずれも既存固定または共有設定の理由による意図的な
  無警告であり、変えるなら固定側の判断が要る）。
- 位置なしTH004の候補一覧はヘルパ単体検証であり、生成段の
  形を通常CLIソースから任意に再現する経路はcompiler133と
  同じく未確認。
- 仕様変更履歴への追記要否は統合判断（言語条項・診断コード・
  生成意味論は不変、CLI警告と診断提示の拡張のみ）。
