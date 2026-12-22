# コンパイラ第六十四弾 系統A 報告（2026-12-22）

残FAIL縮小。他の必須テーブル（`head`／`maxp`／`cmap`／
`glyf`／`loca`／`post`）の直接 TTFont 検証を是正した。
GA・凍結・完了宣言ではない。UNINTEGRATED 3件ほか既知
残FAILは未解消（FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
と beta1 成果物ZIP SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
の不変を照合した（beta1 ZIPは上書きしていない）。
`ga-lean/`と生成表には触れていない（生成表再生成は
統合時に親が行う）。ZIP再梱包・push・朝統合報告更新は
親に残す。serif系TH067緩和はユーザー裁定が必要なため
触れていない。

## 選定理由

- compiler65残FAIL候補を比較した。実体化済み metrics
  辞書のグリフ欠落はファイル経路では生じず、直接APIで
  辞書を壊した場合の未捕捉 `KeyError`（クラッシュであり、
  黙って壊れた出力は出ない）。生バイト列が読めない形の
  `hhea`／`vhea` 宣言・長さは証明できない形であり、
  判定材料自体が無い。
- 他の必須テーブルの直接 TTFont は、`cmap`／`post`
  欠落で必須テーブルを欠いた出力が黙って生成される
  安全側でない既存受理であり、compiler62〜65
  （metrics宣言・ヘッダ長・片方だけの対・両方とも無い
  `hhea`／`hmtx`）の直接の続きでもある。

## 発見（是正前の実測）

- 合成フォント（`.notdef`／`H`／`A`）から必須テーブルを
  1件ずつ削除した入力は、ファイル経路では必須テーブル
  検査で `TH070` だったが、`open_input` を経ない直接
  TTFont（lazy・実体化済みとも）では次のとおりだった。
  - `cmap`／`post` 欠落: `make_plan`・`apply_modify` を
    素通りし、保存した出力のテーブル一覧に当該必須
    テーブルが無かった（黙認）。
  - `head`／`maxp`／`glyf`／`loca` 欠落: `make_plan`
    内で未捕捉 `KeyError`（当該タグ）となった。
- `hhea`／`hmtx` 片方・両方欠落は compiler64/65 で
  `apply_modify` 冒頭の `TH070` となっていたが、
  `make_plan` 段では素通りしていた。

## 是正内容

- `modify/modify_proto.py` に `_check_required_tables`
  を追加し、必須テーブル全般（`REQUIRED_TABLES` =
  `head`／`maxp`／`hhea`／`hmtx`／`cmap`／`glyf`／
  `loca`／`post`）の欠落を、欠けた内容が他のテーブル
  から一意に定まらず修復できないため、構造として
  読めない入力として `TH070` で止める（仕様5.7.1節の
  `loca` 切断・`glyf` 切断、compiler62〜65 と同扱い。
  新規診断コードなし。メッセージはファイル経路の従来
  「必須テーブル {tag} がない」と同一で、複数欠落時は
  `REQUIRED_TABLES` の順で最初の欠落を報告する）。
- 判定は `open_input`（従来の必須テーブル検査を本関数へ
  置換）・`make_plan` 冒頭・`apply_modify` 冒頭の全入口
  で行う。`make_plan` 後に削除された形や `make_plan` を
  経ない直接 `apply_modify` でも部分変更前に止まる。
  `hhea`／`hmtx` 欠落の判定は `apply_modify` 冒頭から
  `make_plan` 冒頭へ前倒しになる（計上強化方向）。
- 有無の判定は lazy テーブルを実体化しない
  （実フォント4件で検査前後の実体化状態不変をテストで
  固定）。両方とも無い `vhea`／`vmtx` は垂直メトリクス
  なしの正常形として不変。
- 必須テーブルが存在するが内容が構造不正な形の全般
  検証は残FAILとする（個別是正済みの範囲を除く。
  ファイル経路の必須テーブル検査も有無のみだった）。

## 生成バイト

