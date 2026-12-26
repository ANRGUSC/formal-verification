#!/usr/bin/env python3
"""Collect the row into wasm2lean-wasm-dev.json and check it with the hub's own make_scorecard.py on a scratch copy."""
import collections, re, shutil, subprocess as sp, tempfile
from common import *
con = json.loads((ROW / 'contradicted.json').read_text()); fm = json.loads((ROW / 'forms.json').read_text()); F = {}
def cause(r):
    if r['status'] == 'not attempted by the tool': return "not attempted: the entry or a callee has a loop, and the tool's functional summaries cover loop-free code only"
    if r['status'] == 'no summary': return 'the prover gave no summary within 5 minutes'
    ks = [r[k][0] for k in ('kernel', 'with bv_decide') if k in r]
    if any('kernel) excessive' in k for k in ks): return 'summary derived, but the kernel ran out of memory on the arithmetic step to the contract'
    if ks[-1] == 'native': return 'closed only by bv_decide, whose native evaluation does not count'
    if 'time limit' in ks: return 'the step from the summary to the contract hit the time limit'
    assert all('error' in k for k in ks) and not any('does not exist' in k or 'unknown' in k for k in ks), ks
    return 'summary or equations derived, but the fixed script (simp, omega, grind) did not close the step to the contract'
for f in functions():
    i = f['id']; d = WORK / i; J = lambda n: json.loads((d / n).read_text()); im, bi, re_, co, ck = J('import.json'), J('bind.json'), J('replay.json'), J('contract.json'), J('check.json')
    ok = im['certified'] and bi['bound'] and re_['runs'] and ck['n_imported_funcs'] == 0 and ck['input_identity']['raw_sha256'] == bi['wasm_sha256'] == json.loads(MAN.read_text())['modules'][i]['wasm_sha256'] and im['seconds'] <= 300 and im['peak_mb'] <= 6144
    x = {'import': bool(ok), 'agree': re_['agree'] if ok else 0, 'admitted': 0}
    if con.get(i, {}).get('contradicted'): x.update(label='contradicted', cause='the original code breaks its documentation on an intended input, confirmed in V8 and in the model')
    elif co['status'] == 'proved': x.update(label='unconditional', cause='', admitted=200)
    else: x.update(label='inconclusive', cause=cause(co))
    F[i] = x
commit = sp.run(['git', '-C', TOOL, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
R = {'scorecard': 1, 'tool': 'Wasm2Lean', 'profile': 'Wasm core 1.0', 'side': 'development', 'commit': commit, 'command': 'sh adapter/reproduce.sh', 'evidence': f'https://github.com/ANRGUSC/wasm2lean/tree/{commit}',
     'forms': {k: fm[k] for k in ('total', 'modelled', 'validated')}, 'functions': F}
out = ROW / 'wasm2lean-wasm-dev.json'; out.write_text(json.dumps(R, indent=1) + '\n')
t = pathlib.Path(tempfile.mkdtemp()) / 'cc2lean'; shutil.copytree(pathlib.Path(__file__).resolve().parents[3] if (pathlib.Path(__file__).resolve().parents[3] / 'make_scorecard.py').exists() else '/home/claude/formal-verification/cc2lean', t); shutil.copy(out, t / 'results'); r = sp.run(['python3', t / 'make_scorecard.py'], capture_output=True, text=True)
print('\n'.join(l for l in (r.stdout + r.stderr).split('\n') if 'Wasm2Lean' in l or r.returncode)); print(collections.Counter((x['label'], x['cause']) for x in F.values()))
print({'import seconds max': max(json.loads((WORK / i / 'import.json').read_text())['seconds'] for i in F), 'peak MB max': max(json.loads((WORK / i / 'import.json').read_text())['peak_mb'] for i in F)})
