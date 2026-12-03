#!/usr/bin/env python3
"""fireA-poll.py - HOST-SIDE, READ-ONLY Fire-A poller and firmware log-store parser.

Reads the CPU0 firmware RAM via the bench's /root/bar0read3 (one u32 at a time, batched over a
single ssh call) through tools/rsh.sh. NO writes, no posts, no device state change.

Usage:
  tools/fireA-poll.py --snapshot                 # one-shot Fire-A precondition/witness set
  tools/fireA-poll.py --parse                    # one-shot log-store dump+parse (A14 section 12.6)
  tools/fireA-poll.py --poll SECONDS INTERVAL    # poll triage/lastauth/cc during the client window

The poller prints lines like  t=12.0 triage head=... tail=... chunk=... lastauth_ts=...
Filter bytes: master 0x407C40F0 (0x01=enabled), gates 0x4082A000/1, 0x4082A03B (A14 section 12.5).
Log store: object L CA 0x117C00 (phys 0x407CFC00); chunk record at CA u32[L+0x5BC]; payload CA =
0x010030B0 + 0x25C*((u8[msg+7]<<4|u8[msg+6]>>4) - u16[0x117CFC]); payload phys = 0x401D8000+(CA-0x01000000).
Record: +0 u16 magic 0x017E, +4 u16 len, +6 u16 seq, +0xE u16 logid, +0x14 u32 arg1. Step by len.
"""
import argparse, os, subprocess, sys, time

R = os.environ.get("ROUTER_HOST", "root@192.168.1.1")
RSH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rsh.sh")
READER = os.environ.get("BAR0_READER", "/root/bar0read3")
PK = 0x401D8000          # PKTRAM host phys base
L = 0x117C00             # log store object CA
L_PHYS = L + 0x406B8000

def batch_read(addrs):
    """Read 4-byte aligned u32s; returns dict addr->int. One ssh call."""
    uniq = sorted({a & ~3 for a in addrs})
    if not uniq:
        return {}
    cmds = "; ".join('printf "%%s %%s\\n" 0x%x "$(%s 0x%x)"' % (a, READER, a) for a in uniq)
    env = dict(os.environ); env["ROUTER_HOST"] = R
    out = subprocess.run([RSH, cmds], capture_output=True, text=True, timeout=120, env=env)
    vals = {}
    for line in out.stdout.splitlines():
        p = line.split()
        if len(p) != 2:
            continue
        try:
            vals[int(p[0], 0)] = int(p[1], 0)
        except ValueError:
            pass
    return vals

def u32(vals, phys):
    return vals.get(phys & ~3, 0)

def bytes_at(word, phys):
    """Extract a byte from the aligned word read at phys."""
    return (word >> (8 * (phys & 3))) & 0xFF


def parse_payload(data, woff, limit=64):
    """Parse the 25-byte log records in a chunk payload (A14 section 12.6). Pure function."""
    recs = []
    pos = 12
    n = 0
    while pos + 0x18 <= woff and n < limit:
        magic = int.from_bytes(data[pos:pos+2], "little")
        if magic != 0x017E:
            pos += 1
            continue
        ln = int.from_bytes(data[pos+4:pos+6], "little")
        if not (0x19 <= ln <= 0x80):
            pos += 1
            continue
        recs.append({
            "logid": int.from_bytes(data[pos+0xE:pos+0x10], "little"),
            "seq": int.from_bytes(data[pos+6:pos+8], "little"),
            "arg1": int.from_bytes(data[pos+0x14:pos+0x18], "little"),
            "ts": int.from_bytes(data[pos+0x10:pos+0x14], "little"),
            "raw": bytes(data[pos:pos+ln]).hex(),
        })
        pos += ln
        n += 1
    return recs

