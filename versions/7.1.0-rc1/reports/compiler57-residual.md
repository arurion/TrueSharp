# コンパイラ第五十五弾 系統A 報告（2026-12-20）

K05残FAIL縮小。残FAIL「`head` バウンディングボックス・`hhea` 等
メトリクス系フィールドが実態より小さい破損入力の保持」のうち、
`head` バウンディングボックスと `hhea` 4欄
（`advanceWidthMax`／`minLeftSideBearing`／
`minRightSideBearing`／`xMaxExtent`）を是正した。GA・凍結・
完了宣言ではない。UNINTEGRATED 3件ほか既知残FAILは未解消
（FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を着手時・完了時に照合した。`ga-lean/`と生成表には
触れていない（仕様編集に伴い生成表はstaleで、再生成・syncは
統合側）。ZIP再梱包・push・STATUS・朝統合報告は統合担当に
残す。注釈なし素通りは意図的維持のまま、serif系TH067緩和は
ユーザー裁定が必要なため触れていない。

## 選定理由

- compiler56残FAIL候補のうち、実測で再現できる安全側でない
  既存受理であり、compiler48〜56の宣言修復と同形で、入口状態・
  測定条件の仮定を増やさず、診断・誤拒否の追加なしに
  「宣言が実態を包含する正常入力はバイト不変」を保てる。
  宣言を信じてクリップ・確保する消費者（レンダラ・
  シェイパ）では輪郭が欠け得るため実用価値がある。
- `hhea.ascender`／`descender`・`OS/2` の `sTypo*`／`usWin*` は
  設計上の行メトリクスであり、bboxを包含しない書体が実在する
  （下記掃引）ため対象から外した。包含が定義上要求される
  欄だけに絞ることで、正常書体の見た目・行送りを変えない。

## 発見（是正前の実測）

- 仕様5.7.8節は「`head` のバウンディングボックス、`hhea`、
  `OS/2` のメトリクス系フィールド: 輪郭・メトリクス不変のため
  保持する」と定めるが、宣言が実態を包含しない破損入力でも
  保持されていた。`head` 全0・`advanceWidthMax=1`・
  `minLeftSideBearing=minRightSideBearing=500`・`xMaxExtent=1`
  の入力（実態は `head (100,0,924,1400)`、
  `advanceWidthMax=1024`、`minLeftSideBearing=
  minRightSideBearing=100`、`xMaxExtent=924`）へ整列のみ足すと
  受理・生成され、出力も破損宣言のままだった。
- システムフォント掃引（glyf付きTTF 1,844件、グリフヘッダ
  bbox基準）: `head` bboxは全件実態と完全一致、
  `advanceWidthMax` は全件完全一致、`minLeftSideBearing` は
  全件宣言≤実態（包含）。一方 `minRightSideBearing` は3件
  （DejaVuSansMono系2件・esint10）で宣言が実態最小値より
  2〜6大きく、`xMaxExtent` は2件（DejaVuSansMono系）で宣言が
  実態最大値より1小さかった。これはグリフヘッダbboxが座標より
  僅かに広いグリフ（例: DejaVuSansMono `uni0361` ヘッダ
  xMin=-237・座標xMin=-236）によるもので、ヘッダ基準では
  宣言が実態を包含していない。`usWinAscent` が `yMax` 未満は
  468件、`usWinDescent` が `-yMin` 未満は560件あり、OS/2系を
  広げると正常書体の行メトリクスを変えてしまうため対象外と
  した根拠である。
- `hmtx` を実体化すると再コンパイルでバイトが変わる書体が
  ある（1,844件中DejaVuSansMono系4件で2バイト短縮。`hhea`
  実体化は全件バイト一致）。このため修復不要な正常入力では
  `hhea`／`hmtx` を実体化しない設計にした。

## 是正内容

- `modify/modify_proto.py`に `_metrics_requirements`／
  `_hmtx_metrics`／`_hhea_declared`／`_table_state` を追加し、
  `apply_modify` の `maxp` 再計算後に宣言を包含方向へだけ
  広げるようにした。実態はグリフヘッダbbox（生 `glyf` は
  先頭10バイト、展開済みは `xMin` 等の属性。出力でも
  `recalcBBoxes=False` でヘッダが保持されるため、宣言が
  包含すべきは保存されるヘッダである）と `hmtx` の
  advance／lsbから数え、座標は展開しない。輪郭数0グリフは
  fontTools `hhea.recalc` と同じく対象外とする。
- 広げる方向は `head` bbox拡大・`advanceWidthMax`／
  `xMaxExtent` 引上げ・`minLeftSideBearing`／
  `minRightSideBearing` 引下げのみ。宣言が実態を包含する
  入力では何も変わらない。`metrics` 明示時は従来分岐が実態値を
  書くため競合しない（実測で確認）。
