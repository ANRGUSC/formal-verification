"""Contradicted contracts: one documented input each (from the contracts' notes), run in Unicorn on the final file, judged by the frozen contract in Lean."""
import json, struct, subprocess as sp
from common import *; from importer import Elf; from calls import *; from agree import GEN, P
def sam(i, k=0): sc, rg = samples(i, contract(i)['params'])[k]; return list(sc), [bytes(r) for r in rg]
C = {}
s, r = sam('D35'); s[0], s[1] = 1, 0x80000000; C['D35'] = 'negative mode: the manual promises EINVAL', s, r
P15 = [p['name'] for p in contract('D15')['params'] if p['kind'] != 'region']; s, r = sam('D15')
for k in range(200):
    s, r = sam('D15', k)
    if not s[0] and not s[1]: break
s[P15.index('nb')] = 0; C['D15'] = 'nb = 0: the manual promises EINVAL', s, r
buf = bytes.fromhex('99fffe0102'); _, r = sam('D13'); buf13 = bytes.fromhex('99fffe6161') ; C['D13'] = 'array head with 65534 members', [5, 1, 0], [buf13, r[1]]
buf = bytes.fromhex('bf01053bffffffffffffffff000207ff'); _, r = sam('D14'); C['D14'] = '{_ 1:5, -2^64:0, 2:7}, label 2', [len(buf), 0, 2, 1], [buf, r[1]]
buf = bytes.fromhex('a161618221') + bytes.fromhex('19012c'); _, r = sam('D12'); C['D12'] = '{"a": [-2, 300]} with requirement 1', [len(buf), 0, 1], [buf, b'a\0', r[2]]
L = lambda b: '[' + ', '.join(map(str, b)) + ']'; out = {}
for i, (why, s, r) in sorted(C.items()):
    c = contract(i); e = Elf(WORK / i / 'image.elf'); q = Call(i, 0, c['params'], (s, r)); x, regs, mem = Reference(e.segs, e.entry).run(q)
    after = [mem[a:a + len(b)] for a, b in zip(q.addr, r)]; w = WIDTH[c['returns']]; v = (regs[10] | regs[11] << 32) % 256 ** w
    k = GEN / f'Contracts/{i}.lean'; k.write_text((D / 'contracts/dev' / i / 'Contract.lean').read_text()); assert not sp.run(['lean', '-o', k.with_suffix('.olean'), k], env=P).returncode
    t = GEN / f'C{i}.lean'; R = lambda x: '[' + ', '.join(map(L, x)) + ']'
    t.write_text(f'import Contracts.{i}\ndef i : CC2Lean.In := ⟨{L(s)}, {R(r)}⟩\n#eval {i}.contract.pre i\n#eval {i}.contract.post i ⟨{v}, {R(after)}⟩\n')
    a = sp.run(['lean', t], env=P, capture_output=True, text=True).stdout.split(); out[i] = dict(input=why, exit=x, ret=v, pre=a[0], post=a[1], contradicted=x == 'return' and a == ['true', 'false']); print(i, out[i])
(RV / 'contradicted.json').write_text(json.dumps(out, indent=1))
