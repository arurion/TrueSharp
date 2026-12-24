"""K08 compiler105 system 4: may/should x mustNot share-nothing
pairs (2254) re-tiered, tiers L1-L3 (827 pairs) adjudicated
(reports/compiler105-k08-mayshould.md).

Population: live (mention/historical excluded) may 11 / should 5 /
mustNot 180 clauses from ex.extract; share-nothing is
ex.shares_no_token (no shared surface token, backtick object
token or thEmit code): may x mustNot 1556 of 1980, should x
mustNot 698 of 900, total 2254 (shared 626 adjudicated in
compiler103).  Re-tiering is a first-match partition, in order:
L1 same section (sec_idx equal) 126; L2 explicit cross-reference
(a section-number reference in one segment naming the other
clause's section or a subsection of it -- references extracted
by regex and restricted to real section names, so version
numbers such as 7.1.0 do not count -- or a shared TH code in
th_emit union th_mention) 4; L3 subject-lexicon overlap
(subject_mask intersection) or same two-level section prefix
697 (subject only 474, section only 203, both 20); L4 same
chapter (one-level prefix) 395; L5 residual 1032.  Counts are
may/should = L1 41/85, L2 4/0, L3 427/270, L4 297/98,
L5 787/245; total 2254 = 1556 + 698, disjoint and exhaustive
by construction and pinned below.  Tiering is a priority order,
not a verdict.

Adjudicated here: L1-L3, 827 pairs (may 472 + should 355),
all 16 may/should clauses, 162 distinct mustNot clauses, in
deterministic order (modality rank may=0/should=1, left clause
index, mustNot clause index).  Criteria as fixed in
compiler103: C = confirmed contradiction (same actor, same
condition, same object; the very act a may permits is
prohibited by a mustNot with no exception/priority rule; for
should, a same-scope collision where following the
recommendation necessarily violates the mustNot is also C).
T = normative tension (not a strict contradiction, e.g. a
should recommending a prohibited act in the same scope, but
tension remains, including avoidable tension).
D = no contradiction (object/condition/stage differ, or an
exception/priority rule separates them).
H = held (undecidable from the text).
Every pair was read; rationale groups are in GROUPS, each
mustNot clause is glossed once in GLOSS, and coverage is
mechanically checked for exact partition with zero
omission/duplication.  Result in L1-L3 only:
C 0, T 0, D 827, H 0.  L4 (395) and L5 (1032) remain
unadjudicated; absence of obligation contradictions is NOT
proven.  No GA / freeze / completion declaration.
Spec SHA-256 eaf1beecdcdb4d20e22b9123e33225e2896ec6c02e7bf1ddb28e20ecb48ca673.
"""

import collections
import hashlib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex

SPEC_SHA256 = "3ac8cdc062100101949b887619a27c270ea21a4970867801781ceb60d774245c"

