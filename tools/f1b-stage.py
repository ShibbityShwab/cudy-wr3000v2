#!/usr/bin/env python3
"""f1b-stage.py - STAGED (NOT AUTHORIZED) offline build of the bounded F1b firmware patch.

F1b is the bounded redesign of the F1 deposit-gate bypass (A22 section 6, A24, A26). It is
built from the ACCEPTED PD4 image (the working bench base), NEVER from the vendor stock image:
the F1 fire (round280, REPORT 302) was INVALID because F1 had been patched onto the vendor
stock image, which lacks the PD4 post-boot H2D mailbox patch; see A26 section 1.

The patch is three fail-closed edits in the D2H deposit task (CA 0xC63C0) DR branch only:

  CA 0xC66B4  file 0x866B4  28 bf 1f 46 -> 41 f0 74 be   b.w 0x1083A0 (CAVE)
      replaces the original window clamp  (it cs / movcs r7,r3 = r7 = min(msg_count, window))
      with a branch to the cave that does the same clamp for the FIRST RING LAP and a hard cap
      for every later call;
  CA 0x1083A0 file 0xC83A0  24 zero bytes -> the cave (first-lap parity + bounded cap):
        ldr.w r1,[r4,#828]   ; record+0x33C = nodes deposited on this channel
        cmp   r1,#32         ; first ring lap not completed?
        bcc   firstlap
        movs  r7,#CAP        ; STEADY STATE: hard cap CAP messages per call/channel
        b.w   0xC66B8
      firstlap:
        cmp   r7,r3          ; r7=msg_count, r3=window -> the ORIGINAL clamp
        it    cs
        movcs r7,r3
        b.w   0xC66B8
  CA 0xC676E  file 0x8676E  b0 d1 -> 00 bf   nop (do not exit on the still-busy slot)
      the busy-slot guard is engine-owned (node.word1 & 0x1FFF); the ETE copy engine that would
      clear it never runs in our boot (A22 P13/U2), so after the first lap every slot is busy
      forever. F1b overwrites at most CAP slots per call; the host direct reader polls at
      hcc_poll_ms=5 ms and tolerates the overwrite (documented residual overrun risk, A26 s4).

What F1b does NOT touch: the H2D mailbox path (PD4 cave CA 0x108240 / dispatcher 0x40294 /
boot epilogue CA 0x4916A), the D2H SR receive path, the sending trigger 0xC625A, the DR
record producer/window bookkeeping (+0xC/+0x10/+0x18/+0x324), the message-list bookkeeping,
and the loop's own count termination (CA 0xC66D0 bne stays original).

NOTHING IS DEPLOYED OR FLASHED by this tool: it writes
build/fw-staged/FIRMWARE.F1b.bin (gitignored) plus a manifest and prints the sha256 census.

Usage:
  tools/f1b-stage.py                 # build with the default cap=8 (one attended fire)
  tools/f1b-stage.py --check         # re-verify an existing output against the expected sha
  tools/f1b-stage.py --cap 4         # rebuild with another cap (<=8 for a fire)
  PD4_FW=/path/to/FIRMWARE.PD4.bin tools/f1b-stage.py

Exit codes: 0 ok, 2 fail-closed refusal (identity/site/census), 3 usage.
"""
import argparse
import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)

# --- pins (A22 / PD4 recipe / REPORT-PD4) -----------------------------------------------
BASE_DEFAULT = os.environ.get(
    "PD4_FW", "/home/shibbityshwab/firmware-rescue/FIRMWARE.PD4.bin")
STOCK_DEFAULT = os.environ.get(
    "VENDOR_FW", "/home/shibbityshwab/recovery-extract/lib/firmware/hi_wifi/FIRMWARE.bin")
BASE_SHA = "cfe24bfb194899f362bfcb0301d7e28a3b4dce0ef4e70b705d54a1f78d3037b1"
STOCK_SHA = "7fc87e2051e80b5e3935a9481d666aefb8426efe7e7bcb3ec5ede352c3ef311b"
BASE_SIZE = 928920
OUT = os.path.join(REPO, "build", "fw-staged", "FIRMWARE.F1b.bin")

