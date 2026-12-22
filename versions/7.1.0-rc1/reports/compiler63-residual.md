# コンパイラ第六十一弾 系統A 報告（2026-12-22）

K05残FAIL縮小。残FAIL「宣言欄自体が読めない切断
`hhea`／`vhea`」を、長さが固定長36Bでない形（切断・過長）
として是正した。GA・凍結・完了宣言ではない。UNINTEGRATED
3件ほか既知残FAILは未解消（FAIL表示を維持）。rc64凍結ZIP
SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
と beta1 成果物ZIP SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
の不変を照合した（beta1 ZIPは上書きしていない）。
`ga-lean/`と生成表には触れていない（仕様編集に伴い生成表は
staleで、再生成・syncは統合側）。ZIP再梱包・push・STATUS・
統合報告は統合担当に残す。注釈なし素通りは意図的維持のまま、
serif系TH067緩和はユーザー裁定が必要なため触れていない。

## 選定理由

- compiler62残FAIL候補を全て実測で比較した。片方だけの
  テーブルは `vhea` のみでは出力が読め（垂直メトリクス欠落
  のみ）、`vmtx` のみでは出力 `vmtx` が読めないが垂直系に
  限る。実体化済み metrics 辞書のグリフ欠落はファイル経路
  では生じず、直接APIで辞書を壊した場合の未捕捉 `KeyError`
  である。末尾余分バイトは出力が読め解釈も宣言どおりで
  実害がない。
- 切断 `hhea` は必須テーブルの破損であり、出力フォント
  全体が読めない点で一段重い。compiler62（metrics-count
  修復）の直接の続きでもある。過長形も同じく読めないため
  同じ長さ検査で扱う（候補の切断形を広げた範囲であり、
  正常標本に過長形はない。下記）。

## 発見（是正前の実測）

- チェックサムまで整合させた `hhea` 20B／35B／0B・
  `vhea` 20B／0B の入力は、`allow_checksum_mismatch` なしで
  整列のみでも受理・生成され、出力の当該テーブル長も
  破損したままだった。出力 `hhea`／`vhea` を fontTools で
  読むと `struct.error: unpack requires a buffer of 36
  bytes` となり、読めないフォントが出力されていた。
- テーブル末尾へ4B挿入し後続オフセットとチェックサムを
  整合させた `hhea`／`vhea` 40B（過長）も同形で受理され、
  出力は同じく読めなかった。
- 直接 TTFont（lazy）経路でも `make_plan`・`apply_modify`
  を素通りしていた（`open_input` 経由でも同様）。

## 是正内容

- `modify/modify_proto.py` の `_repair_metrics_count` 冒頭に
  長さ検査を追加した（呼び出し箇所は従来どおり `open_input`
  と `apply_modify` 冒頭の両方、冪等）。未実体化
  `hhea`／`vhea` の生バイト長が36Bでなければ、構造として
  読めない入力として `TH070` で止める（仕様5.7.1節の
  loca 切断・glyf 切断、compiler62 の生長から一意に
  定まらない宣言と同扱い。新規診断コードなし）。
  欠けた欄（`ascender` 等）や余分バイトの意味は生長から
  一意に定まらないため修復はしない。
- 検査はグリフ数や metrics テーブルの有無に依存しない
  （`vmtx` の無い切断 `vhea` も出力に残れば読めないため
  止める）。実体化済み `hhea`／`vhea` は保存時に36Bへ
  再コンパイルされるため触れない。生バイト列が読めない形
  （reader 無し等）は証明できないため数えず残FAILとする。
- 正常不変の実測: システムフォント1,845件で `hhea` は
  全件36B、`vhea` を持つ3件も全件36B。DejaVuSans・
  DejaVuSansMono・NotoSans-BoldItalic・Sazanami は修復0件で
  hhea/hmtx 未実体化のままであることをテストで固定した。

## 生成バイト

- 変化は、長さ36Bでない `hhea`／`vhea` の従来の「黙って
  読めない出力」から `TH070` 拒否への変更のみである
  （受理範囲の縮小はこの構造として読めない形のみ）。
  長さ36Bの正常入力は不変である。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随は1形のみ（計上強化方向）:
  `test_compiler62_k05.py` の stub 切断hhea が「触れない
  （残FAIL）」から「TH070」へ変わった。理由コメント付き。

## テスト

