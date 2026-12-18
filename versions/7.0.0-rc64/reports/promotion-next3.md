# promotion-next3: 参照範囲10件から次近接3件を繰り上げ

対象: A01・A05・C07・D01・D03・E03・E06・E09・I06・I07。
次近接としてC07・D01・E09を実施し、3件ともG1–G7を満たすため「閉」へ繰り上げた。
残り7件は不足明記のうえ参照範囲のまま。GA・凍結宣言はしていない。

## 繰り上げ3件

### C07 Phase順序（新規53/53）
- Phase3内ソース順インターリーブを実装。従来scalar断片一括配置で動的Shift変位引数が黙って0だった穴を解消し、var/代入/compute/if/while/for/asm/呼出との順序、動的px引数、EdgeRef単回評価＋s_tmp＋254頂点バッチ、PointRef正規列、定数畳み込みのバイト同一を生成。compute/制御内Shift合法化、Checker追随（条件付きShiftはTH062、複数Shift加算でTH068にしない）。
- 属性生成は単一入口再確認、空白[PreserveNativeOutlines]単独のINSTCTRL誤出力を修正。
- stab後方ジャンプceil(P/16)を命令列復号で確定。コード量O(1)、Storage正規会計一致。総命令数境界を両ビルド実測（interval=10、r=5でP=52完走/56でerr139、r=0でP=68/72）。上限超過は仕様7.2(2)の定義済みランタイム停止であり完走とは主張しない。
- 詳細: reports/promotion-c07.md

### D01 再帰禁止TH019/名前解決（新規130/130）
- 事前実測で残件は名目以上に壊れていた: `return p + ;`受理、TH027/TH020/TH009素通り、関数値別名束縛素通り、**for内自己再帰がTH019でなくRecursionErrorクラッシュ**、宣言可視開始誤り、tape長さ式呼出がグラフ辺にならない等。
- EBNF全構文の再帰下降検証器をfullpath構文段へ追加（非終端77/77被覆、負例30件TH001・位置付き、>>分割含む）。名前解決・型検査（TH020/TH027/TH008/TH009/void伝播/関数値TH104等）を追加。仕様ドラフトへTopLevelItem/GlyphMember/ComputeStmt/WhenArm終端/呼出グラフ辺規則を明記。
- TH019全経路（直接・間接・Dead・入口・制御・for・添字・cast・tape長さ・when・tokens・別名・シャドーイング・文字列/コメント除外・asm CALL）を単一入口確認。主張範囲は再帰・名前解決・文法に限定し、フル型推論・全診断完全検証はK05次版送りのままFAIL残置。
- 詳細: reports/promotion-d01.md

### E09 短絡/MayLeakAsm合流TH115（新規82/82）
- 未知効果を一意化: 文レベルasmは静的確定の純増減0・アンダーフローなしのみ受理。復号不能BYTE、絶対CALL/LOOPCALL（定数IDでも宛先署名がソース確定しないため含む。従来のヘルパID同一視は廃止）、非定数・範囲外のSLOOP/DELTAP/DELTAC、IF合流不一致、ジャンプ/FDEF/IDEF等、非定数CINDEX/MINDEXはすべてTH115。唯一の例外はModify絶対CALL/LOOPCALLでTH073。
- SHPIXポップ数loop+1修正（従来固定2は誤り）、コメント内asmへのGS誤発行修正、UNINTEGRATEDからasm項目削除（残4件）。
- GS復元42B RestoreDefaultGSの配置（グリフPhase3出口・prep末尾・asm関数入口/出口、早期return含む）を単一入口確認。MayLeakAsmリーク許容の一般意味論は主張せず、リークはTH115拒否側に一意化。
- 詳細: reports/promotion-e09.md

## 据え置き7件（不足明記）

- A01: 同一著者系統であり独立第三者実装ではない。GPOS Lookup順列の一般等価性未証明。テスト追加で代替できない。
- A05: 正規算定値がキット実物1実装に基づき、別実装が超える可能性と65535境界保証が未証明。実ヘルパ二サイズ生成・実機実行未実施。
- D03: ftruncnt32ネイティブi386実行未確認（qemuのみ、seccompでSIGSYS）。
- E03: 動的WSが禁止スロットへ着地する場合は保証対象外・未定義で防げない。
- E06: 別実装が正規値を超えない境界保証未証明（FAIL残）。
- I06: T07/T08通常PASS化未完。D03の不足に依存。
- I07: H03–H06/H08通常PASS化未完。

## 統合時再実行・台帳

- test_promotion_c07 53/53、test_promotion_d01 130/130、test_promotion_e09 82/82を逐次再実行し緑。
- acceptance PASS 24／参照モデル範囲7／FAIL 0／全31件不変、本件ケースは算入なし。
- 原本3ファイルSHA-256記録値一致、外部出力なし。
- 台帳: P0 閉53／参照範囲7／FAIL残1（J04）、全体96件 閉60／参照13／FAIL11／次版送り12。96行・ID重複なし機械照合。第20段階を追記。
- 凍結ゲートは閉じていない。GA・凍結宣言はしていない。
