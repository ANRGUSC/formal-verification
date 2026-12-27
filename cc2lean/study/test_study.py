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
