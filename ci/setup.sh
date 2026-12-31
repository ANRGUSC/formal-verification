#!/bin/bash
# setup.sh TOOL TOOL_DIR : the pinned toolchains of one tool on a hosted ubuntu-24.04 runner, and the kit at the path of the scored builds.
set -euo pipefail
tool=$1 dir=$2 kit=$PWD/dev-v1 py=(capstone==5.0.9 pyelftools==0.33 unicorn==2.1.4)
declare -A target=([rv2lean]=riscv32imc-unknown-none-elf [cortexm2lean]="thumbv6m-none-eabi thumbv7m-none-eabi" [wasm2lean]=wasm32-unknown-unknown [arm2lean]=aarch64-unknown-none-softfloat)
(cd "$kit" && sha256sum -c --quiet SHA256SUMS) && echo "the kit is unchanged"
sudo mkdir -p /home/claude/cohort /home/claude/run && sudo chown -R "$(id -u)" /home/claude
cp -r "$kit" /home/claude/cohort/dev-v1          # some Rust images hold the path of their source
sudo apt-get update -q
sudo apt-get install -y -q elan clang-18 lld-18 llvm-18 > /dev/null
[ -f "$dir/lean-toolchain" ] || dir=$dir/lean
for k in 1 2 3; do elan toolchain install "$(cat "$dir/lean-toolchain")" && break; sleep 10; done
bin=$(cd "$dir" && dirname "$(elan which lean)")
rustup toolchain install 1.100.1 --profile minimal
rustup default 1.100.1
# shellcheck disable=SC2086
rustup target add --toolchain 1.100.1 ${target[$tool]}
python3 -m venv /home/claude/run/venv
/home/claude/run/venv/bin/pip install -q "${py[@]}"
# the last line is searched first. Lean brings a clang of its own without headers, so LLVM 18 comes before it
{ echo "$bin"; echo /home/claude/run/venv/bin; echo /usr/lib/llvm-18/bin; } >> "$GITHUB_PATH"
{ echo "CLANG=/usr/bin/clang-18"; echo "LLD=/usr/bin/ld.lld-18"; echo "CC2LEAN_COHORT=/home/claude/cohort/dev-v1"; echo "CC2LEAN_SRC=/home/claude/cohort/src"; echo PYTHONDONTWRITEBYTECODE=1; } >> "$GITHUB_ENV"
clang-18 --version | head -1; ld.lld-18 --version; rustc -V; "$bin/lean" --version; node --version; lscpu | grep -E "Model name|^CPU\(s\)|Thread|Core"; free -m | sed -n 2p