# Short gloss per adjudicated mustNot clause (162 distinct).
GLOSS = {
    0: '再帰呼出禁止TH019', 2: '物理上限の黙った切捨て禁止',
    5: '輪郭入力の推測補完禁止', 10: 'onCurve省略をon-curveとみなす禁止',
    11: '輪郭項目不正への推測診断禁止', 24: '保護識別子の宣言禁止',
    33: '幾何メタオブジェクトの実行時格納禁止', 34: '中間構造の単独評価・束縛禁止',
    40: 'tape型注釈・tape単独評価禁止', 44: 'tape宣言スコープ禁止TH045',
    46: 'tape要素型の単位型・bool禁止TH104', 55: 'Safeアクセス方式の実装間切替禁止',
    59: '不適合型比較禁止TH023', 60: '単位型と非0スカラー比較禁止TH038',
    61: 'bool算術・ビット演算禁止TH104', 73: '動的インデックスへのTH044送出禁止',
    80: '必須静的解析範囲の漏れ・範囲外根拠診断禁止', 81: '必須静的解析範囲の漏れ・範囲外根拠診断禁止',
    82: '非0/1値の通常意味論への波及禁止', 84: '通常コードでの非0/1生成禁止',
    86: '冪等重複へのTH203送出禁止', 87: 'Phase3動的変位とInterpolateBetween競合TH062',
    92: '浮動小数点丸めで順序・同点・重なり判定を変える禁止', 94: '同座標頂点群を引き裂く整列禁止',
    95: '座標一致だけで頂点を統合する禁止', 96: '弦多角形による材料判定禁止',
    97: '曲線区間候補の切り詰め禁止', 99: '原座標不一致を理由に構成頂点集合を変える禁止',
    101: '重なり率1/2未満・対向距離0以下の候補化禁止', 102: '同一区間候補辺同士の対形成禁止',
    103: '所属区間集合が交わる候補辺同士の対形成禁止', 104: '構成頂点集合が交わる候補辺同士の対形成禁止',
    105: '除外対による遠い対向候補の対形成妨害禁止', 106: '対の両境界間の頂点共有禁止',
    108: '平均座標最小でない高位辺との候補化禁止', 109: '同順位高位辺の走査順絞り込み禁止',
    111: '近似で被覆率結論を変える禁止', 113: '数値近似誤差でしきい値結論を変える禁止',
    114: '空隙・空洞を挟む対の候補化禁止', 115: '確定数値の変更禁止',
    116: '確定数値の変更禁止', 119: '区間重なり単純和でovを膨らませる禁止',
    121: '同点候補の追加キー選択禁止', 123: '使用メンバー一致時のTH067化禁止',
    124: '未使用側選択結果の生成使用禁止', 126: 'ペア束縛別名自体の同点判定禁止',
    127: 'Outerを常に左境界とする禁止', 128: '材料側等による候補の一部選択禁止',
    129: 'Baseline/CapHeight複数辺を理由とするTH067送出禁止', 130: 'バッチ分割境界による意味論変更禁止',
    134: '浮動小数点近似で抽出結論を変える禁止', 135: '作業量上限で受理可否・診断を変える禁止',
    138: '生成段再抽出で結果を変える禁止', 139: 'curve_extremeの経路別意味論禁止',
    140: '平坦片の自己同点競合禁止', 141: '候補走査順依存禁止',
    142: '浮動小数点近似で被覆率結論を変える禁止', 143: '追加許容誤差の付加禁止',
    145: '許容誤差で同点・境界を変える禁止', 147: '推定値の近さだけでundeterminedとする禁止',
    149: '結果を変えないundetermined対の診断理由化禁止', 150: '帯幅規範値の変更禁止',
    152: '表現の勝手な正規化禁止', 153: 'TH004とTH067の混同禁止',
    155: '由来メタデータ喪失禁止', 156: 'エイリアス経由で軸推論・Phase・診断優先を変える禁止',
    158: '静的拘束競合へのTH203使用禁止', 159: '別ペアConstrainToを理由とするAlignToGrid統合省略禁止',
    163: '非代表点0時のSLOOP/SHP出力禁止', 168: '軸跨ぎ参照の輪のTH064化禁止',
    169: '退化拘束・自己参照のTH055化け禁止', 170: '範囲外raw_ptの拘束述語救済禁止',
    171: 'val再代入禁止TH009', 173: 'シャドーイング禁止TH011',
    175: '暗黙真偽値解釈禁止TH107', 178: 'return整合性違反禁止TH021',
    181: '資源診断対象外との混同禁止', 182: 'シャドーイング可否の文脈変更禁止',
    184: 'unsafeフラグの呼出先・グリフ境界越え自動継承禁止', 186: '輪郭数0グリフの抽出省略素通り禁止',
    187: '本体走査外文法位置での名前解決省略禁止', 197: 'tokens/prep/fpgm/kerning・metrics重複宣言禁止TH050',
    211: 'パス依存スタック深度の黙った残置禁止', 212: '効果不確定時の生成継続・未定義動作逃避禁止TH115',
    220: 'Standalone固定値のModify入力への自動適用禁止', 222: '物理配置選択で受理可否・資源診断・意味論を変える禁止',
    223: '列挙外の順序・形式変更禁止', 225: 'GPOS/GSUB Lookup順序変更禁止',
    226: '保持GPOS/GSUBのLookup順序含む変更禁止', 227: 'グローバルtapeとグリフtapeのスロット重ね禁止',
    229: '任意方式で受理可否・資源判定を変える禁止', 231: '小さい実生成を理由とする上限超過受理禁止',
    232: '上限以下プログラムへの資源診断送出禁止', 233: '上限超過フォントの黙った出力禁止',
    267: 'トップレベル宣言内幾何記述禁止TH022', 269: 'ConstrainTo引数へのConstToken禁止TH036',
    272: 'ゼロ幅グリフへのTH201送出禁止', 281: '.notdefのcmapマッピング禁止',
    284: 'U+FFFFのcmap格納禁止', 295: '代替命令列の任意実装選択禁止',
    298: 'TH069をTH073へ潰す禁止', 300: 'TH068同時成立時のTH002報告禁止',
    304: '静的操作のcompute・制御構文内配置禁止TH056', 306: '非代表点0時のSLOOP/SHP出力禁止',
    318: 'MIRP/MDRPフラグ0x00形式（丸め・最小距離ビット残置禁止）', 330: 'SHPIX変位量のインラインプッシュ禁止',
    333: '解析方法でS・診断を変える禁止', 337: '区間解析でUnknown分類・L=G・ガードを変える禁止',
    339: 'ガードでTH116を回避する禁止', 343: '部分復元最適化で復元列・算入を変える禁止',
    344: 'asm前後のシャドウ再保存・大域復元禁止', 350: 'シャドーイング全面禁止',
    357: 'TH019位置の走査順・宣言順変更禁止', 358: '再帰呼出全面禁止',
    368: '受け入れテストで未実装・不一致を成功扱いする禁止', 372: 'prep/fpgm・トップレベルでの幾何・when・stab禁止TH022',
    376: '複合グリフ輪郭点への暗黙アクセス禁止', 382: '複合グリフ直接幾何・when・stab禁止TH032',
    383: 'compose前幾何の単純グリフ扱い禁止TH032', 385: '呼出側への同一ガード二重合成禁止',
    387: 'unsafe外通常コードへのガード省略波及禁止', 413: 'stab例外アームを黙って落とす禁止',
    416: 'Continuous変位場全体のStorage保持禁止', 417: 'stab確保量と他ローカル・tapeの重ね禁止',
    419: 'Modify処理への§5.2固定値適用禁止', 420: 'Modify処理への§5.2固定値適用禁止',
    422: 'Modify導入による予約語・EBNF・診断優先順位変更禁止', 423: 'Modify導入による予約語・EBNF・診断優先順位変更禁止',
    424: 'tz階層ゼロ初期化の後方ジャンプ・ループ列代替禁止等', 427: '黙って変換して壊れたフォントを出力する禁止',
    428: '黙って変換して壊れたフォントを出力する禁止', 429: '実署名DSIGの保持出力・黙った除去禁止TH070',
    444: 'unitsPerEm・元メタデータの固定値上書き禁止', 445: 'unitsPerEm・元メタデータの固定値上書き禁止',
    447: 'Phantom Pointsの算定・Contour・抽出への算入禁止', 450: '黙って旧参照を壊す禁止',
    451: '黙って旧参照を壊す禁止', 458: '渡された関数へのDead関数除外適用禁止',
    460: '型不明をintと決め付ける禁止', 463: '注釈の有無で生成バイト列を変える禁止',
    467: '既存コード参照先の変更禁止', 468: '既存コード参照先の変更禁止',
    472: 'GS初期化列バイト列の実装間変更禁止', 473: 'GS初期化列バイト列の実装間変更禁止',
    479: '再配置先と他用途の重ね禁止', 482: 'SCVTCI値依存によるcut-in回避禁止',
    485: 'maxp既存値より小さくする禁止（Keep時）', 486: '輪郭数0グリフ生成命令の保存・算入禁止',
    488: '入力ファイルの書き換え禁止', 489: '入力ファイルの書き換え禁止',
    491: '失敗時の部分出力残置禁止', 492: '失敗時の部分出力残置禁止',
    494: '未検証手段の合格扱い禁止', 495: '未検証手段の合格扱い禁止',
    496: '輪郭項目不正のTH004/TH067化け禁止', 501: '致命的エラー時の出力生成禁止',
    503: '予約コードTH114送出禁止', 505: '登録表と本文の食い違いを残した凍結禁止',
    507: '実行時エラーの通常完了扱い禁止', 508: '無限ループ・上限超過の正常計算根拠化禁止',
    511: '浮動小数点推定誤差で曲線材料判定結論を変える禁止', 514: '壊れたフォント・部分出力の生成禁止',
}