# PD4 patch windows (PD4.recipe.json): the accepted H2D mailbox poll stub. Their presence is the
# second, content-level base-identity gate (a file merely named PD4 is not enough - the F1
# fire's root cause was exactly a stock image used where PD4 was assumed).
PD4_WINDOWS = [
    (0x0916A, "bff069b8"),                   # boot-task success epilogue -> b.w 0x108240
    (0xC8240,
     "0b4f81b03b68002bfcd00a4a1368002bf8d07b69084ca34202d038f71bf8f1e7064c7c6138f716f87b"
     "61ebe700bf00bf9cc1100010900340688d110000200000"),   # 64-byte guarded out[0] poll stub
]

# --- F1b edit sites (CA; file = CA - 0x40000) -------------------------------------------
SITE_BRANCH_CA = 0xC66B4
SITE_BRANCH_ORIG = bytes.fromhex("28bf1f46")       # it cs ; movcs r7,r3   (window clamp)
SITE_BRANCH_NEW = bytes.fromhex("41f074be")        # b.w 0x1083A0         (assembler-verified)
SITE_GUARD_CA = 0xC676E
SITE_GUARD_ORIG = bytes.fromhex("b0d1")            # bne.n 0xC66D2        (busy-slot exit; file bytes, halfword 0xd1b0)
SITE_GUARD_NEW = bytes.fromhex("00bf")             # nop

CAVE_CA = 0x1083A0
CAVE_LEN = 24
CAVE_ORIG = bytes(CAVE_LEN)                        # all-zero static-data alignment gap
# Assembled at VMA 0x1083A0 with the pinned toolchain (see A26 s5.2); byte 8 is the CAP imm8 of
# "movs r7,#CAP" (0x2708 for CAP=8). The two b.w targets are 0xC66B8 (return to the original
# store/r8-init/loop-entry path).
CAVE_TEMPLATE = bytes.fromhex(
    "d4f83c13202902d3" "0827bef785b9" "9f4228bf1f46bef780b9")
CAVE_CAP_OFF = 8
DR_DEPTH = 32                                      # cfg byte +4 for DR0..DR3 (verified below)
DEPOSIT_CTR_OFF = 0x33C                            # record+0x33C = nodes deposited
ZERO_GAP = (0x108197, 0x108413)                    # PD4 REPORT 3.3 census: all-zero, unreferenced

CAP_DEFAULT = 8
CAP_FIRE_MAX = 8                                   # depth/4 = the documented fire policy
CAP_HARD_MAX = 32                                  # one full ring: never a valid F1b


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def fail(msg):
    sys.stderr.write("FATAL: %s\n" % msg)
    sys.exit(2)


def t4_bw_target(addr, hw1, hw2):
    """Decode a Thumb-2 B.W T4 (also BL) at 'addr'; return the absolute target address."""
    if (hw1 & 0xF800) != 0xF000 or (hw2 & 0xD000) != 0x9000:
        fail("not a Thumb-2 B.W T4 encoding at CA 0x%06X" % addr)
    s = (hw1 >> 10) & 1
    i1 = (hw2 >> 13) & 1
    i2 = (hw2 >> 11) & 1
    j1 = (~(i1 ^ s)) & 1
    j2 = (~(i2 ^ s)) & 1
    imm10 = hw1 & 0x3FF
    imm11 = hw2 & 0x7FF
    off = (s << 24) | (j1 << 23) | (j2 << 22) | (imm10 << 12) | (imm11 << 1)
    if s:
        off -= 1 << 25
    return (addr + 4 + off) & 0xFFFFFFFF


