# compiler119 残FAIL修正 系統B 報告

担当: compiler118残FAILの「メンバー参照形の診断振分け」
「when腕Shift連鎖呼出TH001」「plain350/358文面重なり」のうち、
安全側でない形を実測で選んで是正した。編集は kit/fullpath系
と本報告のみ（modify系・仕様・STATUS・統合報告・ga-leanに
触れていない。仕様変更履歴は統合担当、文案は末尾）。
統合・push・ZIPなし。GA・凍結・完了宣言はしていない。
serif系 TH067 の緩和なし。新規診断コードなし。正常入力の
生成バイトは不変。旧期待追随なし、期待緩和なし。

結論: メンバー参照形 `Baseline.AlignToGrid().Foo;` は
`TH027`、when腕Shift連鎖呼出は `TH001` で診断自体は出て
いたが、その実測で when腕の値返却ユーザー関数呼出結果を
レシーバとする Shift 形に素通り受理が見つかったため、
そちらを選んだ。
`when (ppem) { in 9..56 => f(1).ShiftX(1.px); }`
（`f` は int 返却）が受理され、レシーバ・メソッド・変位が
すべて黙って落ちた生成バイトまで出ていたのを既存
`TH014` とした。

## 仕様照合

- 5.4節: 合法配置された `WhenAction` 内で幾何変位以外の
  操作を記述した場合は `TH014: InapplicableSelectorMethod`
  （`when` 自体の不正配置では `TH022` / `TH032` / `TH056`
  が先行）。when腕のアクションは単一の
  Shift/ShiftX/ShiftY 変位だけであり、スカラー呼出結果は
  `EdgeRef`/`PointRef` ではないため `TH014`
  （既存の when腕 `fv().ShiftX(1.px);`（void呼出）・
  `x.ShiftX(1.px);`・`1.ShiftX(1.px);` の `TH014` と同じ
  振分け）。
- 3.3節: 非セレクタ型へのメンバーアクセスは `TH059`。
  when腕外の `f(1).ShiftX(1.px);` の `TH059` は不変で、
  when腕内だけ非変位アクションの `TH014` が立つ。

## 実測（是正前）

- 再現: align済みグリフに上記 when腕を足すと受理され、
  font_bytes は1000バイト（SHA-256先頭16桁
  `aa405eb46e9e1749`）。ShiftX/ShiftY/Shift の別、変位量
  （`1.px`/`2.px`/`0.px`）、レシーバ引数（`f(1)`/`f(2)`）
  のいずれを変えても生成バイトは同一で、腕全体が生成から
  落ちていた（正常な when腕 Shift は1360バイト
  `3fd8f6b95c8d17da`）。
- 同型: bool/px/funits 返却、入れ子呼出 `f(f(1))`、
  中間メンバー `f(1).Foo.ShiftX` / `.Foo().ShiftX` /
  `.length.ShiftX`、継続 `.Foo` / `.ShiftX(...)` / `[0]`、
  ブロック腕内（正常Shiftと併記でも該当分だけ落ちる）、
  セミコロンなし腕、unsafe内 when、他範囲腕。レシーバ
  引数の型（`f(1.px).ShiftX`）・変位引数の型
  （`ShiftX(1)`）・定数性（`ShiftX(ppem)`）・個数
  （`ShiftX()`）の検査も一緒に素通りしていた。カンマ終端
  腕だけは幾何Checkerの `TH004` に化けていた。
- 根は、geometry_type_stage の process_call が呼出結果
  レシーバを void の場合だけ `TH014` とし、非void結果は
  型段階の `TH059` に委ねていたが、型段階は when腕文を
  見ず、when変位走査もこの形に一致しなかったこと。
- 既に正しかった形: グリフ直下・compute・宣言の
  `f(1).ShiftX;` `TH059`、when腕 `fv().ShiftX;` /
  `f(1).AlignToGrid();` / `f(1).Foo();` `TH014`、
  `(f(1)).ShiftX;` `TH058`、未知名前 `TH010`、引数個数
  `TH016`、未定義関数 `TH057`、腕構文 `TH001`、
  prep `TH022`、compute内配置 `TH056`、複合 `TH032`。

## 是正内容

`kit/patched/fullpath.py` のみ（geometry_type_stage）。

