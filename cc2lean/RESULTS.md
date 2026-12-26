# CC2Lean results

*In progress: rows appear as each tool reports.*

*Made by `make_scorecard.py` from the files in `results/`. The rules are in [SCORECARD.md](SCORECARD.md). Measures and tools are never averaged.*

## Development side

| Tool | Profile | 1 Instruction semantics | 2 Exact-byte import | 3 Reference agreement | 4 Checked properties | 5 Complete guarantees | 6 Proof admission |
|---|---|---|---|---|---|---|---|
| [CortexM2Lean](https://github.com/ANRGUSC/cortexm2lean/blob/9946482cdcea793c64e6bfb3e7e3d9691c7cc4c2/docs/scorecard.md) | ARMv6-M | 82/82 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | 18/50 (36.0%) | 2/5 (40.0%), 2 assisted | 3600/10000 (36.0%) |
| [CortexM2Lean](https://github.com/ANRGUSC/cortexm2lean/blob/9946482cdcea793c64e6bfb3e7e3d9691c7cc4c2/docs/scorecard.md) | ARMv7-M | 225/225 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | 22/50 (44.0%) | 3/5 (60.0%), 3 assisted | 4400/10000 (44.0%) |
| [RV2Lean](https://github.com/ANRGUSC/rv2lean/pull/40) | RV32IMC | 74/75 (98.7%) | 50/50 (100.0%) | 50/50 (100.0%) | 23/50 (46.0%) | not measured | 4600/10000 (46.0%) |
| [Wasm2Lean](https://github.com/ANRGUSC/formal-verification/tree/91ec8b79678f3f65d1cf1607b7543b7c1f059dd9/cc2lean/runners/wasm2lean) | Wasm core 1.0 | 172/172 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | 0/50 (0.0%) | not measured | 0/10000 (0.0%) |

Labels behind measure 4:

| Tool | Profile | unconditional | restricted | conditional | contradicted | unsupported | inconclusive |
|---|---|---|---|---|---|---|---|
| CortexM2Lean | ARMv6-M | 18 | 0 | 0 | 2 | 0 | 30 |
| CortexM2Lean | ARMv7-M | 22 | 0 | 0 | 2 | 0 | 26 |
| RV2Lean | RV32IMC | 23 | 0 | 0 | 5 | 0 | 22 |
| Wasm2Lean | Wasm core 1.0 | 0 | 0 | 0 | 5 | 0 | 45 |

Notes:

- CortexM2Lean, ARMv6-M: measures 4 and 6 ran with 60 seconds or less instead of 300 for 27 of the unproved functions, so more may close.
- CortexM2Lean, ARMv6-M: a function counts as contradicted only with a Lean proof of the failure. D12, D14 and D15 also contradict their documentation, but that proof ran out of memory or time.
- CortexM2Lean, ARMv7-M: measures 4 and 6 ran with 60 seconds or less instead of 300 for 22 of the unproved functions, so more may close.
- CortexM2Lean, ARMv7-M: a function counts as contradicted only with a Lean proof of the failure. D12, D14 and D15 also contradict their documentation, but that proof ran out of memory or time.
- RV2Lean, RV32IMC: the five contradicted functions are shown by a run on which code and documentation differ, confirmed by the reference. There is no Lean proof of the failure.
- RV2Lean, RV32IMC: measures 2 and 3 were run at 06859be by the author and by a separate reviewer. Measures 4 and 6 are from the contract prover at 0555ab1. A separate agent rebuilt 5 of the 23 proofs, checked the bytes and statements of all 23 and tried 13 false claims, which were all refused.
- Wasm2Lean, Wasm core 1.0: the five contradicted functions are shown by a run on which code and documentation differ, confirmed by the reference. There is no Lean proof of the failure.

## Held-out side

Not run yet. It opens once, after all four tools are frozen by commit.

**Ceilings:** on the development side 45 of 50 functions and 4 of 5 programs, on the held-out side 47 of 50 and 4 of 5. The original code of the others contradicts its own documentation.

## Case study: Rattle2Rust

The path from a Rattle program to RISC-V machine code, on a frozen roster of 100 small programs from six fields. It is a chain through a source language, so its rows are not comparable with the rows above. The 20 held-out programs were seen before by the project: they are held out for this round only.

**[Source to machine code (RV32)](https://github.com/ANRGUSC/rattle2rust/blob/2b83cf04183e5098bbe6b19065f26552867218a4/contracts/campaign6-evaluation/README.md)**

| Step | Development | Held out, seen before |
|---|---|---|
| Parsed, exported and compiled | 80/80 (100.0%) | not run yet |
| Machine code agrees with the emulator on 96 inputs each | 80/80 (100.0%) | not run yet |
| Source always finishes, kernel proof | 47/80 (58.8%) | not run yet |
| Machine code matches its expression, kernel proof | 59/80 (73.8%) | not run yet |
| Expressions equal, kernel proof | 37/80 (46.2%) | not run yet |
| Whole chain in one kernel theorem | 24/80 (30.0%) | not run yet |

Only the last line is a complete proof. The parser and exporter of the source are trusted. The 20 held-out programs have not been run through this chain yet.

**[The compiler's own intermediate code](https://github.com/ANRGUSC/rattle2rust/blob/2b83cf04183e5098bbe6b19065f26552867218a4/contracts/campaign7-mir-evaluation/README.md)**

| Step | Development | Held out, seen before |
|---|---|---|
| Function found in the compiler's output | 67/80 (83.8%) | 17/20 (85.0%) |
| Accepted by the importer | 10/80 (12.5%) | 0/20 (0.0%) |
| Normal form proved equal, kernel proof | 10/80 (12.5%) | 0/20 (0.0%) |

A proof about the normal form says nothing yet about the program's purpose or its machine code. 16 programs share one module that the original compiler rejects, and they count as failures.
