#!/usr/bin/env python3
"""Check one contract directory: python3 check.py contracts/dev/D01
Builds the shim natively with sanitizers, runs it on 200 samples, and has Lean decide pre and post on each run.
Then it changes outcomes and requires post to reject most of them, and compiles the shim for every target."""
import json,os,random,re,struct,subprocess as sp,sys,importlib.util,hashlib,pathlib
K=pathlib.Path(__file__).resolve().parent;D=pathlib.Path(sys.argv[1]).resolve();SRC=pathlib.Path(os.environ.get('CC2LEAN_SRC',K.parent/'src'))
C=json.loads((D/'contract.json').read_text());I=C['id'];P=C['params'];B=D/'build';B.mkdir(exist_ok=True)
W={'u8':1,'u16':2,'u32':4,'u64':8,'i8':1,'i16':2,'i32':4,'i64':8};CT={k:('u' if k[0]=='u' else '')+'int'+k[1:]+'_t' for k in W}
def run(c,**k):
    r=sp.run(c,capture_output=True,text=True,**k)
    if r.returncode: sys.exit(f'FAIL {" ".join(map(str,c))[:300]}\n{(r.stdout+r.stderr)[-3000:]}')
    return r.stdout
manifest={f['id']:f for f in json.loads((K.parent/'dev.json').read_text())['functions']}
F=manifest.get(I)
rd=run(['clang','-print-resource-dir']).strip()+'/include'
lang='rust' if (D/'shim.rs').exists() else 'c'
if F:
    L=(SRC/F['project']/F['file']).read_text(errors='replace').split('\n');body='\n'.join(L[F['lines'][0]-1:F['lines'][1]])
    if lang=='rust':
        n=lambda s:re.sub(r'\s+',' ',s).strip()
        if n(body) not in n((D/'shim.rs').read_text()): sys.exit('FAIL shim.rs does not contain the original function text')
    elif F['file'].split('/')[-1] not in (D/'shim.c').read_text() and F['file'].endswith('.c'): sys.exit('FAIL shim.c does not include the original file')
inc=['-I'+str(D/x[2:] if x.startswith('@/') else (SRC/F['project']/x).resolve()) for x in C.get('include',[])] if F else []
base=['-std=gnu11','-ffreestanding','-nostdinc','-isystem',str(K/'support/include'),'-isystem',rd,'-DNDEBUG',*['-D'+d for d in C.get('defines',[])],*inc,'-w']
# samples
sp_=importlib.util.spec_from_file_location('s',D/'samples.py');m=importlib.util.module_from_spec(sp_);sp_.loader.exec_module(m)
S=list(m.samples(random.Random('cc2lean-shared-v1:'+I)));assert len(S)==200,f'{len(S)} samples';ns=[p for p in P if p['kind'] in W];nr=[p for p in P if p['kind']=='region']
assert len({json.dumps(s) if not any(isinstance(x,bytes) for x in s[1]) else repr(s) for s in S})>=min(200,C.get('distinct_inputs',150)),'too few distinct samples'
buf=b''
for sc,rg in S:
    assert len(sc)==len(ns) and len(rg)==len(nr)
    for x,p in zip(sc,ns): buf+=struct.pack('<Q',x&((1<<8*W[p['kind']])-1))
    for r in rg: buf+=struct.pack('<I',len(r))+bytes(r)
(B/'in.bin').write_bytes(buf)
rt=C['returns'];args=[];decl=[];si=ri=0
for p in P:
    if p['kind'] in W: decl.append(CT[p['kind']]);args.append(f"({CT[p['kind']]})s[{si}]");si+=1
    else: decl.append(('const ' if p['mode']=='in' else '')+'uint8_t*');args.append(f'r[{ri}]');ri+=1
