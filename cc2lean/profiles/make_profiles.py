#!/usr/bin/env python3
"""Build the frozen instruction lists for scorecard measure 1. See PROFILES.md.

  make_profiles.py fetch /tmp/pf     clone the pinned sources
  make_profiles.py build /tmp/pf     write the five JSON lists next to this script
  make_profiles.py check /tmp/pf     second route: llvm-mc 18 and the Wasm interpreter

Only instruction names and bit patterns are read from the sources. Every pattern line in the
sources must be claimed by a rule below or named in a left-out list, otherwise the build stops.
"""
import json, os, random, re, subprocess, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = {
    'riscv-opcodes': ('https://github.com/riscv/riscv-opcodes', 'a97ddb2afb310d34f681ef0e41845a4130b5decb', 'extensions'),
    'qemu': ('https://github.com/qemu/qemu', '7c949c53e936aa3a658d84ab53bae5cadaa5d59c', 'target/arm/tcg'),  # v10.0.0
    'wasm-spec': ('https://github.com/WebAssembly/spec', '977f97014c962f7bd1291fcc6d28b41a924882bf',  # wg-1.0
                  'document/core/appendix interpreter/binary'),
}

def git(*a, cwd=None):
    return subprocess.run(['git', *a], cwd=cwd, check=True, capture_output=True, text=True, timeout=95).stdout.strip()

def fetch(root):
    for name, (url, rev, paths) in SRC.items():
        d = f'{root}/{name}'
        if not os.path.isdir(d):
            os.makedirs(d); git('init', '-q', cwd=d)
            git('sparse-checkout', 'set', *paths.split(), cwd=d)
            git('fetch', '-q', '--depth', '1', '--filter=blob:none', url, rev, cwd=d)
            git('remote', 'add', 'origin', url, cwd=d); git('config', 'remote.origin.promisor', 'true', cwd=d)
            git('checkout', '-q', rev, cwd=d)

def pin(root, name):
    rev = git('rev-parse', 'HEAD', cwd=f'{root}/{name}')
    assert rev == SRC[name][1], f'{name}: wrong commit {rev}'
    return {'url': SRC[name][0], 'commit': rev}

# ---------------------------------------------------------------- forms
class Form:
    """pats: list of (mask, match); more than one only where one manual encoding needs it."""
    def __init__(s, id, mn, group, pats, width, exc=()):
        s.id, s.mn, s.group, s.pats, s.width, s.exc = id, mn, group, pats, width, list(exc)
    def hit(s, w):
        if any(w & m == v for m, v in s.exc): return 0
        return max((bin(m).count('1') for m, v in s.pats if w & m == v), default=0)
    def json(s):
        f = lambda p: {'mask': f'0x{p[0]:0{s.width//4}x}', 'match': f'0x{p[1]:0{s.width//4}x}'}
        d = {'id': s.id, 'mnemonic': s.mn, 'group': s.group, 'width': s.width, 'encoding': [f(p) for p in s.pats]}
        if s.exc: d['except'] = [f(p) for p in s.exc]
        return d

def fix(p, bits):
    """fix('31=1 19:16=15') narrows a (mask, match) pair."""
    m, v = p
    for b in bits.split():
        r, val = b.split('='); hi, _, lo = r.partition(':'); lo = lo or hi
        fm = ((1 << (int(hi) - int(lo) + 1)) - 1) << int(lo); fv = int(val, 0) << int(lo)
        assert not (m & fm & (v ^ fv)), (hex(m), hex(v), bits)
        m, v = m | fm, v | fv
    return m, v

# ---------------------------------------------------------------- decodetree
def decodetree(path, width, comments=()):
    """name -> [(mask, match)] in file order; `comments` = names to accept from commented-out lines."""
    text = re.sub(r'\\\n', ' ', open(path).read())
    def bits(toks):
        m = v = n = 0
        for t in toks:
            f = re.fullmatch(r'\w+:s?(\d+)', t)
            if f: k = int(f[1]); m <<= k; v <<= k; n += k
            elif re.fullmatch(r'[01.\-]+', t):
                for c in t: m, v, n = m << 1 | (c in '01'), v << 1 | (c == '1'), n + 1
        assert n in (0, width), (toks, n); return m, v
    fmts, out = {}, defaultdict(list)
    for line in text.splitlines():
        c = re.match(r'\s*#\s*(\w+)\s+([01][01. ]+)(?:@\w+)?$', line)
        if c and c[1] in comments: line = c[1] + ' ' + c[2]
        t = line.split('#')[0].split()
        if not t or t[0][0] in '%&{}[]': continue
        if t[0][0] == '@': fmts[t[0]] = bits(t[1:]); continue
        m, v = bits(t[1:])
        for f in t[1:]:
            if f[0] == '@': fm, fv = fmts[f]; m |= fm; v |= fv
        out[t[0]].append((m, v))
    return out

