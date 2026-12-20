# コンパイラ第三十六弾 統合報告（2026-12-20）

K05残FAIL縮小（系統A）とK08 eligible-df0..1層の
全件裁定（系統B）を統合した。GA・凍結・完了宣言
ではない。UNINTEGRATED 3件ほか既知残FAILは未解消
（FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## 系統A（`reports/compiler38-residual.md`）

- 入口loop/入口丸め依存単独ブロックを生成経路別に
  是正した。Standaloneは全文脈で loop=1/ZP/RTG
  証明可。Modifyは fn常時、prep は
  replace/keep-append、glyph は keep-append または
  証明済みprep出口上の replace で証明可。保持既存
  prep出口・GS_INITが出ない keep-append 上の glyph
  replace・保持グリフは入口未知のまま。
- 安全側でない既存受理を是正した:
  prep=keep＋glyph replace の単独SHP1/ODD、
  glyph replaceのみ（生成prep空）の単独SHP1/ODD は
  TH115化。あわせて Modify生成でソース直接asm関数
  の入口/出口と prep末尾に RestoreDefaultGS
  （42バイト）が出ていなかった欠落を仕様どおり
  挿入した（直接Program APIのraw関数/prepは従来
  バイトのまま、payloadハッシュピンは全件不変）。
- 新規 `modify/test_compiler38_k05.py` 46/46、
  旧期待追随は理由コメント付きで
  compiler37/36/31 のみ。分類不変形はハッシュ一致。
- 仕様は変更履歴37追記のみ、条項新設なし、
  MUST行300・出現423不変。編集後仕様SHA-256
  `92c320a719b9c257ffb9282fd7fedcce8bcf6325b3b97faa679fb839d239fa37`。
- 残FAIL: 単独raw（tsc入口未知）、入口未証明経路の
  単独ブロック、SROUND下/同点ODD・EVEN、
  ROUND/NROUND由来個数、非exact MUL/DIV、
  証明不能推移呼出may合流、到達不能入れ子ブロック
  入口証明、動的点番号Zone0計上、tz_*、
  注釈なし素通り、型証明不能WS[]、保持上限超過、
  ModifyグリフPhase3末尾復元欠落（実測済み・未着手）、
  UNINTEGRATED 3件。

## 系統B（`reports/compiler38-k08.md`）

- ゲート残余 eligible-df0..1層 主721/曖昧99 を
  表現変更込みで全件裁定し、ゲート外表層共有
  カテゴリの残余を主0/曖昧0にした。主C15/D706、
  曖昧C11/D88、確定矛盾0件はこのスライス内のみ。
  根拠名指し機械照合欠落0、分割算術（主6,833・
  曖昧1,100）と前弾残余とのペア単位一致を機械検証。
- 表現変更は有界辞書（対向ペア宇宙の両側に現れる
  df0..1トークン167語のビットマスク）で、共有を
  一切失わない。生成器へ取り込み済み、新規
  `ga-lean/test_compiler38_k08.py` 17/17。
- 統合時に仕様最終状態で生成表を再生成・syncし、
  生成器2件・sync の `--check` PASS を再確認した
  （条項527・曖昧70不変、差分は仕様ハッシュ行のみ。
  lean_splitのmain_sha256ピンstale 1件は実測値へ
  追随後に緑）。
- semantic71単体（7,617行）のLeanコンパイルは
  timeout 240秒で未完了・成功未確認。主Lean全体
  単一ファイルも未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし同一節 主1,726/曖昧391、
  共有なし異節 主46,086/曖昧12,741、thEmit共有主28、
  素のマーカーなし義務、マーク付きセグメント内
  曖昧形式23、may/shouldペアリング、
  compiler22同行スライスLean列挙未実施、
  df境界依存。

## 統合回帰

- 統合回帰は `logs/compiler38-integration-regression.log`
  （前弾76スイート＋新規2スイート＝78スイート逐次、
  初回はlean_splitピンstale 1件のみで追随後に全て
  exit 0）。受け入れは PASS 31 / FAIL 0 / 全31件
  （分母は31件のみ、他スイートと合算しない）。
  UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05 tz_*最終値・注釈なし
  素通り・型証明不能WS[]・入口未証明経路等の
  MayLeak過剰近似・保持上限超過等、K06総命令数上限、
  K08義務矛盾不在未証明・未裁定層・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067、
  DSIG暗号検証なし、Python 3.10/3.11未検証、
  ライセンス未宣言。rc64凍結版は不変。
