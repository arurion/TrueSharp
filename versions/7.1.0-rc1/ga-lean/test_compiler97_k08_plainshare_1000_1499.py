"""K08 compiler97 system 3/4: adjudication of token-sharing
pairs between plain marker-less duties (compiler96
classification, 380 of 554 segments) and opposite live
clauses, ranks 1000-1499 of the shared layer sorted by
(channel rank thEmit=0/obj=1/surface=2, plain index, clause
index).  Report: reports/compiler97-k08-plainshare-1000-1499.md.

Self-contained: the 554-segment population is recomputed from
the spec (SHA-256 pinned below) under the compiler95
definition (normative body before the 7.4 changelog heading,
fenced code excluded, section 1.2 excluded, ex.segments
split, no main marker and no ambiguous form, ending in plain
suru/to-suru); the compiler96 duty classification is
transcribed as CLASS554 (A=affirmative duty 357, P=prohibitive
duty 20, M=composite duty 3, .=non-duty 174); opposite
clauses are live must 325 / live mustNot 180 from ex.extract
(mention/historical excluded).  Pairing 72,275
(357x180 + 20x325 + 3x505); token sharing is the negation of
ex.shares_no_token with plain tokens built as
ex.surface_tokens(seg) / ex.object_tokens(seg) /
ex.th_roles(seg)[0]; shared 12,133 (thEmit 90 / obj 864 /
surface 11,179 by channel priority thEmit>obj>surface),
share-nothing 60,142.  Ranks 1000-1499 are all surface
channel, plain indices 2, 5-7, 9, 10, 12-16, 18-24
(18 segments) against 159
distinct clauses.

Adjudication (every pair read; C = confirmed contradiction:
same actor, same condition, same object, incompatible
requirements; D = no contradiction, grouped by named
rationale below; doubtful pairs would be left as pending,
not folded into D): C 0 / D 500 / pending 0 in this slice.
This does not prove absence of obligation contradictions in
the remaining shared layer or elsewhere.  No GA / freeze /
completion declaration.
"""
import collections
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex

