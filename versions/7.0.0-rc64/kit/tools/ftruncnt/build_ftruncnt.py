#!/usr/bin/env python3
"""Build ftruncnt: ftrun.c linked against instrumented FreeType 2.12.1.

The instrumentation patches TT_RunIns (src/truetype/ttinterp.c) to track
the maximum stack top (maxtop) and, when env INSCNT is set, print
  INSCNT range=<iniRange> count=<instructions> maxtop=<peak>
to stderr at exit (both success and error paths).  Range 1=fpgm,
2=prep, 3=glyf.  This replaces the missing original ftruncnt binary
whose source/build recipe was not in the verification kit.

Usage:
  FREETYPE_SRC=/path/to/freetype-2.12.1 python3 build_ftruncnt.py [out]
Default FREETYPE_SRC is the audit workspace copy (local only; set the
env var for a public-distribution source tree).  The source tree is
copied to a temp dir and never modified in place.  If the copy has no
prebuilt objs/, a full `make` is attempted first.
"""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PATCHED = HERE.parent.parent / "patched"
DEFAULT_SRC = Path.home() / "workspace/projects/truesharp/audit-rc64-pre6/repro/deps/freetype-2.12.1"

def patch(ttinterp: Path):
    s = ttinterp.read_text()
    a = ("  FT_EXPORT_DEF( FT_Error )\n  TT_RunIns( TT_ExecContext  exc )\n"
         "  {\n    FT_ULong   ins_counter = 0;")
    assert a in s, "TT_RunIns anchor not found (FreeType version mismatch?)"
    s = s.replace(a, a + "\n    FT_Long    inscnt_maxtop = 0;")
    b = "      exc->top = exc->new_top;\n"
    assert b in s
    s = s.replace(b, b + "      if ( exc->top > inscnt_maxtop )\n"
                         "        inscnt_maxtop = exc->top;\n", 1)
    for ret in ("return FT_Err_Ok;", "return exc->error;"):
        old = ("    exc->cvt     = exc->origCvt;\n"
               "    exc->storage = exc->origStorage;\n\n    " + ret)
        assert old in s, ret
        s = s.replace(old,
            "    exc->cvt     = exc->origCvt;\n"
            "    exc->storage = exc->origStorage;\n"
            "    if ( getenv( \"INSCNT\" ) )\n"
            "      fprintf( stderr, \"INSCNT range=%d count=%lu maxtop=%ld\\n\",\n"
            "               exc->iniRange, ins_counter, inscnt_maxtop );\n\n    " + ret)
    assert s.count("INSCNT range") == 2
    ttinterp.write_text(s)

def main():
    src = Path(os.environ.get("FREETYPE_SRC", DEFAULT_SRC))
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else PATCHED / "ftruncnt"
    if not (src / "src/truetype/ttinterp.c").exists():
        print(f"FAIL: FreeType source not found at {src} "
              "(set FREETYPE_SRC to a freetype-2.12.1 tree)"); return 1
    with tempfile.TemporaryDirectory(prefix="ftcnt-") as td:
        work = Path(td) / "freetype"
        shutil.copytree(src, work)
        patch(work / "src/truetype/ttinterp.c")
        if not (work / "objs/libfreetype.a").exists():
            r = subprocess.run(["make", "-j4"], cwd=work,
                               capture_output=True, text=True)
            if r.returncode != 0:
                print("FAIL: make failed\n", r.stdout[-2000:], r.stderr[-2000:])
                return 1
        subprocess.run(["cc", "-I./src/truetype", "-I./objs", "-I./builds/ansi",
                        "-I./include", "-c", "-DFT2_BUILD_LIBRARY",
                        "-o", "objs/truetype.o", "./src/truetype/truetype.c"],
                       cwd=work, check=True)
        objs = sorted(str(p) for p in (work / "objs").glob("*.o"))
        (work / "objs/libfreetype.a").unlink(missing_ok=True)
        subprocess.run(["ar", "-r", "objs/libfreetype.a"] + objs,
                       cwd=work, check=True, capture_output=True)
        subprocess.run(["cc", f"-I{work}/include", "-o", str(out),
                        str(PATCHED / "ftrun.c"),
                        str(work / "objs/libfreetype.a"), "-lm"], check=True)
    print(f"built {out} from {src}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
