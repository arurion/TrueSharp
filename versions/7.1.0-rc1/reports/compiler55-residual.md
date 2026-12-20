# コンパイラ第五十三弾 系統A 報告（2026-12-20）

K05残FAIL縮小。残FAIL「呼出・ジャンプ後に証明が切れる形」の
うち、保持コード資源走査と保持FDEF ID証明へ前方ジャンプ合流と
証明済み条件分岐の剪定を配線した。GA・凍結・完了宣言では
ない。UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を
維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を着手時・完了時に照合した。`ga-lean/`には触れて
いない（仕様編集に伴い生成表はstaleで、再生成・syncは
統合側）。ZIP再梱包・push・朝統合報告は統合担当に残す。
注釈なし素通りは意図的維持のまま、serif系TH067緩和は
ユーザー裁定が必要なため触れていない。

## 発見（是正前の実測）

- スタックピーク推定（stackpeak、compiler45）はジャンプCFGと
  証明済みIF剪定を持つ一方、保持2走査
  （`_scan_constant_resources`、`_scan_fdef_ids`）はジャンプで
  状態を全面未知化し、IFは両枝を常時合流していた。規則乖離が
  根本原因である。サイズ条件ジャンプは既存フォントのprepで
  慣用形である。
- 次はいずれも要求量0／証明不能で、宣言不足のまま受理・生成
  されていた: サイズ条件で`SZP2=1`復元を跳び越す保持
  prep／グリフ／fpgm（`SZP2=0; PUSH off; MPPEM<12; JROT;
  SZP2=1; GC点100`）は`maxTwilightPoints=0`・`maxZones=1`の
  まま、ジャンプ前に積んだ添字の`RS[100]`は`maxStorage=1`、
  `RCVT[100]`はcvt 1件のまま（Storage/CVTは割当ベースも
  宣言値から決まるため新規割当が保持スロット／エントリへ
  重なり得た）、条件ジャンプ後の保持FDEF ID 100は証明不能で
  `maxFunctionDefs=1`のまま・keep-appendで新規関数を足すと
  衝突しない形でもTH073になり得た。
- 証明済み条件でも同様だった: 証明済み真のIFのthen枝
  FDEF ID 100は両枝合流で非単点となり証明できず、証明済み
  条件で跳ばないJROF/JROTでも状態が未知化されていた。

## 是正内容

- `modify/modify_proto.py`に条件区間の真偽可能性
  `_cond_possible`を追加し、両走査へ配線した。単点
  オフセットの前方ジャンプ（オフセットはジャンプ命令自体の
  pc相対、stackpeakと同一規約）は着地で状態を合流する
  （条件ジャンプ: 区間和集合・ZP可能集合の和集合・RP/loop
  上界の最大・丸めモード一致時のみ保持。深さ不一致合流では
  stackだけ捨てる）。JMPRと証明済み条件で跳ぶ側だけの
  ジャンプは着地で状態を置換し（跳び越された区間のIDEF
  定義・FDEF定義は実行されないものとしてdefined集合・
  証明不能判定へ残さない）、証明済み条件で跳ばないジャンプは
  状態を保つ。証明済み条件のIFは到達不能枝を合流から外す
  （ELSE有無の4形）。
- 跳び越された区間の資源計上は従来どおり線形走査分を残す
  （安全側の過大計上。idef_countも含む）。構造
  （FDEF/IDEF/IF対応・defined集合・twilight計上停止状態）を
  跨ぐ着地、後方・非単点・範囲外オフセット、命令境界でない
  着地、再定義され得るジャンプopcodeは従来どおり未知化する。
- 入口スタック・入口ZP/RP/loop/丸めは仮定せず未知のまま。
  呼出・再定義opcodeの実行で状態証明は切れる。診断・誤拒否の
  追加は無い。宣言が実態以上の正常入力では何も変わらない。

## 生成バイト

- 変化は、今回証明できるようになった保持添字・点番号・
  保持FDEF IDが宣言／割当ベースを超える形の
  `maxp.maxStorage`／`maxTwilightPoints`／`maxZones`／
  `maxFunctionDefs`・`cvt `件数（0パディング）・新規
  Storage/CVT/関数割当位置（とチェックサム）に限定される。
  宣言が実態以上の正常入力は不変。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。DejaVuSansの保持要求量は
  (storage 148, cvt 254, twilight 0)で宣言
  (153, 255, 16)以下であり、過大計上は無い。システム
  フォント1,844件（glyf付きTTF）の保持要求量も全件宣言
  以下だった。
