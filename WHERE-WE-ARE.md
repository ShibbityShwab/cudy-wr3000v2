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

## What the audits established (2026-12-03)
* **Host side is NOT exhausted.** The tested configuration levers are closed, but open host-side
  leads remain: Q4/Q6/L2 queue items, the host-D2H read/drain candidate, and - strongest - the
  pre-stamp admission surface. The module already has **three never-armed admission mechanisms**:
  `set_mac_twice` (full chain-A pair + record branch + admission readback), `role_temp_write`
  (**mispremised** - it carries the band byte, not a role; do not arm) and `vap_wait_valid`.
* **The mode-word "entry=IDLE / no-entry=WORK" lead was FALSE** (both entry boots read WORK-type2;
  IDLE = band not started). The staged mode-word RMW is withdrawn.
* The route/class/D2 stamp is MAC-written; no CPU store or driver bit sets it. Host effort can only
  influence whether the MAC admits/stamps at all (admission/start ordering).
* The "RX log filter OFF" conclusion used the wrong address; the correct byte `0x407C40F0` reads
  `0x01` (= enabled), and an in-window log-store poll was never tried (live read-only 2026-12-03:
  filter enabled, store empty post-hoc, admission row present).
* The firmware cave is NOT implementation-ready (S9/E5 destroys the route register; needs a BL
  trampoline; >=2 attended boots).

## How far along
* Diagnosis: deep decode done, loss localised to firmware-side layers, but the causal map is a
  hypothesis and the per-boot variance is unexplained. The earlier "~95%" is withdrawn as unmeasured.
* Fix: 0%. No auth delivered yet. On-air capture of the client auth was never achieved (single-radio
  host); client supplicant logs show attempts.

## Next action (one owner decision; see DECISIONS.md)
* **D1 recommended:** one attended session = **Fire A** (read-only: corrected filter/log-store/
  admission reads) + **P2-reduced** (`SET_MAC_TWICE=1` only; possible finish with no firmware patch).
* Packet frozen in [next/FIRE-QUEUE.md](opensource/docs/incoming/wifi-emission-control/next/FIRE-QUEUE.md);
  poller `tools/fireA-poll.py` (read-only, tested live); rung `build/lineA-box.sh` sha 3a7b4b3d...
* D2: no firmware authorization yet (cave staged, not ready). D3: runs labelled "on-air" vs
  "box-side only". D5: pivot decision after the session.

## Pointers
STATUS.md (58 lines) | AUDIT-2026-12-03.md (three audits, finishing plan, AI tips, doc architecture) |
DECISIONS.md | BENCH-LOG.md | next/FIRE-QUEUE.md | lane REPORT sections 283-285 | EVIDENCE-INDEX EV-465..468.

## Traps (never re-litigate)
* Mode-word entry/no-entry correlation: dead. Do not write band0+0x50.
* `role_temp_write` is not a role write (band byte). Admission pool is 16 slots, not 128.
* Cave not implementation-ready. Do not call a run "VALID" without an on-air witness.
* Pre-17:50 text timestamps were drifted +105 min; do not trust over git.
