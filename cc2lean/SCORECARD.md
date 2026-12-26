# CC2Lean scorecard, version 1

*Frozen December 25, 2026, approved by the maintainer. AI-reviewed: a separate agent challenged the first draft, and its nine must-fix points are built in. Changes go in a version 2.*

One row per platform (RV2Lean, ARM2Lean, CortexM2Lean, Wasm2Lean) and cohort. Six measures, each printed as count/denominator with the percentage. Measures and platforms are never averaged or combined. A cohort without data for a measure shows "not measured". Each later version shows the trend toward 100%.

## Cohorts
- **Shared cohort:** the same 100 functions from pinned public C and Rust projects, built for all four platforms. 50 development, 50 held out, with no project on both sides and at least 15 Rust functions on each side.
- **Eligible:** non-generic functions of 3 to 40 source lines with no floating point in the signature. They are chosen from source by SHA-256 order before anything is compiled, with C and Rust drawn separately. No project already used in any of the repos, and none with more than 7 of the 50 functions on its side. Exclusion counts are published.
- **Program cohort (measure 5):** 5 development and 5 held-out programs per platform, named in the manifest, because WASI programs and firmware can't be identical. Cortex-M includes one peripheral and one interrupt example.
- **Older cohorts:** existing frozen sets stay as their own labelled rows. The Rattle2Rust case study is a separate row, and its 20 held-out programs are marked "seen before".
- **One look:** the held-out set opens only after all four tools are frozen by commit. The first result stands. Later gains go in a new row marked "after disclosure".
  - *Changed on December 26, 2026, by the maintainer, before the set was opened:* the three finished tools run first, and ARM2Lean runs once it is frozen. See [HELD_OUT_RUN.md](HELD_OUT_RUN.md).

## Denominators
Everything selected stays in. Functions that fail to compile, import, fit in memory or finish count as failures, listed by cause.

## The six measures
| | Measure | Counts | Denominator |
|---|---|---|---|
| 1 | Instruction semantics | Forms modelled in Lean and validated with at least 64 vectors each, edge cases included, against a reference that shares no code with the model. "Modelled only" is a second column. | All forms in the frozen profile: RV32IMC, A64 base integer, ARMv6-M, ARMv7-M (own row), Wasm core 1.0. Groups left out keep their own rows. |
| 2 | Exact-byte import | Functions whose final ELF or Wasm bytes, callees included, become a Lean model that runs and is bound to the file's hash. Unresolved indirect calls and imports are failures. | All functions |
| 3 | Reference agreement | Functions where model and reference agree on result, memory and exit for all 200 sampled inputs. Exit means return, trap or host exit. Two matching model errors are not agreement. | All functions |
| 4 | Checked functional properties | Requested contracts proved by the tool alone. The theorem covers the hash-bound bytes, proves termination, the result and the memory frame, uses standard axioms only, and has a checked witness that its conditions can be met. | All requested contracts |
| 5 | Complete guarantees | Programs with a theorem from entry to exit for the program's frozen contract. Agent-written proofs go in an "assisted" column. | All programs |
| 6 | Proof admission | Sampled intended inputs accepted by a theorem that proves the requested contract. Conditional theorems are shown separately. | All samples: 200 per function, frozen with the contract |

## Requested contracts
One per function, written from the source and its documentation by an agent that has not seen any tool output, reviewed by another, and frozen before the run. It states the result, the memory changed and the intended inputs, with a reason for every input left out. A wrong contract is corrected only in a new version, and the original result stays. Rules written for one specific function are not allowed in the automatic column.

## Labels, applied in this order
1. **Contradicted:** a run confirmed by the reference breaks the contract.
2. **Conditional:** proved under an extra unproved assumption, noting whether it is also restricted.
3. **Restricted:** proved, but some intended inputs or paths are refused.
4. **Unconditional:** proved for all intended inputs under the platform's standard entry conditions only. For the ELF platforms these are the calling convention, a valid stack and return address, and valid memory named in the contract. For Wasm they are the instance, memory and imports. The list is printed with the score.
5. **Unsupported:** including compile and import failures.
6. **Inconclusive:** everything else, with the cause.

The headline of measure 4 is unconditional proofs only, with the other labels beside it.

## Kept apart
RV2Lean's "closed summaries" and Wasm2Lean's fuel bounds keep their own names and never enter measures 4 to 6. Neither do native-evaluation proofs, emulator tests or bounded checks.

## Published with every row
- Manifest: sources, compiler, flags, hashes, contracts, limits and tool commit
- Results: one line per function
- A covered, assumed or unsupported entry for compiler, ABI, runtime or host, memory, concurrency and architecture
- One command that reproduces the row, and an independent replay

All of it goes in the formal-verification hub.

## Limits
2 cores, 6 GB and 5 minutes per function, two at a time, no manual retries. 100 functions take at most about 4.5 hours per platform.
