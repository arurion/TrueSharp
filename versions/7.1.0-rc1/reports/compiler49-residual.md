# コンパイラ第四十七弾 系統A 報告（2026-12-20）

K05残FAIL縮小。資源計上の対称性監査をコンポーネント
モードの `keep` 分岐へ広げ、安全側でない既存受理2形
「`keep` 分岐の生成分破棄」と「`fpgm=keep` の
`maxFunctionDefs` 素通し」を発見し是正した。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか
既知残FAILは未解消（FAIL表示を維持）。rc64凍結ZIP
SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を着手時・完了時に照合した。`ga-lean/`には
触れていない（仕様編集に伴い生成表はstaleで、
再生成・syncは統合側）。ZIP・push・統合回帰・
STATUS/README/朝統合報告の更新は統合側に残す。

## 選定理由と調査範囲

- 指示どおり資源計上の対称性監査の続きとして、
  compiler40 Zone 0・46 CVT・47 `maxFunctionDefs`・
  48 `maxZones` と同形の欠落を、コンポーネント別
  モード（`fpgm`／`prep`／`cvt `／`glyph_instr`／
  `gasp` × `keep`／`keep-append`／`replace`）の
  適用分岐と `maxp` 再計算分岐で照合した。
- `keep-append`／`replace` は各コンポーネントとも
  生成分が出力へ反映され、`maxp` も再計算される。
  `glyph_instr=keep` は対象指定との競合として
  `TH073`。欠けていたのは他コンポーネントの
  `keep` 分岐と、`fpgm=keep` の `maxFunctionDefs`
  再計算分岐だった。
- CVT規範の本文明記は義務条項数とK08生成表へ
  影響するため本弾でも行わず、変更履歴49に明記して
  生成表再生成と一体で判断する課題として残置。

## 発見（是正前の実測）

- (1) 生成分の黙殺: `apply_modify` は
  `glyph_instr=keep` だけを競合判定し、
  `fpgm`／`prep`／`cvt `／`gasp` の `keep` では
  生成 Payload を素通しで破棄していた。
  - `fpgm=keep` で関数1件のソース
    （`fpgm { fn f0() ... }`＋グリフ内呼出）が
    受理・生成され、出力は `fpgm` テーブル無し・
    `maxFunctionDefs=0` のまま、存在しない関数0への
    `CALL` を含むグリフ命令だった。`BaseFDEF=0` の
    ため既存関数0があれば衝突もする。
  - `cvt=keep` で `tokens` の `ConstrainTo` が
    受理・生成され、出力は `cvt ` テーブル無しの
    まま `MIRP` を含んだ。`BaseCVT=0` のため既存
    エントリがあれば誤参照、無ければ範囲外参照。
  - `prep=keep` で大域初期化
    （`prep { var q: int = 1; }`）が捨てられ、
    グリフが未初期化の大域スロットを読んだ。
  - 直接 Payload API でも `gasp=keep`（既定）＋
    置換内容指定が黙って無視されていた
    （`gasp=replace`＋内容未指定は従来から `TH073`）。
- (2) `maxFunctionDefs` 素通し: `apply_modify` の
  `maxp` 再計算は `keep-append`
  （`max(既存値, BaseFDEF+新規, 保持確定最大ID+1)`）と
  `replace`（`max(新規, 保持確定最大ID+1)`）だけで、
  `keep` 分岐が無かった。`FDEF` ID 5 があるのに
  `maxFunctionDefs=1` の入力へ `fpgm=keep` で整列
  のみを足すと、出力も `maxFunctionDefs=1` のままで、
  仕様5.7.8節「出力される FDEF 総数以上」に反した。
  VM が超過分の関数定義を拒否・誤割当し得る、
  compiler47/48と同形の計上済み資源の出力欠落。

## 是正内容

- `modify/modify_proto.py` の `apply_modify` 冒頭
  （部分変更前の競合判定）で、生成分が非空の
  `fpgm`（`payload.fpgm` 非空または
  `new_functions > 0`）／`prep`／`cvt `／`gasp`
  （内容指定あり）の `keep` を `glyph_instr=keep` と
  同形に `TH073` とする。生成分が空の保持のみの
  `keep`（グリフ整列のみ等）は従来どおり受理し、
  誤拒否を増やさない。`keep-append`／`replace` の
  挙動は不変。
- 同 `maxp` 再計算へ `fpgm=keep` 分岐を追加し、
  `maxFunctionDefs = max(既存値,
  existing_max_fdef(font) + 1,
  payload.retained_max_fdef + 1)` とする。既存値が
  実態以上なら不変（正常入力の生成バイト不変）。
  保持 `prep`／グリフの確定 FDEF ID も反映する
  （`retained_max_fdef` は `make_plan` の孤立参照
  検査が設定する既存の算定）。

## CVT規範の本文明記

- 本弾でも行わない（義務条項数とK08生成表へ影響
  するため）。変更履歴49に判断維持を明記し、
  本文明記は生成表再生成と一体で判断する次弾
  以降の課題として残置。

## 生成バイト

- 変化は、(1) 従来受理されていた `keep` 競合形が
  `TH073` になる診断変化のみ（受理形の生成バイトは
  不変）、(2) `fpgm=keep` で既存 `maxFunctionDefs` が
  実態より小さい形の `maxp.maxFunctionDefs`
  （とチェックサム）のみに限定される。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、ZP=1のGC `51dd492be1a4b661`、
  Modify既定SHP1出力 `53c105f0ba31503a`。