- process_call の呼出結果レシーバ判定で、when腕の中では
  返却型によらず既存 `TH014` とする（カンマ終端腕も文
  として扱い、`TH004` 化けも是正）。when腕外は従来どおり
  非void結果の `TH059` に任せる。引数個数不一致は従来
  どおり `TH016` に任せ、文脈優先と既存エラー優先は、
  早期return（非変位メソッド・配置）と診断phase順
  （名前 `TH010`・腕構文 `TH001`・未定義関数 `TH057` が
  先行）で維持される。ctx span は付けず、腕内の
  `TH010` を落とさない。
- 旧期待追随なし。

## 正常入力バイト不変

是正前実測と一致（生成フォント全体 SHA-256 先頭16桁）:
alignのみ `9d2643200f39f2b7`、when腕 Shift
`3fd8f6b95c8d17da`、when腕 Baseline.ShiftY
`b4517abd82b2c2e1`、compute内 f 呼出 `83d8b34fbb0ee6f8`、
別名経由 when腕 `3fd8f6b95c8d17da`、グリフ直下 Shift
`fd99cf3e73a6047f`、ブロック腕2変位（警告 `TH203`）
`89a4d64fc1a5101c`。

## テスト

- 新規 `kit/patched/test_compiler119_residual_b.py`
  56/56 PASS。内訳: 受理是正16件（返却型・レシーバ形・
  継続形・腕形）、化け是正1件、引数検査素通り4件、
  既存エラー優先・文脈優先15件、when腕外不変6件、
  バイト不変14件（ハッシュ照合込み）。
- 関連回帰39スイート全 exit 0（UNINTEGRATED の FAIL
  表示は従来どおり）:
  test_compiler89〜118_residual_b.py 全30スイート
  （33/33、42/42、33/33、41/41、56/56、56/56、60/60、
  50/50、66/66、78/78、72/72、50/50、108/108、
  104/104、92/92、64/64、88/88、116/116、125/125、
  147/147、74/74、116/116、122/122、113/113、54/54、
  65/65、79/79、112/112、88/88、54/54）、
  test_geometry_typing.py、test_fullpath.py、
  test_fullpath2.py、test_fullpath3.py、test_k06_when.py、
  test_k05_typecheck.py、test_fail7_f05.py、
  test_promotion_c05_f01.py、test_promotion_d01.py。
  受け入れ31件には触れていないため合算・報告しない。
  統合回帰全体は統合担当の直列処理に委ねる。

## 変更ファイル

- `kit/patched/fullpath.py`（geometry_type_stage:
  when腕の呼出結果レシーバ Shift を `TH014`）
- `kit/patched/test_compiler119_residual_b.py`（新規）
- `reports/compiler119-residual-b.md`（本報告）

ZIP・push は行っていない。

## 残FAIL

- when腕の値返却ユーザー関数呼出結果をレシーバとする
  Shift/ShiftX/ShiftY の素通り受理（レシーバ・メソッド・
  変位の黙落、引数検査素通り、カンマ終端腕の `TH004`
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

## 統合担当への明記（仕様変更履歴119への追記文案）

> compiler119（系統B）: when腕の値返却ユーザー関数呼出
> 結果をレシーバとする Shift/ShiftX/ShiftY の素通り受理を
> 是正した（compiler118残FAILのメンバー参照形・when腕
> Shift連鎖の実測で発見）。
> `when (ppem) { in 9..56 => f(1).ShiftX(1.px); }`
> （`f` は int 返却）が受理され、レシーバ・メソッド・
> 変位のいずれを変えても同一の生成バイト（腕が黙って
> 落ちたもの）が出ていた。bool/px/funits 返却、入れ子
> 呼出、中間メンバー・継続形、ブロック腕形も同型で、
> レシーバ・変位の引数検査も素通りし、カンマ終端腕は
> `TH004` に化けていた。geometry_type_stage が呼出結果
> レシーバを void の場合だけ `TH014` とし非void結果を
> when腕文を見ない型段階の `TH059` に委ねていたため、
> when腕では返却型によらず非変位アクションとして既存
> `TH014`（when腕 `fv().ShiftX` と一致）とした（新規
> 診断コードなし、when腕外の `TH059`、文脈優先と既存
> エラー優先は不変）。正常入力の生成バイトは不変。
> 旧期待追随なし。メンバー参照形の振分け、when腕Shift
> 連鎖呼出の `TH001`、plain350/358 の文面重なり等は
> 残FAILとして維持する。
