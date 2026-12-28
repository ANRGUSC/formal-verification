"""Post hoc caller policies on the published development data.

An address filter says nothing about ownership or actual writes.
A separate normal-return test assumes the documented proof generator.
"""
from collections import defaultdict
import json
import re

import premises


def depth(row):
    """Least K covering all listed exceptions in [max(0, SP-K), SP)."""
    spans = row['written']
    if not spans:
        return 0
    starts = [int(re.search(r'start value (\d+)', p).group(1))
              for p in row['premises'] if premises.STACK.fullmatch(p)]
    if len(starts) != 1:
        return None
    sp, = starts
    if not all(0 <= lo < hi <= sp for lo, hi in spans):
        return None
    return sp - min(lo for lo, hi in spans)


def compute():
    rules, native, empty = premises.compute(premises.HERE.parent / 'results')
    rows = json.loads((premises.HERE / 'wasm-dev.json').read_bytes())['functions']
    steps = defaultdict(list)
    for i in sorted(rules['stack allowed'] & native):
        steps[depth(rows[i])].append(i)
    # Sufficient conditions only. For a data premise, assume datChk from
    # the successful generator path and require no private exceptions.
    # The subset with no data premise needs neither of those conditions.
    simple = native & rules['stack allowed']
    data = (native & rules['stack and data allowed'] & empty) - simple
    return steps, simple, data, native - simple - data


def report():
    steps, simple, data, unresolved = compute()
    print('Development, recorded stack policy. Minimum permitted depth below named SP | count so far | additions')
    total = 0
    for k in sorted(k for k in steps if k is not None):
        total += len(steps[k])
        print(k, total, *steps[k])
    print('No finite depth qualifies:', *steps.get(None, ()))
    print('Readiness on normal return, assuming the generator path and no interference')
    print('No data premise', len(simple), 'empty private exceptions with data', *sorted(data),
          'unresolved', *sorted(unresolved))


if __name__ == '__main__':
    report()
