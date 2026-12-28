"""Cross stack, data and frame policies on the fixed development evidence."""
from collections import Counter
import json

import premises

HERE = premises.HERE


def report():
    rules, native, no_exceptions = premises.compute(HERE.parent / 'results')
    maximal = rules['stack and data allowed']
    raw = json.loads((HERE / 'wasm-dev.json').read_bytes())['functions']
    dev = json.loads((HERE.parent / 'cohort/dev.json').read_bytes())
    projects = {r['id']:r['project'] for r in dev['functions']}
    remaining = {i for i,p in projects.items() if p not in {'libmodbus','byteorder','qcbor'}}
    print('Stack, data allowed | W | joint | W empty | joint empty | joint outside three projects | joint IDs')
    for stack, data in [(False,False),(True,False),(False,True),(True,True)]:
        eligible = {i for i in maximal if all(data if p == premises.DATA else stack for p in raw[i]['premises'])}
        joint = eligible & native
        print(int(stack),int(data),'|',len(eligible),'|',len(joint),'|',len(eligible & no_exceptions),
              '|',len(joint & no_exceptions),'|',len(joint & remaining),'|', *sorted(joint))
    base, standard = rules['no named start values'],rules['stack allowed']
    gains = (standard - base) & native
    print('Joint gains from stack exemption by project',sorted(Counter(projects[i] for i in gains).items()))
    print('Joint losses when excluding private exceptions',*sorted((standard & native)-no_exceptions))
    print('Among them, rows with no named start values',*sorted((base & native)-no_exceptions))
    for i in sorted(maximal & native):
        if raw[i]['premises'] or raw[i]['written']:
            print(i,projects[i],raw[i]['premises'],raw[i]['written'])


if __name__ == '__main__':
    report()
