#!/usr/bin/env python3
"""Measure 1: every opcode of Wasm core 1.0 in a small module, at least 64 distinct calls each with edge cases,
in V8 and in the tool's reference semantics (both of its interpreters). Result bits, traps, memory and size are compared."""
import json, random, struct, subprocess as sp
from common import *
FORMS = json.loads((ROWS / 'profiles/wasm-core-1.json').read_text())['forms']; OP = {f['mnemonic']: int(f['opcode'], 16) for f in FORMS}
OUT = ROW / 'forms'; OUT.mkdir(exist_ok=True); R = random.Random('cc2lean-wasm-forms-1')
T = {'i32': 0x7f, 'i64': 0x7e, 'f32': 0x7d, 'f64': 0x7c}
def u(n):
    o = bytearray()
    while True:
        b = n & 127; n >>= 7; o.append(b | (128 if n else 0))
        if not n: return bytes(o)
def s(n):
    o = bytearray()
    while True:
        b = n & 127; n >>= 7; done = (n == 0 and not b & 64) or (n == -1 and b & 64); o.append(b if done else b | 128)
        if done: return bytes(o)
def sg(v, n): return v - 2**n if v >> (n - 1) else v
def const(t, v): return bytes([OP[t + '.const']]) + (s(sg(v, 32)) if t == 'i32' else s(sg(v, 64)) if t == 'i64' else struct.pack('<I' if t == 'f32' else '<Q', v))
def o(*xs):
    b = b''
    for x in xs: b += bytes([OP[x]]) if isinstance(x, str) else bytes([x]) if isinstance(x, int) else x
    return b
get = lambda i: o('local.get', u(i)); c32 = lambda v: const('i32', v & 0xffffffff)
vec = lambda xs: u(len(xs)) + b''.join(xs); sec = lambda i, b: bytes([i]) + u(len(b)) + b
def module(fns):
    """fns: [(params, results, locals, body)]; exported as f0, f1, ... Function 0 to 3 of the module are callees in the table."""
    base = [(['i32', 'i32'], ['i32'], [], get(0) + get(1) + o('i32.sub')), (['i32', 'i32'], ['i32'], [], get(0) + get(1) + o('i32.div_u')),
            (['i64'], ['i64'], [], get(0) + const('i64', 3) + o('i64.mul')), ([], [], [], c32(8) + c32(77) + o('i32.store', u(2), u(0)))]
    fs = base + fns; ty = [b'\x60' + vec([bytes([T[p]]) for p in f[0]]) + vec([bytes([T[p]]) for p in f[1]]) for f in fs]
    code = []
    for _, _, loc, body in fs: b = vec([b'\x01' + bytes([T[l]]) for l in loc]) + body + b'\x0b'; code.append(u(len(b)) + b)
    ex = [vec([b'mem'[i:i+1] for i in range(3)]) + b'\x02\x00'] + [u(len(f'f{i}')) + f'f{i}'.encode() + b'\x00' + u(i + 4) for i in range(len(fns))]
    data = bytes((i * 73 + 41 ^ i >> 3) & 255 for i in range(256))
    gl = [bytes([T[t]]) + b'\x01' + const(t, v) + b'\x0b' for t, v in (('i32', 5), ('i64', 6), ('f32', 0x3f800000), ('f64', 0x3ff0000000000000))]
    return b'\0asm\1\0\0\0' + sec(1, vec(ty)) + sec(3, vec([u(i) for i in range(len(fs))])) + sec(4, b'\x01\x70\x00\x06') + sec(5, b'\x01\x01\x01\x03') + sec(6, vec(gl)) + \
        sec(7, vec(ex)) + sec(9, b'\x01\x00' + c32(0) + b'\x0b' + vec([u(i) for i in range(4)])) + sec(10, vec(code)) + sec(11, b'\x01\x00' + c32(0) + b'\x0b' + u(256) + data) + \
        sec(11, b'\x01\x00')[:0]
