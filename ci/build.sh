#!/bin/bash
# build.sh TOOL TOOL_DIR : the Lean targets that the tool's own row driver builds, the pinned sources, and the images. Does nothing new after a cache hit.
set -euo pipefail
here=$PWD
[ -d /home/claude/cohort/src ] || python3 -I dev-v1/fetch_sources.py /home/claude/cohort/src
case $1 in
  rv2lean)      cd "$2" && lake build RV2Lean.ContractLeaf RV2Lean.ContractWitness RV2Lean.ContractRefute RV2Lean.Reached RV2Lean.Rules CC2Lean contract-replay contract-step contract-judge ;;
  cortexm2lean) cd "$2" && lake build CortexM.Prove CC2Lean checkproof ;;
  arm2lean)     cd "$2" && lake build Arm64.Prove CC2Lean checkproof ;;
  wasm2lean)    cd "$2/lean" && lake build Wasm2Lean Wasm2Lean.Contract.Auto Wasm2Lean.Contract.Check Wasm2Lean.Contract.Refute ;;
esac 2>&1 | tail -5
cd "$here"
python3 ci/images.py "$1" "$2" "$here/images"
