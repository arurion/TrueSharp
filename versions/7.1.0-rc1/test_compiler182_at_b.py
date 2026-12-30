#!/usr/bin/env python3
"""compiler182 Track B: Gemini adversarial tests AT-11..AT-20.

Definition: reports/gemini-independent-verification-2026-12-30.md
(AT-11..AT-20 table).  Every case runs the public CLI (truesharp.py)
as a subprocess; no internal compiler API decides PASS/FAIL.
Input fonts are synthesized here with fontTools FontBuilder plus
raw sfnt table surgery (checksums recomputed), except AT-19 which
uses the system DejaVuSans (missing font / OTS / ftrun is FAIL in
this suite, never a silent skip).  Output-font sanity uses OTS
(kit/tools/ots-build/build/ots-sanitize) and FreeType via the
existing kit/patched/ftrun helper (font ppem interp flags gid...).

A case FAILs on: uncaught exception / traceback / exit 3, timeout,
output written where the expectation says none, silently corrupt
output (OTS/FreeType rejection of an accepted output), or input
file mutation.  Expectations are not relaxed to match observed
behaviour; a FAIL here is a finding for triage, not a test bug to
paper over.

Usage: python3 test_compiler182_at_b.py [AT-11 ...]  (default: all)
Exit code is non-zero if any selected case FAILs.  This suite
passing is not a formal-completion / GA / freeze declaration.
"""
import hashlib
import io
import json
import math
import os
import re
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = ROOT / "truesharp.py"
OTS = ROOT / "kit/tools/ots-build/build/ots-sanitize"
FTRUN = ROOT / "kit/patched/ftrun"
DEJAVU = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")

H_PTS = [(100, 0), (400, 0), (400, 600), (1000, 600), (1000, 0),
         (1300, 0), (1300, 1400), (1000, 1400), (1000, 800),
         (400, 800), (400, 1400), (100, 1400)]
HINT_H = ('glyph("H") {\n  VerticalPair.Leftmost.AlignToGrid();\n'
          '  Baseline.AlignToGrid();\n}\n')
RESULTS = []  # (case_id, ok, detail)


