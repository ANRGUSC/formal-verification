# Matched contracts on four profiles

Run from the repository root at this revision using Python 3.11 or later. The first command is offline. It verifies SHA256SUMS, joins 50 development IDs, prints the numerical tables, and regenerates matrix.csv and diagnoses.csv. The second fetches a public CortexM2Lean revision and runs two example proofs, the global initialization controls and the separate judge's refusal tests.

```sh
python3 cc2lean/study/study.py --out /tmp/cc2lean-tables
python3 cc2lean/study/check_example.py --prove
```

For proof replay use Linux with Git, elan, Lean/Lake 4.37.1 and Python packages capstone==5.0.9 and pyelftools==0.33. An optional final argument supplies a local Git repository containing the pin. Without --prove only the independent ELF, image, contract digest and theorem text checks run. An additional Wasm control is available with `sh cc2lean/study/replay.sh` (Git, Linux, elan, Lean/Lake 4.37.1). Both use public fixtures outside the scored cohort. These commands do not replay an unavailable benchmark archive. The analysis and static byte checks ran in the study environment. The Lean commands require an equipped host and were not executed there.

Run `python3 -m unittest discover -s cc2lean/study` for offline tests. The tables in tables.txt preserve tool order. In matrix.csv M6 and M7 denote the two Cortex-M profiles, RV means RV32IMC, and W means Wasm core 1.0. Joint is 1 exactly for four unconditional labels. The three lexical flags count for/while/loop, arrow or opening square bracket, and identifier followed by optional ! and opening parenthesis after removing selected keywords, comments and literals in the body. These proxies miss indirect calls and macro expansions and count some local arrays. Regenerate features.csv with `python3 cc2lean/study/sources.py DIR` for DIR/project/file at the pins in cohort/dev.json. An object mapping development IDs to the inclusive source excerpts also works. The feature extractor checks each source digest. No third-party source text is redistributed here.

## Provenance

Hub inputs come from ANRGUSC/formal-verification at 7fe47ebdfdd301a55faefc41e50806f1c255dcd9. This includes results/*-dev.json, the development manifest, the two historical runner manifests, the protocol, scorecard, published totals and run plan. No individual held-out data are inputs.

Additional byte-for-byte copies in this directory, relative to the ANRGUSC organization, are as follows.

| Local | Repository and revision | Source |
|---|---|---|
| proofs-dev.json, cohort-dev.json | cortexm2lean 1eed4e668e421843065d77713a660f65aa2d8741 | evidence/ with the same names |
| arm-manifest.json | cortexm2lean 1eed4e668e421843065d77713a660f65aa2d8741 | bench/manifest.json |
| rv-dev.json | rv2lean e8e9d940d1e1dd5c8b863dad40a9537c031c586f | benchmarks/contracts/rv2lean-rv32imc-dev.json |
| wasm-dev.json | wasm2lean cd6b4510d1ea3a59ec2ab8a7826ffed5949e2c5f | bench/contracts/wasm-dev.json |
| wasm-baseline.json | formal-verification 4e4b5c65279b5c7ed5480b10691d08ef92aef09f | cc2lean/results/wasm2lean-wasm-dev.json |

Earlier Wasm revision 66fc594eb2ce67761d768ffbf2a7af372fe88558 used the fixed summary adapter. The agreement field was carried from 7b068c662b6980887df6577bb141c8686803fba8 for the development result with proof run 69f617baf270960caa9d7dabf2e6032a2b556238. The held-out run used cd6b4510d1ea3a59ec2ab8a7826ffed5949e2c5f. RV's run revision was d4218554fa150cd6d740fee6b43aa74bf2c6045b. The two Cortex-M profiles record component revisions 39acbcdf5a56e5bb40ccb438a58ec89422e9bb6e for the prover and 98099b1723a5b02fe885ae6012c26a249cddfd5c for the runner. A64 import and agreement only use e3fd631c0663705336f1d26e6a128611a899e85e.

## Boundaries

* The four manifests agree on all 50 source, shim, contract and sample digests. These are declarations. The two hub runner manifests describe an earlier adapter. None of its RV ELF hashes matches the final run, which uses a different link procedure. Use rv-dev.json for the actual scored RV ELF hashes. Wasm proof rows lack module hashes. The Cortex-M proof rows bind the contract and ELF digests to the build manifest and the ELF to the comparison rows. This distinction is essential to interpreting the match.
* diagnoses.csv retains the public cause and raw tool label. Its categories describe recorded outcomes. Search can have multiple stages and retry tactics internally, so these are not uniformly the first failed proof obligations. The hub overrides some inconclusive results to contradicted using the cohort reference. The counterexamples themselves are unavailable.
* Time values are seconds. RV stages sum to the recorded total. Arm replay and proof stages have separate reported peak MB fields and judge time where present. Wasm reports a proof-driver duration. Blank fields are unavailable or inapplicable. These measurements do not define a uniform end-to-end cap.
* The admission comparison filters existing Wasm records. Allowing an initial value or a frame exception keeps that requirement on the caller. No stronger theorem is inferred. The historical adapter comparison changes multiple implementation details together. Both analyses use development evidence only.

## Caller policies and normal return

The end of study.py prints the full two-by-two policy comparison from reuse.py, including joint IDs and the post hoc project deletion. The separate replay.sh now includes both stack-pointer classification controls at the measured Wasm development revision. A positive restored-stack fixture expects an exception for [4092,4096), while the negative fixtures leave a private global unrestored on some path. These controls are outside the study sample.

Run `python3 cc2lean/study/check_frame.py` with the Z3 shared library, or `z3 cc2lean/study/frame.smt2`. With Z3 4.13.3 the three answers were unsat, sat and sat. The first query checks the arithmetic and frame implication for an arbitrary required active byte. The other two remove one sufficient condition at a time and admit a countermodel. This is an abstract consequence of the hypotheses stated in the file. It does not invoke Lean, establish the hypotheses for a concrete module or model a particular trap. See Wasm2Lean at the proof revision, lean/Wasm2Lean/Contract/Statement.lean (Placed, Ready, Holds), Witness.lean (datChk and datB_ok), and Check.lean (restores and premises).

Run `node cc2lean/study/calls.mjs` to execute the public Wasm counter, mode and restored-stack fixtures. With Node v24.24.0 the counter returned 5, 6 and 7. The mode reader returned 3 twice and 9 after calling set_mode(9). The stack fixture left the last word at address 4092 equal to its argument after calls with 9 and 17. These are concrete executions on unscored modules. They do not validate a theorem. The byte strings are outputs of the respective module constructors in test_static_counter, test_static_mode and test_stack_pointer from bench/test_contract.py at the Wasm development proof revision. The optional Lean replay script now includes all three.

### An intermediate private memory policy

The end of study.py also calls intervals.py. Starting with the 19 four-profile full labels, accept empty Wasm exception lists. Otherwise require a named start pointer S and require every half-open interval to fit in [max(0, S − K), S). The script reports every depth K at which the count changes. At K = 128, four records join the ten with no exceptions. For D11 the window is [66432, 66560) and both exceptions fit. D08 also exempts bytes at 1032, outside that window computed for its own S of 67104. This exploratory address comparison establishes neither scratch ownership nor an actual write. It makes no change to native assumptions or argument protections.

A separate output counts sufficient conditions for preserving the same Wasm Ready predicate after normal return. For records requiring active data it assumes the successful generator's datChk and conservatively requires an empty exception list. It cannot establish first entry, the precondition or argument layout for the next call, safe intervening calls, or recovery from a trap. The original verdicts stand.
