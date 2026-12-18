# Modify ソース連携 第2段: 未対応構文の接続 (modify-source-2)

日付: 2026-12-17
対象: `modify/source.py` が一括 `TH073` で止めていた構文
(compute / asm / prep 本体 / metrics / kerning / compose /
InterpolateBetween / Touch) を接続し、`TH073` 停止を
「再配置不能・保持規則衝突」の個別ケースへ縮小した。

**GA/凍結宣言ではない。** acceptance 見出しは
**PASS 24 / PASS (参照モデル範囲) 7 / FAIL 0 / 全31件** のまま不変
(再実行で確認)。本段のテスト件数は見出しへ加算しない。
原本 (`rc64-pre6/` 3ファイル + ZIP) の SHA-256 は不変を確認した。
外部出力は行っていない。

## 接続した構文

### compute / prep 本体 / トップレベル compute / tape / 素のスカラー文

- `generate.Program` に `prep_stmts` / `top_tapes`、
  `GlyphProgram` に `scalar_stmts` を追加。
- fullpath の `_scalar_stmts` 変換結果 (tsc AST) を再利用し、
  Modify の基底 (BaseFDEF / BaseStorage / BaseCVT) で再生成する
  `_GenComp` を追加。`cast2` (px/funits は MPPEM 引数付き)、
  `rcvt` (BaseCVT オフセット)、`ppem`、`hcall`、`raw`、
  `exprpop`、`returnvoid` に対応。
- tape は top → prep → グリフ → 関数の順で決定的に割り当て、
  0 初期化は TZ ヘルパ不要のループ生成にした (長さ上限は
  65534 の範囲検査のみ)。同名 tape の長さ不一致は `TH073`。
- prep 実行順: tape 初期化 → prep 本体 → 既存 `prep_call`
  (関数が無い場合の `prep_call` も生成されるようになった)。
- グリフ scalar は geo 列の IUP 直前 (when 等の extra の前) へ挿入。
- 従来は素のスカラー文 (compute で包まない `var` 等) が黙って
  落ちていた。これも接続され、落下は解消した。
- スコープは fullpath 準拠: prep は `main`、グリフは
  `glyph:<cp>`、トップ tape は共有。prep の `var` をグリフから
  直接読む形は共有されない (tape 経由が正)。

### asm

- 安全な命令列は scalar 経路で接続 (compute 内・グリフ直下・prep)。
- 再配置不能な絶対参照命令のみ個別に `TH073` で止める:
  `CALL` / `LOOPCALL` / `FDEF` / `ENDF` / `IDEF` / `WS` / `RS` /
  `WCVTP` / `WCVTF` / `RCVT` / `BYTE`。
  理由は FID / Storage / CVT の絶対番号が基底再配置できないため。
  関数呼出・変数・Tokens 経由で書くよう誘導する文面にした。
- 権限 (`TH048`)・未知命令 (`TH001`)・リーク/アンダーフロー
  (`TH115`)・ピーク (`TH102`) は従来どおり fullpath 検証が先に止める。

### Touch / InterpolateBetween

- Touch: チェーンを解決し `touch_pts` op として geo へ追加
  (MDAP[0] アンカー + SHP バッチ、DoF touched 計上)。
  ペアは両辺、点は両軸。
- InterpolateBetween: 対象・参照2点の代表点を解決し既存 geo
  `interp` op (Phase5 IP) へ接続。循環 `TH064`・未拘束参照
  `TH055`・拘束競合 `TH068` は fullpath 検証が先に止める。
- 未対応形式の Touch/InterpolateBetween が残る場合は `TH073`
  (出現数と変換数の照合)。

### metrics

- 明示指定グリフのみ `hmtx` を上書きする保持規則の例外。
  未指定項目は既存値を保持 (advance のみ指定で lsb を
  輪郭 xmin 由来値へ変えない)。rsb 指定時は輪郭幅で補完。
- `hhea` 集計値 (advanceWidthMax / minLeftSideBearing /
  minRightSideBearing / xMaxExtent) を再計算。
- `Payload.metrics` (gid → (advance, lsb)) 経由。
  `modify_file` は metrics 明示時のみ hmtx/hhea を実体化し、
  未指定時は生バイト保持を壊さない。

### kerning

- `kern` テーブル format0 (無ければ新規作成) と GPOS `kern`
  フィーチャの両方へ反映。`Payload.kerning` 経由。
- GPOS は既存 class-based PairPos を壊さず、各 kern PairPos
  ルックアップ先頭へ format1 サブテーブルを挿入して上書きする。
