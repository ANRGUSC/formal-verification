"""Reference runs alone: does each final file meet its contract's exit on the 200 samples (return)?"""
import collections, sys
from common import *; from importer import Elf; from calls import *
for f in FUNCS:
    i = f['id']; c = contract(i); e = Elf(WORK / i / 'image.elf'); R = Reference(e.segs, e.entry); n = collections.Counter()
    for k, s in enumerate(samples(i, c['params'])): n[R.run(Call(i, k, c['params'], s))[0]] += 1
    print(i, dict(n), len(R.base), e.text[1])
