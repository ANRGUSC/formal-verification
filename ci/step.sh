#!/bin/bash
# step.sh NAME CMD... : run a setup step. If it fails, $RESULTS/setup/NAME.txt gets the end of its output for the results branch.
name=$1; shift
out=$(mktemp); "$@" 2>&1 | tee "$out"; code=${PIPESTATUS[0]}
if [ "$code" != 0 ]; then
  mkdir -p "$RESULTS/setup"
  { echo "exit status $code"; if [ "$name" = toolchains ]; then tail -n 60 "$out"; else python3 ci/safe.py tool "$out"; fi; } > "$RESULTS/setup/$name.txt"
fi
exit "$code"