SPEC_SHA256 = "f332266ab30b1886a4648e62ea78cf1032582948f986e4573aa3e990ce07a2f6"
# compiler96 classification transcribed, index 0..553:
# A affirmative duty, P prohibitive duty, M composite duty,
# . non-duty (definition/explanation/undecidable)
CLASS554 = (
    ".AP..AAA.AA.AAAAA.AAAAAAAAA.AAAA.A.AAAA..AAAA.AAA..AAAAAAAAAAAAAAAAAAA"
    "PA.AAAA.......AAA.AAAAAAA...AA....A..AA.A.A.....AAA.A.....A.AAAA....AA"
    "AAAAAAAAAAA..AAA.AA.A.AAA.AA.A...AAAAAAAAAA.AAAAMAAAAAPAAAMAAPAP..AA.."
    "APAAAPAAA.........AAA.P......A..................MAAAA.AA.AAA..AAAAAA.A"
    "AA.AAAAAAA.AAAA.AAAAAAAAA.AAA.AAAAAAA............A.AP...A.A.AAA.AAAAPA"
    "A.AAAAAAAAAA....AAAAAAA.AAAAAAAAP.AAAAA.AAA.AAA.A.A.AA...AA......AP.AA"
    "AAAAAAAAAAAAA..A..AAAAAAPAAPAAAA.AAAAAPAAP..AAPAAAAAAPPAAAAAAAAP.AA.AA"
    "AAAAAAAAAAAAA.AAAAAAAAA.AAAAAA.AAAAAAAA.AAA..AA......AA...AAAAAA"
)
EXPECTED_VERDICTS = {"C": 0, "D": 500, "pending": 0}
# (group code, plain index, verdict, rationale, clause indices)
GROUPS = [
    ('2a', 2, "D", '条項はコンパイラ内部の会計・ローワリング・自動挿入・型/スコープ/診断のMUSTであり、利用者の低級スタック操作・生インデックス・グリッチ注入をunsafe外で行うことを要求しない（stab会計c243・asm起因の復元列自動挿入c311/c312/c371も生成側の義務で、隔離対象の利用者操作ではない）', (241, 243, 244, 245, 247, 251, 252, 253, 259, 260, 307, 309, 310, 311, 312, 329, 345, 353, 354, 359, 361, 362, 369, 370, 371, 386, 498)),
    ('2b', 2, "D", 'Modify未規定入力・操作の診断停止MUSTであり、低級操作の隔離とは行為が異なり、unsafe外の低級操作を許すものでもない', (221,)),
    ('5a', 5, "D", '輪郭入力をソース宣言から推測補完する禁止であり、plainの導出対象（射影・デルタ・IUP・メモリ割当・テーブル項目）とは対象が異なり境界は補完的', (5,)),
    ('5b', 5, "D", 'メタオブジェクトのVMメモリ格納禁止・Continuous変位場のStorage保持禁止であり、メモリ割当の導出は禁止対象物の格納ではない', (33, 416)),
    ('5c', 5, "D", '静的解析範囲・拘束競合・生成配置・診断優先等の個別禁止/不変条件であり、plainの導出義務と対象・行為が異なる', (80, 81, 87, 156, 163, 168, 212, 304, 306, 318, 330, 344, 422, 423, 447, 486)),
    ('6a', 6, "D", '曖昧入力を黙って実装依存結果へ変換しない/ヒューリスティックで黙って候補を選ばない禁止であり、結果が変わる曖昧ケースの診断と同方向で補完的', (4, 497)),
    ('6b', 6, "D", '結果を変えないundetermined対を診断理由にしない禁止であり、plainの条件（生成結果が変わる曖昧ケース）と条件が互斥で境界が一致する', (149,)),
    ('6c', 6, "D", '近似・作業量上限・物理配置・資源診断・未知書き込み分類で受理/診断を変えない制約であり、曖昧ケース診断の履行方法への制約として同時履行可能', (134, 135, 222, 232, 333)),
    ('6d', 6, "D", 'Safeアクセス診断方式の切替禁止・表現正規化禁止であり、セレクタ抽出の曖昧診断とは対象が異なる', (55, 152)),
    ('7a', 7, "D", '曖昧入力の黙った変換禁止・輪郭入力の推測補完禁止・壊れたフォント出力禁止であり、与えられた輪郭を論理スキーマへ写して判定することと補完的（写像は欠落の推測でも黙った変換でもない）', (4, 5, 427, 428)),
    ('7b', 7, "D", '厳密有理数判定・被覆率/臨界位置の全考慮・使用箇所単位の同点判定・最適化不変等の判定方法への制約であり、写像後の判定と同時履行可能', (92, 111, 113, 126, 139, 142, 229)),
    ('7c', 7, "D", 'Standalone既定値のModify自動適用・配置/幾何操作の文脈禁止・診断優先・入力ファイル/部分出力等の個別禁止であり、スキーマ写像・判定とは対象・行為が異なる', (220, 233, 267, 272, 300, 372, 429, 486, 488, 489, 491, 492, 514)),
    ('9a', 9, "D", 'ゼロ幅グリフ例外でもTH063の16bit範囲検査は引き続き適用すると明記され、座標int16範囲外をTH063とするplainと連続する', (272,)),
    ('9b', 9, "D", '欠落・不正・重複した輪郭項目をTH071/TH070/TH072としTH004/TH067へ化けさせない禁止であり、plainは座標int16範囲外をスキーマ違反ではないと明示してTH063とするため条件が互斥で、TH063自体は禁止されていない', (496,)),
    ('9c', 9, "D", '添字範囲・静的解析範囲・同点候補選択・拘束競合・シャドーイング・部分出力等の個別禁止であり、座標範囲のTH063処分と条件・コード・行為が異なる', (50, 73, 80, 81, 82, 86, 95, 97, 121, 123, 124, 134, 141, 147, 163, 170, 178, 182, 212, 223, 300, 306, 318, 333, 337, 350, 357, 413, 422, 423, 467, 468, 491, 492, 497, 501, 507)),
    ('10a', 10, "D", 'onCurve省略をon-curveとみなさない禁止・輪郭数0グリフを抽出省略で素通りさせない禁止であり、空輪郭をスキーマ違反とし空白グリフの明示を要求する入力厳格化と補完的', (10, 186)),
    ('10b', 10, "D", '欠落・不正・重複グリフへの推測による幾何/資源診断の禁止であり、plainは入力表現の要求であって当該診断の送出を要求しない', (11,)),
    ('10c', 10, "D", '候補辺形成・同点・配置・複合グリフ幾何禁止・stab確保等の個別禁止であり、空輪郭/空白グリフの表現要求と対象・行為が異なる', (44, 86, 94, 106, 129, 163, 184, 197, 226, 227, 267, 272, 284, 300, 304, 306, 318, 343, 350, 368, 372, 376, 382, 383, 416, 417, 447, 486, 514)),
    ('12a', 12, "D", '推測による幾何/資源診断（TH002/TH004/TH067/TH108/TH069等）の禁止であり、plainのTH070は未知字段・型不一致・unitsPerEm不一致という確定条件のプロファイル診断で禁止集合に含まれない', (11,)),
    ('12b', 12, "D", 'tape配置・拘束競合・重複宣言・複合グリフ禁止・部分出力等の個別禁止であり、未知字段等のTH070処分と条件・コード・行為が異なる', (44, 86, 184, 186, 197, 212, 227, 267, 272, 284, 300, 304, 343, 350, 368, 372, 376, 382, 383, 417, 447, 486, 514)),
    ('13a', 13, "D", '欠落・不正・重複をTH071/TH070/TH072とし候補不在のTH004/TH067へ化けさせない禁止であり、対応の欠落・重複を候補不在と区別するplainの運用化そのもので補完的', (496,)),
    ('13b', 13, "D", '推測診断禁止と静的拘束の重複禁止であり、前者は区別の帰結と整合し、後者は重複の対象（同一頂点・同一軸の拘束）が輪郭対応の重複と異なる', (11, 86)),
    ('14a', 14, "D", '輪郭入力の推測補完禁止・推測による幾何/資源診断禁止・輪郭数0グリフの素通り禁止であり、欠落TH071/重複・複合への非空項目TH072という確定条件の対応診断と補完的', (5, 11, 186)),
    ('14b', 14, "D", 'ブロック/メトリクスの重複宣言禁止（TH050）であり、輪郭項目の重複（TH072）とは重複の対象が異なる', (197,)),
    ('14c', 14, "D", '同点候補選択・拘束競合・シャドーイング・配置・部分出力等の個別禁止であり、輪郭対応のTH071/TH072処分と条件・コード・行為が異なる', (24, 44, 50, 73, 82, 86, 97, 121, 123, 124, 129, 134, 138, 141, 147, 149, 158, 159, 163, 169, 173, 178, 184, 212, 223, 227, 272, 300, 304, 306, 318, 333, 337, 343, 350, 357, 368, 372, 376, 413, 417, 424, 447, 458, 486, 491, 492, 497, 501, 507, 514)),
    ('15a', 15, "D", '推測診断禁止・化け禁止・輪郭数0素通り禁止の対象は欠落・不正・重複した輪郭項目であり、明示された空輪郭contours:[]は欠落ではなく現存する正規項目のため条件が互斥で、TH004/TH108/TH069の既存規則適用と境界が一致する（1.1.2節5項の同一段落）', (11, 496, 186)),
    ('15b', 15, "D", '候補対形成・同点候補の絞り込み/TH067化・結果を変えないundetermined対の診断化・表現正規化の禁止であり、候補なしTH004/Contour[i]のTH108/輪郭数0副作用TH069とは条件が異なる', (101, 108, 109, 114, 121, 140, 141, 149, 152)),
    ('15c', 15, "D", '検証/生成の抽出規則一致・配置・診断優先・Modify固定値適用禁止・部分出力等の個別禁止/不変条件であり、明示空輪郭への既存規則適用と対象・行為が異なる', (44, 59, 86, 138, 184, 190, 197, 220, 226, 227, 272, 284, 300, 304, 318, 343, 350, 368, 372, 376, 383, 413, 417, 419, 420, 424, 458, 486, 497, 514)),
    ('16a', 16, "D", '欠落・不正・重複した輪郭項目の化け禁止であり、BOM/UTF-8/文字列/数値リテラルの字句不正TH001とは入力カテゴリが互斥', (496,)),
    ('16b', 16, "D", '推測幾何診断・tape配置・単位比較/代入・しきい値変更・シャドーイング・幾何操作配置の個別禁止であり、字句不正のTH001処分と条件・コードが異なる', (11, 44, 60, 68, 86, 115, 116, 173, 267, 304)),
    ('18a', 18, "D", '欠落・不正・重複した輪郭項目の化け禁止であり、未終了コメントTH034/最初の字句エラー報告とは入力カテゴリが互斥', (496,)),
    ('18b', 18, "D", '添字・単位演算・同点候補・拘束・部分出力等の個別禁止であり、字句エラーの優先・報告順序と条件・コード・行為が異なる', (5, 50, 60, 61, 73, 82, 86, 97, 113, 121, 123, 124, 134, 141, 147, 158, 163, 178, 212, 223, 272, 300, 306, 318, 333, 337, 357, 413, 458, 491, 492, 497, 501, 507)),
    ('19a', 19, "D", '既存の権限・定数・範囲診断の優先、TH068のTH002に対する優先、配置禁止におけるTH022/TH032優先であり、明示された例外・具体規則を優先するplainと優先規則同士が整合する', (170, 300, 304)),
    ('19b', 19, "D", '兄弟ブロックでの同名新規宣言の合法化、明示kerning挿入の例外、ゼロ幅グリフのTH201抑制例外であり、条項内に明示された例外としてplainの優先原則と整合する', (173, 226, 272)),
    ('19c', 19, "D", 'tape宣言スコープ・単位比較/代入・別名同点判定・Outer固定・シャドーイング不変・幾何操作配置・例外アーム脱落の禁止であり、いずれも明示規則自体であってplainが挙げる文字列内部/単位サフィックス等の例外はこれらに及ばない', (44, 60, 68, 126, 127, 182, 267, 413)),
    ('20a', 20, "D", '未登録コードTH114の送出禁止であり、plainが送出するのはTH001でコードが異なる', (503,)),
    ('20b', 20, "D", '再帰・tape型/配置・単位比較・同点/曖昧診断・資源診断等の個別禁止であり、空白を含む単位記述のTH001処分と条件・コードが異なる', (0, 11, 40, 44, 46, 59, 60, 61, 73, 80, 81, 86, 129, 171, 175, 178, 197, 232, 267, 269, 272, 304)),
    ('21a', 21, "D", 'TH114送出禁止と署名付き入力のTH070処分であり、plainが送出するのはTH059で条件・コードが異なる', (503, 429)),
    ('21b', 21, "D", '再帰・tape・単位比較・別名同点判定・生成配置・資源診断等の個別禁止であり、最長一致で分割された識別子へのメンバーアクセスTH059処分と条件・コードが異なる', (0, 11, 44, 46, 59, 60, 61, 73, 80, 81, 86, 126, 129, 171, 175, 178, 197, 232, 267, 269, 272, 306, 330)),
    ('22a', 22, "D", '未登録コードTH114の送出禁止であり、plainが送出するのはTH029でコードが異なる', (503,)),
    ('22b', 22, "D", '予約/保護識別子・tape・単位比較・識別子分類・資源診断等の個別禁止であり、FloatPrefix後続識別子のTH029処分と条件・コードが異なる', (0, 11, 22, 24, 40, 44, 46, 59, 60, 61, 73, 80, 81, 86, 129, 171, 173, 175, 178, 185, 197, 232, 267, 269, 272, 330, 350)),
    ('23a', 23, "D", '単位型変数へのスカラー整数0の直接代入禁止で単位付きリテラルを要求する条項であり、有効単位サフィックス密着形を単一の単位付きリテラルとして生成するplainはその履行を可能にする補完関係', (68,)),
    ('23b', 23, "D", '非0/1値の生成禁止・同一区間候補辺の対形成禁止・パス依存スタック深度の残置禁止・注釈による生成バイト列変更禁止であり、いずれもplainのリテラル生成とは生成の対象が異なる', (84, 102, 211, 463)),
    ('23c', 23, "D", '添字・単位比較・同点候補・配置・部分出力等の個別禁止であり、有効単位サフィックスの単一リテラル化と条件・行為が異なる', (50, 60, 73, 82, 86, 97, 121, 123, 124, 126, 129, 134, 141, 147, 163, 178, 212, 222, 223, 233, 272, 300, 306, 318, 333, 337, 357, 413, 416, 417, 486, 491, 492, 496, 497, 501, 507, 514)),
    ('24a', 24, "D", '予約/保護識別子の宣言禁止・中間構造の単独評価禁止・識別子の大小文字分類禁止・ConstrainToへの定数トークン禁止であり、16進リテラル後続識別子の分割とメンバーアクセスTH059処分とは条件が異なる', (22, 24, 34, 185, 269)),
    ('24b', 24, "D", '再帰・tape・単位比較/代入・同点候補・しきい値/帯幅変更・配置・部分出力等の個別禁止であり、plainの字句分割・TH059処分と条件・コード・行為が異なる', (0, 11, 40, 44, 46, 50, 59, 60, 61, 68, 73, 80, 81, 82, 86, 97, 121, 123, 124, 126, 129, 134, 141, 143, 147, 150, 163, 171, 173, 175, 178, 197, 212, 223, 232, 267, 272, 300, 306, 318)),
]


