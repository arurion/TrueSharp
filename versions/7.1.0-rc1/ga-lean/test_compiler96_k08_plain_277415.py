"""K08 compiler96 plain marker-less segments, slice 3/4:
occurrence indices 277..415 (139 of 554), reading
classification (duty / definition / explanation /
undecidable).  Self-contained: classification data
below, population reproduced from the spec with
extract_semantic71 MARKERS / AMB_MARKERS / segments /
HEADING only.  No generator tier, Lean table, spec,
STATUS or other-slice file is read or modified.

Population (compiler95-k08.md residual layer 1):
normative body before the 7.4 changelog heading,
fenced code excluded, section 1.2 excluded, existing
segmentation on the Japanese full stop and table-cell
pipe, no main MARKERS and no AMB_MARKERS form, segment
ending in plain suru / to-suru (optional full stop).
Spec SHA-256 c4f933265fd36c201c6a9e0636cbb53ec909e8e
1e380da36b8027a9d760d47b9; denominators 3781 total /
3301 no-main-marker / 3231 no-main-no-ambiguous /
3221 after 1.2 exclusion; plain candidates 554.
Sensitivity: 608 including sareru endings, 860
containing suru/to-suru anywhere.  This slice:
duty 93 (affirmative 90 / prohibitive 3),
definition 37, explanation 8, undecidable 1.
Not all 554 are claimed to be duties; absence of
obligation contradiction is NOT proven; no GA /
freeze / completion claim.
"""
import collections
import hashlib
import importlib.util
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SPEC = os.path.join(ROOT, "spec", "truesharp-spec-7.1.0-rc1-draft.md")
SPEC_SHA256 = ("556240c1d62a69ec6210a2dbbc0c79164cae044"
               "34f8f7c75856e1095bac800e4")
LO, HI = 277, 415

