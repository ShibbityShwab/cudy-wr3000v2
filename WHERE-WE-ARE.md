# WHERE WE ARE — one-page truth (read this first if you feel lost)
**Updated:** 2026-12-03 16:55 (real host clock). **This is the single truth doc; the full audit is
[AUDIT-2026-12-03.md](AUDIT-2026-12-03.md); the open calls are [DECISIONS.md](DECISIONS.md).**

## What this project is
Bench reversal of a Cudy WR3000 v2 (HiSilicon luofu v2): our clean-room Linux 6.18 kernel +
clean-room hi5622 Wi-Fi driver on the real unit. Open question: a real WPA2 client scans and selects
the AP but its **unicast authentication frame (mgmt subtype 0x0B) is never answered/delivered**,
while broadcast probe requests are delivered ("Mode B").

## What works (hardware-verified)
* Kernel + driver boot; AP starts on 2.4 GHz ch6 and truly radiates (client sees/selects it).
* Stock-parity AP-start messages posted; AP MAC address-filter pairs programmed correctly.
* Probe requests delivered to the host; the in-driver AP MLME is up.
* Proven read-only instruments: `rx_attrib`, `authuser`, `authclass`, `poststate` (all bounded, no
  writes, no new parameter).

## What does not work
* The client auth is not answered. On most boots it never reaches the host (last-auth witness 0).

## Where the loss is (2026-12-03 evening, measured on the bench)

* The client auth now routinely **reaches the CPU0 firmware auth block** (entry witness 3/4 fires),
  independent of `set_mac_twice` and boot class (the P2 2/2 correlation was falsified by the control).
* On every such boot the **host driver receives zero mgmt frames** while firmware post counters move
  and the host-bound queue drains: the loss is below the append, in the D2H delivery path.
* The D2H readout pins it: `rd_status nodes=64 frames=64`, stream dead - the known **64-node D2H
  stall**. A21 proved the host cannot start the ETE engine (no such vendor write) and the engine is UP
  in our boot; the DR A-side producer is 0 because the FIRMWARE stages deposits in its own PKTRAM
  rings and never publishes them - so the wall is the firmware deposit path (chain CA 0xC192A /
  notify CA 0xC6170), not the host engine. The direct-read fixes (host +0x1C / +0x38 / remap) were
  already fired and proven not to work (rounds 197-209).

## How far along

* Diagnosis: the loss is now **localised to the ETE D2H engine** (a host-side arm/start sequence the
  vendor performs and our driver misses). The earlier "W1/W3 intake" and "R1/R2/R3" questions are
  superseded: the auth is admitted and posted; the engine does not drain it.
* Fix: 0% - but this is now a host-side driver problem, not a firmware-patch problem.

## Next action (Phase 8, no owner decision needed for the host-side build)

1. Decode the firmware deposit worker (A22) - why publishing stops at 64, the stop predicates, and
   whether any host lever exists.
2. Build the decisive read-only witness (if one exists) into the probe family, or the host lever
   fail-closed behind a default-off param; rebuild/KATs/tracked patch/independent verify.
3. One attended test fire only when a credible lever or decisive read exists: PASS = `rd_status`
   advances beyond 64 nodes / mgmt delivered / client associates. If firmware-only, document the
   staged firmware-patch alternative (NOT authorized) and the stock-vs-ours comparison option.
## Pointers
STATUS.md (58 lines) | AUDIT-2026-12-03.md (three audits, finishing plan, AI tips, doc architecture) |
DECISIONS.md | BENCH-LOG.md | next/FIRE-QUEUE.md | lane REPORT sections 283-285 | EVIDENCE-INDEX EV-465..468.

## Traps (never re-litigate)
* Mode-word entry/no-entry correlation: dead. Do not write band0+0x50.
* Do not re-test the direct-read D2H fixes (host +0x1C / +0x38 / remap): closed in rounds 197-209.
* `role_temp_write` is not a role write (band byte). Admission pool is 16 slots, not 128.
* Cave not implementation-ready. Do not call a run "VALID" without an on-air witness.
* Pre-17:50 text timestamps were drifted +105 min; do not trust over git.