def population(spec):
    cur, fence, cand = None, False, []
    for i, line in enumerate(spec.splitlines(), 1):
        if line.startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        m = ex.HEADING.match(line)
        if m:
            if m.group(2) == "7.4":
                break
            cur = m.group(2)
            continue
        for seg in ex.segments(line):
            if cur == "1.2" or ex.markers_in(seg):
                continue
            if any(p.search(seg) for _n, p in ex.AMB_MARKERS):
                continue
            if seg.strip().rstrip("。").endswith("する"):
                cand.append((i, cur, seg.strip()))
    return cand


def pairing(cand, clauses):
    duties = [i for i, k in enumerate(CLASS554) if k in "APM"]
    live = [(j, c) for j, c in enumerate(clauses)
            if not c["mention"] and not c["historical"]]
    must = [(j, c) for j, c in live if c["modality"] == "must"]
    mustnot = [(j, c) for j, c in live
               if c["modality"] == "mustNot"]
    pairs = []
    for i in duties:
        seg = cand[i][2]
        plain = dict(surface_tokens=ex.surface_tokens(seg),
                     obj_tokens=ex.object_tokens(seg),
                     th_emit=ex.th_roles(seg)[0])
        opps = []
        if CLASS554[i] in "AM":
            opps += mustnot
        if CLASS554[i] in "PM":
            opps += must
        for j, c in opps:
            if ex.shares_no_token(plain, c):
                channel = None
            elif set(plain["th_emit"]) & set(c["th_emit"]):
                channel = 0
            elif plain["obj_tokens"] & c["obj_tokens"]:
                channel = 1
            else:
                channel = 2
            pairs.append((channel, i, j))
    return duties, must, mustnot, pairs


