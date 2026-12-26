#!/bin/sh
# The whole row, on two cores. Needs clang-18, wasm-ld-18, rustc with wasm32-unknown-unknown, Node, Lean 4.37.1 and the built tool checkout.
set -e
cd "$(dirname "$0")"; LEAN_BIN=${LEAN_BIN:-/home/claude/tools/lean-4.37.1-linux/bin}; export LEAN_BIN PATH="$LEAN_BIN:$PATH"
[ -d ../src ] || python3 -I ../../dev-v1/fetch_sources.py ../src
(cd ../../wasm2lean/lean && lake build Wasm2Lean w2lrun)
(cd lean && lake build replay Goal Contracts)
python3 build.py; python3 importer.py; python3 replay.py; python3 bind.py; python3 forms.py; python3 contradicted.py
for i in $(seq -w 1 50); do python3 contracts.py D$i; done
python3 make_result.py