# (index, spec line, section, segment sha256[:16],
#  category, polarity, subject, one-line rationale)
# Category/polarity/subject are the reading verdict;
# polarity and subject are recorded for duties only.
DATA = [
    (277, 1019, '5.2.5', 'ecaf77f5f3b5f795', '義務', '肯定', 'コンパイラ', 'cmap登録せず参照専用として出力する生成要求（否定要素含むが主述は出力）'),
    (278, 1022, '5.2.5', 'acc9b972b11bb7c7', '説明', '', '', 'ラスタライザ優先採用によるBMP脱落の帰結説明で、要求は次セグメントのMUST'),
    (279, 1023, '5.2.5', '421ec52564521194', '義務', '肯定', 'コンパイラ', 'Format 4連続区間への分割という符号化手順'),
    (280, 1024, '5.2.5', 'c5048a66d24487fc', '義務', '肯定', 'コンパイラ', '単一デルタセグメントとしてエンコードする手順'),
    (281, 1025, '5.2.5', '8c983ef955abdffe', '義務', '肯定', 'コンパイラ', 'idRangeOffsetセグメントとしてエンコードする手順'),
    (282, 1026, '5.2.5', '67136b0cb19e040c', '定義', '', '', 'Format 12の形式・固定値の定義'),
    (283, 1030, '5.2.6', '16674cbab911e18f', '義務', '肯定', 'コンパイラ', 'head固定値の設定とloca整合生成'),
    (284, 1030, '5.2.6', '35585a3e5480e192', '義務', '肯定', 'コンパイラ', '座標超過時のTH063送出'),
    (285, 1031, '5.2.6', '7b19c7e0ef5b69f3', '義務', '肯定', 'コンパイラ', 'hhea値の導出と逸脱時のTH063送出'),
    (286, 1056, '5.2.7', 'b8b2437d86e395fa', '義務', '肯定', 'コンパイラ', 'グリフ名をpost名として格納する生成要求'),
    (287, 1060, '5.2.7', 'b36c78fe7a077e3f', '義務', '肯定', 'コンパイラ', 'post名重複時のTH050送出'),
    (288, 1063, '5.3', '626bc59ef67bba73', '義務', '肯定', 'コンパイラ', 'Phase順序の固定'),
    (289, 1063, '5.3', '21b487b83601b41e', '義務', '肯定', 'コンパイラ', '同一Phase内静的操作のソース順実行'),
    (290, 1063, '5.3', '426146154689c6ff', '定義', '', '', 'AlignToGrid正規命令列の形式定義'),
    (291, 1063, '5.3', 'fa6aaf191ab004c9', '義務', '肯定', 'コンパイラ', 'Width/Heightでも同じ重なり判定を適用'),
    (292, 1065, '5.3', '001941bbeb6bb1ab', '義務', '肯定', 'コンパイラ', '空白グリフ副作用へのTH069送出'),
    (293, 1065, '5.3', 'c28e0dd706df6f93', '義務', '肯定', 'コンパイラ', '複合グリフ内要素へのTH032診断割当'),
    (294, 1065, '5.3', 'b0eb25dc216454d7', '義務', '肯定', 'コンパイラ', 'TH032/TH056/TH014/TH069/TH007の優先順位'),
    (295, 1065, '5.3', 'a2d325c8cea1974b', '定義', '', '', '実効追加長の定義'),
    (296, 1065, '5.3', '7ecb8e5b6baaef42', '義務', '肯定', 'コンパイラ', 'Keep時の対象指定競合へのTH073診断割当'),
    (297, 1065, '5.3', 'c5de8a6c03658c53', '義務', '肯定', 'コンパイラ', 'TH069を資源算定・プロファイル検証より先に判定'),
    (298, 1067, '5.3', 'a44df09921f41a0c', '義務', '肯定', 'コンパイラ', '拘束点0個検出時のTH002送出と中断'),
    (299, 1069, '5.3', '988cd8346c31a193', '義務', '肯定', 'コンパイラ', '複数TH068からソース位置順で最初の1件を報告'),
    (300, 1069, '5.3', 'abc7d6f9b7a5845f', '義務', '肯定', 'コンパイラ', '異なるグリフ間のTH002/TH068報告順'),
    (301, 1069, '5.3', 'b7751efa3f887c35', '義務', '肯定', 'コンパイラ', 'IgnoreDofでもTH068を通常どおり送出'),
    (302, 1080, '5.3', '439493cbbed8b32a', '義務', '肯定', 'コンパイラ', '実効ヒント時にSVTCA[0]を発行'),
    (303, 1087, '5.3', 'd4f5ca9fdddff68c', '義務', '肯定', '生成コード', '生成コードをソース出現順に直列実行'),
    (304, 1089, '5.3', 'ed2ae51dcd710216', '義務', '肯定', 'コンパイラ', 'スタック深度超過時点でのTH102送出'),
    (305, 1090, '5.3', '38e8131e9631291d', '説明', '', '', 'Phase 5のIP実行で変位が上書き消滅する帰結の説明'),
    (306, 1092, '5.3', '61dfee3d07e0a2cb', '義務', '肯定', 'コンパイラ', 'EdgeRef指定時に全構成頂点へ適用'),
    (307, 1098, '5.3', 'd0b1a59649fd7ae1', '義務', '肯定', 'コンパイラ', '中間点の補間配置（断片だが文脈で主述復元可能）'),
    (308, 1105, '5.3', '81994350a292e1b6', '義務', '肯定', 'コンパイラ', '有効stab時に破壊命令ストリームを注入'),
    (309, 1116, '5.4', '4be0eb19aa6d5111', '定義', '', '', 'when昇格分割方式の正規形定義'),
    (310, 1116, '5.4', '7563ce0f071a9920', '義務', '肯定', 'コンパイラ', 'TH206とTH237の両警告を診断コード順に発行'),
    (311, 1116, '5.4', '9c2d01875b2de0fb', '義務', '肯定', 'コンパイラ', '警告のみの場合は出力を生成'),
    (312, 1123, '5.4', '065d0a0b9f84c26d', '義務', '肯定', 'コンパイラ', 'whenのPPEM領域解決とPhase 4/5への展開'),
    (313, 1125, '5.4', 'e7701e048c130d3f', '義務', '肯定', 'コンパイラ', '合法WhenAction内不正操作へのTH014等送出'),
    (314, 1133, '5.4', '723dac22fabd4ebd', '義務', '肯定', 'コンパイラ', 'TH237発行とSHPIXへの自動昇格展開（条件部断片だが行為は一意）'),
    (315, 1133, '5.4', '7561ab4d617612e3', '義務', '肯定', 'コンパイラ', '合計深度超過時点でのTH102送出'),
    (316, 1134, '5.4', '65e994b0cea22a54', '義務', '肯定', 'コンパイラ', 'TH206発行と帯域外部分の自動昇格展開'),
    (317, 1139, '5.5.1', '2cab8f1a423aaa6a', '判定不能', '', '', 'メタ主体「本項」による対象範囲の確定・適用宣言で、範囲定義か適用義務か主述から一意に決められない'),
    (318, 1141, '5.5.1', '9fbb5c5a2a1c560e', '定義', '', '', '大域集合Gの定義'),
    (319, 1141, '5.5.1', '3fd0f83067e99c07', '定義', '', '', 'シャドウ対象集合Sが同一性集合であることの定義'),
    (320, 1141, '5.5.1', '04153a3c91011880', '定義', '', '', '大域同一性順の定義'),
    (321, 1142, '5.5.1', '5b354dddca19bc37', '定義', '', '', '必須集合Lの定義導入'),
    (322, 1146, '5.5.1', '14ebbcda00bd46bb', '定義', '', '', 'S決定手続きにおけるs探索範囲の定義（断片は同行文脈で復元）'),
    (323, 1146, '5.5.1', '855df29df6f4432f', '定義', '', '', '出力対象WS/RSを割当で分類する定義手続き（断片は同行文脈で復元）'),
    (324, 1146, '5.5.1', 'ba5157d93ad68399', '定義', '', '', '必須集合M(s)の定義'),
    (325, 1146, '5.5.1', '7d3af4cb9b6e7d71', '定義', '', '', 'sが有効である条件の定義'),
    (326, 1146, '5.5.1', '8384d3da117c669e', '定義', '', '', '最小有効sと辞書式最小Sの選択定義'),
    (327, 1146, '5.5.1', '3b9ee1c5bd5e7a06', '定義', '', '', 'スロット分類・S_prog・S_totalを確定する定義手続き'),
    (328, 1147, '5.5.1', 'ee01108cbfa1016a', '説明', '', '', '有効でない理由が(ii)/(iii)違反で対象が存在することの説明'),
    (329, 1148, '5.5.1', 'ad8980c36804f180', '義務', '肯定', 'コンパイラ', '禁止区分該当時のTH116対象化'),
    (330, 1148, '5.5.1', '4f8b65a80c82b140', '定義', '', '', '文脈所有スロットへの既知書き込み許可範囲の定義'),
    (331, 1149, '5.5.1', '7ad1524651f640b8', '義務', '肯定', 'コンパイラ', '範囲外RSのTH116対象化'),
    (332, 1150, '5.5.1', '1565a841d4b14d9c', '義務', '禁止的', 'コンパイラ', '未知WSをTH116とせずL=Gとして受理する禁止的取扱い'),
    (333, 1151, '5.5.1', 'cfba5772464a2a83', '定義', '', '', '文脈別許可スロット集合の定義'),
    (334, 1151, '5.5.1', '03d87313472675ef', '定義', '', '', '未知WSガード列の形式定義'),
    (335, 1151, '5.5.1', '385ef6ae7568e9f0', '定義', '', '', '未知RSガード列の形式と純スタック効果の定義'),
    (336, 1152, '5.5.1', '4d17fae9dd32018f', '義務', '肯定', 'コンパイラ', '資源算定フェーズ内でのTH116優先'),
    (337, 1152, '5.5.1', 'b044ab070ea04fed', '定義', '', '', 'TH116同士のソース順という順序定義'),
    (338, 1152, '5.5.1', '2bd5aa13e168c09a', '義務', '肯定', 'コンパイラ', 'TH116をTH113/TH073より先に判定'),
    (339, 1153, '5.5.1', 'c7e2a331efdd1808', '定義', '', '', '復元対象グリフ集合Rの定義'),
    (340, 1153, '5.5.1', '20e94a7f0df368d9', '義務', '肯定', 'コンパイラ', 'Modify Profileでの復元位置'),
    (341, 1153, '5.5.1', '6e737899fab897a2', '義務', '肯定', 'コンパイラ', '複合グリフでの復元位置（断片だが文脈で復元可能）'),
    (342, 1178, '5.5.1', '982045478e441ac2', '義務', '肯定', 'コンパイラ', 'シャドウ自動復元・資源算入・空白グリフ出力省略'),
    (343, 1183, '5.5.1', '547428788b7b8d11', '定義', '', '', 'prepとfpgmが同一名前空間を共有する言語規則の定義'),
    (344, 1183, '5.5.1', '733f7b85b7e63428', '義務', '肯定', 'コンパイラ', '名前空間違反時のTH011送出'),
    (345, 1194, '5.5.2', '7a97d4d2644a19d8', '義務', '肯定', 'コンパイラ', 'ループ外break/continueへのTH013送出'),
    (346, 1199, '5.5.2', '3c125fc3a12fc005', '義務', '肯定', '生成コード', 'ForUpdate省略時の生成コードのフォールスルー'),
    (347, 1203, '5.5.2', 'b2d9bd8e0d103c8b', '義務', '肯定', 'コンパイラ', '長距離ジャンプでPushConst32合成列を展開'),
    (348, 1229, '5.5.3', '3d5d8bfb4ac58d5e', '義務', '禁止的', 'ソース（コンパイラが執行）', '再帰禁止の維持（ソースへの禁止）'),
    (349, 1229, '5.5.3', 'e3c0906a3a5b0c68', '義務', '肯定', 'コンパイラ', '呼出グラフ閉路へのTH019送出'),
    (350, 1229, '5.5.3', '62bd7404d6f59705', '義務', '肯定', 'コンパイラ', '関数識別子の値使用へのTH104診断割当'),
    (351, 1229, '5.5.3', '72d392d5280fa85c', '定義', '', '', '静的解析上の扱いと保証対象外範囲の定義'),
    (352, 1231, '5.5.3', '5c02f42976375a29', '義務', '肯定', 'コンパイラ', 'TH019を1件だけ報告（位置定義要素を含む）'),
    (353, 1231, '5.5.3', 'fe128adda857b61e', '義務', '肯定', 'コンパイラ', '字句・構文・名前解決診断のTH019に対する優先'),
    (354, 1231, '5.5.3', '2a850cb825362eb5', '義務', '肯定', 'コンパイラ', '型検査フェーズ内診断のソース位置順比較'),
    (355, 1231, '5.5.3', 'a522f67d55429f1a', '義務', '肯定', 'コンパイラ', '同一呼出構文内での診断優先順位'),
    (356, 1234, '5.5.3', 'c9e4f9f5d52f2960', '義務', '肯定', 'コンパイラ', 'サイクル検知時のTH019送出'),
    (357, 1236, '5.5.3', '7d9377451dbcc7f9', '義務', '肯定', 'コンパイラ', '未定義識別子呼出へのTH057送出'),
    (358, 1237, '5.5.3', 'b111889a31e37c79', '義務', '肯定', 'コンパイラ', '関数識別子の値記述へのTH058送出'),
    (359, 1238, '5.5.3', '3d344f00974d3015', '義務', '肯定', 'コンパイラ', '呼出不能式へのTH065送出'),
    (360, 1241, '5.5.3', 'b2a5d4a87af4e57b', '義務', '肯定', 'コンパイラ', '関数数超過時のTH110送出'),
    (361, 1241, '5.5.3', '60b6b5cd7982d1fb', '義務', '肯定', 'コンパイラ', '同名関数重複宣言へのTH018送出'),
    (362, 1248, '5.5.3', '45b4d0469056f957', '説明', '', '', 'RestoreDefaultGSの相対一時追加スタック消費という性質の説明'),
    (363, 1248, '5.5.3', 'de2d44509ed32895', '定義', '', '', 'スタック破壊等の場合の未定義動作の定義'),
    (364, 1251, '5.5.3', '72658f830083b34c', '定義', '', '', '深度の根の定義'),
    (365, 1251, '5.5.3', 'f67daad1b5ee0a21', '定義', '', '', '根の深度値の定義'),
    (366, 1260, '5.5.4', '73f245dbe45ebddd', '義務', '肯定', 'コンパイラ', '幾何型注釈へ文脈別に単一診断のみ送出'),
    (367, 1260, '5.5.4', 'e53a2fa86316ae6f', '義務', '肯定', 'コンパイラ', 'TH051の全表に対する優先'),
    (368, 1260, '5.5.4', '68f4d64076ccb734', '義務', '肯定', 'コンパイラ', 'prep/fpgm/トップレベルでのTH022優先'),
    (369, 1260, '5.5.4', 'be4407e14f4f7603', '義務', '肯定', 'コンパイラ', 'グリフ/computeでの幾何型var・tape要素へのTH054（val合法の許可要素含む）'),
    (370, 1299, '5.5.6', '5ff428cfc230c1f0', '義務', '肯定', 'コンパイラ', 'Modifyで無変更既存複合グリフを構造保持'),
    (371, 1310, '5.5.6', '8119279b5bad1dd4', '義務', '肯定', 'コンパイラ', '子グリフ不在時のTH028送出'),
    (372, 1311, '5.5.6', '33a94b69be48690b', '義務', '肯定', 'コンパイラ', '循環参照検知時のTH026送出とビルド中止'),
    (373, 1312, '5.5.6', '31fbe6e972f26712', '定義', '', '', 'TH026報告位置の定義'),
    (374, 1312, '5.5.6', '01c8afeb8ce77b26', '義務', '肯定', 'コンパイラ', '名前解決診断のTH026に対する優先'),
    (375, 1312, '5.5.6', '5923c32771321995', '義務', '肯定', 'コンパイラ', '型検査フェーズ内別構文診断とのソース位置順比較'),
    (376, 1312, '5.5.6', '0fe0524e45ca798d', '義務', '肯定', 'コンパイラ', 'TH026のTH063に対する先行'),
    (377, 1312, '5.5.6', 'b4774463ec74805e', '義務', '肯定', 'コンパイラ', '自己参照composeへのTH026診断割当'),
    (378, 1313, '5.5.6', 'f4513083256addfc', '義務', '肯定', 'コンパイラ', '複合グリフ内違反へのTH032送出'),
    (379, 1314, '5.5.6', 'c9d24f7918743489', '義務', '肯定', 'コンパイラ', 'composeオフセット幾何式へのTH032割当と優先'),
    (380, 1314, '5.5.6', 'fc4802ec7a457a88', '義務', '肯定', 'コンパイラ', '複合グリフ内幾何型varでのTH032優先'),
    (381, 1314, '5.5.6', '18ae148d1b60d72b', '義務', '肯定', 'コンパイラ', '名前解決診断のTH032に対する優先'),
    (382, 1314, '5.5.6', '58574994d14b7e41', '義務', '禁止的', 'コンパイラ', 'Modify対象複合グリフへの同じ禁止の適用'),
    (383, 1317, '5.5.7', 'c23364f46d9aecca', '定義', '', '', '生成コード長等の正規会計が単一ガード配置を前提とすることの定義'),
    (384, 1320, '5.5.7', '0c87e6e0721c0bd2', '義務', '肯定', '生成ヘルパ', 'ゼロ除算ガードで除数Bを判定'),
    (385, 1321, '5.5.7', '865c9ef18e3bd03c', '義務', '肯定', '生成ヘルパ', 'B非0時にエミュレーション演算を実行'),
    (386, 1323, '5.5.7', 'c44f5094aa269c13', '義務', '肯定', 'コンパイラ', '全分岐パスでスタック深度一致を静的保証'),
    (387, 1323, '5.5.7', '1f0205c8bf6375dc', '義務', '肯定', 'コンパイラ', '定数除数0確定時のTH106送出'),
    (388, 1326, '5.5.8', 'f1f2f5cf11708a5c', '義務', '肯定', 'コンパイラ', '詳細展開の7.3節リファレンス実装規格への準拠'),
    (389, 1329, '5.5.8', 'b13e02321f3a671e', '定義', '', '', 'ネイティブMULの意味論定義'),
    (390, 1329, '5.5.8', 'f91093aa8e92cbab', '義務', '肯定', 'コンパイラ', '境界判定と事前64倍による乗算コード合成'),
    (391, 1329, '5.5.8', '0494529a1aca61d8', '義務', '肯定', 'コンパイラ', '大数側オペランドに対する展開'),
    (392, 1329, '5.5.8', '542100d7f32587da', '義務', '肯定', 'コンパイラ', '判定・展開コードの7.3.1節への準拠'),
    (393, 1331, '5.5.8', 'eb535a91459de50e', '定義', '', '', 'ネイティブDIVの意味論定義'),
    (394, 1331, '5.5.8', '09f3abef523fd9f0', '義務', '肯定', 'コンパイラ', 'signed_tdivヘルパへの展開と商の合成（冒頭断片だが行為は一意）'),
    (395, 1331, '5.5.8', '85cf7ae65ead1644', '義務', '肯定', 'コンパイラ', 'アルゴリズムの7.3.2節への準拠'),
    (396, 1333, '5.5.8', 'dd4b5d8bd8110a4e', '義務', '肯定', 'コンパイラ', '範囲外シフト量定数へのTH061送出'),
    (397, 1333, '5.5.8', 'be0a1bd1f2b7198f', '定義', '', '', 'unsafe内範囲外シフト量の未定義動作定義'),
    (398, 1344, '5.6.1', 'c1233a91c9665c88', '義務', '肯定', 'コンパイラ', '未知unsafeフラグへのTH012送出'),
    (399, 1345, '5.6.1', 'c99d470f31ee3995', '定義', '', '', 'IgnoreDofによるTH002免除効果の定義'),
    (400, 1356, '5.6.2', 'e36627f053c56848', '義務', '肯定', 'コンパイラ', 'interval省略時のTH053送出'),
    (401, 1358, '5.6.2', '708d0eabf3bb3dbb', '定義', '', '', '省略可能プロパティのデフォルト値定義'),
    (402, 1359, '5.6.2', '527281fe1348f6ad', '義務', '肯定', 'コンパイラ', 'stabプロパティ重複記述へのTH050送出'),
    (403, 1374, '5.6.2', '1df2c41fe3f28d5f', '義務', '肯定', '生成コード', 'RandomSinglePointで乱数2個を必ず消費'),
    (404, 1376, '5.6.2', 'c3ed2882d12f3ba7', '説明', '', '', 'FreeType後方ジャンプ上限と上限超過時停止という外部挙動の説明'),
    (405, 1377, '5.6.2', 'b8be10cf5b793b8a', '定義', '', '', 'stab推定実行命令数のコストモデル定義（冒頭断片だが文脈で復元）'),
    (406, 1377, '5.6.2', '33ce143cde8eb906', '説明', '', '', '係数変更には本項改訂を要するという改訂手続きの注記で実装要求ではない'),
    (407, 1381, '5.6.2', '581f14e9fd01642b', '義務', '肯定', 'コンパイラ', '例外/default振幅の採用と重複例外へのTH203送出'),
    (408, 1387, '5.6.2', '7bf9adad8759f972', '義務', '肯定', 'コンパイラ', '固有方向軸セレクタで非該当軸成分を0にマスク'),
    (409, 1387, '5.6.2', '514c5d3950624405', '定義', '', '', '変位ベクトルD_n(i)の定義'),
    (410, 1392, '5.6.2', 'bfe37d2143cab6ac', '定義', '', '', 'round(a/k)が対称四捨五入を意味することの定義（断片だが文脈で復元）'),
    (411, 1403, '5.6.2', '3155fa578d69015c', '説明', '', '', '全コンパイラで長さ・ピーク増加量が一致するという帰結の説明'),
    (412, 1405, '5.6.2', 'bd63c6c823472a04', '定義', '', '', 'stabブロック無しグリフの確保量0という値の定義'),
    (413, 1405, '5.6.2', '73e71751bcd06861', '説明', '', '', '7.1ドラフト内破壊的変更として明記するメタ説明'),
    (414, 1423, '5.7.1.1', 'ab4ce7dd38c83c5d', '定義', '', '', '対応入力の範囲定義'),
    (415, 1439, '5.7.1.2', 'a3ed37d5fa1df669', '義務', '肯定', 'コンパイラ', '署名数0ダミーDSIGのバイト列保持による受理'),
]