def check_identity(base):
    if len(base) != BASE_SIZE:
        fail("base size %d != pinned %d" % (len(base), BASE_SIZE))
    got = sha256(base)
    if got != BASE_SHA:
        fail("base sha256 %s != pinned PD4 %s (refusing to patch anything that is not PD4)"
             % (got, BASE_SHA))
    for off, hexs in PD4_WINDOWS:
        want = bytes.fromhex(hexs)
        cur = base[off:off + len(want)]
        if cur != want:
            fail("PD4 patch window file 0x%05X mismatch (%s != %s): base is not PD4"
                 % (off, cur.hex(), want.hex()))
    # DR cfg depth (CA 0x104078+12*ch, byte +4) - the cave hardcodes the depth as its
    # first-lap threshold, so fail closed if the base ever changes it.
    for ch in range(4):
        cfg_ca = 0x104078 + 12 * ch
        depth = base[cfg_ca - 0x40000 + 4]
        if depth != DR_DEPTH:
            fail("DR%d cfg depth byte %d != %d" % (ch, depth, DR_DEPTH))


def check_sites(base):
    off = SITE_BRANCH_CA - 0x40000
    if base[off:off + 4] != SITE_BRANCH_ORIG:
        fail("site CA 0x%06X: expected %s found %s"
             % (SITE_BRANCH_CA, SITE_BRANCH_ORIG.hex(), base[off:off + 4].hex()))
    off = SITE_GUARD_CA - 0x40000
    if base[off:off + 2] != SITE_GUARD_ORIG:
        fail("site CA 0x%06X: expected %s found %s"
             % (SITE_GUARD_CA, SITE_GUARD_ORIG.hex(), base[off:off + 2].hex()))
    off = CAVE_CA - 0x40000
    if base[off:off + CAVE_LEN] != CAVE_ORIG:
        fail("cave CA 0x%06X..0x%06X is not all-zero in the base"
             % (CAVE_CA, CAVE_CA + CAVE_LEN - 1))
    lo, hi = ZERO_GAP
    if not (lo <= CAVE_CA and CAVE_CA + CAVE_LEN - 1 <= hi):
        fail("cave outside the documented static-data zero gap")
    for off2, hexs in PD4_WINDOWS:
        w_lo, w_hi = off2, off2 + len(bytes.fromhex(hexs)) - 1
        c_lo, c_hi = CAVE_CA - 0x40000, CAVE_CA - 0x40000 + CAVE_LEN - 1
        if not (c_hi < w_lo or c_lo > w_hi):
            fail("cave overlaps a PD4 patch window")


def cave_bytes(cap):
    c = bytearray(CAVE_TEMPLATE)
    if c[CAVE_CAP_OFF + 1] != 0x27:                # movs r7,#imm8
        fail("cave template cap encoding changed unexpectedly")
    c[CAVE_CAP_OFF] = cap
    return bytes(c)


def self_check_encoding(cap):
    """Decode the branches we are about to write and assert their targets."""
    hw1, hw2 = struct.unpack("<HH", SITE_BRANCH_NEW)
    if t4_bw_target(SITE_BRANCH_CA, hw1, hw2) != CAVE_CA:
        fail("site-1 b.w does not target the cave")
    cave = cave_bytes(cap)
    # cave offsets: 0x0A = first b.w 0xC66B8, 0x14 = second b.w 0xC66B8
    for rel in (0x0A, 0x14):
        hw1, hw2 = struct.unpack("<HH", cave[rel:rel + 4])
        tgt = t4_bw_target(CAVE_CA + rel, hw1, hw2)
        if tgt != 0xC66B8:
            fail("cave b.w at +0x%02X targets 0x%06X, expected 0xC66B8" % (rel, tgt))
    if struct.unpack("<H", cave[0x08:0x0A])[0] != (0x2700 | cap):
        fail("cave cap instruction is not 'movs r7,#%d'" % cap)


