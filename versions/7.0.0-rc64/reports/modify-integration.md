# Modify Profile と True# 生成コード連携

- 日付: 2026-12-17
- 方針: GA・凍結・完了を宣言しない。原本 `rc64-pre6/` は未変更 (SHA-256 照合済み)。
  acceptance 見出し PASS 24 / 参照モデル範囲7 / FAIL 0 は変更せず、本追加分は算入しない。

## 作った経路

従来は `modify_proto.Payload` へ「オフセット適用済みバイト列」を手渡ししていた。
`modify/generate.py` がその前段を担い、Payload の手渡しを介在させない:

1. 実フォントから対象グリフ輪郭を抽出 (複合=TH032、輪郭なし=TH069、
   オフカーブ含み=TH067 で停止)。
2. 生成器 (`kit/patched/geo.py` 幾何コンパイラ + `tsc.py` スカラーコンパイラ) を
   ベース0で空転させ、必要資源 (関数数・Storage・CVT数) を申告として得る。
3. `modify_proto.make_plan` で BaseFDEF/BaseCVT/BaseStorage を確定。
4. 同じ生成器を実ベースで再実行し、FDEF番号・CVT索引・Storageスロットへ
   オフセットを生成時に織り込んだ Payload を作る。申告と実生成が食い違えば
   TH073 で止める。
5. `modify_proto.modify_file` で原子的に書き出し、生成時計画と書出時計画の
   ベース一致も照合する。

入口は `generate.modify_generated(input, output, config, program)`。
`program` はグリフ幾何操作 (constrain の CVT 索引は相対索引)、追加 CVT 値、
tsc 形式の関数定義、prep 呼出 (結果を相対 CVT へ WCVTF で書く) からなる。

## 実フォント確認 (`modify/test_integration.py`: 23/23 PASS)

- DejaVuSans (UPEM 2048、既存 fpgm/prep/cvt あり): BaseFDEF=8、BaseCVT=255、
  BaseStorage=153。'H' 左ステムを生成 CVT で拘束し、右ステムと Baseline を
  整列。fpgm 関数 `stemw(x)=2x` (while ループ) を prep で呼び、結果を
  CVT へ書いてから MIRP が使う連鎖を生成した。
- NotoSans-Regular (UPEM 1000): BaseFDEF=140、BaseCVT=150、BaseStorage=252。
  同じプログラムで連携。
- 判別確認: 生成 CVT 幅を既存ステム幅の2倍に設定し、ppem32 で左ステム幅が
  DejaVu 192→413、Noto 184→369 (26.6) へ変化することを ftrun / ftrun2121
  両ビルドで確認。fpgm→prep→CVT→グリフ命令の連鎖が切れれば幅は変わらない。
- 保持テーブル (name/OS/2/hhea/cmap/GPOS/GSUB) 生バイト一致、全体チェックサム
  0xB1B0AFBA、入力不変、maxp 更新、FreeType ppem8..64 受理・描画
  (PEDANTIC 含む) を両フォントで確認。
- 診断: 曲線グリフ 'o' は TH067、複合グリフ 'À' は TH032、Replace 生成は
  TH073 で止まることを確認。
- 回帰: `test_modify.py` 74/74 PASS。

## 実測で見つけて直した2件

- **MIRP cut-in**: geo.py 既定 (preserve=False) の MIRP フラグでは cut-in が
  有効で、既存ヒント実行後の座標に対して生成 CVT 距離が黙って無視された
  (左ステム幅がほぼ不変)。生成側で preserve=True (cut-in 無効) を使うよう
  変更した。ただし Phase 2 正規列との一致は未検証であり、仕様側で
  「Keep+Append 時の生成拘束の cut-in 扱い」を確定する必要がある。
- **WCVTP/WCVTF 取り違え**: prep 呼出結果を WCVTP (26.6px) で書くと
  UPEM/ppem 依存で幅がずれる (Noto 1000UPEM で実測、DejaVu ppem32 では
  偶然一致して隠れた)。WCVTF (funits) へ修正した。

## FAIL / 未実装として残すもの

- フル True# ソースのパース・型検査・名前解決は未統合。入力は tsc/geo の
  内部形式 (AST・ops) であり、ソーステキストからは生成できない。
- 曲線輪郭のセレクタ抽出は未統合 (TH067 で止める)。c_group の曲線分割は
  本経路へ未接続。
- geo shift は Storage スロット5固定のため本経路で未対応 (TH073)。
- 共有ヘルパ呼出を含む式 (除算・ビット演算・cast 等) は、ヘルパ FID の
  再配置が未実装のため使えない。今回の関数は加算と比較のみで構成した。
- when/stab の生成連携は未実装。stab 使用時の Storage[0] 共存判定は
  modify_proto 側にあるが、生成側が uses_stab を申告する経路がない。
- Replace モードの生成は未実装 (TH073)。Keep+Append のみ。
- Baseline/CapHeight 帯域は geo.py 固定値20のままで、非2048 UPEM の
  帯域式 `selector_band(upem)` を生成側へ渡していない (今回の 'H' は
  Baseline=0 のため影響なし)。
- max_stack は申告値64の固定で、生成列の実ピーク計測 (ftruncnt) との
  照合は未実施。
- 座標確認は 'H' 1グリフ・ppem32 の判別と ppem8..64 受理まで。全グリフ・
  全 ppem の座標一致は未検証。
