"""Measure 2, step 1: ask the tool to import an entry with everything it can reach by a direct call.
The tool imports RV32IMC code only as one dense span from --include names (automatic discovery needs RV32IM),
so this file finds those names. The rules are the same for every function. Lean checks the result."""
import collections, io, json, os, subprocess as sp, sys, tempfile, time
from elftools.elf.elffile import ELFFile
from common import *
def sx(v, n): return v - (1 << n) if v >> (n - 1) & 1 else v
def b(w, hi, lo): return w >> lo & ((1 << hi - lo + 1) - 1)
def jal(w): return sx(b(w, 31, 31) << 20 | b(w, 19, 12) << 12 | b(w, 20, 20) << 11 | b(w, 30, 21) << 1, 21)
def cj(w): return sx(b(w, 12, 12) << 11 | b(w, 8, 8) << 10 | b(w, 10, 9) << 8 | b(w, 6, 6) << 7 | b(w, 7, 7) << 6 | b(w, 2, 2) << 5 | b(w, 11, 11) << 4 | b(w, 5, 3) << 1, 12)
class Elf:
    def __init__(self, p):
        self.raw = p.read_bytes(); e = ELFFile(io.BytesIO(self.raw)); self.entry = e['e_entry']
        self.segs = [(s['p_vaddr'], s['p_memsz'], s.data().ljust(s['p_memsz'], b'\0'), s['p_flags']) for s in e.iter_segments() if s['p_type'] == 'PT_LOAD' and s['p_memsz']]
        self.f, n = {}, collections.Counter(); self.text = next(s for s in self.segs if s[3] & 1)
        F = [(s.name, s['st_value'], s['st_size']) for s in e.get_section_by_name('.symtab').iter_symbols() if s['st_info']['type'] == 'STT_FUNC' and s['st_shndx'] != 'SHN_UNDEF']
        for name in {(x[0], x[1], x[2]) for x in F}: n[name[0]] += 1
        for name, a, z in F:
            if z and (a not in self.f or n[self.f[a][0]] > 1): self.f[a] = (name, z)
        self.uniq = n
    def code(self, a, n): return self.text[2][a - self.text[0]:a - self.text[0] + n]
    def closure(self):
        """Names of the functions that direct calls and tail jumps can reach, by a linear walk of each one."""
        seen, todo, bad = {}, [self.entry], []; self.calls = {}
        while todo:
            a = todo.pop()
            if a in seen: continue
            if a not in self.f: bad.append(f'no sized function symbol at {a:#x}'); continue
            seen[a] = self.f[a][0]; self.calls[a] = []; code = self.code(a, self.f[a][1]); i = 0; aui = {}
            while i < len(code):
                w = int.from_bytes(code[i:i + 4], 'little'); pc = a + i; z = 4 if w & 3 == 3 else 2; t = None
                if z == 4 and w & 127 == 0x6f: t = pc + jal(w)
                elif z == 4 and w & 127 == 0x17: aui[b(w, 11, 7)] = (i, pc + sx(w & ~4095, 32))
                elif z == 4 and w & 127 == 0x67 and b(w, 19, 15) in aui and aui[b(w, 19, 15)][0] == i - 4: t = aui[b(w, 19, 15)][1] + sx(w >> 20, 12)
                elif z == 2 and w & 3 == 1 and b(w, 15, 13) in (1, 5): t = pc + cj(w)
                if t is not None and not a <= t < a + len(code): todo.append(t & ~1); self.calls[a].append(t & ~1)
                i += z
        return seen, bad
def limited(cmd, limit):
    """Run with the scorecard's limits on the whole process group: wall time and 6 GB resident."""
    with tempfile.TemporaryFile('w+') as o:
        p = sp.Popen([str(x) for x in cmd], cwd=TOOL, env=env(), stdout=o, stderr=o, text=True, start_new_session=True); t = time.time(); bad = None
        while p.poll() is None:
            rss = sum(int(l.split()[1]) for l in sp.run(['ps', '-o', 'pgid=,rss=', '-A'], capture_output=True, text=True).stdout.splitlines() if int(l.split()[0]) == p.pid)
            bad = 'memory limit of 6 GB' if rss > 6 * 2 ** 20 else f'time limit of {limit} s' if time.time() - t > limit else None
            if bad: os.killpg(p.pid, 9); p.wait(); break
            time.sleep(.3)
        o.seek(0); return bad or p.returncode, o.read()
def lift(fid, name, out, mode, limit):
    e = Elf(WORK / fid / 'image.elf'); fs, bad = e.closure(); sym = f'cc2lean_{fid}'
    inc = [f'--include={n}' for a, n in sorted(fs.items()) if a != e.entry]
    cmd = ['python3', TOOL / 'tools/lift.py', WORK / fid / 'image.elf', out, '--name', name, '--symbol', sym, '--report', out.with_suffix('.json'), *inc, *mode]
    t = time.time()
    code, log = limited(cmd, limit)
    if isinstance(code, str): return dict(ok=False, why=code, functions=len(fs), bad=bad, seconds=round(time.time() - t, 1))
    return dict(ok=not code, why=log.strip()[-1500:], functions=len(fs), bad=bad, seconds=round(time.time() - t, 1))
if __name__ == '__main__':
    import concurrent.futures as cf
    mode = sys.argv[1]; ids = sys.argv[2:] or [f['id'] for f in FUNCS]; flags = {'state': ['--state-only'], 'full': []}[mode]
    od = TOOL / 'Cohort'; od.mkdir(exist_ok=True); res = {}
    pre = {'state': 'S', 'full': 'F'}[mode]
    with cf.ThreadPoolExecutor(2) as ex:
        for i, r in zip(ids, ex.map(lambda i: lift(i, pre + i, od / f'{pre}{i}.lean', flags, 300), ids)):
            res[i] = r; print(i, r['ok'], r.get('seconds'), r['functions'], r['bad'], (r['why'] if not r['ok'] else r['why'][-60:]).replace('\n', ' | ')[-230:], flush=True)
    p = RV / f'import-{mode}.json'; old = json.loads(p.read_text()) if p.exists() else {}; old.update(res); p.write_text(json.dumps(old, indent=1, sort_keys=True))
