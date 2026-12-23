# コンパイラ compiler104 系統A 報告（2026-12-24）

残FAIL「`cap_height_ref` の `cmap`・`glyf` 欠落・
実体 None 時と `extract_outline` の `glyf` 欠落・
実体 None 時の未捕捉 KeyError（対象限定入口）」を
是正した。対象限定入口（`extract_outline`・
`cap_height_ref`）が結果の決定に必要なテーブル
（`extract_outline` の `glyf`、`cap_height_ref` の
`cmap` と H が写る場合の `glyf`、`head.yMax`
フォールバック時の `head`）の欠落・実体 None を、
全入口の必須テーブル判定と同一文面の既存コード
`TH070`（新規診断なし）で、実体化で None が
置き換わる前に止める。不要なテーブルの欠落・
実体 None（`extract_outline` の `cmap` 欠落、
H 不在時の `glyf`、H の輪郭が読める場合の `head`、
任意テーブル実体 None）と WOFF 読込形・lazy
未実体化・stub 辞書形の既存受理は維持する。
正常入力バイトは不変、誤拒否は追加していない。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか
既知残FAILは未解消（FAIL表示を維持）。仕様変更
履歴104・統合回帰・ZIP・pushは統合担当が直列実施
する。仕様・STATUS・統合報告・kit系・ga-leanには
触れていない。serif系TH067緩和はユーザー裁定が
必要なため触れていない。受け入れ31件は分母分離の
ため統合報告側で単独実行する。

## 候補比較と選定理由

- 候補例の未知版 `OS/2` の生バイト保持は、将来版の
  欄構成を現行の意味論で閉じると保持出力を壊し得る、
  意味が定まる保持形であるため既存受理を維持し
  残FAILとして残した（compiler99・102・103 の
  境界どおり）。
- `cap_height_ref`・`extract_outline` の欠落・
  実体 None は compiler103 系統A報告に実測記録が
  あり、対象限定入口の既存受理境界
  （`extract_outline` の `cmap` 欠落受理、WOFF
  読込形受理）と一体で扱うよう引き継がれていた。
  本弾は「結果の決定に必要なテーブルだけを要求し、
  不要なテーブルの欠落・実体 None は既存受理を
  維持する」境界で是正した。`cmap` 欠落を H 不在
  として `head.yMax` へフォールバックさせる形は、
  構造として壊れた入力を黙って隠すことになり、
  H グリフ辞書欠落を TH070 とする compiler87・88
  の境界と食い違うため採らなかった（Unicode cmap
  を持たない正当な形のフォールバックは compiler86
  のまま維持）。

## 実測（是正前）

- 3グリフ合成フォントの構築形・reader 残存形・
  lazy 形で測った。`extract_outline` は `glyf`
  欠落・実体 None で未捕捉 KeyError、
  `cap_height_ref` は `cmap`・`glyf` 欠落・
  実体 None で未捕捉 KeyError だった。
  `head.yMax` フォールバック時（H 不在・H 空輪郭）
  の `head` 欠落・実体 None も未捕捉 KeyError
  だった。
- reader が残る実体 None 形・lazy 実体 None 形では、
  `cmap`・`glyf`・`head` の None が入口内で生
  バイト列から黙って復活して受理された（構築形では
  未捕捉 KeyError。実体化の有無で結果が変わる。
  compiler102・103 と同形）。
- WOFF 読込形（実体化済み・lazy）でも正常形は
  受理、`cmap` 欠落は `extract_outline` 受理・
  `cap_height_ref` 未捕捉 KeyError、`glyf` 欠落は
  両入口未捕捉 KeyError で、sfnt 形と同一だった。
- 不要なテーブルの欠落・実体 None は従来どおり
  受理された（`extract_outline` の `cmap`・
  `head`・`post`・`maxp`・`hmtx`・`loca`、
  `cap_height_ref` で H の輪郭が読める場合の
  `head`・`post` 等、H 不在時の `glyf`、任意
  テーブル `GSUB` 実体 None）。これらは既存受理
  として維持した。
- `cmap` 実体そのものの構造不正（`cmap.tables`
  が None の形で `cap_height_ref` が未捕捉
  TypeError）は必須テーブル内容の構造不正全般の
  残FAILとして維持する。`extract_outline` の
  範囲外 gid（未捕捉 IndexError）・負 gid（末尾
  グリフ受理）も本弾の対象外で残FAILとして維持
  する。

## 是正内容

- `modify/generate.py` に `_require_table` を
  新設した。実体 None（`tables` 辞書の値が None。
  stub 辞書形は除く）は「必須テーブル {tag} の
  実体が None で構造として読めない」、欠落は
  「必須テーブル {tag} がない」の既存 `TH070`
  （新規診断なし、全入口の必須テーブル判定と
  同一文面）で止める。lazy 未実体化（reader に
  項目がある形）は実体化せず受理する。
- 判定は生 post 判定の後、実体化・復活が起きる
  アクセスの前に行う。`extract_outline` は
  `glyf`、`cap_height_ref` は `cmap` を入口で、
  H が写る場合に `glyf` を、フォールバック時に
  `head` を要求する。複合形の優先順は
  `cap_height_ref` の決定順（cmap → glyf → head）
  で、`extract_outline` では `glyf` 欠落・
  実体 None がグリフ順導出より先に立つ。
- 正常入力バイトは不変である（合成正常入力の
  `modify_source` 出力ハッシュ
  `673015a6643118e7…`、DejaVuSans Modify Align の
  出力ハッシュ `a44655de8212…` は compiler83〜103
  と一致）。システムフォント1,849ファイル
  （TTC 4件は読込対象外、残り1,845件）を lazy で
  `cap_height_ref` と `extract_outline(font, 1)` に
  通し、`cap_height_ref` は1,845件全件受理、
  `extract_outline` は受理119件・既存診断
  （TH069 輪郭数0 1,721件・TH032 複合4件・
  TH070 1件は `glyf` を持たない NotoColorEmoji の
  従来非対応形）で、未捕捉例外0件・誤拒否の追加
  なしだった。
