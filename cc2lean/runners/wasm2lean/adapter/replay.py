#!/usr/bin/env python3
"""Measure 3 (and the run half of measure 2): 200 frozen calls in V8 and in the tool's semantics; result, exit and all of memory compared."""
import concurrent.futures as cf, json, os, random, subprocess as sp, sys
from common import *
def heap(fid):
    """__heap_base: the stack of wasm-ld lies below it and its pointer starts there. Read with a small parser of our own."""
    b = (WORK / fid / f'{fid}.wasm').read_bytes(); p = 8
    def leb(p, signed=False):
        v = s = 0
        while True:
            x = b[p]; p += 1; v |= (x & 127) << s; s += 7
            if x < 128: return (v - (1 << s) if signed and x & 64 else v), p
    sp0 = data = pages = None; data = 0
    while p < len(b):
        k = b[p]; n, p = leb(p + 1); e = p + n
        if k == 5: _, q = leb(p); q0 = b[q]; pages, _ = leb(q + 1)
        if k == 6:
            c, q = leb(p); assert c >= 1 and b[q] == 0x7f and b[q + 1] == 1 and b[q + 2] == 0x41; sp0, _ = leb(q + 3, True)
        if k == 11:
            c, q = leb(p)
            for _ in range(c):
                fl, q = leb(q); assert fl == 0 and b[q] == 0x41; off, q = leb(q + 1, True); assert b[q] == 11; ln, q = leb(q + 1); data = max(data, off + ln); q += ln
        p = e
    return sp0 or (max(data, 1024) + 65536 + 15) & ~15, pages * 65536
def lines(fid, given=None):
    c = contract(fid); base, size = heap(fid); L = []
    for k, (sc, rg) in enumerate(given or samples(fid, c['params'])):
        rng = random.Random(f'wasm-call:{fid}:{k}'); order = list(range(len(rg))); rng.shuffle(order); addr = [0] * len(rg); a = base + rng.randrange(1, 64)
        for j in order: addr[j] = a; a += len(rg[j]) + rng.randrange(1, 24)
        end = a + 64; assert end <= size, f'{fid}: regions need {end} of {size}'
        buf = bytearray(rng.randbytes(end - base))
        for x, r in zip(addr, rg): buf[x - base:x - base + len(r)] = r
        si, ri, av = iter(sc), iter(addr), []
        for p in c['params']:
            if p['kind'] == 'region': av.append(f'i32:{next(ri)}'); continue
            v, n = next(si), WIDTH[p['kind']]
            if p['kind'][0] == 'i' and n < 4 and v >> (8 * n - 1): v += 2**32 - 2**(8 * n)
            av.append(f"{'i64' if n == 8 else 'i32'}:{v}")
        L.append('|'.join([' '.join(av), str(base), buf.hex(), ' '.join(map(str, sc)), ' '.join(f'{x}:{len(r)}' for x, r in zip(addr, rg)), str(8 * WIDTH[c['returns']])]))
    return L
def one(fid):
    out = WORK / fid; wasm = out / f'{fid}.wasm'; (out / 'cases.txt').write_text('\n'.join(lines(fid)) + '\n'); r = {}
    try:
        ref = sp.run(['node', HERE / 'node_ref.mjs', wasm, f'cc2lean_{fid}', out / 'cases.txt'], capture_output=True, text=True, timeout=300).stdout.split('\n')[:-1]
        mod = sp.run([HERE / 'lean/.lake/build/bin/replay', fid, wasm, out / 'cases.txt', 'direct'], capture_output=True, text=True, timeout=300).stdout.split('\n')[:-1]
    except sp.TimeoutExpired: ref, mod = [], ['time limit']
    (out / 'ref.txt').write_text('\n'.join(ref)); (out / 'model.txt').write_text('\n'.join(mod))
    r['runs'] = len(mod) == 200; pairs = list(zip(ref, [m.rsplit('|', 1)[0] for m in mod])) if len(ref) == len(mod) == 200 else []
    r['agree'] = sum(a == b for a, b in pairs); r['first_difference'] = next(([a[:200], b[:200]] for a, b in pairs if a != b), None if pairs else [ref[:1], mod[:1]])
    r['ref_exits'] = {k: sum(x.startswith(k) for x in ref) for k in ('ok', 'trap', 'error')}; r['pre'] = sum('|pre ' in m for m in mod); r['post'] = sum(m.endswith('pre post') for m in mod)
    (out / 'replay.json').write_text(json.dumps(r)); return fid, r
if __name__ == '__main__':
    ids = sys.argv[1:] or [f['id'] for f in functions()]
    with cf.ThreadPoolExecutor(2) as ex:
        for fid, r in ex.map(one, ids): print(fid, r, flush=True)