class Rules:
    def __init__(s, lines, width): s.l, s.w, s.used, s.forms = lines, width, set(), []
    def take(s, name, idx=None):
        n = s.l[name]; idx = range(len(n)) if idx is None else [idx] if isinstance(idx, int) else idx
        assert n, f'{name} not in source'; s.used |= {(name, i) for i in idx}; return [n[i] for i in idx]
    def add(s, group, id, mn, name, idx=0, bits='', exc=()):
        s.forms.append(Form(id, mn, group, [fix(p, bits) for p in s.take(name, idx)], s.w, exc))
    def finish(s, left_out):
        out = {}
        for g, names in left_out.items():
            for n in names.split():
                n, _, i = n.partition(':')
                out.setdefault(g, []).append(n); s.take(n, int(i) if i else None)
        miss = [(n, i) for n in s.l for i in range(len(s.l[n])) if (n, i) not in s.used]
        assert not miss, f'unclaimed source lines: {miss}'
        return {g: sorted(set(v)) for g, v in out.items()}

# ---------------------------------------------------------------- RV32IMC
def rv32imc(root):
    forms = []
    def load(fn, group, pseudo=False):
        for line in open(f'{root}/riscv-opcodes/extensions/{fn}'):
            t = line.split('#')[0].split()
            if not t or (t[0] == '$pseudo_op') != pseudo: continue
            if pseudo: t = t[2:]
            if t[0].endswith('_rv32'): continue          # second name for the same pattern
            p = fix((0, 0), ' '.join(re.sub(r'\.\.', ':', a) for a in t[1:] if '=' in a))
            w = 16 if t[0].startswith('c.') else 32
            forms.append(Form(t[0], t[0], group, [p], w))
    load('rv_i', 'RV32I'); load('rv32_i', 'RV32I', True); load('rv_m', 'M'); load('rv_c', 'C')
    load('rv32_c', 'C'); load('rv32_c', 'C', True)
    return forms

