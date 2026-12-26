# Whole programs for measure 5, version 1

Each platform has 5 development and 5 held-out programs. A tool proves the program's contract about the final file, from entry to exit.

| Platform | Development | Final file |
|---|---|---|
| RV32IMC | PD1 to PD5 | static ELF, Linux calls read, write and exit |
| A64 | PD1 to PD5 | static ELF, the same calls |
| Wasm | PD1 to PD5 | WASI preview 1 command |
| Cortex-M | PD1 to PD3 and CD1, CD2 | image with a vector table |

- **PD1 to PD5** are echo, sha1sum, strings, false and head from sbase (MIT). The source files are unchanged, and they use a small C runtime in `runtime/`, which is part of what is proved.
- **CD1** drives a pin and **CD2** adds the SysTick interrupt, both from the bare-metal programming guide (MIT). They never exit, so their contracts speak about the ordered register writes, and about the state after n interrupts.

## Choice
Eligible sbase tools have at most 150 non-empty lines and use only arguments, standard input, standard output, standard error and exit. File operands are excluded. Tools that never end, need a user database or were already used in a repo are out, and only one checksum tool of the SHA and MD5 family could enter. A SHA-256 order with a secret random seed picked five for each side. The seed's hash is in `COMMITMENTS.md`. The Cortex-M examples of the held-out side come from a different project. All ten shared programs are C, so this measure says nothing about Rust.

One agent built the programs and contracts, and a second one reviewed them. Every shared program ran 50 inputs natively, under QEMU and under Node's WASI with equal results. The Cortex-M examples ran in Unicorn.

## Rules
- The contract follows the documentation. PD3 breaks its manual on some non-ASCII input. `deviates` marks those inputs. A proof that needs `deviates = false` is labelled **Restricted**, so the ceiling for complete guarantees is 4 of 5 on RV32, A64 and Wasm, and 4 of 5 on Cortex-M. The same ceilings hold on the held-out side.
- Host assumption: writes succeed and are complete, and a read can return fewer bytes than asked.
- `check_program.py` rebuilds nothing by itself. `build.py` makes the final files byte for byte with clang and lld 18, and `fetch_sources.sh` gets the pinned sources.
