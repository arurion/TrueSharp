# compiler133 系統D（申し送り処理・CLI使い勝手）

beta2保守モード。能動的FAIL掘りはせず、compiler132の
申し送り3件（空ソース警告なし、Baseline.ShiftXのTH002、
Standalone space computeのTH002）と未実施申し送り3件
（位置なしModify TH004の帯域実測、.woff/.woff2/.ttc
拡張子警告、効いていない設定への警告経路）を実測し、
全件を診断コード・意味論・終了コード・生成バイトを
変えずにCLI提示層で処理した。編集は `truesharp.py`、
`cli_config.py`、`docs/faq.md`、`docs/cli-reference.md`、
新規 `test_compiler133_cli_d.py` と本報告のみ。
`diag_catalog.py`・`modify/`・`examples/`・
`docs/examples.md`・tutorialは不触。版番号は上げて
いない。GA・凍結・完了宣言ではない。push・ZIP・
統合回帰はしていない。

## 申し送り3件（compiler132残課題）

### 1. 空ソース・prepだけのソースでも成功し警告が無い

実測: 空・コメントのみは848バイト、prepのみは876
バイトのフォントが終了コード0・無警告で出ていた
（Modifyでも同様）。成功時にグリフ宣言が1つも無い
場合、CLI警告を出すようにした。

- テキスト: stderrへ `truesharp: warning: source
  declares no glyph(...), so no glyph instructions were
  added or replaced; check for an empty or wrong source
  file (prep/fpgm/tape declarations, if any, still
  apply)`（`--quiet` でも抑止しない）。
- JSON: `summary["warnings"]` 配列（診断コードは
  捏造しない。`diagnostics` は空のまま）。
- 対象を `[[modify.glyphs]]` のみで指定するModify実行
  （宣言なしが意図どおり）は警告しない。判定は生成
  結果（Standaloneの `glyphs`、Modifyの
  `glyph_gids`/`target_gids`）で行うため、ソースの
  再パースはしていない（大規模ソースの二重パース回避）。
- 終了コード0・生成バイトは不変（空 `424574b7…`、
  prepのみ `1ea1affd…` が修正前後でSHA-256一致）。

### 2. Baseline.ShiftXの軸不整合がTH002になる

実測で分類の理由が確定した。`Baseline.ShiftX` は
単独ではTH002だが、Y拘束（`Baseline.AlignToGrid()`）
が別にあるとコンパイルが通る。つまり `ShiftX` は
水平辺の対象点をX方向へ変位させる有効な操作であり、
Y軸アンカーにならないだけである。TH014（軸不整合。
`HorizontalBar.Middle.ShiftX` や
`VerticalPair.Leftmost.ShiftY` はこちら）へ再分類
すると、通っているプログラムを壊す意味論変更になる
ため、コードはTH002のまま、診断へ注記を付けた。

- テキスト: `注記: Baseline は水平辺（Y軸）の
  セレクタです。ShiftX は対象点をX方向へ変位させる
  操作で、Y軸アンカーにはなりません（ShiftY／
  AlignToGrid はなります）。軸不整合の TH014 では
  なく未拘束の TH002 になるのはこのためです。
  Baseline 自体を動かす意図なら ShiftY、点を横へ
  ずらす意図なら ShiftX のまま
  Baseline.AlignToGrid() 等のY拘束も追加して
  ください。`
- JSON: `diagnostics[].cli_note` に同文。
- `CapHeight.ShiftX`、別名 `val b = Baseline;
  b.ShiftX(...)`、Modify経路でも付く。幾何操作のある
  通常のTH002には付かない（誤帰属防止をテスト固定）。

### 3. Standaloneのspace computeがTH002になる

実測: 輪郭入力なしStandaloneの
`glyph("space") { compute { ... } }` はTH002、同じ
ソースはModifyでも輪郭入力 `"contours": []` でも
TH069（輪郭数0グリフの副作用禁止）。プレースホルダ
輪郭があるため輪郭数0ではなく未拘束、というのが
理由であり、TH069へ寄せるのはプレースホルダ意味論の
変更になるため、コードはTH002のまま注記を付けた。

- 注記は、プレースホルダ輪郭のためTH069でなくTH002
  であること、空白グリフなら輪郭入力で
  `"contours": []` を与えてcomputeを外すこと
  （輪郭数0ではcomputeはTH069）、computeの移し先、
  プレースホルダのまま通す場合のアンカー追加／
  `unsafe(IgnoreDof)` を示す。JSONは `cli_note`。
- 本体が空の `glyph("space") {}`（同じくTH002）にも
  同趣旨の注記が付く。Modify／輪郭入力ありの
  computeのみグリフ（TH002）には「computeは幾何
  アンカーにならない」注記が付く。TH069側には
  注記は付かない。

## 未実施申し送り3件

### 4. 位置を持たないModify TH004の帯域実測

