# compiler121 残FAIL修正 系統B 報告

担当: compiler120残FAILの「メンバー参照形の診断振分け」
「when腕Shift連鎖呼出TH001」「plain350/358文面重なり」のうち、
安全側でない形を実測で選んで是正した。編集は kit/fullpath系
と本報告のみ（modify系・仕様・STATUS・統合報告・ga-leanに
触れていない。仕様変更履歴は統合担当、文案は末尾）。
統合・push・ZIPなし。GA・凍結・完了宣言はしていない。
serif系 TH067 の緩和なし。新規診断コードなし。正常入力の
生成バイトは不変。旧期待追随なし、期待緩和なし。

結論: 候補3件はいずれも診断自体は出ており素通りでは
なかったが、その近傍の Shift レシーバ形の実測で
raw_pt 別名経由の `unsafe(RawPoints)` 権限検査迂回が
見つかったため、そちらを選んだ。
`compute { val p = raw_pt(0); p.ShiftX(1.px); }` が
権限なしで受理され、unsafe(RawPoints) 付きと同一の
生成バイトまで出ていたのを既存 `TH007` とした。

## 仕様照合

- 2.5.2節・5.6.1節: `raw_pt(point_index)` の呼び出しには
  `unsafe(RawPoints)` が必須で、未指定は
  `TH007: UnsafeRawPointsRequired`。
- 3.6.1節: 由来メタデータは val エイリアス束縛を経ても
  失われず、診断優先順位は別名経由かどうかで変わらない。
  合法形式の変位（compute/制御内 Shift・for更新部）でも
  権限なしは `TH007`（文脈優先は `TH022` ＞ `TH032` ＞
  `TH056` ＞ `TH014` ＞ `TH007`、6.3節）。

## 実測（是正前）

- compute形: align済みグリフに上記 compute を足すと受理
  され font_bytes は972バイト（SHA-256先頭16桁
  `51e182b46f3d1589`、unsafe(RawPoints) 付きと同一）。
  if/else/while/for本体（976/976/980/1000バイト、いずれも
  unsafe付きと同一）、入れ子if、for更新部
  （compute内992バイト `25a56aa2ecd6fd53`、unsafe付きと
  同一）、別名連鎖 `val q = p;`、括弧束縛・括弧/二重括弧
  使用、`PointRef` 注釈、unsafe(フラグなし/他フラグ)内・
  使用側他フラグも同型で、頂点番号・変位量・軸の変更も
  生成に反映された。直接形は同じ文脈で `TH007`、
  グリフ直下の別名形も束縛時点で `TH007` だった。
- 根は raw_pt_stage が compute/control/when では raw_pt
  呼出自体の直後に Shift* がある場合だけ `TH007` と
  していたため、束縛と使用が分かれた別名形を見失って
  いたこと。
- 既に正しかった形: グリフ直下別名・直接形の `TH007`、
  静的使用 `p.AlignToGrid()` の `TH056`、メンバー
  `p.Foo` の `TH014`、`Selector` 注釈の `TH014`・
  `EdgeRef` 注釈の `TH104`、var/代入/tape形の `TH054`、
  未知名前 `TH010`、prep `TH022`、複合 `TH032`、
  when配置 `TH056`、未使用束縛の受理（既存期待）。

## 是正内容

`kit/patched/fullpath.py` のみ（raw_pt_stage）。

- `val` 束縛がちょうど `raw_pt(...)`（括弧・`PointRef`
  注釈・別名連鎖含む）の名前を追跡し、compute/control/
  when（for更新部含む）での Shift/ShiftX/ShiftY 使用を
  使用位置のフラグで判定して既存 `TH007` とする。
  ブロック内束縛はコピーで兄弟・ブロック後へ漏らさず、
  外側束縛は内側で見える。セレクタ等の再束縛は追跡を
  消す。
- 未使用束縛の既存受理、静的/メンバー使用の
  `TH056`/`TH014`、`Selector`/`EdgeRef` 注釈の
  `TH014`/`TH104`、var/代入形の `TH054`、文脈優先と
  名前・raw引数検査の既存優先は不変。Shift 引数の型・
  個数は直接形と同じく `TH007` が先行する形に揃った。
