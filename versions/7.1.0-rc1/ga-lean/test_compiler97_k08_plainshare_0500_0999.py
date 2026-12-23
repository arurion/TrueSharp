"""K08 compiler97 system 2/4: adjudication of token-sharing
plain-duty vs opposite-clause pairs, ranks 500-999 of 12133
(reports/compiler97-k08-plainshare-0500-0999.md).

Self-contained: the 554-segment plain population is recomputed
from the spec (compiler95 definition: normative body before the
7.4 changelog heading, fenced code excluded, section 1.2
excluded, extract_semantic71.segments split, no main marker and
no ambiguous form, ending in plain suru/to-suru).  The compiler96
reading classification is embedded compactly below as one code
per segment (a=duty affirmative, p=duty prohibitive, c=duty
composite, d=definition, e=explanation, u=undecidable), giving
380 duties (357/20/3).  Opposite clauses are live (non-mention,
non-historical) must325/mustNot180 from extract_semantic71
.extract; clause index is the index into that clauses list.
Pairing: affirmative x mustNot, prohibitive x must, composite x
both = 72275.  Layer split by token sharing (negation of
shares_no_token; plain tokens built as surface_tokens /
object_tokens / th_roles(seg)[0]), channel priority
thEmit > obj > surface: sharing 12133 (thEmit 90 / obj 864 /
surface 11179), sharing-none 60142.  Assigned slice: sharing
pairs sorted by (channel rank thEmit=0/obj=1/surface=2, plain
index, clause index), ranks 500-999 (500 pairs: obj 454 +
surface 46).  Every pair was read and adjudicated: C=0,
D=500, held=0.  Each D pair names its rationale group
(GROUPS, one group per plain duty, rationale naming the plain
action and why the opposite clauses do not contradict it);
coverage with no omission or duplication is mechanically
checked against the recomputed slice.  Absence of obligation
contradictions is NOT proven; no GA / freeze / completion
claim.  Spec SHA-256 pinned below (current measured value).
"""

import collections
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extract_semantic71 as ex

SPEC_SHA256 = ("8c897cc33e877a9da62808f2da9a71fcb7a53040a6c21"
               "8d52626e2f615350aa6")
