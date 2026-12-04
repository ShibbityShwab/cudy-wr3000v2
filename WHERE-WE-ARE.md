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

## Where the loss is - CONFIRMED ON HARDWARE (N1 fire, 2026-12-04)

* The client auth reaches the CPU0 auth block (entry witness), is appended and posted, but the
  firmware **deposit window never advances** because progress `record+0x10` is never commanded (the
  ETE event-0x2E trigger never fires: status CA 0x4003A874 bits 24-28 = 0, DR send words = 0).
* The N1 fire measured exactly that: dr0/dr3 producer=0x400 with progress=0, frontier=0, pending
  204/2, in 236/34, node word1 committed (0xD2B), trigger 0 - the A22 **window wall**, confirmed. Host
  mgmt delivered = 0.
* 64 = 2 active DR channels x ring depth 32. No host-side lever exists (A21/A22).

## How far along

* Diagnosis: **complete and validated end-to-end**. The decode predicted the exact hardware readout.
* Fix: 0%. The only route to actual delivery is the **staged F1 firmware patch** (built and
  byte-verified offline: build/fw-staged/FIRMWARE.F1.bin, sha bee59288..., 6 changed bytes; NOT
  authorized, NOT deployed).

## Next action (one owner decision - DECISIONS D6)

1. **Authorize one attended F1 diagnostic firmware fire** (the bench is warm; deploy the staged F1
   image, fresh cold boot; PASS = rd_status nodes > 64 / mgmt delivered / client auth answered) -
   this is the only way to test whether deposit->delivery is the last gap.
2. Or accept the **bounded negative**: the host side cannot deliver the auth; document and stop the
   firmware line (pivot decision D5).
3. The optional W1/W2 engine-parity detour (D7) is being fixed/verified; it cannot deliver the auth.
## Pointers
STATUS.md (58 lines) | AUDIT-2026-12-03.md (three audits, finishing plan, AI tips, doc architecture) |
DECISIONS.md | BENCH-LOG.md | next/FIRE-QUEUE.md | lane REPORT sections 283-285 | EVIDENCE-INDEX EV-465..468.

## Traps (never re-litigate)
* Mode-word entry/no-entry correlation: dead. Do not write band0+0x50.
* Do not re-test the direct-read D2H fixes (host +0x1C / +0x38 / remap): closed in rounds 197-209.
* `role_temp_write` is not a role write (band byte). Admission pool is 16 slots, not 128.
* Cave not implementation-ready. Do not call a run "VALID" without an on-air witness.
* Pre-17:50 text timestamps were drifted +105 min; do not trust over git.
