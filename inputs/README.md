# Given inputs for the contract conflicts D12 to D15

`dev-conflict-inputs.json` holds one input each for D12, D13, D14 and D15: four of the five development functions whose frozen
contract disagrees with the code (the fifth is D35, whose input the tools find by themselves).

**This folder is not part of the frozen kit.** `dev-v1/` is unchanged, and its commitment does not cover this file.

## Where the inputs come from
- Written by hand, by an AI agent working for the maintainers, during the development surge of 30 and 31 December 2026, after
  development results had been seen. No tool found them.
- Derived only from each function's contract folder in `dev-v1/`: `notes` in `contract.json` names the conflict with an example,
  `samples.py` says the same inputs were left out of the samples, and `pre` in `Contract.lean` gives the lengths. D12, D13 and D14
  use the example of the notes; D15 uses the smallest call of the kind the notes name.
- Checked on a native build of the frozen shim: for all four, `pre` holds and `post` fails.
- Published on 31 December 2026 by the maintainer's decision, so that the hosted workflow can reproduce every refutation.

## What a refutation with a given input shows
Each tool turns the input into a Lean proof that the machine code, started in that state, breaks the contract; the tool's separate
judge checks the proof. A wrong input cannot be accepted: the proof would fail. What it does not show is that the tool can find such
an input: for D12 to D15 the input is **given**, and every table or paper that reports these rows should say so.

## Format
`{"D12": {"scalars": [n, ...], "regions": [[byte, ...], ...]}, ...}`. Scalars are naturals, zero-extended from the declared width.
Regions are lists of byte values, one list per region parameter in order, inputs and outputs alike, with the length that `pre` asks for.
The tools read the file named by the environment variable `CC2LEAN_COUNTEREXAMPLES`; `ci/rows.py` sets it to this file.
