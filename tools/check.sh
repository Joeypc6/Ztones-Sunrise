#!/bin/bash
# cargo check (or test) of this port against the local SDK of Sunrise main (cffe922e60), for the build queue:
#   bash Z:/AE2Converter-build/buildq/run.sh ztones bash "Z:/AE2 Converter/ztones-fork/tools/check.sh" [check|test|clippy]
what="${1:-check}"; case "$what" in [0-9]) what=check ;; esac
cd "/z/AE2 Converter/ztones-fork" || exit 1
export CARGO_TARGET_DIR='Z:\AE2Converter-build\main6527-target-pack'
case "$what" in
  test) /z/AE2Converter-build/devtool-main.sh test 2>&1 | tail -80 ;;
  clippy) /z/AE2Converter-build/devtool-main.sh clippy 2>&1 | tail -120 ;;
  *) /z/AE2Converter-build/devtool-main.sh check 2>&1 | grep -E "^(error|warning)|-->|^\s+\||^\s*=|Finished|Compiling mod" | head -250 ;;
esac
