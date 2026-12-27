# compiler131 統合報告（第百二十九弾・保守モード実使用改善と実バグ修正）

beta2宣言後の保守モード第2弾。能動的FAIL掘りはせず、
実使用検証で踏んだ摩擦・例と文書の不足・実測に基づく
高速化に加え、系統Bが実使用で踏んだ仕様違反の実バグ
2件を系統Eで修正した。5系統並行＋統合直列。版番号は
上げていない（7.1.0-beta2のまま）。GA・凍結・完了宣言
ではない。残FAIL・既知制限はLIMITATIONS.mdのとおり残る。

## A 実使用検証（診断表示の改善）

必須3用途をcompiler130とは別の実フォント・実例
（Liberation Serif／Noto Sans／FreeSerif／IPAゴシック／
Liberation Mono、バブルソート、小文字+曲線zero、設定
ファイル経由Modify）で端から端まで実行した。意味論の
バグは踏まず、修正は全て診断表示である。

- TH002具体策の書き換え（両軸＋輪郭ごとに両軸、
  カウンター輪郭への `Contour[i].Extremes.Left/Bottom`、
  `unsafe(IgnoreDof)` の配置形）。
- 未宣言名へのdid-you-mean（TH005/TH010/TH057。
  候補はソース自身の宣言のみ）。TH051/TH012の誤候補
  是正（診断列の単語だけを見る）。
- TH001具体策（単一引用符、条件式内の単独 `=`、
  セミコロン漏れの可能性提示）。
- キャレットの表示幅（タブ8セル止め・全角2セル。
  ASCII行はバイト同一、JSONのline/column不変）。
- TH070/TH071具体策（CFF/TTC/WOFFの次の一手、
  グリフ名末尾空白の明記）。
- 新規 `test_compiler131_realuse_a.py` 26/26 PASS。
  正常入力9件の生成バイトは修正前後でSHA-256一致。

残課題: CapHeight/Baseline帯域外診断に帯域値・実測
座標が出ない、`--list-references` の件数事前表示が
無い、出力拡張子 `.otf` でもTrueTypeバイトを黙って
書く（警告要否は判断待ち）。いずれも本弾では直して
いない。

## B 例／チュートリアル／FAQ

- 新規例2件: `examples/font-metrics.tsharp`
  （metrics／kerning／[Render]。GPOS kern
  PairPosFormat1、gasp、hmtxを読み戻し確認）、
  `examples/explicit-points.tsharp`
  （Contour[0].Extremes 4方向、unsafe(RawPoints)）。
  どちらも既存 `outline-H.json` で動き、新規輪郭
  ファイルは増えていない。
- examples/README・docs/examples.md・tutorial
  （第2.4/2.5節、標準入力とJSON）・faq（送り幅/
  カーニング/gasp、TH004/TH067代替指定、診断早見表
  6行追加）の文書同期。文書に書いた診断は全て実際に
  発火させて確認した。
- MANIFEST.in／setup.pyへの追随（examples include行と
  EXAMPLESリストへ2例追加）は統合前に実施済みで、
  統合回帰のsdistリンク整合（test_compiler9_sdist）
  を含め全スイートで確認した。
- 系統Bが試作中に観測した疑い2件（composeが複合
  レコードにならない、space/acuteがcmapに入らない）
  は例にせず申し送り、系統Eが実バグと確認して修正
  した（下記E）。修正後のcompose例・cmap説明の追加
  は今後の余地として残る。

## C 性能（出力バイト同一の高速化）

`modify/modify_proto.py`・`modify/generate.py` の
結果不変な6件（詳細は `reports/compiler131-perf-c.md`）:
`_check_glyph_compile` 正確型経路の寄せ、生グリフ検証
の内容キャッシュ拡張、生命令列読取の内容キャッシュ、
maxp実態走査の展開、高速展開・再コンパイルの小寄せ、
`_check_cmap_dict` の範囲追跡限定。入口間の全グリフ
再検証の省略など意味論を変える案は採用していない。

A/B実測（旧版・新版交互、各3回、プロセス内壁時計）:

| ワークロード | 旧版（中央値） | 新版（中央値） | 出力 |
|---|---:|---:|---|
| Modify DejaVu Sans「H」 | 1.848秒 | 1.621秒 | SHA同一 |
| Modify DejaVu capitals（4グリフ） | 1.781秒 | 1.544秒 | SHA同一 |
| Modify Sazanami 漢 Extremes | 5.094秒 | 4.392秒 | SHA同一 |
| Modify Sazanami 漢 セレクタ | 4.582秒 | 3.958秒 | SHA同一 |

中央値でおおむね11–14%の短縮。性能保証の宣言では
ない（実測値のみ）。CJK全量Modifyが数秒級である点と
セレクタ抽出に性能保証が無い点は不変。
新規 `modify/test_compiler131_perf_c.py` 30/30 PASS。

## D 診断・CLI使い勝手（設定・輪郭入力）

`cli_config.py`／`outline_input.py` のみで、設定
ファイルと輪郭入力の書き間違いに対する具体策を改善
した。終了コード契約（設定2、輪郭THは1）と診断
コードは不変。

- 列挙値の近接ミスへの候補提示（大小・`_`/`-`・
  前後空白・一意な接頭辞・一文字違い）、引用符付き・
  型違いスカラへの具体策、キーの置き場所違いの案内
  （双方向化と別名提案）、`[modify.glyphs]` 単一
  テーブル等の明示。
- 輪郭JSONのフィールド集合エラーで不足・余分を
  名指し（did-you-mean付き）、頂点エラーへの輪郭/
  頂点番号と典型形ごとの直し方、フォントとJSONの
  取り違えで相手フラグを名指し。
