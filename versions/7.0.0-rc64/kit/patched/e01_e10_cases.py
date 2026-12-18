"""TrueSharp rc64 E01-E10 core-semantics reference checker (subset).

Representative diagnostic-emission cases for ledger items E01-E10:
Storage canonical allocation (E01), conservative accounting (E02),
shadow / unknown Storage writes (E03), dead functions (E04), blank
glyph side effects (E05), optional-variant disabling (E06), compound
assignment order (E07), argument order (E08), stack-merge depth (E09),
cast / overflow (E10).

This is a reference model over structured declarations, NOT a full
TrueSharp compiler, type checker, or code generator.  Passing these
cases moves E01-E10 at most to "reference range"; it does not imply
GA/freeze readiness and must not be folded into the acceptance
headline (PASS 24 / reference 7 / FAIL 0) as ordinary PASS.

Known unresolved items are listed in UNRESOLVED and printed as FAIL.
"""
from __future__ import annotations

from dataclasses import dataclass, field

STORAGE_LIMIT = 65535
INT_MIN, INT_MAX = -(2**31), 2**31 - 1

UNRESOLVED = [
    "E06: real optional variants (leaf schrage, save-variant mul) are "
    "checked in e_group_tightening.py; this file alone checks only the "
    "accounting model, and no independent implementation toggles them",
    "E07/E08: generated-bytecode / FreeType order is checked in "
    "e_group_tightening.py and test_tsc_arg_order.py; this file alone "
    "checks only the reference interpreter trace, not a full compiler",
]


@dataclass
class Diag:
    code: str
    where: str = ""


# ---------------------------------------------------------------- E01/E02
# Canonical allocation order (spec draft 5.2, reconciled with the
# detailed slot table in 5.5.1): slot0 reserved, then prep globals,
# prep locals/scratch incl. shadow backups (end of locals_prep),
# global tape, shared glyph ephemeral region (glyph/compute locals),
# unified function frame space (user + helper frames). Helper slots
# have no separate region; they are funcStorage inside the frame space.
ALLOC_CLASSES = ["global", "prep_local", "shadow", "global_tape",
                 "glyph_local", "compute_local", "frame"]


@dataclass
class AllocItem:
    name: str
    cls: str
    size: int = 1


def allocate(items: list[AllocItem], base_storage: int = 0):
    """Return (slots dict name->(start,size), total, diags)."""
    slots, diags = {}, []
    nxt = base_storage + 1  # slot base_storage+0 is the reserved register
    for cls in ALLOC_CLASSES:
        for it in items:  # declaration order preserved within class
            if it.cls != cls:
                continue
            slots[it.name] = (nxt, it.size)
            nxt += it.size
    total = nxt  # includes reserved slot, shadow, helper, frames
    if total > STORAGE_LIMIT:
        diags.append(Diag("TH101", f"total={total}"))
    return slots, total, diags


def storage_verdict(items, optimize_reuse: bool):
    """E02/E06: verdict must not depend on optional reuse/optimization.
    rc64 profile disables reuse that would change slot numbers, so the
    canonical (non-reuse) accounting is always used."""
    _, total, diags = allocate(items)
    return total, [d.code for d in diags]


# --------------------------------------------------------------------- E03
def shadow_backup_set(globals_: list[str], writes: list[tuple]):
    """writes: (kind, target) kind in {unknown, global, shadow, frame,
    reserved, out_of_range, local}.  Returns (backup set, diags)."""
    backup, diags = set(), []
    for kind, target in writes:
        if kind == "unknown":
            backup.update(globals_)  # all globals
        elif kind == "global":
            backup.add(target)
        elif kind in ("shadow", "frame", "reserved", "out_of_range"):
            diags.append(Diag("TH116", f"{kind}:{target}"))
            if kind != "out_of_range":
                backup.update(globals_)
        # plain local writes need no backup
    return backup, diags


# --------------------------------------------------------------------- E04
@dataclass
class Fn:
    name: str
    calls: list = field(default_factory=list)
    storage: int = 0
    peak: int = 0
    errors: list = field(default_factory=list)  # syntax/type/scope codes


