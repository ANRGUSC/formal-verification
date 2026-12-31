#!/usr/bin/env python3
"""Run one shard with the tool's own row driver, one function at a time on two cores: rows.py TOOL TOOL_DIR PROFILE IMAGES OUT ID...

OUT/rows/ID.json is the tool's own row with `hosted` added. OUT/logs/ID holds the prover's messages, and only for a function that is not
one of the five contract conflicts and has no breaking input: such an input may show a fault of another project and is never uploaded.
The exit status is 0 whenever every function has a row, whatever its label."""
import json, os, pathlib, re, subprocess as sp, sys, time, traceback
import safe
tool, root, profile, images, out, *ids = sys.argv[1:]
root, images, out = (pathlib.Path(x).resolve() for x in (root, images, out))
coh = pathlib.Path(os.environ['CC2LEAN_COHORT'])
work = pathlib.Path('/home/claude/run/work')
# Given inputs for D12 to D15 (inputs/README.md says where they come from); without the file these four stay open here
GIVEN = pathlib.Path(__file__).resolve().parent.parent / 'inputs' / 'dev-conflict-inputs.json'
os.environ.pop('CC2LEAN_COUNTEREXAMPLES', None)
if GIVEN.is_file():
    os.environ['CC2LEAN_COUNTEREXAMPLES'] = str(GIVEN)
CONFLICTS = {'D12', 'D13', 'D14', 'D15', 'D35'}
PROVED, broken = ('unconditional', 'conditional', 'start-data'), []  # 'start-data': scorecard v1.1 class, proved from the image's start data
for d in ('rows', 'logs'):
    (out / d).mkdir(parents=True, exist_ok=True)
work.mkdir(parents=True, exist_ok=True)


def two_cores():
    """Two logical CPUs on different physical cores, if the runner has them."""
    seen = {}
    for c in sorted(os.sched_getaffinity(0)):
        f = pathlib.Path(f'/sys/devices/system/cpu/cpu{c}/topology/thread_siblings_list')
        seen.setdefault(f.read_text() if f.exists() else c, c)
    picked = (list(seen.values()) + sorted(os.sched_getaffinity(0) - set(seen.values())))[:2]
    return ','.join(map(str, picked))


CPUS = two_cores()
print('cores', CPUS, flush=True)


def call(cmd, i, **env):
    with open(work / f'{i}.console', 'w') as f:
        return sp.run(['taskset', '-c', CPUS, *map(str, cmd)], cwd=root, env=dict(os.environ, **env), stdout=f, stderr=f).returncode


def rv(i):
    code = call([sys.executable, pathlib.Path(__file__).with_name('rv_one.py'), root, images, work / 'rv', i], i)
    row = json.loads((work / 'rv' / i / 'hosted-row.json').read_text())
    s = row['seconds']
    secs = s.get('together', s.get('prove'))
    if row['cause'] in ('the runner failed on this function',) or code:
        broken.append(i)
    return row, secs, s.get('judge'), row.pop('peak_mb'), row.get('elf_sha256'), 'refuses' in row['cause'] + row.get('refute_cause', '')


def arm(i):
    key = 'CORTEXM' if tool == 'cortexm2lean' else 'ARM2LEAN'
    ev = work / 'evidence' / i
    call([sys.executable, 'bench/prove.py', f'{profile}/{i}' if key == 'CORTEXM' else i], i,
         **{f'{key}_WORK': str(images), f'{key}_EVIDENCE': str(ev), 'PROVE_PARALLEL': '1'})
    f = json.loads((ev / 'proofs-dev.json').read_text())['functions']
    row = (f[profile] if key == 'CORTEXM' else f)[i]
    if row.get('cause', '').startswith(('the runner failed', 'not built', 'this build is not')):
        broken.append(i)
    return row, row['seconds'], row.get('check_seconds'), row['peak_mb'], row['elf_sha256'], 'separate check refuses' in row.get('cause', '')


def wasm(i):
    r = work / f'{i}.rows.json'
    call([sys.executable, 'bench/contracts/run.py', coh, images, work / 'wasm', i, '-j', '1', '-t', '300', '--json', r], i)
    row, = json.loads(r.read_text())
    if row['cause'] == 'error in the runner':
        broken.append(i)
    return row, row.get('seconds'), None, max(row.get('rss_mb') or 0, row.get('refute_rss_mb') or 0) or None, row.get('sha256'), 'refused' in row['cause'] + row.get('refute_cause', '')


