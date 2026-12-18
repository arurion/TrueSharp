# TrueSharp 7.1.0-rc1 round11 K05/K06 残件報告

日付: 2026-12-19 (JST)。作業場 `~/workspace/projects/truesharp/7.1.0-rc1/`。
対象は round10 残FAIL のうち `prep_call` 生値境界・手組み `hcall` の
MayLeak 引数・`build_plan` の may_leak 省略計上の3件で、後方互換・
誤拒否なしをプローブで裏付けた安全範囲だけを実装した。
rc64 限定凍結 ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
を開始時・終了時とも照合し不変。rc64 凍結版は変更していない。
GA・完了・凍結宣言はしていない。外部出力なし。
並行する round11 他系統（K04/K08 等）の変更には触れていない。
Lean 生成表は仕様編集に対して stale であり、統合時の再生成・
本体同期・コンパイル確認が前提である（本担当では触れていない）。
STATUS.md 更新・ZIP 再梱包・リポジトリ取り込みも統合時作業。

## プローブ（実装前実測）

- `prep_call`: 注釈 px 仮引数の恒等関数 CVT 格納、注釈 px/bool
  大域書込み経由、注釈 bool 大域 tape 書込みへの生値2、注釈 px
  仮引数の乗算（選言）戻り CVT 格納は全件素通りしていた。
  無注釈恒等・bool 使用仮引数への生値2・注釈 int 仮引数の乗算
  戻り・注釈 px 仮引数の cast funits 戻りは受理されていた
  （互換ガード）。
- `hcall`: `signed_tdiv(256, cf(128))`（cf は `CLEAR[]` 後に
  引数を返す MayLeak 関数）は scratch 計画0で生成され、
  FreeType 実行で先行引数 256 が消えて結果が壊れた
  （glyph 実行エラー／結果不一致）。MayLeak 引数が先頭のみの形と
  通常形は正常だった。
- `build_plan`: MayLeak 二項を含むグリフで、may_leak_fns 明示時は
  glyph scratch=1・総量4、省略時は scratch=0・総量3と計上漏れを
  実測した。`scratch_demand` の hcall 形も明示集合ありで0だった。

## 実装した安全範囲

### K05: prep_call 注釈アンカー伝播（modify/generate.py）

生値境界の従来契約（本体推論型は適用しない）は維持し、明示注釈
（仮引数 `param_types`・戻り型 `return_type`・大域 decl 注釈・
大域 tape 要素型。推論・検証で確定した型が混ざる前の写しを種に
する）から、関係シグネチャの型等式（仮引数同士・戻り値と仮引数）、
大域関係（仮引数/戻り値と大域・大域同士）、選言シグネチャの
可能性集合で一意に定まる仮引数・戻り値端点型だけを伝播して、
bool 生値 0/1・CVT 格納 funits と照合する（TH104）。
`_prep_call_anchored_types` が union-find＋選言剪定で求める。

重要な安全条件として、注釈アンカーに触れていない選言制約は
伝播させない。全可能性で一致する端点型（ビット演算戻り int 等）
は本体推論であり、適用すると従来形式
`test_integration2.py` の calc（無注釈 int 戻り CVT 格納）を壊す
ことを回帰で実際に検出し、この条件で是正した（ガードテスト追加）。
注釈の無い従来形式（恒等関数・int/px 戻り値 CVT・bool 使用
仮引数への生値2）、一意に定まらない選言（注釈 int 仮引数の
乗算戻り）、cast 経由の正当形、CVT 格納なしは従来どおり受理する。
生成バイト列は不変（検証のみ）。

### K06: hcall MayLeak 引数保護（kit/patched/tsc.py ほか）

共通生成 `tsc.Comp._hcall_code` を新設し、Standalone
（fullpath `_FullComp`）と Modify（`_GenComp`）の両 hcall 生成を
そこへ寄せた。先行引数の後に MayLeakAsm 引数がある手組み形では
全引数を左から右へ評価して計画 scratch プールへ退避し
（`_spill` のスタック規律）、順序どおり再読込してからヘルパを
呼ぶ。`scratch_demand`（tsc 版・storage_plan 複写版とも同一式）は
この形で `max(len(args), max_i(i + demand(arg_i)))` を数える。
内部生成 hcall（cast・二項 lowering・lerp32/schrage の var/lit
引数）、MayLeak 引数が先頭のみの形、均衡 asm 引数は従来列のまま
（scratch 追加なし）。Modify の peak は生成バイト列の CFG 実測に
追随する。Standalone のトークンスキャン peak は、ソース経路の
内部 hcall 引数が MayLeak にならないため変更していない。

