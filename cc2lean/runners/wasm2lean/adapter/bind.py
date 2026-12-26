#!/usr/bin/env python3
"""Measure 2, binding: Lean compares the byte list that the kernel-checked decode theorem speaks about with the file on disk,
and prints the theorem's axioms. Two controls: one changed byte of a module must be noticed by the binding and by the replay."""
import concurrent.futures as cf, os, re, subprocess as sp, sys
from common import *
def lean(fid, wasm):
    N = f'C{fid}'; p = WORK / fid / 'Bind.lean'
    p.write_text(f'import {N}\nexample : Wasm2Lean.decode {N}.bytes = some {N}.module := {N}.decode_eq\n#eval show IO Unit from do\n  let d ← IO.FS.readBinFile "{wasm}"\n  IO.println s!"same {{{N}.bytes == d.toList.map (·.toNat)}}"\n#print axioms {N}.decode_eq\n')
    r = sp.run([LEAN / 'lean', p], capture_output=True, text=True, timeout=300, env=dict(os.environ, LEAN_PATH=f"{TOOL}/lean/.lake/build/lib/lean:{WORK / fid / 'cert'}")); o = r.stdout + r.stderr
    ax = {a.strip() for a in re.search(r'axioms: \[(.*?)\]', o, re.S)[1].replace('\n', ' ').split(',')} if 'axioms: [' in o else set()
    return r.returncode == 0 and 'same true' in o and ax <= {'propext', 'Classical.choice', 'Quot.sound'}, o[:300]
def one(fid):
    ok, o = lean(fid, WORK / fid / f'{fid}.wasm'); (WORK / fid / 'bind.json').write_text(json.dumps({'bound': ok, 'output': None if ok else o, 'wasm_sha256': sha(WORK / fid / f'{fid}.wasm')})); return fid, ok, o
if __name__ == '__main__':
    ids = sys.argv[1:] or [f['id'] for f in functions()]
    with cf.ThreadPoolExecutor(2) as ex:
        for fid, ok, o in ex.map(one, ids):
            if not ok: print(fid, o)
    b = bytearray((WORK / 'D03/D03.wasm').read_bytes()); k = b.index(b'\x41\x14\x49'); b[k + 1] = 0x15; m = ROW / 'control.wasm'; m.write_bytes(b)
    a = sp.run(['node', HERE / 'node_ref.mjs', m, 'cc2lean_D03', WORK / 'D03/cases.txt'], capture_output=True, text=True).stdout.split('\n')[:-1]; c = (WORK / 'D03/model.txt').read_text().split('\n')
    print('controls: binding refuses', not lean('D03', m)[0], '; replay differs on', sum(x != y.rsplit('|', 1)[0] for x, y in zip(a, c)), 'of 200'); one('D03')
    print(sum(json.loads((WORK / i / 'bind.json').read_text())['bound'] for i in ids), 'of', len(ids), 'bound')