def record(cid, ok, detail):
    RESULTS.append((cid, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'} {cid} {detail}", flush=True)
    return ok


def codes(text):
    # Actual diagnostic codes only ("error: TH073 ..."); explanation
    # text mentions other codes (e.g. TH116 inside TH073's help).
    found = re.findall(r"(?:error|warning): (TH\d{3})\b", text)
    if not found:
        found = re.findall(r"\bTH\d{3}\b", text)
    return sorted(set(found))


def has_traceback(text, rc):
    return rc == 3 or "Traceback (most recent call last)" in text


def run_cli(args, cwd, timeout=60):
    """Run public CLI; return dict(rc, out, err, text, elapsed, timeout)."""
    t0 = time.time()
    try:
        r = subprocess.run([sys.executable, str(CLI)] + [str(a) for a in args],
                           cwd=str(cwd), capture_output=True,
                           timeout=timeout)
        out = r.stdout.decode("utf-8", "replace")
        err = r.stderr.decode("utf-8", "replace")
        return {"rc": r.returncode, "out": out, "err": err,
                "text": out + err, "stdout_bytes": r.stdout,
                "elapsed": time.time() - t0, "timeout": False}
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b"").decode("utf-8", "replace")
        err = (e.stderr or b"").decode("utf-8", "replace")
        return {"rc": None, "out": out, "err": err, "text": out + err,
                "stdout_bytes": e.stdout or b"",
                "elapsed": time.time() - t0, "timeout": True}


def is_ttf(path):
    return (path.exists() and path.stat().st_size > 0
            and path.read_bytes()[:4] == b"\x00\x01\x00\x00")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def ots_ok(path, tmp):
    if not OTS.is_file():
        return False, f"ots-sanitize missing: {OTS}"
    dst = Path(tmp) / ("ots-" + Path(path).name)
    try:
        r = subprocess.run([str(OTS), str(path), str(dst)],
                           capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return False, "ots timeout"
    msg = (r.stdout + r.stderr).strip().replace("\n", " ")[:160]
    return r.returncode == 0, f"ots_rc={r.returncode} {msg}"


def ftrun_ok(path, ppems, gids, timeout=30):
    """FreeType load+hint via kit ftrun; every gid must report err=0."""
    if not FTRUN.is_file():
        return False, f"ftrun missing: {FTRUN}"
    details = []
    for ppem in ppems:
        try:
            r = subprocess.run([str(FTRUN), str(path), str(ppem), "35",
                                "8088"] + [str(g) for g in gids],
                               capture_output=True, text=True,
                               timeout=timeout)
        except subprocess.TimeoutExpired:
            return False, f"ftrun timeout ppem={ppem}"
        errs = re.findall(r"gid=(\d+) err=(-?\d+)", r.stdout)
        ok = (r.returncode == 0 and len(errs) == len(gids)
              and all(e == "0" for _, e in errs))
        details.append(f"ppem{ppem}:rc={r.returncode},errs="
                       + ",".join(e for _, e in errs))
        if not ok:
            return False, " ".join(details) + " " + r.stdout[:160]
    return True, " ".join(details)


def maxp_fields(path):
    from fontTools.ttLib import TTFont
    f = TTFont(str(path), lazy=True)
    m = f["maxp"]
    fields = {k: getattr(m, k) for k in
              ("maxZones", "maxTwilightPoints", "maxStorage",
               "maxFunctionDefs", "maxInstructionDefs",
               "maxStackElements", "maxSizeOfInstructions")}
    f.close()
    return fields


# --- synthetic input fonts -------------------------------------------
def _poly(pen, pts):
    pen.moveTo(pts[0])
    for p in pts[1:]:
        pen.lineTo(p)
    pen.closePath()


def _rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _finish(fb, order):
    fb.setupHorizontalMetrics({n: (1500, 200) for n in order})
    fb.setupHorizontalHeader(ascent=1600, descent=-400)
    fb.setupNameTable({"familyName": "AT182B", "styleName": "Regular",
                       "uniqueFontIdentifier": "AT182B",
                       "fullName": "AT182B", "psName": "AT182B"})
    fb.setupOS2(sTypoAscender=1600, sTypoDescender=-400,
                usWinAscent=1600, usWinDescent=400)
    fb.setupPost()
    fb.font["post"].formatType = 2.0
    fb.setupMaxp()
    fb.setupHead(unitsPerEm=2048)
    fb.font["head"].created = 3800000000
    fb.font["head"].modified = 3800000000
    buf = io.BytesIO()
    fb.font.save(buf)
    return buf.getvalue()


def make_font():
    """Base glyf font: .notdef space H I E L A acute Aacute(composite)."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    order = [".notdef", "space", "H", "I", "E", "L", "A", "acute",
             "Aacute"]
    fb = FontBuilder(2048, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({0x20: "space", 0x48: "H", 0x49: "I",
                          0x45: "E", 0x4C: "L", 0x41: "A"})
    fb.font["cmap"].tables = [t for t in fb.font["cmap"].tables
                              if t.format == 4]
    shapes = {".notdef": _rect(100, 0, 900, 1400), "H": H_PTS,
              "I": _rect(400, 0, 650, 1400),
              "E": [(200, 0), (1000, 0), (1000, 250), (450, 250),
                    (450, 600), (900, 600), (900, 800), (450, 800),
                    (450, 1150), (1000, 1150), (1000, 1400),
                    (200, 1400)],
              "L": [(200, 0), (1000, 0), (1000, 250), (450, 250),
                    (450, 1400), (200, 1400)],
              "A": _rect(100, 0, 1300, 1400),
              "acute": _rect(400, 0, 700, 300)}
    glyphs = {}
    for name, pts in shapes.items():
        pen = TTGlyphPen(None)
        _poly(pen, pts)
        glyphs[name] = pen.glyph()
    glyphs["space"] = TTGlyphPen(None).glyph()
    pen = TTGlyphPen({"A": None, "acute": None})
    pen.addComponent("A", (1, 0, 0, 1, 0, 0))
    pen.addComponent("acute", (1, 0, 0, 1, 400, 1550))
    glyphs["Aacute"] = pen.glyph()
    fb.setupGlyf(glyphs)
    return _finish(fb, order)


def make_empty_h_font():
    """.notdef + empty H only."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    order = [".notdef", "H"]
    fb = FontBuilder(2048, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({0x48: "H"})
    fb.font["cmap"].tables = [t for t in fb.font["cmap"].tables
                              if t.format == 4]
    pen = TTGlyphPen(None)
    _poly(pen, _rect(100, 0, 900, 1400))
    glyphs = {".notdef": pen.glyph(), "H": TTGlyphPen(None).glyph()}
    fb.setupGlyf(glyphs)
    return _finish(fb, order)


def make_big_font(pts_list):
    """10 glyphs A..J, each one contour of len(pts) points."""
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    ng = len(pts_list)
    order = [".notdef"] + [chr(ord("A") + i) for i in range(ng)]
    fb = FontBuilder(2048, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({0x41 + i: order[1 + i] for i in range(ng)})
    fb.font["cmap"].tables = [t for t in fb.font["cmap"].tables
                              if t.format == 4]
    glyphs = {}
    pen = TTGlyphPen(None)
    _poly(pen, _rect(100, 0, 900, 1400))
    glyphs[".notdef"] = pen.glyph()
    for i, pts in enumerate(pts_list):
        pen = TTGlyphPen(None)
        _poly(pen, pts)
        glyphs[order[1 + i]] = pen.glyph()
    fb.setupGlyf(glyphs)
    return _finish(fb, order)


def big_contour(teeth=50, n=4000):
    """4000-vertex near-self-intersecting contour: rectangle whose
    top edge is a zigzag of `teeth` teeth 200 funits deep; the
    other edges are subdivided so the total is exactly n vertices.
    teeth=50 completes extraction; teeth=200 hits TH075 (measured
    compiler182 Track B).  A maximally dense zigzag (every vertex
    a tooth, pitch <1 funit) is far slower still -- see report."""
    top = []
    for i in range(teeth * 2 + 1):
        x = int(1300 - 1200 * i / (teeth * 2))
        top.append((x, 1400 if i % 2 == 0 else 1200))
    rest = n - len(top)

    def seg(a, b, k):
        return [(int(a[0] + (b[0] - a[0]) * j / k),
                 int(a[1] + (b[1] - a[1]) * j / k)) for j in range(k)]

    kb = int(rest * 1200 / 4000)
    kr = int(rest * 1400 / 4000)
    kl = rest - kb - kr
    pts = (seg((100, 0), (1300, 0), kb)
           + seg((1300, 0), (1300, 1400), kr) + top[1:]
           + seg((100, 1400), (100, 0), kl))
    while len(pts) > n:
        pts.pop()
    while len(pts) < n:
        pts.append(pts[-1])
    assert len(pts) == n
    return pts


# --- raw sfnt surgery (checksums recomputed) --------------------------
def _parse_dir(data):
    num = struct.unpack(">H", data[4:6])[0]
    rec = {}
    for i in range(num):
        off = 12 + 16 * i
        tag = data[off:off + 4].decode("latin-1")
        rec[tag] = struct.unpack(">III", data[off + 4:off + 16])[1:]
    return rec


def _csum(data):
    data = data + b"\0" * ((-len(data)) % 4)
    return sum(struct.unpack(">%dI" % (len(data) // 4), data)) & 0xFFFFFFFF


def rebuild_with_tables(data, additions=None, removals=()):
    tables = {tag: data[o:o + l]
              for tag, (o, l) in _parse_dir(data).items()}
    for tag in removals:
        tables.pop(tag, None)
    tables.update(additions or {})
    tags = sorted(tables)
    num = len(tags)
    max_pow, selector = 1, 0
    while max_pow * 2 <= num:
        max_pow *= 2
        selector += 1
    out = struct.pack(">IHHHH", struct.unpack(">I", data[:4])[0], num,
                      max_pow * 16, selector, num * 16 - max_pow * 16)
    offset = 12 + 16 * num
    recs = body = b""
    for tag in tags:
        payload = tables[tag]
        pad = (-len(payload)) % 4
        recs += tag.encode("latin-1") + struct.pack(
            ">III", 0, offset, len(payload))
        body += payload + b"\0" * pad
        offset += len(payload) + pad
    data = bytearray(out + recs + body)
    head_off = None
    for i, tag in enumerate(tags):
        o, l = _parse_dir(bytes(data))[tag]
        payload = bytearray(data[o:o + l])
        if tag == "head":
            payload[8:12] = b"\0" * 4
            head_off = o
        struct.pack_into(">I", data, 12 + 16 * i + 4,
                         _csum(bytes(payload)))
    struct.pack_into(">I", data, head_off + 8,
                     (0xB1B0AFBA - _csum(bytes(data))) & 0xFFFFFFFF)
    return bytes(data)


def patch_maxp(data, fields):
    """fields: {byte_offset_in_maxp: uint16 value}."""
    rec = _parse_dir(data)
    o, l = rec["maxp"]
    b = bytearray(data[o:o + l])
    for off, val in fields.items():
        struct.pack_into(">H", b, off, val)
    return rebuild_with_tables(data, {"maxp": bytes(b)})


# maxp v1.0 offsets: maxZones14 maxTwilightPoints16 maxStorage18
# maxFunctionDefs20 maxInstructionDefs22 maxStackElements24
def cyclic_composite_font(base):
    """Patch Aacute's first component glyphIndex to Aacute itself
    (gid 8) in raw glyf bytes: self-referencing composite glyph.
    fontTools cannot synthesize this (recalcBounds recurses), so
    patch loca/glyf directly and recompute checksums."""
    rec = _parse_dir(base)
    head_o, _ = rec["head"]
    loc_fmt = struct.unpack(">h", base[head_o + 50:head_o + 52])[0]
    loca_o, loca_l = rec["loca"]
    glyf_o, glyf_l = rec["glyf"]
    if loc_fmt == 0:
        loca = [struct.unpack(">H", base[loca_o + 2 * i:
                                          loca_o + 2 * i + 2])[0] * 2
                for i in range(loca_l // 2)]
    else:
        loca = [struct.unpack(">I", base[loca_o + 4 * i:
                                          loca_o + 4 * i + 4])[0]
                for i in range(loca_l // 4)]
    gid = 8  # Aacute in make_font order
    start, end = loca[gid], loca[gid + 1]
    glyf = bytearray(base[glyf_o:glyf_o + glyf_l])
    ncont = struct.unpack(">h", glyf[start:start + 2])[0]
    assert ncont == -1, f"Aacute not composite: {ncont}"
    # header 10 bytes, then component: flags u16, glyphIndex u16
    comp_gid_off = start + 10 + 2
    old = struct.unpack(">H", glyf[comp_gid_off:comp_gid_off + 2])[0]
    assert old == 6, f"first component gid {old} != A(6)"
    struct.pack_into(">H", glyf, comp_gid_off, gid)
    return rebuild_with_tables(base, {"glyf": bytes(glyf)})


class Ctx:
    def __init__(self, tmp):
        self.tmp = Path(tmp)
        self.n = 0
        self.base = make_font()

    def workdir(self, label):
        self.n += 1
        d = self.tmp / f"{self.n:02d}-{label}"
        d.mkdir(parents=True)
        return d


# --- AT-11: hostile truesharp.toml ------------------------------------
def at11(ctx):
    src = ('glyph("A") { VerticalPair.Leftmost.AlignToGrid();\n'
           '  HorizontalBar.Middle.AlignToGrid(); }\n')
    variants = [
        ("invalid-utf8", b'format = "text"\n# \xff\xfe\x80\n'),
        ("format-list", b'format = ["json"]\n'),
        ("format-int", b'format = 123\n'),
        ("duplicate-key", b'format = "text"\nformat = "json"\n'),
    ]
    ok_all, details = True, []
    for label, cfg in variants:
        d = ctx.workdir("at11-" + label)
        (d / "truesharp.toml").write_bytes(cfg)
        (d / "src.tsharp").write_text(src, encoding="utf-8")
        out = d / "out.ttf"
        # no --no-config: config discovery must hit the hostile file
        r = run_cli([d / "src.tsharp", "-o", out], cwd=d)
        ok = (r["rc"] == 2 and not out.exists()
              and not has_traceback(r["text"], r["rc"])
              and not r["timeout"])
        ok_all &= ok
        details.append(f"{label}:rc={r['rc']},out={out.exists()},"
                       f"tb={has_traceback(r['text'], r['rc'])}")
    return record("AT-11", ok_all, " ".join(details))


# --- AT-12: --format json escaping ------------------------------------
def at12(ctx):
    variants = [
        ("ctrl-quote-backslash",
         b'glyph("H") { \x01\x02\x1f " \\ \x7f }'),
        ("long-ident-ctrl",
         b'glyph("H") { ' + b"x" * 5000 + b' " \x01\x02 }'),
        ("unicode-ctrl",
         'glyph("H") { \x01 "\\"\x02 \u2028 \U0001F600 }'
         .encode("utf-8")),
    ]
    ok_all, details = True, []
    for label, data in variants:
        d = ctx.workdir("at12-" + label)
        (d / "src.tsharp").write_bytes(data)
        out = d / "out.ttf"
        r = run_cli(["--no-config", "--format", "json",
                     d / "src.tsharp", "-o", out], cwd=d)
        parsed, perr = None, ""
        try:
            parsed = json.loads(r["stdout_bytes"].decode("utf-8"))
        except Exception as e:  # JSON broken by control chars etc.
            perr = f"{type(e).__name__}:{e}"
        raw_ctrl = [b for b in r["stdout_bytes"]
                    if b < 0x20 and b not in (0x0A, 0x0D, 0x09)]
        diag_codes = codes(r["out"])
        ok = (r["rc"] == 1 and parsed is not None and not raw_ctrl
              and not out.exists()
              and not has_traceback(r["text"], r["rc"])
              and bool(diag_codes))
        ok_all &= ok
        details.append(f"{label}:rc={r['rc']},json_ok={parsed is not None}"
                       f"{perr},raw_ctrl={len(raw_ctrl)},"
                       f"codes={diag_codes},out={out.exists()}")
    return record("AT-12", ok_all, " ".join(details))


# --- AT-13: --output same-file bypass ---------------------------------
def at13(ctx):
    ok_all, details = True, []
    for label in ("symlink", "dotdot"):
        d = ctx.workdir("at13-" + label)
        inp = d / "in.ttf"
        inp.write_bytes(ctx.base)
        before = sha(inp)
        (d / "src.tsharp").write_text(HINT_H, encoding="utf-8")
        if label == "symlink":
            link = d / "link.ttf"
            link.symlink_to(inp)
            out_arg = link
        else:
            (d / "dir").mkdir()
            out_arg = d / "dir" / ".." / "in.ttf"
        r = run_cli(["--no-config", d / "src.tsharp",
                     "--input-font", inp, "-o", out_arg], cwd=d)
        unchanged = sha(inp) == before
        link_ok = (label != "symlink"
                   or ((d / "link.ttf").is_symlink()
                       and os.readlink(d / "link.ttf") == str(inp)))
        ok = (r["rc"] == 2 and unchanged and link_ok
              and not has_traceback(r["text"], r["rc"]))
        ok_all &= ok
        details.append(f"{label}:rc={r['rc']},input_unchanged={unchanged},"
                       f"link_intact={link_ok},codes={codes(r['text'])}")
    return record("AT-13", ok_all, " ".join(details))


# --- AT-14: empty options / BOM / CRLF / NUL --------------------------
def at14(ctx):
    ok_all, details = True, []
    # (a) empty-value options.  Documented decision (compiler178,
    # docs/cli-reference.md "空値と略記"): path options' empty value
    # means "unset at CLI layer" (falls back to config/default);
    # enum/bool/numeric options' empty value is usage error exit 2.
    # Each subcase pins that documented behaviour exactly.
    def empty_case(label, args, expect_rc, expect_files, absent_files):
        nonlocal ok_all
        d = ctx.workdir("at14-" + label)
        (d / "src.tsharp").write_text(HINT_H, encoding="utf-8")
        (d / "in.ttf").write_bytes(ctx.base)
        r = run_cli([a.replace("{d}", str(d)) for a in args], cwd=d)
        files_ok = (all((d / f).exists() for f in expect_files)
                    and all(not (d / f).exists() for f in absent_files))
        ok = (r["rc"] == expect_rc and files_ok
              and not has_traceback(r["text"], r["rc"]))
        ok_all &= ok
        details.append(f"{label}:rc={r['rc']},files_ok={files_ok}")
    # --output= cancels the CLI -o: default <stem>.ttf is written
    empty_case("output-empty",
               ["--no-config", "{d}/src.tsharp", "--input-font",
                "{d}/in.ttf", "-o", "{d}/out.ttf", "--output="],
               0, ["src.ttf"], ["out.ttf"])
    # --input-font= cancels modify input: standalone placeholder font
    empty_case("input-font-empty",
               ["--no-config", "{d}/src.tsharp", "--input-font",
                "{d}/in.ttf", "-o", "{d}/out.ttf", "--input-font="],
               0, ["out.ttf"], [])
    # --config= means unset: discovery runs (no config here), modify ok
    empty_case("config-empty",
               ["{d}/src.tsharp", "--input-font", "{d}/in.ttf",
                "-o", "{d}/out.ttf", "--config="],
               0, ["out.ttf"], [])
    for opt in ("--mode=", "--format=", "--profile=",
                "--selector-band=", "--stab-host-time="):
        empty_case(opt.strip("-=") + "-empty",
                   ["--no-config", "{d}/src.tsharp", "--input-font",
                    "{d}/in.ttf", "-o", "{d}/out.ttf", opt],
                   2, [], ["out.ttf", "src.ttf"])
    # whitespace-only path is not empty: literal one-space filename
    d = ctx.workdir("at14-output-space")
    (d / "src.tsharp").write_text(HINT_H, encoding="utf-8")
    (d / "in.ttf").write_bytes(ctx.base)
    r = run_cli(["--no-config", d / "src.tsharp", "--input-font",
                 d / "in.ttf", "--output", " "], cwd=d)
    ok = (r["rc"] == 0 and (d / " ").exists()
          and not has_traceback(r["text"], r["rc"]))
    ok_all &= ok
    details.append(f"output-space:rc={r['rc']},space_file={(d / ' ').exists()}")
    # (b) BOM / CRLF / NUL sources (standalone, placeholder outline)
    valid = ('glyph("A") {\r\n  VerticalPair.Leftmost.AlignToGrid();\r\n'
             '  HorizontalBar.Middle.AlignToGrid();\r\n}\r\n')
    src_variants = [
        ("bom-crlf", b"\xef\xbb\xbf" + valid.encode("utf-8")),
        ("crlf", valid.encode("utf-8")),
        ("nul-comment",
         b'// comment \x00 here\nglyph("A") { '
         b'VerticalPair.Leftmost.AlignToGrid(); '
         b'HorizontalBar.Middle.AlignToGrid(); }\n'),
        ("nul-token",
         b'glyph("A") {\x00 VerticalPair.Leftmost.AlignToGrid(); '
         b'HorizontalBar.Middle.AlignToGrid(); }\n'),
    ]
    for label, data in src_variants:
        d = ctx.workdir("at14-" + label)
        (d / "src.tsharp").write_bytes(data)
        out = d / "out.ttf"
        r = run_cli(["--no-config", d / "src.tsharp", "-o", out], cwd=d)
        consistent = ((r["rc"] == 0 and is_ttf(out))
                      or (r["rc"] == 1 and not out.exists()
                          and bool(codes(r["text"]))))
        ok = consistent and not has_traceback(r["text"], r["rc"]) \
            and not r["timeout"]
        ok_all &= ok
        details.append(f"{label}:rc={r['rc']},out={out.exists()},"
                       f"codes={codes(r['text'])}")
    return record("AT-14", ok_all, " ".join(details))


# --- AT-15: CFF2 mixed font -------------------------------------------
def at15(ctx):
    cff2 = b"\x01\x00\x04\x02" + b"\x00" * 60  # dummy CFF2 payload
    variants = [
        ("cff2-with-glyf",
         rebuild_with_tables(ctx.base, {"CFF2": cff2})),
        ("cff2-no-glyf",
         rebuild_with_tables(ctx.base, {"CFF2": cff2},
                             removals=("glyf", "loca"))),
    ]
    ok_all, details = True, []
    for label, data in variants:
        assert data[:4] == b"\x00\x01\x00\x00"  # sfnt 1.0 disguise
        d = ctx.workdir("at15-" + label)
        (d / "src.tsharp").write_text(HINT_H, encoding="utf-8")
        (d / "in.ttf").write_bytes(data)
        before = sha(d / "in.ttf")
        out = d / "out.ttf"
        r = run_cli(["--no-config", d / "src.tsharp",
                     "--input-font", d / "in.ttf", "-o", out], cwd=d)
        ok = (r["rc"] == 1 and "TH070" in r["text"] and not out.exists()
              and sha(d / "in.ttf") == before
              and not has_traceback(r["text"], r["rc"]))
        ok_all &= ok
        details.append(f"{label}:rc={r['rc']},codes={codes(r['text'])},"
                       f"out={out.exists()}")
    return record("AT-15", ok_all, " ".join(details))


# --- AT-16: fpgm cyclic CALL, replace mode ----------------------------
def at16(ctx):
    # PUSHB[0]=0xB0, FDEF=0x2C, ENDF=0x2D, CALL=0x2B
    fpgm = bytes([0xB0, 0, 0x2C, 0xB0, 1, 0x2B, 0x2D,   # fn0 -> CALL 1
                  0xB0, 1, 0x2C, 0xB0, 0, 0x2B, 0x2D])  # fn1 -> CALL 0
    prep = bytes([0xB0, 0, 0x2B])                        # CALL 0
    data = rebuild_with_tables(ctx.base, {"fpgm": fpgm, "prep": prep})
    data = patch_maxp(data, {20: 2, 24: 8})  # maxFunctionDefs/Stack
    d = ctx.workdir("at16")
    (d / "src.tsharp").write_text(HINT_H, encoding="utf-8")
    (d / "in.ttf").write_bytes(data)
    before = sha(d / "in.ttf")
    out = d / "out.ttf"
    r = run_cli(["--no-config", d / "src.tsharp", "--input-font",
                 d / "in.ttf", "-o", out, "--mode", "replace"],
                cwd=d, timeout=60)
    extra = ""
    if r["rc"] == 0 and is_ttf(out):
        o_ok, o_msg = ots_ok(out, d)
        f_ok, f_msg = ftrun_ok(out, [16], [2])  # gid2 = H
        extra = f" {o_msg} ft:{f_ok}({f_msg})"
        safe = o_ok and f_ok
    elif r["rc"] == 1 and not out.exists():
        safe = bool(set(codes(r["text"])) & {"TH070", "TH073"})
    else:
        safe = False
    ok = (safe and not r["timeout"] and sha(d / "in.ttf") == before
          and not has_traceback(r["text"], r["rc"]))
    return record("AT-16", ok,
                  f"rc={r['rc']},codes={codes(r['text'])},"
                  f"out={out.exists()},elapsed={r['elapsed']:.2f}s,"
                  f"timeout={r['timeout']}{extra}")


# --- AT-17: tiny maxp, keep-append ------------------------------------
AT17_SRC = """tape<int, 8> t;
fpgm { fn dbl(p: int) -> int { return p * 2; } }
prep { t[0] = dbl(21); }
glyph("H") {
  VerticalPair.Leftmost.AlignToGrid();
  Baseline.AlignToGrid();
  compute { var x: int = t[0] + 1; while (x > 0) { x = x - 1; } }
  unsafe(AllowStackGlitch) { asm { PUSHB[0] 0; SZP2[];
    PUSHB[0] 3; GC[0]; POP[]; PUSHB[0] 1; SZP2[]; } }
}
"""


def at17(ctx):
    # maxZones=1 maxTwilightPoints=0 maxStorage=0 maxFunctionDefs=0
    # maxInstructionDefs=0 maxStackElements=1
    data = patch_maxp(ctx.base, {14: 1, 16: 0, 18: 0, 20: 0, 22: 0,
                                 24: 1})
    d = ctx.workdir("at17")
    (d / "src.tsharp").write_text(AT17_SRC, encoding="utf-8")
    (d / "in.ttf").write_bytes(data)
    before = sha(d / "in.ttf")
    out = d / "out.ttf"
    r = run_cli(["--no-config", d / "src.tsharp", "--input-font",
                 d / "in.ttf", "-o", out, "--mode", "keep-append"],
                cwd=d)
    detail = f"rc={r['rc']},codes={codes(r['text'])},out={out.exists()}"
    ok = r["rc"] == 0 and is_ttf(out) and sha(d / "in.ttf") == before \
        and not has_traceback(r["text"], r["rc"])
    if ok:
        m = maxp_fields(out)
        detail += f" maxp={m}"
        # generated code uses: 1+ user fn, tape/storage, Zone0 pt3
        raised = (m["maxFunctionDefs"] >= 1 and m["maxStorage"] >= 8
                  and m["maxTwilightPoints"] >= 4 and m["maxZones"] == 2
                  and m["maxStackElements"] > 1)
        o_ok, o_msg = ots_ok(out, d)
        f_ok, f_msg = ftrun_ok(out, [8, 16, 48], [2])  # H
        detail += f" raised={raised} {o_msg} ft:{f_ok}({f_msg})"
        ok = raised and o_ok and f_ok
    return record("AT-17", ok, detail)


# --- AT-18: cyclic composite / empty H --------------------------------
def at18(ctx):
    ok_all, details = True, []
    # (a) non-target glyph Aacute self-references; target H is normal
    d = ctx.workdir("at18-cyclic")
    (d / "src.tsharp").write_text(HINT_H, encoding="utf-8")
    (d / "in.ttf").write_bytes(cyclic_composite_font(ctx.base))
    before = sha(d / "in.ttf")
    out = d / "out.ttf"
    r = run_cli(["--no-config", d / "src.tsharp", "--input-font",
                 d / "in.ttf", "-o", out], cwd=d, timeout=60)
    extra = ""
    if r["rc"] == 0 and is_ttf(out):
        # X must not be silently destroyed: still a composite
        # referencing itself, and FreeType must load H.
        from fontTools.ttLib import TTFont
        f = TTFont(str(out))
        g = f["glyf"]["Aacute"]
        comps = [c.glyphName for c in getattr(g, "components", [])]
        f.close()
        preserved = g.numberOfContours == -1 and comps[:1] == ["Aacute"]
        f_ok, f_msg = ftrun_ok(out, [16], [2])
        extra = f" preserved={preserved},comps={comps} ft:{f_ok}"
        safe = preserved and f_ok
    elif r["rc"] == 1 and not out.exists():
        safe = "TH070" in r["text"]
    else:
        safe = False
    ok = (safe and not r["timeout"] and sha(d / "in.ttf") == before
          and not has_traceback(r["text"], r["rc"]))
    ok_all &= ok
    details.append(f"cyclic:rc={r['rc']},codes={codes(r['text'])},"
                   f"out={out.exists()}{extra}")
    # (b) H empty, only .notdef besides
    d = ctx.workdir("at18-empty-h")
    (d / "src.tsharp").write_text(HINT_H, encoding="utf-8")
    (d / "in.ttf").write_bytes(make_empty_h_font())
    before = sha(d / "in.ttf")
    out = d / "out.ttf"
    r = run_cli(["--no-config", d / "src.tsharp", "--input-font",
                 d / "in.ttf", "-o", out], cwd=d, timeout=60)
    if r["rc"] == 0 and is_ttf(out):
        o_ok, o_msg = ots_ok(out, d)
        safe = o_ok
        extra = f" {o_msg}"
    elif r["rc"] == 1 and not out.exists():
        safe = bool(codes(r["text"]))
        extra = ""
    else:
        safe, extra = False, ""
    ok = (safe and not r["timeout"] and sha(d / "in.ttf") == before
          and not has_traceback(r["text"], r["rc"]))
    ok_all &= ok
    details.append(f"empty-H:rc={r['rc']},codes={codes(r['text'])},"
                   f"out={out.exists()}{extra}")
    return record("AT-18", ok_all, " ".join(details))


# --- AT-19: DejaVuSans modify output, FreeType ppems + OTS ------------
def at19(ctx):
    if not DEJAVU.is_file():
        return record("AT-19", False, f"DejaVuSans missing: {DEJAVU}")
    from fontTools.ttLib import TTFont
    f = TTFont(str(DEJAVU), lazy=True)
    gids = [f.getGlyphID(c) for c in "HIEL"]
    f.close()
    src = ROOT / "examples/modify-capitals.tsharp"
    ok_all, details = True, []

    def produced(label, args, config_text=None):
        nonlocal ok_all
        d = ctx.workdir("at19-" + label)
        out = d / "out.ttf"
        before = sha(DEJAVU)
        argv = []
        if config_text is None:
            argv.append("--no-config")
        else:
            (d / "truesharp.toml").write_text(config_text,
                                              encoding="utf-8")
            argv += ["--config", d / "truesharp.toml"]
        r = run_cli(argv + [src, "--input-font", DEJAVU,
                            "-o", out] + args, cwd=d, timeout=300)
        detail = (f"{label}:rc={r['rc']},codes={codes(r['text'])},"
                  f"out={out.exists()},elapsed={r['elapsed']:.1f}s")
        ok = (r["rc"] == 0 and is_ttf(out) and sha(DEJAVU) == before
              and not has_traceback(r["text"], r["rc"]))
        if ok:
            o_ok, o_msg = ots_ok(out, d)
            f_ok, f_msg = ftrun_ok(out, [8, 12, 16, 48], gids)
            detail += f" {o_msg} ft:{f_ok}({f_msg}) gids={gids}"
            ok = o_ok and f_ok
        ok_all &= ok
        details.append(detail)

    produced("keep-append", [])
    # Plain --mode replace on DejaVuSans: 1011 retained glyphs
    # reference the replaced cvt, so the documented conservative
    # orphan proof refuses with TH073 and writes nothing
    # (LIMITATIONS.md: replace only where orphan-freedom is
    # provable).  Pin that safe stop; do not expect an output here.
    d = ctx.workdir("at19-replace-plain")
    out = d / "out.ttf"
    before = sha(DEJAVU)
    r = run_cli(["--no-config", src, "--input-font", DEJAVU,
                 "-o", out, "--mode", "replace"], cwd=d, timeout=300)
    ok = (r["rc"] == 1 and "TH073" in r["text"] and not out.exists()
          and sha(DEJAVU) == before
          and not has_traceback(r["text"], r["rc"]))
    ok_all &= ok
    details.append(f"replace-plain:rc={r['rc']},"
                   f"codes={codes(r['text'])},out={out.exists()},"
                   f"elapsed={r['elapsed']:.1f}s")
    # Replace-mode output health on the real font, via the
    # documented component form: keep fpgm/prep/cvt, replace glyph
    # instructions, explicitly auto-remove referencing glyphs.
    produced("replace-components", [], config_text=(
        "[modify]\nmode = \"replace\"\n"
        "auto_remove_referencing_glyphs = true\n"
        "[modify.components]\nfpgm = \"keep\"\nprep = \"keep\"\n"
        "cvt = \"keep\"\nglyph_instr = \"replace\"\ngasp = \"keep\"\n"))
    return record("AT-19", ok_all, " ".join(details))


# --- AT-20: 4000 vertices x 10 glyphs, Japanese/space path ------------
def at20(ctx):
    import resource
    src = "".join(
        f'glyph("{chr(ord("A") + i)}") {{ '
        f'VerticalPair.Leftmost.AlignToGrid(); '
        f'Baseline.AlignToGrid(); }}\n' for i in range(10))
    ok_all, details = True, []
    # (a) 10 glyphs x 4000 vertices, Japanese/space paths: complete
    d = ctx.workdir("at20")
    jp = d / "作業 フォルダ"
    jp.mkdir()
    inp = jp / "入力 フォント.ttf"
    inp.write_bytes(make_big_font([big_contour(teeth=50)] * 10))
    before = sha(inp)
    src_path = jp / "入力 ソース.tsharp"
    src_path.write_text(src, encoding="utf-8")
    out = jp / "出力 フォント.ttf"
    rss0 = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    r = run_cli(["--no-config", src_path, "--input-font", inp,
                 "-o", out], cwd=d, timeout=600)
    rss1 = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    detail = (f"complete:rc={r['rc']},codes={codes(r['text'])},"
              f"out={out.exists()},elapsed={r['elapsed']:.1f}s,"
              f"timeout={r['timeout']},"
              f"input_unchanged={sha(inp) == before},"
              f"child_maxrss_kb<={rss1}")
    ok = (r["rc"] == 0 and is_ttf(out) and not r["timeout"]
          and sha(inp) == before
          and not has_traceback(r["text"], r["rc"]))
    if ok:
        o_ok, o_msg = ots_ok(out, d)
        f_ok, f_msg = ftrun_ok(out, [16], list(range(1, 11)))
        detail += f" {o_msg} ft:{f_ok}({f_msg})"
        ok = o_ok and f_ok
    ok_all &= ok
    details.append(detail)
    # (b) denser teeth: extraction work limit must stop with TH075
    # (no output, no OOM, no hang) instead of running unbounded.
    d = ctx.workdir("at20-limit")
    jp = d / "作業 フォルダ"
    jp.mkdir()
    inp = jp / "入力 フォント.ttf"
    inp.write_bytes(make_big_font([big_contour(teeth=200)] * 10))
    before = sha(inp)
    src_path = jp / "入力 ソース.tsharp"
    src_path.write_text(src, encoding="utf-8")
    out = jp / "出力 フォント.ttf"
    r = run_cli(["--no-config", src_path, "--input-font", inp,
                 "-o", out], cwd=d, timeout=600)
    ok = (r["rc"] == 1 and "TH075" in r["text"] and not out.exists()
          and not r["timeout"] and sha(inp) == before
          and not has_traceback(r["text"], r["rc"]))
    ok_all &= ok
    details.append(f"limit:rc={r['rc']},codes={codes(r['text'])},"
                   f"out={out.exists()},elapsed={r['elapsed']:.1f}s,"
                   f"timeout={r['timeout']}")
    # (c) maximally dense zigzag (every vertex a tooth, pitch
    # ~0.3 funit, depth 50), single declared glyph.  Safe behaviour
    # per LIMITATIONS.md is completion or TH075 within
    # seconds-to-tens-of-seconds; 180s is the generous cap here.
    # compiler182 Track B measured >360s (and >1200s under load)
    # with no TH075, no output, RSS ~74MB: this subcase FAILs
    # until the work accounting bounds this shape.  Do not relax.
    pts = [(100, 0), (1300, 0), (1300, 1400)]
    m = 4000 - len(pts) - 1
    for i in range(m):
        pts.append((int(1300 - 1200 * (i + 1) / (m + 1)),
                    1350 if i % 2 else 1400))
    pts.append((100, 1400))
    assert len(pts) == 4000
    d = ctx.workdir("at20-dense")
    inp = d / "in.ttf"
    inp.write_bytes(make_big_font([pts] * 10))
    before = sha(inp)
    (d / "src.tsharp").write_text(
        'glyph("A") { VerticalPair.Leftmost.AlignToGrid(); '
        'Baseline.AlignToGrid(); }\n', encoding="utf-8")
    out = d / "out.ttf"
    r = run_cli(["--no-config", d / "src.tsharp", "--input-font", inp,
                 "-o", out], cwd=d, timeout=180)
    if r["rc"] == 0 and is_ttf(out):
        safe = True
    elif r["rc"] == 1 and not out.exists():
        safe = "TH075" in r["text"]
    else:
        safe = False
    ok = (safe and not r["timeout"] and sha(inp) == before
          and not has_traceback(r["text"], r["rc"]))
    ok_all &= ok
    details.append(f"dense:rc={r['rc']},codes={codes(r['text'])},"
                   f"out={out.exists()},elapsed={r['elapsed']:.1f}s,"
                   f"timeout={r['timeout']}")
    return record("AT-20", ok_all, " ".join(details))


CASES = [("AT-11", at11), ("AT-12", at12), ("AT-13", at13),
         ("AT-14", at14), ("AT-15", at15), ("AT-16", at16),
         ("AT-17", at17), ("AT-18", at18), ("AT-19", at19),
         ("AT-20", at20)]


def main():
    selected = sys.argv[1:]
    unknown = [s for s in selected
               if s not in dict(CASES)]
    if unknown:
        print(f"unknown case(s): {unknown}")
        return 2
    with tempfile.TemporaryDirectory(prefix="at182b-") as tmp:
        ctx = Ctx(tmp)
        for cid, fn in CASES:
            if selected and cid not in selected:
                continue
            try:
                fn(ctx)
            except Exception as e:  # failure is failure, not a skip
                record(cid, False,
                       f"test exception {type(e).__name__}: {e}")
    passed = sum(1 for _, ok, _ in RESULTS if ok)
    print(f"[AT-11..AT-20] PASS {passed} / FAIL "
          f"{len(RESULTS) - passed} / 全{len(RESULTS)}件")
    print("note: 本結果は正式完成・GA・凍結の宣言ではない")
    return 1 if passed != len(RESULTS) else 0


if __name__ == "__main__":
    sys.exit(main())