- 旧期待追随はない。既存テストに本判定で落ちる
  受理期待は無かった（関連回帰全て PASS）。

## テスト

- 新規 `modify/test_compiler104_residual_a.py`
  92/92 PASS（分母は本スイート92件のみ）。必要な
  テーブルの欠落・実体 None（構築形・reader 残存形・
  lazy 形、拒否で復活なしを含む）、フォールバック時
  `head`、複合形の優先順2件、不要テーブルの既存
  受理（`extract_outline` の `cmap` 欠落ほか
  `head`・`post`・`maxp`・`hmtx`・`loca`、H 不在時
  `glyf`、`GSUB` 実体 None）、正常形3形、lazy
  未実体化、stub 3件、WOFF 正常形・欠落・実体 None
  （実体化済み・lazy）、実フォント5件
  （DejaVuSans・LiberationSerif・DejaVuSansMono・
  NotoMono・Sazanami）の extract (H)・cap 受理、
  NotoColorEmoji の extract TH070・cap フォール
  バック受理、出力バイト不変2件を含む。
- 関連回帰は下記のとおり実行し全て PASS（分母は
  各スイート単独、合算しない）:
  `modify/test_compiler89_residual_a.py` 73/73、
  90残A 93/93、91残A 81/81、92残A 68/68、93残A
  77/77、94残A 109/109、95残A 71/71、96残A
  110/110、97残A 123/123、98残A 153/153、99残A
  206/206、100残A 286/286、101残A 90/90、102残A
  113/113、103残A 111/111、104残A 92/92
  （本スイート）、k05_modify_api 110/110、
  test_modify 74/74、integration 23/23、
  integration2 39/39、integration3 31/31、
  integration4 38/38、integration5 75/75、
  k06_modify 56/56、round8_fullpath exit 0、
  compiler25_dsig 37/37、compiler9_save_perf
  exit 0、compiler62_k05 31/31、63 30/30、64
  31/31、65 25/25、66 41/41、67 40/40、68 75/75、
  69 56/56、70 68/68、71 69/69、72 66/66、
  73_k05a 148/148、73_k05b 54/54、74_k05a
  150/150、74_k05b 57/57、75_k05a 94/94、75_k05b
  45/45、76_k05a 102/102、76_k05b 49/49、77_k05a
  95/95、77_k05b 60/60、78_k05a 79/79、78_k05b
  81/81、79_k05a 51/51、79_k05b 68/68、80_k05a
  104/104、80_k05b 60/60、81_k05a 64/64、81_k05b
  65/65、82_k05a 54/54、82_k05b 78/78、83_k05a
  54/54、83_k05b 50/50、84_k05a 48/48、84_k05b
  36/36、85_k05a 61/61、85_k05b 35/35、86_k05a
  73/73、86_k05b 43/43、87_k05a 87/87、87_k05b
  64/64、88_k05a 96/96、88_k05b 44/44
  （70スイート全 exit 0）。

## 仕様・文書（統合担当への明記）

- 仕様変更履歴104に、対象限定入口
  （`extract_outline`・`cap_height_ref`）が結果の
  決定に必要なテーブル（`extract_outline` の
  `glyf`、`cap_height_ref` の `cmap` と H が写る
  場合の `glyf`、`head.yMax` フォールバック時の
  `head`）の欠落・実体 None が既存コード `TH070`
  （新規診断なし、全入口の必須テーブル判定と
  同一文面）になることを明記すること。従来は
  未捕捉 KeyError、reader 残存の実体 None は黙って
  復活して受理されたこと、不要なテーブルの欠落・
  実体 None（`extract_outline` の `cmap` 欠落等）・
  WOFF 読込形・lazy 未実体化・stub 辞書形の既存
  受理、正常入力バイト不変、旧期待追随なしも
  併記すること。

## 変更ファイル

- `modify/generate.py`（`_require_table` 新設と
  対象限定2入口への判定追加のみ）
- `modify/test_compiler104_residual_a.py`（新規）
- `reports/compiler104-residual-a.md`（本報告）

## 残FAIL

- 必須テーブル内容の構造不正全般の残り（未知版
  `OS/2` の生バイト保持、実体化前に落ちた末尾
  バイト、実体化前に落ちた format 1 langTag の
  ように実体化形と区別できない形、再導出名と
  一致する内部名の形式3.0への変更形（正規の
  形式3.0と区別できず名前も保持される既存受理）、
  宣言を消し切った WOFF 由来形・`sfntVersion` を
  対応値へ書き換えた形、生 `post` の欄・内容
  そのものが落ちた構築形、`cmap` 実体そのものの
  構造不正（`cmap.tables` が None の形等）、
  予約フラグビット・scale 0・特異な2x2・
  OVERLAP 両立て等の意味が定まる保持形、
  パディング配分の範囲内で境界をずらした形、
  区間が偶然有効な別グリフとして読める形、
  予約欄非ゼロ・caret 0/0 等の意味が定まる
  保持形）、`extract_outline` の範囲外 gid
  （未捕捉 IndexError）・負 gid（末尾グリフ受理）、
  後方ジャンプ越し保持状態、上界証明不能な
  動的添字/点番号、非単点 FDEF ID、CVT 規範の
  本文明記、注釈なし素通り（意図的維持）、
  UNINTEGRATED 3件。
- GA・凍結・完了宣言なし。rc64凍結版は不変。
