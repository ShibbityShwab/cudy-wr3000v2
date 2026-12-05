# STATUS (one page, <=80 lines)

**Updated:** 2026-12-06 00:30 (real host clock; A43 fire retry valid - the vendor 0x0077
parity message alone does NOT unblock the HAL builder band stage; A44 decode running).

## Where we are

Bench reversal, Phase 8 (data-class TX / WPA2 4-way). The management plane is closed (client
authenticates and associates); the remaining wall is the data-class TX completion: hostapd
posts EAPOL msg1 (4 posts) but the firmware HAL builder never submits the request, so the
user-1 data ring is never consumed (rptr stays 0) and the client never sees EAPOL.

## Last result (A43 fire, round295-a42, VALID retry)

* Line: A37 (per-STA user_cfg) + data_tx_user=1 + data_tx_kick=1 + data_tx_notify_mode=1
  + ap_mlme_sta_vap_info=1 (0x0077 parity), module deploy adc7786d (104 params).
* A28 valid (entry witness, client authenticated+associated); cfg_posts=12, refused=0.
* A38: switch_sent=1 notify_sent=4 sched_en/cnt=0x01 handler_runs=7, but submit=0 and
  state=0x00000020 (HAL builder band stage) -> u1t0 wptr=4 rptr=0; A33 PARTIAL-TX.
* A43 witnesses: vap144c=0x00, d6f=0x12, grp=0x00/0x00/0x00/0x00 (all four group counts
  zero), rows_u1 cnt=4 sn=4 r0=0x0000020c, user u18=0x00020001 u28=0x04020c01 u3a=0x0003.
  The class-1 rate-context walk has no valid input even with 0x0077.
* An earlier attempt of the same line was INVALID (box rebooted mid-run; preserved as
  round295-a42-invalid1); the retry was stable.

## Next action

1. A44 decode (decoder18) of the witnessed zeros: which host->firmware message/path
   populates the group counts / vap144c / rate contexts (the 0x07D1 bandwidth parity
   sub-lever 2 and/or a per-STA rate/band config the vendor sends).
2. Build the minimal fix (driver-only, default-off param, params 104 -> 105), stage the fire
   line with the new lever, run the independent audit, then one attended entry-witness fire
   (round296-a44). PASS-STEP = builder submit >= 1 AND u1t0 rptr > 0 AND eapol msg1
   completed AND client EAPOL-Key RX; PASS-FULL = CTRL-EVENT-WPA2 CONNECTED.

## Gates and pins (last fire)

* module 1,976,744 B sha256 cff6d176... (104 params); deploy 590,320 B sha256 adc7786d...
* patch 0020 2f1f2a92...; build gate EXPECT_PARAMS=104 (build.sh 195222a5...)
* fire wrapper 6e1f1307...; rung 34218750...; wave round295-a42 (valid) + -invalid1
* F1b image bac39a19...; recovery door READY before every fire

## Truth docs

* `WHERE-WE-ARE.md` - the one-screen story; `DECISIONS.md` - decisions D1-D23;
  `BENCH-LOG.md` - rows 0-27; `EVIDENCE-INDEX.md` - EV-1..EV-526;
  `opensource/docs/incoming/wifi-emission-control/REPORT.md` - sections 1-349.
* Frozen negatives: A24 (F1), A26 (F1b), A32 (EAPOL), A33 (data-TX lane), A34 (queue key),
  A35 (per-station user), A37 fire (H2 confirmed), A39 fire (H4 refuted), A41 fire
  (H2R band stage), A43 fire (0x0077 alone insufficient).