# ---------------------------------------------------------------- A64
def a64(root):
    r = Rules(decodetree(f'{root}/qemu/target/arm/tcg/a64.decode', 32, ('SEV', 'SEVL', 'DRPS', 'DCPS1', 'DCPS2', 'DCPS3')), 32)
    WX = (('w', 0), ('x', 1))
    def sf(g, id, mn, name, idx=0, bits=''):
        for s, b in WX: r.add(g, f'{id}_{s}', mn, name, idx, f'31={b} {bits}')
    g = 'data processing, immediate'
    r.add(g, 'ADR', 'adr', 'ADR'); r.add(g, 'ADRP', 'adrp', 'ADRP')
    for n in ('ADD', 'ADDS', 'SUB', 'SUBS'): sf(g, n + '_imm', n.lower(), n + '_i', (0, 1))
    for n, q in [(n + '_imm', n + '_i') for n in ('AND', 'ORR', 'EOR', 'ANDS')] + [(n, n) for n in ('MOVN', 'MOVZ', 'MOVK', 'SBFM', 'BFM', 'UBFM', 'EXTR')]:
        r.add(g, n + '_x', n.split('_')[0].lower(), q, 0); r.add(g, n + '_w', n.split('_')[0].lower(), q, 1)
    g = 'data processing, register'
    for n in ('UDIV', 'SDIV', 'LSLV', 'LSRV', 'ASRV', 'RORV', 'RBIT', 'REV16', 'CLZ', 'CLS', 'ADC', 'ADCS', 'SBC', 'SBCS'):
        sf(g, n, n.lower(), n)
    r.add(g, 'REV_w', 'rev', 'REV32', 0, '31=0'); r.add(g, 'REV32_x', 'rev32', 'REV32', 0, '31=1'); r.add(g, 'REV_x', 'rev', 'REV64')
    for a, b in (('AND', 'BIC'), ('ORR', 'ORN'), ('EOR', 'EON'), ('ANDS', 'BICS')):
        sf(g, a + '_shift', a.lower(), a + '_r', 0, '21=0'); sf(g, b + '_shift', b.lower(), a + '_r', 0, '21=1')
    for n in ('ADD', 'ADDS', 'SUB', 'SUBS'):
        sf(g, n + '_shift', n.lower(), n + '_r'); sf(g, n + '_ext', n.lower(), n + '_ext')
    for op, n in enumerate(('CCMN', 'CCMP')):
        for i, k in enumerate(('reg', 'imm')): sf(g, f'{n}_{k}', n.lower(), 'CCMP', 0, f'30={op} 11={i}')
    for n, inv, inc in (('CSEL', 0, 0), ('CSINC', 0, 1), ('CSINV', 1, 0), ('CSNEG', 1, 1)): sf(g, n, n.lower(), 'CSEL', 0, f'30={inv} 10={inc}')
    for n in ('MADD_w', 'MADD_x', 'MSUB_w', 'MSUB_x', 'SMADDL', 'SMSUBL', 'UMADDL', 'UMSUBL', 'SMULH', 'UMULH'): r.add(g, n, n.split('_')[0].lower(), n)
    g = 'branch'
    for n in ('B', 'BL', 'BR', 'BLR', 'RET'): r.add(g, n, n.lower(), n)
    r.add(g, 'B_cond', 'b.cond', 'B_cond', 0, '4=0')
    for z, n in enumerate(('cbz', 'cbnz')): sf(g, n.upper(), n, 'CBZ', 0, f'24={z}')
    for z, n in enumerate(('tbz', 'tbnz')): r.add(g, n.upper(), n, 'TBZ', 0, f'24={z}')
    g = 'exception, hint and barrier'
    for n in ('SVC', 'BRK', 'YIELD', 'WFE', 'WFI', 'SEV', 'SEVL', 'CLREX', 'ISB'): r.add(g, n, n.lower(), n)
    r.add(g, 'NOP', 'nop', 'NOP', 0, '11:5=0')
    r.add(g, 'DSB', 'dsb', 'DSB_DMB', 0, '5=0'); r.add(g, 'DMB', 'dmb', 'DSB_DMB', 0, '5=1')
    g = 'load and store'
    for i, n in enumerate(('LDR_lit_w', 'LDR_lit_x', 'LDRSW_lit')): r.add(g, n, n.split('_')[0].lower(), 'LD_lit', i)
    r.add(g, 'PRFM_lit', 'prfm', 'NOP', 1)
    for k, mode in enumerate(('noalloc', 'post', 'offset', 'pre')):     # source order: STNP group, post, offset, pre
        st, ld = 2 * k, (0, 1) if k == 0 else tuple(range(3 * k - 1, 3 * k + 2))
        s, l = ('stnp', 'ldnp') if k == 0 else ('stp', 'ldp')
        r.add(g, f'{s}_{mode}_w'.upper().replace(mode.upper(), mode)[:-1] + 'w', s, 'STP', st)
        r.add(g, f'{s.upper()}_{mode}_x', s, 'STP', st + 1)
        r.add(g, f'{l.upper()}_{mode}_w', l, 'LDP', ld[0]); r.add(g, f'{l.upper()}_{mode}_x', l, 'LDP', ld[-1])
        if k: r.add(g, f'LDPSW_{mode}', 'ldpsw', 'LDP', ld[1])
    loads = (('LDR{}B', ''), ('LDR{}H', ''), ('LDR{}', '_w'), ('LDR{}', '_x'), ('LDR{}SB', '_x'), ('LDR{}SH', '_x'), ('LDR{}SW', ''), ('LDR{}SB', '_w'), ('LDR{}SH', '_w'))
    stores = (('STR{}B', ''), ('STR{}H', ''), ('STR{}', '_w'), ('STR{}', '_x'))
    modes = [('unscaled', 'STR_i', 'LDR_i', 0), ('post', 'STR_i', 'LDR_i', 1), ('unpriv', 'STR_i', 'LDR_i', 2), ('pre', 'STR_i', 'LDR_i', 3),
             ('uoffset', 'STR_i', 'LDR_i', 4), ('reg', 'STR', 'LDR', 0)]
    for mode, sq, lq, k in modes:
        def nm(t):
            t = t.format('')
            return t.replace('STR', 'STUR').replace('LDR', 'LDUR') if mode == 'unscaled' else t.replace('STR', 'STTR').replace('LDR', 'LDTR') if mode == 'unpriv' else t
        for i, (t, x) in enumerate(stores): r.add(g, f'{nm(t)}_{mode}{x}', nm(t).lower(), sq, k, f'31:30={i}')
        for i, (t, x) in enumerate(loads): r.add(g, f'{nm(t)}_{mode}{x}', nm(t).lower(), lq, 9 * k + i)
    for i, n in ((2, 'PRFUM_unscaled'), (3, 'PRFM_uoffset'), (4, 'PRFM_reg')): r.add(g, n, n.split('_')[0].lower(), 'NOP', i)
    g = 'exclusive, acquire and release'
    for i, z in enumerate(('B', 'H', '_w', '_x')):
        for q, a, b in (('STXR', 'STXR', 'STLXR'), ('LDXR', 'LDXR', 'LDAXR'), ('STLR', None, 'STLR'), ('LDAR', None, 'LDAR')):
            for l, n in enumerate((a, b)):
                if n: r.add(g, n + z, (n + z).split('_')[0].lower(), q, 0, f'31:30={i} 15={l} 14:10=31' + (' 20:16=31' if q == 'LDXR' else ''))
    for s, b in WX:
        for q, a, c in (('STXP', 'STXP', 'STLXP'), ('LDXP', 'LDXP', 'LDAXP')):
            for l, n in enumerate((a, c)): r.add(g, f'{n}_{s}', n.lower(), q, 0, f'30={b} 15={l}' + (' 20:16=31' if q == 'LDXP' else ''))
    tail = [n for n in r.l if (n, 0) not in r.used]
    named = {
        'pointer authentication': 'BRAZ BLRAZ RETA BRA BLRA ERETA XPACLRI PACIA1716 PACIB1716 AUTIA1716 AUTIB1716 PACIAZ PACIASP PACIBZ PACIBSP AUTIAZ AUTIASP AUTIBZ AUTIBSP PACGA PACIA PACIB PACDA PACDB AUTIA AUTIB AUTDA AUTDB XPACI XPACD LDRA',
        'atomics beyond the base': 'CASP CAS LDADD LDCLR LDEOR LDSET LDSMAX LDSMIN LDUMAX LDUMIN SWP LDAPR STLR_i LDAPR_i',
        'system registers': 'SYS ' + ' '.join(n for n in tail if n.startswith('MSR_i')),
        'exception levels and debug': 'HVC SMC ERET HLT DRPS DCPS1 DCPS2 DCPS3',
        'CRC32': 'CRC32 CRC32C',
        'other extensions after Armv8.0': 'ADDG_i SUBG_i SUBP SUBPS IRG GMI STGP ESB WFET WFIT DSB_nXS SB CFINV XAFLAG AXFLAG RMIF SETF8 SETF16 ' + ' '.join(n for n in tail if re.match(r'(SET[PME]|SETG|CPYF?[PME]|STG|STZ|ST2G|STZ2G|LDG|LDGM|STGM|STZGM|CPY[PMEF]+$)', n)),
    }
    seen = set(' '.join(named.values()).split())
    named['floating point and SIMD'] = ' '.join(n for n in tail if n not in seen)
    return r.forms, r.finish(named)

