"""K08 compiler106 system 3: may/should x mustNot share-nothing
pairs, tier L4 (395) in full plus the first 405 pairs of tier L5
(1032), 800 pairs adjudicated
(reports/compiler106-k08-mayshould.md).

Population and re-tiering reproduce compiler105 exactly: live
(mention/historical excluded) may 11 / should 5 / mustNot 180
clauses from ex.extract; share-nothing is ex.shares_no_token
(no shared surface token, backtick object token or thEmit
code): may x mustNot 1556 of 1980, should x mustNot 698 of
900, total 2254 (shared 626 adjudicated in compiler103).
First-match tiers: L1 same section 126; L2 explicit
cross-reference 4; L3 subject-lexicon overlap or same
two-level section prefix 697; L4 same chapter 395; L5
residual 1032 (may/should = 41/85, 4/0, 427/270, 297/98,
787/245).  L1-L3 (827) were adjudicated in compiler105.

L5 internal order (fixed here for continuation): ascending
(modality rank may=0/should=1, left clause index, mustNot
clause index) -- the same deterministic order compiler105
used for its adjudicated set.  This round adjudicates L5
positions 1-405: first (may 53, clause 0), last included
(may 453, clause 74); the next pair, position 406, is
(may 453, clause 83), and L5 ends at (should 512,
clause 497).  The head covers all L5 pairs of may 53/131/
431/443/452 plus 14 of may 453; the remaining 627 pairs
(positions 406-1032) are may 453:48, 454:31, 455:56,
474:71, 476:74, 487:102, should 136:59, 154:42, 296:35,
375:39, 512:70.  The order is an operational split, not a
priority or safety claim.  Head and remainder are disjoint
and exhaustive over L5, pinned below, so the next round can
continue without overlap or omission.

Adjudicated here: L4 395 (may 297 + should 98) + L5 head
405 (may 405 + should 0) = 800 pairs (may 702 + should 98),
15 left clauses (should 512 has no pair in range), all 180
mustNot clauses.  Criteria as fixed in compiler103:
C = confirmed contradiction (same actor, same condition,
same object; the very act a may permits is prohibited by a
mustNot with no exception/priority rule; for should, a
same-scope collision where following the recommendation
necessarily violates the mustNot is also C).
T = normative tension (not a strict contradiction, e.g. a
should recommending a prohibited act in the same scope, but
tension remains, including avoidable tension).
D = no contradiction (object/condition/stage differ, or an
exception/priority rule separates them).
H = held (undecidable from the text).
Every pair was read; rationale groups are in GROUPS, each
mustNot clause is glossed once in GLOSS, and coverage is
mechanically checked for exact partition with zero
omission/duplication.  Result in this range only:
C 0, T 0, D 800, H 0.  L5 remainder 627 pairs remain
unadjudicated; absence of obligation contradictions is NOT
proven.  No GA / freeze / completion declaration.
Spec SHA-256 10711250ade7603407b3efbd7ced8d5fcad54f2a66126c96c635a815677c9dbe.
"""

import collections
import hashlib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex

SPEC_SHA256 = "10711250ade7603407b3efbd7ced8d5fcad54f2a66126c96c635a815677c9dbe"

