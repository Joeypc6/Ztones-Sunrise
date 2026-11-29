#!/bin/bash
# The mod's unit tests (`cargo test --lib`) against the pinned SDK's API source, for the build queue:
#   bash Z:/AE2Converter-build/buildq/run.sh ztones bash "Z:/AE2 Converter/ztones-fork/tools/unit-test.sh"
source /z/AE2Converter-build/sunrise-env.sh
cd "/z/AE2 Converter/ztones-fork" || exit 1
export CARGO_TARGET_DIR='Z:\AE2Converter-build\main6527-target-pack'
cargo test --lib 2>&1 | grep -E "^test |test result|^error|^\s+--> |panicked" | head -60
