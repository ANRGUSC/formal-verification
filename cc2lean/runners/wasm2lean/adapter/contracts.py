#!/usr/bin/env python3
"""Measures 4 and 6. Wasm2Lean has no command that takes a contract, so this adapter states the frozen contract over the hash-bound
module, for every host, memory, argument and address, and then runs ONE fixed script for all functions: the tool's own summary
(NAME.sx, or its node equations when it gave none) followed by stock Lean automation. Nothing here depends on the function.
A proof counts only with the three standard axioms. `native` marks goals that only bv_decide (native evaluation) closed."""
import concurrent.futures as cf, os, re, subprocess as sp, sys, time
from common import *
import replay
STD = {'propext', 'Classical.choice', 'Quot.sound'}; LIB = f"{TOOL}/lean/.lake/build/lib/lean:{HERE}/lean/.lake/build/lib/lean"
NAT = 'BitVec.ult, BitVec.ule, BitVec.slt, BitVec.sle, BitVec.toInt_eq_toNat_cond, BitVec.toNat_eq, BitVec.toNat_add, BitVec.toNat_sub, BitVec.toNat_mul, BitVec.toNat_udiv, BitVec.toNat_umod, BitVec.toNat_ofNat, BitVec.toNat_setWidth, Nat.shiftRight_eq_div_pow'
# the recipe of the tool's tutorial, step 6: unfold, split the cases, pass to numbers, omega; then grind; bv_decide only in the second mode
CLOSE = ['(simp_all (config := {{ decide := true }}) [{d}]; done)',
         "((try simp only [{d}] at *); (repeat' split) <;> (try simp_all [{n}]) <;> omega)", "((try simp [{d}] at *); (repeat' split) <;> (try simp_all [{n}]) <;> omega)",
         '((try simp only [{d}] at *); grind)', '((try simp [{d}] at *); grind)',
         '((try simp only [{d}] at *); bv_decide (config := {{ timeout := 20 }}))', '((try simp [{d}] at *); bv_decide (config := {{ timeout := 20 }}))']
def statement(fid):
    c, rep = contract(fid), json.loads((WORK / fid / 'prove_report.json').read_text())['functions'][0]; N = f'C{fid}'; idx = rep['function']
    base, size = replay.heap(fid); mod = '\n'.join(p.read_text() for p in sorted((WORK / fid / 'cert').rglob('*.lean'))); ps, args, sc, rg, h, dis = [], [], [], [], [], []
    for k, p in enumerate(c['params']):
        if p['kind'] == 'region': rg.append((f'r{k}', p['mode'])); ps.append(f'(p{k} : BitVec 32) (r{k} : List (BitVec 8))'); args.append(f'.i32 p{k}'); h += [f'(hb{k} : Goal.bytesAt mem p{k}.toNat r{k}.length = r{k})', f'(ha{k} : {base} ≤ p{k}.toNat ∧ p{k}.toNat + r{k}.length ≤ mem.size)']
        else:
            n = 8 * WIDTH[p['kind']]; sc.append(f's{k}'); ps.append(f'(s{k} : BitVec 64)')
            args.append(f'.i64 s{k}' if n == 64 else f".i32 ((s{k}.setWidth {n}).{'signExtend' if p['kind'][0] == 'i' else 'setWidth'} 32)")
    rs = [k for k, p in enumerate(c['params']) if p['kind'] == 'region']
    dis = [f'(hd{a}_{b} : p{a}.toNat + r{a}.length ≤ p{b}.toNat ∨ p{b}.toNat + r{b}.length ≤ p{a}.toNat)' for i, a in enumerate(rs) for b in rs[i + 1:]]
    inp = f"⟨[{', '.join(sc)}], [{', '.join(r for r, _ in rg)}]⟩"; out = ', '.join(f'Goal.bytesAt st.mem p{k}.toNat r{k}.length' for k in rs)
    frame = ' ∧ '.join([f'(∀ a, {base} ≤ a → ' + ''.join(f'(a < p{k}.toNat ∨ p{k}.toNat + r{k}.length ≤ a) → ' for k in rs) + 'st.mem.bytes.get! a = mem.bytes.get! a)', 'st.mem.size = mem.size', f'st.globals = [.i32 {base}#32]', 'st.world = w'])
    if not rs: frame = f'st = ⟨mem, [.i32 {base}#32], w⟩'
    width = 8 * WIDTH[c['returns']]; data = f'(hdata : ∀ a, 1024 ≤ a → a < {base - 65536} → mem.bytes.get! a = ({N}.module.initStore ()).mem.bytes.get! a)' if base > 65536 + 1040 or 'datas := [⟨' in mod else ''
    st = f'''theorem contract {{σ : Type}} (host : Host σ) (mem : Mem) (w : World σ) {' '.join(ps)} (hsize : {size} ≤ mem.size) {data}
    {' '.join(h + dis)}
    (hpre : {fid}.contract.pre {inp} = true) :
    ∃ m, decode {N}.bytes = some m ∧ ∃ fuel, Goal.Meets (invoke host fuel m {idx} [{', '.join(args)}] ⟨mem, [.i32 {base}#32], w⟩)
      (fun vs st => {frame} ∧ {fid}.contract.post {inp} ⟨Goal.ret {width} vs, [{out}]⟩ = true) := by
  have e : ∀ (fuel : Nat) (mem : Mem) (g : BitVec 32) {' '.join(f'(x{i} : BitVec {64 if a.startswith(".i64") else 32})' for i, a in enumerate(args))}, invoke host fuel {N}.module {idx} [{', '.join(a.split(' ', 1)[0] + f' x{i}' for i, a in enumerate(args))}] ⟨mem, [.i32 g], w⟩ = {N}.f{idx} host fuel mem w g {' '.join(f'x{i}' for i in range(len(args)))} := by intros; rfl
  refine ⟨{N}.module, {N}.decode_eq, {rep['fuel'] or 8}, ?_⟩
  rw [e]; clear e
'''
    eqs = [f'{N}.f{idx}.sx'] if f'w2l_summary f{idx}.sx' in mod and rep.get('tree') else [f'{N}.{e}' for e in dict.fromkeys(re.findall(r'theorem (f\d+\.(?:eq_succ|n\d+\.eq(?:_succ)?)) ', mod))]
    names = [f'{fid}.{x}' for x in re.findall(r'^(?:def|abbrev) (\w+)', (COHORT / 'contracts/dev' / fid / 'Contract.lean').read_text(), re.M)]
    d = ', '.join(names + ['Goal.Meets', 'Goal.ret', 'Goal.bytesAt', 'w2l_bv', 'I32.ofBool', 'I32.isZero', 'Bool.cond_eq_ite'])
    st += f'  (rw [{eqs[0]}] <;> try first | assumption | omega)\n' if len(eqs) == 1 else f"  simp (config := {{ failIfUnchanged := false }}) only [{', '.join(eqs)}, w2l_call, ↓reduceIte]\n"
    st += f"  all_goals (try simp only [Bool.cond_eq_ite])\n  all_goals (repeat' split)\n"
    return f'import {N}{".Prove" if (WORK / fid / "cert" / N / "Prove.olean").exists() else ""}\nimport Contracts.{fid}\nimport Goal\nimport Std.Tactic.BVDecide\nopen Wasm2Lean\nset_option maxRecDepth 100000\nset_option maxHeartbeats 1000000\nset_option linter.all false\n', st, d
