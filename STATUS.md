# STATUS (one page, <=80 lines)

**Updated:** 2026-12-06 01:00 (real host clock; A45 fire valid - the walk fast-path resolves uid=1
with a live rate row [I]; the A44 wrong-user-as-only-cause is UNSUPPORTED; the 0x0077 effect is
UNMEASURED; A46 decode running).

## Where we are

Bench reversal, Phase 8 (data-class TX / WPA2 4-way). Management plane closed (client
authenticates and associates). Remaining wall: the firmware HAL builder never submits the data
request (state 0x20 band stage, submit=0), so the user-1 data ring never moves and the client
never sees EAPOL.

## Last result (A45 fire, round296-a44, VALID)

* Line: A37 + data_tx_user=1 + data_tx_kick=1 + data_tx_notify_mode=1 + ap_mlme_sta_vap_info=2,
  module deploy 3e8bb7f7 (witness-only A45, 104 params).
* Valid run: entry_ok=1, svi=2/2, cfg_posts=18 refused=0, client authenticated+associated; the
  fail-closed UART capture worked (231-365 KB).
* Witnesses: walkuser fast-path -> uid=1 [I]; walkrow uid=1 cnt=4 sn=4 r0=0x20c (live row);
  user aid=1 ok u18=0x00020001 u28=0x04020c01; user blocks HT/VHT/HE all zero; user cls
  r0..r7={0x00010000..07,0,0,0}; band entries all zero; svi 3e0/3e2=0x0000/0x0fff,
  3e4/18c=0x00/0x1d, aidrow bits=0x0002 (NOT proof of 0x0077 landing - [U]); logstore empty.
* A38 still submit=0 runs=7 state=0x00000020, u1t0 wptr=4 rptr=0; A33 PARTIAL-TX.
* Post-hoc audit: A45 deliverable GO; walkrow grep fixed; records corrected (0x0077 effect
  unmeasured; uid result [I]); round296-a44 predated the audit and is NOT the audited fire.

## Next action

1. A46 decode (decoder19) of the band-stage gate against the corrected witness set: which check
   fails (class rate context via user cls rows, zero band entries, zero HT/VHT/HE blocks, svi
   class state 3e2=0x0fff) and what vendor message populates it.
2. Build the minimal fix (driver-only, default-off, params 104 -> 105), stage the fire line,
   independent AUDIT FIRST, then one attended fire (round297-a46). PASS-STEP = builder
   submit>=1 AND u1t0 rptr>0 AND eapol msg1>=1 AND client EAPOL-Key RX; PASS-FULL =
   CTRL-EVENT-CONNECTED.

## Gates and pins (last fire)

* module 1,989,840 B sha256 f2b8cbe5... (104 params); deploy 596,976 B sha256 3e8bb7f7...
* patch 0021 3e00e6ec...; build gate EXPECT_PARAMS=104 (build.sh 195222a5...)
* audited staged line: wrapper 23ae5116..., rung c950bb26...; wave round296-a44 (valid,
  pre-audit line) + round295-a42/round295-a42-invalid1 + round294-a40/round294-a40-run1
* F1b image bac39a19...; recovery door READY before every fire

## Truth docs

* WHERE-WE-ARE.md, DECISIONS.md (D1-D25), BENCH-LOG.md (rows 0-28), EVIDENCE-INDEX.md
  (EV-1..EV-530), REPORT.md (sections 1-353).
