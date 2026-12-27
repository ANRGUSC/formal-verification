#!/usr/bin/env python3
"""Build RESULTS.md from results/*.json. Counts stay apart: nothing is averaged across measures or tools."""
import json, pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent
FORMS = {'RV32IMC': 75, 'A64': 281, 'ARMv6-M': 82, 'ARMv7-M': 225, 'Wasm core 1.0': 172}
LABELS = ['unconditional', 'restricted', 'conditional', 'contradicted', 'unsupported', 'inconclusive']
def pct(a, b): return f'{a}/{b} ({100 * a / b:.1f}%)'
def check(p, d):
    def need(ok, why):
        if not ok: sys.exit(f'{p.name}: {why}')
    need(d.get('scorecard') == 1, 'scorecard must be 1'); need(re.fullmatch('[0-9a-f]{40}', d['commit']), 'commit must be 40 hex digits')
    need(d['side'] in ('development', 'held-out'), 'side'); need(d['profile'] in FORMS, 'profile')
    c = 'D' if d['side'] == 'development' else 'H'
    if 'forms' in d:
        f = d['forms']
        need(all(type(f.get(k)) is int for k in ('total', 'modelled', 'validated')), 'forms counts')
        need(f['total'] == FORMS[d['profile']], 'forms.total'); need(0 <= f['validated'] <= f['modelled'] <= f['total'], 'forms counts')
    if 'functions' in d:
        F = d['functions']; need(sorted(F) == [f'{c}{i:02}' for i in range(1, 51)], 'functions must hold all 50 ids')
        for k, x in F.items():
            need('label' not in x or x['label'] in LABELS, k + ' label')
            need(type(x.get('import')) is bool, k + ' import must be a boolean')
            for field in ('agree', 'admitted'):
                if field in x:
                    value = x[field]
                    need(type(value) is int and 0 <= value <= 200, k + ' counts ' + field)
            need(x.get('import') or not x.get('agree'), k + ' agrees without import')
            need(x['import'] or x.get('label') not in ('unconditional', 'restricted', 'conditional'), k + ' proof without import')
            need(x['import'] or not x.get('admitted'), k + ' admitted without import')
            # Successful replay alone cannot establish proof admission (measure 6).
            if d['side'] == 'development' and x.get('label') in ('unsupported', 'inconclusive'):
                need(not x.get('admitted'), k + ' admitted without a proving theorem')
            need(x.get('label') not in LABELS[3:] or x.get('cause'), k + ' needs a cause')
            need(x.get('label') != 'unconditional' or x.get('admitted', 200) == 200, k + ' unconditional but not all admitted')
        for m in ('agree', 'label', 'admitted'): need(len({m in x for x in F.values()}) == 1, m + ' is given for some functions only')
    if 'programs' in d:
        P = d['programs']; w = [f'P{c}{i}' for i in range(1, 6)] if not d['profile'].startswith('ARM') else [f'P{c}1', f'P{c}2', f'P{c}3', f'C{c}1', f'C{c}2']
        need(sorted(P) == sorted(w), 'programs must be ' + ', '.join(w))
        for k, x in P.items():
            need(x['label'] in LABELS and (x['label'] not in LABELS[3:] or x.get('cause')), k)
            # An absent flag must never silently award automatic development credit.
            if d['side'] == 'development' and x['label'] == 'unconditional':
                need('assisted' in x, k + ' assisted is required for measure 5 credit')
            need('assisted' not in x or type(x['assisted']) is bool, k + ' assisted must be a boolean')
    return d
def row(d):
    F = list(d.get('functions', {}).values()); P = list(d.get('programs', {}).values()); f = d.get('forms'); n = 'not measured'
    return [f"[{d['tool']}]({d['evidence']})", d['profile'],
            pct(f['validated'], f['total']) + (f", {f['modelled'] - f['validated']} more modelled only" if f['modelled'] > f['validated'] else '') if f else n,
            pct(sum(x['import'] for x in F), 50) if F else n,
            pct(sum(x.get('agree', 0) == 200 for x in F), 50) if F and 'agree' in F[0] else n,
            pct(sum(x['label'] == 'unconditional' for x in F), 50) if F and 'label' in F[0] else n,
            f"automatic {pct(sum(x['label'] == 'unconditional' and not x.get('assisted', False) for x in P), 5)}, assisted {pct(sum(x['label'] == 'unconditional' and x.get('assisted', False) for x in P), 5)}" if P else n,
            pct(sum(x['admitted'] for x in F), 10000) if F and 'admitted' in F[0] else n]
