#!/usr/bin/env python3
"""The part of a log that may be committed: safe.py TOOL_DIR LOG  prints it, at most 60 lines.

A prover's messages quote goals, and goals hold terms of the contract. So a line goes out only if it has none of the signs of a term
(symbols, indentation, qualified names, open brackets), every
word in it occurs in the sources of the tool or of this folder, and it isn't a line of the kit. What is left out is counted.
The whole log is in the artifact."""
import functools, json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
KIT = HERE.parent / 'dev-v1'
WORD = re.compile(r"[A-Za-z_][A-Za-z_']+")
TERM = re.compile(r'[⊢∀∃→∧∨≤≥≠¬✝λ↦=<>%*+^&|#{}⟨⟩∣×]| :( |$)')
POSITION = re.compile(r"(?:/[^\s:]*/)?([A-Za-z0-9_.]+\.(?:lean|py)):(\d+):(\d+): (error|warning|info): ?(.*)")


@functools.lru_cache(None)
def words(root):
    seen = set()
    for top in (pathlib.Path(root), HERE):
        for f in top.rglob('*'):
            if f.suffix in ('.lean', '.py', '.sh') and not {'.lake', 'build', 'tests', 'examples'} & set(f.relative_to(top).parts):
                seen.update(WORD.findall(f.read_text(errors='replace')))
    return frozenset(seen)


@functools.lru_cache(None)
def kit():
    return '\n'.join(' '.join(f.read_text(errors='replace').split()) for f in KIT.rglob('*') if f.suffix in ('.lean', '.c', '.rs', '.h', '.py', '.json'))


def clean(text, root):
    axioms = re.fullmatch(r"('Cohort\.\S+' depends on axioms: \[|[a-z ]+; [a-z ]+; )[\w., ]*\]?", text)
    # goals go on over indented lines, and terms have qualified names, nested brackets or brackets that stay open
    if not axioms and (TERM.search(text) or text[:1].isspace() or re.search(r'\w\.[A-Za-z_]|\([^()]*\(', text) or any(text.count(a) != text.count(b) for a, b in ('()', '[]'))):
        return False
    t = ' '.join(text.split())
    return all(w in words(root) or re.fullmatch('[0-9a-f]+', w) for w in WORD.findall(re.sub(r"'Cohort\.\S+'", '', t))) and not (len(t) > 11 and t in kit())


def tail(text, root, lines=60):
    out, dropped = [], 0

    def close():
        nonlocal dropped
        if dropped:
            out.append(f'[{dropped} lines with terms left out]')
        dropped = 0
    for line in text.splitlines():
        if not line.strip():
            continue
        at, run = POSITION.match(line), re.fullmatch(r'contract-run (\{.*\})', line)
        if at:
            keep = f"{at[1]}:{at[2]}: {at[4]}: " + (at[5] if clean(at[5], root) else '[text left out]')
        elif run:
            try:
                keep = 'contract-run ' + ' '.join(f'{k} {v}' for k, v in json.loads(run[1]).items() if isinstance(v, (int, float)) and k in words(root))
            except ValueError:
                keep = None
        else:
            keep = line if clean(line, root) else None
        if keep is None:
            dropped += 1
        else:
            close()
            out.append(keep[:300])
    close()
    return out[-lines:]


if __name__ == '__main__':
    print(*tail(pathlib.Path(sys.argv[2]).read_text(errors='replace'), sys.argv[1]), sep='\n')