rc=CT.get(rt,'void');uc={k:'uint%d_t'%(8*W[k]) for k in W}
drv=f'''#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
extern {rc} cc2lean_{I}({",".join(decl) or "void"});
int main(void){{for(int k=0;k<200;k++){{uint64_t s[{si+1}];uint8_t*r[{ri+1}];uint32_t n[{ri+1}];
for(int i=0;i<{si};i++)if(fread(s+i,8,1,stdin)!=1)return 2;for(int i=0;i<{ri};i++){{if(fread(n+i,4,1,stdin)!=1)return 2;r[i]=malloc(n[i]?n[i]:1);if(n[i]&&fread(r[i],n[i],1,stdin)!=1)return 2;}}
uint64_t v=0;{"" if rc=="void" else f"v=({uc[rt]})"}cc2lean_{I}({",".join(args)});fwrite(&v,8,1,stdout);for(int i=0;i<{ri};i++){{fwrite(r[i],1,n[i],stdout);free(r[i]);}}}}return 0;}}'''
(B/'drv.c').write_text(drv);san=['-fsanitize=address,undefined','-fno-sanitize-recover=all']
RT={'native':None,'rv32':'riscv32imc-unknown-none-elf','arm64':'aarch64-unknown-linux-gnu','m0':'thumbv6m-none-eabi','m4':'thumbv7m-none-eabi','wasm':'wasm32-unknown-unknown'}
CTG={'rv32':['--target=riscv32-unknown-elf','-march=rv32imc','-mabi=ilp32'],'arm64':['--target=aarch64-linux-gnu'],'m0':['--target=thumbv6m-none-eabi'],'m4':['--target=thumbv7m-none-eabi'],'wasm':['--target=wasm32']}
if lang=='c':
    ren=[f'-D{x}=cc2lean_{x}' for x in 'memcpy memmove memset memcmp memchr strlen strcmp strncmp strchr strcpy strncpy malloc calloc free realloc'.split()]
    for f,o in((D/'shim.c','shim.o'),(K/'support/support.c','support.o')): run(['clang','-O1','-g',*base,*ren,*san,'-fno-builtin','-c',f,'-o',B/o])
    run(['clang','-O1','-w',*san,B/'drv.c',B/'shim.o',B/'support.o','-o',B/'drv'])
else:
    run(['rustc','--edition=2021','--crate-type=staticlib','-Cpanic=abort','-O','-Cdebug-assertions=on','-Coverflow-checks='+('on' if C.get('overflow_traps') else 'off'),'-Awarnings',D/'shim.rs','-o',B/'libshim.a']);run(['clang','-O1','-w',*san,B/'drv.c',B/'libshim.a','-o',B/'drv'])
r=sp.run([B/'drv'],input=buf,capture_output=True)
if r.returncode: sys.exit('FAIL native run (undefined behaviour or trap on an intended input):\n'+r.stderr.decode(errors='replace')[-2500:])
o=r.stdout;off=0;outs=[]
for sc,rg in S:
    v=struct.unpack_from('<Q',o,off)[0];off+=8;q=[]
    for x in rg: q.append(o[off:off+len(x)]);off+=len(x)
    for x,y,p in zip(rg,q,nr):
        if p['mode']=='in' and bytes(x)!=y: sys.exit('FAIL a read-only region changed')
    outs.append((v,q))
R=random.Random(1);mut=[]
wr=[i for i,p in enumerate(nr) if p['mode']!='in']
for k in range(200):
    sc,rg=S[k];v,q=outs[k];q=list(q);ch=[i for i in wr if q[i]]
    if rt!='void' and (not ch or R.random()<.5): v^=1<<R.randrange(8*W[rt])
    elif ch: i=R.choice(ch);b=bytearray(q[i]);b[R.randrange(len(b))]^=1<<R.randrange(8);q[i]=bytes(b)
    else: sys.exit('FAIL no observable result')
    mut.append((v,q))
