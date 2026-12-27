# The one run on the held-out functions: plan

*Written and committed on December 26, 2026, before the held-out set was opened.*

## Change to the rule
[SCORECARD.md](SCORECARD.md) says that the held-out set opens only after all four tools are frozen. On December 26, 2026 the maintainer decided to run the three finished tools first. ARM2Lean is still being built. It gets its own single run later, on the same 50 functions, once it is frozen by commit.

Until then:
- Only totals of the three runs are published: counts for each measure and each label. No function, project, contract, per-function result or cause that points to a function.
- Whoever works on ARM2Lean sees none of the set and is not told anything about it.
- No change to ARM2Lean is based on these runs. The maintainer has said so too.
- The held-out programs of measure 5 stay sealed.

## What runs

| Tool | Commit | Command |
|---|---|---|
| RV2Lean | `d4218554fa150cd6d740fee6b43aa74bf2c6045b` | `benchmarks/contracts/run.py` |
| Wasm2Lean | `cd6b4510d1ea3a59ec2ab8a7826ffed5949e2c5f` | `bench/contracts/build.py`, `agree.py`, `run.py`, `search.py`, `results.py` |
| CortexM2Lean, both profiles | `1eed4e668e421843065d77713a660f65aa2d8741` | `bench/run.py`, `bench/prove.py` |

The limits are those of the scorecard: 5 minutes and 6 GB for each function, two functions at a time. The archive is checked against the hash in [COMMITMENTS.md](cohort/COMMITMENTS.md) before the first run. Each tool was tried from start to end on four development functions under held-out names before the set was opened, and gave the same labels as in its published results. Two calls of Wasm2Lean's commands come from these trials: `agree.py` runs once per function, because one missing build would stop it for all, and `search.py` runs only on functions without an unconditional proof. Compilers: clang and lld 18.1.3, rustc 1.100.1. Lean 4.35.0 for RV2Lean, 4.37.1 for the others. Unicorn 2.1.4 and Node 22.24.0 are the references.

## When something breaks
1. **The first row of a function stands**, whatever it says. It is never run again.
2. **A failure of the tool counts against the tool.** That includes a crash, a refused import, a build that fails for its target, the time limit and the memory limit.
3. **A failure of the machine doesn't count as a try.** That is a stopped or restarted computer, a full disk, a project source that can't be downloaded, or a missing compiler. The run goes on only for functions that have no row yet, with the same commit, and this page says how many.
4. **No file of a tool is changed after the set is opened.** If a tool's own command can't handle the set at all, its functions without a row count as failures.
5. **Contradicted:** where the original code breaks its own documentation, the label is given as on the development side, also when the tool doesn't find it. A count found by the tool itself is shown beside it.

## After the run
*Added on December 27, 2026.* The three tools ran one after the other, from December 26, 23:03 UTC to December 27, 02:16 UTC. The computer didn't stop, no function was run twice, and no file of a tool was changed. The totals are in [RESULTS.md](RESULTS.md).
