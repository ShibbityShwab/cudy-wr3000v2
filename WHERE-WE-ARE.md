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

## Where the loss is (2026-12-03 late, measured + decoded)

* The client auth routinely reaches the CPU0 firmware auth block (entry witness 3/4 fires), the
  auth-block caller appends it and the host-bound post counters move (g1 id13 +11, queue0 drains).
* The host receives **zero** mgmt frames because the **firmware D2H deposit task never gets its progress
  advanced** (A22): progress `record+0x10` advances only via the ETE event-0x2E sending trigger
  (`0xC625A`), whose source - the device-hardware-authored status word CA `0x4003A874` bits 24-28 - is
  zero in our boot. The accepted posts park in `record+0x60` and never become D2H nodes. The 64-node
  number = 2 DR channels x ring depth 32 (one blind lap each).
* **Host leverage: none** (A22). The deposit loop reads no host state; the trigger words are
  hardware-authored; no H2D/mailbox route reaches the trigger. The only remaining host-side candidates
  are speculative engine-state parity writes (W1 glue `chn_res` 0x400392E8 &= 0xFFFFFC20 - vendor-exact
  missing init write; and E1a `+0x38 := fill`), which the A21 engine-parity experiment can test.

## How far along

* Diagnosis: **complete at the one-experiment-deepest layer** - the last wall is a firmware
  state-machine stall whose trigger the host cannot supply. Fix: 0%; a real delivery fix needs the
  staged firmware patch (F1: 3 x 2-byte edits at CA 0xC66D0/0xC66B4-6/0xC676E) which is NOT authorized.

## Next action (Phase 8)

1. **N1 zero-write witness pack (BUILT**, patch 0011 `087ae32c...`, module `ddacac45...`): ete_dump
   status/ack/send words + new `rd_dep` attr (per-DR-record producer/progress/frontier/pending/counters
   + node word1) - confirms the window-wall matrix on the next boot with no writes; independent
   verifier n1-verify is auditing for GO/NO-GO.
2. Optionally fold **W1** (A21 `ete_arm_parity=1` glue chn_res parity) into the same fire - the best
   host-side falsification candidate, expected FAIL but decisive.
3. **F1 firmware patch** is the only route to actual delivery - staged only; requires explicit owner
   authorization. No fire until N1 (and optionally W1) is ready.
## Pointers
STATUS.md (58 lines) | AUDIT-2026-12-03.md (three audits, finishing plan, AI tips, doc architecture) |
DECISIONS.md | BENCH-LOG.md | next/FIRE-QUEUE.md | lane REPORT sections 283-285 | EVIDENCE-INDEX EV-465..468.

## Traps (never re-litigate)
* Mode-word entry/no-entry correlation: dead. Do not write band0+0x50.
* Do not re-test the direct-read D2H fixes (host +0x1C / +0x38 / remap): closed in rounds 197-209.
* `role_temp_write` is not a role write (band byte). Admission pool is 16 slots, not 128.
* Cave not implementation-ready. Do not call a run "VALID" without an on-air witness.
* Pre-17:50 text timestamps were drifted +105 min; do not trust over git.
