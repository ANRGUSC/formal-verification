# Checking an ARM2Lean development candidate

Use this optional, read-only check on **private development evidence only**.
It does not run ARM2Lean, import data into the hub or update the published scorecard.
Never provide a held-out bundle. Keep the candidate and logs private until separate review.

From the hub root, use a trusted clean ARM2Lean checkout with full Git history at
the independently recorded run revision. Keep generated files outside this checkout.

```sh
python3 -B cc2lean/check_arm_dev.py \
  --repo "$CLEAN_ARM_CHECKOUT" --commit "$RUN_COMMIT" \
  --evidence "$DEV_EVIDENCE" --row "$DEV_CANDIDATE"
```

The evidence directory needs the same run's `instruction-coverage.json`,
`cohort-dev.json` and `proofs-dev.json`. The candidate is the unedited output
of ARM2Lean's `bench/row.py` for the development side. That exporter reads
instruction coverage **from its checkout's evidence directory**, even if the
other evidence comes from a different directory. Confirm that its vector file
came from the recorded run. No input should be reconstructed from totals.

The check compares the frozen development manifest, path-specific Git revisions
and content hashes, 281 form counts (64 to 80 vectors each), all 50 replay and proof records, headline
totals and the exact projected row. It applies the hub validator. The ARM
exporter currently counts 200 admissions per unconditional proof and zero
otherwise. Restricted claims need separate admission evidence and are refused.
Only automatically found contradictions with the standard public wording in
the candidate are accepted. This check covers measures 1–4 and 6 only.

A nonzero exit puts the candidate on hold. Correct inconsistencies at the
source. If the available fields agree but metadata is missing, the diagnostic
lists the missing categories. ARM2Lean at `8a95f11427fcb82809409e9ffaedae5e39c0c84b`
does not emit all these bindings. A complete check requires updated producers
that record the following information during measurement.

- Both reports identify the common and calls helper hashes.
- Replay records the Python distribution versions and each contract, signature
  and sample digest. Even a declined import must identify the ELF digest.
- Proofs record manual input configuration, per-function sample digests and
  per-function core and parallel limits.

Do not fill missing fields by hand. Exit zero means the supplied fields agree.
It cannot authenticate the run, prove freshness, verify the original signatures
against a private freeze, enforce resource usage or independently check theorems.
Review those separately, including the full revision, environment, evidence link
and confidentiality of every candidate field, before any publication decision.

Run the offline synthetic tests with
`python3 -B -m unittest discover -s cc2lean -p test_check_arm_dev.py`.
