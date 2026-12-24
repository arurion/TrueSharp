"""K08 compiler103 system 2/4: may/should x mustNot token-sharing
pairs, ranks 157-313 of 626
(reports/compiler103-k08-mayshould-157-313.md).

Self-contained: live clauses are recomputed from the spec with
ga-lean/extract_semantic71.py extract() (mention/historical
excluded): may 11, should 5, mustNot 180.  Token sharing is the
negation of ex.shares_no_token; may x mustNot sharing = 424 and
should x mustNot sharing = 202, total 626.  Pairs are sorted by
(modality rank may=0, should=1, may/should clause index in
extract order, mustNot clause index in extract order).  The
assigned slice is ranks 157-313 inclusive ([157, 314)): 157
pairs, all may (should pairs start at rank 424), namely may
452 (20 of its 47 sharing pairs; the first 27 belong to the
previous slice), may 453 (16/16), may 454 (76/76) and may 455
(45 of 52; the last 7 belong to the next slice), against 78
distinct mustNot clauses.

Adjudication criteria (fixed across the four systems):
C = confirmed contradiction (same actor, same condition, same
object; the very act may permits is prohibited by mustNot with
no exception/priority rule; for should, following the
recommendation necessarily violates mustNot in the same scope);
T = normative tension (not a strict contradiction, e.g. should
recommends a prohibited act in the same scope but avoidance is
possible); D = no contradiction (different object/condition/
stage, or separated by an exception/priority rule);
H = held (undecidable from the text).  Every pair was read;
rationale groups are named in GROUPS and each pair's group is
pinned in ADJ, mechanically checked for exact coverage with
zero omission/duplication.
Verdicts in this slice: C 0, T 0, D 157, H 0 -- within this
slice only.  Absence of obligation contradictions is NOT
proven; the other slices and all share-nothing pairs remain
outside this adjudication.  No GA / freeze / completion
declaration.  Spec SHA-256
d46f7e44dfe66ba29f9b886948199748394094c04539f216861baa1abcdd590f.
"""

import collections
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex

SPEC_SHA256 = ("e0de0fb6c29f511037a21d472e27336cab04a15a13e8"
               "d2028955f5260cf06955")
RANK_LO, RANK_HI = 157, 314  # slice is ranks 157-313, [157, 314)