def check_functions(fns: list[Fn], roots: list[str]):
    by = {f.name: f for f in fns}
    reach, stack = set(), list(roots)
    while stack:
        n = stack.pop()
        if n in reach or n not in by:
            continue
        reach.add(n)
        stack.extend(by[n].calls)
    diags = []
    # Recursion checked regardless of reachability (TH019).
    WHITE, GRAY, BLACK = 0, 1, 2
    color = {f.name: WHITE for f in fns}

    def dfs(n):
        color[n] = GRAY
        for m in by[n].calls:
            if m not in by:
                continue
            if color[m] == GRAY:
                diags.append(Diag("TH019", m))
            elif color[m] == WHITE:
                dfs(m)
        color[n] = BLACK

    for f in fns:
        if color[f.name] == WHITE:
            dfs(f.name)
    # Syntax/type/scope errors checked even for dead functions.
    for f in fns:
        diags.extend(Diag(c, f.name) for c in f.errors)
    # Resource limits only over reachable functions.
    total_storage = sum(by[n].storage for n in reach)
    if total_storage > STORAGE_LIMIT:
        diags.append(Diag("TH101", f"reachable_storage={total_storage}"))
    if any(by[n].peak > 256 for n in reach):
        diags.append(Diag("TH102", "reachable_peak"))
    emitted = sorted(reach)  # dead functions must not be emitted
    return diags, emitted


# --------------------------------------------------------------------- E05
def check_glyph(contours: int, blocks: list[str]):
    if contours == 0:
        return [Diag("TH069", b) for b in blocks
                if b in ("compute", "asm", "when", "stab")]
    return []


# --------------------------------------------------------------------- E06
# Canonical helper accounting; optional variants disabled in rc64.
CANONICAL = {"schrage": {"size": 284, "depth": 2, "peak": 6},
             "virtual_anchor_extra": 0, "save_variant_extra": 0}
OPTIONAL = {"schrage_leaf": {"size": 3577, "depth": 1, "peak": 4}}  # kit leaf realisation measured; 895B claim withdrawn; optional disabled in rc64


def resource_verdict(optional_flags: dict):
    """Verdict computed from canonical values regardless of flags."""
    size = CANONICAL["schrage"]["size"]
    depth = CANONICAL["schrage"]["depth"]
    return {"size": size, "depth": depth,
            "peak": CANONICAL["schrage"]["peak"],
            "extra_storage": 0}


# ---------------------------------------------------------------- E07/E08
def compound_assign(trace, tape, index_fn, rhs_fn, op=lambda a, b: a + b):
    """Order: index once -> read old -> RHS -> operate -> store."""
    idx = index_fn(trace)
    old = tape[idx]
    trace.append(f"read_old[{idx}]={old}")
    rhs = rhs_fn(trace)
    tape[idx] = op(old, rhs)
    trace.append(f"store[{idx}]={tape[idx]}")
    return tape[idx]


def eval_args(trace, arg_fns):
    vals = []
    for i, fn in enumerate(arg_fns):  # strictly left to right
        vals.append(fn(trace))
        trace.append(f"arg{i}={vals[-1]}")
    return vals


# --------------------------------------------------------------------- E09
def check_merge(path_depths: dict[str, int]):
    if len(set(path_depths.values())) > 1:
        return [Diag("TH115", str(path_depths))]
    return []


# --------------------------------------------------------------------- E10
def _round_half_away(num: int, den: int) -> int:
    q, r = divmod(abs(num), den)
    if 2 * r >= den:
        q += 1
    return q if num >= 0 else -q


def cast_px(funits: int, ppem: int, upem: int = 2048, static: bool = False):
    """Returns (raw 26.6 value or None, diags). Dynamic overflow saturates."""
    if not (1 <= ppem <= 65535):
        return None, [Diag("TH074", f"ppem={ppem}")]  # TH074 StaticPpemOutOfRange (spec draft 3.5.1/7.1)
    v = _round_half_away(funits * ppem * 64, upem)
    if v > INT_MAX or v < INT_MIN:
        if static:
            return None, [Diag("TH049", f"cast_px={v}")]
        return max(INT_MIN, min(INT_MAX, v)), []
    return v, []


def cast_funits(px_raw: int, ppem: int, upem: int = 2048, static: bool = False):
    if ppem == 0:
        return 0, []
    if not (1 <= ppem <= 65535):
        return None, [Diag("TH074", f"ppem={ppem}")]
    v = _round_half_away(px_raw * upem, 64 * ppem)
    if v > INT_MAX or v < INT_MIN:
        if static:
            return None, [Diag("TH049", f"cast_funits={v}")]
        return max(INT_MIN, min(INT_MAX, v)), []
    return v, []


