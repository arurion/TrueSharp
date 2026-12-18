#!/usr/bin/env python3
"""Apply rc64 kit fixes (I01-I05, D02) to the copy in ../patched/.
Idempotent-ish: run once on a fresh copy of the original kit .py files.
Originals under rc64-pre6/ are never touched.
"""
import pathlib, re, sys

P = pathlib.Path(__file__).resolve().parent.parent / "patched"
BASE_DEF = ("_BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))\n"
            "sys.path.insert(0,_BASE)")

def patch_paths(text):
    if "/home/claude/vt" not in text:
        return text
    if not re.search(r"^import .*os", text, re.M):
        text = "import os\n" + text
    text = text.replace("sys.path.insert(0,'/home/claude/vt')", BASE_DEF)
    text = re.sub(r"os\.path\.join\('/home/claude/vt',", "os.path.join(_BASE,", text)
    text = re.sub(r"'/home/claude/vt/'\+(\w+)", r"os.path.join(_BASE,\1)", text)
    text = re.sub(r"'/home/claude/vt/([^']+)'", r"os.path.join(_BASE,'\1')", text)
    # tsdrive ftruncnt shell string -> argv form
    text = re.sub(
        r"o=subprocess\.run\(os\.path\.join\(_BASE,'ftruncnt '\)\+os\.path\.join\(_BASE,'t_fz_'\)\+str\(os\.getpid\(\)\)\+'\.ttf 16 35 8088 '\+' '\.join\(str\(i\) for i in range\(1,ng\+1\)\)\+' 2>&1',shell=True,capture_output=True,text=True,env=dict\(os\.environ,INSCNT='1'\)\)",
        "o=subprocess.run([os.path.join(_BASE,'ftruncnt'),os.path.join(_BASE,'t_fz_'+str(os.getpid())+'.ttf'),'16','35','8088']+[str(i) for i in range(1,ng+1)],capture_output=True,text=True,env=dict(os.environ,INSCNT='1'))",
        text)
    return text

def sub(text, old, new, fname):
    if old not in text:
        print(f"WARN {fname}: pattern not found: {old[:70]!r}", file=sys.stderr)
        return text
    return text.replace(old, new, 1)

