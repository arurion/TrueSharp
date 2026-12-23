# compiler87 残FAIL修正 系統B 報告

担当: 形の壊れた展開済みグリフ（非整数の輪郭数、名前の読めない
コンポーネント等）が計画段を受理し `apply_modify` 後段で未捕捉例外に
なり得る形、および循環複合グリフが受理されたままの形
（compiler86 残FAIL）。

結論: 安全側でない既存受理を実測で特定し、区別できる形はすべて
既存診断コード TH070（新規診断コードなし）で、部分変更前に全直接
入口（`open_input` / `plan_bases` / `make_plan` / `apply_modify`、
`modify_file` は `open_input` 経由）で停止するよう是正した。
正常入力の出力バイト不変と、既存受理の維持を確認した。
GA・凍結・完了宣言はしていない。serif 系 TH067 の緩和なし。
rc64 凍結版は不変。

## 是正前の実測

作業用プローブで、計画段受理後に後段で落ちる／黙って壊れる形と、
受理・出力されていた平坦化不能形を測った。

- 循環複合: ファイル形の相互循環 A<->B、自己循環 B->B、
  A->B->C->A は全入口受理され、出力も生成されていた。
  欠落コンポーネント名はファイル保存自体が fontTools の
  ValueError になるため実ファイル形としては作れず、展開済み
  構築形と生 gid 範囲外形で測った。生複合の gid 範囲外は
  適用段で未捕捉 IndexError、生データ切断複合は未捕捉
  struct.error だった。
- 展開済み構築形: `numberOfContours='x'` は計画受理・適用で
  TypeError、`1.0`・`None` は保存で struct.error、`True` は
  1 として黙って出力。属性欠落・グリフ実体 `None`・
  `object()`・文字列は計画段自体が未捕捉 AttributeError。
  輪郭数 -1 で components 欠落も未捕捉 AttributeError。
- endPts の文字列・非整数・bool・件数違い・空・減少・座標数
  超過は、保存時例外か読戻し不能な出力。coordinates が
  list・None・文字列、座標 NaN/inf、int16 デルタ超過、
  flags 欠落・件数違い・値 256 以上は後段例外。
- bbox 非整数・欠落・int16 範囲外は後段例外。ただし
  `xMin=40000` は保存時再計算で直る場合があり
  `xMin=-40000` は落ちる非対称性があったため、欄型として
  一律 int16 整数を要求する判断にした。
- components が None・文字列・要素 None/object、コンポーネント
  名が list・None・int・空・欠落名・属性欠落は後段例外または
  保存時 ValueError。コンポーネント flags 非整数・uint16 超過、
  x/y 非数・NaN・int16 超過、firstPt/secondPt 非整数・負・
  uint16 超過、transform 型不正・NaN・F2DOT14 範囲外は後段例外。
- scale フラグだけあって transform が無い形は scale が黙って
  落ちて出力。xy とアンカー点の併存は一方が黙って落ち、
  どちらも無い形は保存時 AttributeError。
- 生データと展開済み属性の併存、輪郭数0に座標・コンポーネント
  が付いた形、単純に components、複合に座標等は黙って落ちるか
  後段例外。program が文字列・None・整数は計画段で未捕捉
  AttributeError。生 endPts 減少は受理・出力。生 scale 系
  フラグ複数立てはファイル形では既存 TH070 だったが構築形では
  素通りしていた。
- システムフォント実測: glyf フォント全 1,830,636 グリフで
  endPts 減少 0 件、複合 1,160,574 要素で予約フラグ
  （0xE000）0 件。循環・欠落の実在形は確認されなかった。

## 是正内容

`modify/modify_proto.py` に `_check_glyph_structure(font)` と、
生単純・輪郭数0グリフ検証成功キャッシュ
`_GLYPH_RAW_OK_CACHE`（上限 16,384 件でクリア）を追加し、
4 入口すべてで、構造不正 TH070 群の最後・実態超過 TH063 判定の
直前に呼ぶよう組み込んだ。グリフ順の導出を post/maxp の生検査
より後に置くのは、導出失敗時の部分実体化が後段の既存 TH070
診断（post 形式・maxp 長等）を壊すためである（compiler72/73a
回帰で実測し、この順序に直した）。グリフ順が証明できない形は
順導出失敗の原因である既存 TH070 判定へ委ねる（compiler84 の
境界と同形）。

