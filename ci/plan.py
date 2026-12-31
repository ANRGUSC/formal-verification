#!/usr/bin/env python3
"""Turn the request files that a push added or changed into job lists: plan.py FILE...   Writes `builds` and `shards` to GITHUB_OUTPUT.

Every value is checked here, and only the checked values go on to the jobs."""
import json, os, pathlib, re, sys
PROFILES = {'rv2lean': ['rv32imc'], 'cortexm2lean': ['armv6m', 'armv7m'], 'wasm2lean': ['wasm'], 'arm2lean': ['a64']}
ALL = [f'D{k:02}' for k in range(1, 51)]
MAX = 15     # shards of one request; the organisation has about 20 hosted jobs at a time


def read(path):
    name = pathlib.Path(path).stem
    if not re.fullmatch(r'requests/[A-Za-z0-9][A-Za-z0-9._-]{0,80}\.json', path):
        raise ValueError('the file name may hold letters, digits, dot, dash and underscore only')
    r = json.loads(pathlib.Path(path).read_text())
    extra = set(r) - {'tool', 'commit', 'profile', 'ids', 'shards'}
    if extra:
        raise ValueError(f'unknown keys {sorted(extra)}')
    tool = r['tool']
    if tool not in PROFILES:
        raise ValueError(f'tool must be one of {sorted(PROFILES)}')
    if not re.fullmatch('[0-9a-f]{40}', r['commit']):
        raise ValueError('commit must be the full 40 characters')
    profile = r.get('profile') or (PROFILES[tool][0] if len(PROFILES[tool]) == 1 else None)
    if profile not in PROFILES[tool]:
        raise ValueError(f'profile must be one of {PROFILES[tool]}')
    ids = ALL if r['ids'] in ('all', ['all']) else r['ids']
    if not isinstance(ids, list) or not ids or not set(ids) <= set(ALL) or len(set(ids)) != len(ids):
        raise ValueError('ids must be "all" or a list of different ids D01 to D50')
    n = r.get('shards', 1)
    if type(n) is not int or not 1 <= n <= MAX:
        raise ValueError(f'shards must be a number from 1 to {MAX}')
    n = min(n, len(ids))
    build = {'request': name, 'tool': tool, 'commit': r['commit'], 'profile': profile, 'lake': 'lean/.lake' if tool == 'wasm2lean' else '.lake'}
    return build, [{**build, 'shard': k + 1, 'of': n, 'ids': ' '.join(ids[k::n])} for k in range(n)]


builds, shards, bad = [], [], 0
for f in sys.argv[1:]:
    try:
        b, s = read(f)
        builds.append(b)
        shards += s
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        bad += 1
        print(f'::error::{f}: {type(e).__name__}: {e}')
# one build for each tool and commit
one = {(b['tool'], b['commit']): b for b in builds}
print(json.dumps({'builds': list(one.values()), 'shards': shards}, indent=1))
if bad or not shards:
    sys.exit('no usable request' if not bad else 1)
with open(os.environ['GITHUB_OUTPUT'], 'a') as o:
    o.write('builds=' + json.dumps(list(one.values())) + '\nshards=' + json.dumps(shards) + '\n')
