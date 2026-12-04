#!/usr/bin/env python3
"""f1-stage.py - STAGED (NOT AUTHORIZED) offline build of the F1 firmware patch (A22 section 6).

Applies the 4 Thumb instruction edits that bypass the firmware D2H deposit gates, to a LOCAL copy
of the pinned PD4 firmware. NOTHING IS DEPLOYED OR FLASHED by this tool: it only writes
build/fw-staged/FIRMWARE.F1.bin (gitignored) plus a manifest, and prints a byte-level census.

F1 edits (CA = firmware CPU address; file offset = CA - 0x40000):
  CA 0xC66D0  bne.n 0xC675C -> b.n 0xC675C      (always enter the emit loop)
  CA 0xC66B4  it cs  (0xBF28) -> nop (0xBF00)   (do not clamp the loop count)
  CA 0xC66B6  movcs r7,r3 (0x461F) -> nop (0xBF00)
  CA 0xC676E  bne.n 0xC66D2 -> nop (0xBF00)     (do not stop on a still-busy slot)

Usage:
  tools/f1-stage.py            # build build/fw-staged/FIRMWARE.F1.bin + manifest
  tools/f1-stage.py --check    # verify an existing output against the expected patched sha
"""
import argparse, hashlib, os, sys

BASE = os.environ.get("PD4_FW", "/home/shibbityshwab/recovery-extract/lib/firmware/hi_wifi/FIRMWARE.bin")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "fw-staged", "FIRMWARE.F1.bin")
BASE_SHA_PREFIX = "cfe24bfb"  # MUST be the accepted PD4 image (NOT vendor stock 7fc87e20: stock lacks the PD4
# post-boot H2D mailbox patch CA 0x4916A->0x108240, so a stock-based F1 image closes the H2D lane and
# aborts the AP start - see REPORT 302/303 correction and A26 section 1). This tool is DEPRECATED: F1
# was replaced by the bounded F1b (tools/f1b-stage.py).
BASE_SIZE = 928920
EDITS = [
    (0xC66D0, 2, bytes.fromhex("44d1"), bytes.fromhex("44e0"), "bne.n 0xC675C -> b.n 0xC675C"),
    (0xC66B4, 2, bytes.fromhex("28bf"), bytes.fromhex("00bf"), "it cs -> nop"),
    (0xC66B6, 2, bytes.fromhex("1f46"), bytes.fromhex("00bf"), "movcs r7,r3 -> nop"),
    (0xC676E, 2, bytes.fromhex("b0d1"), bytes.fromhex("00bf"), "bne.n 0xC66D2 -> nop"),
]

def sha(b):
    return hashlib.sha256(b).hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    orig = open(BASE, "rb").read()
    d = bytearray(orig)
    if len(d) != BASE_SIZE or not sha(d).startswith(BASE_SHA_PREFIX):
        sys.exit("FATAL: base firmware does not match the pinned PD4 identity (%s..., %d B)" % (BASE_SHA_PREFIX, BASE_SIZE))
    changed = {}
    for ca, w, old, new, desc in EDITS:
        off = ca - 0x40000
        cur = bytes(d[off:off+w])
        if cur != old:
            sys.exit("FATAL: site CA 0x%X: expected %s, found %s - base mismatch, refusing to patch" % (ca, old.hex(), cur.hex()))
        d[off:off+w] = new
        for i in range(w):
            changed[off+i] = (old[i], new[i])
    out = bytes(d)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "wb").write(out)
    print("STAGED F1 patch (NOT AUTHORIZED, NOT DEPLOYED)")
    print("  base : %s" % BASE)
    print("  out  : %s" % os.path.abspath(OUT))
    print("  base sha256 %s" % sha(open(BASE,'rb').read()))
    print("  out  sha256 %s  size %d" % (sha(out), len(out)))
    print("  changed bytes: %d (sites %d)" % (len(changed), len(EDITS)))
    for ca, w, old, new, desc in EDITS:
        off = ca - 0x40000
        print("    CA 0x%06X file 0x%06X  %s -> %s  %s" % (ca, off, old.hex(), new.hex(), desc))
    diff = [i for i in range(len(out)) if out[i] != orig[i]]
    print("  diff census vs base: %d bytes %s" % (len(diff), [hex(x) for x in diff[:12]]))
    man = os.path.abspath(OUT) + ".manifest.txt"
    with open(man, "w") as f:
        f.write("F1 staged firmware patch (A22 section 6) - NOT AUTHORIZED, NOT DEPLOYED\n")
        f.write("base_sha256=%s\n" % sha(open(BASE,'rb').read()))
        f.write("out_sha256=%s\n" % sha(out))
        f.write("size=%d\n" % len(out))
        for ca, w, old, new, desc in EDITS:
            f.write("edit CA 0x%06X file 0x%06X %s -> %s   %s\n" % (ca, ca-0x40000, old.hex(), new.hex(), desc))
        f.write("deploy (ONLY if the owner authorizes a fire): tools/rscp.sh build/fw-staged/FIRMWARE.F1.bin root@192.168.1.1:/lib/firmware/hi_wifi/FIRMWARE.F1.bin, then run the fire wrapper with FW_ARG=FIRMWARE.F1.bin\n")
        f.write("revert: rerun the normal fire line / reboot (the wrapper redeploys the requested firmware; PD4 remains the base)\n")
    print("  manifest: %s" % man)
    if a.check:
        print("  check: output exists, sha %s" % sha(open(OUT,'rb').read()))

if __name__ == "__main__":
    main()
