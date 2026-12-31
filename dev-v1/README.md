# CC2Lean development contracts

Each folder under contracts/dev/D01 through contracts/dev/D50 contains Contract.lean, contract.json, a C or Rust shim, a sample generator and any supporting headers. The corresponding samples/DNN.bin contains 200 frozen inputs. dev.json identifies source functions and revisions.

Run sha256sum -c SHA256SUMS here to check this distribution. ORIGINAL-SHA256SUMS is the historical checksum list. All contract and sample files are unchanged. The release uses a development-only guide and checker and omits the broader protocol and Python bytecode.

For optional native checks, install Clang, Lean 4.37.1 and the required target toolchains. Set LEAN_BIN to the Lean bin directory. Run python3 fetch_sources.py to fetch public sources, then python3 kit/check.py contracts/dev/D01. See kit/GUIDE.md for details. The two libmodbus headers retain their upstream notices. See LGPL-2.1.txt.
