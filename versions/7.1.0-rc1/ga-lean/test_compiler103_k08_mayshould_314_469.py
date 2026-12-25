"""K08 compiler103 system 3/4: token-sharing may/should x
mustNot pairs, ranks 314-469 of 626
(reports/compiler103-k08-mayshould-314-469.md).

Self-contained: the population is recomputed from the spec
with ga-lean/extract_semantic71.py extract(); live clauses
(mention and historical excluded) are may 11, should 5 and
mustNot 180.  Token sharing is the negation of
ex.shares_no_token (no shared surface token, backtick object
token or thEmit diagnostic code means share-nothing).
may x mustNot = 1980 pairs, of which shared 424 and
share-nothing 1556; should x mustNot = 900 pairs, of which
shared 202 and share-nothing 698; shared total 626.  The
assigned slice is ranks 314-469 (156 pairs) of the shared
pairs sorted by (modality rank may=0, should=1, may/should
clause index in extract order, mustNot clause index in
extract order): may 110 (clause 455 tail 7 of 52, 474 all
55, 476 all 36, 487 all 12) and should 46 (clause 136 all
43, 154 head 3 of 36), against 76 distinct mustNot clauses.

Adjudication criteria (fixed across the four systems):
C = confirmed contradiction (same actor, same condition,
same object, where the act the may permits is exactly what
the mustNot forbids with no exception or priority rule; for
should, a same-scope conflict where following the
recommendation necessarily violates the mustNot is also C,
while avoidable tension from an optional recommendation is
counted separately as T).  T = normative tension (not a
strict contradiction, but tension remains, e.g. a should
recommending a forbidden act in the same scope).
D = no contradiction (different object, condition or stage,
or separated by an exception/priority rule).
H = held (not decidable from the text).
Every pair was read; rationale groups are named in GROUPS,
each pair's group is pinned in ADJ and mechanically checked
for exact coverage with zero omission/duplication:
C 0; T 0; D 156; H 0 -- within this slice only.  Absence of
obligation contradictions is NOT proven; all other slices
remain unadjudicated here.  No GA / freeze / completion
declaration.  Spec SHA-256
d46f7e44dfe66ba29f9b886948199748394094c04539f216861baa1abcdd590f.
"""

import collections
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex

SPEC_SHA256 = ("0aa1cb93dbc31fc2241f45a03c253bb340d87c46b610"
               "4318392c1e2ea54225f2")
RANK_LO, RANK_HI = 314, 470  # slice is ranks [314, 470)