E32 = [0, 1, 2, 31, 32, 33, 0x7f, 0x80, 0xff, 0x7fff, 0x8000, 0xffff, 0x10000, 0x7fffffff, 0x80000000, 0x80000001, 0xfffffffe, 0xffffffff]
E64 = E32 + [63, 64, 65, 2**32, 2**63 - 1, 2**63, 2**63 + 1, 2**64 - 2, 2**64 - 1]
F = lambda x: struct.unpack('<I', struct.pack('<f', x))[0]; D = lambda x: struct.unpack('<Q', struct.pack('<d', x))[0]
nums = [0.0, 1.0, 0.5, 1.5, 2.5, 3.5, 0.49999997, 1e10, 2147483647.0, 2147483648.0, 4294967295.0, 4294967296.0, 9223372036854775808.0, 18446744073709551616.0, 1e-30, 8388609.0, 16777217.0, 3.7]
EF32 = [F(x) for x in nums] + [F(-x) for x in nums] + [0x7f800000, 0xff800000, 0x7fc00000, 0xffc00000, 0x7fc12345, 0x7fa00001, 1, 0x7fffff, 0x800000, 0x7f7fffff, 0x80000001, 0xbf7fffff, 0x4effffff, 0x5effffff]
EF64 = [D(x) for x in nums] + [D(-x) for x in nums] + [0x7ff << 52, 0xfff << 52, 0x7ff8 << 48, 0xfff8 << 48, 0x7ff8123456789abc, 0x7ff4000000000001, 1, 2**52 - 1, 2**52, 0x7fefffffffffffff, 2**63 + 1,
    D(2147483647.9), D(-2147483648.9), D(4294967295.9), D(-0.9), D(9007199254740993.0), 0x380fffffffffffff, 0x47efffffefffffff, 0x47effffff0000000, 0x36a0000000000000]
EDGE = {'i32': E32, 'i64': E64, 'f32': EF32, 'f64': EF64}; W = {'i32': 32, 'i64': 64, 'f32': 32, 'f64': 64}; asi = {'i32': 'i32', 'i64': 'i64', 'f32': 'i32', 'f64': 'i64'}
def rnd(t):
    if t[0] == 'f' and R.random() < .7: return (F if t == 'f32' else D)(R.choice([R.uniform(-1e3, 1e3), R.uniform(-3e9, 3e9), R.gauss(0, 1), R.uniform(-1e19, 1e19)]))
    return R.getrandbits(R.choice([8, 16, W[t]]) if t[0] == 'i' else W[t])
def load(t): return b'' if t[0] == 'i' else o(t + '.reinterpret_' + asi[t])
def back(t): return b'' if t[0] == 'i' else o(asi[t] + '.reinterpret_' + t)
def uniq(xs): return list(dict.fromkeys(xs))
def pure(m, ps, r):
    """params as integers, reinterpreted next to the instruction, so that NaN bits are seen."""
    body = b''.join(get(i) + load(t) for i, t in enumerate(ps)) + o(m) + back(r); V = []
    if len(ps) == 1: V = [(x,) for x in EDGE[ps[0]]]
    else: E_ = EDGE[ps[0]]; V = R.sample([(x, y) for x in E_ for y in E_], 180) + [(x, x) for x in E_]
    V = uniq(V + [tuple(rnd(t) for t in ps) for _ in range(100)]); f = ([asi[t] for t in ps], [asi[r]], [], body)
    return [f], [(0, v) for v in V]
def types(m):
    t, n = m.split('.'); 
    for sep in ('_i32', '_i64', '_f32', '_f64'):
        if sep in n: return [sep[1:]], t
    if n == 'eqz': return [t], 'i32'
    if n in ('clz', 'ctz', 'popcnt', 'abs', 'neg', 'ceil', 'floor', 'trunc', 'nearest', 'sqrt'): return [t], t
    if n.split('_')[0] in ('eq', 'ne', 'lt', 'gt', 'le', 'ge'): return [t, t], 'i32'
    return [t, t], t
