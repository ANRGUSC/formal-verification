"""Measure 4 probe. RV2Lean's own property command (`rv2lean verify`) states only `result OP register/constant/min/max` and
can't state a frozen contract. This file states the frozen contract over the tool's generated `scalar_correct`, with one template
for every function, and closes it with the tool's own steps for `verify` (unfold, omega, split) after unfolding the contract.
Nothing here depends on the function. Preconditions: scalar parameters that fit a0-a7, and a result of at most 32 bits."""
import json, re, subprocess as sp, sys, time
from common import *; from agree import GEN, P
def value(k, v): 
    n = 8 * WIDTH[k]
    if k[0] == 'i' and n < 32: return [f'(BitVec.signExtend 32 (BitVec.setWidth {n} {v})).toNat']
    return [f'{v}.toNat % 2^32'] if n <= 32 else [f'{v}.toNat % 2^32', f'{v}.toNat / 2^32']
def bridge(i, layer='F'):
    c = contract(i); ps = c['params']; src = (TOOL / f'Cohort/{layer}{i}.lean')
    if not src.exists() or 'theorem scalar_correct' not in src.read_text(): return 'no scalar theorem'
    if any(p['kind'] == 'region' for p in ps) or c['returns'] == 'void' or WIDTH[c['returns']] > 4: return 'not a scalar contract with one result register'
    vs = [f'v{k}' for k in range(len(ps))]; regs = [r for p, v in zip(ps, vs) for r in value(p['kind'], v)]
    m = re.search(r'theorem scalar_correct \(([a-z0-9 ]+) : Nat\) \(s : State\) :\s*C.Correct image \((\w+) image.entry', src.read_text()); n = len(m[1].split())
    if len(regs) > n: return 'the scalar theorem has too few arguments'
    args = ' '.join(f'({r})' for r in regs + ['0'] * (n - len(regs))); con = (D / 'contracts/dev' / i / 'Contract.lean').read_text()
    defs = ', '.join(f'{i}.{d}' for d in re.findall(r'^def (\w+)', con, re.M)); inp = f"⟨[{', '.join(vs)}], []⟩"
    m_ = GEN / f'{layer}{i}.lean'; m_.write_text(src.read_text()); r = sp.run(['lean', '-o', m_.with_suffix('.olean'), m_], env=P, capture_output=True, text=True, timeout=280); assert not r.returncode, r.stdout
    pre = f'''import {layer}{i}
import Contracts.{i}
open Machine.RiscV RV2Lean {layer}{i}
theorem requested ({' '.join(vs)} : BitVec 64) (s : State) (h : {i}.contract.pre {inp} = true) :
    ∃ v, C.Correct image ({m[2]} image.entry {args} s) v ∧ {i}.contract.post {inp} ⟨BitVec.ofNat 64 (v % 2^{8 * WIDTH[c['returns']]}), []⟩ = true := by
  refine ⟨scalar {args}, scalar_correct {args} s, ?_⟩
  unfold scalar
  simp [{defs}, addImm, mask, modulus, unsigned, signed32, sext, ← BitVec.toNat_inj] at h ⊢
'''
    q = GEN / f'Q{i}.lean'; q.write_text(pre + '  first\n  | done\n  | omega\n  | split <;> omega\n  | (repeat\' split) <;> omega\n#print axioms requested\n')
    t = time.time()
    try: r = sp.run(['lean', q], env=P, capture_output=True, text=True, timeout=200)
    except sp.TimeoutExpired: return 'time limit'
    return ('proved ' + r.stdout.strip()[-120:]) if not r.returncode else 'open: ' + (r.stdout + r.stderr)[:int(sys.argv[2]) if len(sys.argv) > 2 else 300]
if __name__ == '__main__': print(sys.argv[1], bridge(sys.argv[1]))