def _selftest():
    data = bytearray(0x258)
    off = 12
    rec = bytearray(0x19)
    rec[0:2] = (0x017E).to_bytes(2, "little")
    rec[4:6] = (0x19).to_bytes(2, "little")
    rec[6:8] = (7).to_bytes(2, "little")
    data[off:off+len(rec)] = rec
    # patch fields: magic(0), len(4), seq(6), logid(0xE), ts(0x10), arg1(0x14)
    data[off+0x0:off+0x2] = (0x017E).to_bytes(2,"little")
    data[off+0xE:off+0x10] = (0x0A6A).to_bytes(2,"little")
    data[off+0x14:off+0x18] = (0x00000003).to_bytes(4,"little")
    recs = parse_payload(data, off+0x19)
    assert len(recs) == 1, recs
    assert recs[0]["logid"] == 0x0A6A and recs[0]["arg1"] == 3 and recs[0]["seq"] == 7, recs
    print("selftest: PASS (1 synthetic 0x017E record parsed: logid=0x%04x arg1=%d seq=%d)" %
          (recs[0]["logid"], recs[0]["arg1"], recs[0]["seq"]))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", action="store_true")
    ap.add_argument("--parse", action="store_true")
    ap.add_argument("--poll", nargs=2, type=float, metavar=("SECONDS", "INTERVAL"))
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()

    if a.selftest:
        _selftest()
        return

    if a.snapshot or a.parse or not a.poll:
        addrs = [0x407C40F0, 0x407C4120, 0x4082A000, 0x4082A038, 0x4082CBF0,
                 0x407D01B4, 0x407D01B8, 0x407D01BC, 0x40865A40, 0x4023EE84,
                 0x408164CC, 0x408164D0, 0x408164D2, 0x408164D8,
                 0x407D01CC, 0x407CFCFC]
        v = batch_read(addrs)
        sys.stdout.write("filter master 0x407C40F0=0x%02x (0x01=enabled)\n" % bytes_at(u32(v,0x407C40F0),0x407C40F0))
        sys.stdout.write("filter old    0x407C4120=0x%02x (historic wrong addr)\n" % bytes_at(u32(v,0x407C4120),0x407C4120))
        sys.stdout.write("gates 0x4082A000=0x%08x (b0=0x%02x b1=0x%02x) 0x4082A038=0x%08x (b3=0x4082A03B=0x%02x)\n" %
                         (u32(v,0x4082A000), bytes_at(u32(v,0x4082A000),0x4082A000), bytes_at(u32(v,0x4082A000),0x4082A001),
                          u32(v,0x4082A038), bytes_at(u32(v,0x4082A038),0x4082A03B)))
        sys.stdout.write("smac band byte 0x4082CBF1=0x%02x\n" % bytes_at(u32(v,0x4082CBF0),0x4082CBF1))
        sys.stdout.write("logstore head=0x%08x tail=0x%08x chunk=0x%08x seq=0x%04x\n" %
                         (u32(v,0x407D01B4), u32(v,0x407D01B8), u32(v,0x407D01BC), u32(v,0x407D01CC) & 0xFFFF))
        sys.stdout.write("admission bitmap=0x%08x bucket[0x109]=0x%08x\n" % (u32(v,0x40865A40), u32(v,0x4023EE84)))
        sys.stdout.write("band0 lastauth ts=0x%08x seq=0x%04x sa=%02x:%02x:%02x:%02x:%02x:%02x dur=0x%04x\n" %
                         (u32(v,0x408164CC), u32(v,0x408164D0) & 0xFFFF,
                          bytes_at(u32(v,0x408164D0),0x408164D0), bytes_at(u32(v,0x408164D0),0x408164D1),
                          bytes_at(u32(v,0x408164D0),0x408164D2), bytes_at(u32(v,0x408164D0),0x408164D3),
                          bytes_at(u32(v,0x408164D0),0x408164D4), bytes_at(u32(v,0x408164D0),0x408164D5),
                          u32(v,0x408164D8) & 0xFFFF))
        if a.parse:
            head = u32(v,0x407D01B4); tail = u32(v,0x407D01B8); chunk = u32(v,0x407D01BC)
            baseidx = u32(v,0x407CFCFC) & 0xFFFF
            # A14 12.2: list node CA = chunk CA + 0xC; link1 (next node) = u32[chunk+0xC].
            nodes = []
            node = head
            seen = set()
            while node and node != 0x001181B4 and node not in seen and len(nodes) < 64:
                seen.add(node)
                c = node - 0xC
                nodes.append(c)
                node = u32(v, c + 0xC)
            chunks = list(nodes)
            if chunk:
                chunks.append(chunk)
            if not chunks:
                sys.stdout.write("logstore: EMPTY (head/tail sentinel, chunk 0) - nothing to parse\n")
                return
            for cc in chunks[:16]:
                msg = u32(v, cc); woff = u32(v, cc + 0xA) & 0xFFFF
                sys.stdout.write("chunk CA 0x%08x msg=0x%08x woff=%d\n" % (cc, msg, woff))
                if not msg or woff < 12 or woff > 0x258:
                    continue
                try:
                    idx = ((bytes_at(u32(v,msg),msg+7) << 4) | (bytes_at(u32(v,msg),msg+6) >> 4)) - baseidx
                except Exception:
                    idx = -1
                if idx < 0 or idx > 0x400:
                    sys.stdout.write("  payload_ca implausible (baseidx=0x%x) - fallback scan not implemented here\n" % baseidx)
                    continue
                pay_ca = 0x010030B0 + 0x25C * idx
                pay = PK + (pay_ca - 0x01000000)
                # one batched read of the whole payload region
                pv = batch_read([pay + i for i in range(0, 0x258, 4)])
                data = bytearray()
                for i in range(0, 0x258, 4):
                    data += (u32(pv, pay + i)).to_bytes(4, "little")
                recs = parse_payload(data, woff)
                for r in recs:
                    sys.stdout.write("  rec logid=0x%04x seq=%u arg1=0x%08x ts=0x%08x raw=%s\\n" %
                                     (r["logid"], r["seq"], r["arg1"], r["ts"], r["raw"]))
                n = len(recs)
                if n == 0:
                    sys.stdout.write("  no 0x017E records in payload (empty chunk or wrong baseidx)\n")
            return
    if a.poll:
        secs, interval = a.poll
        t0 = time.time()
        while time.time() - t0 < secs:
            v = batch_read([0x407D01B4,0x407D01B8,0x407D01BC,0x408164CC,0x408164D0,
                            0x4082D8B0,0x4082D8B4,0x407C40F0,0x40865A40])
            t = time.time() - t0
            sys.stdout.write("t=%05.1f triage head=0x%08x tail=0x%08x chunk=0x%08x lastauth_ts=0x%08x sa=%02x:%02x:%02x:%02x:%02x:%02x cc0=%02x cc1=%02x filter=0x%02x bitmap=0x%08x\n" %
                (t, u32(v,0x407D01B4), u32(v,0x407D01B8), u32(v,0x407D01BC), u32(v,0x408164CC),
                 bytes_at(u32(v,0x408164D0),0x408164D2), bytes_at(u32(v,0x408164D0),0x408164D3),
                 bytes_at(u32(v,0x408164D0),0x408164D4), bytes_at(u32(v,0x408164D0),0x408164D5),
                 bytes_at(u32(v,0x408164D0),0x408164D6), bytes_at(u32(v,0x408164D0),0x408164D7),
                 bytes_at(u32(v,0x4082D8B0),0x4082D8B0), bytes_at(u32(v,0x4082D8B4),0x4082D8B4),
                 bytes_at(u32(v,0x407C40F0),0x407C40F0), u32(v,0x40865A40)))
            time.sleep(interval)

if __name__ == "__main__":
    main()