LO, HI = 500, 999
EXPECTED = {
    "all_segments": 3781, "plain_population": 554,
    "duties": 380, "affirmative": 357, "prohibitive": 20,
    "composite": 3, "definition": 139, "explanation": 29,
    "undecidable": 6, "live_must": 325, "live_mustNot": 180,
    "pairs": 72275, "sharing": 12133, "sharing_none": 60142,
    "thEmit": 90, "obj": 864, "surface": 11179,
    "slice": 500, "slice_obj": 454, "slice_surface": 46,
    "slice_thEmit": 0, "distinct_plain": 82,
    "distinct_clause": 150, "C": 0, "D": 500, "held": 0,
}
# compiler96 classification, one code per plain segment 0-553:
# a/p/c = duty affirmative/prohibitive/composite,
# d = definition, e = explanation, u = undecidable.
CLASSIFICATION = (
    "eapeuaaadaadaaaaadaaaaaaaaadaaaaeadaaaaddaaaadaaaedaaaaaaaaaaaaaaaaaaapa"
    "daaaadedddddaaadaaaaaaadddaaddddaddaadadadddddaaadadedddaeaaaaddddaaaaaa"
    "aaaaaaaddaaadaadadaaadaadadduaaaaaaaaaadaaaacaaaaapaaacaapapdeaaddapaaap"
    "aaaddddddeeuaaadpddddddaddddddddddddddddddcaaaaeaaeaaaddaaaaaaeaaadaaaaa"
    "aadaaaadaaaaaaaaaeaaadaaaaaaauddddddddddeadapdddadadaaadaaaapaadaaaaaaaa"
    "aaedddaaaaaaadaaaaaaaapdaaaaadaaadaaadadadaaedeaaddededapeaaaaaaaaaaaaaa"
    "adeadeaaaaaapaapaaaaeaaaaapaapddaapaaaaaappaaaaaaaapeaadaaaaaaaaaaaaaaad"
    "aaaaaaaaadaaaaaadaaaaaaaaeaaaduaaueeeddaadddaaaaaa"
)
# (rank, channel, plain_idx, clause_idx, verdict, group)
# channel: 0=thEmit, 1=obj, 2=surface.  verdict: C/D/held.
PAIRS = [
    (500, 1, 194, 524, 'D', 'P194'), (501, 1, 194, 525, 'D', 'P194'), (502, 1, 195, 187, 'D', 'P195'), (503, 1, 195, 267, 'D', 'P195'), (504, 1, 195, 284, 'D', 'P195'),
    (505, 1, 195, 382, 'D', 'P195'), (506, 1, 195, 383, 'D', 'P195'), (507, 1, 196, 24, 'D', 'P196'), (508, 1, 196, 175, 'D', 'P196'), (509, 1, 196, 178, 'D', 'P196'),
    (510, 1, 197, 416, 'D', 'P197'), (511, 1, 198, 39, 'D', 'P198'), (512, 1, 198, 44, 'D', 'P198'), (513, 1, 198, 82, 'D', 'P198'), (514, 1, 198, 172, 'D', 'P198'),
    (515, 1, 198, 173, 'D', 'P198'), (516, 1, 198, 187, 'D', 'P198'), (517, 1, 198, 200, 'D', 'P198'), (518, 1, 198, 201, 'D', 'P198'), (519, 1, 198, 214, 'D', 'P198'),
    (520, 1, 198, 216, 'D', 'P198'), (521, 1, 198, 303, 'D', 'P198'), (522, 1, 198, 304, 'D', 'P198'), (523, 1, 198, 323, 'D', 'P198'), (524, 1, 198, 324, 'D', 'P198'),
    (525, 1, 198, 350, 'D', 'P198'), (526, 1, 198, 387, 'D', 'P198'), (527, 1, 198, 395, 'D', 'P198'), (528, 1, 198, 396, 'D', 'P198'), (529, 1, 198, 397, 'D', 'P198'),
    (530, 1, 198, 424, 'D', 'P198'), (531, 1, 198, 499, 'D', 'P198'), (532, 1, 199, 163, 'D', 'P199'), (533, 1, 199, 306, 'D', 'P199'), (534, 1, 203, 37, 'D', 'P203'),
    (535, 1, 203, 194, 'D', 'P203'), (536, 1, 203, 204, 'D', 'P203'), (537, 1, 203, 243, 'D', 'P203'), (538, 1, 203, 244, 'D', 'P203'), (539, 1, 203, 245, 'D', 'P203'),
    (540, 1, 203, 259, 'D', 'P203'), (541, 1, 203, 261, 'D', 'P203'), (542, 1, 203, 308, 'D', 'P203'), (543, 1, 203, 309, 'D', 'P203'), (544, 1, 203, 310, 'D', 'P203'),
    (545, 1, 203, 311, 'D', 'P203'), (546, 1, 203, 312, 'D', 'P203'), (547, 1, 203, 319, 'D', 'P203'), (548, 1, 203, 329, 'D', 'P203'), (549, 1, 203, 364, 'D', 'P203'),
    (550, 1, 203, 369, 'D', 'P203'), (551, 1, 203, 371, 'D', 'P203'), (552, 1, 203, 395, 'D', 'P203'), (553, 1, 217, 44, 'D', 'P217'), (554, 1, 217, 173, 'D', 'P217'),
    (555, 1, 217, 197, 'D', 'P217'), (556, 1, 217, 304, 'D', 'P217'), (557, 1, 217, 350, 'D', 'P217'), (558, 1, 217, 372, 'D', 'P217'), (559, 1, 217, 507, 'D', 'P217'),
    (560, 1, 229, 424, 'D', 'P229'), (561, 1, 232, 37, 'D', 'P232'), (562, 1, 232, 39, 'D', 'P232'), (563, 1, 232, 43, 'D', 'P232'), (564, 1, 232, 48, 'D', 'P232'),
    (565, 1, 232, 192, 'D', 'P232'), (566, 1, 232, 193, 'D', 'P232'), (567, 1, 232, 194, 'D', 'P232'), (568, 1, 232, 195, 'D', 'P232'), (569, 1, 232, 216, 'D', 'P232'),
    (570, 1, 232, 236, 'D', 'P232'), (571, 1, 232, 239, 'D', 'P232'), (572, 1, 232, 241, 'D', 'P232'), (573, 1, 232, 243, 'D', 'P232'), (574, 1, 232, 244, 'D', 'P232'),
    (575, 1, 232, 245, 'D', 'P232'), (576, 1, 232, 246, 'D', 'P232'), (577, 1, 232, 247, 'D', 'P232'), (578, 1, 232, 248, 'D', 'P232'), (579, 1, 232, 251, 'D', 'P232'),
    (580, 1, 232, 252, 'D', 'P232'), (581, 1, 232, 256, 'D', 'P232'), (582, 1, 232, 257, 'D', 'P232'), (583, 1, 232, 261, 'D', 'P232'), (584, 1, 232, 263, 'D', 'P232'),
    (585, 1, 232, 308, 'D', 'P232'), (586, 1, 232, 312, 'D', 'P232'), (587, 1, 232, 315, 'D', 'P232'), (588, 1, 232, 319, 'D', 'P232'), (589, 1, 232, 324, 'D', 'P232'),
    (590, 1, 232, 346, 'D', 'P232'), (591, 1, 232, 347, 'D', 'P232'), (592, 1, 232, 349, 'D', 'P232'), (593, 1, 232, 360, 'D', 'P232'), (594, 1, 232, 362, 'D', 'P232'),
    (595, 1, 232, 364, 'D', 'P232'), (596, 1, 232, 365, 'D', 'P232'), (597, 1, 232, 369, 'D', 'P232'), (598, 1, 232, 370, 'D', 'P232'), (599, 1, 232, 371, 'D', 'P232'),
    (600, 1, 232, 384, 'D', 'P232'), (601, 1, 232, 391, 'D', 'P232'), (602, 1, 232, 392, 'D', 'P232'), (603, 1, 232, 393, 'D', 'P232'), (604, 1, 232, 397, 'D', 'P232'),
    (605, 1, 232, 403, 'D', 'P232'), (606, 1, 232, 410, 'D', 'P232'), (607, 1, 232, 470, 'D', 'P232'), (608, 1, 232, 471, 'D', 'P232'), (609, 1, 232, 499, 'D', 'P232'),
    (610, 1, 232, 519, 'D', 'P232'), (611, 1, 232, 520, 'D', 'P232'), (612, 1, 232, 524, 'D', 'P232'), (613, 1, 232, 525, 'D', 'P232'), (614, 1, 232, 526, 'D', 'P232'),
    (615, 1, 239, 82, 'D', 'P239'), (616, 1, 239, 318, 'D', 'P239'), (617, 1, 239, 344, 'D', 'P239'), (618, 1, 258, 332, 'D', 'P258'), (619, 1, 267, 187, 'D', 'P267'),
    (620, 1, 267, 197, 'D', 'P267'), (621, 1, 267, 267, 'D', 'P267'), (622, 1, 267, 272, 'D', 'P267'), (623, 1, 267, 372, 'D', 'P267'), (624, 1, 269, 272, 'D', 'P269'),
    (625, 1, 273, 330, 'D', 'P273'), (626, 1, 274, 284, 'D', 'P274'), (627, 1, 275, 281, 'D', 'P275'), (628, 1, 275, 284, 'D', 'P275'), (629, 1, 276, 281, 'D', 'P276'),
    (630, 1, 276, 284, 'D', 'P276'), (631, 1, 277, 281, 'D', 'P277'), (632, 1, 277, 284, 'D', 'P277'), (633, 1, 280, 284, 'D', 'P280'), (634, 1, 281, 284, 'D', 'P281'),
    (635, 1, 283, 44, 'D', 'P283'), (636, 1, 283, 173, 'D', 'P283'), (637, 1, 283, 187, 'D', 'P283'), (638, 1, 283, 197, 'D', 'P283'), (639, 1, 283, 220, 'D', 'P283'),
    (640, 1, 283, 267, 'D', 'P283'), (641, 1, 283, 304, 'D', 'P283'), (642, 1, 283, 350, 'D', 'P283'), (643, 1, 283, 372, 'D', 'P283'), (644, 1, 283, 382, 'D', 'P283'),
    (645, 1, 283, 383, 'D', 'P283'), (646, 1, 283, 507, 'D', 'P283'), (647, 1, 285, 444, 'D', 'P285'), (648, 1, 285, 445, 'D', 'P285'), (649, 1, 286, 284, 'D', 'P286'),
    (650, 1, 287, 284, 'D', 'P287'), (651, 1, 288, 159, 'D', 'P288'), (652, 1, 288, 318, 'D', 'P288'), (653, 1, 291, 126, 'D', 'P291'), (654, 1, 291, 163, 'D', 'P291'),
    (655, 1, 291, 306, 'D', 'P291'), (656, 1, 291, 318, 'D', 'P291'), (657, 1, 292, 44, 'D', 'P292'), (658, 1, 292, 82, 'D', 'P292'), (659, 1, 292, 86, 'D', 'P292'),
    (660, 1, 292, 87, 'D', 'P292'), (661, 1, 292, 168, 'D', 'P292'), (662, 1, 292, 170, 'D', 'P292'), (663, 1, 292, 173, 'D', 'P292'), (664, 1, 292, 187, 'D', 'P292'),
    (665, 1, 292, 267, 'D', 'P292'), (666, 1, 292, 304, 'D', 'P292'), (667, 1, 292, 344, 'D', 'P292'), (668, 1, 292, 350, 'D', 'P292'), (669, 1, 292, 372, 'D', 'P292'),
    (670, 1, 292, 382, 'D', 'P292'), (671, 1, 292, 383, 'D', 'P292'), (672, 1, 292, 387, 'D', 'P292'), (673, 1, 292, 424, 'D', 'P292'), (674, 1, 293, 44, 'D', 'P293'),
    (675, 1, 293, 87, 'D', 'P293'), (676, 1, 293, 170, 'D', 'P293'), (677, 1, 293, 173, 'D', 'P293'), (678, 1, 293, 187, 'D', 'P293'), (679, 1, 293, 304, 'D', 'P293'),
    (680, 1, 293, 350, 'D', 'P293'), (681, 1, 293, 372, 'D', 'P293'), (682, 1, 293, 382, 'D', 'P293'), (683, 1, 293, 424, 'D', 'P293'), (684, 1, 294, 44, 'D', 'P294'),
    (685, 1, 294, 82, 'D', 'P294'), (686, 1, 294, 87, 'D', 'P294'), (687, 1, 294, 173, 'D', 'P294'), (688, 1, 294, 187, 'D', 'P294'), (689, 1, 294, 304, 'D', 'P294'),
    (690, 1, 294, 350, 'D', 'P294'), (691, 1, 294, 372, 'D', 'P294'), (692, 1, 294, 382, 'D', 'P294'), (693, 1, 294, 383, 'D', 'P294'), (694, 1, 294, 387, 'D', 'P294'),
    (695, 1, 294, 424, 'D', 'P294'), (696, 1, 301, 44, 'D', 'P301'), (697, 1, 301, 82, 'D', 'P301'), (698, 1, 301, 173, 'D', 'P301'), (699, 1, 301, 187, 'D', 'P301'),
    (700, 1, 301, 304, 'D', 'P301'), (701, 1, 301, 350, 'D', 'P301'), (702, 1, 301, 387, 'D', 'P301'), (703, 1, 301, 424, 'D', 'P301'), (704, 1, 303, 44, 'D', 'P303'),
    (705, 1, 303, 82, 'D', 'P303'), (706, 1, 303, 173, 'D', 'P303'), (707, 1, 303, 187, 'D', 'P303'), (708, 1, 303, 304, 'D', 'P303'), (709, 1, 303, 344, 'D', 'P303'),
    (710, 1, 303, 350, 'D', 'P303'), (711, 1, 303, 372, 'D', 'P303'), (712, 1, 303, 387, 'D', 'P303'), (713, 1, 303, 424, 'D', 'P303'), (714, 1, 304, 82, 'D', 'P304'),
    (715, 1, 304, 344, 'D', 'P304'), (716, 1, 306, 330, 'D', 'P306'), (717, 1, 306, 372, 'D', 'P306'), (718, 1, 308, 44, 'D', 'P308'), (719, 1, 308, 82, 'D', 'P308'),
    (720, 1, 308, 173, 'D', 'P308'), (721, 1, 308, 187, 'D', 'P308'), (722, 1, 308, 304, 'D', 'P308'), (723, 1, 308, 350, 'D', 'P308'), (724, 1, 308, 372, 'D', 'P308'),
    (725, 1, 308, 382, 'D', 'P308'), (726, 1, 308, 383, 'D', 'P308'), (727, 1, 308, 387, 'D', 'P308'), (728, 1, 308, 424, 'D', 'P308'), (729, 1, 312, 87, 'D', 'P312'),
    (730, 1, 312, 187, 'D', 'P312'), (731, 1, 312, 304, 'D', 'P312'), (732, 1, 312, 372, 'D', 'P312'), (733, 1, 312, 382, 'D', 'P312'), (734, 1, 312, 383, 'D', 'P312'),
    (735, 1, 313, 33, 'D', 'P313'), (736, 1, 313, 40, 'D', 'P313'), (737, 1, 313, 44, 'D', 'P313'), (738, 1, 313, 86, 'D', 'P313'), (739, 1, 313, 170, 'D', 'P313'),
    (740, 1, 313, 173, 'D', 'P313'), (741, 1, 313, 197, 'D', 'P313'), (742, 1, 313, 267, 'D', 'P313'), (743, 1, 313, 304, 'D', 'P313'), (744, 1, 313, 350, 'D', 'P313'),
    (745, 1, 313, 372, 'D', 'P313'), (746, 1, 313, 382, 'D', 'P313'), (747, 1, 313, 383, 'D', 'P313'), (748, 1, 313, 424, 'D', 'P313'), (749, 1, 313, 507, 'D', 'P313'),
    (750, 1, 314, 330, 'D', 'P314'), (751, 1, 316, 330, 'D', 'P316'), (752, 1, 316, 372, 'D', 'P316'), (753, 1, 329, 82, 'D', 'P329'), (754, 1, 329, 344, 'D', 'P329'),
    (755, 1, 332, 245, 'D', 'P332'), (756, 1, 342, 44, 'D', 'P342'), (757, 1, 342, 173, 'D', 'P342'), (758, 1, 342, 197, 'D', 'P342'), (759, 1, 342, 304, 'D', 'P342'),
    (760, 1, 342, 330, 'D', 'P342'), (761, 1, 342, 350, 'D', 'P342'), (762, 1, 342, 372, 'D', 'P342'), (763, 1, 342, 507, 'D', 'P342'), (764, 1, 355, 187, 'D', 'P355'),
    (765, 1, 355, 267, 'D', 'P355'), (766, 1, 355, 382, 'D', 'P355'), (767, 1, 355, 383, 'D', 'P355'), (768, 1, 357, 40, 'D', 'P357'), (769, 1, 359, 34, 'D', 'P359'),
    (770, 1, 359, 267, 'D', 'P359'), (771, 1, 359, 382, 'D', 'P359'), (772, 1, 359, 447, 'D', 'P359'), (773, 1, 366, 24, 'D', 'P366'), (774, 1, 366, 33, 'D', 'P366'),
    (775, 1, 366, 40, 'D', 'P366'), (776, 1, 366, 44, 'D', 'P366'), (777, 1, 366, 59, 'D', 'P366'), (778, 1, 366, 73, 'D', 'P366'), (779, 1, 366, 173, 'D', 'P366'),
    (780, 1, 366, 187, 'D', 'P366'), (781, 1, 366, 227, 'D', 'P366'), (782, 1, 366, 350, 'D', 'P366'), (783, 1, 366, 372, 'D', 'P366'), (784, 1, 366, 417, 'D', 'P366'),
    (785, 1, 366, 424, 'D', 'P366'), (786, 1, 367, 24, 'D', 'P367'), (787, 1, 367, 175, 'D', 'P367'), (788, 1, 367, 178, 'D', 'P367'), (789, 1, 368, 24, 'D', 'P368'),
    (790, 1, 368, 33, 'D', 'P368'), (791, 1, 368, 40, 'D', 'P368'), (792, 1, 368, 44, 'D', 'P368'), (793, 1, 368, 59, 'D', 'P368'), (794, 1, 368, 73, 'D', 'P368'),
    (795, 1, 368, 173, 'D', 'P368'), (796, 1, 368, 187, 'D', 'P368'), (797, 1, 368, 197, 'D', 'P368'), (798, 1, 368, 227, 'D', 'P368'), (799, 1, 368, 304, 'D', 'P368'),
    (800, 1, 368, 350, 'D', 'P368'), (801, 1, 368, 372, 'D', 'P368'), (802, 1, 368, 417, 'D', 'P368'), (803, 1, 368, 424, 'D', 'P368'), (804, 1, 368, 507, 'D', 'P368'),
    (805, 1, 369, 24, 'D', 'P369'), (806, 1, 369, 33, 'D', 'P369'), (807, 1, 369, 40, 'D', 'P369'), (808, 1, 369, 44, 'D', 'P369'), (809, 1, 369, 59, 'D', 'P369'),
    (810, 1, 369, 73, 'D', 'P369'), (811, 1, 369, 173, 'D', 'P369'), (812, 1, 369, 187, 'D', 'P369'), (813, 1, 369, 227, 'D', 'P369'), (814, 1, 369, 304, 'D', 'P369'),
    (815, 1, 369, 350, 'D', 'P369'), (816, 1, 369, 372, 'D', 'P369'), (817, 1, 369, 417, 'D', 'P369'), (818, 1, 369, 424, 'D', 'P369'), (819, 1, 374, 187, 'D', 'P374'),
    (820, 1, 374, 267, 'D', 'P374'), (821, 1, 374, 382, 'D', 'P374'), (822, 1, 374, 383, 'D', 'P374'), (823, 1, 377, 187, 'D', 'P377'), (824, 1, 377, 267, 'D', 'P377'),
    (825, 1, 377, 382, 'D', 'P377'), (826, 1, 377, 383, 'D', 'P377'), (827, 1, 379, 187, 'D', 'P379'), (828, 1, 379, 267, 'D', 'P379'), (829, 1, 379, 382, 'D', 'P379'),
    (830, 1, 379, 383, 'D', 'P379'), (831, 1, 381, 187, 'D', 'P381'), (832, 1, 381, 267, 'D', 'P381'), (833, 1, 381, 382, 'D', 'P381'), (834, 1, 381, 383, 'D', 'P381'),
    (835, 1, 382, 69, 'D', 'P382'), (836, 1, 382, 70, 'D', 'P382'), (837, 1, 382, 71, 'D', 'P382'), (838, 1, 382, 268, 'D', 'P382'), (839, 1, 382, 324, 'D', 'P382'),
    (840, 1, 382, 377, 'D', 'P382'), (841, 1, 382, 396, 'D', 'P382'), (842, 1, 382, 397, 'D', 'P382'), (843, 1, 382, 436, 'D', 'P382'), (844, 1, 382, 499, 'D', 'P382'),
    (845, 1, 394, 33, 'D', 'P394'), (846, 1, 394, 44, 'D', 'P394'), (847, 1, 394, 173, 'D', 'P394'), (848, 1, 394, 197, 'D', 'P394'), (849, 1, 394, 304, 'D', 'P394'),
    (850, 1, 394, 350, 'D', 'P394'), (851, 1, 394, 372, 'D', 'P394'), (852, 1, 402, 187, 'D', 'P402'), (853, 1, 402, 372, 'D', 'P402'), (854, 1, 402, 382, 'D', 'P402'),
    (855, 1, 402, 383, 'D', 'P402'), (856, 1, 403, 187, 'D', 'P403'), (857, 1, 403, 372, 'D', 'P403'), (858, 1, 403, 382, 'D', 'P403'), (859, 1, 403, 383, 'D', 'P403'),
    (860, 1, 408, 330, 'D', 'P408'), (861, 1, 408, 372, 'D', 'P408'), (862, 1, 418, 507, 'D', 'P418'), (863, 1, 421, 220, 'D', 'P421'), (864, 1, 421, 284, 'D', 'P421'),
    (865, 1, 421, 444, 'D', 'P421'), (866, 1, 421, 445, 'D', 'P421'), (867, 1, 423, 281, 'D', 'P423'), (868, 1, 423, 284, 'D', 'P423'), (869, 1, 431, 281, 'D', 'P431'),
    (870, 1, 431, 284, 'D', 'P431'), (871, 1, 432, 220, 'D', 'P432'), (872, 1, 442, 507, 'D', 'P442'), (873, 1, 445, 87, 'D', 'P445'), (874, 1, 445, 170, 'D', 'P445'),
    (875, 1, 445, 187, 'D', 'P445'), (876, 1, 445, 267, 'D', 'P445'), (877, 1, 445, 304, 'D', 'P445'), (878, 1, 445, 372, 'D', 'P445'), (879, 1, 445, 382, 'D', 'P445'),
    (880, 1, 445, 383, 'D', 'P445'), (881, 1, 449, 33, 'D', 'P449'), (882, 1, 449, 44, 'D', 'P449'), (883, 1, 449, 173, 'D', 'P449'), (884, 1, 449, 197, 'D', 'P449'),
    (885, 1, 449, 304, 'D', 'P449'), (886, 1, 449, 350, 'D', 'P449'), (887, 1, 449, 372, 'D', 'P449'), (888, 1, 449, 507, 'D', 'P449'), (889, 1, 465, 24, 'D', 'P465'),
    (890, 1, 465, 40, 'D', 'P465'), (891, 1, 465, 175, 'D', 'P465'), (892, 1, 465, 178, 'D', 'P465'), (893, 1, 467, 40, 'D', 'P467'), (894, 1, 467, 178, 'D', 'P467'),
    (895, 1, 468, 44, 'D', 'P468'), (896, 1, 468, 173, 'D', 'P468'), (897, 1, 468, 197, 'D', 'P468'), (898, 1, 468, 304, 'D', 'P468'), (899, 1, 468, 350, 'D', 'P468'),
    (900, 1, 468, 372, 'D', 'P468'), (901, 1, 468, 507, 'D', 'P468'), (902, 1, 470, 40, 'D', 'P470'), (903, 1, 470, 178, 'D', 'P470'), (904, 1, 473, 464, 'D', 'P473'),
    (905, 1, 473, 465, 'D', 'P473'), (906, 1, 474, 264, 'D', 'P474'), (907, 1, 474, 277, 'D', 'P474'), (908, 1, 474, 288, 'D', 'P474'), (909, 1, 474, 331, 'D', 'P474'),
    (910, 1, 474, 403, 'D', 'P474'), (911, 1, 475, 44, 'D', 'P475'), (912, 1, 475, 173, 'D', 'P475'), (913, 1, 475, 197, 'D', 'P475'), (914, 1, 475, 304, 'D', 'P475'),
    (915, 1, 475, 350, 'D', 'P475'), (916, 1, 475, 372, 'D', 'P475'), (917, 1, 475, 507, 'D', 'P475'), (918, 1, 481, 24, 'D', 'P481'), (919, 1, 481, 33, 'D', 'P481'),
    (920, 1, 481, 40, 'D', 'P481'), (921, 1, 481, 44, 'D', 'P481'), (922, 1, 481, 59, 'D', 'P481'), (923, 1, 481, 73, 'D', 'P481'), (924, 1, 481, 173, 'D', 'P481'),
    (925, 1, 481, 175, 'D', 'P481'), (926, 1, 481, 178, 'D', 'P481'), (927, 1, 481, 187, 'D', 'P481'), (928, 1, 481, 197, 'D', 'P481'), (929, 1, 481, 227, 'D', 'P481'),
    (930, 1, 481, 304, 'D', 'P481'), (931, 1, 481, 350, 'D', 'P481'), (932, 1, 481, 372, 'D', 'P481'), (933, 1, 481, 417, 'D', 'P481'), (934, 1, 481, 424, 'D', 'P481'),
    (935, 1, 481, 460, 'D', 'P481'), (936, 1, 481, 507, 'D', 'P481'), (937, 1, 500, 82, 'D', 'P500'), (938, 1, 500, 344, 'D', 'P500'), (939, 1, 504, 416, 'D', 'P504'),
    (940, 1, 510, 444, 'D', 'P510'), (941, 1, 510, 445, 'D', 'P510'), (942, 1, 526, 187, 'D', 'P526'), (943, 1, 526, 267, 'D', 'P526'), (944, 1, 526, 382, 'D', 'P526'),
    (945, 1, 526, 383, 'D', 'P526'), (946, 1, 543, 444, 'D', 'P543'), (947, 1, 543, 445, 'D', 'P543'), (948, 1, 544, 187, 'D', 'P544'), (949, 1, 544, 267, 'D', 'P544'),
    (950, 1, 544, 281, 'D', 'P544'), (951, 1, 544, 284, 'D', 'P544'), (952, 1, 544, 382, 'D', 'P544'), (953, 1, 544, 383, 'D', 'P544'), (954, 2, 1, 5, 'D', 'P1'),
    (955, 2, 1, 11, 'D', 'P1'), (956, 2, 1, 33, 'D', 'P1'), (957, 2, 1, 44, 'D', 'P1'), (958, 2, 1, 46, 'D', 'P1'), (959, 2, 1, 59, 'D', 'P1'),
    (960, 2, 1, 60, 'D', 'P1'), (961, 2, 1, 86, 'D', 'P1'), (962, 2, 1, 138, 'D', 'P1'), (963, 2, 1, 171, 'D', 'P1'), (964, 2, 1, 175, 'D', 'P1'),
    (965, 2, 1, 178, 'D', 'P1'), (966, 2, 1, 184, 'D', 'P1'), (967, 2, 1, 186, 'D', 'P1'), (968, 2, 1, 197, 'D', 'P1'), (969, 2, 1, 227, 'D', 'P1'),
    (970, 2, 1, 267, 'D', 'P1'), (971, 2, 1, 269, 'D', 'P1'), (972, 2, 1, 272, 'D', 'P1'), (973, 2, 1, 284, 'D', 'P1'), (974, 2, 1, 300, 'D', 'P1'),
    (975, 2, 1, 304, 'D', 'P1'), (976, 2, 1, 343, 'D', 'P1'), (977, 2, 1, 350, 'D', 'P1'), (978, 2, 1, 368, 'D', 'P1'), (979, 2, 1, 372, 'D', 'P1'),
    (980, 2, 1, 376, 'D', 'P1'), (981, 2, 1, 382, 'D', 'P1'), (982, 2, 1, 383, 'D', 'P1'), (983, 2, 1, 413, 'D', 'P1'), (984, 2, 1, 417, 'D', 'P1'),
    (985, 2, 1, 447, 'D', 'P1'), (986, 2, 1, 486, 'D', 'P1'), (987, 2, 1, 514, 'D', 'P1'), (988, 2, 2, 35, 'D', 'P2'), (989, 2, 2, 37, 'D', 'P2'),
    (990, 2, 2, 43, 'D', 'P2'), (991, 2, 2, 45, 'D', 'P2'), (992, 2, 2, 48, 'D', 'P2'), (993, 2, 2, 56, 'D', 'P2'), (994, 2, 2, 122, 'D', 'P2'),
    (995, 2, 2, 188, 'D', 'P2'), (996, 2, 2, 206, 'D', 'P2'), (997, 2, 2, 210, 'D', 'P2'), (998, 2, 2, 213, 'D', 'P2'), (999, 2, 2, 219, 'D', 'P2'),
]
GROUPS = {
    'P194': 'PreserveClearTypeV40=true時のみprep先頭INSTCTRL列の出力を抑止する義務。対向mustはcast<int>(px)のsigned_tdiv展開と共有fpgmヘルパ合成・呼出のみの出力であり、抑止対象のINSTCTRL列とは別出力で、抑止がヘルパ出力を禁じない。',
    'P195': '同一グリフ名の複数glyph宣言・単一グリフ内2回以上のcomposeをTH050とする診断処分。対向mustNotは名前解決省略禁止・トップレベル幾何TH022・U+FFFFのcmap格納禁止・複合グリフ内幾何禁止で、いずれも重複宣言の受理を要求しない。',
    'P196': '未知TypeName（void含む）を最優先でTH051とする診断処分。対向mustNotはvoid等の保護識別子宣言禁止・暗黙真偽値解釈禁止・return形禁止であり、型位置と識別子宣言・条件式・return文で位置が分かれる。',
    'P197': 'StabProperty列挙値の不正識別子をTH001とする字句・構文処分。対向mustNotはContinuous変位場全体をStorageへ保持しない生成方式の禁止であり、列挙値の受理可否とは別行為。',
    'P198': 'UnsafeFlagsの同一フラグ重複を冪等な集合和として合法受理し未知フラグのみTH012とする複合義務。対向条項はunsafe内tape宣言・スコープ・シャドーイング・名前解決・フラグ継承・配置・ガード波及等の規則で、既知フラグ重複の拒否も未知フラグの受理も要求しない。unsafeフラグ位置の名前解決省略禁止は未知フラグ検査と同方向。',
    'P199': 'asm引数・修飾値への識別子やニモニック位置への変数名・予約語をTH001とする処分。対向mustNotは非代表点数0でのSLOOP/SHP不出力と254頂点バッチ化であり、生成側の数値PUSHB列であって利用者識別子引数の受理を要求しない。',
    'P203': '文レベルasmを純増減0かつアンダーフローなしの場合にのみ受理する禁止的義務。対向mustはasm抽象スタック解析・GS復元・prep自動合成・字句緩和・Shift生成列等の解析・生成義務であり、純増減非0やアンダーフローするasmの受理を要求しない。字句緩和はキーワード受理のみでスタック効果条件を緩めない。',
    'P217': '資源診断を実際に出力されるバイトコードから到達可能な対象に限る算定範囲義務。対向mustNotはtape宣言スコープ・シャドーイング・重複宣言・静的操作配置・prep幾何・ラスタライザ結果の扱いであり、到達不能対象の資源診断を要求しない。',
    'P229': 'tz_0..tz_11のFID参照23件を調整する生成義務。対向mustNotはtape規則の適用とtz階層ゼロ初期化を後方ジャンプ・ループ列で代替しない禁止であり、FID参照調整とは別行為。',
    'P232': '未到達Deadなfpgm関数をmaxTwilightPointsおよびTH109判定の対象外とする禁止的義務。対向mustのうちDead関数のFDEF出力・maxFunctionDefs除外は同方向であり、その他は到達可能コード・prep・グリフ・共有ヘルパの生成、tapeスコープ、スタック・呼出深度解析等の義務で、Dead関数のmaxTwilightPoints算入を要求しない。資源算定の走査義務もDead除外を含む算定範囲の上で両立する（5.2節Dead関数と資源診断）。',
    'P239': 'Phase 3に直接asmがあるグリフのPhase 3末尾へRestoreDefaultGSを挿入する生成義務。対向mustNotはasm由来非0/1値の意味論波及禁止・Phase 2のMDAP/MIRP制限・asm前後のシャドウ退避復元禁止であり、Graphics State復元列と大域シャドウ復元は別機構・別フェーズ。',
    'P258': 'Storage総量65535超でTH101/TH113を送出しちょうど65535を受理する診断処分。対向mustはシャドウスロットをS_prog/S_totalへ算入する会計義務であり、算入した総量に対する閾値判定と整合する。',
    'P267': 'metrics指定グリフ名が存在しない場合にTH042を送出する診断処分。対向mustNotは名前解決省略禁止・metrics重複TH050・トップレベル幾何TH022・ゼロ幅グリフのTH201警告抑制・prep幾何禁止であり、存在しないグリフ名の受理を要求しない。',
    'P269': 'rsb宣言値と幾何計算値に差分がある場合にTH202警告を送出する義務。対向mustNotはゼロ幅グリフでrsb省略または幾何値一致時にTH201警告を送出しない条件であり、その条件ではrsb差分が存在せずTH202の条件と分かれる。警告コードも別。',
    'P273': 'PairPosFormat1が上限内に収まる場合に単一Lookupとして出力する生成手順。対向mustNotはEdgeRef昇格SHPIXの変位量インラインプッシュ禁止であり、GPOSテーブル出力とは別対象。',
    'P274': '同一グリフ名の複数glyph宣言をTH050とする診断処分。対向mustNotはU+FFFFをcmapへ格納しない禁止であり、重複宣言の受理を要求しない。',
    'P275': '単一UTF-8文字グリフ名をU+FFFFを除きcmapへバインドする義務。対向mustNotは.notdefのcmapマッピング禁止とU+FFFFのcmap格納禁止であり、U+FFFFはplain側に明示例外があり.notdefは対象グリフが別。',
    'P276': 'AGL合致グリフ名（.notdef除く）を対応Unicodeへバインドする義務。対向mustNotは.notdefのcmapマッピング禁止とU+FFFF格納禁止であり、.notdefはplain側に明示例外がありU+FFFFはAGL単一スカラー写像の対象外として条件が分かれる。',
    'P277': '開発用グリフ（U+FFFF含む）をcmapへ登録せず参照専用として出力する義務。対向mustNotは.notdefのcmapマッピング禁止とU+FFFF格納禁止であり同方向。',
    'P280': 'デルタ一定区間を単一デルタセグメントとしてエンコードする生成手順。対向mustNotはU+FFFF終端センチネルの予約とU+FFFFをGID>=1で格納しない禁止であり、正当区間の符号化と終端センチネルは別セグメント。',
    'P281': 'デルタ不定区間をidRangeOffsetセグメントとしてエンコードする生成手順。対向mustNotはU+FFFF終端センチネル予約・格納禁止であり、正当区間の符号化とは別セグメント。',
    'P283': 'Standalone Profile（5.2節冒頭で明示）のhead固定値・loca整合生成義務。対向mustNotのunitsPerEm固定値自動適用禁止はModify Profileへの適用を禁じるもので範囲が分かれ、その他はprep/compose配置等の別禁止。',
    'P285': 'Standalone Profileのhhea導出と16-bit逸脱時TH063の義務。対向mustNotはModify Profileで元メタデータをStandalone固定値で上書きしない禁止であり、プロファイル範囲が分かれる。',
    'P286': '許容文字集合のグリフ名をそのままpost名として格納する生成義務。対向mustNotはU+FFFFのcmap格納禁止（post名uniFFFF自体は合法な開発用扱いと明記）であり、post格納とcmap登録は別行為。',
    'P287': '正規化後post名の重複衝突をTH050とする診断処分。対向mustNotはU+FFFFのcmap格納禁止であり、post名uniFFFF単独の合法性と他グリフとのpost名衝突は条件が分かれる。',
    'P288': 'Phase順序を固定する生成義務。対向mustNotは同一ペア以外を理由とするOuter.AlignToGrid統合省略禁止とPhase 2のMDAP/MIRP制限であり、いずれも固定されたPhase順序の内部規則で順序変更を要求しない。',
    'P291': 'Width/Height.ConstrainTo列にも頂点重なり判定を適用する義務。対向mustNotは別名束縛の同点判定単位・非代表点数0でのSHP不出力とバッチ化・Phase 2制限であり、重なり判定（TH068）とSHP発行条件は別判定で、b=0でSHPを出さないことは列の適用と両立する。',
    'P292': '輪郭数0単純グリフへの副作用記述をTH069とする診断処分。対向mustNotはtapeスコープ・asm意味論波及・拘束競合TH068・InterpolateBetween競合・raw_pt救済・シャドーイング・名前解決・トップレベル/複合/prep幾何・asmシャドウ・ガード波及・tape割当等の禁止であり、輪郭数0グリフへの副作用受理を要求しない。静的操作の配置合法性も輪郭数0の免除を意味しない。',
    'P293': '複合グリフ内純粋計算computeを合法とし幾何操作・raw_pt・when・stabをTH032とする処分。対向mustNotはcompute内tape宣言・whenとInterpolateBetween併用合法（非複合のPhase規則）・raw_pt救済・シャドーイング・名前解決・静的操作配置・prep幾何・複合幾何禁止・tape割当であり、複合幾何禁止は同方向、純粋計算の合法性と矛盾しない。',
    'P294': '文脈禁止＞TH069＞TH007という診断優先順位義務。対向mustNotは各禁止本体であり、優先順位は禁止を前提に送出順序のみを定めるため両立する。',
    'P301': 'unsafe(IgnoreDof)ではTH002のみ免除しTH068は通常どおり送出する義務。対向mustNotはunsafe配置・スコープ・シャドーイング・名前解決・ガード波及・tape割当等の禁止であり、IgnoreDofでのTH002送出もTH068免除も要求しない。',
    'P303': 'グリフ直下動的要素をソース出現順に直列実行する生成義務。対向mustNotはtapeスコープ・asm意味論波及・シャドーイング・名前解決・静的操作配置・asmシャドウ・prep幾何・ガード波及・tape割当であり、合法な動的要素の実行順序と禁止対象の制限は両立する。',
    'P304': 'スタック深度追跡で256超過時にTH102を送出する資源診断義務。対向mustNotはasm意味論波及禁止とasmシャドウ退避復元禁止であり別行為。',
    'P306': 'EdgeRef指定時にエッジ全構成頂点へ適用する生成義務。対向mustNotはSHPIX変位量のインラインプッシュ禁止（格納方法）とprep内EdgeRef禁止（文脈範囲）であり、適用対象範囲とは別。',
    'P308': '有効なstab指定グリフ末尾へ破壊命令ストリームを注入する生成義務。対向mustNotはtapeスコープ・シャドーイング・名前解決・静的操作配置・prep/複合グリフでのstab禁止・ガード波及・tape割当であり、有効なstabは単純グリフのAllowCorruptor指定時で禁止文脈と分かれる。',
    'P312': 'whenブロックのPPEM範囲を互いに素な領域へ解決して展開する生成義務。対向mustNotはwhenとInterpolateBetween併用合法・名前解決省略禁止・prep/複合グリフへのwhen配置禁止であり、合法配置されたwhenの展開とは条件が分かれる。',
    'P313': '合法配置WhenAction内の非変位操作等をTH014等とする診断・優先順位義務。対向mustNotはメタオブジェクト格納・tape値評価・tapeスコープ・拘束競合・raw_pt優先・シャドーイング・重複宣言・トップレベル幾何・配置禁止・prep/複合幾何・tape割当・ラスタライザ結果であり、plain自体が配置診断TH022/TH032/TH056の先行を明記して整合する。',
    'P314': 'デルタ値超過時のTH237警告とSHPIX昇格展開義務。対向mustNotはEdgeRef昇格SHPIXで変位量を各バッチ末尾へインラインプッシュしない格納方法の禁止であり、昇格自体を禁じず格納方法を制約する。',
    'P316': '帯域外PPEM部分のTH206警告とSHPIXフォールバック展開義務で、一時スロット事前格納・バッチ分割・TH102検査をplain自体が明記する。対向mustNotのインラインプッシュ禁止は同じ格納方法で同方向、prep内EdgeRef禁止は文脈範囲が別。',
    'P329': '既知WSスロットの禁止区分をTH116対象とする診断処分。対向mustNotはasm意味論波及禁止とasmシャドウ退避復元禁止であり別行為。',
    'P332': 'UnknownスロットWSをそれだけではTH116とせずグリフ文脈でL=Gとして受理する禁止的義務。対向mustは資源算定一致のためのasm走査義務であり、走査・保守的算定はTH116拒否を意味しない。',
    'P342': 'シャドウバックアップからの自動復元列とピーク・命令長算入、輪郭数0空白グリフの出力省略の生成義務。対向mustNotはtapeスコープ・シャドーイング・重複宣言・静的操作配置・SHPIXプッシュ方法・prep幾何・ラスタライザ結果であり、生成復元列の禁止を要求しない。',
    'P355': '呼出構文内の文脈禁止・定数要求＞TH019＞引数診断という優先順位義務。対向mustNotはcompose名前解決・トップレベル幾何・複合幾何禁止であり、優先順位は禁止を前提に順序のみを定める。',
    'P357': '未定義識別子foo(...)呼出をTH057とする診断処分。対向mustNotはtape識別子の単独値評価・引数渡し禁止（foo(arr)例）であり、未定義被呼出者とtape引数は別条件。',
    'P359': '呼出不能式への関数呼出をTH065としContourはTH014とする診断処分。対向mustNotは中間構造の単独評価禁止・トップレベル/複合でのContour禁止・Phantom Points除外であり、位置・文脈が分かれ、Contourの例外はplain自体が明記する。',
    'P366': '幾何型注釈の文脈別単一診断表義務。対向mustNotはtape/void宣言・比較・添字・シャドーイング・名前解決・スロット重ね・prep幾何TH022・stab確保量・tape割当等の禁止であり、診断表は禁止のうち送出する単一診断を選ぶもので注釈の受理を要求しない。',
    'P367': '未知型名・voidのTH051を幾何型注釈表に優先させる優先順位義務。対向mustNotはvoid識別子宣言・暗黙真偽値・return形の禁止であり位置が分かれる。',
    'P368': 'prep/fpgm/トップレベルで幾何型注釈にTH022を優先させる優先順位義務。対向mustNotのprep幾何禁止は同方向、その他はtape/void/比較/添字/シャドーイング/名前解決/重複宣言/スロット/配置/確保量等の別禁止。',
    'P369': 'グリフ/computeでvar・tape要素の幾何型をTH054としval幾何型注釈を不変エイリアスとして合法とする処分。対向mustNotのメタオブジェクト格納禁止はvar・tape・fpgm引数/戻り値への格納を禁じるものでval不変エイリアスは格納に当たらずplainが区別する。prep幾何禁止は文脈範囲が分かれ、その他は別禁止。',
    'P374': '名前解決診断TH028/TH050を循環TH026に優先させる優先順位義務。対向mustNotは名前解決省略禁止（同方向）・トップレベル幾何・複合幾何禁止であり両立する。',
    'P377': '自己参照composeを長さ1循環としてTH026とする診断処分。対向mustNotは名前解決省略禁止・トップレベル幾何・複合幾何禁止であり、自己参照composeの受理を要求しない。',
    'P379': 'composeオフセット式内幾何式をTH032とし他診断に優先させる処分。対向mustNotは名前解決省略禁止・トップレベル幾何（compose内はTH032と明記）・複合幾何禁止であり同方向。',
    'P381': '名前解決診断をTH032に優先させる優先順位義務。対向mustNotは名前解決省略禁止・トップレベル幾何・複合幾何禁止であり、優先順位は禁止を前提とする。',
    'P382': 'Modify Profileで入力フォント複合グリフへcompose文の有無によらず幾何禁止を適用する禁止的義務。対向mustは定数式要求・トップレベル幾何TH022・when配置TH032・compose構文の複合レコード化・stab単純グリフ限定・Modifyでのグリフ名解決・文脈優先順位であり、Modify複合グリフへの幾何操作許可を要求しない。グリフ名解決は幾何操作許可ではない。',
    'P394': '除算を共有fpgmヘルパsigned_tdiv呼出へ展開する生成義務。対向mustNotはメタオブジェクト格納・tapeスコープ・シャドーイング・重複宣言・静的操作配置・prep幾何等の禁止であり、コンパイラ生成ヘルパは利用者の幾何・tape宣言ではない。',
    'P402': 'stab/displacement内同一プロパティ重複をTH050とする診断処分。対向mustNotはstabプロパティ位置の名前解決省略禁止（同方向）とprep/複合でのstab配置禁止（文脈範囲別）。',
    'P403': 'stab変位計算で乱数2個を消費する生成義務（輪郭数0はTH069で到達不能が前提）。対向mustNotは名前解決省略禁止とprep/複合でのstab配置禁止であり文脈が分かれる。',
    'P408': '固有方向軸セレクタ由来振幅の非該当軸成分を0にマスクする生成義務。対向mustNotはSHPIXプッシュ方法とprep内EdgeRef禁止であり別行為・別文脈。',
    'P418': '構造として読めない入力フォントをTH070とする診断処分。対向mustNotはラスタライザ実行結果を通常完了として扱わない禁止であり、コンパイル時入力拒否と実行時結果扱いは別。',
    'P421': 'name指定をpostテーブルグリフ名で解決するModify解決義務。対向mustNotは固定nameのStandalone限定・U+FFFFのcmap格納禁止・元メタデータ上書き禁止であり、post名の読解による解決は固定値適用やメタデータ上書きではない。',
    'P423': 'unicode指定を入力フォントcmapで解決する義務。対向mustNotは.notdef/U+FFFFを出力cmapへマッピング・格納しない禁止であり、入力cmapの読解による解決とは方向が別。',
    'P431': 'Standalone Profileで宣言グリフと自動合成.notdefのみで解決する範囲義務。対向mustNotは.notdef/U+FFFFのcmap登録禁止であり、解決対象範囲とcmap登録は別行為。',
    'P432': 'Standalone ProfileでunitsPerEm=2048固定とする義務。対向mustNotは同固定値がStandaloneにのみ適用されModifyへ自動適用しない禁止であり明示的に範囲が一致する。',
    'P442': '輪郭数0単純グリフの既存命令列を対象指定がない限り保持・保存する義務。対向mustNotはラスタライザ結果を通常完了として扱わない禁止であり別行為。',
    'P445': 'Modify複合グリフへの幾何操作・raw_pt・when・stabをTH032で診断する義務。対向mustNotはwhen併用合法・raw_pt救済・名前解決・トップレベル幾何・静的操作配置・prep幾何・複合幾何禁止であり、複合幾何禁止は同方向。',
    'P449': 'Replaceモードで既存fpgm/prep/cvtテーブルを破棄し生成分のみ出力する義務。対向mustNotはメタオブジェクト格納・tapeスコープ・シャドーイング・重複宣言・静的操作配置・prep幾何・ラスタライザ結果であり、Replaceモードでの既存テーブル保持を要求しない。',
    'P465': '束縛・代入・文脈期待型・return形等の型整合検査義務。対向mustNotはvoid識別子宣言・tape値評価/return・暗黙真偽値・return形禁止であり、型検査はこれら禁止と整合する。',
    'P467': '型診断コード割当（TH104/TH023/TH038/TH024/TH107/TH017/TH021/TH051/TH073）義務。対向mustNotはtape値評価禁止とreturn形禁止であり、return形不一致TH021は同方向。',
    'P468': '大域tape注釈同士の競合を診断する義務。対向mustNotはprep tapeスコープ・シャドーイング・重複宣言・静的操作配置・prep幾何・ラスタライザ結果であり、注釈競合と宣言スコープは別条件。',
    'P470': '確定return型同士の競合TH017を含め関数シグネチャを推論固定する義務。対向mustNotはtape値評価禁止とreturn形禁止（TH021）であり、競合の種類が別。',
    'P473': '型証明できないWSを含むraw/tz_*の最終値経路を型伝播対象外としraw asm内の単位を検査対象外とする禁止的義務。対向mustはstrict_types=True明示指定時に限りraw/raw_rsをTH104とする注釈必須モード義務であり、モード条件が分かれる。strict時の拒否は単位検査ではなく注釈必須違反としての処分。',
    'P474': '常時TH116になる既知スロットへのWSを型追跡対象外とし計画段TH116を前倒ししない禁止的義務。対向mustはmaxp/GPOS/cmap等の65535超過診断・SHPIXスロット範囲・stabアンロール等の義務であり対象フィールドが別。追跡除外はWSの許可ではなく計画段TH116は残る。',
    'P475': '大域スロット経由の文脈跨ぎ型等式追跡を限定範囲に限る義務。対向mustNotはtapeスコープ・シャドーイング・重複宣言・静的操作配置・prep幾何・ラスタライザ結果であり別行為。',
    'P481': 'ソース経路で全スカラー文へ型注釈を付けparam_types/return_type/top_tapesを伝播する義務（型不明仮引数はNone、戻り型注釈なしはvoid）。対向mustNotはtape/void宣言・メタオブジェクト格納・tape値評価・tapeスコープ・比較・添字・シャドーイング・暗黙真偽値・return形・名前解決・重複宣言・スロット重ね・静的操作配置・prep幾何・stab確保量・tape割当・ラスタライザ結果であり、注釈伝播は利用者宣言・格納ではない。Noneを型不明ワイルドカードとしintと決め付けない禁止は同方向。',
    'P500': 'ソース経路asm絶対参照命令を原則TH073としTH116条件該当時はTH116を優先させる診断・優先順位義務。対向mustNotはasm意味論波及禁止とasmシャドウ退避復元禁止であり別行為。',
    'P504': 'ModifyのContinuous select=Allも並行RNG生成としフィールドテープを保持せず確保量でTH101/TH113判定する義務。対向mustNotは両プロファイルでContinuous変位場全体をStorageへ保持しない禁止であり同方向。',
    'P510': 'Modifyでheadバウンディングボックス・hhea・OS/2メトリクスを保持する義務。対向mustNotは元メタデータをStandalone固定値で上書きしない禁止であり同方向。',
    'P526': 'compose文内TH032＞TH026＞TH041/TH104/TH063の局所優先順位義務。対向mustNotは名前解決省略禁止・トップレベル幾何・複合幾何禁止であり、優先順位は禁止を前提とする。',
    'P543': 'Standalone Profile（7.2節11項）の単一Regularスタイル・hhea/OS/2固定義務。対向mustNotはModifyで元メタデータをStandalone固定値で上書きしない禁止でありプロファイル範囲が分かれる。',
    'P544': 'Standaloneのcmap単射写像とエイリアスのcomposeラッパー表現義務。対向mustNotは名前解決省略禁止・トップレベル幾何・複合グリフ内幾何禁止・.notdef/U+FFFFのcmap登録禁止であり、ラッパーはcompose宣言自体で複合内幾何操作ではなく、cmap例外は明示範囲と両立する。',
    'P1': 'DoF・制御フロー・配列境界・ゼロ除算・DAG・幾何セレクタ妥当性をコンパイル時静的検証する設計原則義務。対向mustNotは輪郭入力推測禁止・欠落輪郭への推測診断禁止・メタオブジェクト格納・tape宣言/型・比較・拘束上書き・セレクタ再抽出・val再代入・暗黙真偽値・return形・unsafe継承・輪郭数0抽出省略・重複宣言・スロット重ね・トップレベル/prep幾何・定数トークン・TH201抑制・U+FFFF格納・TH068優先・静的操作配置・シャドウ復元部分最適化・シャドーイング・受け入れ成功扱い・複合暗黙アクセス/幾何・stabセレクタ脱落・stab確保量・Phantom PointsのDoF除外・輪郭数0算入・壊れたフォント生成等の個別禁止であり、検証原則の具体化・限定であって検証省略や崩壊受理を要求しない。欠落輪郭への推測診断禁止は入力欠落時の限定、TH068優先は診断順序、Phantom除外はDoF算定範囲の定義として両立する。',
    'P2': '低級スタック操作・生インデックス操作・意図的グリッチ注入をunsafeスコープ内に隔離する禁止的設計原則義務。対向mustはContour添字定数・仮想アンカー確保・tapeスコープ/添字型/ゼロ初期化・同点判定単位・複合代入単回評価・asm文法・スタック深度一致・左辺値・POP清掃等の義務であり、unsafe外での利用者低級操作を要求しない。生成側のスタック清掃・解析はコンパイラ側行為。',
}
EXPECTED_GROUP_COUNTS = {'P194': 2, 'P195': 5, 'P196': 3, 'P197': 1, 'P198': 21, 'P199': 2, 'P203': 19, 'P217': 7, 'P229': 1, 'P232': 54, 'P239': 3, 'P258': 1, 'P267': 5, 'P269': 1, 'P273': 1, 'P274': 1, 'P275': 2, 'P276': 2, 'P277': 2, 'P280': 1, 'P281': 1, 'P283': 12, 'P285': 2, 'P286': 1, 'P287': 1, 'P288': 2, 'P291': 4, 'P292': 17, 'P293': 10, 'P294': 12, 'P301': 8, 'P303': 10, 'P304': 2, 'P306': 2, 'P308': 11, 'P312': 6, 'P313': 15, 'P314': 1, 'P316': 2, 'P329': 2, 'P332': 1, 'P342': 8, 'P355': 4, 'P357': 1, 'P359': 4, 'P366': 13, 'P367': 3, 'P368': 16, 'P369': 14, 'P374': 4, 'P377': 4, 'P379': 4, 'P381': 4, 'P382': 10, 'P394': 7, 'P402': 4, 'P403': 4, 'P408': 2, 'P418': 1, 'P421': 4, 'P423': 2, 'P431': 2, 'P432': 1, 'P442': 1, 'P445': 8, 'P449': 8, 'P465': 4, 'P467': 2, 'P468': 7, 'P470': 2, 'P473': 2, 'P474': 5, 'P475': 7, 'P481': 19, 'P500': 2, 'P504': 1, 'P510': 2, 'P526': 4, 'P543': 2, 'P544': 6, 'P1': 34, 'P2': 12}


