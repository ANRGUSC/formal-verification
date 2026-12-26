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
