#!/usr/bin/env python3
"""K04 round5: real-glyph extraction performance measurement.

Measures the single extraction API (extraction.extract_stems +
extract_bars, both axes) on outlines taken from real glyf fonts
already present on this machine (no downloads).  This is a
measurement harness only: it adds no normative vertex cap and no
timeout diagnostic to the extraction API or the spec (spec 3.6.1
item 11 stands).  The optional --per-glyph-timeout is a bench-side
guard so one pathological glyph cannot block the whole run; a
glyph stopped by it is recorded as censored ("> timeout"), never
as a measured time and never as a pass.

Outlines are fontTools getCoordinates() expansions, i.e. composite
glyphs are measured as their expanded outline.  Note the Modify
generation route currently rejects geometric operations on
composite glyphs (TH032) and modify/source.py maps composites to
no contours, so the composite rows are an API-level upper bound,
not a claim about the Modify route; simple/composite counts are
reported separately so the simple-only subset can be read off.

Timing is cold-cache per glyph (all extraction caches cleared
before each glyph, matching a first extraction of that glyph;
repeat selectors on the same glyph hit the cache) and the primary
metric is time.process_time() (CPU), because wall clock on this
machine is shared with other work.  Wall time is recorded too.

Usage:
  python3 bench_real_glyphs.py                 # stratified sample
  python3 bench_real_glyphs.py --full          # every glyph
  python3 bench_real_glyphs.py --full --per-glyph-timeout 30 \
      --json ../../reports/round5-real-glyph-perf.json
  python3 bench_real_glyphs.py FONT.ttf [...]  # explicit fonts

Default font set (skipped with a note when absent): DejaVu Sans
(typical curve Latin/symbols), Sazanami Gothic (kanji, glyf;
workspace copy), Noto Serif Tangut (ideographs, glyf), Noto Sans
Egyptian Hieroglyphs / Noto Nastaliq Urdu / Noto Sans Symbols2
(curve-heavy, many points).  Noto Sans/Serif CJK on this system
are CFF-flavoured (cubic, no glyf) and therefore not measurable
through the quadratic extraction API; that gap is a residual
FAIL in reports/round5-real-glyph-perf.md, not silently filled
by a cubic-to-quadratic conversion.
"""
import argparse
import json
import os
import platform
import signal
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import extraction as ex  # noqa: E402

DEFAULT_FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    os.path.expanduser(
        "~/workspace/projects/github-review/OpenSyobonAction/res/"
        "sazanami-gothic.ttf"),
    "/usr/share/fonts/truetype/noto/NotoSerifTangut-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoNastaliqUrdu-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansEgyptianHieroglyphs-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansSymbols2-Regular.ttf",
]

CACHE_NAMES = ("_EXTRACT_CACHE", "_CAND_CACHE", "_CURVE_CTX_CACHE",
               "_MAT_CACHE", "_SEGS_FLOAT_CACHE", "_CRIT_FLOAT_CACHE",
               "_SECTIONS_CACHE", "_ISOLATE_TEMPLATE_CACHE",
               "_RESULTANT_TEMPLATE_CACHE")

# Material-check call counters (bench-side monkeypatch; counts only,
# results unchanged).  _material_ok resolves these globals at call
# time, so wrapping them counts certified-curve vs polygonal checks.
COUNTS = {"curve_checks": 0, "poly_checks": 0}
_orig_coverage_curve = ex._coverage_curve
_orig_coverage_exact = ex._coverage_exact


def _counting_curve(*a, **k):
    COUNTS["curve_checks"] += 1
    return _orig_coverage_curve(*a, **k)


def _counting_exact(*a, **k):
    COUNTS["poly_checks"] += 1
    return _orig_coverage_exact(*a, **k)


ex._coverage_curve = _counting_curve
ex._coverage_exact = _counting_exact


class BenchTimeout(Exception):
    pass


def _alarm(signum, frame):
    raise BenchTimeout()


def clear_caches():
    for n in CACHE_NAMES:
        getattr(ex, n).clear()