GROUPS = {
    '455a': '近接候補群。may455は設定auto_remove_referencing_glyphs=trueの明示オプトインに限り、原因が全てglyph_instr=replaceの非対象グリフであるときにそれらを空操作対象として自動追加し既存命令を除去してよい（除去グリフの報告必須）という条件付き許可である。条項491/492（失敗時に部分出力を残す禁止）、501（致命的エラー時の出力生成禁止）、514（壊れたフォント・部分出力の生成禁止）に対し、解消できない原因が混ざる場合は部分除去せずTH073とする明示規則があり、許可は部分出力・壊れた出力の生成を認めない。',
    '455b': '条項496（輪郭項目不正をTH004/TH067へ化けさせる禁止）、497（抽出が曖昧な場合にヒューリスティックで黙って候補を選ぶ禁止。自動除去は利用者の明示設定と全原因がreplace非対象グリフという条件に基づき、除去グリフの報告も必須であるため、黙った候補選択ではない）、507（実行時エラーの通常完了扱い禁止）は診断・実行段階の規則であり、自動除去の許可と対象が異なる。なお本スライスに含まれるのはmay455の共有ペア52件中末尾7件のみで、先行45件は前スライスに属する。',
    '474a': '近接候補群。may474はstabを使用し、かつ既存maxp.maxStorage==0（既存コードがStorageを使わないことが保証される）場合に限りスロット0をSTORAGE_HOST_TIMEとして使用してよいという条件付き許可である。条項2（物理上限超過の黙った切り捨て禁止）・231（正規算定で上限を超えるプログラムの受理禁止）に対し、許可は上限超過の切り捨て・受理を認めず資源算定は別途適用される。条項50（範囲外動的添字で隣接スロットへ黙ってアクセスする禁止）に対しスロット0は指定された予約レジスタであり範囲外アクセスではない。条項227（グローバルtapeとグリフtapeのスロット重ね禁止）・417（stab確保量を同一グリフのユーザーローカル・スクラッチ・tapeと重ねる禁止）はtape・確保量の割当規則であり、既存Storage不使用が保証されたスロット0のホスト時間レジスタ使用とは対象が分かれる。条項229（任意最適化等でStorage量の判定を変える禁止）に対し本項は条件が固定された列挙規則であり任意選択ではない。条項358（再帰呼び出しの全面禁止）はスロット0使用に再帰の許可を含まない。条項416（Continuous変位場全体をStorageへ保持する禁止）に対しスロット0はホスト駆動時間レジスタであり変位場の保持ではない。条項467/468（既存コードの参照先を変更する禁止）に対し、maxStorage==0の条件により既存コードはStorageを参照しておらず、参照先の変更は生じない。',
    '474b': '近接候補群。条項372（prep・fpgm関数内・トップレベル宣言でのstab使用禁止TH022）、382/383（複合グリフでのstab配置禁止TH032、compose前の記述もTH032）はstab自体の文脈禁止であり、may474は合法なstab使用が前提のModify ProfileにおけるStorage[0]共存規則であって、禁止文脈でのstab使用を許可しない。条項187（stabプロパティ等の文法位置でも名前解決を省略する禁止）は名前解決の規則であり対象が異なる。',
    '474c': '条項211（パス依存スタック深度を黙って生成コードへ残す禁止）、212（効果不確定時の生成継続禁止TH115）、222（物理配置の選択で受理可否・資源診断・生成意味論を変える禁止）、223（列挙外の配置・形式変更禁止）に対し、スロット0使用は5.7.7.4に列挙された規範配置であり、条件（stab使用かつmaxStorage==0）も固定されているため、任意の配置選択で意味論を変えるものではない。',
    '474d': '条項22（予約識別子をユーザー定義識別子として使用する禁止）、73（tape動的添字へのTH044送出禁止）、82/84（非0/1の波及・生成禁止）、86（冪等重複へのTH203送出禁止）、97/121/123/124/126/134/141/147（抽出候補形成・同点・使用メンバー・事前判定・undeterminedの限定）、163/306（SHP形式）、170（範囲外raw_pt救済禁止）、178（return整合性TH021）、182/350（シャドーイング規則）、272（TH201送出禁止）、300（TH002報告禁止）、318（MIRP形式）、330（SHPIX変位事前格納）、333/337（解析不変性）、357（TH019位置不変性）、387（ガード省略波及禁止）、413（stab例外アーム脱落禁止）、422/423（予約語・EBNF・診断優先順位変更禁止）、491/492（部分出力禁止）、496（診断化け禁止）、497（曖昧選択禁止）、501（致命的エラー時の出力生成禁止）、503（TH114送出禁止）、507（通常完了扱い禁止）は対象・診断・段階が異なる。',
    '476a': '近接候補群。may476は設定stab_host_time="relocate"を明示した場合に限りSTORAGE_HOST_TIMEをBaseStorage以降の専用スロットへ再配置してよいという条件付き許可であり、再配置先はTrue#割当範囲の先頭に確保し他の用途と重ねてはならないこと、ホスト側の書込み責任を設定プロファイルと出力レポートに明記することが同項で義務付けられている。条項227（tapeスロット重ね禁止）・417（stab確保量の重ね禁止）とは専用スロット確保により同方向である。条項50（範囲外隣接スロットアクセス禁止）に対し再配置先は割当範囲内の専用スロットである。条項223（列挙外配置変更禁止）に対し再配置は列挙された規範配置である。条項330（SHPIX変位量の一時スロット事前格納）は生成列の形式規則、358（再帰呼び出し全面禁止）は再配置に再帰許可を含まない。',
    '476b': '条項226（保持GPOS/GSUBのLookup順序変更禁止。明示kerning挿入の例外を含む）、272（ゼロ幅グリフへのTH201送出禁止。明示advance宣言が条件）、488/489（入力ファイルは読み取り専用で開き書き換える禁止。共有語は「専用」のみ）はいずれも再配置先スロットの割当とは対象が異なる。再配置は出力側の割当であり入力ファイルの書き換えではない。',
    '476c': '条項73（tape動的添字へのTH044送出禁止）、82（非0/1波及禁止）、86（TH203送出禁止）、97/121/123/124/134/141/147（抽出候補形成・同点・事前判定・undeterminedの限定）、163/306（SHP形式）、178（return整合性TH021）、212（生成継続禁止）、300（TH002報告禁止）、318（MIRP形式）、333/337（解析不変性）、357（TH019位置不変性）、413（stab例外アーム脱落禁止）、491/492（部分出力禁止）、496（診断化け禁止）、497（曖昧選択禁止）、501（致命的エラー時の出力生成禁止）、507（通常完了扱い禁止）は対象・診断・段階が異なる。',
    '487a': '近接候補群。may487はhead.indexToLocFormatを出力サイズに応じて選択してよいという、5.7.8再計算におけるシリアライザの形式選択の許可である。条項222（物理配置の選択で受理可否・資源上限診断・生成コード意味論を変える禁止）・229（任意最適化等でサイズ等の判定を変える禁止）に対し、loca形式は同一オフセット列の表現形式であり、出力サイズに応じた選択は受理可否・生成意味論を変える任意配置ではない。条項233（上限超過フォントの黙った出力禁止）、427/428（黙って変換して壊れたフォントを出力する禁止）、429（実署名DSIGを保持して出力する禁止TH070）、501（致命的エラー時の出力生成禁止）に対し、許可はサイズに適合しない形式の選択や壊れた出力・DSIG保持・致命的エラー時の出力を認めない。',
    '487b': '条項149（結果を変えないundetermined対を診断理由にする禁止）、234（Dead関数を出力へ含める禁止）、306（SHP形式）、318（MIRP形式）、330（SHPIX変位事前格納）は抽出診断・出力範囲・生成形式の規則であり、loca形式の選択と対象が異なる。',
    '136a': '近接候補群。should136は病的に自己交差する輪郭で抽出が超線形時間を要し得る場合も、黙って候補を切り捨てるのではなくContour[i].Extremesやraw_ptによる明示指定へ誘導すべきであるという診断・案内の推奨である。条項34（Contour[expr].Extremes等の中間構造を単独の式や変数束縛の値として評価する禁止）に対し、誘導は明示指定の利用案内であり中間構造の単独評価を推奨しない。条項170（範囲外raw_ptを拘束述語で救済する禁止）に対し、誘導は範囲外raw_ptの救済を認めず既存診断が優先する。条項267（トップレベル宣言でのContour・raw_pt記述禁止TH022）、372（prep・fpgm・トップレベルでの幾何操作・raw_pt禁止TH022）、382/383（複合グリフでのContour・raw_pt禁止TH032）は文脈禁止であり、グリフ内抽出の文脈での明示指定への誘導は禁止文脈での使用を推奨しないため、同一範囲で禁止行為を推奨する緊張（T）には当たらない。',
    '136b': '条項86（拘束競合TH068・冪等重複へのTH203送出禁止）、97（曲線区間候補を一部の弦の両端だけへ切り詰める禁止。候補の黙った切り捨てをしない推奨と同方向で対象は区間構成頂点である）、101/108/109/114/121/123/124/140/141（候補対形成・同点・使用メンバーの限定）、134（浮動小数点近似で結論を変える禁止）、147/149（undetermined判定・診断理由化の限定。誘導は超線形時間の場合の案内であり、結果を変えないundetermined対を診断理由にすることではない）、152（表現正規化禁止）、413（stab例外アーム脱落禁止）、497（曖昧な場合にヒューリスティックで黙って候補を選ぶ禁止。明示指定への誘導は同方向である）は抽出判定の規則であり、推奨に従ってもこれらに違反しない。',
    '136c': '条項50（動的添字範囲外アクセス禁止）、73（tape動的添字へのTH044送出禁止）、82（非0/1波及禁止）、163/306（SHP形式）、178（return整合性TH021）、212（生成継続禁止）、223（列挙外配置変更禁止）、272（TH201送出禁止）、300（TH002報告禁止）、318（MIRP形式）、333/337（解析不変性）、357（TH019位置不変性）、447（Phantom PointsをContour・抽出等に含める禁止。誘導先の明示指定は実輪郭頂点を対象とする）、491/492（部分出力禁止）、496（診断化け禁止）、501（致命的エラー時の出力生成禁止）、507（通常完了扱い禁止）は対象・診断・段階が異なる。',
    '154a': '近接候補群。should154はTH004/TH067の診断ではContour[i].Extremes、unsafe(RawPoints)のraw_pt、コンポーネント側グリフへのヒント付与など明示指定への誘導を含めるべきであるという診断文面の推奨である。条項11（輪郭項目が欠落・不正・重複しているグリフについて依存する幾何・資源診断を推測で送出する禁止）に対し、推奨は送出される診断への誘導の包含であり、推測診断の送出自体を推奨しない。条項34（Contour[expr].Extremes等の中間構造の単独評価・束縛禁止）に対し誘導は利用案内であり単独評価ではない。条項44（unsafe内部ブロック等でのtape宣言禁止TH045）に対し、unsafe(RawPoints)はraw_ptの権限指定でありtape宣言とは対象が異なる。いずれも同一範囲で禁止行為を推奨する緊張（T）には当たらない。なお本スライスに含まれるのはshould154の共有ペア36件中先頭3件のみで、残り33件は次スライスに属する。',
}

