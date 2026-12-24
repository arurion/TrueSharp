# compiler120 残FAIL修正 系統B 報告

担当: compiler119残FAILの「メンバー参照形の診断振分け」
「when腕Shift連鎖呼出TH001」「plain350/358文面重なり」のうち、
安全側でない形を実測で選んで是正した。編集は kit/fullpath系
と本報告のみ（modify系・仕様・STATUS・統合報告・ga-leanに
触れていない。仕様変更履歴は統合担当、文案は末尾）。
統合・push・ZIPなし。GA・凍結・完了宣言はしていない。
serif系 TH067 の緩和なし。新規診断コードなし。正常入力の
生成バイトは不変。旧期待追随なし、期待緩和なし。

結論: 候補3件はいずれも診断自体は出ており素通りでは
なかったが、その近傍の Shift レシーバ形の実測で
raw_pt 変位の `unsafe(RawPoints)` 権限検査迂回が2形
見つかったため、そちらを選んだ。
括弧レシーバ `(raw_pt(0)).ShiftX(1.px);`（compute /
制御本体 / when腕）と for更新部
`for (var i: int = 0; i < 1; raw_pt(0).ShiftX(1.px)) { }`
が権限なしで受理され、unsafe(RawPoints) 付きと同一の
生成バイトまで出ていたのを既存 `TH007` とした。

## 仕様照合

- 5.5.2節・6.3節: `raw_pt(point_index)` の呼び出しには
  `unsafe(RawPoints)` が必須で、未指定は
  `TH007: UnsafeRawPointsRequired`。合法形式の変位
  （when腕・制御内 Shift）でも権限なしは `TH007`
  （文脈優先は `TH022` ＞ `TH032` ＞ `TH056` ＞ `TH014`
  ＞ `TH007`）。
- 5.1節: `ForUpdate` には動的幾何変位 Shift/ShiftX/ShiftY
  を書けるが、それは raw_pt の権限要件を免除しない。
  括弧で包んだレシーバも同じ変位である。

## 実測（是正前）

- 括弧形: align済みグリフに `compute { (raw_pt(0)).ShiftX(1.px); }`
  を足すと受理され font_bytes は972バイト（SHA-256先頭16桁
  `51e182b46f3d1589`、unsafe(RawPoints) 付きと同一）。
  if/while/for本体、when腕（1168バイト `cdc91044750c29d3`、
  unsafe付きと同一）・ブロック腕、二重括弧、頂点番号・
  変位量の変更も生成に反映された。非括弧形は同じ文脈で
  `TH007`、グリフ直下は括弧形も `TH007` だった。
- for更新部形: 上記 for文が受理され992バイト
  （`25a56aa2ecd6fd53`、unsafe(RawPoints) 付きと同一）。
  括弧形・二重括弧・入れ子for・compute内・if内・
  unsafe(フラグなし/他フラグ)内も同型で、頂点番号・
  変位量・軸の変更も生成に反映された。for本体・when腕の
  非括弧形は `TH007` だった。
- 根は raw_pt_stage の2点。(1) メソッド判定が
  `raw_pt(...)` の直後のトークンだけを見ており、グループ化
  括弧の `)` で Shift* を見失っていた（compute/control/
  when では Shift* の場合だけ `TH007` とする分岐のため、
  グリフ直下だけ偶然止まっていた）。(2) walk が for
  ヘッダ括弧を丸ごと読み飛ばし、更新部を走査していなかった。
- 既に正しかった形: グリフ直下・別名経由の `TH007`、
  for初期化 `TH001`・条件 `TH107`、更新部の裸raw・
  `.Foo` `TH014`・`.AlignToGrid()` `TH056`、未知名前
  `TH010`、prep `TH022`、複合 `TH032`、呼出引数
  `f(raw_pt(0)).ShiftX` の `TH059`（when腕 `TH014`）。

## 是正内容

`kit/patched/fullpath.py` のみ（raw_pt_stage）。

