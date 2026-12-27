"""Derive lexical descriptors only from the 50 pinned development excerpts.

python3 sources.py SOURCE_DIR > features.csv
Supply SOURCE_DIR/<project>/<file> at the revisions in cohort/dev.json.
Alternatively supply a JSON object of ID -> excerpt with the inclusive line
intervals from dev.json. Each excerpt must pass the same digest check.
"""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / 'cohort/dev.json').read_bytes())


def features(row, raw):
    # Some source hashes omit leading whitespace at the start of the function.
    text = next((s for s in (raw, raw.rstrip(), raw.strip(), raw.strip() + '\n')
                 if hashlib.sha256(s.encode()).hexdigest() == row['source_sha256']), None)
    if text is None:
        raise ValueError('pinned source digest mismatch ' + row['id'])
    body = text.split('{', 1)[1]
    body = re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\x27(?:\\.|[^\x27\\])*\x27', ' ', body, flags=re.S)
    loop = re.search(r'\b(?:for|while|loop)\b', body)
    access = re.search(r'->|\[', body)
    calls = set(re.findall(r'\b([a-zA-Z_]\w*)\s*!?\s*\(', body)) - {
        'if', 'while', 'for', 'return', 'switch', 'sizeof', 'match', 'else'}
    return [row['id'], row['source_sha256'], int(bool(loop)), int(bool(access)), int(bool(calls))]


def main(path):
    rows = MANIFEST['functions']
    if MANIFEST['side'] != 'dev' or [x['id'] for x in rows] != [f'D{n:02}' for n in range(1, 51)]:
        raise ValueError('expected the v1 development manifest')
    snippets = json.loads(path.read_bytes()) if path.is_file() else None
    out = csv.writer(sys.stdout, lineterminator='\n')
    out.writerow(['id', 'source_sha256', 'loop_token', 'arrow_or_bracket', 'call_like'])
    for row in rows:
        start, end = row['lines']
        if snippets is None:
            lines = (path / row['project'] / row['file']).read_text().splitlines()
            text = '\n'.join(lines[start-1:end])
        else:
            text = snippets[row['id']]
        out.writerow(features(row, text))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
