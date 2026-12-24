# compiler118 残FAIL修正 系統B 報告

担当: compiler117残FAILの「メンバー参照形の診断振分け」
「when腕Shift連鎖TH001」「plain350/358文面重なり」のうち、
安全側でない形を実測で選んで是正した。編集は kit/fullpath系
と本報告のみ（modify系・仕様・STATUS・統合報告・ga-leanに
触れていない。仕様変更履歴は統合担当、文案は末尾）。
統合・push・ZIPなし。GA・凍結・完了宣言はしていない。
serif系 TH067 の緩和なし。新規診断コードなし。正常入力の
生成バイトは不変。旧期待追随なし、期待緩和なし。

結論: メンバー参照形 `Baseline.AlignToGrid().Foo;` は
`TH027`、when腕Shift連鎖呼出は `TH001` で診断自体は出て
いたが、その実測で when腕のメンバー継続形に素通り受理が
見つかったため、そちらを選んだ。
`when (ppem) { in 9..56 => VerticalPair.Leftmost.Inner.ShiftX(0.5.px).Foo; }`
が受理され、腕が黙って落ちた生成バイトまで出ていたのを
既存 `TH014` とした。

## 仕様照合

- 5.4節: 合法配置された `WhenAction` 内で幾何変位以外の
  操作を記述した場合は `TH014: InapplicableSelectorMethod`
  （`when` 自体の不正配置では `TH022` / `TH032` / `TH056`
  が先行）。when腕のアクションは単一の
  Shift/ShiftX/ShiftY 変位だけであり、void変位結果への
  メンバー/添字継続は変位ではないため `TH014`
  （既存の when腕 `Baseline.AlignToGrid().Foo;` の
  `TH014` と同じ振分け）。
- 3.1節・5.1節: 幾何操作の適用結果は内部型 `void`。
  グリフ直下・compute のメンバー継続文形は従来どおり
  `TH027`、宣言等の値文脈は `TH104` で不変。

## 実測（是正前）

- 再現: align済みグリフに上記 when腕を足すと受理され、
  font_bytes は when ブロックなし（alignのみ）と同一
  （968バイト、SHA-256先頭16桁 `9d2643200f39f2b7`。
  正常な when腕 Shift は1360バイト
  `3fd8f6b95c8d17da`）。腕全体が生成から落ちていた。
- 同型: `.Foo.Bar`、`[0]`、`[0].Foo`、ShiftY/Shift先頭、
  別名レシーバ、unsafeブロック内 when、raw_pt先頭
  （unsafe時）、ブロック腕内（正常Shiftと併記でも該当分
  だけ落ちる）、セミコロンなし腕、他範囲腕。変位引数の
  型（`ShiftX(1).Foo;`）・定数性（`ShiftX(ppem).Foo;`）・
  引数個数（`ShiftX().Foo;`）の検査も一緒に素通りして
  いた。カンマ終端腕だけは幾何Checkerの `TH004` に
  化けていた。
- 根は、geometry_type_stage の parse_call がメンバー/添字
  のみの継続を「継続なし」と区別できない形で消費し、
  type_stage の `TH027` 判定は when腕文を見ず、when変位
  走査はメンバーが続く呼出に一致しなかったこと。
- 既に正しかった形: グリフ直下・compute・制御の
  `Shift.Foo;` `TH027`、宣言 `TH104`、when腕
  `AlignToGrid().Foo;` / `Touch().Foo;` `TH014`、不適合・
  未知ヘッド `TH014`、未知名前 `TH010`、引数2個
  `TH001`、連鎖呼出 `TH001`、prep `TH022`、compute内
  配置 `TH056`、複合 `TH032`、raw_pt unsafeなし
  `TH007`。

## 是正内容

`kit/patched/fullpath.py` のみ（geometry_type_stage）。

- parse_call の継続消費で、メンバー/添字のみの継続を
  連鎖呼出・継続なしと区別できる印として返すようにした。
- process_call の連鎖診断で、メンバー/添字のみの継続は
  when腕の中でのみ既存 `TH014` とする（カンマ終端腕も
  文として扱い、`TH004` 化けも是正）。when腕外は従来
  どおり `TH027` / `TH104` に任せる。文脈優先と既存
  エラー優先は、早期return（非変位メソッド・不適合・
  配置）と診断phase順（名前 `TH010`・腕構文 `TH001` が
  先行）で維持される。
