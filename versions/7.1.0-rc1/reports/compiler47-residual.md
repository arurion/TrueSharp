# コンパイラ第四十五弾 系統A 報告（2026-12-20）

K05残FAIL縮小。残FAIL調査で安全側でない
既存受理として「maxFunctionDefs の出力欠落」を
発見し是正した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消
（FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を着手時・完了時に照合した。`ga-lean/`
には触れていない（仕様編集に伴い生成表は
stale で、再生成・sync は統合側）。ZIP・push・
統合回帰・STATUS/README/朝統合報告の更新は
統合側に残す。

## 選定理由と調査範囲

- 残FAIL候補を実測した。負・無界CVT添字と
  負のZone 0点は計上不能のまま（診断化は
  実行時挙動が文面で一意化されておらず、
  既存裁定どおり残FAIL）。MPS/GETINFO/GC/MD/
  RS/RCVT由来の点番号は、MINクランプ＋MAX
  0の両側クランプ形では既に計上され、ABS形
  は下界明記が無いため閉じない（入口・測定値
  の仮定は増やさない）。ROUND/NROUNDは
  エンジン補償量が文面で固定されず区間を
  出せない。SROUND下/同点ODD・EVEN、単独
  raw入口依存、tz_*最終値、型証明不能WS[]、
  保持上限超過も従来どおり閉じない。注釈なし
  素通りは意図的維持、serif TH067はユーザー
  裁定必須で触れない。
- 資源計上の対称性を点検したところ、Zone 0
  点（compiler40/41でmaxTwilightPointsへ
  出力）、CVT添字（compiler46でパディング）、
  Storage（生成量を出力）、スタックピーク
  （下限32で出力）はいずれも計上が出力へ
  反映されるのに、関数定義数だけが反映
  されていなかった。

## 発見（是正前の実測）

- 仕様5.2節の式は
  `maxFunctionDefs = Count(ReachableUserFunctions)
  + Count(ReferencedCompilerHelpers)` で、
  資源段はその `function_count` を算定し
  TH110（65,535超）の判定にも使う。ところが
  Standalone の maxp 出力は
  `max_fdefs=80` 固定だった。
- 到達可能関数81件のプログラムが codes=[]
  で受理・生成され、fpgm には FDEF が81件
  出るのに `maxp.maxFunctionDefs=80` だった。
  100件・200件でも80のままで、VM が超過分の
  関数定義を拒否・誤割当し得た（安全側でない
  既存受理）。helper 込みでも同様で、関数
  79件＋除算 helper 2件＝81件の形も80だった。
- Modify ソース経路は従来から
  `max(既存値, BaseFDEF + 新規関数数)` を
  書いており過少ではなかった（小フォント
  入力で81件のとき maxp=81・実FDEF81を
  実測。ただし Modify 解析は関数数に対して
  急激に重くなり81件で約43秒かかるため、
  スイート内では40件で伝播を確認する）。

## 是正内容

- `kit/patched/fullpath.py` の
  `_synthesize_tables` で
  `max_fdefs=max(80, function_count)` を書く
  ようにした。80の下限は maxZones=2・
  maxStackElements の下限32と同種の安全側
  過剰として残し、80件以下の形は生成バイト
  不変とする（仕様式との差は過剰方向のみ。
  式どおりの正確値へ寄せると全フォントの
  バイトが変わるため採らない）。
- 誤拒否の追加は無い（診断は不変、TH110の
  判定も不変）。死関数は従来どおり数えず、
  推移到達・prep到達・helper（tz含む）は
  function_count の算定どおり数える。
- Modify・直接Program APIは変更しない
  （payload.new_functions 経由で Modify 側の
  算定に乗る）。

## CVT規範の本文明記の検討

- compiler46で「パディング＋TH105の規範は
  変更履歴45が唯一の記述で、本文明記は次弾
  以降の判断」と残した件を検討した。本文
  条項の新設は義務条項数とK08生成表へ影響
  し、本弾の「仕様編集は変更履歴追記のみ
  （系統Bが生成表再生成で追随する）」という
  制約の下では行えない。変更履歴46にその
  判断を明記し、本文明記は生成表再生成と
  一体で判断する次弾以降の課題として残す。

## 生成バイト

- 変化は、function_count が80を超える形の
  `maxp.maxFunctionDefs`（とチェックサム）の
  みに限定される。
