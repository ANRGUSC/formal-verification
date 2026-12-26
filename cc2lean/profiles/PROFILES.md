# Instruction lists for scorecard measure 1, version 1

*Made December 26, 2026 by `make_profiles.py`. The lists are the denominators of measure 1. A change makes a version 2.*

| List | Forms | By group |
|---|---|---|
| `rv32imc.json` | 75 | RV32I 40, M 8, C 27 |
| `a64-base-integer.json` | 281 | immediate 32, register 89, branch 12, exception, hint and barrier 12, load and store 104, exclusive and acquire/release 32 |
| `armv6m.json` | 82 | 76 of 16 bits, 6 of 32 bits |
| `armv7m.json` | 225 | the 82 above plus 143: 3 of 16 bits, 140 of 32 bits |
| `wasm-core-1.json` | 172 | control 13, parametric 2, variable 5, memory 25, constant 4, comparison 34, arithmetic 64, conversion 25 |

## What counts as one form
One encoding pattern with its own meaning. Register numbers, immediates, conditions, shift kinds and amounts of an operand, and the Thumb "set flags" bit are operands, so they don't make new forms.

- **Split:** a bit that picks another instruction name (CBZ and CBNZ, CPSIE and CPSID, LSL and LSR), the size of a load or store, the addressing mode in A64, 32-bit and 64-bit registers in A64, and the 16-bit and 32-bit version of a Thumb instruction.
- **Not counted:** aliases, meaning another name for a case of a counted form that behaves the same. Examples: MUL in A64 (MADD), CMP in A64 (SUBS), RISC-V `li` and `ret`, 32-bit PUSH (STMDB).
- **Counted although it lies inside a wider pattern:** a case that behaves differently, such as MOV inside ORR, BFC inside BFI, RRX inside ROR, PC-relative loads, and C.NOP.
- **Reserved values** inside a pattern are not forms. A model should refuse them.
- **Wasm:** one opcode is one form. `else` and `end` have opcodes and count.

## How to read an entry
`id`, `mnemonic`, `group`, `width` in bits and `encoding`. A word belongs to a form if `word & mask == match` for one of its pairs and for none in `except`. If two forms fit, the one with more mask bits wins. A 32-bit Thumb word has its first halfword on top. Some forms need two or three pairs, and still count once. Wasm entries have an `opcode` byte.

## What each list includes and leaves out
Groups left out get their own rows. The JSON field `left_out` names their patterns as they appear in the source.

- **RV32IMC:** all of I, M and C for 32 bits, with FENCE, ECALL and EBREAK. Left out: Zicsr, Zifencei, floating-point C instructions, privileged instructions.
- **A64 base integer:** Armv8.0 instructions on general registers, with exclusives, load-acquire and store-release, prefetch, barriers, SVC, BRK and the six named hints (NOP, YIELD, WFE, WFI, SEV, SEVL). Left out: floating point and SIMD, atomics beyond the base (CAS, LDADD, SWP, LDAPR and similar), system registers (MSR, MRS, SYS, SYSL), pointer authentication, SVE and SME. Also out, each as its own row: exception levels and debug (HVC, SMC, ERET, HLT, DRPS, DCPS1 to 3), CRC32, and other extensions after Armv8.0. UDF is a reserved pattern and not a form here.
- **ARMv6-M:** all 16-bit Thumb instructions of that architecture, so no IT, CBZ or CBNZ, plus BL, MRS, MSR, DMB, DSB and ISB. CPS has only the I flag here.
- **ARMv7-M:** the ARMv6-M list plus CBZ, CBNZ, IT and the 32-bit integer instructions, with divide, saturate, exclusives, table branches and hints. Left out: DSP, floating point, coprocessor transfers (CDP, LDC, STC, MCR, MRC, MCRR, MRRC and their "2" versions), PLDW, and everything from Armv8-M.
- **Wasm core 1.0:** every opcode of the first W3C version, floating point included. Later features (sign extension, saturating conversion, bulk memory, references, SIMD) are out.

## Sources
| Source | Version | Commit |
|---|---|---|
| riscv/riscv-opcodes: rv_i, rv32_i, rv_m, rv_c, rv32_c | December 3, 2026 | `a97ddb2afb310d34f681ef0e41845a4130b5decb` |
| qemu/qemu: a64.decode, t16.decode, t32.decode | v10.0.0 | `7c949c53e936aa3a658d84ab53bae5cadaa5d59c` |
| WebAssembly/spec: index of instructions | wg-1.0 | `977f97014c962f7bd1291fcc6d28b41a924882bf` |

Only names and bit patterns were taken, as facts. The grouping and splitting rules are in the script. It stops if a source line is neither used nor named as left out. Two things are not active lines in QEMU: SEV and SEVL come from its commented lines, and DBG is the hint pattern with the fixed bits set by hand.

## Second route
- **Every form:** llvm-mc 18 decoded a random example of each of the 663 RISC-V and Arm forms to the expected name (0 differences, aliases allowed).
- **Nothing missing:** llvm-mc also decoded all 16-bit words (hint and IT words tested singly) and about 300,000 random 32-bit words. Each accepted word that no form owns is in a left-out group, a reserved hint, UDF in A64, a 64-bit shift amount that LLVM prints for RV32, or a CPS flag bit that v6-M and v7-M don't have. This is a sample for 32-bit words, not a proof.
- **Wasm:** the 172 names and opcodes agree with the reference interpreter's decoder in the same commit, a separate file. It treats `else` and `end` separately, so those two were not compared.

Repeat: `python3 -I make_profiles.py fetch DIR`, then `build DIR`, then `check DIR` (about 20 seconds).

## Open points
- **UDF:** the 16-bit form counts in ARMv6-M. The 32-bit UDF counts only in ARMv7-M, because LLVM refuses it for v6-M and the agreed v6-M set doesn't name it. The Arm manual may list it for v6-M too.
- **Arm manuals were not available as machine-readable text.** The split into forms follows them from knowledge and was not compared page by page.
- **Smaller A64 denominator:** the exception-level, debug and CRC32 rows were not in the original request. Adding them back would add 8 forms for exception levels and debug and 8 for CRC32.
