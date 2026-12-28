"""Run the optional abstract frame check with the Z3 shared library."""
import ctypes as c
import ctypes.util
from pathlib import Path


def solve(script):
    z = c.CDLL(ctypes.util.find_library('z3') or 'libz3.so.4')
    def fn(name, ret, *args):
        f = getattr(z,'Z3_'+name)
        f.argtypes, f.restype = args, ret
        return f
    ptr, txt = c.c_void_p, c.c_char_p
    cfg = fn('mk_config',ptr)()
    ctx = fn('mk_context',ptr,ptr)(cfg)
    try:
        version = fn('get_full_version',txt)().decode()
        out = fn('eval_smtlib2_string',txt,ptr,txt)(ctx,script).decode().split()
        return version, out
    finally:
        fn('del_context',None,ptr)(ctx)
        fn('del_config',None,ptr)(cfg)


if __name__ == '__main__':
    version, out = solve(Path(__file__).with_name('frame.smt2').read_bytes())
    print(version,*out)
    if out != ['unsat','sat','sat']:
        raise SystemExit('unexpected frame check')