- 無視・欠落グリフの可視化（JSONサマリの
  `ignored_glyphs`／`missing_glyphs`。空なら
  フィールド自体を出さず正常時の形状は不変）。
- 受理範囲の拡大は設定・輪郭JSONの単一UTF-8 BOM
  許容のみ（二重BOMは従来どおりエラー）。
- 新規 `test_compiler131_cli_d.py` 51/51 PASS。
  正常入力の生成バイトは不変。

申し送り（未実施）: テキスト形式では `ignored_glyphs`
が見えない、効いていない設定への警告経路が無い、
faq/cli-referenceへのBOM・サマリ項目追記。

## E 実バグ修正（compose／cmap、系統B申し送り）

系統Bの申し送り2件を実測検証し、どちらも仕様違反の
実バグと確認して最小修正した（`kit/patched/fullpath.py`
・`kit/patched/fullfont.py`）。

- (a) composeが複合レコードにならない（仕様5.5.6
  MUST違反）: Standalone合成が直接輪郭（プレース
  ホルダ矩形／空）だけを渡し、複合レコードを作る
  経路自体が無かった。成分列・オフセット・展開後
  BBox基準のメトリクス補完・複合内compute/asmの
  命令生成・maxp複合欄の実態値を実装した。展開後
  BBoxのint16超過はTH063。Modify経路は入力構造保持
  のため従来形を維持し、出力は変わらない。
- (b) space/acute等がcmapに入らない（仕様5.2.5(3)
  違反）: AGLバインド全般が欠落し、逆に字面
  U+FFFFがセンチネル規則に反して登録されていた。
  既存の `_unicode_of_glyph`（単一文字＋AGL、
  U+FFFF除外）へ統一した。
- バイトが変わるのはcomposeグリフ・AGL名／
  エスケープ書き名・字面U+FFFFのいずれかを宣言する
  Standaloneフォントだけ（いずれも従来は仕様違反の
  出力だった形）。それ以外は不変を実測した。
  旧バイト列を固定していた既存テスト3件
  （test_compiler89/126_residual_b、
  test_compiler85_k05b）の期待ハッシュは系統Eが
  正しい出力であることを確認して追随済み。
- 新規 `test_compiler131_bugfix_e.py` 20/20 PASS。

残制限: AGL表はfontToolsの `AGL2UV`（586件）で
仕様のAGL 2.0 `glyphlist.txt` との完全一致は未検証、
明示宣言 `.notdef` の `.notdef.2` 化は既知の保持形、
単一グリフ内複数compose文は仕様TH050に対して従来
から成分列として受理（診断化は別途判断）、Modify
経路のメトリクス警告は直接輪郭基準のまま。

## 仕様変更履歴131について

追記していない。言語条項・診断コードへの変更はなく
（診断文面・具体策、例・文書、バイト同一の高速化、
仕様に既に定められたcompose/cmap意味論への実装の
追随、BOM許容のみ）、仕様本文は不触である。仕様
SHA-256 `03f55a18…07c0e`・MUST行300・条項527・
曖昧70は不変で、SHAピン・分母ピンの追随も不要だった。

## 統合回帰・受け入れ

- 統合回帰497スイート4並列（compiler130の493＋
  新規4: realuse_a／cli_d／bugfix_e／perf_c）、
  初回495/497 exit 0、失敗2件。
  ログは `logs/compiler131-integration-regression.log`。
  - `modify/test_compiler36_k05.py`（43/44）:
    font_bytes「compose間均衡」のハッシュピンが
    系統E修正前のプレースホルダ出力を固定していた。
    統合担当が新出力を読み戻し、複合レコード
    （成分B@(0,0)、命令列51バイト保持、hmtx/cmap
    正常）であることを確認してピンを同強度で追随
    した（期待緩和なし）。再実行44/44 PASS。
  - `modify/test_compiler25_dsig.py`: 4並列初回のみ
    rc=1。単独再実行3回とも37/37 PASS・exit 0で、
    並列実行時の競合と判断した（原因の特定までは
    していない。再現したら切り分ける）。
  - 上記2件の再実行をもって497スイート全てexit 0
    を確認した。
- 受け入れは分母を分けて単独実行し
  **PASS 31 / FAIL 0 / 全31件**（分母は31件のみ、
  他スイートと合算しない）。
  ログは `logs/compiler131-acceptance.out`。

## 成果物

- 作業用draft ZIP
  `TrueSharp-7.1.0-beta2+compiler131-draft.zip` を
  別名で梱包した（beta2成果物は上書きしていない）。
- beta2成果物ZIP（SHA-256
  `56f0f3fb02bfee417047c5cc112f96925558e96166621780c30a350a9344fd95`）
  とrc64凍結ZIP（SHA-256
  `95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`）
  は上書きせず不変を照合した。

## 残制限・残FAIL（正直に残す）

- 型検査網羅性未証明・注釈なし素通り・型証明不能
  `WS[]`／`tz_*` 最終値・保持上限超過（既知制限）。
- K04性能保証なし・他書体未測定・臨界集合完全性
  未証明。本弾の高速化は実測であり保証ではない。
- K06総命令数完走保証なし（保証外明文化済み）。
- K08義務矛盾不在未証明（感度確認の残りあり、
  拡大停止）。
- Lean未確認・未完、CFF/TTC/可変フォント未対応、
  DSIG暗号検証なし、Python 3.14以降・fontTools
  4.46未満未検証。
- AGL表の完全一致未検証、複数compose文のTH050
  未診断、明示 `.notdef` の保持形（系統E報告参照）。
- 診断の残課題（帯域値・座標の提示、
  `--list-references` 件数表示、`.otf` 拡張子警告、
  テキスト形式の `ignored_glyphs` 表示）は未実施。
