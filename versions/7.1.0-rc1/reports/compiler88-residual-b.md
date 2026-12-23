# compiler88 残FAIL修正 系統B 報告

担当: compiler87 残FAILのうち「アンカー点番号の実在範囲」
「予約フラグビット・scale 0 等の保持される形」を中心に、
modify/modify_proto 系の範囲で安全側でない既存受理を
実測して是正すること。

結論: 安全側でない既存受理3クラスを実測で特定し、既存
診断コード TH070（新規診断コードなし）で、部分変更前に
全直接入口（`open_input` / `plan_bases` / `make_plan` /
`apply_modify`、`modify_file` は `open_input` 経由）で
停止するよう是正した。意味が定まり実態証明を壊さない
保持形（scale 0・予約フラグビット等）は、実在フォント
実測を根拠に既存受理を維持した。正常入力の出力バイト
不変と誤拒否追加なしを確認した。
GA・凍結・完了宣言はしていない。serif 系 TH067 の緩和
なし。rc64 凍結版は不変。仕様本文は編集していない
（変更履歴88の文案を末尾に明記）。

## 是正前の実測

作業用プローブで、受理・出力されていた形を測った。

- アンカー点番号範囲外: 先行点の無いアンカー
  （第一コンポーネントで firstPt=0）、firstPt が先行
  コンポーネントの平坦化点数と同値（ファントム点相当）
  以上、secondPt が参照先の平坦化点数と同値以上、空
  コンポーネントへのアンカー、空先行で点が無い形、
  入れ子複合の平坦化点数同値はいずれも全入口受理・
  出力され、出力の fontTools `getCoordinates` は
  IndexError、ヘッダ bbox 実態修復も証明不能として
  破損ヘッダのままだった。参照点が実在せずオフセット
  の意味が定まらない。
- SCALED_COMPONENT_OFFSET（0x0800）と
  UNSCALED_COMPONENT_OFFSET（0x1000）の両立て
  （xy 形で transform がある場合、生・展開済みとも）は
  受理・保持され、`getCoordinates` は AssertionError、
  bbox 実態は証明不能だった。オフセットをスケール前後
  どちらで解釈するか定まらない。アンカー形・transform
  無しの両立ては効かず、`getCoordinates` も正常だった。
- 展開済み単純形 flags の符号化ビット 0x3e
  （x/y-short・repeat・x/y-same）は、fontTools の展開
  では生じない形（展開済み flags は on-curve と予約
  ビットのみ。生形の符号化ビットは展開時に落ちる）で、
  直接構築形では計画・適用を受理し、保存時に座標が
  黙って壊れる（0x02/0x04/0x10/0x20。例: 座標
  (100,700) 等が (101,-17155) 等へ化けた）か未捕捉
  IndexError になった（0x08 repeat）。
- 保持形の実測: scale 0（一様・x のみ・y のみ）・
  特異な 2x2（det=0）・負スケールは意味が定まり、
  平坦化・bbox 修復とも正しく数えられた。複合予約
  ビット 0xe000 は保存時に落ちて意味が保たれ、点予約
  ビット 0xc0 は保持され無視されて座標は壊れなかった。
  OVERLAP（0x0400）と NON_OVERLAPPING（0x0010）の
  両立て、USE_MY_METRICS 複数、アンカーへの
  ROUND_XY_TO_GRID、WE_HAVE_INSTRUCTIONS の非最終
  コンポーネント指定（最終へ正規化）等も構造・実態
  証明を壊さなかった。