def population(spec):
    cur, fence = None, False
    all_segs, cand = [], []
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
            all_segs.append((i, cur, seg))
            if cur == "1.2" or ex.markers_in(seg):
                continue
            if any(p.search(seg) for _n, p in ex.AMB_MARKERS):
                continue
            if seg.strip().rstrip("。").endswith("する"):
                cand.append((i, cur, seg.strip()))
    return all_segs, cand


def recompute():
    spec = open(ex.SPEC, encoding="utf-8").read()
    assert hashlib.sha256(spec.encode()).hexdigest() == SPEC_SHA256
    all_segs, cand = population(spec)
    assert len(CLASSIFICATION) == 554
    counts = collections.Counter(CLASSIFICATION)
    duties = [(i, {"a": "肯定", "p": "禁止的", "c": "複合"}[c])
              for i, c in enumerate(CLASSIFICATION)
              if c in "apc"]
    _ch, _secs, clauses = ex.extract(spec)
    live = [(i, c) for i, c in enumerate(clauses)
            if not c["mention"] and not c["historical"]]
    must = [(i, c) for i, c in live if c["modality"] == "must"]
    mustnot = [(i, c) for i, c in live
               if c["modality"] == "mustNot"]
    pairs = []
    for idx, pol in duties:
        seg = cand[idx][2]
        prow = dict(surface_tokens=ex.surface_tokens(seg),
                    obj_tokens=ex.object_tokens(seg),
                    th_emit=ex.th_roles(seg)[0])
        if pol == "肯定":
            opps = mustnot
        elif pol == "禁止的":
            opps = must
        else:
            opps = must + mustnot
        for cidx, c in opps:
            if ex.shares_no_token(prow, c):
                pairs.append((3, idx, cidx))
            elif set(prow["th_emit"]) & set(c["th_emit"]):
                pairs.append((0, idx, cidx))
            elif prow["obj_tokens"] & c["obj_tokens"]:
                pairs.append((1, idx, cidx))
            else:
                pairs.append((2, idx, cidx))
    sharing = sorted((p for p in pairs if p[0] < 3),
                     key=lambda p: (p[0], p[1], p[2]))
    stats = {
        "all_segments": len(all_segs),
        "plain_population": len(cand),
        "duties": len(duties),
        "affirmative": counts["a"], "prohibitive": counts["p"],
        "composite": counts["c"], "definition": counts["d"],
        "explanation": counts["e"], "undecidable": counts["u"],
        "live_must": len(must), "live_mustNot": len(mustnot),
        "pairs": len(pairs), "sharing": len(sharing),
        "sharing_none": sum(1 for p in pairs if p[0] == 3),
        "thEmit": sum(1 for p in sharing if p[0] == 0),
        "obj": sum(1 for p in sharing if p[0] == 1),
        "surface": sum(1 for p in sharing if p[0] == 2),
    }
    return stats, sharing