- `hhea`／`hmtx` の現在値・実態は、未実体化なら生バイト列を
  readerから読んで判定し、修復が必要な場合だけ `hhea` を
  実体化する（`hmtx` は実体化しない）。末尾グリフのadvance
  共有（`numberOfHMetrics`）も生バイト列から読む。
- 切断グリフヘッダ（1〜9バイト）・bbox属性の無い展開済み
  グリフは数えない。`numberOfHMetrics` が0・グリフ数超過・
  `hmtx` 生バイト列不足の形は `hhea` 実態を証明できないため
  数えず（`head` 修復だけ行う）。`minRightSideBearing`／
  `xMaxExtent` の実態がint16範囲外の形は頭打ちとし超過分は
  残FAILとする。診断・誤拒否の追加は無い。

## 生成バイト

- 変化は、宣言が実態を包含しない形の同欄（とチェックサム）に
  限定される。宣言が実態を包含する正常入力は不変で、
  `hhea`／`hmtx` も実体化されないことをテストで固定した。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。DejaVuSansの要求量は宣言と完全一致
  （生glyf・展開済みとも）し、過大計上は無い。
- 例外として、ヘッダ基準の実態が宣言を僅かに超える実書体
  （上記掃引の3件とSazanami Gothic）ではModify出力の該当欄が
  安全側へ広がる。DejaVuSansMonoでは `minRightSideBearing`
  -236→-238・`xMaxExtent` 1470→1471 の2欄のみ、Sazanamiでは
  `minRightSideBearing` -51→-53 の1欄のみで、テストで固定した。
  これは「宣言が実態を包含する正常入力」の範囲外の変化である。
- 旧期待追随は1件（`modify/test_compiler9_save_perf.py` の
  pipeline anchor SHA-256。Sazanamiの上記1欄修復による
  バイト変化のため理由コメント付きでアンカーを更新した。
  期待の緩和ではない）。

## テスト

- 新規`modify/test_compiler57_k05.py` 30/30 PASS
  （分母は本スイート30件のみ）。破損宣言の全欄・欄ごと・
  辺ごとの修復、直接Payload・replace系モード、宣言=実態／
  包含過大の不変、正常入力で `hhea`／`hmtx` 未実体化、
  `metrics` 明示との非競合、`numberOfHMetrics` 不正時の
  `hhea` 保持＋`head` 修復、int16頭打ち、stubでの輪郭数0・
  切断除外・展開済み属性・`hmtx` 無し・全輪郭数0、
  DejaVuSans要求量=宣言（生・展開済み）、DejaVuSansMonoの
  安全側2欄、分類不変ハッシュ3件を含む。
- 関連回帰は下記のとおり（分母は各スイート単独、合算しない）。
  受け入れ31件は統合側で実行（本報告では合算しない）。

- 関連回帰38スイートを逐次実行し全てexit 0（分母は各
  スイート単独、合算しない）: compiler57 30/30、
  56 26/26、55 52/52、54 64/64、53 61/61、52 58/58、
  51 50/50、50 25/25、49 26/26、48 19/19、47 18/18、
  46 30/30、45 45/45、44 54/54、43 52/52、42 69/69、
  41 53/53、40 67/67、39 33/33、38 46/46、
  k05_modify_api 110/110、k05_modify_types 49/49、
  storage_plan 39/39、stackpeak 55/55、test_modify 74/74、
  integration3 31/31、gs_errata（fails=0）、
  compiler2_replace 42/42、d03_shadow_modify 78/78、
  round5_zero_contour 25/25、round6_k06 39/39、
  compiler8_cjk_perf 29/29、compiler9_save_perf 34/34
  （上記アンカー追随後）、kit/patched/test_fullpath3
  （exit 0、UNINTEGRATEDのFAIL表示は維持）、
  kit/patched/test_storage_accounting 24/24、
  kit/patched/test_k05_typecheck（exit 0、UNINTEGRATED
  表示維持）、test_compiler4 35/35、
  test_compiler5_refs 25/25。

## 仕様・文書

- 仕様は変更履歴57追記のみ、条項新設なし、MUST行300・
  出現423不変を実測。編集後仕様SHA-256
  `beca7c5b923fd33b290ac50eb62c9c4c60308a41dee39beb6a5d3b0af320ce6d`。
  系統Bの生成表は旧仕様ハッシュで生成されているため、
  統合時に再生成・syncが必要である（変更履歴追記のみのため
  条項・候補集合の変化は想定しないが、統合時に要確認）。
  CVT規範の本文明記は生成表再生成と一体で判断する課題として
  残置した。
- `modify/modify-profile.md`のcompiler56文の後に
  compiler57追随文を追加した。
