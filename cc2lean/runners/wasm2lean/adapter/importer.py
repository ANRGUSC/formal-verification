#!/usr/bin/env python3
"""Measure 2, first half: the tool certifies the exact bytes of every module; then its own provers run on the entry function.
Writes build/<id>/import.json and prove.json. Two functions at a time, 5 minutes each, one Lean process per function."""
import concurrent.futures as cf, os, re, subprocess as sp, sys, time
from common import *
E = dict(os.environ, LEAN_BIN=str(HERE / 'bin'), REAL_LEAN=str(LEAN), PYTHONPATH=str(TOOL), PATH=f"{LEAN}:{os.environ['PATH']}", LEAN_NUM_THREADS='1')
def tool(out, log, *a, left):
    t = time.time()
    try: r = sp.run([sys.executable, '-m', 'wasm2lean', *map(str, a)], capture_output=True, text=True, env=E, timeout=left, cwd=out); o, rc = r.stdout + r.stderr, r.returncode
    except sp.TimeoutExpired as e: o, rc = (e.stdout or b'').decode() + '\nTIME LIMIT', -1
    (out / log).write_text(o); return rc, o, round(time.time() - t, 1)
def literal(out, fid):
    """The byte list of the generated Lean text, read back without the tool."""
    fs = sorted((out / 'cert').rglob('*.lean')); t = '\n'.join(f.read_text() for f in fs); return t
def one(fid):
    out = WORK / fid; wasm = out / f'{fid}.wasm'; t0 = time.time(); (out / 'cert').mkdir(exist_ok=True)
    rc, o, s = tool(out, 'check.log', 'check', wasm, '--keep-custom', '-n', f'C{fid}', '-d', out / 'cert', '-j', 1, '--timeout', 290, '--report', out / 'check.json', left=300)
    r = {'rc': rc, 'seconds': s, 'certified': rc == 0 and 'RESULT: certified' in o, 'last': o.strip().split('\n')[-1][:300]}
    m = re.search(r'largest process (\d+) MB', o); r['peak_mb'] = int(m[1]) if m else None
    (out / 'import.json').write_text(json.dumps(r)); left = 300 - (time.time() - t0); p = {}
    if r['certified'] and left > 5:
        rc, o, s = tool(out, 'prove.log', 'prove', 'all', f'cc2lean_{fid}', wasm, '-n', f'C{fid}', '-d', out / 'cert', '-j', 1, '--timeout', int(left), '--report', out / 'prove_report.json', left=left)
        p = {'rc': rc, 'seconds': s, 'lines': [l[:300] for l in o.split('\n') if re.match(r'(NOT )?(PROVED|ATTEMPTED|TIME)', l)]}
    (out / 'prove.json').write_text(json.dumps(p)); return fid, r, p
if __name__ == '__main__':
    ids = sys.argv[1:] or [f['id'] for f in functions()]
    with cf.ThreadPoolExecutor(2) as ex:
        for fid, r, p in ex.map(one, ids): print(fid, r, p, flush=True)
