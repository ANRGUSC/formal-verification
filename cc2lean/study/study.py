"""Regenerate the matched-contract analysis offline from pinned public records."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re
from statistics import median
import premises
import reuse
import intervals

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
IDS = [f'D{i:02}' for i in range(1, 51)]
SPEC = {'M6': 'cortexm2lean-armv6m', 'M7': 'cortexm2lean-armv7m',
        'RV': 'rv2lean-rv32imc', 'W': 'wasm2lean-wasm', 'A64': 'arm2lean-a64'}
FULL = 'unconditional'
CATS = {
    'time': ['time limit', 'proof: time limit', 'symbolic run: time limit'],
    'space': ['memory limit', 'proof: memory limit of 6 GB'],
    'instruction': ['no rule for an instruction'],
    'address or bound': ['load from a table at an unknown index', 'memory bound not proved',
        'access that could not be placed', 'symbolic run: an address is not in a region, the frame or the data of the file',
        'symbolic run: no small range for a value that is used as an address or a bound',
        'symbolic run: the length of a region is not derived'],
    'region contents': ['region content not solved'],
    'step or split cap': ['too many splits', 'symbolic run: more than 400000 symbolic steps'],
    'residual goal': ['contract goal not solved', 'the proof fails', 'a case stays open',
                      'proof: an arithmetic goal at the end of a path stays open'],
}
MAP = {c: group for group, msgs in CATS.items() for c in msgs}


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def diagnose(row):
    if row['label'] == 'inconclusive':
        return MAP[row['cause']]  # unknown reasons fail closed
    return {FULL: 'full', 'conditional': 'start data', 'contradicted': 'contradiction'}[row['label']]


def unique(items):
    obj = dict(items)
    require(len(items) == len(obj), 'duplicate JSON key')
    return obj


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def check():
    for line in (HERE / 'SHA256SUMS').read_text().splitlines():
        digest, path = line.split()
        require(hashlib.sha256((HERE / path).read_bytes()).hexdigest() == digest, path)


def held():
    # Read published counts only. No individual rows or overlap calculations.
    section = (ROOT / 'RESULTS.md').read_text().split('## Held-out side')[1].split('**How to read it**')[0]
    lines = [s.strip('|').split('|') for s in section.splitlines()
             if s.startswith(('| CortexM2Lean |', '| RV2Lean |', '| Wasm2Lean |'))]
    require(len(lines) == 8, 'published aggregate rows')
    for k, first, second in zip(['ARMv6-M', 'ARMv7-M', 'RV32IMC', 'Wasm core 1.0'], lines[:4], lines[4:]):
        require(first[:2] == second[:2] and first[1].strip() == k, 'profile order')
        counts = list(map(int, second[2:]))
        a, b, p = [int(v.split('/')[0]) for v in first[2:5]]
        require(sum(counts[:6]) == 50 and counts[0] == p, k)
        print(k, a, b, *counts, sep=' | ')


def run(out):
    check()
    print('Held-out totals only | import | agree | full | restricted | conditional | contradicted | unsupported | unresolved | tool-found')
    held()
    manifest = read(ROOT / 'cohort/dev.json')
    require(manifest['side'] == 'dev' and [f['id'] for f in manifest['functions']] == IDS, 'manifest')
    fs = {f['id']: f for f in manifest['functions']}
    with (HERE / 'features.csv').open() as stream:
        features = list(csv.DictReader(stream))
    require([r['id'] for r in features] == IDS, 'features')
    data = {k: read(ROOT / 'results' / (slug + '-dev.json')) for k, slug in SPEC.items()}
    for k, record in data.items():
        require(record['side'] == 'development' and sorted(record['functions']) == IDS, k)
    scored = {k: rec['functions'] for k, rec in data.items() if k != 'A64'}
    sets = {k: {i for i in IDS if rows[i]['label'] == FULL} for k, rows in scored.items()}
    joint = set.intersection(*sets.values())
    success = [*sets.values(), joint]

    def count(ids):
        return [len(ids)] + [len(s & ids) for s in success]

    def table(key, ids):
        print(key, *count(ids), sep=' | ')

    print('Development | import | agree | full | restricted | conditional | contradicted | unsupported | inconclusive')
    for k, record in data.items():
        rows = list(record['functions'].values())
        labels = Counter(r.get('label') for r in rows)
        print(k, sum(r['import'] for r in rows), sum(r['agree'] == 200 for r in rows),
              *([labels[x] for x in [FULL,'restricted','conditional','contradicted','unsupported','inconclusive']]
                if k != 'A64' else ['unscored']), sep=' | ')
    print('Subgroup | n | M6 | M7 | RV | W | all')
    table('all', set(IDS))
    projects = {p: {i for i in IDS if fs[i]['project'] == p} for p in manifest['projects']}
    for name, ids in projects.items():
        print(name, *count(ids), 'omit', *count(set(IDS) - ids), sep=' | ')
    print('Equal-weight project mean (nonempty)', sum(len(ids & joint)/len(ids) for ids in projects.values() if ids)
          / sum(bool(ids) for ids in projects.values()))
    table('omit top three jointly', set(IDS) - projects['libmodbus'] - projects['qcbor'] - projects['byteorder'])
    for lang in ['c', 'rust']:
        table(lang, {i for i in IDS if fs[i]['lang'] == lang})
    for field in ['loop_token','arrow_or_bracket','call_like']:
        table(field, {r['id'] for r in features if r[field] == '1'})
    lengths = {i: f['lines'][1]-f['lines'][0]+1 for i,f in fs.items()}
    print('Source lines min/median/max', min(lengths.values()),median(lengths.values()),max(lengths.values()))
    for lo, hi in [(3,5),(6,10),(11,20),(21,40)]:
        table(f'{lo}-{hi}', {i for i in IDS if lo <= lengths[i] <= hi})
    print('Joint pattern M6 M7 RV W (1=full)')
    masks = {i: ''.join('1' if i in s else '0' for s in sets.values()) for i in IDS}
    for mask, n in sorted(Counter(masks.values()).items()):
        print(mask,n,*[i for i in IDS if masks[i]==mask])
    for group in ['full','start data','contradiction',*CATS]:
        print(group, *[sum(diagnose(d)==group for d in rows.values()) for rows in scored.values()], sep=' | ')

    arm = read(HERE / 'proofs-dev.json')['functions']
    replay = read(HERE / 'cohort-dev.json')['functions']
    am = read(HERE / 'arm-manifest.json')['images']
    rv = read(HERE / 'rv-dev.json')['functions']
    old = read(HERE / 'wasm-baseline.json')['functions']
    wm = read(ROOT / 'runners/wasm2lean/manifest.json')['modules']
    rm = read(ROOT / 'runners/rv2lean/manifest.json')['images']
    for rows in [*arm.values(), *replay.values(), *am.values(), rv, old, wm, rm]:
        require(sorted(rows) == IDS, 'supplement ID set')
    result = []
    details = []
    for i, feat in zip(IDS, features):
        f = fs[i]
        digests = [rm[i],wm[i],am['armv6m'][i],am['armv7m'][i]]
        for field in ('contract_sha256','samples_sha256','source_sha256','shim_sha256'):
            values = {m[field] for m in digests}
            require(len(values)==1 and re.fullmatch('[0-9a-f]{64}', next(iter(values))), (i,field))
        require(f['source_sha256']==feat['source_sha256']==rm[i]['source_sha256'], i)
        require(round(sum(rv[i]['seconds'].values()),1)==scored['RV'][i]['seconds'], i)
        require((rv[i]['label']==FULL)==(i in sets['RV']), i)
        result.append(dict(id=i,project=f['project'],name=f['name'],lang=f['lang'],lines=lengths[i],
            **feat_for_matrix(feat),**{p:t[i]['label'] for p,t in scored.items()},joint=int(i in joint)))
        for p, rows in scored.items():
            row=rows[i]
            detail=dict(id=i,profile=p,label=row['label'],diagnosis=diagnose(row),reported=row['cause'],
                        tool_label=row['label'],tool_cause=row['cause'])
            if p in ('M6','M7'):
                key = 'armv'+p[1]+'m'
                a,b,m = arm[key][i],replay[key][i],am[key][i]
                require(a['contract_sha256']==m['contract_sha256'] and
                        a['elf_sha256']==b['elf_sha256']==m['elf_sha256'],(i,key))
                require(a['signature_sha256']==arm['armv6m'][i]['signature_sha256'], i)
                require((a['label']==FULL)==(i in sets[p]),i)
                detail.update(tool_label=a['label'],tool_cause=a.get('cause',''),
                              instructions=b['instructions'],replay_s=b['seconds'],replay_peak_mb=b['peak_mb'],
                              prove_s=a['seconds'],proof_peak_mb=a['peak_mb'],check_s=a.get('check_seconds',''))
            if p=='RV':
                detail.update(tool_label=rv[i]['label'],tool_cause=rv[i]['cause'],
                              **{k+'_s':v for k,v in rv[i]['seconds'].items()})
            if p=='W':
                detail.update(reported_s=row['seconds'], baseline=old[i]['cause'])
            details.append(detail)
    print('Four manifests agree on source, shim, contract and sample hashes for',len(result))
    print('RV old adapter vs scored ELF matches',sum(rm[i]['elf_sha256']==rv[i]['elf_sha256'] for i in IDS))
    print('RV success frame range', min(rv[i]['frame'] for i in sets['RV']),max(rv[i]['frame'] for i in sets['RV']))
    for p in ('RV','W'):
        times = {i:r['seconds'] for i,r in scored[p].items()}
        print(p,'over 300s', [i for i in IDS if times[i]>300], 'max',max(times.values()),
              'max among full',max(times[i] for i in sets[p]))
    print('D48 RV',rv['D48']['seconds'])
    for p,k in zip(('M6','M7'),('armv6m','armv7m')):
        rows = arm[k]
        print(p, 'max proof, check, peak MB, count >6144, max sum of published stages for full')
        print(max(r['seconds'] for r in rows.values()),max(r.get('check_seconds',0) for r in rows.values()),
              max(r['peak_mb'] for r in rows.values()),sum(r['peak_mb']>6144 for r in rows.values()),
              round(max(rows[i]['seconds']+rows[i]['check_seconds']+replay[k][i]['seconds'] for i in sets[p]),1))
    print('Arm instruction counts and proof seconds for differing full labels')
    for i in sorted(sets['M6'] ^ sets['M7']):
        print(i, *( (replay[k][i]['instructions'], arm[k][i]['seconds'],arm[k][i].get('cause','')) for k in arm))
    print('D43 bytes checked',*[arm[k]['D43']['bytes_checked'] for k in arm])
    print('Arm instructions M6>M7 across dev', sum(replay['armv6m'][i]['instructions']>replay['armv7m'][i]['instructions'] for i in IDS))
    print('Earlier Wasm full',sum(r['label']==FULL for r in old.values()))
    for group in ('not attempted','summary','the original'):
        sel = {i for i in IDS if old[i]['cause'].startswith(group)}
        table('old Wasm: '+group,sel)
        print('new Wasm full:', *sorted(sel & sets['W']))
    for p, rows in scored.items():
        require(all(d['admitted'] == (200 if d['label'] == FULL else 0)
                    for d in rows.values()), p + ' admission')
    print('Admission matches 200 times full status on all 200 rows')
    premises.main()
    reuse.report()
    intervals.report()
    if out:
        out.mkdir(parents=True,exist_ok=True)
        for name,records in [('matrix',result),('diagnoses',details)]:
            with (out/(name+'.csv')).open('w',newline='') as stream:
                keys = list(dict.fromkeys(key for r in records for key in r))
                writer = csv.DictWriter(stream,fieldnames=keys,lineterminator='\n')
                writer.writeheader()
                writer.writerows(records)


def feat_for_matrix(row):
    return {k:v for k,v in row.items() if k not in ('id','source_sha256')}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,help='also regenerate matrix.csv and diagnoses.csv here')
    run(parser.parse_args().out)
