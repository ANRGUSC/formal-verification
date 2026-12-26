# Runners of the development rows
The hub measured RV2Lean and Wasm2Lean with these scripts, without changing the tools. Put them in one folder beside the released development set: `dev-v1/`, `rv2lean/` and `wasm2lean/` (clones at the commits named in the result files), `rv/adapter/` and `wasm/adapter/`. Then run `sh rv/adapter/run.sh` and `sh wasm/adapter/reproduce.sh`. Every step ran, one by one. The scripts have not yet run in one go.

- **RV2Lean:** the linker places the functions that are reached side by side. Without that, 22 and not 29 functions import, because the importer takes one unbroken range of code. The generator went past the 6 GB limit on D38 and D50.
- **Wasm2Lean:** the tool has no command that takes a contract. The runner states the contract over the tool's own summary and tries one fixed proof script, so part of the 0 of 50 may lie in the runner. Copy each `contracts/dev/<id>/Contract.lean` to `wasm/adapter/lean/Contracts/<id>.lean` first.
- `manifest.json` has the compiler flags and the hash of every final file.
- The step that confirms the contradicted functions is not in this folder, because its inputs are about other projects' code. Without it, `run.sh` and `reproduce.sh` stop at that step.
