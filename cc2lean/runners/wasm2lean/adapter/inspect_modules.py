"""Untrusted overview of the modules: exports, imports, opcodes outside core 1.0, indirect calls."""
import sys, json, collections; from common import *
sys.path.insert(0, str(TOOL)); from wasm2lean import wasmparse as W, props
P = {f['mnemonic'] for f in json.loads((ROWS / 'profiles/wasm-core-1.json').read_text())['forms']}
for f in functions():
    b = (WORK / f['id'] / f"{f['id']}.wasm").read_bytes(); m = W.parse(b)
    c = collections.Counter(i[0] for _, _, body in m.funcs for i in props.walk(body)); 
    print(f['id'], len(b), 'funcs', len(m.funcs), 'imp', m.imports, 'exp', [e[0] for e in m.exports], 'loops', c['loop'], 'ind', c['call_indirect'], 'ext', {k: v for k, v in c.items() if k not in P}, 'stores', sum(v for k,v in c.items() if 'store' in k), 'mem', m.mems)