判定内容:

- glyf 欠落、glyphs が辞書でない、順のグリフが辞書に無い形は
  TH070。
- 生データ形: data がバイト列でない形は TH070。生データと
  展開済み属性の併存は、輪郭数・bbox が生ヘッダと一致する
  場合のみ許し、座標・コンポーネント・program 等の併存や
  不一致は TH070。空データ・全ゼロの短いデータは空として
  受理、ヘッダ長未満の非ゼロは TH070。輪郭数 -2 以下は
  TH070（compiler84 と同境界）。複合はコンポーネント列の
  切断、参照 gid 範囲外、scale 系フラグ複数立て、命令列切断、
  末尾非ゼロバイトを TH070 とし、参照名列を循環検出へ渡す。
  単純は endPts 切断・単調非減少違反、命令列・フラグ列・
  座標列の切断、フラグ過剰、末尾非ゼロを TH070。輪郭数0は
  instructionLength 欠落・命令列切断・末尾非ゼロを TH070。
- 展開済み形: `numberOfContours` が整数でない（bool 含む）・
  欠落・-2 以下は TH070。bbox 4 欄は、輪郭数0では欠落可だが
  存在すれば、他では必須で、int16 の整数（bool 不可）でなければ
  TH070。program が存在すれば `getBytecode()` がバイト列を
  返す形でなければ TH070。輪郭数0に非空の
  endPts/coordinates/flags/components が付いた形は TH070。
  単純形は components 非空併存、endPts の型・件数・単調非減少・
  非負整数性、coordinates が `GlyphCoordinates` でない形、
  座標件数と endPts 末尾の不一致、flags の型・件数・バイト
  範囲、座標の有限性、丸め後デルタの int16 範囲を検証し、
  違反は TH070。複合形は座標等の非空併存、components が
  空でない列でない形、参照名が文字列でない・グリフ順に無い形、
  flags が uint16 整数でない形、xy とアンカーの併存・両方
  欠落、x/y が有限数で丸め後 int16 に収まらない形、
  firstPt/secondPt が uint16 整数でない形、scale フラグのみで
  transform が無い形、transform が F2DOT14 範囲
  （-2 以上 2 未満）の 2x2 有限数行列でない形を TH070。
- 最後に参照グラフを反復 DFS で走査し、自己循環・相互循環・
  長さ3以上の循環を TH070 とする。診断メッセージには循環
  経路を含める。
- 診断優先順は構造不正 TH070 群の一部として TH063 より先。
  要素数 65,536 の自己循環・欠落・名前不能形も TH070 が先に
  立つ。循環＋輪郭数0命令は TH070 が TH069 より先。
  計画後に循環へ差し替えた形は `apply_modify` で TH070 となり、
  maxp と fpgm に部分変更が無いことをテストで確認した。

## 平坦化不能形を止める根拠と疑い直す条件

根拠: 複合の展開後点数・輪郭数・深さと bbox 実態は、参照
グラフが有限 DAG で参照先が全て存在して初めて定まる。循環・
欠落では実態が定まらず、宣言保持・頭打ち・部分計上のどれへ
寄せても maxp・bbox が実態を包含する保証が失われる。したがって
修復せず、構造として読めない入力として既存コード TH070 で
止める。この根拠は `_check_glyph_structure` の docstring にも
明記した。

疑い直す条件: 循環・欠落を保持したまま平坦化実態を証明する
代替意味論（例: 循環を空として扱う規範）が仕様へ明記された
場合、または実在フォントに循環・欠落複合が正当な形として
存在する実測が出た場合。その場合は TH070 化を見直し、代替
意味論での実態証明と出力保持を改めて設計する。

## 既存受理の維持（誤拒否追加なし）

次は既存受理として維持し、テストで確認した。

- 空グリフ・輪郭数0（bbox 欠落可。手作業 program は保存されず
  数えない既存境界 round5 と、埋め込み命令保持形を含む）。
- 単純・複合・菱形複合・空コンポーネント参照。
- 空輪郭（endPts 同値。compiler85/86 の輪郭数境界形で使われて
  いたため維持。endPts は単調非減少を要求し、減少のみ止める）。