def run(fid, text, left):
    p = WORK / fid / 'Contract_proof.lean'; p.write_text(text); t = time.time()
    try: r = sp.run([LEAN / 'lean', '-M', '3000', p], capture_output=True, text=True, timeout=max(1, left), env=dict(os.environ, LEAN_PATH=f"{LIB}:{WORK / fid / 'cert'}", LEAN_NUM_THREADS='1'))
    except sp.TimeoutExpired: return 'time limit', []
    o = r.stdout + r.stderr; (WORK / fid / 'contract.log').write_text(o); m = re.search(r"'contract' (?:depends on axioms: \[(.*?)\]|does not)", o, re.S)
    ax = {a.strip() for a in (m[1] or '').replace('\n', ' ').split(',') if a.strip()} if m else {'?'}
    if r.returncode or 'sorryAx' in ax or not m: return re.sub(r'\s+', ' ', next((l for l in o.split('\n') if 'error' in l), 'no theorem'))[:300], sorted(ax)
    return ('proved' if ax <= STD else 'native'), sorted(ax)
def one(fid):
    P = json.loads((WORK / fid / 'prove.json').read_text()); f = WORK / fid / 'prove_report.json'
    if not f.exists(): r = {'status': 'no summary', 'why': 'the prover stopped at the 5 minute limit'}
    elif json.loads(f.read_text())['functions'][0]['kind'] != 'loop-free':
        r = {'status': 'not attempted by the tool', 'why': ' '.join(next((l.split('`: ', 1)[-1] for l in P['lines'] if 'terminates' in l and '`: ' in l), 'loop').split())}
    else:
        t0 = time.time(); head, st, d = statement(fid); r = {}
        for mode, n in (('kernel', 5), ('with bv_decide', 7)):
            s, ax = run(fid, head + st + '  all_goals first\n' + ''.join(f'    | {c.format(d=d, n=NAT)}\n' for c in CLOSE[:n]) + '#print axioms contract\n', 290 - (time.time() - t0)); r[mode] = [s, ax]
            if s in ('proved', 'native', 'time limit'): break
        r = {'status': s, **r, 'seconds': round(time.time() - t0, 1)}
    (WORK / fid / 'contract.json').write_text(json.dumps(r)); return fid, r
if __name__ == '__main__':
    ids = sys.argv[1:] or [f['id'] for f in functions()]
    with cf.ThreadPoolExecutor(2) as ex:
        for fid, r in ex.map(one, ids): print(fid, json.dumps(r)[:900], flush=True)