# (modality rank may=0/should=1, may/should clause idx,
#  mustNot clause idx, verdict, group) in slice-rank order;
# verdict C = confirmed contradiction, T = normative
# tension, D = no contradiction, H = held (only D here).
ADJ = [
    (0, 455, 491, 'D', '455a'),
    (0, 455, 492, 'D', '455a'),
    (0, 455, 496, 'D', '455b'),
    (0, 455, 497, 'D', '455b'),
    (0, 455, 501, 'D', '455a'),
    (0, 455, 507, 'D', '455b'),
    (0, 455, 514, 'D', '455a'),
    (0, 474, 2, 'D', '474a'),
    (0, 474, 22, 'D', '474d'),
    (0, 474, 50, 'D', '474a'),
    (0, 474, 73, 'D', '474d'),
    (0, 474, 82, 'D', '474d'),
    (0, 474, 84, 'D', '474d'),
    (0, 474, 86, 'D', '474d'),
    (0, 474, 97, 'D', '474d'),
    (0, 474, 121, 'D', '474d'),
    (0, 474, 123, 'D', '474d'),
    (0, 474, 124, 'D', '474d'),
    (0, 474, 126, 'D', '474d'),
    (0, 474, 134, 'D', '474d'),
    (0, 474, 141, 'D', '474d'),
    (0, 474, 147, 'D', '474d'),
    (0, 474, 163, 'D', '474d'),
    (0, 474, 170, 'D', '474d'),
    (0, 474, 178, 'D', '474d'),
    (0, 474, 182, 'D', '474d'),
    (0, 474, 187, 'D', '474b'),
    (0, 474, 211, 'D', '474c'),
    (0, 474, 212, 'D', '474c'),
    (0, 474, 222, 'D', '474c'),
    (0, 474, 223, 'D', '474c'),
    (0, 474, 227, 'D', '474a'),
    (0, 474, 229, 'D', '474a'),
    (0, 474, 231, 'D', '474a'),
    (0, 474, 272, 'D', '474d'),
    (0, 474, 300, 'D', '474d'),
    (0, 474, 306, 'D', '474d'),
    (0, 474, 318, 'D', '474d'),
    (0, 474, 330, 'D', '474d'),
    (0, 474, 333, 'D', '474d'),
    (0, 474, 337, 'D', '474d'),
    (0, 474, 350, 'D', '474d'),
    (0, 474, 357, 'D', '474d'),
    (0, 474, 358, 'D', '474a'),
    (0, 474, 372, 'D', '474b'),
    (0, 474, 382, 'D', '474b'),
    (0, 474, 383, 'D', '474b'),
    (0, 474, 387, 'D', '474d'),
    (0, 474, 413, 'D', '474d'),
    (0, 474, 416, 'D', '474a'),
    (0, 474, 417, 'D', '474a'),
    (0, 474, 422, 'D', '474d'),
    (0, 474, 423, 'D', '474d'),
    (0, 474, 467, 'D', '474a'),
    (0, 474, 468, 'D', '474a'),
    (0, 474, 491, 'D', '474d'),
    (0, 474, 492, 'D', '474d'),
    (0, 474, 496, 'D', '474d'),
    (0, 474, 497, 'D', '474d'),
    (0, 474, 501, 'D', '474d'),
    (0, 474, 503, 'D', '474d'),
    (0, 474, 507, 'D', '474d'),
    (0, 476, 50, 'D', '476a'),
    (0, 476, 73, 'D', '476c'),
    (0, 476, 82, 'D', '476c'),
    (0, 476, 86, 'D', '476c'),
    (0, 476, 97, 'D', '476c'),
    (0, 476, 121, 'D', '476c'),
    (0, 476, 123, 'D', '476c'),
    (0, 476, 124, 'D', '476c'),
    (0, 476, 134, 'D', '476c'),
    (0, 476, 141, 'D', '476c'),
    (0, 476, 147, 'D', '476c'),
    (0, 476, 163, 'D', '476c'),
    (0, 476, 178, 'D', '476c'),
    (0, 476, 212, 'D', '476c'),
    (0, 476, 223, 'D', '476a'),
    (0, 476, 226, 'D', '476b'),
    (0, 476, 227, 'D', '476a'),
    (0, 476, 272, 'D', '476b'),
    (0, 476, 300, 'D', '476c'),
    (0, 476, 306, 'D', '476c'),
    (0, 476, 318, 'D', '476c'),
    (0, 476, 330, 'D', '476a'),
    (0, 476, 333, 'D', '476c'),
    (0, 476, 337, 'D', '476c'),
    (0, 476, 357, 'D', '476c'),
    (0, 476, 358, 'D', '476a'),
    (0, 476, 413, 'D', '476c'),
    (0, 476, 417, 'D', '476a'),
    (0, 476, 488, 'D', '476b'),
    (0, 476, 489, 'D', '476b'),
    (0, 476, 491, 'D', '476c'),
    (0, 476, 492, 'D', '476c'),
    (0, 476, 496, 'D', '476c'),
    (0, 476, 497, 'D', '476c'),
    (0, 476, 501, 'D', '476c'),
    (0, 476, 507, 'D', '476c'),
    (0, 487, 149, 'D', '487b'),
    (0, 487, 222, 'D', '487a'),
    (0, 487, 229, 'D', '487a'),
    (0, 487, 233, 'D', '487a'),
    (0, 487, 234, 'D', '487b'),
    (0, 487, 306, 'D', '487b'),
    (0, 487, 318, 'D', '487b'),
    (0, 487, 330, 'D', '487b'),
    (0, 487, 427, 'D', '487a'),
    (0, 487, 428, 'D', '487a'),
    (0, 487, 429, 'D', '487a'),
    (0, 487, 501, 'D', '487a'),
    (1, 136, 34, 'D', '136a'),
    (1, 136, 50, 'D', '136c'),
    (1, 136, 73, 'D', '136c'),
    (1, 136, 82, 'D', '136c'),
    (1, 136, 86, 'D', '136b'),
    (1, 136, 97, 'D', '136b'),
    (1, 136, 101, 'D', '136b'),
    (1, 136, 108, 'D', '136b'),
    (1, 136, 109, 'D', '136b'),
    (1, 136, 114, 'D', '136b'),
    (1, 136, 121, 'D', '136b'),
    (1, 136, 123, 'D', '136b'),
    (1, 136, 124, 'D', '136b'),
    (1, 136, 134, 'D', '136b'),
    (1, 136, 140, 'D', '136b'),
    (1, 136, 141, 'D', '136b'),
    (1, 136, 147, 'D', '136b'),
    (1, 136, 149, 'D', '136b'),
    (1, 136, 152, 'D', '136b'),
    (1, 136, 163, 'D', '136c'),
    (1, 136, 170, 'D', '136a'),
    (1, 136, 178, 'D', '136c'),
    (1, 136, 212, 'D', '136c'),
    (1, 136, 223, 'D', '136c'),
    (1, 136, 267, 'D', '136a'),
    (1, 136, 272, 'D', '136c'),
    (1, 136, 300, 'D', '136c'),
    (1, 136, 306, 'D', '136c'),
    (1, 136, 318, 'D', '136c'),
    (1, 136, 333, 'D', '136c'),
    (1, 136, 337, 'D', '136c'),
    (1, 136, 357, 'D', '136c'),
    (1, 136, 372, 'D', '136a'),
    (1, 136, 382, 'D', '136a'),
    (1, 136, 383, 'D', '136a'),
    (1, 136, 413, 'D', '136b'),
    (1, 136, 447, 'D', '136c'),
    (1, 136, 491, 'D', '136c'),
    (1, 136, 492, 'D', '136c'),
    (1, 136, 496, 'D', '136c'),
    (1, 136, 497, 'D', '136b'),
    (1, 136, 501, 'D', '136c'),
    (1, 136, 507, 'D', '136c'),
    (1, 154, 11, 'D', '154a'),
    (1, 154, 34, 'D', '154a'),
    (1, 154, 44, 'D', '154a'),
]

