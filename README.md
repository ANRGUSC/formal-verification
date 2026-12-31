# CC2Lean development contracts (dev-v1)

This branch holds the development half of the CC2Lean shared cohort, version 1: 50 functions (D01 to D50) with their frozen contracts, shims and sample generators, in `dev-v1/`. It is here so that proof runs for the four tools (ARM2Lean, CortexM2Lean, RV2Lean, Wasm2Lean) can use GitHub's hosted runners.

- The files in `dev-v1/` are unchanged from the frozen kit. `dev-v1/ORIGINAL-SHA256SUMS` lists the frozen hashes; its own SHA-256 is the commitment `fa6d194d46856d8da51bd5f71e30954042d11daa1ef6371527a2f725262d53ea`. As `dev-v1/README.md` explains, the guide, the checker and the protocol were revised after the freeze; `dev-v1/SHA256SUMS` lists the files as distributed.
- Only development data is here. The held-out half of the cohort is not in this repository.
- Third-party source text and licenses: see `THIRD-PARTY-NOTICES.md`.
- This branch is separate from the website on `main` and shares no history with it.
