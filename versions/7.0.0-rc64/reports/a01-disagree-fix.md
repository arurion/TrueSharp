# A01 blind2対fullpath不一致22件の裁定と修正

対象: TrueSharp 7.0.0-rc64 draft（仕様ドラフトを正とする）
比較: `kit/patched/test_a01_blind2_compare.py`（全91件、修正前
agree=65 / disagree=22 / skipped=4）
原本（仕様ドラフト・台帳）変更なし、外部出力なし。
本書はGA・凍結・完了の宣言ではなく、acceptance見出しへ算入しない。

## 裁定サマリ

- **fullpath側の実バグ: 21件**（TH004, TH012, TH026, TH028, TH033,
  TH036, TH040, TH043, TH049, TH058, TH059, TH060, TH061, TH062,
  TH065, TH071, TH102, TH106, TH109, TH110, TH201）
- **blind2側の誤り: 1件**（TH046。prep内stabは仕様§5.6.2(1)の
  優先順位によりTH022であり、fullpathが正しかった）
- 期待値を書き換えて不一致を消した件はない。TH046については
  期待コードTH046を維持し、仕様上TH022になる旧トリガ
  （prep内stab）を、実際にTH046になるトリガ（グリフ内computeに
  ネストしたstab）へ差し替えた。旧トリガは両実装ともTH022で
  一致することを個別に確認済み。

## 裁定表

「blind2→fullpath」は修正前の結果。根拠は仕様ドラフトの節。