- システムフォント実測（glyf フォント1,844件・全
  1,830,636グリフ・複合要素1,160,574件・単純点
  52,933,281点、生 glyf/loca 直接走査）: アンカー
  使用0件、複合予約ビット0件、点予約ビット0件、
  SCALED/UNSCALED 両立て0件、OVERLAP 両立て0件、
  WE_HAVE_INSTRUCTIONS 非最終0件。一方 x スケール0
  （xy スケールの x=0、y=1.0）が3件
  （NotoSansCanadianAboriginal-Light gid232、
  NotoSansGeorgian-ExtraCondensedLight gid68/91）、
  USE_MY_METRICS 複数が2件（DejaVuSans /
  DejaVuSans-Bold の uni02ED）実在した。一様 scale 0・
  y スケール0・2x2 det=0 は0件だが、2x2 の零成分は
  2,270件あった。

## 是正内容

`modify/modify_proto.py` の `_check_glyph_structure`
（compiler87）に次を追加した。判定位置は従来どおり
構造不正 TH070 群の最後・実態超過 TH063 判定の直前で、
診断優先順は TH070 > TH063・TH069 である。

- アンカー実在範囲: 生形はコンポーネント引数
  （byte/word 形とも）を読み、展開済み形は
  firstPt/secondPt を記録し、循環検出の後に照合する。
  firstPt は先行コンポーネントの平坦化点数未満、
  secondPt は参照先グリフの平坦化点数未満でなければ
  TH070（ファントム点は含まない。fontTools
  `getCoordinates` と同じ解釈）。平坦化点数は DAG 上で
  メモ化し 65,536 で頭打ちにするため、アンカー値
  （uint16）の判定は正確で、DAG の指数展開でも点列
  自体は作らない（深さ23の二重化鎖で firstPt=65535 の
  正常アンカーが TH070 にならず後段 TH063 になることを
  テストで確認）。循環＋アンカー範囲外では循環の
  TH070 が先に立つ。
- SCALED/UNSCALED 両立て: xy 形で scale/transform が
  ある場合のみ TH070（生・展開済みとも）。アンカー形・
  transform 無しの効かない両立ては従来どおり受理する。
- 展開済み単純形 flags の符号化ビット 0x3e は TH070。
  生形の符号化ビットは正当な符号化そのものなので
  対象外。予約ビット 0xc0 は従来どおり受理する。

疑い直す条件: ファントム点等、平坦化点列の外を指す
アンカーや両立てに意味を与える代替意味論が仕様へ
明記された場合、または実在フォントに範囲外アンカー・
両立てが正当な形として存在する実測が出た場合。その
場合は TH070 化を見直し、代替意味論での実態証明と
出力保持を改めて設計する（`_check_glyph_structure`
の docstring にも明記）。

## 既存受理の維持（誤拒否追加なし）

次は既存受理として維持し、テストで確認した。根拠は
意味が定まることと実在実測である。

- 正常アンカー（入れ子複合の平坦化点列への参照、空
  コンポーネント先行を含む）。
- scale 0 一様・x のみ・y のみ、特異な 2x2、負
  スケール、アンカー+scale 0。x スケール0は実在
  フォント（上記 Noto 2書体）でも `modify_file` が
  誤拒否しないことを確認した。一様・y のみ・det=0 は
  実在0件だが、平坦化・bbox の意味が定まり壊れる
  経路が無いため止めない。
- 予約フラグビット: 複合 0xe000（保存時に落ちて意味
  が保たれる）、点 0xc0 生・展開済み（保持され無視
  され座標不変）。head flags/macStyle 予約ビット
  不判定の前例（compiler74 系）と同境界とした。
- OVERLAP/NON_OVERLAPPING 両立て、USE_MY_METRICS
  複数（DejaVu 実在）、アンカー+ROUND_XY_TO_GRID、
  効かない SCALED/UNSCALED 両立て、transform の
  F2DOT14 丸め（float 座標の丸め受理と同境界）。
- 空グリフ・菱形複合・空輪郭・float 座標等、compiler87
  の既存受理全般。

## 生成バイト不変の根拠