# Short gloss per adjudicated mustNot clause (180 distinct,
# i.e. every live mustNot clause).
GLOSS = {
    0: '再帰呼出禁止TH019', 2: '物理上限の黙った切捨て禁止',
    4: '曖昧入力の黙った実装依存変換禁止', 5: '輪郭入力の推測補完禁止',
    7: 'Standalone unitsPerEm非2048の黙った換算・丸め禁止', 10: 'onCurve省略をon-curveとみなす禁止',
    11: '輪郭項目不正への推測診断禁止', 20: 'ブロックコメントのネスト禁止',
    22: '予約語のユーザー定義識別子使用禁止', 24: '保護識別子の宣言禁止',
    33: '幾何メタオブジェクトの実行時格納禁止', 34: '中間構造の単独評価・束縛禁止',
    40: 'tape型注釈・tape単独評価禁止', 44: 'tape宣言スコープ禁止TH045',
    46: 'tape要素型の単位型・bool禁止TH104', 50: '範囲外動的添字の隣接スロット黙アクセス禁止',
    55: 'Safeアクセス方式の実装間切替禁止', 59: '不適合型比較禁止TH023',
    60: '単位型と非0スカラー比較禁止TH038', 61: 'bool算術・ビット演算禁止TH104',
    68: '単位型変数へのスカラー0直接代入禁止', 72: '定数性要求の表外文脈拡張禁止',
    73: '動的インデックスへのTH044送出禁止', 74: '暗黙の型強制禁止',
    80: '必須静的解析範囲の漏れ・範囲外根拠診断禁止', 81: '必須静的解析範囲の漏れ・範囲外根拠診断禁止',
    82: '非0/1値の通常意味論への波及禁止', 83: '表外オーバーフロー挙動の実装依存禁止',
    84: '通常コードでの非0/1生成禁止', 86: '冪等重複へのTH203送出禁止',
    87: 'Phase3動的変位とInterpolateBetween競合TH062', 92: '浮動小数点丸めで順序・同点・重なり判定を変える禁止',
    94: '同座標頂点群を引き裂く整列禁止', 95: '座標一致だけで頂点を統合する禁止',
    96: '弦多角形による材料判定禁止', 97: '曲線区間候補の切り詰め禁止',
    99: '原座標不一致を理由に構成頂点集合を変える禁止', 101: '重なり率1/2未満・対向距離0以下の候補化禁止',
    102: '同一区間候補辺同士の対形成禁止', 103: '所属区間集合が交わる候補辺同士の対形成禁止',
    104: '構成頂点集合が交わる候補辺同士の対形成禁止', 105: '除外対による遠い対向候補の対形成妨害禁止',
    106: '対の両境界間の頂点共有禁止', 108: '平均座標最小でない高位辺との候補化禁止',
    109: '同順位高位辺の走査順絞り込み禁止', 111: '近似で被覆率結論を変える禁止',
    113: '数値近似誤差でしきい値結論を変える禁止', 114: '空隙・空洞を挟む対の候補化禁止',
    115: '確定数値の変更禁止', 116: '確定数値の変更禁止',
    119: '区間重なり単純和でovを膨らませる禁止', 121: '同点候補の追加キー選択禁止',
    123: '使用メンバー一致時のTH067化禁止', 124: '未使用側選択結果の生成使用禁止',
    126: 'ペア束縛別名自体の同点判定禁止', 127: 'Outerを常に左境界とする禁止',
    128: '材料側等による候補の一部選択禁止', 129: 'Baseline/CapHeight複数辺を理由とするTH067送出禁止',
    130: 'バッチ分割境界による意味論変更禁止', 134: '浮動小数点近似で抽出結論を変える禁止',
    135: '作業量上限で受理可否・診断を変える禁止', 138: '生成段再抽出で結果を変える禁止',
    139: 'curve_extremeの経路別意味論禁止', 140: '平坦片の自己同点競合禁止',
    141: '候補走査順依存禁止', 142: '浮動小数点近似で被覆率結論を変える禁止',
    143: '追加許容誤差の付加禁止', 145: '許容誤差で同点・境界を変える禁止',
    147: '推定値の近さだけでundeterminedとする禁止', 149: '結果を変えないundetermined対の診断理由化禁止',
    150: '帯幅規範値の変更禁止', 152: '表現の勝手な正規化禁止',
    153: 'TH004とTH067の混同禁止', 155: '由来メタデータ喪失禁止',
    156: 'エイリアス経由で軸推論・Phase・診断優先を変える禁止', 158: '静的拘束競合へのTH203使用禁止',
    159: '別ペアConstrainToを理由とするAlignToGrid統合省略禁止', 163: '非代表点0時のSLOOP/SHP出力禁止',
    168: '軸跨ぎ参照の輪のTH064化禁止', 169: '退化拘束・自己参照のTH055化け禁止',
    170: '範囲外raw_ptの拘束述語救済禁止', 171: 'val再代入禁止TH009',
    173: 'シャドーイング禁止TH011', 175: '暗黙真偽値解釈禁止TH107',
    178: 'return整合性違反禁止TH021', 180: 'シャドーイング確定規則の実装間変更禁止',
    181: '資源診断対象外との混同禁止', 182: 'シャドーイング可否の文脈変更禁止',
    184: 'unsafeフラグの呼出先・グリフ境界越え自動継承禁止', 185: '識別子大小文字の名前解決分類根拠化禁止',
    186: '輪郭数0グリフの抽出省略素通り禁止', 187: '本体走査外文法位置での名前解決省略禁止',
    190: '右辺副作用による左辺アドレス変更禁止', 191: '旧値読み取りの右辺評価後遅延禁止',
    197: 'tokens/prep/fpgm/kerning・metrics重複宣言禁止TH050', 211: 'パス依存スタック深度の黙った残置禁止',
    212: '効果不確定時の生成継続・未定義動作逃避禁止TH115', 220: 'Standalone固定値のModify入力への自動適用禁止',
    222: '物理配置選択で受理可否・資源診断・意味論を変える禁止', 223: '列挙外の順序・形式変更禁止',
    225: 'GPOS/GSUB Lookup順序変更禁止', 226: '保持GPOS/GSUBのLookup順序含む変更禁止',
    227: 'グローバルtapeとグリフtapeのスロット重ね禁止', 229: '任意方式で受理可否・資源判定を変える禁止',
    231: '小さい実生成を理由とする上限超過受理禁止', 232: '上限以下プログラムへの資源診断送出禁止',
    233: '上限超過フォントの黙った出力禁止', 234: 'Dead関数出力包含禁止',
    240: '代数恒等式等による参照取消禁止', 258: 'ループ本体によるmust_clear昇格禁止',
    267: 'トップレベル宣言内幾何記述禁止TH022', 269: 'ConstrainTo引数へのConstToken禁止TH036',
    272: 'ゼロ幅グリフへのTH201送出禁止', 281: '.notdefのcmapマッピング禁止',
    284: 'U+FFFFのcmap格納禁止', 295: '代替命令列の任意実装選択禁止',
    298: 'TH069をTH073へ潰す禁止', 300: 'TH068同時成立時のTH002報告禁止',
    304: '静的操作のcompute・制御構文内配置禁止TH056', 306: '非代表点0時のSLOOP/SHP出力禁止',
    318: 'MIRP/MDRPフラグ0x00形式（丸め・最小距離ビット残置禁止）', 320: '操作全体一括昇格代替方式の任意選択禁止',
    330: 'SHPIX変位量のインラインプッシュ禁止', 333: '解析方法でS・診断を変える禁止',
    337: '区間解析でUnknown分類・L=G・ガードを変える禁止', 339: 'ガードでTH116を回避する禁止',
    343: '部分復元最適化で復元列・算入を変える禁止', 344: 'asm前後のシャドウ再保存・大域復元禁止',
    350: 'シャドーイング全面禁止', 357: 'TH019位置の走査順・宣言順変更禁止',
    358: '再帰呼出全面禁止', 368: '受け入れテストで未実装・不一致を成功扱いする禁止',
    372: 'prep/fpgm・トップレベルでの幾何・when・stab禁止TH022', 376: '複合グリフ輪郭点への暗黙アクセス禁止',
    382: '複合グリフ直接幾何・when・stab禁止TH032', 383: 'compose前幾何の単純グリフ扱い禁止TH032',
    385: '呼出側への同一ガード二重合成禁止', 387: 'unsafe外通常コードへのガード省略波及禁止',
    413: 'stab例外アームを黙って落とす禁止', 416: 'Continuous変位場全体のStorage保持禁止',
    417: 'stab確保量と他ローカル・tapeの重ね禁止', 419: 'Modify処理への§5.2固定値適用禁止',
    420: 'Modify処理への§5.2固定値適用禁止', 422: 'Modify導入による予約語・EBNF・診断優先順位変更禁止',
    423: 'Modify導入による予約語・EBNF・診断優先順位変更禁止', 424: 'tz階層ゼロ初期化の後方ジャンプ・ループ列代替禁止等',
    427: '黙って変換して壊れたフォントを出力する禁止', 428: '黙って変換して壊れたフォントを出力する禁止',
    429: '実署名DSIGの保持出力・黙った除去禁止TH070', 444: 'unitsPerEm・元メタデータの固定値上書き禁止',
    445: 'unitsPerEm・元メタデータの固定値上書き禁止', 447: 'Phantom Pointsの算定・Contour・抽出への算入禁止',
    450: '黙って旧参照を壊す禁止', 451: '黙って旧参照を壊す禁止',
    458: '渡された関数へのDead関数除外適用禁止', 460: '型不明をintと決め付ける禁止',
    463: '注釈の有無で生成バイト列を変える禁止', 467: '既存コード参照先の変更禁止',
    468: '既存コード参照先の変更禁止', 472: 'GS初期化列バイト列の実装間変更禁止',
    473: 'GS初期化列バイト列の実装間変更禁止', 479: '再配置先と他用途の重ね禁止',
    482: 'SCVTCI値依存によるcut-in回避禁止', 485: 'maxp既存値より小さくする禁止（Keep時）',
    486: '輪郭数0グリフ生成命令の保存・算入禁止', 488: '入力ファイルの書き換え禁止',
    489: '入力ファイルの書き換え禁止', 491: '失敗時の部分出力残置禁止',
    492: '失敗時の部分出力残置禁止', 494: '未検証手段の合格扱い禁止',
    495: '未検証手段の合格扱い禁止', 496: '輪郭項目不正のTH004/TH067化け禁止',
    497: '曖昧抽出のヒューリスティック黙選択禁止', 501: '致命的エラー時の出力生成禁止',
    503: '予約コードTH114送出禁止', 505: '登録表と本文の食い違いを残した凍結禁止',
    507: '実行時エラーの通常完了扱い禁止', 508: '無限ループ・上限超過の正常計算根拠化禁止',
    511: '浮動小数点推定誤差で曲線材料判定結論を変える禁止', 514: '壊れたフォント・部分出力の生成禁止',
}