def case(d):
    """A case study is a table of its own, outside the six measures."""
    o = [f"## Case study: {d['tool']}", '', d['about'], '']
    for c in d['chains']:
        for w, *x in c['rows']: assert all(y is None or 0 <= y[0] <= y[1] and y[1] == n for y, n in zip(x, (80, 20))), w
        o += [f"**[{c['name']}]({c['evidence']})**", '', '| Step | Development | Held out, seen before |', '|---|---|---|']
        o += [f"| {w} | " + ' | '.join(pct(*y) if y else 'not run yet' for y in x) + ' |' for w, *x in c['rows']] + ['', c['note'] + '.', '']
    return o
def totals(t):
    """The held-out side while one tool is not frozen: counts only, no function by its id."""
    o = [t['about'], '', '| Tool | Profile | 2 Exact-byte import | 3 Reference agreement | 4 Checked properties | 6 Proof admission |', '|' + '---|' * 6]
    for r in t['rows']:
        assert sum(r['labels'].values()) == 50 and set(r['labels']) == set(LABELS), r['tool']
        o += [f"| {r['tool']} | {r['profile']} | " + ' | '.join((pct(r['import'], 50), pct(r['agree'], 50), pct(r['labels']['unconditional'], 50), pct(r['admitted'], 10000))) + ' |']
    o += ['', 'Labels behind measure 4:', '', '| Tool | Profile | ' + ' | '.join(LABELS) + ' | contradicted, found by the tool |', '|' + '---|' * (3 + len(LABELS))]
    o += [f"| {r['tool']} | {r['profile']} | " + ' | '.join(str(r['labels'][l]) for l in LABELS) + f" | {r['contradicted_by_tool']} |" for r in t['rows']]
    return o + [''] + ['- ' + n for n in t['notes']] + ['']


def load_result(p):
    """Reject ambiguous result objects before computing any measures."""
    def unique(pairs):
        record = dict(pairs)
        if len(record) != len(pairs):
            sys.exit(f'{p.name}: duplicate JSON key')
        return record

    return check(p, json.loads(p.read_text(), object_pairs_hook=unique))


def main():
    D = [load_result(p) for p in sorted((H / 'results').glob('*.json'))]
    o = ['# CC2Lean results', '', '*In progress: rows appear as each tool reports.*', '', '*Made by `make_scorecard.py` from the files in `results/`. The rules are in [SCORECARD.md](SCORECARD.md). Measures and tools are never averaged.*', '']
    for s in ('development', 'held-out'):
        R = [d for d in D if d['side'] == s]; o += [f'## {s.capitalize()} side', '']
        T = H / 'held-out-totals.json'
        if s == 'held-out' and T.exists(): o += totals(json.loads(T.read_text()))
        if not R: o += [] if T.exists() and s == 'held-out' else ['No results yet.', '']; continue
        o += ['| Tool | Profile | 1 Instruction semantics | 2 Exact-byte import | 3 Reference agreement | 4 Checked properties | 5 Complete guarantees | 6 Proof admission |', '|' + '---|' * 8]
        o += ['| ' + ' | '.join(row(d)) + ' |' for d in R] + ['']
        L = [d for d in R if d.get('functions') and 'label' in next(iter(d['functions'].values()))]
        if L:
            o += ['Labels behind measure 4:', '', '| Tool | Profile | ' + ' | '.join(LABELS) + ' |', '|' + '---|' * (2 + len(LABELS))]
            o += [f"| {d['tool']} | {d['profile']} | " + ' | '.join(str(sum(x['label'] == l for x in d['functions'].values())) for l in LABELS) + ' |' for d in L] + ['']
        N = [f"- {d['tool']}, {d['profile']}: {n}." for d in R for n in d.get('notes', [])]
        if N: o += ['Notes:', ''] + N + ['']
    o += ['**How to read it**', '',
          '- **Ceilings:** a tool that makes no mistake reaches 45 of 50 functions on the development side and 47 of 50 on the held-out side. The original code of the others contradicts its own documentation. One program on each side does so too, which leaves 4 of 5. On ARMv6-M the development side leaves 3 of 5, because one more frozen program is ARMv7-M code.',
          '- **Samples:** the inputs on which the original code breaks its documentation are left out of the 200 samples, so measures 3 and 6 do not show them. Measure 4 does.',
          '- **Assumed by every unconditional proof:** for machine code the calling convention, a valid stack and return address, and valid memory as the contract names it. For Wasm the instance, its memory and its imports.',
          '- **Outside every theorem:** the compiler and the operating system or board, concurrency, and whether the model of the instructions is right. Measures 1 and 3 test that last point.',
          '- **Measure 5:** automatic proofs come from the tool alone, assisted ones were written by an agent with the tool.', '']
    for p in sorted((H / 'case-studies').glob('*.json')): o += case(json.loads(p.read_text()))
    (H / 'RESULTS.md').write_text('\n'.join(o)); print('\n'.join(o))
if __name__ == '__main__': main()
