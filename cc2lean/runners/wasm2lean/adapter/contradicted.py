#!/usr/bin/env python3
"""Label Contradicted: inputs that the frozen contract notes name as intended, where the original code breaks its documentation.
Each is run in V8 and in the model; it counts only if both agree, the contract's pre accepts it and post refuses the outcome."""
from replay import *
z = bytes; h = bytes.fromhex
CASES = {'D12': ([8, 0, 1], [h('A161618221') + h('19012C'), b'a\0', z(20)]), 'D13': ([5, 1, 0], [h('99FFFE6161'), z(16)]),
         'D14': ([15, 0, 2, 1], [h('BF01053BFFFFFFFFFFFFFFFF000207FF'), z(12)]), 'D15': ([0, 0, 0, 0, 1, 0, 12, 0, 0, 1, 0, 0], [b'', z(250), z(23)]), 'D35': ([1, 2**31], [z(24)])}
res = {}
for fid, (sc, rg) in CASES.items():
    if fid in ('D12', 'D13', 'D14'): sc[0] = len(rg[0])
    out = WORK / fid; c = out / 'contradiction.txt'; wasm = out / f'{fid}.wasm'; c.write_text(lines(fid, [(sc, rg)])[0] + '\n')
    a = sp.run(['node', HERE / 'node_ref.mjs', wasm, f'cc2lean_{fid}', c], capture_output=True, text=True).stdout.strip('\n'); b = sp.run([HERE / 'lean/.lake/build/bin/replay', fid, wasm, c, 'direct'], capture_output=True, text=True).stdout.strip('\n')
    res[fid] = {'scalars': sc, 'regions': [r.hex() for r in rg], 'reference_and_model_agree': a == b.rsplit('|', 1)[0], 'contract': b.rsplit('|', 1)[-1], 'contradicted': a == b.rsplit('|', 1)[0] and b.endswith('|pre nopost')}; print(fid, res[fid], a[:150])
(ROW / 'contradicted.json').write_text(json.dumps(res, indent=1) + '\n')
