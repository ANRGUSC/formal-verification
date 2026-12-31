#!/usr/bin/env python3
"""Put the rows of a finished run into a checkout of the results branch: collect.py ARTIFACTS BRANCH_DIR RUN_ID   (SHARDS: the plan's job list)

ARTIFACTS holds one folder for each artifact. Everything in it is data: only rows with the right shape and short setup messages are written."""
import json, os, pathlib, re, sys
arts, branch, run = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
if not re.fullmatch(r'\d+', run):
    raise SystemExit('bad run id')
requests = {}
for s in json.loads(os.environ['SHARDS']):
    requests.setdefault(s['request'], {'about': {k: s[k] for k in ('request', 'tool', 'commit', 'profile')}, 'ids': []})['ids'] += s['ids'].split()
for name, r in requests.items():
    out, about, rows = branch / 'results' / name / run, r['about'], {}
    out.mkdir(parents=True, exist_ok=True)
    for f in sorted(arts.glob(f'rows-{name}-*/rows/D??.json')):
        if re.fullmatch(re.escape(f'rows-{name}-') + r'\d+', f.parts[-3]) and f.stem in r['ids'] and f.stat().st_size < 200_000:
            row = json.loads(f.read_text())
            if row['hosted']['id'] == f.stem:
                rows[f.stem] = row
                (out / f.name).write_text(json.dumps(row, indent=1) + '\n')
    for f in sorted([*arts.glob(f'rows-{name}-*/setup/*.txt'), *arts.glob(f"setup-{about['tool']}-{about['commit']}/setup/*.txt")]):
        (out / f'failed-{f.parts[-3].rsplit("-", 1)[-1][:12]}-{f.stem}.txt').write_text(f.read_text(errors='replace')[-20_000:])
    lines = [f"# {name}", '', f"{about['tool']} {about['profile']} at `{about['commit']}`, [run {run}](https://github.com/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{run}). Hosted times are from another CPU than the local scorecard runs.", '',
             '| id | label | judge | seconds | judge s | peak MB | cause |', '|---|---|---|---|---|---|---|']
    for i in sorted(r['ids']):
        h = rows[i]['hosted'] if i in rows else None
        lines.append(f"| {i} | {h['label']} | {h['judge']} | {h['seconds']} | {'' if h['judge_seconds'] is None else h['judge_seconds']} | {h['peak_mb']} | {rows[i].get('cause', '')} |" if h
                     else f'| {i} | no row | | | | | the setup or the driver failed |')
    (out / 'summary.md').write_text('\n'.join(lines) + '\n')
    print(name, len(rows), 'of', len(r['ids']), 'rows')
