#!/usr/bin/env python3
"""K08 compiler21: generator fold-in of adjudicated slices.

Compiler12-20 adjudicated the whole round-11/12 surface-
overflow residual at the test layer (main 1685 / ambiguous
922: df 9..38 bands 855/197, glyph word 258/157, case word
572/568, confirmed contradictions 0 in those slices), but
the generator header still counted 1685/922 as
UNADJUDICATED because folding the slices into the signal
subset was deferred (pair-list `decide` heartbeat
unverified).  Compiler21 folds them in mechanically: the
subset signal gains (adjband) a shared overflow token of
df 9..38 and (adjword) a shared K:グリフ / J:場合 token,
exactly the adjudicated slices.  The round-11/12 signals
(band df 6..8 / multi / line / section) are unchanged
(overflow_signal); the enumerated subset uses
overflow_subset_signal.  Candidate generation is
unchanged: no pair enters or leaves the overflow, pairs
only move from the counted residual into the enumerated
subset.  On the current spec the subset is the whole
overflow (main 2301 / ambiguous 1148) and the residual is
0/0, but the residual definition remains: a future
single-token df >= 39 pair whose token is neither
adjudicated word re-enters the UNADJUDICATED residual
(synthetic cases below), instead of being silently
absorbed.  The word slices have no df boundary; the
adjband slice keeps its df 38 -> 39 boundary.

This is candidate generation + adjudication bookkeeping,
NOT a proof of absence of obligation contradiction:
pairs sharing no surface token, bare obligations and
ambiguous forms inside marked segments remain outside
candidate generation.  No GA/freeze/completion
declaration.  rc64 frozen version untouched.
"""
import collections
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract_semantic71 as ex  # noqa: E402

LEAN = os.path.join(
    HERE, "truesharp-7.1.0-rc1-semantic71-draft.lean")

fails, count = [], 0


def check(name, ok, detail=""):
    global count
    count += 1
    print(f"{'PASS' if ok else 'FAIL'} {name}"
          + (f" -- {detail}" if detail else ""))
    if not ok:
        fails.append(name)


spec_text = open(ex.SPEC, encoding="utf-8").read()
_ch, _secs, clauses = ex.extract(spec_text)
analysis = ex.codeless_analysis(clauses)
amb, _amb_marked, _amb_mention = ex.extract_ambiguous(
    spec_text)
amb_an = ex.ambiguous_analysis(clauses, amb, analysis)
sdf = analysis["sdf"]
lean = open(LEAN, encoding="utf-8").read()
lean_head = lean[:30000]  # widened compiler50 (header grew)  # widened compiler47 (header grew)  # widened compiler37 (header grew)  # widened compiler26 (header grew)


def pairs_of(rows):
    return [(a, b) for a, b, _t in rows]


