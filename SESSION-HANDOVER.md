# SESSION-HANDOVER - Cudy WR3000 v2.0 (2026-12-02 15:40 +07: ROUND 251 - THE BENCH-REVERSAL
FRONTIER IS A REAL CLIENT ASSOCIATION. The host WPA2 client now scans the AP, selects its CORRECT
BSSID and sends authentication, but the FIRMWARE's unicast-auth RX forwarding drops it (probes
are forwarded; the D2H stall is not the cause; independent of the boot class and of `ap_mlme` 0/1).
The firmware RX chain is decoded END-TO-END except the frame-record builder (the SMAC RX ISR); the
stock-parity fire (the stock's own AP-setup order, never fired before) is ARMED - lane REPORT
§241-§265, ledger 1,617)

**What this is.** A one-page, dated snapshot for the next session or agent. It is **not** the
live page: [`STATUS.md`](STATUS.md) wins (sections 0/4 are the current state), the physical
invariants are [`BENCH-FACTS.md`](BENCH-FACTS.md), the procedure is [`RUNBOOK.md`](RUNBOOK.md),
the rules that cost fires are [`LESSONS.md`](LESSONS.md), and the newest ledger evidence wins
over any older claim. Refresh this file instead of appending to it.

## THE CURRENT STATE (2026-12-02 15:40): the association frontier; the firmware RX path decoded; the stock-parity fire armed

**What has been achieved since round 212** (lane `wifi-emission-control` §241-§265):
* the corrected LINE A rung starts an AP that radiates on class-C boots; the sustain arm
  (`keepalive_ms=5000` + `vap_fix_auto=1`) extended the window from ~11 s to a **bounded ~57 s**
  (round 217); the boot-class lottery (some A boots self-arm ~8-10 s later) and the 64-node D2H
  mgmt-RX stall are measured;
* the host WPA2 client **reaches the authentication request** against the AP's correct BSSID
  (the zero-BSSID early-scan race fixed with a rescan step); its auth frames never reach the host;
* the **RX-drain mgmt escalation** was built (`73fa5acd`, KAT 116/116) and fired - a decisive
  negative: the RX rings carry **data only**; mgmt frames use the firmware's D2H path;
* the **firmware RX chain is decoded end-to-end**: RX completion -> frame record -> id-3 event ->
  dispatch `0xBBC9C` -> resolver `0xA4FC8` -> per-frame decoder `0xBA1C8` -> group2/id2 message ->
  CRX builder `0xB9780` (gates: the per-chip RX ctx, the 0x680 cap, the **forward flag
  `info[+6]`**) -> host `g1 id13`. The one un-decoded layer is the **frame-record builder (the
  SMAC RX ISR)** that sets `info[+6]`;
* the **stock-parity plan** (the stock's own AP-setup order: the five vendor band-config messages
  `0x01CF/0x03E4/0x000B/0x0052/0x003C`, the forced `0x0073 {3}` state, the `0x0124` re-post and
  `0x015D`) is one param away (`stock_parity=1 + vap_two_cycle=0`) and has **never been fired**;
  the first-ever fire is ARMED;
* the **F2 keepalive frame-shape arm** is BUILT (round-250 module, 92 params: `keepalive_shape`
  0=auth response default / 1=probe response / 2=beacon) for the emission-continuity frontier.

**The armed fire (started 2026-12-02 15:36, 60-minute fresh-boot window):**
```
WAIT_MIN=60 STOCK_PARITY=1 VAP_TWO_CYCLE=0 CLIENT=1 CLIENT_EARLY=1 D2H_KICK_S=2 \
  nohup bash build/assoc-final-fire-lineA.sh > build/lineA-stockparity3.out 2>&1 &
```
The wrapper (recovery door READY, module `c6536119…` verified) will catch a cold power-cycle and
run the first-ever stock-parity fire with the P1-P11 attribution pack + the client. The
interpretation checklist is in the ledger round-240 entries. **If the wrapper's window expires, it
aborts cleanly (nothing deployed); stop the door (`tools/recovery-card.sh --stop`) and re-arm.**

**The next two fires, in order:**
1. the stock-parity fire (above) - the stock's full AP-setup order vs both open questions
   (emission + auth forwarding);
2. the **F2 shape fire** (`KEEPALIVE_SHAPE=2 KEEPALIVE_MS=5000`, no client) - does a beacon-class
   keepalive extend the ~57 s window?

**Next host-only work:** decode the frame-record builder (the SMAC RX ISR) - the intc init/ISR
registration path (the device-base map table at CA 0x1061E0 points at the intc base 0x40160000 but
is not literal-referenced; use the vector table/registration code); it yields the `info[+6]`
writer, the last piece of the unicast-auth drop explanation.

## THE HARD RULES (unchanged - they cost fires)

- **UART is READ-ONLY** (host->router TX is dead; never type/echo/flood the tty).
- **Bench link** = the adapter with MAC `00:e0:4c:68:02:14` (currently `enp103s0u1u3`), NM-unmanaged,
  `192.168.1.88/24` + `192.168.10.44/24`; the phone tether is a different adapter. `tools/bench-link.sh`
  must PASS.
- **Recovery is physical** (power-off + RESET held + TFTP); every fire is human-attended with the
  door armed ([`tools/recovery-card.sh`](tools/recovery-card.sh)).
- Never write CA `0x400392f0`; never read the RC misc window `0x10161000`; never `rmmod` the
  vendor modules; no secrets/vendor binaries in tracked text; ledger append-only.
- The wrapper now fails closed on a full box FS (exit 8) and on a stale rung deploy (exit 7) -
  the round-232 incident.

## WHERE THINGS ARE

| what | where |
| --- | --- |
| live state | [`STATUS.md`](STATUS.md) §0/§4 |
| the lane record | `opensource/docs/incoming/wifi-emission-control/REPORT.md` (§241-§265 are this era) |
| the fire tools | `build/lineA-box.sh`, `build/assoc-final-fire-lineA.sh` (tracked copies in `.../wifi-emission-control/tools/`) |
| the module | `/home/shibbityshwab/stockparity/artifacts/hi5622_wifi.stockparity.strip-debug.ko` (`c6536119…`, 92 params; build `bash /home/shibbityshwab/stockparity/tools/build.sh`) |
| the driver tree | `/home/shibbityshwab/stockparity/tree` |
| the firmware image | `/home/shibbityshwab/recovery-extract/lib/firmware/hi_wifi/FIRMWARE.bin` (928,920 B) |
| evidence | `build/linux-kbuild/waves/` (round211-…-round241), `EVIDENCE-INDEX.md` (EV-397…EV-429) |
| the ledger | `mem-entries.md` / `mem-entries-INDEX.md` (newest wins) |
