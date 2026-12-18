# A01 GPOS順列等価性の検証（報告素材）

- 更新日: 2026-12-18
- 成果物: `kit/patched/test_a01_gpos.py`
- 実行: `cd kit/patched && python3 test_a01_gpos.py`（uharfbuzzが無い環境では監査venvのpythonへ自動で再実行。終了コード1、下記FAIL 5件のため）
- 結果: **23/28 チェック PASS、FAIL 5件**（参照モデル範囲）。FAIL 5件はいずれも「成り立たない主張をそのまま検査として書いたもの」で、実測で主張が偽であることを固定した記録である。テストの不具合ではない。
- 前提: `kit/patched/a01_a05_layout.py` と `reports/a01-a05-layout.md`。同報告でFAILとして残っていた「GPOS Lookup順列の一般等価性は未証明。コンパイラが選んでよい順序の条件が仕様に明記されていない」と「`loca`形式切替、`post`形式、GPOS/GSUBのScript/Featureレコード順序は未比較」を対象にした。
- 原本 `~/workspace/projects/truesharp/rc64-pre6/` は未変更（`reports/original-hashes.txt` のSHA-256照合OK）。外部出力なし。GA・凍結宣言はしない。acceptance見出しは変更しない。

## 方法

- 合成フォント: DejaVuSansからGSUB/`kern`を除き、GPOSを手組みの生バイト列（PairPos/SinglePos/CursivePos/MarkToBasePos/ExtensionPos）に差し替えた。入替の両フォントともLookupは同じ`kern`フィーチャに置き、フィーチャの索引列は `[0,1]` のままLookupの中身だけを入れ替えるので、変数はLookup位置だけである。
- 実フォント変種: `a01_a05_layout.py` の生sfntライタでDejaVuSansのテーブル／GPOS内部レコードだけを書き換えた（チェックサム再計算込み）。
- 整形は監査venvのuharfbuzz（HarfBuzz）。受理はFreeType、OTS 9.2.0、`modify_proto.open_input`／`resolve_glyph` で確認した。乱数文字列はシード固定（20261218）。

## (1) 非可換な反例 — ただし字義どおりの主張は偽（FAIL 2件）

### FAIL: PairPos+PairPos／SinglePos+PairPosのLookup順序入替では整形は変わらない

同一グリフ対 `A,V` に作用する2つのPairPos Lookup（XAdvance −100 と −50）を入れ替えても、Aのx_advanceは両順序とも **1251**（素の1401 −100 −50）で一致した。SinglePos（xPlacement +200、xAdvance +200）とPairPos（−100）の入替でも両順序とも `A=(x_advance 1501, x_offset 200)` で一致した。ランダムなSinglePos/PairPos Lookup対40件でも不一致0件。

理由は構造的である。PairPos/SinglePosのValueRecordは定数の加算デルタであり、適用先の選択はグリフID・クラス・LookupFlagだけで決まる。GPOSの位置調整はグリフIDを変えないので、選択集合もデルタも順序に依存せず、合計は可換になる（int16デルタ2件ではint32位置の溢れも起きない）。したがって「同一グリフ対に作用する2つのPairPos（またはSinglePos+PairPos）の順序入替で整形が変わる」という反例はHarfBuzzでは作れない。これを成功に見せず、FAILとして残す。

### 実在する反例（PASS 4件）

GPOS順列が一般に等価でないことは、別の場所で実証できた。

| 反例 | 実測 |
|---|---|
| PairPosサブテーブル順序（同一Lookup内、同一ペア `A,V` に −100 と −50） | Aのx_advance **1301 対 1351**。各位置で最初に一致したサブテーブルだけが適用され、合算されない（first-match-wins） |
| SinglePosサブテーブル順序（Coverage重複、+111 と +222） | Aのx_advance **1512 対 1623**。同じくfirst-match-wins |
| PairPos（`A,B` に −300）+ CursivePos のLookup入替 | PairPos→CursiveでAのx_advance **1400**、逆順で **1100**（素1401）。Cursive接続は出口アンカーからadvanceを書き直すため、先に適用したPairPosデルタが消える |
| SinglePos（結合アキュートのxPlacement +500）+ MarkToBasePos のLookup入替 | SinglePos→Markでマークのx_offset **−703**、逆順で **−203**。MarkToBaseはアンカーからオフセットを絶対値で設定するため、先のSinglePosデルタが消える |