生成段の「セレクタ未定義: Baseline」等は位置を
持たず、compiler132の帯域実測が付かなかった。
宣言グリフ内のBaseline/CapHeight使用（直接・
一歩別名）を走査し、既存の `_band_diagnostic` 自体で
帯域空を再導出して、候補がちょうど1件
（セレクタ×グリフ）に定まる場合だけ実測を付ける
フォールバックを追加した。診断文がセレクタ名を
含む場合、位置が既知の場合はそのグリフ内へ絞る。
候補が複数ある場合・帯域内に候補辺がある場合・
VerticalPair等のTH004では従来どおり付けない
（誤帰属防止。単体テストで固定。生成段の形は通常の
CLIソースからは任意に再現できないため、この件は
ヘルパ単体で検証している）。

### 5. .woff/.woff2/.ttc拡張子警告

`.otf` のみだった出力拡張子警告を `.woff`／
`.woff2`／`.ttc`／`.otc` へ拡張した（大文字も対象、
実際に書いた場合のみ、`--check`／
`--list-references` は無警告、`--quiet` でも抑止
しない）。文面は含意される形式（WOFFコンテナ、
TrueType Collection等）を名指しし、JSONは
`output_warning`（従来どおり）と `warnings` の両方に
入る。終了コード0・生成バイト不変（helloの各拡張子
出力が `.ttf` とバイト同一をテスト固定）。その他の
拡張子は従来どおり検査しない。

### 6. 効いていない設定への警告経路

`cli_config.inert_config_warnings()` を追加し、
明示したStandalone（CLI `--profile standalone` または
設定 `profile = "standalone"`）の下で `[modify]`
設定がある場合、効いていないキーを名指しして警告
する（テキストはstderr、JSONは `warnings`。
終了コード・生成バイト不変）。

- `auto` のまま `[modify]` だけがある場合は警告
  しない。Modify実行と共用する設定であり、
  compiler125/126が「standaloneでは不活性のまま
  受理、stderr空」を固定しているためである
  （実測で両スイートPASSを維持）。
- Modify側で効かない輪郭入力設定は従来どおり
  終了コード2の使用法エラーであり、警告経路は
  不要だった。

## 文書同期

- faq: 効いていない設定とグリフ宣言なしの警告、
  拡張子警告の対象拡大、TH002の紛らわしい2形
  （ShiftX／space compute）と `cli_note`、位置なし
  TH004の帯域実測。
- cli-reference: 同上の警告経路、JSON `warnings`
  フィールド、診断 `cli_note` フィールド、
  `output_warning`／`selector_band` の対象拡大。

## 契約の維持

- 終了コード契約不変: 空ソース・拡張子警告・不活性
  設定警告は0、TH002／TH004は1（いずれもテスト固定）。
- 診断コード不変（新規コードなし。警告はTHコードを
  持たないCLI警告、注記は `cli_note` として分離）。
- 正常入力の生成バイト不変: 変更前後で hello
  `9d264320…`、standalone-H（輪郭JSON）`ef754e1d…`、
  DejaVuSans Modify hint-H `a44655de…`、空ソース
  `424574b7…`、prepのみ `1ea1affd…` がSHA-256一致
  （cmpでも同一）。
- stderr/stdoutが増えるのは上記の警告・注記のみで、
  いずれも該当条件のときだけ出る。正常時の形状は
  不変（`warnings`／`cli_note` フィールド自体が出ない）。

## テスト

- 新規 `test_compiler133_cli_d.py`: **42/42 PASS**
  （グリフ宣言なし警告、ShiftX注記、space compute
  注記、位置なしTH004帯域フォールバック、拡張子
  警告、不活性設定警告、文書同期、バイト同一）。
- 関連既存スイート全てPASS: test_cli 60/60、
  test_outline_cli 38/38、compiler132_cli_d 26/26、
  compiler131_cli_d 51/51、compiler122 25/25、
  123 43/43、124 45/45、125 49/49、126 22/22、
  compiler5_refs 25/25。
- 実行中に他系統が `modify/modify_proto.py` を編集中で
  一時的にIndentationErrorとなりModify系が落ちた回が
  あったが、編集完了後の再実行で上記のとおり全て
  PASS。本系統の変更とは無関係。

## 残課題・申し送り

- TH002の2形は意味論変更を避けて注記で処理した。
  `Baseline.ShiftX` をTH014化する、プレースホルダ
  `space` を輪郭数0扱いにする、といった再分類は
  通っているプログラム／プレースホルダ意味論を
  変えるため、行うなら仕様判断が要る（判断材料は
  上記2・3の実測）。
- 効いていない設定の警告は明示Standalone下の
  `[modify]` のみ。CLIフラグ側（Standaloneでの
  `--mode`／`--selector-band` 等の無効指定）と、
  `auto` 下の `[modify]` は従来どおり無警告。
- 位置なしTH004の帯域実測は候補1件の場合のみ。
  複数グリフで同じセレクタが帯域外の場合は
  誤帰属を避けて付けていない。
- 仕様変更履歴への追記要否は統合判断（言語条項・
  診断コード・生成意味論は不変、診断注記と警告のみ）。
