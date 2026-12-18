# Modify Profile 連携 第3段（残FAIL対応）

- 日付: 2026-12-17
- 方針: GA・凍結・完了を宣言しない。原本 `rc64-pre6/` は未変更
  (SHA-256 照合済み)。acceptance 見出し PASS 24 / 参照モデル範囲7 /
  FAIL 0 は変更せず、本追加分は算入しない。

## 実装したもの

### 1. フルソース統合 (`modify/source.py` 新規)

- `program_from_source(font, src)` / `modify_source(...)`:
  実フォント輪郭を渡して fullpath.Compiler で字句・名前解決・
  型検査サブセット・幾何診断を通し、致命的診断はそのコードで
  止める (例: 再帰 TH019)。警告 (TH2xx) は生成を続ける。
- 対応構文を generate.Program へ変換: tokens val → 追加 CVT、
  fpgm fn → tsc 形式関数、VerticalPair/HorizontalBar AlignToGrid、
  Width/Height ConstrainTo(Tokens.X)、Baseline/CapHeight
  AlignToGrid/Shift、when EdgeRef/PointRef Shift (複数区間)、
  stab ブロック (例外セレクタ解決込み)。
- 未対応構文 (compute/asm/metrics/kerning/compose/
  InterpolateBetween/Touch/prep 本体) は黙って落とさず TH073。

### 2. 非2048 cast 一般化 (`generate.py`)

- UPEM≠2048 では商・剰余分解 + `mod_mul_div` による一般化
  `cast_px`/`cast_funits` ヘルパを生成する (依存閉包へ
  mod_mul_div 追加)。`round(f·ppem·64/upem)` /
  `round(px·upem/(64·ppem))`、出力飽和、ppem≤0 は 0。
- 従来の TH073 停止は廃止。Noto UPEM=1000・ppem32 で
  cast_px(500)=1024、cast_funits(2048)=1000 を prep→CVT→MIRP
  経路で両 FreeType ビルド確認 (左ステム幅 2097 / 2048)。

### 3. stab 本体 (`generate.py` `_stab_code`)

- Discrete / Continuous(All) / RandomSinglePoint(Discrete)、
  例外 (先勝ち・重複 TH203・軸マスク)、inject_bytecode_glitch、
  ホストスロット (relocate/forbid) に対応。RNG は仕様 5.6.2 の
  Schrage Lehmer、シードは実 GlyphID、Continuous は D_s/D_{s+1}
  両場をテープへ保存して `lerp32` で補間する。
- t=0 (標準ラスタライザ) の変位場が仕様モデルと全点一致する
  ことを DejaVu 'H'・両ビルドで確認 (Discrete/Continuous とも)。
- 生成途中で見つけた実バグ2件を修正: (a) tsc 式生成時の
  H.FID 再配置が assemble 時点でしか効かず既存関数を呼んでいた、
  (b) lerp32 引数順序の逆転 (FreeType err=133 で判明)。

### 4. when EdgeRef・複数区間 (`generate.py`)

- `('when_edge', 'Baseline'|'CapHeight', [(lo,hi),...], disp)` と
  `('when', pt, axis, [(lo,hi),...], disp)` を追加 (旧形式も維持)。
  EdgeRef は構成点すべてへ DELTAP/昇格 SHPIX を生成する。
- ppem16 で +32、ppem25 で 0、ppem35 で +32 を両ビルド確認。

### 5. コンポーネント混在モード (`modify_proto.py` / `generate.py`)

- ベースをコンポーネントごとに決定: FDEF は fpgm=keep-append
  時のみ既存最大+1、CVT は cvt=keep-append 時のみ既存長、
  Storage は保持される既存命令がある場合のみ既存 maxStorage の後ろ。
- MIRP cut-in 回避 (MIRP[0x00]) は glyph_instr=keep-append の
  ときのみ適用する。
- prep=replace + 他 keep-append の生成・FreeType 受理を確認。
  cvt=replace + 既存命令保持は孤立参照の保守停止 TH073 のまま。
- 全 Replace 時は stab ホストスロット0が使えるようになった
  (base_storage=0 なら forbid でも共存可)。

### 6. max_stack 厳密化 (`modify/stackpeak.py` 新規)

- CFG 抽象解釈 (深度区間・定数候補集合・loop 区間) で
  IF/ELSE 合流、JMPR/JROT/JROF ジャンプ、SLOOP 系 loop 命令、
  CALL 署名 (peak, nargs, nresults) を扱う。unbounded は
  センチネルを返し TH073 で止まる。
- 旧線形走査の誤り (EIF で入口深度へ戻す過小評価、命令効果表の
  誤り等) を是正。generate 側は署名付き fid_peak を渡す
  (int のみだと引数残留の保守扱いで過大推定になるため)。
- stab 生成列の静的ピークは旧推定 247 → 13。単体テスト
  `test_stackpeak.py` 55/55 PASS。

## テスト

- `modify/test_integration3.py`: **31/31 PASS**
  (cast 両方向・when EdgeRef 3ppem・混在2件・ソース4件・
  stab 変位場全点一致×2方式×2ビルド・max_stack)
- 回帰: `test_modify.py` 74/74、`test_integration.py` 23/23、
  `test_integration2.py` 39/39 (cast 非2048・混在の期待値を
  第3段の仕様へ更新)、`test_stackpeak.py` 55/55。

## FAIL / 未実装として残すもの

- ソース連携は対応構文サブセットのみ。compute/asm/metrics/
  kerning/compose/InterpolateBetween/Touch/prep 本体は TH073。
  フル型推論ではない (fullpath 参照モデル範囲)。
- 抽出器間の不一致: DejaVu 'H' の VerticalPair.Rightmost /
  HorizontalBar.Middle は fullpath (stage4) 抽出器では
  TH067/TH004 になるが geo.py 抽出器は解決する。ソース経路では
  前者が止めるため、後者で通るプログラムがソースでは止まる。
  抽出規範の一本化は未完。
- stab Continuous+RandomSinglePoint は TH073 (未実装)。
  ホストが時間スロットへ書いた場合 (t≠0) の実機確認は
  FreeType 経由で再現できず未確認。変位場一致は t=0 のみ。
- cast 一般化の飽和境界・ppem 極端値の実機網羅は未実施
  (代表値のみ)。UPEM=2048 経路は従来ヘルパのまま。
- 混在モードの孤立参照は保守停止のまま (完全な静的証明なし)。
  gasp 混在の生成連携は未確認。
- max_stack: 警告付き経路 (未知オフセット・領域跨ぎ・未知命令)
  の上限は保証されない。fid_peak 表値自体の正しさは範囲外。
  既存命令込みの実測分離は未実施 (maxp は既存値との max)。
- 座標確認は代表グリフ・代表 ppem の判別まで。全グリフ・
  全 ppem の座標一致は未検証。