- 旧期待追随なし。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体 SHA-256 先頭16桁）:
alignのみ `9d2643200f39f2b7`、when腕 Shift
`3fd8f6b95c8d17da`、unsafe compute別名
`51e182b46f3d1589`、unsafe if別名 `51b7ffd17c52d855`、
unsafe while直接 `f54f0419b8aee3af`、unsafe for直接
`32f9b8874d63fdd9`、unsafe compute別名for更新部
`25a56aa2ecd6fd53`、束縛外・使用unsafe
`51e182b46f3d1589`、グリフ接頭unsafe別名
`51e182b46f3d1589`、セレクタ別名 `9d79eb94a82c7fbf`、
Contour別名 `82f4f3bc3944f91e`、Baseline別名
`fd99cf3e73a6047f`、未使用束縛 `9d2643200f39f2b7`、
兄弟compute同名セレクタ `9d79eb94a82c7fbf`。

## テスト

- 新規 `kit/patched/test_compiler121_residual_b.py`
  64/64 PASS。内訳: 別名形受理是正19件、既存エラー
  優先・文脈優先17件、バイト不変28件（ハッシュ照合込み）。
- 関連回帰41スイート全 exit 0（UNINTEGRATED の FAIL
  表示は従来どおり）:
  test_compiler89〜120_residual_b.py 全32スイート
  （33/33、42/42、33/33、41/41、56/56、56/56、60/60、
  50/50、66/66、78/78、72/72、50/50、108/108、
  104/104、92/92、64/64、88/88、116/116、125/125、
  147/147、74/74、116/116、122/122、113/113、54/54、
  65/65、79/79、112/112、88/88、54/54、56/56、53/53）、
  test_geometry_typing.py、test_fullpath.py、
  test_fullpath2.py、test_fullpath3.py、test_k06_when.py、
  test_k05_typecheck.py、test_fail7_f05.py、
  test_promotion_c05_f01.py、test_promotion_d01.py。
  受け入れ31件には触れていないため合算・報告しない。
  統合回帰全体は統合担当の直列処理に委ねる。

## 変更ファイル

- `kit/patched/fullpath.py`（raw_pt_stage:
  raw_pt 別名束縛の追跡と Shift 使用の `TH007`）
- `kit/patched/test_compiler121_residual_b.py`（新規）
- `reports/compiler121-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- raw_pt 別名経由 Shift の権限検査迂回（compute/制御
  本体・入れ子・for更新部・別名連鎖・括弧・注釈形の
  受理）は本弾で閉じた。
- メンバー参照形 `Baseline.AlignToGrid().Foo;` の
  `TH027` とセレクタ `.Foo` の `TH014`、`fv().Foo;` の
  `TH004` の振分け、when腕 Shift連鎖呼出の `TH001`、
  二重括弧形の `TH001` は、診断自体は出ており素通り
  ではないため従来どおり残す（振分けの裁定は別途）。
- 未使用 raw_pt 束縛の compute/control 受理は既存期待
  どおり残す（変位を伴わない形。束縛自体の権限要否は
  裁定が要るため本弾では触れていない）。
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

## 統合担当への明記（仕様変更履歴121への追記文案）

> compiler121（系統B）: raw_pt 別名経由 Shift の
> `unsafe(RawPoints)` 権限検査迂回を是正した
> （compiler120残FAILのメンバー参照形・when腕Shift連鎖・
> plain350/358 の近傍実測で発見）。
> `compute { val p = raw_pt(0); p.ShiftX(1.px); }` が
> 権限なしで受理され、unsafe(RawPoints) 付きと同一の
> 生成バイトが出ていた。if/else/while/for本体、入れ子、
> for更新部、別名連鎖、括弧・`PointRef` 注釈形も同型
> だった。raw_pt_stage が compute/control/when では
> raw_pt 呼出自体の直後に Shift* がある場合だけ
> `TH007` としていたため、束縛と使用が分かれた別名形を
> 見失っていた。`val` 束縛がちょうど `raw_pt(...)` の
> 名前を追跡し（ブロック内束縛は兄弟へ漏らさない）、
> Shift 使用を使用位置のフラグで判定して既存 `TH007`
> とした（新規診断コードなし、未使用束縛の既存受理、
> 文脈優先と既存エラー優先は不変）。正常入力の生成
> バイトは不変。旧期待追随なし。メンバー参照形の
> 振分け、when腕Shift連鎖呼出の `TH001`、plain350/358 の
> 文面重なり等は残FAILとして維持する。
