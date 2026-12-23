# コンパイラ第八十四弾 統合報告（2026-12-23）

構成は前弾に続き6系統並行＋統合直列:

- K08裁定4系統（範囲分割、重複・欠落なし）:
  距離823–836（532ペア）／837–850（463）／851–864（442）／
  865–878（654）、合計2,091ペア
- 残FAIL修正2系統（編集ファイル分離）:
  A Unicode `cmap` を持たない形のソース・生成経路の是正
  （modify/source・generate系。`getBestCmap()` の `None` を
  空辞書として扱い、保持経路と gid/name 指定の既存受理は
  維持、一律停止なし）、
  B 直接 Payload 経路の輪郭・点数系 maxp 6欄実態65,535超の
  停止（modify/modify_proto系）
- 統合担当が直列に実施: 仕様変更履歴86、生成器への
  4ティア取り込み・生成表再生成・sync、統合回帰、
  draft ZIP梱包、public mainへのpush、統合報告更新、
  スナップショット。新規の裁定・修正は行っていない
  （統合上の不整合修正は仕様SHAピン等の実測追随のみで、
  期待緩和なし。述語定義8件の距離境界が各帯と一致すること、
  nonvacuous互いに素性リストの述語名指し・自述語複写
  不整合が無いことを機械確認した。private synth定義の
  重複複写は無かった）

K08処理量は2,091ペア（前弾2,106ペアより15ペア減）。
距離幅は前弾56（767–822）と同じ56（823–878）
（主1,660→1,678、曖昧446→413）。
1距離あたりでは前弾37.6ペア／本弾37.3ペアで帯密度は
ほぼ横ばい。
GA・凍結・完了宣言ではない。
7.1.0-beta1成果物ZIP（SHA-256
`db5e63431fd37d43b152fb515f2550264cbab4b98d736672a7b8734c29be2906`）
は上書きせず、本弾の作業用draft ZIPは別名
`TrueSharp-7.1.0-beta1+compiler86-draft.zip` で梱包した
（作成記録は `reports/package-7.1.md`、ZIP外）。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。serif系TH067の緩和は行っていない
（ユーザー裁定が必要）。

## 系統A（`reports/compiler86-residual-a.md`）

- Unicode `cmap` を持たない形（空 `cmap`、Mac/symbol等の
  非Unicodeサブテーブルのみ、形式14のみ）のソース・
  生成経路を是正した。compiler85で `resolve_glyph` は
  `TH071` 化済みであったが、`program_from_source`・
  `modify_source`・`generate_payload` 幾何opsは
  `getBestCmap()` の `None` 未対応で未捕捉例外のまま
  残っていた。本弾では `modify/source.py`・
  `modify/generate.py` の3箇所で `None` を空辞書として
  扱い、空 Unicode 辞書形の既存挙動と一致させた。
  一律停止はしておらず、保持経路と gid/name 指定の
  既存受理は維持し、誤拒否は追加していない。
  正常入力バイト不変、新規診断なし。
- 是正後の境界は仕様変更履歴86に明記した:
  `program_from_source` は受理、`modify_source` は
  宣言ありで既存コード `TH071`・宣言なしは受理して
  `cmap` バイト保持、`generate_payload` の gid/name
  幾何opsは受理し CapHeight は `head.yMax`
  フォールバック、unicode 指定は `TH071` である。
- 新規 `modify/test_compiler86_k05a.py` 73/73 PASS。
  旧期待追随は `modify/test_compiler85_k05a.py` の
  残FAIL境界4件を是正後の受理・`TH071` 期待へ更新した
  のみ（期待緩和ではない）。compiler85報告の残FAIL
  「ソース・生成経路の未捕捉例外」は本弾で閉じた。
  Unicode `cmap` を持たない形そのものは一律停止の
  対象ではなく、保持・gid/name 指定は正当な既存受理の
  ままである。

## 系統B（`reports/compiler86-residual-b.md`）

- 直接Payload経路（`open_input`／`plan_bases`／
  `make_plan`／`apply_modify`／`modify_file`）の
  輪郭・点数系 maxp 6欄（`maxPoints`／`maxContours`／
  `maxCompositePoints`／`maxCompositeContours`／
  `maxComponentElements`／`maxComponentDepth`）の実態が
  65,535を超える形の素通りを是正した。compiler85で
  Standalone と Modify 生成系入口は `TH063` 化済みだったが、
  直接 Payload 経路は判定を通らず、適用段の実態修復が
  65,535で頭打ちにした maxp で受理・出力されていた。
  ちょうど65,535点/輪郭・65,535要素は受理し正確に
  計上する。正常入力バイト不変。