def population(clauses):
    live = [(i, c) for i, c in enumerate(clauses)
            if not c["mention"] and not c["historical"]]
    left = ([(0, i, c) for i, c in live if c["modality"] == "may"]
            + [(1, i, c) for i, c in live
               if c["modality"] == "should"])
    must_not = [(i, c) for i, c in live
                if c["modality"] == "mustNot"]
    pairs, shared = [], []
    for rank, i, c in left:
        for j, d in must_not:
            pairs.append((rank, i, j))
            if not ex.shares_no_token(c, d):
                shared.append((rank, i, j))
    return live, pairs, sorted(shared)


def validate(adj, want_pairs):
    assert len(adj) == 156, len(adj)
    got = [(r, i, j) for r, i, j, _v, _g in adj]
    assert len(set(got)) == 156, "duplicate pair"
    assert set(got) == want_pairs, "coverage mismatch"
    assert got == sorted(want_pairs), "slice-rank order mismatch"
    counts = collections.Counter(v for _r, _i, _j, v, _g in adj)
    assert counts == {"D": 156}, counts
    used = set()
    for _r, i, _j, _v, gid in adj:
        assert gid in GROUPS and GROUPS[gid].strip(), gid
        assert int(gid.rstrip("abcdefghijklmnopqrstuvwxyz")) == i, (i, gid)
        used.add(gid)
    assert used == set(GROUPS), "unused rationale group"
    return counts