- メソッド判定で、raw_pt 呼出を包むグループ化括弧だけを
  読み飛ばして `.Shift/ShiftX/ShiftY` を見る。呼出引数形
  （直前の括弧が呼出括弧）は対象外で、既存の
  `TH059`/`TH014` は不変。
- for ヘッダは更新部（2つ目のトップレベル `;` 以降）だけを
  制御文脈として走査する。初期化・条件、裸/メンバー更新部、
  文脈優先（prep `TH022`・複合 `TH032`）は不変。
  引数検査等の既存エラーとの優先は、非括弧形・制御本体と
  同じ診断順序に揃う（未知名前 `TH010` 等が先行する形は
  そのまま）。
- 旧期待追随なし。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体 SHA-256 先頭16桁）:
alignのみ `9d2643200f39f2b7`、when腕 Shift
`3fd8f6b95c8d17da`、unsafe raw `51e182b46f3d1589`、
unsafe compute 括弧raw `51e182b46f3d1589`、
unsafe when 括弧raw `cdc91044750c29d3`、
unsafe for更新部 raw `25a56aa2ecd6fd53`、
for更新部セレクタ Shift `3484e648cbd5008a`、
compute 括弧セレクタ Shift `fd99cf3e73a6047f`、
when 括弧セレクタ Shift `3fd8f6b95c8d17da`。

## テスト

- 新規 `kit/patched/test_compiler120_residual_b.py`
  53/53 PASS。内訳: 括弧形受理是正11件、for更新部形
  受理是正9件、既存エラー優先・文脈優先15件、
  バイト不変18件（ハッシュ照合込み）。
- 関連回帰40スイート全 exit 0（UNINTEGRATED の FAIL
  表示は従来どおり）:
  test_compiler89〜119_residual_b.py 全31スイート
  （33/33、42/42、33/33、41/41、56/56、56/56、60/60、
  50/50、66/66、78/78、72/72、50/50、108/108、
  104/104、92/92、64/64、88/88、116/116、125/125、
  147/147、74/74、116/116、122/122、113/113、54/54、
  65/65、79/79、112/112、88/88、54/54、56/56）、
  test_geometry_typing.py、test_fullpath.py、
  test_fullpath2.py、test_fullpath3.py、test_k06_when.py、
  test_k05_typecheck.py、test_fail7_f05.py、
  test_promotion_c05_f01.py、test_promotion_d01.py。
  受け入れ31件には触れていないため合算・報告しない。
  統合回帰全体は統合担当の直列処理に委ねる。

## 変更ファイル

- `kit/patched/fullpath.py`（raw_pt_stage:
  括弧レシーバのメソッド判定と for更新部の走査）
- `kit/patched/test_compiler120_residual_b.py`（新規）
- `reports/compiler120-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- raw_pt 変位の権限検査迂回（括弧レシーバ形の
  compute/制御/when 受理、for更新部形の受理）は
  本弾で閉じた。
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

## 統合担当への明記（仕様変更履歴120への追記文案）

> compiler120（系統B）: raw_pt 変位の
> `unsafe(RawPoints)` 権限検査迂回を是正した
> （compiler119残FAILのメンバー参照形・when腕Shift連鎖・
> plain350/358 の近傍実測で発見）。括弧レシーバ
> `(raw_pt(0)).ShiftX(1.px);`（compute/制御本体/when腕）と
> for更新部 `for (...; raw_pt(0).ShiftX(1.px))` が権限なしで
> 受理され、unsafe(RawPoints) 付きと同一の生成バイトが
> 出ていた。raw_pt_stage のメソッド判定がグループ化括弧で
> Shift* を見失い、walk が for ヘッダを読み飛ばしていたため、
> グループ化括弧の読み飛ばしと for更新部の走査で既存
> `TH007` とした（新規診断コードなし、文脈優先と既存
> エラー優先は不変）。正常入力の生成バイトは不変。
> 旧期待追随なし。メンバー参照形の振分け、when腕Shift
> 連鎖呼出の `TH001`、plain350/358 の文面重なり等は
> 残FAILとして維持する。
