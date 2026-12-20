# コンパイラ第五十弾 系統A 報告（2026-12-20）

K05残FAIL縮小。残FAIL「証明できない保持 FDEF ID
（動的 ID 等）の `maxFunctionDefs` 反映」の証明可能な
部分集合として、保持 FDEF ID の証明範囲を拡大した。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか
既知残FAILは未解消（FAIL表示を維持）。rc64凍結ZIP
SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を着手時・完了時に照合した。`ga-lean/`には
触れていない（仕様編集に伴い生成表はstaleで、
再生成・syncは統合側）。ZIP再梱包・git push・
朝統合報告更新は統合担当に残す。注釈なし素通りは
意図的維持のまま、serif系TH067緩和はユーザー裁定が
必要なため触れていない。STATUSへは第五十弾系統Aの
追随を末尾形式に合わせて入れた。

## 発見（是正前の実測）

- 50+50 の計算で ID 100 を定義する保持 FDEF
  （`PUSHB 50,50; ADD; FDEF; ENDF`）が、
  `fpgm=keep`・`maxFunctionDefs=1` では宣言51のまま、
  保持 `prep` では宣言1のまま受理・生成された。
  `keep-append` では `BaseFDEF=51` となり、新規関数が
  保持関数100へ衝突し得た。既存 `fpgm` 最大ID走査が
  `PUSH` だけを模擬し `ADD`／`SWAP`／`POP`／`MPPEM`
  等を無視していたためである（`SWAP` 後の ID 100 も
  1 と数え、動的 ID `PUSH 5; MPPEM; FDEF` は下に
  残った 5 を ID と誤認して宣言6になっていた）。
- 逆に保持 `prep`／グリフの計算 ID は直前 `PUSH` で
  ないため証明不能とされ、衝突しない新規関数追加でも
  `TH073` になっていた（誤拒否）。

## 是正内容

- `modify/modify_proto.py` に定数スタック模擬による
  FDEF ID 証明走査 `_scan_fdef_ids` を新設し、既存
  `fpgm` 最大ID（`existing_max_fdef`、すなわち
  `BaseFDEF` と `fpgm=keep` の宣言修復）と保持
  `prep`／グリフの確定 ID（`_retained_fdef_ids`、
  衝突ガードと宣言修復）の両方へ使った。証明できる
  のは定数演算（exact な `MUL`／`DIV` を含む。
  `ODD`／`EVEN`・`ROUND`／`NROUND` は丸め状態・
  エンジン補償に依存するため畳まない）、スタック操作
  （`DUP`／`POP`／`SWAP`／`CINDEX`／`MINDEX`／
  `ROLL` 等）、両枝一致の分岐合流、`FDEF`／`IDEF`
  本体セグメント（入れ子・`IDEF` 本体内定義を含む）
  で決まる ID 0..65534 である。入口スタックは仮定
  せず未知とし、呼出・同一セグメントのジャンプ・
  再定義 opcode の実行・分岐合流で証明が切れる形、
  動的・範囲外 ID は証明不能のまま残す。FDEF 本体内
  のジャンプは ID 証明に影響しないため証明できる
  （旧期待追随1件、`test_compiler4.py`）。
- 他コンポーネント／Payload の `IDEF` 再定義は実行
  順序で遮断する。保持 `prep` は保持／生成 `fpgm` の
  `IDEF`、保持グリフは保持／生成の全コンポーネント
  （自身の `IDEF` は命令列内順序で処理するため除く）
  の `IDEF` が先に定義され得るものとして扱う。
  グリフの `IDEF` は `prep` より後なので `prep` の
  証明を遮断しない。動的 `IDEF`・`PUSH` 系／`IDEF`
  自体・構造 opcode（`IF`／`ELSE`／`EIF`／`ENDF`）
  の再定義は復号・構造が確定しないため、FDEF を
  含む命令列では証明不能とする。
- `keep-append` で新規関数を足す場合、既存 `fpgm` に
  証明不能 FDEF があれば `BaseFDEF` の衝突を証明
  できないため原因として列挙し `TH073` とする
  （診断追加はこの形のみ。従来は粗い最大IDを無検査
  で使っていた）。新規関数が無い場合の証明不能分は
  宣言不足のまま残FAILとする。
- 証明済み ID は証明不能 FDEF が混ざる命令列でも
  宣言修復（`fdef_maxima`）へ残す。
- 実フォントでは DejaVu系8書体いずれも `fpgm` の
  全 FDEF が証明でき、最大IDは従来値と一致した
  （Sans系7・Serif系6等、宣言は最大ID+1）。

## 生成バイト

- 変化は、計算で決まる保持 ID が宣言／`BaseFDEF`
  より大きい形の `maxp.maxFunctionDefs` と新規関数
  ID 配置（とチェックサム）、および粗い旧走査が過大
  に数えていた形（`PUSH 1,100; SWAP; FDEF` の ID 1 を
  100 と数える等）で宣言／`BaseFDEF` が正確値へ
  下がる分に限定される。宣言が実態以上の正常入力は
  不変。
- 分類不変形は compiler40/41 のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随: 1件（`test_compiler4.py` の FDEF
  本体内ジャンプ。ID は FDEF 時点でポップ済みのため
  証明拡大方向。ジャンプが FDEF より前にある形は
  証明不能のままテストへ追加）。

## テスト

