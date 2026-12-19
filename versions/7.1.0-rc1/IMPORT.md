# Import note: 7.1.0-rc1 (unfrozen draft, compiler second round)

Updated in this repository on 2026-12-19 from the compiler
second-round snapshot package `TrueSharp-7.1.0-rc1-draft.zip`
(superseding the reference-compiler-CLI snapshot imported earlier
the same day):

```text
SHA-256 657ba3c07416c7b5ac471627981d7fd3d77c0e5b5d323cf8547b7b8903d73303
```

7.1.0-rc1 is an **unfrozen draft**. It is not GA, not frozen, and not
complete. Residual FAIL items and the three UNINTEGRATED items remain
explicitly marked as FAIL in `STATUS.md` and the reports; they are
not treated as success.

This update integrates the compiler second round
(`reports/compiler2.md`): (A) standalone outline input
(`outline_input.py`, `--outline-json` / `--outline-font`, UPEM 2048
only, outlines only — no metrics/kerning borrowed);
(B) Modify replace-mode relaxation by static proof that retained
instructions do not reference replaced fpgm/cvt/Storage
(spec 5.7.6.1; partial replace of a stock real font still gets
TH073 because retained references actually remain);
(C) diagnostic message bodies and fix hints for all 92 spec 7.1
codes plus `truesharp.toml` config (`[[modify.glyphs]]` remains
unsupported and is explicitly rejected); and (D) private packaging
(`pyproject.toml` / `setup.py` allowlist staging / `MANIFEST.in` /
`packaging/`, version `7.1.0rc1`, `Private :: Do Not Upload`).
**The wheel/sdist were built locally, but installing into a separate
venv and running the `truesharp` console script was NOT verified**
(execution-risk check; awaiting explicit approval), so "works as an
installed package" is unproven and not claimed. Nothing was uploaded
to any public index.

Integration regression (sequential, all exit 0; denominators are
per-suite and are not summed): test_cli 56/56, test_outline_cli
38/38, test_fullpath 39/39, test_k05_typecheck 154/154,
modify/test_modify 74/74, modify/test_integration4 38/38,
modify/test_compiler2_replace 42/42, and the acceptance harness
PASS 31 / FAIL 0 **out of that harness's 31 cases only** (H01/H02
are re-listings). The harness cannot run to PASS from this tree
alone because ELF dependencies are excluded. The branch-switch
critical-point defect fixed in round9 also exists on the
limited-frozen rc64 side (`versions/7.0.0-rc64/`); it is recorded
only and **not fixed there**, because rc64 is frozen. The rc64 tree
was not touched by this import (frozen ZIP SHA-256
`95c88a35ea3f1e526e7ba6e181e6588dc59f48083ce1c338f073126cfdb26574`
re-verified). Every imported file matches `MANIFEST.sha256`
(268/268); ELF binaries, generated fonts, and `__pycache__` were
excluded from the package itself.

## Update 2026-12-19 compiler round 5

Snapshot ZIP SHA-256
`9772a7f68535f4813454f5c8cf76e0167e09b8d8f9125b74c06ee360cfffd95b`
(280 entries, manifest 279/279, ELF 0). K08 new surface-pair
adjudication (125 pairs, 0 confirmed contradictions; round12 test
18/18), orphan-reference listing / opt-in auto-removal, and
CJK/variable-font verification (Sazanami glyf success; CFF CJK and
variable fonts TH070 safe stop). Still an unfrozen draft: not GA,
not frozen, not complete. UNINTEGRATED 3 and residual FAIL remain.

## Update 2026-12-19 compiler round 6 (compiler8)

Snapshot ZIP SHA-256
`fe7d32fecec1e5a9244c750a1c1a10b2be8b5b6efec57c1d027070d228d798aa`
(293 entries, manifest 292/292, ELF 0). CJK Modify performance
(CPU 11-12s -> 4.0-4.2s, output SHA identical), UNINTEGRATED 3
advanced but still FAIL (strict_types opt-in, stab completion
boundary Discrete P=184, compile_entry_unified), K05 must-write/
must-return disjunctions, K04 censored cumulative 20,619 glyphs
with 0 signature changes, extraction input validation TH070,
docs (tutorial/cli-reference/examples/development; ZIP/repo only,
not in wheel allowlist), Lean tables regenerated with 6 new
ambiguous pairs adjudicated (overflow residual 1685/891; Lean
compilation not verified in the integration environment).
Acceptance PASS 31 / FAIL 0 of 31. Still an unfrozen draft:
not GA, not frozen, not complete.