def glyph_contours(font, name):
    """Expanded outline as [[(x, y, on), ...], ...] (extraction form)."""
    g = font["glyf"][name]
    coords, ends, flags = g.getCoordinates(font["glyf"])
    out, start = [], 0
    for end in ends:
        out.append([(int(coords[i][0]), int(coords[i][1]),
                     int(flags[i]) & 1)
                    for i in range(start, end + 1)])
        start = end + 1
    return out


def collect(font):
    """Per-glyph static facts for every glyph with contours."""
    cmap = {}
    for cp, name in font.getBestCmap().items():
        cmap.setdefault(name, cp)
    rows = []
    for gid, name in enumerate(font.getGlyphOrder()):
        g = font["glyf"][name]
        if g.numberOfContours == 0:
            continue
        contours = glyph_contours(font, name)
        pts = sum(len(c) for c in contours)
        off = sum(1 for c in contours for q in c if not q[2])
        rows.append({
            "gid": gid, "name": name, "cp": cmap.get(name),
            "points": pts, "contours": len(contours), "off_curve": off,
            "composite": bool(g.isComposite()),
            "_contours": contours,
        })
    return rows


BINS = [(0, 19), (20, 49), (50, 99), (100, 199), (200, 399),
        (400, 10 ** 9)]


def bin_label(pts):
    for lo, hi in BINS:
        if lo <= pts <= hi:
            return f"{lo}-{hi if hi < 10 ** 9 else '+'}"
    return "?"


def select_sample(rows, per_bin, top_k):
    """Deterministic stratified sample: evenly spaced (by points,
    then name) within each point bin, plus the top_k by points."""
    chosen = {}
    for lo, hi in BINS:
        in_bin = sorted((r for r in rows if lo <= r["points"] <= hi),
                        key=lambda r: (r["points"], r["name"]))
        if len(in_bin) <= per_bin:
            pick = in_bin
        else:
            step = len(in_bin) / per_bin
            pick = [in_bin[int(i * step)] for i in range(per_bin)]
        for r in pick:
            chosen[r["gid"]] = r
    for r in sorted(rows, key=lambda r: (-r["points"], r["name"]))[:top_k]:
        chosen[r["gid"]] = r
    return [chosen[g] for g in sorted(chosen)]


def time_glyph(row, timeout):
    """Cold-cache both-axes extraction; returns a result dict."""
    contours = row["_contours"]
    clear_caches()
    COUNTS["curve_checks"] = COUNTS["poly_checks"] = 0
    res = {k: row[k] for k in ("gid", "name", "cp", "points",
                               "contours", "off_curve", "composite")}
    res["bin"] = bin_label(row["points"])
    res["has_curve"] = row["off_curve"] > 0
    if timeout:
        signal.signal(signal.SIGALRM, _alarm)
        signal.setitimer(signal.ITIMER_REAL, timeout)
    cpu0, wall0 = time.process_time(), time.perf_counter()
    axis = "X"
    try:
        stems = ex.extract_stems(contours)
        cpu_x = time.process_time() - cpu0
        axis = "Y"
        bars = ex.extract_bars(contours)
        cpu_total = time.process_time() - cpu0
        res.update(status="ok", stems=len(stems), bars=len(bars),
                   cpu_x=cpu_x, cpu_y=cpu_total - cpu_x,
                   cpu=cpu_total, wall=time.perf_counter() - wall0)
    except BenchTimeout:
        res.update(status="timeout", timeout_axis=axis,
                   cpu_lower_bound=time.process_time() - cpu0,
                   wall_lower_bound=time.perf_counter() - wall0)
    except Exception as e:  # extraction diagnostics etc.: record, go on
        res.update(status="error", error_axis=axis,
                   error=f"{type(e).__name__}: {e}",
                   cpu=time.process_time() - cpu0,
                   wall=time.perf_counter() - wall0)
    finally:
        if timeout:
            signal.setitimer(signal.ITIMER_REAL, 0)
        clear_caches()
    res["curve_checks"] = COUNTS["curve_checks"]
    res["poly_checks"] = COUNTS["poly_checks"]
    # Candidate-edge counts (private API, breakdown only; untimed,
    # after the timed run so caches do not pollute it).
    try:
        res["cand_x"] = len(ex._candidate_edges(contours, False))
        res["cand_y"] = len(ex._candidate_edges(contours, True))
    except Exception as e:
        res["cand_error"] = f"{type(e).__name__}: {e}"
    clear_caches()
    return res