- float 座標、float の x/y（保存時丸めで意味が定まる）。
- transform だけあって scale フラグが無い形（保存時にフラグが
  定まる）、アンカー形。
- tuple/array 形 endPts、list/tuple/array/bytes 形 flags。
- 予約フラグビット（保持される）、アンカー点番号範囲外
  （残FAILとして維持）、グリフ順に無い余分な glyf 辞書項目。
- 生データと一致する輪郭数・bbox 属性の併存。
- ちょうど 65,535 点/輪郭/要素（TH063 判定の担当）。

座標件数と endPts が食い違う形は構造不正として止めるため、
compiler86 テストの座標境界形は endPts を座標件数へ合わせる
整合形へ直した（65,536 点 TH063・65,535 点受理の境界自体は
維持）。

## 生成バイト不変の根拠

正常形の出力ハッシュが compiler86 と一致することを新規テストで
確認した: 空 Payload `c3195a2fe4364187`、グリフ命令 Payload
`6552a90b2b9dfcc1`、空コンポーネント複合 `a02e07ea1146a61a`、
DejaVuSans 空 Payload `652b1e806056e81e`（いずれも先頭16桁）。
DejaVuSans の `modify_file` 所要は約 1.8〜2.1 秒で、是正前
（約 1.7〜1.9 秒）と同程度だった。

## テスト結果（分母分離）

新規: `modify/test_compiler87_k05b.py` 64/64 PASS。
実ファイル形の循環・自己循環・長さ3循環・範囲外 gid・endPts
減少・scale フラグ複数立て・要素 65,536 自己循環が全5入口
TH070・出力なし・入力不変であること、正常形ハッシュ不変、
菱形複合・空輪郭・アンカー点番号範囲外・予約フラグビットの
受理、展開済み構築形の壊れた形の TH070 化と正常構築形の受理、
TH070 > TH069 の優先順、計画後差し替え循環の部分変更なしを
含む。

関連回帰（各スイート分母を分けて記載。受け入れ31件は触れて
いないため合算・報告しない）:

- 旧期待追随した4件: compiler58 37/37、compiler59 38/38、
  compiler85_k05b 35/35、compiler86_k05b 43/43。
- 系統Aとの相互影響: compiler87_k05a 87/87、
  compiler84_k05a 48/48、compiler85_k05a 61/61、
  compiler86_k05a 73/73、compiler73_k05a 148/148、
  compiler74_k05a 150/150、compiler75_k05a 94/94、
  compiler76_k05a 102/102、compiler77_k05a 95/95、
  compiler78_k05a 79/79、compiler79_k05a 51/51、
  compiler80_k05a 104/104、compiler81_k05a 64/64、
  compiler82_k05a 54/54、compiler83_k05a 54/54。
- 構造不正系近接: compiler56 26/26、compiler57 30/30、
  compiler62 31/31、compiler63 29/29、compiler64 31/31、
  compiler65 25/25、compiler66 41/41、compiler67 40/40、
  compiler68 75/75、compiler69 56/56、compiler70 68/68、
  compiler71 69/69、compiler72 66/66、compiler73_k05b 54/54、
  compiler74_k05b 57/57、compiler75_k05b 45/45、
  compiler76_k05b 49/49、compiler77_k05b 60/60、
  compiler78_k05b 81/81、compiler79_k05b 68/68、
  compiler80_k05b 60/60、compiler81_k05b 65/65、
  compiler82_k05b 78/78、compiler83_k05b 50/50、
  compiler84_k05b 36/36。
- その他: compiler48 19/19、compiler50 25/25、
  compiler51 50/50、round5_zero_contour 25/25、
  compiler25_dsig exit 0（分母表示なし）。
- 基本・統合系: test_modify 74/74、test_integration 23/23、
  test_integration2 39/39、test_integration3 31/31、
  test_integration4 38/38、test_integration5 75/75、
  test_k05_modify_api 110/110、test_storage_plan 39/39。

回帰途中で見つけて直した競合は2件: (1) 輪郭数0への手作業
program は round5 の明示境界（数えず落とす）だったため既存
受理として維持した。(2) グリフ順導出の早期実行が post/maxp の
部分実体化を起こし、compiler72（post 形式）・compiler73a
（maxp 長）の既存 TH070 診断を壊していたため、判定位置を
TH070 群の最後・TH063 直前へ移した。