- **発見と修正**: DejaVuSans は latn で lookup14+15 が同時適用
  されるため、両方へ希望値を入れると二重適用になった
  (-300 指定で -600)。全 kern フィーチャ集合に共通する
  ルックアップへ希望値、他へ 0 を入れる方式へ修正し、
  HarfBuzz で -300 一回だけになることを確認した。
  共通ルックアップが無い GPOS 構造は `TH073` (kern も触らない)。
- 明示指定時は GPOS/kern がバイト保持の例外になる旨を
  `modify-profile.md` §5.1 に明記した。

### compose

- 既存複合構造 (コンポーネント名・オフセット列) と完全一致する
  宣言のみ無操作として受理する。
- 不一致・単純グリフへの compose は構造変更であり Modify 保持
  規則と衝突するため、理由付き `TH073` で止める。
  輪郭構造の書き換えは実装していない (FAIL として残る)。

## テスト

新規 `modify/test_integration4.py`: **34/34 PASS** (失敗時非0終了)。
判別は座標・整形結果で行い、受理だけでは合格にしていない。

- compute+prep+tape+asm / prep 関数呼出 / 素のスカラー文 /
  compute 内 tape+for / cast<px>+Tokens: 各々 base との pt3 x 差分
  +64 を FreeType 両ビルド (master / 2.12.1) ppem32 で確認。
- asm WS/BYTE/CALL は個別 `TH073`。
- Touch: glyph 命令置換モード ppem13 で pt0 x=82 (丸めなし) vs
  AlignToGrid 64 を両ビルドで判別。Keep+Append では既存命令が
  先に丸めるため判別できないことも確認済み (仕様どおり)。
- InterpolateBetween: IP 原座標比の期待値 1081.7 に対し実測 1082。
- metrics: hmtx (1600,100)、未指定グリフ保持、hhea 再計算、
  HarfBuzz advance 1600、全体チェックサム。
- kerning: kern テーブル -300、HarfBuzz HA advance 1540→1240
  (二重適用なし)、FreeType 受理、チェックサム。
- compose: 一致無操作 (構造・チェックサム)、不一致/単純は `TH073`。

回帰 (いずれも従来件数のまま全 PASS):

- `test_modify.py` 74/74、`test_integration.py` 23/23、
  `test_integration2.py` 39/39、`test_integration3.py` 31/31、
  `test_stackpeak.py` 55/55
- `geo_test.py 0 20`: mismatches 0 (touch_pts 追加の影響なし)
- acceptance ハーネス再実行: **24 / 7 / 0** 不変

途中で見つけて直したバグ:

1. `cast2` px/funits で MPPEM 引数を渡し忘れ、FreeType err=129。
   判別テストで発見し修正。
2. kerning GPOS 二重適用 (上記)。
3. tape 初期化の `newlab` 引数・`PCS` 参照ミス (生成時例外)。

## 残る FAIL / 未対応 (正直に残す)

- compose による複合構造の変更は未実装 (`TH073`)。
- asm 絶対参照命令の再配置は未実装 (個別 `TH073`)。
  asm スタック効果の厳密解析も従来どおり参照モデル範囲。
- 別名セレクタ (`val e = VerticalPair...; e.AlignToGrid();`) の
  幾何操作はソース連携未対応のまま (未変換検出で `TH073`)。
- prep `var` とグリフ compute の変数共有は無い (fullpath 準拠)。
  Phase 順序も完全一致ではない (scalar は IUP 直前・when 前に
  一括挿入。shift と scalar の前後関係は未規定のまま)。
- metrics の lsb 上書きと Phantom Points / 既存命令の相互作用は
  代表ケースのみ確認。全グリフ・全 ppem 座標一致は未検証。
- kerning は GPOS Extension (type7) 経由 PairPos・kern フィーチャ
  無し GPOS への新規フィーチャ追加を扱わない。共通ルックアップ
  無し構造は `TH073`。
- フル型推論・曲線ステム抽出の完全正規化・stab
  Continuous+RandomSinglePoint 等、従来の残件は不変。
- P0 台帳の分類は本段では変更していない (参照モデル範囲の
  P0 はそのまま)。凍結ゲートは閉じていない。

## 変更ファイル

- `modify/source.py` (変換・asm 制限・metrics/kerning/compose)
- `modify/generate.py` (`_GenComp`・scalar 生成・Program 拡張)
- `modify/modify_proto.py` (`Payload.metrics/kerning`・適用・
  GPOS 上書き・条件付き実体化)
- `modify/modify-profile.md` (§5.1 明示例外・§8 hhea・§12 未対応)
- `kit/patched/geo.py` (`touch_pts` op 追加)
- `modify/test_integration4.py` (新規 34件)
