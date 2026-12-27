"""Development sensitivity to Wasm admission rules, with all proof records fixed.

The local wasm-dev.json is a byte-for-byte copy of bench/contracts/wasm-dev.json
at ANRGUSC/wasm2lean cd6b4510d1ea3a59ec2ab8a7826ffed5949e2c5f. The shared
scorecard omits the named premises and the private ranges of each theorem.
The labels are decoded using lean/Wasm2Lean/Contract/Check.lean at the run
commit below. This calculation does not rerun the prover or remove hypotheses
from any theorem. "No private ranges" requires an empty written list.
"""
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
RUN = '69f617baf270960caa9d7dabf2e6032a2b556238'
DIGEST = 'd3c48735bea0f8663e5da2fe48da1357f1b6f106a8124c4f7ab2c32402d01104'
STACK = re.compile(
    r'global 0 \(the stack pointer\) has its start value [0-9]+; every function '
    r'of the module puts it back before it returns, but a call that traps may not')
DATA = 'the data segments are in memory as in the file, which an earlier call or the host can change'
OTHERS = ('rv2lean-rv32imc', 'cortexm2lean-armv6m', 'cortexm2lean-armv7m')
IDS = {f'D{i:02d}' for i in range(1, 51)}


def compute(results):
    raw = (HERE / 'wasm-dev.json').read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError('Wasm source differs from the pinned artifact')
    artifact = json.loads(raw)

    def rows(record):
        if record['side'] != 'development' or set(record['functions']) != IDS:
            raise ValueError('expected the 50 development functions')
        return record['functions']

    shared = {tool: json.loads((results / (tool + '-dev.json')).read_bytes())
              for tool in ('wasm2lean-wasm', *OTHERS)}
    if artifact['commit'] != RUN or shared['wasm2lean-wasm']['commit'] != RUN:
        raise ValueError('wrong Wasm run commit')
    pooled = rows(shared['wasm2lean-wasm'])
    common = IDS.copy()
    for tool in OTHERS:
        common &= {i for i, row in rows(shared[tool]).items()
                   if row['label'] == 'unconditional'}
    by_rule = {'no named start values': set(), 'stack allowed': set(),
               'stack and data allowed': set()}
    empty_frame = set()
    for i, row in rows(artifact).items():
        if any(pooled[i][key] != row[key] for key in ('label', 'admitted', 'import', 'agree')):
            raise ValueError(f'{i}: mismatch with shared record')
        if row['label'] not in ('unconditional', 'conditional'):
            continue
        premises = row['premises']
        if any(p != DATA and not STACK.fullmatch(p) for p in premises):
            raise ValueError(f'{i}: unknown premise')
        if (DATA in premises) != (row['label'] == 'conditional'):
            raise ValueError(f'{i}: unexpected conditionality')
        if not row['written']:
            empty_frame.add(i)
        if not premises:
            by_rule['no named start values'].add(i)
        if DATA not in premises:
            by_rule['stack allowed'].add(i)
        by_rule['stack and data allowed'].add(i)
    return by_rule, common, empty_frame


def main():
    by_rule, common, empty_frame = compute(HERE.parents[0] / 'results')
    print('Wasm admission sensitivity (development, 50 functions, fixed records)')
    print('Rule | Wasm | joint | Wasm with no private ranges | joint with no private ranges')
    previous = set()
    for policy, ids in by_rule.items():
        print(policy, len(ids), len(ids & common), len(ids & empty_frame),
              len(ids & common & empty_frame), sep=' | ')
        print('  Wasm additions:', *sorted(ids - previous))
        print('  Joint additions:', *sorted((ids - previous) & common))
        previous = ids


if __name__ == '__main__':
    main()
