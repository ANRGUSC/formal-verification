"""Guard the reference links and the distinction between compilation and checking."""
from pathlib import Path
import re
import unittest


class Architecture(unittest.TestCase):
    def test_entry_points(self):
        self.assertIn('](ARCHITECTURE.md)', Path('README.md').read_text())
        self.assertIn('ANRGUSC/formal-verification/blob/multi-agent/ARCHITECTURE.md', Path('index.html').read_text())

    def test_tools(self):
        guide = Path('ARCHITECTURE.md').read_text()
        links = re.findall(r'\]\(https://github.com/ANRGUSC/([-a-z0-9]+)\)', guide)
        expected = 'rv2lean arm2lean cortexm2lean antt2lean wasm2lean verilog2lean rattle2rust stateright-frontends'
        self.assertCountEqual(links, expected.split())
        self.assertEqual(guide.count('```'), 2)
        self.assertIn('```mermaid\nflowchart TB', guide)

    def test_boundaries(self):
        graph = Path('ARCHITECTURE.md').read_text().split('```')[1]
        edges = set(re.findall(r'^  (\w+)(?:\[.*?\]|\{.*?\})? --> (\w+)', graph, re.M))
        self.assertEqual({x for x,y in edges if y == 'lean'}, {'rvl','arml','cml','atl','wl','vl'})
        self.assertIn(('fe', 'mc'), edges)
        self.assertFalse(any(y == 'fe' and x != 'h' for x,y in edges))


if __name__ == '__main__':
    unittest.main()