def cast_px_int(n: int, static: bool = True):
    v = n * 64
    if v > INT_MAX or v < INT_MIN:
        if static:
            return None, [Diag("TH049", f"cast<px>({n})")]
        return max(INT_MIN, min(INT_MAX, v)), []
    return v, []


# -------------------------------------------------------------------- cases
def run_cases():
    cases = []

    def case(cid, ok, detail):
        cases.append((cid, bool(ok), detail))

    # E01 canonical order + non-overlap + determinism
    items = [AllocItem("frame_f", "frame", 4), AllocItem("g1", "global"),
             AllocItem("gt", "global_tape", 10), AllocItem("help", "frame", 2),
             AllocItem("sh", "shadow", 3), AllocItem("gl", "glyph_local", 5),
             AllocItem("cl", "compute_local", 2), AllocItem("g2", "global")]
    slots, total, diags = allocate(items)
    order = [slots[n][0] for n in
             ("g1", "g2", "sh", "gt", "gl", "cl", "frame_f", "help")]
    case("E01-order", order == sorted(order) and slots["g1"][0] == 1
         and not diags, f"slots={slots} total={total}")
    spans = sorted((s, s + z) for s, z in slots.values())
    case("E01-nonoverlap",
         all(spans[i][1] <= spans[i + 1][0] for i in range(len(spans) - 1)),
         f"spans={spans}")
    case("E01-deterministic", allocate(items)[0] == slots, "same input, same slots")
    # E01 TH101 boundary incl. shadow/helper/frame/reserved
    big = [AllocItem("gt", "global_tape", STORAGE_LIMIT - 5),
           AllocItem("sh", "shadow", 3), AllocItem("fr", "frame", 2)]
    _, t_over, d_over = allocate(big)          # 1+65530+3+2 = 65536
    _, t_ok, d_ok = allocate(big[:1] + [AllocItem("sh", "shadow", 2),
                                        AllocItem("fr", "frame", 2)])
    case("E01-TH101-boundary",
         [d.code for d in d_over] == ["TH101"] and t_over == 65536
         and t_ok == 65535 and not d_ok,
         f"over={t_over} ok={t_ok}")

    # E02 verdict invariant under reuse optimization; shadow counted
    v_on = storage_verdict(big, optimize_reuse=True)
    v_off = storage_verdict(big, optimize_reuse=False)
    case("E02-verdict-invariant", v_on == v_off == (65536, ["TH101"]),
         f"on={v_on} off={v_off}")

    # E03 shadow backup + TH116
    backup, d = shadow_backup_set(["a", "b"], [("unknown", None)])
    case("E03-unknown-backup-all", backup == {"a", "b"} and not d, f"{backup}")
    for kind in ("reserved", "shadow", "frame", "out_of_range"):
        _, d = shadow_backup_set(["a"], [(kind, 0)])
        case(f"E03-TH116-{kind}", [x.code for x in d] == ["TH116"], f"{d}")
    backup, d = shadow_backup_set(["a", "b"], [("global", "a"), ("local", "x")])
    case("E03-known-global", backup == {"a"} and not d, f"{backup}")

    # E04 dead function: resources ignored, other checks kept, not emitted
    fns = [Fn("live", storage=10, peak=10),
           Fn("dead_huge", storage=10**6, peak=9999),
           Fn("dead_rec", calls=["dead_rec"]),
           Fn("dead_type_err", errors=["TH104"])]
    diags, emitted = check_functions(fns, ["live"])
    codes = [d.code for d in diags]
    case("E04-dead-resources-ignored",
         "TH101" not in codes and "TH102" not in codes, f"codes={codes}")
    case("E04-dead-still-checked",
         "TH019" in codes and "TH104" in codes, f"codes={codes}")
    case("E04-dead-not-emitted", emitted == ["live"], f"emitted={emitted}")
    diags, _ = check_functions([Fn("live", storage=70000)], ["live"])
    case("E04-reachable-TH101", [d.code for d in diags] == ["TH101"], f"{diags}")

    # E05 blank glyph
    for blk in ("compute", "asm", "when", "stab"):
        d = check_glyph(0, [blk])
        case(f"E05-TH069-{blk}", [x.code for x in d] == ["TH069"], f"{d}")
    case("E05-blank-empty-ok", check_glyph(0, []) == [], "no blocks")
    case("E05-contoured-ok", check_glyph(2, ["compute", "when"]) == [], "contours>0")

    # E06 optional variants do not change verdict
    base = resource_verdict({})
    toggled = resource_verdict({"schrage_leaf": True,
                                "virtual_anchor": True, "save_variant": True})
    case("E06-verdict-invariant", base == toggled
         and base["size"] == 284 and base["depth"] == 2,
         f"base={base} toggled={toggled}")

    # E07 compound assignment order: index once, old read before RHS
    trace, tape, calls = [], [10, 20, 30], []

    def idx_fn(tr):
        calls.append(1)
        tr.append("index")
        return 1

    def rhs_fn(tr):
        tr.append("rhs")
        tape[1] = 999          # RHS side effect must not affect old read
        return 5

    result = compound_assign(trace, tape, idx_fn, rhs_fn)
    case("E07-order", trace == ["index", "read_old[1]=20", "rhs", "store[1]=25"]
         and len(calls) == 1 and result == 25, f"trace={trace}")

    # E08 argument order left to right
    trace, state = [], {"n": 0}

    def mk(name):
        def f(tr):
            state["n"] += 1
            tr.append(name)
            return state["n"]
        return f

    vals = eval_args(trace, [mk("a"), mk("b"), mk("c")])
    case("E08-L2R", vals == [1, 2, 3]
         and trace == ["a", "arg0=1", "b", "arg1=2", "c", "arg2=3"],
         f"trace={trace}")

    # E09 stack merge
    case("E09-TH115", [d.code for d in check_merge(
        {"short": 1, "rhs": 2})] == ["TH115"], "short-circuit leak")
    case("E09-matched-ok", check_merge({"then": 3, "else": 3}) == [], "equal depths")
    case("E09-mayleak-TH115", [d.code for d in check_merge(
        {"asm_leak": 4, "plain": 3})] == ["TH115"], "MayLeakAsm merge")

    # E10 cast / overflow
    v, d = cast_px_int(33554432)
    case("E10-static-TH049", v is None and [x.code for x in d] == ["TH049"], f"{d}")
    v, d = cast_px_int(33554432, static=False)
    case("E10-dynamic-saturate-max", v == INT_MAX and not d, f"v={v}")
    v, _ = cast_px_int(-33554433, static=False)
    case("E10-dynamic-saturate-min", v == INT_MIN, f"v={v}")
    # rounding: 16 funits @ppem16, upem2048 -> 16*16*64/2048 = 8 exactly;
    # 1 funit @ppem16 -> 0.5 -> rounds away from zero to 1; negative -> -1
    case("E10-rounding", cast_px(16, 16)[0] == 8 and cast_px(1, 16)[0] == 1
         and cast_px(-1, 16)[0] == -1,
         f"{cast_px(16,16)[0]},{cast_px(1,16)[0]},{cast_px(-1,16)[0]}")
    case("E10-upem1000", cast_px(1000, 10, upem=1000)[0] == 640,
         f"{cast_px(1000, 10, upem=1000)[0]}")  # 1000*10*64/1000
    case("E10-ppem0-funits", cast_funits(12345, 0)[0] == 0, "ppem=0 -> 0")
    for bad in (0, -1, 65536):
        v, d = cast_px(100, bad, static=True)
        case(f"E10-TH074-px-{bad}", v is None
             and [x.code for x in d] == ["TH074"], f"{d}")
    for bad in (-1, 65536):
        v, d = cast_funits(6400, bad, static=True)
        case(f"E10-TH074-funits-{bad}", v is None
             and [x.code for x in d] == ["TH074"], f"{d}")
    v, d = cast_px(2**30, 65535, static=True)
    case("E10-static-ppem-overflow-TH049",
         v is None and [x.code for x in d] == ["TH049"], f"{d}")
    v, d = cast_px(2**30, 65535)
    case("E10-dynamic-ppem-saturate", v == INT_MAX and not d, f"v={v}")

    return cases


def main():
    cases = run_cases()
    failed = 0
    for cid, ok, detail in cases:
        print(f"{'PASS' if ok else 'FAIL'}: {cid} ({detail})")
        failed += 0 if ok else 1
    for u in UNRESOLVED:
        print(f"FAIL(unresolved): {u}")
    print(f"\n{len(cases) - failed}/{len(cases)} reference cases PASS, "
          f"{len(UNRESOLVED)} unresolved FAIL items")
    print("Reference-model range only; not GA/freeze readiness.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