# group id -> (left clause index, mustNot clause indices,
# verdict, rationale).  The gloss enumeration for a group is
# composed from GLOSS by group_text().
GROUPS = {
    '53a': (53, [2, 4, 80, 81, 83, 184, 227, 417], 'D',
        '近接候補群。may53は添字が範囲内であることを静的に証明できる場合に限りSafeクランプ省略を許可する。物理上限の黙った切捨て、曖昧入力の黙った実装依存変換、表外オーバーフローの実装依存化のいずれでもなく、省略時のアクセスは証明により範囲内である。必須静的解析範囲の条項は範囲内の確定漏れと範囲外解析だけを根拠とするTH074/TH049送出を禁じるもので、証明付き省略は診断送出ではなく、範囲内であることの意味論も変えない。unsafe継承禁止とは別であり、本許可はunsafe範囲を広げない。tapeスロット重ね・stab確保重ねは割当の規則で、クランプ省略はスロット割当を変更しない。'),
    '53b': (53, [87, 92, 94, 95, 96, 99, 101, 102, 103, 104, 105, 106, 108, 109, 111, 113, 114, 115, 116, 119, 126, 127, 128, 129, 130, 135, 138, 139, 140, 142, 143, 145, 149, 150, 152, 153, 155, 156, 158, 168, 169, 170], 'D',
        '抽出定義群（同章3.6.1）。抽出・同点・しきい値・診断の各限定はセレクタ抽出の規則であり、tape添字の証明付きクランプ省略は候補・構成頂点・代表点・診断のいずれも変更しない。対象・段階が異なる。'),
    '53c': (53, [0, 20, 22, 24, 33, 34, 59, 60, 61, 68, 72, 74, 84, 171, 173, 175, 180, 181, 182, 185, 186, 190, 191, 197], 'D',
        '言語・型・宣言・スコープの群。再帰、コメント、予約語・保護識別子、幾何ハンドル格納、中間構造評価、型・比較・代入・定数性、非0/1生成、再代入・シャドーイング・真偽値解釈、名前解決、重複宣言は宣言・型・評価順序の規則であり、証明付き省略はこれらを解除しない。'),
    '53d': (53, [5, 7, 11, 211, 220, 222, 225, 226, 229, 231, 232, 233, 234, 240, 258, 267, 269, 281, 284, 295, 298, 320, 330, 339, 343, 344, 350, 358, 368, 372, 376, 382, 383, 385], 'D',
        '生成・資源・文脈の群。輪郭推測補完、unitsPerEm換算、推測診断、スタック深度残置、固定値自動適用、配置・任意方式による判定変更、資源判定、Dead関数出力、参照取消、must_clear昇格、文脈幾何禁止、cmap、代替命令列・一括昇格、TH069のTH073化、生成形式、ガード二重合成に対し、クランプ省略は生成方式・資源算定・受理可否を変更しない（省略は命令列を短くするだけで正規算定の判定を免除しない）。'),
    '53e': (53, [416, 419, 420, 422, 423, 427, 428, 429, 444, 445, 447, 450, 451, 458, 460, 463, 467, 468, 472, 473, 479, 482, 485, 486, 488, 489, 494, 495, 503, 505, 508, 511, 514], 'D',
        'Modify・出力の群。Continuous保持、§5.2固定値適用、予約語等変更、壊れた出力、DSIG保持、メタデータ上書き、Phantom算入、旧参照破壊、Dead除外適用、型決め付け、注釈による生成変更、参照先変更、初期化列変更、再配置重ね、cut-in回避、maxp縮小、輪郭数0算入、入力書換え、未検証合格扱い、予約コード、登録表食い違い、正常計算根拠化、材料判定結論変更、部分出力生成は対象が異なり、証明付き省略はこれらの行為を許可しない。'),
    '131d': (131, [2, 229, 231, 240, 258, 295, 320, 424], 'D',
        '近接候補群。may131の高速化は結果（候補・構成頂点・代表点・診断）が数学的定義と一致する場合に限られる。物理上限切捨て、任意方式による判定変更、上限超過受理、代数恒等式による参照取消、must_clear昇格、代替命令列・一括昇格の任意選択、tz階層の代替列はいずれも結果・生成方式を変える行為であり、結果一致条件の内側では許可されない。高速化は内部計算の手段に限られる。'),
    '131e': (131, [20, 22, 24, 33, 40, 68, 74, 83, 84, 180, 185, 187, 190, 191], 'D',
        '言語・型・宣言の群（同章）。コメント、予約語・保護識別子、幾何ハンドル格納、tape型注釈・単独評価、単位型代入、暗黙型強制、表外オーバーフロー、非0/1生成、シャドーイング規則、名前解決、評価順序は対象・段階が異なり、抽出内部計算の高速化はこれらの行為を許可しない。'),
    '131f': (131, [7, 211, 220, 225, 226, 234, 281, 344, 358, 385, 387, 419, 420, 427, 428, 444, 445, 450, 451, 458, 460, 463, 467, 468, 472, 473, 479, 482, 485, 488, 489, 494, 495, 508, 511], 'D',
        '生成・文脈・Modify・出力の群。unitsPerEm換算、深度残置、固定値適用、GPOS順序、Dead関数出力、cmap、asm退避・復元、再帰全面禁止、ガード二重合成・省略波及、Modify不変性・出力規則は対象が異なり、結果一致条件はこれらに反する結果変更を許可しない。'),
    '431c': (431, [4, 220, 222, 229, 231, 232, 233, 234, 295, 320, 514], 'D',
        '近接候補群。may431はチェックサム不一致のみで構造が読める場合に設定プロファイルの明示許可がある場合に限り継続を許可し、出力チェックサム再計算を伴う。曖昧入力の黙った実装依存変換とは明示許可と「不一致のみ」条件で切り分けられ、壊れたフォント生成でもない（構造不正が混ざれば条件を満たさずTH070）。固定値自動適用、配置・任意方式による判定変更、資源判定、Dead関数出力、代替命令列・一括昇格は継続許可が解除するものではない。'),
    '431d': (431, [211, 225, 226, 227, 240, 258, 267, 269, 281, 284, 298, 304, 330, 339, 343, 344, 350, 358, 372, 376, 382, 383, 385, 387, 417], 'D',
        '生成・文脈の群（同章5章）。深度残置、GPOS順序、tapeスロット重ね、参照取消、must_clear昇格、文脈幾何禁止、cmap、TH069のTH073化、生成形式、ガード、stab確保重ねは対象・段階が異なり、継続許可はこれらの規則を免除しない。'),
    '431e': (431, [0, 2, 7, 10, 11, 20, 22, 24, 33, 34, 40, 44, 46, 55, 59, 60, 61, 68, 72, 74, 80, 81, 83, 84, 171, 173, 175, 180, 181, 182, 184, 185, 186, 187, 190, 191, 197], 'D',
        '言語・型・宣言・スコープの群。再帰、物理上限、unitsPerEm換算、輪郭推測、コメント、予約語・保護識別子、幾何ハンドル格納、中間構造評価、tape宣言・型、Safe方式切替、型・比較・代入・定数性、必須静的解析範囲、表外オーバーフロー、非0/1生成、再代入・シャドーイング・真偽値解釈、資源診断混同、unsafe継承、名前解決、重複宣言は対象が異なり、入力継続の許可はこれらを変更しない。'),
    '431f': (431, [87, 92, 94, 95, 96, 99, 101, 102, 103, 104, 105, 106, 108, 111, 113, 114, 115, 116, 119, 126, 127, 128, 129, 130, 135, 138, 139, 140, 142, 143, 145, 149, 150, 152, 153, 155, 156, 158, 159, 168, 169, 170], 'D',
        '抽出定義群。抽出・同点・しきい値・診断の各限定はセレクタ抽出の規則であり、チェックサム不一致のみの継続許可は抽出結果・診断を変更しない。'),
    '431g': (431, [503, 505, 508, 511], 'D',
        '診断・登録の群。予約コード送出、登録表食い違い凍結、正常計算根拠化、材料判定結論変更に対し、継続許可は診断コード・判定結論を変更しない。'),
    '443d': (443, [223, 225, 226, 234, 272, 300, 333, 337, 357, 368, 413], 'D',
        '近接候補群（同章）。may443は意味論的保持テーブル（glyf・loca・hmtx・post・maxp・head）の再構築を5.7.5.2・5.7.8の規則で許可し、無変更グリフの輪郭・メトリクス・グリフ名保持を条件とする。列挙外の順序・形式変更の禁止に対し本再構築は列挙された形式変更であり、GPOS/GSUBはバイト列保持分類でLookup順序変更を許可しない。Dead関数出力、ゼロ幅グリフへのTH201送出、TH068同時成立時のTH002報告、解析方法によるS・診断変更、区間解析による分類変更、TH019位置の走査順変更、受け入れテストの成功扱い、例外アーム脱落はいずれも再構築許可の範囲外である。'),
    '443e': (443, [211, 212, 220, 222, 227, 229, 231, 232, 233, 240, 258, 267, 269, 281, 284, 295, 298, 304, 306, 318, 320, 330, 339, 343, 344, 350, 358, 372, 376, 382, 383, 385, 387, 416, 417], 'D',
        '生成・資源・文脈の群（同章）。深度残置、効果不確定時の生成継続、固定値自動適用、配置・任意方式による判定変更、tapeスロット重ね、資源判定、参照取消、must_clear昇格、文脈幾何禁止、cmap、代替命令列・一括昇格、TH069のTH073化、生成形式、ガード、Continuous保持、stab確保重ねは対象・段階が異なり、テーブル再構築はこれらの規則を免除しない。'),
    '443f': (443, [0, 2, 4, 5, 7, 10, 11, 20, 22, 24, 33, 34, 40, 44, 46, 50, 55, 59, 60, 61, 68, 72, 73, 74, 80, 81, 82, 83, 84, 86, 171, 173, 175, 178, 180, 181, 184, 185, 186, 187, 190, 191, 197], 'D',
        '言語・型・宣言・スコープの群。再帰、物理上限、曖昧入力変換、輪郭推測、unitsPerEm換算、コメント、予約語・保護識別子、幾何ハンドル格納、中間構造評価、tape宣言・型・添字、Safe方式切替、型・比較・代入・定数性、必須静的解析範囲、非0/1波及・生成、表外オーバーフロー、冪等重複診断、再代入・シャドーイング・真偽値・return整合性、資源診断混同、unsafe継承、名前解決、重複宣言は対象が異なり、再構築許可はこれらを変更しない。'),
    '443g': (443, [87, 92, 94, 95, 96, 97, 99, 101, 102, 103, 104, 105, 106, 108, 109, 111, 113, 114, 115, 116, 119, 121, 123, 124, 126, 128, 129, 130, 134, 135, 138, 139, 140, 141, 142, 143, 145, 147, 149, 150, 152, 153, 155, 156, 158, 159, 163, 168, 169, 170], 'D',
        '抽出定義群。抽出・同点・しきい値・診断・生成形式の各限定はセレクタ抽出の規則であり、意味論的保持テーブルの再構築は抽出結果・診断を変更しない（無変更グリフの輪郭保持が条件である）。'),
    '443h': (443, [496, 497, 501, 503, 505, 507, 508, 511, 514], 'D',
        '診断・出力の群。輪郭項目不正の診断化け、曖昧抽出のヒューリスティック選択、致命的エラー時の出力生成、予約コード、登録表食い違い、通常完了扱い、正常計算根拠化、材料判定結論変更、壊れたフォント生成に対し、再構築許可は診断コード・判定結論を変更せず、壊れた出力も許可しない。'),
    '452c': (452, [234, 258, 295, 298, 320, 343, 344, 350, 358, 368], 'D',
        '近接候補群（同章）。may452は保持コード検査の全条件（CALL/CVT/WS・RS等の不在証明）を満たす場合に限り受理を許可し、証明不能・条件不充足はTH073で止まる。Dead関数出力、must_clear昇格、代替命令列・一括昇格、TH069のTH073化、部分復元最適化、asm退避・復元、シャドーイング全面禁止、再帰全面禁止、受け入れテスト成功扱いはいずれも受理条件とは対象が異なり、受理はこれらを免除しない。'),
    '452d': (452, [220, 225, 227, 229, 232, 233, 267, 269, 281, 284, 304, 330, 339, 376, 382, 383, 385], 'D',
        '生成・文脈の群（同章）。固定値自動適用、GPOS順序、tapeスロット重ね、任意方式による判定変更、資源判定、文脈幾何禁止、cmap、生成形式、ガード二重合成は対象・段階が異なり、受理許可はこれらの規則を変更しない。'),
    '452e': (452, [0, 2, 4, 5, 7, 10, 11, 20, 22, 24, 33, 34, 40, 44, 46, 55, 59, 60, 61, 68, 72, 74, 80, 81, 83, 171, 173, 175, 180, 181, 182, 184, 185, 186, 187, 190, 191, 197], 'D',
        '言語・型・宣言・スコープの群。再帰、物理上限、曖昧入力変換、輪郭推測、unitsPerEm換算、コメント、予約語・保護識別子、幾何ハンドル格納、中間構造評価、tape宣言・型、Safe方式切替、型・比較・代入・定数性、必須静的解析範囲、表外オーバーフロー、再代入・シャドーイング・真偽値解釈、資源診断混同、unsafe継承、名前解決、重複宣言は対象が異なり、保持コード受理の許可はこれらを変更しない。'),
    '452f': (452, [87, 92, 94, 96, 101, 102, 103, 104, 105, 106, 108, 109, 111, 113, 114, 115, 116, 119, 126, 127, 128, 129, 130, 135, 138, 139, 140, 142, 143, 145, 149, 150, 152, 153, 155, 156, 158, 159, 169, 170], 'D',
        '抽出定義群。抽出・同点・しきい値・診断の各限定はセレクタ抽出の規則であり、保持コード検査による受理は抽出結果・診断を変更しない。'),
    '452g': (452, [505, 508, 511, 514], 'D',
        '診断・出力の群。登録表食い違い凍結、正常計算根拠化、材料判定結論変更、壊れたフォント生成に対し、受理許可は診断・判定結論を変更せず、証明不能時はTH073で止まる同方向の限定である。'),
    '453d': (453, [4, 223, 234, 337, 357, 368], 'D',
        '近接候補群。may453は到達可能性を解析せず到達不能コード内の参照でもTH073としてよいとする保守的許可である。曖昧入力の黙った実装依存変換とは逆に診断で止める規定であり、列挙外形式変更、Dead関数出力、区間解析によるUnknown分類・ガード変更、TH019位置の走査順変更、受け入れテスト成功扱いのいずれでもない。列挙された保守的TH073化そのものであり、他の診断コード・受理可否を変更しない。'),
    '453e': (453, [220, 225, 226, 227, 229, 231, 233, 258, 281, 284, 295, 318, 320, 330, 343, 344, 350, 358, 376, 382, 385, 416], 'D',
        '生成・文脈の群（同章）。固定値自動適用、GPOS順序、tapeスロット重ね、任意方式による判定変更、資源判定、must_clear昇格、cmap、代替命令列・一括昇格、生成形式、部分復元最適化、asm退避・復元、シャドーイング・再帰全面禁止、文脈幾何禁止、ガード二重合成、Continuous保持は対象・段階が異なり、保守的TH073化はこれらの行為を許可しない。'),
    '453f': (453, [2, 5, 7, 10, 20, 22, 24, 33, 34, 40, 68, 72, 74], 'D',
        '言語・型・宣言の群。物理上限切捨て、輪郭推測補完、unitsPerEm換算、onCurve省略扱い、コメント、予約語・保護識別子、幾何ハンドル格納、中間構造評価、tape型注釈・単独評価、単位型代入、定数性拡張、暗黙型強制は対象が異なり、保守的TH073化はこれらを変更しない。'),
    '454d': (454, [220, 225, 229, 234, 258, 281, 320, 344, 358], 'D',
        '同章の群。may454は孤立参照TH073時に原因保持コードを全件列挙して診断へ添付する許可であり、固定値自動適用、GPOS順序、任意方式による判定変更、Dead関数出力、must_clear昇格、cmap、一括昇格代替方式、asm退避・復元、再帰全面禁止のいずれとも対象が異なる。列挙は診断への情報追加に限られ、受理可否・生成方式を変更しない。'),
    '455d': (455, [234, 240, 298, 320, 339, 387], 'D',
        '近接候補群（同章）。may455は設定の明示オプトインがあり原因が全てreplace非対象グリフの場合に限り、それらを空操作対象として自動追加し既存命令を除去する許可で、除去報告を伴い、解消不能原因混入時は部分除去せずTH073とする。Dead関数出力、代数恒等式による参照取消、TH069のTH073化、一括昇格代替方式、ガードによるTH116回避、ガード省略波及のいずれでもなく、列挙された明示的例外である。参照命令自体の書き換えは行わない。'),
    '455e': (455, [220, 225, 229, 258, 269, 281, 344, 358], 'D',
        '生成・文脈の群（同章）。固定値自動適用、GPOS順序、任意方式による判定変更、must_clear昇格、ConstToken引数、cmap、asm退避・復元、再帰全面禁止は対象・段階が異なり、明示オプトイン除去はこれらの規則を免除しない。'),
    '474c': (474, [232, 233, 234, 368], 'D',
        '近接候補群（同章）。may474はstab使用かつ既存maxStorage==0（既存コードがStorageを使わない保証）場合に限りスロット0をSTORAGE_HOST_TIMEとして使う許可である。上限以下プログラムへの資源診断送出でも上限超過フォントの黙った出力でもなく、stab確保量の正規会計とTH101/TH113判定は5.7.7.4第5項で別途固定される。Dead関数出力、受け入れテスト成功扱いとも対象が異なる。保証条件付きの列挙された例外である。'),
    '474d': (474, [240, 258, 269, 295, 298, 320, 339, 343, 344, 376, 385], 'D',
        '生成・文脈の群（同章）。参照取消、must_clear昇格、ConstToken引数、代替命令列、TH069のTH073化、一括昇格代替方式、ガードによるTH116回避、部分復元最適化、asm退避・復元、複合グリフ暗黙アクセス、ガード二重合成は対象・段階が異なり、スロット0使用はこれらの規則を変更しない。'),
    '476d': (476, [234, 240, 258, 269, 298, 320, 339, 344, 368, 376], 'D',
        '同章の群（近接含む）。may476は設定明示時に限りSTORAGE_HOST_TIMEをBaseStorage以降の専用スロットへ再配置する許可で、再配置先はTrue#割当範囲先頭に確保し他用途と重ねないこと、ホスト責任とレポート明記が条件である。Dead関数出力、参照取消、must_clear昇格、ConstToken引数、TH069のTH073化、一括昇格代替方式、ガードによるTH116回避、asm退避・復元、受け入れテスト成功扱い、複合グリフ暗黙アクセスはいずれも対象が異なり、明示再配置は生成・確保規則を免除しない。'),
    '487c': (487, [212, 220, 223, 231, 232, 272, 300, 333, 337, 357, 368, 413], 'D',
        '近接候補群（同章）。may487はhead.indexToLocFormatを出力サイズに応じて選択する許可である。列挙外の形式変更の禁止に対し本選択は5.7.8に列挙されたシリアライザの形式選択であり、固定値自動適用でもない。上限超過受理・上限以下への資源診断とは対象が異なり、選択は出力サイズに適合する形式に限られる。効果不確定時の生成継続、ゼロ幅グリフへのTH201送出、TH002報告、解析方法・区間解析による診断・分類変更、TH019位置変更、成功扱い、例外アーム脱落のいずれでもない。'),
    '487d': (487, [211, 225, 226, 227, 240, 258, 267, 269, 281, 284, 295, 298, 304, 320, 339, 343, 344, 350, 358, 372, 376, 382, 383, 385, 387, 416, 417], 'D',
        '生成・文脈の群（同章）。深度残置、GPOS順序、tapeスロット重ね、参照取消、must_clear昇格、文脈幾何禁止、cmap、代替命令列・一括昇格、TH069のTH073化、生成形式、ガード、Continuous保持、stab確保重ねは対象・段階が異なり、形式選択はこれらの規則を変更しない。'),
    '136c': (136, [55, 80, 81, 181], 'D',
        '近接候補群（同章）。should136は候補を黙って切り捨てるのではなくContour[i].Extremesやraw_ptによる明示指定へ誘導する診断推奨である。Safe方式の実装間切替、必須静的解析範囲の漏れ・範囲外根拠診断、資源診断対象外との混同のいずれも推奨せず、誘導は確定した診断への文面追加に限られる。禁止行為そのものの推奨ではないためTともしない。'),
    '136d': (136, [33, 40, 46, 60, 61, 68, 72, 74, 83, 84, 171, 173, 175, 180, 182, 185, 187, 190, 191], 'D',
        '言語・型・宣言・スコープの群（同章）。幾何ハンドル格納、tape型注釈・単独評価・要素型、型・比較・代入・定数性、表外オーバーフロー、非0/1生成、再代入・シャドーイング・真偽値解釈、名前解決、評価順序は対象・段階が異なり、診断誘導はこれらの行為を推奨しない。誘導先は合法な文脈・対象が前提である。'),
    '154d': (154, [50], 'D',
        '近接候補。should154はTH004/TH067診断にContour[i].Extremes、raw_pt、コンポーネント側グリフへのヒント付与など明示指定への誘導を含める推奨である。範囲外動的添字の隣接スロット黙アクセスを推奨するものではなく、誘導先の明示指定にも添字範囲・権限の規則が適用される。禁止行為そのものの推奨ではないためTともしない。'),
    '154e': (154, [40, 68, 72, 74, 83, 180, 185, 190, 191], 'D',
        '言語・型・宣言の群（同章）。tape型注釈・単独評価、単位型代入、定数性拡張、暗黙型強制、表外オーバーフロー、シャドーイング規則、名前解決、評価順序は対象・段階が異なり、診断誘導はこれらの行為を推奨しない。'),
    '296d': (296, [234, 387, 424, 450, 451], 'D',
        '近接候補群（同章）。should296は空白グリフで計算結果を使いたい場合に有輪郭グリフ・prep・明示的対象を持つ別グリフへ移すようTH069診断で誘導する推奨である。Dead関数出力、ガード省略波及、tz階層代替列、旧参照の黙った破壊のいずれも推奨せず、移行先は計算の性質に応じた合法な対象が前提であり、移行先でも各規則を満たすことが前提である。Tともしない。'),
    '296e': (296, [220, 225, 226, 229, 240, 258, 281, 320, 344, 358], 'D',
        '生成・文脈の群（同章）。固定値自動適用、GPOS順序、任意方式による判定変更、参照取消、must_clear昇格、cmap、一括昇格代替方式、asm退避・復元、再帰全面禁止は対象・段階が異なり、移行誘導はこれらの行為を推奨しない。'),
    '296f': (296, [419, 420, 427, 428, 444, 445, 458, 460, 467, 468, 472, 473, 482, 485, 488, 489, 494, 495], 'D',
        'Modify・出力の群。§5.2固定値適用、壊れた出力、メタデータ上書き、Dead除外適用、型決め付け、参照先変更、初期化列変更、cut-in回避、maxp縮小、入力書換え、未検証合格扱いは対象が異なり、診断誘導はModify不変性・出力規則の違反を推奨しない。'),
    '375d': (375, [234, 424, 450, 451, 491, 492], 'D',
        '近接候補群（同章）。should375は複合グリフ使用時のTH032診断でコンポーネント側単純グリフへヒント付与するよう誘導する推奨であり、禁止の回避先そのもので同方向である。Dead関数出力、tz階層代替列、旧参照の黙った破壊、失敗時の部分出力残置のいずれも推奨しない。Tともしない。'),
    '375e': (375, [220, 225, 226, 229, 240, 258, 281, 320], 'D',
        '生成・文脈の群（同章）。固定値自動適用、GPOS順序、任意方式による判定変更、参照取消、must_clear昇格、cmap、一括昇格代替方式は対象・段階が異なり、誘導追加は診断コード・受理可否を変更しない。'),
    '375f': (375, [419, 420, 427, 428, 444, 445, 458, 460, 467, 468, 472, 473, 482, 485, 488, 489, 494, 495], 'D',
        'Modify・出力の群。§5.2固定値適用、壊れた出力、メタデータ上書き、Dead除外適用、型決め付け、参照先変更、初期化列変更、cut-in回避、maxp縮小、入力書換え、未検証合格扱いは対象が異なり、コンポーネント側への誘導はModify不変性・出力規則の違反を推奨しない。'),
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
    assert counts == {"D": 800}, counts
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
    # 2: shared / share-nothing denominators (compiler103/105)
    assert len(shared) == 626
    assert collections.Counter(p[0] for p in shared) == {
        0: 424, 1: 202}
    assert len(nothing) == 2254
    assert collections.Counter(p[0] for p in nothing) == {
        0: 1556, 1: 698}
    assert 626 + 2254 == 11 * 180 + 5 * 180 == 2880
    checks += 1
    # 3: re-tiering partition L1-L5 (disjoint, exhaustive),
    #    reproducing compiler105 exactly
    by_tier = {}
    for t in range(1, 6):
        by_tier[t] = [p for p in nothing if p[3] == t]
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
    assert sorted((p[1], p[2]) for p in by_tier[2]) == [
        (443, 485), (443, 486), (453, 298), (454, 298)]
    checks += 1
    # 4: L5 internal order and the head-405 boundary.
    #    Order key: (modality rank may=0/should=1, left clause
    #    index, mustNot clause index), ascending.
    l5 = sorted((p[0], p[1], p[2]) for p in by_tier[5])
    assert len(l5) == 1032 and len(set(l5)) == 1032
    head, rest = l5[:405], l5[405:]
    assert len(head) == 405 and len(rest) == 627
    assert head[0] == (0, 53, 0)
    assert head[-1] == (0, 453, 74)   # position 405, included
    assert rest[0] == (0, 453, 83)    # position 406, next round
    assert rest[-1] == (1, 512, 497)  # L5 last pair
    assert collections.Counter(p[0] for p in head) == {0: 405}
    assert collections.Counter(p[1] for p in head) == {
        53: 76, 131: 46, 431: 85, 443: 102, 452: 82, 453: 14}
    assert collections.Counter(p[0] for p in rest) == {
        0: 382, 1: 245}
    assert collections.Counter(p[1] for p in rest) == {
        453: 48, 454: 31, 455: 56, 474: 71, 476: 74, 487: 102,
        136: 59, 154: 42, 296: 35, 375: 39, 512: 70}
    assert not set(head) & set(rest)
    assert sorted(head + rest) == l5
    checks += 1
    # 5: adjudicated set identity (L4 all + L5 head 405)
    l4 = sorted((p[0], p[1], p[2]) for p in by_tier[4])
    assert len(l4) == 395
    assert collections.Counter(p[0] for p in l4) == {
        0: 297, 1: 98}
    assert collections.Counter(p[1] for p in l4) == {
        53: 65, 131: 11, 431: 34, 443: 46, 452: 27, 453: 27,
        454: 9, 455: 14, 474: 15, 476: 10, 487: 39,
        136: 23, 154: 10, 296: 33, 375: 32}
    assert l4[0] == (0, 53, 33) and l4[-1] == (1, 375, 495)
    want = sorted(l4 + head)
    assert len(want) == 800 and len(set(want)) == 800
    assert collections.Counter(p[0] for p in want) == {
        0: 702, 1: 98}
    assert collections.Counter(p[1] for p in want) == {
        53: 141, 131: 57, 431: 119, 443: 148, 452: 109,
        453: 41, 454: 9, 455: 14, 474: 15, 476: 10, 487: 39,
        136: 23, 154: 10, 296: 33, 375: 32}
    assert len({p[2] for p in want}) == 180
    assert want[0] == (0, 53, 0) and want[-1] == (1, 375, 495)
    # cumulative share-nothing coverage with compiler105
    assert 827 + 800 + 627 == 2254
    checks += 1
    # 6: adjudication coverage / verdicts / groups / glosses
    counts = validate(GROUPS, GLOSS, want)
    assert len(GROUPS) == 44
    assert len(GLOSS) == 180
    for gid in GROUPS:
        assert group_text(gid).strip()
    checks += 1
    # 7: negative controls -- dropped, duplicated,
    #    verdict-flipped, gloss-removed, left-mismatched data,
    #    and boundary-shifted want sets (L5 head 404 / 406,
    #    L4 only) must be rejected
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
    bads.append((GROUPS, GLOSS, sorted(l4 + l5[:404])))
    bads.append((GROUPS, GLOSS, sorted(l4 + l5[:406])))
    bads.append((GROUPS, GLOSS, l4))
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
          f"adjudicated L4 395 + L5 head 405 = 800 "
          f"(may 702 + should 98), L5 rest 627, "
          f"verdicts {dict(counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