# group id -> (left clause index, mustNot clause indices,
# verdict, rationale).  The gloss enumeration for a group is
# composed from GLOSS by group_text().
GROUPS = {
    '53a': (53, [40, 44, 46], 'D',
        '近接候補群。may53は添字が範囲内であることを静的に証明できる場合に限りSafeクランプ省略を許可する。tape型注釈・単独評価、tape宣言スコープ、tape要素型の各禁止は宣言・型の規則であり、証明付き省略はそれらを解除しない。'),
    '131a': (131, [94, 96, 102, 103, 104, 105, 106, 113, 119, 126, 127, 128, 129, 130, 142, 145, 153, 155, 156, 158, 159, 168, 169, 170], 'D',
        '近接候補群（同節）。may131の高速化は結果（候補・構成頂点・代表点・診断）が数学的定義と一致する場合に限られ、同節の抽出定義・同点・診断・メタデータの各限定はその一致条件の内側で守られるべきもので、高速化はこれらに反する結果変更を許可しない。'),
    '131b': (131, [11, 181, 222, 298, 343, 422, 423, 503, 505], 'D',
        '診断・実装間一致の群。推測診断、資源診断との混同、配置選択による受理・意味論変更、TH069のTH073化、部分復元最適化、予約語・診断優先順位変更、予約コード送出、登録表食い違い凍結はいずれも内部高速化の対象ではなく、結果一致条件は診断コード・受理可否の変更を許可しない。'),
    '131c': (131, [0, 5, 10, 34, 44, 46, 59, 60, 61, 87, 171, 173, 175, 182, 184, 186, 197, 227, 267, 269, 284, 304, 330, 339, 350, 372, 376, 382, 383, 416, 417, 429, 447, 486, 514], 'D',
        '言語・型・スコープ・文脈幾何・生成・出力の群。再帰、輪郭推測、型・比較、宣言・シャドーイング、文脈幾何禁止、生成形式、Modify保持・出力規則は対象・段階が異なり、抽出内部計算の高速化はこれらの行為を許可しない。'),
    '431a': (431, [427, 428, 429, 488, 489, 494, 495], 'D',
        '近接候補群。may431はチェックサム不一致のみで構造が読める場合に設定プロファイルの明示許可がある場合に限り継続を許可し、出力チェックサム再計算を伴う。壊れたフォントの黙った出力とは明示許可と「不一致のみ」条件で切り分けられ、実署名DSIGはTH070の明示規定が優先し継続許可はDSIG保持を許可しない。入力書換えは行わず、明示許可継続は未検証を合格と扱うことでもない。'),
    '431b': (431, [424, 444, 445, 447, 450, 451, 458, 460, 463, 467, 468, 472, 473, 479, 482, 485, 486], 'D',
        'Modify不変性の群。固定値適用、メタデータ上書き、Phantom算入、旧参照破壊、型決め付け、注釈による生成変更、参照先変更、初期化列変更、再配置重ね、cut-in回避、maxp縮小、輪郭数0算入等は継続許可の範囲外であり、構造不正が混ざれば「不一致のみ」条件を満たさない。'),
    '443a': (443, [444, 445, 485, 486], 'D',
        '近接候補群。may443は意味論的保持テーブルの再構築を5.7.5.2・5.7.8の規則で許可し、無変更グリフの輪郭・メトリクス・グリフ名保持を条件とする。unitsPerEm・元メタデータの固定値上書きは許可範囲外であり、maxp縮小禁止と輪郭数0算入禁止は参照先規則自体の制約として再構築に適用される。'),
    '443b': (443, [419, 420, 422, 423, 424, 447, 450, 451, 458, 460, 463, 467, 468, 472, 473, 479, 482], 'D',
        'Modify規則の群。§5.2固定値適用、予約語等変更、tz代替、Phantom算入、旧参照破壊、Dead除外、型決め付け、注釈による生成変更、参照先変更、初期化列変更、再配置重ね、cut-in回避はテーブル再構築の許可とは対象が異なる。'),
    '443c': (443, [427, 428, 429, 488, 489, 491, 492, 494, 495], 'D',
        '出力・入力の群。壊れた出力、DSIG保持、入力書換え、部分出力残置、未検証合格扱いは再構築許可が解除するものではない。'),
    '452a': (452, [427, 428, 450, 451, 494, 495], 'D',
        '近接候補群。may452は保持コード検査の全条件（CALL/CVT/WS・RS等の不在証明）を満たす場合に限り受理を許可し、証明不能・条件不充足はTH073で止まる。旧参照を黙って壊すこと、壊れたフォント出力、未検証の合格扱いのいずれも許可せず、同方向の限定である。'),
    '452b': (452, [419, 420, 422, 423, 424, 444, 445, 447, 458, 460, 463, 472, 473, 479, 482, 485, 488, 489], 'D',
        'Modify規則・出力の群。固定値適用、予約語等変更、メタデータ上書き、Phantom算入、Dead除外、型決め付け、注釈による生成変更、初期化列変更、再配置重ね、cut-in回避、maxp縮小、輪郭数0算入、入力書換えは受理条件とは対象が異なり、受理はこれらを免除しない。'),
    '453a': (453, [298, 450, 451], 'D',
        '近接候補群。may453は到達可能性を解析せず到達不能コード内の参照でもTH073としてよいとする保守的許可である。旧参照を黙って壊すのではなく診断で止める同方向の規定であり、TH069をTH073へ潰す禁止とは診断の発生源が異なり、同一操作ではTH069優先が明記されている。'),
    '453b': (453, [55, 212, 232, 272, 300, 333, 496, 501, 505, 507], 'D',
        '診断確定の群。Safe方式切替、効果不確定時の生成継続、資源・別診断の送出・抑制、解析方法による診断変更、診断化け、出力生成、通常完了扱いに対し、本許可は列挙された保守的TH073化そのものであり、他の診断コード・受理可否・抽出結果を変更しない。'),
    '453c': (453, [0, 11, 44, 46, 59, 60, 61, 73, 86, 87, 109, 121, 123, 124, 129, 135, 141, 149, 152, 156, 158, 169, 170, 171, 173, 175, 178, 181, 182, 197, 267, 269, 304, 306, 339, 383, 413, 419, 420, 422, 423, 424, 427, 428, 429, 444, 445, 447, 460, 463, 472, 473, 479, 482, 485, 486, 488, 489, 491, 492, 494, 495], 'D',
        '抽出・言語・型・Modify規則の群。同点処理、走査順、型・比較、宣言・シャドーイング、文脈幾何、生成形式、Modify不変性・出力規則は対象・段階が異なり、保守的TH073化はこれらの行為を許可しない。'),
    '454a': (454, [298, 450, 451], 'D',
        '近接候補群。may454は孤立参照TH073時に原因保持コードを全件列挙して診断へ添付する許可であり、旧参照を壊さず、TH069をTH073へ潰すものでもない。列挙は診断への情報追加に限られる。'),
    '454b': (454, [2, 231, 295, 339, 385, 505], 'D',
        '上限・生成方式の群。物理上限切捨て、上限超過受理、代替命令列の任意選択、ガードによるTH116回避・二重合成、登録表食い違い凍結に対し、原因列挙は受理可否・生成方式・資源判定を変更しない。'),
    '454c': (454, [0, 5, 10, 34, 46, 59, 60, 61, 87, 94, 95, 99, 102, 104, 106, 113, 114, 126, 127, 128, 129, 138, 140, 156, 158, 159, 169, 170, 171, 175, 181, 182, 269, 330, 419, 420, 422, 423, 424, 427, 428, 444, 445, 458, 460, 463, 472, 473, 479, 482, 485, 488, 489, 494, 495], 'D',
        '抽出・言語・型・Modify規則の群。抽出定義、型・比較、宣言・シャドーイング、文脈幾何・生成形式、Modify不変性・出力規則は対象・段階が異なり、診断への列挙添付はこれらを変更しない。'),
    '455a': (455, [222, 231, 232, 233, 450, 451], 'D',
        '近接候補群。may455は設定の明示オプトインがあり原因が全てreplace非対象グリフの場合に限り、それらを空操作対象として自動追加し既存命令を除去する許可で、除去報告を伴い、グリフ除去で解消できない原因が混ざれば部分除去せずTH073とする。旧参照の黙った破壊ではなく列挙された明示的例外であり、配置選択による受理変更・資源判定の免除でもない（結果プログラムにも資源規則が適用される）。'),
    '455b': (455, [2, 211, 295, 385, 416], 'D',
        '上限・生成の群。物理上限切捨て、パス依存深度残置、代替命令列任意選択、ガード二重合成、Continuous保持に対し、自動除去は生成コードの深度・形式・確保規則を免除しない。'),
    '455c': (455, [5, 10, 33, 34, 59, 84, 94, 95, 99, 102, 104, 106, 113, 114, 126, 127, 128, 129, 138, 140, 149, 152, 159, 173, 330, 419, 420, 422, 423, 424, 427, 428, 444, 445, 458, 460, 467, 468, 472, 473, 479, 482, 485, 488, 489, 494, 495], 'D',
        '抽出・言語・型・Modify規則の群。幾何ハンドル格納、中間構造評価、抽出定義、型・宣言、文脈・生成形式、Modify不変性・出力規則は対象・段階が異なり、明示オプトイン除去はこれらの行為を許可しない。'),
    '474a': (474, [220, 419, 420, 424, 479], 'D',
        '近接候補群。may474はstab使用かつ既存maxStorage==0（既存コードがStorageを使わない保証）場合に限りスロット0をSTORAGE_HOST_TIMEとして使う許可である。再配置先重ね禁止は再配置（476）の制約であり本許可は再配置ではない。Standalone固定値・§5.2固定値の自動適用でもなく、保証条件付きの列挙された例外である。'),
    '474b': (474, [24, 33, 40, 44, 59, 173, 197, 225, 226, 267, 281, 284, 304, 427, 428, 429, 444, 445, 447, 450, 451, 458, 460, 463, 472, 473, 482, 485, 486, 488, 489, 494, 495, 514], 'D',
        '言語・文脈・Modify規則の群。保護識別子、幾何ハンドル格納、tape宣言・型、シャドーイング、重複宣言、GPOS順序、文脈幾何、cmap、Modify不変性・出力規則は対象が異なり、スロット0使用はこれらを解除しない。'),
    '476a': (476, [220, 222, 229, 231, 232, 233, 479], 'D',
        '近接候補群。may476は設定明示時に限りSTORAGE_HOST_TIMEをBaseStorage以降の専用スロットへ再配置する許可で、再配置先はTrue#割当範囲先頭に確保し他用途と重ねないこと、ホスト責任とレポート明記が条件である。同節の重ね禁止は本許可の制約として同方向であり、任意方式による判定変更・資源判定免除・上限超過受理・上限以下への資源診断・上限超過出力のいずれでもない。'),
    '476b': (476, [2, 211, 295, 343, 385, 387, 416], 'D',
        '上限・生成の群。物理上限切捨て、パス依存深度、代替命令列、部分復元最適化、ガード二重合成・省略波及、Continuous保持に対し、再配置は生成・確保規則を免除しない。'),
    '476c': (476, [24, 33, 40, 44, 59, 84, 102, 138, 173, 187, 197, 225, 267, 281, 284, 304, 350, 372, 382, 383, 419, 420, 422, 423, 424, 427, 428, 429, 444, 445, 447, 450, 451, 458, 460, 463, 467, 468, 472, 473, 482, 485, 486, 494, 495, 514], 'D',
        '言語・文脈・Modify規則の群。保護識別子、幾何ハンドル格納、tape・型・名前解決、宣言・シャドーイング、GPOS順序、文脈幾何、cmap、Modify不変性・出力規則は対象が異なり、明示再配置はこれらを解除しない。'),
    '487a': (487, [444, 445, 463, 485, 486], 'D',
        '近接候補群。may487はhead.indexToLocFormatを出力サイズに応じて選択する許可である。maxp縮小、輪郭数0算入、unitsPerEm・元メタデータ上書き、注釈有無による生成バイト変更のいずれでもなく、シリアライザの形式選択に限られる。'),
    '487b': (487, [419, 420, 422, 423, 424, 447, 450, 451, 458, 460, 467, 468, 472, 473, 479, 482, 488, 489, 491, 492, 494, 495], 'D',
        'Modify規則・出力の群。固定値適用、予約語等変更、tz代替、Phantom算入、旧参照破壊、Dead除外、型決め付け、参照先変更、初期化列変更、再配置重ね、cut-in回避、入力書換え、部分出力残置、未検証合格扱いは形式選択とは対象が異なる。'),
    '136a': (136, [135, 138, 153, 155, 156, 158, 159, 168, 169, 376, 486], 'D',
        '近接候補群。should136は候補を黙って切り捨てるのではなくContour[i].Extremesやraw_ptによる明示指定へ誘導する診断推奨である。作業量による診断変更、生成段再抽出、TH004/TH067混同、メタデータ喪失・エイリアスによる優先変更、拘束競合診断、複合グリフ暗黙アクセス、輪郭数0算入のいずれも推奨せず、誘導は合法な文脈・対象を前提とする。禁止行為そのものの推奨ではないためTともしない。'),
    '136b': (136, [5, 10, 11, 44, 59, 87, 92, 94, 95, 96, 99, 102, 103, 104, 105, 106, 111, 113, 115, 116, 119, 126, 127, 128, 129, 130, 139, 142, 143, 145, 150, 184, 186, 197, 227, 284, 304, 330, 343, 350, 368, 416, 417, 514], 'D',
        '抽出定義・言語・生成の群。同節の抽出定義・同点・しきい値の各限定は誘導文追加で変更されず、型・宣言・スコープ・文脈・生成・出力規則とも対象・段階が異なる。'),
    '154a': (154, [153, 163, 168, 169, 298, 413, 496], 'D',
        '近接候補群。should154はTH004/TH067診断に明示指定への誘導を含める推奨である。TH004/TH067混同、SHP出力形式、軸跨ぎ・退化拘束診断、TH069のTH073化、例外アーム脱落、輪郭項目不正の診断化けのいずれも推奨せず、誘導は確定した診断への文面追加に限られる。Tともしない。'),
    '154b': (154, [80, 81, 138, 212, 222, 223, 231, 233, 501, 503, 505, 507], 'D',
        '診断確定・実装間一致の群。必須静的解析範囲、再抽出による結果変更、効果不確定時の生成継続、配置・列挙外形式変更、資源判定、出力生成、予約コード、登録表食い違い、通常完了扱いに対し、誘導追加は診断コード・受理可否・抽出結果を変更しない。'),
    '154c': (154, [0, 2, 5, 10, 33, 46, 59, 60, 61, 73, 84, 87, 92, 94, 95, 96, 97, 99, 101, 102, 103, 104, 105, 106, 108, 109, 111, 113, 114, 115, 116, 119, 121, 123, 124, 126, 127, 128, 129, 130, 134, 139, 140, 141, 142, 143, 145, 147, 150, 155, 156, 158, 159, 171, 175, 178, 181, 182, 211, 269, 295, 306, 318, 330, 339, 358, 385, 416, 422, 423, 429, 463, 479], 'D',
        '抽出定義・言語・型・生成の群。同節の抽出定義・同点・しきい値、型・比較・宣言・シャドーイング、文脈幾何・生成形式、Modify・出力規則は対象・段階が異なり、診断誘導はこれらの行為を推奨しない。'),
    '296a': (296, [295, 298, 429, 463], 'D',
        '近接候補群。should296は空白グリフで計算結果を使いたい場合に有輪郭グリフ・prep・明示的対象を持つ別グリフへ移すようTH069診断で誘導する推奨である。代替命令列の任意選択でもTH069をTH073へ潰すことでもなく、注釈による生成変更やDSIG保持も推奨しない。移行先は計算の性質に応じた合法な対象が前提であり、Tともしない。'),
    '296b': (296, [80, 81, 138, 222, 231, 233, 503, 505], 'D',
        '診断確定・実装間一致の群。必須静的解析範囲、再抽出による結果変更、配置による受理変更、資源判定、予約コード、登録表食い違いに対し、誘導は診断コード・受理可否を変更しない。'),
    '296c': (296, [0, 2, 10, 33, 34, 46, 59, 60, 61, 84, 87, 94, 95, 99, 102, 104, 106, 109, 113, 114, 126, 127, 128, 129, 140, 156, 158, 159, 169, 170, 171, 175, 181, 182, 211, 269, 339, 385, 416, 422, 423, 479], 'D',
        '抽出・言語・型・生成の群。抽出定義・同点、幾何ハンドル格納、中間構造評価、型・比較・宣言・シャドーイング、文脈・生成形式、Modify規則は対象・段階が異なり、移行誘導は移行先でもこれらの規則を満たすことが前提である。'),
    '375a': (375, [295, 298, 337, 344, 357, 387, 413, 496, 501, 503, 505, 507], 'D',
        '近接候補群。should375は複合グリフ使用時のTH032診断でコンポーネント側単純グリフへヒント付与するよう誘導する推奨であり、禁止の回避先そのもので同方向である。代替命令列選択、TH069のTH073化、区間解析による分類変更、asm退避・復元、TH019位置変更、ガード省略波及、例外アーム脱落、診断化け、出力生成、予約コード、登録表食い違い、通常完了扱いのいずれも推奨しない。Tともしない。'),
    '375b': (375, [80, 81, 138, 141, 212, 222, 223, 231, 233], 'D',
        '診断確定・実装間一致の群。必須静的解析範囲、再抽出・走査順による結果変更、効果不確定時の生成継続、配置・列挙外形式変更、資源判定に対し、誘導追加は診断コード・受理可否・抽出結果を変更しない。'),
    '375c': (375, [0, 2, 5, 10, 33, 34, 46, 59, 60, 61, 73, 82, 84, 87, 94, 95, 97, 99, 102, 104, 106, 109, 113, 114, 121, 123, 124, 126, 127, 128, 129, 140, 156, 158, 159, 163, 168, 169, 170, 171, 173, 175, 178, 181, 182, 211, 269, 306, 318, 330, 339, 358, 385, 416, 422, 423, 429, 463, 479], 'D',
        '抽出・言語・型・生成の群。抽出定義・同点・しきい値、幾何ハンドル格納、中間構造評価、型・比較・宣言・シャドーイング、文脈・生成形式、Modify規則は対象・段階が異なり、コンポーネント側への誘導は対象グリフの文脈でこれらを満たすことが前提である。'),
    '512a': (512, [298, 413, 496, 507, 508, 511], 'D',
        '近接候補群（同節含む）。should512はセレクタ抽出保証範囲の診断に明示指定への誘導を含める推奨であり、should154と同文である。実行時エラーの通常完了扱い、無限ループ等の正常計算根拠化、浮動小数点誤差による材料判定結論変更、TH069のTH073化、例外アーム脱落、診断化けのいずれも推奨しない。Tともしない。'),
    '512b': (512, [80, 81, 138, 212, 222, 223, 231, 233, 501, 503, 505], 'D',
        '診断確定・実装間一致の群。必須静的解析範囲、再抽出による結果変更、効果不確定時の生成継続、配置・列挙外形式変更、資源判定、出力生成、予約コード、登録表食い違いに対し、誘導追加は診断コード・受理可否・抽出結果を変更しない。'),
    '512c': (512, [0, 2, 5, 10, 33, 46, 59, 60, 61, 73, 84, 87, 94, 95, 97, 99, 102, 104, 106, 109, 113, 114, 121, 123, 124, 126, 127, 128, 129, 140, 141, 156, 158, 159, 163, 168, 169, 171, 175, 178, 181, 182, 211, 269, 295, 306, 318, 330, 339, 358, 385, 416, 422, 423, 429, 463, 479], 'D',
        '抽出定義・言語・型・生成の群。抽出定義・同点・しきい値、幾何ハンドル格納、中間構造評価、型・比較・宣言・シャドーイング、文脈幾何・生成形式、Modify規則は対象・段階が異なり、診断誘導はこれらの行為を推奨しない。'),
}


