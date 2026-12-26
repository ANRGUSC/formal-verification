# CC2Lean results

*In progress: rows appear as each tool reports.*

*Made by `make_scorecard.py` from the files in `results/`. The rules are in [SCORECARD.md](SCORECARD.md). Measures and tools are never averaged.*

## Development side

| Tool | Profile | 1 Instruction semantics | 2 Exact-byte import | 3 Reference agreement | 4 Checked properties | 5 Complete guarantees | 6 Proof admission |
|---|---|---|---|---|---|---|---|
| [CortexM2Lean](https://github.com/ANRGUSC/cortexm2lean/tree/6c2e8443462cbe640eb26b172b1ae41b912266a2/evidence) | ARMv6-M | 82/82 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | not measured | not measured | not measured |
| [CortexM2Lean](https://github.com/ANRGUSC/cortexm2lean/tree/6c2e8443462cbe640eb26b172b1ae41b912266a2/evidence) | ARMv7-M | 225/225 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | not measured | not measured | not measured |
| [RV2Lean](https://github.com/ANRGUSC/formal-verification/tree/91ec8b79678f3f65d1cf1607b7543b7c1f059dd9/cc2lean/runners/rv2lean) | RV32IMC | 74/75 (98.7%) | 29/50 (58.0%) | 29/50 (58.0%) | 0/50 (0.0%) | not measured | 0/10000 (0.0%) |
| [Wasm2Lean](https://github.com/ANRGUSC/formal-verification/tree/91ec8b79678f3f65d1cf1607b7543b7c1f059dd9/cc2lean/runners/wasm2lean) | Wasm core 1.0 | 172/172 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | 0/50 (0.0%) | not measured | 0/10000 (0.0%) |

Labels behind measure 4:

| Tool | Profile | unconditional | restricted | conditional | contradicted | unsupported | inconclusive |
|---|---|---|---|---|---|---|---|
| RV2Lean | RV32IMC | 0 | 0 | 0 | 5 | 17 | 28 |
| Wasm2Lean | Wasm core 1.0 | 0 | 0 | 0 | 5 | 0 | 45 |

## Held-out side

Not run yet. It opens once, after all four tools are frozen by commit.

**Ceilings:** on the development side 45 of 50 functions and 4 of 5 programs, on the held-out side 47 of 50 and 4 of 5. The original code of the others contradicts its own documentation.