# Round23 integration (compiler25 DSIG + K05 WS may-write):
# amb overflow 1152 -> 1163 (signal 227 -> 231, extension
# 925 -> 932 = band 209 + glyph 157 + case 566), residual
# still 0/0; main unchanged.  New pairs adjudicated in
# their slice suites.
# Compiler23 integration: the K05 spec edit adds amb
# segment 59 (raw-asm no-write proof, ambPermit); amb
# indices >= 59 are remapped +1 by segment identity
# (existing pairs move 0, mechanically verified) and
# count pins follow measured values.  Segment-59 pairs
# are adjudicated D in their channel suites
# (reports/compiler23-k08.md).
# --- partition: signal + adjudicated + residual = overflow ----
for label, an, left, right in (
        ("main", analysis, clauses, clauses),
        ("amb", amb_an, amb, clauses)):
    sig = an["overflow_signal_pairs"]
    adj = an["overflow_adjudicated_pairs"]
    sub = an["overflow_subset_pairs"]
    res = an["overflow_residual_pairs"]
    over = an["overflow_pairs"]
    check(f"{label} overflow partition counts",
          (len(over), len(sig), len(adj), len(sub), len(res))
          == ((2301, 616, 1685, 2301, 0) if label == "main"
              else (1163, 231, 932, 1163, 0)),
          f"over={len(over)} signal={len(sig)} "
          f"adj={len(adj)} subset={len(sub)} res={len(res)}")
    check(f"{label} subset is whole overflow, in order; "
          "signal/adjudicated disjoint, union = overflow",
          pairs_of(sub) == pairs_of(over)
          and not (set(pairs_of(sig)) & set(pairs_of(adj)))
          and set(pairs_of(sig)) | set(pairs_of(adj))
          == set(pairs_of(over)))
    check(f"{label} signal pairs fire old signal only "
          "definition; adjudicated pairs fire no old signal "
          "and exactly the adjudicated extension",
          all(ex.overflow_signal(
              t, sdf, left[a]["line"] == right[b]["line"],
              left[a]["sec_idx"] is not None
              and left[a]["sec_idx"] == right[b]["sec_idx"])
              for a, b, t in sig)
          and all(not ex.overflow_signal(
              t, sdf, left[a]["line"] == right[b]["line"],
              left[a]["sec_idx"] is not None
              and left[a]["sec_idx"] == right[b]["sec_idx"])
              and ex.adjudicated_overflow_signal(t, sdf)
              and len(t) == 1
              for a, b, t in adj))


def breakdown(rows):
    return collections.Counter(
        "glyph" if t == ["K:グリフ"]
        else "case" if t == ["J:場合"]
        else "band" for _a, _b, t in rows)


check("adjudicated breakdown main band/glyph/case "
      "855/258/572, amb 209/157/566 (compiler12-20 slices)",
      breakdown(analysis["overflow_adjudicated_pairs"])
      == {"band": 855, "glyph": 258, "case": 572}
      and breakdown(amb_an["overflow_adjudicated_pairs"])
      == {"band": 209, "glyph": 157, "case": 566})
check("band slice tokens all df 9..38; word df glyph 54, "
      "case 68; no other df>=39 overflow token",
      all(9 <= sdf[t[0]] <= 38
          for _a, _b, t
          in analysis["overflow_adjudicated_pairs"]
          + amb_an["overflow_adjudicated_pairs"]
          if t[0] not in ex.ADJUDICATED_OVERFLOW_TOKENS)
      and sdf["K:グリフ"] == 54 and sdf["J:場合"] == 68
      and {t for t in analysis["surface_overflow_tokens"]
           if sdf[t] >= 39}
      == set(ex.ADJUDICATED_OVERFLOW_TOKENS))

# --- Lean header + mask + pair lists ---------------------------
check("lean header: adjudicated extension 1685/932, "
      "residual 0/0, UNADJUDICATED definition retained, "
      "absence NOT established",
      "adjudicated extension 1685" in lean_head
      and "+ extension 932" in lean_head
      and "compiler round 21 folds" in lean_head
      and "UNADJUDICATED residual" in lean_head
      and "re-enters the residual" in lean_head
      and "NOT established" in lean_head)
over_tokens = analysis["surface_overflow_tokens"]
band_mask = int(re.search(
    r"def surfaceBandMask : Nat := (\d+)", lean).group(1))
adj_mask = int(re.search(
    r"def surfaceAdjudicatedOverflowMask : Nat := (\d+)",
    lean).group(1))
check("lean masks: band/adjudicated disjoint, union = all "
      "154 overflow tokens, adjudicated bits = df9-38 "
      "tokens + glyph/case words (72 tokens)",
      band_mask & adj_mask == 0
      and bin(band_mask | adj_mask).count("1") == 154
      and len(over_tokens) == 154
      and {over_tokens[i] for i in range(len(over_tokens))
           if adj_mask >> i & 1}
      == set(analysis["surface_adjudicated_tokens"])
      and len(analysis["surface_adjudicated_tokens"]) == 72
      and "(shared &&& surfaceAdjudicatedOverflowMask) != 0"
      in lean
      and not re.search(r"^\s*(sorry|axiom)\b|native_decide",
                        lean, re.M))
