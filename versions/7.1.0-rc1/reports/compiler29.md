# コンパイラ第二十七弾 統合報告（2026-12-20）

K05 MayLeak表欠落の是正と、K08ゲート外表層共有
残余df12..16帯層の全件裁定を統合した。GA・凍結・
完了宣言ではない。UNINTEGRATED 3件ほか既知残FAILは
未解消（FAIL表示を維持）。rc64凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
の不変を照合した。

## K05 MayLeak表欠落是正（`reports/compiler29-residual.md`）

- 固定効果表（`tsc._RAW_FIXED`／複写
  `storage_plan._MAY_LEAK_FIXED`、171→176件）に
  SHC/SHZ (0x34-37, (1,0)) と S45ROUND (0x77, (1,0))
  を追加。均衡列でもMayLeak扱いで保護列・scratchが
  余分に入っていた保守的過剰近似を解消した。
- fullpath側の不整合も是正: S45ROUNDはニモニック
  欠落で名前形TH001／BYTE 0x77がTH115だった
  （4.4全ニモニック受理と矛盾）。SHC/SHZはloop個数
  pop解析で、SLOOP 2下のリーク形（純増+1）を受理し
  均衡形をTH115にしていた。是正後はリーク形TH115・
  均衡形受理・S45ROUND名前/BYTE形受理。
- loop/デルタ系は定数スタック＋loopレジスタの
  抽象解釈化。同一raw列内の定数SLOOP（k≥1）で確定
  するSHP/SHPIX(loop+1)/IP/ALIGNRP/FLIPPT、定数
  n≥0のDELTAP/DELTACを解決。分岐合流は両枝一致時
  のみ確定維持、畳み込みは厳密整数演算のみ
  （MUL/DIVは丸め実装依存のため畳まない）。
  入口loopは未知として保守維持（既存期待追随0件）。
- CINDEX/MINDEX動的添字は安全側是正: 定数・範囲内
  添字のみ自己完結とし他はMayLeak化（E09整合。
  従来は均衡な動的MINDEX列が非MayLeakだった）。
- 生成バイト実測（payloadハッシュ）: 保護列が外れる
  変化5件（SHC/SHZ/S45ROUND/定数SLOOP+SHP/定数
  DELTAP）、保護列が入る安全側変化1件（動的
  MINDEX）、分類不変形3件はハッシュ不変。
- 新規60/60 PASS、旧期待追随0件。仕様変更履歴28
  追加（条項新設なし、MUST行300・出現423不変）、
  modify-profile追随。
- 記録のみ: 入口loop依存・動的/範囲外個数・
  MUL/DIV由来個数の過剰近似、fullpath asm解析の
  ブロック間loop/ZP持ち越し未追跡。tz_*・注釈なし
  素通りは現裁定どおりFAIL維持。

## K08 df12..16帯層（`reports/compiler29-k08.md`）

- ゲート外表層共有残余のdf12..16帯層 主505／
  曖昧67を全件裁定し主C14/D491・曖昧C2/D65、
  確定矛盾0件（このスライス内のみ）。生成器へ
  取り込み済み、新規24/24 PASS。条項527・
  曖昧70は不変（系統A仕様編集は変更履歴1行のみで
  ペア集合の新規0／消滅0を機械確認、生成表差分は
  仕様ハッシュ行のみ。期待緩和なし）。
- semantic71単体（3,304行）はLean 4.22.0 `-j1`で
  exit 0・警告なし（18分05秒）。主Lean全体単一
  ファイルは未完。生成器・syncの`--check` PASS。
- 義務矛盾の不在は未証明。残未裁定は
  ゲート残余 主4,530／曖昧761、共有なし
  同一節1,726／391、異節46,086／12,741等。
  df境界依存も継続（次帯df17で主+277の跳ね）。

## 統合回帰

- 統合回帰は `logs/compiler29-integration-regression.log`
  （前弾58スイート＋新規2スイート＝60スイート
  逐次、全てexit 0）。受け入れは PASS 31 / FAIL 0 /
  全31件（他スイートと合算しない）。新規は
  `modify/test_compiler29_k05.py`（60/60）と
  `ga-lean/test_compiler29_k08.py`（24/24）。

## 残FAIL

- UNINTEGRATED 3件、K04性能保証なし・他書体
  未測定・臨界集合完全性未証明、K05 tz_*最終値・
  注釈なし素通り・型証明不能WS[]・入口loop依存等の
  MayLeak過剰近似・保持上限超過等、K06総命令数上限、
  K08義務矛盾不在未証明・未裁定層・df境界依存、
  Lean全体未完、CFF/TTC/可変フォント未対応、
  serif系TH067、DSIG暗号検証なし、Python 3.10/3.11
  未検証、ライセンス未宣言。rc64凍結版は不変。
