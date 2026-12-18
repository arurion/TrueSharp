# K06 when/stab 自動生成一致 着手報告（7.1.0-rc1）

日付: 2026-12-18
rc64凍結版は変更していない（凍結ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574` 不変確認）。
GA・完了宣言はしていない。K06は着手・第一弾であり、完了とは主張しない。

## 棚卸し結果（3系統プローブ）

意味論の中核は概ね仕様5.4/5.6.2どおりだった。when非in区間
（`< <= > >= ==`）・first-match・帯域分割DELTAP/SHPIX・警告
TH206/TH237/TH235/TH203・ゼロ変位、stab Discrete/Continuous ×
All/RandomSinglePoint の t≠0（ホスト注入、負時刻、k=1、
k=10^9+7、境界振幅±2^31級、例外軸マスク、glitch）は
FreeType両ビルドで仕様モデルと一致した（主プローブ109/109）。

その上で以下の不一致・素通りが見つかった。

### when
1. 先行ゼロMatchRange（`<016`、`in 09..56`）で未捕捉ValueError
クラッシュ（両経路）。仕様2.6.1は先行ゼロ10進解釈を明記。
2. 16進非in形式（`<0x10`等）が全てTH004誤拒否（両経路）。
3. ModifyでDELTAPスタックピーク誤推定（件数オペランド未消費で
残余累積）により広帯域when×3がTH073誤拒否。
4. EdgeRef昇格SHPIXが仕様5.4(5)の正規形（s_tmp事前格納＋
254頂点バッチ）でなく頂点ごと個別発行（両経路）。DELTAPも
1ペアずつで、300頂点×`in 9..56`がTH111拒否（127ペア
バッチなら受理されるはずのケース）。資源算定も未連動。
5. 括弧レシーバ `(chain).ShiftX(...)` がwhen内だけTH014。
6. 警告多重度が経路間で不一致（Modifyがsetで潰す）。

### stab
7. fullpath RandomSinglePoint生成がO(P)（約598B/点
Discrete、約1,224B/点Continuous）でP≥110/54でTH111。
仕様の「多頂点にはRandomSinglePoint推奨」と矛盾。
8. glyph命令長>32,767BでfontToolsの符号付きpack例外を
握り潰し、okのままfont_bytesが空になる。
9. Modify RandomSinglePointでexceptionsが完全に無視される
（例外あり/なしでバイト同一、t≠0でモデル不一致）。
10. Modify Continuous+RandomSinglePointはTH073未実装。
11. fullpath stab例外の別名lhsが生成時に黙って消える。
12. 直接Program APIの素通り（when重複区間二重変位・空区間
DoF算入・axis不正KeyError、stab interval非int・mask不正・
stab_host_time不正値・stab={}）。
13. select=All完走境界の実測はDiscrete P=138、Continuous
k=10 r=5で54、r=0で68、k=10^9+7で19。仕様目安
（143/54/20）はやや楽観的。

## 実装した修正

- when（fullpath＋Modify source変換）: 先行ゼロ10進解釈、
16進非in受理、括弧レシーバ受理（Phase3生成落ちも同時修正）、
DELTAP127ペアバッチ＋昇格SHPIX s_tmp/254バッチ＋peak/storage
算定連動。300頂点`in 9..56`は60,126B・peak255で受理。
- Modify生成: when正規形（when_code_pts、計画s_tmp、点展開と
when_edgeのバイト一致）、警告多重度保持、stackpeak DELTAP
件数popモデル、RSP例外適用、Continuous+RSP実装（旧点/新点
両補間、k=1は次ステップ計算なし）、直接API検証
（when区間/軸、stab辞書、stab_host_time）。
- fullpath stab: RSPを例外区間数依存O(1)化（P=1000でも
Discrete差分約556B/Continuous約1,090Bでほぼ一定）、
例外別名lhs正規化、巨大振幅ガード、default=0短絡均一化。
- 表合成: 命令長32,768〜65,535Bをuint16で合成可能化。
合成失敗は黙ってok+空にせずTH111で停止。Modify入力フォント
にのみ存在するグリフへのkerningはStandalone合成から除き
result.kerningには残す（integration4回帰で発見・修正）。
- 仕様5.6.2(3): select=All完走境界の実測値（138/54/68/19、
例外時は下がり得る）を明記。推定目安は保証値でない旨を維持。

## テスト・回帰

新規: test_k06_when 71/71、test_k06_stab 64/64、
modify/test_k06_modify 56/56、modify/test_k06_when_modify 32/32。
t≠0実機モデル照合（両FreeType）を含む。
関連回帰は逐次実行で全て終了コード0（fullpath系3件、
integration4 38/38、modify 74/74、stackpeak 55/55等）。

## 残FAIL・未完

- select=Allの総命令数上限自体は解消していない（FreeType
~1M命令の実行時停止。UNINTEGRATEDに実測境界付きで明記）。
例外多数時の完走境界は未測定。
- Continuous Storage算定 `max(20, 16+4P)` は仕様算定のまま
P依存（コード量O(1)でも確保量は増える）。算定見直しは
仕様判断として未実施。
- Modify when点展開の束ねは推定（連続する同条件の別PointRef
操作は1操作に束ねられ警告多重度がfullpathと不一致し得る）。
厳密化にはsource.pyの点集合op化が必要。
- peak算定は入口深度0基準で、先行asm残余深度d_cur加算は
未対応（asmリーク＋whenバッチ合算TH102を過小評価し得る）。
- fontTools読み戻しは命令長>32,767Bを誤解析する（FreeTypeは
正常）。fontTools側制限として残る。
- 合成失敗診断は専用コードがないためTH111に寄せている。
- 仕様5.6.2のP=0条項（RSPスキップ、glitch 0バイト）は
TH069で到達不能な死に条項。整理は未実施。
- v40インタプリタ、ppem変更時stab座標は未検証。
- 既存UNINTEGRATED 3件（型検査網羅性、select=All上限、
Modify表合成）はFAIL表示のまま。

K06は第一弾完了であり、完了とは主張しない。
