#!/usr/bin/env python3
"""A01 GPOS permutation-equivalence verification (reference-model scope).

Follow-up to a01_a05_layout.py / reports/a01-a05-layout.md, which left as
FAIL: "GPOS Lookup permutation general equivalence is unproven; a compiler
may only choose orders under which lookups commute, and the condition is
not stated in the spec."  This script measures where the boundary is.

  (1) Non-commutativity.  The literal claim "swapping two PairPos (or
      SinglePos+PairPos) lookups acting on the same glyph pair changes
      HarfBuzz shaping" is tested first and FAILS: PairPos/SinglePos
      value records are constant additive deltas, so such lookups commute
      (measured, and the reason is structural).  Genuine counterexamples
      to unrestricted permutation are then demonstrated where they do
      exist: subtable order inside one lookup (first match wins), and
      lookup order when an attachment lookup (CursivePos / MarkToBasePos,
      whose delta depends on current positions) is involved.
  (2) Commuting conditions, measured over many strings and all
      permutations: PairPos chunks with disjoint pair sets (including
      ExtensionPos chunks, the spec 5.2.4 form, and chunks sharing a
      first glyph), Coverage-disjoint subtables, and pair-disjoint
      subtables whose Coverage overlaps.
  (3) loca short/long switching, post format 2.0 -> 3.0, and GPOS
      Script/Feature/LangSys record-order permutation (with the index
      remapping that makes it a layout change rather than a different
      table), plus a no-remap negative control.

Method: synthetic GPOS tables are hand-built raw bytes installed into
DejaVuSans (GSUB/kern removed); container rewrites reuse the raw sfnt
writer from a01_a05_layout.py.  Shaping is HarfBuzz via the audit venv
(uharfbuzz); if it is not importable this script re-execs itself with
that venv's python.  FreeType/OTS/Modify acceptance reuse
a01_a05_layout.py helpers.

Honest-FAIL policy: a check whose asserted claim is false is printed as
FAIL and makes the exit code nonzero.  Scope limitations are printed as
"FAIL (limitation)" lines.  No GA/freeze claim is made.
"""
from __future__ import annotations

import itertools
import os
import random
import struct
import sys
import tempfile
from pathlib import Path

try:
    import uharfbuzz as hb
except ImportError:  # re-exec under the audit venv (uharfbuzz lives there)
    _venv = (Path(__file__).resolve().parent.parent.parent.parent
             / "audit-rc64-pre6" / "repro" / "venv" / "bin" / "python")
    if _venv.exists() and not os.environ.get("A01_GPOS_REEXEC"):
        os.environ["A01_GPOS_REEXEC"] = "1"
        os.execv(str(_venv), [str(_venv), str(Path(__file__).resolve())]
                 + sys.argv[1:])
    raise

HERE = Path(__file__).resolve().parent
REV = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REV / "modify"))
import a01_a05_layout as L  # noqa: E402  (raw sfnt writer, FT/OTS helpers)
import modify_proto as mp  # noqa: E402

from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables.DefaultTable import DefaultTable  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []
LIMITATIONS: list[str] = []


def record(name: str, ok: bool, detail: str = "") -> None:
    RESULTS.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}: {name}"
          + (f" ({detail})" if detail else ""))


# --- raw GPOS builders -------------------------------------------------------

def u16(x: int) -> bytes:
    return struct.pack(">H", x & 0xFFFF)


def s16(x: int) -> bytes:
    return struct.pack(">h", x)


def coverage(glyphs) -> bytes:
    glyphs = sorted(glyphs)
    return u16(1) + u16(len(glyphs)) + b"".join(u16(g) for g in glyphs)


def vrec(fmt: int, vals: dict) -> bytes:
    """ValueRecord for format bits 1=xPlace 2=yPlace 4=xAdv 8=yAdv."""
    return b"".join(s16(vals.get(bit, 0)) for bit in (1, 2, 4, 8)
                    if fmt & bit)


def pairpos(pairs: dict) -> bytes:
    """PairPosFormat1. pairs: {(g1,g2): (fmt1,vals1,fmt2,vals2)}, one fmt."""
    fmt1 = next(iter(pairs.values()))[0]
    fmt2 = next(iter(pairs.values()))[2]
    sets: dict[int, list] = {}
    for (a, b), v in pairs.items():
        sets.setdefault(a, []).append((b, v))
    firsts = sorted(sets)
    hdr = 10 + 2 * len(firsts)
    cov = coverage(firsts)
    psets = []
    for a in firsts:
        items = sorted(sets[a])
        psets.append(u16(len(items)) + b"".join(
            u16(b) + vrec(fmt1, v[1]) + vrec(fmt2, v[3]) for b, v in items))
    offs, cur = [], hdr + len(cov)
    for p in psets:
        offs.append(cur)
        cur += len(p)
    return (u16(1) + u16(hdr) + u16(fmt1) + u16(fmt2) + u16(len(firsts))
            + b"".join(u16(o) for o in offs) + cov + b"".join(psets))


def pairpos_adv(pairs: dict) -> bytes:
    """PairPosFormat1, ValueFormat1=X_ADVANCE only (spec 5.2.4 form)."""
    return pairpos({k: (0x0004, {4: v}, 0, {}) for k, v in pairs.items()})


def singlepos(glyphs, fmt: int, vals: dict) -> bytes:
    """SinglePosFormat1 (same value for every covered glyph)."""
    vr = vrec(fmt, vals)
    return u16(1) + u16(6 + len(vr)) + u16(fmt) + vr + coverage(glyphs)


def anchor(x: int, y: int) -> bytes:
    return u16(1) + s16(x) + s16(y)


