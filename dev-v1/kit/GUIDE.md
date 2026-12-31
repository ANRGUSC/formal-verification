# Writing a contract for the shared cohort

You write what a function is supposed to do, from its source and documentation only. The proof tools for RISC-V, ARM64, Cortex-M and Wasm will later try to prove your contract about compiled code. Never look at those tools' output, and don't make a contract easier to suit a prover.

For function `D01` make the directory `contracts/dev/D01` with five files. `kit/example/E00` is a complete example. Read `kit/lean/CC2Lean.lean` and `kit/check.py` first.

1. **`shim.c` or `shim.rs`**: one exported function `cc2lean_D01`, taking scalars (`u8`..`u64`, `i8`..`i64`) and pointers to byte regions in the order of `params`, and returning a scalar or void.
   - C: `#include` the original `.c` file unchanged (for a header, include that), so static functions are reachable. Put include paths in `include`, macros in `defines`. A path is relative to the project, or starts with `@/` for a directory of this contract (for stand-in headers such as `stdio.h`).
   - Rust: `#![no_std]`, a panic handler that loops, and the original function text copied word for word, with the same-crate items it needs, also word for word. `check.py` compares it.
   - Use fixed-width shim types: `u32` for `size_t`, `int` and `usize` values, so the interface is the same on 32-bit and 64-bit targets.
   - Structures: the shim builds them from scalars and little-endian byte regions, calls the function, and writes the fields that matter back to an `inout` region. Give the byte layout in `result`. Never pass a raw struct.
   - Call `cc2lean_reset()` first if anything allocates. Memory comes from the arena in `kit/support/support.c`.
   - Anything the function needs from an operating system (close, socket, time, getenv) gets a small stub in the shim that records its calls, declared in `model`. Missing plain C library functions go in the shim too, as plain loops marked `static` where possible.
   - Keep the shim as small as you can. It becomes part of what must be proved.
2. **`contract.json`**: `id`, `params` (`name`, `kind`, and for regions `mode` `in` or `inout`), `returns` (kind or `void`), `include`, `defines`, `intended` (one or two sentences), `excluded` (every kind of input left out, each with its reason), `result` (what is returned and written, in plain words), `model` (assumptions about stubs), `notes`. Optional: `min_rejected`, `distinct_inputs`, `targets_missing`, `overflow_traps`, each explained in `notes`.
3. **`Contract.lean`**: `pre` and `post` as Boolean functions, `contract`, and `witness` by `decide` (or `rfl`), in namespace `D01`. Lean core only. No sorry, axiom, partial or native_decide.
4. **`samples.py`**: `samples(rng)` yields exactly 200 intended inputs: edge cases first, then a realistic mix that reaches every branch you can. Use only `rng` for randomness.

## What makes a good contract
- **Complete.** `post` fixes the return value and every writable byte that the function's documentation or source determines, including bytes that must stay unchanged. Say so in `notes` if something is left open on purpose.
- **What, not how.** State the result directly (a count, a sum, a splice, a table lookup). Copy the code's own steps only when the function is defined by them, as with a CRC or a hash round.
- **Wide.** Allow every input for which the function is meant to work. Exclude only undefined behaviour, broken caller duties and sizes above a bound. Choose a bound that shows the general case, usually 16 to 64 bytes, and give the reason.
- **Honest.** If the original code is wrong on some intended input, keep the contract as documented, note the case in `notes`, and keep such inputs out of `samples.py` with the reason. Don't bend the contract to a bug.

Run `python3 kit/check.py contracts/dev/D01` until it prints OK. It runs the shim natively with sanitizers, has Lean decide `pre` and `post` on all 200 runs, checks that `post` rejects changed outcomes, and compiles for all five targets. If a function truly can't be compiled on a target, that is a result: list it in `targets_missing`.

## Details for the proof tools
- For a `void` function, `ret` is 0. `check.py` never changes it.
- `check.py` can run from any directory. `CC2LEAN_SRC` names the folder with the project sources and `LEAN_BIN` the Lean 4.37.1 tools.
- `build/result.json` lists the symbols a target object still needs. They come from `kit/support/support.c` or, for wide division, soft floating point and bit counts, from the compiler's own runtime library. A tool may link that library, and then its code is part of what is proved.
- Rust shims are checked for the target function's text. The same-crate items around it are copied by hand and reviewed, not compared by the script. The native Rust run has debug assertions but no sanitizer.