GROUPS = {
    '452a': '近接候補群。may452は保持コードをPUSHオペランド実デコード走査で検査し、条件(i)〜(iv)を全て満たす場合に限り受理してよいとする許可である。条項429（実署名付きDSIGは保持して出力せず黙って除去もせずTH070）はテーブル単位の明示的例外で、受理対象の保持コード（既存命令列）にDSIGは含まれない。条項467/468（既存コードの参照先を変更する禁止）とは、CALL/LOOPCALL・CVT参照・WS/RSの不在や保持FDEF確定IDが新規関数範囲外であること等の受理条件自体が旧参照の孤立化・付け替えを防ぐ側であり、参照先は変更されない。条項486（輪郭数0グリフの生成・Payload命令は不保存・不算入、保持される既存命令列は算入）は算定対象の切り分けで、保持コード受理と同方向である。',
    '452b': '条項333/337（区間解析で未知書き込み分類・S・診断・ガードを変える禁止）、357（複数循環でTH019位置を走査順・宣言順で変える禁止）、413（stab例外アームを黙って落とす禁止）、496（輪郭項目不正をTH004/TH067へ化けさせる禁止）、497（曖昧抽出をヒューリスティックで黙って選ぶ禁止）に対し、may452の走査は孤立参照について仕様が定めた静的証明の範囲そのものであり、任意の追加解析や候補選択ではない。条件を満たさなければTH073で止まる側であり、診断の化け・位置変更・黙った選択は許可されていない。',
    '452c': '条項318（生成するMDRP/MIRPはフラグ0x00）、372（prep/fpgm関数内・トップレベルでの幾何操作・when・stab禁止TH022）、387（unsafe外へのガード省略波及禁止）、416（stab変位場全体のStorage保持禁止）、417（stab確保量を他スロットと重ねる禁止）はTrue#ソース記述・生成コード側の規則である。証明条件を満たす既存保持コードの受理は、それらの生成・記述を許可するものではなく、生成側は引き続き各禁止に従う。',
    '452d': '条項491/492（失敗時の部分出力禁止。同一セグメントの二重マーカー）、501（致命的エラー時の出力生成禁止）、503（TH114送出禁止）、507（実行時エラーを通常完了として扱う禁止）に対し、may452は証明条件を全て満たす場合の受理許可に限られ、満たさない場合はTH073で停止する。部分出力・致命的エラー下の出力・TH114送出・通常完了扱いのいずれも許可されていない。',
    '453a': '近接候補群。may453は到達可能性を解析せず、到達不能コード内の（孤立）参照でもTH073としてよいとする保守的許可である。条項80/81（必須静的解析の範囲外の解析だけを根拠にTH074/変換結果のTH049を送出する禁止。同一セグメントの二重マーカー）は対象診断がTH074/TH049であり、TH073については本項が明示的に保守的範囲を定めるため切り分けられる。条項222（物理配置の選択で受理可否・資源診断・生成意味論を変える禁止）に対し、到達可能性を解析しないことは配置選択に依存しない一律の規則である。条項458（直接Program APIでは到達可能性にかかわらず全関数を出力対象としDead除外を適用しない）は出力対象の規則で、保持コード参照の診断とは対象が異なり、到達可能性で切り捨てない点は同方向である。条項467/468（既存コードの参照先変更禁止）に対し、TH073として止めることは参照先を変更しない。',
    '453b': '条項168（軸を跨いだ参照の輪を循環としてTH064にする禁止）、240（畳み込まれない演算の参照を代数恒等式等で取り消す禁止）、372（prep/fpgm内・トップレベルでの幾何操作・when・stab禁止TH022）は、幾何拘束・式の参照・ソース記述の規則であり、旧FDEF/CVT/Storageへの孤立参照をTH073とするmay453とは参照の種類と対象が異なる。',
    '453c': '条項50（動的添字範囲外で隣接スロットへ黙ってアクセスする禁止）、82/84（非0/1の波及・生成禁止）、211（パス依存スタック深度を生成コードへ黙って残す禁止）、387（ガード省略波及禁止）、417（stab確保量の重ね禁止）、503（TH114送出禁止）に対し、保守的にTH073として止めることはそれらの生成・アクセス・送出のいずれも行わない。',
    '454a': '近接候補群。may454は孤立参照でTH073とする場合に原因保持コード（参照グリフ、保持prep/fpgm）を全件列挙して診断へ添付してよいとする許可である。条項226（保持GPOS/GSUBのLookup順序変更禁止）、429（実署名DSIGの保持・黙った除去禁止TH070）、447（Phantom Pointsの算定・抽出への算入禁止）、467/468（既存コードの参照先変更禁止）、486（輪郭数0の生成命令不算入・保持既存命令算入）に対し、原因の列挙・添付は順序・保持・除去・参照先・算入のいずれも変更しない。',
    '454b': '近接候補群。条項11（輪郭項目欠落・不正・重複グリフへの依存診断・資源診断の推測送出禁止）、135（作業量上限を理由に受理可否・診断を変える禁止）、149（結果を変えないundetermined対を診断理由にする禁止）、232（正規算定で上限以下への資源診断送出禁止）、233（上限超過フォントの黙った出力禁止）、333/337（区間解析で分類・診断・ガードを変える禁止）、357（TH019位置を走査順で変える禁止）、496（診断化け禁止）、497（曖昧抽出の黙った選択禁止）に対し、may454の列挙は孤立参照の証明失敗により既に決まったTH073へ、その原因となった保持コードを事実として添付するもので、診断の新設・変更、受理可否の変更、候補選択を行わない。作業量を理由に中核診断を変えることは条項135により引き続き禁止され、本許可は添付してよいことの許可であって作業量都合の診断変更の許可ではない。',
    '454c': '条項86（静的拘束重複・競合の上書き禁止TH068）、97/109/121/123/124/141（抽出候補の切り詰め・走査順・同点追加キー・未使用側選択の禁止）、115/116/143/150（方向判定しきい値・追加許容誤差・帯幅等の確定値変更禁止）、134/147/152（浮動小数点近似・undetermined・表現正規化による結論変更禁止）、413（stab例外アーム脱落禁止）は幾何抽出判定の規則であり、TH073原因保持コードの列挙とは対象・段階が異なる。',
    '454d': '条項33（メタオブジェクトのVM実行時メモリへの格納・受け渡し禁止）、44（tape宣言位置禁止TH045）、50（動的添字範囲外アクセス禁止）、55（証明できないSafeアクセス方式の実装間切替禁止）、73（動的tape添字へのTH044送出禁止）、80/81（必須静的解析範囲外を根拠とするTH074/TH049送出禁止）、82/84（非0/1波及・生成禁止）、168（軸跨ぎ参照輪TH064禁止）、173/350（シャドーイング禁止）、178（return整合性TH021）、184（unsafe自動継承禁止）、186（輪郭数0グリフの抽出省略素通り禁止）、197（トップレベル重複宣言禁止TH050）、240（参照取消し禁止）、267/304/372/376/382/383（文脈幾何禁止TH007/TH056/TH022/TH032等・複合輪郭点暗黙アクセス禁止）、272（TH201送出禁止）、284（U+FFFFのcmap格納禁止）、300（TH068同時成立時のTH002報告禁止）、387（ガード省略波及禁止）はソース言語・文脈・別診断の規則であり、保持prep/fpgm等を原因として列挙することはそれらの記述・生成・送出を許可しない。',
    '454e': '条項163/306（SHP形式）、318（MIRP/MDRPフラグ0x00形式）、211（パス依存スタック深度禁止）、212（効果不確定時の生成継続禁止TH115）、222/223（物理配置・列挙外配置変更による意味論変更禁止）、227（グローバルtapeとグリフtapeのスロット重ね禁止）、343（部分復元最適化禁止）、368（受け入れテストで未実装・不一致を成功扱いする禁止）、416/417（stab変位場保持・確保量重ね禁止）、491/492（部分出力禁止）、501（致命的エラー時の出力生成禁止）、503（TH114送出禁止）、507（実行時エラーの通常完了扱い禁止）、514（壊れたフォント・部分出力生成禁止）は生成・配置・出力段階の限定であり、診断への原因列挙添付とは対象が異なる。',
    '455a': '近接候補群。may455は設定auto_remove_referencing_glyphs=trueが明示された場合に限り、原因が全てglyph_instr=replaceの非対象グリフであるとき、それらを空操作対象として自動追加し既存命令を除去してよい（除去グリフの報告必須）とする明示オプトイン許可である。同段落で、グリフ除去で解消できない原因が混ざる場合は部分除去せずTH073とし、参照命令自体の書き換えは行わず、既定は列挙のみで自動除去しないと切り分けられている。条項429（実署名DSIGを保持せず黙って除去もせずTH070）はDSIGという別対象かつ黙った除去の禁止であり、本項は明示設定＋報告必須のグリフ命令除去である。条項463（型注釈の有無で生成バイト列を変える禁止）は注釈起因の変更の禁止で、明示設定起因の除去とは起因が異なる。条項226（保持GPOS/GSUB順序変更禁止、明示kerning挿入のみ例外）は整形テーブルの規則でグリフ命令除去とは対象が異なる。条項223（列挙外の配置・形式変更禁止）に対し本除去自体が仕様に列挙された明示オプトインであり配置選択ではない。条項486（輪郭数0の生成命令不算入・保持既存命令算入）に対し、除去された命令はもはや保持されず、残る保持命令の算入と生成命令の不算入はそのまま適用される。',
    '455b': '条項86（静的拘束重複・競合の上書き禁止TH068）、97/121/123/124/141（抽出候補の切り詰め・同点追加キー・未使用側選択・走査順依存の禁止）、134/147（浮動小数点近似・undeterminedによる結論変更禁止）、413（stab例外アーム脱落禁止）は幾何抽出判定の規則であり、孤立参照原因グリフの明示オプトイン除去とは対象・段階が異なる。',
    '455c': '条項11（輪郭項目不正グリフへの推測診断禁止）、44（tape宣言位置禁止TH045）、50（動的添字範囲外アクセス禁止）、73（動的tape添字へのTH044送出禁止）、82（非0/1波及禁止）、178（return整合性TH021）、184（unsafe自動継承禁止）、186（輪郭数0グリフの抽出省略素通り禁止）、197（トップレベル重複宣言禁止TH050）、267/304/372/376/382/383（文脈幾何禁止・複合輪郭点暗黙アクセス禁止）、272（TH201送出禁止）、284（U+FFFFのcmap格納禁止）、300（TH068同時成立時のTH002報告禁止）、350（シャドーイング禁止）はソース言語・文脈・別診断の規則であり、既存グリフ命令の明示オプトイン除去はそれらの記述・生成を許可しない。空操作対象として自動追加されるのは既存命令の除去であり、幾何記述の追加ではない。',
    '455d': '条項163/306（SHP形式）、318（MIRP/MDRPフラグ0x00形式）、212（効果不確定時の生成継続禁止TH115）、227（tapeスロット重ね禁止）、333/337（区間解析で分類・診断・ガードを変える禁止）、343（部分復元最適化禁止）、357（TH019位置を走査順で変える禁止）、368（受け入れテスト成功扱い禁止）、417（stab確保量重ね禁止）、447（Phantom Points算入禁止）は生成形式・解析不変性・算定の規則であり、明示オプトイン除去後の生成・算定にもそのまま適用される。除去は区間解析や走査順による診断変更ではない。',
}