def markbase(marks, bases) -> bytes:
    """MarkToBasePosFormat1. marks=[(gid,class,x,y)],
    bases=[(gid,[(x,y) per class])]."""
    nclass = max([c for _, c, _, _ in marks]
                 + [len(a) - 1 for _, a in bases]) + 1
    mcov = coverage([g for g, _, _, _ in marks])
    bcov = coverage([g for g, _ in bases])
    mcov_off = 12
    bcov_off = mcov_off + len(mcov)
    marks = sorted(marks)
    ma = bytearray(u16(len(marks)))
    anch = b""
    for g, c, x, y in marks:
        ma += u16(c) + u16(2 + 4 * len(marks) + len(anch))
        anch += anchor(x, y)
    ma = bytes(ma) + anch
    bases = sorted(bases)
    ba = bytearray(u16(len(bases)))
    anch = b""
    for _g, anchors in bases:
        for x, y in anchors:
            ba += u16(2 + 2 * nclass * len(bases) + len(anch))
            anch += anchor(x, y)
    ba = bytes(ba) + anch
    ma_off = bcov_off + len(bcov)
    ba_off = ma_off + len(ma)
    return (u16(1) + u16(mcov_off) + u16(bcov_off) + u16(nclass)
            + u16(ma_off) + u16(ba_off) + mcov + bcov + ma + ba)


def cursive(entries) -> bytes:
    """CursivePosFormat1. entries=[(gid, entry(x,y)|None, exit(x,y)|None)]."""
    entries = sorted(entries)
    cov = coverage([g for g, _, _ in entries])
    hdr = 6 + 4 * len(entries)
    anch, recs = b"", b""
    for _g, en, ex in entries:
        eo = xo = 0
        if en:
            eo = hdr + len(cov) + len(anch)
            anch += anchor(*en)
        if ex:
            xo = hdr + len(cov) + len(anch)
            anch += anchor(*ex)
        recs += u16(eo) + u16(xo)
    return u16(1) + u16(hdr) + u16(len(entries)) + recs + cov + anch


def extension_pairpos(pairs: dict) -> bytes:
    """ExtensionPosFormat1 (type 9, ext type 2) wrapping a PairPos payload
    placed immediately after the 8-byte extension header."""
    return u16(1) + u16(2) + struct.pack(">I", 8) + pairpos_adv(pairs)


def build_gpos(lookups, features=None) -> bytes:
    """GPOS 1.0, single DFLT script. lookups=[(type,flag,[subtable bytes])];
    features=[(tag,[lookup indices])], default: one kern feature with all
    lookups (so lookup order is the only variable)."""
    if features is None:
        features = [(b"kern", list(range(len(lookups))))]
    langsys = (u16(0) + u16(0xFFFF) + u16(len(features))
               + b"".join(u16(i) for i in range(len(features))))
    script = u16(4) + u16(0) + langsys
    scriptlist = u16(1) + b"DFLT" + u16(8) + script
    feat_bytes = [u16(0) + u16(len(idxs)) + b"".join(u16(i) for i in idxs)
                  for _tag, idxs in features]
    foffs, cur = [], 2 + 6 * len(features)
    for fb in feat_bytes:
        foffs.append(cur)
        cur += len(fb)
    featurelist = (u16(len(features))
                   + b"".join(features[i][0] + u16(foffs[i])
                              for i in range(len(features)))
                   + b"".join(feat_bytes))
    lk_bytes = []
    for typ, flag, subs in lookups:
        offs, cur = [], 6 + 2 * len(subs)
        for s in subs:
            offs.append(cur)
            cur += len(s)
        lk_bytes.append(u16(typ) + u16(flag) + u16(len(subs))
                        + b"".join(u16(o) for o in offs) + b"".join(subs))
    loffs, cur = [], 2 + 2 * len(lookups)
    for lb in lk_bytes:
        loffs.append(cur)
        cur += len(lb)
    lookuplist = (u16(len(lookups)) + b"".join(u16(o) for o in loffs)
                  + b"".join(lk_bytes))
    so = 10
    fo = so + len(scriptlist)
    lo = fo + len(featurelist)
    return (u16(1) + u16(0) + u16(so) + u16(fo) + u16(lo)
            + scriptlist + featurelist + lookuplist)


# --- font plumbing -----------------------------------------------------------

BASE = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
FEATURES = {"kern": True, "mark": True, "mkmk": True, "curs": True}


def synthetic_font(gpos_bytes: bytes, td: Path, name: str) -> Path:
    """DejaVuSans with GSUB/kern removed and GPOS replaced by raw bytes."""
    f = TTFont(str(BASE))
    for tag in ("GSUB", "kern"):
        if tag in f:
            del f[tag]
    t = DefaultTable("GPOS")
    t.data = gpos_bytes
    f["GPOS"] = t
    p = td / f"{name}.ttf"
    f.save(str(p))
    return p


def shape(data: bytes, texts, features=None) -> list:
    font = hb.Font(hb.Face(data))
    out = []
    for text in texts:
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(font, buf, features)
        out.append([(i.codepoint, p.x_advance, p.x_offset,
                     p.y_advance, p.y_offset)
                    for i, p in zip(buf.glyph_infos, buf.glyph_positions)])
    return out


def shape_path(path: Path, texts, features=FEATURES) -> list:
    return shape(path.read_bytes(), texts, features)


def shape_lang(data: bytes, text: str, lang: str) -> list:
    font = hb.Font(hb.Face(data))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    buf.language = lang
    hb.shape(font, buf)
    return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset)
            for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


def rand_texts(rng: random.Random, alphabet: str, n: int,
               lo: int = 2, hi: int = 14) -> list:
    return ["".join(rng.choice(alphabet)
                    for _ in range(rng.randint(lo, hi)))
            for _ in range(n)]


# --- GPOS Script/Feature/LangSys record permutation (raw) --------------------

def _gpos_offsets(gpos: bytes):
    _maj, _min, script_off, feature_off, lookup_off = struct.unpack(
        ">HHHHH", gpos[:10])
    return script_off, feature_off, lookup_off


