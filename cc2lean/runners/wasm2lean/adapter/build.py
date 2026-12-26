#!/usr/bin/env python3
"""Build the cohort shims as one Wasm module each: build.py [ID ...]
Flags are those of the frozen kit (kit/check.py) for Wasm, plus the core 1.0 feature set (mvp).
Exports cc2lean_<id> and the memory. Undefined symbols are a link error, never an import."""
import json, os, pathlib, subprocess as sp, sys
from common import *
def run(cmd):
    r = sp.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode: raise RuntimeError(f'{pathlib.Path(str(cmd[0])).name}: ' + (r.stderr.strip() or r.stdout.strip())[-1500:])
    return r.stdout
def runtime():
    lib = pathlib.Path(run(['rustc', '--print', 'sysroot']).strip()) / 'lib/rustlib/wasm32-unknown-unknown/lib'
    r, = lib.glob('libcompiler_builtins-*.rlib'); return r
def build(f):
    fid = f['id']; d, c, out = COHORT / 'contracts/dev' / fid, contract(fid), WORK / fid
    out.mkdir(parents=True, exist_ok=True); wasm = out / f'{fid}.wasm'; wasm.unlink(missing_ok=True)
    k = COHORT / 'kit'; defs = ['-D' + x for x in c.get('defines', [])]
    if (d / 'shim.rs').exists():
        shim = d / 'shim.rs'
        shown = ['--edition=2021', '--crate-type=staticlib', '-Cpanic=abort', '-Copt-level=s', '--target', 'wasm32-unknown-unknown', '-Awarnings', '-Ctarget-cpu=mvp']
        run(['rustc', *shown, f'--remap-path-prefix={d}=/contract', shim, '-o', out / 'shim.a']); inputs = [out / 'shim.a']
    else:
        shim = d / 'shim.c'; rd = run(['clang-18', '-print-resource-dir']).strip() + '/include'
        inc = ['-I' + str(d / x[2:] if x.startswith('@/') else (SRC / f['project'] / x).resolve()) for x in c.get('include', [])]
        shown = ['-Os', '-fno-builtin', '--target=wasm32', '-mcpu=mvp', '-std=gnu11', '-ffreestanding', '-nostdinc', '-DNDEBUG', *defs, '-w']
        cc = ['clang-18', *shown, '-isystem', k / 'support/include', '-isystem', rd, *inc]
        run([*cc, '-c', shim, '-o', out / 'shim.o']); run([*cc, '-c', k / 'support/support.c', '-o', out / 'support.o'])
        inputs = [out / 'shim.o', out / 'support.o', runtime()]
    link = ['--no-entry', '--strip-debug', '--gc-sections', f'--export=cc2lean_{fid}']
    run(['wasm-ld-18', *link, *inputs, '-o', wasm])
    return {'lang': f['lang'], 'project': f['project'], 'source_sha256': f['source_sha256'], 'shim_sha256': sha(shim), 'contract_sha256': sha(d / 'Contract.lean'),
            'samples_sha256': sha(COHORT / 'samples' / f'{fid}.bin'), 'flags': shown, 'link_flags': link, 'wasm_sha256': sha(wasm), 'wasm_bytes': wasm.stat().st_size}
def main():
    ids = sys.argv[1:]; I = {}
    for f in functions():
        if ids and f['id'] not in ids: continue
        try: I[f['id']] = build(f)
        except RuntimeError as e: I[f['id']] = {'error': str(e)}; print(f['id'], 'FAILED', e)
    print(sum('wasm_sha256' in x for x in I.values()), 'of', len(I), 'built')
    if not ids:
        MAN.write_text(json.dumps({'cohort': 'cc2lean-shared-v1', 'side': 'dev', 'tools': {'clang': run(['clang-18', '--version']).split('\n')[0],
            'lld': run(['wasm-ld-18', '--version']).strip(), 'rustc': run(['rustc', '-V']).strip()}, 'support_sha256': sha(COHORT / 'kit/support/support.c'),
            'runtime_sha256': sha(runtime()), 'modules': I}, indent=1, sort_keys=True) + '\n')
if __name__ == '__main__': main()