- 変化は、必須テーブルを欠いた直接 TTFont の従来の
  「欠落出力の黙認」（`cmap`／`post`）・「未捕捉
  `KeyError`」（`head`／`maxp`／`glyf`／`loca`）・
  「`make_plan` 素通り」（`hhea`／`hmtx`）から
  `TH070` 拒否への変更のみである（受理範囲の縮小は
  この構造として読めない形のみ。ファイル経路は従来
  どおり必須テーブル検査で `TH070`、メッセージも同一）。
  必須テーブルが揃った正常入力は不変である。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随は計上強化方向のみ:
  `test_compiler64_k05.py` の直接TTFont片方欠落と
  `test_compiler65_k05.py` の直接TTFont両方欠落で、
  `make_plan` 呼び出しを `TH070` 捕捉範囲へ移した
  （理由コメント付き。件数は不変）。

## テスト

- 新規`modify/test_compiler66_k05.py` 41/41 PASS
  （分母は本スイート41件のみ）。ファイル経路6タグ・
  `allow_checksum_mismatch`・直接Payload metrics の
  `TH070`（出力ファイルが作られないことも確認）、
  直接TTFont（lazy・実体化済み）6タグの `make_plan`
  `TH070` とテーブル集合不変、`make_plan` 後削除
  （`head`／`cmap`／`post`）の `apply_modify` `TH070`、
  複数欠落の報告順2形、`hhea`／`hmtx` 両方欠落の
  維持、stub単体7形、正常入力（v対両方なし含む）の
  不変・読可、実フォント4件の実体化なし、分類不変
  ハッシュ3件を含む。
- 関連回帰48スイートを逐次実行し全てexit 0（分母は各
  スイート単独、合算しない。受け入れ31件は統合側）:
  compiler66 41/41、65 25/25、64 31/31、63 29/29、
  62 31/31、59 38/38、58 37/37、57 30/30、56 26/26、
  55 52/52、54 64/64、53 61/61、52 58/58、51 50/50、
  50 25/25、49 26/26、48 19/19、47 18/18、46 30/30、
  45 45/45、44 54/54、43 52/52、42 69/69、41 53/53、
  40 67/67、39 33/33、38 46/46、k05_modify_api
  110/110、k05_modify_types 49/49、storage_plan
  39/39、stackpeak 55/55、test_modify 74/74、
  integration3 31/31、gs_errata（fails=0）、
  compiler2_replace 42/42、d03_shadow_modify 78/78、
  round5_zero_contour 25/25、round6_k06 39/39、
  compiler8_cjk_perf 29/29、compiler9_save_perf
  34/34、kit/patched/test_fullpath3（exit 0、
  UNINTEGRATEDのFAIL表示は維持）、
  kit/patched/test_storage_accounting 24/24、
  kit/patched/test_k05_typecheck（exit 0、UNINTEGRATED
  表示維持）、test_compiler4 35/35、
  test_compiler5_refs 25/25、test_compiler60_beta
  43/43、test_compiler61_license 23/23、test_cli
  60/60。

## 仕様・文書

- 仕様は変更履歴66追記のみ、条項新設なし、MUSTを含む
  行数300不変を実測。編集前仕様SHA-256
  `fceadec05fed0543a8a2fa08e0cbe42bc9c0aaf3557064a42af727fbe7572696`
  （compiler65統合終了状態と一致）、編集後
  `8d52b2227304d3413ffa4026afb5dcc1d29d66ad4a9042b79da30201a26c7bd9`。
  生成表再生成はしていない（並行系統Bが `ga-lean/` を
  編集するため、統合時に親が行う）。
- `modify/modify-profile.md`のcompiler65文の後に
  compiler66追随文を追加した。
