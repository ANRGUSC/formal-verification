"""Read-only consistency check for a complete ARM2Lean development candidate."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import make_scorecard as hub

MANIFEST = '7032da3797b3c2fad3b580b5bf557e4a080c7fa1addefc3faf1de94c8b9b18c9'
IDS = {f'D{i:02}' for i in range(1, 51)}
LIMITS = dict(seconds=300, memory_mb=6144, cores=2, parallel=2)
AXIOMS = ['Classical.choice', 'Quot.sound', 'propext']
FIXED = 'the original code breaks its documentation on an intended input'
# Mirror tools/prove/core.py versions(). These are path revisions, not HEAD.
PARTS = {
    'prover': ['lean-toolchain', 'CC2Lean.lean', 'Arm64/CC2Lean.lean',
               'Arm64/Machine', 'Arm64/Prove', 'Arm64/Prove.lean'],
    'runner': ['CheckMain.lean', 'tools/prove', 'tools/cohort/importer.py',
               'tools/cohort/check_image.py', 'bench/prove.py'],
}


class Hold(Exception):
    pass


def need(ok, reason):
    if not ok:
        raise Hold(reason)


def unique(pairs):
    result = dict(pairs)
    need(len(pairs) == len(result), 'duplicate JSON key')
    return result


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def match(actual, expected, reason):
    # JSON distinguishes booleans, integers and floats even where Python == does not.
    need(json.dumps(actual, sort_keys=True, allow_nan=False) ==
         json.dumps(expected, sort_keys=True, allow_nan=False), reason)


def fields(record, expected, reason):
    match({k: record[k] for k in expected}, expected, reason)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(repo, commit):
    def git(*args):
        return subprocess.check_output(['git', '--no-optional-locks', '-C', repo, *args],
                                       stderr=subprocess.DEVNULL, text=True).strip()

    need(re.fullmatch('[0-9a-f]{40}', commit) and git('rev-parse', 'HEAD') == commit,
         'checkout revision')
    need(git('rev-parse', '--is-shallow-repository') == 'false' and
         not git('status', '--porcelain'), 'use a clean full checkout')
    expected = {}
    for name, parts in PARTS.items():
        revision = git('log', '-1', '--format=%H', '--', *parts)
        need(re.fullmatch('[0-9a-f]{40}', revision), 'missing component history')
        expected[name + '_commit'] = revision
        h = hashlib.sha256()
        for part in parts:
            path = repo / part
            for file in sorted(path.rglob('*')) if path.is_dir() else [path]:
                if file.is_file() and file.suffix != '.pyc':
                    h.update(file.relative_to(repo).as_posix().encode() + b'\0' +
                             file.read_bytes() + b'\0')
        expected[name + '_sha256'] = h.hexdigest()
    return expected


def vectors(repo, coverage):
    forms = read(repo / 'tests/machine/a64-base-integer.json')['forms']
    counts = coverage['per_form']
    n = hub.FORMS['A64']
    # The frozen scorecard minimum is 64. ARM tests/machine/vectors.py stops at 80.
    need(len(forms) == len(counts) == n and set(counts) == {f['id'] for f in forms}
         and all(type(x) is int and 64 <= x <= 80 for x in counts.values()), 'form coverage')
    fields(coverage, dict(profile='a64-base-integer', forms=n, validated=n,
                          cases=sum(counts.values()), agree=sum(counts.values()),
                          decoder_differences=0, reference='unicorn 2.1, Cortex-A72'),
           'vector evidence')
    return dict(total=n, modelled=n, validated=n)


def optional(record, expected, gaps, reason):
    for key, value in expected.items():
        if key in record:
            match(record[key], value, reason)
        else:
            gaps.add(reason)


def project(run, proof, image, version, gaps):
    fields(proof, {**version, 'elf_sha256': image['elf_sha256'],
                   'contract_sha256': image['contract_sha256']}, 'proof provenance')
    fields(proof['limits'], dict(seconds=300, memory_mb=6144), 'proof budget')
    optional(proof['limits'], dict(cores=2, parallel=2), gaps, 'per-proof concurrency')
    optional(proof, dict(samples_sha256=image['samples_sha256']), gaps, 'proof samples')
    optional(run, dict(samples_sha256=image['samples_sha256'],
                       contract_sha256=image['contract_sha256'],
                       signature_sha256=proof['signature_sha256']), gaps, 'replay inputs')
    need(re.fullmatch('[0-9a-f]{64}', proof['signature_sha256']), 'signature digest')
    match(run.get('elf_sha256'), image['elf_sha256'], 'replay ELF')
    label = proof['label']
    checked_proof = label in ('unconditional', 'conditional', 'contradicted')
    # Import and replay can earn credit even when the prover declines.
    if run['import'] or checked_proof:
        need(type(run.get('bytes')) is int and run['bytes'] > 0, 'byte count')
    if run['import']:
        need(run['entry_witness'] is True, 'entry witness')
    cause = proof.get('cause', '')
    need(isinstance(cause, str) and (label in ('unconditional', 'contradicted') or cause.strip()),
         'missing cause')
    need(label != 'restricted' and (label == 'contradicted' or 'input' not in proof),
         'unsupported evidence')
    need('admitted' not in proof and 'assisted' not in proof, 'unexpected proof fields')
    if label in ('unsupported', 'inconclusive'):
        # An inconclusive proof can retain the result of a witness attempt.
        need('claim' not in proof and 'axioms' not in proof and
             ('callable' not in proof or
              (label == 'inconclusive' and type(proof['callable']) is bool)),
             'unexpected proof fields')
    if checked_proof:
        need(isinstance(proof['axioms'], list) and set(proof['axioms']) <= set(AXIOMS),
             'proof axioms')
        match(proof['bytes_checked'], run['bytes'], 'checked bytes')
        if label == 'contradicted':
            need(proof['claim'] == 'fails' and proof['input'] == 'found'
                 and 'callable' not in proof, 'failed claim')
            cause = FIXED
        else:
            need(proof['callable'] is True and proof['claim'] in ('meets', 'meets any data')
                 and type(proof['writable_data']) is bool
                 and (proof['claim'] != 'meets any data' or proof['writable_data'])
                 and (label == 'conditional') == (proof['claim'] == 'meets' and proof['writable_data']),
                 'proof scope or witness')
    return {'import': run['import'], 'agree': run['agree'], 'label': label,
            'cause': cause, 'admitted': 200 if label == 'unconditional' else 0}


def check(repo, commit, evidence, row):
    version = versions(repo, commit)
    manifest = repo / 'bench/manifest.json'
    need(digest(manifest) == MANIFEST, 'frozen manifest')
    images = read(manifest)['images']
    cohort = read(evidence / 'cohort-dev.json')
    proofs = read(evidence / 'proofs-dev.json')
    forms = vectors(repo, read(evidence / 'instruction-coverage.json'))
    for report in (cohort, proofs):
        fields(report, dict(side='dev', profile='a64', cohort='cc2lean-shared-v1',
                            manifest_sha256=MANIFEST), 'development header')
        need('unfinished' not in report and set(report['functions']) == set(images) == IDS,
             'incomplete development evidence')
    fields(cohort, dict(limits=dict(seconds=300, memory_kb=6144*1024, parallel=2),
                        reference='Unicorn 2.1.4'), 'replay settings')
    fields(proofs, dict(limits=LIMITS, axioms_allowed=AXIOMS), 'proof settings')
    gaps = set()
    helpers = dict(common_sha256=digest(repo / 'tools/cohort/common.py'),
                   calls_sha256=digest(repo / 'tools/cohort/calls.py'))
    optional(proofs, dict(manual_inputs_configured=False), gaps, 'manual input status')
    optional(proofs, helpers, gaps, 'proof helpers')
    optional(cohort, helpers, gaps, 'replay helpers')
    optional(cohort, dict(distributions=dict(unicorn='2.1.4', capstone='5.0.9', pyelftools='0.33')),
             gaps, 'replay distributions')
    functions = {k: project(cohort['functions'][k], proofs['functions'][k], images[k], version, gaps)
                 for k in IDS}
    labels = Counter(x['label'] for x in functions.values())
    fields(proofs['totals'], dict(functions=50, measured=50, samples=10000, labels=labels,
           measure4_unconditional=labels['unconditional'], conditional=labels['conditional'],
           contradicted=labels['contradicted'], measure6_samples_accepted=200*labels['unconditional']),
           'proof totals')
    fields(cohort['totals'], dict(functions=50, samples=10000,
           measure2_import=sum(x['import'] for x in functions.values()),
           measure3_agree=sum(x['agree'] == 200 for x in functions.values()),
           samples_agree=sum(x['agree'] for x in functions.values())), 'replay totals')
    candidate = read(row)
    match(candidate, dict(scorecard=1, tool='ARM2Lean', profile='A64', side='development',
          commit=commit, forms=forms, functions=functions,
          command='python3 tests/machine/vectors.py; python3 bench/run.py; python3 bench/prove.py',
          evidence=f'https://github.com/ANRGUSC/arm2lean/blob/{commit}/docs/proofs.md',
          notes=['The machine code has no floating point: C is built with general registers only and Rust for the softfloat target.']),
          'candidate differs from expected development row')
    try:
        hub.check(Path('candidate.json'), candidate)
    except SystemExit:
        raise Hold('hub row validation') from None
    if gaps:
        raise Hold('available fields consistent but missing ' + ', '.join(sorted(gaps)) +
                   '. Obtain fresh evidence with these bindings.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('repo', 'evidence', 'row'):
        parser.add_argument('--' + key, type=Path, required=True)
    parser.add_argument('--commit', required=True)
    try:
        check(**vars(parser.parse_args()))
    except Hold as error:
        sys.exit(f'Hold: {error}')
    except (OSError, subprocess.SubprocessError, ValueError, LookupError, TypeError,
            AttributeError, RecursionError):
        sys.exit('Hold: missing or malformed evidence or checkout')
    print('Development fields consistent. Independently verify run origin and frozen signatures.')


if __name__ == '__main__':
    main()
