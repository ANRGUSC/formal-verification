#!/bin/sh
# Public Wasm2Lean regression fixtures at the development run commit.
# Requires Linux or WSL, Git, Python >= 3.9, and elan with Lake and Lean 4.37.1.
# With no argument, Git downloads the pinned commit. For offline use, pass
# a local Wasm2Lean checkout containing that commit and preinstall Lean.
set -eu
pin=69f617baf270960caa9d7dabf2e6032a2b556238
for cmd in git python3 lake; do
    command -v "$cmd" >/dev/null || { echo "Missing $cmd" >&2; exit 1; }
done
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
trap 'exit 1' HUP INT TERM
if [ "$#" -eq 0 ]; then
    git init -q "$work"
    git -C "$work" fetch -q --depth=1 https://github.com/ANRGUSC/wasm2lean.git "$pin"
    git -C "$work" checkout -q --detach "$pin"
else
    git -C "$1" archive --format=tar -o "$work/source.tar" "$pin"
    tar -xf "$work/source.tar" -C "$work"
fi
(
    cd "$work"
    # Respect the repository pin when the driver invokes Lean and Lake.
    export ELAN_TOOLCHAIN="$(cat lean/lean-toolchain)"
    python3 bench/test_contract.py -v \
        ContractProver.test_true_contract \
        ContractProver.test_static_counter \
        ContractProver.test_static_mode \
        ContractProver.test_stack_pointer \
        ContractProver.test_not_a_stack_pointer \
        ContractProver.test_redefined_commands
)
