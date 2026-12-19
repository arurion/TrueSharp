#!/usr/bin/env python3
"""Compiler round 5 (refs): orphan-reference enumeration, snippet,
--list-references, and opt-in auto-removal of referencing glyphs.

Counts are this suite only; not added to acceptance 31.
Not a GA/freeze/completion declaration.  Reference instructions
themselves are never rewritten; removal is whole-glyph instruction
removal, only under explicit opt-in.
"""
from __future__ import annotations
import json, struct, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = [sys.executable, str(ROOT / "truesharp.py")]
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
HINT_H = 'glyph("H") {\n  VerticalPair.Leftmost.AlignToGrid();\n  Baseline.AlignToGrid();\n}\n'
RESULTS = []

sys.path.insert(0, str(ROOT / "modify"))
import modify_proto as mp  # noqa: E402
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.ttLib.tables import ttProgram  # noqa: E402


def check(name, cond, detail=""):
    RESULTS.append(bool(cond))
    print(f"{'PASS' if cond else 'FAIL'}: {name} {detail}")


def run(args, cwd=None):
    r = subprocess.run(CLI + args, capture_output=True, text=True, cwd=cwd)
    return r.returncode, r.stdout, r.stderr


def checksum_ok(path):
    data = Path(path).read_bytes()
    data += b"\0" * ((4 - len(data) % 4) % 4)
    total = 0
    for i in range(0, len(data), 4):
        total = (total + struct.unpack(">I", data[i:i + 4])[0]) & 0xFFFFFFFF
    return total == 0xB1B0AFBA


def glyph_bc(font, gid):
    g = font["glyf"][font.getGlyphOrder()[gid]]
    return g.program.getBytecode() if hasattr(g, "program") else b""


def open_full(path):
    font = mp.open_input(path)
    for tag in ("head", "maxp", "glyf", "cmap", "fpgm", "prep", "cvt "):
        if tag in font:
            _ = font[tag]
    return font


def stripped_font(tmp, name="stripped.ttf"):
    """DejaVu with all existing instructions removed (synthetic base)."""
    f = TTFont(DEJAVU)
    for tag in ("fpgm", "prep", "cvt "):
        if tag in f:
            del f[tag]
    for gname in f.getGlyphOrder():
        g = f["glyf"][gname]
        if hasattr(g, "program"):
            g.program = ttProgram.Program()
        if g.isComposite():
            for c in g.components:
                c.flags &= ~0x0100
    f["maxp"].maxStorage = 8
    f["maxp"].maxFunctionDefs = 0
    path = tmp / name
    f.save(str(path), reorderTables=False)
    return path


def inject(path, out, glyph_bc=None, prep_bc=None):
    f = TTFont(str(path))
    for gname, bc in (glyph_bc or {}).items():
        g = f["glyf"][gname]
        prog = ttProgram.Program()
        prog.fromBytecode(bc)
        g.program = prog
        if g.isComposite() and g.components:
            g.components[-1].flags |= 0x0100
    if prep_bc is not None:
        from fontTools.ttLib.tables._p_r_e_p import table__p_r_e_p
        if "prep" not in f:
            f["prep"] = table__p_r_e_p()
        prog = ttProgram.Program()
        prog.fromBytecode(prep_bc)
        f["prep"].program = prog
    f.save(str(out), reorderTables=False)
    return out


CLEAN = bytes([0xB2, 0x2B, 0x45, 0x42, 0x21, 0x21, 0x21, 0xC0, 0x01])
CALL0 = bytes([0xB0, 0, 0x2B])


