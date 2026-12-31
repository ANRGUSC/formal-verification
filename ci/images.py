#!/usr/bin/env python3
"""Build the 50 images of one tool with the tool's own build script and hold every one to the committed hash: images.py TOOL TOOL_DIR IMAGES

Images that are already in IMAGES (from the cache) are not built again, but checked again. Any missing or different image fails the job."""
import hashlib, json, os, pathlib, subprocess as sp, sys
tool, root, out = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(), pathlib.Path(sys.argv[3]).resolve()
coh, src = pathlib.Path(os.environ['CC2LEAN_COHORT']), os.environ['CC2LEAN_SRC']
IDS = [f'D{k:02}' for k in range(1, 51)]
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else 'missing'
load = lambda p: json.loads((root / p).read_text())


def expected():
    """{file below IMAGES: hash}"""
    if tool == 'rv2lean':
        return {f'{i}/image.elf': r['elf_sha256'] for i, r in load('benchmarks/contracts/rv2lean-rv32imc-dev.json')['functions'].items()}
    if tool == 'cortexm2lean':
        return {f'{p}/{i}/image.elf': r['elf_sha256'] for p, rs in load('bench/manifest.json')['images'].items() for i, r in rs.items()}
    if tool == 'arm2lean':
        return {f'{i}/image.elf': r['elf_sha256'] for i, r in load('bench/manifest.json')['images'].items()}
    # Wasm2Lean has no committed manifest: the list in this folder, which must agree with the hashes that the tool does commit
    want = json.loads((pathlib.Path(__file__).parent / 'wasm-images.json').read_text())['images']
    f = root / 'bench/contracts/wasm-dev-refuted.json'
    for r in json.loads(f.read_text())['rows'] if f.exists() else []:
        if want[r['id']] != r['sha256']:
            raise SystemExit(f"{r['id']}: the tool's committed hash is not the one in ci/wasm-images.json")
    return {f'{i}.wasm': h for i, h in want.items()}


def build():
    out.mkdir(parents=True, exist_ok=True)
    if tool == 'rv2lean':
        sys.path[:0] = [str(root / 'benchmarks/contracts'), str(root / 'tools')]
        import run
        cohort = run.Cohort(coh)
        tools = run.Toolchain(cohort, pathlib.Path(src))
        for i in cohort.names:
            (out / i).mkdir(exist_ok=True)
            tools.build(i, out / i)
        return
    env = dict(os.environ, CORTEXM_WORK=str(out), ARM2LEAN_WORK=str(out))
    script = [root / 'bench/contracts/build.py', coh, out] if tool == 'wasm2lean' else [root / 'tools/cohort/build.py']
    # with ids, the build scripts leave the committed manifest alone
    sp.run([sys.executable, *map(str, script), *IDS], env=env, check=True)


want = expected()
if len({pathlib.PurePath(k).parts[-2] if '/' in k else k[:3] for k in want}) != 50:
    raise SystemExit('the manifest does not hold 50 functions')
if any(sha(out / f) != h for f, h in want.items()):
    build()
bad = [f'{f}: {sha(out / f)[:12]} instead of {h[:12]}' for f, h in want.items() if sha(out / f) != h]
print(f'{len(want) - len(bad)} of {len(want)} images equal the committed hashes')
if bad:
    print(*(f'::error::{b}' for b in bad), sep='\n')
    raise SystemExit(1)