def validate(groups, slice_pairs):
    codes = [g[0] for g in groups]
    assert len(codes) == len(set(codes)), "duplicate group code"
    mine = []
    verdicts = collections.Counter()
    for code, plain, verdict, why, clause_idx in groups:
        assert verdict in ("C", "D", "pending"), (code, verdict)
        assert why.strip(), (code, "rationale required")
        assert clause_idx, (code, "empty group")
        verdicts[verdict] += len(clause_idx)
        mine += [(plain, j) for j in clause_idx]
    assert len(mine) == len(set(mine)), "duplicate pair"
    assert sorted(mine) == sorted(slice_pairs), (
        "coverage mismatch",
        sorted(set(slice_pairs) - set(mine))[:5],
        sorted(set(mine) - set(slice_pairs))[:5])
    got = {k: verdicts.get(k, 0) for k in EXPECTED_VERDICTS}
    assert got == EXPECTED_VERDICTS, got
    return got


def main():
    checks = 0
    spec = open(ex.SPEC, encoding="utf-8").read()
    assert hashlib.sha256(spec.encode()).hexdigest() == SPEC_SHA256
    checks += 1
    cand = population(spec)
    assert len(cand) == 554, len(cand)
    assert len(CLASS554) == 554
    assert collections.Counter(CLASS554) == {
        "A": 357, "P": 20, "M": 3, ".": 174}
    checks += 1
    _ch, _sections, clauses = ex.extract(spec)
    assert len(clauses) == 527
    duties, must, mustnot, pairs = pairing(cand, clauses)
    assert len(duties) == 380
    assert len(must) == 325 and len(mustnot) == 180
    assert len(pairs) == 72275, len(pairs)
    checks += 1
    shared = sorted((p for p in pairs if p[0] is not None),
                    key=lambda p: (p[0], p[1], p[2]))
    assert len(shared) == 12133, len(shared)
    assert collections.Counter(p[0] for p in shared) == {
        0: 90, 1: 864, 2: 11179}
    assert len(pairs) - len(shared) == 60142
    checks += 1
    sl = shared[1000:1500]
    assert len(sl) == 500
    assert all(p[0] == 2 for p in sl), "slice is surface channel"
    assert sorted(set(p[1] for p in sl)) == \
        [2, 5, 6, 7, 9, 10, 12, 13, 14, 15, 16, 18, 19, 20,
         21, 22, 23, 24]
    assert len(set(p[2] for p in sl)) == 159
    slice_pairs = [(p[1], p[2]) for p in sl]
    checks += 1
    verdicts = validate(GROUPS, slice_pairs)
    checks += 1
    # negative controls: dropped pair, duplicated pair,
    # verdict flip, and pair moved to another plain must all
    # be rejected
    g0 = GROUPS[0]
    bad_variants = [
        [(g0[0], g0[1], g0[2], g0[3], g0[4][:-1])] + GROUPS[1:],
        [(g0[0], g0[1], g0[2], g0[3], g0[4] + g0[4][:1])]
        + GROUPS[1:],
        [(g0[0], g0[1], "C", g0[3], g0[4])] + GROUPS[1:],
        [(g0[0], g0[1] + 1, g0[2], g0[3], g0[4])] + GROUPS[1:],
    ]
    for bad in bad_variants:
        try:
            validate(bad, slice_pairs)
        except AssertionError:
            pass
        else:
            raise AssertionError("negative control accepted")
    checks += 1
    print(f"PASS {checks} checks: population 554, duties 380, "
          f"pairs 72275, shared 12133 (90/864/11179), "
          f"slice ranks 1000-1499 = 500 surface pairs, "
          f"verdicts {verdicts}, groups {len(GROUPS)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