def main():
    checks = 0
    spec = open(ex.SPEC, encoding="utf-8").read()
    assert hashlib.sha256(spec.encode()).hexdigest() == SPEC_SHA256
    _ch, _sections, clauses = ex.extract(spec)
    # 1: clause population
    assert len(clauses) == 527
    assert collections.Counter(c["modality"] for c in clauses) == {
        "must": 326, "mustNot": 182, "may": 12, "should": 6,
        "shouldNot": 1}
    live, pairs, shared = population(clauses)
    assert collections.Counter(c["modality"] for _i, c in live) == {
        "must": 325, "mustNot": 180, "may": 11, "should": 5}
    checks += 1
    # 2: pair universe and token-sharing split
    assert len(pairs) == 2880
    assert collections.Counter(p[0] for p in pairs) == {0: 1980, 1: 900}
    assert len(shared) == 626
    assert collections.Counter(p[0] for p in shared) == {0: 424, 1: 202}
    assert collections.Counter(p[0] for p in pairs
                               if p not in set(shared)) == {
        0: 1556, 1: 698}
    checks += 1
    # 3: assigned slice identity
    sl = shared[RANK_LO:RANK_HI]
    assert len(sl) == 156
    assert sl[0] == (0, 455, 491) and sl[-1] == (1, 154, 44)
    assert collections.Counter(p[0] for p in sl) == {0: 110, 1: 46}
    assert collections.Counter(p[1] for p in sl) == {
        455: 7, 474: 55, 476: 36, 487: 12, 136: 43, 154: 3}
    assert collections.Counter(p[1] for p in shared)[455] == 52
    assert collections.Counter(p[1] for p in shared)[154] == 36
    assert len(set(p[2] for p in sl)) == 76
    checks += 1
    # 4: adjudication coverage / counts / groups
    counts = validate(ADJ, set(sl))
    checks += 1
    # 5: negative controls -- dropped, duplicated, verdict-flipped,
    #    unknown-group and rank-shifted data must be rejected
    bads = [ADJ[:-1],
            ADJ[:-1] + [ADJ[0]],
            [(r, i, j, "C" if k == 0 else v, g)
             for k, (r, i, j, v, g) in enumerate(ADJ)],
            [(r, i, j, "T" if k == 0 else v, g)
             for k, (r, i, j, v, g) in enumerate(ADJ)],
            [(r, i, j, "H" if k == 0 else v, g)
             for k, (r, i, j, v, g) in enumerate(ADJ)],
            [(r, i, j, v, "99z" if k == 0 else g)
             for k, (r, i, j, v, g) in enumerate(ADJ)]]
    for bad in bads:
        try:
            validate(bad, set(sl))
        except AssertionError:
            pass
        else:
            raise AssertionError("negative control accepted")
    for shifted in (shared[313:469], shared[315:471]):
        try:
            validate(ADJ, set(shifted))
        except AssertionError:
            pass
        else:
            raise AssertionError("rank-shifted slice accepted")
    checks += 1
    print(f"PASS {checks} checks: live may 11, should 5, "
          f"mustNot 180, pairs 2880, shared 626 (424/202), "
          f"slice ranks 314-469 (156), verdicts {dict(counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
