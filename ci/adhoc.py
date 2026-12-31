#!/usr/bin/env python3
"""A script from a tool's branch on a hosted runner, for adhoc.yml (see HOSTED-ROWS.md, "Scripts on hosted runners").

    adhoc.py plan LIST            LIST: the request files that the push added, separated by NUL. Checks the one request, writes GITHUB_OUTPUT.
    adhoc.py run TOOL_DIR OUT     runs the script (request in ADHOC_*), writes OUT/output.txt, OUT/status.json, OUT/files/
    adhoc.py collect ARTIFACT BRANCH_DIR   (job `publish`) puts a result into a checkout of the results branch, as data

Everything that is uploaded or committed is public. The script's own output goes to a file on the runner and never to the job's log or the
artifact: only the end of it, after the cleaning of safe.py, and the files that the script put into $ADHOC_OUT, leave the runner."""
import collections, json, os, pathlib, re, subprocess as sp, sys, threading, time
TOOLS = {'rv2lean': '.lake', 'cortexm2lean': '.lake', 'wasm2lean': 'lean/.lake', 'arm2lean': '.lake'}
NAME = r'[A-Za-z0-9][A-Za-z0-9._-]{0,80}'
ARG = r'[A-Za-z0-9_./:=,@%+-]{1,200}'
MINUTES, MAX_MINUTES = 20, 45
LINES, RAW_LINES, OUTPUT_BYTES = 400, 5000, 100_000        # lines that are published; lines of the end that are cleaned; size of output.txt
FILES, FILES_BYTES = 20, 1_000_000                          # files of $ADHOC_OUT
MEMORY_MB = 6144
STATUS = {'name': str, 'tool': str, 'tool_commit': str, 'script': str, 'args': list, 'build': bool, 'minutes': int, 'stage': str, 'exit_code': int, 'timed_out': bool,
          'seconds': float, 'peak_mb': int, 'cgroup_peak_mb': int, 'memory_limit_mb': int, 'oom_kills': int, 'cores': str, 'cpu': str, 'lines_total': int,
          'lines_published': int, 'lines_left_out': int, 'output_bytes_total': int, 'files': list, 'files_skipped': list, 'note': str}


def request(path):
    """The checked request of one file. Only checked values go on to the job."""
    if not re.fullmatch(rf'adhoc/{NAME}\.json', path):
        raise ValueError('the file name may hold letters, digits, dot, dash and underscore only')
    r = json.loads(pathlib.Path(path).read_text())
    extra = set(r) - {'tool', 'commit', 'script', 'args', 'build', 'minutes'}
    if extra:
        raise ValueError(f'unknown keys {sorted(extra)}')
    if r['tool'] not in TOOLS:
        raise ValueError(f'tool must be one of {sorted(TOOLS)}')
    if not re.fullmatch('[0-9a-f]{40}', r['commit']):
        raise ValueError('commit must be the full 40 characters')
    script = r['script']
    if not isinstance(script, str) or not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_./-]{0,199}', script) or '..' in script.split('/') or '' in script.split('/'):
        raise ValueError('script must be a path inside the tool repository')
    args = r.get('args', [])
    if not isinstance(args, list) or len(args) > 20 or not all(isinstance(a, str) and re.fullmatch(ARG, a) for a in args):
        raise ValueError(f'args must be a list of at most 20 words of {ARG}')
    build, minutes = r.get('build', True), r.get('minutes', MINUTES)
    if type(build) is not bool:
        raise ValueError('build must be true or false')
    if type(minutes) is not int or not 1 <= minutes <= MAX_MINUTES:
        raise ValueError(f'minutes must be a number from 1 to {MAX_MINUTES}')
    return {'name': pathlib.Path(path).stem, 'tool': r['tool'], 'commit': r['commit'], 'script': script, 'args': json.dumps(args), 'build': str(build).lower(),
            'minutes': str(minutes), 'lake': TOOLS[r['tool']]}