def _langsys_positions(gpos: bytes) -> list:
    """Absolute offsets of every LangSys table in the GPOS."""
    script_off, _f, _l = _gpos_offsets(gpos)
    out = []
    n = struct.unpack(">H", gpos[script_off:script_off + 2])[0]
    for i in range(n):
        rec = script_off + 2 + 6 * i
        rel = struct.unpack(">H", gpos[rec + 4:rec + 6])[0]
        script = script_off + rel
        dflt = struct.unpack(">H", gpos[script:script + 2])[0]
        if dflt:
            out.append(script + dflt)
        n_ls = struct.unpack(">H", gpos[script + 2:script + 4])[0]
        for j in range(n_ls):
            r = script + 4 + 6 * j
            out.append(script + struct.unpack(">H", gpos[r + 4:r + 6])[0])
    return out


def gpos_script_record_permute(gpos: bytes, perm) -> bytes:
    out = bytearray(gpos)
    script_off, _f, _l = _gpos_offsets(gpos)
    n = struct.unpack(">H", gpos[script_off:script_off + 2])[0]
    assert len(perm) == n
    records = [bytes(gpos[script_off + 2 + 6 * i:script_off + 8 + 6 * i])
               for i in range(n)]
    for j, old in enumerate(perm):
        out[script_off + 2 + 6 * j:script_off + 8 + 6 * j] = records[old]
    return bytes(out)


def gpos_feature_record_permute(gpos: bytes, perm, remap: bool) -> bytes:
    out = bytearray(gpos)
    _s, feature_off, _l = _gpos_offsets(gpos)
    n = struct.unpack(">H", gpos[feature_off:feature_off + 2])[0]
    assert len(perm) == n
    records = [bytes(gpos[feature_off + 2 + 6 * i:feature_off + 8 + 6 * i])
               for i in range(n)]
    for j, old in enumerate(perm):
        out[feature_off + 2 + 6 * j:feature_off + 8 + 6 * j] = records[old]
    if remap:
        inv = {old: new for new, old in enumerate(perm)}
        for ls in _langsys_positions(gpos):
            req = struct.unpack(">H", gpos[ls + 2:ls + 4])[0]
            if req != 0xFFFF:
                struct.pack_into(">H", out, ls + 2, inv[req])
            cnt = struct.unpack(">H", gpos[ls + 4:ls + 6])[0]
            for k in range(cnt):
                pos = ls + 6 + 2 * k
                old_idx = struct.unpack(">H", gpos[pos:pos + 2])[0]
                struct.pack_into(">H", out, pos, inv[old_idx])
    return bytes(out)


def gpos_langsys_record_reverse(gpos: bytes) -> bytes:
    """Reverse LangSysRecord order inside every Script table."""
    out = bytearray(gpos)
    script_off, _f, _l = _gpos_offsets(gpos)
    n = struct.unpack(">H", gpos[script_off:script_off + 2])[0]
    for i in range(n):
        rel = struct.unpack(
            ">H", gpos[script_off + 6 + 6 * i:script_off + 8 + 6 * i])[0]
        script = script_off + rel
        n_ls = struct.unpack(">H", gpos[script + 2:script + 4])[0]
        records = [bytes(gpos[script + 4 + 6 * j:script + 10 + 6 * j])
                   for j in range(n_ls)]
        for j, rec in enumerate(reversed(records)):
            out[script + 4 + 6 * j:script + 10 + 6 * j] = rec
    return bytes(out)


def gpos_langsys_feature_index_reverse(gpos: bytes) -> bytes:
    """Reverse the featureIndices array inside every LangSys."""
    out = bytearray(gpos)
    for ls in _langsys_positions(gpos):
        cnt = struct.unpack(">H", gpos[ls + 4:ls + 6])[0]
        idx = [struct.unpack(">H", gpos[ls + 6 + 2 * k:ls + 8 + 2 * k])[0]
               for k in range(cnt)]
        for k, v in enumerate(reversed(idx)):
            struct.pack_into(">H", out, ls + 6 + 2 * k, v)
    return bytes(out)


def feature_resolution(font_bytes: bytes, td: Path, name: str):
    """{(script,langsys): tuple of (featureTag, tuple(lookupTypes))} plus
    the feature tag -> lookup-index multiset, via fontTools parsing."""
    p = td / f"{name}.ttf"
    p.write_bytes(font_bytes)
    g = TTFont(str(p))["GPOS"].table
    feats = [(r.FeatureTag, tuple(r.Feature.LookupListIndex))
             for r in g.FeatureList.FeatureRecord]
    res = {}
    for sr in g.ScriptList.ScriptRecord:
        script = sr.Script
        langsys = [("dflt", script.DefaultLangSys)] + [
            (lr.LangSysTag, lr.LangSys) for lr in script.LangSysRecord]
        for tag, ls in langsys:
            if ls is None:
                continue
            res[(sr.ScriptTag, tag)] = tuple(
                sorted(feats[i] for i in ls.FeatureIndex))
    return res, sorted(feats)


# --- main --------------------------------------------------------------------

