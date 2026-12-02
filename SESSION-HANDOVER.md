# SESSION-HANDOVER - Cudy WR3000 v2.0 (2026-12-02 16:40 +07: THE ASSOCIATION FRONTIER IS MODE B -
# the firmware does not deliver the client's UNICAST auth to the host; the host-side parameter
# space is exhausted (six attended fires today); the next work is HOST-ONLY decode - see
# `opensource/docs/incoming/wifi-emission-control/next/DECODE-PLAN.md`. Lane REPORT §266-§268,
# ledger 1,639, EV-430..EV-432)

**What this is.** A one-page, dated snapshot for the next session. It is **not** the live page:
[`STATUS.md`](STATUS.md) wins (sections 0/4), the physical invariants are
[`BENCH-FACTS.md`](BENCH-FACTS.md), the procedure is [`RUNBOOK.md`](RUNBOOK.md), the rules that
cost fires are [`LESSONS.md`](LESSONS.md), and the newest ledger evidence wins over any older
claim. Refresh this file instead of appending to it.

## THE CURRENT STATE (2026-12-02 16:40): Mode B confirmed; the host side is exhausted; the decode plan is written

**Today's six attended cold fires** (`build/linux-kbuild/waves/round242-stockparity` ..
`round247-setmaconce`):

1. **round242 - the first-ever stock-parity fire** [V]: the stock's own AP-setup order ran
   (AP_START=OK; the five vendor band-config frames `0x01CF/0x03E4/0x000B/0x0052/0x003C` posted;
   the forced `0x0073 {3}`, the `0x0124` re-post, `0x015D`, the `0x0065`/`0x0242` starts; zero
   refusals); **the AP radiated** (the client saw BSS `02:00:68:69:35:01` at -36 dBm and selected
   it); the client's 4 auths **all timed out**; P8 +14. **The stock-parity hypothesis is
   exonerated.**
2. **round243/244 - the phantom zero-BSSID beacon found** [V]: the client's scan table holds TWO
   entries for the SSID - the real BSSID (caps 0x1431) and a **phantom `00:00:00:00:00:00`**
   (caps 0x1531, a second firmware beacon template with the BSSID field zeroed); wpa_supplicant
   sometimes selected the phantom and authenticated to `00:00:00:00:00:00` (Mode A - the round-230
   "zero-BSSID race"). The MAC's address entries are correct (pair A/B = 0x200/0x68693501).
3. **round245 - Mode B confirmed** [V]: the client's BSSID pinned (`bssid=02:00:68:69:35:01`; all
   5 auth attempts to the correct BSSID, zero to the phantom) and the firmware **still does not
   deliver the auth**: the driver's `mgmt RX delivered` counters show **probe requests (0x04)
   only**; the auth (0x0B) never arrives; `ap_mlme wire: auth_rsp_tx=0 rx queued=0`.