for name, rows in (
        ("surfaceOverflowSubsetCandidatePairs_eq",
         analysis["overflow_subset_pairs"]),
        ("ambSurfaceOverflowSubsetCandidatePairs_eq",
         amb_an["overflow_subset_pairs"])):
    lean_pairs = [(int(a), int(b)) for a, b in re.findall(
        r"\((\d+), (\d+)\)",
        lean.split(name)[1].split(":= by")[0])]
    check(f"lean {name} lists whole overflow "
          f"({len(rows)} pairs)",
          lean_pairs == pairs_of(rows),
          f"lean={len(lean_pairs)}")

# --- synthetic boundary migrations -----------------------------
def synth_clause(mod, surf, sec=0, line=1):
    return dict(modality=mod, mention=False, historical=False,
                th_emit=[], th_mention=[], obj_tokens=set(),
                surface_tokens=set(surf), segment="",
                subject_mask=0, primary_subject=0,
                cond_mask=0, cond_nums=[], has_cond=False,
                sec_idx=sec, line=line, actor=0, excerpt="")


def synth_amb(surf):
    return dict(amb_name="ambPermit", historical=False,
                th_emit=[], th_mention=[], obj_tokens=set(),
                surface_tokens=set(surf), segment="",
                subject_mask=0, primary_subject=0,
                cond_mask=0, cond_nums=[], has_cond=False,
                sec_idx=0, line=1, actor=0, excerpt="")


def synth_channel(token, pad):
    """Amb pair channel for a token of df = 1 + pad,
    different line/section so only token signals fire."""
    cls_s = [synth_clause("mustNot", {token}, sec=1, line=2)] \
        + [synth_clause("must", {token}) for _ in range(pad)]
    an_s = ex.codeless_analysis(cls_s)
    aa_s = ex.ambiguous_analysis(
        cls_s, [synth_amb({token})], an_s)
    if (0, 0) in set(pairs_of(aa_s["overflow_subset_pairs"])):
        return "subset"
    if (0, 0) in set(pairs_of(aa_s["overflow_residual_pairs"])):
        return "residual"
    return "other"


check("synthetic adjband boundary: df38 subset, "
      "df39 non-word residual",
      synth_channel("J:帯", 37) == "subset"
      and synth_channel("J:帯", 38) == "residual")
check("synthetic word slices have no df boundary: "
      "glyph/case at df39 still subset",
      synth_channel("K:グリフ", 38) == "subset"
      and synth_channel("J:場合", 38) == "subset")
check("negative control: df39 non-word token fires "
      "neither old nor adjudicated signal",
      ex.overflow_subset_signal(["J:帯"], {"J:帯": 39},
                                False, False) == ()
      and ex.adjudicated_overflow_signal(
          ["J:帯"], {"J:帯": 39}) == ()
      and ex.adjudicated_overflow_signal(
          ["J:帯"], {"J:帯": 38}) == ("adjband",)
      and ex.adjudicated_overflow_signal(
          ["K:グリフ"], {"K:グリフ": 99}) == ("adjword",))

# --- generator/sync freshness ----------------------------------
for script in ("extract_semantic71.py",
               "sync_generated_into_main.py"):
    o = subprocess.run(
        [sys.executable, os.path.join(HERE, script), "--check"],
        capture_output=True, text=True)
    check(f"{script} --check PASS", o.returncode == 0,
          (o.stdout.strip().splitlines() or [""])[-1][:160])

print(f"RESULT: {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL (FAIL = unadjudicated/stale, not "
      "absorbed; compiler12-20 adjudicated slices folded "
      "into the generator, enumerated subset = whole "
      "overflow 2301/1163, header residual 0/0 with the "
      "residual definition retained; absence of "
      "contradiction unproven; no GA/freeze declaration)")
sys.exit(1 if fails else 0)
