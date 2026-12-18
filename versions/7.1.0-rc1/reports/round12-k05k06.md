# TrueSharp 7.1.0-rc1 round12 K05/K06 残件報告

日付: 2026-12-19 (JST)。作業場 `~/workspace/projects/truesharp/7.1.0-rc1/`。
対象は round11 残FAIL のうち、明示空集合 `build_plan` 計上漏れ・
`scratch_demand`/`context_info` 単体省略・注釈アンカー無し素通りの
3件で、後方互換・誤拒否なしをプローブで裏付けた安全範囲だけを
実装/裁定した。
rc64 限定凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を開始時・終了時とも照合し不変。
rc64 凍結版は変更していない。GA・完了・凍結宣言はしていない。
外部出力なし。並行する round12 他系統の変更には触れていない。
Lean 生成表は仕様編集に対して stale であり、統合時の再生成・
本体同期・コンパイル確認が前提である（本担当では触れていない）。
STATUS.md 更新・ZIP 再梱包・リポジトリ取り込みも統合時作業。

## プローブ（実装前実測）

- `build_plan`: MayLeak 二項を含むグリフで、明示空集合時は
  glyph scratch=0（省略時は1）と計上漏れを再確認した。
  関数定義は `build_plan` の手元にあるため、明示主張を
  検証できることが裁定の根拠である。
- `scratch_demand`/`context_info` 単体: 集合省略時は二項・
  hcall・tape 書込みのいずれも保護 spill 0だった。関数定義を
  受け取らないため正確な集合は導出できない。
- `prep_call`: 本体内の局所 `decl` 注釈 px・`lit` 注釈 px・
  被呼出側 `param_types`/`return_type` 注釈 px を種とする
  恒等/経由戻りの CVT 格納、局所 `decl` 注釈 bool への
  生値2は全件素通りしていた。一方、同じ関数はグリフからの
  通常呼出では注釈由来の型で既に検査されていた（推論自体は
  局所注釈を拾っており、生値境界だけが適用していなかった）。
  無注釈恒等・bool 使用仮引数への生値2・cast px 戻り・
  ビット演算 int 戻りの CVT 格納は受理されていた（互換ガード）。

## 実装した安全範囲

### K06: build_plan 明示集合の和集合化（modify/storage_plan.py）

`build_plan` は `may_leak_fns` の明示集合（空集合・誤った
部分集合を含む）でも、渡された `functions` から導出した
MayLeakAsm 集合との和集合を取る。関数定義が手元にある以上、
誤った主張で計上漏れにはしない。明示集合の余分な名前は
過大計上方向にだけ残る（均衡関数を明示すると保護 spill を
余分に数える。生成経路は正しい集合を渡すため挙動不変）。
round11 テストの「明示空集合は尊重」期待は理由コメント付きで
追随した。

### K06: scratch_demand/context_info 単体省略（tsc・storage_plan・fullpath）

`may_fns` の既定を空集合から `None`（省略）に変えた。
省略時は `functions=` があれば関数定義から正確に導出し
（明示集合と併用時は和集合で計上漏れを防ぐ）、無ければ
全ユーザー呼出を保守的に MayLeakAsm とみなす上限値を返す
（正確値ではない。均衡呼出でも保護 spill を数える）。
`functions` なしの明示集合（空集合含む）は呼出側の主張として
尊重する（検証材料が無いため）。`context_info`（storage_plan）
と fullpath の `_scratch_demand`/`_context_info` も同じ意味に
揃えた。内部呼出はすべて明示集合を渡しているため、生成経路の
計画・生成バイト列は不変である。

### K05: prep_call 注釈依存差分（modify/generate.py）

生値境界の従来契約（本体推論型は適用しない）は維持し、
「注釈が無ければ確定しなかった」端点型だけを追加で適用する。
全注釈（`decl`/`lit`/`tape` 末尾要素・`param_types`/
`return_type`・`top_tapes` 要素型）を剥離した複写へ、同じ
大域型環境・同じ prep 種でシグネチャ推論を再実行し、注釈あり
推論で確定するが剥離推論で確定しない仮引数・戻り型を
注釈依存として bool 生値 0/1・CVT 格納 funits と照合する
（TH104）。本体内の局所 `decl`/`lit` 注釈や被呼出側注釈を
種とする確定もこれで拾う。注釈なしでも確定する使用推論型
（bool 使用仮引数・cast 戻り px・ビット演算戻り int・prep
cast 大域戻り）は差分に出ないため従来どおり受理する。
大域型環境と prep 種は両推論で共有するため、大域注釈や prep
経由の確定は差分に出ず round11 の注釈アンカー伝播が担当する。

