#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
# fixfire-check.sh - the one-shot verifier for the combined-module fix fire
# (ctx_create_band=1 + vap_set_mac=1). Run on the router after the AP start and
# again after the auth burst; it prints the PASS markers in order and a verdict.
#
#   sh /root/fixfire-check.sh pre    # after AP-ENABLED, before the stimulus
#   sh /root/fixfire-check.sh post   # after the auth burst
#
# PASS (post) = g1 id13 > 0 with page golden 0x86807FEF / mask 0.
# The markers (pre) = count=1 entry0=0 in the vap_start_g0 pre line + exactly
# one vap_set_mac posted line + the AP-ENABLED + (host side) the scan BSSID.

D=/sys/bus/pci/devices/0000:00:00.0
R=/root/bar0read3
PHASE=${1:-pre}

echo "== fixfire-check ($PHASE) =="

# 1. the page / mask gate
BOOT=$(cat $D/boot 2>/dev/null)
echo "$BOOT" | grep -E "handshake page|state CA|mask" | head -3
MASK=$(echo "$BOOT" | grep -oE "mask CA 0x00040008=0x[0-9a-f]+" | cut -d= -f2)
echo "mask=$MASK"

# 2. the plan markers
PRE=$(dmesg | grep -E "vap_start_g0 pre" | tail -1)
echo "-- vap_start_g0 pre:"
echo "$PRE"
case "$PRE" in
  *"count=1 entry0=0"*) echo "MARKER count=1 entry0=0: PASS" ;;
  *"count=2 entry0=4"*) echo "MARKER count=1 entry0=0: FAIL (the C2 band fix did not take)" ;;
  *) echo "MARKER count=1 entry0=0: UNKNOWN (no pre line)" ;;
esac

SETMAC=$(dmesg | grep -c "vap_set_mac: posted g0 id1 key 0x0000")
echo "vap_set_mac posted lines: $SETMAC"
[ "$SETMAC" -ge 1 ] && echo "MARKER vap_set_mac: PASS" || echo "MARKER vap_set_mac: FAIL (the param did not apply or the skip path ran)"

dmesg | grep -E "G15c pass|G16|G17 published|AP-ENABLED" | tail -4

# 3. the stimulus result
if [ "$PHASE" = "post" ]; then
  ID13=$(dmesg | grep -icE "g1 id13")
  echo "g1 id13 count: $ID13"
  if [ "$ID13" -gt 0 ] && [ "$MASK" = "0x00000000" ] && echo "$BOOT" | grep -q "0x86807fef"; then
    echo "VERDICT: PASS - THE F1 CLOSES (host frames delivered, page golden, mask 0)"
  else
    echo "VERDICT: not yet - read the markers above (id13=$ID13 mask=$MASK)"
  fi
fi

echo "== end =="
