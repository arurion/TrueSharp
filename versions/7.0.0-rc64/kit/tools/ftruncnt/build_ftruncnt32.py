#!/usr/bin/env python3
"""Build ftruncnt32: 32-bit (i386) instrumented FreeType stack-peak tool.

Same TT_RunIns maxtop instrumentation as build_ftruncnt.py (imported
patch()), but every FreeType module and ftrun.c are compiled with -m32
and statically linked, so the result needs no 32-bit loader/libc at
runtime (only a kernel/qemu that can execute i386 code).

Usage:
  FREETYPE_SRC=/path/to/freetype-2.12.1 python3 build_ftruncnt32.py [out]
  SYSROOT32=/path/to/sysroot python3 build_ftruncnt32.py [out]

Without SYSROOT32 a system multilib toolchain is assumed
(gcc-multilib + libc6-dev-i386 installed).  With SYSROOT32, point it at
a tree produced by extracting the public Ubuntu packages
libc6-dev-i386, libc6-i386 and lib32gcc-13-dev (apt-get download +
dpkg-deb -x); no system install is then needed.  In that layout the
shared multiarch glibc headers in /usr/include/x86_64-linux-gnu are
reused (they are wordsize-conditional) and only gnu/stubs-32.h, the
crt files and the 32-bit archives come from the sysroot.

Default output is kit/patched/ftruncnt32.elf; kit/patched/ftruncnt32
is a wrapper that runs it natively when i386 execution works and via
qemu-i386 otherwise (this VM's seccomp filter kills i386 syscalls:
native run dies with SIGSYS / "Bad system call").
"""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PATCHED = HERE.parent.parent / "patched"
sys.path.insert(0, str(HERE))
from build_ftruncnt import patch, DEFAULT_SRC  # noqa: E402

# Module compilation units, matching objs/*.o of the reference
# FreeType 2.12.1 build (no system zlib/bzip2/png/harfbuzz/brotli).
MODULES = [
    "autofit", "bdf", "cff", "dlg", "ftbase", "ftbbox", "ftbdf",
    "ftbitmap", "ftbzip2", "ftcache", "ftcid", "ftdebug", "ftfstype",
    "ftgasp", "ftglyph", "ftgxval", "ftgzip", "ftinit", "ftlzw",
    "ftmm", "ftotval", "ftpatent", "ftpfr", "ftstroke", "ftsynth",
    "ftsystem", "fttype1", "ftwinfnt", "pcf", "pfr", "psaux",
    "pshinter", "psnames", "raster", "sdf", "sfnt", "smooth", "svg",
    "truetype", "type1", "type1cid", "type42", "winfnt",
]


def flags32():
    """(cflags, ldflags) for -m32, honouring SYSROOT32 if set."""
    sr = os.environ.get("SYSROOT32")
    if not sr:
        return ["-m32"], ["-m32", "-static"]
    sr = Path(sr)
    gcc32 = sorted(sr.glob("usr/lib/gcc/x86_64-linux-gnu/*/32"))
    if not (sr / "usr/lib32/libc.a").exists() or not gcc32:
        raise SystemExit(
            f"FAIL: SYSROOT32={sr} lacks usr/lib32/libc.a or "
            "usr/lib/gcc/x86_64-linux-gnu/*/32 (extract libc6-dev-i386, "
            "libc6-i386, lib32gcc-13-dev there)")
    cflags = ["-m32",
              f"-I{sr}/usr/include/x86_64-linux-gnu",
              "-I/usr/include/x86_64-linux-gnu"]
    ldflags = ["-m32", "-static",
               f"-B{sr}/usr/lib32/", f"-B{gcc32[-1]}/",
               f"-L{sr}/usr/lib32", f"-L{gcc32[-1]}"]
    return cflags, ldflags


def main():
    src = Path(os.environ.get("FREETYPE_SRC", DEFAULT_SRC))
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else PATCHED / "ftruncnt32.elf"
    if not (src / "src/truetype/ttinterp.c").exists():
        print(f"FAIL: FreeType source not found at {src} "
              "(set FREETYPE_SRC to a freetype-2.12.1 tree)"); return 1
    cflags, ldflags = flags32()
    with tempfile.TemporaryDirectory(prefix="ftcnt32-") as td:
        work = Path(td) / "freetype"
        shutil.copytree(src, work)
        patch(work / "src/truetype/ttinterp.c")
        objs_dir = Path(td) / "objs32"
        objs_dir.mkdir()
        objs = []
        for name in MODULES:
            hits = sorted(work.glob(f"src/**/{name}.c"))
            if len(hits) != 1:
                print(f"FAIL: module {name}: {len(hits)} sources {hits}")
                return 1
            obj = objs_dir / f"{name}.o"
            r = subprocess.run(
                ["cc", *cflags, "-O2", "-DFT2_BUILD_LIBRARY",
                 f"-I{work}/include", f"-I{work}/objs",
                 f"-I{work}/src/truetype",
                 "-c", str(hits[0]), "-o", str(obj)],
                capture_output=True, text=True)
            if r.returncode != 0:
                print(f"FAIL: compile {name}\n{r.stderr[-2000:]}")
                return 1
            objs.append(str(obj))
        lib = objs_dir / "libfreetype32.a"
        subprocess.run(["ar", "-r", str(lib)] + objs,
                       check=True, capture_output=True)
        r = subprocess.run(
            ["cc", *cflags, *ldflags, f"-I{work}/include",
             "-o", str(out), str(PATCHED / "ftrun.c"), str(lib), "-lm"],
            capture_output=True, text=True)
        if r.returncode != 0:
            print(f"FAIL: link\n{r.stderr[-2000:]}"); return 1
    print(f"built {out} from {src} (SYSROOT32={os.environ.get('SYSROOT32')})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