4. **round246 (`MGMT_FILTER=0`)**: identical - the driver's invented `0x02EA` filter post is not
   the discriminator (the stock's capture had no such message).
5. **round247 (`SET_MAC_TWICE=0`, the vendor-parity set_mac)**: a class-A variance (the MAC
   received no client frames); the hypothesis untested.

**The failure signature (the whole game now):** probes (broadcast) are delivered to the host; the
unicast AUTH (DA = the AP's MAC) is not. The SAME firmware works with the VENDOR driver - so a
host-side state we have not set (or the firmware's unicast address match) is responsible.

**The next work is HOST-ONLY** (`next/DECODE-PLAN.md`):
* **Track A** - the vendor driver's own H2D runtime sequence (the stock's driver works with the
  same firmware; the missing message is likely a runtime/per-VAP rx-config post).
* **Track B** - the firmware's unicast address-match path (the campaign's original `fw_mac` suspect:
  the driver's set_mac readback once showed `06:05:04:03:02:01` vs the posted `02:00:68:69:35:01`).
* **Track C** - the frame-record / `info[+6]` forward-flag writer (the SMAC RX ISR entry).

**The bench queue (only when a cycle is free; all lottery-gated):**
* the pair-B address-entry fire (`PAIRB=1`; needs a class-C **golden:1** boot - the block now waits
  up to 20 s for the class-C state; the golden:0 page state has blocked every attempt so far);
* the F2 keepalive frame-shape fire (`KEEPALIVE_SHAPE=2 KEEPALIVE_MS=5000`; the emission-continuity
  frontier - a beacon-class keepalive);
* the pinned-client retry fire (`CLIENT=1 CLIENT_EARLY=1`, the BSSID pin is now automatic).

## THE FIRE TOOLS (current state, all tracked)

`build/lineA-box.sh` + `build/assoc-final-fire-lineA.sh` (tracked copies in
`opensource/docs/incoming/wifi-emission-control/tools/`). The wrapper's envs:
`KEEPALIVE_MS ALLOW_FRAMES FRAME_GAP_MS VAP_FIX_AUTO D2H_KICK_S CLIENT_EARLY AP_MLME PAIRB
STOCK_PARITY VAP_TWO_CYCLE KEEPALIVE_SHAPE SET_MAC_TWICE MGMT_FILTER WAIT_MIN CLIENT_BSSID EMISSION
CLIENT W`. The wrapper: the recovery-door gate, the fresh-boot wait (`WAIT_MIN`, default 20;
60 for long absences), the FS preflight (exit 8), the rung hash gate (exit 7), the shape preflight
(exit 9), the BSSID-pinned client, the D2H oam-log readout (pre- and post-client), the RUN VERDICT.

**The module:** `/home/shibbityshwab/stockparity/artifacts/hi5622_wifi.stockparity.strip-debug.ko`
(`c6536119…`, 92 params; build: `bash /home/shibbityshwab/stockparity/tools/build.sh`; the driver
tree `/home/shibbityshwab/stockparity/tree`).

**The driver's mgmt path facts:** `mgmt_rx=1` (the D2H mgmt decode to cfg80211) and `mgmt_filter=1`
(the invented 0x02EA filter post) are both in the rung's line; the delivered-subtype counters and
the ap_mlme wire counters are the live readouts (`dmesg | grep "mgmt RX delivered"`,
`cfg80211_status`).

## THE HARD RULES (unchanged - they cost fires)

- **UART is READ-ONLY**; the bench link is the adapter with MAC `00:e0:4c:68:02:14`
  (`enp103s0u1u3`), NM-unmanaged, 192.168.1.88/24 + 192.168.10.44/24; the phone tether is a
  different adapter. `tools/bench-link.sh` must PASS.
- **Recovery is physical** (power-off + RESET held + TFTP); every fire is human-attended with the
  door armed (`tools/recovery-card.sh`).
- Never write CA `0x400392f0`; never read the RC misc window `0x10161000`; never `rmmod` the
  vendor modules; no secrets/vendor binaries in tracked text; the ledger is append-only.
- The wrapper fails closed on a full box FS (exit 8) and on a stale rung deploy (exit 7) - the
  round-232 incident.
- **The box after today's last fire:** on the round-247 boot (class A), the module loaded, no
  rmmod; the recovery door READY.

## WHERE THINGS ARE

| what | where |
| --- | --- |
| live state | [`STATUS.md`](STATUS.md) §0/§4 |
| **the next-session decode plan** | `opensource/docs/incoming/wifi-emission-control/next/DECODE-PLAN.md` |
| the lane record | `opensource/docs/incoming/wifi-emission-control/REPORT.md` (§266-§268 are today) |
| today's fire evidence | `build/linux-kbuild/waves/round242-stockparity` .. `round247-setmaconce` |
| the vendor/stock capture leads | `opensource/docs/phase16..27/`; `wifi-stock-parity/README.md` |
| the module / driver tree | the stockparity artifacts + tree (above) |
| the firmware image | `/home/shibbityshwab/recovery-extract/lib/firmware/hi_wifi/FIRMWARE.bin` |
| the ledger | `mem-entries.md` / `mem-entries-INDEX.md` (newest wins) |
| the evidence index | `EVIDENCE-INDEX.md` (EV-397..EV-432) |
