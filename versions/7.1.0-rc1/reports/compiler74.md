# コンパイラ第七十二弾 統合報告（2026-12-22）

構成は前弾に続き6系統並行＋統合直列:

- K08裁定4系統（範囲分割、重複・欠落なし）:
  距離279–287（473ペア）／288–296（556）／297–305（437）／
  306–314（391）、合計1,857ペア
- 残FAIL修正2系統（編集ファイル分離）:
  A `head` 他欄（modify_proto系）、B Standalone asm CVT添字
  （kit/patched/fullpath系）
- 統合担当が直列に実施: 仕様変更履歴74、生成器への
  4ティア取り込み・生成表再生成・sync、統合回帰、
  draft ZIP梱包、public mainへのpush、朝統合報告更新、
  スナップショット

K08処理量は1,857ペア（前弾1,911ペアと同規模）。
GA・凍結・完了宣言ではない。
7.1.0-beta1成果物ZIP（SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`）
は上書きせず、本弾の作業用draft ZIPは別名
`TrueSharp-7.1.0-beta1+compiler74-draft.zip` で梱包した
（作成記録は `reports/package-7.1.md`、ZIP外）。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。serif系TH067の緩和は行っていない
（ユーザー裁定が必要）。

## 系統A（`reports/compiler74-residual-a.md`）

- `head` の `magicNumber`／`glyphDataFormat`／`tableVersion`／
  `unitsPerEm` 以外13欄の形・範囲の不正と生 `head` 固定長54Bで
  ない形（末尾ゼロ2バイトの56B形を除く）の安全側でない既存
  受理を是正した。型範囲外・bool・float・文字列・None・属性
  欠落が直接TTFontで素通りし、部分変更後や保存時に未捕捉
  例外、または実態修復・上書き・量子化・切り捨てに紛れて
  黙って正規化されていた。チェックサム整合した生 `head` 長
  不正ファイルと `fontDirectionHint` 列挙値外も素通りしていた。
- `modify/modify_proto.py` に `_check_head_other_fields` を
  新設し（`modify/source.py` にも配線）、既存コード
  `TH070`（新規診断なし）で全入口で部分変更前に止める。
  `fontRevision` はFixed 16.16で正確に表せるfloatのみ、
  `created`／`modified` は直接TTFontではuint32範囲まで
  （生値の展開時正規化受理は維持）、`fontDirectionHint` は
  -2..2、`indexToLocFormat` は0/1。型範囲内の宣言の実態
  修復・保持は従来どおり。システムglyfフォント1,844件で
  誤拒否なし、正常入力バイト不変（分類不変形ハッシュ3件
  一致）、旧期待追随なし。
- 新規 `modify/test_compiler74_k05a.py` 150/150 PASS。
  関連回帰57スイート全exit 0。

## 系統B（`reports/compiler74-residual-b.md`）

- Standalone asm の絶対CVT添字（`RCVT`・`WCVTP`／`WCVTF`・
  `MIAP`／`MIRP`・`DELTAC1..3`）の負・無界・下界未証明な
  参照が診断なく受理され範囲外CVT参照命令列が出力されて
  いた既存受理を是正した（compiler46残FAIL、compiler73
  系統Bがfullpath側として残したもの）。下界を見ていな
  かったため上界だけ証明できる形も負値で範囲外になり得た。
- `kit/patched/fullpath.py` の asm 抽象解析へ下界を渡し、
  添字区間が「0以上かつ有限上界」と証明できる参照だけを
  通し（要求量は上界+1件のパディング、65,535件で頭打ち）、
  証明できない参照を到達可能なprep／グリフ／関数について
  既存のCVT確保診断 `TH105` で止める（新規診断なし。
  死関数は診断・計上しない。スタック効果不確定ブロックは
  `TH115`、`TH116` が優先。Modifyソース経路は従来どおり
  `TH073`）。`TH105` の境界は仕様変更履歴74に明記し、
  CVT規範の本文明記は行っていない。
- 新規 `modify/test_compiler74_k05b.py` 57/57 PASS。
  関連回帰57スイート全exit 0、正常入力バイト不変。
  旧期待の変更は `modify/test_compiler46_k05.py` が残FAIL
  として固定していた負・無界の受理2件のみで、`TH105` へ
  更新した（本弾で閉じる対象そのもの。緩和ではない）。

仕様は変更履歴74追記のみ、MUSTを含む行数300不変。
編集後仕様SHA-256 `2cf4f32d…`。

## 系統K08（`reports/compiler74-k08.md` ほかスライス別4報告）

- 共有なし異節・行距離279–314を4スライスで全件裁定:
  279–287 主350／曖昧123、288–296 主415／曖昧141、
  297–305 主342／曖昧95、306–314 主301／曖昧90。
  合計 主1,408／曖昧449＝1,857ペア、主C1/D1,407・
  曖昧C0/D449、確定矛盾0件は本スライス内のみ。
  義務矛盾不在は未証明。Cは306–314の239×181の1件
  （Dead関数機構の両側）。
- 生成器へ4ティア（diff_279287／288296／297305／306314）
  を取り込み、生成表再生成・sync、生成器2件・sync
  `--check` PASS。新規 `ga-lean/test_compiler74_k08.py`
  22チェック全PASS、スライス別自己完結テスト4件も全PASS
  （仕様SHAピンは実測値へ追随、ペア集合不変を確認）。
- semantic71 35,288行、主Lean 47,347行、宣言
  スナップショット1488/838/54/44/1 = 2,425。
  ピンは実測追随（期待緩和なし）。
- semantic71単体Lean 4.22.0コンパイルはtimeout 60秒で
  未完了・成功未確認。主Lean全体単一ファイルも未実施。
- 残る未裁定層: 共有なし異節・距離315以上
  主34,003／曖昧9,305、その他層、df境界依存。

## 統合回帰

- 統合回帰は `logs/compiler74-integration-regression.log`
  （前弾151スイート＋新規7スイート＝158スイート、4並列実行、
  全てexit 0）。受け入れは別途分母を分けて単独実行し
  PASS 31 / FAIL 0 / 全31件（分母は31件のみ、他スイートと
  合算しない。`kit/results/` 更新済み）。
  UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05注釈なし素通り・型証明不能WS[]・
  tz_*最終値・保持上限超過・必須テーブル内容の構造不正
  全般の残り（`post` 形式別内容の切断等）・`numGlyphs` と
  グリフ実態の不整合・`indexToLocFormat` と `loca` 実態の
  不整合・上界65,534超の有界動的CVT添字の頭打ち分・
  区間証明できない形の過剰拒否・CVT規範本文明記等、
  K06総命令数上限、K08義務矛盾不在未証明・未裁定層
  （共有なし異節・距離315以上34,003/9,305等）・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067（緩和には
  ユーザー裁定が必要）、DSIG暗号検証なし、
  Python 3.14以降未検証、fontTools 4.46未満未検証。
  rc64凍結版は不変。rc64・アーカイブへのApache-2.0
  遡及適用は未決定。
