#!/bin/sh
# Reproduce rv2lean-rv32imc-dev.json. Needs clang/lld 18, rustc 1.x with riscv32imc-unknown-none-elf, qemu-riscv32,
# Lean 4.35.0 in /home/claude/tools, and pip: pyelftools 0.33, unicorn 2.1.4. The tool is cloned and never edited.
set -e
cd "$(dirname "$0")/.."; export PATH=/home/claude/tools/lean-4.35.0-linux/bin:$PATH
[ -d tool ] || { git clone -q --no-hardlinks ../rv2lean tool; git -C tool checkout -q 84b898be0731384caf8db1ebc9f0971cce67344d; }
python3 ../dev-v1/fetch_sources.py "$PWD/src"
T="taskset -c 0,1"
(cd tool && $T lake build RV2Lean); (cd adapter/lean && $T lake build replay step)
$T python3 adapter/build.py            # 50 final files, manifest.json
$T python3 adapter/importer.py state   # measure 2
$T python3 adapter/causes.py
$T python3 adapter/agree.py            # measure 3
$T python3 adapter/forms.py            # measure 1
$T python3 adapter/importer.py full    # measure 4: summaries
$T python3 adapter/contradict.py
$T python3 adapter/result.py