| コード | blind2→fullpath（修正前） | 裁定 | 根拠（仕様節） | 修正箇所 |
|---|---|---|---|---|
| TH004 | TH004→受理 | fullpathバグ | §1.1.2(5) 明示的`contours: []`は欠落ではなく、候補不在はTH004。§6.1 Baseline。§5.3/§5.6.1 `IgnoreDof`が免除するのはTH002のみで抽出失敗は免除しない | fullpath `geometry_stage`: 明示空輪郭でセレクタ見出しを走査しTH004（stage4 Checkerは空輪郭で例外になるため直接走査）。`_contours_for`は供給済み輪郭の欠落時に矩形を捏造しない |
| TH012 | TH012→受理 | fullpathバグ | §5.6.1 許可フラグは`IgnoreDof`/`RawPoints`/`AllowStackGlitch`/`AllowCorruptor`のみ、未知フラグはTH012。§4.4 重複フラグは冪等で合法 | fullpath 新規`_glyph_decl_stage`: 全`unsafe(...)`のフラグを検証 |
| TH026 | TH026→受理 | fullpathバグ | §5.5.6(3) compose依存循環はTH026 | fullpath `_glyph_decl_stage`: composeグラフDFS、循環を閉じるcompose文位置でTH026（blind2は位置0。ハーネスはコードのみ比較） |
| TH028 | TH028→受理 | fullpathバグ | §5.5.6(2) composeコンポーネントがフォント定義に無い（自動`.notdef`は存在扱い）場合はTH028 | fullpath `_glyph_decl_stage` |
| TH033 | TH033→受理 | fullpathバグ | §5.2.4 kerningペアのいずれかがフォント定義に無い（自動`.notdef`含む）場合はTH033 | fullpath `design_stage` kerning走査 |
| TH036 | TH036→TH002 | fullpathバグ（優先順位） | §5.2.1 `Tokens.const_*`の`ConstrainTo`引数・`TokenRef`束縛はTH036。TH036は型フェーズ、TH002は幾何フェーズで§7.1によりTH036優先。従来fullpathは生成時にしか出さず、TH002に遮蔽されていた | fullpath `geometry_type_stage`の`process_call`（ConstrainTo引数、別名経由含む）とTokenRef束縛でTH036。未定義トークンはTH005 |
| TH040 | TH040→受理 | fullpathバグ | §5.2.5(2)(3) `acute`はAGLでU+00B4、グリフ`"\u{00B4}"`は単一文字U+00B4へ写像され重複はTH040 | fullpath `_glyph_decl_stage`＋グリフ名デコード（§2.6.2エスケープ）とUnicode写像。AGL表はfontToolsの`AGL2UV`（586件）を利用しており、AGL 2.0完全表ではない |
| TH043 | TH043→受理 | fullpathバグ | §5.2.7 元グリフ名・正規化後post名とも1〜63バイト、64バイトはTH043 | fullpath `_glyph_decl_stage`＋`_post_name`正規化 |
| TH046 | TH046→TH022 | **blind2バグ** | §5.6.2(1) 優先順位明記: prep/fpgm内stab（制御・unsafeネスト含む）はTH022、複合グリフはTH032、compute/制御内・複数stabはTH046、権限不足はTH047。§4.3、§5.5.4も同旨 | blind2 `_ck_walk_stab`: prep/fpgm/topをTH022へ。自己テストのTH046トリガをcompute内stabへ差し替え（期待コードは維持） |
| TH049 | TH049→受理 | fullpathバグ | §3.4 定数畳み込み結果が符号付き32ビット範囲外はTH049 | fullpath `_infer`（emit時）に`_const_eval`のTH049/TH061/TH106を接続。ConstExpr文脈以外でも定数部分式を検査 |
| TH058 | TH058→TH104 | fullpathバグ | §5.5.3 呼出を伴わない関数識別子の値・参照使用はTH058 | fullpath `_infer`の関数値使用をTH104→TH058、裸の関数名文もTH058 |
| TH059 | TH059→TH004 | fullpathバグ | §2.6.1表 `10.foo`は`IntLiteral. Ident`のメンバーアクセスとして型検査TH059。従来は生成例外のフォールバックがTH004を捏造していた | fullpath `_infer`のprimary後置処理: スカラー値へのメンバーアクセスはTH059 |
| TH060 | TH060→受理 | fullpathバグ | §5.5.1 prep内呼出チェーンが宣言・初期化完了前の大域へ到達する場合はTH060 | fullpath 新規`_th060_stage`: 大域宣言完了位置（トップレベル/prepルート、`;`位置）と関数経由の推移的大域参照を照合。直接参照は従来どおりTH010 |
| TH061 | TH061→受理 | fullpathバグ | §3.4/§5.5.8 定数シフト量が[0,31]外はTH061 | TH049と同じ接続 |
| TH062 | TH062→TH068 | fullpathバグ | §5.3 Phase 3注記: Phase 3 ShiftとPhase 5 `InterpolateBetween`ターゲットが同一頂点・軸ならTH062。Phase 2静的拘束対補間はTH068。本ケースは両方成立するが、Shift位置が補間より前であり、同位置でも§7.1のコード順でTH062優先。Shift対静的拘束自体をTH068とする規定はない（§3.6.1のTH068は異なる静的拘束間） | stage4 Checker `constrain`を静的拘束/Shift/補間ターゲット分離モデルへ。Shift対静的・Shift対Shiftは合法、Shift対補間はTH062（Shift位置）、静的対補間・補間重複はTH068。あわせてrefparserの幾何局所優先を仕様どおりTH068>TH002のみに限定（TH068をTH004/TH062等より前に出さない） |
| TH065 | TH065→TH027 | fullpathバグ | §5.5.3 `x()`はTH065と明記。TH027は非呼出・副作用なし式文であり、呼出形には適用されない | fullpath `type_stage`式文振り分け: 変数/tape/リテラル/要素呼出はTH065、未定義呼出はTH057、裸関数名はTH058 |
| TH071 | TH071→受理 | fullpathバグ | §1.1.2(4)(5) 供給輪郭に宣言済み単純グリフが欠落すればTH071、そのグリフの輪郭依存診断（TH002/TH004/TH067/TH108/TH069）は推測しない。複合グリフは欠落規則の対象外 | fullpath `geometry_stage`でTH071＋Checker省略。TH069/TH108/metrics幅依存警告も欠落時は推測しない |
| TH102 | TH102→受理 | fullpathバグ | §5.2 `>>`のopRelPeak=62、総ピーク=オペランド基底+64。210段ネストで正準relPeakが256超過。従来`_expr_peak`は`>>`を演算子として読んでいなかった | fullpath `_expr_peak`を優先順位付き相対ピーク算定へ（opRelPeak表§5.2、定数`<<`は0、短絡はmax(A+1,B)）。既存の`+`ネスト境界255受理/256拒否は不変 |
| TH106 | TH106→受理 | fullpathバグ | §3.4/§7.1.2 定数ゼロ除算はTH106、短絡式内も対称に検査 | TH049と同じ接続。あわせて定数`(-2147483648)/(-1)`をTH049でなくTH106へ（§7.1.2） |
| TH109 | TH109→受理 | fullpathバグ | §3.2.2/§5.2 静的に確定するZone 0点65535はトワイライト65,536点要求で上限65,535超過、TH109 | fullpath `_asm_analyze`へZP0/ZP1/ZP2追跡とZone 0点参照収集（SHP/SHPIX/IP/ALIGNRP/FLIPPT=ZP2、MDAP/MIAP/UTP=ZP0、MDRP/MIRP/MSIRP=ZP1）。到達不能関数のasmは数えない |
| TH110 | TH110→TH111 | fullpathバグ（優先順位） | §7.1.2/§5.7.7.2 ヘルパ含む出力関数数が65,535超過はTH110。本ケースは到達可能関数65,536件。TH111（バイトコード長）も成立するが、両者とも資源フェーズ・位置0で§7.1のコード順によりTH110優先 | fullpath `resource_stage`で到達可能関数＋参照ヘルパ数を数えTH110。生成前に止まるためTH111に遮蔽されない |
| TH201 | TH201→警告なし | fullpathバグ | §5.2.2 明示metricsで`lsb<0`/`rsb<0`/`advance<lsb+W+rsb`はTH201警告。宣言`advance==0`の結合文字例外（rsb省略または幾何整合時）あり。本ケースはadvance=100、lsb=100、幅400、補完rsb=-400 | fullpath `design_stage` metrics補完後にTH201。輪郭欠落で幅不明の場合は推測しない |