def main() -> int:
    if not BASE.exists():
        record("base font", False, "DejaVuSans.ttf missing (FAIL)")
        return 1
    rng = random.Random(20261218)
    base_font = TTFont(str(BASE))
    gid = {name: base_font.getGlyphID(name) for name in
           ["A", "B", "V", "X", "acutecomb"]}
    hmtx = base_font["hmtx"]
    adv = {name: hmtx[name][0] for name in ("A", "B", "V", "X")}
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    letter_gid = {c: base_font.getGlyphID(c) for c in letters}

    with tempfile.TemporaryDirectory() as td_s:
        td = Path(td_s)

        def swapped(name, lookups, texts):
            """Shape with lookups in given order and swapped; both lookups
            sit in the same kern feature, feature index list [0,1] in both
            fonts, so lookup position is the only difference."""
            outs = []
            for order in [(0, 1), (1, 0)]:
                p = synthetic_font(
                    build_gpos([lookups[i] for i in order]), td,
                    f"{name}_{order[0]}{order[1]}")
                outs.append(shape_path(p, texts))
            return outs

        # ===== (1) non-commutativity =====================================
        # 1a. Literal claim: two PairPos on the same pair, order swap.
        pp1 = (2, 0, [pairpos_adv({(gid["A"], gid["V"]): -100})])
        pp2 = (2, 0, [pairpos_adv({(gid["A"], gid["V"]): -50})])
        o = swapped("pairpair", [pp1, pp2], ["AV", "AVA", "VAV"])
        expected = adv["A"] - 150
        record("(1) literal claim: PairPos+PairPos same-pair lookup swap "
               "changes shaping",
               o[0] != o[1],
               f"both orders A x_advance={o[0][0][0][1]} "
               f"(base {adv['A']} -100 -50 = {expected}); "
               "additive deltas commute, claim is FALSE as stated")
        record("(1) PairPos+PairPos same pair: shaping invariant and equal "
               "to the sum of both deltas",
               o[0] == o[1] and o[0][0][0][1] == expected,
               f"orders identical on AV/AVA/VAV, A adv {o[0][0][0][1]}")

        # 1b. Literal alternative: SinglePos + PairPos.
        sp = (1, 0, [singlepos([gid["A"]], 0x0005, {1: 200, 4: 200})])
        o = swapped("singlepair", [sp, pp1], ["AV", "AVA"])
        record("(1) literal claim: SinglePos+PairPos lookup swap changes "
               "shaping",
               o[0] != o[1],
               f"both orders {o[0][0]}; placement+advance deltas are "
               "constant and additive, claim is FALSE as stated")

        # 1c. Same values, many random PairPos/SinglePos pairs: always
        # commute (empirical backing for the additive argument).
        bad = 0
        for trial in range(40):
            a, b = rng.choice(letters), rng.choice(letters)
            v1, v2 = rng.randint(-900, 900), rng.randint(-900, 900)
            lk1 = (2, 0, [pairpos({(letter_gid[a], letter_gid[b]):
                                    (0x0005, {1: v1, 4: v2},
                                     0x0002, {2: v1 // 3})})])
            lk2 = (1, 0, [singlepos([letter_gid[a]], 0x0005,
                                    {1: v2, 4: v1})])
            texts = [a + b, b + a + b, a + a + b]
            oo = swapped(f"add{trial}", [lk1, lk2], texts)
            bad += oo[0] != oo[1]
        record("(1) 40 random SinglePos/PairPos lookup pairs all commute",
               bad == 0, f"mismatches={bad}/40")

        # 1d. Genuine counterexample A: subtable order inside one lookup.
        # First matching subtable wins at each position; the other never
        # applies there.  -100-first vs -50-first.
        outs = []
        for order in [(0, 1), (1, 0)]:
            subs = [pairpos_adv({(gid["A"], gid["V"]): -100}),
                    pairpos_adv({(gid["A"], gid["V"]): -50})]
            p = synthetic_font(
                build_gpos([(2, 0, [subs[i] for i in order])]), td,
                f"subpair_{order[0]}{order[1]}")
            outs.append(shape_path(p, ["AV"]))
        record("(1) counterexample: PairPos subtable order in one lookup "
               "(same pair, -100 vs -50) changes shaping",
               outs[0] != outs[1]
               and outs[0][0][0][1] == adv["A"] - 100
               and outs[1][0][0][1] == adv["A"] - 50,
               f"A adv {outs[0][0][0][1]} vs {outs[1][0][0][1]} "
               f"(base {adv['A']}); first match wins, no summation")

        # 1e. Genuine counterexample B: lookup order with CursivePos.
        # Cursive attachment rewrites the first glyph's advance from its
        # exit anchor, erasing a PairPos delta applied before it.
        curs = (3, 1, [cursive([(gid["A"], None, (1400, 0)),
                                (gid["B"], (0, 0), None)])])
        pp_ab = (2, 0, [pairpos_adv({(gid["A"], gid["B"]): -300})])
        o = swapped("curspair", [pp_ab, curs], ["AB"])
        record("(1) counterexample: PairPos+CursivePos lookup swap "
               "changes shaping",
               o[0] != o[1],
               f"PairPos-then-Cursive A adv={o[0][0][0][1]}, "
               f"Cursive-then-PairPos A adv={o[1][0][0][1]} "
               f"(base {adv['A']})")

        # 1f. Genuine counterexample C: lookup order with MarkToBasePos.
        # MarkToBase sets the mark offset absolutely from anchors, erasing
        # a SinglePos placement delta on the mark applied before it.
        # (X + combining acute has no precomposed form, so normalization
        # does not compose it away.)
        mb = (4, 0, [markbase([(gid["acutecomb"], 0, 0, 0)],
                              [(gid["X"], [(700, 1400)])])])
        sp_mark = (1, 0, [singlepos([gid["acutecomb"]], 0x0001, {1: 500})])
        o = swapped("marksingle", [sp_mark, mb], ["X\u0301"])
        record("(1) counterexample: SinglePos(mark)+MarkToBasePos lookup "
               "swap changes shaping",
               o[0] != o[1],
               f"SinglePos-then-Mark mark x_offset={o[0][0][1][2]}, "
               f"Mark-then-SinglePos mark x_offset={o[1][0][1][2]}")

        # 1g. Boundary of 1d: SinglePos subtables with overlapping
        # Coverage also first-match-wins.
        outs = []
        for order in [(0, 1), (1, 0)]:
            subs = [singlepos([gid["A"]], 0x0004, {4: 111}),
                    singlepos([gid["A"]], 0x0004, {4: 222})]
            p = synthetic_font(
                build_gpos([(1, 0, [subs[i] for i in order])]), td,
                f"subsingle_{order[0]}{order[1]}")
            outs.append(shape_path(p, ["A"]))
        record("(1) counterexample: SinglePos subtable order (overlapping "
               "Coverage) changes shaping",
               outs[0] != outs[1]
               and outs[0][0][0][1] == adv["A"] + 111
               and outs[1][0][0][1] == adv["A"] + 222,
               f"A adv {outs[0][0][0][1]} vs {outs[1][0][0][1]}")

        # ===== (2) commuting conditions ==================================
        # 2a. Disjoint pair sets across 4 PairPos chunks; first glyphs are
        # deliberately shared across chunks (same GID1 in several chunks,
        # as spec 5.2.4 chunk splitting produces).  All 24 permutations.
        all_pairs = [(a, b) for a in letters[:20] for b in letters[:20]
                     if a != b]
        rng.shuffle(all_pairs)
        chosen = all_pairs[:240]
        chunks = [dict() for _ in range(4)]
        pair_value = {}
        for i, (a, b) in enumerate(chosen):
            v = rng.randint(-400, 200)
            chunks[i % 4][(letter_gid[a], letter_gid[b])] = v
            pair_value[(a, b)] = v
        shared_first = len({a for a, _ in chosen}) < len(chosen) // 4
        texts = ([a + b for a, b in chosen]
                 + rand_texts(rng, letters[:20], 400))
        reference = None
        perm_bad = 0
        for perm in itertools.permutations(range(4)):
            lookups = [(2, 0, [pairpos_adv(chunks[i])]) for i in perm]
            p = synthetic_font(build_gpos(lookups), td,
                               "chunks_" + "".join(map(str, perm)))
            out = shape_path(p, texts)
            if reference is None:
                reference = out
            perm_bad += out != reference
        # Independent expectation for the 2-char texts: base + pair value.
        exp_bad = 0
        for (a, b), shaped in zip(chosen, reference):
            want = hmtx[a][0] + pair_value[(a, b)]
            if shaped[0][1] != want:
                exp_bad += 1
        record("(2) disjoint-pair PairPos chunks: all 24 lookup "
               "permutations shape identically",
               perm_bad == 0 and exp_bad == 0,
               f"4 chunks x 60 pairs, {len(texts)} texts "
               f"(240 pairs + 400 random), perm mismatches={perm_bad}, "
               f"expected-sum mismatches={exp_bad}, "
               f"first glyphs shared across chunks={shared_first}")

        # 2b. Same, but chunks in the spec 5.2.4 ExtensionPos form.
        reference = None
        perm_bad = 0
        for perm in itertools.permutations(range(4)):
            lookups = [(9, 0, [extension_pairpos(chunks[i])]) for i in perm]
            p = synthetic_font(build_gpos(lookups), td,
                               "extchunks_" + "".join(map(str, perm)))
            out = shape_path(p, texts)
            if reference is None:
                reference = out
            perm_bad += out != reference
        record("(2) disjoint-pair ExtensionPos chunks (spec 5.2.4 form): "
               "all 24 lookup permutations shape identically",
               perm_bad == 0,
               f"{len(texts)} texts, perm mismatches={perm_bad}")

        # 2c. Single lookup vs split into disjoint chunks, overlapping
        # text pairs (AVA): chunking itself must not change shaping.
        pp_all = pairpos_adv({(gid["A"], gid["V"]): -100,
                              (gid["V"], gid["A"]): -70})
        p1 = synthetic_font(build_gpos([(2, 0, [pp_all])]), td, "one_lk")
        p2 = synthetic_font(build_gpos([
            (2, 0, [pairpos_adv({(gid["A"], gid["V"]): -100})]),
            (2, 0, [pairpos_adv({(gid["V"], gid["A"]): -70})])]),
            td, "two_lk")
        t3 = ["AVA", "VAV", "AVAVA"]
        record("(2) one PairPos lookup vs disjoint-chunk lookups on "
               "overlapping pairs (AVA) shape identically",
               shape_path(p1, t3) == shape_path(p2, t3),
               f"{shape_path(p1, t3)[0]}")

        # 2d. Coverage-disjoint subtables inside one PairPos lookup:
        # all 6 permutations of 3 subtables.
        sub_pairs = [dict(), dict(), dict()]
        for i, (a, b) in enumerate(chosen[:90]):
            sub_pairs[i % 3][(letter_gid[a], letter_gid[b])] = \
                pair_value[(a, b)]
        # Force Coverage disjointness: partition by first glyph instead.
        firsts = sorted({a for a, _ in chosen[:90]})
        sub_pairs = [dict(), dict(), dict()]
        for a, b in chosen[:90]:
            sub_pairs[firsts.index(a) % 3][
                (letter_gid[a], letter_gid[b])] = pair_value[(a, b)]
        covs = [{g1 for g1, _ in sp} for sp in sub_pairs]
        cov_disjoint = all(not (covs[i] & covs[j])
                           for i in range(3) for j in range(i + 1, 3))
        texts2 = rand_texts(rng, letters[:20], 400)
        reference, perm_bad = None, 0
        for perm in itertools.permutations(range(3)):
            subs = [pairpos_adv(sub_pairs[i]) for i in perm]
            p = synthetic_font(build_gpos([(2, 0, subs)]), td,
                               "covdisj_" + "".join(map(str, perm)))
            out = shape_path(p, texts2)
            if reference is None:
                reference = out
            perm_bad += out != reference
        record("(2) Coverage-disjoint PairPos subtables: all 6 subtable "
               "permutations shape identically",
               cov_disjoint and perm_bad == 0,
               f"coverage disjoint={cov_disjoint}, 400 texts, "
               f"perm mismatches={perm_bad}")

        # 2e. Coverage overlaps but pair sets are disjoint: first-match
        # falls through when the pair is absent, so permutations commute.
        sub_a = {(gid["A"], gid["V"]): -100, (gid["A"], gid["B"]): -30}
        sub_b = {(gid["A"], gid["X"]): -60, (gid["V"], gid["A"]): -70}
        outs = []
        for order in [(0, 1), (1, 0)]:
            subs = [pairpos_adv(sub_a), pairpos_adv(sub_b)]
            p = synthetic_font(
                build_gpos([(2, 0, [subs[i] for i in order])]), td,
                f"pairdisj_{order[0]}{order[1]}")
            outs.append(shape_path(p, ["AV", "AB", "AX", "VA", "AVAXAB"]))
        record("(2) pair-disjoint PairPos subtables with overlapping "
               "Coverage commute (fall-through)",
               outs[0] == outs[1], f"{outs[0]}")

        # 2f. Coverage-disjoint SinglePos subtables commute.
        outs = []
        for order in [(0, 1), (1, 0)]:
            subs = [singlepos([gid["A"], gid["B"]], 0x0004, {4: 111}),
                    singlepos([gid["V"], gid["X"]], 0x0004, {4: 222})]
            p = synthetic_font(
                build_gpos([(1, 0, [subs[i] for i in order])]), td,
                f"singledisj_{order[0]}{order[1]}")
            outs.append(shape_path(p, ["ABVX", "XVBA"]))
        record("(2) Coverage-disjoint SinglePos subtables commute",
               outs[0] == outs[1], f"{outs[0][0]}")

        # 2g. Real-font sample bound: DejaVu GPOS lookup permutation
        # (mark/mkmk/kern) is invariant on these samples.  This does NOT
        # prove general equivalence (see counterexamples above).
        base_data = BASE.read_bytes()
        sfnt, order, tables = L.parse_sfnt(base_data)
        texts3 = (["AV kerning 123", "fi office", "e\u0301a\u0308",
                   "X\u0301Q\u0301\u0302", "\u05d0\u05b0\u05d1",
                   "\u0627\u0644\u0633\u0644\u0627\u0645",
                   "\u0e01\u0e34\u0e02", "\u3042\u3099\u304b\u3099",
                   "\u0391\u0301\u03b1\u0301", "AVAVA To Yo LT"]
                  + rand_texts(rng, letters + "\u0301\u0302\u0327 ", 300))
        base_shaped = shape(base_data, texts3)
        n_lookups = len(base_font["GPOS"].table.LookupList.Lookup)
        diffs = {}
        for name, perm in [("reverse", list(reversed(range(n_lookups)))),
                           ("rotate1", [(i + 1) % n_lookups
                                        for i in range(n_lookups)])]:
            t = dict(tables)
            t["GPOS"] = L.gpos_lookup_permute(tables["GPOS"], perm)
            var = L.build_sfnt(sfnt, order, t)
            diffs[name] = sum(1 for a, b in
                              zip(base_shaped, shape(var, texts3))
                              if a != b)
        record("(2) DejaVu GPOS lookup reverse/rotate: shaping invariant "
               "on samples (sample-bound, not a general proof)",
               all(v == 0 for v in diffs.values()),
               f"{len(texts3)} texts, diffs={diffs}")

        # ===== (3a) loca short/long ======================================
        from fontTools import subset as ft_subset
        sub_font = TTFont(str(BASE))
        opts = ft_subset.Options()
        subsetter = ft_subset.Subsetter(options=opts)
        subsetter.populate(
            text=letters + "0123456789 AVTofi")
        subsetter.subset(sub_font)
        sub_path = td / "subset.ttf"
        sub_font.save(str(sub_path))
        sub_data = sub_path.read_bytes()
        s_sfnt, s_order, s_tables = L.parse_sfnt(sub_data)
        head_fmt = struct.unpack(">h", s_tables["head"][50:52])[0]
        if head_fmt == 0:
            offsets = [struct.unpack(">H", s_tables["loca"][2 * i:2 * i + 2]
                                     )[0] * 2
                       for i in range(len(s_tables["loca"]) // 2)]
        else:
            offsets = [struct.unpack(">I", s_tables["loca"][4 * i:4 * i + 4]
                                     )[0]
                       for i in range(len(s_tables["loca"]) // 4)]
        # Build both forms raw from the same glyf bytes/offsets.
        loca_variants = {}
        for label, fmt in [("short", 0), ("long", 1)]:
            t = dict(s_tables)
            if fmt == 0:
                t["loca"] = b"".join(u16(o // 2) for o in offsets)
            else:
                t["loca"] = b"".join(struct.pack(">I", o) for o in offsets)
            head = bytearray(t["head"])
            struct.pack_into(">h", head, 50, fmt)
            t["head"] = bytes(head)
            loca_variants[label] = L.build_sfnt(s_sfnt, s_order, t)
        texts4 = rand_texts(rng, letters + "0123456789 ", 200)
        shaped_short = shape(loca_variants["short"], texts4)
        shaped_long = shape(loca_variants["long"], texts4)

        def outline_digest(data: bytes, name: str):
            p = td / name
            p.write_bytes(data)
            f = TTFont(str(p))
            dig = []
            for gname in f.getGlyphOrder():
                glyph = f["glyf"][gname]
                if glyph.isComposite():
                    dig.append((gname, "composite",
                                tuple((c.glyphName, c.x, c.y)
                                      for c in glyph.components)))
                elif glyph.numberOfContours:
                    coords, ends, flags = glyph.getCoordinates(f["glyf"])
                    dig.append((gname, tuple(coords), tuple(ends),
                                tuple(flags)))
                else:
                    dig.append((gname, "empty"))
            return (f.getGlyphOrder(), sorted(f.getBestCmap().items()),
                    [(f["hmtx"][g][0], f["hmtx"][g][1])
                     for g in f.getGlyphOrder()], dig)

        loca_ok = (
            head_fmt in (0, 1)
            and all(o % 2 == 0 for o in offsets)
            and offsets == sorted(offsets)
            and loca_variants["short"] != loca_variants["long"]
            and shaped_short == shaped_long
            and outline_digest(loca_variants["short"], "loca_s.ttf")
            == outline_digest(loca_variants["long"], "loca_l.ttf"))
        ft_ots = {}
        for label, data in loca_variants.items():
            p = td / f"loca_{label}.ttf"
            p.write_bytes(data)
            ft_ots[label] = (L.freetype_load(p), L.ots_accept(p),
                             mp.open_input(p)["maxp"].numGlyphs)
        record("(3) loca short<->long: outlines/cmap/hmtx/shaping/"
               "FreeType/OTS/Modify acceptance invariant",
               loca_ok and ft_ots["short"] == ft_ots["long"]
               and ft_ots["short"][0] and ft_ots["short"][1],
               f"subset {len(offsets) - 1} glyphs, glyf "
               f"{len(s_tables['glyf'])}B, max offset {max(offsets)}, "
               f"FT/OTS/numGlyphs={ft_ots}")
        # Boundary: full DejaVu glyf exceeds the short-form range, so
        # short is not a permitted variant there (not an equivalence).
        record("(3) loca short boundary: full DejaVu glyf exceeds short "
               "range (offset/2 must fit uint16)",
               len(tables["glyf"]) > 2 * 0xFFFF,
               f"glyf {len(tables['glyf'])}B > {2 * 0xFFFF}B; "
               "long->short is not a layout freedom for this font")

        # ===== (3b) post format ==========================================
        post2 = tables["post"]
        assert struct.unpack(">I", post2[:4])[0] == 0x00020000
        post3 = struct.pack(">I", 0x00030000) + post2[4:32]
        t = dict(tables)
        t["post"] = post3
        post3_data = L.build_sfnt(sfnt, order, t)
        p_post3 = td / "post3.ttf"
        p_post3.write_bytes(post3_data)
        f_post3 = TTFont(str(p_post3))
        render_ok = (shape(post3_data, texts3) == base_shaped
                     and f_post3["maxp"].numGlyphs
                     == base_font["maxp"].numGlyphs
                     and L.freetype_load(p_post3)
                     and bool(L.ots_accept(p_post3)))
        record("(3) post 2.0->3.0: shaping/FreeType/OTS invariant",
               render_ok,
               f"post {len(post2)}B->{len(post3)}B, {len(texts3)} texts, "
               f"ots={L.ots_accept(p_post3)}")
        # Name semantics are NOT preserved: glyph names disappear.
        # fontTools reconstructs AGL names from cmap for post 3.0, so
        # 'A' still resolves, but 384 of 6253 names differ and
        # non-AGL / non-cmap names (e.g. '.null') stop resolving.
        order2 = base_font.getGlyphOrder()
        order3 = f_post3.getGlyphOrder()
        name_diffs = sum(1 for a, b in zip(order2, order3) if a != b)
        name_outcome = {}
        for label, path in [("post2", BASE), ("post3", p_post3)]:
            f = mp.open_input(path)
            for nm in ("A", ".null"):
                try:
                    name_outcome[(label, nm)] = mp.resolve_glyph(f, name=nm)
                except mp.ModifyError as e:
                    name_outcome[(label, nm)] = e.code
            name_outcome[(label, "unicode")] = mp.resolve_glyph(
                f, unicode_cp=0x41)
        record("(3) post 2.0->3.0: full semantic equivalence including "
               "glyph-name resolution",
               name_diffs == 0,
               f"glyph-order names differ {name_diffs}/{len(order2)}; "
               f"resolve 'A' post2={name_outcome[('post2', 'A')]} "
               f"post3={name_outcome[('post3', 'A')]} (AGL reconstruction "
               f"from cmap), resolve '.null' "
               f"post2={name_outcome[('post2', '.null')]} "
               f"post3={name_outcome[('post3', '.null')]}; unicode "
               f"resolve both {name_outcome[('post2', 'unicode')]}/"
               f"{name_outcome[('post3', 'unicode')]}; names are "
               "semantics under Modify Profile, so post format is NOT "
               "a free layout choice in general")

        # ===== (3c) GPOS Script/Feature/LangSys record order =============
        gpos = tables["GPOS"]
        n_scripts = struct.unpack(
            ">H", gpos[_gpos_offsets(gpos)[0]:
                       _gpos_offsets(gpos)[0] + 2])[0]
        n_features = struct.unpack(
            ">H", gpos[_gpos_offsets(gpos)[1]:
                       _gpos_offsets(gpos)[1] + 2])[0]
        base_res, base_feats = feature_resolution(base_data, td, "res_base")
        gpos_table = base_font["GPOS"].table
        script_tags = [r.ScriptTag
                       for r in gpos_table.ScriptList.ScriptRecord]
        feature_tags = [r.FeatureTag
                        for r in gpos_table.FeatureList.FeatureRecord]
        langsys_sorted = all(
            [lr.LangSysTag for lr in r.Script.LangSysRecord]
            == sorted(lr.LangSysTag for lr in r.Script.LangSysRecord)
            for r in gpos_table.ScriptList.ScriptRecord)
        record("(3) GPOS record lists in DejaVu are tag-sorted "
               "(Script/Feature/LangSys)",
               script_tags == sorted(script_tags)
               and feature_tags == sorted(feature_tags)
               and langsys_sorted,
               f"scripts={script_tags} features={feature_tags}")

        def variant_outcome(gpos_var, label):
            t = dict(tables)
            t["GPOS"] = gpos_var
            var = L.build_sfnt(sfnt, order, t)
            p = td / f"var_{label}.ttf"
            p.write_bytes(var)
            res, feats = feature_resolution(var, td, f"res_{label}")
            shaped = shape(var, texts3)
            return {
                "bytes_differ": var != base_data,
                "shape_diffs": sum(1 for a, b in zip(base_shaped, shaped)
                                   if a != b),
                "res_eq": res == base_res,
                "feats_eq": sorted(feats) == sorted(base_feats),
                "ft": L.freetype_load(p),
                "ots": L.ots_accept(p),
            }

        # Feature-record permutation (with LangSys remap) and
        # featureIndices order inside LangSys.  Note: reversing feature
        # records breaks the tag-sorted order the OpenType spec asks
        # for (OTS 9.2.0 layout.cc only warns for Script/Feature lists,
        # hard-fails for LangSys records); HarfBuzz scans features
        # linearly (duplicate tags exist), so it is measured invariant
        # here but is not claimed as a conformant layout freedom.  The
        # sortedness-preserving permutation is reordering records that
        # share a tag, tested separately below.
        for name, label, gpos_var in [
            ("feature records reversed + LangSys remap", "feat",
             gpos_feature_record_permute(
                 gpos, list(reversed(range(n_features))), remap=True)),
            ("LangSys featureIndices reversed", "featidx",
             gpos_langsys_feature_index_reverse(gpos)),
            ("feature records + featureIndices combined", "both",
             gpos_langsys_feature_index_reverse(
                 gpos_feature_record_permute(
                     gpos, list(reversed(range(n_features))), remap=True))),
        ]:
            oc = variant_outcome(gpos_var, label)
            record(f"(3) GPOS {name}: resolution/shaping/FT/OTS invariant",
                   oc["bytes_differ"] and oc["shape_diffs"] == 0
                   and oc["res_eq"] and oc["feats_eq"]
                   and oc["ft"] and bool(oc["ots"]),
                   f"{n_scripts} scripts, {n_features} features, "
                   f"{len(texts3)} texts, outcome={oc}")
        # Script-record permutation breaks the tag-sorted order that
        # HarfBuzz binary-searches: fontTools (linear) still resolves
        # everything, but shaping loses the latn feature set.  This is
        # not a conformant layout variant; script order is fixed.
        oc = variant_outcome(
            gpos_script_record_permute(
                gpos, list(reversed(range(n_scripts)))), "script")
        record("(3) GPOS script records reversed: shaping invariant",
               oc["shape_diffs"] == 0,
               f"shape diffs={oc['shape_diffs']}/{len(texts3)} "
               f"(fontTools resolution equal={oc['res_eq']}, "
               f"OTS={oc['ots']}); HarfBuzz binary-searches the "
               "tag-sorted ScriptList, so script-record order is NOT "
               "a layout freedom")
        # LangSys-record permutation: HarfBuzz shaping (incl.
        # language-selected, checked separately in the report) is
        # unaffected on samples, but OTS rejects the unsorted list.
        oc = variant_outcome(gpos_langsys_record_reverse(gpos), "langsys")
        record("(3) GPOS LangSys records reversed: shaping/FT/OTS "
               "invariant",
               oc["shape_diffs"] == 0 and oc["ft"] and bool(oc["ots"]),
               f"outcome={oc}; OTS rejects unsorted LangSysRecords, "
               "so LangSys-record order is NOT a layout freedom either")
        # Sortedness-preserving feature permutation: reverse records
        # within each tag group (kern x2, mark x4, mkmk x3) + remap.
        groups: dict = {}
        for i, tag in enumerate(feature_tags):
            groups.setdefault(tag, []).append(i)
        perm = list(range(n_features))
        for idxs in groups.values():
            for dst, src in zip(idxs, reversed(idxs)):
                perm[dst] = src
        oc = variant_outcome(
            gpos_feature_record_permute(gpos, perm, remap=True), "sametag")
        record("(3) GPOS feature records permuted within same tag "
               "(sortedness preserved) + remap: invariant",
               oc["bytes_differ"] and oc["shape_diffs"] == 0
               and oc["res_eq"] and oc["feats_eq"]
               and oc["ft"] and bool(oc["ots"]),
               f"perm={perm}, outcome={oc}")
        # LangSys reversal under language-selected shaping (the default
        # shaping above never selects a non-default LangSys).
        t = dict(tables)
        t["GPOS"] = gpos_langsys_record_reverse(gpos)
        var = L.build_sfnt(sfnt, order, t)
        lang_diffs = 0
        lang_total = 0
        for lang in ("ISM", "KSM", "LSM", "MOL", "NSM", "ROM", "SKS",
                     "SSM", "KUR", "URD", "MKD", "SRB"):
            for text in ("AV To fi", "e\u0301a\u0308",
                         "\u0627\u0644\u0633\u0644\u0627\u0645"):
                lang_total += 1
                lang_diffs += (shape_lang(base_data, text, lang)
                               != shape_lang(var, text, lang))
        record("(3) GPOS LangSys records reversed: language-selected "
               "HarfBuzz shaping invariant on samples (OTS still "
               "rejects, see above)",
               lang_diffs == 0,
               f"{lang_total} language/text combos, diffs={lang_diffs}")

        # Negative control: feature-record permutation WITHOUT LangSys
        # remap is a different table, not a layout variant.
        t = dict(tables)
        t["GPOS"] = gpos_feature_record_permute(
            gpos, list(reversed(range(n_features))), remap=False)
        var = L.build_sfnt(sfnt, order, t)
        res, _feats = feature_resolution(var, td, "res_noremap")
        record("(3) negative control: feature records reversed WITHOUT "
               "remap changes LangSys feature resolution",
               res != base_res,
               "remap is part of the layout change; without it the "
               "permutation is not semantics-preserving by construction")

    LIMITATIONS.extend([
        "(1) literal PairPos/SinglePos lookup-swap counterexample does "
        "not exist in HarfBuzz: value records are constant additive "
        "deltas and match selection depends only on glyph IDs/classes/"
        "flags, which GPOS positioning does not change (overflow/"
        "clamping aside; int16 deltas cannot overflow int32 positions "
        "with two lookups). The FAIL above is the honest result; the "
        "general non-equivalence of GPOS permutation is instead "
        "demonstrated via subtable first-match and attachment lookups",
        "shaping evidence is HarfBuzz (audit venv uharfbuzz) only; "
        "DirectWrite/CoreText subtable/lookup application order was not "
        "measured (FAIL/unverified)",
        "commuting-condition evidence covers PairPos/SinglePos/"
        "ExtensionPos and the attachment types above; Contextual/"
        "ChainedContext, MarkToLigature, MarkToMark and PairPos "
        "Format2 class-based subtables were not permuted (FAIL/"
        "unverified)",
        "post formats 1.0/2.5 and post 2.0 name-string reordering were "
        "not tested; GSUB Script/Feature record order was not tested "
        "(GPOS only) (FAIL/unverified)",
        "loca switching was measured on a 69-glyph subset where both "
        "forms are representable; glyphs with odd glyf offsets (short "
        "form unrepresentable) were not constructed (FAIL/unverified)",
        "DejaVu lookup-permutation invariance is sample-bound "
        "(310 texts); it does not prove that font's lookups commute "
        "for all strings/scripts",
    ])
    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    print(f"\n{passed}/{len(RESULTS)} GPOS equivalence checks PASS "
          "(reference-model scope; acceptance headline unchanged)")
    for lim in LIMITATIONS:
        print(f"FAIL (limitation): {lim}")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