# (modality rank may=0/should=1, may/should clause idx,
#  mustNot clause idx, verdict, group) in slice-rank order.
ADJ = [
    (0, 452, 318, 'D', '452c'),
    (0, 452, 333, 'D', '452b'),
    (0, 452, 337, 'D', '452b'),
    (0, 452, 357, 'D', '452b'),
    (0, 452, 372, 'D', '452c'),
    (0, 452, 387, 'D', '452c'),
    (0, 452, 413, 'D', '452b'),
    (0, 452, 416, 'D', '452c'),
    (0, 452, 417, 'D', '452c'),
    (0, 452, 429, 'D', '452a'),
    (0, 452, 467, 'D', '452a'),
    (0, 452, 468, 'D', '452a'),
    (0, 452, 486, 'D', '452a'),
    (0, 452, 491, 'D', '452d'),
    (0, 452, 492, 'D', '452d'),
    (0, 452, 496, 'D', '452b'),
    (0, 452, 497, 'D', '452b'),
    (0, 452, 501, 'D', '452d'),
    (0, 452, 503, 'D', '452d'),
    (0, 452, 507, 'D', '452d'),
    (0, 453, 50, 'D', '453c'),
    (0, 453, 80, 'D', '453a'),
    (0, 453, 81, 'D', '453a'),
    (0, 453, 82, 'D', '453c'),
    (0, 453, 84, 'D', '453c'),
    (0, 453, 168, 'D', '453b'),
    (0, 453, 211, 'D', '453c'),
    (0, 453, 222, 'D', '453a'),
    (0, 453, 240, 'D', '453b'),
    (0, 453, 372, 'D', '453b'),
    (0, 453, 387, 'D', '453c'),
    (0, 453, 417, 'D', '453c'),
    (0, 453, 458, 'D', '453a'),
    (0, 453, 467, 'D', '453a'),
    (0, 453, 468, 'D', '453a'),
    (0, 453, 503, 'D', '453c'),
    (0, 454, 11, 'D', '454b'),
    (0, 454, 33, 'D', '454d'),
    (0, 454, 44, 'D', '454d'),
    (0, 454, 50, 'D', '454d'),
    (0, 454, 55, 'D', '454d'),
    (0, 454, 73, 'D', '454d'),
    (0, 454, 80, 'D', '454d'),
    (0, 454, 81, 'D', '454d'),
    (0, 454, 82, 'D', '454d'),
    (0, 454, 84, 'D', '454d'),
    (0, 454, 86, 'D', '454c'),
    (0, 454, 97, 'D', '454c'),
    (0, 454, 109, 'D', '454c'),
    (0, 454, 115, 'D', '454c'),
    (0, 454, 116, 'D', '454c'),
    (0, 454, 121, 'D', '454c'),
    (0, 454, 123, 'D', '454c'),
    (0, 454, 124, 'D', '454c'),
    (0, 454, 134, 'D', '454c'),
    (0, 454, 135, 'D', '454b'),
    (0, 454, 141, 'D', '454c'),
    (0, 454, 143, 'D', '454c'),
    (0, 454, 147, 'D', '454c'),
    (0, 454, 149, 'D', '454b'),
    (0, 454, 150, 'D', '454c'),
    (0, 454, 152, 'D', '454c'),
    (0, 454, 163, 'D', '454e'),
    (0, 454, 168, 'D', '454d'),
    (0, 454, 173, 'D', '454d'),
    (0, 454, 178, 'D', '454d'),
    (0, 454, 184, 'D', '454d'),
    (0, 454, 186, 'D', '454d'),
    (0, 454, 197, 'D', '454d'),
    (0, 454, 211, 'D', '454e'),
    (0, 454, 212, 'D', '454e'),
    (0, 454, 222, 'D', '454e'),
    (0, 454, 223, 'D', '454e'),
    (0, 454, 226, 'D', '454a'),
    (0, 454, 227, 'D', '454e'),
    (0, 454, 232, 'D', '454b'),
    (0, 454, 233, 'D', '454b'),
    (0, 454, 240, 'D', '454d'),
    (0, 454, 267, 'D', '454d'),
    (0, 454, 272, 'D', '454d'),
    (0, 454, 284, 'D', '454d'),
    (0, 454, 300, 'D', '454d'),
    (0, 454, 304, 'D', '454d'),
    (0, 454, 306, 'D', '454e'),
    (0, 454, 318, 'D', '454e'),
    (0, 454, 333, 'D', '454b'),
    (0, 454, 337, 'D', '454b'),
    (0, 454, 343, 'D', '454e'),
    (0, 454, 350, 'D', '454d'),
    (0, 454, 357, 'D', '454b'),
    (0, 454, 368, 'D', '454e'),
    (0, 454, 372, 'D', '454d'),
    (0, 454, 376, 'D', '454d'),
    (0, 454, 382, 'D', '454d'),
    (0, 454, 383, 'D', '454d'),
    (0, 454, 387, 'D', '454d'),
    (0, 454, 413, 'D', '454c'),
    (0, 454, 416, 'D', '454e'),
    (0, 454, 417, 'D', '454e'),
    (0, 454, 429, 'D', '454a'),
    (0, 454, 447, 'D', '454a'),
    (0, 454, 467, 'D', '454a'),
    (0, 454, 468, 'D', '454a'),
    (0, 454, 486, 'D', '454a'),
    (0, 454, 491, 'D', '454e'),
    (0, 454, 492, 'D', '454e'),
    (0, 454, 496, 'D', '454b'),
    (0, 454, 497, 'D', '454b'),
    (0, 454, 501, 'D', '454e'),
    (0, 454, 503, 'D', '454e'),
    (0, 454, 507, 'D', '454e'),
    (0, 454, 514, 'D', '454e'),
    (0, 455, 11, 'D', '455c'),
    (0, 455, 44, 'D', '455c'),
    (0, 455, 50, 'D', '455c'),
    (0, 455, 73, 'D', '455c'),
    (0, 455, 82, 'D', '455c'),
    (0, 455, 86, 'D', '455b'),
    (0, 455, 97, 'D', '455b'),
    (0, 455, 121, 'D', '455b'),
    (0, 455, 123, 'D', '455b'),
    (0, 455, 124, 'D', '455b'),
    (0, 455, 134, 'D', '455b'),
    (0, 455, 141, 'D', '455b'),
    (0, 455, 147, 'D', '455b'),
    (0, 455, 163, 'D', '455d'),
    (0, 455, 178, 'D', '455c'),
    (0, 455, 184, 'D', '455c'),
    (0, 455, 186, 'D', '455c'),
    (0, 455, 197, 'D', '455c'),
    (0, 455, 212, 'D', '455d'),
    (0, 455, 223, 'D', '455a'),
    (0, 455, 226, 'D', '455a'),
    (0, 455, 227, 'D', '455d'),
    (0, 455, 267, 'D', '455c'),
    (0, 455, 272, 'D', '455c'),
    (0, 455, 284, 'D', '455c'),
    (0, 455, 300, 'D', '455c'),
    (0, 455, 304, 'D', '455c'),
    (0, 455, 306, 'D', '455d'),
    (0, 455, 318, 'D', '455d'),
    (0, 455, 333, 'D', '455d'),
    (0, 455, 337, 'D', '455d'),
    (0, 455, 343, 'D', '455d'),
    (0, 455, 350, 'D', '455c'),
    (0, 455, 357, 'D', '455d'),
    (0, 455, 368, 'D', '455d'),
    (0, 455, 372, 'D', '455c'),
    (0, 455, 376, 'D', '455c'),
    (0, 455, 382, 'D', '455c'),
    (0, 455, 383, 'D', '455c'),
    (0, 455, 413, 'D', '455b'),
    (0, 455, 417, 'D', '455d'),
    (0, 455, 429, 'D', '455a'),
    (0, 455, 447, 'D', '455d'),
    (0, 455, 463, 'D', '455a'),
    (0, 455, 486, 'D', '455a'),
]


