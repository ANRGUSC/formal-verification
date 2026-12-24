# ANRGUSC formal verification to-do

A living research and engineering checklist. Items are proposals or outstanding review work until evidence of completion is recorded. Updated December 24, 2026.

## Verilog2Lean

- [ ] Review [PR #4](https://github.com/ANRGUSC/verilog2lean/pull/4), including corrected assumption semantics, regression evidence and CI; integrate after review.
- [ ] Strengthen translation fidelity with independently reviewed, benign circuit fixtures and matched RTL/Lean evaluation; document unsupported constructs and every translation assumption.
- [ ] Improve automatic proof coverage on unfamiliar synthesizable RTL. Measure results on a frozen development/held-out split, with checked theorems distinguished from translation acceptance and simulation results.
- [ ] Demonstrate reusable compositional proofs for locally specified hardware blocks and a system-level contract (for example, a small ready/valid pipeline or FIFO). Show that the overall proof remains applicable when a component changes while preserving its contract.
- [ ] Publish a documented, versioned release with clean-install instructions, tutorial examples and a stable regression suite after the above review gates.
