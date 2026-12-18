import sys,random,os,subprocess,re,collections
_BASE=os.environ.get('TS_VT_DIR',os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,_BASE)
from tsfuzz import *
import vtlib
def make_pool(rng,nfn=4):
    g=Gen(rng); fns={}; names=[]; g.arity={}
    for k in range(nfn):
        name=f'f{k}'; npar=rng.randint(1,2); params=[f'p{k}_{i}' for i in range(npar)]
        g.arity[name]=npar
        body=g.block(params,3,list(names),False,True,rng.randint(1,3))
        if rng.random()<.5:
            body=[('if',g.boolexp(params,1,list(names)),[('return',g.intexp(params,2,list(names)))],None)]+body
        body=expand(body)
        body.append(('return',g.intexp(params,2,list(names))))
        fns[name]={'params':params,'body':body}; names.append(name)
    return g,fns,names
def gen_main(g,rng,names):
    g.tapes={}
    pre=[]
    for k in range(rng.choice([0,1,2])):
        nm=f't{k}'; N=rng.choice([1,2,3,5,8,16,17,20,33,40]); g.tapes[nm]=N; pre.append(('tape',nm,N))
    body=pre+g.block([],3,names,False,False,rng.randint(2,5))
    g.tapes=None
    body=expand(body)
    vs=[s[1] for s in body if s[0]=='decl']
    body.append(('decl','res',g.intexp(vs,3,names) if vs or True else ('lit',0)))
    return body
def values_of(prog,fns):
    env={}
    run_block(prog,env,fns); return env['res']
def drive(seed,M=60,verbose=True):
    rng=random.Random(seed)
    g,fns,names=make_pool(rng)
    # verify functions are individually evaluable lazily; main programs discard on Ovf
    progs=[]
    tries=0
    while len(progs)<M and tries<M*40:
        tries+=1
        main=gen_main(g,rng,names)
        try: v=values_of(main,fns)
        except (Ovf,AssertionError,KeyError,RecursionError): continue
        except (Brk,Cnt,Ret): continue
        progs.append((main,v))
    comp=Comp(fns)
    fpgm_helpers,_=H.build_fpgm()
    fcode=b''.join(comp.compile_fn(n) for n in names)
    fpgm=fpgm_helpers+tz_fpgm()+fcode
    gl=[]; peaks=[]
    for main,v in progs:
        gl.append(comp.compile_main(main,'res')); peaks.append(pk_main(main,'res',fns))
    return progs,gl,peaks,fpgm
def run_all(seed,M=60):
    progs,gl,peaks,fpgm=drive(seed,M)
    ng=len(gl)
    build_font(os.path.join(_BASE,'t_fz_')+str(os.getpid())+'.ttf',gl[0],npts=40,ng=ng,fpgm=fpgm,maxfdefs=80,maxstack=256,maxstorage=20000,gprogs={i+1:gl[i] for i in range(ng)})
    res={}
    for b in ('ftrun','ftrun2121','ftruncnt32'):
        if not os.path.exists(os.path.join(_BASE,b)):
            print(f'SKIP missing runner {b} (unverified build)'); continue
        vtlib.FTRUN=os.path.join(_BASE,b)
        r,_=vtlib.run(os.path.join(_BASE,'t_fz_')+str(os.getpid())+'.ttf',ppem=16,interp=35,flags=NOAUTO|0x80,gids=list(range(1,ng+1)))
        res[b]=r
    o=subprocess.run([os.path.join(_BASE,'ftruncnt'),os.path.join(_BASE,'t_fz_'+str(os.getpid())+'.ttf'),'16','35','8088']+[str(i) for i in range(1,ng+1)],capture_output=True,text=True,env=dict(os.environ,INSCNT='1'))
    # INSCNT goes to stderr, gid lines to stdout: streams cannot be
    # interleaved, but range=3 lines appear in gid order.
    mt=[int(m.group(1)) for m in re.finditer(r'INSCNT range=3 count=\d+ maxtop=(\d+)',o.stderr)]
    assert len(mt)==ng,(len(mt),ng)
    return progs,peaks,res,mt,len(fpgm)
if __name__=='__main__':
    tot=0;badv=0;errs=0;badp=0;slack=[];seeds=range(int(sys.argv[1]),int(sys.argv[2]))
    ex=[]
    for sd in seeds:
        progs,peaks,res,mt,fl=run_all(sd,int(sys.argv[3]) if len(sys.argv)>3 else 60)
        for b,r in res.items():
            for (main,v),d in zip(progs,r):
                tot+=1
                if d['err']!=0: errs+=1; ex.append((sd,b,'err',d['err'])); continue
                got=d['pts'][0][0]
                if got!=v: badv+=1; ex.append((sd,b,'val',got,v))
        for (main,v),p,m in zip(progs,peaks,mt):
            if m is None: continue
            slack.append(p-m)
            if m>p: badp+=1; ex.append((sd,'peak',m,p))
    print(f'program executions (available FreeType builds; missing runners skipped above): {tot}, value mismatches: {badv}, VM errors: {errs}')
    print(f'stack peak: measured > spec static bound in {badp} programs; slack (bound - measured): min {min(slack) if slack else None} max {max(slack) if slack else None} avg {(sum(slack)/len(slack)) if slack else 0:.1f} over {len(slack)} programs')
    print(ex[:12])
    sys.exit(1 if (badv or errs or badp or tot==0) else 0)  # I01
