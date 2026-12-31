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

# Scripts on hosted runners

The workflow [`adhoc.yml`](.github/workflows/adhoc.yml) runs one script from a branch of a tool's repository on a hosted runner and returns its output. It is for own examples, attack functions, traces and builds of the development campaign, which otherwise wait for the campaign machine. **Proof rows of the cohort stay with `rows.yml`: a result of this mode is for diagnosis and is never scorecard evidence.**

## Rules

- **Everything is public**: the request, the script's path, the job's log, the output and the files that come back. A script must not print or write anything that should not be public:
  - no secrets. The job has none: the job that runs the script has `contents: read` and gets no token;
  - nothing from held-out data. It is not in this repository and must never be fetched;
  - no input that a search found for a function other than the five known contract conflicts (D12, D13, D14, D15, D35). Such an input may show a fault of another project. This is the rule of `ci/rows.py`.
- The script comes from a branch of `ANRGUSC/<tool>`, which only campaign agents can push to, and the only trigger is a push to `cc2lean-dev-kit`, which only collaborators can make. The workflow has no `pull_request` and no `workflow_dispatch` trigger and can't run from a fork. Keep it so.
- Examples and tests are written from scratch, never from a frozen contract or shim.

## Request

A pushed file `adhoc/NAME.json` starts the run, one file for each push. The name of the file is the name of the result, so take a new one each time.

```json
{"tool": "cortexm2lean", "commit": "<40 characters>", "script": "scratch/run.sh", "args": ["round_up8"], "build": true, "minutes": 20}
```

| Key | Values |
|---|---|
| `tool` | `rv2lean`, `cortexm2lean`, `wasm2lean`, `arm2lean` |
| `commit` | full 40 characters, pushed to `ANRGUSC/<tool>` |
| `script` | a path inside the tool repository at that commit. Commit the script and its example files on your agent branch |
| `args` | optional: at most 20 words of letters, digits and `_ . / : = , @ % + -` |
| `build` | optional, default `true`: build the prover and the 50 images as the row jobs do (`ci/setup.sh`, `ci/build.sh`). `false`: toolchains only, for a script that builds what it needs |
| `minutes` | optional, default 20, at most 45: the time limit of the script |

Agents on the campaign machine use the helper, which checks the request, pushes it, waits and fetches the result:

```sh
/home/claude/campaign-tools/hosted-run cortexm2lean COMMIT scratch/run.sh round_up8
/home/claude/campaign-tools/hosted-run rv2lean COMMIT scratch/trace.sh --no-build --minutes 30 --name my-trace-1 -- --verbose
/home/claude/campaign-tools/hosted-run --resume NAME
```

It waits 9 minutes (`--wait W` for another time) and then says how to go on. Exit status: 0 the script ended with 0; 4 the script ended with another status or was stopped; 1 the run or the setup failed; 2 wrong use; 3 still running.

## What the script gets

`bash SCRIPT ARGS` runs in the root of the tool's checkout, with the environment of the row jobs:

- the pinned Lean of `lean-toolchain` (`lake`, `lean`), LLVM 18 (`CLANG`, `LLD`), Rust 1.100.1 with the tool's targets, and Python with capstone, pyelftools and unicorn on `PATH`;
- `CC2LEAN_COHORT` and `CC2LEAN_SRC`: the frozen kit `dev-v1/` and the pinned sources. `CC2LEAN_COUNTEREXAMPLES`: `inputs/dev-conflict-inputs.json`, the given inputs of D12 to D15;
- with `build`: the compiled prover in the checkout, and `ADHOC_IMAGES`, the folder of the 50 images, each checked against the tool's committed hash. For CortexM2Lean and ARM2Lean, `CORTEXM_WORK` or `ARM2LEAN_WORK` point at it too, and `CORTEXM_EVIDENCE` or `ARM2LEAN_EVIDENCE` at a scratch folder. If a row run or an earlier script run has built this commit, the build comes from the cache;
- `ADHOC_OUT`: a folder for small text files that should come back.

## What comes back

On the branch [`cc2lean-dev-results`](../../tree/cc2lean-dev-results), under `adhoc/NAME/`:

- `output.txt`: the end of the script's standard output and error. The last 5,000 lines go through the cleaning of [`ci/safe.py`](ci/safe.py), which the row messages go through, and the last 400 lines that remain are kept, 100 kB at most. A line with the signs of a Lean term (symbols such as `=`, `{`, `→`, indentation, qualified names) or with a word that isn't in the tool's sources is left out and counted. Blank lines are dropped, and lines are cut at 300 characters. So print plain result lines, with words that your script itself holds (a word counts if a `.lean`, `.py` or `.sh` file of the tool at that commit has it, outside `tests/`, `examples/` and `build/`; a word that stands right before a `'` is not seen, so write messages in double quotes).
- `status.json`: `exit_code`, `timed_out`, `seconds`, `peak_mb` (the processes' own memory, sampled twice a second), `cgroup_peak_mb` (with file cache), `memory_limit_mb`, `oom_kills`, `cores`, `cpu`, `lines_total`, `lines_left_out`, `tool_commit`, `run_url`. `stage` is `script` if the script ran, and `toolchains` or `build` if the setup failed: the end of that step's output is then in `failed-STEP.txt`.
- `files/`: what the script wrote into `$ADHOC_OUT`. At most 20 files, 1 MB together, text only, plain names, no folders. These files are **not** cleaned. What you write there is published as it is, so the rules above are yours to keep. A log or a goal of your own example can go there. For a cohort function (any D id) write only what the tools' evidence files hold: ids, labels, numbers, hashes and general causes. No goals, no contract or shim text, no sample bytes and no inputs.

The script's whole output stays on the runner. It isn't in the job's log and not in an artifact.

A script that keeps its own log, and a build whose errors you want to read (`"build": false`, because the build step of the row jobs returns only the end of a failed build):

```sh
# scratch/run.sh in your agent branch            # scratch/build.sh
python3 examples/functions/run.py "$1" > "$ADHOC_OUT/log.txt" 2>&1     lake build > "$ADHOC_OUT/build.txt" 2>&1
code=$?                                                                code=$?
echo "driver exit status $code"                                        echo "build exit status $code"
exit $code                                                             exit $code
```

## Limits

- Two cores (`taskset`), 6 GB (a memory group: the kernel stops a process of the script that goes beyond, and `oom_kills` counts it) and the minutes of the request. One script for each runner. `status.json` says so if a runner gave no memory group (`memory_limit_mb` 0).
- A run without a cached build takes about as long as the build job of a row run before the script starts. With `"build": false` the script starts after about one minute.
- **Hosted times come from another CPU than the local scorecard runs.**
- The second run of a request name does not replace the first: it goes to `adhoc/NAME/run-RUN-ATTEMPT/`.
