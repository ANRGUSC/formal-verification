"""Exercise public development rows and synthetic records only."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from make_scorecard import check, load_result, row


ROOT = Path(__file__).resolve().parent


def development():
    return dict(scorecard=1, commit='1' * 40, profile='A64', tool='example',
                evidence='example.md', side='development',
                functions={f'D{i:02}': {'import': True, 'agree': 200}
                           for i in range(1, 51)})


class ScorecardTest(unittest.TestCase):
    def test_public_development(self):
        paths = sorted((ROOT / 'results').glob('*-dev.json'))
        profiles = []
        for path in paths:
            with self.subTest(path=path.name):
                d = load_result(path)
                self.assertEqual(d['side'], 'development')
                self.assertEqual(len(row(check(path, d))), 8)
                profiles.append((d['tool'], d['profile']))
        self.assertCountEqual(profiles, [
            ('ARM2Lean', 'A64'), ('RV2Lean', 'RV32IMC'),
            ('CortexM2Lean', 'ARMv6-M'), ('CortexM2Lean', 'ARMv7-M'),
            ('Wasm2Lean', 'Wasm core 1.0'),
        ])

    def test_duplicate_json_keys_rejected_before_scoring(self):
        d = development()
        d['programs'] = {f'PD{i}': {'label': 'unconditional', 'assisted': False}
                         for i in range(1, 6)}
        raw = json.dumps(d)
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'synthetic-dev.json'
            path.write_text(raw)
            self.assertEqual(load_result(path), d)
            path.write_text(raw.replace('"agree": 200', '"agree": 201', 1))
            with self.assertRaisesRegex(SystemExit, 'D01 counts agree'):
                load_result(path)
            for original, duplicate in (
                ('"scorecard": 1', '"scorecard": 1, "scorecard": 1'),
                ('"agree": 200', '"agree": 0, "agree": 200'),
                ('"agree": 200', '"agree": 200, "agree": 0'),
                ('"assisted": false', '"assisted": true, "assisted": false'),
                ('"assisted": false', r'"assisted": false, "\u0061ssisted": true'),
            ):
                with self.subTest(duplicate=duplicate):
                    path.write_text(raw.replace(original, duplicate, 1))
                    with self.assertRaisesRegex(SystemExit, 'synthetic-dev.*duplicate JSON key'):
                        load_result(path)

    def test_wholly_absent_is_unmeasured(self):
        d = development()
        for x in d['functions'].values():
            del x['agree']
        self.assertEqual(row(check(ROOT, d))[4:6], ['not measured'] * 2)

    def test_partial_agreement_rejected_in_both_orders(self):
        for identifier in ('D01', 'D50'):
            d = development()
            del d['functions'][identifier]['agree']
            with self.subTest(identifier=identifier), self.assertRaisesRegex(SystemExit, 'agree'):
                check(ROOT, d)

    def test_null_label_is_not_a_measured_failure(self):
        for nulls in (1, 50):
            d = development()
            for i, x in enumerate(d['functions'].values()):
                x['label'] = None if i < nulls else 'conditional'
            with self.subTest(nulls=nulls), self.assertRaisesRegex(SystemExit, 'label'):
                check(ROOT, d)

    def test_label_column_absent_or_measured(self):
        d = development()
        self.assertEqual(row(check(ROOT, d))[5], 'not measured')
        for x in d['functions'].values():
            x['label'] = 'conditional'
        self.assertEqual(row(check(ROOT, d))[5], '0/50 (0.0%)')

    def test_real_zero_and_partial_count(self):
        d = development()
        d['functions']['D01'] = {'import': False, 'agree': 0}
        d['functions']['D02']['agree'] = 199
        self.assertEqual(row(check(ROOT, d))[3:5], ['49/50 (98.0%)', '48/50 (96.0%)'])

    def test_import_is_required_and_boolean(self):
        for malformed in (None, 0, 1, 2, 'false'):
            d = development()
            d['functions']['D50'] = {'agree': 0}
            if malformed is not None:
                d['functions']['D50']['import'] = malformed
            with self.subTest(value=malformed), self.assertRaisesRegex(SystemExit, 'import'):
                check(ROOT, d)

    def test_proof_requires_import_even_without_admission_counts(self):
        for label in ('unconditional', 'restricted', 'conditional'):
            d = development()
            for x in d['functions'].values():
                x['label'] = label
            d['functions']['D50'].update({'import': False, 'agree': 0})
            with self.subTest(label=label), self.assertRaisesRegex(SystemExit, 'D50.*import'):
                check(ROOT, d)

    def test_admission_requires_import_even_without_labels(self):
        d = development()
        for x in d['functions'].values():
            x['admitted'] = 0
        d['functions']['D01'] = {'import': False, 'admitted': 0, 'agree': 0}
        self.assertEqual(row(check(ROOT, d))[5::2], ['not measured', '0/10000 (0.0%)'])
        d['functions']['D01']['admitted'] = 1
        with self.assertRaisesRegex(SystemExit, 'D01.*import'):
            check(ROOT, d)

    def test_replay_without_a_proving_theorem_cannot_admit_samples(self):
        for label in ('unsupported', 'inconclusive'):
            d = development()
            for x in d['functions'].values():
                x.update(label=label, cause='synthetic refusal')
            self.assertEqual(row(check(ROOT, d))[7], 'not measured')
            for x in d['functions'].values():
                x['admitted'] = 0
            self.assertEqual(row(check(ROOT, d))[4:6], ['50/50 (100.0%)', '0/50 (0.0%)'])
            self.assertEqual(row(d)[7], '0/10000 (0.0%)')
            with TemporaryDirectory() as tmp:
                path = Path(tmp) / 'synthetic-dev.json'
                for identifier, count in (('D01', 1), ('D50', 200)):
                    with self.subTest(label=label, identifier=identifier, count=count):
                        d['functions'][identifier]['admitted'] = count
                        path.write_text(json.dumps(d))
                        with self.assertRaisesRegex(SystemExit, identifier + ' admitted without a proving theorem'):
                            load_result(path)
                        d['functions'][identifier]['admitted'] = 0

    def test_mixed_proof_admissions_keep_the_full_denominator(self):
        d = development()
        for x in d['functions'].values():
            x.update(label='unsupported', cause='synthetic refusal', admitted=0)
        for i, (label, admitted) in enumerate([
                ('unconditional', 200), ('restricted', 100), ('conditional', 0)], 1):
            d['functions'][f'D{i:02}'] = {'import': True, 'agree': 200,
                                          'label': label, 'admitted': admitted}
        scores = row(check(ROOT, d))
        self.assertEqual(scores[5], '1/50 (2.0%)')
        self.assertEqual(scores[7], '300/10000 (3.0%)')

    def test_measurements_are_integer_counts(self):
        for field in ('agree', 'admitted'):
            for bad in (True, 200.0, 0.5, '200', None, -1, 201):
                d = development()
                for x in d['functions'].values():
                    x.update(label='conditional', admitted=100)
                d['functions']['D07'][field] = bad
                with self.subTest(field=field, value=bad), self.assertRaisesRegex(SystemExit, 'counts'):
                    check(ROOT, d)

    def test_program_assistance_required_for_credit(self):
        for profile in ('A64', 'RV32IMC', 'Wasm core 1.0', 'ARMv6-M', 'ARMv7-M'):
            d = development()
            d['profile'] = profile
            cortex = profile in ('ARMv6-M', 'ARMv7-M')
            ids = ['PD1', 'PD2', 'PD3'] + (['CD1', 'CD2'] if cortex else ['PD4', 'PD5'])
            d['programs'] = {k: {'label': 'unconditional', 'assisted': False} for k in ids}
            with self.subTest(profile=profile):
                self.assertEqual(row(check(ROOT, d))[6], 'automatic 5/5 (100.0%), assisted 0/5 (0.0%)')
                for k in ids:
                    del d['programs'][k]['assisted']
                    with self.assertRaisesRegex(SystemExit, k + '.*assisted'):
                        check(ROOT, d)
                    d['programs'][k]['assisted'] = False
                last = d['programs'].pop(ids[-1])
                with self.assertRaisesRegex(SystemExit, 'programs must be'):
                    check(ROOT, d)
                d['programs']['PD5' if cortex else 'CD2'] = last
                with self.assertRaisesRegex(SystemExit, 'programs must be'):
                    check(ROOT, d)

    def test_program_assistance_optional_without_credit(self):
        d = development()
        labels = ('conditional', 'restricted', 'contradicted', 'unsupported', 'inconclusive')
        d['programs'] = {f'PD{i}': {'label': label, 'cause': 'example'}
                         for i, label in enumerate(labels, 1)}
        self.assertEqual(row(check(ROOT, d))[6], 'automatic 0/5 (0.0%), assisted 0/5 (0.0%)')

    def test_program_assistance_must_be_boolean_when_present(self):
        d = development()
        d['programs'] = {f'PD{i}': {'label': 'conditional'} for i in range(1, 6)}
        for label in ('unconditional', 'conditional'):
            for bad in (0, 1, 2, -1, 0.5, 'false', None):
                d['programs']['PD5'] = {'label': label, 'assisted': bad}
                with self.subTest(label=label, value=bad), self.assertRaisesRegex(SystemExit, 'PD5.*assisted'):
                    check(ROOT, d)

    def test_program_counts_separate_assisted_from_automatic(self):
        d = development()
        d['profile'] = 'ARMv7-M'
        d['programs'] = {
            'PD1': {'label': 'unconditional', 'assisted': False},
            'PD2': {'label': 'unconditional', 'assisted': False},
            'PD3': {'label': 'unconditional', 'assisted': True},
            'CD1': {'label': 'conditional', 'assisted': True},
            'CD2': {'label': 'unsupported', 'cause': 'example'},
        }
        self.assertEqual(row(check(ROOT, d))[6], 'automatic 2/5 (40.0%), assisted 1/5 (20.0%)')

    def test_form_counts_are_integers(self):
        for key, value in [('validated', False), ('modelled', 1.5), ('total', 281.0)]:
            d = development()
            d['forms'] = {'validated': 0, 'modelled': 1, 'total': 281}
            d['forms'][key] = value
            with self.subTest(field=key), self.assertRaisesRegex(SystemExit, 'forms'):
                check(ROOT, d)


if __name__ == '__main__':
    unittest.main()