A = [0, 1, 2, 3, 7, 8, 100, 65520, 65527, 65528, 65529, 65531, 65532, 65533, 65534, 65535, 65536, 0x7fffffff, 0x80000000, 0xfffffff0, 0xffffffff]
def cases(f):
    m, g = f['mnemonic'], f['group']
    if g in ('comparison', 'arithmetic', 'conversion'): return pure(m, *types(m))
    if g == 'constant':
        t = m[:3]; vs = uniq(EDGE[t] + [rnd(t) for _ in range(90)]); return [([], [asi[t]], [], const(t, v) + back(t)) for v in vs], [(i, ()) for i in range(len(vs))]
    if m == 'memory.size': return [(['i32'], ['i32'], [], get(0) + o('memory.grow', 0, 'drop', 'memory.size', 0))], [(0, (x,)) for x in uniq(E32 + [3, 4, 5] + [rnd('i32') for _ in range(90)])]
    if m == 'memory.grow': return [(['i32', 'i32'], ['i32'], [], get(0) + o('memory.grow', 0) + get(1) + o('memory.grow', 0) + c32(1000) + o('i32.mul', 'i32.add'))], [(0, v) for v in uniq([(x, y) for x in (0, 1, 2, 3, 65535, 65536, 2**32 - 1) for y in (0, 1, 2, 3, 65536)] + [(rnd('i32'), R.randrange(4)) for _ in range(60)])]
    if g == 'memory':
        t = m[:3]; al = 0; fs, V = [], []
        for off in (0, 1, 7, 65535, 2**32 - 1):
            if 'load' in m: fs.append((['i32'], [asi[t]], [], get(0) + o(m, u(al), u(off)) + back(t)))
            else: fs.append((['i32', asi[t]], [], [], get(0) + get(1) + load(t) + o(m, u(al), u(off))))
            for a in A + [R.randrange(256) for _ in range(20)]: V.append((len(fs) - 1, (a,) if 'load' in m else (a, rnd(t) if R.random() < .5 else R.choice(EDGE[t]))))
        return fs, uniq(V)
    two = uniq([(x, y) for x in range(-1, 9) for y in range(10)] + [(rnd('i32'), rnd('i32')) for _ in range(40)]); two = [(x & 0xffffffff, y) for x, y in two]; V = [(0, v) for v in two]
    I = 0x7f; P = ['i32', 'i32']; add, sub, mul = o('i32.add'), o('i32.sub'), o('i32.mul'); k = c32
    if m in ('local.get', 'local.set', 'local.tee', 'global.get', 'global.set', 'drop', 'select'):
        fs, V = [], []
        for t in T:
            a, b = get(0) + load(t), get(1) + load(t); p = [asi[t]] * 2; g_ = u(list(T).index(t)); r = [asi[t]]
            body = {'local.get': o(a, 'local.set', u(2), b, 'local.set', u(3), 'local.get', u(2)), 'local.set': o(a, 'local.set', u(2), b, 'local.set', u(2), 'local.get', u(2)),
                    'local.tee': o(a, 'local.set', u(3), b, 'local.tee', u(2), 'drop', 'local.get', u(2)), 'global.get': o(a, 'global.set', g_, 'global.get', g_), 'global.set': o('global.get', g_, a, 'global.set', g_, 'drop', 'global.get', g_),
                    'drop': o(a, b, 'drop'), 'select': o(a, b, get(2), 'select')}[m] + back(t)
            fs.append((p + (['i32'] if m == 'select' else []), r, [] if m == 'select' else [t, t], body))
            for _ in range(40):
                v = (R.choice(EDGE[t]), rnd(t)); V.append((len(fs) - 1, v + ((R.choice([0, 1, 2, 2**31, 2**32 - 1, 0]),) if m == 'select' else ())))
        return fs, uniq(V)
    body = {
        'unreachable': o(get(0), 'if', 0x40, 'unreachable', 'end', get(1)), 'nop': o('nop', get(0), 'nop', get(1), 'nop', add),
        'block': o('block', I, get(0), k(5), mul, 'end', get(1), add), 'end': o('block', I, get(0), 'end', get(1), 'i32.eq', 'if', I, k(3), 'else', get(1), 'end'),
        'loop': o(get(0), k(15), 'i32.and', 'local.set', u(2), 'loop', 0x40, get(3), get(1), add, get(2), mul, 'local.set', u(3), get(2), k(1), sub, 'local.tee', u(2), k(0), 'i32.gt_s', 'br_if', u(0), 'end', get(3)),
        'if': o(get(0), get(1), 'i32.lt_s', 'if', 0x40, get(0), k(9), add, 'local.set', u(3), 'end', get(3)), 'else': o(get(0), get(1), 'i32.gt_u', 'if', I, get(0), 'else', get(1), k(100), add, 'end'),
        'br': o('block', I, 'block', I, get(0), 'if', 0x40, get(1), 'br', u(2), 'end', k(7), get(0), 'br', u(0), 'end', k(1), add, 'end'),
        'br_if': o('block', I, get(1), get(0), 'br_if', u(0), k(50), add, 'end'),
        'br_table': o('block', 0x40, 'block', 0x40, 'block', 0x40, 'block', 0x40, get(0), 'br_table', vec([u(2), u(0), u(1), u(1)]), u(3), 'end', k(10), 'return', 'end', k(20), get(1), add, 'return', 'end', k(30), 'return', 'end', k(40)),
        'return': o('block', 0x40, get(0), 'if', 0x40, k(1), get(1), 'return', 'end', 'end', get(0), k(4), sub), 'call': o(get(0), get(1), 'call', u(1), get(1), get(0), 'call', u(0), add, 'call', u(3), k(8), 'i32.load', u(2), u(0), add),
        'call_indirect': o(get(1), k(3), get(0), 'call_indirect', u(0), 0)}[m]
    return [(P, ['i32'], ['i32', 'i32'], body)], V