# ---------------------------------------------------------------- Thumb
def thumb(root):
    d = f'{root}/qemu/target/arm/tcg/'
    t = Rules(decodetree(d + 't16.decode', 16, ('SEV',)), 16)
    a = lambda g, n, q, i=0, b='', mn=None: t.add(g, n, mn or n.split('_')[0].lower(), q, i, b)
    g = 'data processing'
    for n in 'AND EOR ADC SBC ORR BIC'.split(): a(g, n + '_reg', n + '_rrri')
    for i, n in enumerate(('LSL', 'LSR', 'ASR', 'ROR')): a(g, n + '_reg', 'MOV_rxrr', i)
    for n in 'TST CMN'.split(): a(g, n + '_reg', n + '_xrri')
    a(g, 'RSB_imm', 'RSB_rri'); a(g, 'CMP_reg', 'CMP_xrri'); a(g, 'CMP_reg_high', 'CMP_xrri', 1); a(g, 'MUL', 'MUL'); a(g, 'MVN_reg', 'MVN_rxri')
    for i, n in enumerate(('LSL', 'LSR', 'ASR')): a(g, n + '_imm', 'MOV_rxri', i)
    a(g, 'MOV_reg', 'MOV_rxri', 3); a(g, 'ADD_reg', 'ADD_rrri'); a(g, 'ADD_reg_high', 'ADD_rrri', 1); a(g, 'SUB_reg', 'SUB_rrri')
    for i, n in enumerate(('ADD_sp_to_reg', 'ADD_imm3', 'ADD_imm8', 'ADD_sp_imm')): a(g, n, 'ADD_rri', i)
    for i, n in enumerate(('SUB_imm3', 'SUB_imm8', 'SUB_sp_imm')): a(g, n, 'SUB_rri', i)
    a(g, 'ADR', 'ADR'); a(g, 'MOV_imm8', 'MOV_rxi'); a(g, 'CMP_imm8', 'CMP_xri')
    for n, q in (('SXTH', 'SXTAH'), ('SXTB', 'SXTAB'), ('UXTH', 'UXTAH'), ('UXTB', 'UXTAB'), ('REV',) * 2, ('REV16',) * 2, ('REVSH',) * 2): a(g, n, q)
    g = 'load and store'
    for n in 'STR STRH STRB LDRSB LDR LDRH LDRB LDRSH'.split(): a(g, n + '_reg', n + '_rr')
    for n in 'STR LDR STRB LDRB STRH LDRH'.split(): a(g, n + '_imm5', n + '_ri')
    a(g, 'STR_sp', 'STR_ri', 1); a(g, 'LDR_sp', 'LDR_ri', 1); a(g, 'LDR_lit', 'LDR_ri', 2)
    a(g, 'STM', 'STM'); a(g, 'LDM', 'LDM_t16'); a(g, 'PUSH', 'STM', 1); a(g, 'POP', 'LDM_t16', 1)
    g = 'branch'
    a(g, 'B', 'B'); a(g, 'B_cond', 'B_cond_thumb', mn='b.cond'); a(g, 'BX', 'BX'); a(g, 'BLX', 'BLX_r')
    g = 'system, hint and barrier'
    for n in 'SVC UDF BKPT YIELD WFE WFI SEV'.split(): a(g, n, n)
    a(g, 'NOP', 'NOP', b='7:4=0'); a(g, 'CPSIE', 'CPS_v7m', b='4=0'); a(g, 'CPSID', 'CPS_v7m', b='4=1')
    v6 = list(t.forms); t.forms = []
    a('branch', 'CBZ', 'CBZ', b='11=0'); a('branch', 'CBNZ', 'CBZ', b='11=1'); a('branch', 'IT', 'IT')
    v7 = t.forms
    t.finish({'v8-M security': 'BXNS BLXNS', 'A and R profile': 'SETEND CPS HLT',
              'halves of BL, listed as one 32-bit form': 'BL_BLX_prefix BL_suffix BLX_suffix'})

    T = Rules(decodetree(d + 't32.decode', 32, ('SEV',)), 32)
    a = lambda g, n, q, i=0, b='', mn=None, exc=(): T.add(g, n + '.W' if (n in names16) else n, mn or n.split('_')[0].lower(), q, i, b, exc)
    names16 = {f.id for f in v6 + v7}
    g = 'system, hint and barrier'
    a(g, 'MRS', 'MRS_v7m'); a(g, 'MSR', 'MSR_v7m')
    for n in 'DSB DMB ISB'.split(): a(g, n, n)
    a('branch', 'BL', 'BL')
    v6 += T.forms; T.forms = []
    for n in 'CLREX YIELD WFE WFI SEV UDF'.split(): a(g, n, n)
    a(g, 'NOP', 'NOP', b='7:0=0')
    T.forms.append(Form('DBG', 'dbg', g, [fix(T.l['NOP'][0], '7:4=15')], 32))
    g = 'branch'
    a(g, 'B', 'B'); a(g, 'B_cond', 'B_cond_thumb', mn='b.cond', exc=[(0x03800000, 0x03800000)]); a(g, 'TBB', 'TBB'); a(g, 'TBH', 'TBH')
    g = 'data processing'
    for n in 'AND BIC ORR ORN EOR ADD ADC SBC SUB RSB'.split(): a(g, n + '_shift', n + '_rrri'); a(g, n + '_imm', n + '_rri', mn=n.lower())
    T.forms = [f for f in T.forms]
    a(g, 'ADDW_imm12', 'ADD_rri', 1); a(g, 'SUBW_imm12', 'SUB_rri', 1); a(g, 'ADR_add', 'ADR', 0); a(g, 'ADR_sub', 'ADR', 1)
    for n in 'TST TEQ CMN CMP'.split(): a(g, n + '_shift', n + '_xrri'); a(g, n + '_imm', n + '_xri')
    a(g, 'MVN_shift', 'MVN_rxri'); a(g, 'MVN_imm', 'MVN_rxi'); a(g, 'MOV_imm', 'MOV_rxi'); a(g, 'MOVW', 'MOVW'); a(g, 'MOVT', 'MOVT')
    for i, n in enumerate(('LSL', 'LSR', 'ASR', 'ROR')): a(g, n + '_imm', 'MOV_rxri', 0, f'5:4={i}'); a(g, n + '_reg', 'MOV_rxrr', 0, f'22:21={i}')
    a(g, 'RRX', 'MOV_rxri', 0, '5:4=3 14:12=0 7:6=0')
    X16 = lambda q: T.l[q]
    PC = [(0x000f0000, 0x000f0000)]
    a(g, 'SSAT', 'SSAT', exc=X16('SSAT16')); a(g, 'USAT', 'USAT', exc=X16('USAT16'))
    a(g, 'SBFX', 'SBFX'); a(g, 'UBFX', 'UBFX'); a(g, 'BFI', 'BFCI'); a(g, 'BFC', 'BFCI', 0, '19:16=15')
    for n in 'RBIT CLZ REV REV16 REVSH'.split(): a(g, n, n)
    for n in ('SXTH', 'SXTB', 'UXTH', 'UXTB'): a(g, n, n[:3] + 'A' + n[3], 0, '19:16=15')
    g = 'multiply and divide'
    for n in 'MUL MLA MLS SMULL UMULL SMLAL UMLAL SDIV UDIV'.split(): a(g, n, n)
    g = 'load and store'
    for n in ('STRB', 'STRH', 'STR'):
        a(g, n + '_reg', n + '_rr'); a(g, n + '_imm8', n + '_ri', (0, 1)); a(g, n + '_imm12', n + '_ri', 2); a(g, n + 'T', n + 'T_ri')
    for n in ('LDRB', 'LDRH', 'LDR', 'LDRSB', 'LDRSH'):
        e = X16('PLDW') if n == 'LDRH' else T.l['NOP'][1:] if n == 'LDRSH' else []
        if n == 'LDRH': e = e + [T.l['PLD'][4]]
        p = e + PC      # base register 15 means the literal form, whatever the other bits say
        a(g, n + '_reg', n + '_rr', exc=p); a(g, n + '_imm8', n + '_ri', (2, 3), exc=p); a(g, n + '_imm12', n + '_ri', 1, exc=p)
        a(g, n + '_lit', n + '_ri', 0, exc=e); a(g, n + 'T', n + 'T_ri', exc=PC)
    for n in ('PLD', 'PLI'):
        for i, k in enumerate(('lit', 'imm12', 'imm8', 'reg')): a(g, f'{n}_{k}', n, i, exc=PC if i else [])
    a(g, 'LDRD_imm', 'LDRD_ri_t32', (0, 1, 2)); a(g, 'STRD_imm', 'STRD_ri_t32', (0, 1, 2)); a(g, 'LDRD_lit', 'LDRD_ri_t32', 1, '19:16=15')
    for n in ('STM', 'LDM'): a(g, n, n + '_t32', 0); a(g, n + 'DB', n + '_t32', 1)
    for n in 'STREX STREXB STREXH LDREX LDREXB LDREXH'.split(): a(g, n, n)
    v7 += T.forms
    left = T.finish({
        'DSP': 'PKH SSAT16 USAT16 UMAAL SMULWB SMLAWB SMULWT SMLAWT SMULBB SMLABB SMULBT SMLABT SMULTB SMLATB SMULTT SMLATT SMLALBB SMLALBT SMLALTB SMLALTT USADA8 '
               'SMLAD SMLADX SMLSD SMLSDX SMLALD SMLALDX SMLSLD SMLSLDX SMMLA SMMLAR SMMLS SMMLSR QADD QSUB QDADD QDSUB SEL SXTAH UXTAH SXTAB UXTAB SXTAB16 UXTAB16 '
               + ' '.join(p + s for p in 'S Q SH U UQ UH'.split() for s in 'ADD8 ADD16 ASX SUB8 SUB16 SAX'.split()),
        'coprocessor transfers': 'MCRR MRRC MCR MRC',
        'multiprocessing and unallocated memory hints': 'PLDW PLD:4 NOP:1 NOP:2 NOP:3 NOP:4',
        'not Armv7-M (A and R profile, Armv8 and later)': 'UQSHL_ri LSLL_ri UQSHLL_ri URSHR_ri LSRL_ri URSHRL_ri SRSHR_ri ASRL_ri SRSHRL_ri SQSHL_ri SQSHLL_ri UQRSHL_rr LSLL_rr '
            'UQRSHLL64_rr SQRSHR_rr ASRL_rr SQRSHRL64_rr UQRSHLL48_rr SQRSHRL48_rr CSEL CRC32B CRC32H CRC32W CRC32CB CRC32CH CRC32CW ESB CPS SB MRS_bank MRS_reg MSR_bank MSR_reg '
            'BXJ ERET SUB_rri:2 SMC HVC SG TT STREXD_t32 STLEX STLEXB STLEXH STLEXD_t32 STL STLB STLH LDREXD_t32 LDAEX LDAEXB LDAEXH LDAEXD_t32 LDA LDAB LDAH CLRM RFE SRS '
            'BLX_i BF DLS WLS LE LCTP VCTP'})
    return v6, v7, left

