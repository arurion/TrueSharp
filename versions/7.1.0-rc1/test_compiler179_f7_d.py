#!/usr/bin/env python3
"""compiler179 Track D (F7): broken-font / mutation corpus design.

Design-only suite. It pins the invariants of
docs/f7-font-fuzz-corpus.md (fixed seed, fixed counts, operator
set, triage rules, denominator separation) and checks that the
documented descriptor allocation and SplitMix64 parameter
generator are deterministic on a tiny sample. It does NOT execute
the fixed 1,200-case corpus, and its counts are this suite only;
not added to acceptance 31 or to the corpus denominator.
Not a GA/freeze/completion declaration (reports/compiler179-d.md).
"""
import hashlib
import os
import struct

ROOT = os.path.dirname(os.path.abspath(__file__))
DOC = os.path.join(ROOT, 'docs', 'f7-font-fuzz-corpus.md')

PASS = FAIL = 0


def check(name, cond, detail=''):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f'FAIL {name} {detail}')


# --- design document invariants -------------------------------------
with open(DOC, encoding='utf-8') as fh:
    doc = fh.read()

for needle in [
        '2026123007',          # fixed seed
        '1,200',               # fixed corpus count
        '実行回数は **1 回**',   # execution count = 1
        '分母の分離',            # denominators separated
        '受け入れ | 31 件',      # acceptance 31 kept separate
        '未捕捉例外', '黙った破損出力', 'ハング',  # FAIL classes
        '診断停止',              # diagnostic stop = pass
        'F1 に戻す',             # out-of-scope route per F1
        '信頼境界',              # trust boundary
        'チェックサム方針',       # raw vs repair policy
        '未実行',                # corpus not yet executed
        '7.1.0-beta2',         # version unchanged
]:
    check(f'doc-contains:{needle}', needle in doc)

operators = [f'M{n:02d}' for n in range(1, 25)]
for op in operators:
    check(f'doc-operator:{op}', f'| {op} |' in doc)
for table in ['glyf', 'loca', 'head', 'maxp', 'post', 'cmap',
              'hhea', 'hmtx', 'name', 'OS/2', 'fpgm', 'prep',
              'cvt', 'GSUB', 'DSIG']:
    check(f'doc-table:{table}', table in doc)
check('doc-no-completion-claim',
      '正式完成・GA・凍結の宣言ではない' in doc)

# --- SplitMix64 reference (as specified in the design) --------------
MASK = (1 << 64) - 1
SEED = 2026123007


def splitmix(state):
    state = (state + 0x9E3779B97F4A7C15) & MASK
    z = state
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
    return state, z ^ (z >> 31)


state, draws = SEED, []
for _ in range(4):
    state, value = splitmix(state)
    draws.append(value)
check('splitmix-vectors', draws == [
    0x26c9004b2a34689e, 0x2168635c4e7d1245,
    0x8bad90eeb38961f0, 0x323731276a0edea0], str([hex(d) for d in draws]))


def case_draws(i, n=3):
    s = SEED ^ (((i + 1) * 0x9E3779B97F4A7C15) & MASK)
    out = []
    for _ in range(n):
        s, value = splitmix(s)
        out.append(value)
    return out


check('case0-first-draw', case_draws(0, 1) == [0x592eaa67c2e000b8])
check('case-draws-deterministic',
      case_draws(1199) == case_draws(1199) and
      case_draws(0) != case_draws(1))

# --- descriptor allocation (all 1,200 descriptors, no execution) ----
MODIFY_BASES = ['S1', 'S2', 'S3', 'R1', 'R2', 'R3']
OUTLINE_BASES = ['S1', 'S2', 'R1', 'R2']


def descriptors():
    modify_n = outline_n = 0
    out = []
    for i in range(1200):
        op = operators[i % 24]
        variant = i // 24
        if variant % 5 == 4:
            base = OUTLINE_BASES[outline_n % len(OUTLINE_BASES)]
            outline_n += 1
            path = 'outline'
        else:
            base = MODIFY_BASES[modify_n % len(MODIFY_BASES)]
            modify_n += 1
            path = 'modify'
        out.append((i, op, variant, path, base, tuple(case_draws(i))))
    return out


desc = descriptors()
check('desc-count', len(desc) == 1200)
check('desc-deterministic', desc == descriptors())
from collections import Counter
check('desc-per-operator',
      set(Counter(d[1] for d in desc).values()) == {50})
check('desc-per-path',
      Counter(d[3] for d in desc) == {'modify': 960, 'outline': 240})
check('desc-per-base',
      Counter(d[4] for d in desc) == {
          'S1': 220, 'S2': 220, 'S3': 160,
          'R1': 220, 'R2': 220, 'R3': 160},
      str(Counter(d[4] for d in desc)))
check('desc-outline-upem2048-only',
      all(d[4] in OUTLINE_BASES for d in desc if d[3] == 'outline'))
digest = hashlib.sha256(repr(desc).encode()).hexdigest()
check('desc-digest-stable',
      digest == hashlib.sha256(repr(descriptors()).encode()).hexdigest())

# --- checksum-repair math on a fabricated tiny sfnt -----------------
def table_checksum(data):
    data = data + b'\0' * ((-len(data)) % 4)
    return sum(struct.unpack('>%dI' % (len(data) // 4), data)) & 0xFFFFFFFF


def tiny_font():
    # header + one 'head' record + 54-byte head payload (adjustment at +8)
    head = bytearray(54)
    struct.pack_into('>I', head, 12, 0x5F0F3CF5)   # magicNumber
    struct.pack_into('>H', head, 18, 2048)          # unitsPerEm
    offset = 12 + 16
    header = struct.pack('>IHHHH', 0x00010000, 1, 16, 0, 0)
    record = b'head' + struct.pack('>III', 0, offset, len(head))
    return bytearray(header + record + bytes(head))


def repair(font):
    font[28 + 8:28 + 12] = b'\0\0\0\0'              # checkSumAdjustment
    payload = bytes(font[28:28 + 54])
    struct.pack_into('>I', font, 12 + 4, table_checksum(payload))
    adjustment = (0xB1B0AFBA - table_checksum(bytes(font))) & 0xFFFFFFFF
    struct.pack_into('>I', font, 28 + 8, adjustment)
    return bytes(font)


mutated = tiny_font()
struct.pack_into('>H', mutated, 28 + 18, 0)          # M07: unitsPerEm = 0
repaired = repair(bytearray(mutated))
check('repair-whole-font-checksum',
      table_checksum(repaired) == 0xB1B0AFBA)
check('repair-keeps-mutation',
      struct.unpack('>H', repaired[28 + 18:28 + 20])[0] == 0)
check('repair-deterministic', repair(bytearray(mutated)) == repaired)
check('raw-differs-from-repaired', bytes(mutated) != repaired)

print(f'PASS {PASS} / FAIL {FAIL} / total {PASS + FAIL}')
raise SystemExit(1 if FAIL else 0)
