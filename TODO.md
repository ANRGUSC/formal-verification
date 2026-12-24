# ANRGUSC formal verification to-do

A living research and engineering checklist. Items are proposals or outstanding review work until evidence of completion is recorded. Updated December 24, 2026.

## Verilog2Lean

- [ ] Review [PR #4](https://github.com/ANRGUSC/verilog2lean/pull/4), including corrected assumption semantics, regression evidence and CI; integrate after review.
- [ ] Strengthen translation fidelity with independently reviewed, benign circuit fixtures and matched RTL/Lean evaluation; document unsupported constructs and every translation assumption.
- [ ] Improve automatic proof coverage on unfamiliar synthesizable RTL. Measure results on a frozen development/held-out split, with checked theorems distinguished from translation acceptance and simulation results.
- [ ] Demonstrate reusable compositional proofs for locally specified hardware blocks and a system-level contract (for example, a small ready/valid pipeline or FIFO). Show that the overall proof remains applicable when a component changes while preserving its contract.
- [ ] Publish a documented, versioned release with clean-install instructions, tutorial examples and a stable regression suite after the above review gates.

## Wasm2Lean

- [ ] Complete [PR #17](https://github.com/ANRGUSC/wasm2lean/pull/17): exact compiled default WASI `cat` startup-to-normal-exit theorem, including the remaining finite-memory certificate, independent replay and full current-head CI.
- [ ] Consolidate WASI host semantics and linking evidence; review the disposition of [issue #6](https://github.com/ANRGUSC/wasm2lean/issues/6) against the latest implementation.
- [ ] Broaden loop-equivalence and Rust property-proof coverage toward 100% of the frozen eligible corpus. Report denominators, explicit assumptions, and independent hold-out results; keep runtime-test agreement separate from kernel-checked proofs.
- [ ] Rerun the frozen Rust, WASI, property and other regression suites on the integrated revision; document reproducible proof artifacts and remaining unsupported semantics.
- [ ] Release version 0.3 with a clean-install end-to-end workflow and a reviewed proof/evidence ledger.

## Stateright-TL

- [ ] Review and integrate [PR #6](https://github.com/ANRGUSC/stateright-tl/pull/6), providing Lasso as an optional LTL backend alongside the Lean-verified serial Rust kernel. Reconcile the branches and retain comparable correctness evidence and CI.
- [ ] Add an opt-in multiple-witness diagnostic mode for authorized functional-correctness testing. Preserve the default single-verdict workflow, group redundant observations for review, and evaluate usefulness on controlled benign fixtures.
- [ ] Continue scoped branching-time certification ([PR #9](https://github.com/ANRGUSC/stateright-tl/pull/9)) and review upstream synchronization ([PR #10](https://github.com/ANRGUSC/stateright-tl/pull/10)) after exact-head CI.

## Stateright Frontends

- [ ] Adopt the reviewed Stateright-TL engine updates in the packaged Frontends release, with cross-language compatibility checks and reproducible installation evidence.

## RV2Lean

- [ ] Review [PR #25](https://github.com/ANRGUSC/rv2lean/pull/25) and consolidate reviewed `multi-agent` improvements into main after combined CI and proof-scope review.
- [ ] Improve automatic exact-byte functional correctness proof coverage on a frozen held-out corpus, with explicit entry conditions and restricted/conditional obligations reported separately.
- [ ] Extend compositional proofs from individual compiled routines to meaningful application-level functional guarantees, with independently replayable evidence on authorized firmware examples.
- [ ] Triage the open issue backlog; reconcile the reviewed certificate semantics and documentation with the published claims.
- [ ] Freeze reproducible CC2Lean/NFM evaluation results, including exact artifacts, distinct benchmark cohorts, assumptions, proof counts and independent replay. Preserve the validated release baseline.

## ARM2Lean

- [ ] Extend the AArch64 executable model and automatic proof generator beyond small leaf-register functions to ordinary memory operations, structured control flow and function-call/return contracts; document ISA and ABI semantics and assumptions.
- [ ] Independently evaluate automatic proof coverage on a frozen held-out set of compiled C/Rust applications and Rattle adapters. Compare functional contracts across ARM64 and RV32 under matched assumptions; report concrete replay and Lean proof evidence separately.
- [ ] Deliver a clean-install release and representative ARM Linux workflow, including a reproducible hosted ARM64 test and clear RK3588 applicability boundaries.

## CC2Lean — Unified coverage and capability metrics

- [ ] Establish a consistent, independently reviewed coverage framework for RV2Lean, ARM2Lean, CortexM2Lean and Wasm2Lean. Long-term goal: arbitrary compiled programs for each supported platform can be verified against meaningful stated functional contracts. Publish a comparable per-platform scorecard with frozen representative development and held-out cohorts, explicit denominators, and separate percentages for (1) instruction/operation semantics, (2) successful exact-byte import and executable-model generation, (3) concrete reference-execution agreement, (4) automatically kernel-checked functional properties, (5) complete entry-to-exit/application guarantees, and (6) proof admission over intended inputs. Separate unconditional, conditional, restricted, unsupported, inconclusive, and contradicted properties. Include compiler, ABI, runtime/host, memory, concurrency and architecture coverage; never combine test passes with proof coverage or silently exclude unsupported cases. Report the percentage of requested contracts actually proved on every cohort, and track it toward 100%; retain platform-specific limits and assumptions instead of averaging incompatible metrics. Publish reusable benchmark manifests, evidence and versioned scorecards in the hub, and use Rattle2Rust as a cross-platform integration case study.

## CortexM2Lean

- [ ] Expand Thumb instruction and executable-model coverage: integer instructions, memory, stack, branches, high registers, instruction fetch and ordinary return semantics; keep unsupported forms explicit.
- [ ] Prove complete ordinary compiled C/Rust functions against AAPCS functional contracts, with exact linked ELF identity and independent reference validation on a frozen held-out corpus.
- [ ] Develop compositional application-level verification over benign embedded examples, with explicit memory/peripheral, interrupt and exception abstractions; start with emulated STM32-class workloads.
- [ ] Extend Thumb-2 and additional Cortex-M architectural profiles; apply the unified CC2Lean scorecard and provide a reproducible clean-install release.

## Rattle2Rust

- [ ] Review [PR #14](https://github.com/ANRGUSC/rattle2rust/pull/14) and resolve the evaluation CI blocker in [PR #15](https://github.com/ANRGUSC/rattle2rust/pull/15). Preserve the frozen 80/20 split and distinguish synthetic scalar ports from actual upstream MIR artifacts.
- [ ] Complete one end-to-end certified annotated Rattle application, linking the original AnTT contract, actual compiler-emitted MIR, generated Rust, and exact compiled ELF with a compositional Lean theorem and independent emulator replay.
- [ ] Extend verified genuine compiler-output coverage across the frozen 100-program cohort, explicitly accounting for unsupported cases and separate normalization, translation and executable-property proof coverage.
- [ ] Carry the verified functional-contract workflow to ARM64 and other CC2Lean backends where supported, and document a clean-install cross-platform demonstration and its limits.

## Property Scout — Specification discovery as the lead verification stage

**Vision:** Given a software design and its intended functional behavior, produce a thoughtful, comprehensive, traceable set of questions and candidate specifications. Property Scout should lead the verification workflow, connecting human-reviewed requirements to appropriate Stateright-TL/Frontends checks (invariants, LTL, CTL and CTL*) and Lean proof obligations (functional contracts, refinement and composition). Aim toward 99.99% coverage of an independently adjudicated, explicit reference set of relevant requirements; completeness for arbitrary unknown requirements cannot be established by a percentage alone. Current v2.3/v2.4 results are not yet strong evidence that this ambition has been achieved.

- [ ] Reassess the design against the full property-specification literature, especially [Dwyer, Avrunin and Corbett, ICSE 1999](https://matthewbdwyer.github.io/psp/papers.html), and complementary work on requirements elicitation. Document what the existing pattern library covers and what it misses, including branching-time, functional and compositional mathematical guarantees.
- [ ] Review Scott's iterative functional-correctness investigation process with him and compare its requirements-review and evidence-adjudication stages to Property Scout. Incorporate validated lessons for benign requirements elicitation and human-supervised diagnosis on authorized examples; keep findings tied to reviewed intended behavior.
- [ ] Study Specular's current specification workflow and evaluate which ideas complement Property Scout, using equivalent inputs, resource budgets and independent reviewers.
- [ ] Design a unified property inventory with rationale, source requirement, applicability, assumptions, appropriate verification method and evidence status. Distinguish semantic duplicates, relevant unverified properties, unsupported properties and verified results. Use independent reviewers to evaluate completeness and relevance on representative held-out systems.

- [ ] Review draft [PR #9](https://github.com/ANRGUSC/property-scout/pull/9), resolve distribution CI, and assess the trade-off between improved transfer and decreased reference-property recall before release.
- [ ] Independently compare Scout-assisted property specification against direct agent-assisted specification on a frozen, benign held-out requirements benchmark. Measure reference coverage, precision, reviewability, actual end-to-end effort and cost on matched inputs and budgets.
- [ ] Evaluate whether Scout adds incremental value to Stateright Frontends and Specular's current workflow in the planned controlled study. Keep evaluation results separate from implementation claims.
- [ ] Review [Scott's issue #2](https://github.com/ANRGUSC/property-scout/issues/2) for functional-correctness specification needs; prioritize additional scope only if controlled evidence supports it.
- [ ] Make an explicit continue/refocus/park decision based on demonstrated value. Avoid a large new expansion campaign until the evidence is convincing.
