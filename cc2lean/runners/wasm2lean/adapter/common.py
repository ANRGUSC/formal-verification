"""Paths and frozen facts shared by the Wasm row's scripts."""
import hashlib, json, os, pathlib, struct
HERE = pathlib.Path(__file__).resolve().parent; ROW = HERE.parent; ROWS = ROW.parent
COHORT = pathlib.Path(os.environ.get('CC2LEAN_COHORT', ROWS / 'dev-v1')); SRC = pathlib.Path(os.environ.get('CC2LEAN_SRC', ROW / 'src'))
TOOL = pathlib.Path(os.environ.get('WASM2LEAN', ROWS / 'wasm2lean')); LEAN = pathlib.Path(os.environ.get('LEAN_BIN', '/home/claude/tools/lean-4.37.1-linux/bin'))
WORK = ROW / 'build'; MAN = ROW / 'manifest.json'
WIDTH = {'u8': 1, 'u16': 2, 'u32': 4, 'u64': 8, 'i8': 1, 'i16': 2, 'i32': 4, 'i64': 8, 'void': 0}
def functions(): return json.loads((COHORT / 'dev.json').read_text())['functions']
def contract(fid): return json.loads((COHORT / 'contracts/dev' / fid / 'contract.json').read_text())
def sha(x): return hashlib.sha256(x.read_bytes() if isinstance(x, pathlib.Path) else x).hexdigest()
def samples(fid, params):
    data, off, out = (COHORT / 'samples' / f'{fid}.bin').read_bytes(), 0, []
    ns = sum(p['kind'] != 'region' for p in params); nr = len(params) - ns
    while off < len(data):
        sc = list(struct.unpack_from(f'<{ns}Q', data, off)); off += 8 * ns; rg = []
        for _ in range(nr):
            n, = struct.unpack_from('<I', data, off); off += 4; rg.append(data[off:off + n]); off += n
        out.append((sc, rg))
    assert off == len(data) and len(out) == 200, fid
    return out
