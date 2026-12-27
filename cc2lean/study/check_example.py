#!/usr/bin/env python3
"""Audit the two public load_be16 images in the paper.

python3 check_example.py [--prove] [local-cortexm2lean-git-repo]

A fresh temporary checkout is fetched from GitHub or the supplied Git repo.
Default mode needs Git and Python 3.11+. --prove also needs Linux, elan with
Lean 4.37.1, capstone==5.0.9 and pyelftools==0.33. It executes pinned public
examples and regression tests. No cohort archive, compiler or samples needed.
"""
import argparse
import hashlib
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

PIN = '1eed4e668e421843065d77713a660f65aa2d8741'
UPSTREAM = 'https://github.com/ANRGUSC/cortexm2lean.git'
BYTES = {'armv6m': '41780078000240187047', 'armv7m': '0178407840ea01207047'}


def require(ok, why):
    if not ok:
        raise SystemExit(why)


def audit(root):
    """Read the single PT_LOAD directly, independently of the importer."""
    base = root / 'examples/functions'
    require('return (uint32_t)p[0] << 8 | p[1];' in (base / 'src/small.c').read_text(),
            'source excerpt mismatch')
    contract = (base / 'contracts/load_be16.lean').read_bytes()
    require(hashlib.sha256(contract).hexdigest() ==
            '5fb68c4a843448a2adcf638ea85983b0576a76a5dc0d4a7b5e11b0f62be946bc',
            'contract mismatch')
    for profile, expected in BYTES.items():
        elf = (base / f'elf/load_be16-{profile}.elf').read_bytes()
        require(elf[:6] == b'\x7fELF\x01\x01', 'expected little-endian ELF32')
        machine, entry, phoff = struct.unpack_from('<H4xII', elf, 18)
        require((machine, entry) == (40, 0x08000001), 'unexpected ARM entry point')
        require(struct.unpack_from('<HH', elf, 42) == (32, 1), 'unexpected header count')
        kind, offset, va, _, size, mem, flags, _ = struct.unpack_from('<8I', elf, phoff)
        require((kind, va, size, mem, flags) == (1, entry - 1, 10, 10, 5),
                'expected one read/execute segment')
        code = elf[offset:offset + size]
        require(code.hex() == expected, 'code differs from the paper')
        digest = hashlib.sha256(elf).hexdigest()
        gen = base / f'generated/load_be16_{profile}'
        image = (gen / 'Image.lean').read_text()
        theorem = (gen / 'Theorem.lean').read_text()
        for line in [f'profile := .{profile[3:]}', f'sha256 := "{digest}"',
                     f'entry := {va:#010x}#32',
                     f'code := [⟨{va:#010x}#32, {size}, [0x{code[::-1].hex()}]⟩]',
                     'data := []', 'params := [.region false]',
                     'result := some (4, false)', 'stack := 8192']:
            require('  ' + line in image.splitlines(), f'{profile} image mismatch at {line}')
        require('theorem meets : MeetsContract image signature load_be16.contract := by prove_contract'
                in theorem.splitlines(), 'theorem mismatch')
        print(profile, code.hex(' '), digest, flush=True)


def prove(root):
    def run(*cmd):
        subprocess.run(cmd, cwd=root, check=True)

    run('lake', 'build', 'CortexM.Prove', 'CC2Lean', 'checkproof')
    run(sys.executable, 'examples/functions/run.py', 'load_be16')
    # The upstream test class uses skipUnless. Treat skipping either test as
    # failure, since a missing dependency should never count as a proof.
    run(sys.executable, '-c', """
import sys, unittest
sys.path.insert(0, 'tests')
from test_prove import Prove
suite = unittest.TestSuite(Prove(t) for t in (
    'test_start_values_of_globals', 'test_contract_that_changes_the_language'))
r = unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not (r.wasSuccessful() and r.testsRun == 2 and not r.skipped))
""")
    print('Both proofs, the global initialization cases and judge refusals passed.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prove', action='store_true')
    parser.add_argument('repo', nargs='?', type=Path, help='local Git repository containing the pin')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        subprocess.run(['git', 'init', '-q', temp], check=True)
        remote = str(args.repo.resolve()) if args.repo else UPSTREAM
        subprocess.run(['git', 'fetch', '-q', '--depth=1', remote, PIN], cwd=root, check=True)
        subprocess.run(['git', 'checkout', '-q', '--detach', PIN], cwd=root, check=True)
        audit(root)
        if args.prove:
            prove(root)
        else:
            print('Static checks only. Pass --prove to run Lean and the judge.')


if __name__ == '__main__':
    main()