- 分類不変形は compiler40/41 のピンで
  ハッシュ一致: Standalone 単独SHP1
  `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、ZP=1 の GC
  `51dd492be1a4b661`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随: なし。

## テスト

- 新規 `modify/test_compiler47_k05.py` 18/18
  PASS（分母は本スイート18件のみ）。関数
  0/1/79/80件の下限80・81/100/200件の正確
  出力・helper込み3形（78+2=80、79+2=81、
  100+2=102）・死関数除外・推移到達81件・
  prep到達81件・Modify実経路40件・分類不変
  ハッシュ4件を含む。各形で maxp 値・fpgm
  内の実FDEF数・function_count の三者一致を
  確認する。
- 関連回帰を逐次実行し全て exit 0（分母は各
  スイート単独、合算しない）: compiler47
  18/18、46 30/30、45 45/45、44 54/54、
  43 52/52、42 69/69、41 53/53、40 67/67、
  39 33/33、38 46/46、k05_modify_api
  110/110、k05_modify_types 49/49、
  storage_plan 39/39、stackpeak 55/55、
  test_modify 74/74、integration3 31/31、
  gs_errata（fails=0）、compiler2_replace
  42/42、d03_shadow_modify 78/78、
  kit/patched/test_fullpath3（exit 0、
  UNINTEGRATED の FAIL 表示は維持）。
  受け入れ31件は統合側で実行（本報告では
  合算しない）。

## 仕様・文書

- 仕様は変更履歴46追記のみ、条項新設なし、
  MUST行300・出現423不変を実測。編集後仕様
  SHA-256
  `774b01b2a5ec9d1bacbfd9e5626f3a1ac4953e071fa0bc04af107a1177496ada`。
  系統Bの生成表は旧仕様ハッシュで生成されて
  いるため、統合時に再生成・sync が必要である
  （変更履歴追記のみのため条項・候補集合の
  変化は想定しないが、統合時に要確認）。
- `modify/modify-profile.md` の compiler46 文の
  後に compiler47 追随文を追加。

## 変更ファイル

- `kit/patched/fullpath.py`
- `modify/test_compiler47_k05.py`（新規）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴46）
- `modify/modify-profile.md`（追随文）
- `reports/compiler47-residual.md`（本報告）

## STATUS/README 追随文案（統合側用）

- STATUS 第四十五弾・系統A: 「K05残FAIL縮小
  （maxFunctionDefs出力欠落の是正。資源段が
  算定する function_count が maxp へ反映されず
  80固定で、到達可能関数81件以上が実FDEF数
  より小さい maxFunctionDefs で受理・生成
  されていた安全側でない既存受理を、
  max(80, function_count) を書く形で是正。
  80以下は下限の安全側過剰のままでバイト
  不変、Modifyは従来どおり。18/18、旧期待
  追随なし、分類不変形ハッシュ一致。CVT
  規範の本文明記は生成表再生成と一体で判断
  する課題として変更履歴46に明記し残置）」
- README 残FAIL一覧への追記は不要（型検査の
  素通り項の範囲は不変）。

## 残FAIL

- 負の定数CVT添字と上界の証明できない動的
  CVT添字（計上不能、未定義動作範囲）、
  直接Program APIのraw CVT参照（出力指定
  そのものとしてパディングなし）、CVT
  パディング＋TH105規範の本文明記（変更履歴
  45が唯一の記述）。
- `MPS`／`GETINFO`／`GC`／`MD`／`RS`／
  `RCVT` 由来と `MPPEM` そのもの（上界
  なし）の区間証明できない動的点番号、
  暗黙極値の大きさに依存する端、巻き戻り・
  中間積溢れを排除できない `ADD`／`SUB`／
  `MUL`、被除数が未証明な `DIV`・符号未証明
  の除数、証明できないRP間接参照（glyph
  入口RP、glyphの片枝のみSRP合流等）の
  Zone 0計上、上界が65,534を超える形の
  頭打ち分。
- 入口に依存する単独raw、入口未証明経路
  （保持prep上のglyph等）の単独ブロック、
  ws_guard / analyze_raw_access の入口
  loop=1・入口深度前提、generate型由来解析の
  入口loop未証明形、単点クランプの無い
  SROUND下/同点ODD・EVEN（個数）、
  ROUND/NROUND由来個数、非exact MUL/DIVの
  正確値、CEILING溢れ域の値、証明不能推移
  呼出may合流、到達不能入れ子ブロック入口
  証明、tz_*最終値、注釈なし素通り（後方
  互換のため意図的維持、strict_typesあり）、
  型証明不能WS[]、保持上限超過。stackpeakは
  上位4要素の区間とwidening閾値の範囲での
  推定であり、丸めモードは追跡しない。
  maxZonesが要求0でも2、maxFunctionDefsが
  要求80以下でも80である点は仕様式に対する
  安全側過剰として残る。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・
  完了宣言なし。rc64凍結版は不変。

## 疑い直す条件

- maxFunctionDefsの下限80を仕様式どおりの
  正確値へ寄せる裁定が出た場合（全フォントの
  生成バイトとハッシュピンの追随が必要）。
- function_countの算定（到達可能関数＋helper）
  と実FDEF出力数が食い違う形が見つかった
  場合（本弾では実FDEF数との三者一致を
  テストで固定した）。
- CVT規範の本文明記を生成表再生成と一体で
  行う判断が出た場合。
- 負・無界CVT添字の実行時挙動が文面で
  一意化され、ガード挿入や診断へ寄せられる
  ようになった場合。