def stats(values):
    if not values:
        return None
    s = sorted(values)
    def pct(p):
        return s[min(len(s) - 1, int(p * len(s)))]
    return {"n": len(s), "min": s[0], "median": statistics.median(s),
            "mean": statistics.fmean(s), "p90": pct(0.90),
            "p99": pct(0.99), "max": s[-1], "sum": sum(s)}


def fmt_stats(st, unit="s"):
    if not st:
        return "n=0"
    return (f"n={st['n']} median={st['median']:.4f}{unit} "
            f"mean={st['mean']:.4f}{unit} p90={st['p90']:.4f}{unit} "
            f"p99={st['p99']:.4f}{unit} max={st['max']:.4f}{unit} "
            f"sum={st['sum']:.2f}{unit}")


def bench_font(path, args):
    from fontTools.ttLib import TTFont
    font = TTFont(path)
    if "glyf" not in font:
        return {"path": path, "skipped": "no glyf table (not quadratic)"}
    rows = collect(font)
    timed_rows = rows if args.full else select_sample(
        rows, args.per_bin, args.top)
    results = []
    for i, row in enumerate(timed_rows):
        r = time_glyph(row, args.per_glyph_timeout)
        results.append(r)
        if args.progress and (i % 500 == 0 or r["status"] != "ok"
                              or r.get("cpu", 0) > 1.0):
            print(f"  [{i + 1}/{len(timed_rows)}] {r['name']} "
                  f"pts={r['points']} {r['status']} "
                  f"cpu={r.get('cpu', r.get('cpu_lower_bound', 0)):.3f}s",
                  flush=True)
    ok = [r for r in results if r["status"] == "ok"]
    info = {
        "path": path,
        "font_name": font["name"].getDebugName(4),
        "font_version": font["name"].getDebugName(5),
        "upem": font["head"].unitsPerEm,
        "num_glyphs": font["maxp"].numGlyphs,
        "glyphs_with_contours": len(rows),
        "composite_with_contours": sum(r["composite"] for r in rows),
        "points_all": stats([r["points"] for r in rows]),
        "points_histogram": {
            f"{lo}-{hi if hi < 10 ** 9 else '+'}":
                sum(1 for r in rows if lo <= r["points"] <= hi)
            for lo, hi in BINS},
        "curve_glyphs_all": sum(1 for r in rows if r["off_curve"] > 0),
        "timed": len(results),
        "timed_mode": "full" if args.full else
            f"stratified per_bin={args.per_bin} top={args.top}",
        "status_counts": {s: sum(1 for r in results
                                 if r["status"] == s)
                          for s in ("ok", "timeout", "error")},
        "cpu_both_axes_ok": stats([r["cpu"] for r in ok]),
        "cpu_x_ok": stats([r["cpu_x"] for r in ok]),
        "cpu_y_ok": stats([r["cpu_y"] for r in ok]),
        "wall_both_axes_ok": stats([r["wall"] for r in ok]),
        "cpu_by_bin": {b: stats([r["cpu"] for r in ok
                                 if r["bin"] == b])
                       for b in (f"{lo}-{hi if hi < 10 ** 9 else '+'}"
                                 for lo, hi in BINS)},
        "cpu_curve_glyphs": stats([r["cpu"] for r in ok
                                   if r["has_curve"]]),
        "cpu_polygonal_glyphs": stats([r["cpu"] for r in ok
                                       if not r["has_curve"]]),
        "cpu_simple_only": stats([r["cpu"] for r in ok
                                  if not r["composite"]]),
        "cpu_composite_expanded": stats([r["cpu"] for r in ok
                                         if r["composite"]]),
        # Population estimate from the stratified sample:
        # sum over point bins of (glyphs in bin) * (sample mean cpu
        # in bin).  Bins with timed-out glyphs contribute their
        # ok-only mean, so this is a lower bound, not a total.
        "weighted_cpu_estimate_all_glyphs_lower_bound": sum(
            info_hist * (stats([r["cpu"] for r in ok
                                if r["bin"] == b]) or {"mean": 0})["mean"]
            for b, info_hist in (
                (f"{lo}-{hi if hi < 10 ** 9 else '+'}",
                 sum(1 for r in rows if lo <= r["points"] <= hi))
                for lo, hi in BINS)),
        "worst_ok": sorted(ok, key=lambda r: -r["cpu"])[:15],
        "timeouts": [r for r in results if r["status"] == "timeout"],
        "errors": [r for r in results if r["status"] == "error"][:50],
        "results": results,
    }
    return info


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("fonts", nargs="*", default=None)
    ap.add_argument("--full", action="store_true",
                    help="time every glyph with contours")
    ap.add_argument("--per-bin", type=int, default=40)
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--per-glyph-timeout", type=float, default=0,
                    help="bench-side guard in wall seconds per glyph "
                         "(0 = none); censored, not a diagnostic")
    ap.add_argument("--json", default=None)
    ap.add_argument("--progress", action="store_true")
    args = ap.parse_args()

    paths = args.fonts or DEFAULT_FONTS
    import fontTools
    report = {
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "fonttools": fontTools.version,
            "cpu_count": os.cpu_count(),
            "date": time.strftime("%Y-%m-%d %H:%M:%S %z"),
            "per_glyph_timeout_wall_s": args.per_glyph_timeout,
            "mode": "full" if args.full else "stratified sample",
        },
        "fonts": [],
    }
    for path in paths:
        if not os.path.exists(path):
            print(f"SKIP (absent): {path}")
            report["fonts"].append({"path": path, "skipped": "absent"})
            continue
        print(f"== {path}", flush=True)
        info = bench_font(path, args)
        report["fonts"].append(info)
        if "skipped" in info:
            print(f"  skipped: {info['skipped']}")
            continue
        print(f"  {info['font_name']} upem={info['upem']} "
              f"glyphs={info['num_glyphs']} "
              f"with_contours={info['glyphs_with_contours']} "
              f"composite={info['composite_with_contours']} "
              f"curve_glyphs={info['curve_glyphs_all']}")
        print(f"  points: {fmt_stats(info['points_all'], '')}")
        print(f"  points histogram: {info['points_histogram']}")
        print(f"  timed={info['timed']} ({info['timed_mode']}) "
              f"status={info['status_counts']}")
        print(f"  cpu both axes (ok): {fmt_stats(info['cpu_both_axes_ok'])}")
        print(f"  cpu X: {fmt_stats(info['cpu_x_ok'])}")
        print(f"  cpu Y: {fmt_stats(info['cpu_y_ok'])}")
        print(f"  cpu curve glyphs: {fmt_stats(info['cpu_curve_glyphs'])}")
        print(f"  cpu polygonal:    {fmt_stats(info['cpu_polygonal_glyphs'])}")
        print(f"  cpu simple only:  {fmt_stats(info['cpu_simple_only'])}")
        print(f"  weighted all-glyph cpu estimate (lower bound, "
              f"sample-based): "
              f"{info['weighted_cpu_estimate_all_glyphs_lower_bound']:.1f}s")
        for b, st in info["cpu_by_bin"].items():
            if st:
                print(f"    bin {b}: {fmt_stats(st)}")
        for r in info["worst_ok"][:5]:
            cp = f"U+{r['cp']:04X}" if r["cp"] is not None else "U+----"
            print(f"    worst {r['name']} {cp} pts={r['points']} "
                  f"contours={r['contours']} off={r['off_curve']} "
                  f"comp={r['composite']} cand=({r.get('cand_x')},"
                  f"{r.get('cand_y')}) checks=curve{r['curve_checks']}"
                  f"/poly{r['poly_checks']} stems={r['stems']} "
                  f"bars={r['bars']} cpu={r['cpu']:.3f}s "
                  f"(X {r['cpu_x']:.3f} / Y {r['cpu_y']:.3f})")
        for r in info["timeouts"]:
            print(f"    TIMEOUT(censored) {r['name']} pts={r['points']} "
                  f"off={r['off_curve']} axis={r['timeout_axis']} "
                  f"> {args.per_glyph_timeout}s wall")
        for r in info["errors"][:5]:
            print(f"    ERROR {r['name']} pts={r['points']} {r['error']}")
    if args.json:
        with open(args.json, "w") as fh:
            json.dump(report, fh, indent=1, ensure_ascii=False)
        print(f"wrote {args.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
