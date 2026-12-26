import hashlib, json, os, pathlib, struct
A = pathlib.Path(__file__).resolve().parent
RV = A.parent
D = RV.parent / 'dev-v1'
SRC = RV / 'src'
TOOL = RV / 'tool'          # clone of the tool at its multi-agent tip, built in place
WORK = RV / 'work'
LEAN = pathlib.Path('/home/claude/tools/lean-4.35.0-linux/bin')
WIDTH = {'u8': 1, 'u16': 2, 'u32': 4, 'u64': 8, 'i8': 1, 'i16': 2, 'i32': 4, 'i64': 8, 'void': 0}
ABSENT = 0x10F00000
FUNCS = json.loads((D / 'dev.json').read_text())['functions']
def contract(f): return json.loads((D / 'contracts/dev' / f / 'contract.json').read_text())
def sha(p): return hashlib.sha256(p.read_bytes() if isinstance(p, pathlib.Path) else p).hexdigest()
def env(): return dict(os.environ, PATH=f'{LEAN}:{os.environ["PATH"]}')
def samples(fid, params):
    data, off, out = (D / 'samples' / f'{fid}.bin').read_bytes(), 0, []
    ns = sum(p['kind'] != 'region' for p in params); nr = len(params) - ns
    while off < len(data):
        sc = list(struct.unpack_from(f'<{ns}Q', data, off)); off += 8 * ns; rg = []
        for _ in range(nr):
            n, = struct.unpack_from('<I', data, off); off += 4; rg.append(data[off:off + n]); off += n
        out.append((sc, rg))
    assert off == len(data) and len(out) == 200
    return out
