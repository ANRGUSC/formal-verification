"""Exercise the joins, refusal paths and committed tables with no network."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import study
import premises
import intervals
import sources


class Study(unittest.TestCase):
    def test_round_trip(self):
        with tempfile.TemporaryDirectory() as out, contextlib.redirect_stdout(io.StringIO()) as log:
            study.run(Path(out))
            for name in ('matrix.csv', 'diagnoses.csv'):
                self.assertEqual((Path(out)/name).read_bytes(), (study.HERE/name).read_bytes())
            self.assertEqual(log.getvalue(), (study.HERE/'tables.txt').read_text())

    def test_bad_cause(self):
        with self.assertRaises(KeyError):
            study.diagnose(dict(label='inconclusive', cause='new'))

    def test_duplicate_id(self):
        with self.assertRaises(ValueError):
            json.loads('{"D04":1, "D04":2}', object_pairs_hook=study.unique)

    def test_source_change(self):
        with self.assertRaises(ValueError):
            sources.features(sources.MANIFEST['functions'][0], 'wrong')

    def test_premises(self):
        rules, common, empty = premises.compute(study.ROOT / 'results')
        self.assertEqual([len(ids & common) for ids in rules.values()], [12,19,22])
        self.assertEqual([len(ids & common & empty) for ids in rules.values()], [10,10,12])

    def test_depth_steps(self):
        steps, simple, data, unresolved = intervals.compute()
        self.assertEqual(len(steps[0]), 10)
        self.assertEqual({k:v for k,v in steps.items() if k != 0},
                         {8:['D49'], 64:['D41'], 80:['D11','D20'],
                          65552:['D29'], 65616:['D32'], 66072:['D08'],
                          None:['D10','D27']})
        self.assertEqual((len(simple),data,unresolved), (19,{'D23','D46'},{'D26'}))

    def test_half_open_intervals(self):
        row = json.loads((study.HERE/'wasm-dev.json').read_bytes())['functions']['D11']
        self.assertEqual(intervals.depth(row), 80)
        row['written'] = [[66559,66561]]
        self.assertIsNone(intervals.depth(row))
        row['written'] = [[66559,66560]]
        self.assertEqual(intervals.depth(row), 1)
        row['premises'] = []
        self.assertIsNone(intervals.depth(row))
        row['written'] = []
        self.assertEqual(intervals.depth(row), 0)

    def test_join_rejects_changed_contract(self):
        real = study.read
        def substituted(path):
            obj = real(path)
            if path.name == 'proofs-dev.json':
                obj['functions']['armv6m']['D03']['contract_sha256'] = '0' * 64
            return obj
        with patch.object(study,'read',substituted), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(ValueError,'D03'):
                study.run(None)


if __name__ == '__main__':
    unittest.main()
