import json
from common import *; from importer import Elf; from calls import *
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
imp=json.loads((RV/'import-state.json').read_text())
for i in sorted(imp):
    if not imp[i]['ok']: continue
    c=contract(i); e=Elf(WORK/i/'image.elf'); R=Reference(e.segs,e.entry); n=[0,0]; mx=0; big=0
    R.uc.hook_add(UC_HOOK_CODE,lambda *a:n.__setitem__(0,n[0]+1)); R.uc.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,lambda *a:n.__setitem__(1,n[1]+1))
    for k,s in enumerate(samples(i,c['params'])): q=Call(i,k,c['params'],s); b=n[0]; R.run(q); mx=max(mx,n[0]-b); big=max(big,sum(map(len,q.regions)))
    print(i,'steps',n[0],'max',mx,'mem',n[1],'ram',len(R.base),'est s',round(n[1]*3*len(R.base)*1.5e-9),'regions',big,flush=True)
