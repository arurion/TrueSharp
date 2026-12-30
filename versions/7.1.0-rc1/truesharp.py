#!/usr/bin/env python3
"""TrueSharp 7.1.0 reference compiler CLI (formal completion
declared 2026-12-30; scope limited to the current glyf/CLI).

Convenience front end over the existing single entry point
kit/patched/fullpath.compile_entry:
  standalone: source -> synthesized .ttf (font_bytes); real glyph
              outlines come from --outline-json (spec 1.1.2) or
              --outline-font (borrowed, UPEM 2048), without which
              the reference-model placeholder contour is used
  modify:     source + existing TrueType font -> modified .ttf

The formal declaration covers the current glyf/CLI scope only
and does not remove known limits.  Known limits
(UNINTEGRATED is now 0 items as of compiler127 -- type checking
closed on the safe side with documented limitations in spec 3.9,
the stab total-instruction cap documented as out of guarantee,
Modify table synthesis integrated into the single entry point --
while K04 performance, K05 unannotated direct-API unit mismatch,
K06 stab instruction cap and K08 unproven items remain as
documented limitations) are recorded in LIMITATIONS.md /
STATUS.md and are not hidden by this CLI.

Diagnostics print code + name + Japanese message body (extracted
from spec section 7.1) + a fix hint, in both text and JSON output
(see diag_catalog.py).  Options may come from a truesharp.toml
config file (--config PATH, discovered upward from cwd / source
dir, --no-config disables; CLI arguments win; see cli_config.py).

Exit codes:
  0  success (warnings may have been printed)
  1  compile diagnostic (fatal THxxx) / Modify profile error
  2  usage or I/O error (missing file, bad option combination,
     bad config file, ...)
  3  unexpected internal error (traceback suppressed unless --verbose)
"""
from __future__ import annotations

import argparse
import functools
import errno
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PATCHED = ROOT / "kit" / "patched"
MODIFY = ROOT / "modify"
VERSION = "TrueSharp 7.1.0 (reference compiler; formal completion declared 2026-12-30, scope limited to current glyf/CLI)"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import cli_config  # noqa: E402
import diag_catalog  # noqa: E402


class _LazyCatalog:
    """Diagnostic catalog loaded on first use (compiler134).

    Building the catalog reads and regex-scans the ~1 MB spec
    to extract the section 7.1 messages (measured ~9 ms),
    but a successful compile and most usage/IO errors never
    describe a diagnostic: in a warm process that scan was
    most of a missing-source error's ~10 ms and over half of
    a hello --check's ~16 ms.  Deferring it to the first
    describe() changes no output -- the same Catalog is built
    then -- and successful/usage-error runs never pay it.
    """

    def __init__(self):
        self._catalog = None

    def describe(self, code: str) -> dict:
        if self._catalog is None:
            self._catalog = diag_catalog.Catalog(
                ROOT / "spec" / "truesharp-spec-7.1.0.md")
        return self._catalog.describe(code)


def _catalog() -> _LazyCatalog:
    return _LazyCatalog()


def _glyphs_snippet(gids) -> str:
    # The header repeats verbatim between gids, so it is
    # the join separator instead of part of every element
    # (compiler149); the joined text is identical,
    # including the empty list.
    uniq = sorted(set(gids))
    if not uniq:
        return ""
    return ("[[modify.glyphs]]\ngid = "
            + "\n[[modify.glyphs]]\ngid = ".join(
                map(str, uniq)))


def _references_hint(references, target_gids) -> str:
    """Concrete next step for an orphan-reference TH073 (compiler7)."""
    # One scan for the three counts/lists the hint needs
    # (compiler150): the glyph list was only ever counted,
    # and the unfixable list only counted and kind-listed.
    # Order of removable gids and the kind set are the
    # three scans'.
    glyph_count = 0
    removable = []
    unfixable_count = 0
    unfixable_kinds = set()
    for r in references:
        if r.get("kind") == "glyph":
            glyph_count += 1
        if r.get("removable"):
            removable.append(r["gid"])
        else:
            unfixable_count += 1
            unfixable_kinds.add(r["kind"])
    head = (f"参照保持コード全{len(references)}件"
            f"（参照グリフ{glyph_count}件）")
    if unfixable_count:
        kinds = "/".join(sorted(unfixable_kinds))
        head += (f"。うち{unfixable_count}件（{kinds}）はグリフ除去では"
                 "解消できません（保持 prep/fpgm のモード変更か"
                 "keep-append が必要）")
    # Only a snippet of at most 20 entries is ever
    # shown, so the union is counted before it is
    # sorted -- and not built at all when nothing
    # is removable (compiler158).  The set, its
    # size, and the sorted snippet are unchanged;
    # gids/targets are ints from the
    # producer/config.
    snippet_gids = []
    if removable:
        union = set(removable)
        union.update(target_gids or [])
        if len(union) <= 20:
            snippet_gids = sorted(union)
    if snippet_gids:
        return (head + "。次の対象リスト（宣言グリフ＋参照グリフ）を"
                "設定へ貼ると参照グリフの命令除去を明示できます:\n"
                + _glyphs_snippet(snippet_gids)
                + "\nまたは --auto-remove-referencing-glyphs で"
                  "自動除去を明示オプトインできます"
                  "（glyph_instr=replace 時のみ）。")
    return (head + "。--list-references で全件と "
            "[[modify.glyphs]] へ貼れる対象リスト"
            "（宣言グリフ＋参照グリフ）を出力できます。"
            "自動除去を明示するなら "
            "--auto-remove-referencing-glyphs"
            "（glyph_instr=replace 時のみ、保持 prep/fpgm の参照は"
            "解消しません）。")


def _reference_counts(references, target_gids) -> dict:
    """Scale of an orphan-reference listing, known before printing it.

    A real font's --list-references runs to thousands of chunks
    and ten thousand lines (compiler131: Noto Sans, 2,588 chunks
    / 10,522 lines); the first line already carried the chunk
    count, but not how much of it is removable glyphs versus
    retained prep/fpgm, how large the pasteable target list is,
    or how many lines follow.  The counts are derived from the
    already-collected references, so showing them costs no
    second scan.
    """
    # Removable gids directly, not the reference dicts:
    # only their count and gid set are used below
    # (compiler149).  A categories list of at most one
    # entry is already its sorted dedup, so the
    # sorted(set(...)) is paid only where it can change
    # anything; category insertion order is unchanged.
    # The glyph count is collected in the category
    # scan itself, not in a further generator pass
    # over the references after it (compiler161);
    # every count and the category insertion order
    # are the two passes'.  (The removable gids stay
    # a list comprehension: collecting them in the
    # scan measured slower where many are removable.)
    removable = [r["gid"] for r in references
                 if r.get("removable")]
    glyph_count = 0
    categories: dict = {}
    # The producer's category words are a handful
    # (fpgm/cvt/storage/fdef/unprovable), so the
    # same multi-category sequence repeats across
    # thousands of chunks and its sorted dedup
    # was re-derived per chunk (compiler156).
    # Cache it by the sequence itself; the cached
    # list is exactly sorted(set(cats)), so counts
    # and category insertion order are unchanged.
    # The cache is capped and then dropped, so an
    # input of all-distinct sequences pays only
    # the first cap of tuple keys before returning
    # to the uncached derivation.
    dedup_cache: dict | None = {}
    for r in references:
        if r.get("kind") == "glyph":
            glyph_count += 1
        cats = r.get("categories") or []
        if type(cats) is list:
            # The producer's categories are a list, and
            # the common shapes are empty or a single
            # category, whose sorted dedup is itself;
            # count it directly instead of building the
            # dedup and walking it (compiler160).
            # Insertion order is unchanged.
            if len(cats) == 1:
                cat = cats[0]
                try:
                    categories[cat] += 1
                except KeyError:
                    categories[cat] = 1
                continue
            if not cats:
                continue
            if dedup_cache is not None:
                key = tuple(cats)
                dedup = dedup_cache.get(key)
                if dedup is None:
                    dedup = sorted(set(cats))
                    if len(dedup_cache) < 128:
                        dedup_cache[key] = dedup
                    else:
                        dedup_cache = None
                cats = dedup
            else:
                cats = sorted(set(cats))
        elif type(cats) is tuple:
            if len(cats) == 1:
                cat = cats[0]
                try:
                    categories[cat] += 1
                except KeyError:
                    categories[cat] = 1
                continue
            if not cats:
                continue
            if dedup_cache is not None:
                dedup = dedup_cache.get(cats)
                if dedup is None:
                    dedup = sorted(set(cats))
                    if len(dedup_cache) < 128:
                        dedup_cache[cats] = dedup
                    else:
                        dedup_cache = None
                cats = dedup
            else:
                cats = sorted(set(cats))
        else:
            cats = sorted(set(cats))
        for cat in cats:
            try:
                categories[cat] += 1
            except KeyError:
                categories[cat] = 1
    # Only the count of the pasteable list is
    # reported here, so it is not sorted
    # (compiler157); the set union is the same
    # and its size is unchanged.  Gids and
    # targets are ints from the producer/config.
    # One set, updated in place, not two sets and
    # their union (compiler160); the size is the same.
    if removable:
        union = set(removable)
        union.update(target_gids or [])
        paste_count = len(union)
    else:
        paste_count = 0
    return {
        "glyph_reference_count": glyph_count,
        "removable_reference_count": len(removable),
        "not_removable_reference_count":
            len(references) - len(removable),
        "categories": categories,
        "pasteable_glyph_count": paste_count,
    }


def _print_reference_listing(references, target_gids) -> None:
    """--list-references text output: counts first, then every cause.

    The summary line directly under the headline states the
    scale (glyph vs retained prep/fpgm chunks, removable split,
    category counts, pasteable-list size, total line count)
    before the enumeration itself, so the size of what follows
    is known from the first screenful / `head` (compiler132).
    Every other line is unchanged from before.
    """
    counts = _reference_counts(references, target_gids)
    lines = [f"orphan references: {len(references)} retained chunk(s) "
             "would reference replaced fpgm/cvt/Storage or collide "
             "with new FDEFs"]
    body = []
    # Removable gids collected in the body scan itself
    # (compiler150), not a second pass over the listing.
    removable = []
    for r in references:
        cats = ",".join(r.get("categories") or [])
        if r.get("removable"):
            removable.append(r["gid"])
            removable_word = "removable"
        else:
            removable_word = "not-removable"
        body.append(
            f"- {r['label']} [{cats}] ({removable_word})")
        for reason in r.get("reasons") or []:
            body.append(f"    {reason}")
    # The pasteable snippet is appended as one
    # body entry, not split into its thousands of
    # lines only for the final join to reassemble
    # them (compiler159); the joined text is the
    # same, and snippet_extra_lines keeps the
    # total-listing count counting every snippet
    # line, as the split form did.
    snippet_extra_lines = 0
    if removable:
        body.append("# paste into truesharp.toml (declared targets + "
                    "referencing glyphs; listed glyphs without a source "
                    "declaration become explicit instruction removal "
                    "under replace):")
        snippet = _glyphs_snippet(
            list(target_gids or []) + removable)
        if snippet:
            body.append(snippet)
            snippet_extra_lines = snippet.count("\n")
    if counts["not_removable_reference_count"]:
        body.append("# note: not-removable chunks (retained prep/fpgm or "
                    "keep/keep-append glyphs) are not fixed by the list "
                    "above; change their component mode or use "
                    "keep-append.")
    retained = len(references) - counts["glyph_reference_count"]
    cats = ", ".join(f"{cat}={n}" for cat, n in
                     sorted(counts["categories"].items())) or "none"
    lines.append(
        f"summary: {counts['glyph_reference_count']} referencing-glyph "
        f"chunk(s), {retained} retained prep/fpgm chunk(s); "
        f"removable {counts['removable_reference_count']}, "
        f"not-removable {counts['not_removable_reference_count']}; "
        # No literal [[modify.glyphs]] here: the pasteable
        # snippet below is routinely extracted from its first
        # occurrence, and the summary must not poison that.
        f"categories (chunks): {cats}; pasteable target-list "
        f"entries: {counts['pasteable_glyph_count']}; "
        f"total listing: "
        f"{len(lines) + 1 + len(body) + snippet_extra_lines} "
        "line(s) "
        "including this summary")
    print("\n".join(lines + body))


def _fmt_coord(value) -> str:
    """Exact funits coordinate (int or Fraction) for display."""
    from fractions import Fraction
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    if value.denominator in (2, 4, 5, 10, 20, 25, 50, 100):
        text = f"{float(value):.10f}".rstrip("0").rstrip(".")
        return text
    return f"{value.numerator}/{value.denominator} " \
           f"(approx {float(value):.2f})"


def _coord_json(value):
    from fractions import Fraction
    value = Fraction(value)
    if value.denominator == 1:
        return value.numerator
    return float(value)


def _font_glyph_contours(font, gname):
    """(contours, is_composite) with composites expanded, or
    (None, False) for a missing/empty glyph.  Phantom points are
    excluded by getCoordinates, as in outline_input."""
    glyf = font["glyf"]
    if gname not in glyf:
        return None, False
    glyph = glyf[gname]
    if glyph.numberOfContours == 0:
        return None, False
    coords, end_pts, flags = glyph.getCoordinates(glyf)
    contours, start = [], 0
    if end_pts and end_pts[-1] >= min(len(coords), len(flags)):
        # Out-of-range end point (not a shape getCoordinates
        # produces): keep the indexing loop, whose IndexError
        # is the established behavior there (compiler148).
        for end in end_pts:
            contours.append(
                [(int(coords[i][0]), int(coords[i][1]),
                  int(flags[i]) & 1)
                 for i in range(start, end + 1)])
            start = end + 1
        return contours, bool(glyph.isComposite())
    # Zip the coordinate/flag slices instead of indexing both
    # per point (compiler148); the tuples are identical.
    for end in end_pts:
        contours.append(
            [(int(x), int(y), flag & 1)
             for (x, y), flag in zip(coords[start:end + 1],
                                     flags[start:end + 1])])
        start = end + 1
    return contours, bool(glyph.isComposite())


def _band_diagnostic(src: str, pos, profile: str,
                     outline_contours, input_font,
                     selector_band_arg):
    """Measured band/coordinate note for a Baseline/CapHeight TH004.

    The extraction layer knows the band ([y0-band, y0+band],
    spec 3.6.1 item 9) and raises with it in its message, but
    that detail does not survive into the CLI diagnostic (a
    Diagnostic carries code+pos only; the Modify route collapses
    it to "ソース診断 TH004 (pos=N)"), so the user could not
    tell by how much the glyph missed the band, or -- the
    compiler131 Liberation Serif case -- that a lone declared
    "E" is judged against the auto .notdef ymax 1400 because no
    "H" is declared.  This presentation-layer recomputation
    re-derives the same quantities from the same inputs (the
    outline contours / input font the compile just used, the
    same candidate-edge definition via extraction) and returns
    (text, json_dict), or None when the TH004 is not a
    band-empty Baseline/CapHeight at ``pos`` -- in particular
    it stays silent when a candidate edge *is* in the band, so
    it never misattributes another TH004 cause.  Any failure
    here returns None: the diagnostic itself must never be
    replaced by an annotation error.  Diagnostic code, exit
    code, and generated bytes are untouched.
    """
    try:
        if not isinstance(pos, int) or pos < 0:
            return None
        raw = src.encode("utf-8", "surrogatepass")
        selector = None
        for name in ("Baseline", "CapHeight"):
            end = pos + len(name)
            if raw[pos:end] == name.encode() and (
                    end >= len(raw)
                    or not (raw[end:end + 1].isalnum()
                            or raw[end:end + 1] == b"_")) and (
                    pos == 0
                    or not (raw[pos - 1:pos].isalnum()
                            or raw[pos - 1:pos] in (b"_", b"."))):
                selector = name
                break
        if selector is None:
            return None
        for p in (str(ROOT), str(PATCHED)):
            if p not in sys.path:
                sys.path.insert(0, p)
        import fullpath
        lexed = fullpath.refparser.lex(raw)
        if lexed.errors:
            return None
        bad, grammar = fullpath.validate_grammar(lexed.tokens)
        if bad is not None:
            return None
        comp = fullpath.Compiler(src)
        if not comp.parse(grammar.toks):
            return None
        glyph_name = None
        for name, body, _text, _decl_pos in comp.glyphs:
            if body and body[0].pos <= pos <= body[-1].pos:
                if any(t.text == "compose" for t in body):
                    return None  # geometric op on composite: TH032
                glyph_name = name
                break
        if glyph_name is None:
            return None

        if profile == "standalone":
            if not outline_contours:
                return None  # placeholder RECT: band never empty
            contours = outline_contours.get(glyph_name)
            if not contours:
                return None
            half = 20  # Standalone UPEM 2048; --selector-band
            # is Modify-only and does not move this band.
            if selector == "Baseline":
                y0, ref_desc = 0, "中心 y=0"
            else:
                # Mirror Compiler._cap_height_ref: a contoured
                # declared H wins, else max(auto .notdef ymax
                # 1400, declared glyphs' ymax).
                ref, ymax = None, 1400
                ymax_name = None
                for name, _body, _text, _p in comp.glyphs:
                    ys = [q[1] for c in
                          outline_contours.get(name) or []
                          for q in c]
                    if not ys:
                        continue
                    if max(ys) > ymax:
                        ymax, ymax_name = max(ys), name
                    if name == "H":
                        ref = max(ys)
                if ref is not None:
                    y0 = ref
                    ref_desc = f"中心は宣言グリフ H の ymax {ref}"
                elif ymax_name is not None:
                    y0 = ymax
                    ref_desc = (f"中心は宣言グリフ {ymax_name!r} の "
                                f"ymax {ymax}（輪郭のある H の宣言が"
                                "無いため）")
                else:
                    y0 = 1400
                    ref_desc = ("中心は自動 .notdef の ymax 1400"
                                "（輪郭のある H の宣言が無いため）")
        else:
            import outline_input
            from fontTools.ttLib import TTFont
            font = TTFont(str(input_font))
            try:
                upem = font["head"].unitsPerEm
                # Mirror modify_proto.selector_band(upem).
                half = selector_band_arg if \
                    selector_band_arg is not None else \
                    max(1, (upem + 50) // 100)
                cmap = font.getBestCmap() or {}
                gname = outline_input._resolve_in_font(
                    glyph_name, set(font.getGlyphOrder()), cmap)
                if gname is None:
                    return None
                contours, composite = _font_glyph_contours(
                    font, gname)
                if not contours or composite:
                    return None
                if selector == "Baseline":
                    y0, ref_desc = 0, "中心 y=0"
                else:
                    # Mirror generate.cap_height_ref: expanded
                    # ymax of U+0048 when contoured, else
                    # head.yMax.
                    h_name = cmap.get(0x48)
                    h_contours = None
                    if isinstance(h_name, str):
                        h_contours, _c = _font_glyph_contours(
                            font, h_name)
                    if h_contours:
                        y0 = max(q[1] for c in h_contours
                                 for q in c)
                        ref_desc = (f"中心は入力フォントの H "
                                    f"(U+0048) の展開後 ymax {y0}")
                    else:
                        y0 = font["head"].yMax
                        ref_desc = (f"中心は入力フォントの "
                                    f"head.yMax {y0}（輪郭のある H "
                                    "が無いため）")
            finally:
                font.close()

        import extraction
        from fractions import Fraction
        coords = sorted({e["coord"] for e in
                         extraction._candidate_edges(
                             contours, axis_y=True)})
        lo, hi = Fraction(y0 - half), Fraction(y0 + half)
        if any(lo <= c <= hi for c in coords):
            return None  # not band-empty: do not misattribute
        below = max((c for c in coords if c < lo), default=None)
        above = min((c for c in coords if c > hi), default=None)
        ys = [q[1] for c in contours for q in c]
        extreme = "Bottom" if selector == "Baseline" else "Top"
        head = (f"glyph {glyph_name!r} の {selector} 帯域は "
                f"y={y0}±{half}（[{_fmt_coord(lo)}, "
                f"{_fmt_coord(hi)}] funits、{ref_desc}）。")
        if not coords:
            measured = ("水平候補辺自体がありません"
                        f"（グリフのY範囲は [{min(ys)}, {max(ys)}]）。"
                        "帯域を広げても候補は生まれないため、"
                        f"Contour[i].Extremes.{extreme} / "
                        "raw_pt(...) で直接指定してください。")
        else:
            nearest = []
            if below is not None:
                nearest.append(
                    f"下側 {_fmt_coord(below)}（帯域下限より "
                    f"{_fmt_coord(lo - below)} funits 下）")
            if above is not None:
                nearest.append(
                    f"上側 {_fmt_coord(above)}（帯域上限より "
                    f"{_fmt_coord(above - hi)} funits 上）")
            measured = ("帯域に最も近い水平候補辺の平均Yは "
                        + "、".join(nearest)
                        + "で、帯域内の水平候補辺はありません"
                        f"（グリフのY範囲は [{min(ys)}, {max(ys)}]）。")
            if profile == "modify":
                import math
                needed = math.ceil(min(abs(c - y0) for c in coords))
                measured += (
                    f"--selector-band {needed} 以上で最も近い辺が"
                    "帯域に入りますが、他の水平辺も候補に加わり"
                    "得るため、意図した辺だけが入るか確認して"
                    f"ください。代替は Contour[i].Extremes."
                    f"{extreme} / raw_pt(...) です。")
            else:
                measured += (
                    f"Contour[i].Extremes.{extreme} / raw_pt(...) "
                    "で直接指定してください")
                if selector == "CapHeight" and "H の ymax" not in \
                        ref_desc:
                    measured += ("。H を宣言して輪郭を与えると"
                                 "中心はその ymax になります")
                measured += ("（Standalone の帯域半幅は 20 funits "
                             "固定で、--selector-band は Modify "
                             "専用です）。")
        info = {
            "selector": selector,
            "glyph": glyph_name,
            "center_y": _coord_json(y0),
            "half_width": half,
            "band": [_coord_json(lo), _coord_json(hi)],
            "reference": ref_desc,
            "horizontal_candidate_edges": len(coords),
            "nearest_edge_mean_y_below":
                _coord_json(below) if below is not None else None,
            "nearest_edge_mean_y_above":
                _coord_json(above) if above is not None else None,
            "glyph_y_min": min(ys),
            "glyph_y_max": max(ys),
        }
        return head + measured, info
    except Exception:
        return None


def _parse_glyphs(src: str):
    """[(name, body_tokens, decl_pos), ...] or None.

    Presentation-layer re-parse for diagnostic notes (the
    same route _band_diagnostic uses); any failure returns
    None and the diagnostic is shown without a note.
    """
    try:
        for p in (str(ROOT), str(PATCHED)):
            if p not in sys.path:
                sys.path.insert(0, p)
        import fullpath
        raw = src.encode("utf-8", "surrogatepass")
        lexed = fullpath.refparser.lex(raw)
        if lexed.errors:
            return None
        bad, grammar = fullpath.validate_grammar(lexed.tokens)
        if bad is not None:
            return None
        comp = fullpath.Compiler(src)
        if not comp.parse(grammar.toks):
            return None
        return [(name, body, decl_pos)
                for name, body, _text, decl_pos in comp.glyphs]
    except Exception:
        return None


def _glyph_at(glyphs, pos):
    """Glyph declaration containing byte offset pos, or None."""
    if not isinstance(pos, int) or pos < 0:
        return None
    found = None
    for glyph in glyphs:
        if glyph[2] <= pos:
            found = glyph
        else:
            break
    return found


def _axis_shift_selector(body) -> str | None:
    """Baseline/CapHeight whose ShiftX is used in body, or None.

    Direct (Baseline.ShiftX) and one-step alias
    (val b = Baseline; b.ShiftX) forms.
    """
    texts = [t.text for t in body]
    aliases = {}
    for i in range(len(texts) - 3):
        if texts[i] == "val" and texts[i + 2] == "=" and \
                texts[i + 3] in ("Baseline", "CapHeight"):
            aliases[texts[i + 1]] = texts[i + 3]
    for i in range(len(texts) - 2):
        if texts[i + 1] == "." and texts[i + 2] == "ShiftX":
            if texts[i] in ("Baseline", "CapHeight"):
                return texts[i]
            if texts[i] in aliases:
                return aliases[texts[i]]
    return None


def _th002_note(src: str, pos, profile: str,
                has_outline: bool) -> str | None:
    """Why a TH002 is TH002, for the two confusing shapes.

    compiler132 handoffs, both kept as TH002 (no diagnostic
    code or semantics change; this is a presentation note):

    - Baseline.ShiftX: Baseline/CapHeight are horizontal
      (Y-axis) edges, and ShiftX displaces points in X -- it
      is a valid operation (with a Y anchor elsewhere it
      compiles), but it is not itself a Y anchor, so the
      unresolved axis is reported as TH002 rather than the
      axis-mismatch TH014 that e.g. HorizontalBar.ShiftX
      gets.  Reclassifying it would break the compiling
      form, so the note explains the distinction instead.
    - Standalone glyph("space") { compute { ... } } (or an
      empty body) without outline input: the placeholder
      contour means the glyph is not contour-less, so it is
      TH002 (unanchored), not TH069 (empty-glyph side
      effect, which the same source gets in Modify or with
      an explicit "contours": [] outline item).
    """
    glyphs = _parse_glyphs(src)
    if not glyphs:
        return None
    glyph = _glyph_at(glyphs, pos)
    candidates = [glyph] if glyph is not None else glyphs
    for name, body, _decl in candidates:
        selector = _axis_shift_selector(body)
        if selector is not None:
            return (f"{selector} は水平辺（Y軸）のセレクタです。"
                    "ShiftX は対象点をX方向へ変位させる操作で、"
                    "Y軸アンカーにはなりません（ShiftY／"
                    "AlignToGrid はなります）。軸不整合の TH014 "
                    "ではなく未拘束の TH002 になるのはこのため"
                    f"です。{selector} 自体を動かす意図なら "
                    "ShiftY、点を横へずらす意図なら ShiftX の"
                    f"まま {selector}.AlignToGrid() 等のY拘束も"
                    "追加してください。")
    if glyph is None and len(glyphs) != 1:
        return None
    name, body, _decl = candidates[0]
    texts = [t.text for t in body]
    geo_ops = {"AlignToGrid", "ShiftX", "ShiftY", "ConstrainTo",
               "InterpolateBetween", "raw_pt", "compose"}
    if geo_ops & set(texts):
        return None
    if "compute" in texts:
        if profile == "standalone" and not has_outline:
            return (f"glyph {name!r} は compute のみで幾何拘束が"
                    "ありません。輪郭入力なしの Standalone では"
                    "このグリフにもプレースホルダ輪郭があるため、"
                    "輪郭数0グリフの TH069 ではなく未拘束の "
                    "TH002 になります。空白グリフとして扱うなら"
                    "輪郭入力で \"contours\": [] を与えて compute "
                    "を外す（輪郭数0では compute は TH069 です）"
                    "か、compute を輪郭のあるグリフ／prep へ移し"
                    "てください。プレースホルダのまま通すなら"
                    "幾何アンカーの追加か unsafe(IgnoreDof) です。")
        return (f"glyph {name!r} は compute のみで幾何拘束が"
                "ありません。compute は命令列を生成しますが"
                "幾何アンカーにはならないため TH002 です。"
                "AlignToGrid 等の拘束を追加するか、意図的に"
                "未拘束でよい場合は unsafe(IgnoreDof) で明示"
                "してください。")
    if not texts:
        if profile == "standalone" and not has_outline:
            return (f"glyph {name!r} の本体が空です。輪郭入力"
                    "なしの Standalone ではプレースホルダ輪郭が"
                    "あるため、空白グリフとして素通りせず未拘束の "
                    "TH002 になります。空白グリフなら輪郭入力で "
                    "\"contours\": [] を与えてください。")
        return (f"glyph {name!r} の本体が空で、幾何拘束が"
                "ありません。輪郭のあるグリフは空宣言でも"
                "両軸アンカーが要ります（輪郭数0のグリフは"
                "例外です）。")
    return None


def _th068_note(src: str, pos, detail=None):
    """Exact counterpart statement(s) for a TH068, or a
    candidate-less note.

    compiler178 F2: the geometry Checker now records the
    true conflict (vertex, axis, counterpart statement
    position) and fullpath carries it on Diagnostic.detail;
    this layer only renders it.  The former presentation
    layer guess -- enumerating other static-constraint
    statements in the glyph whose axis cues overlapped --
    named statements that were not the counterpart (even
    statements after the diagnostic line in a static
    conflict) and is abolished.  When the core has no
    counterpart (same-statement constituent overlap,
    degenerate interpolation, or a TH068 that arrives
    without detail), no candidate is named: a wrong
    counterpart is worse than none.  Text and the JSON
    constraint_conflict form carry the same exact set.
    Diagnostic code, exit code, and bytes are untouched.
    """
    try:
        if not isinstance(pos, int) or isinstance(pos, bool) \
                or pos < 0:
            return None
        records = []
        glyph_name = None
        if isinstance(detail, dict):
            glyph_name = detail.get("glyph")
            records = detail.get("records") or []
        elif isinstance(detail, (list, tuple)):
            records = list(detail)
        if glyph_name is None:
            glyph = _glyph_at(_parse_glyphs(src), pos)
            glyph_name = glyph[0] if glyph else None
        raw = src.encode("utf-8", "surrogatepass")
        statement_line = _line_col(src, pos)[0]
        candidates = []
        seen = set()
        conflicts = []
        for rec in records:
            if not isinstance(rec, dict):
                continue
            other = rec.get("other_pos")
            cand_line = None
            if isinstance(other, int) \
                    and not isinstance(other, bool) \
                    and 0 <= other < len(raw) \
                    and other != pos:
                cand_line = _line_col(src, other)[0]
                if other not in seen:
                    seen.add(other)
                    seg = raw[other:other + 4096].decode(
                        "utf-8", "replace")
                    semi = seg.find(";")
                    if semi >= 0:
                        seg = seg[:semi + 1]
                    statement = " ".join(seg.split())
                    if len(statement) > 100:
                        statement = statement[:97] + "..."
                    candidates.append({
                        "line": cand_line,
                        "statement": statement,
                    })
            conflicts.append({
                "vertex": rec.get("pt"),
                "axis": rec.get("axis"),
                "kind": rec.get("kind"),
                "candidate_line": cand_line,
            })
        info = {
            "glyph": glyph_name,
            "statement_line": statement_line,
            "exact": True,
            "candidate_count": len(candidates),
            "candidates": candidates,
            "conflicts": conflicts,
        }
        glyph_part = (f"glyph {glyph_name!r} で"
                      if glyph_name else "")
        if candidates:
            listed = "、".join(
                f"{c['line']}行目 `{c['statement']}`"
                for c in candidates)
            where = "、".join(
                f"頂点{c['vertex']}・{c['axis']}軸"
                for c in conflicts
                if c["candidate_line"] is not None
                and c["vertex"] is not None
                and c["axis"])
            where_part = f"（{where}）" if where else ""
            return (
                f"{glyph_part}診断位置の静的拘束と競合する"
                f"相手は {listed} です{where_part}。"
                "どちらか一方の拘束を外してください。",
                info)
        kinds = {c["kind"] for c in conflicts}
        if "degenerate" in kinds:
            reason = ("退化した補間拘束（参照点が同一）で、"
                      "競合相手の文はありません。この文の"
                      "参照点を見直してください。")
        elif "same-statement" in kinds:
            reason = ("同一文内の構成頂点重なりで、競合相手の"
                      "文はありません。この文自体を見直して"
                      "ください。")
        else:
            reason = ("競合相手を特定できないため、候補は"
                      "出しません。同一頂点・同一軸への"
                      "異なる静的拘束を取り除き、拘束を"
                      "一本化してください。")
        return (f"{glyph_part}{reason}", info)
    except Exception:
        return None


def _band_diagnostic_fallback(src: str, msg: str, profile: str,
                              outline_contours, input_font,
                              selector_band_arg, pos=None):
    """Band note for a TH004 whose position names no selector.

    Generation-stage Modify TH004s (\"セレクタ未定義:
    Baseline\" etc.) carry no source position, so the
    position-based _band_diagnostic cannot attach the
    measured band (compiler132 handoff).  This scans the
    declared glyphs for Baseline/CapHeight uses (direct or
    one-step alias), re-derives the band for each through
    _band_diagnostic itself (which stays silent unless that
    band is actually empty) -- a selector named in msg, or
    the glyph containing pos when pos is known, narrows the
    scan first.  Exactly one (selector, glyph) candidate
    keeps the established single-measurement note and JSON
    shape.  Several candidates (compiler133 handoff) are
    listed as candidates, each with its own measurement,
    explicitly without claiming which one raised the
    diagnostic: that is the measured information the
    positionless diagnostic lacked, and labelling it as a
    candidate list avoids the misattribution that kept
    compiler133 silent here.  The text list is capped at
    ten entries; the JSON form carries every candidate
    under selector_band.candidates with ambiguous=true.
    Band-nonempty cases stay silent, as before.
    """
    try:
        glyphs = _parse_glyphs(src)
        if not glyphs:
            return None
        named = [name for name in ("Baseline", "CapHeight")
                 if name in (msg or "")]
        at = _glyph_at(glyphs, pos)
        found = {}
        # compiler134 (performance, result unchanged): each
        # _band_diagnostic call re-parses the source and (for
        # Modify) re-opens the input font, so twenty
        # Baseline uses in one glyph cost twenty identical
        # derivations (measured ~510 ms for one glyph against
        # DejaVu Sans).  A (declaration, selector) pair always
        # derives the same band, so derive it once and reuse
        # it for every repeated use in that declaration.
        seen = set()
        for decl_index, (name, body, _decl) in enumerate(glyphs):
            if at is not None and name != at[0]:
                continue
            texts = [t.text for t in body]
            aliases = {}
            for i in range(len(texts) - 3):
                if texts[i] == "val" and texts[i + 2] == "=" and \
                        texts[i + 3] in ("Baseline", "CapHeight"):
                    aliases[texts[i + 1]] = texts[i + 3]
            used_heads = {texts[j] for j in range(len(texts) - 1)
                          if texts[j + 1] == "."}
            for i, tok in enumerate(body):
                selector = None
                if tok.text in ("Baseline", "CapHeight"):
                    # A use (Baseline.<method>) or an alias
                    # definition whose alias is used; a bare
                    # mention must not claim the diagnostic.
                    if i + 1 < len(texts) and texts[i + 1] == ".":
                        selector = tok.text
                    elif i >= 2 and texts[i - 1] == "=" and \
                            texts[i - 2] in aliases and \
                            texts[i - 2] in used_heads:
                        selector = tok.text
                if selector is None or \
                        (named and selector not in named):
                    continue
                if (decl_index, selector) in seen:
                    continue
                seen.add((decl_index, selector))
                band = _band_diagnostic(
                    src, tok.pos, profile, outline_contours,
                    input_font, selector_band_arg)
                if band is not None:
                    found[(band[1]["selector"],
                           band[1]["glyph"])] = band
        if not found:
            return None
        if len(found) == 1:
            return next(iter(found.values()))
        candidates = list(found.values())
        lines = [
            f"診断位置だけでは対象を1件に特定できないため、"
            f"帯域外候補{len(candidates)}件の実測を並べます"
            "（どの候補が原因かの断定ではありません）:"]
        lines.extend(f"    - {text}"
                     for text, _info in candidates[:10])
        if len(candidates) > 10:
            lines.append(
                f"    - 他{len(candidates) - 10}件"
                "（全件は JSON diagnostics[].selector_band."
                "candidates）")
        return "\n".join(lines), {
            "ambiguous": True,
            "candidate_count": len(candidates),
            "candidates": [info for _text, info in candidates],
        }
    except Exception:
        return None


def _name_list(names, field: str, cap: int = 10) -> str:
    # An empty glyph name ("" key in the outline JSON)
    # rendered as nothing, leaving a blank in the note
    # that reads as a formatting glitch (compiler142);
    # ordinary names render as before.
    shown = ", ".join(name if name else "''"
                      for name in names[:cap])
    if len(names) > cap:
        shown += (f", and {len(names) - cap} more "
                  f"(full list: JSON summary outline.{field})")
    return shown


def _glyph_name_suggestions_uncached(ignored, missing) -> list[dict]:
    """Pair ignored outline items with missing declared glyphs.

    compiler135 handoff: the two lists were shown side by
    side, but the obvious correspondence (an ignored
    ``spcae`` item next to a missing ``space`` declaration)
    was left for the reader to spot.  This is display only:
    nothing is renamed, accepted, or dropped differently,
    and the diagnostic code / exit code / generated bytes
    are unchanged.  A pair is suggested only when it is the
    mutual unique best match -- a tie on either side is
    ambiguous and stays unsuggested rather than guessed.
    Case/separator-only differences (``Space`` / ``A-alt``
    for ``space`` / ``Aalt``) outrank similar spelling
    (difflib ratio >= 0.8, at least 3 characters); names
    differing only in their digits (``uni0041`` /
    ``uni0042``, ``glyph1`` / ``glyph2``) are different
    glyphs, not typos, and are never paired.  With very
    large lists the quadratic spelling comparison is
    skipped and only case/separator-only pairs are offered,
    so the note cannot stall a CJK-scale outline.
    """
    import difflib
    from collections import Counter

    # Separator deletion table for normalized()
    # (compiler164): translate() with this table
    # deletes exactly the [-_. ] characters the
    # re.sub deleted, and a separator-free name
    # (the common glyph name) skips even that;
    # the normalized form, casefold included,
    # is unchanged either way.
    _separators = {45: None, 95: None, 46: None, 32: None}

    def normalized(name: str) -> str:
        if "-" in name or "_" in name or \
                "." in name or " " in name:
            return name.translate(_separators).casefold()
        return name.casefold()

    # Per-name facts the pair scan used to recompute for
    # every pair (compiler145): the digit-stripped form and
    # digit presence (two re.sub calls per pair), the length,
    # and the character counts behind quick_ratio.  The
    # counts give quick_ratio exactly -- difflib's matches
    # count is sum(min(count_a, count_b)) over characters,
    # and its ratio is 2.0 * matches / (len_a + len_b) --
    # so a pair failing that bound (or the length bound,
    # which is real_quick_ratio) never pays for a
    # SequenceMatcher at all.  Scores, thresholds, and the
    # ratio() of surviving pairs are unchanged.
    def facts(name: str, norm: str):
        counts = Counter(name)
        # The counts ride as (items, counter) so the
        # pair scan can walk the smaller side's items
        # tuple directly (compiler163) instead of
        # building an items view and a generator of
        # min() calls per pair; the matches sum below
        # is term for term the same.
        # Digit presence is read off the counts'
        # distinct characters, and a digit-free name
        # (the common glyph name) is its own
        # digit-stripped form, so the re.sub runs
        # only where a digit is actually present
        # (compiler165); the stripped form and the
        # digit flag are the same either way,
        # non-ASCII digits included.
        digit = any(ch.isdigit() for ch in counts)
        # The items tuple, the counter, and the
        # distinct-character count ride flat in
        # the facts tuple (compiler166) instead
        # of nested as (items, counter), so the
        # pair scan unpacks them directly and
        # never re-measures len(items) per pair;
        # the counts themselves are the same.
        items = tuple(counts.items())
        return (norm,
                re.sub(r"\d", "", name) if digit else name,
                digit, items, counts, len(items),
                len(name))

    ignored = list(dict.fromkeys(ignored))
    missing = list(dict.fromkeys(missing))
    if not ignored or not missing:
        return []
    ignored_norm = {name: normalized(name) for name in ignored}
    missing_norm = {name: normalized(name) for name in missing}
    large = len(ignored) * len(missing) > 10000
    # scores[extra][declared] = (score, kind)
    scores: dict[str, dict[str, tuple]] = {}
    if large:
        # Only case/separator-only pairs are offered at
        # this size, and the pair scoring returns exactly
        # those (2.0) when the normalized forms agree and are
        # non-empty, None otherwise -- so a normalized-
        # name index gives the identical scores without
        # the quadratic scan the size guard was meant to
        # avoid (compiler142: 5000x5000 names took ~2s of
        # pure pair checking).  Row order follows the
        # missing list, as the scan's did.
        by_norm: dict[str, list[str]] = {}
        for declared in missing:
            norm = missing_norm[declared]
            if norm:
                by_norm.setdefault(norm, []).append(declared)
        for extra in ignored:
            norm = ignored_norm[extra]
            hits = by_norm.get(norm) if norm else None
            if hits:
                scores[extra] = {
                    declared: (2.0, "case-or-separator-only")
                    for declared in hits}
    else:
        ignored_facts = {name: facts(name, ignored_norm[name])
                         for name in ignored}
        # Missing facts ride in a list aligned
        # with the missing indices the candidate
        # scan already walks (compiler166), so
        # the inner loop indexes it instead of
        # looking the declared name up in a dict
        # per pair; the facts are the same.
        missing_facts = [facts(name, missing_norm[name])
                         for name in missing]
        # Length bucketing (compiler147): a similar-spelling
        # pair needs ratio >= 0.8, which needs the lengths
        # within [2/3, 3/2] of each other (the pair scoring's
        # length bound), so pairs outside that window can only
        # score through the case/separator-only rule, whose
        # candidates the normalized-name index names
        # directly.  Candidates are visited in missing-list
        # order, so rows -- and every score in them -- are
        # exactly the all-pairs scan's.
        by_length: dict[int, list[int]] = {}
        by_norm_idx: dict[str, list[int]] = {}
        for idx, declared in enumerate(missing):
            by_length.setdefault(len(declared), []).append(idx)
            norm = missing_norm[declared]
            if norm:
                by_norm_idx.setdefault(norm, []).append(idx)
        lengths = sorted(by_length)
        # Candidate indices per distinct extra length,
        # computed once (glyph names repeat lengths).
        cand_by_len: dict[int, tuple] = {}
        for extra in ignored:
            extra_len = len(extra)
            cand = cand_by_len.get(extra_len)
            if cand is None:
                cand = tuple(sorted(
                    idx for length in lengths
                    if 2 * min(extra_len, length) >=
                    0.8 * (extra_len + length)
                    for idx in by_length[length]))
                cand_by_len[extra_len] = cand
            norm_hits = by_norm_idx.get(
                ignored_norm[extra]) \
                if ignored_norm[extra] else None
            if norm_hits:
                cand = tuple(sorted(set(cand) | set(norm_hits)))
            row = {}
            # The pair scoring is inlined here
            # (compiler167) instead of a score()
            # call per candidate pair, and the
            # extra side's facts are unpacked
            # once per extra instead of per pair;
            # every bound, count, threshold, and
            # score below is the same comparison
            # score() made, in the same order.
            (extra_norm, extra_stripped,
             extra_digit, extra_items,
             extra_counts, extra_distinct,
             extra_len_facts) = ignored_facts[extra]
            for idx in cand:
                declared = missing[idx]
                (declared_norm, declared_stripped,
                 declared_digit, declared_items,
                 declared_counts,
                 declared_distinct,
                 declared_len) = missing_facts[idx]
                if extra_norm and \
                        extra_norm == declared_norm:
                    row[declared] = \
                        (2.0, "case-or-separator-only")
                    continue
                # The shorter length and the
                # total are read once
                # (compiler166) instead of a
                # min() call and a sum per
                # bound; both bounds below are
                # the same comparisons.
                shorter = extra_len_facts \
                    if extra_len_facts < declared_len \
                    else declared_len
                if shorter < 3:
                    continue
                if extra_stripped == \
                        declared_stripped and \
                        (extra_digit or declared_digit):
                    continue
                total = extra_len_facts + declared_len
                if 2 * shorter < 0.8 * total:
                    continue
                if extra_distinct <= declared_distinct:
                    small_items = extra_items
                    big_get = declared_counts.get
                else:
                    small_items = declared_items
                    big_get = extra_counts.get
                matches = 0
                for ch, count in small_items:
                    other = big_get(ch, 0)
                    matches += count \
                        if count < other else other
                if 2.0 * matches / total < 0.8:
                    continue
                ratio = difflib.SequenceMatcher(
                    None, extra, declared).ratio()
                if ratio < 0.8:
                    continue
                row[declared] = \
                    (ratio, "similar-spelling")
            if row:
                scores[extra] = row

    def unique_best(row: dict):
        """The sole highest-scored key, or None on a tie.

        One pass tracking the best score, its key, and
        whether it tied (compiler150), where max() plus
        the winners list walked the row twice and built
        the tie list; the result, ties included, is the
        same.  An empty row still raises, as max() did.
        """
        best = None
        winner = None
        tied = False
        for key, value in row.items():
            score_value = value[0]
            if best is None or score_value > best:
                best = score_value
                winner = key
                tied = False
            elif score_value == best:
                tied = True
        if best is None:
            raise ValueError(
                "max() arg is an empty sequence")
        return None if tied else winner

    # Reverse index declared -> {extra: score}, built
    # once (compiler142): rebuilding the rival set by
    # scanning every score row per suggestion was the
    # second quadratic term at CJK scale, after the pair
    # scan above.  unique_best only tests for a sole
    # maximum, so the identical rival sets give the
    # identical suggestions.
    rivals_by_declared: dict[str, dict[str, tuple]] = {}
    for extra, row in scores.items():
        for declared, paired in row.items():
            rivals_by_declared.setdefault(declared, {})[
                extra] = paired
    suggestions = []
    for extra in ignored:
        row = scores.get(extra)
        if not row:
            continue
        declared = unique_best(row)
        if declared is None:
            continue
        # The declared glyph must also pick this extra item
        # uniquely; two extras tied for one missing glyph
        # (spac and pace for space) suggest neither.
        if unique_best(rivals_by_declared[declared]) != extra:
            continue
        suggestions.append({
            "ignored_glyph": extra,
            "missing_glyph": declared,
            "match": row[declared][1],
        })
    return suggestions


@functools.lru_cache(maxsize=512)
def _glyph_name_suggestions_cached(ignored: tuple,
                                   missing: tuple) -> tuple:
    return tuple(
        (item["ignored_glyph"], item["missing_glyph"],
         item["match"])
        for item in _glyph_name_suggestions_uncached(
            list(ignored), list(missing)))


def _glyph_name_suggestions(ignored, missing) -> list[dict]:
    """_glyph_name_suggestions_uncached, memoized for
    bounded name lists (compiler176).

    The pairing is a pure function of the two name
    lists, and the same ignored/missing pair is asked
    for again across the JSON summary, the text note,
    and repeated loads of the same outline; the
    pair scan and its difflib ratios are the
    expensive part.  Only a list/tuple of at most
    256 short string names per side (16384
    characters in total) touches the bounded cache,
    so arbitrary user names cannot grow it without
    limit; anything else keeps the plain computation.
    The cached form is immutable triples and each
    call rebuilds fresh dicts, so a caller mutating
    a returned suggestion cannot poison later calls.
    Every returned pairing is the same computation
    as before.
    """
    if type(ignored) in (list, tuple) and \
            type(missing) in (list, tuple) and \
            len(ignored) <= 256 and len(missing) <= 256 and \
            all(type(name) is str and len(name) <= 128
                for name in ignored) and \
            all(type(name) is str and len(name) <= 128
                for name in missing) and \
            sum(len(name) for name in ignored) + \
            sum(len(name) for name in missing) <= 16384:
        return [{"ignored_glyph": extra,
                 "missing_glyph": declared,
                 "match": match}
                for extra, declared, match in
                _glyph_name_suggestions_cached(
                    tuple(ignored), tuple(missing))]
    return _glyph_name_suggestions_uncached(ignored, missing)


def _outline_note_lines(summary: dict) -> list[str]:
    """Text-form ignored/missing outline glyphs (compiler132).

    The JSON summary has carried outline.ignored_glyphs /
    missing_glyphs since compiler131, but text output showed
    neither: a mistyped extra item (spcae for space) was
    invisible on success, and on TH071 the missing list had to
    be discovered one compile at a time.  Empty lists produce
    no lines, so normal text output is unchanged.
    compiler136 adds the ignored/missing correspondence
    (see _glyph_name_suggestions) as a further note line;
    the JSON form carries it as
    outline.glyph_name_suggestions.
    """
    outline = summary.get("outline") or {}
    lines = []
    ignored = outline.get("ignored_glyphs") or []
    if ignored:
        lines.append(
            "note: ignored outline item(s) for undeclared "
            f"glyph(s): {_name_list(ignored, 'ignored_glyphs')} "
            "(spec 1.1.2(4); check for a mistyped glyph name)")
    missing = outline.get("missing_glyphs") or []
    if missing:
        lines.append(
            "note: declared glyph(s) with no outline item: "
            f"{_name_list(missing, 'missing_glyphs')} "
            "(add an item for each, or \"contours\": [] for a "
            "blank glyph)")
    suggestions = outline.get("glyph_name_suggestions") or \
        _glyph_name_suggestions(ignored, missing)
    if suggestions:
        # Only the first ten pairs are shown, so
        # build only those (compiler162): a
        # CJK-scale outline can carry thousands of
        # suggestions, and formatting every pair
        # only to slice ten off cost more than the
        # rest of the note.  The shown pairs, the
        # remainder count, and the line are the
        # same.
        pairs = [f"'{item['ignored_glyph']}' -> "
                 f"'{item['missing_glyph']}'"
                 for item in suggestions[:10]]
        shown = ", ".join(pairs)
        if len(suggestions) > 10:
            shown += (f", and {len(suggestions) - 10} more "
                      "(full list: JSON summary outline."
                      "glyph_name_suggestions)")
        lines.append(
            f"note: possible rename(s): {shown} (the ignored "
            "item may be the missing declared glyph under a "
            "mistyped name; suggestion only, nothing was "
            "renamed)")
    return lines


def _output_warning(out_path) -> str | None:
    """Warning for a misleading font-container output name.

    TrueSharp always writes TrueType (glyf) bytes; an .otf
    name silently implied CFF-flavoured OpenType to every
    downstream tool (compiler131 real-use), and .woff/.woff2/
    .ttc/.otc names likewise imply a container/collection
    TrueSharp does not write (compiler132 handoff).  The
    bytes, the exit code (0), and the file itself are
    unchanged -- only the silence ends.  Other extensions
    keep their existing unchecked behavior.
    """
    if out_path is None:
        return None
    if str(out_path) == "-":
        # "-o -" is the stdout spelling in other tools; here
        # it writes a file literally named "-" in the cwd
        # (stdout carries the summary), which silently
        # stranded the font where nobody looks for it
        # (compiler143).  Bytes/exit code unchanged; an
        # explicit "./-" path is intentional and silent.
        return ("output path - is a file literally named "
                "'-' in the current directory, not stdout; "
                "give a .ttf path unless that name is "
                "intentional")
    suffix = Path(out_path).suffix.lower()
    implied = {
        ".otf": "CFF-flavoured OpenType",
        ".woff": "a WOFF container",
        ".woff2": "a WOFF2 container",
        ".ttc": "a TrueType Collection",
        ".otc": "an OpenType Collection",
    }.get(suffix)
    if implied is None:
        return None
    article = "an" if suffix in (".otf", ".otc") else "a"
    return (f"output path {out_path} ends in {suffix}, but "
            "TrueSharp writes TrueType (glyf) bytes, not "
            f"{implied}; the file is a TrueType "
            f"font under {article} {suffix} name (rename to .ttf "
            f"unless the {suffix} name is intentional)")


def _inert_cli_flag_warnings(cli_flags: dict, profile: str,
                             components: dict,
                             effective_mode: str,
                             list_references: bool,
                             effective_format: str = "text") \
        -> list[str]:
    """Warnings for CLI options that cannot take effect.

    compiler133 warned about inert [modify] *config* settings
    under an explicit standalone profile, but the same
    Modify-only options given as CLI flags (--mode,
    --selector-band, --stab-host-time,
    --allow-checksum-mismatch, --auto-remove-referencing-
    glyphs, including their --no-... / 'none' forms) were
    silently dropped whenever the effective profile was
    Standalone -- explicit or auto (compiler133 handoff).
    A CLI flag is per-run intent, unlike a shared config
    file, so it warns under auto too; config-sourced values
    keep the compiler133 rule and are not re-warned here
    (``cli_flags`` is the pre-merge snapshot, where None
    means "not given on the CLI"; False is the explicit
    --no-... / --selector-band none form).  --input-font and
    --list-references under Standalone, and the outline
    options under Modify, are already usage errors and need
    no warning.  One Modify-side case is the same class:
    --auto-remove-referencing-glyphs only removes anything
    when glyph instructions are replaced and the run is not
    a --list-references listing (which deliberately never
    removes), so giving it under keep-append/keep or with
    --list-references warns instead of silently doing
    nothing.  compiler135 adds the remaining CLI-given
    combinations of the same class that are not deliberate
    silence: --quiet under the JSON format (quiet suppresses
    only the text success summary; the JSON summary is
    always emitted), --check with --list-references (the
    listing already writes no output and determines the
    exit code), and --mode when [modify.components]
    overrides fpgm/prep/cvt/glyph_instr -- every component
    mode --mode would default (gasp never follows --mode),
    so the CLI value cannot move anything despite CLI
    normally winning over config.  Config-sourced quiet /
    check / mode in the same combinations stay silent
    (shared config, as above), as do the deliberate cases:
    -o under --check/--list-references, negation forms
    (--no-... / --selector-band none, whose intent is
    satisfied or which override a config value), and
    conditional options (--verbose, --stab-host-time,
    --allow-checksum-mismatch, --selector-band) whose
    condition simply did not arise.  Warnings never change
    acceptance, exit codes, or generated bytes.
    """
    warnings = []
    if profile == "standalone":
        named = []
        if cli_flags.get("mode") is not None:
            named.append("--mode")
        allow = cli_flags.get("allow_checksum_mismatch")
        if allow is not None:
            named.append("--allow-checksum-mismatch" if allow
                         else "--no-allow-checksum-mismatch")
        if cli_flags.get("selector_band") is not None:
            named.append("--selector-band")
        if cli_flags.get("stab_host_time") is not None:
            named.append("--stab-host-time")
        auto_remove = cli_flags.get(
            "auto_remove_referencing_glyphs")
        if auto_remove is not None:
            named.append(
                "--auto-remove-referencing-glyphs" if auto_remove
                else "--no-auto-remove-referencing-glyphs")
        if named:
            warning = (
                f"CLI option(s) {', '.join(named)} have no "
                "effect under the standalone profile "
                "(Modify-only; no input font is read")
            if "--selector-band" in named:
                warning += (" and the Standalone selector band "
                            "is fixed at 20 funits")
            warning += ("). Give --input-font to run Modify, "
                        "or drop the option(s) if Standalone "
                        "is intended")
            warnings.append(warning)
    if profile == "modify":
        if cli_flags.get("auto_remove_referencing_glyphs"):
            glyph_instr = (components or {}).get(
                "glyph_instr", effective_mode)
            reasons = []
            if glyph_instr != "replace":
                reasons.append(
                    f"glyph instructions are {glyph_instr}, "
                    "not replace")
            if list_references:
                reasons.append(
                    "--list-references only lists references "
                    "and never removes them")
            if reasons:
                warnings.append(
                    "CLI option "
                    "--auto-remove-referencing-glyphs has no "
                    "effect in this run ("
                    + "; ".join(reasons)
                    + "); no referencing glyph instructions "
                    "will be removed automatically")
        mode_components = ("fpgm", "prep", "cvt", "glyph_instr")
        if cli_flags.get("mode") is not None and all(
                key in (components or {})
                for key in mode_components):
            overrides = ", ".join(
                f"{key}={components[key]}"
                for key in mode_components)
            warnings.append(
                f"CLI option --mode {cli_flags['mode']} has "
                "no effect in this run ([modify.components] "
                f"overrides {overrides} -- every component "
                "mode --mode would default, and gasp does "
                "not follow --mode); change or remove the "
                "component override(s) if --mode is intended")
    if cli_flags.get("quiet") and effective_format == "json":
        warnings.append(
            "CLI option --quiet has no effect with "
            "--format json (quiet suppresses only the text "
            "success summary; the JSON summary is always "
            "emitted)")
    if cli_flags.get("check") and list_references:
        warnings.append(
            "CLI option --check has no additional effect "
            "with --list-references (--list-references "
            "already writes no output and determines the "
            "exit code)")
    return warnings


def _explain(catalog, code: str, line_text: str = "",
             detail: str = "", references=None,
             target_gids=None, column=None, source: str = "",
             line=None, band_text: str = "",
             note_text: str = "",
             context_hint: str = "") -> list[str]:
    """Message-body + hint lines (omitted when the code is unknown)."""
    info = catalog.describe(code)
    lines = []
    if info["message"]:
        lines.append(f"  説明: {info['message']}")
    if info["hint"]:
        lines.append(f"  修正提案: {info['hint']}")
    if references:
        lines.append("  具体策: "
                     + _references_hint(references, target_gids))
        return lines
    ctx = diag_catalog.contextual_hint(code, line_text, detail,
                                       column=column, source=source,
                                       line=line)
    if not ctx:
        # compiler139: floor-division shapes the display layer
        # relocates beyond diag_catalog's current tail test
        # carry the same hint text, derived there (see
        # _floor_div_comment_position); an existing contextual
        # hint still wins.
        ctx = context_hint
    if ctx:
        lines.append(f"  具体策: {ctx}")
    if band_text:
        lines.append(f"  実測: {band_text}")
    if note_text:
        lines.append(f"  注記: {note_text}")
    return lines


def _diag_entry(catalog, code: str, severity: str, phase=None,
                line=None, column=None, detail=None,
                line_text: str = "", references=None,
                target_gids=None, source: str = "",
                band_note=None, note_text: str = "",
                conflict_note=None, position_override=None,
                context_hint: str = "") -> dict:
    info = catalog.describe(code)
    entry = {"code": code, "name": info["name"], "severity": severity}
    if phase is not None:
        entry["phase"] = phase
    if position_override is not None:
        # Display position moved to the cause (compiler137:
        # a `//` floor-division lookalike reported on the
        # following line); the parser's own position stays
        # available as reported_line/reported_column, and
        # the contextual hint below is still derived from
        # the original line/column.
        entry["line"] = position_override[0]
        entry["column"] = position_override[1]
        entry["reported_line"] = position_override[2]
        entry["reported_column"] = position_override[3]
    elif line is not None:
        entry["line"] = line
        entry["column"] = column
    entry["message"] = info["message"] or None
    entry["hint"] = info["hint"] or None
    if detail:
        entry["detail"] = detail
    if references:
        entry["references"] = references
        entry["reference_count"] = len(references)
        counts = _reference_counts(references, target_gids)
        entry["glyph_reference_count"] = \
            counts["glyph_reference_count"]
        entry["removable_reference_count"] = \
            counts["removable_reference_count"]
        entry["not_removable_reference_count"] = \
            counts["not_removable_reference_count"]
        entry["target_gids"] = list(target_gids or [])
        removable = [r["gid"] for r in references if r.get("removable")]
        entry["glyphs_snippet"] = _glyphs_snippet(
            list(target_gids or []) + removable)
        entry["context_hint"] = _references_hint(
            references, target_gids)
        return entry
    ctx = diag_catalog.contextual_hint(code, line_text, detail or "",
                                       column=column, source=source,
                                       line=line)
    if not ctx:
        ctx = context_hint  # compiler139, see _explain
    if ctx:
        entry["context_hint"] = ctx
    if band_note:
        entry["selector_band"] = band_note
    if conflict_note:
        entry["constraint_conflict"] = conflict_note
    if note_text:
        entry["cli_note"] = note_text
    return entry


_LINE_COL_CACHE: tuple | None = None


def _line_col(src: str, byte_pos: int) -> tuple[int, int, str]:
    """1-based line/col (col in characters) + source line for a byte offset.

    The encoded bytes and split lines are cached for the
    most recent source (compiler141): a many-diagnostic run
    re-encoded and re-split the whole source per diagnostic,
    and decoded the whole prefix to count its newlines.
    Counting/rfinding newline bytes in C and decoding only
    the current line's prefix gives the identical
    (line, col, text), including the splitlines() text
    selection.  One entry only, keyed by identity, so at
    most one source is retained.  Diagnostics arrive in
    (mostly) increasing position order, so the last
    (pos, line, line_start) is kept in the cache and a
    forward position counts only the newlines since it
    instead of rescanning the whole prefix per diagnostic
    (compiler144); a backward position takes the original
    full count.  Result is identical either way.
    """
    global _LINE_COL_CACHE
    cache = _LINE_COL_CACHE
    if cache is None or cache[0] is not src:
        cache = (src, src.encode("utf-8", errors="replace"),
                 src.splitlines(), [0, 1, 0])
        _LINE_COL_CACHE = cache
    _src, raw, lines, last = cache
    byte_pos = max(0, min(byte_pos, len(raw)))
    if byte_pos >= last[0]:
        seg = raw[last[0]:byte_pos]
        line = last[1] + seg.count(b"\n")
        nl = seg.rfind(b"\n")
        line_start = last[0] + nl + 1 if nl >= 0 else last[2]
    else:
        line = raw.count(b"\n", 0, byte_pos) + 1
        line_start = raw.rfind(b"\n", 0, byte_pos) + 1
    last[0], last[1], last[2] = byte_pos, line, line_start
    col = len(raw[line_start:byte_pos].decode(
        "utf-8", errors="replace")) + 1
    text = lines[line - 1] if 0 < line <= len(lines) else ""
    return line, col, text


_CARET_WIDTHS: dict = {}


def _caret_line(text: str, col: int) -> str:
    """Caret under column ``col`` of the indented source line.

    Column counts characters, but the terminal counts cells:
    a tab-indented line or a Japanese comment before the error
    used to shift the caret left of the token it points at
    (compiler131 real-use).  ASCII lines render byte-for-byte
    as before; the JSON line/column fields are unchanged.
    """
    prefix = text[:max(col - 1, 0)]
    if prefix.isascii() and "\t" not in prefix:
        # No tab to expand and no combining/wide character
        # in ASCII, so every character is one cell -- the
        # per-character unicodedata walk below, at C speed
        # for the long ASCII line a minified source gives
        # (compiler146).  Result is identical.
        return " " * (2 + len(prefix)) + "^"
    import unicodedata
    width = 2  # the two-space indent of the source line
    # A character's cell width is fixed for the process,
    # and a source's diagnostics repeat its characters;
    # cache widths (bounded, so a source of nothing but
    # distinct characters cannot grow it without limit)
    # instead of two unicodedata calls per character per
    # diagnostic (compiler149).  The tab width depends on
    # the running column and is never cached.
    for ch in prefix:
        if ch == "\t":
            width += 8 - (width % 8)
            continue
        try:
            width += _CARET_WIDTHS[ch]
        except KeyError:
            cell = 0 if unicodedata.combining(ch) else \
                2 if unicodedata.east_asian_width(ch) \
                in ("W", "F") else 1
            if len(_CARET_WIDTHS) < 4096:
                _CARET_WIDTHS[ch] = cell
            width += cell
    return " " * width + "^"


def _format_diag(src_name: str, src: str, d, catalog,
                 band_text: str = "", note_text: str = "",
                 position=None, display_position=None,
                 context_hint: str = "") -> str:
    sev = "warning" if getattr(d, "is_warning", False) else "error"
    label = f"{d.code} {catalog.describe(d.code)['name']}".strip()
    # position: a caller-computed _line_col result for d.pos.
    # _line_col encodes/decodes/splits the whole source, and
    # the standalone loop used to pay it three times per
    # diagnostic (twice itself, once here) (compiler134).
    line, col, text = position if position is not None else \
        _line_col(src, getattr(d, "pos", 0) or 0)
    # display_position (compiler137): header, source line,
    # and caret point at the cause, while the explanation
    # (contextual hint) is still derived from the parser's
    # reported position above.
    d_line, d_col, d_text = display_position \
        if display_position is not None else (line, col, text)
    out = [f"{src_name}:{d_line}:{d_col}: {sev}: {label} "
           f"[{d.phase}]"]
    if d_text.strip():
        out.append(f"  {d_text.rstrip()}")
        out.append(_caret_line(d_text, d_col))
    out.extend(_explain(catalog, d.code, text, column=col,
                        source=src, line=line, band_text=band_text,
                        note_text=note_text,
                        context_hint=context_hint))
    return "\n".join(out)


_SOURCE_DIAG_RE = re.compile(r"^ソース診断 (TH\d{3}) \(pos=(\d+)\)$")


def _source_diag_pos(exc, code: str, msg: str) -> int | None:
    """Source byte offset carried by a Modify-route diagnostic.

    The Modify route collapses a source diagnostic (syntax, name,
    type, geometry, ...) into a ModifyError whose message is
    ``ソース診断 THxxx (pos=N)`` (modify/source.py); an explicit
    ``pos`` attribute, when present, wins.  Recovering N lets the
    CLI show the same file:line:column + caret + contextual hint
    as the standalone route instead of a bare byte offset the
    user has to count by hand (compiler130 real-use check: every
    Modify source error, from a selector typo to serif TH067,
    lost its position this way).  Anything else returns None and
    keeps the existing rendering byte-for-byte.
    """
    pos = getattr(exc, "pos", None)
    if isinstance(pos, int) and not isinstance(pos, bool) and pos >= 0:
        return pos
    m = _SOURCE_DIAG_RE.match(msg or "")
    if m and m.group(1) == code:
        return int(m.group(2))
    return None


_FLOOR_DIV_TAIL_TOKEN_RE = re.compile(
    r"\s*(?:(0x[0-9a-fA-F]+|\d+(?:\.\d+)?)"
    r"|([A-Za-z_][A-Za-z0-9_]*)"
    r"|(==|!=|<=|>=|&&|\|\||<<|>>"
    r"|[-+*/%.,;()\[\]{}=<>!~&|^]))")


def _floor_div_expr_tail(tail: str) -> bool:
    """Whole comment tail is a swallowed code tail (compiler139).

    Accepts exactly ``[=] expr closers* ; closers*`` or,
    without the semicolon, ``[=] expr closers+`` (also
    ``[=] expr closers+ {`` for a condition whose block
    opens on the same line), where expr is a strict
    expression over the language's own operators
    (identifiers, numbers with an optional unit/member
    suffix, calls, indexes, member access, parentheses,
    unary ``- ! ~``, ``+ - * / %``, shifts, bitwise,
    comparison and logical operators) and closers are
    ``}`` / ``)`` / ``]``.  A comma-separated continuation
    (an argument list, ``max(7 // y, 3); }``) is accepted
    only when a closer follows it, so a prose enumeration
    (``7 // y, z; }``) stays unrelocated.  The semicolon
    form is the expression right-hand side compiler138
    left unrelocated (``7 // y + 1; }``, ``7 // f(y); }``):
    the whole tail being code-shaped, with no prose word
    sequence, is what makes it uniquely identifiable, the
    same criterion as compiler138's ``7 // y; }`` (so a
    bare identifier before ``);`` / ``];`` relocates like
    ``y; }``).  The semicolon-less form additionally
    requires a closer and a compound expression, a numeric
    operand, or the compound-assignment ``=``
    (``7 // y + 1 }``, ``7 // 2 }`` at EOF, ``x //= 2 }``,
    ``if (7 // y > 1) {``); a bare identifier plus closer
    (``7 // y }``, ``7 // TODO }``, ``max(3, 7 // y)``,
    ``if (7 // y) {``) is still indistinguishable from a
    prose note and stays unrelocated, as does a bare tail
    with no closer at EOF (``7 // 2``).  Anything else --
    quotes, a ternary (not in the language), consecutive
    operands, a trailing operator, extra semicolons -- is
    rejected.  compiler140 widens the operator set,
    closers-before-semicolon, comma continuation and the
    condition-opener ending under the same whole-tail
    criterion; the bare-identifier and bare-EOF shapes
    remain a mis-relocation tolerance decision, not made
    here.
    """
    if not tail or len(tail) > 200:
        return False
    # Cheap necessary conditions (compiler143): every
    # accepted tail contains a semicolon, a closer, or a
    # condition opener; no accepted tail contains a
    # quote (the token grammar has none) or two operands
    # in a row (the expression grammar has no
    # juxtaposition).  Prose comments usually fail one
    # of these in C-speed scans, where tokenizing and
    # parsing each one dominated the extension's scan
    # of a large commented source.  Result identical.
    if not re.search(r"[;})\]{]", tail) \
            or '"' in tail or "'" in tail \
            or re.search(r"(?:[A-Za-z_]\w*|\d+(?:\.\d+)?)"
                         r"\s+(?:[A-Za-z_]\w*|\d)", tail):
        return False
    tokens = []
    pos = 0
    while pos < len(tail):
        if not tail[pos:].strip():
            break
        m = _FLOOR_DIV_TAIL_TOKEN_RE.match(tail, pos)
        if not m:
            return False
        pos = m.end()
        if m.group(1) is not None:
            tokens.append(("num", m.group(1)))
        elif m.group(2) is not None:
            tokens.append(("ident", m.group(2)))
        else:
            tokens.append((m.group(3), m.group(3)))
    if not tokens or len(tokens) > 64:
        return False
    index = 0

    def peek():
        return tokens[index][0] if index < len(tokens) else None

    def take(kind=None):
        nonlocal index
        if index < len(tokens) and (kind is None
                                    or tokens[index][0] == kind):
            index += 1
            return True
        return False

    # Each parse returns (compound, simple) or None: compound
    # marks an operator/call/index/member/parenthesised
    # expression, simple is "ident"/"num" for a bare operand
    # (unary minus and a numeric unit suffix keep it simple).
    def parse_expr():
        left = parse_term()
        if left is None:
            return None
        while peek() in ("+", "-", "<<", ">>", "<", "<=",
                         ">", ">=", "==", "!=", "&", "|",
                         "^", "&&", "||"):
            take()
            if parse_term() is None:
                return None
            left = (True, None)
        return left

    def parse_term():
        left = parse_factor()
        if left is None:
            return None
        while peek() in ("*", "/", "%"):
            take()
            if parse_factor() is None:
                return None
            left = (True, None)
        return left

    def parse_factor():
        if take("-"):
            return parse_factor()
        if peek() in ("!", "~"):
            take()
            if parse_factor() is None:
                return None
            return (True, None)
        return parse_primary()

    def parse_primary():
        if take("num"):
            simple = "num"
            if peek() == ".":
                take()
                if not take("ident"):
                    return None
            return (False, simple)
        if take("("):
            if parse_expr() is None or not take(")"):
                return None
            result = (True, None)
        elif take("ident"):
            result = (False, "ident")
        else:
            return None
        while True:
            if peek() == ".":
                take()
                if not take("ident"):
                    return None
                result = (True, None)
            elif peek() == "(":
                take()
                if peek() != ")":
                    if parse_expr() is None:
                        return None
                    while take(","):
                        if parse_expr() is None:
                            return None
                if not take(")"):
                    return None
                result = (True, None)
            elif peek() == "[":
                take()
                if parse_expr() is None or not take("]"):
                    return None
                result = (True, None)
            else:
                return result

    leading_eq = take("=")
    parsed = parse_expr()
    if parsed is None:
        return False
    compound, simple = parsed
    comma = False
    while take(","):
        comma = True
        if parse_expr() is None:
            return False
        compound = True
    # Closers may be followed by a further operator or
    # argument continuation ((7 // y) > 1; }, max((7 // y),
    # 3); }); each round must consume an operator/comma and
    # an expression, and `closers` ends as the last round's
    # closer count for the terminator tests below.
    closers = 0
    while True:
        closers = 0
        brace = False
        while peek() in ("}", ")", "]"):
            brace = brace or peek() == "}"
            take()
            closers += 1
        if closers >= 1 and not brace and peek() in (
                "+", "-", "*", "/", "%", "<<", ">>", "<",
                "<=", ">", ">=", "==", "!=", "&", "|", "^",
                "&&", "||", ","):
            comma = comma or peek() == ","
            take()
            if parse_expr() is None:
                return False
            compound = True
            continue
        break
    if take(";"):
        while peek() in ("}", ")", "]"):
            take()
        return index == len(tokens) and (not comma
                                         or closers >= 1)
    if peek() == "{":
        take()
        return (index == len(tokens) and closers >= 1
                and not comma
                and (compound or leading_eq
                     or simple == "num"))
    return (index == len(tokens) and closers >= 1
            and (compound or leading_eq or simple == "num"))


def _floor_div_extended_position(src: str, line: int, col: int):
    """compiler139 extension of the ``//`` cause position.

    diag_catalog.floor_div_comment_position owns every guard
    except the comment-tail shape (string/block-comment
    masking, candidate token, following-line and EOF report
    shapes); its tail test still accepts only a single
    operand.  Rather than duplicating those guards here
    while diag_catalog.py is being edited by another system
    this round, a tail accepted by _floor_div_expr_tail is
    re-checked by substituting the canonical accepted tail
    ``y; }`` on that one line and asking diag_catalog: the
    guards then fire exactly as for compiler138's shape,
    and the contextual hint is derived there from the same
    substituted source, so hint and relocation stay in
    step.  The proper home for the wider tail grammar is
    diag_catalog.floor_div_comment_position itself; when it
    moves there, this bridge and the hint override in
    _explain/_diag_entry can be deleted.  Preceding lines
    are tried before the reported line so a following-line
    report keeps pointing at the earlier ``//``; at most
    four grammar-accepted candidates are checked.
    """
    # Reuse _line_col's cached split (compiler142): the
    # caller has just computed the reported line through
    # it, so the cache holds this source; re-splitting a
    # large source per TH001 was pure repetition.  The
    # list is only read (canonical copies it below).
    cache = _LINE_COL_CACHE
    lines = cache[2] if cache is not None \
        and cache[0] is src else src.splitlines()
    if line < 1 or line > len(lines):
        return None
    attempts = 0
    for cand in list(range(line - 1, 0, -1)) + [line]:
        text = lines[cand - 1]
        idx = text.find("//")
        if idx < 0 or not _floor_div_expr_tail(text[idx + 2:]):
            continue
        attempts += 1
        if attempts > 4:
            break
        canonical = list(lines)
        canonical[cand - 1] = text[:idx + 2] + " y; }"
        canonical_src = "\n".join(canonical)
        found = diag_catalog.floor_div_comment_position(
            canonical_src, line, col)
        if found is not None and found[0] == cand \
                and found[1] == idx + 1:
            hint = diag_catalog.contextual_hint(
                "TH001", "", "", column=col,
                source=canonical_src, line=line)
            return cand, idx + 1, text, hint or ""
    return None


def _floor_div_prev_is_prose(lines: list, line: int) -> bool:
    """True when no preceding line can be the ``//`` cause.

    compiler143: diag_catalog now masks only near the
    reported line, but the extension below still scans
    every preceding line and tail-parses every ``//``
    comment in it -- on a large prose-commented source
    that scan, not the masking, dominated TH001 display
    (~66ms at 150KB, measured).  The extension can only
    succeed on the nearest preceding code line (its
    canonical re-check returns that line or the reported
    one; any other candidate is rejected by the
    found-line check) or on the reported line itself.
    When the source has no block comment anywhere, that
    nearest line is identifiable from raw text alone:
    blank and ``//``-only lines are never code lines,
    and the first other line is the nearest code line
    exactly (a string-only line still counts, through
    diag_catalog's has-string side).  Its first
    code-context ``//`` is found by skipping string
    literals the way the mask does; if it carries none,
    neither test can fire on it; the caller has already
    excluded the reported-line (EOF) shape.
    compiler178 F2: the tail shape no longer decides, so
    any code-context ``//`` on that nearest line is a
    possible cause and returns False (diag_catalog's
    unfinished-before-``//`` guards decide).  A ``/*``
    anywhere up to that line
    could put it inside a block comment, so that --
    and anything else less certain -- returns False
    and the full tests run as before.
    """
    for cand in range(line - 1, 0, -1):
        text = lines[cand - 1]
        stripped = text.strip()
        if not stripped or stripped.startswith("//"):
            continue
        if any("/*" in ln for ln in lines[:cand]):
            return False
        idx = -1
        i = 0
        while True:
            sl = text.find("//", i)
            if sl < 0:
                break
            dq = text.find('"', i)
            if dq < 0 or sl < dq:
                idx = sl
                break
            j = dq + 1
            while j < len(text) and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            if j >= len(text):
                break  # unterminated string masks the rest
            i = j + 1
        if idx < 0:
            return True
        return False
    return True


def _floor_div_comment_position(src: str, code: str, pos):
    """Cause position for a `//` floor-division lookalike.

    compiler136 handoff: `7 // 2` / `x //= 2` is a line
    comment here, so the rest of the line (including the
    `;` and `}`) is swallowed and the parser reports
    TH001 at the first token of a following line (or, at
    end of file, at the last code token before the `//`).
    When the shape is unambiguous enough, return
    ((line, column, text), note, hint) naming the `//`
    itself; the caller keeps the parser's reported
    position in the note (text) and in JSON
    reported_line/reported_column.  Diagnostic code,
    semantics, and exit code are untouched.  hint is empty
    except for the compiler139 extension below, whose
    shapes diag_catalog's contextual hint does not cover
    yet.

    The conservative shape test itself lives in
    diag_catalog.floor_div_comment_position so the
    contextual hint and this relocation fire under exactly
    the same conditions (compiler138: the hint previously
    searched all preceding raw text and also fired for a
    `//2` inside a string/block comment or an unrelated
    error after a continuation).  compiler138 also extends
    the test, within uniquely identifiable shapes only, to
    an identifier right-hand side whose whole comment text
    is the swallowed tail (`7 // y; }`) and to the EOF
    report whose comment tail is exactly `operand;` plus
    closing brackets; prose comments stay unrelocated.
    compiler139 extends the tail, within the same
    whole-tail-is-code criterion, to an expression
    right-hand side (`7 // y + 1; }`, call/index/member
    forms) and to a semicolon-less tail ending in a closer
    when the expression is compound, numeric, or a
    compound assignment (`7 // y + 1 }`, EOF `7 // 2 }`);
    a bare identifier without semicolon (`7 // y }`) and a
    bare EOF tail with no closer (`7 // 2`) remain
    prose-ambiguous and stay unrelocated.  compiler140
    widens the same whole-tail criterion to comparison /
    logical / bitwise / shift operators, closers before
    the semicolon (`max(3, 7 // y + 1); }`), an argument
    comma continuation with a closer, and a condition
    opener ending (`if (7 // y > 1) {`).  See
    _floor_div_extended_position for why the extension
    lives here this round.  compiler178 F2 supersedes the
    tail-shape criterion above: diag_catalog now relocates
    whenever the code before the ``//`` is unfinished,
    whatever the tail (operator, compound-assignment, or
    prose), while a completed statement before the ``//``
    still does not relocate.  The extension below is then
    redundant but harmless.
    """
    try:
        if code != "TH001" or not isinstance(pos, int) \
                or isinstance(pos, bool) or pos < 0:
            return None
        if "//" not in src:
            # Neither diag_catalog's criterion nor the
            # extension below can fire without a // line
            # somewhere, but both scan the whole source
            # (masking every line) before concluding so;
            # on a large comment-free source that was
            # ~50ms per TH001 for a foregone None
            # (compiler142).  Result identical.
            return None
        line, col, _text = _line_col(src, pos)
        cache = _LINE_COL_CACHE
        lines = cache[2] if cache is not None \
            and cache[0] is src else src.splitlines()
        if line > len(lines):
            return None
        if "//" not in _text[col:]:
            # No code-context // can start after the
            # reported column on this line, so the EOF
            # shape (candidate on the reported line) and
            # an extension candidate on it are both out
            # (compiler143).  What remains is the
            # following-line shape, which needs a
            # whitespace-only prefix and a // on a
            # preceding line; a mid-line report, a source
            # whose comments all sit after the error, and
            # a nearest preceding line with only a prose
            # comment are each a foregone None that used
            # to pay the extension's whole-prefix scan.
            # Result identical in each case.
            if _text[:col - 1].strip():
                return None
            if not any("//" in ln
                       for ln in lines[:line - 1]):
                return None
            if _floor_div_prev_is_prose(lines, line):
                return None
        found = diag_catalog.floor_div_comment_position(
            src, line, col)
        hint = ""
        if found is None:
            extended = _floor_div_extended_position(
                src, line, col)
            if extended is None:
                return None
            prev, c_col, prev_text, hint = extended
        else:
            prev, c_col, prev_text = found
        note = (f"診断位置は原因の `//`（{prev}行目）へ"
                f"寄せました（パーサの報告位置は{line}行目"
                f"{col}列目です）。`//` は行コメントで"
                "床除算・複合代入ではないため、行の残りが"
                "コメント化しています。除算は `/`、"
                "複合代入は `x /= 2;` と書いてください。")
        return (prev, c_col, prev_text), note, hint
    except Exception:
        return None


def _similar_path_hint(path_text: str) -> str:
    """' (did you mean ...?)' for a mistyped file name, else ''.

    A one-character typo in a source / input-font / outline /
    config path used to end at a bare "not found" even when
    the intended file sits in the same directory
    (examples/hello.tshrp, DejaVuSans.tff) (compiler134).
    Only a close name in the same directory is suggested
    (cutoff 0.8, so a merely same-extension name is not);
    an existing path, an unreadable directory, and an
    unrelated name keep the existing message byte-for-byte.
    This runs on error paths only.
    """
    try:
        path = Path(path_text)
        name = path.name
        if not name:
            return ""
        parent = path.parent
        entries = os.listdir(parent if str(parent) else ".")
        if name in entries or len(entries) > 50000:
            return ""
        import difflib
        # Length prefilter (compiler146): a ratio of 0.8
        # needs real_quick_ratio 2*min/(len sum) >= 0.8,
        # i.e. the entry length within [2/3, 3/2] of the
        # name's; entries outside cannot reach the cutoff
        # and need no SequenceMatcher in a large directory.
        # Order and result are unchanged.
        size = len(name)
        entries = [entry for entry in entries
                   if (2 * size + 2) // 3 <= len(entry)
                   <= (3 * size) // 2]
        close = difflib.get_close_matches(name, entries, n=1,
                                          cutoff=0.8)
        if not close:
            return ""
        suggested = str(parent / close[0]) \
            if str(parent) not in ("", ".") else close[0]
        return f" (did you mean {suggested!r}?)"
    except Exception:
        return ""


def _not_found_message(kind: str, path_text: str) -> str:
    """Not-found vs not-a-file wording for an input path.

    A directory (or FIFO/device/dangling link) given where a
    file is required is not "not found"; saying so sent users
    looking for a missing file that was in front of them.
    A genuinely missing path keeps the established
    "<kind> not found: <path>" wording, plus a similar-name
    suggestion when one is close (see _similar_path_hint).
    """
    if os.path.lexists(path_text):
        if os.path.isdir(path_text):
            # The common case behind "is not a file" is a
            # directory picked instead of the file inside
            # it; naming that saves a round trip
            # (compiler142).  A symlink to a directory
            # counts as the directory it points at here.
            return (f"{kind} is not a file: {path_text} "
                    "(it is a directory; give the file "
                    "itself, not its directory)")
        return f"{kind} is not a file: {path_text}"
    return (f"{kind} not found: {path_text}"
            + _similar_path_hint(path_text))


def _output_rejection(path: Path) -> str | None:
    """Why an existing output path must not be replaced, or None.

    A directory or a special file (FIFO, socket, device) at the
    output path is a usage/IO error, never something the atomic
    replace may silently destroy (compiler116 residual A: -o on a
    directory used to surface as internal error exit 3, and -o on
    a FIFO/device was silently replaced).  A symbolic link is not
    rejected: os.replace replaces the link itself, which is the
    established behavior for links to directories and dangling
    links.  A missing path, and any lstat failure (parent is a
    regular file, name too long, ...), is left to the write
    itself, whose OSError the caller maps to exit 2.
    """
    try:
        mode = os.lstat(path).st_mode
    except OSError:
        return None
    if stat.S_ISLNK(mode) or stat.S_ISREG(mode):
        return None
    if stat.S_ISDIR(mode):
        return f"output path is a directory: {path}"
    return f"output path is not a regular file: {path}"


def _file_kind_name(head: bytes) -> str | None:
    """Kind name for a recognizable non-source file, else None.

    A font/PNG/ZIP passed as the source (or as --input-font)
    drew a bare UTF-8 decode error or an sfnt-version dump
    that never said what the file actually is (compiler141).
    Error paths only; acceptance and exit codes unchanged.
    """
    if head.startswith((b"\xff\xfe", b"\xfe\xff")):
        return "UTF-16/32 text"
    # An alphabetic magic can also start a text line
    # (true = ..., MZ = ...); only call it a binary when
    # the next byte cannot continue such a line.
    def _magic(magic: bytes) -> bool:
        if not head.startswith(magic):
            return False
        nxt = head[len(magic):len(magic) + 1]
        return not (nxt.isalnum() or nxt in b"_ \t=")
    if head[:4] in (b"\x00\x01\x00\x00", b"OTTO",
                    b"ttcf", b"wOFF", b"wOF2") or any(
            _magic(tag) for tag in (b"true", b"typ1")):
        return "a font binary"
    for magic, kind in (
            (b"\x89PNG", "a PNG image"),
            (b"\xff\xd8\xff", "a JPEG image"),
            (b"GIF87a", "a GIF image"),
            (b"GIF89a", "a GIF image"),
            (b"%PDF-", "a PDF"),
            (b"PK\x03\x04", "a ZIP archive"),
            (b"\x1f\x8b", "a gzip archive"),
            (b"7z\xbc\xaf\x27\x1c", "a 7z archive"),
            (b"Rar!", "a RAR archive"),
            (b"\x7fELF", "an ELF executable"),
            (b"MZ", "a Windows executable")):
        if _magic(magic):
            return kind
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "a WebP image"
    return None


def _source_wrong_file_note(src: str) -> str | None:
    """Note when the source text is really another input kind.

    An outline JSON or a config TOML passed as the source
    failed TH001 at its first token with no sign that the
    file belongs to --outline-json / --config instead
    (compiler141).  Only strong shapes are named, and only
    as a note on the existing diagnostic: code, position,
    and exit code are unchanged.
    """
    head = src[:4096]
    stripped = head.lstrip("\ufeff \t\r\n")
    if stripped.startswith("{") and '"unitsPerEm"' in head \
            and '"glyphs"' in head:
        return ("this looks like outline JSON, not a "
                "TrueSharp source; pass it to --outline-json "
                "together with a .tsharp source")
    if stripped.startswith("<"):
        return ("this looks like XML/SVG/HTML text, not a "
                "TrueSharp source (.tsharp/.trs)")
    if "glyph(" not in head and re.search(
            r"(?m)^\s*(?:\[modify(?:\.components)?\]"
            r"|\[\[modify\.glyphs\]\]"
            r"|(?:profile|format|check|quiet|verbose|output"
            r"|outline_json|outline_font)\s*=)", head):
        return ("this looks like a config TOML, not a "
                "TrueSharp source; pass it to --config "
                "together with a .tsharp source")
    return None


def _huge_int_placeholder(value) -> str | None:
    """Placeholder for an int too large to render, else None.

    A config [[modify.glyphs]] gid written in hex/octal/binary
    can parse yet exceed Python's int-string conversion limit,
    so neither repr() (the Modify TH071 message) nor json.dumps
    (the summary's config_glyphs echo) can render it
    (compiler125 residual, compiler126).  Ordinary ints return
    None and keep their exact existing rendering everywhere.
    """
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    try:
        str(value)
    except ValueError:
        return f"<int with {value.bit_length()} bits>"
    return None


def _summary_config_glyphs(config_glyphs) -> list:
    """config_glyphs as echoed in the JSON summary, never raising.

    Only an unrenderable gid (see _huge_int_placeholder) is
    replaced, by the same placeholder cli_config uses in config
    error messages; the list passed to Modify is untouched, and
    ordinary entries are echoed byte-for-byte as before.
    """
    # Fast path (compiler148): a placeholder can only arise
    # for a gid whose decimal form exceeds the int-string
    # conversion limit, i.e. bit_length above roughly
    # limit*log2(10); 3*limit is safely below that bound
    # (2**(3*limit) < 10**limit), so a list whose gids all
    # fit echoes as a plain copy.  Anything larger (or a
    # limit of 0, which disables the conversion cap and so
    # the placeholder) keeps the exact loop below.
    limit = sys.get_int_max_str_digits() \
        if hasattr(sys, "get_int_max_str_digits") else 4300
    if not limit or all(
            type(entry.get("gid")) is not int
            or entry["gid"].bit_length() <= 3 * limit
            for entry in config_glyphs):
        return list(config_glyphs)
    echoed = []
    for entry in config_glyphs:
        placeholder = _huge_int_placeholder(entry.get("gid"))
        if placeholder is None:
            echoed.append(entry)
        else:
            echoed.append({**entry, "gid": placeholder})
    return echoed


def _instruction_estimate_summary(report) -> dict | None:
    """Compact CLI view of the per-execution-unit instruction
    estimate (F5, compiler179).

    The full per-unit table stays in the internal API report;
    the CLI summary carries the worst unit, the over-cap /
    risk-over-cap / upper-unknown unit names (capped lists with
    counts, so a many-glyph Modify run stays readable), and the
    explicit no-completion-guarantee flag.  Warnings TH238 /
    TH239 themselves travel as ordinary diagnostics and never
    change the exit code.
    """
    if not isinstance(report, dict) or not report.get("units"):
        return None
    def capped(names):
        names = list(names or [])
        return names[:20], len(names)
    over, over_n = capped(report.get("over_cap_units"))
    risk, risk_n = capped(report.get("risk_over_cap_units"))
    unknown, unknown_n = capped(report.get("unknown_units"))
    worst = report.get("worst_unit")
    worst_est = (report.get("units") or {}).get(worst) or {}
    return {
        "cap": report.get("cap"),
        "worst_unit": worst,
        "worst_known": report.get("worst_known"),
        "worst_known_risk": report.get("worst_known_risk"),
        "worst_unknown": list(worst_est.get("unknown") or []),
        "over_cap_units": over,
        "over_cap_count": over_n,
        "risk_over_cap_units": risk,
        "risk_over_cap_count": risk_n,
        "unknown_units": unknown,
        "unknown_count": unknown_n,
        "all_glyphs_once_known":
            report.get("all_glyphs_once_known"),
        "completion_guaranteed": False,
    }


def _summary_path(path: Path) -> str:
    """Resolved path for the JSON summary, never raising.

    The config file was found readable, so resolve() normally
    succeeds and the field is its absolute path as before; a
    path that stops resolving (symlink loop swapped in, ...)
    must not replace the report itself with a traceback
    (compiler125).
    """
    try:
        return str(path.resolve())
    except (OSError, RuntimeError, ValueError):
        return str(path)


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.chmod(tmp, 0o644)
        # Re-check just before the replace: the path may have
        # become a directory/special file since the caller's
        # pre-check (the Modify route writes inside modify_proto
        # and has no such hook; see the compiler116 report).
        rejection = _output_rejection(path)
        if rejection is not None:
            raise OSError(errno.EISDIR
                          if os.path.isdir(path)
                          and not os.path.islink(path)
                          else errno.EINVAL,
                          rejection, str(path))
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _selector_band_uncached(text: str):
    """int, or False for 'none' (explicitly clear a config value)."""
    if text.lower() == "none":
        return False
    try:
        return int(text, 10)
    except ValueError:
        # Name the fix for the recognizable spellings
        # (compiler138), as the config side does for a
        # quoted/float selector_band; acceptance is
        # unchanged (still a usage error, exit 2).
        hint = ""
        stripped = text.strip()
        if re.fullmatch(r"[+-]?\d+\.0+", stripped):
            hint = (f"; write {int(float(stripped))} without "
                    "a decimal point")
        elif re.fullmatch(r"[+-]?\d*\.\d+", stripped):
            hint = "; it must be a whole number of funits"
        elif re.fullmatch(r"[+-]?0[xX][0-9A-Fa-f]+", stripped):
            hint = (f"; write {int(stripped, 16)} in decimal")
        elif re.fullmatch(r"[+-]?\d{1,3}(?:,\d{3})+", stripped):
            # "1,000": the config side names the separator
            # slip for a quoted selector_band; the CLI value
            # drew the bare message (compiler141).
            hint = (f"; write "
                    f"{int(stripped.replace(',', ''))} "
                    "without separators")
        elif re.fullmatch(r"[+-]?0[bB][01]+", stripped):
            hint = (f"; write {int(stripped, 2)} in decimal")
        elif re.fullmatch(r"[+-]?0[oO][0-7]+", stripped):
            hint = (f"; write {int(stripped, 8)} in decimal")
        elif re.fullmatch(r"[+-]?0[xX][0-9A-Fa-f]*"
                          r"|[+-]?0[bB][0-9]*"
                          r"|[+-]?0[oO][0-9]*", stripped):
            # An incomplete/invalid radix literal (0x,
            # 0b2, 0o8) drew the bare text, and 0x was
            # misread as a multiplier x (compiler151).
            hint = ("; write the band in decimal, e.g. 20, "
                    "or 'none'")
        elif re.fullmatch(
                r"[+-]?\d+\s*(?:px|pt|funits?|units?|fu)",
                stripped, re.IGNORECASE):
            # pt joins px/funits/units, as the config side
            # already names it (compiler146); fu is the
            # funits abbreviation and drew the bare text
            # (compiler148).
            number = re.match(r"[+-]?\d+", stripped).group(0)
            hint = f"; write {number} without the unit"
        elif re.fullmatch(
                r"[+-]?\d+\s*(?:font-units?|design-units?)",
                stripped, re.IGNORECASE):
            # font-units/design-units are funits under
            # another name (compiler152), so the number
            # is suggested back, as for funits itself.
            number = re.match(r"[+-]?\d+", stripped).group(0)
            hint = f"; write {number} without the unit"
        elif re.fullmatch(
                r"[+-]?\d+\s*(?:em|rem|ex|ch|mm|cm|in|pc"
                r"|vh|vw|vmin|vmax|svw|svh|q|cap|ic|lh|rlh)",
                stripped, re.IGNORECASE):
            # A relative/physical/viewport unit is not a
            # funit count (an em at UPEM 2048 is 2048 of
            # them), so name the unit instead of suggesting
            # the number (compiler146 em; compiler147 the
            # other CSS units, which drew the bare text).
            unit = re.search(r"[A-Za-z]+$", stripped).group(0)
            hint = (f"; it is a count of funits, not {unit} "
                    "-- give an integer or 'none'")
        elif re.fullmatch(r"[+-]?\d+[eE][+-]?\d+", stripped):
            # Scientific notation from a spreadsheet/exporter
            # (compiler147): name the plain integer when the
            # value is whole, never round a fractional one.
            value = float(stripped)
            hint = (f"; write {int(value)} without an exponent"
                    if value.is_integer()
                    and abs(value) < 1e15 else
                    "; it must be a whole number of funits")
        elif re.fullmatch(
                r"[+-]?\d+\s*(?:deg|rad|grad|turn|s|ms|hz"
                r"|dpi|dppx|fr|khz|mhz|ghz|min|sec|msec|us"
                r"|ns|kg|lb|oz|km|ft|yd|mi|ml|db|rpm|fps"
                r"|h|g|m|l|x"
                # compiler151: container/viewport CSS
                # units, spelled-out time units, data
                # sizes, and count nouns drew the bare
                # message.
                r"|cqi|cqw|cqh|dvh|dvw|lvh|lvw|svmin|svmax"
                r"|lvmin|lvmax|dvmin|dvmax|pixels?|points?"
                r"|seconds?|minutes?|hours?|bytes?|bits?"
                r"|kb|mb|gb|tb|ppem|dpcm|chars?|glyphs?"
                r"|contours?"
                # compiler152: logical viewport/container
                # units, permil/ppm, typographic units,
                # and upem/units-per-em drew the bare
                # message.
                r"|cqmin|cqmax|svb|svi|dvb|dvi|lvb|lvi"
                r"|permil|ppm|pica|cicero|didot|twip|emu"
                # compiler153: logical viewport vb/vi,
                # container cqb, root-relative rcap/rch/
                # rex/ric, and binary data sizes drew
                # the bare message.
                r"|upem|units-per-em|vb|vi|cqb|rcap|rch"
                r"|rex|ric|kib|mib|gib|tib"
                # compiler154: larger data sizes,
                # angle and typographic units drew
                # the bare message.
                r"|pb|eb|pib|eib|kbit|mbit|gbit|gon"
                r"|arcmin|arcsec|agate|ligne|en"
                # compiler155: larger data sizes and
                # ratio/length/volume/temperature/
                # electrical units drew the bare
                # message.
                r"|zb|yb|zib|yib|tbit|pbit|ppb|ppt|nm|um|angstrom|micron|gal|pint|quart|celsius|kelvin|volt|amp|watt|joule|newton|pascal|hertz|cps|wpm|rev"
                # compiler156: spelled-out and
                # further data/ratio/length/area/
                # volume/temperature/electrical/
                # mass/time/angle units likewise.
                r"|ebit|zbit|ybit|permille|bps|fermi|parsec|lightyear|furlong|league|thou|acre|hectare|liter|fahrenheit|rankine|ohm|farad|tesla|lumen|lux|candela|tonne|fortnight|decade|radian|degree|kilogram|pound|ounce|microsecond|nanosecond|arcminute|arcsecond|steradian"
                # compiler157: binary-data,
                # spelled-out data/rate/length/
                # volume/mass/electrical/time/
                # angle/frequency units likewise.
                r"|kibibit|mebibit|gibibit|tebibit|pebibit|exbibit|kilobyte|megabyte|gigabyte|terabyte|petabyte|exabyte|kbps|mbps|gbps|nanometer|micrometer|millimeter|centimeter|decimeter|kilometer|picometer|milliliter|centiliter|deciliter|kiloliter|milligram|microgram|millivolt|kilovolt|milliamp|kilowatt|megawatt|picosecond|femtosecond|milliradian|kilohertz"
                # compiler158: further binary/spelled-out
                # data, length, volume, mass, electrical,
                # time, and frequency units likewise.
                r"|zebibit|yobibit|kilobit|megabit|gigabit|terabit|petabit|exabit|femtometer|attometer|megameter|gigameter|microliter|nanoliter|picoliter|megaliter|nanogram|picogram|megagram|centigram|decigram|nanovolt|microvolt|megavolt|microamp|nanoamp|milliwatt|microwatt|gigawatt|millisecond|centisecond|decisecond|megahertz|gigahertz|millihertz|microhertz"
                # compiler159: further binary-data,
                # rate, length, volume, mass,
                # electrical, time, and frequency
                # units likewise.
                r"|zebibyte|yobibyte|exbibyte|pebibyte|tebibyte|gibibyte|mebibyte|kibibyte|tbps|pbps|zeptometer|yoctometer|terameter|petameter|hectoliter|decaliter|zeptoliter|yoctoliter|hectogram|decagram|femtogram|attogram|gigavolt|teravolt|picoamp|kiloamp|megaamp|kiloohm|megaohm|milliohm|attosecond|zeptosecond|terahertz|petahertz|nanohertz|picohertz"
                # compiler160: further spelled-out
                # data, rate, length, volume, mass,
                # electrical, time, and frequency
                # units likewise.
                r"|zettabyte|yottabyte|ronnabyte|quettabyte|zettabit|yottabit|ronnabit|quettabit|ebps|zbps|exameter|zettameter|yottameter|decameter|hectometer|exaliter|zettaliter|yottaliter|exagram|zettagram|yottagram|exavolt|zettavolt|yottavolt|femtoamp|attoamp|gigaamp|teraamp|gigaohm|teraohm|exasecond|zettasecond|yottasecond|exahertz|zettahertz|yottahertz"
                # compiler161: further data, rate,
                # mass, power, time, frequency,
                # volume, energy, pressure, amount,
                # electrical, and speed units
                # likewise.
                r"|nibble|baud|ybps|qbps|rbps|gigagram|picowatt|nanowatt|terawatt|kilosecond|megasecond|gigasecond|femtohertz|femtoliter|gallon|stone|calorie|kilocalorie|kilojoule|kilopascal|mole|microfarad|nanofarad|picofarad|henry|millihenry|weber|siemens|becquerel|sievert|katal|ampere|decibel|diopter|kph|knot"
                # compiler162: further length, volume,
                # energy, viscosity, magnetic, radiation,
                # luminance, power, mass, area, and time
                # units likewise.
                r"|fathom|chain|rod|cubit|barrel|bushel|peck|tablespoon|teaspoon|hogshead|erg|dyne|poise|stokes|gauss|maxwell|oersted|curie|roentgen|stilb|lambert|horsepower|therm|carat|grain|dram|scruple|slug|quintal|barn|dunam|rood|lustrum|millennium|century|shake"
                # compiler163: further length, volume,
                # mass, and area units likewise.
                r"|ell|span|hand|digit|palm|pace|verst|arshin|sazhen|firkin|kilderkin|puncheon|tierce|minim|drachm|pennyweight|pood|zolotnik|oka|tola|seer|maund|catty|tael|picul|momme|kwan|donum|feddan|jerib|stremma|plethron|tsubo|cho|tan|bu"
                # compiler164: further length, volume,
                # mass, area, and time units likewise.
                r"|parasang|schoenus|stadion|orgyia|daktylos|amphora|metretes|choinix|cotyla|cyathus|sextarius|congius|modius|artaba|ephah|seah|omer|kor|lethek|talent|shekel|gerah|bekah|pim|obol|stater|aroura|iugerum|actus|clima|indiction|olympiad|saeculum|aeon|yuga|kalpa"
                # compiler165: further length, volume,
                # mass, area, and coin units likewise.
                r"|shaku|ken|jo|ri|rin|go|sho|to|koku|monme|cun|chi|zhang|jin|liang|mu|qing|angula|hasta|yojana|kos|gaz|bigha|katha|wa|sen|yot|rai|ngan|mina|drachma|denarius|solidus|ducat|florin|thaler"
                # compiler166: further coin, mass,
                # and length units likewise.
                r"|guilder|peseta|lira|tetradrachm|aureus|sestertius|quadrans|dupondius|follis|hyperpyron|asper|akce|piastre|sequin|doubloon|escudo|ruble|kopek|groschen|kreuzer|heller|pfennig|farthing|guinea|shilling|sovereign|mithqal|dirham|dinar|qirat|ratl|farsakh|klafter|toise|vara|legua"
                # compiler167/168/169/170/171/172: further currency
                # units likewise.
                r"|franc|mark|krone|krona|zloty|forint|lev|leu|kuna|tolar|litas|lats|kroon|lek|denar|som|tenge|manat|lari|riel|kip|kyat|taka|rupee|peso|sol|bolivar|guarani|quetzal|lempira|cordoba|balboa|dong|baht|ringgit|rupiah|dollar|euro|yen|yuan|won|cent|penny|pence|hryvnia|rial|riyal|agora|haler|filler|bani|stotinka|lipa|para|deni|qindar|tetri|tyiyn|somoni|afghani|ngultrum|paisa|poisha|satang|centavo|centimo|centime|rappen|ore|eyrir|aurar|tugrik|grosz|pesewa|tambala|ngwee|thebe|lisente|butut|khoums|millime|kurus|qapik|luma|tiyn|tiyin|diram|pul|pya|att|hao|xu|fen|jiao|jeon|mongo|kopiyka|chetrum|centesimo|ban|halala|fils|baisa|kobo|senti|santim|penni|santims|chhertum|iraimbilanja|avo|avos|qirsh|millieme|chon|kopeyka|grosze|agorot|qindarka|dena|lepta|lepton|fening|stotinki|centavos|centimos|centimes|paisas|satangs|fillers|lipe|pare|tetrebi|qapiks|lumas|dirams|pyas|fens|jeons|kopiykas|chetrums|centesimos|halalas|kobos|francs|zlotys|forints|leva|lei|kunas|tolars|lati|krooni|denari|soms|manats|riels|kyats|takas|rupees|pesos|soles|guaranis|lempiras|cordobas|balboas|dongs|bahts|ringgits|rupiahs|dollars|euros|yuans|wons|cents|pennies|hryvnias|rials|riyals|quetzales|marks|kroner|kronor|leke|denars|kips|laris|tugriks|ngultrums|afghanis|somonis|drams|bitcoins|satoshis|ethers|gwei|wei|lamports|dogecoins|litecoins|dinars|dirhams|shillings|pounds|rubles|kopecks|guilders|pesetas|liras|florins|ducats|thalers|escudos|doubloons|sequins|piastres|groats|farthings|halfpennies|sovereigns|guineas|crowns|nobles|testons|kreuzers|hellers|pfennigs|batzen|millibits|microbits|finneys|lovelaces|stroops|plancks|solanas|cardanos|ripples|algos|drops|motes|shannons|szabos|gweis|satoshi|bitcoin|ether|litecoin|dogecoin|kopeck|angels|ducatoons|moidores|obols|drachmae|tetradrachms|denarii|sestertii|aurei|solidi|tremisses|sceattas|groat|halfpenny|crown|noble|teston|millibit|microbit|finney|lovelace|stroop|planck|solana|cardano|ripple|drop|mote|shannon|szabo|angel|quadrantes|dupondii|folles|hyperpyra|aspers|akces|mithqals|qirats|tremissis|sceat|daric|siglos|cistophorus|victoriatus|quinarius|semissis|siliqua|miliaresion|histamenon|aspron|basilicon|stavraton|tornese|gigliato|carlino|augustalis|genovino|zecchino|scudo|doppia|pistole|napoleon|marengo|vreneli|krugerrand|britannia|libertad|onza|condor|talents|shekels|staters|drachmas|gerahs|bezant|nomisma|tetarteron|trachy|miliarense|nummus|semis|triens|sextans|uncia|antoninianus|argenteus|croeseid|denier|gros|blanc|liard|maille|obole|ryal|merk|bodle|plack|bawbee|turner|fiorino|ducato|soldo|denaro|quattrino|baiocco|paolo|giulio|testone|real|doblon)",
                stripped, re.IGNORECASE):
            # Angle/time/frequency/resolution units
            # (compiler149): not a funit count either, and
            # the number must not be suggested back.
            # compiler150: the prefixed/longer spellings
            # (khz/min/sec/msec/us/ns), mass/length/volume
            # units, db/rpm/fps, the one-letter h/g/m/l,
            # and a multiplier x drew the bare message.
            # The unit is what follows the number, not
            # the trailing letters: units-per-em would
            # otherwise be named as em (compiler152).
            unit = re.sub(r"^[+-]?\d+\s*", "", stripped)
            hint = (f"; it is a count of funits, not {unit} "
                    "-- give an integer or 'none'")
        elif re.fullmatch(r"[+-]?\d+\s*/\s*\d+", stripped):
            # A fraction (compiler150) drew the bare
            # message; the band is one integer width, and
            # the quotient is not suggested back (it need
            # not be whole, and need not be the width
            # meant).
            hint = ("; it is one integer width in funits, "
                    "not a fraction -- give an integer or "
                    "'none'")
        elif re.fullmatch(r"\d+\s*-\s*\d+", stripped):
            hint = ("; it is one integer width in funits, "
                    "not a range -- give an integer or "
                    "'none'")
        elif re.fullmatch(r"[+-]?\d+\s*:\s*\d+", stripped):
            hint = ("; it is one integer width in funits, "
                    "not a ratio -- give an integer or "
                    "'none'")
        elif stripped.lower() == "zero":
            hint = "; write 0 for a zero-width band"
        elif stripped.lower() in ("true", "false", "yes",
                                  "no", "on"):
            # A boolean word for a numeric band
            # (compiler149) drew the bare message; the
            # band is a width, and 'none'/'off' above
            # already name the clearing spellings.
            hint = ("; the band is an integer width in "
                    "funits, or 'none' for the default "
                    "band -- not a boolean")
        elif re.fullmatch(r"[+-]?\d+%", stripped):
            # A percentage of what is unknowable, so name
            # the unit instead of suggesting the number
            # (compiler145).
            hint = ("; it is a count of funits, not a "
                    "percentage -- give an integer or 'none'")
        elif re.fullmatch(
                r"[+-]?\d+\.\d+\s*(?:px|pt|em|rem|%|"
                r"funits?|units?|fu|vh|vw|vmin|vmax|mm"
                r"|cm|in|pc|ex|ch|q|cap|ic|lh|rlh|svw"
                r"|svh|vb|vi"
                # compiler154: a decimal with a
                # container/root/data/angle/time
                # unit likewise.
                r"|cqi|cqw|cqh|cqb|cqmin|cqmax|rcap"
                r"|rch|rex|ric|kib|mib|gib|tib|svmin"
                r"|svmax|deg|rad|s|ms"
                # compiler155: a decimal with one of
                # the units above likewise.
                r"|zb|yb|zib|yib|tbit|pbit|ppb|ppt|nm|um|angstrom|micron|gal|pint|quart|celsius|kelvin|volt|amp|watt|joule|newton|pascal|hertz|cps|wpm|rev"
                # compiler156: spelled-out and
                # further data/ratio/length/area/
                # volume/temperature/electrical/
                # mass/time/angle units likewise.
                r"|ebit|zbit|ybit|permille|bps|fermi|parsec|lightyear|furlong|league|thou|acre|hectare|liter|fahrenheit|rankine|ohm|farad|tesla|lumen|lux|candela|tonne|fortnight|decade|radian|degree|kilogram|pound|ounce|microsecond|nanosecond|arcminute|arcsecond|steradian"
                # compiler157: binary-data,
                # spelled-out data/rate/length/
                # volume/mass/electrical/time/
                # angle/frequency units likewise.
                r"|kibibit|mebibit|gibibit|tebibit|pebibit|exbibit|kilobyte|megabyte|gigabyte|terabyte|petabyte|exabyte|kbps|mbps|gbps|nanometer|micrometer|millimeter|centimeter|decimeter|kilometer|picometer|milliliter|centiliter|deciliter|kiloliter|milligram|microgram|millivolt|kilovolt|milliamp|kilowatt|megawatt|picosecond|femtosecond|milliradian|kilohertz"
                # compiler158: further binary/spelled-out
                # data, length, volume, mass, electrical,
                # time, and frequency units likewise.
                r"|zebibit|yobibit|kilobit|megabit|gigabit|terabit|petabit|exabit|femtometer|attometer|megameter|gigameter|microliter|nanoliter|picoliter|megaliter|nanogram|picogram|megagram|centigram|decigram|nanovolt|microvolt|megavolt|microamp|nanoamp|milliwatt|microwatt|gigawatt|millisecond|centisecond|decisecond|megahertz|gigahertz|millihertz|microhertz"
                # compiler159: further binary-data,
                # rate, length, volume, mass,
                # electrical, time, and frequency
                # units likewise.
                r"|zebibyte|yobibyte|exbibyte|pebibyte|tebibyte|gibibyte|mebibyte|kibibyte|tbps|pbps|zeptometer|yoctometer|terameter|petameter|hectoliter|decaliter|zeptoliter|yoctoliter|hectogram|decagram|femtogram|attogram|gigavolt|teravolt|picoamp|kiloamp|megaamp|kiloohm|megaohm|milliohm|attosecond|zeptosecond|terahertz|petahertz|nanohertz|picohertz"
                # compiler160: further spelled-out
                # data, rate, length, volume, mass,
                # electrical, time, and frequency
                # units likewise.
                r"|zettabyte|yottabyte|ronnabyte|quettabyte|zettabit|yottabit|ronnabit|quettabit|ebps|zbps|exameter|zettameter|yottameter|decameter|hectometer|exaliter|zettaliter|yottaliter|exagram|zettagram|yottagram|exavolt|zettavolt|yottavolt|femtoamp|attoamp|gigaamp|teraamp|gigaohm|teraohm|exasecond|zettasecond|yottasecond|exahertz|zettahertz|yottahertz"
                # compiler161: further data, rate,
                # mass, power, time, frequency,
                # volume, energy, pressure, amount,
                # electrical, and speed units
                # likewise.
                r"|nibble|baud|ybps|qbps|rbps|gigagram|picowatt|nanowatt|terawatt|kilosecond|megasecond|gigasecond|femtohertz|femtoliter|gallon|stone|calorie|kilocalorie|kilojoule|kilopascal|mole|microfarad|nanofarad|picofarad|henry|millihenry|weber|siemens|becquerel|sievert|katal|ampere|decibel|diopter|kph|knot"
                # compiler162: further length, volume,
                # energy, viscosity, magnetic, radiation,
                # luminance, power, mass, area, and time
                # units likewise.
                r"|fathom|chain|rod|cubit|barrel|bushel|peck|tablespoon|teaspoon|hogshead|erg|dyne|poise|stokes|gauss|maxwell|oersted|curie|roentgen|stilb|lambert|horsepower|therm|carat|grain|dram|scruple|slug|quintal|barn|dunam|rood|lustrum|millennium|century|shake"
                # compiler163: further length, volume,
                # mass, and area units likewise.
                r"|ell|span|hand|digit|palm|pace|verst|arshin|sazhen|firkin|kilderkin|puncheon|tierce|minim|drachm|pennyweight|pood|zolotnik|oka|tola|seer|maund|catty|tael|picul|momme|kwan|donum|feddan|jerib|stremma|plethron|tsubo|cho|tan|bu"
                # compiler164: further length, volume,
                # mass, area, and time units likewise.
                r"|parasang|schoenus|stadion|orgyia|daktylos|amphora|metretes|choinix|cotyla|cyathus|sextarius|congius|modius|artaba|ephah|seah|omer|kor|lethek|talent|shekel|gerah|bekah|pim|obol|stater|aroura|iugerum|actus|clima|indiction|olympiad|saeculum|aeon|yuga|kalpa"
                # compiler165: further length, volume,
                # mass, area, and coin units likewise.
                r"|shaku|ken|jo|ri|rin|go|sho|to|koku|monme|cun|chi|zhang|jin|liang|mu|qing|angula|hasta|yojana|kos|gaz|bigha|katha|wa|sen|yot|rai|ngan|mina|drachma|denarius|solidus|ducat|florin|thaler"
                # compiler166: further coin, mass,
                # and length units likewise.
                r"|guilder|peseta|lira|tetradrachm|aureus|sestertius|quadrans|dupondius|follis|hyperpyron|asper|akce|piastre|sequin|doubloon|escudo|ruble|kopek|groschen|kreuzer|heller|pfennig|farthing|guinea|shilling|sovereign|mithqal|dirham|dinar|qirat|ratl|farsakh|klafter|toise|vara|legua"
                # compiler167/168/169/170/171/172: further currency
                # units likewise.
                r"|franc|mark|krone|krona|zloty|forint|lev|leu|kuna|tolar|litas|lats|kroon|lek|denar|som|tenge|manat|lari|riel|kip|kyat|taka|rupee|peso|sol|bolivar|guarani|quetzal|lempira|cordoba|balboa|dong|baht|ringgit|rupiah|dollar|euro|yen|yuan|won|cent|penny|pence|hryvnia|rial|riyal|agora|haler|filler|bani|stotinka|lipa|para|deni|qindar|tetri|tyiyn|somoni|afghani|ngultrum|paisa|poisha|satang|centavo|centimo|centime|rappen|ore|eyrir|aurar|tugrik|grosz|pesewa|tambala|ngwee|thebe|lisente|butut|khoums|millime|kurus|qapik|luma|tiyn|tiyin|diram|pul|pya|att|hao|xu|fen|jiao|jeon|mongo|kopiyka|chetrum|centesimo|ban|halala|fils|baisa|kobo|senti|santim|penni|santims|chhertum|iraimbilanja|avo|avos|qirsh|millieme|chon|kopeyka|grosze|agorot|qindarka|dena|lepta|lepton|fening|stotinki|centavos|centimos|centimes|paisas|satangs|fillers|lipe|pare|tetrebi|qapiks|lumas|dirams|pyas|fens|jeons|kopiykas|chetrums|centesimos|halalas|kobos|francs|zlotys|forints|leva|lei|kunas|tolars|lati|krooni|denari|soms|manats|riels|kyats|takas|rupees|pesos|soles|guaranis|lempiras|cordobas|balboas|dongs|bahts|ringgits|rupiahs|dollars|euros|yuans|wons|cents|pennies|hryvnias|rials|riyals|quetzales|marks|kroner|kronor|leke|denars|kips|laris|tugriks|ngultrums|afghanis|somonis|drams|bitcoins|satoshis|ethers|gwei|wei|lamports|dogecoins|litecoins|dinars|dirhams|shillings|pounds|rubles|kopecks|guilders|pesetas|liras|florins|ducats|thalers|escudos|doubloons|sequins|piastres|groats|farthings|halfpennies|sovereigns|guineas|crowns|nobles|testons|kreuzers|hellers|pfennigs|batzen|millibits|microbits|finneys|lovelaces|stroops|plancks|solanas|cardanos|ripples|algos|drops|motes|shannons|szabos|gweis|satoshi|bitcoin|ether|litecoin|dogecoin|kopeck|angels|ducatoons|moidores|obols|drachmae|tetradrachms|denarii|sestertii|aurei|solidi|tremisses|sceattas|groat|halfpenny|crown|noble|teston|millibit|microbit|finney|lovelace|stroop|planck|solana|cardano|ripple|drop|mote|shannon|szabo|angel|quadrantes|dupondii|folles|hyperpyra|aspers|akces|mithqals|qirats|tremissis|sceat|daric|siglos|cistophorus|victoriatus|quinarius|semissis|siliqua|miliaresion|histamenon|aspron|basilicon|stavraton|tornese|gigliato|carlino|augustalis|genovino|zecchino|scudo|doppia|pistole|napoleon|marengo|vreneli|krugerrand|britannia|libertad|onza|condor|talents|shekels|staters|drachmas|gerahs|bezant|nomisma|tetarteron|trachy|miliarense|nummus|semis|triens|sextans|uncia|antoninianus|argenteus|croeseid|denier|gros|blanc|liard|maille|obole|ryal|merk|bodle|plack|bawbee|turner|fiorino|ducato|soldo|denaro|quattrino|baiocco|paolo|giulio|testone|real|doblon)", stripped,
                re.IGNORECASE):
            # A decimal with a unit (20.5px, compiler152;
            # 20.5vh and kin, compiler153) drew the bare
            # message; neither the fraction nor the
            # unit is a funit count.
            hint = ("; it must be a whole number of "
                    "funits, without a unit")
        elif re.fullmatch(r"[+-]?\d+\.", stripped):
            # A trailing decimal point (5., compiler152)
            # drew the bare message.
            hint = (f"; write {int(stripped[:-1])} "
                    "without a decimal point")
        elif re.fullmatch(r"[+-]?\d+\s*[‰‱°′″]",
                          stripped):
            # Symbol units (permil/degree/prime,
            # compiler152) drew the bare message; the
            # number is not suggested back.
            hint = ("; it is a count of funits, not a "
                    "symbol unit -- give an integer or "
                    "'none'")
        elif re.fullmatch(r"\d+\s*~\s*\d+", stripped):
            # A tilde range (20~30, compiler152), like
            # the hyphen range above.
            hint = ("; it is one integer width in funits, "
                    "not a range -- give an integer or "
                    "'none'")
        elif re.fullmatch(r"\d{1,3}(?: \d{3})+",
                          stripped):
            # A space thousands separator (1 000,
            # compiler152), like the comma form above.
            hint = (f"; write "
                    f"{int(stripped.replace(' ', ''))} "
                    "without separators")
        elif re.fullmatch(r"\d+,\d{1,2}", stripped):
            # A misplaced comma (1,00, compiler152) is
            # neither a thousands separator nor a whole
            # number; the digits are not suggested back
            # (100 and 1 are both plausible readings).
            hint = ("; it must be a whole number of "
                    "funits, without separators")
        elif re.fullmatch(
                r"[\(\[\{]\s*([+-]?\d+)\s*[\)\]\}]",
                stripped):
            # A bracketed number ((20), compiler153)
            # drew the bare message.
            number = re.search(r"[+-]?\d+", stripped).group(0)
            hint = f"; write {number} without brackets"
        elif re.fullmatch(r"""['"]([+-]?\d+)['"]""",
                          stripped):
            # A quoted number ('20' with the quotes
            # typed, compiler153) drew the bare
            # message.
            number = re.search(r"[+-]?\d+", stripped).group(0)
            hint = f"; write {number} without quotes"
        elif stripped.lower() == "none":
            # Only the surrounding spaces keep this from
            # being the clearing spelling (compiler145).
            hint = "; write none without spaces"
        elif stripped.lower() in ("null", "nil"):
            # The clearing spelling is 'none' (compiler144);
            # null/nil are the same intent in other tools.
            hint = "; give 'none' for the default band"
        elif stripped.lower() == "off":
            # 'off' is ambiguous between the default band
            # and a zero-width one, so name both spellings
            # instead of guessing (compiler144).
            hint = ("; give 'none' for the default band, "
                    "or 0 for a zero-width band")
        elif stripped.lower() in ("default", "auto"):
            # The default band is spelled 'none' on the CLI
            # (it clears a config value back to it); the
            # words for the default itself drew the bare
            # message (compiler143).
            hint = "; give 'none' for the default band"
        elif not stripped:
            hint = "; give an integer or 'none'"
        raise argparse.ArgumentTypeError(
            f"selector-band must be an integer or 'none', "
            f"got {text!r}{hint}")


@functools.lru_cache(maxsize=512)
def _selector_band_cached(text: str):
    try:
        return (True, _selector_band_uncached(text))
    except argparse.ArgumentTypeError as e:
        return (False, str(e))


def _selector_band(text: str):
    """_selector_band_uncached, memoized for strings.

    Memoized (compiler173) through a bounded cache:
    the computation is pure, the same band spelling
    repeats across parses, and the unit-alternation
    regexes are the expensive part.  A non-string
    value keeps the plain computation without
    touching the cache, and the cache is bounded so
    arbitrary user values cannot grow it without
    limit; the returned value and the error message
    are the same computation as before (a fresh
    ArgumentTypeError is raised each time).
    """
    if not isinstance(text, str):
        return _selector_band_uncached(text)
    ok, value = _selector_band_cached(text)
    if ok:
        return value
    raise argparse.ArgumentTypeError(value)


_NEGATIVE_NUMBER = re.compile(r"^-\d+$|^-\d*\.\d+$")


def _scan_argv(argv, parser) -> dict:
    """Best-effort mirror of argparse's view of raw argv.

    argparse reports usage errors (unknown flag, bad choice,
    missing value/source, ...) before main() can shape them, so
    the format in effect has to be read off the raw argv: the
    last CLI --format if one was attempted, else the config
    selection (--config / --no-config / discovery source).
    Abbreviated long options count when they resolve uniquely,
    because argparse accepts them (--form json parses as
    --format json; --c is ambiguous and resolves to nothing).
    Option values are consumed the way argparse consumes them
    (attached, "=", or the next token unless it looks like an
    option; "-" and negative numbers are values), so a value
    that happens to look like a path is not mistaken for the
    source.  Unknown options consume nothing, matching how
    argparse leaves the following token positional.  Tokens
    after "--" are positional.  The whole argv is scanned even
    past the token argparse will reject, as compiler122 did
    for --format (an unknown flag before --format json still
    gets a JSON error).
    """
    long_opts = {}
    short_opts = {}
    for action in parser._actions:
        takes_value = action.nargs != 0
        for opt in action.option_strings:
            if opt.startswith("--"):
                long_opts[opt[2:]] = takes_value
            elif opt.startswith("-") and len(opt) == 2:
                short_opts[opt[1]] = takes_value

    def resolve_long(name):
        if name in long_opts:
            return name
        matches = [key for key in long_opts if key.startswith(name)]
        return matches[0] if len(matches) == 1 else None

    def option_like(tok):
        return tok.startswith("-") and tok != "-" \
            and not _NEGATIVE_NUMBER.match(tok)

    scan = {"format_seen": False, "format": None,
            "config_seen": False, "config": None,
            "no_config": False, "source": None}
    i = 0
    positional_only = False
    while i < len(argv):
        tok = argv[i]
        i += 1
        if positional_only or not option_like(tok):
            if scan["source"] is None:
                scan["source"] = tok
            continue
        if tok == "--":
            positional_only = True
            continue
        if tok.startswith("--"):
            name, eq, val = tok[2:].partition("=")
            resolved = resolve_long(name) if name else None
            if resolved is None:
                continue
            value = None
            if long_opts[resolved]:
                if eq:
                    value = val
                elif i < len(argv) and not option_like(argv[i]):
                    value = argv[i]
                    i += 1
            if resolved == "format":
                scan["format_seen"] = True
                scan["format"] = value
            elif resolved == "config":
                scan["config_seen"] = True
                scan["config"] = value
            elif resolved == "no-config":
                scan["no_config"] = True
            continue
        # Short-option cluster: -q, -oFILE, -o FILE, -qoFILE.
        cluster = tok[1:]
        for j, ch in enumerate(cluster):
            if ch not in short_opts:
                break
            if not short_opts[ch]:
                continue
            rest = cluster[j + 1:]
            if rest.startswith("="):
                rest = rest[1:]
            if not rest and i < len(argv) \
                    and not option_like(argv[i]):
                i += 1  # the option's value, not the source
            break
    return scan


def _parse_error_shape(argv, parser) -> tuple[bool, str | None]:
    """(emit JSON?, config path for the summary) for a parse error.

    The format in effect follows the usual precedence (CLI >
    config > text default).  The config side is its declared
    format (cli_config.declared_format): a TOML-parseable file
    whose top-level format is exactly "json" shapes the error
    even when another key fails semantic validation, because
    the declaration itself is unambiguous and main() shapes
    that config-load error the same way (compiler124; before,
    compiler123 required the whole file to validate, so an
    unknown key beside format = "json" silently demoted both
    the parse error and the config error to text).  A file
    whose declaration is in doubt (TOML syntax error, invalid
    format value, nested format, unreadable) shapes nothing.
    A missing explicit --config, --no-config (alone or combined
    with --config, itself a usage error), and a CLI --format
    attempt of any value therefore keep the stock usage text,
    byte-for-byte.  This runs only when argparse actually
    reports an error, so normal runs and --help/--version never
    read a config file they would not otherwise read.
    """
    scan = _scan_argv(argv, parser)
    if scan["format_seen"]:
        return scan["format"] == "json", None
    if scan["no_config"]:
        return False, None
    try:
        if scan["config_seen"]:
            if not scan["config"]:
                return False, None
            cfg_path = Path(scan["config"])
            if not cfg_path.is_file():
                return False, None
        else:
            starts = [Path.cwd()]
            if scan["source"] and scan["source"] != "-":
                starts.append(Path(scan["source"]).resolve().parent)
            cfg_path = cli_config.discover(*starts)
            if cfg_path is None:
                return False, None
        if cli_config.declared_format(cfg_path) == "json":
            return True, str(cfg_path.resolve())
    except Exception:
        # Shaping must never replace the usage error (exit 2)
        # with an internal error: a config with no unambiguous
        # declaration simply does not shape it, and the real
        # config error surfaces on the next, parseable
        # invocation.
        return False, None
    return False, None


_UNKNOWN_FLAG_HINTS = None


def _unknown_flag_hints():
    """The hint table, built once (compiler151).

    It used to be rebuilt as a dict literal on
    every error; the contents are unchanged.
    """
    global _UNKNOWN_FLAG_HINTS
    if _UNKNOWN_FLAG_HINTS is None:
        _UNKNOWN_FLAG_HINTS = {
        "--json": "for JSON diagnostics write "
                  "--format json",
        "--font": "name the font input meant: "
                  "--input-font (Modify) or "
                  "--outline-font (Standalone "
                  "outline borrowing)",
        "--dry-run": "the validate-only flag is "
                     "--check",
        "--silent": "the closest flag is --quiet "
                    "(it suppresses only the success "
                    "summary; diagnostics still show)",
        "--debug": "the closest flag is --verbose "
                   "(traceback on internal error)",
        "--color": "there is no color option; "
                   "diagnostics are plain text "
                   "(--format json for machine "
                   "consumption)",
        "--colour": "there is no color option; "
                    "diagnostics are plain text "
                    "(--format json for machine "
                    "consumption)",
        "--no-color": "there is no color option to "
                      "turn off; diagnostics are "
                      "already plain text",
        "--strict": "there is no strict flag; "
                    "--check validates and generates "
                    "without writing output",
        "--warnings": "there is no warnings flag; "
                      "--quiet suppresses only the "
                      "success summary, diagnostics "
                      "still show",
        "--source": "the source file is the "
                    "positional argument, not an "
                    "option",
        "--output-file": "the output option is "
                         "-o/--output",
        "--config-file": "the config option is "
                         "--config PATH",
        # Further spellings other tools use
        # (compiler142); edit distance mis-suggests
        # --profile for --infile/--outfile/--file
        # and --check for --checksum, and finds
        # nothing for the rest.
        "--dest": "the output option is -o/--output",
        "--destination": "the output option is "
                         "-o/--output",
        "--target": "the output option is "
                    "-o/--output (target glyphs are "
                    "[[modify.glyphs]] config entries)",
        "--outfile": "the output option is "
                     "-o/--output",
        "--infile": "name the input meant: the source "
                    "file is the positional argument, "
                    "an existing font to hint is "
                    "--input-font (Modify)",
        "--input-file": "name the input meant: the "
                        "source file is the "
                        "positional argument, an "
                        "existing font to hint is "
                        "--input-font (Modify)",
        "--src": "the source file is the positional "
                 "argument, not an option",
        "--file": "the source file is the positional "
                  "argument, not an option",
        "--band": "the selector band option is "
                  "--selector-band FUNITS",
        "--checksum": "the checksum option is "
                      "--allow-checksum-mismatch",
        "--glyphs": "there is no --glyphs option; "
                    "target glyphs are "
                    "[[modify.glyphs]] entries in "
                    "the config file",
        "--components": "there is no --components "
                        "option; component modes are "
                        "[modify.components] entries "
                        "in the config file",
        "--validate": "the validate-only flag is "
                      "--check",
        "--lint": "the validate-only flag is --check",
        "--force": "there is no force flag; the "
                   "output file is always replaced",
        "--overwrite": "there is no overwrite flag; "
                       "the output file is always "
                       "replaced",
        "--backup": "there is no backup flag; the "
                    "input font and source are never "
                    "overwritten, the output file is "
                    "replaced",
        "--jobs": "there is no jobs option; runs are "
                  "single-process",
        "--watch": "there is no watch mode; rerun to "
                   "recompile",
        # compiler143: an output directory (the
        # did-you-mean sent --output-dir to
        # --output), stdin/traceback/settings
        # spellings other tools use.
        "--output-dir": "there is no output-dir "
                        "option; -o/--output gives "
                        "the full output path, "
                        "directory included",
        "--outdir": "there is no output-dir option; "
                    "-o/--output gives the full "
                    "output path, directory "
                    "included",
        "--stdin": "read the source from stdin by "
                   "giving - as the source file",
        "--traceback": "the traceback flag is "
                       "--verbose (traceback on "
                       "internal error)",
        "--settings": "the config option is "
                      "--config PATH",
        # compiler144: --out-file was mis-suggested
        # as --profile, --toml drew the bare text,
        # and the --no-... forms of value options
        # (and of --list-references, which has no
        # negative) were mis-suggested as the
        # positive option the user meant to turn
        # off.
        "--out-file": "the output option is "
                      "-o/--output",
        "--toml": "the config option is "
                  "--config PATH (the config file "
                  "is TOML)",
        "--no-list-references":
            "there is no --no-list-references; "
            "drop --list-references to leave it "
            "off",
        "--no-output": "there is no --no-output; "
                       "the output path is "
                       "-o/--output (default: "
                       "<source-stem>.ttf)",
        "--no-format": "there is no --no-format; "
                       "give --format text or "
                       "--format json",
        "--no-profile": "there is no --no-profile; "
                        "give --profile auto, "
                        "standalone, or modify",
        "--no-input-font":
            "there is no --no-input-font; drop "
            "--input-font (and any [modify] input) "
            "to run Standalone",
        "--no-outline-json":
            "there is no --no-outline-json; drop "
            "--outline-json to use the placeholder "
            "contour",
        "--no-outline-font":
            "there is no --no-outline-font; drop "
            "--outline-font to use the placeholder "
            "contour",
        "--no-mode": "there is no --no-mode; give "
                     "--mode keep-append or "
                     "--mode replace",
        "--no-selector-band":
            "there is no --no-selector-band; "
            "--selector-band none clears a config "
            "value back to the default band",
        "--no-stab-host-time":
            "there is no --no-stab-host-time; "
            "give --stab-host-time forbid or "
            "relocate",
        # compiler145: profile names as flags
        # (--modify was mis-suggested as --mode),
        # --output-format/--input-format (the
        # latter mis-suggested as --input-font),
        # validate/verify spellings (--verify was
        # mis-suggested as --version), help
        # spellings, and settings this CLI does
        # not have (encoding/locale/timeout).
        "--standalone": "the profile option is "
                        "--profile standalone",
        "--modify": "the profile option is "
                    "--profile modify (with "
                    "--input-font)",
        "--modify-mode": "the mode option is "
                         "--mode keep-append|replace",
        "--hint": "hinting an existing font is "
                  "--profile modify with "
                  "--input-font FONT",
        "--output-format": "the diagnostic format "
                           "option is --format "
                           "text|json (-o/--output "
                           "is the output path)",
        "--input-format": "there is no "
                          "--input-format; --format "
                          "text|json is the "
                          "diagnostic format, a font "
                          "input is --input-font "
                          "(Modify) or "
                          "--outline-font "
                          "(Standalone)",
        "--validate-only": "the validate-only flag "
                           "is --check",
        "--verify": "the validate-only flag is "
                    "--check",
        "--usage": "the help flag is --help",
        "--examples": "there is no --examples "
                      "flag; --help lists example "
                      "command lines",
        "--man": "there is no man page flag; "
                 "--help prints the usage",
        "--font-file": "name the font input meant: "
                       "--input-font (Modify) or "
                       "--outline-font (Standalone "
                       "outline borrowing)",
        "--band-width": "the selector band option "
                        "is --selector-band FUNITS",
        "--glyph": "there is no --glyph option; "
                   "target glyphs are "
                   "[[modify.glyphs]] entries in "
                   "the config file",
        "--encoding": "there is no encoding option; "
                      "the source, config, and "
                      "outline JSON are UTF-8",
        "--locale": "there is no locale option; "
                    "diagnostics are not localized",
        "--lang": "there is no language option; "
                  "diagnostics are not localized",
        "--timeout": "there is no timeout option; "
                     "runs are single-process and "
                     "not time-limited",
        # compiler146: optimization/subsetting and
        # naming options other font tools have
        # (bare text), --output-font/--no-write
        # (mis-suggested as --input-font /
        # --no-quiet), mode values as flags (as
        # profile names were in compiler145), and
        # the UPEM/family spellings.
        "--optimize": "there is no --optimize "
                      "option",
        "--optimise": "there is no --optimise "
                      "option",
        "--subset": "there is no --subset option; "
                    "target glyphs are "
                    "[[modify.glyphs]] entries in "
                    "the config file (Modify)",
        "--output-font": "the output option is "
                         "-o/--output",
        "--text": "for text diagnostics write "
                  "--format text (--format json "
                  "is the machine-readable form)",
        "--no-write": "the validate-only flag is "
                      "--check (it writes no "
                      "output file)",
        "--emit": "the output option is "
                  "-o/--output",
        "--in-place": "there is no in-place flag; "
                      "the input font and source "
                      "are never overwritten -- "
                      "give the output path with "
                      "-o/--output",
        "--keep": "the mode option is --mode "
                  "keep-append (per-component "
                  "keep modes are "
                  "[modify.components] entries "
                  "in the config file)",
        "--append": "the mode option is --mode "
                    "keep-append",
        "--replace": "the mode option is --mode "
                     "replace",
        "--upem": "there is no UPEM option; the "
                  "Standalone unitsPerEm is "
                  "fixed at 2048",
        "--units-per-em": "there is no "
                          "units-per-em option; "
                          "the Standalone "
                          "unitsPerEm is fixed "
                          "at 2048",
        "--family": "there is no family option",
        "--name": "there is no name option",
        # compiler147: font-format spellings other
        # tools have (--font-format was mis-suggested
        # as --format, --output-type as --output,
        # the rest drew the bare text), the
        # --font-input/--units/--log-file/--errors/
        # --ignore-checksum mis-suggestions, and
        # absent log/autohint/metadata settings.
        "--font-format": "there is no font-format "
                         "option; the output is "
                         "always TrueType bytes "
                         "(-o/--output is the path, "
                         "--format text|json is "
                         "the diagnostic format)",
        "--output-type": "there is no output-type "
                         "option; the output is "
                         "always TrueType bytes "
                         "(-o/--output is the path)",
        "--flavor": "there is no flavor option; the "
                    "output is always TrueType "
                    "bytes",
        "--flavour": "there is no flavour option; "
                     "the output is always "
                     "TrueType bytes",
        "--ttf": "there is no --ttf flag; the output "
                 "is always TrueType bytes "
                 "(-o/--output is the path)",
        "--otf": "there is no --otf flag; the output "
                 "is always TrueType bytes (an "
                 ".otf output name still gets "
                 "TrueType bytes and warns)",
        "--woff": "there is no --woff flag; the "
                  "output is always TrueType "
                  "bytes (a .woff output name "
                  "still gets TrueType bytes "
                  "and warns)",
        "--woff2": "there is no --woff2 flag; the "
                   "output is always TrueType "
                   "bytes (a .woff2 output name "
                   "still gets TrueType bytes "
                   "and warns)",
        "--variable": "there is no variable-font "
                      "option; the output is a "
                      "static TrueType font",
        "--font-input": "name the font input meant: "
                        "--input-font (Modify) or "
                        "--outline-font "
                        "(Standalone outline "
                        "borrowing)",
        "--units": "there is no --units option; the "
                   "Standalone unitsPerEm is "
                   "fixed at 2048 and the "
                   "selector band is "
                   "--selector-band FUNITS",
        "--log": "there is no log option; "
                 "diagnostics follow --format "
                 "text|json, --quiet suppresses "
                 "only the success summary",
        "--log-level": "there is no log-level "
                       "option; --verbose shows a "
                       "traceback on internal "
                       "error and --quiet "
                       "suppresses only the "
                       "success summary",
        "--log-file": "there is no log-file option; "
                      "diagnostics follow "
                      "--format text|json",
        "--report": "there is no report option; "
                    "the summary follows "
                    "--format text|json",
        "--diagnostics": "there is no diagnostics "
                         "option; the diagnostic "
                         "format is --format "
                         "text|json",
        "--errors": "there is no errors option; "
                    "diagnostics follow --format "
                    "text|json and cannot be "
                    "turned off",
        "--autohint": "there is no autohint flag; "
                      "instructions come from "
                      "the source (Modify hints "
                      "an existing font with "
                      "--input-font)",
        "--hinting": "there is no hinting flag; "
                     "hinting an existing font "
                     "is --profile modify with "
                     "--input-font, and --mode "
                     "keep-append|replace picks "
                     "how existing instructions "
                     "are treated",
        "--no-hinting": "there is no --no-hinting "
                        "flag; existing "
                        "instructions are "
                        "treated per --mode "
                        "keep-append|replace",
        "--drop-hints": "there is no --drop-hints "
                        "flag; --mode replace "
                        "replaces existing "
                        "instructions",
        "--keep-hints": "there is no --keep-hints "
                        "flag; --mode keep-append "
                        "keeps existing "
                        "instructions and "
                        "appends the new ones",
        "--gasp": "there is no --gasp flag; the "
                  "gasp component mode is "
                  "[modify.components] gasp = "
                  "\"keep\"|\"replace\" in the "
                  "config file",
        "--ppem": "there is no ppem option; the "
                  "Standalone unitsPerEm is "
                  "fixed at 2048",
        "--size": "there is no size option; the "
                  "Standalone unitsPerEm is "
                  "fixed at 2048",
        "--scale": "there is no scale option; "
                   "coordinates are never "
                   "rescaled silently",
        "--rename": "there is no rename option",
        "--copyright": "there is no copyright "
                       "option",
        "--author": "there is no author option",
        "--source-file": "the source file is the "
                         "positional argument, "
                         "not an option",
        "--stdout": "there is no stdout output; "
                    "give the output path with "
                    "-o/--output (-o - writes a "
                    "file literally named -)",
        "--refs": "the references listing is "
                  "--list-references (Modify, "
                  "writes no output)",
        "--orphans": "the orphan-reference listing "
                     "is --list-references "
                     "(Modify, writes no output)",
        "--ignore-checksum":
            "the checksum option is "
            "--allow-checksum-mismatch",
        "--checksum-fix":
            "there is no checksum-fix flag; "
            "--allow-checksum-mismatch continues "
            "despite a table checksum mismatch",
        "--fix-checksums":
            "there is no checksum-fix flag; "
            "--allow-checksum-mismatch continues "
            "despite a table checksum mismatch",
        # compiler148: --host-font/--outlines/
        # --outline-file/--outline-path were
        # mis-suggested as one of the two inputs
        # they are ambiguous between, --json-output
        # as --output, --cache/--no-cache as
        # --check/--no-check, --version-name as
        # --version, --map-file as --profile, and
        # --extension/--module/--precision/
        # --epsilon as --version/--mode; the rest
        # drew the bare text.
        "--host-font": "name the font input meant: "
                       "--input-font (Modify) or "
                       "--outline-font "
                       "(Standalone outline "
                       "borrowing)",
        "--base-font": "name the font input meant: "
                       "--input-font (Modify) or "
                       "--outline-font "
                       "(Standalone outline "
                       "borrowing)",
        "--existing-font": "hinting an existing "
                           "font is --input-font "
                           "(Modify); borrowing "
                           "its outlines is "
                           "--outline-font "
                           "(Standalone)",
        "--original-font": "name the font input "
                           "meant: --input-font "
                           "(Modify) or "
                           "--outline-font "
                           "(Standalone outline "
                           "borrowing)",
        "--template-font": "name the font input "
                           "meant: --input-font "
                           "(Modify) or "
                           "--outline-font "
                           "(Standalone outline "
                           "borrowing)",
        "--font-path": "name the font input meant: "
                       "--input-font (Modify) or "
                       "--outline-font "
                       "(Standalone outline "
                       "borrowing)",
        "--outlines": "name the outline input "
                      "meant: --outline-json "
                      "(canonical JSON) or "
                      "--outline-font (borrow "
                      "from a UPEM-2048 font)",
        "--outline-file": "name the outline input "
                          "meant: --outline-json "
                          "(canonical JSON) or "
                          "--outline-font "
                          "(borrow from a "
                          "UPEM-2048 font)",
        "--outline-path": "name the outline input "
                          "meant: --outline-json "
                          "(canonical JSON) or "
                          "--outline-font "
                          "(borrow from a "
                          "UPEM-2048 font)",
        "--glyphs-json": "the outline JSON option "
                         "is --outline-json JSON",
        "--json-output": "for JSON diagnostics "
                         "write --format json "
                         "(-o/--output is the "
                         "output path)",
        "--error-format": "the diagnostic format "
                          "option is --format "
                          "text|json",
        "--message-format": "the diagnostic "
                            "format option is "
                            "--format text|json",
        "--plain": "for plain-text diagnostics "
                   "write --format text",
        "--machine-readable":
            "for machine-readable diagnostics "
            "write --format json",
        "--verbosity": "there is no verbosity "
                       "level; --verbose shows a "
                       "traceback on internal "
                       "error and --quiet "
                       "suppresses only the "
                       "success summary",
        "--trace": "there is no trace option; "
                   "--verbose shows a traceback "
                   "on internal error",
        "--progress": "there is no progress "
                      "option; the summary "
                      "follows --format "
                      "text|json",
        "--stats": "there is no stats option; "
                   "the summary follows "
                   "--format text|json",
        "--timing": "there is no timing option",
        "--warnings-as-errors":
            "there is no warnings-as-errors "
            "flag; warnings keep exit code 0 "
            "and diagnostics cannot be turned "
            "off",
        "--max-errors": "there is no max-errors "
                        "option; diagnostics are "
                        "not capped by a flag",
        "--continue-on-error":
            "there is no continue-on-error flag",
        "--fail-fast": "there is no fail-fast "
                       "flag",
        "--parallel": "there is no parallel "
                      "option; runs are "
                      "single-process",
        "--threads": "there is no threads option; "
                     "runs are single-process",
        "--cache": "there is no cache option; "
                   "--check validates without "
                   "writing output",
        "--no-cache": "there is no cache to turn "
                      "off; --no-check overrides "
                      "a config check value",
        "--options": "the config option is "
                     "--config PATH",
        "--family-name": "there is no family-name "
                         "option",
        "--full-name": "there is no full-name "
                       "option",
        "--postscript-name":
            "there is no postscript-name option",
        "--version-name": "there is no "
                          "version-name option; "
                          "--version prints the "
                          "compiler version",
        "--style": "there is no style option",
        "--weight": "there is no weight option",
        "--ascender": "there is no ascender "
                      "option; metrics are set "
                      "in the source (metrics())",
        "--descender": "there is no descender "
                       "option; metrics are set "
                       "in the source "
                       "(metrics())",
        "--cap-height": "there is no cap-height "
                        "option; metrics are set "
                        "in the source "
                        "(metrics())",
        "--x-height": "there is no x-height "
                      "option; metrics are set "
                      "in the source "
                      "(metrics())",
        "--kerning": "there is no kerning option",
        "--ligatures": "there is no ligatures "
                       "option",
        "--features": "there is no features "
                      "option",
        "--include": "there is no include option",
        "--plugin": "there is no plugin option",
        "--extension": "there is no extension "
                       "option",
        "--module": "there is no module option; "
                    "--mode keep-append|replace "
                    "picks how existing "
                    "instructions are treated",
        "--map-file": "there is no source-map "
                      "option",
        "--precision": "there is no precision "
                       "option; coordinates are "
                       "whole funits and are not "
                       "rounded silently",
        "--epsilon": "there is no epsilon option",
        "--glyph-list": "there is no glyph-list "
                        "option; target glyphs "
                        "are [[modify.glyphs]] "
                        "entries in the config "
                        "file",
        "--codepoints": "there is no codepoints "
                        "option; target glyphs "
                        "are [[modify.glyphs]] "
                        "entries in the config "
                        "file",
        "--charset": "there is no charset option; "
                     "target glyphs are "
                     "[[modify.glyphs]] entries "
                     "in the config file",
        "--coverage": "there is no coverage "
                      "option; target glyphs "
                      "are [[modify.glyphs]] "
                      "entries in the config "
                      "file",
        "--allow-missing": "there is no "
                           "allow-missing flag",
        "--ignore-missing": "there is no "
                            "ignore-missing flag",
        "--fallback-font": "there is no fallback "
                           "font option; name the "
                           "font input meant: "
                           "--input-font (Modify) "
                           "or --outline-font "
                           "(Standalone)",
        "--merge": "there is no merge option; "
                   "--mode keep-append keeps "
                   "existing instructions and "
                   "appends the new ones "
                   "(Modify)",
        "--convert": "there is no convert option; "
                     "the output is always "
                     "TrueType bytes",
        "--extract": "there is no extract option",
        # compiler149: target-glyph, metrics,
        # component-mode, table, variable-font,
        # font-input, metadata/style, glyph-set,
        # layout, and batch spellings other font
        # tools have drew the bare text (and
        # --skip-check/--source-font/--output-name/
        # --sort/--prefix/--filter/--selection/
        # --modified/--gasp-mode were mis-suggested
        # as the option they are not).
        "--glyph-name": "there is no glyph-name "
                        "option; target glyphs "
                        "are [[modify.glyphs]] "
                        "entries in the config "
                        "file",
        "--unicode": "there is no unicode option; "
                     "target glyphs are "
                     "[[modify.glyphs]] entries "
                     "in the config file",
        "--codepoint": "there is no codepoint "
                       "option; target glyphs "
                       "are [[modify.glyphs]] "
                       "entries in the config "
                       "file",
        "--gid": "there is no gid option; target "
                 "glyphs are [[modify.glyphs]] "
                 "entries in the config file",
        "--advance-width": "there is no "
                           "advance-width option; "
                           "metrics are set in "
                           "the source "
                           "(metrics())",
        "--lsb": "there is no lsb option; metrics "
                 "are set in the source "
                 "(metrics())",
        "--rsb": "there is no rsb option; metrics "
                 "are set in the source "
                 "(metrics())",
        "--line-gap": "there is no line-gap "
                      "option; metrics are set "
                      "in the source",
        "--line-height": "there is no line-height "
                         "option; metrics are "
                         "set in the source",
        "--baseline": "there is no baseline "
                      "option; metrics are set "
                      "in the source",
        "--capheight": "there is no capheight "
                       "option; metrics are set "
                       "in the source "
                       "(metrics())",
        "--xheight": "there is no xheight option; "
                     "metrics are set in the "
                     "source (metrics())",
        "--fpgm": "there is no --fpgm flag; the "
                  "fpgm component mode is "
                  "[modify.components] fpgm = "
                  "\"keep\" in the config file",
        "--prep": "there is no --prep flag; the "
                  "prep component mode is "
                  "[modify.components] prep = "
                  "\"keep\" in the config file",
        "--cvt": "there is no --cvt flag; the cvt "
                 "component mode is "
                 "[modify.components] cvt = "
                 "\"keep\" in the config file",
        "--gasp-mode": "the gasp component mode is "
                       "[modify.components] "
                       "gasp = \"keep\" in the "
                       "config file (--mode is "
                       "the glyph-instruction "
                       "mode)",
        "--component": "there is no --component "
                       "option; component modes "
                       "are [modify.components] "
                       "entries in the config "
                       "file",
        "--components-mode": "component modes are "
                             "[modify.components] "
                             "entries in the "
                             "config file",
        "--hinting-mode": "name the mode meant: "
                          "--mode "
                          "keep-append|replace "
                          "(glyph instructions) "
                          "or [modify.components] "
                          "entries in the config "
                          "file (per component)",
        "--instruction-mode": "name the mode "
                              "meant: --mode "
                              "keep-append|"
                              "replace (glyph "
                              "instructions) or "
                              "[modify.components] "
                              "entries in the "
                              "config file (per "
                              "component)",
        "--band-half-width": "the selector band "
                             "option is "
                             "--selector-band "
                             "FUNITS (its "
                             "half-width)",
        "--host-time": "the stab host-time option "
                       "is --stab-host-time "
                       "forbid|relocate",
        "--skip-check": "there is no skip-check "
                        "flag; --check validates "
                        "without writing output, "
                        "--no-check overrides a "
                        "config check value",
        "--no-validate": "there is no no-validate "
                         "flag; validation "
                         "cannot be turned off "
                         "(--check validates "
                         "without writing "
                         "output)",
        "--validate-font": "the validate-only flag "
                           "is --check",
        "--ignore-errors": "there is no "
                           "ignore-errors flag; "
                           "diagnostics cannot "
                           "be turned off",
        "--list-glyphs": "there is no list-glyphs "
                         "option; target glyphs "
                         "are [[modify.glyphs]] "
                         "entries in the config "
                         "file (--list-references "
                         "lists orphan "
                         "references, Modify)",
        "--dump": "there is no dump option; the "
                  "summary follows --format "
                  "text|json",
        "--inspect": "there is no inspect option; "
                     "the summary follows "
                     "--format text|json",
        "--info": "there is no info option; "
                  "--help prints the usage, "
                  "--version the version",
        "--about": "there is no about option; "
                   "--help prints the usage, "
                   "--version the version",
        "--license": "there is no license option",
        "--os2": "there is no OS/2 table option; "
                 "only fpgm, prep, cvt, "
                 "glyph_instr, and gasp have "
                 "component modes "
                 "([modify.components] in the "
                 "config file)",
        "--head": "there is no head table option; "
                  "only fpgm, prep, cvt, "
                  "glyph_instr, and gasp have "
                  "component modes "
                  "([modify.components] in "
                  "the config file)",
        "--name-table": "there is no name table "
                        "option",
        "--post": "there is no post table option",
        "--cmap": "there is no cmap table option; "
                  "target glyphs are "
                  "[[modify.glyphs]] entries "
                  "in the config file",
        "--maxp": "there is no maxp table option",
        "--hmtx": "there is no hmtx table option; "
                  "metrics are set in the "
                  "source (metrics())",
        "--glyf": "there is no glyf table option; "
                  "the glyph-instruction "
                  "component mode is "
                  "[modify.components] "
                  "glyph_instr in the config "
                  "file",
        "--loca": "there is no loca table option",
        "--kern": "there is no kern table option",
        "--gpos": "there is no GPOS table option",
        "--gsub": "there is no GSUB table option",
        "--variable-font": "there is no "
                           "variable-font "
                           "option; the output "
                           "is a static TrueType "
                           "font",
        "--instances": "there is no instances "
                       "option; the output is a "
                       "static TrueType font",
        "--axes": "there is no axes option; the "
                  "output is a static TrueType "
                  "font",
        "--axis": "there is no axis option; the "
                  "output is a static TrueType "
                  "font",
        "--designspace": "there is no designspace "
                         "option; the source is "
                         "a .tsharp/.trs file",
        "--ufo": "there is no UFO option; the "
                 "source is a .tsharp/.trs file "
                 "and outlines come from "
                 "--outline-json/--outline-font",
        "--opentype": "there is no OpenType "
                      "option; the output is "
                      "always TrueType bytes",
        "--truetype": "there is no TrueType flag; "
                      "the output is always "
                      "TrueType bytes",
        "--cff": "there is no CFF option; the "
                 "output is always TrueType "
                 "bytes",
        "--type1": "there is no Type 1 option; "
                   "the output is always "
                   "TrueType bytes",
        "--postscript": "there is no PostScript "
                        "option; the output is "
                        "always TrueType bytes",
        "--svg": "there is no SVG option; the "
                 "output is always TrueType "
                 "bytes",
        "--colr": "there is no COLR option; the "
                  "output is a static "
                  "TrueType font",
        "--bitmap": "there is no bitmap option; "
                    "the output is a static "
                    "TrueType font",
        "--color-font": "there is no color-font "
                        "option; the output is "
                        "a static TrueType font",
        "--emoji": "there is no emoji option; the "
                   "output is a static "
                   "TrueType font",
        "--glyphs-file": "name the outline input "
                         "meant: --outline-json "
                         "(canonical JSON) or "
                         "--outline-font "
                         "(borrow from a "
                         "UPEM-2048 font)",
        "--source-font": "name the font input "
                         "meant: --input-font "
                         "(Modify) or "
                         "--outline-font "
                         "(Standalone outline "
                         "borrowing)",
        "--target-font": "name the font input "
                         "meant: --input-font "
                         "(Modify) or "
                         "--outline-font "
                         "(Standalone outline "
                         "borrowing); -o/--output "
                         "is the output path",
        "--donor-font": "name the font input "
                        "meant: --input-font "
                        "(Modify) or "
                        "--outline-font "
                        "(Standalone outline "
                        "borrowing)",
        "--reference-font": "name the font input "
                            "meant: --input-font "
                            "(Modify) or "
                            "--outline-font "
                            "(Standalone outline "
                            "borrowing)",
        "--metrics-font": "there is no metrics "
                          "font option; "
                          "--outline-font "
                          "borrows outlines "
                          "only, metrics are "
                          "set in the source "
                          "(metrics())",
        "--copy-metrics": "there is no "
                          "copy-metrics option; "
                          "--outline-font "
                          "borrows outlines "
                          "only, metrics are "
                          "set in the source "
                          "(metrics())",
        "--copy-kerning": "there is no "
                          "copy-kerning option; "
                          "kerning is not "
                          "borrowed",
        "--remove-hints": "there is no "
                          "remove-hints flag; "
                          "--mode replace "
                          "replaces existing "
                          "instructions",
        "--clear-hints": "there is no clear-hints "
                         "flag; --mode replace "
                         "replaces existing "
                         "instructions",
        "--deterministic": "there is no "
                           "deterministic flag",
        "--reproducible": "there is no "
                          "reproducible flag",
        "--timestamp": "there is no timestamp "
                       "option",
        "--modified": "there is no modified "
                      "option (--mode is the "
                      "glyph-instruction mode)",
        "--seed": "there is no seed option",
        "--output-name": "name what is meant: "
                         "-o/--output is the "
                         "output path; there is "
                         "no font-name option",
        "--font-name": "there is no font-name "
                       "option",
        "--subfamily": "there is no subfamily "
                       "option",
        "--italic": "there is no italic option",
        "--bold": "there is no bold option",
        "--oblique": "there is no oblique option",
        "--condensed": "there is no condensed "
                       "option",
        "--expanded": "there is no expanded "
                      "option",
        "--width-class": "there is no width-class "
                         "option",
        "--weight-class": "there is no "
                          "weight-class option",
        "--vendor": "there is no vendor option",
        "--vendor-id": "there is no vendor-id "
                       "option",
        "--author-name": "there is no author-name "
                         "option",
        "--embedding": "there is no embedding "
                       "option",
        "--panose": "there is no PANOSE option",
        "--unicode-range": "there is no "
                           "unicode-range "
                           "option; target "
                           "glyphs are "
                           "[[modify.glyphs]] "
                           "entries in the "
                           "config file",
        "--codepage": "there is no codepage "
                      "option",
        "--code-page": "there is no code-page "
                       "option",
        "--install": "there is no install option; "
                     "-o/--output writes the "
                     "font file",
        "--uninstall": "there is no uninstall "
                       "option",
        "--preview": "there is no preview option",
        "--render": "there is no render option",
        "--sample": "there is no sample option",
        "--glyph-order": "there is no glyph-order "
                         "option",
        "--sort": "there is no sort option "
                  "(--format text|json is the "
                  "diagnostic format)",
        "--order": "there is no order option "
                   "(--mode keep-append|replace "
                   "is the glyph-instruction "
                   "mode)",
        "--reorder": "there is no reorder option",
        "--rename-glyphs": "there is no "
                           "rename-glyphs "
                           "option",
        "--prefix": "there is no prefix option "
                    "(--profile "
                    "auto|standalone|modify "
                    "picks the profile)",
        "--suffix": "there is no suffix option",
        "--exclude": "there is no exclude option; "
                     "target glyphs are "
                     "[[modify.glyphs]] "
                     "entries in the config "
                     "file",
        "--exclude-glyphs": "there is no "
                            "exclude-glyphs "
                            "option; target "
                            "glyphs are "
                            "[[modify.glyphs]] "
                            "entries in the "
                            "config file",
        "--include-glyphs": "there is no "
                            "include-glyphs "
                            "option; target "
                            "glyphs are "
                            "[[modify.glyphs]] "
                            "entries in the "
                            "config file",
        "--only": "there is no only option; "
                  "target glyphs are "
                  "[[modify.glyphs]] entries "
                  "in the config file",
        "--filter": "there is no filter option; "
                    "target glyphs are "
                    "[[modify.glyphs]] entries "
                    "in the config file",
        "--selection": "there is no selection "
                       "option; target glyphs "
                       "are [[modify.glyphs]] "
                       "entries in the config "
                       "file (--selector-band "
                       "is the band half-width)",
        "--range": "there is no range option; "
                   "target glyphs are "
                   "[[modify.glyphs]] entries "
                   "in the config file",
        "--subset-file": "there is no subset-file "
                         "option; target glyphs "
                         "are [[modify.glyphs]] "
                         "entries in the config "
                         "file",
        "--unicodes": "there is no unicodes "
                      "option; target glyphs "
                      "are [[modify.glyphs]] "
                      "entries in the config "
                      "file",
        "--text-file": "there is no text-file "
                       "option; target glyphs "
                       "are [[modify.glyphs]] "
                       "entries in the config "
                       "file",
        "--layout-features": "there is no "
                             "layout-features "
                             "option",
        "--ligature": "there is no ligature "
                      "option",
        "--substitution": "there is no "
                          "substitution option",
        "--positioning": "there is no positioning "
                         "option",
        "--anchors": "there is no anchors option",
        "--batch": "there is no batch option; "
                   "exactly one source file "
                   "is taken",
        "--recursive": "there is no recursive "
                       "option; exactly one "
                       "source file is taken",
        "--glob": "there is no glob option; "
                  "exactly one source file is "
                  "taken",
        "--compress": "there is no compress "
                      "option; the output is "
                      "always TrueType bytes",
        "--compression": "there is no compression "
                         "option; the output "
                         "is always TrueType "
                         "bytes",
        "--minify": "there is no minify option; "
                    "--format json prints one "
                    "indented JSON object",
        "--pretty": "there is no pretty option; "
                    "--format json prints one "
                    "indented JSON object, "
                    "--format text is the "
                    "human-readable form",
        "--indent": "there is no indent option; "
                    "--format json prints one "
                    "indented JSON object",
        "--sort-keys": "there is no sort-keys "
                       "option",
        "--yaml": "there is no YAML option; the "
                  "diagnostic format is "
                  "--format text|json and the "
                  "config file is TOML",
        # compiler150: target-glyph, metrics,
        # table, variable-font/format,
        # metadata/style, glyph-set/layout,
        # hinting-internal, execution/output/
        # input/config, diagnostic, reference/
        # checksum/band/stab, and profile-as-flag
        # spellings other tools use (bare text
        # before, except --math/--mort/--feat ->
        # --format, --variation/--font-version/
        # --revision/--permissions -> --version,
        # --export-font/--patch-font ->
        # --input-font, --new-font ->
        # --outline-font, --code/--move ->
        # --mode, --output-json -> --output,
        # --ignore-checksums -> --no-check, and
        # --referencing-glyphs ->
        # --auto-remove-referencing-glyphs).
        "--glyph-names": "there is no glyph-names option; target "
                  "glyphs are [[modify.glyphs]] entries in the "
                  "config file",
        "--glyph-id": "there is no glyph-id option; target glyphs "
                  "are [[modify.glyphs]] entries in the config "
                  "file",
        "--glyph-ids": "there is no glyph-ids option; target glyphs "
                  "are [[modify.glyphs]] entries in the config "
                  "file",
        "--char": "there is no char option; target glyphs are "
                  "[[modify.glyphs]] entries in the config file",
        "--character": "there is no character option; target glyphs "
                  "are [[modify.glyphs]] entries in the config "
                  "file",
        "--characters": "there is no characters option; target glyphs "
                  "are [[modify.glyphs]] entries in the config "
                  "file",
        "--chars": "there is no chars option; target glyphs are "
                  "[[modify.glyphs]] entries in the config file",
        "--code-point": "there is no code-point option; target glyphs "
                  "are [[modify.glyphs]] entries in the config "
                  "file",
        "--char-code": "there is no char-code option; target glyphs "
                  "are [[modify.glyphs]] entries in the config "
                  "file",
        "--unicode-codepoint": "there is no unicode-codepoint option; target "
                  "glyphs are [[modify.glyphs]] entries in the "
                  "config file",
        "--advance": "there is no advance option; metrics are set "
                  "in the source (metrics())",
        "--left-side-bearing": "there is no left-side-bearing option; "
                  "metrics are set in the source (metrics())",
        "--right-side-bearing": "there is no right-side-bearing option; "
                  "metrics are set in the source (metrics())",
        "--typo-ascender": "there is no typo-ascender option; metrics "
                  "are set in the source (metrics())",
        "--typo-descender": "there is no typo-descender option; metrics "
                  "are set in the source (metrics())",
        "--win-ascent": "there is no win-ascent option; metrics are "
                  "set in the source (metrics())",
        "--win-descent": "there is no win-descent option; metrics are "
                  "set in the source (metrics())",
        "--width": "there is no width option; the advance width "
                  "is set in the source (metrics()) and the "
                  "width class is not configurable",
        "--height": "there is no height option; metrics are set "
                  "in the source (metrics())",
        "--font-size": "there is no font-size option; the Standalone "
                  "unitsPerEm is fixed at 2048",
        "--point-size": "there is no point-size option; the "
                  "Standalone unitsPerEm is fixed at 2048",
        "--em-size": "there is no em-size option; the Standalone "
                  "unitsPerEm is fixed at 2048",
        "--hhea": "there is no hhea table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--vhea": "there is no vhea table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--vmtx": "there is no vmtx table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--gvar": "there is no gvar table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--fvar": "there is no fvar table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--avar": "there is no avar table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--hvar": "there is no hvar table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--mvar": "there is no mvar table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--stat": "there is no stat table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--meta": "there is no meta table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--gdef": "there is no gdef table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--base": "there is no base table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--jstf": "there is no jstf table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--math": "there is no math table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--sbix": "there is no sbix table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--cbdt": "there is no cbdt table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--cpal": "there is no cpal table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--hdmx": "there is no hdmx table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--ltsh": "there is no ltsh table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--vdmx": "there is no vdmx table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--morx": "there is no morx table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--mort": "there is no mort table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--feat": "there is no feat table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--dsig": "there is no dsig table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--ebdt": "there is no ebdt table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--eblc": "there is no eblc table option; only fpgm, "
                  "prep, cvt, glyph_instr, and gasp have "
                  "component modes ([modify.components] in the "
                  "config file)",
        "--variation": "there is no variation option; the output is "
                  "a static TrueType font",
        "--variations": "there is no variations option; the output is "
                  "a static TrueType font",
        "--named-instances": "there is no named-instances option; the "
                  "output is a static TrueType font",
        "--instance": "there is no instance option; the output is a "
                  "static TrueType font",
        "--eot": "there is no eot option; the output is always "
                  "TrueType bytes",
        "--pfa": "there is no pfa option; the output is always "
                  "TrueType bytes",
        "--pfb": "there is no pfb option; the output is always "
                  "TrueType bytes",
        "--ttc": "there is no ttc option; the output is always "
                  "TrueType bytes",
        "--otc": "there is no otc option; the output is always "
                  "TrueType bytes",
        "--collection": "there is no collection option; the output is "
                  "always TrueType bytes",
        "--font-collection": "there is no font-collection option; the "
                  "output is always TrueType bytes",
        "--webfont": "there is no webfont option; the output is "
                  "always TrueType bytes",
        "--svg-font": "there is no svg-font option; the output is "
                  "always TrueType bytes",
        "--manufacturer": "there is no manufacturer option",
        "--designer": "there is no designer option",
        "--description": "there is no description option",
        "--sample-text": "there is no sample-text option",
        "--trademark": "there is no trademark option",
        "--unique-id": "there is no unique-id option",
        "--created": "there is no created option",
        "--creation-date": "there is no creation-date option",
        "--fs-type": "there is no fs-type option",
        "--slant": "there is no slant option",
        "--small-caps": "there is no small-caps option",
        "--all-caps": "there is no all-caps option",
        "--monospace": "there is no monospace option",
        "--serif": "there is no serif option",
        "--sans-serif": "there is no sans-serif option",
        "--platform": "there is no platform option",
        "--name-id": "there is no name-id option",
        "--language-id": "there is no language-id option",
        "--script-tag": "there is no script-tag option",
        "--feature-tag": "there is no feature-tag option",
        "--font-version": "there is no font-version option; the font "
                  "version is not configurable (--version "
                  "prints the compiler version)",
        "--revision": "there is no revision option; the font "
                  "version is not configurable (--version "
                  "prints the compiler version)",
        "--permissions": "there is no permissions option; embedding "
                  "permissions are not configurable",
        "--language": "there is no language option; diagnostics are "
                  "not localized and name-table languages are "
                  "not configurable",
        "--keep-glyphs": "there is no keep-glyphs option; target "
                  "glyphs are [[modify.glyphs]] entries in the "
                  "config file",
        "--drop-glyphs": "there is no drop-glyphs option; target "
                  "glyphs are [[modify.glyphs]] entries in the "
                  "config file",
        "--glyph-set": "there is no glyph-set option; target glyphs "
                  "are [[modify.glyphs]] entries in the config "
                  "file",
        "--character-set": "there is no character-set option; target "
                  "glyphs are [[modify.glyphs]] entries in the "
                  "config file",
        "--string": "there is no string option; target glyphs are "
                  "[[modify.glyphs]] entries in the config file",
        "--all-glyphs": "there is no all-glyphs option; target glyphs "
                  "are [[modify.glyphs]] entries in the config "
                  "file",
        "--glyph-count": "there is no glyph-count option; the "
                  "glyph count comes from the source and "
                  "the input font",
        "--num-glyphs": "there is no num-glyphs option; the glyph "
                  "count comes from the source and the input "
                  "font",
        "--glyph-index": "there is no glyph-index option; a glyph "
                  "id target is a [[modify.glyphs]] gid entry "
                  "in the config file",
        "--index": "there is no index option; a glyph id target "
                  "is a [[modify.glyphs]] gid entry in the "
                  "config file",
        "--remove-glyphs": "there is no remove-glyphs option; target "
                  "glyphs are [[modify.glyphs]] entries, and "
                  "removing referencing glyph instructions is "
                  "--auto-remove-referencing-glyphs",
        "--delete-glyphs": "there is no delete-glyphs option; target "
                  "glyphs are [[modify.glyphs]] entries in the "
                  "config file",
        "--hint-glyphs": "there is no hint-glyphs option; hinting an "
                  "existing font is --profile modify with "
                  "--input-font, target glyphs are "
                  "[[modify.glyphs]] entries",
        "--feature": "there is no feature option",
        "--opentype-features": "there is no opentype-features option",
        "--alternates": "there is no alternates option",
        "--stylistic-sets": "there is no stylistic-sets option",
        "--instructions": "there is no instructions option; "
                  "instructions come from the source, and "
                  "--mode keep-append|replace picks how "
                  "existing ones are treated",
        "--instruction": "there is no instruction option; instructions "
                  "come from the source, and --mode keep-"
                  "append|replace picks how existing ones are "
                  "treated",
        "--bytecode": "there is no bytecode option; instructions "
                  "come from the source",
        "--glyph-instructions": "there is no glyph-instructions option; the "
                  "glyph-instruction component mode is "
                  "[modify.components] glyph_instr in the "
                  "config file",
        "--control-values": "there is no control-values option; the cvt "
                  "component mode is [modify.components] cvt in "
                  "the config file",
        "--dpi": "there is no dpi option",
        "--resolution": "there is no resolution option",
        "--gridfit": "there is no gridfit option",
        "--grid-fitting": "there is no grid-fitting option",
        "--stem": "there is no stem option",
        "--stems": "there is no stems option",
        "--blue-zones": "there is no blue-zones option",
        "--zones": "there is no zones option",
        "--delta": "there is no delta option",
        "--hinted": "there is no hinted option",
        "--unhinted": "there is no unhinted option",
        "--autohinted": "there is no autohinted option",
        "--manual-hinting": "there is no manual-hinting option",
        "--cleartype": "there is no cleartype option",
        "--clear-type": "there is no clear-type option",
        "--grayscale": "there is no grayscale option",
        "--subpixel": "there is no subpixel option",
        "--rendering": "there is no rendering option",
        "--interactive": "there is no interactive option",
        "--prompt": "there is no prompt option",
        "--yes": "there is no yes option",
        "--assume-yes": "there is no assume-yes option",
        "--non-interactive": "there is no non-interactive option",
        "--benchmark": "there is no benchmark option",
        "--temp-dir": "there is no temp-dir option",
        "--tmp-dir": "there is no tmp-dir option",
        "--work-dir": "there is no work-dir option",
        "--cwd": "there is no cwd option",
        "--chdir": "there is no chdir option",
        "--output-path": "the output option is -o/--output",
        "--out-path": "the output option is -o/--output",
        "--result": "the output option is -o/--output",
        "--export": "the output option is -o/--output",
        "--export-font": "the output option is -o/--output (a font "
                  "input is --input-font for Modify or "
                  "--outline-font for Standalone)",
        "--save": "the output option is -o/--output",
        "--save-as": "the output option is -o/--output",
        "--write": "the output option is -o/--output (--check "
                  "writes no output)",
        "--generate": "there is no --generate flag; the source file "
                  "is the positional argument, --profile "
                  "standalone synthesizes a new font and "
                  "--profile modify hints an existing one",
        "--build": "there is no --build flag; the source file is "
                  "the positional argument, --profile "
                  "standalone synthesizes a new font and "
                  "--profile modify hints an existing one",
        "--compile": "there is no --compile flag; the source file "
                  "is the positional argument, --profile "
                  "standalone synthesizes a new font and "
                  "--profile modify hints an existing one",
        "--create": "there is no --create flag; the source file "
                  "is the positional argument, --profile "
                  "standalone synthesizes a new font and "
                  "--profile modify hints an existing one",
        "--inputs": "name the input meant: the source file is the "
                  "positional argument, an existing font to "
                  "hint is --input-font (Modify)",
        "--source-path": "the source file is the positional argument, "
                  "not an option",
        "--script": "the source file is the positional argument, "
                  "not an option",
        "--code": "the source file is the positional argument, "
                  "not an option (--mode is keep-"
                  "append|replace)",
        "--hint-source": "the source file is the positional argument, "
                  "not an option",
        "--cfg": "the config option is --config PATH",
        "--ini": "there is no ini option; the config option is "
                  "--config PATH (the config file is TOML)",
        "--config-path": "the config option is --config PATH",
        "--ignore-config": "the flag to skip the config file is --no-"
                  "config",
        "--project": "there is no project option",
        "--manifest": "there is no manifest option",
        "--check-only": "the validate-only flag is --check",
        "--test": "there is no test flag; --check validates and "
                  "generates without writing output",
        "--self-test": "there is no self-test flag; --check "
                  "validates and generates without writing "
                  "output",
        "--doctor": "there is no doctor flag; --help prints the "
                  "usage and --check validates without writing "
                  "output",
        "--lint-only": "the validate-only flag is --check",
        "--dryrun": "the validate-only flag is --check",
        "--inplace": "there is no inplace flag; the input font and "
                  "source are never overwritten -- give the "
                  "output path with -o/--output",
        "--force-overwrite": "there is no force-overwrite flag; the output "
                  "file is always replaced",
        "--clobber": "there is no clobber flag; the output file is "
                  "always replaced",
        "--no-clobber": "there is no no-clobber flag; the output file "
                  "is always replaced",
        "--create-dirs": "there is no create-dirs option; -o/--output "
                  "gives the full output path and its directory "
                  "is created as needed",
        "--mkdir": "there is no mkdir option; -o/--output gives "
                  "the full output path and its directory is "
                  "created as needed",
        "--parents": "there is no parents option; -o/--output "
                  "gives the full output path and its directory "
                  "is created as needed",
        "--copy": "there is no copy option; the output option "
                  "is -o/--output",
        "--move": "there is no move option; the output option "
                  "is -o/--output (--mode is keep-"
                  "append|replace)",
        "--show-warnings": "there is no show-warnings option; "
                  "diagnostics always show (--quiet suppresses "
                  "only the success summary)",
        "--hide-warnings": "there is no hide-warnings option; "
                  "diagnostics cannot be turned off (--quiet "
                  "suppresses only the success summary)",
        "--suppress-warnings": "there is no suppress-warnings option; "
                  "diagnostics cannot be turned off (--quiet "
                  "suppresses only the success summary)",
        "--warning-level": "there is no warning-level option; "
                  "diagnostics are not capped or leveled by an "
                  "option",
        "--max-warnings": "there is no max-warnings option; diagnostics "
                  "are not capped or leveled by an option",
        "--diagnostic-format": "the diagnostic format option is --format "
                  "text|json",
        "--output-json": "for JSON diagnostics write --format json "
                  "(-o/--output is the output path)",
        "--json-diagnostics": "for JSON diagnostics write --format json",
        "--diagnostics-json": "for JSON diagnostics write --format json",
        "--diag-format": "the diagnostic format option is --format "
                  "text|json",
        "--sarif": "there is no sarif option; the diagnostic "
                  "format is --format text|json",
        "--xml": "there is no xml option; the diagnostic "
                  "format is --format text|json",
        "--warnings-only": "there is no warnings-only option; "
                  "diagnostics follow --format text|json and "
                  "cannot be filtered by severity",
        "--errors-only": "there is no errors-only option; diagnostics "
                  "follow --format text|json and cannot be "
                  "filtered by severity",
        "--summary": "there is no summary option; the summary "
                  "follows --format text|json",
        "--summary-only": "there is no summary-only option; --check "
                  "validates without writing output and the "
                  "summary follows --format text|json",
        "--detailed": "there is no detailed option; --verbose shows "
                  "a traceback on internal error and --quiet "
                  "suppresses only the success summary",
        "--brief": "there is no brief option; --verbose shows a "
                  "traceback on internal error and --quiet "
                  "suppresses only the success summary",
        "--human-readable": "for human-readable diagnostics write "
                  "--format text (--format json is the machine-"
                  "readable form)",
        "--message": "there is no message option; diagnostics "
                  "follow --format text|json",
        "--messages": "there is no messages option; diagnostics "
                  "follow --format text|json",
        "--stderr": "there is no stderr option; diagnostics "
                  "follow --format text|json",
        "--references": "the orphan-reference listing is --list-"
                  "references (Modify, writes no output)",
        "--show-references": "the orphan-reference listing is --list-"
                  "references (Modify, writes no output)",
        "--referencing-glyphs": "name the flag meant: --list-references lists "
                  "referencing glyphs, --auto-remove-"
                  "referencing-glyphs opts in to removing their "
                  "instructions",
        "--unused-glyphs": "there is no unused-glyphs option; target "
                  "glyphs are [[modify.glyphs]] entries in the "
                  "config file",
        "--unused": "there is no unused option; target glyphs are "
                  "[[modify.glyphs]] entries in the config file",
        "--ignore-checksums": "the checksum option is --allow-checksum-"
                  "mismatch (it tolerates a table checksum "
                  "mismatch)",
        "--fix-checksum": "there is no fix-checksum option; --allow-"
                  "checksum-mismatch tolerates a table checksum "
                  "mismatch",
        "--checksum-mismatch": "the checksum option is --allow-checksum-"
                  "mismatch",
        "--band-size": "the selector band option is --selector-band "
                  "FUNITS",
        "--host": "there is no host option; the stab host-time "
                  "option is --stab-host-time forbid|relocate",
        "--coexist": "there is no coexist flag; --stab-host-time "
                  "relocate allows stab host-time coexistence",
        "--relocate": "the stab host-time option is --stab-host-"
                  "time relocate",
        "--forbid": "the stab host-time option is --stab-host-"
                  "time forbid",
        "--patch-font": "the profile option is --profile modify (with "
                  "--input-font)",
        "--edit-existing": "the profile option is --profile modify (with "
                  "--input-font)",
        "--new-font": "the profile option is --profile standalone "
                  "(a font input is --input-font for Modify or "
                  "--outline-font for Standalone)",
        "--from-scratch": "the profile option is --profile standalone",
        "--table": "there is no table option",
        "--tables": "there is no tables option",
        "--table-tag": "there is no table-tag option",
        "--drop-table": "there is no drop-table option",
        "--keep-table": "there is no keep-table option",
        "--remove-table": "there is no remove-table option",
        "--strip": "there is no strip option",
        "--strip-hints": "there is no strip-hints option",
        "--strip-tables": "there is no strip-tables option",
        "--prune": "there is no prune option",
        "--normalize": "there is no normalize option",
        "--sort-glyphs": "there is no sort-glyphs option",
        "--sort-tables": "there is no sort-tables option",
        "--table-order": "there is no table-order option",
        "--recalculate": "there is no recalculate option",
        "--update-checksums": "there is no update-checksums option",
        "--fix": "there is no fix option",
        "--repair": "there is no repair option",
        # compiler151: further spellings other
        # tools use drew the bare unrecognized
        # text, and --version-string/--subset-font/
        # --woff2-output/--proof/--profile-name/
        # --print-config/--show-config/
        # --dump-config/--health/--input-text were
        # mis-suggested as a different option.
        "--random-seed": "there is no random-seed option",
        "--date": "there is no date option",
        "--time": "there is no time option",
        "--version-string": "there is no version-string "
                  "option; --version prints the "
                  "compiler version",
        "--font-family": "there is no font-family option",
        "--ps-name": "there is no ps-name option",
        "--style-name": "there is no style-name option",
        "--underline": "there is no underline option",
        "--strikeout": "there is no strikeout option",
        "--superscript": "there is no superscript option",
        "--subscript": "there is no subscript option",
        "--smallcaps": "there is no smallcaps option",
        "--kern-table": "there is no kern-table option",
        "--glyph-instr": "the glyph-instruction component "
                  "mode is [modify.components] "
                  "glyph_instr in the config file",
        "--fpgm-mode": "the fpgm component mode is "
                  "[modify.components] fpgm in the "
                  "config file (--mode is the glyph-"
                  "instruction mode)",
        "--prep-mode": "the prep component mode is "
                  "[modify.components] prep in the "
                  "config file (--mode is the glyph-"
                  "instruction mode)",
        "--cvt-mode": "the cvt component mode is "
                  "[modify.components] cvt in the "
                  "config file (--mode is the glyph-"
                  "instruction mode)",
        "--subset-font": "there is no subset-font option; "
                  "target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--prune-glyphs": "there is no prune-glyphs option; "
                  "target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--retain-glyphs": "there is no retain-glyphs "
                  "option; target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--only-glyphs": "there is no only-glyphs option; "
                  "target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--namespace": "there is no namespace option",
        "--embed": "there is no embed option",
        "--installable": "there is no installable option",
        "--editable": "there is no editable option",
        "--print": "there is no print option; --check "
                  "validates without writing output",
        "--web": "there is no web option; the output is "
                  "always TrueType bytes",
        "--woff2-output": "there is no woff2-output option; "
                  "-o/--output gives the output path "
                  "and the bytes are always TrueType",
        "--brotli": "there is no brotli option; the output "
                  "is always TrueType bytes",
        "--zopfli": "there is no zopfli option; the output "
                  "is always TrueType bytes",
        "--optimization": "there is no optimization option",
        "--strip-names": "there is no strip-names option",
        "--drop-names": "there is no drop-names option",
        "--keep-names": "there is no keep-names option",
        "--hinting-engine": "there is no hinting-engine "
                  "option; instructions come from the "
                  "source",
        "--auto-hint": "there is no auto-hint option; "
                  "instructions come from the source",
        "--ttfautohint": "there is no ttfautohint option; "
                  "instructions come from the source",
        "--freetype": "there is no freetype option",
        "--interpreter": "there is no interpreter option",
        "--interpreter-version": "there is no "
                  "interpreter-version option",
        "--bytecode-version": "there is no bytecode-version "
                  "option",
        "--antialias": "there is no antialias option",
        "--anti-alias": "there is no anti-alias option",
        "--rasterize": "there is no rasterize option",
        "--preview-image": "there is no preview-image option",
        "--specimen": "there is no specimen option",
        "--proof": "there is no proof option; --check "
                  "validates without writing output",
        "--dump-tables": "there is no dump-tables option",
        "--font-info": "there is no font-info option",
        "--metadata-only": "there is no metadata-only option",
        "--list-tables": "there is no list-tables option",
        "--show-glyphs": "there is no show-glyphs option; "
                  "target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--show-tables": "there is no show-tables option",
        "--print-glyphs": "there is no print-glyphs option; "
                  "target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--glyph-info": "there is no glyph-info option",
        "--table-info": "there is no table-info option",
        "--checksum-only": "there is no checksum-only "
                  "option; the checksum option is "
                  "--allow-checksum-mismatch",
        "--verify-checksum": "there is no verify-checksum "
                  "option; the checksum option is "
                  "--allow-checksum-mismatch",
        "--font-validator": "the validate-only flag is "
                  "--check",
        "--ots": "there is no ots option; the validate-only "
                  "flag is --check",
        "--sanitize": "there is no sanitize option",
        "--roundtrip": "there is no roundtrip option",
        "--decompile": "there is no decompile option",
        "--disassemble": "there is no disassemble option",
        "--assemble": "there is no assemble option; the "
                  "source file is the positional "
                  "argument",
        "--source-map": "there is no source-map option",
        "--sourcemap": "there is no sourcemap option",
        "--debug-info": "there is no debug-info option; "
                  "--verbose shows a traceback on "
                  "internal error",
        "--symbols": "there is no symbols option",
        "--strip-debug": "there is no strip-debug option",
        "--profile-name": "there is no profile-name option; "
                  "the profile option is --profile "
                  "auto|standalone|modify",
        "--preset": "there is no preset option; settings "
                  "are in the config file (--config "
                  "PATH)",
        "--template": "there is no template option; the "
                  "source file is the positional "
                  "argument",
        "--scaffold": "there is no scaffold option; the "
                  "source file is the positional "
                  "argument",
        "--init": "there is no init option; the source "
                  "file is the positional argument",
        "--new": "the profile option is --profile "
                  "standalone",
        "--add-glyph": "there is no add-glyph option; "
                  "target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--add-glyphs": "there is no add-glyphs option; "
                  "target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--insert-glyph": "there is no insert-glyph option; "
                  "target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--delete-glyph": "there is no delete-glyph option; "
                  "target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--replace-glyph": "there is no replace-glyph "
                  "option; target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--edit-glyph": "there is no edit-glyph option; "
                  "target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--glyph-file": "there is no glyph-file option; "
                  "outlines come from --outline-json "
                  "or --outline-font (Standalone)",
        "--contours": "there is no contours option; "
                  "outlines come from --outline-json "
                  "or --outline-font (Standalone)",
        "--points": "there is no points option; outlines "
                  "come from --outline-json or "
                  "--outline-font (Standalone)",
        "--coordinates": "there is no coordinates option; "
                  "outlines come from --outline-json "
                  "or --outline-font (Standalone)",
        "--em": "there is no em option; the Standalone "
                  "unitsPerEm is fixed at 2048",
        "--grid": "there is no grid option",
        "--snap": "there is no snap option",
        "--round": "there is no round option; coordinates "
                  "are whole funits and are not "
                  "rounded silently",
        "--rounding": "there is no rounding option; "
                  "coordinates are whole funits and "
                  "are not rounded silently",
        "--tolerance": "there is no tolerance option",
        "--threshold": "there is no threshold option; the "
                  "selector band is --selector-band "
                  "FUNITS",
        "--iterations": "there is no iterations option",
        "--passes": "there is no passes option",
        "--level": "there is no level option",
        "--workers": "there is no workers option; runs "
                  "are single-process",
        "--cache-dir": "there is no cache-dir option",
        "--incremental": "there is no incremental option; "
                  "rerun to recompile",
        "--rebuild": "there is no rebuild option; rerun "
                  "to recompile",
        "--clean": "there is no clean option",
        "--dependencies": "there is no dependencies option",
        "--response-file": "there is no response-file "
                  "option; settings are in the config "
                  "file (--config PATH)",
        "--options-file": "the config option is --config "
                  "PATH",
        "--env": "there is no env option",
        "--home": "there is no home option",
        "--completion": "there is no completion option",
        "--print-config": "there is no print-config option; "
                  "the config option is --config PATH",
        "--show-config": "there is no show-config option; "
                  "the config option is --config PATH",
        "--dump-config": "there is no dump-config option; "
                  "the config option is --config PATH",
        "--defaults": "there is no defaults option; "
                  "--help lists the defaults",
        "--list-options": "there is no list-options option; "
                  "--help lists the options",
        "--capabilities": "there is no capabilities option",
        "--selftest": "there is no selftest option; the "
                  "validate-only flag is --check",
        "--health": "there is no health option; the "
                  "validate-only flag is --check",
        "--status": "there is no status option",
        "--changelog": "there is no changelog option",
        "--update": "there is no update option",
        "--publish": "there is no publish option",
        "--package": "there is no package option",
        "--sign": "there is no sign option",
        "--foundry": "there is no foundry option",
        "--designer-name": "there is no designer-name option",
        "--manufacturer-name": "there is no "
                  "manufacturer-name option",
        "--preview-text": "there is no preview-text option",
        "--test-string": "there is no test-string option; "
                  "target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--pangram": "there is no pangram option",
        "--character-map": "there is no character-map "
                  "option; target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--ranges": "there is no ranges option; target "
                  "glyphs are [[modify.glyphs]] "
                  "entries in the config file",
        "--code-points": "there is no code-points option; "
                  "target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--glyph-range": "there is no glyph-range option; "
                  "target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--subset-text": "there is no subset-text option; "
                  "target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--input-text": "there is no input-text option; "
                  "the source file is the positional "
                  "argument and target glyphs are "
                  "[[modify.glyphs]] entries",
        "--corpus": "there is no corpus option; target "
                  "glyphs are [[modify.glyphs]] "
                  "entries in the config file",
        # compiler152: rendering/rasterizer settings,
        # fontTools-subset spellings, table/metadata
        # fields, and feature-file inputs drew the bare
        # unrecognized text (--embolden/--cmap-format/
        # --post-format/--frac were mis-suggested as
        # --mode/--format).
        "--gamma": "there is no gamma option; rendering "
                  "is the rasterizer's job -- this "
                  "compiler does not render",
        "--contrast": "there is no contrast option; "
                  "rendering is the rasterizer's job -- "
                  "this compiler does not render",
        "--lcd": "there is no lcd option; subpixel "
                  "rendering is the rasterizer's job -- "
                  "this compiler does not render",
        "--subpixel-rendering": "there is no "
                  "subpixel-rendering option; rendering "
                  "is the rasterizer's job -- this "
                  "compiler does not render",
        "--grayscale-rendering": "there is no "
                  "grayscale-rendering option; rendering "
                  "is the rasterizer's job -- this "
                  "compiler does not render",
        "--cleartype-rendering": "there is no "
                  "cleartype-rendering option; rendering "
                  "is the rasterizer's job -- this "
                  "compiler does not render",
        "--font-smoothing": "there is no font-smoothing "
                  "option; rendering is the rasterizer's "
                  "job -- this compiler does not render",
        "--text-rendering": "there is no text-rendering "
                  "option; rendering is the rasterizer's "
                  "job -- this compiler does not render",
        "--stem-darkening": "there is no stem-darkening "
                  "option; rendering is the rasterizer's "
                  "job -- this compiler does not render",
        "--embolden": "there is no embolden option; "
                  "glyph shapes are not emboldened -- "
                  "--mode picks how existing instructions "
                  "are treated",
        "--hinting-level": "there is no hinting-level "
                  "option; instructions come from the "
                  "source",
        "--desubroutinize": "there is no desubroutinize "
                  "option; the output is always TrueType "
                  "bytes (no CFF subroutines)",
        "--retain-gids": "there is no retain-gids "
                  "option; there is no subsetting -- "
                  "target glyphs are [[modify.glyphs]] "
                  "entries in the config file",
        "--legacy-cmap": "there is no legacy-cmap "
                  "option; there is no subsetting -- "
                  "target glyphs are [[modify.glyphs]] "
                  "entries in the config file",
        "--symbol-cmap": "there is no symbol-cmap "
                  "option; there is no subsetting -- "
                  "target glyphs are [[modify.glyphs]] "
                  "entries in the config file",
        "--unicode-cmap": "there is no unicode-cmap "
                  "option; there is no subsetting -- "
                  "target glyphs are [[modify.glyphs]] "
                  "entries in the config file",
        "--name-ids": "there is no name-ids option; "
                  "there is no subsetting -- target "
                  "glyphs are [[modify.glyphs]] entries "
                  "in the config file",
        "--name-legacy": "there is no name-legacy "
                  "option; there is no subsetting -- "
                  "target glyphs are [[modify.glyphs]] "
                  "entries in the config file",
        "--name-languages": "there is no name-languages "
                  "option; there is no subsetting -- "
                  "target glyphs are [[modify.glyphs]] "
                  "entries in the config file",
        "--layout-scripts": "there is no layout-scripts "
                  "option; there is no subsetting -- "
                  "target glyphs are [[modify.glyphs]] "
                  "entries in the config file",
        "--notdef-glyph": "there is no notdef-glyph "
                  "option; there is no subsetting -- "
                  "target glyphs are [[modify.glyphs]] "
                  "entries in the config file",
        "--notdef-outline": "there is no notdef-outline "
                  "option; outlines come from "
                  "--outline-json or --outline-font "
                  "(Standalone)",
        "--recommended-glyphs": "there is no "
                  "recommended-glyphs option; there is "
                  "no subsetting -- target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--no-layout-closure": "there is no "
                  "no-layout-closure option; there is "
                  "no subsetting -- target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--passthrough-tables": "there is no "
                  "passthrough-tables option; tables "
                  "are not selectable on the command "
                  "line",
        "--drop-tables": "there is no drop-tables "
                  "option; tables are not selectable "
                  "on the command line",
        "--cmap-format": "there is no cmap-format "
                  "option; --format text|json is the "
                  "diagnostic format, not a table format",
        "--post-format": "there is no post-format "
                  "option; --format text|json is the "
                  "diagnostic format, not a table format",
        "--recalc-bounds": "there is no recalc-bounds "
                  "option; glyph bounds come from the "
                  "outlines",
        "--recalc-timestamp": "there is no "
                  "recalc-timestamp option; head "
                  "timestamps are not set from the "
                  "command line",
        "--no-recalc-timestamp": "there is no "
                  "no-recalc-timestamp option; head "
                  "timestamps are not set from the "
                  "command line",
        "--head-flags": "there is no head-flags option; "
                  "font metadata is not set on the "
                  "command line",
        "--mac-style": "there is no mac-style option; "
                  "font metadata is not set on the "
                  "command line",
        "--fs-selection": "there is no fs-selection "
                  "option; font metadata is not set on "
                  "the command line",
        "--italic-angle": "there is no italic-angle "
                  "option; font metadata is not set on "
                  "the command line",
        "--underline-position": "there is no "
                  "underline-position option; font "
                  "metadata is not set on the command "
                  "line",
        "--underline-thickness": "there is no "
                  "underline-thickness option; font "
                  "metadata is not set on the command "
                  "line",
        "--strikeout-position": "there is no "
                  "strikeout-position option; font "
                  "metadata is not set on the command "
                  "line",
        "--strikeout-size": "there is no strikeout-size "
                  "option; font metadata is not set on "
                  "the command line",
        "--typo-metrics": "there is no typo-metrics "
                  "option; metrics are set in the "
                  "source (metrics()), not on the "
                  "command line",
        "--use-typo-metrics": "there is no "
                  "use-typo-metrics option; metrics "
                  "are set in the source (metrics()), "
                  "not on the command line",
        "--win-metrics": "there is no win-metrics "
                  "option; metrics are set in the "
                  "source (metrics()), not on the "
                  "command line",
        "--average-width": "there is no average-width "
                  "option; metrics are set in the "
                  "source (metrics()), not on the "
                  "command line",
        "--avg-width": "there is no avg-width option; "
                  "metrics are set in the source "
                  "(metrics()), not on the command line",
        "--kerning-pairs": "there is no kerning-pairs "
                  "option; kerning is not set on the "
                  "command line",
        "--kerning-table": "there is no kerning-table "
                  "option; kerning is not set on the "
                  "command line",
        "--gpos-kerning": "there is no gpos-kerning "
                  "option; kerning is not set on the "
                  "command line",
        "--kern-feature": "there is no kern-feature "
                  "option; OpenType features are not "
                  "enabled on the command line",
        "--frac": "there is no frac option; OpenType "
                  "feature tags are not enabled on the "
                  "command line (--format is the "
                  "diagnostic format)",
        "--feature-file": "there is no feature-file "
                  "option; feature files are not an "
                  "input -- the source file is the "
                  "positional argument, outlines come "
                  "from --outline-json/--outline-font",
        "--fea": "there is no fea option; feature files "
                  "are not an input -- the source file "
                  "is the positional argument, outlines "
                  "come from --outline-json/"
                  "--outline-font",
        "--fea-file": "there is no fea-file option; "
                  "feature files are not an input -- "
                  "the source file is the positional "
                  "argument, outlines come from "
                  "--outline-json/--outline-font",
        "--features-file": "there is no features-file "
                  "option; feature files are not an "
                  "input -- the source file is the "
                  "positional argument, outlines come "
                  "from --outline-json/--outline-font",
        "--glyph-classes": "there is no glyph-classes "
                  "option; feature files are not an "
                  "input -- target glyphs are "
                  "[[modify.glyphs]] entries in the "
                  "config file",
        "--lookups": "there is no lookups option; "
                  "feature files are not an input -- "
                  "the source file is the positional "
                  "argument",
        "--mark-classes": "there is no mark-classes "
                  "option; feature files are not an "
                  "input -- the source file is the "
                  "positional argument",
        # compiler153: OpenType feature tags, CSS font
        # properties, variation axes, and script names
        # drew the bare unrecognized text (--clig was
        # mis-suggested as --config, --cherokee as
        # --check).
        "--liga": "there is no liga option; OpenType feature tags are "
                  "not enabled on the command line",
        "--dlig": "there is no dlig option; OpenType feature tags are "
                  "not enabled on the command line",
        "--clig": "there is no clig option; OpenType feature tags are "
                  "not enabled on the command line",
        "--hlig": "there is no hlig option; OpenType feature tags are "
                  "not enabled on the command line",
        "--smcp": "there is no smcp option; OpenType feature tags are "
                  "not enabled on the command line",
        "--c2sc": "there is no c2sc option; OpenType feature tags are "
                  "not enabled on the command line",
        "--onum": "there is no onum option; OpenType feature tags are "
                  "not enabled on the command line",
        "--lnum": "there is no lnum option; OpenType feature tags are "
                  "not enabled on the command line",
        "--tnum": "there is no tnum option; OpenType feature tags are "
                  "not enabled on the command line",
        "--pnum": "there is no pnum option; OpenType feature tags are "
                  "not enabled on the command line",
        "--salt": "there is no salt option; OpenType feature tags are "
                  "not enabled on the command line",
        "--ss01": "there is no ss01 option; OpenType feature tags are "
                  "not enabled on the command line",
        "--cv01": "there is no cv01 option; OpenType feature tags are "
                  "not enabled on the command line",
        "--zero": "there is no zero option; OpenType feature tags are "
                  "not enabled on the command line",
        "--ordn": "there is no ordn option; OpenType feature tags are "
                  "not enabled on the command line",
        "--sups": "there is no sups option; OpenType feature tags are "
                  "not enabled on the command line",
        "--subs": "there is no subs option; OpenType feature tags are "
                  "not enabled on the command line",
        "--sinf": "there is no sinf option; OpenType feature tags are "
                  "not enabled on the command line",
        "--numr": "there is no numr option; OpenType feature tags are "
                  "not enabled on the command line",
        "--dnom": "there is no dnom option; OpenType feature tags are "
                  "not enabled on the command line",
        "--calt": "there is no calt option; OpenType feature tags are "
                  "not enabled on the command line",
        "--locl": "there is no locl option; OpenType feature tags are "
                  "not enabled on the command line",
        "--ccmp": "there is no ccmp option; OpenType feature tags are "
                  "not enabled on the command line",
        "--mark": "there is no mark option; OpenType feature tags are "
                  "not enabled on the command line",
        "--mkmk": "there is no mkmk option; OpenType feature tags are "
                  "not enabled on the command line",
        "--vert": "there is no vert option; OpenType feature tags are "
                  "not enabled on the command line",
        "--vrt2": "there is no vrt2 option; OpenType feature tags are "
                  "not enabled on the command line",
        "--fwid": "there is no fwid option; OpenType feature tags are "
                  "not enabled on the command line",
        "--hwid": "there is no hwid option; OpenType feature tags are "
                  "not enabled on the command line",
        "--palt": "there is no palt option; OpenType feature tags are "
                  "not enabled on the command line",
        "--font-feature-settings": "there is no font-feature-settings "
                  "option; CSS font properties are not set on the "
                  "command line -- this compiler does not lay out text",
        "--font-variation-settings": "there is no "
                  "font-variation-settings option; CSS font properties "
                  "are not set on the command line -- this compiler "
                  "does not lay out text",
        "--font-optical-sizing": "there is no font-optical-sizing "
                  "option; CSS font properties are not set on the "
                  "command line -- this compiler does not lay out text",
        "--font-kerning": "there is no font-kerning option; CSS font "
                  "properties are not set on the command line -- this "
                  "compiler does not lay out text",
        "--font-variant": "there is no font-variant option; CSS font "
                  "properties are not set on the command line -- this "
                  "compiler does not lay out text",
        "--font-variant-ligatures": "there is no font-variant-ligatures "
                  "option; CSS font properties are not set on the "
                  "command line -- this compiler does not lay out text",
        "--font-variant-numeric": "there is no font-variant-numeric "
                  "option; CSS font properties are not set on the "
                  "command line -- this compiler does not lay out text",
        "--font-variant-caps": "there is no font-variant-caps option; "
                  "CSS font properties are not set on the command line "
                  "-- this compiler does not lay out text",
        "--font-variant-position": "there is no font-variant-position "
                  "option; CSS font properties are not set on the "
                  "command line -- this compiler does not lay out text",
        "--font-variant-east-asian": "there is no "
                  "font-variant-east-asian option; CSS font properties "
                  "are not set on the command line -- this compiler "
                  "does not lay out text",
        "--font-stretch": "there is no font-stretch option; CSS font "
                  "properties are not set on the command line -- this "
                  "compiler does not lay out text",
        "--font-weight": "there is no font-weight option; CSS font "
                  "properties are not set on the command line -- this "
                  "compiler does not lay out text",
        "--font-style": "there is no font-style option; CSS font "
                  "properties are not set on the command line -- this "
                  "compiler does not lay out text",
        "--font-display": "there is no font-display option; CSS font "
                  "properties are not set on the command line -- this "
                  "compiler does not lay out text",
        "--font-synthesis": "there is no font-synthesis option; CSS "
                  "font properties are not set on the command line -- "
                  "this compiler does not lay out text",
        "--font-language-override": "there is no font-language-override "
                  "option; CSS font properties are not set on the "
                  "command line -- this compiler does not lay out text",
        "--font-palette": "there is no font-palette option; CSS font "
                  "properties are not set on the command line -- this "
                  "compiler does not lay out text",
        "--letter-spacing": "there is no letter-spacing option; CSS "
                  "font properties are not set on the command line -- "
                  "this compiler does not lay out text",
        "--word-spacing": "there is no word-spacing option; CSS font "
                  "properties are not set on the command line -- this "
                  "compiler does not lay out text",
        "--text-transform": "there is no text-transform option; CSS "
                  "font properties are not set on the command line -- "
                  "this compiler does not lay out text",
        "--wght": "there is no wght option; variation axes are not "
                  "selected on the command line",
        "--wdth": "there is no wdth option; variation axes are not "
                  "selected on the command line",
        "--opsz": "there is no opsz option; variation axes are not "
                  "selected on the command line",
        "--slnt": "there is no slnt option; variation axes are not "
                  "selected on the command line",
        "--ital": "there is no ital option; variation axes are not "
                  "selected on the command line",
        "--GRAD": "there is no GRAD option; variation axes are not "
                  "selected on the command line",
        "--greek": "there is no greek option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--cyrillic": "there is no cyrillic option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--arabic": "there is no arabic option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--hebrew": "there is no hebrew option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--devanagari": "there is no devanagari option; there is no "
                  "script selection -- glyphs are declared in the "
                  "source",
        "--thai": "there is no thai option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--hangul": "there is no hangul option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--kana": "there is no kana option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--han": "there is no han option; there is no script selection "
                  "-- glyphs are declared in the source",
        "--latin": "there is no latin option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--armenian": "there is no armenian option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--georgian": "there is no georgian option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--ethiopic": "there is no ethiopic option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--cherokee": "there is no cherokee option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--bengali": "there is no bengali option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--tamil": "there is no tamil option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--telugu": "there is no telugu option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--kannada": "there is no kannada option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--malayalam": "there is no malayalam option; there is no "
                  "script selection -- glyphs are declared in the "
                  "source",
        "--gujarati": "there is no gujarati option; there is no script "
                  "selection -- glyphs are declared in the source",
        "--gurmukhi": "there is no gurmukhi option; there is no script "
                  "selection -- glyphs are declared in the source",
        # compiler154: the remaining OpenType
        # feature tags, parametric variation
        # axes, language codes, coverage words,
        # and CSS text-layout properties drew
        # the bare unrecognized text (--de was
        # mis-suggested as --mode, --it as
        # --quiet).
        "--aalt": "there is no aalt option; OpenType feature tags are "
                  "not enabled on the command line",
        "--abvf": "there is no abvf option; OpenType feature tags are "
                  "not enabled on the command line",
        "--abvs": "there is no abvs option; OpenType feature tags are "
                  "not enabled on the command line",
        "--afrc": "there is no afrc option; OpenType feature tags are "
                  "not enabled on the command line",
        "--akhn": "there is no akhn option; OpenType feature tags are "
                  "not enabled on the command line",
        "--blwf": "there is no blwf option; OpenType feature tags are "
                  "not enabled on the command line",
        "--blws": "there is no blws option; OpenType feature tags are "
                  "not enabled on the command line",
        "--case": "there is no case option; OpenType feature tags are "
                  "not enabled on the command line",
        "--chws": "there is no chws option; OpenType feature tags are "
                  "not enabled on the command line",
        "--cjct": "there is no cjct option; OpenType feature tags are "
                  "not enabled on the command line",
        "--cpct": "there is no cpct option; OpenType feature tags are "
                  "not enabled on the command line",
        "--cpsp": "there is no cpsp option; OpenType feature tags are "
                  "not enabled on the command line",
        "--dist": "there is no dist option; OpenType feature tags are "
                  "not enabled on the command line",
        "--drcs": "there is no drcs option; OpenType feature tags are "
                  "not enabled on the command line",
        "--expt": "there is no expt option; OpenType feature tags are "
                  "not enabled on the command line",
        "--haln": "there is no haln option; OpenType feature tags are "
                  "not enabled on the command line",
        "--halt": "there is no halt option; OpenType feature tags are "
                  "not enabled on the command line",
        "--hist": "there is no hist option; OpenType feature tags are "
                  "not enabled on the command line",
        "--hojo": "there is no hojo option; OpenType feature tags are "
                  "not enabled on the command line",
        "--jalt": "there is no jalt option; OpenType feature tags are "
                  "not enabled on the command line",
        "--jp04": "there is no jp04 option; OpenType feature tags are "
                  "not enabled on the command line",
        "--jp78": "there is no jp78 option; OpenType feature tags are "
                  "not enabled on the command line",
        "--jp83": "there is no jp83 option; OpenType feature tags are "
                  "not enabled on the command line",
        "--jp90": "there is no jp90 option; OpenType feature tags are "
                  "not enabled on the command line",
        "--ljmo": "there is no ljmo option; OpenType feature tags are "
                  "not enabled on the command line",
        "--nalt": "there is no nalt option; OpenType feature tags are "
                  "not enabled on the command line",
        "--nlck": "there is no nlck option; OpenType feature tags are "
                  "not enabled on the command line",
        "--nukt": "there is no nukt option; OpenType feature tags are "
                  "not enabled on the command line",
        "--pref": "there is no pref option; OpenType feature tags are "
                  "not enabled on the command line",
        "--pres": "there is no pres option; OpenType feature tags are "
                  "not enabled on the command line",
        "--pstf": "there is no pstf option; OpenType feature tags are "
                  "not enabled on the command line",
        "--pwid": "there is no pwid option; OpenType feature tags are "
                  "not enabled on the command line",
        "--qwid": "there is no qwid option; OpenType feature tags are "
                  "not enabled on the command line",
        "--rand": "there is no rand option; OpenType feature tags are "
                  "not enabled on the command line",
        "--rphf": "there is no rphf option; OpenType feature tags are "
                  "not enabled on the command line",
        "--tjmo": "there is no tjmo option; OpenType feature tags are "
                  "not enabled on the command line",
        "--twid": "there is no twid option; OpenType feature tags are "
                  "not enabled on the command line",
        "--unic": "there is no unic option; OpenType feature tags are "
                  "not enabled on the command line",
        "--valt": "there is no valt option; OpenType feature tags are "
                  "not enabled on the command line",
        "--vatu": "there is no vatu option; OpenType feature tags are "
                  "not enabled on the command line",
        "--vchw": "there is no vchw option; OpenType feature tags are "
                  "not enabled on the command line",
        "--vhal": "there is no vhal option; OpenType feature tags are "
                  "not enabled on the command line",
        "--vjmo": "there is no vjmo option; OpenType feature tags are "
                  "not enabled on the command line",
        "--vkrn": "there is no vkrn option; OpenType feature tags are "
                  "not enabled on the command line",
        "--vpal": "there is no vpal option; OpenType feature tags are "
                  "not enabled on the command line",
        "--XTRA": "there is no XTRA option; variation axes are not "
                  "selected on the command line",
        "--XOPQ": "there is no XOPQ option; variation axes are not "
                  "selected on the command line",
        "--YOPQ": "there is no YOPQ option; variation axes are not "
                  "selected on the command line",
        "--YTLC": "there is no YTLC option; variation axes are not "
                  "selected on the command line",
        "--YTUC": "there is no YTUC option; variation axes are not "
                  "selected on the command line",
        "--YTAS": "there is no YTAS option; variation axes are not "
                  "selected on the command line",
        "--YTDE": "there is no YTDE option; variation axes are not "
                  "selected on the command line",
        "--YTFI": "there is no YTFI option; variation axes are not "
                  "selected on the command line",
        "--en": "there is no en option; there is no language selection "
                  "-- glyphs are declared in the source",
        "--ja": "there is no ja option; there is no language selection "
                  "-- glyphs are declared in the source",
        "--zh": "there is no zh option; there is no language selection "
                  "-- glyphs are declared in the source",
        "--ko": "there is no ko option; there is no language selection "
                  "-- glyphs are declared in the source",
        "--de": "there is no de option; there is no language selection "
                  "-- glyphs are declared in the source",
        "--fr": "there is no fr option; there is no language selection "
                  "-- glyphs are declared in the source",
        "--es": "there is no es option; there is no language selection "
                  "-- glyphs are declared in the source",
        "--it": "there is no it option; there is no language selection "
                  "-- glyphs are declared in the source",
        "--pt": "there is no pt option; there is no language selection "
                  "-- glyphs are declared in the source",
        "--ru": "there is no ru option; there is no language selection "
                  "-- glyphs are declared in the source",
        "--hiragana": "there is no hiragana option; there is no script "
                  "selection -- glyphs are declared in the "
                  "source",
        "--katakana": "there is no katakana option; there is no script "
                  "selection -- glyphs are declared in the "
                  "source",
        "--kanji": "there is no kanji option; there is no script "
                  "selection -- glyphs are declared in the "
                  "source",
        "--cjk": "there is no cjk option; there is no script selection "
                  "-- glyphs are declared in the source",
        "--digits": "there is no digits option; there is no coverage "
                  "selection -- glyphs are declared in the "
                  "source",
        "--letters": "there is no letters option; there is no coverage "
                  "selection -- glyphs are declared in the "
                  "source",
        "--punctuation": "there is no punctuation option; there is no "
                  "coverage selection -- glyphs are declared in "
                  "the source",
        "--direction": "there is no direction option; CSS text-layout "
                  "properties are not set on the command line "
                  "-- this compiler does not lay out text",
        "--writing-mode": "there is no writing-mode option; CSS "
                  "text-layout properties are not set on the "
                  "command line -- this compiler does not lay "
                  "out text",
        "--hyphens": "there is no hyphens option; CSS text-layout "
                  "properties are not set on the command line "
                  "-- this compiler does not lay out text",
        "--tab-size": "there is no tab-size option; CSS text-layout "
                  "properties are not set on the command line "
                  "-- this compiler does not lay out text",
        "--text-align": "there is no text-align option; CSS text-layout "
                  "properties are not set on the command line "
                  "-- this compiler does not lay out text",
        "--vertical-align": "there is no vertical-align option; CSS "
                  "text-layout properties are not set on the "
                  "command line -- this compiler does not lay "
                  "out text",
        "--overflow-wrap": "there is no overflow-wrap option; CSS "
                  "text-layout properties are not set on the "
                  "command line -- this compiler does not lay "
                  "out text",
        "--word-break": "there is no word-break option; CSS text-layout "
                  "properties are not set on the command line "
                  "-- this compiler does not lay out text",
        "--line-break": "there is no line-break option; CSS text-layout "
                  "properties are not set on the command line "
                  "-- this compiler does not lay out text",
        "--ruby-position": "there is no ruby-position option; CSS "
                  "text-layout properties are not set on the "
                  "command line -- this compiler does not lay "
                  "out text",
        # compiler155: OpenType script tags, the
        # remaining feature tags, CSS text-layout
        # properties, Unicode-block coverage words,
        # and custom variation axes drew the bare
        # unrecognized text (--cher was
        # mis-suggested as --check, --orya as
        # --format, --mong as --config).
        "--latn": "there is no latn option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--cyrl": "there is no cyrl option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--grek": "there is no grek option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--arab": "there is no arab option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--hebr": "there is no hebr option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--hani": "there is no hani option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--hira": "there is no hira option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--hang": "there is no hang option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--deva": "there is no deva option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--beng": "there is no beng option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--taml": "there is no taml option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--telu": "there is no telu option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--knda": "there is no knda option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--mlym": "there is no mlym option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--gujr": "there is no gujr option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--guru": "there is no guru option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--armn": "there is no armn option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--geor": "there is no geor option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--cher": "there is no cher option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--ethi": "there is no ethi option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--laoo": "there is no laoo option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--khmr": "there is no khmr option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--mymr": "there is no mymr option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--sinh": "there is no sinh option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--orya": "there is no orya option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--mong": "there is no mong option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--tibt": "there is no tibt option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--yiii": "there is no yiii option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--bopo": "there is no bopo option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--zyyy": "there is no zyyy option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--zinh": "there is no zinh option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared in "
                          "the source",
        "--abvm": "there is no abvm option; OpenType feature tags are not "
                          "enabled on the command line",
        "--blwm": "there is no blwm option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cswh": "there is no cswh option; OpenType feature tags are not "
                          "enabled on the command line",
        "--curs": "there is no curs option; OpenType feature tags are not "
                          "enabled on the command line",
        "--dtls": "there is no dtls option; OpenType feature tags are not "
                          "enabled on the command line",
        "--flac": "there is no flac option; OpenType feature tags are not "
                          "enabled on the command line",
        "--half": "there is no half option; OpenType feature tags are not "
                          "enabled on the command line",
        "--isol": "there is no isol option; OpenType feature tags are not "
                          "enabled on the command line",
        "--medi": "there is no medi option; OpenType feature tags are not "
                          "enabled on the command line",
        "--fina": "there is no fina option; OpenType feature tags are not "
                          "enabled on the command line",
        "--med2": "there is no med2 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--fin2": "there is no fin2 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--fin3": "there is no fin3 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--rclt": "there is no rclt option; OpenType feature tags are not "
                          "enabled on the command line",
        "--rlig": "there is no rlig option; OpenType feature tags are not "
                          "enabled on the command line",
        "--rtla": "there is no rtla option; OpenType feature tags are not "
                          "enabled on the command line",
        "--rtlm": "there is no rtlm option; OpenType feature tags are not "
                          "enabled on the command line",
        "--ssty": "there is no ssty option; OpenType feature tags are not "
                          "enabled on the command line",
        "--stch": "there is no stch option; OpenType feature tags are not "
                          "enabled on the command line",
        "--titl": "there is no titl option; OpenType feature tags are not "
                          "enabled on the command line",
        "--trad": "there is no trad option; OpenType feature tags are not "
                          "enabled on the command line",
        "--rvrn": "there is no rvrn option; OpenType feature tags are not "
                          "enabled on the command line",
        "--text-indent": "there is no text-indent option; CSS text-layout "
                          "properties are not set on the command line -- "
                          "this compiler does not lay out text",
        "--text-overflow": "there is no text-overflow option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--white-space": "there is no white-space option; CSS text-layout "
                          "properties are not set on the command line -- "
                          "this compiler does not lay out text",
        "--text-decoration": "there is no text-decoration option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--text-shadow": "there is no text-shadow option; CSS text-layout "
                          "properties are not set on the command line -- "
                          "this compiler does not lay out text",
        "--text-justify": "there is no text-justify option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay out "
                          "text",
        "--text-orientation": "there is no text-orientation option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--unicode-bidi": "there is no unicode-bidi option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay out "
                          "text",
        "--initial-letter": "there is no initial-letter option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--hanging-punctuation": "there is no hanging-punctuation option; "
                          "CSS text-layout properties are not set "
                          "on the command line -- this compiler "
                          "does not lay out text",
        "--text-spacing-trim": "there is no text-spacing-trim option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not "
                          "lay out text",
        "--overflow": "there is no overflow option; CSS text-layout "
                          "properties are not set on the command line -- this "
                          "compiler does not lay out text",
        "--basic-latin": "there is no basic-latin option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--latin-1": "there is no latin-1 option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--latin-extended": "there is no latin-extended option; there is "
                          "no coverage selection -- glyphs are declared "
                          "in the source",
        "--general-punctuation": "there is no general-punctuation option; "
                          "there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--currency-symbols": "there is no currency-symbols option; there "
                          "is no coverage selection -- glyphs are "
                          "declared in the source",
        "--mathematical-operators": "there is no mathematical-operators "
                          "option; there is no coverage "
                          "selection -- glyphs are declared in "
                          "the source",
        "--arrows": "there is no arrows option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--dingbats": "there is no dingbats option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--emoticons": "there is no emoticons option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--pictographs": "there is no pictographs option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--SOFT": "there is no SOFT option; variation axes are not "
                          "selected on the command line",
        "--WONK": "there is no WONK option; variation axes are not "
                          "selected on the command line",
        "--CASL": "there is no CASL option; variation axes are not "
                          "selected on the command line",
        "--CRSV": "there is no CRSV option; variation axes are not "
                          "selected on the command line",
        "--MONO": "there is no MONO option; variation axes are not "
                          "selected on the command line",
        # compiler156: further OpenType script
        # tags, feature tags, CSS text-layout
        # properties, Unicode-block coverage
        # words, and custom variation axes drew
        # the bare unrecognized text (--gong was
        # mis-suggested as --config, --falt and
        # --ornm as --format).
        "--adlm": "there is no adlm option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--aghb": "there is no aghb option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--ahom": "there is no ahom option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--armi": "there is no armi option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--avst": "there is no avst option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--bali": "there is no bali option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--bamu": "there is no bamu option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--bass": "there is no bass option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--batk": "there is no batk option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--bhks": "there is no bhks option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--brah": "there is no brah option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--brai": "there is no brai option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--bugi": "there is no bugi option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--buhd": "there is no buhd option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--cakm": "there is no cakm option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--cans": "there is no cans option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--cari": "there is no cari option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--cham": "there is no cham option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--chrs": "there is no chrs option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--copt": "there is no copt option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--cpmn": "there is no cpmn option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--cprt": "there is no cprt option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--diak": "there is no diak option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--dogr": "there is no dogr option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--dsrt": "there is no dsrt option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--dupl": "there is no dupl option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--egyp": "there is no egyp option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--elba": "there is no elba option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--elym": "there is no elym option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--glag": "there is no glag option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--gong": "there is no gong option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--gonm": "there is no gonm option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--goth": "there is no goth option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--gran": "there is no gran option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--hano": "there is no hano option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--hatr": "there is no hatr option; OpenType script tags are not "
                          "selected on the command line -- glyphs are declared "
                          "in the source",
        "--c2pc": "there is no c2pc option; OpenType feature tags are not "
                          "enabled on the command line",
        "--falt": "there is no falt option; OpenType feature tags are not "
                          "enabled on the command line",
        "--hkna": "there is no hkna option; OpenType feature tags are not "
                          "enabled on the command line",
        "--lfbd": "there is no lfbd option; OpenType feature tags are not "
                          "enabled on the command line",
        "--ltra": "there is no ltra option; OpenType feature tags are not "
                          "enabled on the command line",
        "--ltrm": "there is no ltrm option; OpenType feature tags are not "
                          "enabled on the command line",
        "--mset": "there is no mset option; OpenType feature tags are not "
                          "enabled on the command line",
        "--opbd": "there is no opbd option; OpenType feature tags are not "
                          "enabled on the command line",
        "--ornm": "there is no ornm option; OpenType feature tags are not "
                          "enabled on the command line",
        "--pcap": "there is no pcap option; OpenType feature tags are not "
                          "enabled on the command line",
        "--rkrf": "there is no rkrf option; OpenType feature tags are not "
                          "enabled on the command line",
        "--rtbd": "there is no rtbd option; OpenType feature tags are not "
                          "enabled on the command line",
        "--ruby": "there is no ruby option; OpenType feature tags are not "
                          "enabled on the command line",
        "--swsh": "there is no swsh option; OpenType feature tags are not "
                          "enabled on the command line",
        "--tnam": "there is no tnam option; OpenType feature tags are not "
                          "enabled on the command line",
        "--vkna": "there is no vkna option; OpenType feature tags are not "
                          "enabled on the command line",
        "--line-clamp": "there is no line-clamp option; CSS text-layout "
                          "properties are not set on the command line -- this "
                          "compiler does not lay out text",
        "--text-wrap": "there is no text-wrap option; CSS text-layout properties "
                          "are not set on the command line -- this compiler does "
                          "not lay out text",
        "--text-wrap-mode": "there is no text-wrap-mode option; CSS text-layout "
                          "properties are not set on the command line -- this "
                          "compiler does not lay out text",
        "--text-wrap-style": "there is no text-wrap-style option; CSS "
                          "text-layout properties are not set on the command "
                          "line -- this compiler does not lay out text",
        "--text-size-adjust": "there is no text-size-adjust option; CSS "
                          "text-layout properties are not set on the command "
                          "line -- this compiler does not lay out text",
        "--text-autospace": "there is no text-autospace option; CSS text-layout "
                          "properties are not set on the command line -- this "
                          "compiler does not lay out text",
        "--text-box": "there is no text-box option; CSS text-layout properties "
                          "are not set on the command line -- this compiler does "
                          "not lay out text",
        "--text-box-trim": "there is no text-box-trim option; CSS text-layout "
                          "properties are not set on the command line -- this "
                          "compiler does not lay out text",
        "--text-box-edge": "there is no text-box-edge option; CSS text-layout "
                          "properties are not set on the command line -- this "
                          "compiler does not lay out text",
        "--text-emphasis": "there is no text-emphasis option; CSS text-layout "
                          "properties are not set on the command line -- this "
                          "compiler does not lay out text",
        "--ruby-align": "there is no ruby-align option; CSS text-layout "
                          "properties are not set on the command line -- this "
                          "compiler does not lay out text",
        "--text-spacing": "there is no text-spacing option; CSS text-layout "
                          "properties are not set on the command line -- this "
                          "compiler does not lay out text",
        "--text-underline-offset": "there is no text-underline-offset option; "
                          "CSS text-layout properties are not set on the command "
                          "line -- this compiler does not lay out text",
        "--letterlike-symbols": "there is no letterlike-symbols option; there is "
                          "no coverage selection -- glyphs are declared in the "
                          "source",
        "--number-forms": "there is no number-forms option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--miscellaneous-symbols": "there is no miscellaneous-symbols option; "
                          "there is no coverage selection -- glyphs are declared "
                          "in the source",
        "--miscellaneous-technical": "there is no miscellaneous-technical "
                          "option; there is no coverage selection -- glyphs are "
                          "declared in the source",
        "--control-pictures": "there is no control-pictures option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--enclosed-alphanumerics": "there is no enclosed-alphanumerics option; "
                          "there is no coverage selection -- glyphs are declared "
                          "in the source",
        "--box-drawing": "there is no box-drawing option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--block-elements": "there is no block-elements option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--geometric-shapes": "there is no geometric-shapes option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--braille-patterns": "there is no braille-patterns option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--FILL": "there is no FILL option; variation axes are not selected on "
                          "the command line",
        "--ROND": "there is no ROND option; variation axes are not selected on "
                          "the command line",
        "--BNCE": "there is no BNCE option; variation axes are not selected on "
                          "the command line",
        "--INFM": "there is no INFM option; variation axes are not selected on "
                          "the command line",
        "--SPAC": "there is no SPAC option; variation axes are not selected on "
                          "the command line",
        # compiler157: further OpenType script
        # tags, feature tags, CSS text-layout
        # properties, Unicode-block coverage
        # words, and custom variation axes drew
        # the bare unrecognized text (--modi was
        # mis-suggested as --mode).
        "--hluw": "there is no hluw option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--hmng": "there is no hmng option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--hmnp": "there is no hmnp option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--hrkt": "there is no hrkt option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--hung": "there is no hung option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--java": "there is no java option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--kali": "there is no kali option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--khar": "there is no khar option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--khoj": "there is no khoj option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--kits": "there is no kits option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--kthi": "there is no kthi option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--lana": "there is no lana option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--lepc": "there is no lepc option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--limb": "there is no limb option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--lina": "there is no lina option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--linb": "there is no linb option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--lisu": "there is no lisu option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--lyci": "there is no lyci option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--lydi": "there is no lydi option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--mahj": "there is no mahj option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--maka": "there is no maka option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--mand": "there is no mand option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--mani": "there is no mani option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--marc": "there is no marc option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--mend": "there is no mend option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--merc": "there is no merc option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--mero": "there is no mero option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--modi": "there is no modi option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--mroo": "there is no mroo option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--mtei": "there is no mtei option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--mult": "there is no mult option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--narb": "there is no narb option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--nbat": "there is no nbat option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--nkoo": "there is no nkoo option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--nshu": "there is no nshu option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--ogam": "there is no ogam option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--mgrk": "there is no mgrk option; OpenType feature tags are not "
                          "enabled on the command line",
        "--ss02": "there is no ss02 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--ss03": "there is no ss03 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--ss04": "there is no ss04 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--ss05": "there is no ss05 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--ss06": "there is no ss06 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--ss07": "there is no ss07 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--ss08": "there is no ss08 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--ss09": "there is no ss09 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--ss10": "there is no ss10 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv02": "there is no cv02 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv03": "there is no cv03 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv04": "there is no cv04 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv05": "there is no cv05 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv06": "there is no cv06 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv07": "there is no cv07 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--text-decoration-line": "there is no text-decoration-line "
                          "option; CSS text-layout properties are not set "
                          "on the command line -- this compiler does not "
                          "lay out text",
        "--text-decoration-color": "there is no text-decoration-color "
                          "option; CSS text-layout properties are not set "
                          "on the command line -- this compiler does not "
                          "lay out text",
        "--text-decoration-style": "there is no text-decoration-style "
                          "option; CSS text-layout properties are not set "
                          "on the command line -- this compiler does not "
                          "lay out text",
        "--text-decoration-thickness": "there is no "
                          "text-decoration-thickness option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay out "
                          "text",
        "--text-underline-position": "there is no text-underline-position "
                          "option; CSS text-layout properties are not set "
                          "on the command line -- this compiler does not "
                          "lay out text",
        "--text-emphasis-position": "there is no text-emphasis-position "
                          "option; CSS text-layout properties are not set "
                          "on the command line -- this compiler does not "
                          "lay out text",
        "--text-emphasis-color": "there is no text-emphasis-color option; "
                          "CSS text-layout properties are not set on the "
                          "command line -- this compiler does not lay out "
                          "text",
        "--text-emphasis-style": "there is no text-emphasis-style option; "
                          "CSS text-layout properties are not set on the "
                          "command line -- this compiler does not lay out "
                          "text",
        "--ruby-overhang": "there is no ruby-overhang option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay out "
                          "text",
        "--overflow-x": "there is no overflow-x option; CSS text-layout "
                          "properties are not set on the command line -- "
                          "this compiler does not lay out text",
        "--overflow-y": "there is no overflow-y option; CSS text-layout "
                          "properties are not set on the command line -- "
                          "this compiler does not lay out text",
        "--word-wrap": "there is no word-wrap option; CSS text-layout "
                          "properties are not set on the command line -- "
                          "this compiler does not lay out text",
        "--text-align-last": "there is no text-align-last option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay out "
                          "text",
        "--lao": "there is no lao option; there is no coverage selection "
                          "-- glyphs are declared in the source",
        "--tibetan": "there is no tibetan option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--myanmar": "there is no myanmar option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--bopomofo": "there is no bopomofo option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--kanbun": "there is no kanbun option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--enclosed-cjk": "there is no enclosed-cjk option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--cjk-symbols": "there is no cjk-symbols option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--halfwidth-forms": "there is no halfwidth-forms option; there "
                          "is no coverage selection -- glyphs are "
                          "declared in the source",
        "--fullwidth-forms": "there is no fullwidth-forms option; there "
                          "is no coverage selection -- glyphs are "
                          "declared in the source",
        "--vertical-forms": "there is no vertical-forms option; there is "
                          "no coverage selection -- glyphs are declared "
                          "in the source",
        "--HEXP": "there is no HEXP option; variation axes are not "
                          "selected on the command line",
        "--SERE": "there is no SERE option; variation axes are not "
                          "selected on the command line",
        "--SERF": "there is no SERF option; variation axes are not "
                          "selected on the command line",
        "--SRIF": "there is no SRIF option; variation axes are not "
                          "selected on the command line",
        "--VROT": "there is no VROT option; variation axes are not "
                          "selected on the command line",
        # compiler158: further OpenType script
        # tags, feature tags, CSS text-layout
        # properties, Unicode-block coverage
        # words, and custom variation axes drew
        # the bare unrecognized text (--osma and
        # --sora were mis-suggested as --format,
        # --phlp as --help).
        "--geok": "there is no geok option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--newa": "there is no newa option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--olch": "there is no olch option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--orkh": "there is no orkh option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--osge": "there is no osge option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--osma": "there is no osma option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--palm": "there is no palm option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--pauc": "there is no pauc option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--perm": "there is no perm option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--phag": "there is no phag option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--phlp": "there is no phlp option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--phnx": "there is no phnx option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--plrd": "there is no plrd option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--prti": "there is no prti option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--rjng": "there is no rjng option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--runr": "there is no runr option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--samr": "there is no samr option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--sarb": "there is no sarb option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--saur": "there is no saur option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--sgnw": "there is no sgnw option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--shaw": "there is no shaw option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--sind": "there is no sind option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--sora": "there is no sora option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--sund": "there is no sund option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--sylo": "there is no sylo option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--syrc": "there is no syrc option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--tagb": "there is no tagb option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--tale": "there is no tale option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--talu": "there is no talu option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--tang": "there is no tang option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--tavt": "there is no tavt option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--tfng": "there is no tfng option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--thaa": "there is no thaa option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--tirh": "there is no tirh option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--tnsa": "there is no tnsa option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--ugaa": "there is no ugaa option; OpenType script "
                          "tags are not selected on the command line -- "
                          "glyphs are declared in the source",
        "--ss11": "there is no ss11 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--ss12": "there is no ss12 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--ss13": "there is no ss13 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--ss14": "there is no ss14 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--ss15": "there is no ss15 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--ss16": "there is no ss16 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--ss17": "there is no ss17 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--ss18": "there is no ss18 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv08": "there is no cv08 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv09": "there is no cv09 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv10": "there is no cv10 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv11": "there is no cv11 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv12": "there is no cv12 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv13": "there is no cv13 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv14": "there is no cv14 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv15": "there is no cv15 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--text-underline": "there is no text-underline option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--text-emphasis-skip": "there is no text-emphasis-skip option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--text-emphasis-skip-ink": "there is no text-emphasis-skip-ink option; "
                          "CSS text-layout properties are not set on "
                          "the command line -- this compiler does not "
                          "lay out text",
        "--overflow-anchor": "there is no overflow-anchor option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--overflow-block": "there is no overflow-block option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--overflow-inline": "there is no overflow-inline option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--hyphenate-character": "there is no hyphenate-character option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--white-space-collapse": "there is no white-space-collapse option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--text-combine-upright": "there is no text-combine-upright option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--ruby-merge": "there is no ruby-merge option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--font-variant-alternates": "there is no font-variant-alternates option; "
                          "CSS text-layout properties are not set on "
                          "the command line -- this compiler does not "
                          "lay out text",
        "--mongolian": "there is no mongolian option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--sinhala": "there is no sinhala option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--oriya": "there is no oriya option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--cjk-unified": "there is no cjk-unified option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--combining-diacritical": "there is no combining-diacritical option; "
                          "there is no coverage selection -- glyphs are "
                          "declared in the source",
        "--superscripts": "there is no superscripts option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--subscripts": "there is no subscripts option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--small-form-variants": "there is no small-form-variants option; "
                          "there is no coverage selection -- glyphs are "
                          "declared in the source",
        "--arabic-presentation": "there is no arabic-presentation option; "
                          "there is no coverage selection -- glyphs are "
                          "declared in the source",
        "--runic": "there is no runic option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--EDPT": "there is no EDPT option; variation axes are "
                          "not selected on the command line",
        "--EHLT": "there is no EHLT option; variation axes are "
                          "not selected on the command line",
        "--XROT": "there is no XROT option; variation axes are "
                          "not selected on the command line",
        "--YROT": "there is no YROT option; variation axes are "
                          "not selected on the command line",
        "--ZROT": "there is no ZROT option; variation axes are "
                          "not selected on the command line",
        "--BLED": "there is no BLED option; variation axes are "
                          "not selected on the command line",
        "--SCAN": "there is no SCAN option; variation axes are "
                          "not selected on the command line",
        # compiler159: further OpenType script
        # tags, feature tags, CSS text-layout
        # properties, and Unicode-block coverage
        # words drew the bare unrecognized text.
        "--vith": "there is no vith option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--wara": "there is no wara option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--wcho": "there is no wcho option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--xpeo": "there is no xpeo option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--xsux": "there is no xsux option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--zanb": "there is no zanb option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--zzzz": "there is no zzzz option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--olck": "there is no olck option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--tglg": "there is no tglg option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--vaii": "there is no vaii option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--byzm": "there is no byzm option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--dev2": "there is no dev2 option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--mym2": "there is no mym2 option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--syre": "there is no syre option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--syrj": "there is no syrj option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--syrn": "there is no syrn option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--kawi": "there is no kawi option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--nagm": "there is no nagm option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--ss19": "there is no ss19 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--ss20": "there is no ss20 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv16": "there is no cv16 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv17": "there is no cv17 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv18": "there is no cv18 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv19": "there is no cv19 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv20": "there is no cv20 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv21": "there is no cv21 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv22": "there is no cv22 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv23": "there is no cv23 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv24": "there is no cv24 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv25": "there is no cv25 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv26": "there is no cv26 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv27": "there is no cv27 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv28": "there is no cv28 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv29": "there is no cv29 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cfar": "there is no cfar option; OpenType feature tags are not "
                          "enabled on the command line",
        "--psts": "there is no psts option; OpenType feature tags are not "
                          "enabled on the command line",
        "--rjmo": "there is no rjmo option; OpenType feature tags are not "
                          "enabled on the command line",
        "--text-kashida-space": "there is no text-kashida-space option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay out "
                          "text",
        "--font-variant-emoji": "there is no font-variant-emoji option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay out "
                          "text",
        "--font-width": "there is no font-width option; CSS text-layout "
                          "properties are not set on the command line -- "
                          "this compiler does not lay out text",
        "--text-decoration-skip": "there is no text-decoration-skip option; "
                          "CSS text-layout properties are not set on the "
                          "command line -- this compiler does not lay out "
                          "text",
        "--text-decoration-skip-ink": "there is no text-decoration-skip-ink "
                          "option; CSS text-layout properties are not set "
                          "on the command line -- this compiler does not "
                          "lay out text",
        "--text-justify-trim": "there is no text-justify-trim option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay out "
                          "text",
        "--font-synthesis-weight": "there is no font-synthesis-weight "
                          "option; CSS text-layout properties are not set "
                          "on the command line -- this compiler does not "
                          "lay out text",
        "--font-synthesis-style": "there is no font-synthesis-style option; "
                          "CSS text-layout properties are not set on the "
                          "command line -- this compiler does not lay out "
                          "text",
        "--font-synthesis-small-caps": "there is no "
                          "font-synthesis-small-caps option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay out "
                          "text",
        "--font-synthesis-position": "there is no font-synthesis-position "
                          "option; CSS text-layout properties are not set "
                          "on the command line -- this compiler does not "
                          "lay out text",
        "--hyphenate-limit-chars": "there is no hyphenate-limit-chars "
                          "option; CSS text-layout properties are not set "
                          "on the command line -- this compiler does not "
                          "lay out text",
        "--canadian-syllabics": "there is no canadian-syllabics option; "
                          "there is no coverage selection -- glyphs are "
                          "declared in the source",
        "--ogham": "there is no ogham option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--hanunoo": "there is no hanunoo option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--buhid": "there is no buhid option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--tagbanwa": "there is no tagbanwa option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--khmer": "there is no khmer option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--limbu": "there is no limbu option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--tai-le": "there is no tai-le option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--linear-b": "there is no linear-b option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--ugaritic": "there is no ugaritic option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--shavian": "there is no shavian option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--osmanya": "there is no osmanya option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--cypriot": "there is no cypriot option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--braille": "there is no braille option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--buginese": "there is no buginese option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--coptic": "there is no coptic option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--glagolitic": "there is no glagolitic option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--tifinagh": "there is no tifinagh option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--syloti-nagari": "there is no syloti-nagari option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--old-persian": "there is no old-persian option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--kharoshthi": "there is no kharoshthi option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--balinese": "there is no balinese option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--cuneiform": "there is no cuneiform option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--phoenician": "there is no phoenician option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--phags-pa": "there is no phags-pa option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--linear-a": "there is no linear-a option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--egyptian-hieroglyphs": "there is no egyptian-hieroglyphs option; "
                          "there is no coverage selection -- glyphs are "
                          "declared in the source",
        "--anatolian-hieroglyphs": "there is no anatolian-hieroglyphs "
                          "option; there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--imperial-aramaic": "there is no imperial-aramaic option; there "
                          "is no coverage selection -- glyphs are declared "
                          "in the source",
        "--palmyrene": "there is no palmyrene option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--nabataean": "there is no nabataean option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--hatran": "there is no hatran option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        # compiler160: further OpenType script
        # tags, feature tags, CSS text-layout
        # properties, and Unicode-block coverage
        # words drew the bare unrecognized text
        # (--mro/--ol-chiki drew a wrong
        # did-you-mean instead).
        "--aran": "there is no aran option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--cyrs": "there is no cyrs option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--dolo": "there is no dolo option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--mro": "there is no mro option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--nko": "there is no nko option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--phlv": "there is no phlv option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--qaac": "there is no qaac option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--qaai": "there is no qaai option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--rohg": "there is no rohg option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--shui": "there is no shui option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--soyo": "there is no soyo option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--tagl": "there is no tagl option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--takr": "there is no takr option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--toto": "there is no toto option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--ugar": "there is no ugar option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--vai": "there is no vai option; OpenType script tags are not "
                          "selected on the command line -- glyphs are "
                          "declared in the source",
        "--zmth": "there is no zmth option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--zsym": "there is no zsym option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--hngl": "there is no hngl option; OpenType feature tags are "
                          "not enabled on the command line",
        "--pkna": "there is no pkna option; OpenType feature tags are "
                          "not enabled on the command line",
        "--smpl": "there is no smpl option; OpenType feature tags are "
                          "not enabled on the command line",
        "--vrtr": "there is no vrtr option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv30": "there is no cv30 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv31": "there is no cv31 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv32": "there is no cv32 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv33": "there is no cv33 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv34": "there is no cv34 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv35": "there is no cv35 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv36": "there is no cv36 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv37": "there is no cv37 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv38": "there is no cv38 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv39": "there is no cv39 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv40": "there is no cv40 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv41": "there is no cv41 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv42": "there is no cv42 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv43": "there is no cv43 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv44": "there is no cv44 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv45": "there is no cv45 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--hyphenate-limit-zone": "there is no hyphenate-limit-zone "
                          "option; CSS text-layout properties are not "
                          "set on the command line -- this compiler "
                          "does not lay out text",
        "--hyphenate-limit-lines": "there is no hyphenate-limit-lines "
                          "option; CSS text-layout properties are not "
                          "set on the command line -- this compiler "
                          "does not lay out text",
        "--hyphenate-limit-last": "there is no hyphenate-limit-last "
                          "option; CSS text-layout properties are not "
                          "set on the command line -- this compiler "
                          "does not lay out text",
        "--font-size-adjust": "there is no font-size-adjust option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--samaritan": "there is no samaritan option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--mandaic": "there is no mandaic option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--syriac": "there is no syriac option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--thaana": "there is no thaana option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--tagalog": "there is no tagalog option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--cypriot-syllabary": "there is no cypriot-syllabary option; "
                          "there is no coverage selection -- glyphs are "
                          "declared in the source",
        "--old-italic": "there is no old-italic option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--gothic": "there is no gothic option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--deseret": "there is no deseret option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--avestan": "there is no avestan option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--inscriptional-pahlavi": "there is no inscriptional-pahlavi "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--inscriptional-parthian": "there is no inscriptional-parthian "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--javanese": "there is no javanese option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--kaithi": "there is no kaithi option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--lepcha": "there is no lepcha option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--ol-chiki": "there is no ol-chiki option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--rejang": "there is no rejang option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--saurashtra": "there is no saurashtra option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--sundanese": "there is no sundanese option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--tai-tham": "there is no tai-tham option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--tai-viet": "there is no tai-viet option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--batak": "there is no batak option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--brahmi": "there is no brahmi option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--chakma": "there is no chakma option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--meroitic-cursive": "there is no meroitic-cursive option; "
                          "there is no coverage selection -- glyphs are "
                          "declared in the source",
        "--meroitic-hieroglyphs": "there is no meroitic-hieroglyphs "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--miao": "there is no miao option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--sharada": "there is no sharada option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--sora-sompeng": "there is no sora-sompeng option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--bamum": "there is no bamum option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--bassa-vah": "there is no bassa-vah option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--caucasian-albanian": "there is no caucasian-albanian option; "
                          "there is no coverage selection -- glyphs are "
                          "declared in the source",
        "--duployan": "there is no duployan option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--elbasan": "there is no elbasan option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--grantha": "there is no grantha option; there is no coverage "
                          "selection -- glyphs are declared in the "
                          "source",
        "--pahaw-hmong": "there is no pahaw-hmong option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--pau-cin-hau": "there is no pau-cin-hau option; there is no "
                          "coverage selection -- glyphs are declared in "
                          "the source",
        "--psalter-pahlavi": "there is no psalter-pahlavi option; there "
                          "is no coverage selection -- glyphs are "
                          "declared in the source",
        # compiler161: further OpenType script
        # tags, feature tags, CSS/SVG text
        # properties, and Unicode-block coverage
        # words drew the bare unrecognized text.
        "--bng2": "there is no bng2 option; OpenType script "
                          "tags are not selected on the command line "
                          "-- glyphs are declared in the source",
        "--diac": "there is no diac option; OpenType script "
                          "tags are not selected on the command line "
                          "-- glyphs are declared in the source",
        "--gujr2": "there is no gujr2 option; OpenType script "
                          "tags are not selected on the command line "
                          "-- glyphs are declared in the source",
        "--han2": "there is no han2 option; OpenType script "
                          "tags are not selected on the command line "
                          "-- glyphs are declared in the source",
        "--lao2": "there is no lao2 option; OpenType script "
                          "tags are not selected on the command line "
                          "-- glyphs are declared in the source",
        "--mcre": "there is no mcre option; OpenType script "
                          "tags are not selected on the command line "
                          "-- glyphs are declared in the source",
        "--mly2": "there is no mly2 option; OpenType script "
                          "tags are not selected on the command line "
                          "-- glyphs are declared in the source",
        "--mro2": "there is no mro2 option; OpenType script "
                          "tags are not selected on the command line "
                          "-- glyphs are declared in the source",
        "--nko2": "there is no nko2 option; OpenType script "
                          "tags are not selected on the command line "
                          "-- glyphs are declared in the source",
        "--shrd": "there is no shrd option; OpenType script "
                          "tags are not selected on the command line "
                          "-- glyphs are declared in the source",
        "--vai2": "there is no vai2 option; OpenType script "
                          "tags are not selected on the command line "
                          "-- glyphs are declared in the source",
        "--cv46": "there is no cv46 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv47": "there is no cv47 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv48": "there is no cv48 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv49": "there is no cv49 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv50": "there is no cv50 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv51": "there is no cv51 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv52": "there is no cv52 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv53": "there is no cv53 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv54": "there is no cv54 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv55": "there is no cv55 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv56": "there is no cv56 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv57": "there is no cv57 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv58": "there is no cv58 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv59": "there is no cv59 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv60": "there is no cv60 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--cv61": "there is no cv61 option; OpenType feature "
                          "tags are not enabled on the command line",
        "--font-variant-math": "there is no font-variant-math option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--text-anchor": "there is no text-anchor option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--dominant-baseline": "there is no dominant-baseline option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--alignment-baseline": "there is no alignment-baseline option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--baseline-shift": "there is no baseline-shift option; CSS "
                          "text-layout properties are not set on the "
                          "command line -- this compiler does not lay "
                          "out text",
        "--glyph-orientation-horizontal": "there is no glyph-orientation-horizontal "
                          "option; CSS text-layout properties are not "
                          "set on the command line -- this compiler "
                          "does not lay out text",
        "--glyph-orientation-vertical": "there is no glyph-orientation-vertical "
                          "option; CSS text-layout properties are not "
                          "set on the command line -- this compiler "
                          "does not lay out text",
        "--linear-b-syllabary": "there is no linear-b-syllabary option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--linear-b-ideograms": "there is no linear-b-ideograms option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--aegean-numbers": "there is no aegean-numbers option; there "
                          "is no coverage selection -- glyphs are "
                          "declared in the source",
        "--ancient-greek-numbers": "there is no ancient-greek-numbers option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--ancient-symbols": "there is no ancient-symbols option; there "
                          "is no coverage selection -- glyphs are "
                          "declared in the source",
        "--phaistos-disc": "there is no phaistos-disc option; there is "
                          "no coverage selection -- glyphs are "
                          "declared in the source",
        "--lycian": "there is no lycian option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--lydian": "there is no lydian option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--carian": "there is no carian option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--old-south-arabian": "there is no old-south-arabian option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--old-north-arabian": "there is no old-north-arabian option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--manichaean": "there is no manichaean option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--old-turkic": "there is no old-turkic option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--old-hungarian": "there is no old-hungarian option; there is "
                          "no coverage selection -- glyphs are "
                          "declared in the source",
        "--hanifi-rohingya": "there is no hanifi-rohingya option; there "
                          "is no coverage selection -- glyphs are "
                          "declared in the source",
        "--rumi-numeral-symbols": "there is no rumi-numeral-symbols option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--yezidi": "there is no yezidi option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--arabic-extended-b": "there is no arabic-extended-b option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--devanagari-extended-a": "there is no devanagari-extended-a option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--znamenny-musical-notation": "there is no znamenny-musical-notation "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--cypro-minoan": "there is no cypro-minoan option; there is "
                          "no coverage selection -- glyphs are "
                          "declared in the source",
        "--old-uyghur": "there is no old-uyghur option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--tangut": "there is no tangut option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--tangut-components": "there is no tangut-components option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--khitan-small-script": "there is no khitan-small-script option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--nushu": "there is no nushu option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--shorthand-format-controls": "there is no shorthand-format-controls "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--znamenny": "there is no znamenny option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--musical-symbols": "there is no musical-symbols option; there "
                          "is no coverage selection -- glyphs are "
                          "declared in the source",
        "--ancient-greek-musical-notation": "there is no ancient-greek-musical-notation "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--byzantine-musical-symbols": "there is no byzantine-musical-symbols "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--counting-rod-numerals": "there is no counting-rod-numerals option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--mathematical-alphanumeric-symbols": "there is no "
                          "mathematical-alphanumeric-symbols option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--mahjong-tiles": "there is no mahjong-tiles option; there is "
                          "no coverage selection -- glyphs are "
                          "declared in the source",
        "--domino-tiles": "there is no domino-tiles option; there is "
                          "no coverage selection -- glyphs are "
                          "declared in the source",
        "--playing-cards": "there is no playing-cards option; there is "
                          "no coverage selection -- glyphs are "
                          "declared in the source",
        "--enclosed-alphanumeric-supplement": "there is no "
                          "enclosed-alphanumeric-supplement option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--enclosed-ideographic-supplement": "there is no "
                          "enclosed-ideographic-supplement option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--miscellaneous-symbols-and-pictographs": "there is no "
                          "miscellaneous-symbols-and-pictographs "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--transport-and-map-symbols": "there is no transport-and-map-symbols "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--alchemical-symbols": "there is no alchemical-symbols option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--geometric-shapes-extended": "there is no geometric-shapes-extended "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--supplemental-arrows-c": "there is no supplemental-arrows-c option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--supplemental-symbols-and-pictographs": "there is no "
                          "supplemental-symbols-and-pictographs "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--chess-symbols": "there is no chess-symbols option; there is "
                          "no coverage selection -- glyphs are "
                          "declared in the source",
        "--symbols-and-pictographs-extended-a": "there is no "
                          "symbols-and-pictographs-extended-a option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        # compiler162: further OpenType script
        # tags, feature tags, and Unicode-block
        # coverage words drew the bare
        # unrecognized text.
        "--latf": "there is no latf option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--latg": "there is no latg option; OpenType script tags are "
                          "not selected on the command line -- glyphs "
                          "are declared in the source",
        "--cv62": "there is no cv62 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv63": "there is no cv63 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv64": "there is no cv64 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv65": "there is no cv65 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv66": "there is no cv66 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv67": "there is no cv67 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv68": "there is no cv68 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv69": "there is no cv69 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv70": "there is no cv70 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv71": "there is no cv71 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv72": "there is no cv72 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv73": "there is no cv73 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv74": "there is no cv74 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv75": "there is no cv75 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv76": "there is no cv76 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--cv77": "there is no cv77 option; OpenType feature tags are "
                          "not enabled on the command line",
        "--latin-1-supplement": "there is no latin-1-supplement "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--latin-extended-a": "there is no latin-extended-a option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--latin-extended-b": "there is no latin-extended-b option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--ipa-extensions": "there is no ipa-extensions option; there "
                          "is no coverage selection -- glyphs are "
                          "declared in the source",
        "--spacing-modifier-letters": "there is no "
                          "spacing-modifier-letters option; there is "
                          "no coverage selection -- glyphs are "
                          "declared in the source",
        "--combining-diacritical-marks": "there is no "
                          "combining-diacritical-marks option; there "
                          "is no coverage selection -- glyphs are "
                          "declared in the source",
        "--greek-and-coptic": "there is no greek-and-coptic option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--cyrillic-supplement": "there is no cyrillic-supplement "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--arabic-supplement": "there is no arabic-supplement option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--syriac-supplement": "there is no syriac-supplement option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--arabic-extended-a": "there is no arabic-extended-a option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--hangul-jamo": "there is no hangul-jamo option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--ethiopic-supplement": "there is no ethiopic-supplement "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--canadian-aboriginal-syllabics": "there is no "
                          "canadian-aboriginal-syllabics option; there "
                          "is no coverage selection -- glyphs are "
                          "declared in the source",
        "--new-tai-lue": "there is no new-tai-lue option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--combining-diacritical-marks-extended": "there is no "
                          "combining-diacritical-marks-extended "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--cyrillic-extended-b": "there is no cyrillic-extended-b "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--georgian-extended": "there is no georgian-extended option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--sundanese-supplement": "there is no sundanese-supplement "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--vedic-extensions": "there is no vedic-extensions option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--phonetic-extensions": "there is no phonetic-extensions "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--phonetic-extensions-supplement": "there is no "
                          "phonetic-extensions-supplement option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--combining-diacritical-marks-supplement": "there is no "
                          "combining-diacritical-marks-supplement "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--latin-extended-additional": "there is no "
                          "latin-extended-additional option; there is "
                          "no coverage selection -- glyphs are "
                          "declared in the source",
        "--greek-extended": "there is no greek-extended option; there "
                          "is no coverage selection -- glyphs are "
                          "declared in the source",
        "--superscripts-and-subscripts": "there is no "
                          "superscripts-and-subscripts option; there "
                          "is no coverage selection -- glyphs are "
                          "declared in the source",
        "--combining-diacritical-marks-for-symbols": "there is no "
                          "combining-diacritical-marks-for-symbols "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--optical-character-recognition": "there is no "
                          "optical-character-recognition option; there "
                          "is no coverage selection -- glyphs are "
                          "declared in the source",
        "--miscellaneous-mathematical-symbols-a": "there is no "
                          "miscellaneous-mathematical-symbols-a "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--supplemental-arrows-a": "there is no supplemental-arrows-a "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--supplemental-arrows-b": "there is no supplemental-arrows-b "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--miscellaneous-mathematical-symbols-b": "there is no "
                          "miscellaneous-mathematical-symbols-b "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--supplemental-mathematical-operators": "there is no "
                          "supplemental-mathematical-operators option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--miscellaneous-symbols-and-arrows": "there is no "
                          "miscellaneous-symbols-and-arrows option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--latin-extended-c": "there is no latin-extended-c option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--georgian-supplement": "there is no georgian-supplement "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--ethiopic-extended": "there is no ethiopic-extended option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--cyrillic-extended-a": "there is no cyrillic-extended-a "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--supplemental-punctuation": "there is no "
                          "supplemental-punctuation option; there is "
                          "no coverage selection -- glyphs are "
                          "declared in the source",
        "--cjk-radicals-supplement": "there is no "
                          "cjk-radicals-supplement option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--kangxi-radicals": "there is no kangxi-radicals option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--ideographic-description-characters": "there is no "
                          "ideographic-description-characters option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--cjk-symbols-and-punctuation": "there is no "
                          "cjk-symbols-and-punctuation option; there "
                          "is no coverage selection -- glyphs are "
                          "declared in the source",
        "--hangul-compatibility-jamo": "there is no "
                          "hangul-compatibility-jamo option; there is "
                          "no coverage selection -- glyphs are "
                          "declared in the source",
        "--bopomofo-extended": "there is no bopomofo-extended option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--cjk-strokes": "there is no cjk-strokes option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--katakana-phonetic-extensions": "there is no "
                          "katakana-phonetic-extensions option; there "
                          "is no coverage selection -- glyphs are "
                          "declared in the source",
        "--enclosed-cjk-letters-and-months": "there is no "
                          "enclosed-cjk-letters-and-months option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--cjk-compatibility": "there is no cjk-compatibility option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--cjk-unified-ideographs-extension-a": "there is no "
                          "cjk-unified-ideographs-extension-a option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--yijing-hexagram-symbols": "there is no "
                          "yijing-hexagram-symbols option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--cjk-unified-ideographs": "there is no "
                          "cjk-unified-ideographs option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--yi-syllables": "there is no yi-syllables option; there is "
                          "no coverage selection -- glyphs are "
                          "declared in the source",
        "--yi-radicals": "there is no yi-radicals option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--modifier-tone-letters": "there is no modifier-tone-letters "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--latin-extended-d": "there is no latin-extended-d option; "
                          "there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--common-indic-number-forms": "there is no "
                          "common-indic-number-forms option; there is "
                          "no coverage selection -- glyphs are "
                          "declared in the source",
        "--devanagari-extended": "there is no devanagari-extended "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--kayah-li": "there is no kayah-li option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--hangul-jamo-extended-a": "there is no "
                          "hangul-jamo-extended-a option; there is no "
                          "coverage selection -- glyphs are declared "
                          "in the source",
        "--myanmar-extended-b": "there is no myanmar-extended-b "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        "--myanmar-extended-a": "there is no myanmar-extended-a "
                          "option; there is no coverage selection -- "
                          "glyphs are declared in the source",
        # compiler163: further OpenType feature
        # tags and Unicode-block coverage words
        # drew the bare unrecognized text.
        "--cv78": "there is no cv78 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv79": "there is no cv79 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv80": "there is no cv80 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv81": "there is no cv81 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv82": "there is no cv82 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv83": "there is no cv83 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv84": "there is no cv84 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv85": "there is no cv85 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv86": "there is no cv86 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv87": "there is no cv87 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv88": "there is no cv88 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv89": "there is no cv89 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv90": "there is no cv90 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv91": "there is no cv91 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv92": "there is no cv92 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv93": "there is no cv93 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv94": "there is no cv94 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv95": "there is no cv95 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv96": "there is no cv96 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv97": "there is no cv97 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv98": "there is no cv98 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--cv99": "there is no cv99 option; OpenType feature tags are not "
                          "enabled on the command line",
        "--latin-extended-e": "there is no latin-extended-e option; there is "
                          "no coverage selection -- glyphs are declared in "
                          "the source",
        "--cherokee-supplement": "there is no cherokee-supplement option; "
                          "there is no coverage selection -- glyphs are "
                          "declared in the source",
        "--meetei-mayek": "there is no meetei-mayek option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--hangul-syllables": "there is no hangul-syllables option; there is "
                          "no coverage selection -- glyphs are declared in "
                          "the source",
        "--hangul-jamo-extended-b": "there is no hangul-jamo-extended-b "
                          "option; there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--high-surrogates": "there is no high-surrogates option; there is "
                          "no coverage selection -- glyphs are declared in "
                          "the source",
        "--high-private-use-surrogates": "there is no "
                          "high-private-use-surrogates option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--low-surrogates": "there is no low-surrogates option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--private-use-area": "there is no private-use-area option; there is "
                          "no coverage selection -- glyphs are declared in "
                          "the source",
        "--cjk-compatibility-ideographs": "there is no "
                          "cjk-compatibility-ideographs option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--alphabetic-presentation-forms": "there is no "
                          "alphabetic-presentation-forms option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--arabic-presentation-forms-a": "there is no "
                          "arabic-presentation-forms-a option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--variation-selectors": "there is no variation-selectors option; "
                          "there is no coverage selection -- glyphs are "
                          "declared in the source",
        "--combining-half-marks": "there is no combining-half-marks option; "
                          "there is no coverage selection -- glyphs are "
                          "declared in the source",
        "--cjk-compatibility-forms": "there is no cjk-compatibility-forms "
                          "option; there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--arabic-presentation-forms-b": "there is no "
                          "arabic-presentation-forms-b option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--halfwidth-and-fullwidth-forms": "there is no "
                          "halfwidth-and-fullwidth-forms option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--specials": "there is no specials option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--coptic-epact-numbers": "there is no coptic-epact-numbers option; "
                          "there is no coverage selection -- glyphs are "
                          "declared in the source",
        "--old-permic": "there is no old-permic option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--osage": "there is no osage option; there is no coverage selection "
                          "-- glyphs are declared in the source",
        "--vithkuqi": "there is no vithkuqi option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--latin-extended-f": "there is no latin-extended-f option; there is "
                          "no coverage selection -- glyphs are declared in "
                          "the source",
        "--latin-extended-g": "there is no latin-extended-g option; there is "
                          "no coverage selection -- glyphs are declared in "
                          "the source",
        "--sidetic": "there is no sidetic option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--arabic-extended-c": "there is no arabic-extended-c option; there "
                          "is no coverage selection -- glyphs are declared "
                          "in the source",
        "--old-sogdian": "there is no old-sogdian option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--sogdian": "there is no sogdian option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--elymaic": "there is no elymaic option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--mahajani": "there is no mahajani option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--sinhala-archaic-numbers": "there is no sinhala-archaic-numbers "
                          "option; there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--khojki": "there is no khojki option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--multani": "there is no multani option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--khudawadi": "there is no khudawadi option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--tirhuta": "there is no tirhuta option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--siddham": "there is no siddham option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--mongolian-supplement": "there is no mongolian-supplement option; "
                          "there is no coverage selection -- glyphs are "
                          "declared in the source",
        "--takri": "there is no takri option; there is no coverage selection "
                          "-- glyphs are declared in the source",
        "--myanmar-extended-c": "there is no myanmar-extended-c option; "
                          "there is no coverage selection -- glyphs are "
                          "declared in the source",
        "--dogra": "there is no dogra option; there is no coverage selection "
                          "-- glyphs are declared in the source",
        "--warang-citi": "there is no warang-citi option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--dives-akuru": "there is no dives-akuru option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--nandinagari": "there is no nandinagari option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--zanabazar-square": "there is no zanabazar-square option; there is "
                          "no coverage selection -- glyphs are declared in "
                          "the source",
        "--soyombo": "there is no soyombo option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--canadian-aboriginal-syllabics-extended-a": "there is no "
                          "canadian-aboriginal-syllabics-extended-a option; "
                          "there is no coverage selection -- glyphs are "
                          "declared in the source",
        "--masaram-gondi": "there is no masaram-gondi option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--gunjala-gondi": "there is no gunjala-gondi option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--makasar": "there is no makasar option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--kaktovik-numerals": "there is no kaktovik-numerals option; there "
                          "is no coverage selection -- glyphs are declared "
                          "in the source",
        "--lisu-supplement": "there is no lisu-supplement option; there is "
                          "no coverage selection -- glyphs are declared in "
                          "the source",
        "--tamil-supplement": "there is no tamil-supplement option; there is "
                          "no coverage selection -- glyphs are declared in "
                          "the source",
        "--cuneiform-numbers-and-punctuation": "there is no "
                          "cuneiform-numbers-and-punctuation option; there "
                          "is no coverage selection -- glyphs are declared "
                          "in the source",
        "--early-dynastic-cuneiform": "there is no early-dynastic-cuneiform "
                          "option; there is no coverage selection -- glyphs "
                          "are declared in the source",
        "--bamum-supplement": "there is no bamum-supplement option; there is "
                          "no coverage selection -- glyphs are declared in "
                          "the source",
        "--tangsa": "there is no tangsa option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--medefaidrin": "there is no medefaidrin option; there is no "
                          "coverage selection -- glyphs are declared in the "
                          "source",
        "--ideographic-symbols-and-punctuation": "there is no "
                          "ideographic-symbols-and-punctuation option; there "
                          "is no coverage selection -- glyphs are declared "
                          "in the source",
        # compiler164: further OpenType script
        # tags and Unicode-block coverage words
        # drew the bare unrecognized text.
        "--gara": "there is no gara option; OpenType script tags are not "
                          "selected on the command line",
        "--gukh": "there is no gukh option; OpenType script tags are not "
                          "selected on the command line",
        "--krai": "there is no krai option; OpenType script tags are not "
                          "selected on the command line",
        "--onao": "there is no onao option; OpenType script tags are not "
                          "selected on the command line",
        "--sunw": "there is no sunw option; OpenType script tags are not "
                          "selected on the command line",
        "--todr": "there is no todr option; OpenType script tags are not "
                          "selected on the command line",
        "--tutg": "there is no tutg option; OpenType script tags are not "
                          "selected on the command line",
        "--sidt": "there is no sidt option; OpenType script tags are not "
                          "selected on the command line",
        "--bhaiksuki": "there is no bhaiksuki option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--marchen": "there is no marchen option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--khmer-symbols": "there is no khmer-symbols option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--ethiopic-extended-a": "there is no ethiopic-extended-a option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--meetei-mayek-extensions": "there is no meetei-mayek-extensions option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--cjk-unified-ideographs-extension-b": "there is no cjk-unified-ideographs-extension-b option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--cjk-unified-ideographs-extension-c": "there is no cjk-unified-ideographs-extension-c option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--cjk-unified-ideographs-extension-d": "there is no cjk-unified-ideographs-extension-d option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--cjk-unified-ideographs-extension-e": "there is no cjk-unified-ideographs-extension-e option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--cjk-unified-ideographs-extension-f": "there is no cjk-unified-ideographs-extension-f option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--cjk-unified-ideographs-extension-g": "there is no cjk-unified-ideographs-extension-g option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--cjk-unified-ideographs-extension-h": "there is no cjk-unified-ideographs-extension-h option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--cjk-unified-ideographs-extension-i": "there is no cjk-unified-ideographs-extension-i option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--cjk-compatibility-ideographs-supplement": "there is no cjk-compatibility-ideographs-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--tags": "there is no tags option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--variation-selectors-supplement": "there is no variation-selectors-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--supplementary-private-use-area-a": "there is no supplementary-private-use-area-a option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--supplementary-private-use-area-b": "there is no supplementary-private-use-area-b option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--symbols-for-legacy-computing": "there is no symbols-for-legacy-computing option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--symbols-for-legacy-computing-supplement": "there is no symbols-for-legacy-computing-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--ornamental-dingbats": "there is no ornamental-dingbats option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--nag-mundari": "there is no nag-mundari option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--kirat-rai": "there is no kirat-rai option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--gurung-khema": "there is no gurung-khema option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--ol-onal": "there is no ol-onal option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--sunuwar": "there is no sunuwar option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--todhri": "there is no todhri option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--garay": "there is no garay option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--tulu-tigalari": "there is no tulu-tigalari option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--egyptian-hieroglyphs-format-controls": "there is no egyptian-hieroglyphs-format-controls option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--kana-supplement": "there is no kana-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--kana-extended-a": "there is no kana-extended-a option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--kana-extended-b": "there is no kana-extended-b option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--small-kana-extension": "there is no small-kana-extension option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--cyrillic-extended-c": "there is no cyrillic-extended-c option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--arabic-mathematical-alphabetic-symbols": "there is no arabic-mathematical-alphabetic-symbols option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--wancho": "there is no wancho option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--mende-kikakui": "there is no mende-kikakui option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--adlam": "there is no adlam option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--chorasmian": "there is no chorasmian option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--signwriting": "there is no signwriting option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--latin-extended-h": "there is no latin-extended-h option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--cyrillic-extended-d": "there is no cyrillic-extended-d option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--arabic-extended-d": "there is no arabic-extended-d option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--devanagari-extended-b": "there is no devanagari-extended-b option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--myanmar-extended-d": "there is no myanmar-extended-d option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--cjk-unified-ideographs-extension-j": "there is no cjk-unified-ideographs-extension-j option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--tangut-supplement": "there is no tangut-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--nushu-supplement": "there is no nushu-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--miscellaneous-symbols-supplement": "there is no miscellaneous-symbols-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--geometric-shapes-supplement": "there is no geometric-shapes-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--supplemental-arrows-d": "there is no supplemental-arrows-d option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--miscellaneous-mathematical-symbols-c": "there is no miscellaneous-mathematical-symbols-c option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--combining-diacritical-marks-extended-b": "there is no combining-diacritical-marks-extended-b option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--canadian-aboriginal-syllabics-extended-b": "there is no canadian-aboriginal-syllabics-extended-b option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--runic-supplement": "there is no runic-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--ogham-supplement": "there is no ogham-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--tifinagh-supplement": "there is no tifinagh-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--coptic-supplement": "there is no coptic-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--glagolitic-supplement": "there is no glagolitic-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--cuneiform-supplement": "there is no cuneiform-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--egyptian-hieroglyphs-supplement": "there is no egyptian-hieroglyphs-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--linear-a-supplement": "there is no linear-a-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--braille-patterns-supplement": "there is no braille-patterns-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--musical-symbols-supplement": "there is no musical-symbols-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--chess-supplement": "there is no chess-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--hiragana-extended": "there is no hiragana-extended option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--katakana-extended": "there is no katakana-extended option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--bopomofo-extended-b": "there is no bopomofo-extended-b option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--yi-syllables-supplement": "there is no yi-syllables-supplement option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--vai-extended": "there is no vai-extended option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        "--cham-extended": "there is no cham-extended option; there is no coverage "
                          "selection -- glyphs are declared in the source",
        # compiler165: language-code words drew
        # the bare unrecognized text.
        "--jpn": "there is no jpn option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--kor": "there is no kor option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--zho": "there is no zho option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ara": "there is no ara option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--urd": "there is no urd option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--fas": "there is no fas option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--hin": "there is no hin option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ben": "there is no ben option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--tam": "there is no tam option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--kan": "there is no kan option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--mal": "there is no mal option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--guj": "there is no guj option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--pan": "there is no pan option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ori": "there is no ori option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--asm": "there is no asm option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--mar": "there is no mar option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--mya": "there is no mya option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--khm": "there is no khm option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--tha": "there is no tha option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--vie": "there is no vie option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ind": "there is no ind option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--msa": "there is no msa option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--spa": "there is no spa option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ita": "there is no ita option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--por": "there is no por option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--nld": "there is no nld option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--rus": "there is no rus option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ukr": "there is no ukr option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--bul": "there is no bul option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--srp": "there is no srp option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--hrv": "there is no hrv option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--slv": "there is no slv option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ces": "there is no ces option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--slk": "there is no slk option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--hun": "there is no hun option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--tur": "there is no tur option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--yid": "there is no yid option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--amh": "there is no amh option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--tir": "there is no tir option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--som": "there is no som option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--hau": "there is no hau option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--yor": "there is no yor option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ibo": "there is no ibo option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--swa": "there is no swa option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--zul": "there is no zul option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--xho": "there is no xho option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--afr": "there is no afr option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--eus": "there is no eus option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--cat": "there is no cat option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--glg": "there is no glg option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--cym": "there is no cym option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--gle": "there is no gle option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--isl": "there is no isl option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--est": "there is no est option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--lav": "there is no lav option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--lit": "there is no lit option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--fin": "there is no fin option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--swe": "there is no swe option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--dan": "there is no dan option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--nor": "there is no nor option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--fao": "there is no fao option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--mlt": "there is no mlt option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--sqi": "there is no sqi option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--kaz": "there is no kaz option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--kir": "there is no kir option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--tgk": "there is no tgk option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--uzb": "there is no uzb option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--tuk": "there is no tuk option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--aze": "there is no aze option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--tat": "there is no tat option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--bak": "there is no bak option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ava": "there is no ava option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--lez": "there is no lez option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--dar": "there is no dar option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--inh": "there is no inh option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--kbd": "there is no kbd option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ady": "there is no ady option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--abk": "there is no abk option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--oss": "there is no oss option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--tgl": "there is no tgl option; there is no language selection "
                          "-- glyphs are declared in the source",
        # compiler166: locale-code words drew
        # the bare unrecognized text.
        "--en-us": "there is no en-us option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--en-gb": "there is no en-gb option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--ja-jp": "there is no ja-jp option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--ko-kr": "there is no ko-kr option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--zh-cn": "there is no zh-cn option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--zh-tw": "there is no zh-tw option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--ar-eg": "there is no ar-eg option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--ar-sa": "there is no ar-sa option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--ur-pk": "there is no ur-pk option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--fa-ir": "there is no fa-ir option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--hi-in": "there is no hi-in option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--bn-in": "there is no bn-in option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--ta-in": "there is no ta-in option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--te-in": "there is no te-in option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--kn-in": "there is no kn-in option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--ml-in": "there is no ml-in option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--gu-in": "there is no gu-in option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--pa-in": "there is no pa-in option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--mr-in": "there is no mr-in option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--my-mm": "there is no my-mm option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--km-kh": "there is no km-kh option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--th-th": "there is no th-th option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--vi-vn": "there is no vi-vn option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--id-id": "there is no id-id option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--ms-my": "there is no ms-my option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--es-es": "there is no es-es option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--es-mx": "there is no es-mx option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--it-it": "there is no it-it option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--pt-pt": "there is no pt-pt option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--pt-br": "there is no pt-br option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--nl-nl": "there is no nl-nl option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--ru-ru": "there is no ru-ru option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--uk-ua": "there is no uk-ua option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--bg-bg": "there is no bg-bg option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--sr-rs": "there is no sr-rs option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--hr-hr": "there is no hr-hr option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--sl-si": "there is no sl-si option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--cs-cz": "there is no cs-cz option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--sk-sk": "there is no sk-sk option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--hu-hu": "there is no hu-hu option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--tr-tr": "there is no tr-tr option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--am-et": "there is no am-et option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--so-so": "there is no so-so option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--ha-ng": "there is no ha-ng option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--yo-ng": "there is no yo-ng option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--ig-ng": "there is no ig-ng option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--sw-ke": "there is no sw-ke option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--zu-za": "there is no zu-za option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--xh-za": "there is no xh-za option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--af-za": "there is no af-za option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--eu-es": "there is no eu-es option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--ca-es": "there is no ca-es option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--gl-es": "there is no gl-es option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--cy-gb": "there is no cy-gb option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--ga-ie": "there is no ga-ie option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--is-is": "there is no is-is option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--et-ee": "there is no et-ee option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--lv-lv": "there is no lv-lv option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--lt-lt": "there is no lt-lt option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--fi-fi": "there is no fi-fi option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--sv-se": "there is no sv-se option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--da-dk": "there is no da-dk option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--nb-no": "there is no nb-no option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--nn-no": "there is no nn-no option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--fo-fo": "there is no fo-fo option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--mt-mt": "there is no mt-mt option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--sq-al": "there is no sq-al option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--kk-kz": "there is no kk-kz option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--ky-kg": "there is no ky-kg option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--tg-tj": "there is no tg-tj option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--uz-uz": "there is no uz-uz option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--tk-tm": "there is no tk-tm option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--az-az": "there is no az-az option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--tt-ru": "there is no tt-ru option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--fil-ph": "there is no fil-ph option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--el-gr": "there is no el-gr option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--pl-pl": "there is no pl-pl option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--ro-ro": "there is no ro-ro option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--de-de": "there is no de-de option; there is no locale selection "
                          "-- glyphs are declared in the source",
        "--fr-fr": "there is no fr-fr option; there is no locale selection "
                          "-- glyphs are declared in the source",
        # compiler167: country-code words drew
        # the bare unrecognized text.
        "--jp": "there is no jp option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--kr": "there is no kr option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--cn": "there is no cn option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--tw": "there is no tw option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--hk": "there is no hk option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--sg": "there is no sg option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--my": "there is no my option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ua": "there is no ua option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--th": "there is no th option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--vn": "there is no vn option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ph": "there is no ph option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--mm": "there is no mm option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--kh": "there is no kh option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--la": "there is no la option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--mn": "there is no mn option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--np": "there is no np option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bt": "there is no bt option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bd": "there is no bd option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--pk": "there is no pk option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--lk": "there is no lk option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--af": "there is no af option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ir": "there is no ir option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--iq": "there is no iq option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--tr": "there is no tr option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--eg": "there is no eg option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ng": "there is no ng option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ke": "there is no ke option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--et": "there is no et option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gh": "there is no gh option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ma": "there is no ma option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--dz": "there is no dz option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--tn": "there is no tn option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--sd": "there is no sd option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ao": "there is no ao option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--zm": "there is no zm option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--zw": "there is no zw option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--mz": "there is no mz option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--cm": "there is no cm option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ug": "there is no ug option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--tz": "there is no tz option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--sn": "there is no sn option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ml": "there is no ml option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bf": "there is no bf option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ne": "there is no ne option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--td": "there is no td option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--so": "there is no so option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--er": "there is no er option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--dj": "there is no dj option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--mr": "there is no mr option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ga": "there is no ga option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--cg": "there is no cg option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bw": "there is no bw option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--na": "there is no na option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ls": "there is no ls option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--sz": "there is no sz option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--il": "there is no il option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--sa": "there is no sa option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ae": "there is no ae option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--qa": "there is no qa option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--kw": "there is no kw option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--om": "there is no om option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bh": "there is no bh option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--jo": "there is no jo option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--lb": "there is no lb option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--sy": "there is no sy option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ye": "there is no ye option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ps": "there is no ps option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--uz": "there is no uz option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--kz": "there is no kz option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--kg": "there is no kg option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--tj": "there is no tj option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--tm": "there is no tm option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--az": "there is no az option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ge": "there is no ge option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--am": "there is no am option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--by": "there is no by option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--md": "there is no md option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--rs": "there is no rs option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--hr": "there is no hr option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ba": "there is no ba option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        # compiler168: further country-code words
        # drew the bare unrecognized text.
        "--us": "there is no us option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gb": "there is no gb option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ca": "there is no ca option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--nz": "there is no nz option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--mx": "there is no mx option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--br": "there is no br option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ar": "there is no ar option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--cl": "there is no cl option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--pe": "there is no pe option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bo": "there is no bo option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--py": "there is no py option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--uy": "there is no uy option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gt": "there is no gt option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--cu": "there is no cu option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--do": "there is no do option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--pa": "there is no pa option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--cr": "there is no cr option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--sv": "there is no sv option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ni": "there is no ni option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--hn": "there is no hn option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--jm": "there is no jm option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ht": "there is no ht option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--tt": "there is no tt option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bs": "there is no bs option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bz": "there is no bz option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gy": "there is no gy option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--sr": "there is no sr option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--at": "there is no at option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--be": "there is no be option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bg": "there is no bg option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--cy": "there is no cy option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--cz": "there is no cz option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--dk": "there is no dk option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ee": "there is no ee option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--fi": "there is no fi option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gr": "there is no gr option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--hu": "there is no hu option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--lv": "there is no lv option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--lt": "there is no lt option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--lu": "there is no lu option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--mt": "there is no mt option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--nl": "there is no nl option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--pl": "there is no pl option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ro": "there is no ro option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--sk": "there is no sk option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--si": "there is no si option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ag": "there is no ag option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--dm": "there is no dm option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gd": "there is no gd option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--is": "there is no is option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--kn": "there is no kn option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--mk": "there is no mk option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ad": "there is no ad option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--mc": "there is no mc option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--lc": "there is no lc option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--sm": "there is no sm option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--va": "there is no va option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--vc": "there is no vc option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gi": "there is no gi option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--je": "there is no je option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gg": "there is no gg option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--im": "there is no im option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ax": "there is no ax option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--sj": "there is no sj option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gl": "there is no gl option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bb": "there is no bb option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--vi": "there is no vi option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gu": "there is no gu option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--mp": "there is no mp option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--as": "there is no as option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--um": "there is no um option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--fk": "there is no fk option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--vg": "there is no vg option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ky": "there is no ky option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--tc": "there is no tc option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bm": "there is no bm option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ai": "there is no ai option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--aw": "there is no aw option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--cw": "there is no cw option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--sx": "there is no sx option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        # compiler169: the remaining country-code
        # words (and reserved/historic codes) drew
        # the bare unrecognized text; the argparse
        # abbreviations and suggestion-drawing codes
        # are not added.
        "--aq": "there is no aq option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bi": "there is no bi option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bj": "there is no bj option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bl": "there is no bl option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bn": "there is no bn option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bq": "there is no bq option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bv": "there is no bv option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--cd": "there is no cd option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--cf": "there is no cf option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ci": "there is no ci option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--cv": "there is no cv option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--cx": "there is no cx option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--eh": "there is no eh option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--fj": "there is no fj option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--fm": "there is no fm option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gf": "there is no gf option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gm": "there is no gm option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gn": "there is no gn option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gp": "there is no gp option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gq": "there is no gq option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gs": "there is no gs option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--gw": "there is no gw option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--hm": "there is no hm option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--id": "there is no id option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--io": "there is no io option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ki": "there is no ki option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--km": "there is no km option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--kp": "there is no kp option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--lr": "there is no lr option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ly": "there is no ly option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--mf": "there is no mf option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--mg": "there is no mg option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--mh": "there is no mh option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--mq": "there is no mq option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ms": "there is no ms option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--mu": "there is no mu option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--mv": "there is no mv option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--mw": "there is no mw option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--nc": "there is no nc option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--nf": "there is no nf option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--nr": "there is no nr option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--nu": "there is no nu option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--pf": "there is no pf option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--pg": "there is no pg option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--pm": "there is no pm option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--pn": "there is no pn option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--pw": "there is no pw option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--re": "there is no re option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--rw": "there is no rw option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--sb": "there is no sb option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--sc": "there is no sc option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--sh": "there is no sh option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--sl": "there is no sl option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ss": "there is no ss option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--tf": "there is no tf option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--tg": "there is no tg option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--tk": "there is no tk option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--tl": "there is no tl option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--to": "there is no to option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--tv": "there is no tv option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--vu": "there is no vu option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--wf": "there is no wf option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--ws": "there is no ws option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--yt": "there is no yt option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--za": "there is no za option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--uk": "there is no uk option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--eu": "there is no eu option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--su": "there is no su option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--tp": "there is no tp option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--yu": "there is no yu option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--cs": "there is no cs option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--dd": "there is no dd option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--fx": "there is no fx option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--an": "there is no an option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--zr": "there is no zr option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--bu": "there is no bu option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--hv": "there is no hv option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--rh": "there is no rh option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--nt": "there is no nt option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        "--pc": "there is no pc option; there is no country/region selection "
                          "-- glyphs are declared in the source",
        # compiler170: the remaining language-code
        # words and the major currency-code words
        # drew the bare unrecognized text; the
        # argparse abbreviations/ambiguous prefixes
        # (--ch --co --fo --he --li --no --qu --se
        # --st --ve) and the suggestion-drawing
        # --ce --el --ie are not added.
        "--aa": "there is no aa option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ab": "there is no ab option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ak": "there is no ak option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--av": "there is no av option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ay": "there is no ay option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--da": "there is no da option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--dv": "there is no dv option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--eo": "there is no eo option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--fa": "there is no fa option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ff": "there is no ff option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--fy": "there is no fy option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--gv": "there is no gv option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ha": "there is no ha option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--hi": "there is no hi option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ho": "there is no ho option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--hy": "there is no hy option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--hz": "there is no hz option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ia": "there is no ia option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ig": "there is no ig option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ii": "there is no ii option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ik": "there is no ik option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--iu": "there is no iu option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--jv": "there is no jv option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ka": "there is no ka option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--kj": "there is no kj option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--kk": "there is no kk option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--kl": "there is no kl option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ks": "there is no ks option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ku": "there is no ku option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--kv": "there is no kv option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--lg": "there is no lg option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ln": "there is no ln option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--lo": "there is no lo option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--mi": "there is no mi option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--nb": "there is no nb option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--nd": "there is no nd option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--nn": "there is no nn option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--nv": "there is no nv option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ny": "there is no ny option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--oc": "there is no oc option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--oj": "there is no oj option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--or": "there is no or option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--os": "there is no os option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--pi": "there is no pi option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--rm": "there is no rm option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--rn": "there is no rn option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--sq": "there is no sq option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--sw": "there is no sw option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ta": "there is no ta option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--te": "there is no te option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ti": "there is no ti option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ts": "there is no ts option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ty": "there is no ty option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--ur": "there is no ur option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--vo": "there is no vo option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--wa": "there is no wa option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--wo": "there is no wo option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--xh": "there is no xh option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--yi": "there is no yi option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--yo": "there is no yo option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--zu": "there is no zu option; there is no language selection "
                          "-- glyphs are declared in the source",
        "--usd": "there is no usd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--eur": "there is no eur option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--jpy": "there is no jpy option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--gbp": "there is no gbp option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--aud": "there is no aud option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--cad": "there is no cad option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--chf": "there is no chf option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--cny": "there is no cny option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--hkd": "there is no hkd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--nzd": "there is no nzd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sek": "there is no sek option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--krw": "there is no krw option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sgd": "there is no sgd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--nok": "there is no nok option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--mxn": "there is no mxn option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--inr": "there is no inr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--rub": "there is no rub option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--brl": "there is no brl option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--zar": "there is no zar option; there is no currency selection "
                          "-- glyphs are declared in the source",
        # compiler171: further currency-code words
        # drew the bare unrecognized text; the
        # abbreviation --all and the suggestion-
        # drawing --amd --bmd --clp --egp --ern
        # --gmd --hnl --jmd --jod --lbp --mad
        # --mdl --mkd --mop --php --ron --shp
        # --ves are not added.
        "--aed": "there is no aed option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--afn": "there is no afn option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ang": "there is no ang option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--aoa": "there is no aoa option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ars": "there is no ars option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--awg": "there is no awg option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--azn": "there is no azn option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bam": "there is no bam option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bbd": "there is no bbd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bdt": "there is no bdt option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bgn": "there is no bgn option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bhd": "there is no bhd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bif": "there is no bif option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bnd": "there is no bnd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bob": "there is no bob option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bsd": "there is no bsd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--btn": "there is no btn option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bwp": "there is no bwp option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--byn": "there is no byn option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bzd": "there is no bzd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--cdf": "there is no cdf option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--clf": "there is no clf option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--cop": "there is no cop option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--crc": "there is no crc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--cup": "there is no cup option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--cve": "there is no cve option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--czk": "there is no czk option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--djf": "there is no djf option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--dkk": "there is no dkk option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--dop": "there is no dop option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--dzd": "there is no dzd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--etb": "there is no etb option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--fjd": "there is no fjd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--fkp": "there is no fkp option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ghs": "there is no ghs option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--gip": "there is no gip option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--gnf": "there is no gnf option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--gtq": "there is no gtq option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--gyd": "there is no gyd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--htg": "there is no htg option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--huf": "there is no huf option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--idr": "there is no idr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ils": "there is no ils option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--iqd": "there is no iqd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--irr": "there is no irr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--isk": "there is no isk option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kes": "there is no kes option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kgs": "there is no kgs option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--khr": "there is no khr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kmf": "there is no kmf option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kpw": "there is no kpw option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kwd": "there is no kwd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kyd": "there is no kyd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kzt": "there is no kzt option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--lak": "there is no lak option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--lkr": "there is no lkr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--lrd": "there is no lrd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--lsl": "there is no lsl option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--lyd": "there is no lyd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--mga": "there is no mga option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--mmk": "there is no mmk option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--mnt": "there is no mnt option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--mru": "there is no mru option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--mur": "there is no mur option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--mvr": "there is no mvr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--mwk": "there is no mwk option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--myr": "there is no myr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--mzn": "there is no mzn option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--nad": "there is no nad option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ngn": "there is no ngn option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--nio": "there is no nio option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--npr": "there is no npr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--omr": "there is no omr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--pab": "there is no pab option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--pen": "there is no pen option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--pgk": "there is no pgk option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--pkr": "there is no pkr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--pln": "there is no pln option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--pyg": "there is no pyg option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--qar": "there is no qar option; there is no currency selection "
                          "-- glyphs are declared in the source",
        # compiler172: the remaining currency-code
        # words and cryptocurrency tickers drew the
        # bare unrecognized text; the abbreviation
        # --all and the suggestion-drawing --amd
        # --bmd --clp --egp --ern --fil --eos --gmd
        # --hnl --jmd --jod --lbp --mad --mdl --mkd
        # --mop --one --php --ron --shp --ves are
        # not added.
        "--rsd": "there is no rsd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--rwf": "there is no rwf option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sar": "there is no sar option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sbd": "there is no sbd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--scr": "there is no scr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sdg": "there is no sdg option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sle": "there is no sle option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sll": "there is no sll option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sos": "there is no sos option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--srd": "there is no srd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ssp": "there is no ssp option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--stn": "there is no stn option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--syp": "there is no syp option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--szl": "there is no szl option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--thb": "there is no thb option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--tjs": "there is no tjs option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--tmt": "there is no tmt option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--tnd": "there is no tnd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--top": "there is no top option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--try": "there is no try option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ttd": "there is no ttd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--twd": "there is no twd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--tzs": "there is no tzs option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--uah": "there is no uah option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ugx": "there is no ugx option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--uyu": "there is no uyu option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--uzs": "there is no uzs option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--vnd": "there is no vnd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--vuv": "there is no vuv option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--wst": "there is no wst option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--xaf": "there is no xaf option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--xcd": "there is no xcd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--xof": "there is no xof option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--xpf": "there is no xpf option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--yer": "there is no yer option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--zmw": "there is no zmw option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--zwg": "there is no zwg option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--zwl": "there is no zwl option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--btc": "there is no btc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--eth": "there is no eth option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--xrp": "there is no xrp option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ada": "there is no ada option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--doge": "there is no doge option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--dot": "there is no dot option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--matic": "there is no matic option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ltc": "there is no ltc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bch": "there is no bch option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--xlm": "there is no xlm option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--algo": "there is no algo option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--vet": "there is no vet option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sol": "there is no sol option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--trx": "there is no trx option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--etc": "there is no etc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--xmr": "there is no xmr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--comp": "there is no comp option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--aave": "there is no aave option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--atom": "there is no atom option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--neo": "there is no neo option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--xtz": "there is no xtz option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--cake": "there is no cake option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--uni": "there is no uni option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--link": "there is no link option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--avax": "there is no avax option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--near": "there is no near option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ftm": "there is no ftm option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sand": "there is no sand option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--mana": "there is no mana option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--gala": "there is no gala option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ape": "there is no ape option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--shib": "there is no shib option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--cro": "there is no cro option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--hbar": "there is no hbar option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--theta": "there is no theta option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kcs": "there is no kcs option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--okb": "there is no okb option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--leo": "there is no leo option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--qnt": "there is no qnt option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--icp": "there is no icp option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--grt": "there is no grt option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--snx": "there is no snx option; there is no currency selection "
                          "-- glyphs are declared in the source",
        # compiler173: further cryptocurrency
        # tickers drew the bare unrecognized text;
        # the suggestion-drawing --slp --lpt --rose
        # --eosio --zora --mog --mew --goat
        # --moodeng are not added.
        "--bnb": "there is no bnb option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--usdt": "there is no usdt option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--usdc": "there is no usdc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--dai": "there is no dai option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--busd": "there is no busd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--wbtc": "there is no wbtc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--steth": "there is no steth option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ton": "there is no ton option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sui": "there is no sui option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--apt": "there is no apt option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--arb": "there is no arb option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--op": "there is no op option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--inj": "there is no inj option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sei": "there is no sei option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--tia": "there is no tia option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--jup": "there is no jup option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--pyth": "there is no pyth option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--wld": "there is no wld option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--pepe": "there is no pepe option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--floki": "there is no floki option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bonk": "there is no bonk option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--wif": "there is no wif option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--rndr": "there is no rndr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--fet": "there is no fet option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--agix": "there is no agix option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ocean": "there is no ocean option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--gmx": "there is no gmx option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--dydx": "there is no dydx option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ldo": "there is no ldo option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--rpl": "there is no rpl option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--crv": "there is no crv option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--cvx": "there is no cvx option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bal": "there is no bal option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sushi": "there is no sushi option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--yfi": "there is no yfi option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--zrx": "there is no zrx option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bat": "there is no bat option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--enj": "there is no enj option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--chz": "there is no chz option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--hot": "there is no hot option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--zil": "there is no zil option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--icx": "there is no icx option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ont": "there is no ont option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--qtum": "there is no qtum option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--waves": "there is no waves option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--dash": "there is no dash option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--zec": "there is no zec option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--dcr": "there is no dcr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ksm": "there is no ksm option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--mina": "there is no mina option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--flow": "there is no flow option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--egld": "there is no egld option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--klay": "there is no klay option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kaia": "there is no kaia option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--hnt": "there is no hnt option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--stx": "there is no stx option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--imx": "there is no imx option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--axs": "there is no axs option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--gmt": "there is no gmt option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--blur": "there is no blur option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--lrc": "there is no lrc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--omg": "there is no omg option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--knc": "there is no knc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ren": "there is no ren option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--uma": "there is no uma option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--storj": "there is no storj option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--audio": "there is no audio option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--tfuel": "there is no tfuel option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--iota": "there is no iota option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--miota": "there is no miota option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--nano": "there is no nano option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--xno": "there is no xno option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ban": "there is no ban option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--iost": "there is no iost option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--harmony": "there is no harmony option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--celo": "there is no celo option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kava": "there is no kava option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--scrt": "there is no scrt option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--secret": "there is no secret option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--osmo": "there is no osmo option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--popcat": "there is no popcat option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--fartcoin": "there is no fartcoin option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--brett": "there is no brett option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--manta": "there is no manta option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ethfi": "there is no ethfi option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ena": "there is no ena option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ondo": "there is no ondo option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--pendle": "there is no pendle option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--jto": "there is no jto option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ray": "there is no ray option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--drift": "there is no drift option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kmno": "there is no kmno option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--zeta": "there is no zeta option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kas": "there is no kas option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--tao": "there is no tao option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--virtual": "there is no virtual option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ai16z": "there is no ai16z option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--griffain": "there is no griffain option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--zerebro": "there is no zerebro option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--swarms": "there is no swarms option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--arc": "there is no arc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--trump": "there is no trump option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--melania": "there is no melania option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--libra": "there is no libra option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--vine": "there is no vine option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--jelly": "there is no jelly option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--spx": "there is no spx option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--giga": "there is no giga option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--fwog": "there is no fwog option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sigma": "there is no sigma option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--mochi": "there is no mochi option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--neiro": "there is no neiro option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--turbo": "there is no turbo option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ponke": "there is no ponke option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--tremp": "there is no tremp option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--maga": "there is no maga option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--wojak": "there is no wojak option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--chad": "there is no chad option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bera": "there is no bera option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sonic": "there is no sonic option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--eclipse": "there is no eclipse option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--fuel": "there is no fuel option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--scroll": "there is no scroll option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--linea": "there is no linea option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--zk": "there is no zk option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--strk": "there is no strk option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--blast": "there is no blast option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--taiko": "there is no taiko option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--metis": "there is no metis option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--gno": "there is no gno option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--fxs": "there is no fxs option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--eigen": "there is no eigen option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ezeth": "there is no ezeth option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--hype": "there is no hype option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--aevo": "there is no aevo option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--vrtx": "there is no vrtx option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--meteora": "there is no meteora option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--marginfi": "there is no marginfi option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--solend": "there is no solend option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--lifinity": "there is no lifinity option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sharky": "there is no sharky option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--mkr": "there is no mkr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--weth": "there is no weth option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--wsteth": "there is no wsteth option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--cbeth": "there is no cbeth option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--reth": "there is no reth option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sfrxeth": "there is no sfrxeth option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ankr": "there is no ankr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--beth": "there is no beth option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--stmatic": "there is no stmatic option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--maticx": "there is no maticx option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--xai": "there is no xai option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--beam": "there is no beam option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ilv": "there is no ilv option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ket": "there is no ket option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--memecoin": "there is no memecoin option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--spx6900": "there is no spx6900 option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--retardio": "there is no retardio option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kekius": "there is no kekius option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--maximus": "there is no maximus option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--slerf": "there is no slerf option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--myro": "there is no myro option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--samo": "there is no samo option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--wen": "there is no wen option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sloth": "there is no sloth option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--michi": "there is no michi option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bome": "there is no bome option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--billy": "there is no billy option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--mini": "there is no mini option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--aixbt": "there is no aixbt option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--vvaifu": "there is no vvaifu option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--alch": "there is no alch option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--cookie": "there is no cookie option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--eliza": "there is no eliza option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sekoia": "there is no sekoia option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--nos": "there is no nos option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--geod": "there is no geod option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--dimo": "there is no dimo option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--peaq": "there is no peaq option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--degen": "there is no degen option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--lisk": "there is no lisk option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--puffer": "there is no puffer option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--rseth": "there is no rseth option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--swell": "there is no swell option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sweth": "there is no sweth option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--karak": "there is no karak option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--babylon": "there is no babylon option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bbn": "there is no bbn option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--lombard": "there is no lombard option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--lbtc": "there is no lbtc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--solv": "there is no solv option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--orderly": "there is no orderly option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bluefin": "there is no bluefin option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--perp": "there is no perp option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--gns": "there is no gns option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kwenta": "there is no kwenta option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--synthetix": "there is no synthetix option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--rabbitx": "there is no rabbitx option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ssv": "there is no ssv option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--diva": "there is no diva option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--obol": "there is no obol option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--swise": "there is no swise option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--mpl": "there is no mpl option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--centrifuge": "there is no centrifuge option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--goldfinch": "there is no goldfinch option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--gfi": "there is no gfi option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--truefi": "there is no truefi option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--tru": "there is no tru option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--polytrade": "there is no polytrade option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--hifi": "there is no hifi option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--propy": "there is no propy option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--landshare": "there is no landshare option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--clearpool": "there is no clearpool option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--cpool": "there is no cpool option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--pixels": "there is no pixels option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--pixel": "there is no pixel option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bigtime": "there is no bigtime option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--xpla": "there is no xpla option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--wemix": "there is no wemix option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--myria": "there is no myria option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--uos": "there is no uos option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ghst": "there is no ghst option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--pyr": "there is no pyr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sidus": "there is no sidus option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--atlas": "there is no atlas option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--polis": "there is no polis option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--aurory": "there is no aurory option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--aury": "there is no aury option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--genopets": "there is no genopets option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--gene": "there is no gene option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--walken": "there is no walken option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--wlkn": "there is no wlkn option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sweat": "there is no sweat option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--looks": "there is no looks option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--x2y2": "there is no x2y2 option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sudoswap": "there is no sudoswap option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sudo": "there is no sudo option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bend": "there is no bend option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--nftfi": "there is no nftfi option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--paraspace": "there is no paraspace option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--yneth": "there is no yneth option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ynlsde": "there is no ynlsde option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--pufeth": "there is no pufeth option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ebtc": "there is no ebtc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--solvbtc": "there is no solvbtc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--gearbox": "there is no gearbox option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--gear": "there is no gear option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ageur": "there is no ageur option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--lista": "there is no lista option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--venus": "there is no venus option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--xvs": "there is no xvs option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--alpaca": "there is no alpaca option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bifi": "there is no bifi option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--aura": "there is no aura option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--fpis": "there is no fpis option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--temple": "there is no temple option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ohm": "there is no ohm option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--klima": "there is no klima option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--torn": "there is no torn option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--railgun": "there is no railgun option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--rail": "there is no rail option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--aztec": "there is no aztec option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--penumbra": "there is no penumbra option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--namada": "there is no namada option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--nam": "there is no nam option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--aleo": "there is no aleo option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--zen": "there is no zen option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--rvn": "there is no rvn option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--dgb": "there is no dgb option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--vtc": "there is no vtc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--grs": "there is no grs option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--nmc": "there is no nmc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ppc": "there is no ppc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--xpm": "there is no xpm option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ftc": "there is no ftc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--rdd": "there is no rdd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--sys": "there is no sys option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--strax": "there is no strax option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ark": "there is no ark option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--xrd": "there is no xrd option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kda": "there is no kda option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--erg": "there is no erg option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--core": "there is no core option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--fuse": "there is no fuse option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--glmr": "there is no glmr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--movr": "there is no movr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--astr": "there is no astr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--aca": "there is no aca option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kar": "there is no kar option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--bnc": "there is no bnc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--khala": "there is no khala option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ogn": "there is no ogn option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--clv": "there is no clv option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--para": "there is no para option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--ztg": "there is no ztg option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--intr": "there is no intr option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--kint": "there is no kint option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--air": "there is no air option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--lfnt": "there is no lfnt option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--phoenix": "there is no phoenix option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--openbook": "there is no openbook option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--srm": "there is no srm option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--step": "there is no step option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--cope": "there is no cope option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--fida": "there is no fida option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--shdw": "there is no shdw option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--honey": "there is no honey option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--natix": "there is no natix option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--wxm": "there is no wxm option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--slc": "there is no slc option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--gst": "there is no gst option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--media": "there is no media option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--prtcl": "there is no prtcl option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--morpho": "there is no morpho option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--moonwell": "there is no moonwell option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--well": "there is no well option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--seamless": "there is no seamless option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--seam": "there is no seam option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--extra": "there is no extra option; there is no currency selection "
                          "-- glyphs are declared in the source",
        "--alb": "there is no alb option; there is no currency selection "
                          "-- glyphs are declared in the source",
    }
    return _UNKNOWN_FLAG_HINTS

_ENUM_VALUE_HINTS = None


def _enum_value_hints():
    """The hint table, built once (compiler151).

    It used to be rebuilt as a dict literal on
    every error; the contents are unchanged.
    """
    global _ENUM_VALUE_HINTS
    if _ENUM_VALUE_HINTS is None:
        _ENUM_VALUE_HINTS = {
        ("--profile", "hint"): "modify",
        ("--profile", "hinting"): "modify",
        ("--format", "human"): "text",
        ("--format", "plain"): "text",
        ("--format", "console"): "text",
        ("--format", "terminal"): "text",
        ("--stab-host-time", "allow"): "relocate",
        ("--stab-host-time", "permit"): "relocate",
        ("--stab-host-time", "deny"): "forbid",
        ("--stab-host-time", "block"): "forbid",
        ("--mode", "overwrite"): "replace",
        # compiler142: synthesizing is
        # Standalone, machine-readable is json,
        # moving the stab host time is relocate.
        ("--profile", "generate"): "standalone",
        ("--profile", "synthesis"): "standalone",
        ("--profile", "synthesize"): "standalone",
        ("--profile", "create"): "standalone",
        ("--format", "machine"): "json",
        ("--stab-host-time", "move"): "relocate",
        ("--stab-host-time", "shift"): "relocate",
        # compiler143: a new font is Standalone,
        # plain-text diagnostics are text.
        ("--profile", "new"): "standalone",
        ("--format", "plain-text"): "text",
        # compiler144: editing/patching an
        # existing font is Modify, auto-detect
        # is auto, append-only is keep-append,
        # and error/fail/reject are forbid.
        ("--profile", "edit"): "modify",
        ("--profile", "patch"): "modify",
        ("--profile", "auto-detect"): "auto",
        ("--profile", "detect"): "auto",
        ("--mode", "append-only"): "keep-append",
        ("--stab-host-time", "error"): "forbid",
        ("--stab-host-time", "fail"): "forbid",
        ("--stab-host-time", "reject"): "forbid",
        # compiler145: merging new instructions
        # into the kept existing ones is
        # keep-append; edit distance reached
        # neither choice.
        ("--mode", "merge"): "keep-append",
        # compiler146: a new/existing font is
        # the profile distinction itself, and
        # pretty JSON is the json format (one
        # indented object); edit distance
        # reached none of these.
        ("--profile", "new-font"): "standalone",
        ("--profile", "from-scratch"):
            "standalone",
        ("--profile", "existing"): "modify",
        ("--profile", "existing-font"):
            "modify",
        ("--format", "pretty-json"): "json",
        # compiler147: pretty text is text (the
        # bare text before; pretty alone stays
        # ambiguous), structured diagnostics are
        # the json object.
        ("--format", "pretty-text"): "text",
        ("--format", "structured"): "json",
        # compiler148: the -existing/-font
        # compounds and the readable/json-pretty
        # spellings drew the bare listing, as
        # did append-keep/overwrite-all and
        # coexist.
        ("--profile", "modify-existing"):
            "modify",
        ("--profile", "hinting-existing"):
            "modify",
        ("--profile", "patch-existing"):
            "modify",
        ("--profile", "create-font"):
            "standalone",
        ("--profile", "generate-font"):
            "standalone",
        ("--format", "machine-readable"):
            "json",
        ("--format", "human-readable"): "text",
        ("--format", "json-pretty"): "json",
        ("--mode", "append-keep"):
            "keep-append",
        ("--mode", "overwrite-all"): "replace",
        ("--stab-host-time", "coexist"):
            "relocate",
        ("--stab-host-time", "coexistence"):
            "relocate",
        # compiler149: the -font/-existing/
        # -new compounds and the append-*/
        # replace-* compounds drew the bare
        # listing, as did json-object/
        # text-plain and the coexist compounds.
        ("--profile", "hint-font"): "modify",
        ("--profile", "hint-existing"): "modify",
        ("--profile", "patch-font"): "modify",
        ("--profile", "edit-font"): "modify",
        ("--profile", "synthesize-font"):
            "standalone",
        ("--profile", "generate-new"):
            "standalone",
        ("--profile", "create-new"):
            "standalone",
        ("--format", "json-object"): "json",
        ("--format", "text-plain"): "text",
        ("--mode", "append-new"): "keep-append",
        ("--mode", "keep-existing"):
            "keep-append",
        ("--mode", "merge-in"): "keep-append",
        ("--mode", "append-merge"):
            "keep-append",
        ("--mode", "replace-existing"):
            "replace",
        ("--mode", "overwrite-existing"):
            "replace",
        ("--mode", "replace-instructions"):
            "replace",
        ("--stab-host-time", "move-aside"):
            "relocate",
        ("--stab-host-time", "shift-aside"):
            "relocate",
        ("--stab-host-time", "allow-coexist"):
            "relocate",
        ("--stab-host-time", "coexist-allow"):
            "relocate",
        ("--stab-host-time", "forbid-coexist"):
            "forbid",
        ("--stab-host-time", "reject-coexist"):
            "forbid",
        ("--stab-host-time",
         "error-on-coexist"): "forbid",
        # compiler150: the -existing/-new-font
        # compounds, the -output format
        # compounds, the append-*/add-*/
        # combine mode spellings, and the
        # moving/-host stab spellings drew the
        # bare listing.  automatic/auto-mode
        # are auto; default, both/all, the
        # array/line formats, readable, and
        # the fresh/drop words name their
        # distinction below instead.
        ("--profile", "edit-existing"): "modify",
        ("--profile", "create-new-font"):
            "standalone",
        ("--profile", "generate-new-font"):
            "standalone",
        ("--profile", "synthesize-new"):
            "standalone",
        ("--profile", "automatic"): "auto",
        ("--profile", "auto-mode"): "auto",
        ("--format", "json-document"): "json",
        ("--format", "json-output"): "json",
        ("--format", "json-result"): "json",
        ("--format", "machine-output"): "json",
        ("--format", "structured-json"): "json",
        ("--format", "object"): "json",
        ("--format", "text-output"): "text",
        ("--format", "plain-output"): "text",
        ("--format", "human-output"): "text",
        ("--format", "console-output"): "text",
        ("--format", "terminal-output"): "text",
        ("--format", "structured-text"): "text",
        ("--mode", "append-and-keep"):
            "keep-append",
        ("--mode", "merge-existing"):
            "keep-append",
        ("--mode", "append-to-existing"):
            "keep-append",
        ("--mode", "add-new"): "keep-append",
        ("--mode", "insert-new"): "keep-append",
        ("--mode", "combine"): "keep-append",
        ("--mode", "union"): "keep-append",
        ("--stab-host-time", "moving"):
            "relocate",
        ("--stab-host-time", "shifting"):
            "relocate",
        ("--stab-host-time", "move-host"):
            "relocate",
        ("--stab-host-time", "shift-host"):
            "relocate",
        ("--stab-host-time", "allow-host"):
            "relocate",
        ("--stab-host-time",
         "fail-on-coexist"): "forbid",
        ("--stab-host-time",
         "error-if-coexist"): "forbid",
        # compiler151: current/original font
        # is the existing one, guess/infer/
        # smart is auto, and the full stab
        # name is relocate; all drew the bare
        # listing.
        ("--profile", "current"): "modify",
        ("--profile", "original"): "modify",
        ("--profile", "guess"): "auto",
        ("--profile", "infer"): "auto",
        ("--profile", "smart"): "auto",
        ("--stab-host-time", "relocate-host-time"): "relocate",
        # compiler152: a synthesized/fresh/blank font is
        # Standalone (synthesis/synthesize/new already
        # named it; these drew the bare listing).
        ("--profile", "synthesized"): "standalone",
        ("--profile", "fresh"): "standalone",
        ("--profile", "scratch"): "standalone",
        ("--profile", "blank"): "standalone",
        ("--profile", "empty"): "standalone",
        # compiler153: authoring/designing/drawing a
        # font is Standalone (author was mis-suggested
        # as 'auto'); updating/upgrading an existing
        # one is Modify.  All drew the bare listing
        # except author.
        ("--profile", "author"): "standalone",
        ("--profile", "design"): "standalone",
        ("--profile", "draw"): "standalone",
        ("--profile", "update"): "modify",
        ("--profile", "upgrade"): "modify",
        # compiler154: authoring/designing/drawing
        # is Standalone, updating/retouching an
        # existing font is Modify, substituting the
        # instructions is replace, and displacing
        # the stab host time is relocate; all drew
        # the bare listing.
        ("--profile", "authoring"): "standalone",
        ("--profile", "designing"): "standalone",
        ("--profile", "drawing"): "standalone",
        ("--profile", "update-existing"): "modify",
        ("--profile", "upgrade-existing"): "modify",
        ("--profile", "retouch"): "modify",
        ("--profile", "revise"): "modify",
        ("--mode", "substitute"): "replace",
        ("--stab-host-time", "displace"): "relocate",
        ("--stab-host-time", "evict"): "relocate",
        ("--stab-host-time", "bump"): "relocate",
        ("--stab-host-time", "nudge"): "relocate",
        ("--stab-host-time", "move-time"): "relocate",
        ("--stab-host-time", "shift-time"): "relocate",
        ("--stab-host-time", "allow-host-time"):
            "relocate",
        ("--stab-host-time", "coexist-ok"): "relocate",
        # compiler155: hinting/automatic/detect/guess
        # -font profile compounds, overwrite-
        # instructions/keep-all/append-existing mode
        # compounds, and prohibit/disallow/prevent/
        # forbid-coexistence/shift-host-time/
        # move-host-time stab words drew the bare
        # listing.
        ("--profile", "hinting-font"): "modify",
        ("--profile", "automatic-font"): "auto",
        ("--profile", "detect-font"): "auto",
        ("--profile", "guess-font"): "auto",
        ("--mode", "overwrite-instructions"):
            "replace",
        ("--mode", "keep-all"): "keep-append",
        ("--mode", "append-existing"):
            "keep-append",
        ("--stab-host-time", "prohibit"): "forbid",
        ("--stab-host-time", "disallow"): "forbid",
        ("--stab-host-time", "prevent"): "forbid",
        ("--stab-host-time", "forbid-coexistence"):
            "forbid",
        ("--stab-host-time", "shift-host-time"):
            "relocate",
        ("--stab-host-time", "move-host-time"):
            "relocate",
        # compiler156: author/design/draw/build-new/
        # make-new -font is Standalone, update/
        # upgrade/retouch/revise/hint-existing -font
        # is Modify, infer/smart-font is auto,
        # human/diagnostic-text and machine/
        # diagnostic-json name the format, append-
        # to-font is keep-append, substitute-
        # instructions/overwrite-mode is replace,
        # and ban/block/prohibit-coexistence /
        # displace/evict-host-time name the stab
        # mode; all drew the bare listing.
        ("--profile", "author-font"): "standalone",
        ("--profile", "design-font"): "standalone",
        ("--profile", "draw-font"): "standalone",
        ("--profile", "build-new-font"):
            "standalone",
        ("--profile", "make-new-font"):
            "standalone",
        ("--profile", "update-font"): "modify",
        ("--profile", "upgrade-font"): "modify",
        ("--profile", "retouch-font"): "modify",
        ("--profile", "revise-font"): "modify",
        ("--profile", "hint-existing-font"):
            "modify",
        ("--profile", "infer-font"): "auto",
        ("--profile", "smart-font"): "auto",
        ("--format", "human-text"): "text",
        ("--format", "diagnostic-text"): "text",
        ("--format", "machine-json"): "json",
        ("--format", "diagnostic-json"): "json",
        ("--mode", "append-to-font"):
            "keep-append",
        ("--mode", "substitute-instructions"):
            "replace",
        ("--mode", "overwrite-mode"): "replace",
        ("--stab-host-time", "ban-coexistence"):
            "forbid",
        ("--stab-host-time", "block-coexistence"):
            "forbid",
        ("--stab-host-time",
         "prohibit-coexistence"): "forbid",
        ("--stab-host-time",
         "displace-host-time"): "relocate",
        ("--stab-host-time", "evict-host-time"):
            "relocate",
        # compiler157: produce/fresh/craft/
        # compose-new-font is Standalone, fix/
        # tweak/adjust-font is Modify, choose/
        # decide/auto-font is auto, readable/
        # console-text and single/indented-json
        # name the format, append-instructions is
        # keep-append, supersede-instructions is
        # replace, and reject/refuse-coexistence /
        # move/shift-host-time-aside name the stab
        # mode; all drew the bare listing.
        ("--profile", "produce-font"): "standalone",
        ("--profile", "fresh-font"): "standalone",
        ("--profile", "craft-font"): "standalone",
        ("--profile", "compose-new-font"): "standalone",
        ("--profile", "fix-font"): "modify",
        ("--profile", "tweak-font"): "modify",
        ("--profile", "adjust-font"): "modify",
        ("--profile", "choose-font"): "auto",
        ("--profile", "decide-font"): "auto",
        ("--profile", "auto-font"): "auto",
        ("--format", "readable-text"): "text",
        ("--format", "console-text"): "text",
        ("--format", "single-json"): "json",
        ("--format", "indented-json"): "json",
        ("--mode", "append-instructions"): "keep-append",
        ("--mode", "supersede-instructions"): "replace",
        ("--stab-host-time", "reject-coexistence"): "forbid",
        ("--stab-host-time", "refuse-coexistence"): "forbid",
        ("--stab-host-time", "move-host-time-aside"): "relocate",
        ("--stab-host-time", "shift-host-time-aside"): "relocate",
        # compiler158: craft/produce-new/create-fresh
        # -font is Standalone, fix/tweak/adjust-
        # existing and repair/mend-font is Modify,
        # pick/select-font and choose-profile/auto-
        # select/auto-pick is auto, the -diagnostics
        # format words and single-object name the
        # format, add/insert/append-all instructions
        # is keep-append, swap/discard-existing is
        # replace, and bar/veto/prevent-coexistence /
        # bump/nudge/yield-host-time name the stab
        # mode; all drew the bare listing.
        ("--profile", "craft-new-font"): "standalone",
        ("--profile", "produce-new-font"): "standalone",
        ("--profile", "create-fresh-font"): "standalone",
        ("--profile", "fix-existing-font"): "modify",
        ("--profile", "tweak-existing"): "modify",
        ("--profile", "adjust-existing"): "modify",
        ("--profile", "repair-font"): "modify",
        ("--profile", "mend-font"): "modify",
        ("--profile", "pick-font"): "auto",
        ("--profile", "select-font"): "auto",
        ("--profile", "choose-profile"): "auto",
        ("--profile", "auto-select"): "auto",
        ("--profile", "auto-pick"): "auto",
        ("--format", "readable-diagnostics"): "text",
        ("--format", "human-diagnostics"): "text",
        ("--format", "text-diagnostics"): "text",
        ("--format", "json-diagnostics"): "json",
        ("--format", "single-object"): "json",
        ("--mode", "add-instructions"): "keep-append",
        ("--mode", "insert-instructions"): "keep-append",
        ("--mode", "append-all"): "keep-append",
        ("--mode", "swap-instructions"): "replace",
        ("--mode", "discard-existing"): "replace",
        ("--stab-host-time", "bar-coexistence"): "forbid",
        ("--stab-host-time", "veto-coexistence"): "forbid",
        ("--stab-host-time", "prevent-coexistence"): "forbid",
        ("--stab-host-time", "bump-host-time"): "relocate",
        ("--stab-host-time", "nudge-host-time"): "relocate",
        ("--stab-host-time", "yield-host-time"): "relocate",
        # compiler159: make/build/compose-fresh
        # -font is Standalone, mend/repair-
        # existing and restore-font is Modify,
        # select/pick/decide/detect-profile is
        # auto, the plain/console/terminal-
        # diagnostics and structured-diagnostics/
        # object-json words name the format,
        # add-new/insert-all/append-everything
        # is keep-append, overwrite/substitute-
        # everything/all is replace, and exclude/
        # disallow-coexistence, reject-host-time /
        # push/slide/pull-host-time name the stab
        # mode; all drew the bare listing
        # (replace-all already drew the correct
        # did-you-mean and is not added).
        ("--profile", "make-fresh-font"): "standalone",
        ("--profile", "build-fresh-font"): "standalone",
        ("--profile", "compose-fresh-font"): "standalone",
        ("--profile", "mend-existing"): "modify",
        ("--profile", "repair-existing"): "modify",
        ("--profile", "restore-font"): "modify",
        ("--profile", "select-profile"): "auto",
        ("--profile", "pick-profile"): "auto",
        ("--profile", "decide-profile"): "auto",
        ("--profile", "detect-profile"): "auto",
        ("--format", "plain-diagnostics"): "text",
        ("--format", "console-diagnostics"): "text",
        ("--format", "terminal-diagnostics"): "text",
        ("--format", "structured-diagnostics"): "json",
        ("--format", "object-json"): "json",
        ("--mode", "add-new-instructions"): "keep-append",
        ("--mode", "insert-all"): "keep-append",
        ("--mode", "append-everything"): "keep-append",
        ("--mode", "overwrite-everything"): "replace",
        ("--mode", "substitute-all"): "replace",
        ("--stab-host-time", "exclude-coexistence"): "forbid",
        ("--stab-host-time", "disallow-coexistence"): "forbid",
        ("--stab-host-time", "reject-host-time"): "forbid",
        ("--stab-host-time", "push-host-time"): "relocate",
        ("--stab-host-time", "slide-host-time"): "relocate",
        ("--stab-host-time", "pull-host-time"): "relocate",
        # compiler160: assemble/fabricate/
        # originate-font is Standalone, refurbish-
        # existing/overhaul/rework is Modify,
        # resolve/determine/infer-profile is auto,
        # the narrative/prose/written-diagnostics
        # and payload/record/document-json words
        # name the format, add-fresh/insert-fresh/
        # append-fresh is keep-append, overwrite-
        # all-instructions/substitute-everything/
        # displace-instructions is replace, and
        # exclude/disallow/bar-host-time /
        # defer/postpone/reschedule-host-time name
        # the stab mode; all drew the bare listing.
        ("--profile", "assemble-fresh-font"): "standalone",
        ("--profile", "fabricate-font"): "standalone",
        ("--profile", "originate-font"): "standalone",
        ("--profile", "refurbish-existing"): "modify",
        ("--profile", "overhaul-font"): "modify",
        ("--profile", "rework-existing"): "modify",
        ("--profile", "resolve-profile"): "auto",
        ("--profile", "determine-profile"): "auto",
        ("--profile", "infer-profile"): "auto",
        ("--format", "narrative-diagnostics"): "text",
        ("--format", "prose-diagnostics"): "text",
        ("--format", "written-diagnostics"): "text",
        ("--format", "payload-json"): "json",
        ("--format", "record-json"): "json",
        ("--format", "document-json"): "json",
        ("--mode", "add-fresh-instructions"): "keep-append",
        ("--mode", "insert-fresh"): "keep-append",
        ("--mode", "append-fresh-instructions"): "keep-append",
        ("--mode", "overwrite-all-instructions"): "replace",
        ("--mode", "substitute-everything"): "replace",
        ("--mode", "displace-instructions"): "replace",
        ("--stab-host-time", "exclude-host-time"): "forbid",
        ("--stab-host-time", "disallow-host-time"): "forbid",
        ("--stab-host-time", "bar-host-time"): "forbid",
        ("--stab-host-time", "defer-host-time"): "relocate",
        ("--stab-host-time", "postpone-host-time"): "relocate",
        ("--stab-host-time", "reschedule-host-time"): "relocate",
        # compiler161: construct/fashion/devise-
        # font is Standalone, touch-up/fix/revamp-
        # existing is Modify, deduce/guess/sniff-
        # profile is auto, the summary/report/
        # display-diagnostics and summary/result/
        # output-json words name the format,
        # append-new/insert-new/add-extra is
        # keep-append, replace-all-instructions/
        # swap-all/clear-and-replace is replace,
        # and prevent/prohibit/veto-host-time /
        # transfer/carry/haul-host-time name the
        # stab mode; all drew the bare listing.
        ("--profile", "construct-font"): "standalone",
        ("--profile", "fashion-font"): "standalone",
        ("--profile", "devise-font"): "standalone",
        ("--profile", "touch-up-existing"): "modify",
        ("--profile", "fix-existing"): "modify",
        ("--profile", "revamp-existing"): "modify",
        ("--profile", "deduce-profile"): "auto",
        ("--profile", "guess-profile"): "auto",
        ("--profile", "sniff-profile"): "auto",
        ("--format", "summary-diagnostics"): "text",
        ("--format", "report-diagnostics"): "text",
        ("--format", "display-diagnostics"): "text",
        ("--format", "summary-json"): "json",
        ("--format", "result-json"): "json",
        ("--format", "output-json"): "json",
        ("--mode", "append-new-instructions"): "keep-append",
        ("--mode", "insert-new-instructions"): "keep-append",
        ("--mode", "add-extra-instructions"): "keep-append",
        ("--mode", "replace-all-instructions"): "replace",
        ("--mode", "swap-all-instructions"): "replace",
        ("--mode", "clear-and-replace"): "replace",
        ("--stab-host-time", "prevent-host-time"): "forbid",
        ("--stab-host-time", "prohibit-host-time"): "forbid",
        ("--stab-host-time", "veto-host-time"): "forbid",
        ("--stab-host-time", "transfer-host-time"): "relocate",
        ("--stab-host-time", "carry-host-time"): "relocate",
        ("--stab-host-time", "haul-host-time"): "relocate",
        # compiler162: synthesize-new/draft/
        # prototype-font is Standalone, polish/
        # refine/improve-existing is Modify,
        # determine/infer/guess-mode is auto, the
        # textual-diagnostics/prose/narrative-
        # report and machine-readable-json/
        # structured-output/json-report words name
        # the format, retain-and-append/add-to-
        # existing/insert-into-existing is
        # keep-append, discard-and-replace/
        # substitute/swap-existing is replace, and
        # ban/block/stop-host-time / offset/
        # reposition/sidestep-host-time name the
        # stab mode; all drew the bare listing.
        ("--profile", "synthesize-new-font"): "standalone",
        ("--profile", "draft-font"): "standalone",
        ("--profile", "prototype-font"): "standalone",
        ("--profile", "polish-existing"): "modify",
        ("--profile", "refine-existing"): "modify",
        ("--profile", "improve-existing"): "modify",
        ("--profile", "determine-mode"): "auto",
        ("--profile", "infer-mode"): "auto",
        ("--profile", "guess-mode"): "auto",
        ("--format", "textual-diagnostics"): "text",
        ("--format", "prose-report"): "text",
        ("--format", "narrative-report"): "text",
        ("--format", "machine-readable-json"): "json",
        ("--format", "structured-output"): "json",
        ("--format", "json-report"): "json",
        ("--mode", "retain-and-append"): "keep-append",
        ("--mode", "add-to-existing"): "keep-append",
        ("--mode", "insert-into-existing"): "keep-append",
        ("--mode", "discard-and-replace"): "replace",
        ("--mode", "substitute-existing"): "replace",
        ("--mode", "swap-existing"): "replace",
        ("--stab-host-time", "ban-host-time"): "forbid",
        ("--stab-host-time", "block-host-time"): "forbid",
        ("--stab-host-time", "stop-host-time"): "forbid",
        ("--stab-host-time", "offset-host-time"): "relocate",
        ("--stab-host-time", "reposition-host-time"): "relocate",
        ("--stab-host-time", "sidestep-host-time"): "relocate",
        # compiler163: original/virgin/pristine-font
        # is Standalone, enhance/better/strengthen-
        # existing is Modify, choose/pick/resolve-
        # mode is auto, the textual/readable/
        # sentence-report and structured-report/
        # encoded/serialized-json words name the
        # format, preserve-and-append/keep-and-add/
        # append-to-keep is keep-append, drop-and-
        # replace/supplant-existing/purge-and-
        # replace is replace, and outlaw/refuse/
        # criminalize-host-time / transport/
        # shuttle/ferry-host-time name the stab
        # mode; all drew the bare listing.
        ("--profile", "original-font"): "standalone",
        ("--profile", "virgin-font"): "standalone",
        ("--profile", "pristine-font"): "standalone",
        ("--profile", "enhance-existing"): "modify",
        ("--profile", "better-existing"): "modify",
        ("--profile", "strengthen-existing"): "modify",
        ("--profile", "choose-mode"): "auto",
        ("--profile", "pick-mode"): "auto",
        ("--profile", "resolve-mode"): "auto",
        ("--format", "textual-report"): "text",
        ("--format", "readable-report"): "text",
        ("--format", "sentence-report"): "text",
        ("--format", "structured-report"): "json",
        ("--format", "encoded-json"): "json",
        ("--format", "serialized-json"): "json",
        ("--mode", "preserve-and-append"): "keep-append",
        ("--mode", "keep-and-add"): "keep-append",
        ("--mode", "append-to-keep"): "keep-append",
        ("--mode", "drop-and-replace"): "replace",
        ("--mode", "supplant-existing"): "replace",
        ("--mode", "purge-and-replace"): "replace",
        ("--stab-host-time", "outlaw-host-time"): "forbid",
        ("--stab-host-time", "refuse-host-time"): "forbid",
        ("--stab-host-time", "criminalize-host-time"): "forbid",
        ("--stab-host-time", "transport-host-time"): "relocate",
        ("--stab-host-time", "shuttle-host-time"): "relocate",
        ("--stab-host-time", "ferry-host-time"): "relocate",
        # compiler164: untouched/raw/unmodified-font
        # is Standalone, revise/retouch/amend-
        # existing is Modify, elect/select/decide-
        # mode is auto, the plain/human/human-
        # readable-report and computer-readable-
        # json/encoded-report/machine-readable-
        # report words name the format, add-and-
        # keep/append-keeping/hold-and-append is
        # keep-append, erase/remove/delete-and-
        # replace is replace, and proscribe/
        # interdict/embargo-host-time / deport/
        # exile/banish-host-time name the stab
        # mode; all drew the bare listing.
        ("--profile", "untouched-font"): "standalone",
        ("--profile", "raw-font"): "standalone",
        ("--profile", "unmodified-font"): "standalone",
        ("--profile", "revise-existing"): "modify",
        ("--profile", "retouch-existing"): "modify",
        ("--profile", "amend-existing"): "modify",
        ("--profile", "elect-mode"): "auto",
        ("--profile", "select-mode"): "auto",
        ("--profile", "decide-mode"): "auto",
        ("--format", "plain-report"): "text",
        ("--format", "human-report"): "text",
        ("--format", "human-readable-report"): "text",
        ("--format", "computer-readable-json"): "json",
        ("--format", "encoded-report"): "json",
        ("--format", "machine-readable-report"): "json",
        ("--mode", "add-and-keep"): "keep-append",
        ("--mode", "append-keeping"): "keep-append",
        ("--mode", "hold-and-append"): "keep-append",
        ("--mode", "erase-and-replace"): "replace",
        ("--mode", "remove-and-replace"): "replace",
        ("--mode", "delete-and-replace"): "replace",
        ("--stab-host-time", "proscribe-host-time"): "forbid",
        ("--stab-host-time", "interdict-host-time"): "forbid",
        ("--stab-host-time", "embargo-host-time"): "forbid",
        ("--stab-host-time", "deport-host-time"): "relocate",
        ("--stab-host-time", "exile-host-time"): "relocate",
        ("--stab-host-time", "banish-host-time"): "relocate",
        # compiler165: blank/scratch/empty-font
        # is Standalone, alter/transform/adapt-
        # existing is Modify, automatic/default/
        # chosen-mode is auto, the plain-text/
        # written/verbal-report and parseable/
        # coded-json/serialized-report words
        # name the format, append-preserving/
        # append-without-removing/add-without-
        # deleting is keep-append, overwrite-
        # and-replace/overwrite-existing-
        # instructions/substitute-new-
        # instructions is replace, and enjoin/
        # restrain/suppress-host-time / rehome/
        # resettle/transplant-host-time name
        # the stab mode; all drew the bare
        # listing.
        ("--profile", "blank-font"): "standalone",
        ("--profile", "scratch-font"): "standalone",
        ("--profile", "empty-font"): "standalone",
        ("--profile", "alter-existing"): "modify",
        ("--profile", "transform-existing"): "modify",
        ("--profile", "adapt-existing"): "modify",
        ("--profile", "automatic-mode"): "auto",
        ("--profile", "default-mode"): "auto",
        ("--profile", "chosen-mode"): "auto",
        ("--format", "plain-text-report"): "text",
        ("--format", "written-report"): "text",
        ("--format", "verbal-report"): "text",
        ("--format", "parseable-json"): "json",
        ("--format", "coded-json"): "json",
        ("--format", "serialized-report"): "json",
        ("--mode", "append-preserving"): "keep-append",
        ("--mode", "append-without-removing"): "keep-append",
        ("--mode", "add-without-deleting"): "keep-append",
        ("--mode", "overwrite-and-replace"): "replace",
        ("--mode", "overwrite-existing-instructions"): "replace",
        ("--mode", "substitute-new-instructions"): "replace",
        ("--stab-host-time", "enjoin-host-time"): "forbid",
        ("--stab-host-time", "restrain-host-time"): "forbid",
        ("--stab-host-time", "suppress-host-time"): "forbid",
        ("--stab-host-time", "rehome-host-time"): "relocate",
        ("--stab-host-time", "resettle-host-time"): "relocate",
        ("--stab-host-time", "transplant-host-time"): "relocate",
        # compiler166: initial/newborn/seed-
        # font is Standalone, overhaul/retool/
        # renovate-existing is Modify, inferred/
        # deduced/detected-mode is auto, the
        # paragraph/document/story-report and
        # nested/field/schema-json words name
        # the format, append-and-preserve/
        # preserve-then-append/guard-and-append
        # is keep-append, swap-out/exchange/
        # eject-instructions is replace, and
        # deny/decline/shun-host-time / convey/
        # deliver/dispatch-host-time name the
        # stab mode; all drew the bare listing.
        ("--profile", "initial-font"): "standalone",
        ("--profile", "newborn-font"): "standalone",
        ("--profile", "seed-font"): "standalone",
        ("--profile", "overhaul-existing"): "modify",
        ("--profile", "retool-existing"): "modify",
        ("--profile", "renovate-existing"): "modify",
        ("--profile", "inferred-mode"): "auto",
        ("--profile", "deduced-mode"): "auto",
        ("--profile", "detected-mode"): "auto",
        ("--format", "paragraph-report"): "text",
        ("--format", "document-report"): "text",
        ("--format", "story-report"): "text",
        ("--format", "nested-json"): "json",
        ("--format", "field-json"): "json",
        ("--format", "schema-json"): "json",
        ("--mode", "append-and-preserve"): "keep-append",
        ("--mode", "preserve-then-append"): "keep-append",
        ("--mode", "guard-and-append"): "keep-append",
        ("--mode", "swap-out-instructions"): "replace",
        ("--mode", "exchange-instructions"): "replace",
        ("--mode", "eject-instructions"): "replace",
        ("--stab-host-time", "deny-host-time"): "forbid",
        ("--stab-host-time", "decline-host-time"): "forbid",
        ("--stab-host-time", "shun-host-time"): "forbid",
        ("--stab-host-time", "convey-host-time"): "relocate",
        ("--stab-host-time", "deliver-host-time"): "relocate",
        ("--stab-host-time", "dispatch-host-time"): "relocate",
        # compiler167: debut/maiden/premiere-font
        # is Standalone, restore/rejuvenate/
        # modernize-existing is Modify, presumed/
        # supposed/assumed-mode is auto, the
        # essay/memoir/chronicle-report and
        # braced/curly/quoted-json words name
        # the format, append-and-retain/
        # retain-then-append/safeguard-and-append
        # is keep-append, supplant/oust/evict-
        # instructions is replace, and
        # preclude/thwart/forestall-host-time /
        # oust/dislodge/uproot-host-time name the
        # stab mode; all drew the bare listing.
        ("--profile", "debut-font"): "standalone",
        ("--profile", "maiden-font"): "standalone",
        ("--profile", "premiere-font"): "standalone",
        ("--profile", "restore-existing"): "modify",
        ("--profile", "rejuvenate-existing"): "modify",
        ("--profile", "modernize-existing"): "modify",
        ("--profile", "presumed-mode"): "auto",
        ("--profile", "supposed-mode"): "auto",
        ("--profile", "assumed-mode"): "auto",
        ("--format", "essay-report"): "text",
        ("--format", "memoir-report"): "text",
        ("--format", "chronicle-report"): "text",
        ("--format", "braced-json"): "json",
        ("--format", "curly-json"): "json",
        ("--format", "quoted-json"): "json",
        ("--mode", "append-and-retain"): "keep-append",
        ("--mode", "retain-then-append"): "keep-append",
        ("--mode", "safeguard-and-append"): "keep-append",
        ("--mode", "supplant-instructions"): "replace",
        ("--mode", "oust-instructions"): "replace",
        ("--mode", "evict-instructions"): "replace",
        ("--stab-host-time", "preclude-host-time"): "forbid",
        ("--stab-host-time", "thwart-host-time"): "forbid",
        ("--stab-host-time", "forestall-host-time"): "forbid",
        ("--stab-host-time", "oust-host-time"): "relocate",
        ("--stab-host-time", "dislodge-host-time"): "relocate",
        ("--stab-host-time", "uproot-host-time"): "relocate",
        # compiler168: inaugural/opening/launching-
        # font is Standalone, remodel/refresh/renew-
        # existing is Modify, conjectured/
        # hypothesized/surmised-mode is auto, the
        # diary/logbook/journal-report and bracketed/
        # enclosed/delimited-json words name the
        # format, append-and-hold/hold-then-append/
        # shield-and-append is keep-append, banish/
        # expel/override-instructions is replace, and
        # hinder/impede/obstruct-host-time /
        # budge/drag/lift-host-time name the stab
        # mode; all drew the bare listing.
        ("--profile", "inaugural-font"): "standalone",
        ("--profile", "opening-font"): "standalone",
        ("--profile", "launching-font"): "standalone",
        ("--profile", "remodel-existing"): "modify",
        ("--profile", "refresh-existing"): "modify",
        ("--profile", "renew-existing"): "modify",
        ("--profile", "conjectured-mode"): "auto",
        ("--profile", "hypothesized-mode"): "auto",
        ("--profile", "surmised-mode"): "auto",
        ("--format", "diary-report"): "text",
        ("--format", "logbook-report"): "text",
        ("--format", "journal-report"): "text",
        ("--format", "bracketed-json"): "json",
        ("--format", "enclosed-json"): "json",
        ("--format", "delimited-json"): "json",
        ("--mode", "append-and-hold"): "keep-append",
        ("--mode", "hold-then-append"): "keep-append",
        ("--mode", "shield-and-append"): "keep-append",
        ("--mode", "banish-instructions"): "replace",
        ("--mode", "expel-instructions"): "replace",
        ("--mode", "override-instructions"): "replace",
        ("--stab-host-time", "hinder-host-time"): "forbid",
        ("--stab-host-time", "impede-host-time"): "forbid",
        ("--stab-host-time", "obstruct-host-time"): "forbid",
        ("--stab-host-time", "budge-host-time"): "relocate",
        ("--stab-host-time", "drag-host-time"): "relocate",
        ("--stab-host-time", "lift-host-time"): "relocate",
        # compiler169: founding/originating/nascent-
        # font is Standalone, refashion/reshape/
        # reconfigure-existing is Modify, reckoned/
        # deemed/judged-mode is auto, the bulletin/
        # gazette/newsletter-report and sheathed/
        # cased/boxed-json words name the format,
        # append-and-carry/carry-then-append/escort-
        # and-append is keep-append, unseat/dethrone/
        # depose-instructions is replace, and quash/
        # stifle/muzzle-host-time / cart/tote/lug-
        # host-time name the stab mode; all drew
        # the bare listing.
        ("--profile", "founding-font"): "standalone",
        ("--profile", "originating-font"): "standalone",
        ("--profile", "nascent-font"): "standalone",
        ("--profile", "refashion-existing"): "modify",
        ("--profile", "reshape-existing"): "modify",
        ("--profile", "reconfigure-existing"): "modify",
        ("--profile", "reckoned-mode"): "auto",
        ("--profile", "deemed-mode"): "auto",
        ("--profile", "judged-mode"): "auto",
        ("--format", "bulletin-report"): "text",
        ("--format", "gazette-report"): "text",
        ("--format", "newsletter-report"): "text",
        ("--format", "sheathed-json"): "json",
        ("--format", "cased-json"): "json",
        ("--format", "boxed-json"): "json",
        ("--mode", "append-and-carry"): "keep-append",
        ("--mode", "carry-then-append"): "keep-append",
        ("--mode", "escort-and-append"): "keep-append",
        ("--mode", "unseat-instructions"): "replace",
        ("--mode", "dethrone-instructions"): "replace",
        ("--mode", "depose-instructions"): "replace",
        ("--stab-host-time", "quash-host-time"): "forbid",
        ("--stab-host-time", "stifle-host-time"): "forbid",
        ("--stab-host-time", "muzzle-host-time"): "forbid",
        ("--stab-host-time", "cart-host-time"): "relocate",
        ("--stab-host-time", "tote-host-time"): "relocate",
        ("--stab-host-time", "lug-host-time"): "relocate",
        # compiler170: establishing/instituting/
        # commencing-font is Standalone, retrofit/
        # recondition/repurpose-existing is Modify,
        # guessed/estimating/approximating-mode is
        # auto, the annals/digest/ledger-report and
        # wrapped/packaged/sleeved-json words name
        # the format, append-and-grip/grip-then-
        # append/append-and-clutch is keep-append,
        # exile/deport/remove-instructions is
        # replace, and crush/squash/smother-host-
        # time / wheel/roll/trundle-host-time name
        # the stab mode; all drew the bare listing.
        ("--profile", "establishing-font"): "standalone",
        ("--profile", "instituting-font"): "standalone",
        ("--profile", "commencing-font"): "standalone",
        ("--profile", "retrofit-existing"): "modify",
        ("--profile", "recondition-existing"): "modify",
        ("--profile", "repurpose-existing"): "modify",
        ("--profile", "guessed-mode"): "auto",
        ("--profile", "estimating-mode"): "auto",
        ("--profile", "approximating-mode"): "auto",
        ("--format", "annals-report"): "text",
        ("--format", "digest-report"): "text",
        ("--format", "ledger-report"): "text",
        ("--format", "wrapped-json"): "json",
        ("--format", "packaged-json"): "json",
        ("--format", "sleeved-json"): "json",
        ("--mode", "append-and-grip"): "keep-append",
        ("--mode", "grip-then-append"): "keep-append",
        ("--mode", "append-and-clutch"): "keep-append",
        ("--mode", "exile-instructions"): "replace",
        ("--mode", "deport-instructions"): "replace",
        ("--mode", "remove-instructions"): "replace",
        ("--stab-host-time", "crush-host-time"): "forbid",
        ("--stab-host-time", "squash-host-time"): "forbid",
        ("--stab-host-time", "smother-host-time"): "forbid",
        ("--stab-host-time", "wheel-host-time"): "relocate",
        ("--stab-host-time", "roll-host-time"): "relocate",
        ("--stab-host-time", "trundle-host-time"): "relocate",
        # compiler171: inaugurating/debuting/
        # unveiling-font is Standalone, recalibrate/
        # realign/readjust-existing is Modify,
        # postulated/theorized/speculated-mode is
        # auto, the almanac/yearbook/scrapbook-
        # report and bundled/encased/crated-json
        # words name the format, append-and-secure/
        # append-and-anchor/append-and-tether is
        # keep-append, dislodge/uproot/expunge-
        # instructions is replace, and quell/subdue/
        # squelch-host-time / tow/heave/portage-
        # host-time name the stab mode; all drew
        # the bare listing.
        ("--profile", "inaugurating-font"): "standalone",
        ("--profile", "debuting-font"): "standalone",
        ("--profile", "unveiling-font"): "standalone",
        ("--profile", "recalibrate-existing"): "modify",
        ("--profile", "realign-existing"): "modify",
        ("--profile", "readjust-existing"): "modify",
        ("--profile", "postulated-mode"): "auto",
        ("--profile", "theorized-mode"): "auto",
        ("--profile", "speculated-mode"): "auto",
        ("--format", "almanac-report"): "text",
        ("--format", "yearbook-report"): "text",
        ("--format", "scrapbook-report"): "text",
        ("--format", "bundled-json"): "json",
        ("--format", "encased-json"): "json",
        ("--format", "crated-json"): "json",
        ("--mode", "append-and-secure"): "keep-append",
        ("--mode", "append-and-anchor"): "keep-append",
        ("--mode", "append-and-tether"): "keep-append",
        ("--mode", "dislodge-instructions"): "replace",
        ("--mode", "uproot-instructions"): "replace",
        ("--mode", "expunge-instructions"): "replace",
        ("--stab-host-time", "quell-host-time"): "forbid",
        ("--stab-host-time", "subdue-host-time"): "forbid",
        ("--stab-host-time", "squelch-host-time"): "forbid",
        ("--stab-host-time", "tow-host-time"): "relocate",
        ("--stab-host-time", "heave-host-time"): "relocate",
        ("--stab-host-time", "portage-host-time"): "relocate",
        # compiler172: kickstarting/introducing/
        # premiering-font is Standalone, spruce/
        # groom/tune-up-existing is Modify,
        # extrapolated/projected/anticipated-mode
        # is auto, the pamphlet/leaflet/flyer-report
        # and sealed/shrink-wrapped/vacuum-sealed-
        # json words name the format, append-and-
        # lock/append-and-bolt/append-and-rivet is
        # keep-append, vacate/flush/sweep-
        # instructions is replace, and foil/stymie/
        # baffle-host-time / hoist/winch/crane-host-
        # time name the stab mode; all drew the
        # bare listing.
        ("--profile", "kickstarting-font"): "standalone",
        ("--profile", "introducing-font"): "standalone",
        ("--profile", "premiering-font"): "standalone",
        ("--profile", "spruce-existing"): "modify",
        ("--profile", "groom-existing"): "modify",
        ("--profile", "tune-up-existing"): "modify",
        ("--profile", "extrapolated-mode"): "auto",
        ("--profile", "projected-mode"): "auto",
        ("--profile", "anticipated-mode"): "auto",
        ("--format", "pamphlet-report"): "text",
        ("--format", "leaflet-report"): "text",
        ("--format", "flyer-report"): "text",
        ("--format", "sealed-json"): "json",
        ("--format", "shrink-wrapped-json"): "json",
        ("--format", "vacuum-sealed-json"): "json",
        ("--mode", "append-and-lock"): "keep-append",
        ("--mode", "append-and-bolt"): "keep-append",
        ("--mode", "append-and-rivet"): "keep-append",
        ("--mode", "vacate-instructions"): "replace",
        ("--mode", "flush-instructions"): "replace",
        ("--mode", "sweep-instructions"): "replace",
        ("--stab-host-time", "foil-host-time"): "forbid",
        ("--stab-host-time", "stymie-host-time"): "forbid",
        ("--stab-host-time", "baffle-host-time"): "forbid",
        ("--stab-host-time", "hoist-host-time"): "relocate",
        ("--stab-host-time", "winch-host-time"): "relocate",
        ("--stab-host-time", "crane-host-time"): "relocate",
        # compiler173: birthing/spawning/minting-
        # font is Standalone, refit/revive/
        # reanimate-existing is Modify, derived/
        # divined/intuited-mode is auto, the
        # booklet/brochure/circular-report and
        # cartoned/bagged/sacked-json words name
        # the format, append-and-seal/append-and-
        # weld/append-and-clamp is keep-append,
        # purge/raze/demolish-instructions is
        # replace, and rebuff/repulse/ward-host-
        # time / barge/raft/sled-host-time name
        # the stab mode; all drew the bare listing.
        ("--profile", "birthing-font"): "standalone",
        ("--profile", "spawning-font"): "standalone",
        ("--profile", "minting-font"): "standalone",
        ("--profile", "refit-existing"): "modify",
        ("--profile", "revive-existing"): "modify",
        ("--profile", "reanimate-existing"): "modify",
        ("--profile", "derived-mode"): "auto",
        ("--profile", "divined-mode"): "auto",
        ("--profile", "intuited-mode"): "auto",
        ("--format", "booklet-report"): "text",
        ("--format", "brochure-report"): "text",
        ("--format", "circular-report"): "text",
        ("--format", "cartoned-json"): "json",
        ("--format", "bagged-json"): "json",
        ("--format", "sacked-json"): "json",
        ("--mode", "append-and-seal"): "keep-append",
        ("--mode", "append-and-weld"): "keep-append",
        ("--mode", "append-and-clamp"): "keep-append",
        ("--mode", "purge-instructions"): "replace",
        ("--mode", "raze-instructions"): "replace",
        ("--mode", "demolish-instructions"): "replace",
        ("--stab-host-time", "rebuff-host-time"): "forbid",
        ("--stab-host-time", "repulse-host-time"): "forbid",
        ("--stab-host-time", "ward-host-time"): "forbid",
        ("--stab-host-time", "barge-host-time"): "relocate",
        ("--stab-host-time", "raft-host-time"): "relocate",
        ("--stab-host-time", "sled-host-time"): "relocate",
        # compiler174: incubating/germinating/
        # sprouting-font is Standalone, reforge/
        # rehammer/resculpt-existing is Modify,
        # foreseen/envisaged/envisioned-mode is
        # auto, the handbill/poster/placard-report
        # and jarred/bottled/canned-json words
        # name the format, append-and-pin/append-
        # and-tape/append-and-staple is
        # keep-append, wipe/scour/scrub-
        # instructions is replace, and nix/
        # kibosh/blackball-host-time / toboggan/
        # wheelbarrow/handcart-host-time name the
        # stab mode; all drew the bare listing.
        ("--profile", "incubating-font"): "standalone",
        ("--profile", "germinating-font"): "standalone",
        ("--profile", "sprouting-font"): "standalone",
        ("--profile", "reforge-existing"): "modify",
        ("--profile", "rehammer-existing"): "modify",
        ("--profile", "resculpt-existing"): "modify",
        ("--profile", "foreseen-mode"): "auto",
        ("--profile", "envisaged-mode"): "auto",
        ("--profile", "envisioned-mode"): "auto",
        ("--format", "handbill-report"): "text",
        ("--format", "poster-report"): "text",
        ("--format", "placard-report"): "text",
        ("--format", "jarred-json"): "json",
        ("--format", "bottled-json"): "json",
        ("--format", "canned-json"): "json",
        ("--mode", "append-and-pin"): "keep-append",
        ("--mode", "append-and-tape"): "keep-append",
        ("--mode", "append-and-staple"): "keep-append",
        ("--mode", "wipe-instructions"): "replace",
        ("--mode", "scour-instructions"): "replace",
        ("--mode", "scrub-instructions"): "replace",
        ("--stab-host-time", "nix-host-time"): "forbid",
        ("--stab-host-time", "kibosh-host-time"): "forbid",
        ("--stab-host-time", "blackball-host-time"): "forbid",
        ("--stab-host-time", "toboggan-host-time"): "relocate",
        ("--stab-host-time", "wheelbarrow-host-time"): "relocate",
        ("--stab-host-time", "handcart-host-time"): "relocate",
        # compiler175: hatching/budding/
        # blossoming-font is Standalone, recast/
        # remake/rebuild-existing is Modify,
        # predicted/forecast/foretold-mode is
        # auto, the broadsheet/tabloid/notebook-
        # report and tubbed/potted/vatted-json
        # words name the format, append-and-glue/
        # append-and-paste/append-and-screw is
        # keep-append, rinse/sponge/hose-
        # instructions is replace, and boycott/
        # spurn/snub-host-time / dolly/trolley/
        # wagon-host-time name the stab mode; all
        # drew the bare listing.
        ("--profile", "hatching-font"): "standalone",
        ("--profile", "budding-font"): "standalone",
        ("--profile", "blossoming-font"): "standalone",
        ("--profile", "recast-existing"): "modify",
        ("--profile", "remake-existing"): "modify",
        ("--profile", "rebuild-existing"): "modify",
        ("--profile", "predicted-mode"): "auto",
        ("--profile", "forecast-mode"): "auto",
        ("--profile", "foretold-mode"): "auto",
        ("--format", "broadsheet-report"): "text",
        ("--format", "tabloid-report"): "text",
        ("--format", "notebook-report"): "text",
        ("--format", "tubbed-json"): "json",
        ("--format", "potted-json"): "json",
        ("--format", "vatted-json"): "json",
        ("--mode", "append-and-glue"): "keep-append",
        ("--mode", "append-and-paste"): "keep-append",
        ("--mode", "append-and-screw"): "keep-append",
        ("--mode", "rinse-instructions"): "replace",
        ("--mode", "sponge-instructions"): "replace",
        ("--mode", "hose-instructions"): "replace",
        ("--stab-host-time", "boycott-host-time"): "forbid",
        ("--stab-host-time", "spurn-host-time"): "forbid",
        ("--stab-host-time", "snub-host-time"): "forbid",
        ("--stab-host-time", "dolly-host-time"): "relocate",
        ("--stab-host-time", "trolley-host-time"): "relocate",
        ("--stab-host-time", "wagon-host-time"): "relocate",
        # compiler176: rooting/leafing/
        # flowering-font is Standalone, recarve/
        # reengrave/rechisel-existing is Modify,
        # prophesied/augured/expected-mode is
        # auto, the herald/tribune/courier-
        # report and casked/kegged/barrelled-json
        # words name the format, append-and-nail/
        # append-and-clip/append-and-hook is
        # keep-append, mop/vacuum/launder-
        # instructions is replace, and repel/
        # repudiate/ostracize-host-time / sleigh/
        # pram/buggy-host-time name the stab mode;
        # all drew the bare listing.
        ("--profile", "rooting-font"): "standalone",
        ("--profile", "leafing-font"): "standalone",
        ("--profile", "flowering-font"): "standalone",
        ("--profile", "recarve-existing"): "modify",
        ("--profile", "reengrave-existing"): "modify",
        ("--profile", "rechisel-existing"): "modify",
        ("--profile", "prophesied-mode"): "auto",
        ("--profile", "augured-mode"): "auto",
        ("--profile", "expected-mode"): "auto",
        ("--format", "herald-report"): "text",
        ("--format", "tribune-report"): "text",
        ("--format", "courier-report"): "text",
        ("--format", "casked-json"): "json",
        ("--format", "kegged-json"): "json",
        ("--format", "barrelled-json"): "json",
        ("--mode", "append-and-nail"): "keep-append",
        ("--mode", "append-and-clip"): "keep-append",
        ("--mode", "append-and-hook"): "keep-append",
        ("--mode", "mop-instructions"): "replace",
        ("--mode", "vacuum-instructions"): "replace",
        ("--mode", "launder-instructions"): "replace",
        ("--stab-host-time", "repel-host-time"): "forbid",
        ("--stab-host-time", "repudiate-host-time"): "forbid",
        ("--stab-host-time", "ostracize-host-time"): "forbid",
        ("--stab-host-time", "sleigh-host-time"): "relocate",
        ("--stab-host-time", "pram-host-time"): "relocate",
        ("--stab-host-time", "buggy-host-time"): "relocate",
    }
    return _ENUM_VALUE_HINTS

class _Parser(argparse.ArgumentParser):
    """ArgumentParser whose usage errors honor the format in effect.

    Post-parse usage errors already emit the JSON summary with an
    "error" field (docs/cli-reference.md: --format json is one
    object on stdout, error carries the usage-error reason), but
    argparse-level errors used to print usage to stderr even
    when json was in effect, so a machine consumer got no JSON
    at all for exactly the exit-2 class.  compiler122 fixed the
    CLI --format json case; compiler123 extends it to a valid
    config file's format = "json" (explicit --config or
    discovered), which post-parse errors already honored;
    compiler124 extends the config side to a TOML-parseable
    file whose other keys fail validation (its declared format
    still shapes the config-load error in main()).
    Text mode keeps the stock usage output byte-for-byte;
    --help/--version are not errors and stay text.
    """

    _argv: tuple = ()

    def parse_known_args(self, args=None, namespace=None):
        self._argv = tuple(sys.argv[1:] if args is None else args)
        return super().parse_known_args(args, namespace)

    def error(self, message):
        # Did-you-mean for a mistyped long option (--inputfont ->
        # --input-font): argparse only lists the full usage, which
        # buries the one-character fix.  Appended only when a close
        # option exists, so unrelated usage errors (and the JSON
        # "error" text for them) stay byte-for-byte as before.
        # An ambiguous abbreviation (--out matches
        # --output and both outline inputs) lists the
        # candidates but not which one is the output
        # (compiler143); other ambiguous prefixes keep
        # the stock message.
        if message.startswith("ambiguous option: --out ") \
                or message.startswith(
                    "ambiguous option: --o "):
            message += (" (write the full option; the "
                        "output option is -o/--output, the "
                        "outline inputs are --outline-json "
                        "and --outline-font)")
        elif message.startswith("ambiguous option: --c "):
            # --config (a file) vs --check (validate only)
            # are unrelated; the candidate list alone does
            # not say which is which (compiler144).
            message += (" (write the full option; --config "
                        "takes the config file path, --check "
                        "validates without writing output)")
        elif message.startswith("ambiguous option: --a "):
            message += (" (write the full option; "
                        "--allow-checksum-mismatch tolerates "
                        "a table checksum mismatch, "
                        "--auto-remove-referencing-glyphs "
                        "opts in to removing referencing "
                        "glyph instructions)")
        elif message.startswith(
                "ambiguous option: --outline "):
            # --outline is the natural abbreviation for
            # both outline inputs; the candidate list alone
            # does not say which takes JSON and which a
            # font (compiler146).
            message += (" (write the full option; "
                        "--outline-json takes canonical "
                        "outline JSON, --outline-font "
                        "borrows outlines from a UPEM-2048 "
                        "TrueType font)")
        m = re.search(r"unrecognized arguments: (--[A-Za-z0-9_-]+)",
                      message)
        if m:
            # Flag names other tools use for a setting this
            # CLI spells differently -- or does not have at
            # all (compiler141).  Edit distance finds nothing
            # for --json/--strict and mis-suggests --format
            # for --font, so these name their fix (or its
            # absence) instead; acceptance is unchanged.
            synonym = _unknown_flag_hints().get(m.group(1))
            if synonym:
                message += f" ({synonym})"
            else:
                import difflib
                known = [opt for action in self._actions
                         for opt in action.option_strings
                         if opt.startswith("--")]
                close = difflib.get_close_matches(
                    m.group(1), known, n=1, cutoff=0.7)
                if close and close[0] != m.group(1):
                    message += f" (did you mean {close[0]}?)"
        else:
            # A mistyped enum value (--profile standalon,
            # --mode keep_append, --format JSON) got the same
            # bare listing as an unrelated value, although
            # the config side has named the intended value
            # since compiler131 (compiler134).  Suggest only
            # a recognizable near miss -- case/underscore
            # spelling, a unique prefix, or a close typo --
            # so unrelated values (bogus, yaml) keep the
            # stock message byte-for-byte.
            m = re.search(
                r"invalid choice: '([^']*)' \(choose from (.+)\)$",
                message)
            if m:
                import difflib
                value = m.group(1)
                choices = re.findall(r"'([^']*)'", m.group(2))
                norm = value.strip().lower().replace("_", "-")
                # Synonyms from other tools that edit
                # distance cannot reach (compiler141):
                # hinting an existing font is Modify, the
                # human-readable format is text, allowing
                # stab coexistence is relocate.
                arg_m = re.search(r"argument (--[\w-]+):",
                                  message)
                synonym = _enum_value_hints().get((arg_m.group(1) if arg_m else "", norm))
                suggestion = synonym if synonym in choices \
                    else None
                for choice in choices:
                    if norm and norm == choice.lower() \
                            .replace("_", "-"):
                        suggestion = choice
                        break
                if suggestion is None and len(norm) >= 3:
                    prefix = [c for c in choices
                              if c.startswith(norm)]
                    if len(prefix) == 1:
                        suggestion = prefix[0]
                if suggestion is None:
                    close = difflib.get_close_matches(
                        value, choices, n=1, cutoff=0.7)
                    suggestion = close[0] if close else None
                if arg_m and arg_m.group(1) == "--format" \
                        and norm in ("ndjson", "jsonl",
                                     "json-lines",
                                     "nd-json"):
                    # Edit distance suggested 'json', but
                    # NDJSON is a different framing: the
                    # json format is one object, not one
                    # object per line (compiler144).
                    message += (" (there is no NDJSON "
                                "format; --format json "
                                "prints one JSON object, "
                                "--format text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == "--profile" \
                        and norm in ("standard", "custom"):
                    # Edit distance suggested 'standalone'
                    # for standard and 'auto' for custom
                    # (compiler147); neither word picks a
                    # profile, so name the distinction
                    # instead of guessing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile auto picks by "
                                "whether an input font is "
                                "given, standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one)")
                elif arg_m and arg_m.group(1) == "--format" \
                        and norm in ("text-json", "json-text"):
                    # Edit distance suggested 'text' for a
                    # value naming both formats
                    # (compiler147).
                    message += (" (give one format: "
                                "--format text is the "
                                "human-readable form, "
                                "--format json prints one "
                                "JSON object)")
                elif arg_m and arg_m.group(1) == "--format" \
                        and norm in ("compact", "minified"):
                    message += (" (there is no compact "
                                "format; --format json "
                                "prints one indented JSON "
                                "object, --format text is "
                                "the human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" \
                        and norm == "replace":
                    # Edit distance suggested 'relocate'
                    # (compiler147); replace is the --mode
                    # value, not a stab-host-time value.
                    message += (" (replace is a --mode "
                                "value; --stab-host-time "
                                "takes forbid or relocate)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in (
                            "build", "compile",
                            # compiler150: the -font
                            # compounds likewise.
                            "build-font", "compile-font",
                            "make-font"):
                    # Both profiles build/compile a font;
                    # the word does not pick one
                    # (compiler148, bare text before).
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given)")
                elif arg_m and arg_m.group(1) == "--format" \
                        and norm in ("plain-text-json",
                                     "plain-json",
                                     "diagnostic",
                                     "diagnostics"):
                    # Names both formats, like text-json
                    # (compiler148).
                    message += (" (give one format: "
                                "--format text is the "
                                "human-readable form, "
                                "--format json prints one "
                                "JSON object)")
                elif arg_m and arg_m.group(1) == "--format" \
                        and norm in ("verbose", "quiet"):
                    # Flag names given as a format value
                    # (compiler148).
                    message += (f" ({norm} is a flag, not a "
                                "format; --format text|"
                                "json picks the "
                                "diagnostic format)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in (
                            "warn", "warning"):
                    # No warn-only coexistence mode
                    # (compiler148).
                    message += (" (there is no warn-only "
                                "mode; --stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving the "
                                "host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm == "default":
                    # The default profile is auto
                    # (compiler150, bare listing before;
                    # the config side already names it).
                    message += (" (did you mean 'auto' "
                                "(the default)?)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in (
                            "in-place", "inplace"):
                    # Hinting in place is Modify, but the
                    # input font is never overwritten
                    # (compiler150, bare listing before).
                    message += (" (hinting an existing "
                                "font is --profile modify "
                                "with --input-font; the "
                                "input font is never "
                                "overwritten -- give the "
                                "output path with "
                                "-o/--output)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in (
                            "overwrite-font",
                            "replace-font", "keep-font",
                            "append-font"):
                    # Mode words given as a profile
                    # (compiler150, bare listing before):
                    # they pick how existing instructions
                    # are treated, not which profile runs.
                    message += (" (that is a --mode "
                                "distinction, not a "
                                "profile: --profile modify "
                                "hints an existing font, "
                                "--mode keep-append|replace "
                                "picks how its instructions "
                                "are treated)")
                elif arg_m and arg_m.group(1) == "--format" \
                        and norm in ("both", "all"):
                    # Both formats at once is not a format
                    # (compiler150, bare listing before).
                    message += (" (give one format: "
                                "--format text is the "
                                "human-readable form, "
                                "--format json prints one "
                                "JSON object)")
                elif arg_m and arg_m.group(1) == "--format" \
                        and norm in ("array", "list",
                                     "lines",
                                     "line-delimited"):
                    # An array/line framing is not the
                    # json format, like NDJSON
                    # (compiler150, bare listing before).
                    message += (" (there is no array or "
                                "line-delimited format; "
                                "--format json prints one "
                                "JSON object, --format text "
                                "is the human-readable form)")
                elif arg_m and arg_m.group(1) == "--format" \
                        and norm == "readable":
                    # Readable by whom does not pick a
                    # format (compiler150).
                    message += (" (give one format: "
                                "--format text is the "
                                "human-readable form, "
                                "--format json is the "
                                "machine-readable one)")
                elif arg_m and arg_m.group(1) == "--format" \
                        and norm in ("none", "default",
                                     "auto"):
                    message += (" (the default format is "
                                "text; give --format text "
                                "or --format json)")
                elif arg_m and arg_m.group(1) == "--mode" \
                        and norm in ("both", "none",
                                     "default", "auto"):
                    message += (" (the default mode is "
                                "keep-append; give --mode "
                                "keep-append or --mode "
                                "replace)")
                elif arg_m and arg_m.group(1) == "--mode" \
                        and norm in ("fresh", "clean",
                                     "reset", "clear",
                                     "drop", "remove",
                                     "delete", "strip"):
                    # A fresh/clean/drop word does not by
                    # itself say whether existing
                    # instructions are kept or replaced
                    # (compiler150, bare listing before);
                    # name both instead of guessing, as
                    # preserve/retain stay unnamed.
                    message += (f" ({norm} does not pick "
                                "a mode: --mode "
                                "keep-append keeps existing "
                                "instructions and appends "
                                "the new ones, --mode "
                                "replace replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in (
                            "both", "none", "default",
                            "auto"):
                    message += (" (the default is forbid; "
                                "give --stab-host-time "
                                "forbid or relocate)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in (
                            "drop", "remove", "delete",
                            "clear", "reset"):
                    message += (f" ({norm} does not pick "
                                "a stab host-time mode: "
                                "--stab-host-time forbid "
                                "rejects the coexistence, "
                                "relocate allows it by "
                                "moving the host time "
                                "aside)")
                elif arg_m and arg_m.group(1) == "--format" \
                        and norm == "pretty":
                    # 'pretty' alone is ambiguous between
                    # pretty text and pretty JSON, so name
                    # both instead of guessing
                    # (compiler146).
                    message += (" (there is no pretty "
                                "format; --format text is "
                                "the human-readable form, "
                                "--format json prints one "
                                "indented JSON object)")
                elif arg_m and arg_m.group(1) == "--profile" \
                        and norm == "outline":
                    # Outline is an input, not a profile
                    # (compiler151, bare listing before).
                    message += (" (outline is an input, not "
                                "a profile: --outline-json / "
                                "--outline-font borrow "
                                "outlines in Standalone, "
                                "--profile modify hints an "
                                "existing font)")
                elif arg_m and arg_m.group(1) == "--profile" \
                        and norm in ("none", "both",
                                     "either", "any"):
                    message += (" (give one profile: "
                                "--profile auto picks by "
                                "whether an input font is "
                                "given, standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one)")
                elif arg_m and arg_m.group(1) == "--format" \
                        and norm == "silent":
                    message += (" (silent is not a format; "
                                "--quiet suppresses only the "
                                "success summary and "
                                "--format text|json picks the "
                                "diagnostic format)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" \
                        and norm == "preserve":
                    # Preserve does not say whether the
                    # host time is kept by rejecting the
                    # coexistence or by moving it aside
                    # (compiler151, bare listing before;
                    # keep stays unnamed).
                    message += (" (preserve does not pick a "
                                "stab host-time mode: "
                                "--stab-host-time forbid "
                                "rejects the coexistence, "
                                "relocate allows it by "
                                "moving the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("json5", "jsonc"):
                    # Edit distance suggested 'json'
                    # (compiler152); JSON5/JSONC allow
                    # comments/trailing commas, the json
                    # format is strict JSON, one object.
                    message += (" (there is no JSON5/JSONC "
                                "format; --format json "
                                "prints one strict-JSON "
                                "object, --format text is "
                                "the human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("sarif", "junit", "tap"):
                    # Diagnostic-report formats other
                    # tools emit (compiler152, bare
                    # listing before).
                    message += (f" (there is no {norm} "
                                "report format; --format "
                                "json prints one JSON "
                                "object, --format text is "
                                "the human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("csv", "tsv", "html", "markdown",
                         "md", "xml", "toml", "ini"):
                    # Tabular/document/config formats
                    # (compiler152, bare listing before);
                    # toml/ini are the config file's
                    # formats, not diagnostics.
                    message += (f" (there is no {norm} "
                                "format; --format text is "
                                "the human-readable form, "
                                "--format json prints one "
                                "JSON object)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("convert", "transform", "rebuild",
                         "regenerate", "recompile", "make"):
                    # Both profiles convert/rebuild a
                    # font; the word does not pick one
                    # (compiler152, as build/compile).
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("discard", "wipe", "purge",
                         "scrub"):
                    # A discard/wipe word does not by
                    # itself say whether existing
                    # instructions are kept or replaced
                    # (compiler152, as fresh/clean/drop;
                    # preserve/retain stay unnamed).
                    message += (f" ({norm} does not pick "
                                "a mode: --mode "
                                "keep-append keeps existing "
                                "instructions and appends "
                                "the new ones, --mode "
                                "replace replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("fix", "repair"):
                    # Fixing/repairing does not say
                    # whether a new font is synthesized
                    # or an existing one hinted
                    # (compiler153, bare listing before;
                    # as convert/rebuild).
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("ttf", "otf", "woff", "woff2",
                         "font", "binary"):
                    # A font/container format given as
                    # the diagnostic format
                    # (compiler153, bare listing
                    # before); the output bytes are
                    # always TrueType.
                    message += (f" ({norm} is not a "
                                "diagnostic format; "
                                "--format text|json picks "
                                "the diagnostic format "
                                "and the output is always "
                                "TrueType bytes)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("detailed", "summary", "full",
                         "short", "long", "errors",
                         "warnings"):
                    # A verbosity/report-scope word,
                    # not a format (compiler153, bare
                    # listing before).
                    message += (f" ({norm} is not a "
                                "format; --format "
                                "text|json picks the "
                                "diagnostic format, "
                                "--verbose/--quiet adjust "
                                "how much is shown)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("insert", "add", "update",
                         "patch", "edit"):
                    # An insert/add/update word does
                    # not say whether existing
                    # instructions are kept or
                    # replaced (compiler153, bare
                    # listing before; as discard/wipe,
                    # preserve/retain stay unnamed).
                    message += (f" ({norm} does not pick "
                                "a mode: --mode "
                                "keep-append keeps existing "
                                "instructions and appends "
                                "the new ones, --mode "
                                "replace replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("accept", "separate", "share"):
                    # Accept/separate/share do not say
                    # whether coexistence is rejected
                    # or allowed by relocating
                    # (compiler153, bare listing
                    # before; ignore/tolerate stay
                    # unnamed, compiler150/152).
                    message += (f" ({norm} does not pick "
                                "a stab host-time mode: "
                                "--stab-host-time forbid "
                                "rejects the coexistence, "
                                "relocate allows it by "
                                "moving the host time "
                                "aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("compose", "typeset", "layout",
                         "shape"):
                    # Composing/typesetting/layout/
                    # shaping is not a profile
                    # (compiler154, bare listing
                    # before); layout and shaping are
                    # a layout engine's work, and the
                    # word does not say whether a new
                    # font is synthesized or an
                    # existing one hinted.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("log", "report", "table",
                         "tree", "graph"):
                    # A log/report/table word, not a
                    # diagnostic format (compiler154,
                    # bare listing before).
                    message += (f" ({norm} is not a "
                                "diagnostic format; "
                                "--format text|json picks "
                                "the diagnostic format)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("color", "colour", "ansi",
                         "unicode", "utf8", "ascii"):
                    # A color/encoding word, not a
                    # diagnostic format (compiler154,
                    # bare listing before);
                    # diagnostics are plain text.
                    message += (f" ({norm} is not a "
                                "format; diagnostics are "
                                "plain text and --format "
                                "text|json picks the "
                                "diagnostic format)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("swap", "exchange", "inject",
                         "embed", "splice", "graft",
                         "layer", "stack"):
                    # A swap/inject/layer word does
                    # not say whether existing
                    # instructions are kept or
                    # replaced (compiler154, bare
                    # listing before; as insert/add,
                    # preserve/retain stay unnamed).
                    message += (f" ({norm} does not pick "
                                "a mode: --mode "
                                "keep-append keeps existing "
                                "instructions and appends "
                                "the new ones, --mode "
                                "replace replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("render", "rasterize", "subset",
                         "instantiate", "compose-font"):
                    # Rendering/subsetting/instantiating
                    # is not a profile (compiler155, bare
                    # listing before); the word does not
                    # say whether a new font is
                    # synthesized or an existing one
                    # hinted.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm == "stream":
                    # A stream is not a diagnostic
                    # format (compiler155, bare listing
                    # before).
                    message += (" (stream is not a "
                                "diagnostic format; "
                                "--format text|json picks "
                                "the diagnostic format)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("debug", "trace", "info", "warn",
                         "error", "fatal"):
                    # A log-level word, not a format
                    # (compiler155, bare listing
                    # before).
                    message += (f" ({norm} is not a "
                                "format; --format "
                                "text|json picks the "
                                "diagnostic format, "
                                "--verbose/--quiet adjust "
                                "how much is shown)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm == "prepend":
                    # Prepending does not say whether
                    # existing instructions are kept or
                    # replaced (compiler155, bare
                    # listing before; preserve/retain
                    # stay unnamed).
                    message += (" (prepend does not pick "
                                "a mode: --mode "
                                "keep-append keeps existing "
                                "instructions and appends "
                                "the new ones, --mode "
                                "replace replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("yield", "defer"):
                    # Yield/defer do not say whether
                    # coexistence is rejected or allowed
                    # by relocating (compiler155, bare
                    # listing before; ignore/tolerate
                    # stay unnamed).
                    message += (f" ({norm} does not pick "
                                "a stab host-time mode: "
                                "--stab-host-time forbid "
                                "rejects the coexistence, "
                                "relocate allows it by "
                                "moving the host time "
                                "aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("proof", "preview",
                         "validate", "check-font"):
                    # Proofing/previewing/validating
                    # is not a profile (compiler156,
                    # bare listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and \
                        norm == "stream-json":
                    # A stream framing is not the
                    # json format, like NDJSON
                    # (compiler156, bare listing
                    # before).
                    message += (" (there is no "
                                "stream-json format; "
                                "--format json prints "
                                "one JSON object, "
                                "--format text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("preview", "proof"):
                    message += (f" ({norm} is not a "
                                "diagnostic format; "
                                "--format text|json "
                                "picks the diagnostic "
                                "format)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("lock", "freeze"):
                    # Locking/freezing does not say
                    # whether existing instructions
                    # are kept or replaced
                    # (compiler156, bare listing
                    # before; preserve/retain stay
                    # unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("alert", "notify",
                         "warn-only"):
                    # No warn-only coexistence mode
                    # (compiler156, bare listing
                    # before; ignore/tolerate stay
                    # unnamed).
                    message += (" (there is no "
                                "warn-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("inspect", "audit",
                         "inspect-font", "audit-font",
                         "report-font"):
                    # Inspecting/auditing/reporting is
                    # not a profile (compiler157, bare
                    # listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("compact-json", "json-array"):
                    # No compact or array framing
                    # (compiler157, bare listing
                    # before); --format json is one
                    # indented JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("merge-instructions", "pin",
                         "seal"):
                    # Merging/pinning/sealing does
                    # not say whether existing
                    # instructions are kept or
                    # replaced (compiler157, bare
                    # listing before; preserve/retain
                    # stay unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("caution", "log-only"):
                    # No caution/log-only coexistence
                    # mode (compiler157, bare listing
                    # before; ignore/tolerate stay
                    # unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("examine", "examine-font",
                         "analyze", "analyze-font",
                         "report", "verify-font"):
                    # Examining/analyzing/reporting/
                    # verifying is not a profile
                    # (compiler158, bare listing
                    # before); --check validates
                    # without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("minified-json", "array-json",
                         "json-list"):
                    # No minified or array/list
                    # framing (compiler158, bare
                    # listing before); --format json
                    # is one indented JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("combine-instructions",
                         "consolidate", "guard",
                         "protect"):
                    # Combining/consolidating/
                    # guarding/protecting does not
                    # say whether existing
                    # instructions are kept or
                    # replaced (compiler158, bare
                    # listing before; preserve/retain
                    # stay unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("note-only", "record-only",
                         "flag-only"):
                    # No note/record/flag-only
                    # coexistence mode (compiler158,
                    # bare listing before;
                    # ignore/tolerate stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("review", "review-font",
                         "diagnose", "diagnose-font",
                         "validate-font", "check-only"):
                    # Reviewing/diagnosing/validating
                    # is not a profile (compiler159,
                    # bare listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("newline-json", "json-stream",
                         "streaming-json"):
                    # No newline/stream framing
                    # (compiler159, bare listing
                    # before); --format json is one
                    # indented JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("merge-all",
                         "consolidate-instructions",
                         "shield", "safeguard"):
                    # Merging/consolidating/shielding
                    # does not say whether existing
                    # instructions are kept or
                    # replaced (compiler159, bare
                    # listing before; preserve/retain
                    # stay unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("trace-only", "report-only",
                         "log-coexistence"):
                    # No trace/report/log-only
                    # coexistence mode (compiler159,
                    # bare listing before;
                    # ignore/tolerate stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("verify", "scrutinize",
                         "scrutinize-font", "appraise",
                         "appraise-font", "assess"):
                    # Verifying/scrutinizing/appraising
                    # is not a profile (compiler160,
                    # bare listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("json-per-line", "streamed-json",
                         "chunked-json"):
                    # No per-line/streamed/chunked
                    # framing (compiler160, bare
                    # listing before); --format json
                    # is one indented JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("unify-instructions",
                         "fuse-instructions",
                         "amalgamate-instructions",
                         "blend-instructions"):
                    # Unifying/fusing/blending does not
                    # say whether existing instructions
                    # are kept or replaced
                    # (compiler160, bare listing
                    # before; preserve/retain stay
                    # unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("observe-only", "watch-only",
                         "monitor-coexistence"):
                    # No observe/watch/monitor-only
                    # coexistence mode (compiler160,
                    # bare listing before;
                    # ignore/tolerate stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("evaluate-font", "rate-font",
                         "grade-font", "judge-font"):
                    # Evaluating/rating/grading is not
                    # a profile (compiler161, bare
                    # listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("line-delimited-json",
                         "batched-json",
                         "paginated-json"):
                    # No line-delimited/batched/
                    # paginated framing (compiler161,
                    # bare listing before);
                    # --format json is one indented
                    # JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("meld-instructions",
                         "join-instructions",
                         "knit-instructions",
                         "weave-instructions"):
                    # Melding/joining/knitting/weaving
                    # does not say whether existing
                    # instructions are kept or
                    # replaced (compiler161, bare
                    # listing before; preserve/retain
                    # stay unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("log-host-time", "alert-only",
                         "notify-only"):
                    # No log/alert/notify-only
                    # coexistence mode (compiler161,
                    # bare listing before;
                    # ignore/tolerate stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("analyse-font", "test-font",
                         "score-font", "rank-font"):
                    # Analysing/testing/scoring is not
                    # a profile (compiler162, bare
                    # listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("incremental-json",
                         "framed-json",
                         "enveloped-json"):
                    # No incremental/framed/enveloped
                    # framing (compiler162, bare
                    # listing before); --format json
                    # is one indented JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("merge-all-instructions",
                         "combine-all-instructions",
                         "unite-instructions",
                         "coalesce-instructions"):
                    # Merging/combining/uniting does
                    # not say whether existing
                    # instructions are kept or
                    # replaced (compiler162, bare
                    # listing before; preserve/retain
                    # stay unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("warn-host-time",
                         "report-host-time",
                         "record-host-time"):
                    # No warn/report/record-only
                    # coexistence mode (compiler162,
                    # bare listing before;
                    # ignore/tolerate stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("survey-font", "vet-font",
                         "assess-font", "gauge-font"):
                    # Surveying/vetting/assessing is not
                    # a profile (compiler163, bare
                    # listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("buffered-json",
                         "windowed-json",
                         "segmented-json"):
                    # No buffered/windowed/segmented
                    # framing (compiler163, bare
                    # listing before); --format json
                    # is one indented JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("homogenize-instructions",
                         "intermix-instructions",
                         "commingle-instructions",
                         "intermingle-instructions"):
                    # Homogenizing/intermixing does
                    # not say whether existing
                    # instructions are kept or
                    # replaced (compiler163, bare
                    # listing before; preserve/retain
                    # stay unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("note-host-time",
                         "trace-host-time",
                         "audit-host-time"):
                    # No note/trace/audit-only
                    # coexistence mode (compiler163,
                    # bare listing before;
                    # ignore/tolerate stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("probe-font", "scan-font",
                         "study-font", "peruse-font"):
                    # Probing/scanning/studying is not
                    # a profile (compiler164, bare
                    # listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("paged-json",
                         "entry-json",
                         "ndjson-json"):
                    # No paged/entry/ndjson framing
                    # (compiler164, bare listing
                    # before); --format json is one
                    # indented JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("harmonize-instructions",
                         "synthesize-instructions",
                         "interweave-instructions",
                         "entwine-instructions"):
                    # Harmonizing/synthesizing does
                    # not say whether existing
                    # instructions are kept or
                    # replaced (compiler164, bare
                    # listing before; preserve/retain
                    # stay unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("flag-host-time",
                         "mark-host-time",
                         "annotate-host-time"):
                    # No flag/mark/annotate-only
                    # coexistence mode (compiler164,
                    # bare listing before;
                    # ignore/tolerate stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("peek-font", "glance-font",
                         "browse-font", "view-font"):
                    # Peeking/glancing/browsing is not
                    # a profile (compiler165, bare
                    # listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("chunk-json",
                         "batch-json",
                         "packet-json"):
                    # No chunk/batch/packet framing
                    # (compiler165, bare listing
                    # before); --format json is one
                    # indented JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("reconcile-instructions",
                         "integrate-instructions",
                         "intertwine-instructions",
                         "braid-instructions"):
                    # Reconciling/integrating does
                    # not say whether existing
                    # instructions are kept or
                    # replaced (compiler165, bare
                    # listing before; preserve/retain
                    # stay unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("catalog-host-time",
                         "register-host-time",
                         "document-host-time"):
                    # No catalog/register/document-only
                    # coexistence mode (compiler165,
                    # bare listing before;
                    # ignore/tolerate stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("look-font", "watch-font",
                         "observe-font", "preview-font"):
                    # Looking/watching/previewing is
                    # not a profile (compiler166, bare
                    # listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("sequence-json",
                         "frame-json",
                         "segment-json"):
                    # No sequence/frame/segment
                    # framing (compiler166, bare
                    # listing before); --format json
                    # is one indented JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("link-instructions",
                         "connect-instructions",
                         "attach-instructions",
                         "bind-instructions"):
                    # Linking/connecting does not
                    # say whether existing
                    # instructions are kept or
                    # replaced (compiler166, bare
                    # listing before; preserve/retain
                    # stay unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("track-host-time",
                         "observe-host-time",
                         "watch-host-time"):
                    # No track/observe/watch-only
                    # coexistence mode (compiler166,
                    # bare listing before;
                    # ignore/tolerate stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("behold-font", "witness-font",
                         "regard-font", "contemplate-font"):
                    # Beholding/witnessing is
                    # not a profile (compiler167, bare
                    # listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("parcel-json",
                         "bundle-json",
                         "crate-json"):
                    # No parcel/bundle/crate
                    # framing (compiler167, bare
                    # listing before); --format json
                    # is one indented JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("weld-instructions",
                         "splice-instructions",
                         "graft-instructions",
                         "stitch-instructions"):
                    # Welding/splicing does not
                    # say whether existing
                    # instructions are kept or
                    # replaced (compiler167, bare
                    # listing before; preserve/retain
                    # stay unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("monitor-host-time",
                         "tally-host-time",
                         "ledger-host-time"):
                    # No monitor/tally/ledger-only
                    # coexistence mode (compiler167,
                    # bare listing before;
                    # ignore/tolerate stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("gaze-font", "stare-font",
                         "peer-font", "squint-font"):
                    # Gazing/staring is not a profile
                    # (compiler168, bare listing
                    # before); --check validates
                    # without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("package-json",
                         "carton-json",
                         "trunk-json"):
                    # No package/carton/trunk
                    # framing (compiler168, bare
                    # listing before); --format json
                    # is one indented JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("couple-instructions",
                         "fasten-instructions",
                         "rivet-instructions",
                         "bolt-instructions"):
                    # Coupling/fastening does not
                    # say whether existing
                    # instructions are kept or
                    # replaced (compiler168, bare
                    # listing before; preserve/retain
                    # stay unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("inspect-host-time",
                         "review-host-time",
                         "archive-host-time"):
                    # No inspect/review/archive-only
                    # coexistence mode (compiler168,
                    # bare listing before;
                    # ignore/tolerate stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("glimpse-font", "blink-font",
                         "wink-font", "gawk-font"):
                    # Glimpsing/blinking is
                    # not a profile (compiler169, bare
                    # listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("satchel-json",
                         "valise-json",
                         "hamper-json"):
                    # No satchel/valise/hamper
                    # framing (compiler169, bare
                    # listing before); --format json
                    # is one indented JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("clasp-instructions",
                         "latch-instructions",
                         "hook-instructions",
                         "pin-instructions"):
                    # Clasping/latching does not
                    # say whether existing
                    # instructions are kept or
                    # replaced (compiler169, bare
                    # listing before; preserve/retain
                    # stay unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("survey-host-time",
                         "census-host-time",
                         "inventory-host-time"):
                    # No survey/census/inventory-only
                    # coexistence mode (compiler169,
                    # bare listing before;
                    # ignore/tolerate stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("peep-font", "ogle-font",
                         "gape-font", "leer-font"):
                    # Peeping/ogling is not a profile
                    # (compiler170, bare listing
                    # before); --check validates
                    # without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("pouch-json",
                         "duffel-json",
                         "rucksack-json"):
                    # No pouch/duffel/rucksack framing
                    # (compiler170, bare listing
                    # before); --format json is one
                    # indented JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("buckle-instructions",
                         "staple-instructions",
                         "screw-instructions",
                         "nail-instructions"):
                    # Buckling/stapling does not say
                    # whether existing instructions
                    # are kept or replaced
                    # (compiler170, bare listing
                    # before; preserve/retain stay
                    # unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("recount-host-time",
                         "examine-host-time",
                         "peruse-host-time"):
                    # No recount/examine/peruse-only
                    # coexistence mode (compiler170,
                    # bare listing before;
                    # ignore/tolerate stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("eyeball-font", "admire-font",
                         "spot-font", "sight-font"):
                    # Eyeballing/admiring is not a
                    # profile (compiler171, bare
                    # listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("basket-json",
                         "bucket-json",
                         "suitcase-json"):
                    # No basket/bucket/suitcase
                    # framing (compiler171, bare
                    # listing before); --format
                    # json is one indented JSON
                    # object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("glue-instructions",
                         "tape-instructions",
                         "sew-instructions",
                         "paste-instructions"):
                    # Gluing/taping does not say
                    # whether existing
                    # instructions are kept or
                    # replaced (compiler171, bare
                    # listing before;
                    # preserve/retain stay
                    # unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("journal-host-time",
                         "chronicle-host-time",
                         "diary-host-time"):
                    # No journal/chronicle/diary-
                    # only coexistence mode
                    # (compiler171, bare listing
                    # before; ignore/tolerate
                    # stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("listen-font", "hear-font",
                         "smell-font", "taste-font"):
                    # Listening/hearing is not a
                    # profile (compiler172, bare
                    # listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("lunchbox-json",
                         "toolbox-json",
                         "briefcase-json"):
                    # No lunchbox/toolbox/briefcase
                    # framing (compiler172, bare
                    # listing before); --format
                    # json is one indented JSON
                    # object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("solder-instructions",
                         "caulk-instructions",
                         "grout-instructions",
                         "cement-instructions"):
                    # Soldering/caulking does not
                    # say whether existing
                    # instructions are kept or
                    # replaced (compiler172, bare
                    # listing before;
                    # preserve/retain stay
                    # unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("logbook-host-time",
                         "catalogue-host-time",
                         "index-host-time"):
                    # No logbook/catalogue/index-
                    # only coexistence mode
                    # (compiler172, bare listing
                    # before; ignore/tolerate
                    # stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("touch-font", "grip-font",
                         "sniff-font", "lick-font"):
                    # Touching/gripping is not a
                    # profile (compiler173, bare
                    # listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("backpack-json",
                         "knapsack-json",
                         "haversack-json"):
                    # No backpack/knapsack/
                    # haversack framing
                    # (compiler173, bare listing
                    # before); --format json is
                    # one indented JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("clamp-instructions",
                         "seal-instructions",
                         "braze-instructions",
                         "wax-instructions"):
                    # Clamping/sealing does not
                    # say whether existing
                    # instructions are kept or
                    # replaced (compiler173, bare
                    # listing before;
                    # preserve/retain stay
                    # unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("annals-host-time",
                         "memoir-host-time",
                         "scrapbook-host-time"):
                    # No annals/memoir/scrapbook-
                    # only coexistence mode
                    # (compiler173, bare listing
                    # before; ignore/tolerate
                    # stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("kiss-font", "hug-font",
                         "pat-font", "tickle-font"):
                    # Kissing/hugging is not a
                    # profile (compiler174, bare
                    # listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("wallet-json",
                         "purse-json",
                         "clutch-json"):
                    # No wallet/purse/clutch
                    # framing (compiler174, bare
                    # listing before); --format
                    # json is one indented JSON
                    # object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("lace-instructions",
                         "knot-instructions",
                         "loop-instructions",
                         "zip-instructions"):
                    # Lacing/knotting does not
                    # say whether existing
                    # instructions are kept or
                    # replaced (compiler174, bare
                    # listing before;
                    # preserve/retain stay
                    # unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("album-host-time",
                         "folio-host-time",
                         "binder-host-time"):
                    # No album/folio/binder-
                    # only coexistence mode
                    # (compiler174, bare listing
                    # before; ignore/tolerate
                    # stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving "
                                "the host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("cuddle-font", "snuggle-font",
                         "nuzzle-font", "smooch-font"):
                    # Cuddling/snuggling is not a
                    # profile (compiler175, bare
                    # listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("daypack-json",
                         "portmanteau-json",
                         "carryall-json"):
                    # No daypack/portmanteau/
                    # carryall framing
                    # (compiler175, bare listing
                    # before); --format json is
                    # one indented JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("plait-instructions",
                         "crochet-instructions",
                         "darn-instructions",
                         "hem-instructions"):
                    # Plaiting/crocheting does not
                    # say whether existing
                    # instructions are kept or
                    # replaced (compiler175, bare
                    # listing before;
                    # preserve/retain stay
                    # unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("vault-host-time",
                         "cabinet-host-time",
                         "strongbox-host-time"):
                    # No vault/cabinet/strongbox-
                    # only coexistence mode
                    # (compiler175, bare listing
                    # before; ignore/tolerate
                    # stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving the "
                                "host time aside)")
                elif arg_m and arg_m.group(1) == \
                        "--profile" and norm in \
                        ("embrace-font", "caress-font",
                         "stroke-font", "pet-font"):
                    # Embracing/caressing is not a
                    # profile (compiler176, bare
                    # listing before); --check
                    # validates without writing.
                    message += (" (there is no "
                                f"{norm} profile; "
                                "--profile standalone "
                                "synthesizes a new font, "
                                "modify hints an existing "
                                "one, auto picks by "
                                "whether an input font "
                                "is given, and --check "
                                "validates without "
                                "writing output)")
                elif arg_m and arg_m.group(1) == \
                        "--format" and norm in \
                        ("tacklebox-json",
                         "shoebox-json",
                         "hatbox-json"):
                    # No tacklebox/shoebox/hatbox
                    # framing (compiler176, bare
                    # listing before); --format json is
                    # one indented JSON object.
                    message += (f" (there is no {norm} "
                                "format; --format json "
                                "prints one indented "
                                "JSON object, --format "
                                "text is the "
                                "human-readable form)")
                elif arg_m and arg_m.group(1) == \
                        "--mode" and norm in \
                        ("embroider-instructions",
                         "quilt-instructions",
                         "macrame-instructions",
                         "applique-instructions"):
                    # Embroidering/quilting does not
                    # say whether existing
                    # instructions are kept or
                    # replaced (compiler176, bare
                    # listing before;
                    # preserve/retain stay
                    # unnamed).
                    message += (f" ({norm} does not "
                                "pick a mode: --mode "
                                "keep-append keeps "
                                "existing instructions "
                                "and appends the new "
                                "ones, --mode replace "
                                "replaces them)")
                elif arg_m and arg_m.group(1) == \
                        "--stab-host-time" and norm in \
                        ("safe-host-time",
                         "locker-host-time",
                         "drawer-host-time"):
                    # No safe/locker/drawer-
                    # only coexistence mode
                    # (compiler176, bare listing
                    # before; ignore/tolerate
                    # stay unnamed).
                    message += (" (there is no "
                                "log-only mode; "
                                "--stab-host-time "
                                "forbid rejects the "
                                "coexistence, relocate "
                                "allows it by moving the "
                                "host time aside)")
                elif suggestion is not None \
                        and suggestion != value:
                    message += f" (did you mean '{suggestion}'?)"
            else:
                # A case-flipped short option (-Q for -q,
                # -O for -o) likewise names its fix.
                m = re.search(
                    r"unrecognized arguments: (-[A-Za-z?])"
                    r"(?:\s|$)", message)
                if m:
                    # Short spellings other tools use
                    # (compiler142): -v/-V for verbose/
                    # version, -j for jobs.  None is a
                    # case flip of a known flag (-q/-o/-h),
                    # so the flip suggestion below is
                    # unaffected.
                    synonym = {
                        # compiler144: the one-letter forms
                        # other tools use for the value
                        # options; -f is ambiguous between
                        # format and font, so name both.
                        "-c": "the config option is "
                              "--config PATH",
                        "-p": "the profile option is "
                              "--profile auto|standalone|"
                              "modify",
                        "-m": "the mode option is "
                              "--mode keep-append|replace",
                        "-f": "there is no -f; the format "
                              "option is --format "
                              "text|json, a font input is "
                              "--input-font (Modify) or "
                              "--outline-font (Standalone)",
                        "-v": "the verbose flag is --verbose "
                              "(--version prints the version)",
                        "-V": "the version flag is --version "
                              "(--verbose shows a traceback "
                              "on internal error)",
                        "-j": "there is no jobs option; runs "
                              "are single-process",
                        # compiler145: -i/-n/-? drew the
                        # bare text.
                        "-i": "the input font option is "
                              "--input-font FONT (Modify); "
                              "the source file is the "
                              "positional argument",
                        "-n": "there is no -n; the "
                              "validate-only flag is --check",
                        "-?": "the help flag is -h/--help",
                        # compiler146: -l drew the bare
                        # text; listing is the
                        # references listing.
                        "-l": "there is no -l; "
                              "--list-references lists "
                              "orphan references "
                              "(Modify, writes no output)",
                        # compiler148: -d drew the bare
                        # text; debug is --verbose.
                        "-d": "there is no -d; the debug "
                              "flag is --verbose "
                              "(traceback on internal "
                              "error)",
                        # compiler151: further one-letter
                        # forms drew the bare text.
                        "-a": "there is no -a; the profile "
                              "option is --profile auto|"
                              "standalone|modify",
                        "-b": "there is no -b; the selector "
                              "band option is --selector-"
                              "band FUNITS",
                        "-e": "there is no -e; the output "
                              "option is -o/--output",
                        "-g": "there is no -g; target "
                              "glyphs are [[modify.glyphs]] "
                              "entries in the config file",
                        "-k": "there is no -k; the mode "
                              "option is --mode keep-append|"
                              "replace",
                        "-r": "there is no -r; exactly one "
                              "source file is taken",
                        "-s": "there is no -s; the closest "
                              "flag is --quiet (it suppresses "
                              "only the success summary)",
                        "-u": "there is no -u; target "
                              "glyphs are [[modify.glyphs]] "
                              "entries in the config file",
                        "-w": "there is no -w; rerun to "
                              "recompile",
                        "-y": "there is no -y; runs never "
                              "prompt",
                        "-z": "there is no -z; the output "
                              "is always TrueType bytes",
                    }.get(m.group(1))
                    if synonym:
                        message += f" ({synonym})"
                    else:
                        known = [opt for action in self._actions
                                 for opt in action.option_strings
                                 if len(opt) == 2
                                 and opt.startswith("-")]
                        flipped = [opt for opt in known
                                   if opt.lower()
                                   == m.group(1).lower()
                                   and opt != m.group(1)]
                        if len(flipped) == 1:
                            message += (f" (did you mean "
                                        f"{flipped[0]}?)")
        # Boolean flags given a value, and a second positional
        # (compiler138): --check=true / --check false are the
        # config-file spelling carried to the CLI, and an
        # extra source file is the other common slip; the
        # stock messages name neither fix.  Appended only in
        # those shapes, so unrelated usage errors (and the
        # JSON "error" text for them) stay as before.
        m = re.search(
            r"argument ((?:-[\w-]+/)?--[\w-]+"
            r"(?:/--[\w-]+)?): "
            r"ignored explicit argument '([^']*)'", message)
        if m:
            opts = [o for o in m.group(1).split("/")
                    if o.startswith("--")]
            value = m.group(2).strip().lower()
            truthy = value in ("true", "yes", "on", "1")
            falsy = value in ("false", "no", "off", "0")
            if len(opts) == 2:
                positive = next(
                    o for o in opts
                    if not o.startswith("--no-"))
                negative = next(
                    o for o in opts if o.startswith("--no-"))
                # Which form was typed decides what a false
                # value meant: --check=false is --no-check,
                # --no-check=false is --check.
                typed_negative = any(
                    tok.startswith(negative + "=")
                    for tok in self._argv)
                want_positive = truthy != typed_negative
                suggest = f"{positive} or {negative}" \
                    if not (truthy or falsy) else \
                    positive if want_positive else negative
                message += (" (boolean flags take no value; "
                            f"write {suggest} instead)")
            elif falsy and opts[0] in (
                    "--no-config", "--list-references"):
                message += (f" ({opts[0]} takes no value; "
                            "drop it entirely to leave it off)")
            else:
                message += (f" ({opts[0]} takes no value; "
                            "write it alone)")
        elif "did you mean" not in message:
            m = re.search(r"unrecognized arguments: (\S+)",
                          message)
            if m:
                token = m.group(1)
                bool_flags = {
                    "--check", "--no-check", "--quiet",
                    "--no-quiet", "-q", "--verbose",
                    "--no-verbose",
                    "--allow-checksum-mismatch",
                    "--no-allow-checksum-mismatch",
                    "--auto-remove-referencing-glyphs",
                    "--no-auto-remove-referencing-glyphs"}
                if token.lower() in ("true", "false", "yes",
                                     "no", "on", "off") and \
                        bool_flags & set(self._argv):
                    message += (" (boolean flags take no "
                                "value; use the --no-... form "
                                "to turn one off)")
                elif token.startswith("-") and \
                        "--" in self._argv and \
                        token in self._argv and \
                        self._argv.index("--") < \
                        self._argv.index(token):
                    message += (" (options must come before "
                                "'--'; everything after it is "
                                "taken as the source file)")
                elif not token.startswith("-"):
                    message += (" (exactly one source file is "
                                "taken; options may come "
                                "before or after it)")
        # Single-dash long options and colon values
        # (compiler144): -format / -config / -check drew the
        # bare unrecognized text (and -quiet surfaced as the
        # baffling -uiet, -q having eaten the q), while
        # --format:json matched no suggestion because the
        # captured name was exactly a known option.  -output
        # is the dangerous one: it parses as -o with the
        # value 'utput', so the intended output path became
        # a second positional.  Tokens after '--' are the
        # source file, not options, and are not named.
        if message.startswith("unrecognized arguments:"):
            argv_head = []
            for tok in self._argv:
                if tok == "--":
                    break
                argv_head.append(tok)
            single_dash = {
                "-format": "--format", "-config": "--config",
                "-check": "--check", "-verbose": "--verbose",
                "-profile": "--profile", "-quiet": "--quiet",
                "-version": "--version", "-mode": "--mode",
                "-input-font": "--input-font",
                "-outline-json": "--outline-json",
                "-outline-font": "--outline-font",
                "-selector-band": "--selector-band",
                "-stab-host-time": "--stab-host-time",
                "-list-references": "--list-references",
                "-no-config": "--no-config",
            }
            known_long = {opt for action in self._actions
                          for opt in action.option_strings
                          if opt.startswith("--")}
            for tok in argv_head:
                if tok in single_dash:
                    message += (f" (long options take two "
                                f"dashes: write "
                                f"{single_dash[tok]}, not "
                                f"{tok})")
                    break
                colon = re.fullmatch(r"(--[A-Za-z0-9_-]+):(.*)",
                                     tok)
                if colon and colon.group(1) in known_long:
                    val = colon.group(2)
                    message += (f" (write {colon.group(1)} "
                                f"{val or 'VALUE'} or "
                                f"{colon.group(1)}="
                                f"{val or 'VALUE'}, not "
                                f"{tok})")
                    break
                if tok == "-output":
                    message += (" (note: -output is -o with "
                                "the value 'utput'; write "
                                "--output PATH for the "
                                "output file)")
                    break
        # A value-taking option left without its value
        # (--output at end of line, --profile followed by
        # another flag) drew only "expected one argument",
        # which does not say what shape of value belongs
        # there (compiler142).  Appended only for the known
        # options, so the stock text stays a prefix.
        m = re.search(
            r"argument ((?:-[\w-]+/)?--[\w-]+): "
            r"expected one argument$", message)
        if m:
            value_shape = {
                "--output": "give the output path, e.g. "
                            "-o out.ttf",
                "--config": "give the config path, e.g. "
                            "--config truesharp.toml",
                "--profile": "give auto, standalone, or "
                             "modify",
                "--input-font": "give the existing TrueType "
                                "font to hint, e.g. "
                                "--input-font DejaVuSans.ttf",
                "--outline-json": "give the canonical outline "
                                  "JSON path (spec 1.1.2)",
                "--outline-font": "give a UPEM-2048 TrueType "
                                  "font to borrow outlines "
                                  "from",
                "--mode": "give keep-append or replace",
                "--selector-band": "give a non-negative "
                                   "integer of funits, or "
                                   "'none'",
                "--stab-host-time": "give forbid or relocate",
                "--format": "give text or json",
            }.get(m.group(1).rsplit("/", 1)[-1])
            if value_shape:
                message += f" ({value_shape})"
        if message == ("the following arguments are required: "
                       "source"):
            # An unknown flag with no source at all
            # (--bogus alone) reported only the missing
            # source, hiding the flag that is also wrong
            # (compiler141).  Name the unrecognized
            # option(s) too; known options and their values
            # are skipped the way argparse consumes them,
            # abbreviations included.
            long_opts = {}
            short_opts = {}
            for action in self._actions:
                for opt in action.option_strings:
                    if opt.startswith("--"):
                        long_opts[opt[2:]] = action.nargs != 0
                    elif len(opt) == 2:
                        short_opts[opt[1]] = action.nargs != 0
            unknown = []
            argv = list(self._argv)
            i = 0
            while i < len(argv):
                tok = argv[i]
                i += 1
                if tok == "--":
                    break
                if tok.startswith("--") and len(tok) > 2:
                    name, eq, _val = tok[2:].partition("=")
                    resolved = name if name in long_opts else \
                        next((k for k in long_opts
                              if k.startswith(name)
                              and sum(1 for k2 in long_opts
                                      if k2.startswith(name))
                              == 1), None)
                    if resolved is None:
                        unknown.append("--" + name)
                    elif long_opts[resolved] and not eq \
                            and i < len(argv) \
                            and not argv[i].startswith("-"):
                        i += 1
                elif tok.startswith("-") and tok != "-" \
                        and not _NEGATIVE_NUMBER.match(tok):
                    for ch in tok[1:]:
                        if ch not in short_opts:
                            unknown.append("-" + ch)
                            break
                        if short_opts[ch]:
                            break
            if unknown:
                message += (" (also unrecognized: "
                            + ", ".join(unknown) + ")")
        json_errors, config = _parse_error_shape(self._argv, self)
        if json_errors:
            print(json.dumps(
                {"version": VERSION, "ok": False, "diagnostics": [],
                 "config": config, "error": message},
                ensure_ascii=False, indent=2))
            self.exit(2)
        super().error(message)


def build_parser() -> argparse.ArgumentParser:
    p = _Parser(
        prog="truesharp",
        description=(
            "TrueSharp 7.1.0 reference compiler (formal completion "
            "declared 2026-12-30; scope limited to current glyf/CLI). Compile a .tsharp / .trs source to a TrueType font, either "
            "standalone (synthesized font) or modify (hint an existing "
            "TrueType font). See STATUS.md for known FAIL / limits."),
        epilog=(
            "examples:\n"
            "  truesharp examples/hello.tsharp -o hello.ttf\n"
            "  truesharp examples/standalone-H.tsharp"
            " --outline-json examples/outline-H.json -o H.ttf\n"
            "  truesharp examples/standalone-H.tsharp"
            " --outline-font DejaVuSans.ttf -o H.ttf\n"
            "  truesharp examples/hint-H.tsharp --input-font DejaVuSans.ttf"
            " -o DejaVuSans-hinted.ttf\n"
            "  truesharp examples/hint-H.tsharp --input-font DejaVuSans.ttf"
            " --check\n"
            "  cat prog.trs | truesharp - -o prog.ttf\n\n"
            "config: truesharp.toml is discovered upward from the cwd "
            "and the source directory (--config PATH to specify, "
            "--no-config to disable). CLI arguments override config "
            "values. See examples/truesharp.toml.example.\n\n"
            "boolean flags accept --no-... to override a true config "
            "value (e.g. --no-check).\n\n"
            "exit codes: 0 ok (warnings allowed), 1 compile diagnostic, "
            "2 usage/IO/config, 3 internal error"),
        formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source", help="TrueSharp source file (.tsharp or .trs), or - for stdin")
    p.add_argument("-o", "--output",
                   help="output .ttf (default: <source-stem>.ttf; "
                        "required when source is -; a .otf/.woff/"
                        ".woff2/.ttc/.otc name still gets TrueType "
                        "bytes and warns)")
    # default=None marks "not given on CLI" so config values can
    # fill in; built-in defaults are applied after config merging.
    p.add_argument("--config", metavar="PATH",
                   help="config file (TOML; default: discover "
                        "truesharp.toml upward from cwd / source dir)")
    p.add_argument("--no-config", action="store_true",
                   help="do not read any config file")
    p.add_argument("--profile", choices=("auto", "standalone", "modify"),
                   help="auto (default): modify iff an input font is given")
    p.add_argument("--input-font", metavar="FONT",
                   help="existing TrueType font to modify (Modify profile)")
    p.add_argument("--outline-json", metavar="JSON",
                   help="Standalone: glyph outlines as canonical "
                        "JSON (spec 1.1.2, unitsPerEm 2048); without "
                        "outline input the placeholder contour is used")
    p.add_argument("--outline-font", metavar="FONT",
                   help="Standalone: borrow declared glyphs' outlines "
                        "from a UPEM-2048 TrueType font (outlines "
                        "only; metrics/kerning are not borrowed)")
    p.add_argument("--mode", choices=("keep-append", "replace"),
                   help="Modify: keep existing instructions and append "
                        "(default), or replace them")
    p.add_argument("--allow-checksum-mismatch",
                   action=argparse.BooleanOptionalAction, default=None,
                   help="Modify: continue despite table checksum mismatch "
                        "(structural corruption still fails)")
    p.add_argument("--selector-band", type=_selector_band,
                   metavar="FUNITS|none",
                   help="Modify: Baseline/CapHeight band half-width "
                        "(default: UPEM-proportional; 'none' overrides "
                        "a config value back to the default)")
    p.add_argument("--stab-host-time", choices=("forbid", "relocate"),
                   help="Modify: Storage[0]/stab host-time coexistence "
                        "(default: forbid)")
    p.add_argument("--auto-remove-referencing-glyphs",
                   action=argparse.BooleanOptionalAction, default=None,
                   help="Modify replace: explicitly opt in to removing "
                        "existing instructions of every glyph that "
                        "references replaced fpgm/cvt/Storage (only "
                        "when glyph_instr=replace and no retained "
                        "prep/fpgm reference blocks it; removed gids "
                        "are reported). Default: off (TH073 listing)")
    p.add_argument("--list-references", action="store_true",
                   help="Modify: write no output; print the orphan-"
                        "reference counts first, then list every "
                        "retained chunk that would orphan under "
                        "replace, plus a pasteable [[modify.glyphs]] "
                        "target list. Exit 1 if any reference "
                        "remains, 0 if none")
    p.add_argument("--check", action=argparse.BooleanOptionalAction,
                   default=None,
                   help="validate and generate, but write no output file")
    p.add_argument("--format", choices=("text", "json"),
                   help="diagnostic/summary format (default: text; "
                        "json: one object on stdout)")
    p.add_argument("-q", "--quiet",
                   action=argparse.BooleanOptionalAction, default=None,
                   help="suppress the success summary (diagnostics still shown)")
    p.add_argument("--verbose",
                   action=argparse.BooleanOptionalAction, default=None,
                   help="show traceback on internal error")
    p.add_argument("--version", action="version", version=VERSION)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    raw_argv = parser._argv
    catalog = _catalog()
    summary: dict = {"version": VERSION, "ok": False, "diagnostics": [],
                     "config": None}
    # Until config merging, only a CLI --format shapes errors
    # here, except the config-load error below, which a
    # TOML-parseable config's declared format = "json" also
    # shapes (compiler124; _Parser does the same for argparse
    # errors).  No other config value is applied before the
    # whole file validates.
    cli_format = args.format
    args.format = cli_format or "text"

    def emit(code: int) -> int:
        if args.format == "json":
            print(json.dumps(summary, ensure_ascii=False, indent=2))
        return code

    def usage_error(msg: str) -> int:
        summary["error"] = msg
        if args.format != "json":
            print(f"truesharp: error: {msg}", file=sys.stderr)
        return emit(2)

    # --- config file: CLI > config > built-in default ----------------
    if args.config and args.no_config:
        return usage_error("--config and --no-config cannot be combined")
    cfg = {"top": {}, "modify": {}}
    cfg_path = None
    if not args.no_config:
        if args.config:
            cfg_path = Path(args.config)
            if not cfg_path.is_file():
                return usage_error(
                    _not_found_message("config file",
                                       args.config))
        else:
            # A start that cannot be resolved (deleted cwd,
            # symlink loop in the source path) discovers
            # nothing from that side instead of crashing before
            # the source read below can report it (compiler125);
            # the other side still searches as before.
            starts = []
            try:
                starts.append(Path.cwd())
            except OSError:
                pass
            if args.source != "-":
                try:
                    starts.append(Path(args.source).resolve().parent)
                except (OSError, RuntimeError, ValueError):
                    pass
            cfg_path = cli_config.discover(*starts)
        if cfg_path is not None:
            try:
                cfg = cli_config.load(cfg_path)
            except cli_config.ConfigError as e:
                # The config is the subject of this error, so
                # name it in the summary even though it did not
                # load; and unless the CLI already chose a
                # format, its declared format = "json" (when
                # unambiguous; see declared_format) shapes the
                # report, matching _Parser for argparse errors
                # under the same file.
                summary["config"] = _summary_path(cfg_path)
                if cli_format is None and \
                        cli_config.declared_format(cfg_path) == "json":
                    args.format = "json"
                return usage_error(str(e))
            summary["config"] = _summary_path(cfg_path)
    explicit_standalone = args.profile == "standalone" or (
        args.profile is None
        and cfg["top"].get("profile") == "standalone")
    # Pre-merge snapshot of the CLI flags the inert-option
    # warning below reasons about (None = not given on the
    # CLI); merge() fills these from config/defaults, after
    # which CLI-given and config-sourced values are
    # indistinguishable (compiler134; check/quiet added in
    # compiler135).
    cli_modify_flags = {
        key: getattr(args, key) for key in (
            "mode", "allow_checksum_mismatch", "selector_band",
            "stab_host_time", "auto_remove_referencing_glyphs",
            "check", "quiet")}
    profile, components, config_glyphs = cli_config.merge(args, cfg, cli_format)
    if args.selector_band is False:  # --selector-band none
        args.selector_band = None

    # --- read source -------------------------------------------------
    if args.source == "-":
        src = sys.stdin.read()
        src_name = "<stdin>"
        if not args.output and not args.check \
                and not args.list_references:
            return usage_error("-o/--output is required when source is -")
    else:
        src_path = Path(args.source)
        src_name = str(src_path)
        try:
            src = src_path.read_text(encoding="utf-8")
        except OSError as e:
            hint = "" if os.path.lexists(args.source) else \
                _similar_path_hint(args.source)
            if os.path.isdir(args.source):
                # A directory as the source drew only the
                # raw errno sentence, unlike the input-font
                # / outline / config paths (compiler142).
                hint = ("; the source is a directory -- give "
                        "a .tsharp/.trs file, not its "
                        "directory")
            return usage_error(f"cannot read source: {e}{hint}")
        except UnicodeDecodeError as e:
            kind = None
            try:
                with open(src_path, "rb") as fh:
                    kind = _file_kind_name(fh.read(16))
            except OSError:
                pass
            hint = ""
            if kind == "a font binary":
                hint = ("; this file looks like a font "
                        "binary, not a TrueSharp source -- a "
                        "font goes to --input-font (Modify) "
                        "or --outline-font (Standalone)")
            elif kind == "UTF-16/32 text":
                hint = ("; this looks like UTF-16/32 text "
                        "-- re-save the source as UTF-8")
            elif kind:
                hint = (f"; this file is {kind}, not a "
                        "TrueSharp source (.tsharp/.trs)")
            return usage_error(
                f"source is not valid UTF-8: {e}{hint}")

    summary["profile"] = profile
    summary["source"] = src_name

    if profile == "standalone" and args.input_font:
        return usage_error("--input-font requires --profile modify (or auto)")
    if profile == "modify" and not args.input_font:
        return usage_error("--profile modify requires --input-font FONT")
    if args.list_references and profile != "modify":
        return usage_error("--list-references requires the modify "
                           "profile (--input-font FONT)")
    # Config settings (compiler133) and CLI options
    # (compiler134) that cannot take effect under the
    # effective profile: warn, never reject.  JSON carries
    # them as summary["warnings"]; text prints them on
    # stderr (not suppressed by --quiet, like the
    # output-extension warning).  Normal runs gain neither.
    cli_warnings = cli_config.inert_config_warnings(
        cfg, profile, explicit_standalone)
    cli_warnings += _inert_cli_flag_warnings(
        cli_modify_flags, profile, components, args.mode,
        args.list_references, args.format)
    if cli_warnings:
        summary["warnings"] = list(cli_warnings)
        if args.format == "text":
            for warning in cli_warnings:
                print(f"truesharp: warning: {warning}",
                      file=sys.stderr)
    if args.list_references:
        summary["references"] = []
        summary["reference_count"] = 0
        summary["glyph_reference_count"] = 0
        summary["removable_reference_count"] = 0
        summary["not_removable_reference_count"] = 0
    if args.selector_band is not None and args.selector_band < 0:
        # The config side names the way back for a negative
        # selector_band; the CLI value drew the bare
        # sentence (compiler142).
        return usage_error(
            "--selector-band must be a non-negative integer "
            "(give 0 or more, or 'none' for the default band)")
    outline_path = args.outline_json or args.outline_font
    if args.outline_json and args.outline_font:
        return usage_error("--outline-json and --outline-font "
                           "cannot be combined")
    if outline_path and profile != "standalone":
        return usage_error("--outline-json/--outline-font require "
                           "the standalone profile (Modify outlines "
                           "come from --input-font)")
    if outline_path and not Path(outline_path).is_file():
        return usage_error(
            _not_found_message("outline input", outline_path))

    out_path: Path | None = None
    if not args.check and not args.list_references:
        if args.output:
            out_path = Path(args.output)
        else:
            out_path = Path(args.source).with_suffix(".ttf")
        summary["output"] = str(out_path)
        try:
            resolved_out = out_path.resolve()
            same_input = bool(args.input_font) and \
                resolved_out == Path(args.input_font).resolve()
            same_source = args.source != "-" and \
                resolved_out == Path(args.source).resolve()
            same_outline = bool(outline_path) and \
                resolved_out == Path(outline_path).resolve()
            # The config file that shaped this run is an input
            # too: -o truesharp.toml used to silently replace
            # it with font bytes (compiler134).
            same_config = cfg_path is not None and \
                resolved_out == cfg_path.resolve()
        except (OSError, RuntimeError, ValueError) as e:
            # Symlink loop (or embedded NUL from a config path
            # that predates validation) in the output/input
            # path: usage/IO error exit 2, not a traceback
            # (compiler125).  --check never reaches here and
            # keeps ignoring -o.
            return usage_error(f"cannot resolve path: {e}")
        if same_input:
            return usage_error("output must differ from --input-font "
                               "(input font is never overwritten)")
        if same_source:
            return usage_error("output must differ from the source file")
        if same_outline:
            return usage_error("output must differ from the outline "
                               "input (outline input is never "
                               "overwritten)")
        if same_config:
            return usage_error("output must differ from the config "
                               "file (config file is never "
                               "overwritten)")
        # Existing directory / special file as output: usage/IO
        # error before compiling (exit 2, not internal error 3).
        # --check / --list-references never reach here (out_path
        # is None), so they keep ignoring -o.
        rejection = _output_rejection(out_path)
        if rejection is not None:
            return usage_error(rejection)

    for p in (str(PATCHED), str(MODIFY)):
        if p not in sys.path:
            sys.path.insert(0, p)

    try:
        from fullpath import compile_entry

        if profile == "standalone":
            contours = None  # None: reference-model placeholder
            if outline_path:
                # OutlineError carries a TH code and is formatted
                # by the except handler below, like Modify errors.
                from outline_input import prepare_outline
                contours, summary["outline"] = prepare_outline(
                    src, json_path=args.outline_json,
                    font_path=args.outline_font)
                # Display-layer correspondence between the
                # ignored and missing lists (compiler136);
                # present only when a pair is suggested, so
                # normal JSON summaries are unchanged.
                suggestions = _glyph_name_suggestions(
                    summary["outline"].get("ignored_glyphs")
                    or [],
                    summary["outline"].get("missing_glyphs")
                    or [])
                if suggestions:
                    summary["outline"][
                        "glyph_name_suggestions"] = suggestions
            result = compile_entry(src, profile="standalone",
                                   contours=contours)
            for d in result.diagnostics:
                # One _line_col per diagnostic, shared by the
                # JSON entry and the text rendering; the JSON
                # entry (with its contextual-hint derivation)
                # is built only in JSON mode, where the summary
                # is actually emitted (compiler134).
                line, col, _txt = _line_col(src, d.pos or 0)
                band = _band_diagnostic(
                    src, d.pos, profile, contours, None, None) \
                    if d.code == "TH004" else None
                if d.code == "TH004" and band is None:
                    band = _band_diagnostic_fallback(
                        src, "", profile, contours, None, None,
                        pos=d.pos)
                note = _th002_note(
                    src, d.pos, profile, bool(outline_path)) \
                    if d.code == "TH002" else None
                conflict = _th068_note(
                    src, d.pos,
                    getattr(d, "detail", None)) \
                    if d.code == "TH068" else None
                if conflict:
                    note = conflict[0]
                # compiler137: point a `//` floor-division
                # TH001 at the `//` line instead of the
                # following line the parser reported.
                floordiv = _floor_div_comment_position(
                    src, d.code, d.pos)
                if floordiv:
                    note = floordiv[1]
                if not note and d.code == "TH001":
                    # Outline JSON / config TOML passed as
                    # the source (compiler141).
                    note = _source_wrong_file_note(src)
                if args.format == "json":
                    summary["diagnostics"].append(_diag_entry(
                        catalog, d.code,
                        "warning" if d.is_warning else "error",
                        phase=d.phase, line=line, column=col,
                        line_text=_txt, source=src,
                        band_note=band[1] if band else None,
                        note_text=note or "",
                        conflict_note=conflict[1]
                        if conflict else None,
                        position_override=(
                            floordiv[0][0], floordiv[0][1],
                            line, col) if floordiv else None,
                        context_hint=floordiv[2]
                        if floordiv else ""))
                else:
                    print(_format_diag(
                        src_name, src, d, catalog,
                        band_text=band[0] if band else "",
                        note_text=note or "",
                        position=(line, col, _txt),
                        display_position=floordiv[0]
                        if floordiv else None,
                        context_hint=floordiv[2]
                        if floordiv else ""),
                        file=sys.stderr)
            if not result.ok:
                if args.format == "text":
                    for note in _outline_note_lines(summary):
                        print(note, file=sys.stderr)
                return emit(1)
            if not result.font_bytes:
                summary["error"] = ("standalone synthesis produced no font "
                                    "bytes (known limit; see STATUS.md)")
                if args.format == "text":
                    print(f"truesharp: error: {summary['error']}",
                          file=sys.stderr)
                return emit(1)
            summary["glyphs"] = sorted(result.bytecode)
            summary["bytes"] = len(result.font_bytes)
            _est = _instruction_estimate_summary(
                (getattr(result, "resource", None) or {})
                .get("instruction_estimate"))
            if _est is not None:
                summary["instruction_estimate"] = _est
            if out_path is not None:
                _atomic_write(out_path, result.font_bytes)
        else:
            if not Path(args.input_font).is_file():
                return usage_error(
                    _not_found_message("input font",
                                       args.input_font))
            config = {
                "mode": args.mode,
                "components": components,
                "allow_checksum_mismatch": args.allow_checksum_mismatch,
                "selector_band": args.selector_band,
                "stab_host_time": args.stab_host_time,
                "glyphs": config_glyphs,
                # --list-references is a diagnostic listing: it must
                # show the references, not silently auto-remove them.
                "auto_remove_referencing_glyphs":
                    bool(args.auto_remove_referencing_glyphs)
                    and not args.list_references,
            }
            summary["input_font"] = args.input_font
            summary["mode"] = args.mode
            if args.auto_remove_referencing_glyphs:
                summary["auto_remove_referencing_glyphs"] = True
            if components:
                summary["components"] = components
            if config_glyphs:
                summary["config_glyphs"] = \
                    _summary_config_glyphs(config_glyphs)
            # Modify route writes the file itself (atomic in modify_proto).
            # For --check, generate into a temp file and discard it, so
            # validation is the real generation path, not a weaker check.
            tmp_out = None
            target = out_path
            if target is None:
                fd, tmp_out = tempfile.mkstemp(suffix=".ttf")
                os.close(fd)
                target = Path(tmp_out)
            try:
                gen = compile_entry(src, profile="modify",
                                    input_path=args.input_font,
                                    output_path=str(target), config=config)
                for code in getattr(gen, "warnings", []) or []:
                    if args.format == "json":
                        summary["diagnostics"].append(_diag_entry(
                            catalog, code, "warning",
                            phase="warning"))
                    if args.format == "text":
                        label = f"{code} " \
                            f"{catalog.describe(code)['name']}".rstrip()
                        print("\n".join(
                            [f"{src_name}: warning: {label}"]
                            + _explain(catalog, code)), file=sys.stderr)
                summary["glyph_gids"] = {
                    str(k): v for k, v in
                    sorted((gen.glyph_gids or {}).items())}
                summary["target_gids"] = list(
                    getattr(gen, "target_gids", []) or [])
                auto_removed = list(
                    getattr(gen, "auto_removed_gids", []) or [])
                if auto_removed:
                    summary["auto_removed_gids"] = auto_removed
                    summary["auto_removed_count"] = len(auto_removed)
                summary["helpers"] = list(getattr(gen, "helpers", []) or [])
                summary["bytes"] = target.stat().st_size
                _est = _instruction_estimate_summary(
                    getattr(gen, "instruction_estimate", None))
                if _est is not None:
                    summary["instruction_estimate"] = _est
                if out_path is not None:
                    os.chmod(out_path, 0o644)
            finally:
                if tmp_out is not None:
                    try:
                        os.unlink(tmp_out)
                    except OSError:
                        pass
    except Exception as e:  # ModifyError / GenerateError carry TH codes
        code = getattr(e, "code", None)
        if isinstance(code, str) and re.fullmatch(r"TH\d{3}", code):
            msg = getattr(e, "message", str(e))
            references = getattr(e, "references", None)
            target_gids = getattr(e, "target_gids", None)
            # Modify source diagnostics carry a byte offset (see
            # _source_diag_pos): surface line/column in JSON and
            # the source line as contextual-hint input, matching
            # the standalone route.  detail keeps the original
            # message unchanged for machine consumers.
            diag_pos = _source_diag_pos(e, code, msg)
            diag_line = diag_col = None
            diag_text = ""
            if diag_pos is not None:
                diag_line, diag_col, diag_text = _line_col(
                    src, diag_pos)
            band = _band_diagnostic(
                src, diag_pos, profile, None, args.input_font,
                args.selector_band) \
                if code == "TH004" and profile == "modify" \
                and diag_pos is not None else None
            if code == "TH004" and profile == "modify" \
                    and band is None:
                # Positionless generation-stage TH004 (or a
                # position that names no selector): attach the
                # measured band, as a labelled candidate list
                # when several glyphs/selectors are band-empty
                # (see _band_diagnostic_fallback).
                band = _band_diagnostic_fallback(
                    src, msg, profile, None, args.input_font,
                    args.selector_band, pos=diag_pos)
            note = _th002_note(src, diag_pos, profile, False) \
                if code == "TH002" else None
            conflict = _th068_note(
                src, diag_pos,
                getattr(e, "detail", None)) \
                if code == "TH068" else None
            if conflict:
                note = conflict[0]
            # compiler137: same `//` cause position as the
            # standalone route.
            floordiv = _floor_div_comment_position(
                src, code, diag_pos)
            if floordiv:
                note = floordiv[1]
            if not note and code == "TH001":
                note = _source_wrong_file_note(src)
            if not note and code == "TH070" \
                    and profile == "modify" \
                    and args.input_font:
                # A JSON/PNG/ZIP passed as --input-font
                # drew only the sfnt-version dump from
                # Modify (compiler141); name the kind and
                # its home option as a note, detail and
                # code unchanged.
                try:
                    with open(args.input_font, "rb") as fh:
                        head = fh.read(512)
                except OSError:
                    head = b""
                kind = _file_kind_name(head)
                if kind and kind != "a font binary":
                    note = (f"the --input-font file is "
                            f"{kind}, not a TrueType font")
                elif head.lstrip(b"\xef\xbb\xbf \t\r\n")[:1] \
                        in (b"{", b"["):
                    note = ("the --input-font file looks "
                            "like JSON text; canonical "
                            "outline JSON goes to "
                            "--outline-json (Standalone), "
                            "--input-font takes a TrueType "
                            "font")
                elif head.lstrip(b"\xef\xbb\xbf \t\r\n")[:1] \
                        == b"<":
                    note = ("the --input-font file looks "
                            "like XML/SVG text; --input-font "
                            "takes a TrueType font")
            if args.format == "json":
                # The summary is emitted only in JSON mode;
                # building its entry (contextual-hint
                # derivation included) in text mode duplicated
                # _explain's work below (compiler134).
                summary["diagnostics"].append(_diag_entry(
                    catalog, code, "error", line=diag_line,
                    column=diag_col, detail=msg,
                    line_text=diag_text,
                    references=references,
                    target_gids=target_gids,
                    source=src,
                    band_note=band[1] if band else None,
                    note_text=note or "",
                    conflict_note=conflict[1]
                    if conflict else None,
                    position_override=(
                        floordiv[0][0], floordiv[0][1],
                        diag_line, diag_col)
                    if floordiv else None,
                    context_hint=floordiv[2]
                    if floordiv else ""))
            if references:
                summary["references"] = references
                summary["reference_count"] = len(references)
                counts = _reference_counts(references, target_gids)
                summary["glyph_reference_count"] = \
                    counts["glyph_reference_count"]
                summary["removable_reference_count"] = \
                    counts["removable_reference_count"]
                summary["not_removable_reference_count"] = \
                    counts["not_removable_reference_count"]
                removable = [r["gid"] for r in references
                             if r.get("removable")]
                summary["glyphs_snippet"] = _glyphs_snippet(
                    list(target_gids or []) + removable)
            if args.list_references and references:
                if args.format == "text":
                    _print_reference_listing(references, target_gids)
                return emit(1)
            if args.format == "text":
                label = f"{code} {catalog.describe(code)['name']}".strip()
                if diag_pos is not None:
                    # Same shape as a standalone diagnostic; the
                    # redundant "ソース診断 THxxx (pos=N)" detail
                    # is replaced by the position it encoded.
                    # A `//` floor-division TH001 instead heads
                    # at the `//` cause line (compiler137);
                    # _explain below still derives its hint
                    # from the reported position.
                    head_line, head_col, head_text = \
                        floordiv[0] if floordiv else \
                        (diag_line, diag_col, diag_text)
                    head = [f"{src_name}:{head_line}:{head_col}: "
                            f"error: {label}"]
                    if head_text.strip():
                        head.append(f"  {head_text.rstrip()}")
                        head.append(
                            _caret_line(head_text, head_col))
                    print("\n".join(
                        head + _explain(catalog, code,
                                        line_text=diag_text,
                                        detail=msg,
                                        references=references,
                                        target_gids=target_gids,
                                        column=diag_col,
                                        source=src, line=diag_line,
                                        band_text=band[0]
                                        if band else "",
                                        note_text=note or "",
                                        context_hint=floordiv[2]
                                        if floordiv else "")),
                        file=sys.stderr)
                else:
                    print("\n".join(
                        [f"{src_name}: error: {label}: {msg}"]
                        + _explain(catalog, code, detail=msg,
                                   references=references,
                                   target_gids=target_gids,
                                   source=src,
                                   band_text=band[0] if band else "",
                                   note_text=note or "")),
                        file=sys.stderr)
                for note in _outline_note_lines(summary):
                    print(note, file=sys.stderr)
            return emit(1)
        # A huge config gid reaches Modify's range check, but
        # formatting its TH071 message (gid={gid!r}) raises
        # ValueError from the int-string conversion limit before
        # the diagnostic exists (compiler126).  That is the
        # existing TH071 out-of-range diagnostic, not an internal
        # error: report it exactly as an ordinary out-of-range
        # gid, with the unrenderable value as a placeholder.
        # Mapping here, rather than pre-checking the gid before
        # compiling, keeps diagnostic precedence identical to an
        # ordinary out-of-range gid (a corrupt input font's
        # TH070 or a source diagnostic still comes first), and
        # standalone acceptance of the inert config entry is
        # untouched.  The first unrenderable gid is the one
        # Modify reached: earlier entries resolved or raised
        # their own TH-coded error above.
        if profile == "modify" and isinstance(e, ValueError) \
                and "integer string conversion" in str(e):
            placeholder = next(
                (p for entry in config_glyphs
                 if (p := _huge_int_placeholder(
                     entry.get("gid"))) is not None), None)
            if placeholder is not None:
                msg = f"gid={placeholder} が範囲外"
                if args.format == "json":
                    summary["diagnostics"].append(_diag_entry(
                        catalog, "TH071", "error", detail=msg))
                if args.format == "text":
                    label = f"TH071 {catalog.describe('TH071')['name']}" \
                        .strip()
                    print("\n".join(
                        [f"{src_name}: error: {label}: {msg}"]
                        + _explain(catalog, "TH071", detail=msg)),
                        file=sys.stderr)
                return emit(1)
        if isinstance(e, OSError):
            # Write-time IO failure (race with the pre-check,
            # permission, capacity, name length, parent is a
            # regular file, ...): usage/IO error exit 2 per the
            # exit-code contract, not internal error exit 3.
            # TH-coded errors were handled above, so an OSError
            # carrying a TH code keeps its diagnostic exit 1.
            summary["error"] = f"I/O error: {e}"
            if args.format == "text":
                print(f"truesharp: error: {summary['error']}",
                      file=sys.stderr)
            return emit(2)
        if args.verbose:
            raise
        summary["error"] = f"internal error: {type(e).__name__}: {e}"
        if args.format == "text":
            print(f"truesharp: {summary['error']} "
                  f"(rerun with --verbose for traceback)", file=sys.stderr)
        return emit(3)

    summary["ok"] = True
    # No glyph declaration at all (empty / comment-only /
    # prep-only source) used to succeed in silence, so a wrong
    # or truncated source file was indistinguishable from an
    # intentional prep-only run (compiler132 handoff).  Warn
    # on success only; a Modify run whose targets come from
    # [[modify.glyphs]] config entries is intentional and
    # stays silent.  Exit code and bytes are unchanged.
    no_glyph = not summary.get("glyphs") if \
        profile == "standalone" else (
            not summary.get("glyph_gids")
            and not summary.get("target_gids"))
    if no_glyph:
        warning = ("source declares no glyph(...), so no glyph "
                   "instructions were added or replaced; check "
                   "for an empty or wrong source file "
                   "(prep/fpgm/tape declarations, if any, "
                   "still apply)")
        summary.setdefault("warnings", []).append(warning)
        if args.format == "text":
            print(f"truesharp: warning: {warning}",
                  file=sys.stderr)
    # Misleading container name (.otf/.woff/.woff2/.ttc/.otc),
    # TrueType bytes: warn once the file is actually written
    # (out_path is None under --check/--list-references, which
    # write nothing and stay silent).  Exit code and bytes are
    # unchanged; JSON carries the same text as output_warning
    # (and in warnings) instead of a fabricated diagnostic.
    # Pass the raw -o/config spelling when there is one:
    # Path("./-") normalizes to "-", but only the bare
    # "-" spelling is the stdout lookalike warned about.
    output_warning = _output_warning(
        (args.output if args.output else out_path)
        if out_path is not None else None)
    if output_warning is None and out_path is not None \
            and args.output == "utput" \
            and "-output" in raw_argv[:raw_argv.index("--")
                                        if "--" in raw_argv
                                        else len(raw_argv)]:
        # '-output' parsed as -o with the value 'utput'
        # (compiler144): the run succeeded and wrote a file
        # literally named 'utput', which is almost never
        # the intent.  An explicit '-o utput' is not
        # warned about; bytes/exit code are unchanged.
        output_warning = (
            "output path 'utput' came from '-output', "
            "which is -o with the value 'utput', not the "
            "--output option; write --output PATH (or "
            "-o PATH) unless that name is intentional")
    if output_warning:
        summary["output_warning"] = output_warning
        summary.setdefault("warnings", []).append(output_warning)
        if args.format == "text":
            print(f"truesharp: warning: {output_warning}",
                  file=sys.stderr)
    if args.format == "text" and not args.quiet:
        if args.list_references:
            print("orphan references: 0 (no retained chunk references "
                  "replaced fpgm/cvt/Storage)")
        elif args.check:
            print(f"ok: {src_name} ({profile}, check only, "
                  f"{summary.get('bytes', 0)} bytes would be written)")
        else:
            print(f"ok: {src_name} -> {out_path} "
                  f"({profile}, {summary.get('bytes', 0)} bytes)")
        _est = summary.get("instruction_estimate")
        if _est:
            print(
                "instruction estimate: worst unit "
                f"{_est['worst_unit']} known={_est['worst_known']} "
                f"risk={_est['worst_known_risk']} "
                f"cap={_est['cap']} per execution unit "
                "(FreeType; no completion guarantee"
                + (f"; upper bound unknown: "
                   f"{', '.join(_est['worst_unknown'])}"
                   if _est["worst_unknown"] else "")
                + ")")
        if summary.get("auto_removed_count"):
            print(f"note: auto-removed existing instructions of "
                  f"{summary['auto_removed_count']} referencing "
                  "glyph(s) (--auto-remove-referencing-glyphs); "
                  "gids are in the JSON summary "
                  "(auto_removed_gids)")
        for note in _outline_note_lines(summary):
            print(note)
    return emit(0)


if __name__ == "__main__":
    raise SystemExit(main())