差分で拾えない分として、本体冒頭の無条件な単純文列で仮引数
（またはその値コピー）を初期化式とする `decl` 注釈は仮引数型の
明示主張として直接種付ける（局所 bool 注釈は cast/条件の使用
推論でも確定し差分に出ないため）。制御文・raw・仮引数への
代入で走査を止めるため、再代入後の値への注釈を仮引数へ
誤って結ばない（ガードテスト付き）。
生成バイト列は不変（検証のみ）。追加推論は `prep_call` が
ある場合だけ走る。

### 仕様最小編集

仕様 5.2 節の実装反映括弧（計画の和集合化・単体算定の省略時
意味）、5.7.6.4 節の `prep_call` 記述と限界（FAIL）項、
変更履歴 7.1.0-rc1 項目12を追加。`modify/modify-profile.md`
の対応箇所も追随。MUST を含む行数は 299 のまま不変。
fullpath の UNINTEGRATED コメントも追随（表示文字列・挙動不変）。

## テスト結果（分母明記、逐次実行）

- 新規 `modify/test_round12_k05k06.py` **45/45 PASS**
  （prep_call 厳密化7件・互換ガード8件・残FAIL明示1件、
  scratch_demand/context_info 22件、build_plan 7件）。
- 関連回帰を逐次実行し **49/49 ファイル終了コード0**
  （modify 全31本＋kit/patched 関連18本:
  k05_typecheck・geometry_typing・fullpath 1〜3・unintegrated・
  k06 when/stab/round2/7/8/9/10・e15_residual・
  storage_accounting・promotion_e09・d03_e03_shadow・e03_guard。
  記録は `logs/round12-regression.log`、実行スクリプトは
  `logs/round12-regression.sh`）。UNINTEGRATED 3件は FAIL 行
  として表示され続け、成功扱いにしていない。

## 残FAIL・未対応（正直に残す）

- 注釈もアンカーも無い直接 API 単位不一致（素の `lit` 同士等）
  は依然として素通りする。閉じるには注釈必須化が要るが
  従来形式を壊すため採らない。UNINTEGRATED 型関連1件は
  FAIL 表示を継続する。
- `prep_call` 生値境界へ、注釈なしでも確定する使用推論型
  （恒等関数の生値・CVT 格納、int/px 戻り値、bool 使用
  仮引数への生値2等）は依然として適用しない（意図的受理）。
  注釈と使用推論の両方で確定する型も差分に出ないため
  適用しない（冒頭コピー `decl` 注釈の直接種付け分を除く）。
  大域型環境・prep 種を共有する差分のため、prep 内の局所
  注釈経由で大域型が確定する形は差分に出ず、round11 の
  大域注釈アンカーで拾えない分は素通りし得る。
- `scratch_demand`/`context_info` の省略時上限値は正確値では
  ない（均衡呼出でも過大計上する）。`functions` なしの明示
  空集合・誤った集合は検証材料が無いため依然として尊重され、
  計上漏れになり得る。導出表は tsc と storage_plan の複写で
  あり、片側だけ更新すると乖離する（一致はテストで照合するが
  構造的な単一化ではない）。
- `build_plan` の明示集合の余分な名前は過大計上として残る。
  動的 pop asm の過剰保護、hcall 全引数退避の scratch 消費、
  スロット番号 32768 以上の push 幅仮定、共有ヘルパ peak 表
  への信頼、TH238 推定誤差、Modify 既存部未知 CALL 残余の
  未合成、select=All 総命令数上限、UNINTEGRATED 3件は不変。
- 仕様編集に伴い Lean 生成表は stale。統合時に生成器再実行・
  本体同期・宣言数更新と Lean コンパイル確認が必要。
  STATUS.md は統合時の更新に委ね、本担当では更新していない。
- K05/K06 完了・GA・凍結とは主張しない。