- 旧期待追随なし。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体 SHA-256 先頭16桁）:
alignのみ `9d2643200f39f2b7`、when腕 Shift
`3fd8f6b95c8d17da`、when腕 Baseline.ShiftY
`b4517abd82b2c2e1`、別名経由 when腕 `3fd8f6b95c8d17da`、
グリフ直下 Shift `fd99cf3e73a6047f`、compute内 Shift
`9d79eb94a82c7fbf`、ブロック腕2変位（警告 `TH203`）
`89a4d64fc1a5101c`、2腕（警告 `TH206`）
`26935660a9b0be45`。

## テスト

- 新規 `kit/patched/test_compiler118_residual_b.py`
  54/54 PASS。内訳: 受理是正17件（継続形・レシーバ形・
  腕形・変位検査素通り）、化け是正1件、既存エラー優先・
  文脈優先12件、when腕外不変8件、バイト不変16件
  （ハッシュ照合込み）。
- 関連回帰38スイート全 exit 0（UNINTEGRATED の FAIL
  表示は従来どおり）:
  test_compiler89〜117_residual_b.py 全29スイート
  （33/33、42/42、33/33、41/41、56/56、56/56、60/60、
  50/50、66/66、78/78、72/72、50/50、108/108、
  104/104、92/92、64/64、88/88、116/116、125/125、
  147/147、74/74、116/116、122/122、113/113、54/54、
  65/65、79/79、112/112、88/88）、
  test_geometry_typing.py 51/51、test_fullpath.py 39/39、
  test_fullpath2.py 50/50、test_fullpath3.py 43/43、
  test_k06_when.py 71/71、test_k05_typecheck.py 154/154、
  test_fail7_f05.py 56/56、test_promotion_c05_f01.py
  123/123、test_promotion_d01.py 130/130。
  受け入れ31件には触れていないため合算・報告しない。
  統合回帰全体は統合担当の直列処理に委ねる。

## 変更ファイル

- `kit/patched/fullpath.py`（geometry_type_stage:
  メンバー/添字のみ継続の区別と when腕での `TH014`）
- `kit/patched/test_compiler118_residual_b.py`（新規）
- `reports/compiler118-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- when腕 Shift呼出へのメンバー/添字継続の素通り受理
  （腕の黙落・変位検査素通り、カンマ終端腕の `TH004`
  化け含む）は本弾で閉じた。
- メンバー参照形 `Baseline.AlignToGrid().Foo;` の
  `TH027` とセレクタ `.Foo` の `TH014`、`fv().Foo;` の
  `TH004` の振分け、when腕 Shift連鎖呼出の `TH001`、
  二重括弧形の `TH001` は、診断自体は出ており素通り
  ではないため従来どおり残す（振分けの裁定は別途）。
- plain350/358 の文面重なり、3.1節・TH023 登録説明の
  文面整合、DEPTH証明の残り等、従来の残FAILは継続
  する。
- UNINTEGRATED 3件ほか既知残FAIL（K04 性能保証なし・
  他書体未測定・臨界集合完全性未証明、K05 注釈なし
  素通り・型証明不能 WS[]・tz_* 最終値・保持上限超過・
  必須テーブル内容の構造不正の残り、K06 総命令数上限、
  K08 義務矛盾不在未証明・未裁定層、semantic71 Lean
  未確認、CFF/TTC/可変フォント未対応、DSIG 暗号検証
  なし、Python 3.14 以降・fontTools 4.46 未満未検証）
  は継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版と
  beta1 成果物は不変。serif系 TH067 は緩和していない。

## 統合担当への明記（仕様変更履歴118への追記文案）

> compiler118（系統B）: when腕 Shift呼出へのメンバー/添字
> 継続の素通り受理を是正した（compiler117残FAILの
> メンバー参照形・when腕Shift連鎖の実測で発見）。
> `when (ppem) { in 9..56 => VerticalPair.Leftmost.Inner.ShiftX(0.5.px).Foo; }`
> が受理され、腕が黙って落ちた生成バイト（whenなしと
> 同一）まで出ていた。`.Foo.Bar` / `[0]`、別名・raw_pt・
> ブロック腕形も同型で、変位引数の型・定数性・個数検査
> も素通りし、カンマ終端腕は `TH004` に化けていた。
> geometry_type_stage がメンバー/添字のみの継続を
> 継続なしと区別せず消費していたため、区別して when腕
> では非変位アクションとして既存 `TH014`（when腕
> `AlignToGrid().Foo;` と一致）とした（新規診断コード
> なし、when腕外の `TH027` / 値文脈 `TH104`、文脈優先と
> 既存エラー優先は不変）。正常入力の生成バイトは不変。
> 旧期待追随なし。メンバー参照形の振分け、when腕Shift
> 連鎖呼出の `TH001`、plain350/358 の文面重なり等は
> 残FAILとして維持する。