def main():
    order = TTFont(DEJAVU, lazy=True).getGlyphOrder()
    h_gid = order.index("H")
    clean_name = "Ecircumflex"  # retained, no replaced-resource ref

    # --- enumeration API on a real font ---
    font = open_full(DEJAVU)
    payload = mp.Payload(glyph_instr={h_gid: b"\x01"})
    refs = mp.list_orphan_references(
        font, mp.ModifyConfig(mode="replace"), payload)
    ref_gids = [r["gid"] for r in refs]
    check("enumerate: many referencing glyphs on DejaVu replace",
          len(refs) > 500 and all(r["kind"] == "glyph" for r in refs)
          and all(r["removable"] for r in refs), f"n={len(refs)}")
    check("enumerate: target H and clean glyph not listed",
          h_gid not in ref_gids
          and order.index(clean_name) not in ref_gids
          and 0 in ref_gids)
    check("enumerate: categories are fpgm/cvt/storage only here",
          {c for r in refs for c in r["categories"]}
          <= {"fpgm", "cvt", "storage"}
          and payload.glyph_instr == {h_gid: b"\x01"}
          and payload.auto_removed_gids == [])

    # TH073 carries the full enumeration; no auto-removal by default
    try:
        mp.make_plan(open_full(DEJAVU), mp.ModifyConfig(mode="replace"),
                     mp.Payload(glyph_instr={h_gid: b"\x01"}))
        err = None
    except mp.ModifyError as e:
        err = e
    check("TH073 carries references + target_gids",
          err is not None and err.code == "TH073"
          and len(err.references) == len(refs)
          and err.target_gids == [h_gid]
          and f"全{len(refs)}件" in err.message,
          "" if err is None else err.message[:120])

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        src = tmp / "hint-H.tsharp"
        src.write_text(HINT_H)

        # --- CLI: default TH073 with concrete hint ---
        rc, so, se = run([str(src), "--no-config", "--input-font", DEJAVU,
                          "--mode", "replace", "-o", str(tmp / "x.ttf")])
        check("CLI replace default TH073 + list/auto-remove hint",
              rc == 1 and "TH073" in se and "具体策" in se
              and "--list-references" in se
              and "--auto-remove-referencing-glyphs" in se
              and f"全{len(refs)}件" in se, se[:200])

        # --- CLI: JSON diagnostics carry references + snippet ---
        rc, so, se = run([str(src), "--no-config", "--input-font", DEJAVU,
                          "--mode", "replace", "--format", "json",
                          "-o", str(tmp / "x.ttf")])
        try:
            diag = json.loads(so)["diagnostics"][0]
        except Exception:
            diag = {}
        check("CLI JSON diag references/snippet",
              rc == 1 and diag.get("reference_count") == len(refs)
              and len(diag.get("references") or []) == len(refs)
              and (diag.get("glyphs_snippet") or "").count(
                  "[[modify.glyphs]]") == len(refs) + 1)

        # --- CLI: --list-references, then paste snippet and succeed ---
        rc, so, se = run([str(src), "--no-config", "--input-font", DEJAVU,
                          "--mode", "replace", "--list-references"])
        snippet = so[so.index("[[modify.glyphs]]"):] \
            if "[[modify.glyphs]]" in so else ""
        check("CLI --list-references lists all + snippet, exit 1",
              rc == 1 and f"orphan references: {len(refs)}" in so
              and snippet.count("[[modify.glyphs]]") == len(refs) + 1
              and not (tmp / "hint-H.ttf").exists())
        cfg = tmp / "truesharp.toml"
        cfg.write_text(f'[modify]\ninput = "{DEJAVU}"\n'
                       f'mode = "replace"\n{snippet}')
        out = tmp / "pasted.ttf"
        rc, so, se = run([str(src), "--config", str(cfg),
                          "-o", str(out), "--format", "json"])
        try:
            summary = json.loads(so)
        except Exception:
            summary = {}
        fo = TTFont(str(out)) if out.is_file() else None
        orig = TTFont(DEJAVU)
        check("pasted snippet: replace succeeds, refs cleared",
              rc == 0 and fo is not None and checksum_ok(out)
              and len(summary.get("target_gids") or []) == len(refs) + 1
              and all(not glyph_bc(fo, g) for g in ref_gids)
              and bool(glyph_bc(fo, h_gid)), f"rc={rc} {se[:160]}")
        check("pasted snippet: clean glyph kept byte-identical",
              fo is not None
              and glyph_bc(fo, order.index(clean_name))
              == glyph_bc(orig, order.index(clean_name))
              and bool(glyph_bc(orig, order.index(clean_name))))

        # --- CLI: opt-in auto-removal (flag) ---
        out2 = tmp / "auto.ttf"
        rc, so, se = run([str(src), "--no-config", "--input-font", DEJAVU,
                          "--mode", "replace",
                          "--auto-remove-referencing-glyphs",
                          "-o", str(out2), "--format", "json"])
        try:
            summary = json.loads(so)
        except Exception:
            summary = {}
        fo2 = TTFont(str(out2)) if out2.is_file() else None
        kept = [g for g in range(len(order))
                if g not in set(ref_gids) and g != h_gid
                and glyph_bc(orig, g)]
        check("auto-remove flag: succeeds, removed reported",
              rc == 0 and summary.get("auto_removed_count") == len(refs)
              and sorted(summary.get("auto_removed_gids") or [])
              == sorted(ref_gids) and fo2 is not None
              and checksum_ok(out2), f"rc={rc} {se[:160]}")
        check("auto-remove: no over-removal (clean glyphs identical)",
              fo2 is not None and len(kept) > 50
              and all(glyph_bc(fo2, g) == glyph_bc(orig, g) for g in kept)
              and all(not glyph_bc(fo2, g) for g in ref_gids)
              and bool(glyph_bc(fo2, h_gid)),
              f"kept={len(kept)}")

        # --- config opt-in + --no-* override + bad type ---
        cfg.write_text(f'[modify]\ninput = "{DEJAVU}"\nmode = "replace"\n'
                       "auto_remove_referencing_glyphs = true\n")
        rc, so, se = run([str(src), "--config", str(cfg),
                          "-o", str(tmp / "cfg-auto.ttf")])
        check("config auto_remove=true honored",
              rc == 0 and (tmp / "cfg-auto.ttf").is_file()
              and "auto-removed" in so, f"rc={rc} {se[:160]}")
        rc, so, se = run([str(src), "--config", str(cfg),
                          "--no-auto-remove-referencing-glyphs",
                          "-o", str(tmp / "cfg-no.ttf")])
        check("--no-auto-remove overrides config true",
              rc == 1 and "TH073" in se, f"rc={rc}")
        cfg.write_text('[modify]\nauto_remove_referencing_glyphs = "yes"\n')
        rc, so, se = run([str(src), "--config", str(cfg),
                          "--input-font", DEJAVU, "-o", str(tmp / "y.ttf")])
        check("config auto_remove bad type exit 2", rc == 2, f"rc={rc}")

        # --- list-references: none under keep-append; standalone ---
        rc, so, se = run([str(src), "--no-config", "--input-font", DEJAVU,
                          "--list-references", "--format", "json"])
        try:
            summary = json.loads(so)
        except Exception:
            summary = {}
        check("list-references keep-append: 0, exit 0",
              rc == 0 and summary.get("reference_count") == 0
              and summary.get("references") == [])
        rc, so, se = run([str(src), "--no-config", "--list-references"])
        check("list-references standalone: exit 2", rc == 2, f"rc={rc}")

        # --- synthetic: small snippet inline in hint; clean kept ---
        base = stripped_font(tmp)
        synth = inject(base, tmp / "synth.ttf",
                       glyph_bc={"B": CALL0, "C": CLEAN})
        b_gid, c_gid = order.index("B"), order.index("C")
        rc, so, se = run([str(src), "--no-config", "--input-font",
                          str(synth), "--mode", "replace",
                          "-o", str(tmp / "s.ttf")])
        check("synthetic TH073 hint embeds pasteable snippet",
              rc == 1 and "[[modify.glyphs]]" in se
              and f"gid = {b_gid}" in se and f"gid = {h_gid}" in se
              and f"gid = {c_gid}" not in se, se[:300])
        out3 = tmp / "synth-auto.ttf"
        rc, so, se = run([str(src), "--no-config", "--input-font",
                          str(synth), "--mode", "replace",
                          "--auto-remove-referencing-glyphs",
                          "-o", str(out3), "--format", "json"])
        try:
            summary = json.loads(so)
        except Exception:
            summary = {}
        fo3 = TTFont(str(out3)) if out3.is_file() else None
        check("synthetic auto-remove: B cleared, clean C kept",
              rc == 0 and summary.get("auto_removed_gids") == [b_gid]
              and fo3 is not None and not glyph_bc(fo3, b_gid)
              and glyph_bc(fo3, c_gid) == CLEAN, f"rc={rc} {se[:160]}")

        # auto-remove opt-in expands beyond an explicit target list
        # (both are explicit; removed gids are reported).
        cfg.write_text(f'[modify]\ninput = "{synth}"\nmode = "replace"\n'
                       "auto_remove_referencing_glyphs = true\n"
                       f"[[modify.glyphs]]\ngid = {h_gid}\n")
        rc, so, se = run([str(src), "--config", str(cfg),
                          "-o", str(tmp / "synth-list-auto.ttf"),
                          "--format", "json"])
        try:
            summary = json.loads(so)
        except Exception:
            summary = {}
        check("target list + auto-remove: expands, reported",
              rc == 0 and summary.get("auto_removed_gids") == [b_gid],
              f"rc={rc} {se[:160]}")
        # --list-references never auto-removes: it lists instead.
        rc, so, se = run([str(src), "--no-config", "--input-font",
                          str(synth), "--mode", "replace",
                          "--auto-remove-referencing-glyphs",
                          "--list-references"])
        check("list-references + auto-remove flag: lists, exit 1",
              rc == 1 and "orphan references: 1" in so
              and f"gid = {b_gid}" in so)

        # --- unfixable: retained prep referencing replaced cvt ---
        prep_synth = inject(base, tmp / "prep.ttf",
                            glyph_bc={"B": CALL0},
                            prep_bc=bytes([0xB0, 0, 0x45]))  # PUSHB 0; RCVT
        cfg_prep = mp.ModifyConfig(
            mode="replace", components={"prep": "keep"},
            auto_remove_referencing_glyphs=True)
        payload2 = mp.Payload(glyph_instr={h_gid: b"\x01"})
        try:
            mp.make_plan(open_full(prep_synth), cfg_prep, payload2)
            err2 = None
        except mp.ModifyError as e:
            err2 = e
        check("retained prep ref: auto-remove refuses, no partial removal",
              err2 is not None and err2.code == "TH073"
              and any(r["kind"] == "prep" and not r["removable"]
                      for r in err2.references)
              and any(r["gid"] == b_gid for r in err2.references)
              and payload2.glyph_instr == {h_gid: b"\x01"}
              and payload2.auto_removed_gids == [],
              "" if err2 is None else err2.message[:160])

        # --- unfixable: glyph_instr=keep-append + fpgm replace ---
        cfg_ka = mp.ModifyConfig(
            mode="keep-append", components={"fpgm": "replace"},
            auto_remove_referencing_glyphs=True)
        refs_ka = mp.list_orphan_references(
            open_full(synth), cfg_ka,
            mp.Payload(glyph_instr={h_gid: b"\x01"}))
        check("keep-append glyphs are not removable",
              any(r["gid"] == b_gid and not r["removable"]
                  for r in refs_ka))
        try:
            mp.make_plan(open_full(synth), cfg_ka,
                         mp.Payload(glyph_instr={h_gid: b"\x01"}))
            ka_ok = True
        except mp.ModifyError:
            ka_ok = False
        check("keep-append + fpgm replace still TH073 under opt-in",
              not ka_ok)

        # --- FDEF collision: enumerated and auto-removable ---
        # stripped base has no fpgm, so BaseFDEF is 0 and a retained
        # FDEF ID 0 collides with one new function.
        fdef_font = inject(base, tmp / "fdef.ttf",
                           glyph_bc={"B": bytes([0xB0, 0, 0x2C,
                                                  0x01, 0x2D])})
        cfg_fdef = mp.ModifyConfig(
            mode="keep-append", components={"glyph_instr": "replace"})
        refs_fdef = mp.list_orphan_references(
            open_full(fdef_font), cfg_fdef,
            mp.Payload(glyph_instr={h_gid: b"\x01"}, new_functions=1))
        check("FDEF collision enumerated as removable glyph",
              any(r["gid"] == b_gid and "fdef" in r["categories"]
                  and r["removable"] for r in refs_fdef),
              str(refs_fdef)[:200])
        payload3 = mp.Payload(glyph_instr={h_gid: b"\x01"},
                              new_functions=1)
        cfg_fdef.auto_remove_referencing_glyphs = True
        try:
            mp.make_plan(open_full(fdef_font), cfg_fdef, payload3)
            fdef_ok = True
        except mp.ModifyError:
            fdef_ok = False
        check("FDEF collision auto-removed under opt-in",
              fdef_ok and payload3.auto_removed_gids == [b_gid]
              and payload3.glyph_instr.get(b_gid) == b""
              and payload3.retained_max_fdef == -1)

    passed = sum(RESULTS)
    print(f"{passed}/{len(RESULTS)} PASS")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
