"""Measure 3: the certified lifted function against Unicorn on the 200 frozen samples: exit, PC, all registers, all of RAM."""
import collections, concurrent.futures as cf, json, os, shutil, subprocess as sp, sys, time
from common import *; from importer import Elf; from calls import *
GEN = WORK / 'lean'; (GEN / 'Contracts').mkdir(parents=True, exist_ok=True)
P = dict(env(), LEAN_PATH=f'{TOOL}/.lake/build/lib/lean:{A}/lean/.lake/build/lib/lean:{GEN}')
def lean(*c, left): return sp.run([str(x) for x in c], capture_output=True, text=True, env=P, timeout=max(1, left))
def one(i):
    t0 = time.time(); left = lambda: 300 - time.time() + t0; row = {'agree': 0, 'contract': 0}; why = collections.Counter()
    try:
        e = Elf(WORK / i / 'image.elf'); m = GEN / f'S{i}.lean'; shutil.copyfile(TOOL / f'Cohort/S{i}.lean', m)
        assert f'ELF SHA-256 {sha(e.raw)}' in m.read_text(), 'module is for another file'
        # the imported bytes are the bytes of the file (the tool's text list, parsed back)
        import re
        T = m.read_text(); base = int(re.search(r'base := (0x[0-9a-f]+)', T)[1], 16); txt = T[T.index('text := ['):T.index('def blocks')]
        got = bytes(int(x, 16) for x in re.findall(r'0x([0-9a-f]{2})\b', txt)); assert got == e.code(base, len(got)), 'bytes differ from the file'
        row['imported_bytes'] = len(got)
        r = lean('lean', '-o', m.with_suffix('.olean'), m, left=left()); assert not r.returncode, 'module: ' + (r.stdout + r.stderr)[:300]
        k = GEN / f'Contracts/{i}.lean'; shutil.copyfile(D / 'contracts/dev' / i / 'Contract.lean', k)
        r = lean('lean', '-o', k.with_suffix('.olean'), k, left=left()); assert not r.returncode, 'contract: ' + (r.stdout + r.stderr)[:300]
        c = contract(i); ps = c['params']; cs = [Call(i, n, ps, s) for n, s in enumerate(samples(i, ps))]; R = Reference(e.segs, e.entry)
        (WORK / i / 'base.bin').write_bytes(R.base); j = lambda xs: ','.join(xs) or '-'
        (WORK / i / 'cases.txt').write_text('\n'.join(' '.join([f'{RET:x}', f"{WIDTH[c['returns']]:x}", j(f'{x:x}' for x in q.regs), q.stack.hex() or '-', j(f'{x:x}' for x in q.scalars),
            j(f'{x:x}' for x in q.addr), j(r.hex() or '.' for r in q.regions)]) for q in cs) + '\n')
        r = lean(A / 'lean/.lake/build/bin/replay', f'S{i}', f'S{i}', f'Contracts.{i}', f'{i}.contract', WORK / i / 'base.bin', WORK / i / 'cases.txt', left=left())
        out = r.stdout.split('\n')[:-1]; assert len(out) == 200, f'replay stopped after {len(out)}: {r.stderr[:300]}'
        for q, l in zip(cs, out):
            x, n, pc, regs, size, diff, pre, post = l.split('|'); ux, ur, um = R.run(q); mem = bytearray(R.memory(q))
            for d in filter(None, diff.split(',')): a, v = map(int, d.split(':')); mem[a] = v
            bad = [w for w, b_ in (('exit', x != ux), ('pc', int(pc) != RET), ('registers', list(map(int, regs.split(','))) != ur), ('memory', bytes(mem) != um)) if b_]
            if bad: why[f"{' and '.join(bad)}: reference {ux}, model {x}"] += 1
            else: row['agree'] += 1
            row['contract'] += pre == 'true' and post == 'true'; row['max_steps'] = max(row.get('max_steps', 0), int(n))
    except sp.TimeoutExpired: why['time limit of 300 s'] += 200; row['agree'] = 0
    except AssertionError as x: why[str(x)] += 200
    if why: row['causes'] = dict(why)
    row['seconds'] = round(time.time() - t0, 1); return row
if __name__ == '__main__':
    imp = json.loads((RV / 'import-state.json').read_text()); ids = sys.argv[1:] or [i for i in sorted(imp) if imp[i]['ok']]
    p = RV / 'agree.json'; res = json.loads(p.read_text()) if p.exists() else {}
    with cf.ThreadPoolExecutor(2) as ex:
        for i, r in zip(ids, ex.map(one, ids)): res[i] = r; print(i, r, flush=True); p.write_text(json.dumps(res, indent=1, sort_keys=True))
