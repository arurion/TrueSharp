# コンパイラ第五十四弾 系統A 報告（2026-12-20）

K05残FAIL縮小。残FAIL「輪郭・点数系フィールドが実態より
小さい破損Modify入力の保持」を是正した。GA・凍結・完了宣言では
ない。UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を着手時・完了時に照合した。`ga-lean/`には触れて
いない（仕様編集に伴い生成表はstaleで、再生成・syncは
統合側）。ZIP再梱包・push・朝統合報告は統合担当に残す。
注釈なし素通りは意図的維持のまま、serif系TH067緩和は
ユーザー裁定が必要なため触れていない。

## 発見（是正前の実測）

- 仕様5.7.8節は輪郭・点数系 `maxp` 6欄
  （`maxPoints`／`maxContours`／`maxCompositePoints`／
  `maxCompositeContours`／`maxComponentElements`／
  `maxComponentDepth`）について「輪郭は不変のため既存値を
  保持する。ただし既存値が実態より小さい破損フォントでは
  実態へ合わせてよい」と定めるが、実装は既存値保持のみで
  合わせていなかった。compiler48〜55 の宣言修復
  （`maxZones`・保持 Storage／CVT／Zone 0／FDEF ID）と
  同形の計上済み資源の出力欠落である。
- 6欄すべて0の入力（実態は `.notdef` 8点2輪郭、複合
  18点5輪郭・要素3・深さ2）へ整列のみ足すと受理・生成され、
  出力も6欄すべて0のままだった。宣言を信じて確保する
  レンダラでは輪郭点の格納先が不足し得る。

## 是正内容

- `modify/modify_proto.py`に `_outline_maxp_requirements` を
  追加し、`apply_modify` の `maxp` 再計算で既存値と実態の
  大きい方を書くようにした。実態は生 `glyf` のヘッダ・
  `endPtsOfContours`・コンポーネント列だけから数え、座標は
  展開しない（CJK全量でも支配項にしない）。展開済みグリフは
  `endPtsOfContours`／`coordinates`（多い方）・`components`
  から数える。
- 複合の点数・輪郭数はコンポーネント再帰の平坦化合計、
  深さは単純・空グリフを0として複合で1を足す
  （fontTools `maxp.recalc` と同一定義）。平坦化は反復DFSで
  行い、深い複合鎖でも再帰上限に当たらない。合計は
  65,536で頭打ちし、菱形複合の指数的膨張でも巨大整数を
  作らない。
- 循環・欠落コンポーネント・切断形・var複合（輪郭数-2以下）
  の平坦化は証明できないためそのグリフ分を数えない
  （複合として読めた場合の直接コンポーネント個数
  `maxComponentElements` だけは循環・欠落でも数える）。
  実態が65,535を超える形はuint16欄へ書けないため65,535で
  頭打ちとする。診断・誤拒否の追加は無い。宣言が実態以上の
  正常入力では何も変わらない。

## 生成バイト

- 変化は、宣言が輪郭実態より小さい形の同6欄（と
  チェックサム）に限定される。宣言が実態以上の正常入力は
  不変。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。DejaVuSansの要求量は
  (852, 43, 104, 12, 8, 4) で宣言と完全一致し（生glyf・
  展開済みとも）、過大計上は無い。システムフォント
  1,844件（glyf付きTTF）の要求量も全件宣言以下だった
  （完全一致1,471件、残りは宣言側の過剰）。
- 旧期待追随は無い（compiler48の宣言過大保持ピンは維持）。

## テスト

- 新規`modify/test_compiler56_k05.py` 26/26 PASS
  （分母は本スイート26件のみ）。宣言全0・全1・欄ごと単独0・
  一部不足・直接Payload・replace系モードの宣言修復、
  宣言=実態／過大の不変、DejaVu要求量=宣言（生・展開済み）、
  循環・欠落・範囲外gid・切断・var複合の証明不能維持、
  生複合scale/word引数、展開済みcoordinates優先、空のみ複合、
  菱形複合の65,535頭打ち、複合鎖5,000段、分類不変
  ハッシュ3件を含む。
- 関連回帰は下記のとおり（分母は各スイート単独、合算しない）。
  受け入れ31件は統合側で実行（本報告では合算しない）。

- 関連回帰37スイートを逐次実行し全てexit 0（分母は各
  スイート単独、合算しない）: compiler56 26/26、
  55 52/52、54 64/64、53 61/61、52 58/58、51 50/50、
  50 25/25、49 26/26、48 19/19、47 18/18、46 30/30、
  45 45/45、44 54/54、43 52/52、42 69/69、41 53/53、
  40 67/67、39 33/33、38 46/46、k05_modify_api 110/110、
  k05_modify_types 49/49、storage_plan 39/39、
  stackpeak 55/55、test_modify 74/74、integration3 31/31、
  gs_errata（fails=0）、compiler2_replace 42/42、
  d03_shadow_modify 78/78、round5_zero_contour 25/25、
  round6_k06 39/39、compiler8_cjk_perf 29/29、
  compiler9_save_perf 34/34、kit/patched/test_fullpath3
  （exit 0、UNINTEGRATEDのFAIL表示は維持）、
  kit/patched/test_storage_accounting 24/24、
  kit/patched/test_k05_typecheck（exit 0、UNINTEGRATED
  表示維持）、test_compiler4 35/35、
  test_compiler5_refs 25/25。

## 仕様・文書

- 仕様は変更履歴56追記のみ、条項新設なし、MUST行300・
  出現423不変を実測。編集後仕様SHA-256
  `9e30b054eeaeb68c0e00347438a1d92f2821848bc4dd1dbd3b8d6712a2e72247`。
  系統Bの生成表は旧仕様ハッシュで生成されているため、
  統合時に再生成・syncが必要である（変更履歴追記のみのため
  条項・候補集合の変化は想定しないが、統合時に要確認）。
  CVT規範の本文明記は生成表再生成と一体で判断する課題として
  残置した。
- `modify/modify-profile.md`のcompiler55文の後に
  compiler56追随文を追加した。
- `STATUS.md`へ第五十四弾系統A分を追記した（統合報告・
  統合回帰総数は統合担当が追随する）。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler56_k05.py`（新規）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴56）
- `modify/modify-profile.md`（追随）
- `STATUS.md`（第五十四弾系統A分）
- `reports/compiler56-residual.md`（本報告）

## 残FAIL

- 循環・欠落コンポーネント・切断形・var複合（輪郭数-2以下）
  の平坦化（複合として読めた場合の直接コンポーネント個数
  だけは数える）、実態が65,535を超える形の頭打ち分、
  `head` バウンディングボックス・`hhea` 等メトリクス系
  フィールドが実態より小さい破損入力の保持。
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

- 保持コードの宣言修復ではなく破損入力として診断する
  裁定が出た場合（現行はcompiler48〜55と同形に宣言を
  実態へ上げる）。
- 輪郭・点数系フィールドを既存値との大きい方ではなく
  実態値そのものへ再計算する裁定が出た場合（現行は宣言過大を
  保持し、compiler48ピンを維持する）。
- 実態が65,535を超える形を頭打ちではなく診断
  （TH063等）とする裁定が出た場合。
- var複合の平坦化を数える判断が出た場合。
- `head`／`hhea` 等メトリクス系の実態修復を必須化する
  裁定が出た場合。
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
