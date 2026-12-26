"""The calls of the frozen samples: RISC-V ILP32 argument placement and a reference run in Unicorn 2.1.4 (QEMU's translator).
It shares no code with RV2Lean. The whole of RAM, all registers and the exit are compared."""
import random, struct
from unicorn import Uc, UcError, UC_ARCH_RISCV, UC_MODE_RISCV32, UC_PROT_ALL, UC_PROT_READ, UC_PROT_EXEC, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn.riscv_const import UC_RISCV_REG_X0, UC_RISCV_REG_PC
from common import WIDTH
RET, STACK, LOW, HIGH, TIMEOUT = 0x20000000, 8192, 0x1000, 0x8000, 20_000_000
def junk(a): return (a * 73 + (a >> 8) * 151 + 41) & 0xff
class Call:
    def __init__(self, fid, k, params, sample):
        rng = random.Random(f'rv2lean-call:{fid}:{k}'); self.scalars, self.regions = sample
        self.regs = [0] + [rng.getrandbits(32) for _ in range(31)]
        self.sp = LOW + STACK; stack, core = b'', 0
        def word(v):
            nonlocal core, stack
            if core < 8: self.regs[10 + core] = v & 0xffffffff; core += 1
            else: stack += struct.pack('<I', v & 0xffffffff)
        # the regions come after the stack arguments, in random order, at any alignment
        a = self.sp + 64 + rng.randrange(1, 64); order = list(range(len(self.regions))); rng.shuffle(order); self.addr = [0] * len(order)
        for r in order: self.addr[r] = a; a += len(self.regions[r]) + rng.randrange(1, 24)
        assert a <= HIGH, 'regions do not fit'
        si, ri = iter(self.scalars), iter(self.addr)
        for p in params:
            if p['kind'] == 'region': word(next(ri)); continue
            n, v = WIDTH[p['kind']], next(si)
            if n == 8:   # a pair of registers of any parity; on the stack aligned to 8 bytes
                if core >= 8 and len(stack) % 8: stack += bytes(4)
                word(v); word(v >> 32)
            else: word(v - (1 << 8 * n) if p['kind'][0] == 'i' and v >> (8 * n - 1) & 1 else v)
        assert len(stack) <= 64
        self.stack = stack; self.regs[1], self.regs[2] = RET, self.sp
def ram(segs, call=None):
    top = max([HIGH] + [a + n for a, n, _, f in segs if not f & 1]); m = bytearray(junk(a) for a in range(top))
    for a, n, d, f in segs:
        if not f & 1: m[a:a + n] = d
    return m
class Reference:
    def __init__(self, segs, entry):
        self.uc, self.entry, self.base = Uc(UC_ARCH_RISCV, UC_MODE_RISCV32), entry, ram(segs); self.wild = 0
        self.uc.mem_map(0, (len(self.base) + 0xfff) & ~0xfff, UC_PROT_ALL)
        for a, n, d, f in segs:
            if f & 1: self.uc.mem_map(a & ~0xfff, (n + 0x1fff) & ~0xfff, UC_PROT_READ | UC_PROT_EXEC); self.uc.mem_write(a, bytes(d))
        self.uc.mem_map(RET, 0x1000, UC_PROT_READ | UC_PROT_EXEC)
    def memory(self, call):
        m = bytearray(self.base); m[call.sp:call.sp + len(call.stack)] = call.stack
        for a, r in zip(call.addr, call.regions): m[a:a + len(r)] = r
        return bytes(m)
    def run(self, call):
        uc, bad = self.uc, None; uc.mem_write(0, self.memory(call))
        for i in range(1, 32): uc.reg_write(UC_RISCV_REG_X0 + i, call.regs[i])
        try: uc.emu_start(self.entry, RET, timeout=TIMEOUT)
        except UcError as e: bad = f'trap: {e}'
        pc = uc.reg_read(UC_RISCV_REG_PC)
        if not bad and pc != RET: bad = f'no return: stopped at {pc:#x}'
        return bad or 'return', [uc.reg_read(UC_RISCV_REG_X0 + i) for i in range(32)], bytes(uc.mem_read(0, len(self.base)))