- `STATUS.md`・ZIP再梱包・push・朝統合報告は統合担当に残す
  （本弾では触れていない）。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler57_k05.py`（新規）
- `modify/test_compiler9_save_perf.py`（アンカー旧期待追随1件）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴57）
- `modify/modify-profile.md`（追随）
- `reports/compiler57-residual.md`（本報告）

## 残FAIL

- 切断グリフヘッダ・bbox属性の無い展開済みグリフ・証明できない
  `hmtx`（`numberOfHMetrics` が0／グリフ数超過・生バイト列
  不足等）の実態、`minRightSideBearing`／`xMaxExtent` 実態の
  int16超過分、グリフヘッダbbox自体が座標より小さい形の
  座標実態、`hhea.ascender`／`descender`・`OS/2` メトリクス系
  （設計値のため対象外）、循環・欠落コンポーネント・切断形・
  var複合（輪郭数-2以下）の平坦化、実態が65,535を超える形の
  頭打ち分。
- 後方ジャンプ（ループ出口・2周目で変わる状態）越しの
  保持添字・点番号・FDEF ID、非単点・動的・範囲外
  オフセットのジャンプ、命令境界でない着地、構造
  （FDEF/IDEF/IF対応）を跨ぐ着地、呼出・再定義opcode越しの
  状態、入口・他コンポーネントから持ち越される
  ZP/RP/loop/丸め状態下の保持Zone 0参照、未知loopの最初の
  点群、動的IDEF以後の復号、IDEF再定義opcodeの使用箇所の
  復号、直接PayloadのZone 0参照／Storage／CVT添字
  （呼出側申告の範囲）。
- 上界の証明できない動的・負・65,535以上の保持点番号／
  Storage／CVT添字、`ROUND`／`NROUND`自体由来の
  添字・点番号、深さ不一致合流・片枝のみの深さ変化
  （条件が証明できない場合）で証明が切れる形。
- 非単点・動的・範囲外・呼出越し・再定義opcode越しの保持
  FDEF ID（新規関数が無い場合のその宣言不足、
  `keep-append`で新規関数を足す場合の保持`fpgm`証明不能
  FDEFはTH073）、警告付き保持命令列と関数本体ピーク＋
  呼出深度合成の保持スタックピーク、直接Program APIの
  raw CVT参照、CVTパディング＋TH105規範の本文明記
  （変更履歴45が唯一の記述）。
- 負の定数CVT添字と上界の証明できない動的CVT添字
  （生成側）、`MPS`／`GETINFO`／`GC`／`MD`／`RS`／
  `RCVT`由来と`MPPEM`そのもの（上界なし）の区間証明
  できない動的点番号、暗黙極値の大きさに依存する端、
  巻き戻り・中間積溢れを排除できない`ADD`／`SUB`／
  `MUL`、被除数が未証明な`DIV`・符号未証明の除数、
  証明できないRP間接参照のZone 0計上、上界が65,534を
  超える形の頭打ち分。
- 入口に依存する単独raw、入口未証明経路（保持prep上の
  glyph等）の単独ブロック、ws_guard / analyze_raw_accessの
  入口loop=1・入口深度前提、generate型由来解析の入口
  loop未証明形、単点クランプの無いSROUND下/同点ODD・
  EVEN（個数）、ROUND/NROUND由来個数、非exact MUL/DIVの
  正確値、CEILING溢れ域の値、証明不能推移呼出may合流、
  到達不能入れ子ブロック入口証明、tz_*最終値、注釈なし
  素通り（後方互換のため意図的維持、strict_typesあり）、
  型証明不能WS[]、保持上限超過。stackpeakは上位4要素の
  区間とwidening閾値の範囲での推定であり、丸めモードは
  追跡しない。maxZonesが要求0でも2（Standalone）と
  maxFunctionDefs下限80の安全側過剰は残る。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・完了宣言なし。
  rc64凍結版は不変。

## 疑い直す条件

- 保持宣言の修復ではなく破損入力として診断する裁定が出た場合
  （現行はcompiler48〜56と同形に宣言を実態へ広げる）。
- `head`／`hhea` 宣言を包含方向ではなく実態値そのものへ
  再計算する裁定が出た場合（現行は包含する宣言を保持する）。
- グリフヘッダbboxではなく座標実態で包含判定する裁定が出た
  場合（現行は保存されるヘッダ基準で、ヘッダが座標より広い
  書体では安全側に僅かに広がる）。
- `ascender`／`descender`・`OS/2` メトリクス系の実態修復を
  必須化する裁定が出た場合（現行は設計値として対象外）。
- `numberOfHMetrics` 不正形を修復・診断する裁定が出た場合
  （現行は証明できないため `hhea` を保持する）。
- 後方ジャンプの不動点解析（ループ2周目の状態合流）を
  保持解析へ持ち込む判断が出た場合。
- 入口・コンポーネント跨ぎのZP/RP/loop/丸め状態（保持
  prep出口、呼出先の状態要約）を保持解析へ持ち込む
  判断が出た場合。
- 非単点FDEF IDの上界をBaseFDEF・maxFunctionDefsへ
  反映する判断が出た場合（現行は衝突判定の誤拒否を
  避けるため単点のみ確定とする）。
- CVT規範の本文明記を生成表再生成と一体で行う判断が
  出た場合。
