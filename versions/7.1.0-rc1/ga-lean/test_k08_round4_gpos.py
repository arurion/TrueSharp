#!/usr/bin/env python3
"""K08 round 4: GPOS 2,389 vs GA 2,390 -- cause investigation.

The driver (kit/patched/gpos_test.py) checks, per config,
probe = sample(keys, min(len(keys),600)) + 300 random pairs,
and `checked` counts probe iterations with >=2 glyphs
(empty excluded).  Hence, with D = distinct small pairs:

  small:   checked = min(D,600) + 300 - empty_small
  chunked1 (20000 keys): 600 + 300 - empty
  chunked2 (8999 keys, first glyph unique): 600 + 300 - empty
  total = D + 2100 - empty_total        (D <= 300 < 600)

Fixed seed 20261217: D=289 (300 draws, 11 collisions),
empty=0, total=2389.  GA total 2390 therefore requires
D - empty_total = 290 in the GA run.  D is an occupancy
variable: 300 draws with replacement from 60x60=3600 cells,
E[D]=287.88, sd=3.29, P(D=290)=0.105, P(D=289)=0.118.
The GA run generated pairs before fixing any seed
(non-deterministic), so D=290 with empty=0 is the
parsimonious explanation; it is NOT proven (the GA pair set
and empty count were not recorded), and the GA expectation
2390 is not rewritten: the row stays GA-FAIL / partial.
What this test establishes is the mechanism: the 1-count
difference is exactly the distinct-pair fluctuation, the
chunked legs are count-invariant, and mismatches=0 in both.

The live driver leg needs uharfbuzz (public PyPI / audit
venv); if unavailable it FAILs loudly, never passes silently.
kit/ is copied to a temp dir, never written.
"""
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KIT = os.path.join(ROOT, "kit", "patched")
GA = 2390
fails, ga_fails, count = [], [], 0


def check(name, ok, detail=""):
    global count
    count += 1
    print(f"{'PASS' if ok else 'FAIL'} {name}"
          + (f" -- {detail}" if detail else ""))
    if not ok:
        fails.append(name)


def small_distinct(seed):
    random.seed(seed)
    pd = {}
    for _ in range(300):
        pd[(random.randint(1, 60), random.randint(1, 60))] = \
            random.choice([-1000, -50, -1, 1, 25, 300, 32767,
                           -32768])
    return len(pd)


# --- analytic occupancy ---------------------------------------
N, K = 3600, 300
exp_d = N * (1 - (1 - 1 / N) ** K)
_q = (1 - 1 / N) ** K
var_d = N * _q * (1 - _q) + N * (N - 1) * ((1 - 2 / N) ** K
                                            - _q ** 2)
dp = [0.0] * (K + 1)
dp[0] = 1.0
for n in range(K):
    nd = [0.0] * (K + 1)
    for d in range(min(n, K) + 1):
        if dp[d]:
            nd[d] += dp[d] * d / N
            if d < K:
                nd[d + 1] += dp[d] * (N - d) / N
    dp = nd
print(f"occupancy: E[D]={exp_d:.4f} sd={math.sqrt(var_d):.4f} "
      f"P(D=289)={dp[289]:.6f} P(D=290)={dp[290]:.6f} "
      f"P(D>=290)={sum(dp[290:]):.4f}")
check("occupancy DP normalized", abs(sum(dp) - 1) < 1e-9)
check("E[D]=287.88 sd=3.29 (290 within 1 sd of mean)",
      abs(exp_d - 287.8784) < 1e-3
      and abs(math.sqrt(var_d) - 3.2942) < 1e-3)
check("P(D=290)=0.105, P(D=289)=0.118 (both ordinary draws)",
      abs(dp[290] - 0.105187) < 1e-5
      and abs(dp[289] - 0.118272) < 1e-5)

# --- driver arithmetic ----------------------------------------
d_fixed = small_distinct(20261217)
check("fixed seed 20261217: D=289 -> total 289+2100=2389",
      d_fixed == 289 and d_fixed + 2100 == 2389)
check("GA 2390 requires D-empty=290 (formula, not assumption)",
      GA - 2100 == 290)
# chunked key counts are seed-invariant above the 600 cap
random.seed(20261217)
small_distinct(20261217)  # advance state as driver does
pd1 = {(1, b): 0 for b in range(1, 20001)}
pd2 = {}
for a in range(1, 9000):
    pd2[(a, random.randint(1, 9000))] = 0
check("chunked distinct 20000 and 8999 (both > 600 cap)",
      len(pd1) == 20000 and len(pd2) == 8999,
      f"{len(pd1)}/{len(pd2)}")
# seed scan: D=290 is common, D is the only moving part
from collections import Counter
scan = Counter(small_distinct(s) for s in range(2000))
print(f"seed scan 0..1999: D range {min(scan)}..{max(scan)}, "
      f"D=289:{scan[289]} D=290:{scan[290]}")
check("seed scan: D=290 occurs, totals would span both sides "
      "of GA", scan[290] > 0 and min(scan) + 2100 < GA
      < max(scan) + 2100)

# --- live driver leg ------------------------------------------
try:
    import uharfbuzz  # noqa: F401
    have_hb = True
except ImportError:
    have_hb = False
if not have_hb:
    check("uharfbuzz importable (PyPI/audit venv)", False,
          "driver leg NOT executed; GA-FAIL stands")
    ga_fails.append("GPOS")
else:
    tmp = tempfile.mkdtemp(prefix="k08-gpos4-")
    work = os.path.join(tmp, "patched")
    shutil.copytree(KIT, work, ignore=shutil.ignore_patterns(
        "__pycache__", "*.ttf", "*.pyc"))
    o = subprocess.run([sys.executable, "gpos_test.py"], cwd=work,
                       capture_output=True, text=True, timeout=600)
    out = o.stdout + o.stderr
    print(out.strip())
    m = re.search(r"TOTAL checked=(\d+) empty=(\d+) "
                  r"mismatches=(\d+)", out)
    ms = re.search(r"small random: pairs=(\d+).*checked=(\d+)",
                   out)
    if m and ms:
        checked, empty, mism = (int(m.group(i)) for i in (1, 2, 3))
        check("driver small pairs=289 checked=589 (=289+300)",
              int(ms.group(1)) == 289 and int(ms.group(2)) == 589)
        check("driver total checked=2389 empty=0 mismatches=0",
              checked == 2389 and empty == 0 and mism == 0
              and o.returncode == 0)
        if checked != GA:
            ga_fails.append("GPOS")
            print(f"GA-FAIL GPOS: checked={checked} != GA {GA}; "
                  "cause = distinct-pair fluctuation D=289 vs "
                  "inferred GA D-empty=290; expectation not "
                  "rewritten, row stays partial")
    else:
        check("driver produced TOTAL/small lines", False,
              f"rc={o.returncode}")
        ga_fails.append("GPOS")
    shutil.rmtree(tmp, ignore_errors=True)

print(f"RESULT: wrapper {count - len(fails)}/{count} PASS, "
      f"{len(fails)} FAIL; GA-FAIL rows: {ga_fails} "
      "(no GA/freeze declaration)")
sys.exit(1 if fails else 0)