- `modify/modify_proto.py` に同じ判定を入れ、既存コード
  `TH063`（新規診断なし）で全直接入口を止めた。計数は
  飽和加算のメモ化DAG計数で生成系判定・実態修復と
  同一定義、診断優先順は構造不正 `TH070` ＞ `TH063` ＞
  Payload側 `TH069`／競合 `TH073` とした。境界は仕様
  変更履歴86に明記した。
- 新規 `modify/test_compiler86_k05b.py` 43/43 PASS。
  compiler85テストの直接Payload残FAIL境界期待
  （頭打ち受理）を `TH063` へ更新した。循環・欠落・
  切断・var複合の平坦化は数えず、深さ65,535超は
  グリフ数上限の内側で到達できないことは残FAILとして
  維持する。

仕様は変更履歴86追記のみ、MUSTを含む行数300不変。
編集後仕様SHA-256 `0f8445f6…`。

## 系統K08（`reports/compiler86-k08.md` ほかスライス別4報告）

- 共有なし異節・行距離823–878を4スライスで全件裁定:
  823–836 主415／曖昧117、837–850 主383／曖昧80、
  851–864 主367／曖昧75、865–878 主513／曖昧141。
  合計 主1,678／曖昧413＝2,091ペア、主C0/D1,678・
  曖昧C0/D413、確定矛盾0件は本スライス内のみ。
  義務矛盾不在は未証明。
- 生成器へ4ティア（diff_823836／837850／851864／865878）
  を取り込み、生成表再生成・sync、生成器2件・sync
  `--check` PASS。新規 `ga-lean/test_compiler86_k08.py`
  22チェック全PASS、スライス別自己完結テスト4件も
  全PASS（7／7／7／7チェック。仕様SHAピンは実測値へ
  追随、ペア集合不変を確認。ピン追随は期待緩和では
  ない。断片分割ピンは連結一致を機械確認した）。
  述語定義8件の距離境界が各帯と一致すること、
  nonvacuous互いに素性リストの述語名指し・自述語複写
  不整合が無いことを機械確認し、新規テストで境界と
  名指しをピン留めした。
- semantic71 92,012行、主Lean 104,296行、宣言
  スナップショット2920/1126/54/44/1 = 4,145。
  ピンは実測追随（期待緩和なし）。
- semantic71単体Leanコンパイルは、この環境に `lean`
  コマンドが無く試行自体が実行できず成功未確認。
  主Lean全体単一ファイルも未実施。
- 残る未裁定層: 共有なし異節・距離879以上
  主13,269／曖昧4,155、その他層、df境界依存。

## 統合回帰

- 統合回帰は `logs/compiler86-integration-regression.log`
  （前弾235スイート＋新規7スイート＝242スイート、4並列
  実行、初回は仕様SHAピンの実測追随漏れ63件・
  主Leanヘッダ窓の追随漏れ6件・lean_splitの宣言数等の
  ピン追随漏れ1件の計70件FAIL、実測値へ修正後に
  FAIL70件を単独再実行して全件exit 0を確認し、
  全242スイートを再実行して全てexit 0。
  断片分割されたピンは連結が新仕様SHA-256と一致する
  ことを機械確認した。期待緩和なし）。受け入れは別途分母を
  分けて単独実行し
  PASS 31 / FAIL 0 / 全31件（分母は31件のみ、他スイートと
  合算しない。`kit/results/` 更新済み）。
  UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05注釈なし素通り・型証明不能WS[]・
  tz_*最終値・保持上限超過・必須テーブル内容の構造不正
  全般の残り（実体化済み `post` での `numGlyphs` 欄
  不整合、グリフ順が証明できない実体化済み形の輪郭数等）・
  複合グリフの展開後点数・輪郭数による asm 参照証明・
  保持命令列側の輪郭番号・twilight頭打ちと
  保持側ゾーン番号・呼出箇所深度集合や保持部残余の
  証明による DEPTH 正確値・区間証明できない形の過剰拒否・
  CVT／twilight／ゾーン番号／輪郭番号／点番号規範本文明記等、
  K06総命令数上限、K08義務矛盾不在未証明・未裁定層
  （共有なし異節・距離879以上13,269/4,155等）・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067（緩和には
  ユーザー裁定が必要）、DSIG暗号検証なし、
  Python 3.14以降未検証、fontTools 4.46未満未検証。
  rc64凍結版は不変。rc64・アーカイブへのApache-2.0
  遡及適用は未決定。
