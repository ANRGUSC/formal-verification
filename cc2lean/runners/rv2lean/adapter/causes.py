"""For each refused import: which instructions in the dense span does the tool refuse, and are they in code that the entry reaches by direct calls?"""
import collections, json, re, subprocess as sp
from common import *; from importer import Elf, b
imp = json.loads((RV / 'import-state.json').read_text()); out = {}
for i in sorted(imp):
    if imp[i]['ok']: continue
    e = Elf(WORK / i / 'image.elf'); fs, _ = e.closure(); lo = min(fs); hi = max(a + e.f[a][1] for a in fs)
    owner = lambda pc: next((a for a in e.f if a <= pc < a + e.f[a][1]), None)
    dis = sp.run(['llvm-objdump-18', '-d', '--no-show-raw-insn', str(WORK / i / 'image.elf')], capture_output=True, text=True).stdout
    prev = ''; k = collections.defaultdict(collections.Counter)
    for m in re.finditer(r'^([0-9a-f]{8}):\s+(\S+)\s*([^<\n]*)(<[^>]*>)?', dis, re.M):
        pc, op, ar = int(m[1], 16), m[2], m[3].strip()
        if not lo <= pc < hi: continue
        kind = None
        if op in ('unimp', 'ebreak', 'ecall', 'fence'): kind = 'trap instruction'
        elif op in ('jr', 'jalr') and not (prev.startswith('auipc') and '<' in (m[4] or '')): kind = 'indirect jump' if op == 'jr' and ar != 't1' else 'indirect call'
        if op == 'jr' and prev.startswith('auipc'): kind = 'tail call by auipc and jalr'
        a = owner(pc); 
        if kind: k['reached' if a in fs else 'passenger'][kind] += 1
        elif op in ('jal', 'j') and '<' in (m[4] or ''):
            t = int(re.search(r'0x([0-9a-f]+)', ar)[1], 16)
            if not lo <= t < hi: k['reached' if a in fs else 'passenger']['call out of the span'] += 1
        prev = op + ' ' + ar
    out[i] = {x: dict(y) for x, y in k.items()}; print(i, 'first:', imp[i]['why'].split('rv2lean: ')[-1], '|', out[i])
(RV / 'causes.json').write_text(json.dumps(out, indent=1))
