# CC2Lean results

*In progress: rows appear as each tool reports.*

*Made by `make_scorecard.py` from the files in `results/`. The rules are in [SCORECARD.md](SCORECARD.md). Measures and tools are never averaged.*

## Development side

| Tool | Profile | 1 Instruction semantics | 2 Exact-byte import | 3 Reference agreement | 4 Checked properties | 5 Complete guarantees | 6 Proof admission |
|---|---|---|---|---|---|---|---|
| [ARM2Lean](https://github.com/ANRGUSC/arm2lean/blob/e3fd631c0663705336f1d26e6a128611a899e85e/docs/cohort.md) | A64 | not measured | 50/50 (100.0%) | 50/50 (100.0%) | not measured | not measured | not measured |
| [CortexM2Lean](https://github.com/ANRGUSC/cortexm2lean/blob/1eed4e668e421843065d77713a660f65aa2d8741/docs/scorecard.md) | ARMv6-M | 82/82 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | 23/50 (46.0%) | automatic 0/5 (0.0%), assisted 2/5 (40.0%) | 4600/10000 (46.0%) |
| [CortexM2Lean](https://github.com/ANRGUSC/cortexm2lean/blob/1eed4e668e421843065d77713a660f65aa2d8741/docs/scorecard.md) | ARMv7-M | 225/225 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | 28/50 (56.0%) | automatic 0/5 (0.0%), assisted 3/5 (60.0%) | 5600/10000 (56.0%) |
| [RV2Lean](https://github.com/ANRGUSC/rv2lean/pull/40) | RV32IMC | 74/75 (98.7%) | 50/50 (100.0%) | 50/50 (100.0%) | 23/50 (46.0%) | not measured | 4600/10000 (46.0%) |
| [Wasm2Lean](https://github.com/ANRGUSC/formal-verification/tree/91ec8b79678f3f65d1cf1607b7543b7c1f059dd9/cc2lean/runners/wasm2lean) | Wasm core 1.0 | 172/172 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | 0/50 (0.0%) | not measured | 0/10000 (0.0%) |

Labels behind measure 4:

| Tool | Profile | unconditional | restricted | conditional | contradicted | unsupported | inconclusive |
|---|---|---|---|---|---|---|---|
| CortexM2Lean | ARMv6-M | 23 | 0 | 0 | 5 | 0 | 22 |
| CortexM2Lean | ARMv7-M | 28 | 0 | 0 | 5 | 0 | 17 |
| RV2Lean | RV32IMC | 23 | 0 | 0 | 5 | 0 | 22 |
| Wasm2Lean | Wasm core 1.0 | 0 | 0 | 0 | 5 | 0 | 45 |

Notes:

- ARM2Lean, A64: a separate reviewer rebuilt 8 of the 50 functions and ran them again. The machine code has no floating point: C is built with general registers only and Rust for the softfloat target.
- CortexM2Lean, ARMv6-M: of the five contradicted functions, D13 and D35 have a Lean proof of the failure. For D12, D14 and D15 that proof ran out of memory or time, and the label rests on the cohort's reference run. The tool's own page lists those three as inconclusive.
- CortexM2Lean, ARMv6-M: a separate process judges each finished theorem: its exact statement, its axioms and a second kernel check. No proved row needs the start value of a writable global.
- CortexM2Lean, ARMv7-M: of the five contradicted functions, D13 and D35 have a Lean proof of the failure. For D12, D14 and D15 that proof ran out of memory or time, and the label rests on the cohort's reference run. The tool's own page lists those three as inconclusive.
- CortexM2Lean, ARMv7-M: a separate process judges each finished theorem: its exact statement, its axioms and a second kernel check. No proved row needs the start value of a writable global.
- RV2Lean, RV32IMC: the five contradicted functions are shown by a run on which code and documentation differ, confirmed by the reference. There is no Lean proof of the failure.
- RV2Lean, RV32IMC: measures 2 and 3 were run at 06859be by the author and by a separate reviewer (pull request 39). Measures 4 and 6 are from the contract prover at 0555ab1. A separate agent rebuilt 5 of the 23 proofs, checked the bytes and statements of all 23 and tried 13 false claims, which were all refused.
- RV2Lean, RV32IMC: the prover trusts the contract file: one written to deceive it, with macros of its own, got a false claim accepted in that review. The 50 frozen contracts define no macros.
- Wasm2Lean, Wasm core 1.0: the five contradicted functions are shown by a run on which code and documentation differ, confirmed by the reference. There is no Lean proof of the failure.
- Wasm2Lean, Wasm core 1.0: 35 functions were not attempted, because the measured version makes no functional summary of a loop. That version also has no command that takes a contract: the hub's runner tried one fixed proof script on the other functions, so part of the 0 may lie in the runner.

## Held-out side

Not run yet. It opens once, after all four tools are frozen by commit.

**How to read it**

- **Ceilings:** a tool that makes no mistake reaches 45 of 50 functions on the development side and 47 of 50 on the held-out side. The original code of the others contradicts its own documentation. One program on each side does so too, which leaves 4 of 5. On ARMv6-M the development side leaves 3 of 5, because one more frozen program is ARMv7-M code.
- **Samples:** the inputs on which the original code breaks its documentation are left out of the 200 samples, so measures 3 and 6 do not show them. Measure 4 does.
- **Assumed by every unconditional proof:** for machine code the calling convention, a valid stack and return address, and valid memory as the contract names it. For Wasm the instance, its memory and its imports.
- **Outside every theorem:** the compiler and the operating system or board, concurrency, and whether the model of the instructions is right. Measures 1 and 3 test that last point.
- **Measure 5:** automatic proofs come from the tool alone, assisted ones were written by an agent with the tool.

## Case study: Rattle2Rust

The path from a Rattle program to RISC-V machine code, on a frozen roster of 100 small programs from six fields. It is a chain through a source language, so its rows are not comparable with the rows above. The 20 held-out programs were seen before by the project: they are held out for this round only.

**[Source to machine code (RV32)](https://github.com/ANRGUSC/rattle2rust/blob/2b83cf04183e5098bbe6b19065f26552867218a4/contracts/campaign6-evaluation/README.md)**

| Step | Development | Held out, seen before |
|---|---|---|
| Parsed, exported and compiled | 80/80 (100.0%) | not run yet |
| Machine code, run in an emulator, gives the expected result on 96 inputs each | 80/80 (100.0%) | not run yet |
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