FreeType 両ビルド実測（新規テスト、DejaVu H pt3 の +64 ゲート）:
signed_tdiv（MayLeak 第2引数・推移 wrap）、mod_mul_div
（第2・第3引数）、lerp32（第4引数）、bitop（第3引数）、
二項内入れ子、ユーザー呼出引数内、関数本体内、prep 内の
全ケースで err=0・pt3 +64（26.6 単位）・両ビルド一致。
計画 scratch は各々 2/2/3/3/4/3/3/3（関数内はフレーム scratch 2、
prep 内は prep scratch 2）。先頭のみ・均衡 asm のガードは
scratch 0 で同じく +64。

### K06: build_plan may_leak 省略時導出（modify/storage_plan.py）

`build_plan` の `may_leak_fns` 既定を空集合から `None`（省略）に
変え、省略時は渡された `functions` から MayLeakAsm 関数集合を
導出して保護 spill（round10 の二項/tape 保護と round11 の
hcall 保護）を計上する。明示的に渡した集合はそのまま尊重する
（空集合は「MayLeakAsm なし」の明示主張として計上しない）。
生成経路（generate.py）は従来どおり明示的に渡すため挙動不変。
導出は storage_plan が kit へ依存しないよう tsc の固定効果表・
`raw_may_leak`・推移閉包を複写し（同期注記付き）、新規テストで
表の完全一致と集合一致（CLEAR・推移 wrap・均衡・動的 pop・
IF 不整合・非 bytes raw）を照合する。

### 仕様最小編集

仕様 5.2 節 stabRelPeak 実装反映括弧へ hcall 保護列と計画導出の
1文、5.7.6.4 節の prep_call 記述と限界（FAIL）項の追随、
変更履歴 7.1.0-rc1 項目11を追加。`modify/modify-profile.md` の
対応箇所も追随。MUST を含む行数は 299 のまま不変。
fullpath の UNINTEGRATED コメントも追随（表示文字列・挙動不変）。

## テスト結果（分母明記、逐次実行）

- 新規 `modify/test_round11_k05k06.py` **45/45 PASS**
  （prep_call 厳密化10件・互換ガード8件・残FAIL明示1件、
  hcall FreeType 12件、build_plan/導出/scratch_demand 14件）。
- 関連回帰を逐次実行し **48/48 ファイル終了コード0**
  （modify 全30本＋kit/patched 関連18本:
  k05_typecheck・geometry_typing・fullpath 1〜3・unintegrated・
  k06 when/stab/round2/7/8/9/10・e15_residual・
  storage_accounting・promotion_e09・d03_e03_shadow・e03_guard。
  記録は `logs/round11-regression.log`、実行スクリプトは
  `logs/round11-regression.sh`。途中サービス再起動で中断した
  ため前半6本の後に残りを再開して完走した）。
  UNINTEGRATED 3件は FAIL 行として表示され続け、成功扱いに
  していない。旧残FAILテスト（無注釈 prep_call の関係・大域関係・
  選言は適用しない旨）も従来どおり緑である。

## 残FAIL・未対応（正直に残す）

- `prep_call` 生値境界へ、注釈アンカーの無い本体推論型
  （恒等関数の生値・CVT 格納、int/px 戻り値、bool 使用仮引数への
  生値2等）は依然として適用しない。閉じるには注釈必須化が要るが
  従来形式を壊すため採らない。本体内の局所 decl/lit 注釈のみを
  種とする伝播も対象外で、素通りを新規テストで明示した。
  UNINTEGRATED 型関連1件は FAIL 表示を継続する。
- `hcall` 保護は全引数退避のため scratch を引数個数ぶん使う
  （n=2 でも2枠。SWAP 1枠化等の最適化はしていない）。
  動的 pop を含む生 asm の保守的 MayLeak 扱いによる過剰保護、
  spill/slot 番号 32768 以上の push 幅1仮定、共有ヘルパ peak
  表への信頼は従来どおり。Standalone トークンスキャン peak は
  手組み hcall 相当のソース形が存在しない前提で未対応のまま
  （内部 hcall 引数が MayLeak になる生成形が増えたら要追随）。
- `build_plan` へ明示的に空集合（または誤った集合）を渡した
  呼出側は依然として計上漏れになる。関数定義を受け取らない
  `scratch_demand` / `context_info` 単体呼出の集合省略も
  計上しない（直接呼出側が渡す前提を docstring に明記）。
  導出表は tsc との複写であり、片側だけ更新すると乖離する
  （一致は新規テストで照合するが、構造的な単一化ではない）。
- リーク/未知効果 asm は TH115/TH073 のまま。select=All 総命令数
  上限、TH238 推定誤差、Modify 既存部未知 CALL 残余の未合成、
  UNINTEGRATED 3件は不変。
- 仕様編集に伴い Lean 生成表は stale。統合時に生成器再実行・
  本体同期・宣言数更新と Lean コンパイル確認が必要。
  STATUS.md は統合時の更新に委ね、本担当では更新していない。
- K05/K06 完了・GA・凍結とは主張しない。