正常形の出力ハッシュが compiler87 と一致することを
新規テストで確認した: 空 Payload `c3195a2fe4364187`、
DejaVuSans 空 Payload `652b1e806056e81e`（いずれも
先頭16桁）。DejaVuSans の `modify_file` 所要は約
1.2秒で、是正前（compiler87 報告で約1.8〜2.1秒）と
同程度以下だった。

## テスト結果（分母分離）

新規: `modify/test_compiler88_k05b.py` 44/44 PASS。
実ファイル形のアンカー範囲外8形・生アンカー2形・
両立て2形が全5入口 TH070・出力なし・入力不変である
こと、正常アンカー・scale 0 系・予約ビット・保持形の
受理、実在 x スケール0フォントの非誤拒否、展開済み
構築形の TH070 化（アンカー・両立て・符号化ビット
5種）と正常構築形の受理、TH070 > TH069 の優先順、
計画後差し替えアンカー範囲外の部分変更なし、DAG
指数展開の頭打ち計上を含む。

関連回帰（各スイート分母を分けて記載。受け入れ31件は
触れていないため合算・報告しない）:

- 旧期待追随した3件: compiler58 37/37、
  compiler59 38/38、compiler87_k05b 64/64。
- 系統Aとの相互影響: compiler88_k05a 96/96、
  compiler73_k05a 148/148、compiler74_k05a 150/150、
  compiler75_k05a 94/94、compiler76_k05a 102/102、
  compiler77_k05a 95/95、compiler78_k05a 79/79、
  compiler79_k05a 51/51、compiler80_k05a 104/104、
  compiler81_k05a 64/64、compiler82_k05a 54/54、
  compiler83_k05a 54/54、compiler84_k05a 48/48、
  compiler85_k05a 61/61、compiler86_k05a 73/73、
  compiler87_k05a 87/87。
- 構造不正系近接: compiler56 26/26、compiler57 30/30、
  compiler62 31/31、compiler63 29/29、compiler64 31/31、
  compiler65 25/25、compiler66 41/41、compiler67 40/40、
  compiler68 75/75、compiler69 56/56、compiler70 68/68、
  compiler71 69/69、compiler72 66/66、
  compiler73_k05b 54/54、compiler74_k05b 57/57、
  compiler75_k05b 45/45、compiler76_k05b 49/49、
  compiler77_k05b 60/60、compiler78_k05b 81/81、
  compiler79_k05b 68/68、compiler80_k05b 60/60、
  compiler81_k05b 65/65、compiler82_k05b 78/78、
  compiler83_k05b 50/50、compiler84_k05b 36/36、
  compiler85_k05b 35/35、compiler86_k05b 43/43。
- その他: compiler48 19/19、compiler50 25/25、
  compiler51 50/50、compiler9_save_perf 34/34
  （予約点フラグの高速展開等価を含む）、
  round5_zero_contour 25/25、compiler25_dsig exit 0
  （分母表示なし）。
- 基本・統合系: test_modify 74/74、test_integration
  23/23、test_integration2 39/39、test_integration3
  31/31、test_integration4 38/38、test_integration5
  75/75、test_k05_modify_api 110/110、
  test_storage_plan 39/39。

## 変更ファイル

本来の編集可能ファイル:

- `modify/modify_proto.py`（`_check_glyph_structure`
  へのアンカー実在範囲・両立て・符号化ビット判定追加）
- `modify/test_compiler88_k05b.py`（新規）
- `reports/compiler88-residual-b.md`（本報告）

旧期待追随（是正対象そのものの期待更新のみ、期待
緩和なし。編集可能ファイル制限を超えるため明示する）:

- `modify/test_compiler58_k05.py`: 先行点の無い
  アンカーの「証明不能 -> ヘッダ保持」期待を TH070
  期待へ更新。
- `modify/test_compiler59_k05.py`: アンカー範囲外4形
  と 2x2+SCALED/UNSCALED 両指定の「証明不能 ->
  ヘッダ保持」期待を TH070 期待へ更新し、docstring の
  残FAIL記述を追随。
