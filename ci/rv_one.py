#!/usr/bin/env python3
"""One function through RV2Lean's own row logic (`one` in benchmarks/contracts/run.py) on an image that ci/images.py has checked:
rv_one.py TOOL_DIR IMAGES WORK ID.   run.py itself reports no memory, so the peak is read from the tool's own sampling."""
import json, pathlib, shutil, sys
root, images, work, name = sys.argv[1:]
root, images, work = (pathlib.Path(x).resolve() for x in (root, images, work))
sys.path[:0] = [str(root / 'benchmarks/contracts'), str(root / 'tools')]
import contract as prover, os, run
peak, resident = [0], prover.resident


def sampled(group):
    r = resident(group)
    peak[0] = max(peak[0], r)
    return r


prover.resident = sampled


class Checked:
    def build(self, name, out):
        shutil.copyfile(images / name / 'image.elf', out / 'image.elf')
        return out / 'image.elf', []


row = run.one(run.Cohort(pathlib.Path(os.environ['CC2LEAN_COHORT'])), Checked(), name, work / name, None)
row['peak_mb'] = peak[0] // 1024
(work / name / 'hosted-row.json').write_text(json.dumps(row, indent=1) + '\n')