つまり非可換性は「加算デルタ同士」ではなく、(a) 同一Lookup内のサブテーブル競合（first-match）、(b) 現在位置に依存してデルタが決まる接続系Lookup（Cursive/Mark系）との前後関係、に現れる。

## (2) 可換条件の実測（PASS）

| 条件 | 実測 |
|---|---|
| ペア集合が互いに素なPairPosチャンク4件（各60ペア、第一グリフはチャンク間で意図的に共有）のLookup順列24通り全て | 640文字列（対象ペア240件＋ランダム400件）で整形完全一致。2文字文字列は「素のadvance＋ペア値」の独立計算とも一致 |
| 同上を仕様§5.2.4形式のExtensionPos（LookupType 9）チャンクで | 順列24通り、640文字列で完全一致 |
| 単一PairPos Lookup 対 互いに素チャンクへの分割（`AVA` のような重なりペア） | 整形一致。分割自体も意味を変えない |
| Coverageが互いに素なPairPosサブテーブル3件の順列6通り全て | ランダム400文字列で完全一致 |
| Coverageは重なるがペア集合が互いに素なPairPosサブテーブル | 入替で不変。ペアが無ければ次のサブテーブルへ落ちる（fall-through）ため、Coverage重複だけでは競合しない |
| Coverageが互いに素なSinglePosサブテーブル | 入替で不変 |
| DejaVu実GPOS（mark/mkmk/kern、Lookup 16件）の逆順・回転＋Feature索引再マップ | 310文字列（結合マーク、アラビア文字、ヘブライ文字、タイ文字、濁点等を含む）で差分0。ただし標本範囲であり、このフォントのLookupが全文字列で可換である証明ではない |

仕様への含意: TrueSharp Standalone Profileが生成するGPOSは `kern` のPairPos/ExtensionPosチャンクのみで、ペアは互いに素である。したがって生成側ではLookup順序は自由に選んでよい（重なっていても加算で可換）。一方、Modify Profileで既存GPOSを保持・再構築する場合は一般のGPOSが相手であり、順列の自由は上表の可換条件を満たす範囲に限られる。§5.2の配置自由の文面には、少なくとも「サブテーブル競合（同一位置に一致し得るサブテーブル）の相対順序」と「接続系・文脈系Lookupと他Lookupの相対順序」は保持する、という条件を明記すべきである。

## (3) loca／post／Script・Featureレコード順序

### loca short/long切替: 両形式で表現できる範囲では不変（PASS）

DejaVuSansの69グリフサブセット（glyf 12,640B）で、同じglyfバイト列・同じオフセット列から `loca` short形式とlong形式を生書きで作り替えた。輪郭座標・複合グリフ構成・cmap・hmtx・ランダム200文字列の整形・FreeType受理・OTS受理・Modify受理はすべて一致した。

境界も実測した。DejaVuSans全体のglyfは557,508Bで、short形式の上限（オフセット/2がuint16に収まる131,070B）を超えるため、long→shortはこのフォントでは配置自由ではない。奇数オフセットのグリフがある場合もshort形式では表現できない（未構築、FAIL/未検証）。

### post形式: 整形は不変だが完全な意味論等価ではない（FAIL 1件）

DejaVuSansの `post` 2.0（62,052B）を3.0（32B、ヘッダのitalicAngle等は保持）に差し替えると、310文字列の整形・FreeType・OTSは不変だった。しかしグリフ名は失われる。fontToolsはcmapからAGL名を再構成するので `A` はどちらの形式でもGID 36に解決するが、グリフ順序の名前は **384/6,253件が異なり**、`.null` の名前解決はpost 2.0でGID 1、post 3.0では **TH071** になった（Unicode解決は両形式とも36）。

Modify Profileではグリフ名による解決が意味論の一部であるため、`post`形式は一般には自由な配置選択ではない。名前解決を使わない範囲（整形・描画）では不変、という限定付きでしか主張できない。

### GPOS Script/Feature/LangSysレコード順序

DejaVuのGPOSはScript 20件、Feature 9件（`kern`×2、`mark`×4、`mkmk`×3）で、各レコード列はタグ整列済みであることを確認した。