- 新規`modify/test_compiler63_k05.py` 29/29 PASS
  （分母は本スイート29件のみ）。チェックサム整合した
  `hhea` 0/10/20/35B・`vhea` 0/20/35B・過長40B両組の
  `TH070`（出力ファイルが作られないことも確認）、
  `allow_checksum_mismatch` でも継続しないこと、ソース
  metrics・直接Payload metrics 経路、直接TTFont経路、
  stub単体（35/37B・`vmtx` 無し切断 `vhea`・過長、
  36B有効宣言の不変、実体化済みの不変、生バイト列なしの
  残FAIL保持）、正常 h/v 両組の不変・読可、compiler62
  修復の維持、実フォント4件の修復0件・未実体化、分類
  不変ハッシュ3件を含む。
- 関連回帰45スイートを逐次実行し全てexit 0（分母は各
  スイート単独、合算しない。受け入れ31件は統合側）:
  compiler63 29/29、62 31/31、59 38/38、58 37/37、
  57 30/30、56 26/26、55 52/52、54 64/64、53 61/61、
  52 58/58、51 50/50、50 25/25、49 26/26、48 19/19、
  47 18/18、46 30/30、45 45/45、44 54/54、43 52/52、
  42 69/69、41 53/53、40 67/67、39 33/33、38 46/46、
  k05_modify_api 110/110、k05_modify_types 49/49、
  storage_plan 39/39、stackpeak 55/55、test_modify 74/74、
  integration3 31/31、gs_errata（fails=0）、
  compiler2_replace 42/42、d03_shadow_modify 78/78、
  round5_zero_contour 25/25、round6_k06 39/39、
  compiler8_cjk_perf 29/29、compiler9_save_perf 34/34、
  kit/patched/test_fullpath3（exit 0、UNINTEGRATEDの
  FAIL表示は維持）、
  kit/patched/test_storage_accounting 24/24、
  kit/patched/test_k05_typecheck（exit 0、UNINTEGRATED
  表示維持）、test_compiler4 35/35、
  test_compiler5_refs 25/25、test_compiler60_beta 43/43、
  test_compiler61_license 23/23、test_cli 60/60。

## 仕様・文書

- 仕様は変更履歴63追記のみ、条項新設なし、MUSTを含む行数
  300不変を実測。編集後仕様SHA-256
  `f2a98cfc66f9c7c93111f691af8f44a47a4ddfbd4bbeea20f6bbee3341f05acf`。
  系統Bの生成表は旧仕様ハッシュで生成されているため、
  統合時に再生成・syncが必要である（変更履歴追記のみの
  ため条項・候補集合の変化は想定しないが、統合時に
  要確認）。CVT規範の本文明記は生成表再生成と一体で
  判断する課題として残置した。
- `modify/modify-profile.md`のcompiler62文の後に
  compiler63追随文を追加した。
- `STATUS.md`・ZIP再梱包・push・統合報告は統合担当に
  残す（本弾では触れていない）。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler63_k05.py`（新規）
- `modify/test_compiler62_k05.py`（旧期待追随1形、理由
  コメント付き）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴63）
- `modify/modify-profile.md`（追随）
- `reports/compiler63-residual.md`（本報告）

## 残FAIL

- 片方だけのメトリクステーブル（`vhea` のみ・`vmtx` のみ等。
  実測では `vmtx` のみは出力 `vmtx` が読めず、`vhea` のみは
  垂直メトリクス欠落のまま受理）、実体化済み metrics 辞書の
  グリフ欠落（直接APIで辞書を壊すと未捕捉 `KeyError`）、
  生バイト列が読めない形の `hhea`／`vhea`、宣言が有効だが
  生長に末尾余分バイトがある形の余分バイト自体（保持。
  解釈は宣言どおり）。
- 先行点の無いアンカー・範囲外点番号（ファントム点含む）・
  循環・欠落コンポーネント・var複合・切断グリフヘッダ・
  非整数座標の実態、平坦化点数上限（262,144点）超過、
  タイト実態のint16超過分、差1未満の内向き丸め（正常
  範囲として意図的に維持）、ソース経路metricsのrsb幅
  計算が修復前ヘッダを使う点、bbox属性の無い展開済み
  グリフ、`minRightSideBearing`／`xMaxExtent` 実態の
  int16超過分、`hhea.ascender`／`descender`・`OS/2`
  メトリクス系（設計値のため対象外）、循環・欠落・切断・
  var複合の平坦化（輪郭・点数系maxp）、実態が65,535を
  超える形の頭打ち分。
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

- 長さ36Bでない `hhea`／`vhea` を欠けた欄の補完や余分
  バイトの切り捨てで修復する裁定が出た場合（現行は意味が
  一意に定まらないため TH070 とする。36Bでない実書体が
  見つかれば再検討）。
- 片方だけのメトリクステーブルや実体化済み metrics 辞書の
  欠落を診断対象へ広げる判断が出た場合（現行は残FAILと
  して保持）。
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
