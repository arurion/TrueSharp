TrueSharp rc64 verification kit
Build FreeType (github.com/freetype/freetype master and tag VER-2-12-1: `make setup ansi && make`), then:
  gcc ftrun.c libfreetype.a -lm -I include -o ftrun ;  gcc ftcmap.c ... -o ftcmap
vtlib.py        TrueType bytecode assembler + spec PushConst32 + test-font builder (fontTools)
vthelpers.py    spec 7.3.x shared fpgm helpers compiled to real bytecode (mini DSL)
fuzzhelpers.py  fuzz helpers on FreeType vs exact reference
model.py        Python model of 7.3 pseudo-code with int32 overflow detection
pipe*.py        5.3 Phase 2 (MDAP/MDRP/SHP/IUP) check, ppem 8..64
cmapspec.py     cmap Format 4/12 encoder per spec 5.2.5 ; gposspec.py GPOS (single/Extension chunked) per 5.2.4
gpos_test.py    HarfBuzz (uharfbuzz) kerning check ; fullfont.py spec-derived full font -> OTS ; comptest.py composite glyph checks
Python deps: fonttools, uharfbuzz, opentype-sanitizer. Lean: truesharp-rc64-lean4-all.lean (Lean 4.15.0 / 4.22.0).

tsc.py / tsfuzz.py / tsdrive.py  mini compiler (scalar subset) + random program generator + reference interpreter + spec 5.2 stack-peak analysis;
                  usage: python3 tsdrive.py <seed_from> <seed_to> <programs_per_seed>  (needs ftrun, ftrun2121, ftruncnt32 binaries in the same dir)
32-bit FreeType: apt-get install gcc-multilib ; build FreeType 2.12.1 with CFLAGS=-m32.
phase_test.py  Phase 3/5/7 + MIRP cut-in checks (spec 5.3 / 5.3.1)
geo.py / geo_test.py / mk.py  geometry compiler (rectilinear glyphs: selectors, phases 2a/2b/3/5/6, DoF) + FreeType simulator + random fuzz
                usage: python3 geo_test.py <seed_from> <seed_to>