def group_text(gid):
    _left, ids, _verdict, why = GROUPS[gid]
    enum = "、".join(f"条項{j}（{GLOSS[j]}）" for j in ids)
    return enum + "。" + why


def population(clauses, sections):
    secset = set(sections)

    def sec(c):
        return sections[c["sec_idx"]]

    def pref(c, n):
        return ".".join(sec(c).split(".")[:n])

    def secrefs(c):
        return {r for r in re.findall(
            r"(?<![\d.])(\d+(?:\.\d+){1,3})(?![\d.])",
            c["segment"]) if r in secset}

    def xref(c, d):
        def rel(ref, s):
            return s == ref or s.startswith(ref + ".")
        return (any(rel(r, sec(d)) for r in secrefs(c))
                or any(rel(r, sec(c)) for r in secrefs(d)))

    def thx(c, d):
        return bool((set(c["th_mention"]) | set(c["th_emit"]))
                    & (set(d["th_mention"]) | set(d["th_emit"])))

    def tier(c, d):
        if c["sec_idx"] == d["sec_idx"]:
            return 1
        if xref(c, d) or thx(c, d):
            return 2
        if (c["subject_mask"] & d["subject_mask"]) \
                or pref(c, 2) == pref(d, 2):
            return 3
        if pref(c, 1) == pref(d, 1):
            return 4
        return 5

    live = [(i, c) for i, c in enumerate(clauses)
            if not c["mention"] and not c["historical"]]
    may = [(i, c) for i, c in live if c["modality"] == "may"]
    should = [(i, c) for i, c in live if c["modality"] == "should"]
    must_not = [(i, c) for i, c in live
                if c["modality"] == "mustNot"]
    shared, nothing = [], []
    for rank, group in ((0, may), (1, should)):
        for i, c in group:
            for j, d in must_not:
                if ex.shares_no_token(c, d):
                    subj = bool(c["subject_mask"]
                                & d["subject_mask"])
                    two = pref(c, 2) == pref(d, 2)
                    nothing.append((rank, i, j, tier(c, d),
                                    subj, two))
                else:
                    shared.append((rank, i, j))
    return live, may, should, must_not, sorted(shared), nothing


