#!/usr/bin/env python3
"""n1-read.py - host-side, READ-ONLY post-fire analyzer for the N1 (A22 wall) test.

Reads the new ete_dump extra rows (ETE status/ctrl/ack + DR send words), the new rd_dep
attribute (per-DR-record deposit fields), poststate and rx_attrib via tools/rsh.sh, then prints
the A22 decision matrix and a PASS/FAIL/INVALID verdict line. No writes, no device state change.

Usage: ROUTER_HOST=root@192.168.1.1 python3 tools/n1-read.py [--wave DIR]
"""
import argparse, os, subprocess, sys

R = os.environ.get("ROUTER_HOST", "root@192.168.1.1")
RSH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rsh.sh")
P = "/sys/bus/pci/devices/0000:00:00.0"

def sh(cmd):
    env = dict(os.environ); env["ROUTER_HOST"] = R
    try:
        out = subprocess.run([RSH, cmd], capture_output=True, text=True, timeout=60, env=env)
        return out.stdout
    except Exception:
        return ""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wave", default="")
    a = ap.parse_args()
    ete = sh("cat %s/ete_dump 2>/dev/null" % P)
    rdd = sh("cat %s/rd_dep 2>/dev/null" % P)
    post = sh("cat %s/poststate 2>/dev/null" % P)
    att = sh("cat %s/rx_attrib 2>/dev/null" % P)
    dmesg_mgmt = sh("dmesg | grep -ac 'mgmt RX delivered' 2>/dev/null; dmesg | grep -ac 'mgmt TX posted' 2>/dev/null")

    print("=== ETE extra rows ===")
    for line in ete.splitlines():
        if "status/control/ack" in line or "DR send words" in line or "send word" in line:
            print(" ", line.strip())
    print("=== rd_dep ===")
    rows = [l for l in rdd.splitlines() if l.startswith("dr") or "expected" in l or "dep:" in l]
    print("  " + ("\n  ".join(rows) if rows else "(attribute missing - old module or not deployed)"))
    print("=== poststate ===")
    for line in post.splitlines():
        if any(k in line for k in ("queue0", "g1items", "d2h:", "band0: cc", "lastauth")):
            print(" ", line.strip())
    print("=== rx_attrib lastauth ===")
    for line in att.splitlines():
        if "lastauth" in line and "band0" in line:
            print(" ", line.strip())
    print("=== dmesg mgmt counts ===")
    print(" ", dmesg_mgmt.strip().replace("\n", " / "))

    # ---- A22 matrix ----
    progress = []; status = []; trigger = []; pending = []; word1 = []
    for l in rdd.splitlines():
        if "dep:" in l:
            import re
            m = re.search(r"prog\(\+0x10\)=0x([0-9a-fA-F]+)", l)
            if m: progress.append(int(m.group(1), 16))
            m = re.search(r"trigger\(\+0x344\)=(\d+)", l)
            if m: trigger.append(int(m.group(1)))
            m = re.search(r"pend\(\+0x68\)=(\d+)", l)
            if m: pending.append(int(m.group(1)))
        if "node word1=" in l:
            import re
            m = re.search(r"word1=0x([0-9a-fA-F]+)", l)
            if m: word1.append(int(m.group(1), 16))
    st = 0; send0 = None
    for l in ete.splitlines():
        if "+874=" in l:
            import re
            m = re.search(r"\+874=0x([0-9a-fA-F]+)", l)
            if m: st = int(m.group(1), 16)
        if "DR send words" in l:
            import re
            m = re.search(r"dr0=0x([0-9a-fA-F]+)", l)
            if m: send0 = int(m.group(1), 16)
    bits = (st >> 24) & 0x1F if isinstance(st, int) else None
    print("=== A22 matrix ===")
    print("  status 0x4003a874 bits24-28 = 0x%02x" % (bits if bits is not None else 0))
    print("  progress=%s trigger=%s pending=%s word1(low13)=%s send_dr0=%s" % (
        progress, trigger, pending,
        [hex(w & 0x1FFF) for w in word1],
        hex(send0) if send0 is not None else "n/a"))
    verdict = "UNKNOWN"
    if progress and all(p == 0 for p in progress) and bits == 0 and (not trigger or all(t == 0 for t in trigger)) and pending and any(p > 0 for p in pending):
        verdict = "WINDOW WALL (A22 mechanism confirmed)"
    elif bits:
        verdict = "FIRMWARE EVENT-DELIVERY GAP (status bits set)"
    elif trigger and any(t > 0 for t in trigger) and progress and all(p == 0 for p in progress):
        verdict = "ENGINE-COPY ATTEMPTED (trigger ran, progress 0)"
    elif pending and all(p == 0 for p in pending):
        verdict = "PENDING==0 (check in-window delta: transport-splice drop candidate)"
    print("  matrix verdict:", verdict)
    delivered = 0
    try:
        delivered = int(dmesg_mgmt.strip().split("\n")[0])
    except Exception:
        pass
    print("=== N1 FIRE VERDICT ===")
    if delivered > 0:
        print("  PASS: host mgmt RX delivered=%d - the N1 fix/fire delivered the auth (unexpected vs A22)" % delivered)
    elif verdict.startswith("WINDOW WALL"):
        print("  FAIL (predicted): window wall confirmed, host delivery 0 - A22 mechanism; only F1 firmware patch remains")
    else:
        print("  INCONCLUSIVE: matrix=%s, host mgmt delivered=%d" % (verdict, delivered))

if __name__ == "__main__":
    main()