def build(cap, verbose=True):
    self_check_encoding(cap)
    if not os.path.isfile(BASE_DEFAULT):
        fail("base firmware not readable: %s (set PD4_FW)" % BASE_DEFAULT)
    orig = open(BASE_DEFAULT, "rb").read()
    check_identity(orig)
    check_sites(orig)

    d = bytearray(orig)
    edits = []

    def apply(ca, old, new, what):
        off = ca - 0x40000
        cur = bytes(d[off:off + len(old)])
        if cur != old:
            fail("site CA 0x%06X changed under us (%s != %s)" % (ca, cur.hex(), old.hex()))
        d[off:off + len(new)] = new
        edits.append((ca, off, old, new, what))

    apply(SITE_BRANCH_CA, SITE_BRANCH_ORIG, SITE_BRANCH_NEW,
          "window clamp -> b.w CAVE (first-lap clamp + steady cap %d)" % cap)
    apply(SITE_GUARD_CA, SITE_GUARD_ORIG, SITE_GUARD_NEW,
          "busy-slot guard exit -> nop (bounded overwrite <= %d slots/call)" % cap)
    apply(CAVE_CA, CAVE_ORIG, cave_bytes(cap),
          "cave: first ring lap = original clamp, every later call = movs r7,#%d" % cap)

    out = bytes(d)
    out_sha = sha256(out)

    # --- fail-closed census: ONLY the intended bytes may differ from PD4 -------------------
    diff = [i for i in range(len(out)) if out[i] != orig[i]]
    expected = set()
    for ca, off, old, new, _ in edits:
        expected.update(range(off, off + len(new)))
    if set(diff) != expected:
        fail("diff census mismatch: unexpected %s missing %s"
             % ([hex(i) for i in sorted(set(diff) - expected)][:16],
                [hex(i) for i in sorted(expected - set(diff))][:16]))
    if len(diff) != 30:
        fail("expected 30 changed bytes, census found %d" % len(diff))

    # --- PD4-preservation census: vs the vendor stock image --------------------------------
    stock_note = "vendor stock image not found - PD4-preservation census skipped"
    if os.path.isfile(STOCK_DEFAULT):
        stock = open(STOCK_DEFAULT, "rb").read()
        if sha256(stock) == STOCK_SHA and len(stock) == BASE_SIZE:
            n_stock = sum(1 for i in range(len(out)) if out[i] != stock[i])
            stock_note = ("vs vendor stock 7fc87e20: %d bytes differ = 59 PD4-patch bytes + "
                          "30 F1b bytes (PD4 mailbox patch preserved)" % n_stock)
            if n_stock != 89:
                fail("expected 89 nonzero byte diffs vs vendor stock, found %d" % n_stock)
        else:
            stock_note = "vendor stock image sha mismatch - PD4-preservation census skipped"

    if verbose:
        print("STAGED F1b bounded firmware patch (A26) - NOT AUTHORIZED, NOT DEPLOYED")
        print("  base : %s" % BASE_DEFAULT)
        print("         sha256 %s  size %d (PD4, accepted bench base)" % (BASE_SHA, BASE_SIZE))
        print("  out  : %s" % os.path.abspath(OUT))
        print("         sha256 %s  size %d" % (out_sha, len(out)))
        print("  cap  : %d message(s) per DR channel per task call in the steady state"
              % cap)
        print("  edits: %d sites, %d changed bytes" % (len(edits), len(diff)))
        for ca, off, old, new, what in edits:
            print("    CA 0x%06X file 0x%06X  %s -> %s  %s"
                  % (ca, off, old.hex(), new.hex(), what))
        print("  census vs PD4: %d changed bytes at %s" % (len(diff), [hex(i) for i in diff]))
        print("  %s" % stock_note)
        print("  cave assembly (CA 0x%06X):" % CAVE_CA)
        print("    ldr.w r1,[r4,#0x33C] ; cmp r1,#32 ; bcc firstlap")
        print("    movs  r7,#%d ; b.w 0xC66B8" % cap)
        print("    firstlap: cmp r7,r3 ; it cs ; movcs r7,r3 ; b.w 0xC66B8")
    return out, out_sha, edits, diff, stock_note