- `STATUS.md`・ZIP再梱包・push・統合報告は統合担当に
  残す（本弾では触れていない）。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler66_k05.py`（新規）
- `modify/test_compiler64_k05.py`（旧期待追随、理由
  コメント付き）
- `modify/test_compiler65_k05.py`（旧期待追随、理由
  コメント付き）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴66）
- `modify/modify-profile.md`（追随）
- `reports/compiler66-residual.md`（本報告）

## 残FAIL

- 実体化済み metrics 辞書のグリフ欠落（直接APIで辞書を
  壊すと未捕捉 `KeyError`）、生バイト列が読めない形の
  `hhea`／`vhea` 宣言・長さ、宣言が有効だが生長に
  末尾余分バイトがある形の余分バイト自体（保持。解釈は
  宣言どおり）、必須テーブルが存在するが内容が構造
  不正な形の全般検証（個別是正済みの範囲を除く）。
- 先行点の無いアンカー・範囲外点番号（ファントム点
  含む）・循環・欠落コンポーネント・var複合・切断
  グリフヘッダ・非整数座標の実態、平坦化点数上限
  （262,144点）超過、タイト実態のint16超過分、差1未満
  の内向き丸め（正常範囲として意図的に維持）、ソース
  経路metricsのrsb幅計算が修復前ヘッダを使う点、bbox
  属性の無い展開済みグリフ、`minRightSideBearing`／
  `xMaxExtent` 実態のint16超過分、`hhea.ascender`／
  `descender`・`OS/2` メトリクス系（設計値のため
  対象外）、循環・欠落・切断・var複合の平坦化（輪郭・
  点数系maxp）、実態が65,535を超える形の頭打ち分。
- 後方ジャンプ（ループ出口・2周目で変わる状態）越しの
  保持添字・点番号・FDEF ID、非単点・動的・範囲外
  オフセットのジャンプ、命令境界でない着地、構造
  （FDEF/IDEF/IF対応）を跨ぐ着地、呼出・再定義opcode
  越しの状態、入口・他コンポーネントから持ち越される
  ZP/RP/loop/丸め状態下の保持Zone 0参照、未知loopの
  最初の点群、動的IDEF以後の復号、IDEF再定義opcodeの
  使用箇所の復号、直接PayloadのZone 0参照／Storage／
  CVT添字（呼出側申告の範囲）。
- 上界の証明できない動的・負・65,535以上の保持点番号／
  Storage／CVT添字、`ROUND`／`NROUND`自体由来の
  添字・点番号、深さ不一致合流・片枝のみの深さ変化
  （条件が証明できない場合）で証明が切れる形。
- 非単点・動的・範囲外・呼出越し・再定義opcode越しの
  保持FDEF ID（新規関数が無い場合のその宣言不足、
  `keep-append`で新規関数を足す場合の保持`fpgm`証明
  不能FDEFはTH073）、警告付き保持命令列と関数本体
  ピーク＋呼出深度合成の保持スタックピーク、直接
  Program APIのraw CVT参照、CVTパディング＋TH105規範
  の本文明記（変更履歴45が唯一の記述）。
- 負の定数CVT添字と上界の証明できない動的CVT添字
  （生成側）、`MPS`／`GETINFO`／`GC`／`MD`／`RS`／
  `RCVT`由来と`MPPEM`そのもの（上界なし）の区間証明
  できない動的点番号、暗黙極値の大きさに依存する端、
  巻き戻り・中間積溢れを排除できない`ADD`／`SUB`／
  `MUL`、被除数が未証明な`DIV`・符号未証明の除数、
  証明できないRP間接参照のZone 0計上、上界が65,534を
  超える形の頭打ち分。
- 入口に依存する単独raw、入口未証明経路（保持prep上の
  glyph等）の単独ブロック、ws_guard /
  analyze_raw_accessの入口loop=1・入口深度前提、
  generate型由来解析の入口loop未証明形、単点クランプの
  無いSROUND下/同点ODD・EVEN（個数）、ROUND/NROUND
  由来個数、非exact MUL/DIVの正確値、CEILING溢れ域の
  値、証明不能推移呼出may合流、到達不能入れ子ブロック
  入口証明、tz_*最終値、注釈なし素通り（後方互換のため
  意図的維持、strict_typesあり）、型証明不能WS[]、
  保持上限超過。stackpeakは上位4要素の区間とwidening
  閾値の範囲での推定であり、丸めモードは追跡しない。
  maxZonesが要求0でも2（Standalone）と
  maxFunctionDefs下限80の安全側過剰は残る。
- UNINTEGRATED 3件はFAIL維持。GA・凍結・完了宣言なし。
  rc64凍結版は不変。

## 疑い直す条件

- 必須テーブルを欠いた入力を既定内容の合成で補完修復
  する裁定が出た場合（現行は意味が一意に定まらない
  ため TH070 とする。必須テーブルを持たない実書体が
  Modify 入力として正当と認められれば再検討）。
- 実体化済み metrics 辞書の欠落を診断対象へ広げる判断が
  出た場合（現行は残FAILとして保持）。
- 必須テーブルの内容の構造検証全般を入口へ持ち込む
  判断が出た場合（現行は有無のみ＋個別是正済み範囲）。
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
