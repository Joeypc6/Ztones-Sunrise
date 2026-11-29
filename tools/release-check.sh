#!/bin/bash
# Release check + build of Ztones on Sunrise Dev ba1f24e, through the build queue:
#   bash Z:/AE2Converter-build/buildq/run.sh ztones bash "Z:/AE2 Converter/publish/Ztones-Sunrise/tools/release-check.sh"
# Needs the art in assets/ (local, git-ignored) for the build; check --release reads the committed tree.
[ -n "$SLOT" ] || { echo "run me through buildq/run.sh"; exit 3; }
source /z/AE2Converter-build/sunrise-env.sh >/dev/null 2>&1
unset RUSTC_WRAPPER
export SUNRISE_MOD_CACHE='Z:/AE2Converter-build/sunrise-mod-cache' CARGO_TARGET_DIR='Z:\AE2Converter-build\mods-ba1f24e-target' LOCALAPPDATA='Z:\AE2Converter-build\localappdata'
cd "/z/AE2 Converter/publish/Ztones-Sunrise" || exit 1
T=/z/AE2Converter-build/tools-f8a/mod-tool/cargo-sunrise-mod.exe
"$T" sunrise-mod pin ba1f24e4ad41246b558230aa665539dc768b1287 2>&1 | tail -5; echo "pin exit ${PIPESTATUS[0]}"
V=$(sed -n 's/^version = "\(.*\)"/\1/p' sunrise-mod.toml)
"$T" sunrise-mod check --release "v$V" 2>&1 | tail -30; echo "release check exit ${PIPESTATUS[0]}"
"$T" sunrise-mod build 2>&1 | tail -8; echo "build exit ${PIPESTATUS[0]}"
git status --short | head -10