def plan(listing):
    files = [f for f in pathlib.Path(listing).read_text().split('\0') if f.endswith('.json')]
    if len(files) != 1:
        raise SystemExit(f'::error::a push must add exactly one adhoc/NAME.json; this one adds {len(files)}')
    try:
        r = request(files[0])
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        raise SystemExit(f'::error::{files[0]}: {type(e).__name__}: {e}')
    print(json.dumps(r, indent=1))
    with open(os.environ['GITHUB_OUTPUT'], 'a') as o:
        o.write(''.join(f'{k}={v}\n' for k, v in r.items()))


def two_cores():
    """Two logical CPUs on different physical cores, if the runner has them (as rows.py)."""
    seen = {}
    for c in sorted(os.sched_getaffinity(0)):
        f = pathlib.Path(f'/sys/devices/system/cpu/cpu{c}/topology/thread_siblings_list')
        seen.setdefault(f.read_text() if f.exists() else c, c)
    picked = (list(seen.values()) + sorted(os.sched_getaffinity(0) - set(seen.values())))[:2]
    return ','.join(map(str, picked))


def sudo(script):
    try:
        return sp.run(['sudo', '-n', 'sh', '-c', script], capture_output=True, text=True, timeout=30)
    except (OSError, sp.TimeoutExpired):
        return sp.CompletedProcess([], 1, '', '')


def cgroup():
    """A memory group with the limit, or None if the runner does not allow one: then the script runs without a limit, and status.json says so."""
    cg = '/sys/fs/cgroup/adhoc'
    try:        # only where /sys/fs/cgroup is the one tree of version 2, as on the hosted runners
        if sp.run(['stat', '-f', '-c', '%T', '/sys/fs/cgroup'], capture_output=True, text=True).stdout.strip() != 'cgroup2fs':
            return None
    except OSError:
        return None
    r = sudo(f'echo +memory > /sys/fs/cgroup/cgroup.subtree_control 2>/dev/null; mkdir -p {cg} && echo {MEMORY_MB * 2 ** 20} > {cg}/memory.max'
             f' && (echo 0 > {cg}/memory.swap.max || true) && cat {cg}/memory.max')
    return cg if r.returncode == 0 and r.stdout.strip() == str(MEMORY_MB * 2 ** 20) else None


def text_file(f):
    data = f.read_bytes()
    try:
        t = data.decode('utf-8')
    except UnicodeDecodeError:
        return None
    return None if re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', t) else data


def small_files(src, dst):
    """Copies the text files of the script's output folder, within the limits. Returns the names kept and the ones left behind, with the reason."""
    kept, skipped, total = [], [], 0
    for f in sorted(src.iterdir()) if src.is_dir() else []:
        why = None
        if f.is_symlink() or not f.is_file():
            why = 'not a plain file'
        elif not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,60}', f.name):
            why = 'name'
        elif len(kept) >= FILES:
            why = f'more than {FILES} files'
        elif total + f.stat().st_size > FILES_BYTES:
            why = f'more than {FILES_BYTES} bytes together'
        elif text_file(f) is None:
            why = 'not text'
        if why:
            skipped.append(f'{f.name[:60]!a}: {why}'[:120])
            continue
        dst.mkdir(parents=True, exist_ok=True)
        (dst / f.name).write_bytes(f.read_bytes())
        kept.append(f.name)
        total += f.stat().st_size
    return kept, skipped[:40]


