# コンパイラ第六十五弾 系統A 報告（2026-12-22）

残FAIL縮小。実体化済み metrics 辞書のグリフ欠落を
是正した。GA・凍結・完了宣言ではない。UNINTEGRATED
3件ほか既知残FAILは未解消（FAIL表示を維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
と beta1 成果物ZIP SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`
の不変を照合した（beta1 ZIPは上書きしていない）。
`ga-lean/`と生成表には触れていない（生成表再生成は
統合時に親が行う）。ZIP再梱包・push・朝統合報告更新は
親に残す。serif系TH067緩和はユーザー裁定が必要なため
触れていない。

## 選定理由

- compiler66残FAIL候補を比較した。必須テーブル内容の
  構造不正全般は範囲が広く、生バイト列が読めない形・
  末尾余分バイトは判定材料自体が無いか保持が正しい形で
  ある。実体化済み metrics 辞書のグリフ欠落は
  compiler62〜66（metrics宣言・ヘッダ長・片方だけの対・
  両方とも無い `hhea`／`hmtx`・必須テーブル全般）の
  直接の続きであり、欠けた値が一意に定まらない点も
  同形である。
- なお比較の過程で、`head.unitsPerEm` 範囲外
  （0／1／15／16385／65535）の直接 TTFont が
  `make_plan`・`apply_modify` を素通りし範囲外のまま
  出力される形も実測した（ファイル経路は `TH070`）。
  本弾では1件に絞り、これは必須テーブル内容の構造不正
  の一例として残FAILへ明記する。

## 発見（是正前の実測）

- 合成フォント（`.notdef`／`H`／`A`）の実体化済み
  `hmtx.metrics` から1グリフを削除した直接 TTFont は、
  `make_plan`・`apply_modify`（整列のみ）を素通りし、
  保存時に未捕捉 `KeyError`（当該グリフ名）となった。
  Payload metrics 明示時は `apply_modify` 内で未捕捉
  `KeyError` となった。ただし Payload metrics が欠けた
  gid 自体を明示指定する形は、その値で補完されて
  受理・生成されていた。
- `vhea`／`vmtx` 対を合成した入力で `vmtx.metrics`
  から1グリフを削除した形も素通りし、保存時に未捕捉
  `KeyError` となった。`hmtx.metrics` が辞書でない形
  （`None` 等）は保存時に未捕捉 `TypeError` となった。
- ファイル経路では fontTools が全グリフ分を実体化する
  ため、この形は生じない。グリフ順に無い余分な辞書
  項目は保存時に無視され、出力は正常だった。

## 是正内容

- `modify/modify_proto.py` に
  `_check_materialized_metrics` を追加し、実体化済み
  `hmtx`／`vmtx` の metrics 辞書にグリフ順のグリフが
  無い形と、metrics が辞書でない形を、欠けた
  advance／lsb が他のテーブルから一意に定まらず修復
  できないため構造として読めない入力として `TH070`
  で止める（仕様5.7.1節の `loca` 切断・`glyf` 切断、
  compiler62〜66 と同扱い。新規診断コードなし。
  複数欠落時はグリフ順の最初、`hmtx`／`vmtx` 両方
  欠落時は `hmtx` を報告する）。
- 判定は `open_input`・`make_plan` 冒頭・
  `apply_modify` 冒頭の全入口で行う（CLI・ソース経路・
  `modify_file` はこの経路を通る）。`make_plan` 後に
  削除された形や `make_plan` を経ない直接
  `apply_modify` でも部分変更前に止まる。
- 判定は実体化済みテーブルだけを見て、lazy テーブルは
  実体化しない（生バイト列の宣言・長さは
  `_repair_metrics_count` の担当のまま）。グリフ順が
  読めない形は証明できないため数えず残FAILとする。
- Payload metrics が欠けた gid を明示指定する形は、
  その値で一意に定まり従来どおり受理・生成されて
  いたため止めない（`vmtx` を補う Payload 欄は無い
  ため `vmtx` の欠落は補完指定があっても `TH070`）。
  グリフ順に無い余分な辞書項目は保存時に無視される
  ため対象外とし、metrics 値の形・範囲の不正は
  残FAILとする。

## 生成バイト

- 変化は、実体化済み metrics 辞書の欠落・非辞書形の
  従来の「素通り後に保存時／適用段で未捕捉例外」から
  `TH070` 拒否への変更のみである（受理範囲の縮小は
  この構造として読めない形のみ。Payload metrics の
  補完形と余分な辞書項目は従来どおり受理する）。
  正常入力は不変である。
- 分類不変形はcompiler40/41のピンでハッシュ一致:
  Standalone単独SHP1 `a3b67c187929913b`、Alignのみ
  `9d2643200f39f2b7`、Modify既定SHP1出力
  `53c105f0ba31503a`。
- 旧期待追随は無し（関連回帰49スイート全exit 0で、
  旧テストの期待変更は不要だった）。

## テスト

- 新規`modify/test_compiler67_k05.py` 40/40 PASS
  （分母は本スイート40件のみ）。`hmtx`／`vmtx` 各
  3グリフ欠落の `make_plan` `TH070` と辞書不変、
  複数欠落・両方欠落の報告順、`make_plan` 後削除
  （`hmtx`／`vmtx`）と `make_plan` 迂回の
  `apply_modify` `TH070`、Payload metrics の
  補わない欠落2形 `TH070` と補完形の従来受理、
  metrics 非辞書3形、余分項目の不変、stub単体6形
  （完全・欠落・補完・`vmtx` 補完不可・lazy・
  グリフ順読めない形）、正常入力（v対あり・ファイル
  経路 Payload metrics）の不変、lazy 不実体化、
  実フォント4件の実体化なし・完全辞書不変、
  分類不変ハッシュ3件を含む。
- 関連回帰49スイートを逐次実行し全てexit 0（分母は各
  スイート単独、合算しない。受け入れ31件は統合側）:
  compiler67 40/40、66 41/41、65 25/25、64 31/31、
  63 29/29、62 31/31、59 38/38、58 37/37、57 30/30、
  56 26/26、55 52/52、54 64/64、53 61/61、52 58/58、
  51 50/50、50 25/25、49 26/26、48 19/19、47 18/18、
  46 30/30、45 45/45、44 54/54、43 52/52、42 69/69、
  41 53/53、40 67/67、39 33/33、38 46/46、
  k05_modify_api 110/110、k05_modify_types 49/49、
  storage_plan 39/39、stackpeak（exit 0）、
  test_modify（exit 0）、integration3 31/31、
  gs_errata（fails=0）、compiler2_replace（exit 0）、
  d03_shadow_modify 78/78、round5_zero_contour
  （exit 0）、round6_k06（exit 0）、
  compiler8_cjk_perf（exit 0）、compiler9_save_perf
  （exit 0）、kit/patched/test_fullpath3（exit 0、
  UNINTEGRATEDのFAIL表示は維持）、
  kit/patched/test_storage_accounting（exit 0）、
  kit/patched/test_k05_typecheck（exit 0、
  UNINTEGRATED表示維持）、test_compiler4（exit 0）、
  test_compiler5_refs（exit 0）、test_compiler60_beta
  43/43、test_compiler61_license（exit 0）、test_cli
  （exit 0）。

## 仕様・文書

- 仕様は変更履歴67追記のみ、条項新設なし、MUSTを含む
  行数300不変を実測。編集前仕様SHA-256
  `8d52b2227304d3413ffa4026afb5dcc1d29d66ad4a9042b79da30201a26c7bd9`
  （compiler66統合終了状態と一致）、編集後
  `496ec36d37a950e5a43131f82ea7143aa98e5e0241c0efc31064bda7bc189ad3`。
  生成表再生成はしていない（並行系統Bが `ga-lean/` を
  編集するため、統合時に親が行う）。
- `modify/modify-profile.md`のcompiler66文の後に
  compiler67追随文を追加した。
- `STATUS.md`・ZIP再梱包・push・統合報告は統合担当に
  残す（本弾では触れていない）。

## 変更ファイル

- `modify/modify_proto.py`
- `modify/test_compiler67_k05.py`（新規）
- `spec/truesharp-spec-7.1.0-rc1-draft.md`（変更履歴67）
- `modify/modify-profile.md`（追随）
- `reports/compiler67-residual.md`（本報告）

上記は作業場とリポジトリ `versions/7.1.0-rc1/` の
両方へ同期した。

## 残FAIL

- metrics 値の形・範囲の不正（対でない値・非整数・
  範囲外）、グリフ順が読めない形での metrics 欠落、
  生バイト列が読めない形の `hhea`／`vhea` 宣言・
  長さ、宣言が有効だが生長に末尾余分バイトがある形の
  余分バイト自体（保持。解釈は宣言どおり）、必須
  テーブルが存在するが内容が構造不正な形の全般検証
  （個別是正済みの範囲を除く。`head.unitsPerEm`
  範囲外の直接 TTFont 素通りを含む）。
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

- Payload metrics の補完形を構造破損として一律拒否
  する裁定が出た場合（現行は値が明示指定で一意に
  定まるため従来受理を維持する）。
- metrics 値の形・範囲の検証を入口へ持ち込む判断が
  出た場合（現行は欠落・非辞書のみ）。
- 必須テーブルの内容の構造検証全般（`unitsPerEm`
  範囲外の直接 TTFont を含む）を入口へ持ち込む判断が
  出た場合（現行は有無＋個別是正済み範囲）。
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