def validate(pairs_data, sharing):
    sl = sharing[LO:HI + 1]
    assert len(pairs_data) == len(sl) == 500, len(pairs_data)
    seen = set()
    for rank, (row, want) in enumerate(zip(pairs_data, sl), LO):
        r, ch, idx, cidx, verdict, group = row
        assert r == rank, (row, rank)
        assert (ch, idx, cidx) == want, (row, want)
        assert verdict in ("C", "D", "held"), row
        assert group == f"P{idx}" and group in GROUPS, row
        assert GROUPS[group].strip(), row
        key = (idx, cidx)
        assert key not in seen, ("duplicate", row)
        seen.add(key)
    assert seen == {(idx, cidx) for _ch, idx, cidx in sl}
    verdicts = collections.Counter(p[4] for p in pairs_data)
    assert verdicts.get("C", 0) == EXPECTED["C"], verdicts
    assert verdicts.get("D", 0) == EXPECTED["D"], verdicts
    assert verdicts.get("held", 0) == EXPECTED["held"], verdicts
    chans = collections.Counter(p[1] for p in pairs_data)
    assert chans.get(0, 0) == EXPECTED["slice_thEmit"], chans
    assert chans.get(1, 0) == EXPECTED["slice_obj"], chans
    assert chans.get(2, 0) == EXPECTED["slice_surface"], chans
    assert len({p[2] for p in pairs_data}) == \
        EXPECTED["distinct_plain"]
    assert len({p[3] for p in pairs_data}) == \
        EXPECTED["distinct_clause"]
    gc = collections.Counter(p[5] for p in pairs_data)
    assert dict(gc) == EXPECTED_GROUP_COUNTS, gc
    assert set(gc) == set(GROUPS)
    return verdicts, chans, gc


