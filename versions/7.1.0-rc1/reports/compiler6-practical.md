# コンパイラ第四弾: 実用不足改善（2026-12-19）

ユーザー承認範囲内で実施。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知の残FAILは未解消のまま。

## 変更

1. **`[[modify.glyphs]]` 対応**（仕様5.7.2/5.7.3、従来は明示拒否）
   - `unicode` / `name` / `gid` の併記可。併記不一致は TH072、
     不在・範囲外は TH071、スキーマ不正は exit 2、重複は除去。
   - 対象リストとして扱う: ソース宣言は部分集合でなければ
     TH073。宣言の無い指定は空操作対象（replace では既存命令の
     明示除去、keep-append/keep では GS 初期化列も付けない無操作）。
     これで replace 時に参照グリフを列挙して除去を明示できる。
   - 直接 API も拡張: `GlyphProgram` が `gid` / `name` 指定可
     （unicode と併記時は全て同一 gid 必須）、
     `ModifyConfig.glyphs`、`Generated.target_gids` 追加。
     空操作対象は DoF 判定対象にしない（shadow 復元列は出す）。
   - 輪郭数0グリフの空列は keep-append/keep でも無操作として
     受理する形へ変更（旧期待 TH069/TH073 は対象指定手段が
     無かった時点の保守判定。`test_round5_zero_contour.py` の
     期待を理由付きで追随）。
2. **設定の false 上書き**: 真偽値フラグを
   `BooleanOptionalAction` 化し `--no-check` / `--no-quiet` /
   `--no-verbose` / `--no-allow-checksum-mismatch` で設定の
   true を上書き可能に。`--selector-band none` で設定値を
   UPEM 比例既定へ戻せる。
3. **hint 改善**: コード単位の定型文に加え、文脈で確定できる
   具体策を表示（テキスト `具体策:` / JSON `context_hint`）。
   セレクタ・メンバー・型・unsafe フラグの did-you-mean、
   TH004/TH067 の代替指定（Contour[i].Extremes / raw_pt）、
   TH002 の軸追加、TH032 のコンポーネント誘導、TH073 孤立参照
   時の `[[modify.glyphs]]` 列挙誘導、TH071/TH072 の指定確認、
   TH104 の px 混入指摘。診断自体は変えていない。
4. **replace 範囲**: 保持 prep/glyph 内 FDEF の ID 範囲証明を
   実装。ジャンプ/IDEF の無い命令列で直前 PUSH 最終オペランド
   として ID が確定し新規関数範囲外なら受理（従来は一律
   TH073）。あわせて従来無検査だった keep-append 時の保持
   FDEF 衝突（無言上書きの穴）を TH073 で止める締め付けを
   入れた。`maxFunctionDefs` は保持確定最大 ID+1 以上へ追随。
   仕様5.7.6.1 (i) と modify-profile §6.1 へ反映し、Lean
   生成表を再生成・再sync（条項521件のまま、候補コード不変）。
   到達不能参照の免除と GS 依存検出は、実効性・健全性の
   観点から今回は入れていない（残FAIL）。
5. **実フォント拡大**: DejaVuSans-Bold / DejaVuSerif /
   DejaVuSansMono / LiberationSerif / LiberationMono /
   NotoSans-Regular・斜体2書体で Modify 実測。H グリフの無い NotoSansArabic は TH071 安全停止。serif 系2書体は
   `VerticalPair.Leftmost` が真に曖昧で TH067 の安全停止
   （正しい挙動）となり、Extremes ベースのソースでは成功する
   ことを固定した。実フォント棚卸し（32書体 hint-H 実測
   PASS 14 / 診断付き FAIL 18、内部エラー0）で見つかった
   診断面の不整合2件も是正した: 複合/輪郭数0グリフへの
   幾何操作が TH004 でなく TH032/TH069 になること、文字
   リテラル宣言 `glyph("À")` が cmap 経由で解決されること。
   CJK glyf・可変フォントはこの環境に実在せず未検証。

## テスト（分母は各スイートのみ、受け入れ31件へ合算しない）

- 新規 `test_compiler4.py` 34/34 PASS
- `test_cli.py` 60/60、`test_outline_cli.py` 38/38
- `modify/test_modify.py` 74/74、
  `modify/test_compiler2_replace.py` 42/42、
  `modify/test_integration4.py` 38/38、
  `modify/test_round5_zero_contour.py` 25/25
- 受け入れハーネス PASS 31 / FAIL 0 / 全31件
- `ga-lean/test_k08_round5_lean_spec.py` 20/20

## 残FAIL（正直に残す）

- `ga-lean/test_k08_round12_k08.py` は 13/18 PASS で FAIL 5件。
  仕様編集（拡張子反映・replace 静的証明・本弾の FDEF 範囲）
  で表層トークンペア集合が動き、round12 時点の裁定スナップ
  ショットと一致しなくなった。新規ペアの裁定は未実施であり、
  合格とは主張しない。義務矛盾の不在は依然未証明。
- 素の実フォントで一部グリフだけの replace は依然 TH073
  （参照が実際に残るため。列挙除去は可能になったが、全参照
  グリフの列挙は利用者責任）。参照の自動書き換えは未実装。
- GS 依存（prep 置換時の描画変化）は検出も保証もしていない。
- serif 系で `VerticalPair.Leftmost` が TH067 になるのは
  抽出の曖昧さそのものであり、解消していない。
- UNINTEGRATED 3件、K04 性能、K05 注釈なし素通り、K06 完走
  保証なし、ライセンス未宣言（private 前提）は不変。