def sharing_pairs(clauses):
    live = [(i, c) for i, c in enumerate(clauses)
            if not c["mention"] and not c["historical"]]
    pairs = []
    for rank, modality in enumerate(("may", "should")):
        for i, c in live:
            if c["modality"] != modality:
                continue
            for j, d in live:
                if d["modality"] != "mustNot":
                    continue
                if not ex.shares_no_token(c, d):
                    pairs.append((rank, i, j))
    return live, sorted(pairs)


def validate(adj, want_pairs):
    assert len(adj) == 157, len(adj)
    got = [(r, i, j) for r, i, j, _v, _g in adj]
    assert len(set(got)) == 157, "duplicate pair"
    assert got == sorted(want_pairs), "coverage/order mismatch"
    counts = collections.Counter(v for _r, _i, _j, v, _g in adj)
    assert counts == {"D": 157}, counts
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
    # 1: spec SHA pin
    assert hashlib.sha256(spec.encode()).hexdigest() == SPEC_SHA256
    checks += 1
    # 2: clause population (live = mention/historical excluded)
    _ch, _sections, clauses = ex.extract(spec)
    assert len(clauses) == 527
    assert collections.Counter(c["modality"] for c in clauses) == {
        "must": 326, "mustNot": 182, "may": 12, "should": 6,
        "shouldNot": 1}
    live, pairs = sharing_pairs(clauses)
    assert collections.Counter(c["modality"] for _i, c in live) == {
        "must": 325, "mustNot": 180, "may": 11, "should": 5}
    checks += 1
    # 3: sharing population 424 + 202 = 626
    assert len(pairs) == 626
    assert collections.Counter(p[0] for p in pairs) == {0: 424, 1: 202}
    assert pairs == sorted(pairs)
    checks += 1
    # 4: assigned slice identity
    sl = pairs[RANK_LO:RANK_HI]
    assert len(sl) == 157 and all(p[0] == 0 for p in sl)
    assert sl[0] == (0, 452, 318) and sl[-1] == (0, 455, 486)
    assert collections.Counter(p[1] for p in sl) == {
        452: 20, 453: 16, 454: 76, 455: 45}
    assert len(set(p[2] for p in sl)) == 78
    assert collections.Counter(p[1] for p in pairs) == {
        53: 36, 131: 55, 431: 37, 443: 2, 452: 47, 453: 16,
        454: 76, 455: 52, 474: 55, 476: 36, 487: 12,
        136: 43, 154: 36, 296: 58, 375: 29, 512: 36}
    checks += 1
    # 5: adjudication coverage / counts / groups
    counts = validate(ADJ, sl)
    checks += 1
    # 6: negative controls -- dropped, duplicated, verdict-flipped
    #    (to C/T/H), unknown-group and rank-shifted data rejected
    bads = [ADJ[:-1],
            ADJ[:-1] + [ADJ[0]]]
    for flipped in ("C", "T", "H"):
        bads.append([(r, i, j, flipped if k == 0 else v, g)
                     for k, (r, i, j, v, g) in enumerate(ADJ)])
    bads.append([(r, i, j, v, "99z" if k == 0 else g)
                 for k, (r, i, j, v, g) in enumerate(ADJ)])
    for bad in bads:
        try:
            validate(bad, sl)
        except AssertionError:
            pass
        else:
            raise AssertionError("negative control accepted")
    for shifted in (pairs[156:313], pairs[158:315]):
        try:
            validate(ADJ, shifted)
        except AssertionError:
            pass
        else:
            raise AssertionError("rank-shifted slice accepted")
    checks += 1
    print(f"PASS {checks} checks: live may 11 / should 5 / "
          f"mustNot 180, sharing 626 (424 may + 202 should), "
          f"slice ranks 157-313 (157, all may 452-455), "
          f"verdicts {dict(counts)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