# ---------------------------------------------------------------- Wasm
def wasm(root):
    fixn = {'brif': 'br_if', 'brtable': 'br_table', 'callindirect': 'call_indirect', 'localget': 'local.get', 'localset': 'local.set', 'localtee': 'local.tee',
            'globalget': 'global.get', 'globalset': 'global.set', 'memorysize': 'memory.size', 'memorygrow': 'memory.grow'}
    fixn.update({f'{t}.f{o}': f'{t}.{o}' for t in ('f32', 'f64') for o in ('min', 'max')})
    out = []
    for line in open(f'{root}/wasm-spec/document/core/appendix/index-instructions.rst'):
        m = re.match(r'(\(reserved\)|:math:`(.+?)`)\s+:math:`\\hex\{(\w\w)\}(.*)', line)
        if not m or not m[2]: continue
        s = m[2].split('~')[0].replace(r'\K', '').replace(r'\_', '_')
        n = re.sub(r'[\\{}]', '', s).lower(); n = fixn.get(n, n); op = int(m[3], 16)
        g = ('control' if op <= 0x11 else 'parametric' if op <= 0x1b else 'variable' if op <= 0x24 else 'memory' if op <= 0x40 else
             'constant' if op <= 0x44 else 'comparison' if op <= 0x66 else 'arithmetic' if op <= 0xa6 else 'conversion')
        out.append({'id': n, 'mnemonic': n, 'group': g, 'opcode': f'0x{op:02x}'})
    return out