- 新規 `modify/test_compiler52_k05.py` 60/60 PASS
  （分母は本スイート60件のみ）。保持 fpgm/prep/glyph
  の計算 ID 宣言修復、keep-append の BaseFDEF、
  宣言以上不変、過大計上の正確値化、動的 ID の残FAIL、
  衝突 TH073、証明不能 fpgm の TH073 と新規関数なし
  受理、証明済み＋動的混在、他コンポーネント IDEF
  遮断の実行順序4形、定数演算・スタック操作・分岐・
  入れ子・IDEF 本体の証明21形、証明不能12形、
  DejaVuSans 最大ID一致、分類不変ハッシュ3件を含む。
- 関連回帰を逐次実行し全て exit 0（分母は各スイート
  単独、合算しない）: compiler52 60/60、51 50/50、
  50 25/25、49 26/26、48 19/19、47 18/18、
  46 30/30、45 45/45、44 54/54、43 52/52、
  42 69/69、41 53/53、40 67/67、39 33/33、
  38 46/46、k05_modify_api 110/110、
  k05_modify_types 49/49、storage_plan 39/39、
  stackpeak 55/55、test_modify 74/74、
  integration3 31/31、gs_errata（fails=0）、
  compiler2_replace 42/42、d03_shadow_modify 78/78、
  round5_zero_contour 25/25、round6_k06 39/39、
  compiler8_cjk_perf 29/29、compiler9_save_perf
  34/34、kit/patched/test_fullpath3（43/43、exit 0、
  UNINTEGRATEDのFAIL表示は維持）、
  kit/patched/test_storage_accounting 24/24、
  kit/patched/test_k05_typecheck（154/154、exit 0、
  UNINTEGRATED表示維持）、test_compiler4 35/35、
  test_compiler5_refs 25/25。
  受け入れ31件は統合側で実行（本報告では合算しない）。

## 仕様・文書

- 仕様は変更履歴52追記のみ、条項新設なし、
  MUST行300・出現423不変を実測。編集後仕様
  SHA-256
  `2880c9525f25f2c7fce958e34ca7abc18d1b2a065d035d704f5e2781ae192c3d`。
  系統Bの生成表は旧仕様ハッシュで生成されている
  ため、統合時に再生成・syncが必要である（変更履歴
  追記のみのため条項・候補集合の変化は想定しないが、
  統合時に要確認）。CVT規範の本文明記は生成表
  再生成と一体で判断する課題として残置した。
- `modify/modify-profile.md` の静的証明の範囲の
  FDEF ID 確定条件を定数スタック模擬へ追随し、
  compiler51文の後に compiler52追随文を追加。
- `STATUS.md` へ第五十弾系統Aの追随を追加。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler52_k05.py`（新規）
- `test_compiler4.py`（旧期待追随1件）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴52）
- `modify/modify-profile.md`（追随）
- `STATUS.md`（第五十弾系統A追随）
- `reports/compiler52-residual.md`（本報告）

## 残FAIL

- 動的・範囲外・同一セグメントのジャンプ後・呼出越し・
  再定義 opcode 越しの保持 FDEF ID（新規関数が無い
  場合のその宣言不足、`keep-append` で新規関数を
  足す場合の保持 `fpgm` 証明不能 FDEF は TH073）、
  動的 IDEF 以後の復号、入口・他コンポーネントから
  持ち越される ZP/RP/loop 状態下の保持 Zone 0 参照、
  動的・負・65,535以上の保持点番号、分岐合流・呼出・
  ジャンプ後に証明が切れる形、未知 loop の点群、
  IDEF 再定義 opcode の使用箇所の復号、直接 Payload
  の Zone 0 参照（呼出側申告 `max_twilight` の範囲）。
- 動的・負・65,535以上の定数 Storage/CVT 添字、
  警告付き保持命令列と関数本体ピーク＋呼出深度合成の
  保持スタックピーク、直接 Payload の Storage/CVT
  添字（呼出側申告の範囲）、直接 Program API の raw
  CVT 参照、CVTパディング＋TH105規範の本文明記
  （変更履歴45が唯一の記述）。
- 負の定数CVT添字と上界の証明できない動的CVT添字
  （生成側）、`MPS`／`GETINFO`／`GC`／`MD`／`RS`／
  `RCVT`由来と`MPPEM`そのもの（上界なし）の区間証明
  できない動的点番号、暗黙極値の大きさに依存する端、
  巻き戻り・中間積溢れを排除できない`ADD`／`SUB`／
  `MUL`、被除数が未証明な`DIV`・符号未証明の除数、
  証明できないRP間接参照（glyph入口RP、glyphの
  片枝のみSRP合流等）のZone 0計上、上界が65,534を
  超える形の頭打ち分。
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
- UNINTEGRATED 3件はFAIL維持。GA・凍結・
  完了宣言なし。rc64凍結版は不変。

## 疑い直す条件

- 保持コードの宣言修復ではなく破損入力として
  診断する裁定が出た場合（現行はcompiler48〜51と
  同形に宣言を実態へ上げる）。
- 新規関数が無い場合の証明不能保持 FDEF も診断する
  裁定が出た場合（現行は宣言不足のまま残し、
  `keep-append` で新規関数を足す場合のみ TH073）。
- 入口・コンポーネント跨ぎのZP/RP/loop状態（保持
  prep出口、呼出先の状態要約）を保持解析へ持ち込む
  判断が出た場合。
- IDEF再定義opcodeの使用箇所を復号して数える判断が
  出た場合（現行は再定義され得るopcodeを計上から
  外す）。
- 輪郭・点数系フィールドの実態再計算をModifyで
  必須化する裁定が出た場合（複合グリフの
  平坦化点数・深さ計算と破損入力のバイト変化が
  伴う）。
- CVT規範の本文明記を生成表再生成と一体で
  行う判断が出た場合。
- 負・無界CVT添字の実行時挙動が文面で
  一意化され、ガード挿入や診断へ寄せられる
  ようになった場合。
