# コンパイラ第八十三弾 統合報告（2026-12-23）

構成は前弾に続き6系統並行＋統合直列:

- K08裁定4系統（範囲分割、重複・欠落なし）:
  距離767–780（472ペア）／781–794（455）／795–808（563）／
  809–822（616）、合計2,106ペア
- 残FAIL修正2系統（編集ファイル分離）:
  A Unicode `cmap` を持たない形の unicode 指定の停止
  （modify_proto系。保持経路と gid/name 指定は正当な
  既存受理のため一律停止せず、ソース・生成経路の
  未捕捉例外は残FAIL）、
  B 輪郭・点数系 maxp 6欄の実態65,535超の停止
  （kit/patched/fullpath・modify/generate・source系。
  直接 Payload 経路は残FAIL）
- 統合担当が直列に実施: 仕様変更履歴85、生成器への
  4ティア取り込み・生成表再生成・sync、統合回帰、
  draft ZIP梱包、public mainへのpush、統合報告更新、
  スナップショット。新規の裁定・修正は行っていない
  （統合上の不整合修正は仕様SHAピン等の実測追随と、
  非空虚性定理の互いに素エントリ複写不整合の修正のみで、
  期待緩和なし。述語定義8件の距離境界が各帯と一致する
  ことは機械確認した。private synth定義の重複複写は
  無かった）