def validate(groups, gloss, want_pairs):
    # want_pairs: sorted [(rank, left, mustNot)] adjudicated set
    rank_of = {}
    for r, i, _j in want_pairs:
        rank_of[i] = r
    got = []
    counts = collections.Counter()
    for gid, (left, ids, verdict, why) in groups.items():
        assert gid.startswith(str(left)), (gid, left)
        assert ids and len(set(ids)) == len(ids), gid
        assert why.strip(), gid
        for j in ids:
            assert j in gloss and gloss[j].strip(), (gid, j)
            got.append((rank_of[left], left, j))
            counts[verdict] += 1
    assert len(got) == len(want_pairs), (len(got), len(want_pairs))
    assert len(set(got)) == len(got), "duplicate pair"
    assert sorted(got) == want_pairs, "coverage mismatch"
    assert counts == {"D": 827}, counts
    assert set(gloss) == {j for _r, _i, j in want_pairs}
    return counts


def main():
    checks = 0
    spec = open(ex.SPEC, encoding="utf-8").read()
    assert hashlib.sha256(spec.encode()).hexdigest() == SPEC_SHA256
    checks += 1
    # 1: clause population denominators
    _ch, sections, clauses = ex.extract(spec)
    assert len(clauses) == 527
    assert collections.Counter(c["modality"] for c in clauses) == {
        "must": 326, "mustNot": 182, "may": 12, "should": 6,
        "shouldNot": 1}
    live, may, should, must_not, shared, nothing = population(
        clauses, sections)
    assert collections.Counter(c["modality"] for _i, c in live) == {
        "must": 325, "mustNot": 180, "may": 11, "should": 5}
    assert [i for i, _c in may] == [
        53, 131, 431, 443, 452, 453, 454, 455, 474, 476, 487]
    assert [i for i, _c in should] == [136, 154, 296, 375, 512]
    assert len(must_not) == 180
    checks += 1
    # 2: shared / share-nothing denominators (compiler103 values)
    assert len(shared) == 626
    assert collections.Counter(p[0] for p in shared) == {
        0: 424, 1: 202}
    assert len(nothing) == 2254
    assert collections.Counter(p[0] for p in nothing) == {
        0: 1556, 1: 698}
    assert 626 + 2254 == 11 * 180 + 5 * 180 == 2880
    checks += 1
    # 3: re-tiering partition L1-L5 (disjoint, exhaustive)
    by_tier = {}
    for t in range(1, 6):
        sel = [p for p in nothing if p[3] == t]
        by_tier[t] = sel
    assert {t: len(by_tier[t]) for t in by_tier} == {
        1: 126, 2: 4, 3: 697, 4: 395, 5: 1032}
    assert {t: dict(collections.Counter(p[0] for p in by_tier[t]))
            for t in by_tier} == {
        1: {0: 41, 1: 85}, 2: {0: 4}, 3: {0: 427, 1: 270},
        4: {0: 297, 1: 98}, 5: {0: 787, 1: 245}}
    assert sum(len(by_tier[t]) for t in by_tier) == 2254
    l3 = by_tier[3]
    assert sum(1 for p in l3 if p[4] and not p[5]) == 474
    assert sum(1 for p in l3 if p[5] and not p[4]) == 203
    assert sum(1 for p in l3 if p[4] and p[5]) == 20
    # L2 identity: 443x485, 443x486 (section reference),
    # 453x298, 454x298 (shared TH073 mention)
    assert sorted((p[1], p[2]) for p in by_tier[2]) == [
        (443, 485), (443, 486), (453, 298), (454, 298)]
    checks += 1
    # 4: adjudicated set L1-L3 identity
    want = sorted((p[0], p[1], p[2]) for p in nothing if p[3] <= 3)
    assert len(want) == 827
    assert collections.Counter(p[0] for p in want) == {
        0: 472, 1: 355}
    assert collections.Counter(p[1] for p in want) == {
        53: 3, 131: 68, 431: 24, 443: 30, 452: 24, 453: 75,
        454: 64, 455: 58, 474: 39, 476: 60, 487: 27,
        136: 55, 154: 92, 296: 54, 375: 80, 512: 74}
    assert len({p[2] for p in want}) == 162
    assert want[0] == (0, 53, 40) and want[-1] == (1, 512, 511)
    checks += 1
    # 5: adjudication coverage / verdicts / groups / glosses
    counts = validate(GROUPS, GLOSS, want)
    assert len(GROUPS) == 41
    for gid in GROUPS:
        assert group_text(gid).strip()
    checks += 1
    # 6: negative controls -- dropped, duplicated,
    #    verdict-flipped, gloss-removed, left-mismatched data
    #    and a tier-shifted want set must be rejected
    import copy
    bads = []
    g = copy.deepcopy(GROUPS)
    gid0 = sorted(g)[0]
    g[gid0] = (g[gid0][0], g[gid0][1][:-1], g[gid0][2], g[gid0][3])
    bads.append((g, GLOSS, want))
    g = copy.deepcopy(GROUPS)
    g[gid0] = (g[gid0][0], g[gid0][1] + [g[gid0][1][0]],
               g[gid0][2], g[gid0][3])
    bads.append((g, GLOSS, want))
    for flipped in ("C", "T", "H"):
        g = copy.deepcopy(GROUPS)
        g[gid0] = (g[gid0][0], g[gid0][1], flipped, g[gid0][3])
        bads.append((g, GLOSS, want))
    gloss2 = dict(GLOSS)
    gloss2.pop(sorted(gloss2)[0])
    bads.append((GROUPS, gloss2, want))
    g = copy.deepcopy(GROUPS)
    g[gid0] = (999, g[gid0][1], g[gid0][2], g[gid0][3])
    bads.append((g, GLOSS, want))
    shifted = sorted((p[0], p[1], p[2]) for p in nothing
                     if p[3] <= 2)
    bads.append((GROUPS, GLOSS, shifted))
    for g, gl, w in bads:
        try:
            validate(g, gl, w)
        except (AssertionError, KeyError):
            pass
        else:
            raise AssertionError("negative control accepted")
    checks += 1
    print(f"PASS {checks} checks: live may 11 / should 5 / "
          f"mustNot 180, share-nothing 2254 "
          f"(L1 126 + L2 4 + L3 697 + L4 395 + L5 1032), "
          f"adjudicated L1-L3 827 (may 472 + should 355), "
          f"verdicts {dict(counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