- 旧期待追随: なし。

## テスト

- 新規`modify/test_compiler49_k05.py` 26/26 PASS
  （分母は本スイート26件のみ）。ソース経路の
  `keep` 競合3形・`keep-append` 対照3形・生成分空
  `keep` 受理3形、直接Payload競合5形＋対照2形、
  `fpgm=keep` の `maxFunctionDefs` 宣言1/6/10×実ID5・
  FDEF無し・保持prep ID7・保持glyph ID3、
  分類不変ハッシュ4件を含む。
- 関連回帰を逐次実行し全てexit 0（分母は各
  スイート単独、合算しない）: compiler49 26/26、
  48 19/19、47 18/18、46 30/30、45 45/45、
  44 54/54、43 52/52、42 69/69、41 53/53、
  40 67/67、39 33/33、38 46/46、
  k05_modify_api 110/110、k05_modify_types 49/49、
  storage_plan 39/39、stackpeak 55/55、
  test_modify 74/74、integration3 31/31、
  gs_errata（fails=0）、compiler2_replace 42/42、
  d03_shadow_modify 78/78、round5_zero_contour
  25/25、round6_k06 39/39、
  kit/patched/test_fullpath3（exit 0、
  UNINTEGRATEDのFAIL表示は維持）、
  kit/patched/test_storage_accounting 24/24、
  kit/patched/test_k05_typecheck（exit 0、
  UNINTEGRATED表示維持）。
  受け入れ31件は統合側で実行（本報告では合算
  しない）。

## 仕様・文書

- 仕様は変更履歴49追記のみ、条項新設なし、
  MUST行300・出現423不変を実測。編集後仕様
  SHA-256
  `66111f47e4b30268634f2a6f290c1be0d0e0ba2c32cb42053ec6b8625f03d5bb`。
  系統Bの生成表は旧仕様ハッシュで生成されて
  いるため、統合時に再生成・syncが必要である
  （変更履歴追記のみのため条項・候補集合の
  変化は想定しないが、統合時に要確認）。
- `modify/modify-profile.md`のcompiler48文の後に
  compiler49追随文を追加。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler49_k05.py`（新規）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴49）
- `modify/modify-profile.md`（追随文）
- `reports/compiler49-residual.md`（本報告）

## STATUS/README追随文案（統合側用）

- STATUS 第四十七弾・系統A: 「K05残FAIL縮小
  （Modifyのkeep分岐の生成分破棄とmaxFunctionDefs
  素通しの是正。資源計上の対称性監査をコンポーネント
  モードのkeep分岐へ広げ、fpgm/prep/cvt/gaspのkeepが
  生成分を黙って捨てて存在しない関数へのCALL・範囲外
  MIRP・未初期化大域読出しを含む出力を受理していた形を
  glyph_instr=keepと同形にTH073とし、fpgm=keepで
  maxFunctionDefsが実態より小さい既存値を素通ししていた
  形を既存最大ID・保持確定最大IDまで上げるよう是正。
  生成分が空のkeepと正常入力は不変。26/26、
  旧期待追随なし、分類不変形ハッシュ一致）」
- README残FAIL一覧への追記は不要（型検査の
  素通り項の範囲は不変）。

## 残FAIL

- 負の定数CVT添字と上界の証明できない動的
  CVT添字（計上不能、未定義動作範囲）、
  直接Program APIのraw CVT参照（出力指定
  そのものとしてパディングなし）、CVT
  パディング＋TH105規範の本文明記（変更履歴
  45が唯一の記述）。
- `MPS`／`GETINFO`／`GC`／`MD`／`RS`／
  `RCVT`由来と`MPPEM`そのもの（上界なし）の
  区間証明できない動的点番号、暗黙極値の
  大きさに依存する端、巻き戻り・中間積溢れを
  排除できない`ADD`／`SUB`／`MUL`、被除数が
  未証明な`DIV`・符号未証明の除数、証明
  できないRP間接参照（glyph入口RP、glyphの
  片枝のみSRP合流等）のZone 0計上、上界が
  65,534を超える形の頭打ち分。
- 入口に依存する単独raw、入口未証明経路
  （保持prep上のglyph等）の単独ブロック、
  ws_guard / analyze_raw_accessの入口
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
  maxZonesが要求0でも2（Standalone）と
  maxFunctionDefs下限80の安全側過剰、輪郭・
  点数系フィールドが実態より小さい破損Modify
  入力の保持（仕様5.7.8で保持可）は残る。
  証明できない保持FDEF ID（動的ID等）の
  maxFunctionDefs反映も残る（確定IDのみ反映。
  新規関数がある場合は従来どおりTH073で止まる）。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・
  完了宣言なし。rc64凍結版は不変。

## 疑い直す条件

- `keep` コンポーネントへ生成分を部分適用する
  意味論（例: 既存内容と生成分のマージ規則）が
  文面で定義された場合（現行は競合としてTH073）。
- 輪郭・点数系フィールドの実態再計算をModifyで
  必須化する裁定が出た場合（複合グリフの
  平坦化点数・深さ計算と破損入力のバイト変化が
  伴う）。
- CVT規範の本文明記を生成表再生成と一体で
  行う判断が出た場合。
- 負・無界CVT添字の実行時挙動が文面で
  一意化され、ガード挿入や診断へ寄せられる
  ようになった場合。