# ---------------------------------------------------------------- build and check
def everything(root):
    q = pin(root, 'qemu'); q['release'] = 'v10.0.0'
    A, aleft = a64(root); v6, v7new, left = thumb(root)
    w = pin(root, 'wasm-spec'); w['release'] = 'wg-1.0'
    return {'rv32imc': (rv32imc(root), pin(root, 'riscv-opcodes'), {'own rows': ['Zicsr', 'Zifencei']}), 'a64-base-integer': (A, q, aleft),
            'armv6m': (v6, q, {}), 'armv7m': (v6 + v7new, q, left), 'wasm-core-1': (wasm(root), w, {})}

def build(root):
    for name, (forms, src, left) in everything(root).items():
        js = [f if isinstance(f, dict) else f.json() for f in forms]
        assert len({f['id'] for f in js}) == len(js), [k for k, v in Counter(f['id'] for f in js).items() if v > 1]
        enc = Counter(json.dumps(f.get('encoding', f.get('opcode'))) for f in js); assert max(enc.values()) == 1
        with open(f'{HERE}/{name}.json', 'w') as f:
            f.write(json.dumps({'profile': name, 'version': 1, 'source': src, 'count': len(js), 'groups': Counter(x['group'] for x in js), 'left_out': left})[:-1])
            f.write(', "forms": [\n' + ',\n'.join(json.dumps(x) for x in js) + '\n]}\n')
        print(name, len(js), dict(Counter(x['group'] for x in js)))