- 旧期待追随: 条件が定数真（`PUSHB(1); IF`）だった6形を
  残FAIL期待から証明済み期待へ追随した（理由コメント付き、
  期待緩和ではなく計上強化）。`modify/test_compiler54_k05.py`
  の深さ不一致合流RSと両枝不一致FDEF ID、
  `modify/test_compiler53_k05.py`の片枝のみPUSH RSと
  深さ不一致合流RS（後者は新規スイートへ移管）、
  `modify/test_compiler52_k05.py`のIF片枝のみPUSHと
  IF両枝不一致（新規スイートで固定）。

## テスト

- 新規`modify/test_compiler55_k05.py` 52/52 PASS
  （分母は本スイート52件のみ）。保持prep/glyph/fpgmの
  JROT跳越GC・JMPR跳越GC・ジャンプ前添字RS/RCVT・
  条件ジャンプ後FDEFの宣言修復、keep-append新規関数の
  BaseFDEF衝突回避、証明済み真IFの宣言修復、宣言以上不変、
  ジャンプ合流・証明済み条件（跳ぶ／跳ばない・区間条件・
  深さ不一致合流・入れ子同一着地・FDEF本体内・跳越IDEF）の
  単体証明、FDEF ID 8形、証明不能9形の残FAIL維持、
  DejaVu要求量<=宣言、分類不変ハッシュ3件を含む。
- 関連回帰36スイートを逐次実行し全てexit 0（分母は各
  スイート単独、合算しない）: compiler55 52/52、
  54 64/64、53 61/61、52 58/58、51 50/50、50 25/25、
  49 26/26、48 19/19、47 18/18、46 30/30、45 45/45、
  44 54/54、43 52/52、42 69/69、41 53/53、40 67/67、
  39 33/33、38 46/46、k05_modify_api 110/110、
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
  受け入れ31件は統合側で実行（本報告では合算しない）。

## 仕様・文書

- 仕様は変更履歴55追記のみ、条項新設なし、MUST行300・
  出現423不変を実測。編集後仕様SHA-256
  `de29cc7c3af1cf75ba98202366fe5693577ab09e20151286df747ff22e47ca2c`。
  系統Bの生成表は旧仕様ハッシュで生成されているため、
  統合時に再生成・syncが必要である（変更履歴追記のみのため
  条項・候補集合の変化は想定しないが、統合時に要確認）。
  CVT規範の本文明記は生成表再生成と一体で判断する課題として
  残置した。
- `modify/modify-profile.md`のcompiler54文の後に
  compiler55追随文を追加した。
- `STATUS.md`へ第五十三弾系統A分を追記した（統合報告・
  統合回帰総数は統合担当が追随する）。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler55_k05.py`（新規）
- `modify/test_compiler54_k05.py`（旧期待追随2形、理由
  コメント付き）
- `modify/test_compiler53_k05.py`（旧期待追随2形、理由
  コメント付き）
- `modify/test_compiler52_k05.py`（旧期待追随2形、理由
  コメント付き）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴55）
- `modify/modify-profile.md`（追随）
- `STATUS.md`（第五十三弾系統A分）
- `reports/compiler55-residual.md`（本報告）

## 残FAIL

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
  証明できないRP間接参照（glyph入口RP等）のZone 0
  計上、上界が65,534を超える形の頭打ち分。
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
  maxFunctionDefs下限80の安全側過剰、輪郭・点数系
  フィールドが実態より小さい破損Modify入力の保持
  （仕様5.7.8で保持可）は残る。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・完了宣言なし。
  rc64凍結版は不変。

## 疑い直す条件

- 保持コードの宣言修復ではなく破損入力として診断する
  裁定が出た場合（現行はcompiler48〜54と同形に宣言を
  実態へ上げる）。
- 後方ジャンプの不動点解析（ループ2周目の状態合流）を
  保持解析へ持ち込む判断が出た場合。
- 入口・コンポーネント跨ぎのZP/RP/loop/丸め状態（保持
  prep出口、呼出先の状態要約）を保持解析へ持ち込む
  判断が出た場合。
- IDEF再定義opcodeの使用箇所を復号して数える判断が
  出た場合（現行は再定義され得るopcodeを計上から外す）。
- 非単点FDEF IDの上界をBaseFDEF・maxFunctionDefsへ
  反映する判断が出た場合（現行は衝突判定の誤拒否を
  避けるため単点のみ確定とする）。
- CVT規範の本文明記を生成表再生成と一体で行う判断が
  出た場合。
- 輪郭・点数系フィールドの実態再計算をModifyで必須化
  する裁定が出た場合。