NODE = r"""import fs from 'node:fs';const [,,w,c]=process.argv;const m=new WebAssembly.Module(fs.readFileSync(w));const f=u=>{let h=2166136261|0;for(let i=0;i<u.length;i++){h^=u[i];h=Math.imul(h,16777619)}return h>>>0};const o=[];
for(const l of fs.readFileSync(c,'utf8').split('\n').filter(x=>x)){const [n,a]=l.split('|');const i=new WebAssembly.Instance(m,{});let r;try{const v=i.exports[n](...a.split(' ').filter(x=>x).map(x=>{const [t,y]=x.split(':');return t=='i64'?BigInt.asIntN(64,BigInt(y)):Number(y)|0}));
const u=new Uint8Array(i.exports.mem.buffer);r='ok '+(v===undefined?'':typeof v=='bigint'?'i64:'+BigInt.asUintN(64,v):'i32:'+(v>>>0))+'|'+f(u)+':'+u.length}catch(e){r=e instanceof WebAssembly.RuntimeError?'trap':'error '+e}o.push(r)}console.log(o.join('\n'))"""
if __name__ == '__main__':
    (OUT / 'ref.mjs').write_text(NODE); res = {}
    for f in FORMS:
        fs, V = cases(f); w, c = OUT / 'm.wasm', OUT / 'c.txt'; w.write_bytes(module(fs)); b = module(fs)
        c.write_text(''.join(f"f{i}|{' '.join(f'{t}:{x}' for t, x in zip(fs[i][0], v))}|\n" for i, v in V))
        ref = sp.run(['node', OUT / 'ref.mjs', w, c], capture_output=True, text=True); A_ = ref.stdout.split('\n')[:-1]; ok = {}
        for k in ('direct', 'cps'):
            B = sp.run([TOOL / 'lean/.lake/build/bin/w2lrun', *(['--cps'] if k == 'cps' else []), w, c], capture_output=True, text=True); L = B.stdout.split('\n')[:-1]
            ok[k] = sum(x == y for x, y in zip(A_, L)) if len(A_) == len(L) == len(V) else 0; bad = next(((v, x, y) for v, x, y in zip(V, A_, L) if x != y), None) or (None if ok[k] else (ref.stderr[:200], B.stderr[:200]))
            if bad: print(f['id'], k, ok[k], 'of', len(V), str(bad)[:400], flush=True)
        res[f['id']] = {'vectors': len(set(V)), **ok, 'traps': sum(x == 'trap' for x in A_), 'modelled': 'unsupported' not in ''.join(L) and len(L) == len(V), 'uses_opcode': bytes([OP[f['mnemonic']]]) in b, 'module_sha256': sha(b)}
    good = [k for k, r in res.items() if r['vectors'] >= 64 and r['direct'] == r['cps'] == r['vectors']]
    (ROW / 'forms.json').write_text(json.dumps({'total': len(FORMS), 'modelled': sum(r['modelled'] for r in res.values()), 'validated': len(good), 'reference': 'Node ' + sp.run(['node', '--version'], capture_output=True, text=True).stdout.strip(), 'forms': res}, indent=1) + '\n')
    print(len(FORMS), 'forms, modelled', sum(r['modelled'] for r in res.values()), 'validated', len(good), 'vectors', sum(r['vectors'] for r in res.values()), 'fewest', min(r['vectors'] for r in res.values()))