# other names llvm-mc prints for the same pattern (aliases, or HINT with its number)
ALIAS = {'movn': 'mov', 'movz': 'mov', 'sbfm': 'sbfiz sbfx asr sxt', 'ubfm': 'ubfiz ubfx lsl lsr uxt', 'bfm': 'bfi bfxil bfc', 'lslv': 'lsl', 'lsrv': 'lsr', 'asrv': 'asr',
         'rorv': 'ror', 'prfm': 'rprfm', 'nop': 'hint', 'yield': 'hint', 'wfe': 'hint', 'wfi': 'hint', 'sev': 'hint', 'sevl': 'hint', 'dsb': 'ssbb pssbb',
         'udf': '__brkdiv0', 'ldm': 'pop', 'stm': 'push'}
LLVM = {'rv32imc': ('-triple=riscv32', '-mattr=+m,+c', '-M=no-aliases'), 'a64-base-integer': ('-triple=aarch64', '-mattr=-fp-armv8,-neon', '-M=no-aliases'),
        'armv6m': ('-triple=thumbv6m-none-eabi',), 'armv7m': ('-triple=thumbv7m-none-eabi',)}

def to_bytes(w, width, prof):
    if prof.startswith('armv') and width == 32: w = (w >> 16) | (w & 0xffff) << 16
    return w.to_bytes(width // 8, 'little')

def disasm(prof, words):
    """{(word, width): text} for the words llvm-mc 18 accepts."""
    key = {to_bytes(w, n, prof): (w, n) for w, n in words}
    r = subprocess.run(['llvm-mc-18', '-disassemble', '--show-encoding', *LLVM[prof]], input='\n'.join(' '.join(f'0x{b:02x}' for b in k) for k in key),
                       capture_output=True, text=True, timeout=95)
    out = {}
    for line in r.stdout.splitlines():
        m = re.match(r'\s*(\S.*?)\s*(?:@|#|//|;)\s*encoding: \[(.*?)\]', line)
        if m:
            k = bytes(int(x, 16) for x in m[2].split(','))
            if k in key: out[key[k]] = m[1].replace('\t', ' ')
    return out

def check(root):
    rnd = random.Random(1)
    for prof, (forms, _, _) in everything(root).items():
        if prof == 'wasm-core-1':
            txt = open(f'{root}/wasm-spec/interpreter/binary/decode.ml').read(); norm = lambda s: re.sub(r'[._]', '', s)
            body = txt[txt.index('let rec instr s'):]; body = body[:body.index('and instr_block')]
            ops = {int(a, 16): b for a, b in re.findall(r'\| (0x\w\w) ->\s*(.*)', body)}
            mine = {int(f['opcode'], 16): f['id'] for f in forms}
            bad = [o for o in mine if o not in ops and o not in (0x05, 0x0b)]; extra = [o for o in ops if o not in mine and 'illegal' not in ops[o]]
            names = [(mine[o], ops[o]) for o in mine if o in ops and re.match(r'[if]\d\d_', ops[o]) and norm(ops[o].split()[0]) != norm(mine[o])]
            print(prof, len(mine), 'opcodes; missing in interpreter', bad, 'extra there', extra, 'names differ', names); continue
        def owner(w, n):
            h = [(f.hit(w), f.id) for f in forms if f.width == n and f.hit(w)]
            if not h: return None
            h.sort(reverse=True); assert len(h) < 2 or h[0][0] > h[1][0], (hex(w), h); return h[0][1]
        # 1. every form: llvm-mc accepts a random example and prints the same mnemonic
        ex = defaultdict(list); words = set()
        for f in forms:
            for m, v in f.pats:
                for _ in range(60):
                    w = v | rnd.getrandbits(f.width) & ~m & ((1 << f.width) - 1)
                    if owner(w, f.width) == f.id: ex[f.id].append((w, f.width))
        ex['fence'] += [(0x0ff0000f, 32)] * (prof == 'rv32imc')      # canonical fence; random fm, rs1, rd are reserved
        d = disasm(prof, {x for l in ex.values() for x in l if l and not (x[1] == 16 and x[0] >> 8 == 0xbf)})
        for f in forms:
            if prof[:4] == 'armv' and f.width == 16 and f.pats[0][1] >> 8 == 0xbf: d.update(disasm(prof, set(ex[f.id][:1]) | {(f.pats[0][1] | (8 if f.id == 'IT' else 0), 16)}))
        fails = []
        for f in forms:
            if not any(x in d for x in ex[f.id]) and ex[f.id]: d.update(disasm(prof, ex[f.id][:1]))   # alone, in case a neighbour in the batch upset it
            got = Counter(d[x].split()[0] for x in ex[f.id] + [(f.pats[0][1] | 8, 16)] * (f.id == 'IT') if x in d)
            ok = (f.mn.split('.cond')[0], *ALIAS.get(f.mn, '').split()) + (('mov',) if f.id in ('LSL_imm', 'LSL_imm.W', 'ORR_imm_w', 'ORR_imm_x') else ())
            if not got or not all(g.startswith(ok) for g in got): fails.append((f.id, dict(got)))
        print(prof, len(forms), 'forms; form check differs for', len(fails), fails)
        # 2. completeness: words llvm-mc accepts that no form owns
        words = {(w, 16) for w in range(65536) if (prof == 'rv32imc' and w & 3 != 3) or (prof[:4] == 'armv' and w >> 11 < 0x1d and w >> 8 != 0xbf)}
        for f in forms:
            if f.width == 32:
                for m, v in f.pats:
                    for _ in range(150):
                        w = v | rnd.getrandbits(32) & ~m
                        for _ in range(rnd.randrange(1, 4)): w ^= 1 << rnd.randrange(32)
                        words.add((w, 32))
        for _ in range(60000):
            w = rnd.getrandbits(32); words.add(((w | 3) if prof == 'rv32imc' else w | 0xe8000000 if prof[:4] == 'armv' else w, 32))
        words = [x for x in words if x[1] == 16 or (x[0] & 3 == 3 if prof == 'rv32imc' else x[0] >> 27 >= 0x1d if prof[:4] == 'armv' else True)]
        got = disasm(prof, words); un = defaultdict(list)
        for (w, n), text in got.items():
            if not owner(w, n): un[text.split()[0]].append(f'{w:0{n//4}x} {text}')
        print('  words tried', len(words), 'accepted by llvm-mc', len(got), 'accepted but in no form:', {k: (len(v), v[0]) for k, v in un.items()})

if __name__ == '__main__':
    {'fetch': fetch, 'build': build, 'check': check}[sys.argv[1]](sys.argv[2])