def run(root, out):
    import safe
    root, out, here = pathlib.Path(root).resolve(), pathlib.Path(out).resolve(), pathlib.Path(__file__).resolve().parent.parent
    e = os.environ
    args, minutes, tool = json.loads(e['ADHOC_ARGS']), int(e['ADHOC_MINUTES']), e['TOOL']
    status = {'name': e['ADHOC_NAME'], 'tool': tool, 'tool_commit': e['TOOL_COMMIT'], 'script': e['ADHOC_SCRIPT'], 'args': args, 'build': e['ADHOC_BUILD'] == 'true',
              'minutes': minutes, 'stage': 'script'}
    out.mkdir(parents=True, exist_ok=True)
    script = (root / e['ADHOC_SCRIPT']).resolve()
    if root not in script.parents or not script.is_file():
        status.update(stage='request', note='the script is not a file of the tool repository at this commit')
        (out / 'status.json').write_text(json.dumps(status, indent=1) + '\n')
        raise SystemExit('::error::' + status['note'])
    work = pathlib.Path('/home/claude/run/adhoc')
    given, images = work / 'out', here / 'images'
    given.mkdir(parents=True, exist_ok=True)
    # what the row jobs get; no file of the workflow's own and nothing that looks like a credential
    env = {k: v for k, v in e.items() if not re.search('TOKEN|SECRET|PASSWORD|CREDENTIAL', k, re.I) and not k.startswith(('ADHOC_', 'ACTIONS_', 'INPUT_'))
           and k not in ('GITHUB_ENV', 'GITHUB_PATH', 'GITHUB_OUTPUT', 'GITHUB_STATE', 'GITHUB_STEP_SUMMARY')}
    env.update(ADHOC_OUT=str(given), ADHOC_NAME=status['name'], CC2LEAN_COUNTEREXAMPLES=str(here / 'inputs' / 'dev-conflict-inputs.json'), TOOL=tool, TOOL_COMMIT=status['tool_commit'])
    if images.is_dir():
        env['ADHOC_IMAGES'] = str(images)
        key = {'cortexm2lean': 'CORTEXM', 'arm2lean': 'ARM2LEAN'}.get(tool)
        if key:
            env.update({f'{key}_WORK': str(images), f'{key}_EVIDENCE': str(work / 'evidence')})
    cores, cg = two_cores(), cgroup()
    status.update(cores=cores, cpu=next((l.split(':')[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name')), ''))
    # the shell joins the memory group and then becomes the script; 125 says that joining failed
    enter = 'if [ -n "${ADHOC_CG:-}" ]; then echo $$ | sudo -n tee "$ADHOC_CG/cgroup.procs" > /dev/null || exit 125; unset ADHOC_CG; fi; exec "$@"'
    cmd = ['bash', '-c', enter, 'adhoc', 'taskset', '-c', cores, 'timeout', '--kill-after=20', f'{minutes}m', 'bash', str(script), *args]
    while True:
        last, n, size, peak, done = collections.deque(maxlen=RAW_LINES), 0, 0, 0, threading.Event()

        def sample():
            nonlocal peak
            while not done.wait(0.5):
                try:
                    peak = max(peak, next(int(l.split()[1]) for l in open(f'{cg}/memory.stat') if l.startswith('anon ')))
                except (OSError, StopIteration, ValueError):
                    pass
        if cg:
            threading.Thread(target=sample, daemon=True).start()
        t = time.time()
        p = sp.Popen(cmd, cwd=root, env=dict(env, ADHOC_CG=cg or ''), stdin=sp.DEVNULL, stdout=sp.PIPE, stderr=sp.STDOUT, start_new_session=True)
        for line in p.stdout:        # the whole output is never kept, only its end
            n, size = n + 1, size + len(line)
            last.append(line[:2000])
        code = p.wait()
        done.set()
        if not (cg and code == 125 and n == 0):
            break
        cg = None                    # the group refused the process: once more, without a limit
    status.update(exit_code=code, timed_out=code in (124, 137) and time.time() - t >= 60 * minutes, seconds=round(time.time() - t, 1), lines_total=n, output_bytes_total=size,
                  memory_limit_mb=MEMORY_MB if cg else 0)
    if cg:
        r = sudo(f'cat {cg}/memory.peak; grep -w oom_kill {cg}/memory.events; echo 1 > {cg}/cgroup.kill')
        m = re.fullmatch(r'(\d+)\noom_kill (\d+)\n?', r.stdout)
        if m:
            status.update(peak_mb=round(peak / 2 ** 20), cgroup_peak_mb=round(int(m[1]) / 2 ** 20), oom_kills=int(m[2]))
    else:
        status['note'] = 'no memory limit on this runner: the script had all of its memory (16 GB)'
    text = b''.join(last).decode(errors='replace')
    lines = safe.tail(text, str(root), lines=LINES)
    while sum(len(l.encode()) + 1 for l in lines) > OUTPUT_BYTES:
        lines.pop(0)
    status['lines_left_out'] = sum(int(m[1]) for l in lines for m in [re.fullmatch(r'\[(\d+) lines with terms left out\]', l)] if m)
    status['lines_published'] = len(lines)
    (out / 'output.txt').write_text(''.join(l + '\n' for l in lines))
    status['files'], status['files_skipped'] = small_files(given, out / 'files')
    (out / 'status.json').write_text(json.dumps(status, indent=1) + '\n')
    print(json.dumps(status, indent=1))
    print(*('  | ' + l for l in lines[-100:]), sep='\n')        # with a prefix, so that no line is a command to the runner


def collect(art, branch):
    """ARTIFACT is data from a runner that ran a script: only a status with the known keys, text, and small files with plain names are written."""
    art, e = pathlib.Path(art), os.environ
    name, run_id, attempt = e['ADHOC_NAME'], e['GITHUB_RUN_ID'], e.get('GITHUB_RUN_ATTEMPT', '1')
    if not re.fullmatch(NAME, name) or not re.fullmatch(r'\d+', run_id) or not re.fullmatch(r'\d+', attempt):
        raise SystemExit('bad name or run id')
    out = pathlib.Path(branch) / 'adhoc' / name
    if out.exists():            # a second run of the same request: nothing that is there is replaced
        out = out / f'run-{run_id}-{attempt}'
    out.mkdir(parents=True)
    status = {'name': name, 'tool': e['TOOL'], 'tool_commit': e['TOOL_COMMIT'], 'script': e['ADHOC_SCRIPT'], 'stage': 'runner', 'note': 'the job left no result: see the run'}
    try:
        f = art / 'status.json'
        given = json.loads(f.read_text()) if f.is_file() and f.stat().st_size < 50_000 else {}
        for k, v in given.items():
            if k in STATUS and k not in ('name', 'tool', 'tool_commit', 'script') and (type(v) is STATUS[k] or STATUS[k] is float and type(v) is int):
                if isinstance(v, list):
                    v = [str(x)[:200] for x in v[:40]]
                status[k] = v[:300] if isinstance(v, str) else v
        if given and 'note' not in given:
            status.pop('note', None)
    except (ValueError, OSError, AttributeError):
        pass
    failed = sorted((art / 'setup').glob('*.txt')) if (art / 'setup').is_dir() else []
    for f in failed[:4]:          # written by step.sh when the toolchains or the build fail
        if re.fullmatch(r'[a-z]{1,20}', f.stem):
            status.update(stage=f.stem, note=f'the step {f.stem} failed: failed-{f.stem}.txt')
            (out / f'failed-{f.stem}.txt').write_text(f.read_text(errors='replace')[-20_000:])
    f = art / 'output.txt'
    if f.is_file() and text_file(f) is not None:
        (out / 'output.txt').write_bytes(f.read_bytes()[-OUTPUT_BYTES - 1000:])
    kept, _ = small_files(art / 'files', out / 'files')
    status['files'] = kept
    status.update(run_id=int(run_id), run_attempt=int(attempt), run_url=f"https://github.com/{e['GITHUB_REPOSITORY']}/actions/runs/{run_id}",
                  runner_result=e.get('RUN_RESULT', '')[:20])
    (out / 'status.json').write_text(json.dumps(status, indent=1) + '\n')
    print(out, json.dumps(status))


if __name__ == '__main__':
    {'plan': plan, 'run': run, 'collect': collect}[sys.argv[1]](*sys.argv[2:])
