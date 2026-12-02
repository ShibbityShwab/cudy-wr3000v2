#!/usr/bin/env bash
# build-ramwrite4.sh - build the musl-static single-u32 /dev/mem writer used by the AUTHGATE
# bench instrument (the glibc-static bar0write4 binary SIGILLs on the bench kernel; the musl
# build runs).  Host-only; no device contact.
# usage: tools/build-ramwrite4.sh [output]
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
STAGING_DIR=${STAGING_DIR:-/home/shibbityshwab/openwrt-lab-upstream-target/staging_dir}
CC=${CC:-$STAGING_DIR/toolchain-arm_cortex-a9_gcc-14.4.0_musl_eabi/bin/arm-openwrt-linux-muslgnueabi-gcc}
OUT=${1:-$ROOT/build/bw4m}
[ -x "$CC" ] || { echo "FAIL: cross gcc missing: $CC" >&2; exit 1; }
STAGING_DIR=$STAGING_DIR "$CC" -static -O2 -o "$OUT" "$ROOT/tools/ramwrite4.c"
echo "built $OUT ($(stat -c %s "$OUT") B)"
