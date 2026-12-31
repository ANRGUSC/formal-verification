# Proof rows on hosted runners

The workflow [`rows.yml`](.github/workflows/rows.yml) runs the 50 development functions of this kit through one of the four tools, at any commit that is pushed to the tool's own repository. It uses GitHub's free hosted runners.

## Request

A pushed file `requests/NAME.json` starts the run. The name of the file is the name of the result, so take a new one each time.

```json
{"tool": "cortexm2lean", "commit": "<40 characters>", "profile": "armv7m", "ids": ["D03", "D05"], "shards": 2}
```

| Key | Values |
|---|---|
| `tool` | `rv2lean`, `cortexm2lean`, `wasm2lean`, `arm2lean` |
| `commit` | full 40 characters, pushed to `ANRGUSC/<tool>` |
| `profile` | `armv6m` or `armv7m` for `cortexm2lean`. The others have one profile, and the key can be left out |
| `ids` | `"all"`, or a list of `D01` to `D50` |
| `shards` | 1 to 15 jobs that run at the same time. The ids are dealt out in turn |

A push can hold several requests. Agents on the campaign machine use the helper instead, which also waits and fetches the results:

```sh
/home/claude/campaign-tools/hosted-row rv2lean COMMIT D03,D05,D06
/home/claude/campaign-tools/hosted-row cortexm2lean COMMIT all --profile armv7m --shards 10
/home/claude/campaign-tools/hosted-row --resume NAME
```

## What a run does

1. `build` compiles the prover at the commit and builds the images with the tool's own build script. Every image must have the SHA-256 that the tool has committed, or the job fails. The compiled prover and the images go to the cache under the tool's commit.
2. Each shard takes them from the cache, checks the hashes again, and gives its functions one after the other to the tool's own row driver.
3. The last job commits the rows to the branch [`cc2lean-dev-results`](../../tree/cc2lean-dev-results), under `results/NAME/RUN/`: `summary.md` with the table, and `ID.json`, the tool's own row with a `hosted` part added. It is the only job that may write, and it starts no further run.
4. `log_tail` in `hosted` holds up to 60 lines of the prover's messages. Messages quote goals, and goals hold terms of the contract, so lines with terms are left out and counted ([`ci/safe.py`](ci/safe.py)). The whole messages are in the artifact `rows-NAME-SHARD`, for 30 days. Open it in a browser: the campaign machine can't reach the storage host of artifacts and logs.

Hashes come from `benchmarks/contracts/rv2lean-rv32imc-dev.json` (RV2Lean) and `bench/manifest.json` (CortexM2Lean, ARM2Lean). **Wasm2Lean has no committed manifest.** Its modules are compared with [`ci/wasm-images.json`](ci/wasm-images.json), written from the modules of the campaign machine. The five hashes that Wasm2Lean does commit, in `wasm-dev-refuted.json`, are the same there.

A function that isn't proved is a normal result. The job fails only if the setup breaks, an image differs, or the driver leaves no row. The end of the failed step's output is then in `failed-*.txt` beside the rows.

## Limits

- Two cores, 6 GB and 300 seconds for each function, as in scorecard version 1. The two cores are set with `taskset`, and memory and time by the tool itself. One function runs at a time on each runner.
- **Hosted times come from another CPU than the local scorecard runs.** Compare them with other hosted times only. A function near the 300 seconds can have another label here than on the scorecard machine. The CPU is in each row.
- The helper prints the tool's committed label and seconds beside each row. RV2Lean's committed row is older than its shared 300-second budget: for functions without a proof it gives the proof attempt only, and the hosted figure adds the search.
- **D12 to D15 run here with given inputs since 31 December 2026.** Their refutations need one input each, written by hand: `inputs/dev-conflict-inputs.json` (`inputs/README.md` says where the inputs come from). `ci/rows.py` passes the file to the tool. Before that date the inputs were not in this repository, and rows for D12 to D15 from earlier runs say nothing about the tool.
- For D12 to D15, D35 and every function with a breaking input, only the row is uploaded, without messages.
- RV2Lean's rows hold no memory figure. The peak is read from the tool's own sampling of the Lean process, every 0.2 seconds.
- Everything here is public: requests, tables, rows and messages.
