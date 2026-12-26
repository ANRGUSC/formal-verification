# CC2Lean shared cohort v1: how it was chosen and what is frozen

The cohort is 100 functions from 32 pinned public C and Rust projects, 50 for development (D01 to D50) and 50 held out (H01 to H50). It serves RV2Lean, ARM2Lean, CortexM2Lean and Wasm2Lean. The scorecard (`SCORECARD.md`, version 1) says what is measured. This file says how the set was made.

## Selection
1. The project pool was fixed first: 20 C and 12 Rust projects that none of the four repos had used.
2. Projects were ordered by SHA-256 of `cc2lean-shared-v1:project:<name>` and dealt in turn to the two sides, C and Rust separately. No project is on both sides.
3. Eligible functions have 3 to 40 source lines, no type parameters and no floating point in the signature.
4. Functions were ordered by SHA-256 of `cc2lean-shared-v1:function:<project>:<file>:<name>:<first line>`. The first 35 C and 15 Rust functions were taken on each side, at most 7 from a project, each source text once.

Nothing was compiled or proved before the choice, and there were no re-rolls.

### Exclusions that go beyond the scorecard's wording
| Reason | Development side | Held-out side |
|---|---|---|
| Rust-only type in the signature (slice of non-bytes, trait object, crate type) | 1160 | 711 |
| Test code or code for one kind of processor | 277 | 246 |
| Function pointer in the signature | 26 | 17 |
| Variadic | 17 | 6 |

The scorecard's own rules removed 447 and 399 more (length, type parameters, floating point). 1042 and 536 functions were eligible. **The cohort therefore speaks for functions with a plain C-like interface, and not for Rust code that passes rich types.**

### One change before the freeze
The first parse of one C project included code for one kind of processor. It was parsed again with the portable setting, which replaced 4 of the 100 functions, all on the held-out side. No contract, compile or proof result existed at that time.

## Contracts
- An agent that had seen no tool output wrote each contract from the source and its documentation. A second agent reviewed it.
- `pre` and `post` are Boolean functions in Lean 4.37.1 core, with a checked witness that `pre` can hold.
- `kit/check.py` runs the original function natively on 200 frozen sample inputs, with sanitizers for C, and has Lean decide `pre` and `post` on each run. It then changes 200 outcomes and requires `post` to reject them, and it compiles the shim for RV32IMC, A64, ARMv6-M, ARMv7-M and Wasm.
- A shim turns the function's own interface into scalars and byte regions. The function itself is unchanged. The shim is part of what a tool must prove.
- For Rust, a method can stand in a plain `impl` instead of its trait. The text of the function is compared by the script. The copied helper items are compared by the reviewer.

### Where the code contradicts its documentation
A contract follows the documentation even if the code doesn't. On the development side that is so for D12, D13, D14, D15 and D35, each on a few documented inputs. A tool can't truthfully prove those five. The right result is the label **Contradicted**, and the ceiling for unconditional proofs is **45 of 50**. On the held-out side the same holds for three contracts, so the ceiling there is **47 of 50**. Such inputs are left out of the 200 samples, so measures 3 and 6 don't show them.

## Rules for the tools
- Don't change anything under `contracts/` or `kit/`. If you find a wrong contract, report it. It is corrected only in a new version and the old result stays.
- Rules written for one named function don't belong in the automatic column.
- Library calls that a target needs come from `kit/support/support.c` or the compiler's own runtime library, and their code is part of what is proved.
- The held-out side is sealed. Nobody who works on a tool may open it, ask about it or guess at it. It opens once all four tools are frozen by commit.

## Files
The contracts, kit and samples are released to the tool repos first and appear here with the first scorecard. `COMMITMENTS.md` holds their hash.

- `dev.json`: the functions with project, commit, file, lines and the SHA-256 of the source text. `python3 fetch_sources.py` fetches the pinned sources.
- `contracts/dev/<id>/`, `kit/`: contracts and their check. `python3 kit/check.py contracts/dev/D06` runs one. Set `LEAN_BIN` to the Lean 4.37.1 `bin` folder.
- `samples/<id>.bin`: the 200 frozen inputs. For each one, every scalar in order as 8 little-endian bytes, then every region in order as a 4-byte little-endian length and its bytes.
- `SHA256SUMS`: hash of every file above.