EXPECTED_CATEGORIES = {"義務": 93, "定義": 37, "説明": 8, "判定不能": 1}
EXPECTED_POLARITY = {"肯定": 90, "禁止的": 3}


def load_extractor():
    path = os.path.join(os.path.dirname(__file__),
                        "extract_semantic71.py")
    spec = importlib.util.spec_from_file_location("ext", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def population(ext, text):
    """Return (denominators, plain candidate rows)."""
    total = no_main = no_both = no_both_excl12 = 0
    plain = []
    sareru = containing = 0
    cur = None
    in_fence = False
    for i, line in enumerate(text.splitlines(), 1):
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = ext.HEADING.match(line)
        if m:
            if m.group(2) == "7.4":
                break
            cur = m.group(2)
            continue
        for seg in ext.segments(line):
            total += 1
            if ext.markers_in(seg):
                continue
            no_main += 1
            if any(p.search(seg) for _, p in ext.AMB_MARKERS):
                continue
            no_both += 1
            if cur == "1.2":
                continue
            no_both_excl12 += 1
            s = seg.strip()
            if re.search(r"(?:する|とする|される)。?$", s):
                sareru += 1
            if "する" in s or "とする" in s:
                containing += 1
            if re.search(r"(?:する|とする)。?$", s):
                plain.append((len(plain), i, cur,
                              hashlib.sha256(s.encode())
                              .hexdigest()[:16]))
    denom = (total, no_main, no_both, no_both_excl12,
             len(plain), sareru, containing)
    return denom, plain


def validate(data, plain):
    """Return list of errors; empty means slice is exact."""
    errs = []
    idx = [d[0] for d in data]
    if idx != list(range(LO, HI + 1)):
        errs.append("coverage: indices are not exactly 277..415")
    by_idx = {p[0]: p for p in plain}
    for d in data:
        p = by_idx.get(d[0])
        if p is None or (d[1], d[2], d[3]) != (p[1], p[2], p[3]):
            errs.append("identity mismatch at %s" % (d[0],))
        if d[4] not in EXPECTED_CATEGORIES:
            errs.append("bad category at %s" % (d[0],))
        if not d[7].strip():
            errs.append("empty rationale at %s" % (d[0],))
        if d[4] == "義務":
            if d[5] not in EXPECTED_POLARITY or not d[6].strip():
                errs.append("duty lacks polarity/subject at %s" % (d[0],))
        elif d[5] or d[6]:
            errs.append("non-duty carries polarity/subject at %s" % (d[0],))
    cats = dict(collections.Counter(d[4] for d in data))
    if cats != EXPECTED_CATEGORIES:
        errs.append("category counts %r" % (cats,))
    pol = dict(collections.Counter(d[5] for d in data if d[4] == "義務"))
    if pol != EXPECTED_POLARITY:
        errs.append("polarity counts %r" % (pol,))
    return errs


def main():
    checks = 0
    text = open(SPEC, encoding="utf-8").read()
    assert hashlib.sha256(text.encode()).hexdigest() == SPEC_SHA256
    checks += 1
    ext = load_extractor()
    denom, plain = population(ext, text)
    assert denom == (3781, 3301, 3231, 3221, 554, 608, 860), denom
    checks += 1
    assert len(DATA) == 139
    checks += 1
    errs = validate(DATA, plain)
    assert not errs, errs
    checks += 1
    # Negative controls: drop, duplicate, relabel,
    # strip an undecidable rationale, flip a polarity.
    assert validate(DATA[:-1], plain)
    assert validate(DATA + [DATA[0]], plain)
    bad = list(DATA)
    bad[0] = bad[0][:4] + ("定義", "", "") + bad[0][7:]
    assert validate(bad, plain)
    bad = list(DATA)
    u = next(i for i, d in enumerate(DATA) if d[4] == "判定不能")
    bad[u] = bad[u][:7] + ("",)
    assert validate(bad, plain)
    bad = list(DATA)
    bad[0] = bad[0][:5] + ("禁止的",) + bad[0][6:]
    assert validate(bad, plain)
    checks += 5
    cats = collections.Counter(d[4] for d in DATA)
    pol = collections.Counter(d[5] for d in DATA if d[4] == "義務")
    print("plain554 slice 277..415: categories %s polarity %s"
          % (dict(cats), dict(pol)))
    print("PASS test_compiler96_k08_plain_277415 (%d checks)" % checks)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
