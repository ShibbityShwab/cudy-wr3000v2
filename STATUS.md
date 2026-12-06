# STATUS (one page, <=80 lines)

**Updated:** 2026-12-06 13:30 (real host clock; A49 fire VALID - BREAKTHROUGH: the data-class TX
wall is DOWN (band context installed, builder submit=5825, user-1 ring rptr=3, hostapd EAPOL
msg1 TX COMPLETED 3x). Remaining wall: the client never answers (no msg2 / no EAPOL-Key RX).
A50 decode of the client-side RX path is running.)

## Where we are

Bench reversal, Phase 8 (data-class TX / WPA2 4-way). The TX side is now closed: the firmware HAL
builder submits and the per-station-user data ring is consumed; whether hostapd 802.1X msg1
actually reaches the air/client is UNPROVEN (A50 corrected the earlier overclaim). What remains is the client-side: it associates but never processes/answers msg1.

## Last result (A49 fire, round298-a48, VALID)

* Line: A47 + ap_mlme_band_ctx=1 (the two HCC g0-id2 band-context frames), module deploy
  7d989fd6 (105 params).
* A49: BAND CONTEXT INSTALLED (band_ctx=4/0, sel=1, block MAC = client MAC).
* A38: submit=5825, handler_runs=3, state=0x1 (submitted), u1t0 rptr=3 (ring consumed).
* A37: PER-STA CONTEXT + FETCH OK (b29=0x0C).
* A33: eapol_posts=4, tx=3, msg1=3 - three EAPOL-Key msg1/4 TX COMPLETED (131 B MPDU) to the
  client MAC; dmesg confirms. The data-class TX completion wall is DOWN.
* Remaining: client logs no EAPOL-Key events, sends no msg2 (msg3=0), client_eapol_rx=0 ->
  A33 PARTIAL-UNCONFIRMED. (A38 printed INVALID only because notify_sent=0 - a record-layer
  gate; the physical result is unambiguous.)

## Next action

1. A50 decode (decoder21): why the client never RXes/answers (delivery vs processing: rate/band
   air path, client state/deauth, VAP/queue) and design the discriminating fire with a
   client-side 802.11/EAPOL capture on the host wlan0.
2. Then either finish the 4-way directly, or apply the indicated minimal default-off fix
   (e.g. per-band rate-context 0x322/0x323 or the IE-parity handles) + audit + one fire.
3. PASS-STEP = client sends msg2 / EAPOL-Key RX observed; PASS-FULL = CTRL-EVENT-CONNECTED.

## Gates and pins (last fire)

* module 1,999,612 B sha256 d050a7f8... (105 params); deploy 601,760 B sha256 7d989fd6...
* patch 0023 3d5a8fc2...; build gate EXPECT_PARAMS=105 (build.sh f620f2e1...)
* audited staged line: wrapper 7b3bd0fb..., rung 0b618085...; wave round298-a48 (valid)
* F1b image bac39a19...; recovery door READY before every fire; UART fail-closed capture

## Truth docs

* WHERE-WE-ARE.md, DECISIONS.md (D1-D29), BENCH-LOG.md (rows 0-30), EVIDENCE-INDEX.md
  (EV-1..EV-538), REPORT.md (sections 1-361).