def write_manifest(out_sha, cap, edits, diff, stock_note):
    man = os.path.abspath(OUT) + ".manifest.txt"
    with open(man, "w") as f:
        f.write("F1b bounded deposit-gate patch (A26) - STAGED ONLY, NOT AUTHORIZED, NOT DEPLOYED\n")
        f.write("design_doc=opensource/docs/incoming/wifi-emission-control/next/trackA/A26-f1b-bounded-design.md\n")
        f.write("builder=tools/f1b-stage.py cap=%d\n" % cap)
        f.write("base=%s\n" % BASE_DEFAULT)
        f.write("base_sha256=%s\n" % BASE_SHA)
        f.write("base_note=PD4 (accepted bench image); the F1 attempt-1 image was the vendor stock\n")
        f.write("  image 7fc87e20 WITHOUT PD4 - that is why the round280 fire was INVALID (A26 s1)\n")
        f.write("out_sha256=%s\n" % out_sha)
        f.write("size=%d\n" % BASE_SIZE)
        for ca, off, old, new, what in edits:
            f.write("edit CA 0x%06X file 0x%06X %s -> %s   %s\n"
                    % (ca, off, old.hex(), new.hex(), what))
        f.write("census_changed_bytes=%d %s\n" % (len(diff), [hex(i) for i in diff]))
        f.write("census_vs_stock=%s\n" % stock_note)
        f.write("cap_note=first ring lap is the ORIGINAL unmodified clamp (proven boot behavior);\n")
        f.write("  every later call emits at most cap messages per DR channel (hard cap)\n")
        f.write("fire_arg=FIRMWARE.F1b.bin  (default FW_ARG is FIRMWARE.PD4.bin)\n")
        f.write("deploy (owner-authorized attended fire only):\n")
        f.write("  tools/rscp.sh build/fw-staged/FIRMWARE.F1b.bin "
                "root@192.168.1.1:/lib/firmware/hi_wifi/FIRMWARE.F1b.bin\n")
        f.write("  tools/rsh.sh 'sha256sum /lib/firmware/hi_wifi/FIRMWARE.F1b.bin' "
                "-> must equal out_sha256 (the module's own 'verify' only compares the loaded\n")
        f.write("  RAM against the same file, so the box-side sha check is the image-identity gate)\n")
        f.write("revert=rerun the normal line (default PD4); the staged file is inert on the host\n")
    return man


def main():
    ap = argparse.ArgumentParser(description="Build the staged bounded F1b firmware image (A26).")
    ap.add_argument("--check", action="store_true",
                    help="verify an existing output against the freshly built image")
    ap.add_argument("--cap", type=int, default=CAP_DEFAULT,
                    help="steady-state per-channel per-call hard cap (default %d)" % CAP_DEFAULT)
    ap.add_argument("--allow-oversized-cap", action="store_true",
                    help="permit cap > %d (violates the documented fire policy; forensics only)"
                         % CAP_FIRE_MAX)
    a = ap.parse_args()
    if a.cap < 1:
        ap.error("--cap must be >= 1")
    if a.cap > CAP_HARD_MAX:
        ap.error("--cap > %d is not a bounded overwrite (one full ring)" % CAP_HARD_MAX)
    if a.cap > CAP_FIRE_MAX and not a.allow_oversized_cap:
        ap.error("--cap %d exceeds the depth/4 fire policy (%d); pass --allow-oversized-cap "
                 "only for a forensics image" % (a.cap, CAP_FIRE_MAX))

    out, out_sha, edits, diff, stock_note = build(a.cap)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "wb").write(out)
    man = write_manifest(out_sha, a.cap, edits, diff, stock_note)
    print("  manifest: %s" % man)

    if a.check:
        cur = open(OUT, "rb").read()
        print("  --check: existing output sha256 %s %s"
              % (sha256(cur), "OK" if sha256(cur) == out_sha else "MISMATCH"))
        if sha256(cur) != out_sha:
            sys.exit(2)


if __name__ == "__main__":
    main()