## 付随修正（不一致22件外）

- `unsafe(IgnoreDof)`のTH002免除がfullpathで効いていなかった
  （グリフ宣言テキストからunsafe修飾が落ちるため）。§5.3/§5.6.1
  に基づき、幾何Checker診断のうちTH002のみを免除するよう修正。
  semanticsハーネスの空輪郭セレクタ一致はこれとTH004修正による。
- `test_fullpath2.py`の`kerning-duplicate`はグリフ未宣言のため、
  仕様上は重複ペアのTH050より前にTH033（§5.2.4、blind2もTH033）
  が成立する。期待コードTH050は変えず、グリフ宣言を補って
  重複ペア単独を検証する形に直した。
- acceptance H05（`test_i06_i07_single_entry.py`の`case_h05`）も
  同型: composeコンポーネント`"A"`が未宣言だったため、TH028実装
  後はTH032より前にTH028が成立し（§5.5.6(2)、U13のフェーズ優先、
  blind2もTH028）、一時FAIL 1件となった。期待コードTH032と
  見出しは変えず、コンポーネントグリフ宣言を補ってTH032単独を
  検証する形に直した。

## 検証結果

- 比較ハーネス全体1回: **agree=87 / disagree=0 / skipped=4 /
  total=91**（修正前 agree=65 / disagree=22 / skipped=4）。
  skippedはModify Profile・輪郭スキーマ系の4件で従来どおり。
- blind2自己テスト: 診断91/91発火、failuresなし
  （TH046トリガ差し替え後も維持）。
- TH110個別: fullpathがTH110（関数数65,536）を返却。
  TH109境界: Zone 0点65534は受理（トワイライト65,535）、
  点65535はTH109。TH102境界: `+`ネスト255受理/256拒否不変。
- 関連回帰: `test_fullpath.py` 37/39 PASS（残りは従来の
  unintegrated範囲宣言3行）、`test_fullpath2.py` 50/50 PASS、
  `test_fullpath3.py` 43/43 PASS、`test_geometry_typing.py`
  51/51 PASS、`test_scope_diagnostics.py` 43/43 PASS、
  `test_promotion_c07.py` 53/53 PASS、`test_refparser.py`
  133/133 PASS（いずれも参照モデル範囲の注記は従来どおり）。
- acceptance単独実行: **PASS 31 / PASS（参照モデル範囲）0 /
  FAIL 0 / 全31件**で見出し不変。本作業は見出しへ算入しない。

## 残る制限・未確認事項

- TH040のAGL写像はfontTools `AGL2UV`（586件）依存で、AGL 2.0
  完全表ではない。表に無い名前はUnicode写像なしとして扱う。
- グリフ同一性は従来どおり文字列リテラル内容のまま（例:
  宣言`"\u{3042}"`と輪郭キー`"あ"`は同一視しない）。今回の
  デコードはTH040/TH043判定のみに使った。
- TH026の診断位置は循環を閉じるcompose文（blind2は位置0）。
  コード一致のみを主張する。
- TH109のasmゾーンモデルは上表の命令集合に限る。GC/MD/
  ALIGNPTS/SHC/SHZ等のZone 0参照は数えていない。
- semanticsハーネス（`test_a01_blind2_semantics.py`）のpredict部に
  本作業と無関係の不一致が残る: metrics未指定時のadvance既定値
  （blind2 predictは600、fullpathのmetrics辞書は空）と、曲線輪郭
  `VerticalPair.Leftmost.AlignToGrid(); Baseline.AlignToGrid();`
  でblind2 predictがTH068を出しハーネスがKeyErrorで落ちる件。
  22件の裁定範囲外のため未修正として記録する。