# messages that may be uploaded, for each tool, as patterns below the work folder; nothing about a search or a refutation
LOGS = {'rv2lean': ('rv/{i}', r'(Meets.*|D\d\d|D\d\d\.(probe|contract)|S.*|import|prove|build|contract|load|compare|judge|judged?.*|admit)\.(log|error)'),
        'cortexm2lean': ('IMAGES/proofs/{p}/{i}', r'(messages|error)\.txt'), 'arm2lean': ('IMAGES/proofs/{i}', r'(messages|error)\.txt'),
        'wasm2lean': ('wasm/{i}', r'(lean|check)\.log')}


def logs(i, row):
    """Copies the messages for the artifact and returns the lines that may be committed."""
    if i in CONFLICTS or row['label'] == 'contradicted' or {'input', 'lean_refuted', 'refute_cause'} & set(row) or (work / 'rv' / i / 'evidence.json').exists():
        return []
    lines = []
    where, what = LOGS[tool]
    d = work / where.format(i=i, p=profile) if not where.startswith('IMAGES') else images / where.format(i=i, p=profile)[7:]
    for f in sorted(d.iterdir()) if d.is_dir() else []:
        if f.is_file() and re.fullmatch(what, f.name) and not re.search('refut|given|intended|evidence', f.name, re.I):
            (out / 'logs' / i).mkdir(exist_ok=True)
            data = f.read_bytes()
            (out / 'logs' / i / f.name).write_bytes(data if len(data) < 4_000_000 else data[:2_000_000] + b'\n... cut ...\n' + data[-2_000_000:])
            part = safe.tail(data[-2_000_000:].decode(errors='replace'), str(root))
            lines += [f'-- {f.name}', *part] if part else []
    return lines[-60:]


table = ['| id | label | judge | seconds | judge s | peak MB | cause |', '|---|---|---|---|---|---|---|']
one = {'rv2lean': rv, 'cortexm2lean': arm, 'arm2lean': arm, 'wasm2lean': wasm}[tool]
cpu = next((l.split(':')[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name')), '')
for i in ids:
    t = time.time()
    try:
        row, secs, check, mb, elf, refused = one(i)
    except Exception:
        traceback.print_exc()
        broken.append(i)
        print(f'::error::{i}: the driver left no row')
        c = work / f'{i}.console'
        if i not in CONFLICTS and c.exists():
            (out / 'setup').mkdir(exist_ok=True)
            (out / 'setup' / f'driver-{i}.txt').write_text('\n'.join(safe.tail(c.read_text(errors='replace'), str(root))) + '\n')
        continue
    accepted = row['label'] in PROVED or row['label'] == 'contradicted' and (row.get('lean_refuted') or row.get('claim') == 'fails')
    judge = 'refused' if refused else 'accepted' if accepted else '-'
    row['hosted'] = {'id': i, 'tool': tool, 'profile': profile, 'tool_commit': os.environ.get('TOOL_COMMIT'), 'label': row['label'], 'judge': judge, 'seconds': secs,
                     'judge_seconds': check, 'peak_mb': mb and round(mb), 'image_sha256': elf, 'wall_seconds': round(time.time() - t, 1), 'cpu': cpu, 'cores': CPUS}
    row['hosted']['log_tail'] = logs(i, row)
    (out / 'rows' / f'{i}.json').write_text(json.dumps(row, indent=1) + '\n')
    table.append(f"| {i} | {row['label']} | {judge} | {secs} | {'' if check is None else check} | {mb and round(mb)} | {row.get('cause', '')} |")
    print(table[-1], flush=True)
text = '\n'.join([f'### {tool} {profile}', f'{os.environ.get("TOOL_COMMIT", "")}, one function at a time on cores {CPUS} of {cpu}', '', *table, ''])
if os.environ.get('GITHUB_STEP_SUMMARY'):
    with open(os.environ['GITHUB_STEP_SUMMARY'], 'a') as f:
        f.write(text)
if broken:
    raise SystemExit('the runner or the setup failed on ' + ' '.join(sorted(set(broken))))