K08処理量は2,106ペア（前弾2,385ペアより279ペア減）。
距離幅は前弾56（711–766）と同じ56（767–822）
（主1,988→1,660、曖昧397→446）。
1距離あたりでは前弾42.6ペア／本弾37.6ペアで帯密度が
低下した。
GA・凍結・完了宣言ではない。
7.1.0-beta1成果物ZIP（SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`）
は上書きせず、本弾の作業用draft ZIPは別名
`TrueSharp-7.1.0-beta1+compiler85-draft.zip` で梱包した
（作成記録は `reports/package-7.1.md`、ZIP外）。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。serif系TH067の緩和は行っていない
（ユーザー裁定が必要）。

## 系統A（`reports/compiler85-residual-a.md`）

- Unicode `cmap` を持たない形（空 `cmap`、Mac/symbol等の
  非Unicodeサブテーブルのみ、形式14のみ）について、
  保持経路（`open_input`・`modify_file`・`make_plan`・
  `apply_modify`・`plan_bases`・`generate_payload`
  空/gid/name空ops）と gid/name 指定は正当な既存受理で
  `cmap` バイト保持も正しいため、全入口一律 `TH070` は
  誤拒否になると実測し採らなかった。安全側でない部分は
  `getBestCmap()` の `None` 未対応による未捕捉例外で、
  編集範囲内で閉じられる入口を是正した。
  正常入力バイト不変、旧期待追随は無い。
- `modify/modify_proto.py` の `resolve_glyph` で、
  Unicode `cmap` が無い場合の unicode 指定を既存コード
  `TH071`（新規診断なし）とした。これにより
  `generate_payload` の unicode_cp 指定入口も止まる。
  境界は仕様変更履歴85に明記した。
- 新規 `modify/test_compiler85_k05a.py` 61/61 PASS。
  `program_from_source`・`modify_source`・
  `generate_payload` 幾何opsの未捕捉例外は
  source/generate側の残FAILとして維持する
  （正しい是正は `None` を空辞書として扱うこと）。

## 系統B（`reports/compiler85-residual-b.md`）

- 輪郭・点数系 maxp 6欄（`maxPoints`／`maxContours`／
  `maxCompositePoints`／`maxCompositeContours`／
  `maxComponentElements`／`maxComponentDepth`）の実態が
  65,535を超える形の安全側でない既存受理を是正した。
  Standalone の compose 展開後合計・単純グリフと
  Modify 入力フォント実態の双方で、頭打ち・未計上
  maxp のまま診断なく受理・出力されていた。
  ちょうど65,535点/輪郭・65,535要素は受理し正確に
  計上する。正常入力バイト不変、旧期待の破れは無い
  （65,536点単純グリフの診断は `TH111` から仕様どおり
  `TH063` へ変わる。緩和ではない）。
- `kit/patched/fullpath.py`・`modify/generate.py`・
  `modify/source.py` で、65,536で飽和させるメモ化 DAG
  計数により数え、既存コード `TH063`（新規診断なし）で
  止める。境界は仕様変更履歴85に明記した。
- 新規 `modify/test_compiler85_k05b.py` 34/34 PASS。
  直接 Payload 経路（`open_input`／`make_plan`／
  `apply_modify`／`plan_bases`）は本判定を通らず
  残FAIL。循環・欠落・切断・var複合の平坦化は
  数えず、複合グリフの asm 点・輪郭参照の展開後証明は
  未実施で `TH025`／`TH108` のまま（安全側過剰拒否）。

仕様は変更履歴85追記のみ、MUSTを含む行数300不変。
編集後仕様SHA-256 `c5cac6d6…`。

## 系統K08（`reports/compiler85-k08.md` ほかスライス別4報告）

- 共有なし異節・行距離767–822を4スライスで全件裁定:
  767–780 主399／曖昧73、781–794 主344／曖昧111、
  795–808 主422／曖昧141、809–822 主495／曖昧121。
  合計 主1,660／曖昧446＝2,106ペア、主C0/D1,660・
  曖昧C0/D446、確定矛盾0件は本スライス内のみ。
  義務矛盾不在は未証明。
- 生成器へ4ティア（diff_767780／781794／795808／809822）
  を取り込み、生成表再生成・sync、生成器2件・sync
  `--check` PASS。新規 `ga-lean/test_compiler85_k08.py`
  22チェック全PASS、スライス別自己完結テスト4件も
  全PASS（7／7／7／7チェック。仕様SHAピンは実測値へ
  追随、ペア集合不変を確認。ピン追随は期待緩和では
  ない。断片分割ピンは連結一致を機械確認した）。
  述語定義8件の距離境界が各帯と一致することを
  機械確認し、新規テストで境界をピン留めした。
  統合初回に新規8定理で互いに素エントリ1件ずつが
  自述語へ複写不整合となっていたのを修正した
  （private synth定義の重複複写は無かった）。
- semantic71 86,419行、主Lean 98,683行、宣言
  スナップショット2802/1102/54/44/1 = 4,003。
  ピンは実測追随（期待緩和なし）。
- semantic71単体Leanコンパイルは、この環境に `lean`
  コマンドが無く試行自体が実行できず成功未確認。
  主Lean全体単一ファイルも未実施。
- 残る未裁定層: 共有なし異節・距離823以上
  主14,947／曖昧4,568、その他層、df境界依存。

## 統合回帰

- 統合回帰は `logs/compiler85-integration-regression.log`
  （前弾228スイート＋新規7スイート＝235スイート、4並列
  実行、初回は仕様SHAピンの実測追随漏れ58件・
  lean_splitの宣言数等のピン追随漏れ1件の計59件FAIL、
  実測値へ修正後に再実行し、全てexit 0。
  断片分割されたピンは連結が新仕様SHA-256と一致する
  ことを機械確認した）。受け入れは別途分母を
  分けて単独実行し
  PASS 31 / FAIL 0 / 全31件（分母は31件のみ、他スイートと
  合算しない。`kit/results/` 更新済み）。
  UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05注釈なし素通り・型証明不能WS[]・
  tz_*最終値・保持上限超過・必須テーブル内容の構造不正
  全般の残り（実体化済み `post` での `numGlyphs` 欄
  不整合、Unicode `cmap` を持たない形のソース・生成経路、
  直接 Payload 経路の maxp 実態超過、グリフ順が
  証明できない実体化済み形の輪郭数等）・
  複合グリフの展開後点数・輪郭数による asm 参照証明・
  保持命令列側の輪郭番号・twilight頭打ちと
  保持側ゾーン番号・呼出箇所深度集合や保持部残余の
  証明による DEPTH 正確値・区間証明できない形の過剰拒否・
  CVT／twilight／ゾーン番号／輪郭番号／点番号規範本文明記等、
  K06総命令数上限、K08義務矛盾不在未証明・未裁定層
  （共有なし異節・距離823以上14,947/4,568等）・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067（緩和には
  ユーザー裁定が必要）、DSIG暗号検証なし、
  Python 3.14以降未検証、fontTools 4.46未満未検証。
  rc64凍結版は不変。rc64・アーカイブへのApache-2.0
  遡及適用は未決定。
