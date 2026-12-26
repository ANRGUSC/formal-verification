# CC2Lean results

*In progress: rows appear as each tool reports.*

*Made by `make_scorecard.py` from the files in `results/`. The rules are in [SCORECARD.md](SCORECARD.md). Measures and tools are never averaged.*

## Development side

| Tool | Profile | 1 Instruction semantics | 2 Exact-byte import | 3 Reference agreement | 4 Checked properties | 5 Complete guarantees | 6 Proof admission |
|---|---|---|---|---|---|---|---|
| [CortexM2Lean](https://github.com/ANRGUSC/cortexm2lean/tree/6c2e8443462cbe640eb26b172b1ae41b912266a2/evidence) | ARMv6-M | 82/82 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | not measured | not measured | not measured |
| [CortexM2Lean](https://github.com/ANRGUSC/cortexm2lean/tree/6c2e8443462cbe640eb26b172b1ae41b912266a2/evidence) | ARMv7-M | 225/225 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | not measured | not measured | not measured |

## Held-out side

Not run yet. It opens once, after all four tools are frozen by commit.

**Ceilings:** on the development side 45 of 50 functions and 4 of 5 programs, on the held-out side 47 of 50 and 4 of 5. The original code of the others contradicts its own documentation.