def main():
    checks = 0
    stats, sharing = recompute()
    # 1: population, duties, pairing and layer counts
    for k, v in stats.items():
        assert v == EXPECTED[k], (k, v, EXPECTED[k])
    checks += 1
    # 2: slice identity and adjudication coverage
    verdicts, chans, gc = validate(PAIRS, sharing)
    checks += 1
    # 3: slice boundaries are the stated ranks of the sharing
    # order (neighbours outside the slice differ)
    assert sharing[LO - 1] != sharing[LO]
    assert sharing[HI] != sharing[HI + 1]
    assert PAIRS[0][:4] == (LO,) + sharing[LO]
    assert PAIRS[-1][:4] == (HI,) + sharing[HI]
    checks += 1
    # 4: negative controls -- dropped, duplicated, relabelled
    # verdict, wrong group and shifted clause must be rejected
    bads = [
        PAIRS[:-1],
        PAIRS[:-1] + [PAIRS[0]],
        [PAIRS[0][:4] + ("C", PAIRS[0][5])] + PAIRS[1:],
        [PAIRS[0][:4] + ("held", PAIRS[0][5])] + PAIRS[1:],
        [PAIRS[0][:5] + ("P999",)] + PAIRS[1:],
        [(PAIRS[0][0], PAIRS[0][1], PAIRS[0][2],
          PAIRS[0][3] + 1, PAIRS[0][4], PAIRS[0][5])]
        + PAIRS[1:],
    ]
    for bad in bads:
        try:
            validate(bad, sharing)
        except AssertionError:
            pass
        else:
            raise AssertionError("negative control accepted")
    checks += 1
    print(f"PASS {checks} checks: population 554, duties 380, "
          f"pairs 72275, sharing 12133 "
          f"(thEmit 90/obj 864/surface 11179), none 60142, "
          f"slice ranks 500-999 = 500 pairs "
          f"(obj {chans[1]}/surface {chans[2]}), "
          f"C{verdicts.get('C', 0)}/D{verdicts.get('D', 0)}/"
          f"held{verdicts.get('held', 0)}, "
          f"{len(gc)} rationale groups; absence of obligation "
          f"contradictions NOT proven")
    return 0


if __name__ == "__main__":
    sys.exit(main())
