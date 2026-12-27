"""Synthetic data only. No compiler, private bundle or ARM checkout required."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import check_arm_dev as gate


class DevelopmentCheck(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        self.row = self.root / 'candidate.json'

        def git(*args):
            return subprocess.check_output(['git', '-c', 'user.name=Fixture',
                '-c', 'user.email=fixture@example.invalid', '-c', 'commit.gpgsign=false',
                *args], cwd=self.repo, text=True).strip()

        def put(path, data):
            p = self.repo / path
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(data))
            return p

        git('init', '-q', '-b', 'fixture')
        for paths in gate.PARTS.values():
            for path in paths:
                put(path, path)
        helpers = {k + '_sha256': gate.digest(put(f'tools/cohort/{k}.py', k))
                   for k in ['common', 'calls']}
        image = dict(elf_sha256='a'*64, samples_sha256='b'*64, contract_sha256='c'*64)
        manifest = put('bench/manifest.json', dict(images={k: image for k in gate.IDS}))
        self.pin = gate.digest(manifest)
        forms = [str(i) for i in range(281)]
        put('tests/machine/a64-base-integer.json', dict(forms=[dict(id=i) for i in forms]))
        git('add', '.')
        git('commit', '-qm', 'components')
        put('readme', 'newer')
        git('add', '.')
        git('commit', '-qm', 'unrelated change')
        self.rev = git('rev-parse', 'HEAD')
        self.version = gate.versions(self.repo, self.rev)
        self.assertNotEqual(self.version['runner_commit'], self.rev)
        header = dict(side='dev', profile='a64', cohort='cc2lean-shared-v1',
                      manifest_sha256=self.pin, **helpers)
        binding = dict(**image, signature_sha256='d'*64)
        self.replay = dict(**header, reference='Unicorn 2.1.4',
            distributions=dict(unicorn='2.1.4', capstone='5.0.9', pyelftools='0.33'),
            limits=dict(seconds=300, memory_kb=6291456, parallel=2),
            totals=dict(functions=50, samples=10000, measure2_import=50,
                        measure3_agree=50, samples_agree=10000),
            functions={k: dict(**binding, **{'import': True}, entry_witness=True,
                               agree=200, bytes=4) for k in gate.IDS})
        self.proofs = dict(**header, manual_inputs_configured=False,
            limits=gate.LIMITS.copy(), axioms_allowed=gate.AXIOMS.copy(),
            totals=dict(functions=50, measured=50, samples=10000, conditional=0,
                        contradicted=0, measure4_unconditional=50,
                        measure6_samples_accepted=10000, labels={'unconditional': 50}),
            functions={k: dict(**binding, **self.version, limits=gate.LIMITS.copy(),
                label='unconditional', claim='meets', writable_data=False,
                callable=True, bytes_checked=4, axioms=[]) for k in gate.IDS})
        self.coverage = dict(forms=281, validated=281, profile='a64-base-integer',
            cases=281*64, agree=281*64, per_form=dict.fromkeys(forms, 64),
            reference='unicorn 2.1, Cortex-A72', decoder_differences=0)
        self.candidate = dict(scorecard=1, tool='ARM2Lean', profile='A64', side='development',
            commit=self.rev, forms=dict(total=281, modelled=281, validated=281),
            evidence=f'https://github.com/ANRGUSC/arm2lean/blob/{self.rev}/docs/proofs.md',
            command='python3 tests/machine/vectors.py; python3 bench/run.py; python3 bench/prove.py',
            notes=['The machine code has no floating point: C is built with general registers only and Rust for the softfloat target.'],
            functions={k: {'import': True, 'agree': 200, 'admitted': 200,
                           'cause': '', 'label': 'unconditional'} for k in gate.IDS})

    def verify(self):
        for name, data in [('cohort-dev.json', self.replay), ('proofs-dev.json', self.proofs),
                           ('instruction-coverage.json', self.coverage), (self.row, self.candidate)]:
            (self.root / name).write_text(json.dumps(data))
        with patch.object(gate, 'MANIFEST', self.pin):
            gate.check(self.repo, self.rev, self.root, self.row)

    def test_complete(self):
        self.verify()

    def test_legacy(self):
        for report in (self.replay, self.proofs):
            del report['calls_sha256'], report['common_sha256']
        del self.proofs['manual_inputs_configured'], self.replay['distributions']
        for item in self.replay['functions'].values():
            del item['samples_sha256'], item['contract_sha256'], item['signature_sha256']
        for item in self.proofs['functions'].values():
            del item['samples_sha256'], item['limits']['cores'], item['limits']['parallel']
        with self.assertRaisesRegex(gate.Hold, 'manual input status.*proof samples.*replay inputs'):
            self.verify()
        self.candidate['commit'] = '0'*40
        with self.assertRaisesRegex(gate.Hold, 'candidate differs'):
            self.verify()

    def test_reject(self):
        proof = self.proofs['functions']['D01']
        run = self.replay['functions']['D01']
        for obj, key, value in [
            (self.candidate, 'commit', '0'*40), (self.replay, 'side', 'other'),
            (self.proofs, 'manual_inputs_configured', True), (self.proofs, 'unfinished', True),
            (self.coverage['per_form'], '0', 63), (self.coverage, 'decoder_differences', False),
            (self.candidate['functions']['D01'], 'admitted', 199),
            (self.proofs['totals'], 'measured', 49), (self.replay, 'calls_sha256', '0'*64),
            (proof, 'runner_commit', self.rev), (proof, 'prover_sha256', '0'*64),
            (proof, 'writable_data', True), (proof, 'callable', False),
            (proof, 'axioms', ['extra']), (proof['limits'], 'seconds', 10),
            (run, 'samples_sha256', '0'*64), (run, 'signature_sha256', '0'*64),
            (run, 'elf_sha256', '0'*64), (run, 'entry_witness', False)]:
            with self.subTest(key=key), patch.dict(obj, {key: value}), self.assertRaises(gate.Hold):
                self.verify()

    def test_redaction(self):
        proof = self.proofs['functions']['D01']
        for key in ('callable', 'claim'):
            del proof[key]
        proof.update(label='contradicted', input='found', claim='fails')
        image = {k: proof[k] for k in ('elf_sha256', 'samples_sha256', 'contract_sha256')}
        def project():
            return gate.project(self.replay['functions']['D01'], proof, image, self.version, set())
        self.assertEqual(project()['cause'], gate.FIXED)
        self.assertEqual(project()['admitted'], 0)
        proof['cause'] = 'private'
        self.assertEqual(project()['cause'], gate.FIXED)
        proof['input'] = 'given'
        with self.assertRaises(gate.Hold):
            project()

    def test_vector_cap(self):
        for n in (80, 81):
            self.coverage['per_form']['0'] = n
            self.coverage.update(cases=280*64+n, agree=280*64+n)
            if n == 80:
                self.verify()
            else:
                with self.assertRaisesRegex(gate.Hold, 'form coverage'):
                    self.verify()

    def test_declined_import_needs_elf(self):
        run = self.replay['functions']['D01']
        run.update({'import': False, 'agree': 0})
        del run['bytes']  # A declined import need not have reached the byte check.
        self.replay['totals'].update(measure2_import=49, measure3_agree=49, samples_agree=9800)
        proof = self.proofs['functions']['D01']
        for field in ('claim', 'axioms', 'callable', 'writable_data', 'bytes_checked'):
            del proof[field]
        proof.update(label='unsupported', cause='synthetic refusal')
        self.candidate['functions']['D01'].update({'import': False, 'agree': 0,
            'label': 'unsupported', 'admitted': 0, 'cause': proof['cause']})
        self.proofs['totals'].update(measure4_unconditional=49, measure6_samples_accepted=9800,
                                     labels={'unconditional': 49, 'unsupported': 1})
        self.verify()
        del run['elf_sha256']
        with self.assertRaisesRegex(gate.Hold, 'replay ELF'):
            self.verify()

    def test_import_requires_bytes_even_without_proof(self):
        run = self.replay['functions']['D01']
        proof = self.proofs['functions']['D01']
        for field in ('claim', 'axioms', 'callable', 'writable_data', 'bytes_checked'):
            del proof[field]
        for label in ('unsupported', 'inconclusive'):
            proof.update(label=label, cause='synthetic refusal')
            self.candidate['functions']['D01'].update(
                label=label, admitted=0, cause=proof['cause'])
            self.proofs['totals'].update(measure4_unconditional=49,
                measure6_samples_accepted=9800, labels={'unconditional': 49, label: 1})
            self.verify()
            for value in (0, -1, True, 4.0, '4', None):
                with self.subTest(label=label, value=value), patch.dict(run, bytes=value):
                    with self.assertRaisesRegex(gate.Hold, 'byte count'):
                        self.verify()
            with patch.dict(run):
                del run['bytes']
                with self.assertRaisesRegex(gate.Hold, 'byte count'):
                    self.verify()

    def test_proof_fields(self):
        proof = self.proofs['functions']['D01']
        run = self.replay['functions']['D01']
        image = {k: proof[k] for k in ('elf_sha256', 'samples_sha256', 'contract_sha256')}

        def project():
            return gate.project(run, proof, image, self.version, set())

        proof['claim'] = 'meets any data'
        with self.assertRaisesRegex(gate.Hold, 'proof scope'):
            project()
        proof['writable_data'] = True
        self.assertEqual(project()['admitted'], 200)
        for field in ('claim', 'axioms', 'callable'):
            del proof[field]
        for label in ('unsupported', 'inconclusive'):
            proof.update(label=label, cause='synthetic')
            self.assertEqual(project()['admitted'], 0)
            for key, value in [('claim', 'meets'), ('axioms', [])]:
                with self.subTest(label=label, key=key), patch.dict(proof, {key: value}), self.assertRaises(gate.Hold):
                    project()
        for witness in (True, False):
            proof['callable'] = witness
            self.assertEqual(project()['admitted'], 0)

    def test_conditional(self):
        proof = self.proofs['functions']['D01']
        proof.update(label='conditional', writable_data=True, cause='start values of globals')
        self.candidate['functions']['D01'].update(label='conditional', admitted=0,
                                                  cause=proof['cause'])
        self.proofs['totals'].update(measure4_unconditional=49, conditional=1,
            measure6_samples_accepted=9800, labels={'unconditional': 49, 'conditional': 1})
        self.verify()
        self.candidate['functions']['D01']['admitted'] = 200
        with self.assertRaises(gate.Hold):
            self.verify()

    def test_hub_still_rejects_invalid_counts(self):
        for report in (self.replay, self.candidate):
            report['functions']['D01']['agree'] = 201
        self.replay['totals'].update(samples_agree=10001, measure3_agree=49)
        with self.assertRaisesRegex(gate.Hold, 'hub row validation'):
            self.verify()

    def test_duplicate(self):
        self.row.write_text('{"side": "other", "side": "dev"}')
        with self.assertRaises(gate.Hold):
            gate.read(self.row)


if __name__ == '__main__':
    unittest.main()
