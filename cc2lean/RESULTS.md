# CC2Lean results

*In progress: rows appear as each tool reports.*

*Made by `make_scorecard.py` from the files in `results/`. The rules are in [SCORECARD.md](SCORECARD.md). Measures and tools are never averaged.*

## Development side

| Tool | Profile | 1 Instruction semantics | 2 Exact-byte import | 3 Reference agreement | 4 Checked properties | 5 Complete guarantees | 6 Proof admission |
|---|---|---|---|---|---|---|---|
| [ARM2Lean](https://github.com/ANRGUSC/arm2lean/blob/e3fd631c0663705336f1d26e6a128611a899e85e/docs/cohort.md) | A64 | not measured | 50/50 (100.0%) | 50/50 (100.0%) | not measured | not measured | not measured |
| [CortexM2Lean](https://github.com/ANRGUSC/cortexm2lean/blob/1eed4e668e421843065d77713a660f65aa2d8741/docs/scorecard.md) | ARMv6-M | 82/82 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | 23/50 (46.0%) | automatic 0/5 (0.0%), assisted 2/5 (40.0%) | 4600/10000 (46.0%) |
| [CortexM2Lean](https://github.com/ANRGUSC/cortexm2lean/blob/1eed4e668e421843065d77713a660f65aa2d8741/docs/scorecard.md) | ARMv7-M | 225/225 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | 28/50 (56.0%) | automatic 0/5 (0.0%), assisted 3/5 (60.0%) | 5600/10000 (56.0%) |
| [RV2Lean](https://github.com/ANRGUSC/rv2lean/blob/e8e9d940d1e1dd5c8b863dad40a9537c031c586f/benchmarks/contracts/rv2lean-rv32imc-dev.json) | RV32IMC | 74/75 (98.7%) | 50/50 (100.0%) | 50/50 (100.0%) | 27/50 (54.0%) | not measured | 5400/10000 (54.0%) |
| [Wasm2Lean](https://github.com/ANRGUSC/wasm2lean/blob/cd6b4510d1ea3a59ec2ab8a7826ffed5949e2c5f/bench/contracts/wasm-dev.json) | Wasm core 1.0 | 172/172 (100.0%) | 50/50 (100.0%) | 49/50 (98.0%) | 24/50 (48.0%) | not measured | 4800/10000 (48.0%) |

Labels behind measure 4:

| Tool | Profile | unconditional | restricted | conditional | contradicted | unsupported | inconclusive |
|---|---|---|---|---|---|---|---|
| CortexM2Lean | ARMv6-M | 23 | 0 | 0 | 5 | 0 | 22 |
| CortexM2Lean | ARMv7-M | 28 | 0 | 0 | 5 | 0 | 17 |
| RV2Lean | RV32IMC | 27 | 0 | 0 | 5 | 0 | 18 |
| Wasm2Lean | Wasm core 1.0 | 24 | 0 | 6 | 5 | 0 | 15 |

Notes:

- ARM2Lean, A64: a separate reviewer rebuilt 8 of the 50 functions and ran them again. The machine code has no floating point: C is built with general registers only and Rust for the softfloat target.
- CortexM2Lean, ARMv6-M: of the five contradicted functions, D13 and D35 have a Lean proof of the failure. For D12, D14 and D15 that proof ran out of memory or time, and the label rests on the cohort's reference run. The tool's own page lists those three as inconclusive.
- CortexM2Lean, ARMv6-M: a separate process judges each finished theorem: its exact statement, its axioms and a second kernel check. No proved row needs the start value of a writable global.
- CortexM2Lean, ARMv7-M: of the five contradicted functions, D13 and D35 have a Lean proof of the failure. For D12, D14 and D15 that proof ran out of memory or time, and the label rests on the cohort's reference run. The tool's own page lists those three as inconclusive.
- CortexM2Lean, ARMv7-M: a separate process judges each finished theorem: its exact statement, its axioms and a second kernel check. No proved row needs the start value of a writable global.
- RV2Lean, RV32IMC: one command built, imported, compared and proved all 50 at one commit. A separate process judged each finished theorem: its exact statement, its axioms and a second kernel check.
- RV2Lean, RV32IMC: of the five contradicted functions, the tool's own search found D12, D15 and D35. For D13 and D14 the label rests on the cohort's reference run, and the tool's own page lists those two as inconclusive. There is no Lean proof of the failure.
- Wasm2Lean, Wasm core 1.0: measured with `wasm2lean prove contract`, once, with 5 minutes and 6 GB for each function, including the separate check of the theorem. The agreement with Node comes from commit 7b068c6 of the same tool, and the instruction forms from commit 66fc594.
- Wasm2Lean, Wasm core 1.0: on 11 of the 200 samples of D24 the interpreter of the model ran out of memory and gave no answer, so that function does not count in measure 3.
- Wasm2Lean, Wasm core 1.0: the six conditional functions need start values that an earlier call or the host can change, mostly constant tables, because Wasm has no read-only memory.
- Wasm2Lean, Wasm core 1.0: the five contradicted functions are shown by a run on which code and documentation differ, confirmed by the reference. There is no Lean proof of the failure.

## Held-out side

The run is being prepared for the three finished tools. The rule said to wait for all four, and the maintainer changed that on December 26, 2026: ARM2Lean gets its own run once it is frozen. See [the plan](HELD_OUT_RUN.md).

**How to read it**

- **Ceilings:** a tool that makes no mistake reaches 45 of 50 functions on the development side and 47 of 50 on the held-out side. The original code of the others contradicts its own documentation. One program on each side does so too, which leaves 4 of 5. On ARMv6-M the development side leaves 3 of 5, because one more frozen program is ARMv7-M code.
- **Samples:** the inputs on which the original code breaks its documentation are left out of the 200 samples, so measures 3 and 6 do not show them. Measure 4 does.
- **Assumed by every unconditional proof:** for machine code the calling convention, a valid stack and return address, and valid memory as the contract names it. For Wasm the instance, its memory and its imports.
- **Outside every theorem:** the compiler and the operating system or board, concurrency, and whether the model of the instructions is right. Measures 1 and 3 test that last point.
- **Measure 5:** automatic proofs come from the tool alone, assisted ones were written by an agent with the tool.

## Case study: Rattle2Rust

The path from a Rattle program to RISC-V machine code, on a frozen roster of 100 small programs from six fields. It is a chain through a source language, so its rows are not comparable with the rows above. The 20 held-out programs were seen before by the project: they are held out for this round only.

**[From the Rattle source or the compiler's own intermediate code (MIR) to machine code (RV32)](https://github.com/ANRGUSC/rattle2rust/blob/9f1fdd52f7c5facdb425a18e2b31e96677fa091f/docs/CAMPAIGN8.md)**

| Step | Development | Held out, seen before |
|---|---|---|
| The real compiler's MIR is imported, and its normal form proved equal | 79/80 (98.8%) | 20/20 (100.0%) |
| Machine code equals that MIR for all inputs, kernel proof | 79/80 (98.8%) | 20/20 (100.0%) |
| Machine code equals the project's own reading of the source for all inputs, kernel proof | 80/80 (100.0%) | 20/20 (100.0%) |
| Machine code meets the written contract for all inputs, kernel proof | 80/80 (100.0%) | 20/20 (100.0%) |

The provers were frozen at db6db8c before the one run on the held-out programs. The compiler rejects the one missing program. The contracts are full formulas for the result, written by hand by the project, and some of them read much like the program. The programs are small, without loops or memory, so this is no estimate for other people's code. Z3 had passed the held-out contracts in an earlier campaign.
