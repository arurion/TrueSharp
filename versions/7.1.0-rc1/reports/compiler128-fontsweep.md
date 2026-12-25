# compiler128 実フォントスイープ（beta2 G5）

システムフォント全件へ Modify（適応型 Form B）を適用し、
compiler24 全件スイープ（`reports/compiler24-fonts.md`）を
基準に、誤拒否追加0・未捕捉例外0を確認した記録。
beta2 宣言ではない。GA・凍結・完了宣言でもない。
実フォントは検証利用のみでリポジトリへコピーしておらず、
生成フォントは一時ディレクトリで検証後に削除した。

再現: `python3 logs/compiler128-font-sweep.py 4`
（結果 `logs/compiler128-font-sweep.json`、実行ログ
`logs/compiler128-sweep-run.log`。壁時計2,362秒、4ワーカー。
クリーン環境検証等と CPU を共有した区間を含むため
時間の絶対値は参考値）。

## 母集団（分母の定義）

- `/usr/share/fonts` 配下の全ファイル 1,849件
  （TTF 1,845＋TTC 4）。compiler24 時点と同一母集団で、
  パス集合の差分は0件だった。
- 内訳: truetype/noto 1,812、opentype/noto 4（TTC）、
  liberation 12、lyx 12、dejavu 8、libreoffice 1。
- glyf 持ち 1,844件。glyf 無し5件は Noto Sans/Serif CJK の
  TTC 4件と NotoColorEmoji 1件。
- UPEM: 1000が1,814件、2048が31件、1024が4件。
- ワークスペース追加分（Sazanami・可変フォント）は
  本スイープの分母に含めていない（compiler24 の別分母
  40件の結果は当時の記録のまま）。

## 適用形

- **Form B（適応型複数グリフ、compiler24 と同定義）**:
  各書体に実在する単純グリフ最大3件（Latin H/A/o 等を
  優先、無ければ cmap 順。複合・輪郭数0・24輪郭超・
  500点超は除外）へ全輪郭
  `Contour[i].Extremes.Left/Top.AlignToGrid()`。
  CLI 経由（`truesharp.py --input-font ... -o ...`）。
- glyf 無し5件は対象選定不能（no-target）とし、代わりに
  Form A（`examples/hint-H.tsharp`）で安全停止を確認した。
- 成功時は全件で出力検証した: sfnt チェックサム、
  UPEM・グリフ順序・best cmap の保持、対象グリフ命令列の
  変化、対象輪郭座標の不変、テーブル集合の増減、
  OTS sanitize。

## 結果

| 形 | PASS | 診断FAIL | 対象なし | 内部エラー |
|---|---:|---:|---:|---:|
| B 適応3グリフ（分母1,849） | 1,844 | 0 | 5 | 0 |

- **glyf 持ち1,844件は全件 PASS**。対象なし5件
  （TTC 4＋ColorEmoji）は Form A で全件 `TH070`
  安全停止・出力なしだった。
- **誤拒否追加0**: compiler24 基準で Form B PASS だった
  1,844件は全件今回も PASS で、結果区分の差分は0件
  （パス集合も同一）。
- **未捕捉例外0**: 内部エラー・timeout・traceback は
  0件。診断FAILも0件（Form B）。
- 出力検証は PASS 1,844件全件で正常（チェックサム、
  UPEM・グリフ順序・cmap 保持、命令列変化、座標不変、
  テーブル増減なし）。**OTS sanitize は1,844件全件成功**。

## 残制限（正直に残す）

- 本スイープは Form B（最大3グリフ宣言、Extremes 形）の
  範囲である。Form A/C（VerticalPair 等のセレクタ形）の
  全件再実行は行っていない。serif 系 `TH067` 等の既知の
  診断分布は compiler24 の記録のまま残る（タイブレーク
  なし・常にエラー停止で確定済み、緩和していない）。
- CFF／TTC／可変／カラーフォントへのヒント付与は
  未対応のまま（`TH070` 安全停止のみ確認）。
- 全グリフ一括宣言・複合グリフへの幾何操作・性能保証は
  本スイープの主張範囲外である。
- 実測環境はシステム Python 3.12.3×fontTools 4.46.0。
  fontTools 4.69.1 での全件スイープは行っていない
  （クリーン環境検証の範囲は
  `reports/compiler128-cleanenv.md` 参照）。
