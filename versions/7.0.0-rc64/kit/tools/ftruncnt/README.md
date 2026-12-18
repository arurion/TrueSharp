# ftruncnt (instrumented FreeType stack-peak measurement)

The original verification kit required `ftruncnt` / `ftruncnt32`
binaries (tsdrive.py) but shipped neither source nor build recipe, so
stack-peak measurement was unreproduced (FAIL).

`build_ftruncnt.py` rebuilds an equivalent tool locally:

- Copies a FreeType 2.12.1 source tree (`$FREETYPE_SRC`, default: the
  audit workspace copy) to a temp dir; the original tree is untouched.
- Patches `TT_RunIns` in `src/truetype/ttinterp.c` to track the
  maximum stack top and, when `INSCNT` is set in the environment,
  print `INSCNT range=<1=fpgm|2=prep|3=glyf> count=<n> maxtop=<peak>`
  to stderr on both success and error exits.
- Links `kit/patched/ftrun.c` against the instrumented library and
  writes `kit/patched/ftruncnt`.

Verified: push-N programs report maxtop exactly N (N=1,5,50,256,300).

## ftruncnt32 (32-bit)

`build_ftruncnt32.py` builds the same instrumentation as a static
i386 ELF (`kit/patched/ftruncnt32.elf`); `kit/patched/ftruncnt32` is
a wrapper that runs it natively when i386 execution works and via
qemu-i386 otherwise.  This VM has no multilib and its seccomp filter
kills i386 syscalls (native run: SIGSYS, "Bad system call"), so the
build used a local sysroot extracted from the public Ubuntu packages
libc6-dev-i386 / libc6-i386 / lib32gcc-13-dev (`SYSROOT32=...`, no
system install) and execution goes through the bundled
`qemu-i386-static` (qemu-user-static 1:8.2.2+ds-0ubuntu1.20, Ubuntu
noble-updates; removable if a system qemu-i386 or native i386
execution is available).  Verified: push-N maxtop exactly N
(N=1,5,50,256,300), identical to the 64-bit build; see
`reports/d03-e01-e03-ftruncnt32-part.md`.

Limitations (FAIL, not hidden):

- Native i386 execution does not work in this VM (seccomp/SIGSYS);
  32-bit results here are qemu-user emulation, not real hardware.
- Depends on a local FreeType 2.12.1 source tree; not self-contained.
- maxtop is the interpreter stack top after each instruction; it does
  not separately report call depth.