## 変更ファイル

本来の編集可能ファイル:

- `modify/modify_proto.py`（`_check_glyph_structure` 追加と
  4 入口への組み込み）
- `modify/test_compiler87_k05b.py`（新規）
- `reports/compiler87-residual-b.md`（本報告）

旧期待追随（是正対象そのものの期待更新のみ、期待緩和なし。
編集可能ファイル制限を超えるため明示する）:

- `modify/test_compiler85_k05b.py`: 「循環複合は数えず全入口
  受理（残FAIL）」を「全入口 TH070（compiler87）」へ更新。
- `modify/test_compiler86_k05b.py`: 要素 65,536 自己循環・
  循環複合・欠落コンポーネント・名前が読めないコンポーネント・
  非整数 numberOfContours の旧期待（TH063 または受理）を
  TH070 へ更新。座標境界形は endPts を座標件数へ合わせる
  整合形へ直し、境界自体は維持。
- `modify/test_compiler58_k05.py`: cycle モードの「証明不能→
  ヘッダ保持」期待を TH070 期待へ分離。anchor の保持期待は
  維持。
- `modify/test_compiler59_k05.py`: 「循環（アンカー経由）→
  ヘッダ保持」期待を TH070 期待へ分離。他のアンカー証明不能形
  の保持期待は維持。

`modify/source.py`・`modify/generate.py`・仕様・STATUS・統合
報告・ZIP・`ga-lean/` 配下には触れていない。push はしていない。

## 残FAIL

- アンカー点番号の実在範囲（平坦化点数との照合）は未判定の
  まま受理する。
- 予約フラグビット・scale 0 等、保持される形はそのまま受理
  する。
- グリフ順に無い余分な glyf 辞書項目は未判定のまま受理する。
- グリフ順が証明できない形では本判定を既存 TH070 判定へ委ね、
  グリフ構造自体は見ない（compiler84 境界）。
- 深さ 65,535 超はグリフ数上限の内側で到達できない。
- UNINTEGRATED 3件ほか、既知の未解消残FAIL（K04 性能保証なし・
  臨界集合完全性未証明、K05 注釈なし素通り、K06 総命令数上限、
  K08 義務矛盾不在未証明、semantic71 Lean 未確認、
  CFF/TTC/可変フォント未対応、DSIG 暗号検証なし、Python 3.14
  以降未検証、Apache-2.0 遡及適用未決定等）は継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版は不変。
  serif 系 TH067 は緩和していない（ユーザー裁定が必要）。

## 統合担当への明記（仕様変更履歴87への追記文案）

仕様自体は編集していない。統合時に、仕様変更履歴へ次の趣旨を
追記すること。

> compiler87（系統B）: 形の壊れた展開済みグリフ（非整数・
> bool・欠落の numberOfContours、名前の読めない・欠落した
> コンポーネント、endPts/coordinates/flags の型・件数不整合、
> bbox・transform・x/y・アンカー点の型・範囲不正、生データと
> 展開済み属性の不一致併存等）と、循環・欠落・範囲外参照の
> 複合グリフ、および生グリフの切断・endPts 減少・scale 系
> フラグ複数立て・末尾非ゼロは、新規診断コードを増やさず
> 既存の構造不正コード TH070 で、全直接入口
> （open_input・plan_bases・make_plan・apply_modify、modify_file
> は open_input 経由）の部分変更前に停止する。平坦化不能形を
> 止める根拠は、複合の展開後点数・輪郭数・深さと bbox 実態が
> 参照グラフの有限 DAG 性と参照先の実在を前提として初めて
> 定まり、循環・欠落では宣言保持・頭打ち・部分計上のいずれ
> でも maxp・bbox が実態を包含する保証が失われるためである。
> 疑い直す条件は、循環・欠落を保持したまま平坦化実態を証明
> する代替意味論が仕様へ明記された場合、または実在フォントに
> 循環・欠落複合が正当な形として存在する実測が出た場合とする。
> 空輪郭、float 座標・float の x/y、transform のみで scale
> フラグ無し、予約フラグビット、アンカー点番号範囲外、輪郭数0
> への手作業 program（保存されず数えない）等の既存受理は維持
> する。診断優先順は TH070 群の一部として TH063 より先、
> TH069 より先である。正常入力の生成バイトは不変。