lb=lambda b:'['+','.join(map(str,bytes(b)))+']'
def lean(cs): return '[\n'+',\n'.join('(%s,[%s],%d,[%s])'%(str([x&((1<<8*W[p['kind']])-1) for x,p in zip(s[0],ns)]).replace(' ',''),','.join(map(lb,s[1])),v,','.join(map(lb,q))) for s,(v,q) in cs)+']'
NM=next(x for x in('llvm-nm','llvm-nm-18','llvm-nm-19','llvm-nm-17') if __import__('shutil').which(x))
LB=pathlib.Path(os.environ['LEAN_BIN']);env=dict(os.environ,LEAN_PATH=str(B))
run([LB/'lean','-R',K/'lean','-o',B/'CC2Lean.olean',K/'lean/CC2Lean.lean'],env=env)
src=(D/'Contract.lean').read_text()
if re.search(r'\b(sorry|axiom|native_decide|unsafe|partial|implemented_by)\b',src): sys.exit('FAIL forbidden word in Contract.lean')
run([LB/'lean','-R',D,'-o',B/f'Contract.olean',D/'Contract.lean'],env=env)
chunk=lambda name,cs:'\n'.join(f'def {name}{j} : List (List Nat × List (List Nat) × Nat × List (List Nat)) := {lean(cs[j*20:j*20+20])}' for j in range(10))
t=f'''import CC2Lean
import Contract
set_option maxRecDepth 100000
open CC2Lean
def mk (x : List Nat × List (List Nat) × Nat × List (List Nat)) : In × Out := (⟨x.1.map (BitVec.ofNat 64), x.2.1.map (·.map (BitVec.ofNat 8))⟩, ⟨BitVec.ofNat 64 x.2.2.1, x.2.2.2.map (·.map (BitVec.ofNat 8))⟩)
{chunk("good",list(zip(S,outs)))}
{chunk("bad",list(zip(S,mut)))}
def good := {"++".join(f"good{j}" for j in range(10))}
def bad := {"++".join(f"bad{j}" for j in range(10))}
def idx (p : In × Out → Bool) (l : List (List Nat × List (List Nat) × Nat × List (List Nat))) : List Nat := (l.zipIdx.filter fun x => p (mk x.1)).map (·.2)
#eval IO.println s!"PRE {{idx (fun x => !{I}.contract.pre x.1) good}}"
#eval IO.println s!"POST {{idx (fun x => !{I}.contract.post x.1 x.2) good}}"
#eval IO.println s!"MUT {{(idx (fun x => !{I}.contract.post x.1 x.2) bad).length}}"
theorem w : ∃ i, {I}.contract.pre i = true := {I}.witness
#print axioms w
'''
(B/'T.lean').write_text(t);res=run([LB/'lean','-R',B,B/'T.lean'],env=env);print(res.strip())
if 'PRE []' not in res or 'POST []' not in res: sys.exit('FAIL the listed samples break pre or post')
mu=int(re.search(r'MUT (\d+)',res)[1])
if mu<C.get('min_rejected',190): sys.exit(f'FAIL post accepts {200-mu} of 200 changed outcomes, so it is too weak (or set min_rejected with a reason in notes)')
if 'sorryAx' in res or 'ofReduce' in res: sys.exit('FAIL witness axioms')
tg={};ext={}
for t_,a in CTG.items():
    if lang=='c': q=sp.run(['clang','-Os','-fno-builtin',*a,*base,'-c',D/'shim.c','-o',B/f'{t_}.o'],capture_output=True,text=True)
    else: q=sp.run(['rustc','--edition=2021','--crate-type=staticlib','-Cpanic=abort','-Copt-level=s','--target',RT[t_],'-Awarnings',D/'shim.rs','-o',B/f'{t_}.a'],capture_output=True,text=True)
    tg[t_]=not q.returncode
    if lang=='c' and not q.returncode: ext[t_]=sorted({l.split()[-1] for l in run([NM,'-u',B/f'{t_}.o']).split('\n') if l.strip()})
    if q.returncode: print(t_,'does not compile:',(q.stderr.strip().split('\n') or [''])[0][:200])
(B/'result.json').write_text(json.dumps({'id':I,'rejected':mu,'targets':tg,'external_symbols':ext}))
print('OK',I,'rejected',mu,'targets',tg)
if not all(tg.values()): sys.exit('FAIL a target does not compile (a real limit of the original code goes in notes with "targets_missing")' if set(k for k,v in tg.items() if not v)-set(C.get('targets_missing',[])) else 0)