- `modify/test_compiler87_k05b.py`: アンカー範囲外の
  受理期待を TH070 へ更新し、アンカー形構築ヘルパを
  先行点のある正常アンカーへ直し、docstring の残FAIL
  記述を追随。予約フラグビットの受理期待は維持。

`modify/source.py`・`modify/generate.py`・仕様・STATUS・
統合報告・ZIP・`ga-lean/` 配下には触れていない。
push はしていない。

## 残FAIL

- 予約フラグビット（複合 0xe000 の保存時脱落、点
  0xc0 の保持）、scale 0・特異な 2x2、OVERLAP/
  NON_OVERLAPPING 両立て、USE_MY_METRICS 複数、
  効かない SCALED/UNSCALED 両立て等、意味が定まる
  保持形はそのまま受理する（理由は上記。閉じない
  判断であり、実在形の誤拒否を避けるためである）。
- グリフ順に無い余分な glyf 辞書項目は未判定のまま
  受理する。グリフ順が証明できない形では本判定を
  既存 TH070 判定へ委ねる（compiler84 境界）。
- UNINTEGRATED 3件ほか、既知の未解消残FAIL（K04
  性能保証なし・臨界集合完全性未証明、K05 注釈なし
  素通り、K06 総命令数上限、K08 義務矛盾不在未証明、
  semantic71 Lean 未確認、CFF/TTC/可変フォント
  未対応、DSIG 暗号検証なし、Python 3.14 以降
  未検証、Apache-2.0 遡及適用未決定等）は継続する。
- GA・仕様凍結・完了宣言はしていない。rc64 凍結版は
  不変。serif 系 TH067 は緩和していない（ユーザー
  裁定が必要）。

## 統合担当への明記（仕様変更履歴88への追記文案）

仕様自体は編集していない。統合時に、仕様変更履歴へ
次の趣旨を追記すること。

> compiler88（系統B）: アンカー点番号が実在しない
> 複合グリフ（先行点の無いアンカー、firstPt が先行
> コンポーネントの平坦化点数以上、secondPt が参照先
> の平坦化点数以上。ファントム点は含まない）と、
> xy 形で transform がある場合の SCALED_COMPONENT_
> OFFSET と UNSCALED_COMPONENT_OFFSET の両立て、
> および展開済み単純形 flags の符号化ビット 0x3e
> （保存時に座標が黙って壊れるか未捕捉例外になる形）
> は、新規診断コードを増やさず既存の構造不正コード
> TH070 で、全直接入口（open_input・plan_bases・
> make_plan・apply_modify、modify_file は open_input
> 経由）の部分変更前に停止する。根拠は、範囲外
> アンカーでは参照点が実在せずオフセットと bbox
> 実態が定まらず、両立てではオフセットのスケール
> 解釈が定まらないためである。平坦化点数は DAG 上で
> メモ化し 65,536 で頭打ちにして数える。疑い直す
> 条件は、平坦化点列の外を指すアンカーや両立てに
> 意味を与える代替意味論が仕様へ明記された場合、
> または実在フォントに正当な形として存在する実測が
> 出た場合とする。一方、scale 0（一様・x のみ・
> y のみ。x スケール0は実在フォントに3件）・特異な
> 2x2・負スケール、予約フラグビット（複合は保存時に
> 落ちて意味が保たれ、点は保持され無視される）、
> OVERLAP/NON_OVERLAPPING 両立て、USE_MY_METRICS
> 複数（実在2件）、効かない形の SCALED/UNSCALED
> 両立て等の既存受理は維持する。システムフォント
> 1,844件・1,830,636グリフ・複合要素1,160,574件・
> 単純点52,933,281点の実測でアンカー使用・予約
> ビット・両立てはいずれも0件だった。診断優先順は
> TH070 群の一部として TH063 より先、TH069 より先
> である。正常入力の生成バイトは不変。
