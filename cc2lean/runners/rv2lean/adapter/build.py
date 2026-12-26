"""Build the 50 images with clang 18 / rustc and the RV32 flags of kit/check.py. Writes manifest.json."""
import json, re, subprocess as sp, sys
from common import *
CLANG, LLD, RT = '/usr/bin/clang-18', '/usr/bin/ld.lld-18', 'riscv32imc-unknown-none-elf'
def run(c):
    r = sp.run([str(x) for x in c], capture_output=True, text=True)
    if r.returncode: raise RuntimeError((r.stderr or r.stdout)[-1500:])
    return r.stdout
rlib, = (pathlib.Path(run(['rustc', '--print', 'sysroot']).strip()) / 'lib/rustlib' / RT / 'lib').glob('libcompiler_builtins-*.rlib')
rd = run([CLANG, '-print-resource-dir']).strip() + '/include'
def build(f):
    fid = f['id']; d = D / 'contracts/dev' / fid; c = contract(fid); o = WORK / fid; o.mkdir(parents=True, exist_ok=True)
    sym, elf = f'cc2lean_{fid}', o / 'image.elf'
    if (d / 'shim.rs').exists():
        shim = d / 'shim.rs'; shown = ['--edition=2021', '--crate-type=staticlib', '-Cpanic=abort', '-Copt-level=s', '--target', RT, '-Awarnings']
        run(['rustc', *shown, f'--remap-path-prefix={d}=/contract', shim, '-o', o / 'shim.a']); inputs = [o / 'shim.a']
    else:
        shim = d / 'shim.c'; tgt = ['--target=riscv32-unknown-elf', '-march=rv32imc', '-mabi=ilp32']
        inc = ['-I' + str(d / x[2:] if x.startswith('@/') else (SRC / f['project'] / x).resolve()) for x in c.get('include', [])]
        defs = ['-D' + x for x in c.get('defines', [])]
        base = ['-std=gnu11', '-ffreestanding', '-nostdinc', '-isystem', D / 'kit/support/include', '-isystem', rd, '-DNDEBUG', *defs, *inc, '-w']
        for s, t in ((shim, 'shim.o'), (D / 'kit/support/support.c', 'support.o')): run([CLANG, '-Os', '-fno-builtin', *tgt, *base, '-c', s, '-o', o / t])
        inputs = [o / 'shim.o', o / 'support.o', rlib]; shown = ['-Os', '-fno-builtin', *tgt, '-std=gnu11', '-ffreestanding', '-nostdinc', '-DNDEBUG', *defs, '-w']
    link = [LLD, '-m', 'elf32lriscv', '-static', '--gc-sections', '--build-id=none', '--error-limit=0', '-T', A / 'image.ld', '-e', sym, '-u', sym, *inputs, '-o', elf]
    r = sp.run([str(x) for x in link], capture_output=True, text=True); absent = sorted(set(re.findall(r'undefined symbol: (\S+)', r.stderr)))
    if r.returncode and not absent: raise RuntimeError(r.stderr[-1500:])
    if absent: run([*link, *[f'--defsym={x}={ABSENT:#x}' for x in absent]])
    # RV2Lean imports one dense span of RV32IMC code. Link again with the reachable functions next to each other, functions
    # without calls last. This moves whole input sections only: C files are one section each under the frozen flags.
    from importer import Elf
    e = Elf(elf); fs, _ = e.closure()
    order = [fs[a] for a in sorted(fs, key=lambda a: (not e.calls[a], a)) if a != e.entry]
    (o / 'order.txt').write_text('\n'.join([sym, *order]) + '\n')
    run([*link, *[f'--defsym={x}={ABSENT:#x}' for x in absent], f'--symbol-ordering-file={o / "order.txt"}', '--no-warn-symbol-ordering'])
    return {'lang': f['lang'], 'flags': shown, 'elf_sha256': sha(elf), 'absent_symbols': absent, 'source_sha256': f['source_sha256'], 'shim_sha256': sha(shim),
            'contract_sha256': sha(d / 'Contract.lean'), 'samples_sha256': sha(D / 'samples' / f'{fid}.bin')}
if __name__ == '__main__':
    ids = sys.argv[1:]; m = {}
    for f in FUNCS:
        if ids and f['id'] not in ids: continue
        try: m[f['id']] = build(f)
        except RuntimeError as e: m[f['id']] = {'error': str(e)}; print(f['id'], 'FAILED', e)
    print(sum('elf_sha256' in x for x in m.values()), 'of', len(m), 'built')
    if not ids:
        (RV / 'manifest.json').write_text(json.dumps({'cohort': 'cc2lean-shared-v1', 'side': 'development', 'clang': run([CLANG, '--version']).split('\n')[0],
          'lld': run([LLD, '--version']).strip(), 'rustc': run(['rustc', '-V']).strip(), 'runtime_sha256': sha(rlib), 'support_sha256': sha(D / 'kit/support/support.c'),
          'layout_sha256': sha(A / 'image.ld'), 'images': m}, indent=1) + '\n')