| 順列 | 実測 |
|---|---|
| Featureレコード逆順＋LangSys索引再マップ | 解決（Script/LangSys→Feature→Lookup）・310文字列の整形・FreeType・OTSすべて不変。ただしタグ整列は崩れる。OTS 9.2.0の `layout.cc` はScript/Feature列の非整列を警告のみとし、HarfBuzzはFeatureを線形走査するため通るが、外部規格適合の配置自由としては主張しない |
| Featureレコードを同タグ内だけで入替＋再マップ（整列保持） | 不変。これが整列を保つ順列である |
| LangSys内のfeatureIndices逆順 | 不変（単独でもFeature入替と複合でも） |
| Featureレコード逆順で再マップ**なし**（対照） | LangSysのFeature解決が変わる。再マップは配置変更の一部であり、無ければ等価でない |
| Scriptレコード逆順 | **FAIL: 310文字列中102件で整形が変化**。fontTools（線形走査）では解決は同一でOTSも受理するが、HarfBuzzはタグ整列を前提にScriptListを二分探索するため `latn` が見つからず、kern/markの適用が変わる。Scriptレコード順序は配置自由ではない |
| LangSysレコード逆順 | **FAIL: OTSが拒否**（`layout.cc` はLangSysレコードの非整列を hard fail する）。HarfBuzz整形は通常310文字列でも言語指定36組合せでも不変だったが、規格適合の範囲では順序は固定である |

Scriptタグ・LangSysタグは各列内で重複が無いため、整列を保つ非自明な順列は存在しない。Feature列だけは同タグ重複がある分だけ順列の余地がある。

## FAIL／未検証（成功に見せない分）

- **FAIL: 字義どおりのPairPos/SinglePos Lookup入替反例は存在しない**（上記2件）。加算デルタの可換性によるもので、一般のGPOS順列非等価性はサブテーブルfirst-matchと接続系Lookupで別途実証した。
- **FAIL: `post` 2.0→3.0は名前解決を含む完全な意味論等価ではない**（384/6,253名が変化、`.null` がTH071）。
- **FAIL: Scriptレコード順序・LangSysレコード順序は配置自由ではない**（HarfBuzz二分探索で整形変化102/310、OTS拒否）。
- 整形の証拠はHarfBuzz（監査venv uharfbuzz）のみ。DirectWrite/CoreTextでのLookup/サブテーブル適用順序は未測定（FAIL/未検証）。
- 可換条件の実測はPairPos/SinglePos/ExtensionPosと上記の接続系Lookupが範囲。Contextual/ChainedContext、MarkToLigature、MarkToMark、PairPos Format2（クラスベース）は順列を測っていない（FAIL/未検証）。
- `post` 1.0/2.5、post 2.0の名前文字列順序入替、GSUBのScript/Featureレコード順序は未測定（GPOSのみ）（FAIL/未検証）。
- `loca`切替は両形式で表現できる69グリフサブセットでの実測。奇数オフセット等でshort形式が表現できないケースは未構築（FAIL/未検証）。
- DejaVuのLookup順列不変性は310文字列の標本範囲であり、全文字列・全スクリプトでの可換性の証明ではない。

## 結論

A01の配置自由は、無条件の順列自由としては成り立たない。実測で境界が引けた範囲は次のとおりである。

1. 加算デルタのみのLookup（PairPos/SinglePos/ExtensionPos）同士は、ペアが重なっていても可換。互いに素なPairPosチャンク（仕様§5.2.4の生成形）の順序・分割は自由。
2. Coverageが互いに素なサブテーブル、ペア集合が互いに素なサブテーブルは順序自由。同一位置に一致し得るサブテーブルの相対順序は意味を持つ（first-match）。
3. 接続系Lookup（Cursive/MarkToBase等）と他Lookupの相対順序は意味を持つ。
4. Script/LangSysレコード順序はタグ整列で固定。Featureレコードは同タグ内の入替（＋再マップ）とLangSys内featureIndices順序が自由な範囲。
5. `loca` short/longは両形式で表現できる場合に限り自由。`post`形式は名前解決を意味論に含める限り自由ではない。

§5.2の配置自由の文面へは、この条件付けを明記することを推奨する。A01対応完了とは主張しない。acceptance見出しは盛らない。
