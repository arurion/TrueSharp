# コンパイラ第三十八弾 統合報告（2026-12-20）

K05残FAIL縮小（系統A）とK08共有なし同一節・行距離1–2層の
全件裁定（系統B）を統合した。GA・凍結・完了宣言ではない。
UNINTEGRATED 3件ほか既知残FAILは未解消（FAIL表示を維持）。
rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## 系統A（`reports/compiler40-residual.md`）

- 残FAIL「動的点番号Zone0計上」の調査で、定数点番号でも
  Zone0計上・出力が欠ける安全側でない既存受理を見つけ是正した。
  GC/SCFS/FLIPRGON/ALIGNPTS/MD/DELTAP/SPVTL/ISECTの定数
  Zone0点は計上0、ALIGNRP・FLIPPTは一律ZP2扱いで計上漏れ＋
  過剰計上、RP0/RP1/RP2間接参照は全て計上0だった。計上できて
  いた形でもStandaloneの`maxp.maxTwilightPoints`は0硬直、
  Modifyは解析値が伝播せず既存値のままだった（Zone0点が
  確保されず実行時範囲外アクセスになる形）。
- 仕様5.2節3項どおりの直接参照・DELTAP pt_i・ループ点群
  ゾーン、RP間接参照とRP更新（SRP代入、MDAP/MIAP、
  MDRP/MIRP/MSIRPのフラグ条件付きRP0）を解析へ追加。
  ブロック間状態へRP成分を追加（入口RPは仮定せず未知、
  RestoreDefaultGS後はSRP0/1/2=0で証明、ShiftはRP不変、
  関数要約にも配線）。Standaloneは解析値をmaxpへ出力、
  Modifyソース経路は`Program.max_twilight`経由で伝播し
  既存値との大きい方を書く。直接Program APIは既定0、
  明示指定時のみ反映（不正値はTH073）。分類変化は
  要求量>65,535のTH109化のみで、誤拒否増加なし・
  入口状態の仮定なし。
- 新規`modify/test_compiler40_k05.py` 67/67、旧期待追随は
  compiler35のZP2_0_point5ハッシュ1件のみ（理由コメント付き。
  twilight要求6がmaxpへ出る是正そのもの）。生成バイト変化は
  Zone0要求が正になる形の`maxTwilightPoints`とチェックサム
  のみで命令列不変、分類不変形4件はハッシュ一致。
- 仕様は変更履歴39追記のみ、条項新設なし、MUST行300・
  出現423不変。編集後仕様SHA-256
  `68748cba5cb08a9319939d918de45d3744ad96948f902f8b7b987041d336247d`。
- 残FAIL: 単独raw入口依存、入口未証明経路の単独ブロック、
  SROUND下/同点ODD・EVEN、ROUND/NROUND由来個数、
  非exact MUL/DIV、証明不能推移呼出may合流、到達不能
  入れ子ブロック入口証明、動的点番号と証明できないRP
  間接参照のZone0計上、tz_*最終値、注釈なし素通り
  （意図的維持、strict_typesあり）、型証明不能WS[]、
  保持上限超過、UNINTEGRATED 3件。maxZonesが要求0でも
  2である点は安全側過剰として残す。

## 系統B（`reports/compiler40-k08.md`）

- 共有なし同一節・行距離1–2層 主194/曖昧53を全件裁定した
  （主C52/D142、曖昧C8/D45、確定矛盾0件はこのスライス内
  のみ、義務矛盾不在は未証明）。根拠名指し機械照合欠落0、
  分割算術（主宇宙58,500・曖昧宇宙16,080、近接194＋
  遠方1,532＝同一節1,726等）とcompiler22分割カテゴリとの
  ペア単位一致を機械検証した。
- あわせてcompiler22同行層（主87/曖昧23、裁定済み）の
  Lean列挙を実施し、残FAIL「compiler22同行スライスLean
  列挙未実施」を解消した（マスク述語と`shares_no_token`の
  等価性を両宇宙全体で検証し不一致0件）。
- 生成器へ取り込み済み（`share_nothing_near_analysis`、
  生成時assert付き）。新規`ga-lean/test_compiler40_k08.py`
  18/18。系統Aの仕様編集でハッシュが移動したため現行仕様で
  生成表を再生成・syncし、条項527・曖昧70・全ペア集合は
  不変、生成器2件・syncの`--check` PASSを確認した。
- semantic71単体（8,430行）のLeanコンパイルはtimeout
  180秒で未完了・成功未確認。主Lean全体単一ファイルも
  未実施、義務矛盾不在は未証明。
- 残る未裁定層: 共有なし同一節・距離3以上 主1,532/曖昧338、
  共有なし異節 主46,086/曖昧12,741、素のマーカーなし義務、
  マーク付き曖昧形式の独立義務ペアリング、may/should
  ペアリング、df境界依存（既存スライス）。

## 統合回帰

- 統合回帰は`logs/compiler40-integration-regression.log`
  （前弾80スイート＋新規2スイート＝82スイート逐次、全て
  exit 0）。受け入れは PASS 31 / FAIL 0 / 全31件
  （分母は31件のみ、他スイートと合算しない）。
  UNINTEGRATEDのFAIL表示は維持されている。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体未測定・
  臨界集合完全性未証明、K05 tz_*最終値・注釈なし素通り・
  型証明不能WS[]・入口未証明経路等のMayLeak過剰近似・
  動的点番号Zone0計上・保持上限超過等、K06総命令数上限、
  K08義務矛盾不在未証明・未裁定層・df境界依存、
  semantic71現行版Leanコンパイル未確認・Lean全体未完、
  CFF/TTC/可変フォント未対応、serif系TH067、
  DSIG暗号検証なし、Python 3.10/3.11未検証、
  ライセンス未宣言。rc64凍結版は不変。