for f in sorted(P.glob("*.py")):
    t = f.read_text()
    orig = t
    t = patch_paths(t)
    if f.name == "tsfuzz.py":
        # I04/D02: call branch was unreachable (c<.2 shadowed by unary-minus c<.2)
        t = sub(t, "if c<.2 and fnames:", "if c<.34 and fnames:", f.name)
    if f.name == "gpos_test.py":
        # I03: seed before pair generation; I01: propagate failure
        t = sub(t, "    print(f'{label}: pairs=",
                "    print(f'{label}: pairs=", f.name)
        t = sub(t, "if __name__=='__main__':\n    pd={}",
                "if __name__=='__main__':\n    random.seed(20261217)  # I03: seed before pair generation\n    _results=[]\n    pd={}", f.name)
        t = t.replace("    run('small random',60,pd)", "    _results.append(run('small random',60,pd))")
        t = t.replace("    run('chunked: 1 first glyph x 20000 seconds',G,pd)",
                      "    _results.append(run('chunked: 1 first glyph x 20000 seconds',G,pd))")
        t = t.replace("    run('chunked: 9000 first glyphs x 1',9000,pd)",
                      "    _results.append(run('chunked: 9000 first glyphs x 1',9000,pd))\n"
                      "    _bad=sum(r[0] for r in _results); _empty=sum(r[1] for r in _results); _n=sum(r[2] for r in _results)\n"
                      "    print(f'TOTAL checked={_n} empty={_empty} mismatches={_bad}')\n"
                      "    sys.exit(1 if (_bad or _empty or _n==0) else 0)  # I01")
        # run() returns (bad, empty, n)
        t = sub(t, "        adv=buf.glyph_positions[0].x_advance-font.get_glyph_h_advance(a)",
                "        adv=buf.glyph_positions[0].x_advance-font.get_glyph_h_advance(a)", f.name)
        t = t.replace("    print(f'{label}: pairs={len(pairs_dict)} lookups={m} single={single} gpos_bytes={len(gb)} checked={n} empty={empty} mismatches={bad}')",
                      "    print(f'{label}: pairs={len(pairs_dict)} lookups={m} single={single} gpos_bytes={len(gb)} checked={n} empty={empty} mismatches={bad}')\n    return (bad,empty,n)")
    if f.name == "geo_test.py":
        # I05: coverage accounting; I01: exit code
        t = sub(t, "    results=[]\n    for preserve in (False,True):",
                "    results=[]; compared=0; total=0\n    for preserve in (False,True):", f.name)
        t = sub(t, "                S,ex=simulate(g,ops,ppem,cvt,preserve)",
                "                S,ex=simulate(g,ops,ppem,cvt,preserve)\n"
                "                total+=2*g.n; compared+=len(ex[0])+len(ex[1])  # I05 denominator", f.name)
        t = sub(t, "    return ('ok',kind,results)",
                "    return ('ok',kind,results,compared,total)", f.name)
        t = sub(t, "    cnt=collections.Counter(); bad=[]",
                "    cnt=collections.Counter(); bad=[]; compared=0; total=0", f.name)
        t = sub(t, "        if r[0]=='ok' and r[2]: bad.append((sd,r[2][:2]))",
                "        if r[0]=='ok':\n            compared+=r[3]; total+=r[4]\n"
                "            if r[2]: bad.append((sd,r[2][:2]))", f.name)
        t = sub(t, "    print(dict(cnt)); print('cases with mismatches/errors:',len(bad))",
                "    print(dict(cnt)); print('cases with mismatches/errors:',len(bad))\n"
                "    print(f'compared axis coords: {compared}/{total} = {compared/total:.1%}' if total else 'compared axis coords: 0/0')  # I05\n"
                "    print('NOTE: only touched (exact) axis coords compared; untouched/IUP coords excluded')", f.name)
        t += "\n    sys.exit(1 if (bad or total==0) else 0)  # I01\n" if "sys.exit" not in t else ""
    if f.name == "pipe_check.py":
        t = sub(t, "if __name__=='__main__':",
                "if __name__=='__main__':\n    _fail=0; _tot=0", f.name)
        t = sub(t, "        print(f\"preserve={pres!s:5s} {b:10s} ppem 8..64: {tot-badc}/{tot} exact\", ex or '')",
                "        print(f\"preserve={pres!s:5s} {b:10s} ppem 8..64: {tot-badc}/{tot} exact\", ex or '')\n        _fail+=badc; _tot+=tot", f.name)
        t += "    sys.exit(1 if (_fail or _tot==0) else 0)  # I01\n"
    if f.name == "tsdrive.py":
        t = sub(t, "    print(ex[:12])",
                "    print(ex[:12])\n"
                "    sys.exit(1 if (badv or errs or badp or tot==0) else 0)  # I01", f.name)
        t = t.replace("slack (bound - measured): min {min(slack)} max {max(slack)} avg {sum(slack)/len(slack):.1f} over {len(slack)} programs",
                      "slack (bound - measured): min {min(slack) if slack else None} max {max(slack) if slack else None} avg {(sum(slack)/len(slack)) if slack else 0:.1f} over {len(slack)} programs")
    if f.name == "fuzzhelpers.py":
        t = t.replace("    print(f'{name:12s} {b:10s} cases={n} glyph_errors={errs} mismatches={len(bad)}', bad[:3] if bad else '')",
                      "    print(f'{name:12s} {b:10s} cases={n} glyph_errors={errs} mismatches={len(bad)}', bad[:3] if bad else '')\n    return all(errs==0 and not bad and n>0 for n,errs,bad in res.values())  # I01")
    if t != orig:
        f.write_text(t)
        print("patched", f.name)
print("done")
